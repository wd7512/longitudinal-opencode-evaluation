#!/bin/bash
#SBATCH --job-name=loe-probe-network
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=00:45:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Probes what container networking the node allows, to decide how tasks that declare no network
# can run here. No model key, no tasks. Two engines, one after the other:
#   A  the pinned engine (HRR docker-engine.sh: --bridge=none --iptables=false), host network;
#   B  rootless Docker with its default bridge, iptables and NAT left on.
# For each: can a container reach the internet, a host service on 127.0.0.1 (via 10.0.2.2), a host
# service on all addresses; does --network none work; can a NET_ADMIN container load nftables
# rules. Receipt: one key=value line per test (1 = reachable / works, 0 = not).
job_kind=probe-network
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'kill "${l1:-}" "${l2:-}" 2>/dev/null; loe_cleanup' EXIT
r="$receipt/summary.txt"

# Host services the containers try to reach: one on loopback only, one on all addresses.
python3 -m http.server --bind 127.0.0.1 18080 >>"$log" 2>&1 & l1=$!
python3 -m http.server --bind 0.0.0.0 18081 >>"$log" 2>&1 & l2=$!
host_ip="$(hostname -I | awk '{print $1}')"
echo "host_ip=$host_ip" >>"$r"

probe() {   # probe LABEL DOCKER_RUN_ARGS...
    local label=$1; shift
    t() { docker run --rm "$@" >>"$log" 2>&1 && echo 1 || echo 0; }
    {
        echo "$label.internet=$(t "$@" alpine:3.20 wget -q -T 8 -O /dev/null http://example.com)"
        echo "$label.host_loopback_via_10.0.2.2=$(t "$@" alpine:3.20 wget -q -T 8 -O /dev/null http://10.0.2.2:18080/)"
        echo "$label.host_any_via_10.0.2.2=$(t "$@" alpine:3.20 wget -q -T 8 -O /dev/null http://10.0.2.2:18081/)"
        echo "$label.host_any_via_node_ip=$(t "$@" alpine:3.20 wget -q -T 8 -O /dev/null "http://$host_ip:18081/")"
        echo "$label.nft_rules=$(t "$@" --cap-add NET_ADMIN alpine:3.20 sh -c \
            'apk add -q nftables >/dev/null 2>&1 && nft add table inet t && nft list ruleset')"
    } >>"$r"
}

# A: the pinned engine.
loe_start_engine || exit 1
docker pull -q alpine:3.20 >>"$log" 2>&1
echo "A.networks=$(docker network ls --format '{{.Name}}' | tr '\n' ,)" >>"$r"
probe A.host --network host
echo "A.none_runs=$(docker run --rm --network none alpine:3.20 true >>"$log" 2>&1 && echo 1 || echo 0)" >>"$r"
echo "A.none_internet=$(docker run --rm --network none alpine:3.20 wget -q -T 5 -O /dev/null http://example.com >>"$log" 2>&1 && echo 1 || echo 0)" >>"$r"
docker save alpine:3.20 -o "$work/alpine.tar" >>"$log" 2>&1
stop_docker_engine
loe_userns rm -rf "$work/data" "$work/exec" >>"$log" 2>&1

# B: rootless Docker with its default bridge and iptables.
mkdir -p "$work/data" "$work/exec"
export XDG_RUNTIME_DIR="$work/run" DOCKER_HOST="unix://$work/run/docker.sock"
export DOCKERD_ROOTLESS_ROOTLESSKIT_DISABLE_HOST_LOOPBACK=false PATH="$PATH:/usr/sbin:/sbin"
dockerd-rootless.sh --exec-opt native.cgroupdriver=cgroupfs --host "$DOCKER_HOST" \
    --data-root "$work/data" --exec-root "$work/exec" --pidfile "$work/run/docker.pid" \
    --config-file "$work/daemon.json" --storage-driver overlay2 >>"$receipt/engine-b.log" 2>&1 &
engine_pid=$!
if docker_ready; then
    echo "B.engine=1" >>"$r"
    docker load -q -i "$work/alpine.tar" >>"$log" 2>&1
    echo "B.networks=$(docker network ls --format '{{.Name}}' | tr '\n' ,)" >>"$r"
    probe B.bridge
    echo "B.user_network=$(docker network create probe-net >>"$log" 2>&1 && echo 1 || echo 0)" >>"$r"
    probe B.user_net --network probe-net
else
    echo "B.engine=0" >>"$r"
fi
grep -iE "iptables|bridge|nftables|error" "$receipt/engine-b.log" | tail -15 >"$receipt/engine-b-errors.txt"
echo "overall=0" >>"$r"

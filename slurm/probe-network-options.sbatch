#!/bin/bash
#SBATCH --job-name=loe-probe-network-options
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=00:45:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Receipts probe-network-92761/92762 were made by this script under its earlier name, which by mistake
# replaced slurm/probe-network.sbatch (restored). It repeats the 91271/91286 findings behind HRR #276.
# Diagnostic: can a task container on this machine run with no internet while the agent still
# reaches the model? Uses no model key. Results are key=value lines in the receipt's summary.txt,
# details in probe.log.
#   A  host inventory: network helpers, nftables kernel support, unprivileged network namespaces.
#   B  HRR's engine as used today (rootless, --bridge=none): a --network none container has no
#      internet, and it can reach an HTTP server on a Unix socket bind-mounted from the host (the
#      route the model proxy would take). b_default_network_run: Harbor's egress-control kernel probe
#      runs a container on the default network, which --bridge=none may not have.
#   C  a second rootless engine with Docker's bridge network, once per rootlesskit network driver
#      found: bridge containers get internet, --network none containers do not, a bridge container
#      reaches a host TCP port, and Harbor's egress-control kernel probe passes.
job_kind=probe-network-options
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'stop_docker_engine; loe_cleanup' EXIT
probe="$receipt/probe.log"
image=python:3.13.7-slim-bookworm
result() { echo "$1=$2" >>"$receipt/summary.txt"; }
check() {
    local name=$1
    shift
    echo "== $name: $*" >>"$probe"
    if timeout 180 "$@" >>"$probe" 2>&1; then result "$name" pass; else result "$name" "fail($?)"; fi
}
internet_py='import socket; socket.create_connection(("pypi.org", 443), timeout=8); print("reached pypi.org")'
unix_py='import socket; s=socket.socket(socket.AF_UNIX); s.connect("/sock/proxy.sock"); s.sendall(b"GET / HTTP/1.0\r\n\r\n"); d=s.recv(200); print(d); assert b"200" in d'

{
    echo "== A inventory"
    uname -r
    for tool in slirp4netns pasta vpnkit nft iptables newuidmap unshare; do
        printf '%s: %s\n' "$tool" "$(command -v "$tool" || echo missing)"
    done
    ls /proc/config.gz "/boot/config-$(uname -r)" 2>&1
    { zcat /proc/config.gz 2>/dev/null || cat "/boot/config-$(uname -r)" 2>/dev/null; } | grep -E '^CONFIG_(NFT_FIB_INET|NF_TABLES|VETH|BRIDGE)='
    cat /proc/sys/user/max_net_namespaces 2>&1
} >"$probe" 2>&1
for tool in slirp4netns pasta vpnkit nft; do
    command -v "$tool" >/dev/null 2>&1 && result "has_$tool" yes || result "has_$tool" no
done
check unshare_net unshare -rn true

python3 - "$work/sock/proxy.sock" >>"$probe" 2>&1 <<'PY' &
import http.server, os, socketserver, sys
path = sys.argv[1]
os.makedirs(os.path.dirname(path), exist_ok=True)
class Server(socketserver.UnixStreamServer):
    def get_request(self):
        request, _ = super().get_request()
        return request, ("unix", 0)
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")
Server(path, Handler).serve_forever()
PY
sock_pid=$!
python3 -m http.server 18766 --bind 127.0.0.1 --directory "$work" >>"$probe" 2>&1 &
tcp_pid=$!

if loe_start_engine; then
    check b_pull docker pull -q "$image"
    check b_host_internet docker run --rm --network host "$image" python -c "$internet_py"
    check b_none_internet_blocked sh -c "! docker run --rm --network none $image python -c '$internet_py'"
    check b_none_unix_socket docker run --rm --network none -v "$work/sock:/sock" "$image" python -c "$unix_py"
    check b_default_network_run docker run --rm "$image" true
    stop_docker_engine
else
    result b_engine fail
fi

for net in slirp4netns pasta vpnkit; do
    command -v "$net" >/dev/null 2>&1 || continue
    rm -rf "$work/data" "$work/exec" "$work/run"
    mkdir -p "$work/run" "$work/data" "$work/exec"
    export XDG_RUNTIME_DIR="$work/run" DOCKER_HOST="unix://$work/run/docker.sock"
    export DOCKERD_ROOTLESS_ROOTLESSKIT_NET="$net"
    export DOCKERD_ROOTLESS_ROOTLESSKIT_DISABLE_HOST_LOOPBACK=false
    unset DOCKERD_ROOTLESS_ROOTLESSKIT_DETACH_NETNS
    printf '{}\n' >"$work/daemon.json"
    echo "== C engine with net=$net" >>"$probe"
    dockerd-rootless.sh --exec-opt native.cgroupdriver=cgroupfs --host "$DOCKER_HOST" \
        --data-root "$work/data" --exec-root "$work/exec" --pidfile "$work/run/docker.pid" \
        --config-file "$work/daemon.json" --storage-driver vfs >>"$probe" 2>&1 &
    engine_pid=$!
    if docker_ready >>"$probe" 2>&1; then
        result "c_${net}_engine" pass
        docker network ls >>"$probe" 2>&1
        check "c_${net}_pull" docker pull -q "$image"
        check "c_${net}_bridge_internet" docker run --rm "$image" python -c "$internet_py"
        check "c_${net}_none_internet_blocked" sh -c "! docker run --rm --network none $image python -c '$internet_py'"
        check "c_${net}_bridge_host_port" docker run --rm "$image" python -c \
            'import urllib.request; print(urllib.request.urlopen("http://10.0.2.2:18766/", timeout=8).status)'
        check "c_${net}_harbor_nft_probe" docker run --rm "$image" sh -c \
            'if [ ! -f /proc/config.gz ]; then echo "no /proc/config.gz (Harbor assumes support)"; exit 0; fi; zcat /proc/config.gz | grep -qE "^CONFIG_NFT_FIB_INET=[ym]"'
    else
        result "c_${net}_engine" fail
        tail -20 "$probe" >>"$receipt/summary.txt"
    fi
    stop_docker_engine
    engine_pid=
done

kill "$sock_pid" "$tcp_pid" 2>/dev/null
result overall done

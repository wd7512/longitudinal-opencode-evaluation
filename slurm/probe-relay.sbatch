#!/bin/bash
#SBATCH --job-name=loe-probe-relay
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=00:45:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Probes proxy-only container networking on the pinned engine (no iptables or nftables here):
# a relay container with --network none forwards 10.0.2.2:8766 inside its own namespace to a
# Unix socket from the host; a task container joins that namespace (--network container:relay).
# Expected: the task container reaches the proxy and nothing else. No model key, no tasks.
# Receipt: one key=value line per test (1 = reachable / works, 0 = not).
job_kind=probe-relay
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'kill "${l1:-}" "${l2:-}" "${fw:-}" 2>/dev/null; docker rm -f relay >/dev/null 2>&1; loe_cleanup' EXIT
r="$receipt/summary.txt"

# Stand-in proxy on host loopback, another host service, and a Unix-socket-to-TCP forwarder.
mkdir -p "$work/sock" && chmod 777 "$work/sock"
python3 -m http.server --bind 127.0.0.1 18080 >>"$log" 2>&1 & l1=$!
python3 -m http.server --bind 0.0.0.0 18081 >>"$log" 2>&1 & l2=$!
cat >"$work/forward.py" <<'EOF'
import os, socket, sys, threading
path, port = sys.argv[1], int(sys.argv[2])
def pipe(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass
srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
srv.bind(path); os.chmod(path, 0o666); srv.listen(64)
while True:
    c, _ = srv.accept()
    u = socket.create_connection(("127.0.0.1", port))
    threading.Thread(target=pipe, args=(c, u), daemon=True).start()
    threading.Thread(target=pipe, args=(u, c), daemon=True).start()
EOF
python3 "$work/forward.py" "$work/sock/proxy.sock" 18080 >>"$log" 2>&1 & fw=$!

loe_start_engine || exit 1
# Build context in its own folder: $work holds the engine's sockets, which a build cannot read.
mkdir -p "$work/relay-ctx"
printf 'FROM alpine:3.20\nRUN apk add --no-cache socat iproute2\n' >"$work/relay-ctx/Dockerfile"
echo "relay_image_built=$(docker build -q --network host -t loe-relay "$work/relay-ctx" >>"$log" 2>&1 && echo 1 || echo 0)" >>"$r"
echo "forwarder_running=$(kill -0 "$fw" 2>/dev/null && echo 1 || echo 0)" >>"$r"
docker pull -q alpine:3.20 >>"$log" 2>&1

docker run -d --name relay --network none --cap-add NET_ADMIN -v "$work/sock:/run/hrr" loe-relay \
    sh -c 'ip addr add 10.0.2.2/32 dev lo && exec socat TCP-LISTEN:8766,bind=10.0.2.2,fork,reuseaddr UNIX-CONNECT:/run/hrr/proxy.sock' \
    >>"$log" 2>&1
sleep 3
echo "relay_running=$(docker inspect -f '{{.State.Running}}' relay 2>>"$log" | grep -c true)" >>"$r"
docker logs relay >>"$log" 2>&1

t() { docker run --rm --network container:relay alpine:3.20 "$@" >>"$log" 2>&1 && echo 1 || echo 0; }
{
    echo "task.proxy_via_10.0.2.2:8766=$(t wget -q -T 8 -O /dev/null http://10.0.2.2:8766/)"
    echo "task.internet=$(t wget -q -T 8 -O /dev/null http://example.com)"
    echo "task.host_loopback_other_port=$(t wget -q -T 8 -O /dev/null http://10.0.2.2:18081/)"
    echo "task.node_ip=$(t wget -q -T 8 -O /dev/null "http://$(hostname -I | awk '{print $1}'):18081/")"
    echo "task.dns=$(t nslookup -timeout=5 example.com)"
    echo "task.as_non_root=$(t su nobody -s /bin/sh -c 'wget -q -T 8 -O /dev/null http://10.0.2.2:8766/')"
    echo "task.own_port_listen=$(t sh -c 'nc -l -p 9000 & sleep 1; kill %1')"
} >>"$r"
# Two task containers listening on the same port in separate relay namespaces must not collide.
docker run -d --name relay2 --network none loe-relay sleep 60 >>"$log" 2>&1
docker run --rm --network container:relay alpine:3.20 sh -c 'nc -l -p 9100 & sleep 2' >>"$log" 2>&1 & first=$!
echo "task.same_port_two_namespaces=$(docker run --rm --network container:relay2 alpine:3.20 sh -c 'nc -l -p 9100 & sleep 2' >>"$log" 2>&1 && wait "$first" && echo 1 || echo 0)" >>"$r"
docker rm -f relay2 >/dev/null 2>&1
echo "overall=0" >>"$r"

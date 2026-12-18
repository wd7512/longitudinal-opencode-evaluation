"""Time a tiny request to a model server every INTERVAL seconds, one new connection each time.

Run it at both ends: on the milan node through the relay, and on the vLLM node directly. The
difference between the two series is what the relay adds to each request's time to first byte.
Appends one JSON line per probe to OUT: {"t": unix time, "ok": bool, "s": seconds, "err": str}.
Stdlib only.   usage: latency_probe.py URL INTERVAL_S OUT [COUNT]
"""
import json
import sys
import time
import urllib.request

url, interval, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
count = int(sys.argv[4]) if len(sys.argv) > 4 else 0
n = 0
while count == 0 or n < count:
    t0 = time.time()
    row = {"t": round(t0, 3)}
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            r.read()
        row.update(ok=True, s=round(time.time() - t0, 4))
    except Exception as e:  # noqa: BLE001 - every failure is a data point
        row.update(ok=False, s=round(time.time() - t0, 4), err=repr(e)[:200])
    with open(out, "a") as f:
        f.write(json.dumps(row) + "\n")
    n += 1
    time.sleep(max(0.0, interval - (time.time() - t0)))

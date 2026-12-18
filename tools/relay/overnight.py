"""Run one LOE study overnight with the model served on Isambard-AI, from any always-on device.

One command, from the device that carries the traffic (it needs Clifton logins to both systems):

    python3 tools/relay/overnight.py --study deepseek-1214-oc-2.4.3-aip --shards 4

It checks both logins and certificate lifetimes, submits the vLLM serve job on Isambard-AI,
waits for its endpoint, opens the tunnel, submits the study's shards on milan
(slurm/run-study-relay.sbatch), attaches a relay and a latency probe to each shard as it starts,
restarts any of them that drop, and stops the serve job when the last shard ends. State goes to
--logs (default overnight-logs/<study>-<time>/): if the device restarts, rerun with --resume
<that folder> to pick the running jobs up again without submitting anything. Ctrl-C stops the
local processes only; jobs keep running (cancel them with scancel if you mean to).

--stop-by HH:MM (device time) ends everything cleanly by then, for when the device must go
offline: shards get time limits that end at that time, so run-study.sbatch stops launching
trials --stop-margin-min before it; queued shards are cancelled and vLLM is stopped at that
time. Unfinished blocks stay resumable on another night.

Measured on the device as well as on milan: the relay times every request passing through it
(meter-<job>.jsonl: first byte, first token, last token, usage, tokens per second), and three
latency probes split the path: inside Isambard-AI (probe-direct), device to Isambard-AI
(probe-laptop.jsonl), and milan through the device (probe-relay); device to Isambard 3 is
probe-relay minus probe-laptop.

Standard library only; Python 3.8+; macOS or Linux (Windows via WSL).
"""
import argparse
import datetime as dt
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=30",
            "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=4"]


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Log:
    def __init__(self, folder):
        self.path = os.path.join(folder, "overnight.log")

    def __call__(self, msg):
        line = f"{now()} {msg}"
        print(line, flush=True)
        with open(self.path, "a") as f:
            f.write(line + "\n")


def ssh(host, command, timeout=120, tries=3, log=None):
    """Run a command on a login node; retry transient ssh failures (exit 255)."""
    for attempt in range(1, tries + 1):
        try:
            r = subprocess.run(["ssh", *SSH_OPTS, host, command], capture_output=True, text=True,
                               timeout=timeout)
        except subprocess.TimeoutExpired:
            r = None
        if r is not None and r.returncode != 255:
            return r
        if log:
            log(f"ssh {host}: attempt {attempt} failed ({'timeout' if r is None else r.stderr.strip()[:200]})")
        time.sleep(10 * attempt)
    raise RuntimeError(f"ssh to {host} failed {tries} times")


class Proc:
    """A long-lived local process (tunnel, relay, probe) that is restarted if it dies."""

    def __init__(self, name, argv, folder, log, env=None):
        self.name, self.argv, self.log = name, argv, log
        self.env = {**os.environ, **env} if env else None
        self.errfile = os.path.join(folder, f"{name}.log")
        self.p, self.starts, self.last_start = None, 0, 0.0

    def alive(self):
        return self.p is not None and self.p.poll() is None

    def ensure(self):
        if self.alive():
            return
        if self.p is not None:
            self.log(f"{self.name}: exited with {self.p.returncode}; restarting")
        if time.time() - self.last_start < 20:
            return  # back off; the next tick restarts it
        self.starts += 1
        self.last_start = time.time()
        err = open(self.errfile, "a")
        err.write(f"--- {now()} start {self.starts}: {shlex.join(self.argv)}\n")
        err.flush()
        self.p = subprocess.Popen(self.argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=err, start_new_session=True, env=self.env)
        if self.starts > 1:
            self.log(f"{self.name}: restart {self.starts - 1}")

    def stop(self):
        if self.alive():
            os.killpg(self.p.pid, signal.SIGTERM)
            try:
                self.p.wait(10)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, signal.SIGKILL)


def cert_hours_left(host):
    """Hours until the Clifton certificate used for host expires (None if not found)."""
    try:
        cfg = subprocess.run(["ssh", "-G", host], capture_output=True, text=True).stdout
    except OSError:
        return None
    left = []
    for line in cfg.splitlines():
        if line.startswith("certificatefile "):
            path = os.path.expanduser(line.split(" ", 1)[1])
            if not os.path.exists(path):
                continue
            out = subprocess.run(["ssh-keygen", "-L", "-f", path], capture_output=True, text=True).stdout
            for l2 in out.splitlines():
                if "Valid:" in l2 and " to " in l2:
                    end = dt.datetime.fromisoformat(l2.split(" to ")[-1].strip())
                    left.append((end - dt.datetime.now()).total_seconds() / 3600)
    return min(left) if left else None


def hms(seconds):
    m = max(1, int(seconds // 60))
    return f"{m // 60}:{m % 60:02d}:00"


def elapsed_s(text):
    """Slurm elapsed time ([d-]hh:mm:ss or mm:ss) in seconds."""
    days, _, rest = text.rpartition("-")
    parts = [int(x) for x in rest.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0)
    return (int(days) if days else 0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]


def models(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=15) as r:
            return json.load(r)
    except Exception:  # noqa: BLE001
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--study", required=True)
    ap.add_argument("--shards", type=int, default=4)
    ap.add_argument("--i3", default="b36cb.macs3.isambard", help="ssh alias of the Isambard 3 login")
    ap.add_argument("--aip", default="b6ds.aip2.isambard", help="ssh alias of the Isambard-AI login")
    ap.add_argument("--loe-repo", default="/scratch/b36cb/wwdennis.b36cb/loe/repo")
    ap.add_argument("--guide-dir", default="/scratch/b6ds/wwdennis.b6ds/how-to-run-llm-on-isambard",
                    help="how-to-run-llm-on-isambard checkout on Isambard-AI with MODE=serve")
    ap.add_argument("--model", default="dsv41-1214")
    ap.add_argument("--served-names", default="deepseek-v4.1-flash dsv41-1214")
    ap.add_argument("--max-len", default="1048576")
    ap.add_argument("--serve-time", default="12:00:00")
    ap.add_argument("--shard-time", default="12:00:00")
    ap.add_argument("--relay-wait-min", default="180", help="how long each shard waits for the relay")
    ap.add_argument("--nodelist", default="", help="milan nodes for the shards, comma-separated "
                    "(default: the freest nodes now)")
    ap.add_argument("--exclude", default="x3002c0s20b3m0", help="milan nodes never to use")
    ap.add_argument("--port", type=int, default=18000)
    ap.add_argument("--min-cert-hours", type=float, default=9.0)
    ap.add_argument("--logs", default=None)
    ap.add_argument("--resume", default=None, help="a logs folder from an earlier start")
    ap.add_argument("--check", action="store_true", help="run the checks only; submit nothing")
    ap.add_argument("--stop-by", default="", help="HH:MM on this device: everything ends by then")
    ap.add_argument("--stop-margin-min", type=int, default=90,
                    help="with --stop-by: stop launching trials this long before it")
    a = ap.parse_args()

    folder = a.resume or a.logs or os.path.join(
        "overnight-logs", f"{a.study}-{dt.datetime.now().strftime('%Y%m%dT%H%M%S')}")
    os.makedirs(folder, exist_ok=True)
    log = Log(folder)
    state_path = os.path.join(folder, "state.json")
    state = json.load(open(state_path)) if a.resume else {"args": vars(a)}
    if a.resume:
        a = argparse.Namespace(**{**vars(a), **{k: v for k, v in state["args"].items()
                                                 if k not in ("resume", "logs", "check")}})
        log(f"resuming from {folder}: serve job {state.get('serve_job')}, shards {state.get('shards')}")

    def save():
        json.dump(state, open(state_path, "w"), indent=2)

    if shutil.which("caffeinate"):  # macOS: no idle or system sleep while this runs (on mains power)
        subprocess.Popen(["caffeinate", "-i", "-s", "-w", str(os.getpid())])
    stop_epoch = None
    if a.stop_by:
        hh, mm = (int(x) for x in a.stop_by.split(":"))
        t = dt.datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
        if t <= dt.datetime.now():
            t += dt.timedelta(days=1)
        stop_epoch = t.timestamp()
        log(f"stop by {t:%Y-%m-%d %H:%M}: {(stop_epoch - time.time()) / 3600:.1f} h from now; trials stop "
            f"launching {a.stop_margin_min} min before")

    # --- checks -------------------------------------------------------------------------------
    for host in (a.i3, a.aip):
        r = ssh(host, "hostname", log=log)
        if r.returncode != 0:
            sys.exit(f"cannot log in to {host}: {r.stderr.strip()}; run clifton auth")
        hours = cert_hours_left(host)
        log(f"login {host}: ok ({r.stdout.strip()}); certificate "
            + ("not found" if hours is None else f"{hours:.1f} h left"))
        if hours is not None and hours < a.min_cert_hours and not a.resume:
            sys.exit(f"certificate for {host} has {hours:.1f} h left (< {a.min_cert_hours}); run clifton auth first")
    sd = f"{a.loe_repo}/inputs/studies/{a.study}"
    r = ssh(a.i3, f"cd {a.loe_repo} && git rev-parse HEAD && git status --porcelain | wc -l && ls {sd}/block-*.yaml | wc -l "
                  f"&& cat {sd}/mem-mb.txt && stat -c %a $SCRATCHDIR/.secrets/$(cat {sd}/key-file.txt) "
                  f"&& ls $SCRATCHDIR/loe/runs/{a.study}/*.done 2>/dev/null | wc -l", log=log)
    if r.returncode != 0:
        sys.exit(f"LOE check failed: {r.stderr.strip()}")
    head, dirty, nblocks, mem_mb, key_mode, done = r.stdout.split()
    log(f"LOE {a.loe_repo}: commit {head}, {dirty} uncommitted, study {a.study}: {nblocks} blocks, "
        f"{done} already done, mem {mem_mb} MB, key file mode {key_mode}")
    if dirty != "0" or key_mode != "600":
        sys.exit("LOE clone must be clean and the study's key file mode 600")
    r = ssh(a.aip, f"cd {a.guide_dir} && git rev-parse HEAD && git status --porcelain | wc -l "
                   f"&& grep -c MODE scripts/config.sh", log=log)
    if r.returncode != 0:
        sys.exit(f"guide check failed: {r.stderr.strip()}")
    ghead, gdirty, _ = r.stdout.split()
    log(f"guide {a.guide_dir}: commit {ghead}, {gdirty} uncommitted file(s)")
    state.setdefault("recorded", {}).update(loe_commit=head, guide_commit=ghead, guide_uncommitted=gdirty)
    probe_remote = "$HOME/loe-relay/latency_probe.py"
    subprocess.run(["ssh", *SSH_OPTS, a.aip, "mkdir -p $HOME/loe-relay"], check=True)
    subprocess.run(["scp", "-q", *SSH_OPTS, os.path.join(HERE, "latency_probe.py"),
                    f"{a.aip}:loe-relay/latency_probe.py"], check=True)
    r = ssh(a.i3, "sinfo -p milan -N -h -o '%N %T %C'", log=log)
    usable = [x.split()[0] for x in r.stdout.splitlines() if x.split()[0] not in a.exclude.split(",")
              and x.split()[1] in ("idle", "mixed") and int(x.split()[2].split("/")[1]) >= 64]
    r = ssh(a.aip, "sinfo -h -t idle -o %D", log=log)
    aip_idle = sum(int(x) for x in r.stdout.split() if x.isdigit())
    log(f"now: {len(usable)} milan node(s) with room for a shard {usable}; {aip_idle} idle Isambard-AI node(s) "
        f"(vLLM needs 2)")
    if len(usable) < a.shards:
        log(f"WARNING: fewer usable milan nodes ({len(usable)}) than shards ({a.shards}): shards would run "
            f"one after another on the same node, so the run takes about {a.shards}/{max(1, len(usable))} times longer")
    if a.check:
        log("checks passed; --check given, nothing submitted")
        return
    save()

    procs = {}

    def stop_all(*_):
        log("stopping local processes (jobs keep running; rerun with --resume to reattach)")
        for p in procs.values():
            p.stop()
        sys.exit(130)

    signal.signal(signal.SIGINT, stop_all)
    signal.signal(signal.SIGTERM, stop_all)

    # --- serve job ------------------------------------------------------------------------------
    if not state.get("serve_job"):
        extra = f"--served-model-name {a.served_names} --enable-prompt-tokens-details"
        serve_time = a.serve_time
        if stop_epoch:
            serve_time = hms(min(elapsed_s(a.serve_time), stop_epoch - time.time() + 900))
        r = ssh(a.aip, f"cd {a.guide_dir} && MODE=serve MODEL={a.model} MAX_LEN_OVERRIDE={a.max_len} "
                       f"SERVE_EXTRA_ARGS={shlex.quote(extra)} TIME_LIMIT_OVERRIDE={serve_time} "
                       f"bash scripts/03_serve.sh", log=log)
        if r.returncode != 0:
            sys.exit(f"serve submit failed: {r.stderr.strip()}")
        state["serve_job"] = r.stdout.strip().splitlines()[-1]
        save()
        log(f"serve job {state['serve_job']} submitted")
    sj = state["serve_job"]
    endpoint_file = f"{a.guide_dir}/logs/run_{sj}/endpoint"
    while not state.get("endpoint"):
        r = ssh(a.aip, f"squeue -j {sj} -h -o %T; cat {endpoint_file} 2>/dev/null", log=log)
        out = r.stdout.split()
        if any(x.startswith("http") for x in out):
            state["endpoint"] = [x for x in out if x.startswith("http")][0]
            save()
            log(f"serve job {sj} up at {state['endpoint']}")
        elif not out:
            sys.exit(f"serve job {sj} ended before serving; see {endpoint_file.rsplit('/', 1)[0]}")
        else:
            time.sleep(30)
    host_port = state["endpoint"].split("//")[1].split("/")[0]
    procs["tunnel"] = Proc("tunnel", ["ssh", *SSH_OPTS, "-N", "-o", "ExitOnForwardFailure=yes",
                                      "-L", f"{a.port}:{host_port}", a.aip], folder, log)
    procs["tunnel"].ensure()
    for _ in range(20):
        m = models(a.port)
        if m:
            break
        time.sleep(3)
    if not m:
        sys.exit("tunnel is up but /v1/models does not answer")
    ids = [(x["id"], x.get("max_model_len")) for x in m["data"]]
    log(f"vLLM models: {ids}")
    state["recorded"]["served"] = ids
    procs["probe-direct"] = Proc("probe-direct", [
        "ssh", *SSH_OPTS, a.aip, f"srun --jobid={sj} --overlap -N1 -n1 /usr/bin/python3.11 -I {probe_remote} "
        f"{state['endpoint']}/models 30 $HOME/loe-relay/probe-direct-{sj}.jsonl"], folder, log)
    procs["probe-laptop"] = Proc("probe-laptop", [
        sys.executable, "-I", os.path.join(HERE, "latency_probe.py"), f"http://127.0.0.1:{a.port}/v1/models",
        "30", os.path.join(folder, "probe-laptop.jsonl")], folder, log)

    # --- shards ---------------------------------------------------------------------------------
    if not state.get("shards"):
        # One shard per named node (how-to-run-on-isambard: two study jobs on one node clash on the
        # proxy port). With fewer usable nodes than shards, later shards chain onto a node already
        # used, after the shard before them there (--dependency=afterany).
        nodes = a.nodelist.split(",") if a.nodelist else []
        if not nodes:
            r = ssh(a.i3, "sinfo -p milan -N -h -o '%N %T %C'", log=log)
            free = []
            for line in r.stdout.splitlines():
                name, st, cpus = line.split()
                idle = int(cpus.split("/")[1])
                if name not in a.exclude.split(",") and st in ("idle", "mixed") and idle >= 64:
                    free.append((idle, name))
            nodes = [n for _, n in sorted(free, reverse=True)][:a.shards]
            if not nodes:
                sys.exit("no milan node has 64 idle CPUs now; pass --nodelist to queue on named nodes")
        log(f"shard nodes: {nodes}")
        state["shards"], state["shard_nodes"], last_on = {}, {}, {}
        shard_time = a.shard_time
        if stop_epoch:
            if stop_epoch - time.time() < (a.stop_margin_min + 15) * 60:
                sys.exit("too close to --stop-by to start any trial; nothing submitted")
            shard_time = hms(min(elapsed_s(a.shard_time), stop_epoch - time.time()))
        for k in range(a.shards):
            node = nodes[k % len(nodes)]
            dep = f"--dependency=afterany:{last_on[node]} " if node in last_on else ""
            r = ssh(a.i3, f"cd {a.loe_repo} && LOE_STUDY={a.study} LOE_SHARD={k}/{a.shards} "
                          f"LOE_RELAY_PORT={a.port} LOE_RELAY_WAIT_MIN={a.relay_wait_min} "
                          f"{'LOE_STOP_MARGIN_MIN=' + str(a.stop_margin_min) + ' ' if stop_epoch else ''}sbatch --parsable "
                          f"--mem={mem_mb} --time={shard_time} --nodelist={node} {dep}"
                          f"slurm/run-study-relay.sbatch", log=log)
            if r.returncode != 0:
                sys.exit(f"shard {k} submit failed: {r.stderr.strip()}")
            jid = r.stdout.strip()
            last_on[node] = jid
            state["shards"][str(k)] = jid
            state["shard_nodes"][str(k)] = node
            save()
            log(f"shard {k}/{a.shards}: job {jid} on {node}{' (after ' + dep.split(':')[1].strip() + ')' if dep else ''}")
    shard_jobs = list(state["shards"].values())
    finished = set(state.get("finished", []))
    timed = set(state.get("timed", []))
    mux = os.path.join(HERE, "stdio_mux.py")

    # --- supervise ------------------------------------------------------------------------------
    last_status = 0.0
    while True:
        r = ssh(a.i3, f"squeue -j {','.join(shard_jobs)} -h -o '%i %T %M %N'", log=log)
        live = {}
        for line in r.stdout.splitlines():
            jid, st, used, node = (line.split() + ["", "", "", ""])[:4]
            live[jid] = (st, node, used)
        if stop_epoch and time.time() >= stop_epoch:
            pending = [j for j in shard_jobs if live.get(j, ("",))[0] == "PENDING"]
            if pending:
                ssh(a.i3, f"scancel {' '.join(pending)}", log=log)
            log(f"stop-by reached: cancelled queued shards {pending or 'none'}; running shards end at their limit")
            break
        procs["tunnel"].ensure()
        procs["probe-direct"].ensure()
        procs["probe-laptop"].ensure()
        for jid in shard_jobs:
            st = live.get(jid, ("GONE", ""))[0]
            if st == "RUNNING" and stop_epoch and jid not in timed:
                # Before the relay starts (the job's gate waits for it), so run-study.sbatch reads the
                # new end time: the job ends at --stop-by and stops launching trials before that.
                start = time.time() - elapsed_s(live[jid][2])
                left = stop_epoch - start
                if stop_epoch - time.time() < (a.stop_margin_min + 15) * 60:
                    ssh(a.i3, f"scancel {jid}", log=log)
                    log(f"shard job {jid} started too close to --stop-by; cancelled before any trial")
                else:
                    u = ssh(a.i3, f"scontrol update JobId={jid} TimeLimit={hms(left)}", log=log)
                    if u.returncode != 0:
                        log(f"WARNING: could not shorten shard job {jid} ({u.stderr.strip()}); cancelling it so "
                            f"it cannot outlast --stop-by")
                        ssh(a.i3, f"scancel {jid}", log=log)
                    else:
                        log(f"shard job {jid} running on {live[jid][1]}: time limit set to {hms(left)} (ends at --stop-by)")
                timed.add(jid)
                state["timed"] = sorted(timed)
                save()
                continue
            if st == "RUNNING":
                procs.setdefault(f"relay-{jid}", Proc(f"relay-{jid}", [
                    sys.executable, "-I", mux, "laptop", "127.0.0.1", str(a.port), "ssh", *SSH_OPTS, a.i3,
                    f"srun --jobid={jid} --overlap -u -n1 /usr/bin/python3.11 -I "
                    f"{a.loe_repo}/tools/relay/stdio_mux.py node {a.port}"], folder, log,
                    env={"STDIO_MUX_METER": os.path.join(folder, f"meter-{jid}.jsonl")})).ensure()
                procs.setdefault(f"probe-relay-{jid}", Proc(f"probe-relay-{jid}", [
                    "ssh", *SSH_OPTS, a.i3, f"srun --jobid={jid} --overlap -n1 /usr/bin/python3.11 -I "
                    f"{a.loe_repo}/tools/relay/latency_probe.py http://127.0.0.1:{a.port}/v1/models 30 "
                    f"$SCRATCHDIR/loe/runs/{a.study}/probe-relay-{jid}.jsonl"], folder, log)).ensure()
            elif st == "GONE" and jid not in finished:
                finished.add(jid)
                state["finished"] = sorted(finished)
                save()
                for name in (f"relay-{jid}", f"probe-relay-{jid}"):
                    if name in procs:
                        procs.pop(name).stop()
                s = ssh(a.i3, f"tail -4 $SCRATCHDIR/loe/receipts/study-{jid}/summary.txt 2>/dev/null; "
                              f"sacct -j {jid} -X -n -o State,Elapsed", log=log)
                log(f"shard job {jid} ended: {' | '.join(s.stdout.split(chr(10)))}")
        if time.time() - last_status > 900:
            last_status = time.time()
            done = ssh(a.i3, f"ls $SCRATCHDIR/loe/runs/{a.study}/*.done 2>/dev/null | wc -l", log=log).stdout.strip()
            log(f"status: blocks done {done}; shards {dict((j, live.get(j, ('GONE',))[0]) for j in shard_jobs)}; "
                f"restarts {dict((n, p.starts - 1) for n, p in procs.items() if p.starts > 1)}")
        if len(finished) == len(shard_jobs):
            break
        if not ssh(a.aip, f"squeue -j {sj} -h -o %T", log=log).stdout.strip():
            log(f"WARNING: serve job {sj} has ended while shards are still running; their requests will fail")
        time.sleep(20)

    # --- finish ---------------------------------------------------------------------------------
    ssh(a.aip, f"touch {a.guide_dir}/logs/run_{sj}/STOP", log=log)
    log(f"asked serve job {sj} to stop")
    for p in procs.values():
        p.stop()
    done = ssh(a.i3, f"ls $SCRATCHDIR/loe/runs/{a.study}/*.done 2>/dev/null | wc -l; "
                     f"ls $SCRATCHDIR/loe/runs/{a.study}/failed $SCRATCHDIR/loe/runs/{a.study}/quota-halt 2>/dev/null",
               log=log).stdout.split()
    log(f"blocks done: {done[0]} of {nblocks}; flags: {done[1:] or 'none'}. "
        f"If fewer than {nblocks} are done and no flag is set, rerun without --resume to submit the rest "
        f"(finished blocks are skipped).")
    state["complete"] = True
    save()


if __name__ == "__main__":
    main()

# How to run a study with the model served on Isambard-AI

Harbor stays where every other study runs (milan on Isambard 3, x86, rootless Docker). Only the
model moves: vLLM on Isambard-AI GH200 nodes. Isambard 3 has no network route to Isambard-AI
(tested 2026-12-18), so an always-on device with logins to both carries the traffic:

    milan node: HRR proxy -> 127.0.0.1:18000 (tools/relay/stdio_mux.py node, a job step)
      <- ssh to the Isambard 3 login node ->
    device: stdio_mux.py laptop -> 127.0.0.1:18000 -> ssh -L to <vLLM node>:8000 on Isambard-AI

No keys are added and nothing changes on either system. `tools/relay/overnight.py` does the whole
run from the device.

## What the study needs

- A model card in the study folder (`<provider>/<name>.json`) with `endpoints:
  ["http://127.0.0.1:18000/v1/chat/completions"]` and `key_env: []`. Keep `upstream_model`,
  `variants` and `request` as the card being compared, and serve vLLM under that `upstream_model`
  name, so OpenCode's config and every request's `model` field are unchanged.
- `key-file.txt` naming an empty mode-600 file in `$SCRATCHDIR/.secrets/` (`loe-no-key.env`), so no
  other key is loaded.
- Jobs go through `slurm/run-study-relay.sbatch`: it waits for the relay, then runs
  `slurm/run-study.sbatch` unchanged.

## Set up the device (once)

Any machine you own that stays on and online all night: Mac, Linux, a Raspberry Pi, or Windows
with WSL. It needs Python 3.8+ and OpenSSH, nothing else.

1. Install Clifton and log in as the Isambard docs describe, then check both logins:
   `ssh b36cb.macs3.isambard hostname` and `ssh b6ds.aip2.isambard hostname`. If your key has a
   passphrase, `ssh-add` it first (the launcher never prompts).
2. Copy `tools/relay/` from this repository to the device (a clone, or
   `scp -r tools/relay <device>:`). The device needs only these files.
3. Check everything without submitting anything:

       python3 relay/overnight.py --study <study> --shards 4 --check

## Run

1. `clifton auth` on the device just before you start: certificates last 12 hours, and the launcher
   refuses to start with less than `--min-cert-hours` (default 9) left.
2. In `tmux` (or `screen`), so closing the terminal does not stop it:

       python3 relay/overnight.py --study <study> --shards 4

   It submits the serve job, waits for vLLM, opens the tunnel, submits one shard per free milan node
   (or `--nodelist a,b,c,d`), attaches a relay and a latency probe to each shard as it starts,
   restarts any that drop, and stops the serve job when the last shard ends. Everything is logged
   to `overnight-logs/<study>-<time>/overnight.log`.
3. If the device restarts, rerun with `--resume overnight-logs/<study>-<time>`: it reattaches to
   the running jobs and submits nothing. Ctrl-C stops only the device's processes; jobs keep
   running.

Keep the device awake: the launcher runs `caffeinate -i -s` on macOS (keep it on mains power with the
lid open); on Linux, turn off suspend.

If the device has to go offline at a fixed time, add `--stop-by HH:MM`: shard time limits end then,
trials stop launching `--stop-margin-min` (default 90) minutes before, queued shards are cancelled and
vLLM is stopped. Unfinished blocks resume on another night. `--check` reports how many milan nodes have
room for a shard now: with fewer than `--shards`, shards run one after another and the night is longer.

## What is recorded

- Per-request timing on the device: `meter-<job>.jsonl` in the logs folder, written by the relay as
  traffic passes (read-only): first byte, first token, last token, vLLM's usage and tokens per second.
  Set beside HRR's ledger on milan, it separates the model's speed from the Isambard 3 leg.
- Latency per leg, one request every 30 s on a new connection: inside Isambard-AI (`probe-direct`),
  device to Isambard-AI (`probe-laptop.jsonl` in the logs folder), milan through the device
  (`probe-relay`). Device to Isambard 3 is `probe-relay` minus `probe-laptop`.
- The relay's added time: `probe-relay-<job>.jsonl` (in `runs/<study>/` on Isambard 3) and
  `probe-direct-<serve job>.jsonl` (in `~/loe-relay/` on Isambard-AI), one request every 30 s on a
  new connection. Subtract the difference from time-to-first-chunk only in a separate, labelled
  column; never replace the raw figures.
- The LOE and guide commits, and the served model names, in `state.json` of the logs folder.

## Seen so far

- 2026-12-18, `pilot-aip-relay` (job 97057, serve job 9582067): canary and log-summary both
  passed. The relay added about 84 ms per new connection (85 ms through it, 1 ms direct). Decode
  was about 51 tok/s per stream, against 95–112 on OpenCode Go.
- vLLM waited 55 minutes for two GH200 nodes, longer than a shard's relay wait at the time: the
  launcher submits the serve job first and the shards only once vLLM answers.

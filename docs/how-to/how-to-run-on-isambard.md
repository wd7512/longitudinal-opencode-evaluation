# How to run on Isambard

Every job in this study runs the same way: from a clean checkout of this repository at a
recorded commit, on the same kind of node, with the same tools, started by a script in
`slurm/`. Nothing is typed by hand on the cluster except `git pull` and `sbatch`. A job that
cannot meet the fixed setup refuses to start rather than adapting.

This page is the cluster reference. For the processes that use it, see
[how-to-add-a-task-and-run-it.md](how-to-add-a-task-and-run-it.md) and
[how-to-qualify-an-hrr-release.md](how-to-qualify-an-hrr-release.md).

## Fixed setup

All values live in `slurm/env.sh`. Change them only in a commit, and add a line to the
change log at the end of this page.

| Item | Value | Why |
| --- | --- | --- |
| System | Isambard 3 MACS (`b36cb.macs3.isambard`) | x86_64 nodes; the task images are amd64. The main Isambard 3 `grace` partition is aarch64. |
| Partition | `milan`, 64 CPUs and 160 GB on one node (machine checks: 96 GB) | AMD EPYC 7713. milan refuses whole-node jobs (about 128 CPUs per job at most) but has the most free nodes. Other users' jobs may share the node. |
| uv | 0.12.13 static build at `$SCRATCHDIR/tools/`, tarball sha256 checked | Same Python resolver on every job. |
| Python | uv-managed only (`UV_PYTHON_PREFERENCE=only-managed`) | Ignores the node's system Python. |
| Docker | rootless 29.9.3, Compose 2.39.4, `overlay2` | Started by HRR's `scripts/slurm/docker-engine.sh`; no fallback to another engine or driver. |
| HRR | the commit in `inputs/hrr-ref.txt` | `HRR_REF` overrides it only to qualify a new HRR commit (below). |
| Arms | the four commits in `inputs/releases.toml` | |

Docker data, job work folders and HRR run folders are on node-local `/tmp` (ext4) while a job
runs, and deleted at job end. Scratch is Lustre: it is used only for things that outlive a job
(see "Known problems" for why run folders cannot live there during a run).

## Layout on scratch

```
$SCRATCHDIR/loe/
  repo/                  clone of this repository; never edited on the cluster
  receipts/              one folder per job: summary.txt and a log per stage;
                         slurm-<job name>-<job>.out is Slurm's own output
  image-cache/           docker save archives of the arm and task images
  runs/<study>/          study state: runs/ (HRR run folders, copied from /tmp after each block),
                         block-NN.run-id (resumable), block-NN.done, aborted/, quota-halt
  runs/canary-<job>/     run folders of canary jobs
  evidence/<study>/      evidence bundles, one folder per block
$SCRATCHDIR/.secrets/loe-opencode-go.env   OPENCODE_GO_API_KEY=..., mode 600, never copied
```

`runs/` and `evidence/` here are scratch folders, not this repository: evidence is copied into
the repository and committed; run folders never are.

## One-time setup

```sh
ssh b36cb.macs3.isambard
git clone https://github.com/wd7512/longitudinal-opencode-evaluation $SCRATCHDIR/loe/repo
```

## Every job

1. Commit and push the change locally (inputs, scripts or this page).
2. On the cluster:

   ```sh
   cd $SCRATCHDIR/loe/repo && git pull --ff-only && sbatch slurm/JOB.sbatch
   ```

3. Wait for it (`squeue -u $USER`), then read
   `$SCRATCHDIR/loe/receipts/<kind>-<job>/summary.txt`. It records the study commit, node, tool
   versions, HRR commit, engine, one `stage=exit code` line per step, `overall=` and
   `work_removed=1` (or a warning if the node's `/tmp` folder could not be fully removed). For
   errors before the receipt exists, read `receipts/slurm-<job name>-<job>.out`.
4. A job passed only if its receipt says so. Do not infer success from a log.

`slurm/common.sh` refuses the job if the checkout has uncommitted changes, the node,
partition, CPU count or memory differs, the uv checksum or version differs, or the engine started with another
driver.
Every job asks for 64 CPUs and 160 GB, except machine checks, which ask for 64 CPUs and 96 GB
(2026-12-03). At 32 CPUs, algotune-optimize-matrix-sqrt's oracle failed twice with three other tasks
running and passed alone (checks 92829, 92852, 92903): its speedup check is sensitive to CPU
contention, and a block runs four trials of one task at once. 160 GB is a block's worst case with a margin: four trials of an 8 GB task, each
killed by HRR's watchdog at 4× (128 GB), plus about 10 GB for Docker and HRR, so the watchdog acts
before Slurm's out-of-memory killer. The measured peak over 17 wave-1 blocks was 73 GB (job 92493).
The earlier 240 GB fitted only an otherwise empty node, and on a busy `milan` a check queued for
10 hours; oracle and do-nothing trials need far less. The CPU count is the same for every job
because HRR refuses a study run whose machine check saw a different CPU count, and because
containers are not CPU-capped here: tasks see the job's CPUs (`nproc`, `make -j`). Until
2026-12-03 jobs asked for 128 CPUs and 240 GB; wave-1 blocks run at 128 are not mixed with ones at 64.

## Jobs

| Script | Purpose | Key |
| --- | --- | --- |
| `slurm/hrr-dev-tests.sbatch` | Qualify an HRR commit on this host: `uv sync --locked` and the gate. End-to-end tests need a Docker bridge (HRR #267) and are qualified by HRR's CI. | none |
| `slurm/build-arms.sbatch` | `hrr build-harness --arch amd64` for every arm into `receipts/.../harness-manifest.toml`; fills the image cache | none |
| `slurm/check-machine.sbatch` | `hrr check-machine --with-do-nothing` on `inputs/jobs/machine-check.yaml`: the pilot task and `nginx-request-logging` (fixed port 8080) at concurrency 4. Pass: oracle 1.0, do-nothing 0.0, port 8080 reported for nginx, `listen_ports == []` for the pilot task. | none |
| `slurm/canary.sbatch` | One `hrr run` per job file in `inputs/jobs/canary/` (one per version): the say-hello canary, then one pilot-task trial. `scripts/audit_canary.py` writes `audit-<version>.txt`: every request sent effort `high`, every response has a finish reason and usage, tool calls were made, the canary scored 1.0. Passes only if every run and audit does. Needs `inputs/machine-check.json` and `inputs/harness-manifest.toml` committed. The run folder stays on scratch in `runs/`. | yes |
| `slurm/run-study.sbatch` | `LOE_STUDY=<name>`: runs or resumes every `block-NN.yaml` in `inputs/studies/<name>/`, in order, one `hrr run` each, with `--stop-launching-at` `LOE_STOP_MARGIN_MIN` (default 30) minutes before the allocation ends. State on scratch in `runs/<name>/`; bundles in `evidence/<name>/<block>/`. `overall=2` without `quota_halt=1`: submit again to resume. `quota_halt=1`: stop, tell the owner, never resume or score until they decide. | yes |
| `slurm/repeat-verifier.sbatch` | `LOE_REPEAT_JOB=<file in inputs/repeat-verifier/>`: re-runs one task's verifier many times, each in a fresh no-network container, on the reference solution and on saved trial patches (read from run folders on scratch), to tell a flaky test from a real failure. Writes `results.tsv` and a per-patch tally in `summary.txt`. No model requests. | none |
| `slurm/clean-node.sbatch` | Removes `/tmp/loe-*` folders that earlier jobs left on one node, deleting through the rootlesskit user namespace. Submit with `sbatch --nodelist=<node> slurm/clean-node.sbatch`. Pass: `overall=0`, `leftover_after=0`. | none |
| `slurm/probe-network.sbatch` | Probes container networking on one node: the pinned engine (host network) and rootless Docker with its default bridge. Tests internet, host services via `10.0.2.2` and the node IP, `--network none`, and nftables in a NET_ADMIN container. No key, no tasks. | none |
| `slurm/probe-relay.sbatch` | Probes proxy-only networking on the pinned engine: a `--network none` relay container forwards `10.0.2.2:8766` to a host Unix socket, and a task container joins its namespace. Tests that the task container reaches the proxy and nothing else. No key, no tasks. | none |

## Choosing a partition

`HRR_REF=<commit> slurm/probe-partitions.sh` (on the login node, from the repo) tests every
partition: whether Slurm accepts a whole-node job and when it would start, and a small job
that records the CPU, memory and `/tmp`, then runs HRR's `probe-host.sbatch` with the pinned
engine settings. Results are in `receipts/probe-<time>/`. Pick the partition from these and
record it in `slurm/env.sh` and the change log.

Copy a build's `harness-manifest.toml` into `inputs/` and commit it before any run uses it.

Writing a study and its block files: see
[how-to-add-a-task-and-run-it.md](how-to-add-a-task-and-run-it.md).

## Choosing a job layout

What decides how long a study takes to finish is mostly how long its jobs wait in the queue,
not how long the trials run. One block of one release takes about 12 minutes on average, so a
100-block single-release study is about 20 hours of trials. Two limits shape every layout:

- **One HRR run per node.** Every `hrr run` binds the model proxy on port 8766 (the block's
  `proxy.port`). Two study jobs on the same node at the same time clash.
- **No whole nodes on milan.** A job gets at most about 128 CPUs, and in practice whatever
  memory is free. A milan node has 256 GB.

| Layout | How | Start to finish | Use it when | Watch out for |
| --- | --- | --- | --- | --- |
| **One job, blocks in sequence** | `sbatch --mem=<mem-mb> slurm/run-study.sbatch`, plus one `--dependency=afterany` follow-on job | One queue wait, then about 20 h per 100 single-release blocks (fits milan's 24 h limit). Multi-release blocks run their releases together, so they take about as long as one release. | There's no deadline, or the cluster is busy: one wait is better than several. | It runs only one trial at a time. |
| **Shards on named nodes** (`LOE_SHARD=k/n`, `--nodelist`) | One job per shard, each on its own node. Chain a shard onto a node you already hold with `--dependency=afterany:<job>` on the same `--nodelist`. | About 20 h / n, **but only if every named node frees up**. A shard waits for *its* node even while others sit idle. | You have just seen n free nodes and can submit at once. | 2026-12-15: shards 0 of `deepseek-1214-oc-2.4.3` and 0–1 of `ember-2.4.3-repeat` were estimated to start 12–20 h after the others finished, while three of our nodes sat idle. If a shard has not started within an hour, check `sinfo -p milan -N` and move it to a free node. Never resubmit a shard with a different k/n. |
| **Shards on any node** (`LOE_SHARD=k/n`, `--exclude` only) | Not safe yet. | Fastest start. | Not yet. | Slurm can put two shards on one node, where their proxies clash on 8766. It becomes safe once each shard uses its own port (below). |
| **Lanes in one job** (not built) | One job with about 160 GB and 4 lanes. Each lane keeps running the next unstarted block, with its own proxy port (8766 + lane). | One queue wait, then about 20 h / 4 ≈ 5–6 h for 100 single-release blocks. | **The default once built**, for single-release studies on a deadline. | Needs `make_blocks.py` to write a port per lane, or the run script to choose one, and `run-study.sbatch` to run lanes. Each lane needs its own `/tmp/loe-runs` folder. The waves already ran 4 trials at once within 160 GB. |

**Do not** run a single-release study as n shards on named nodes just to save time. If you
have a deadline and lanes aren't built yet, submit the shards, check them an hour later, and
move any shard that hasn't started onto whichever node is free.

## Known problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| A canary or trial fails with `Cannot change ownership to uid …: Operation not permitted` (often OpenCode's ripgrep download) | The run folder was on Lustre scratch. Trial containers mount their log folders from it, and Lustre refuses a chown to a rootless-mapped uid. | Run folders must be on node-local `/tmp` while a job runs (`run-study.sbatch` and `canary.sbatch` do this). Aborted study job 91211. |
| A trial ends with `oom_source=watchdog` and no reward | HRR's memory watchdog killed it above the kill multiplier times the task's declared memory. | Expected behaviour, recorded as a failed trial. Studies kill at 4× and warn at 1× (spec v0.2 change 10). |
| HRR refuses: `task(s) are not included in the machine check` | `inputs/machine-check.json` does not list a task the job runs. | Add the task to `inputs/jobs/machine-check.yaml` (keeping the others), rerun the machine check, commit the new JSON. |
| HRR refuses concurrency above 1 | Host-network Docker; the job does not declare `host_ports: none`. | Declare it only for tasks whose machine check shows `listen_ports: []`; otherwise use concurrency 1. |
| `cannot remove … Permission denied` in the Slurm output | Files written by containers are owned by mapped subuids; only rootlesskit can delete them. | Fixed 2026-12-02 (cleanup used the wrong rootlesskit path). If a receipt has a `warning: … left on <node>` line, run `slurm/clean-node.sbatch` on that node. |
| A job dies within seconds with no receipt | Usually submitted from the wrong folder: jobs must be submitted from `$LOE_REPO`. | `cd $SCRATCHDIR/loe/repo` first; read `receipts/slurm-*.out`. |

## Qualifying a new HRR release

See [how-to-qualify-an-hrr-release.md](how-to-qualify-an-hrr-release.md).

## Change log

- 2026-12-01: first version. genoa, uv 0.12.13, Docker 29.9.3, Compose 2.39.4, overlay2.
- 2026-12-01: partition genoa → milan before any job ran. genoa has 2 nodes, one drained and one busy.
- 2026-12-01: milan at 128 CPUs and 240 GB, not whole-node. Probe (`receipts/probe-20261201*`): every AMD partition passed the engine checks; milan refuses `--exclusive`; genoa's one usable node was busy until 2 Dec.
- 2026-12-01: end-to-end tests dropped from `hrr-dev-tests.sbatch`: 45 of 49 need a Docker bridge (HRR #267).
- 2026-12-01: job files need `limits: {}`. `build-arms.sbatch` overwrites each image's cache archive, because builds are not byte-reproducible (digests differed between two builds of the same commits). Cleanup removes rootless Docker data through rootlesskit.
- 2026-12-02: the canary runs one job file per version (`inputs/jobs/canary/`) and audits each run's requests into the receipt. The key file is `$SCRATCHDIR/.secrets/loe-opencode-go.env`.
- 2026-12-02: releases are qualified on the release branch head, not on dev; the steps now list each job's pass condition and where its receipt goes.
- 2026-12-02: added `slurm/run-study.sbatch` (blocks in order, resumable across allocations, stops on a quota halt) and `scripts/make_blocks.py` (seeded block job files).
- 2026-12-02: `make_blocks.py` can read task sources from the private task repo's pins (`pins_repo`, `pins_commit`); jobs still clone the public source named in the pin, since the nodes hold no GitHub credentials.
- 2026-12-02: `run-study.sbatch` runs hrr on node-local `/tmp` and copies run folders to and from scratch: on Lustre, an agent's `tar` extraction fails (chown to a mapped subuid is refused), which aborted study job 91211. Cleanup now finds rootlesskit at `docker-rootless-extras/` (the old path skipped it, leaving subuid-owned files in `/tmp` on compute nodes) and records `work_removed=1` or a warning; run folders are copied through the rootlesskit user namespace.
- 2026-12-02: guides split: this page is the cluster reference; adding a task and running it, and qualifying an HRR release, have their own guides (index: `docs/how-to/README.md`). Fixed the key path in the layout and added the scratch `runs/` and `evidence/` folders and a known-problems table.
- 2026-12-02: added `slurm/clean-node.sbatch` to remove `/tmp/loe-*` folders left by jobs that ran before the cleanup fix (milan nodes x3002c0s20b1m0, x3002c0s20b2m0, x3002c0s22b4m0).
- 2026-12-02: added `slurm/probe-network.sbatch` to find out whether tasks that declare no network can be enforced on the cluster (bridge network, nftables).
- 2026-12-02: `probe-network` (job 91271) found no iptables nat table and no nftables in the user namespace, so no bridge network or egress filter is possible; added `slurm/probe-relay.sbatch` to test proxy-only networking through a relay namespace instead.
- 2026-12-02: machine checks now cover one wave at a time from the task repository (all sources vendored there): `inputs/jobs/machine-check/tasks-b7da4b5-c4.yaml` is wave 1. The per-source jobs with `tasks.network: public` are removed; HRR no longer has that option.
- 2026-12-02: `probe-relay` (job 91286) passed every test: a task container sharing a `--network none` relay container's namespace reaches the proxy at `10.0.2.2:8766` and nothing else (no internet, DNS, other host ports or node IP), also as a non-root user, and two namespaces can listen on the same port. The script's final `wait` hung on the stand-in servers; it now waits only for its own container.
- 2026-12-02: `check-machine.sbatch` takes `LOE_MC_JOB` (a job file under `inputs/jobs/`); machine checks for the 50-task panel are one job file per task source and concurrency in `inputs/jobs/machine-check/`, with output in `inputs/machine-check/`. HRR accepts a run only against a machine check of the same task source and commit, at no lower concurrency.
- 2026-12-02: HRR 0.1.7 qualified (receipts `hrr-tests-91708`, `build-arms-91709`, `check-machine-91710`, `check-machine-91711`, `canary-91810`); the canary is the first real agent traffic through the proxy-only relay, and passed for all four versions. `run-study.sbatch` now writes `runs/<study>/failed` when a block fails and refuses to start while it exists, so a chain of study jobs queued with `--dependency=afterany` stops at the first failure. The study now uses HRR `v0.1.7` (tag tree identical to the tested commit b584eda).
- 2026-12-02: wave 1 (study-91932) cancelled in block 2: OpenCode 1.0.223 stopped at an `external_directory` permission prompt, which HRR 0.1.7 leaves at 1.0.x's default `ask`. Fix in HRR PR #283; `inputs/studies/check-legacy-permission/` runs three 1.0.223 trials on the same task against the fix commit.
- 2026-12-02: HRR 0.1.8 qualified on 540f823 (tests 92475, builds 92476, machine checks 92477/92478, canary 92479) and tagged `v0.1.8` (main 25f8bdc, same tree). Wave 1 restarted from block 1; the 0.1.7 run state is kept on scratch as `runs/wave-1-aborted-91932`.
- 2026-12-03: `run-study.sbatch` keeps run folders at the fixed node-local path `/tmp/loe-runs/<study>` (not `/tmp/loe-study-<job>/runs`), because Harbor records the absolute job folder and a block resumed in a later job wrote its re-run trials to the old, deleted path (wave-1 block 02-08 in study-92670 lost four re-run trials). A quota halt is now read from the run's latest `halt` event, so a resumed run is not halted again by the quota error of an earlier pass. `loe_copy_runs` makes the scratch copy writable first, so read-only files no longer make every copy report incomplete. Run folders are copied to scratch whole and swapped in, so the scratch copy mirrors the node (a trial HRR set aside no longer also stays in harbor-job). Checked by `inputs/studies/check-resume/`.
- 2026-12-05: `repeat-verifier.sbatch` added, to check whether httpx-streaming-json-iteration's `test_aiter_json_invalid_closes_response[trio]` is flaky (`inputs/repeat-verifier/httpx-aiter-json.sh`).
- 2026-12-09: a study folder may hold `hrr-ref.txt` (its own HRR ref) and `key-file.txt` (the name of its key file in `$SCRATCHDIR/.secrets/`); `make_blocks.py` takes optional `arms` (a subset of the releases), an optional `variant`, and `[tasks.pin_commits]` (one task at another task-repository commit). First used by `inputs/studies/ember-2.4.3/` (Muse Ember 1.1 on OpenRouter, 2.4.3 only).
- 2026-12-09: a study folder may hold `mem-mb.txt` (its job memory, checked by the preflight instead of `LOE_MEM_MB`; submit with the same `--mem`). `ember-2.4.3` uses 49152 (48 GB): with one release a block runs one trial at a time, whose worst case is an 8 GB task killed at 4x (32 GB) plus about 10 GB for Docker and HRR; 160 GB was not free on any milan node.
- 2026-12-09: `run-study.sbatch` treats hrr exit 3 (finished with a slot that has no valid trial) as a failure: it writes `failed` and stops the chain. It used to mark the block done, so a chain could carry on producing blocks with nothing usable (ember-2.4.3 job 95397, where OpenRouter's upstream 429s made every attempt invalid).
- 2026-12-09: `build-arms.sbatch` takes `LOE_BUILD_COMMIT` to build one release only. A full rebuild overwrites every cached image with a new digest (builds are not byte-reproducible), which would make queued jobs of a running study fail `arms_pinned`. `releases.toml` entries may carry `extra = true` (OpenCode 2.5.1, released 2026-12-09); `make_blocks.py` leaves them out unless a study lists them in `arms`. Study `oc-2.5.1`: 2.5.1 alone on the dashboard's 20 tasks.
- 2026-12-10: `run-study.sbatch` asks for 24 hours (milan's maximum), not 8. On 2026-12-10 both studies lost their milan node at the 8-hour handover (jobs 95401, 95408) and the next start was estimated about 20 hours later. A 100-block single-release study takes about 21 hours, so one job now usually covers it. Queue a follow-on job (`--dependency=afterany`) at launch anyway.
- 2026-12-10: a study folder may hold `partition.txt`, overriding `LOE_PARTITION` (submit with the same `-p`). `ember-2.4.3` moved to `ampere` (probe 95441 matched milan's) because milan had no free node for about 20 hours.
  Result (job 93581): not flaky. 30 runs each: the reference solution and two passing patches scored 1 every time; three failing patches failed that test every time. The httpx failures are real; the warning points to an inner async generator left for the garbage collector on invalid JSON (not yet checked in the patches).
- 2026-12-11: HRR 0.1.11 qualified on 1de10c5 (tests 95665, canary 95666) and tagged `v0.1.11` (main a64e3ec, same tree). No image rebuild or new machine checks: 0.1.10..0.1.11 changes only how OpenCode is configured and launched at run time, not the builds. Study `ember-releases` restarted on it. A study pinned to a pull-request commit breaks when that PR is squash-merged and its branch deleted (job 95656): pin studies to release tags.
- 2026-12-12: `run-study.sbatch` treats HRR exit 3 (finished; some slot without a valid trial, or a valid trial unmeasured) as complete, as the run guide already said, and records `<block>-incomplete_or_unmeasured=1`. Before, it wrote `failed` and stopped the chain (ember-releases block 03-08, job 95667: a Muse Ember stall left one request in each of three trials without usage).
- 2026-12-14: `run-study.sbatch` takes `LOE_SHARD=k/n` to split one study's blocks over n jobs on n nodes (block positions k modulo n). Each shard runs in `/tmp/loe-runs/<study>-s<k>of<n>` and copies in only its own blocks' run folders, so shards never overwrite each other's copies on scratch. A shard must always be resubmitted with the same k/n. The `failed` and `quota-halt` markers stay study-wide: one shard's failure stops the others' next submissions, not their running jobs. First used by `meta-ember-2x` (Muse Ember 1.1 on Meta's own API, card in the study folder).
- 2026-12-14: `make_blocks.py` takes an optional `machine_check = "<file>"` in `study.toml`, to use only that check (existing studies regenerate byte-identical). For a study on another partition: a check only matches a host with the same profile, node memory included. First used by `wave3-probe` on genoa; its check job is submitted with `LOE_STUDY=wave3-probe` so the study's `partition.txt` applies.
- 2026-12-16: added "Choosing a job layout". A study's time to finish is mostly queue time, and shards tied to named nodes waited on those nodes while others sat idle (`deepseek-1214-oc-2.4.3`, `ember-2.4.3-repeat`). Lanes in one job (a proxy port per lane) are the planned default for single-release studies on a deadline. `slurm/common.sh` now fetches an HRR ref by id when a plain clone lacks it (a commit on a merged PR's deleted branch, such as 182d8e3 for `ember-2.4.3-repeat`).

# How to run on Isambard

Every job in this study runs the same way: from a clean checkout of this repository at a
recorded commit, on the same kind of node, with the same tools, started by a script in
`slurm/`. Nothing is typed by hand on the cluster except `git pull` and `sbatch`. A job that
cannot meet the fixed setup refuses to start rather than adapting.

## Fixed setup

All values live in `slurm/env.sh`. Change them only in a commit, and add a line to the
change log at the end of this page.

| Item | Value | Why |
| --- | --- | --- |
| System | Isambard 3 MACS (`b36cb.macs3.isambard`) | x86_64 nodes; the task images are amd64. The main Isambard 3 `grace` partition is aarch64. |
| Partition | `milan`, 128 CPUs and 240 GB on one node | AMD EPYC 7713. milan refuses whole-node jobs (about 128 CPUs per job at most) but has the most free nodes. Other users' jobs may share the node. |
| uv | 0.12.13 static build at `$SCRATCHDIR/tools/`, tarball sha256 checked | Same Python resolver on every job. |
| Python | uv-managed only (`UV_PYTHON_PREFERENCE=only-managed`) | Ignores the node's system Python. |
| Docker | rootless 29.9.3, Compose 2.39.4, `overlay2` | Started by HRR's `scripts/slurm/docker-engine.sh`; no fallback to another engine or driver. |
| HRR | the commit in `inputs/hrr-ref.txt` | `HRR_REF` overrides it only to qualify a new HRR commit (below). |
| Arms | the four commits in `inputs/releases.toml` | |

Docker data and job work folders are on node-local `/tmp` and deleted at job end.

## Layout on scratch

```
$SCRATCHDIR/loe/
  repo/          clone of this repository; never edited on the cluster
  receipts/      one folder per job: summary.txt and a log per stage
  image-cache/   docker save archives reused by later jobs
$SCRATCHDIR/.secrets/opencode-go.env   OPENCODE_GO_API_KEY=..., mode 600, never copied
```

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

3. Read `$SCRATCHDIR/loe/receipts/<kind>-<job>/summary.txt` (Slurm's own output, for errors
   before the receipt exists, is `receipts/slurm-<job name>-<job>.out`). It records the study commit,
   node, tool versions, HRR commit, engine and one `stage=exit code` line per step.

`slurm/common.sh` refuses the job if the checkout has uncommitted changes, the node,
partition, CPU count or memory differs, the uv checksum or version differs, or the engine started with another
driver.

## Jobs

| Script | Purpose | Key |
| --- | --- | --- |
| `slurm/hrr-dev-tests.sbatch` | Qualify an HRR commit on this host: `uv sync --locked` and the gate. End-to-end tests need a Docker bridge (HRR #267) and are qualified by HRR's CI. | none |
| `slurm/build-arms.sbatch` | `hrr build-harness --arch amd64` for every arm into `receipts/.../harness-manifest.toml`; fills the image cache | none |
| `slurm/check-machine.sbatch` | `hrr check-machine --with-do-nothing` on `inputs/jobs/machine-check.yaml`: the pilot task and `nginx-request-logging` (fixed port 8080) at concurrency 4. Pass: oracle 1.0, do-nothing 0.0, port 8080 reported for nginx, `listen_ports == []` for the pilot task. | none |
| `slurm/canary.sbatch` | One `hrr run` per job file in `inputs/jobs/canary/` (one per version): the say-hello canary, then one pilot-task trial. `scripts/audit_canary.py` writes `audit-<version>.txt`: every request sent effort `high`, every response has a finish reason and usage, tool calls were made, the canary scored 1.0. Passes only if every run and audit does. Needs `inputs/machine-check.json` and `inputs/harness-manifest.toml` committed. The run folder stays on scratch in `runs/`. | yes |
| `slurm/run-study.sbatch` | `LOE_STUDY=<name>`: runs or resumes every `block-NN.yaml` in `inputs/studies/<name>/`, in order, one `hrr run` each, with `--stop-launching-at` `LOE_STOP_MARGIN_MIN` (default 30) minutes before the allocation ends. State on scratch in `runs/<name>/`; bundles in `evidence/<name>/<block>/`. `overall=2` without `quota_halt=1`: submit again to resume. `quota_halt=1`: stop, tell the owner, never resume or score until they decide. | yes |

## Choosing a partition

`HRR_REF=<commit> slurm/probe-partitions.sh` (on the login node, from the repo) tests every
partition: whether Slurm accepts a whole-node job and when it would start, and a small job
that records the CPU, memory and `/tmp`, then runs HRR's `probe-host.sbatch` with the pinned
engine settings. Results are in `receipts/probe-<time>/`. Pick the partition from these and
record it in `slurm/env.sh` and the change log.

Copy a build's `harness-manifest.toml` into `inputs/` and commit it before any run uses it.

## Making a study's block job files

1. Write `inputs/studies/<name>/study.toml`: `name`, `seed`, `repetitions`, `concurrency`,
   `model`, `variant`, `[tasks]` (`url`, `commit`, `include`, `images`, and `host_ports = "none"`
   when concurrency is above 1, which needs every task's machine-check `listen_ports == []`),
   optional `[limits]`.
2. `python scripts/make_blocks.py inputs/studies/<name>/study.toml` (Python 3.11+). It writes one
   `block-NN.yaml` per repetition with every arm, arm order shuffled per block by `seed`, and
   `order.txt`. The same study file always gives the same bytes.
3. Commit the study folder before submitting `slurm/run-study.sbatch`.

## Qualifying a new HRR release

A release is qualified on the **head commit of its release branch** (`release/X`, cut from
`main` with `dev` merged `--no-ff`), not on `dev`: that is the commit that becomes `main` and is
tagged. Use the full 40-hex SHA of that head as `HRR_REF` for every job below.

1. Tests: `sbatch slurm/hrr-dev-tests.sbatch`. Require `overall=0`.
2. Builds: `sbatch slurm/build-arms.sbatch`. Require `overall=0`; copy the receipt's
   `harness-manifest.toml` to `inputs/` and commit it before the next jobs.
3. Machine check: `sbatch slurm/check-machine.sbatch`. Require `overall=0`, oracle 1.0 and
   do-nothing 0.0 for every task; commit the receipt's `machine-check.json` to `inputs/`.
4. Canary: `sbatch slurm/canary.sbatch`. Require `overall=0` (every `audit-<version>=0`).
5. Commit each receipt's `summary.txt` under `receipts/<job>/` and link them in the release PR.
6. If anything fails, fix it on `dev` by PR, merge `dev` into the release branch again, and
   repeat 1–4 on the new head.
7. After the owner merges and tags, set `inputs/hrr-ref.txt` to the tag and commit, after
   checking the tag resolves to the tested commit (`hrr_commit` in each summary).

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

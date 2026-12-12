# How to add a task and run every version on it

The study grows one task at a time. For each new task: check it may be used, pin it, prove it
works on the study host, then run every OpenCode version on it N times, in blocks. Each block
runs all versions together, so version comparisons stay paired however far apart in time two
tasks are run.

First done for real with `log-summary-date-ranges` (study `pilot-log-summary`, 2026-12-02).
Read [how-to-run-on-isambard.md](how-to-run-on-isambard.md) once before your first job.

## 1. Check the licence

Open the task's source repository and its task folder. Record the task's licence and any
NOTICE terms. Do not pin a task whose licence is unknown or forbids redistribution: the task
repository is public.

## 2. Add the task to the task repository

The task repository is
[`wd7512/longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks)
(public; its README explains the layout).

1. Add the task name to its source's `tasks` list in `sources.toml` (or add a `[[source]]` with
   its url, commit, folder prefix, licence and whether it may be vendored).
2. `python scripts/import_tasks.py import` (Python 3.11+). For a vendored source this copies the
   task folder byte for byte to `<task>/`; for every task it writes the pin `tasks/<task>.toml`
   (source, tree hash, images, declared resources, licence).
3. Commit, push, then `python scripts/import_tasks.py check`: every vendored folder's tree must
   equal the source's. Note the commit: it is the **task commit** the machine check and the
   study use.

A vendored task is cloned from the task repository; a pinned-only task (Harbor Index: no licence
to redistribute) is cloned from its own source with `tasks.git.path`, which needs an HRR release
that has it (HRR #274).

## 3. Machine check on the study host

HRR accepts a run only against a machine check of the **same task source and commit**, at a
concurrency at least the run's. So there is one machine-check job file per source and
concurrency, in `inputs/jobs/machine-check/`, named `<source>-<commit7>-c<concurrency>.yaml`
(examples there). Its output goes to `inputs/machine-check/<same name>.json`.

1. Write the job file: the task source and commit, the new tasks in `include` (for a source that
   keeps tasks in a folder, `path:` under `git:` once HRR supports it, or `tasks/<name>` in
   `include` for the machine check alone), the study's `limits`, and:
   - concurrency 4 with `host_ports: none` for tasks not expected to serve on a port, plus
     `nginx-request-logging` as the control that proves port detection works;
   - concurrency 1 for tasks that serve on a port, so no two share one.
2. Commit, push, and on the cluster:

   ```sh
   cd $SCRATCHDIR/loe/repo && git pull --ff-only
   LOE_MC_JOB=machine-check/<name>.yaml sbatch --time=08:00:00 slurm/check-machine.sbatch
   ```

3. Pass only if the receipt has `overall=0` and, for **every** task in
   `receipts/check-machine-<job>/machine-check.json`, `oracle_reward` is 1.0 and
   `nothing_reward` is 0.0. A task failing either is not used: record why (step 4 below
   records it in its pin) and replace it.
4. Copy that file to `inputs/machine-check/<name>.json` and commit it with the receipt's
   `summary.txt` under `receipts/check-machine-<job>/`. In the task repository, run
   `python scripts/import_tasks.py record <that json> "<study repo> receipts/check-machine-<job>" <study commit>`
   and commit the updated pins.

Concurrency is then chosen per task by `make_blocks.py` from the machine check:

| `listen_ports` for the task | Block concurrency | Blocks take |
| --- | --- | --- |
| `[]` (opens no ports) | the study's (4): all versions at the same time, `host_ports: none` | about one trial's time |
| anything else | 1: versions one after another, in the block's shuffled order | about four trials' time |

The cluster's Docker shares the host network, so two copies of a task that listens on a port
would collide. HRR refuses concurrency above 1 unless the job declares `host_ports: none`.

## 4. Write the study and its blocks

1. Create `inputs/studies/<study>/study.toml`. Example
   ([`pilot-log-summary`](../../inputs/studies/pilot-log-summary/study.toml)):

   ```toml
   name = "pilot-log-summary"
   seed = 20261202                 # any integer; it fixes the version order in every block
   repetitions = 5                 # N: one block per repetition
   concurrency = 4                 # the most a block may use; port tasks get 1 (step 3)
   model = "opencodego/deepseek-v4.1-flash"
   variant = "high"

   [tasks]
   pins_repo = "https://github.com/wd7512/longitudinal-opencode-tasks"
   pins_commit = "<task commit>"
   include = ["<task>", "..."]     # one task, or a whole wave

   [limits]
   memory_warn_multiplier = 1.0    # record use above the task's declared memory
   memory_kill_multiplier = 4.0    # kill a trial only above 4x (spec v0.2 change 10)
   ```

2. Generate the blocks (needs Python 3.11+ and a local clone of the task repository next to this
   one, or `LOE_TASKS_REPO=<path>`):

   ```sh
   python scripts/make_blocks.py inputs/studies/<study>/study.toml
   ```

   With one task it writes `block-01.yaml` … `block-NN.yaml`. With several it writes
   `block-RR-II-<task>.yaml`: repetition first (every task's repetition 1 runs before any
   repetition 2, which spreads time drift evenly), tasks in a seeded order within a repetition.
   Every block has every version in a seeded shuffled order; each block's source, machine check
   and concurrency come from the task's pin and machine check (step 3). It writes `order.txt` and
   prints the order. Running it again must give the same bytes: run it twice and
   check `git status` shows no change after the second run.
3. Create `inputs/studies/<study>/attempts.md` with an empty table (columns: job, study commit,
   result).
4. Commit and push the whole study folder. **Nothing runs from an uncommitted block file.**

## 5. Run the blocks

On the cluster:

```sh
cd $SCRATCHDIR/loe/repo && git pull --ff-only
LOE_STUDY=<study> sbatch slurm/run-study.sbatch
```

A study longer than one allocation can be queued as a chain: each job resumes where the last
stopped, a job with nothing left to run exits at once, and a failed block or a quota halt stops
the rest of the chain (they refuse to start):

```sh
prev=$(LOE_STUDY=<study> sbatch --parsable --time=24:00:00 slurm/run-study.sbatch)
for i in 2 3 4 5 6 7 8; do
  prev=$(LOE_STUDY=<study> sbatch --parsable --time=24:00:00 --dependency=afterany:$prev slurm/run-study.sbatch)
done
```

The job runs the blocks in order, one `hrr run` each. Every run starts with the canary for every
version; a block only scores trials once all canaries pass. Read
`receipts/study-<job>/summary.txt` when it ends:

| Receipt says | Meaning | Do |
| --- | --- | --- |
| `block-NN=0` for every block, `overall=0` | all blocks complete | go to step 6 |
| `block-NN=3` | finished, but some slots lack a valid trial, or a valid trial is unmeasured (a request without usage); the receipt also has `block-NN-incomplete_or_unmeasured=1` | still complete (marked done); report it |
| `overall=2`, no `quota_halt` | the allocation ran out; the current block is resumable | submit the same command again; it resumes |
| `quota_halt=1` | the model quota ran out | **stop**; tell the owner; do not resume or score |
| `overall=1` | a block failed (often a canary) | read `receipts/study-<job>/block-NN.log`; see "Known problems" in the Isambard guide; then delete `runs/<study>/failed` on scratch before resubmitting |

Add a line to `attempts.md` for **every** job, including failed and aborted ones, and commit it.
A failed attempt that launched no study trial is set aside on scratch
(`runs/<study>/aborted/`) and its block starts fresh; say so in `attempts.md`.

## 6. Commit the evidence and audit it

1. Copy each block's folder `$SCRATCHDIR/loe/evidence/<study>/block-NN/` (it holds the bundle in
   `<run-id>/`) to `evidence/<study>/block-NN/` in this repository, unedited (`scp -r`, then
   `diff -r` against the copy). Check each with `hrr verify-evidence evidence/<study>/block-NN/<run-id>`.
   Never copy `runs/`. The bundle builder already refused to write any file containing the key
   or a provider key pattern.
2. Audit every block's requests (effort `high` sent, finish reasons, usage, tool calls, canaries
   at 1.0):

   ```sh
   python scripts/audit_canary.py $SCRATCHDIR/loe/runs/<study>/runs/<run-id> \
       $SCRATCHDIR/loe/evidence/<study>/block-NN/<run-id>
   ```

   Save each output as `evidence/<study>/block-NN/audit.txt` (beside the bundle, not inside it). Any `FAIL` line means the block
   is not trusted until explained.

3. Report, per version: pass rate (with its interval), tokens (prompt, completion, cached), cost,
   wall time, peak memory against the task's declared memory (and any trial over 1×), invalid and
   set-aside trials. Every field is in each bundle's `trials.jsonl`, `memory-watch.jsonl` and
   `report.md`; warning rows in `memory-watch.jsonl` name the trial, not the arm, so match them
   through `trials.jsonl`. Write it as `analysis/<study>/results.md`
   ([example](../../analysis/pilot-log-summary/results.md)) and add the job to `attempts.md`.
4. Commit the evidence, audits, the receipt's `summary.txt` (under `receipts/study-<job>/`),
   results and `attempts.md` together.

With N = 5, a version's pass rate has a wide interval (5/5 is roughly 57–100%). One task shows
that the setup works and how each version behaves on that task; version differences need the
full panel.

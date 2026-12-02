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

## 2. Pin the task

The task repository is
[`wd7512/longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks)
(public). Add `tasks/<task>.toml`; copy the fields from
[`tasks/log-summary-date-ranges.toml`](https://github.com/wd7512/longitudinal-opencode-tasks/blob/main/tasks/log-summary-date-ranges.toml):

| Section | Fields | Where they come from |
| --- | --- | --- |
| top | `name`, `upstream_name`, `benchmark`, `authors` | the task's `task.toml` |
| `[source]` | `url`, `commit`, `path`, `tree`, `task_toml_blob` | `gh api repos/<owner>/<repo>/git/trees/<commit>` gives the folder's `tree` hash |
| `[image]` | `ref`, `mode`, `amd64_digest` | `task.toml` `docker_image`; the digest from step 3's machine check |
| `[licence]` | `task`, `source_repo`, `image_contents` | step 1 |
| `[machine_check]` | host, HRR commit, receipt, oracle/do-nothing rewards, `listen_ports`, timings | step 3 |

Commit and push with the image and machine-check fields empty; fill them after step 3 in a
second commit. Every study that uses the task names the task-repo commit it read.

Today the task repository holds pins, not task folders: jobs clone the source named in
`[source]` (for now `wd7512/tb21-arm64`), and the pinned commit and tree hash fix the bytes.

## 3. Machine check on the study host

The machine check runs the oracle and do-nothing for every task in
`inputs/jobs/machine-check.yaml` and records each task's listening ports.

1. Add the task to `include:` in `inputs/jobs/machine-check.yaml`. **Keep the earlier tasks**:
   the committed `inputs/machine-check.json` must cover every task any study runs, because HRR
   refuses to start a run whose tasks the machine check does not list ("task(s) are not
   included in the machine check"). Keep `nginx-request-logging` as the control
   that proves port detection works.
2. Commit, push, and on the cluster:

   ```sh
   cd $SCRATCHDIR/loe/repo && git pull --ff-only && sbatch slurm/check-machine.sbatch
   ```

3. Pass only if the receipt has `overall=0` and, for **every** task in
   `receipts/check-machine-<job>/machine-check.json`, `oracle_reward` is 1.0 and
   `nothing_reward` is 0.0. A task failing either is not added: record why in its pin and stop.
4. Copy that `machine-check.json` to `inputs/machine-check.json`, commit its `summary.txt` under
   `receipts/check-machine-<job>/`, and fill the pin's `[image]` and `[machine_check]` (step 2).

Then choose the concurrency:

| `listen_ports` for the task | Concurrency | Blocks take |
| --- | --- | --- |
| `[]` (opens no ports) | 4: all versions at the same time; set `host_ports = "none"` | about one trial's time |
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
   concurrency = 4                 # from step 3
   model = "opencodego/deepseek-v4.1-flash"
   variant = "high"

   [tasks]
   pins_repo = "https://github.com/wd7512/longitudinal-opencode-tasks"
   pins_commit = "<task-repo commit with the filled pin>"
   include = ["<task>"]
   host_ports = "none"             # only when concurrency > 1

   [limits]
   memory_warn_multiplier = 1.0    # record use above the task's declared memory
   memory_kill_multiplier = 4.0    # kill a trial only above 4x (spec v0.2 change 10)
   ```

2. Generate the blocks (needs Python 3.11+ and a local clone of the task repository next to this
   one, or `LOE_TASKS_REPO=<path>`):

   ```sh
   python scripts/make_blocks.py inputs/studies/<study>/study.toml
   ```

   It writes `block-01.yaml` … `block-NN.yaml` (every version, in a seeded shuffled order) and
   `order.txt`, and prints the order. Running it again must give the same bytes: run it twice and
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

The job runs the blocks in order, one `hrr run` each. Every run starts with the canary for every
version; a block only scores trials once all canaries pass. Read
`receipts/study-<job>/summary.txt` when it ends:

| Receipt says | Meaning | Do |
| --- | --- | --- |
| `block-NN=0` for every block, `overall=0` | all blocks complete | go to step 6 |
| `block-NN=3` | finished, but some slots lack a valid trial | still complete; report it |
| `overall=2`, no `quota_halt` | the allocation ran out; the current block is resumable | submit the same command again; it resumes |
| `quota_halt=1` | the model quota ran out | **stop**; tell the owner; do not resume or score |
| `overall=1` | a block failed (often a canary) | read `receipts/study-<job>/block-NN.log`; see "Known problems" in the Isambard guide |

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

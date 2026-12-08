# How-to guides

One guide per repeatable process. Each guide is written the first time the process is done for
real and updated whenever it changes. If a guide and what you are doing disagree, stop and fix
the guide first.

## Which guide

| You want to | Guide |
| --- | --- |
| Add a task to the study and run every OpenCode version on it | [how-to-add-a-task-and-run-it.md](how-to-add-a-task-and-run-it.md) |
| Run any job on the cluster, read its receipt, or fix a failed job | [how-to-run-on-isambard.md](how-to-run-on-isambard.md) |
| Qualify a new HRR release before the study uses it | [how-to-qualify-an-hrr-release.md](how-to-qualify-an-hrr-release.md) |
| Re-derive the candidate task panel from public sources | [how-to-screen-tasks.md](how-to-screen-tasks.md) |
| Change or preview the results site | [how-to-update-the-site.md](how-to-update-the-site.md) |

## The study in one picture

```
 screen tasks ─► pin a task ─► machine check ─► make blocks ─► run blocks ─► commit evidence
 (offline)       (task repo)   (oracle 1.0,     (seeded,       (all versions  (+ audit,
                               do-nothing 0.0)   committed)     together, N×)   attempts log)
```

HRR is qualified once per HRR release, separately from this loop.

## Words used in every guide

| Word | Meaning |
| --- | --- |
| **Arm** / **version** | One OpenCode release, built from its source commit (`inputs/releases.toml`). |
| **Task** | One benchmark task folder (instruction, environment, tests, oracle solution). |
| **Trial** | One arm attempting one task once, in a fresh container. |
| **Block** | One repetition of every arm on one task: one job file, one `hrr run`. All arms in a block run at the same time when the task is port-safe. |
| **Study** | A folder `inputs/studies/<name>/`: `study.toml`, its block job files, `order.txt`, `attempts.md`. |
| **Oracle / do-nothing** | The machine check runs the task's reference solution (must score 1.0) and an agent that does nothing (must score 0.0). Together they prove the task is solvable and not trivially passed. |
| **Canary** | HRR's say-hello task, run for every arm at the start of every `hrr run`. If any arm fails it, HRR refuses the run before scoring anything. |
| **Receipt** | `receipts/<kind>-<job>/summary.txt` on scratch, written by every job: commits, node, tool versions and one `stage=exit code` line per step. A job passes only if its receipt says so. |
| **Evidence bundle** | What `hrr run` writes for a run: trials, request ledger, resource and memory samples, report. Committed unedited. |
| **Run folder** | HRR's working folder for a run (`runs/`). Holds raw logs and transcripts. **Never committed.** |

## Rules that apply everywhere

- Commit every input (task pin, study file, block files, manifest, machine check) **before** the
  job that uses it. Jobs refuse to start from a checkout with uncommitted changes.
- Never edit an evidence bundle. Never commit `runs/`.
- The model key lives only in `$SCRATCHDIR/.secrets/loe-opencode-go.env` (mode 600). Never print
  it, pass it as an argument, or commit it.
- Any change to a fixed setting (`slurm/env.sh`) or to a script gets a commit and a line in the
  change log of [how-to-run-on-isambard.md](how-to-run-on-isambard.md).
- Every study job, including failed or aborted ones, gets a line in the study's `attempts.md`.
- Any way a task or harness runs differently from how it is published (for example
  a host network in place of a bridge network) gets a row in [deviations.md](../deviations.md) before the run that uses it.

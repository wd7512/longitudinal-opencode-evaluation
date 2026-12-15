# Attempts: ember-2.4.3-repeat

| Job | Study commit | Result |
|---|---|---|
| 96550, 96551 (shards 3, 4) | c0f54f3 | Refused at start: HRR 182d8e3 is only on PR #298's deleted branch, so the fresh clone lacked it. Nothing ran. `slurm/common.sh` now fetches such a commit by id; resubmitted. |

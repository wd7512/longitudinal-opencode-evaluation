# Attempts: ember-2.4.3-repeat

| Job | Study commit | Result |
|---|---|---|
| 96550, 96551 (shards 3, 4) | c0f54f3 | Refused at start: HRR 182d8e3 is only on PR #298's deleted branch, so the fresh clone lacked it. Nothing ran. `slurm/common.sh` now fetches such a commit by id; resubmitted. |
| 96669, 96670 (shards 3, 4), 96549 (shard 2) | bb34684 | Completed: 60/100 blocks. |
| 96547, 96548 (shards 0, 1) | bb34684 | Cancelled while pending (tied to busy nodes; Slurm controller outage). Nothing ran. |
| 96716, 96717 (shards 0, 1) | 0769fad | Canary failed: OpenCode Go returns 410 `ModelDeprecated` for `muse-ember-1.1-free` ("Use muse-ember-1.1 instead"); the last block before it finished 2026-12-15 ~22:50 UTC. Study stopped at 60/100: the conditions can no longer be reproduced. |

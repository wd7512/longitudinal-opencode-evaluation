# Attempts

Every `run-study.sbatch` job for this study, including ones that scored nothing.

| Job | Study commit | Result |
|---|---|---|
| 91211 | bd1d333 | **Aborted before any study trial.** block-01's say-hello canary failed for oc-1.0.223 (reward 0.0), so HRR refused the block (exit 1). Cause: the run folder was on scratch (Lustre); OpenCode unpacks its ripgrep download with `tar`, which chowns to uid 1001, and Lustre refuses chown to a rootless-mapped subuid. The canary jobs ran on node-local `/tmp` and passed. Fix: run folders on `/tmp`, copied to scratch (commit after bd1d333). The aborted run folder is kept on scratch in `runs/pilot-log-summary/aborted/`; it has no `harbor-job` and no evidence bundle. Not scored. |
| 91217 | db82bbe | **Complete.** All 5 blocks exit 0 (`overall=0`, `work_removed=1`); 20 study trials, all valid; 19/20 pass. Evidence in `evidence/pilot-log-summary/`, audits pass. Results: `analysis/pilot-log-summary/results.md`. |

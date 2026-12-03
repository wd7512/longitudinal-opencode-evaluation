# Attempts: check-resume

| Jobs | Study commit | Result |
|---|---|---|
| 92717 + 92718 | 6188354 | block-01: inconclusive for resume. All 4 trials finished in 3 min inside the first job, before its stop time, so nothing was resumed. Confirmed: Harbor jobs_dir is /tmp/loe-runs/check-resume/..., all 4 trials (reward 1.0) on scratch, no false quota halt, the second job saw the block done. |

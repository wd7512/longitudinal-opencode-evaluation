# Attempts: check-resume

| Jobs | Study commit | Result |
|---|---|---|
| 92717 + 92718 | 6188354 | block-01: inconclusive for resume. All 4 trials finished in 3 min inside the first job, before its stop time, so nothing was resumed. Confirmed: Harbor jobs_dir is /tmp/loe-runs/check-resume/..., all 4 trials (reward 1.0) on scratch, no false quota halt, the second job saw the block done. |
| 92722 + 92723 | 77e698a | block-02: **resume across jobs works.** Job 1 stopped launching at its deadline with one trial in flight (cancelled, exit 2); job 2 resumed the same run at /tmp/loe-runs/check-resume, set the cancelled trial aside and re-ran only that slot: 6/6 trials reward 1.0, block done, no false quota halt. Found: the scratch copy kept the cancelled trial in harbor-job as well as in set-aside-trials (the copy only added files); fixed by copying each run folder whole and swapping it in. |
| 92726 + 92727 | 3e4f347 | block-03: **pass.** Job 1 stopped at its deadline, job 2 resumed; 6/6 trials reward 1.0 in harbor-job, the cancelled trial only in set-aside-trials, no leftover .copying folders. |
| 93475 + 93476 | b46b164 | block-04 (HRR fix commit 326cc8c, no-network task): **inconclusive for resume.** All 12 trials finished inside the first job (each made 4–9 requests through the relay, reward 1.0); the saved Harbor config names the fixed folder `/tmp/hrr-proxy-<session id>`. Nothing was resumed; block-05 runs 40 trials. |

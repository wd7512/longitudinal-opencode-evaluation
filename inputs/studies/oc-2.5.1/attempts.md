# Attempts: oc-2.5.1

| Job | Study commit | Result |
|---|---|---|
| 95408 | c63e535 | Milan, x3002c0s20b1m0, 2026-12-10 00:06–07:40. 35 blocks complete; stopped at its 8-hour limit (`overall=2`, resumable) in block 02-16. |
| 95428 | 484e729 | Same node, 2026-12-10 21:12 to 12-11 10:46 (24-hour job). Resumed 02-16 and completed the remaining 65 blocks; `overall=0`. |
| 95429 | 484e729 | Chained after 95428: found every block done; `overall=0`. |
| — | (evidence, 2026-12-11) | 100 bundles copied unedited (900 files, SHA-256 identical to scratch), all pass `hrr verify-evidence` at v0.1.10. Each block's request audit (`scripts/audit_canary.py`) is its `audit.txt`: 100/100 pass, every request sent effort `high`. Result: 63/100. |

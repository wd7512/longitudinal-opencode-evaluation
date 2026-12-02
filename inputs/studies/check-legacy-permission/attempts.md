# Attempts: check-legacy-permission

| Job | Study commit | Result |
|---|---|---|
| 92207 (tests: 92206) | d22de0d | **Fix confirmed** on HRR fix commit 942da6b (PR #283): 3/3 OpenCode 1.0.223 trials on fix-ocaml-gc reward 1.0, no permission prompt; two of them ran commands in `/tmp` (outside `/app`), the case that stopped 1.0.223 in study-91932. HRR tests sync=0 gate=0. Not scored. |

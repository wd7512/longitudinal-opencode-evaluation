# Attempts: oc-1.14.51

| Job | Study commit | Result |
|---|---|---|
| 95669, 95670, 95672 (builds) | b5ff3c7 | 95669 refused (no `LOE_STUDY`, so the 160 GB check); 95670 failed: HRR v0.1.10's 1.x recipe reads the ripgrep version only as `const version`, and 1.14.51 declares `const VERSION`, so the download URL was empty. Fixed in HRR PR #305 (build recipe only). 95672 built the image with `HRR_REF` = d65da57 (#305 head; the recipe is otherwise unchanged since v0.1.10): `sha256:0e2452178dc0…`, pinned in `inputs/harness-manifest.toml`. The study runs on HRR v0.1.10 like the other DeepSeek releases. |
| 95673 (chain 95674) | 6a734f5 | Cancelled while pending: submitted without `--mem=48G`, so it asked for 160 GB and would have been refused by the memory preflight (the study's `mem-mb.txt` is 48 GB). Nothing ran. |
| 95680 (chain 95681) | 357a067 | Resubmitted with `--mem=48G`, excluding x3002c0s20b1m0 as well as x3002c0s20b3m0, so it does not share a node with the running ember-releases job (no two study jobs have shared a node before). |
| 95680 (chain 95681) | 01b874f | Both failed in seconds on x3002c0s22b2m0, which had just returned from maintenance: rootless Docker refused (`no subuid ranges found for user`). Nothing ran, no `failed` marker. By 23:35 all four s22 nodes listed the user in `/etc/subuid` (checked with `srun`). |
| 95738 (chain 95739) | 01b874f | Resubmitted unchanged (48 GB; excluding x3002c0s20b3m0 and the ember-releases node x3002c0s20b1m0). |

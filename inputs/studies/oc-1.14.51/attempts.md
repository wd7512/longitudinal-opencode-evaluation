# Attempts: oc-1.14.51

| Job | Study commit | Result |
|---|---|---|
| 95669, 95670, 95672 (builds) | b5ff3c7 | 95669 refused (no `LOE_STUDY`, so the 160 GB check); 95670 failed: HRR v0.1.10's 1.x recipe reads the ripgrep version only as `const version`, and 1.14.51 declares `const VERSION`, so the download URL was empty. Fixed in HRR PR #305 (build recipe only). 95672 built the image with `HRR_REF` = d65da57 (#305 head; the recipe is otherwise unchanged since v0.1.10): `sha256:0e2452178dc0…`, pinned in `inputs/harness-manifest.toml`. The study runs on HRR v0.1.10 like the other DeepSeek releases. |

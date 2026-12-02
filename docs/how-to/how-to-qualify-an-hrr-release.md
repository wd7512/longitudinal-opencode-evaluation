# How to qualify an HRR release

Before the study uses a new HRR version, that exact code runs the study's own checks on the
study host. First done for HRR 0.1.6 (PR wd7512/harbor-research-runner#271, 2026-12-02).

## What gets qualified

The **head commit of the release branch** (`release/X`, cut from `main` with `dev` merged
`--no-ff`), not `dev`: that commit becomes `main` and is tagged. Use its full 40-hex SHA as
`HRR_REF` for every job below. `HRR_REF` overrides `inputs/hrr-ref.txt` for these jobs only.

```sh
cd $SCRATCHDIR/loe/repo && git pull --ff-only
export HRR_REF=<40-hex release-branch head>
```

## Steps

| # | Job | Pass only if the receipt shows | Then |
| --- | --- | --- | --- |
| 1 | `sbatch slurm/hrr-dev-tests.sbatch` | `sync=0`, `gate=0`, `overall=0` | — |
| 2 | `sbatch slurm/build-arms.sbatch` | every `build-…=0`, `overall=0` | copy the receipt's `harness-manifest.toml` to `inputs/`, commit, push, `git pull` on the cluster |
| 3 | `sbatch slurm/check-machine.sbatch` | `overall=0`; oracle 1.0 and do-nothing 0.0 for every task; `nginx-request-logging` reports port 8080 | copy the receipt's `machine-check.json` to `inputs/`, commit |
| 4 | `sbatch slurm/canary.sbatch` | every `run-<version>=0` and `audit-<version>=0`, `overall=0` | — |

Step 4 starts only after step 2's manifest is committed and pulled: it runs the images that
manifest names. End-to-end tests are not run on the cluster (they need a Docker bridge, HRR
#267); HRR's CI runs them on the release PR.

## After the steps

1. Commit each receipt's `summary.txt` (and the canary's `audit-*.txt`) under
   `receipts/<kind>-<job>/`, and link them in the release PR with the tested commit.
2. If anything fails: fix it on HRR `dev` by PR (with a changelog fragment), merge `dev` into the
   release branch again (a normal merge, no force push), and repeat steps 1–4 on the new head.
3. After the release PR is merged and tagged, check the tag resolves to a tree identical to the
   tested commit (`git diff --quiet <tested> <tag>`), then set `inputs/hrr-ref.txt` to the tag
   and commit.

Builds are not byte-reproducible: rebuilding the same commits gives new image digests. A
manifest is valid only with the images from the same build job, which `build-arms.sbatch`
writes to the image cache.

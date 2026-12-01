#!/bin/bash
#SBATCH --job-name=loe-build-arms
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=04:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Builds the amd64 OpenCode image for every commit in inputs/releases.toml with
# `hrr build-harness` into a fresh manifest in the receipt folder, and saves the images to the
# image cache. Uses no model key. See docs/how-to/how-to-run-on-isambard.md.
job_kind=build-arms
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
commits="$(sed -n 's/^commit = "\([0-9a-f]\{40\}\)"$/\1/p' "$LOE_REPO/inputs/releases.toml")"
[ -n "$commits" ] || { echo "refusing: no commits in releases.toml" >>"$receipt/summary.txt"; exit 1; }
loe_start_engine || exit 1
stage install uv tool install --quiet "harbor-research-runner @ git+https://github.com/wd7512/harbor-research-runner@$hrr_commit" || exit 1
echo "hrr=$(hrr --version 2>&1)" >>"$receipt/summary.txt"
overall=0
for commit in $commits; do
    stage "build-${commit:0:12}" hrr build-harness --harness opencode --commit "$commit" --arch amd64 \
        --manifest "$receipt/harness-manifest.toml" || overall=1
done
echo "overall=$overall" >>"$receipt/summary.txt"
exit "$overall"

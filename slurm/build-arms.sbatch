#!/bin/bash
#SBATCH --job-name=loe-build-arms
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=160G
#SBATCH --time=04:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Builds the amd64 OpenCode image for every commit in inputs/releases.toml with
# `hrr build-harness` into a fresh manifest in the receipt folder, and saves the images to the
# image cache. Uses no model key. LOE_BUILD_COMMIT=<commit in releases.toml> builds only that one,
# leaving every other cached image (and the digests its manifest entry names) untouched.
# See docs/how-to/how-to-run-on-isambard.md.
job_kind=build-arms
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
commits="$(sed -n 's/^commit = "\([0-9a-f]\{40\}\)"$/\1/p' "$LOE_REPO/inputs/releases.toml")"
[ -n "$commits" ] || { echo "refusing: no commits in releases.toml" >>"$receipt/summary.txt"; exit 1; }
if [ -n "${LOE_BUILD_COMMIT:-}" ]; then
    printf '%s\n' "$commits" | grep -qx "$LOE_BUILD_COMMIT" \
        || { echo "refusing: LOE_BUILD_COMMIT $LOE_BUILD_COMMIT is not in releases.toml" >>"$receipt/summary.txt"; exit 1; }
    commits="$LOE_BUILD_COMMIT"
fi
echo "build_commits=$(printf '%s ' $commits)" >>"$receipt/summary.txt"
loe_start_engine || exit 1
stage install uv tool install --quiet "harbor-research-runner @ git+https://github.com/wd7512/harbor-research-runner@$hrr_commit" || exit 1
echo "hrr=$(hrr --version 2>&1)" >>"$receipt/summary.txt"
overall=0
for commit in $commits; do
    stage "build-${commit:0:12}" hrr build-harness --harness opencode --commit "$commit" --arch amd64 \
        --manifest "$receipt/harness-manifest.toml" || overall=1
done
# Builds are not byte-reproducible, so the cache must hold exactly the images this manifest
# names: overwrite each archive and record the digest it was saved from.
while read -r ref; do
    name="$(printf '%s' "$ref" | sed 's/[^A-Za-z0-9._-]/_/g')"
    if docker save "$ref" >"$LOE_IMAGE_CACHE/.$name.tar.tmp" \
        && mv -f "$LOE_IMAGE_CACHE/.$name.tar.tmp" "$LOE_IMAGE_CACHE/$name.tar"; then
        echo "cached $ref $(docker image inspect --format '{{.Id}}' "$ref")" >>"$receipt/summary.txt"
    else
        echo "cache_failed $ref" >>"$receipt/summary.txt"
        overall=1
    fi
done < <(sed -n 's/^ref = "\(.*\)"$/\1/p' "$receipt/harness-manifest.toml")
echo "overall=$overall" >>"$receipt/summary.txt"
exit "$overall"

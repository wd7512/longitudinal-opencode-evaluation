#!/bin/bash
#SBATCH --job-name=loe-canary
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=03:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# `hrr run` of inputs/jobs/canary.yaml: HRR's say-hello canary for every arm, then one trial
# per arm. Uses the model key. The run folder is kept on scratch under runs/ (never committed);
# the evidence bundle goes to the receipt. See docs/how-to/how-to-run-on-isambard.md.
job_kind=canary
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
runs_keep="$LOE_ROOT/runs/$job_kind-$job_id"
trap 'mkdir -p "$runs_keep"; cp -a "$work/runs/." "$runs_keep/" 2>/dev/null; save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
loe_start_engine || exit 1
load_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1
loe_install_hrr || exit 1
loe_load_key || exit 1
cd "$LOE_REPO/inputs/jobs" || exit 1
stage run hrr run --job canary.yaml --manifest "$LOE_REPO/inputs/harness-manifest.toml" \
    --runs-dir "$work/runs" --evidence-dir "$receipt/evidence"
rc=$?
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

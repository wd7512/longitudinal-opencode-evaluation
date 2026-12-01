#!/bin/bash
#SBATCH --job-name=loe-check-machine
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=02:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# `hrr check-machine --with-do-nothing` for inputs/jobs/machine-check.yaml. Writes
# machine-check.json to the receipt; copy it to inputs/machine-check.json and commit it before
# any run uses it. Uses no model key. See docs/how-to/how-to-run-on-isambard.md.
job_kind=check-machine
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
loe_start_engine || exit 1
load_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1
loe_install_hrr || exit 1
cd "$LOE_REPO/inputs/jobs" || exit 1
stage check-machine hrr check-machine --job machine-check.yaml --out "$receipt/machine-check.json" \
    --with-do-nothing --runs-dir "$work/runs"
rc=$?
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

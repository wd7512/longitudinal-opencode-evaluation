#!/bin/bash
#SBATCH --job-name=loe-check-machine
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=02:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# `hrr check-machine --with-do-nothing` for one job file under inputs/jobs/:
#   LOE_MC_JOB=<path relative to inputs/jobs>  (default machine-check.yaml)
# Writes machine-check.json to the receipt; copy it to the path the job file's machine_check names
# and commit it before any run uses it. Uses no model key. Long checks: override the time limit on
# the command line (sbatch --time=12:00:00 ...). The oracle and do-nothing trial folders are kept at
# $LOE_ROOT/runs/check-machine-<job> (scratch). See docs/how-to/how-to-add-a-task-and-run-it.md.
job_kind=check-machine
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
runs_keep="$LOE_ROOT/runs/$job_kind-$job_id"
trap 'loe_copy_runs "$work/runs" "$runs_keep"; save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
loe_start_engine || exit 1
load_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1
loe_install_hrr || exit 1
mc_job="${LOE_MC_JOB:-machine-check.yaml}"
echo "mc_job=$mc_job" >>"$receipt/summary.txt"
cd "$LOE_REPO/inputs/jobs/$(dirname "$mc_job")" || exit 1
stage check-machine hrr check-machine --job "$(basename "$mc_job")" --out "$receipt/machine-check.json" \
    --with-do-nothing --runs-dir "$work/runs"
rc=$?
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

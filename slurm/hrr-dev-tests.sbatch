#!/bin/bash
#SBATCH --job-name=loe-hrr-tests
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=03:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Qualifies an HRR commit on the study host: `uv sync --locked`, the full gate, and every
# end-to-end test, inside the pinned rootless Docker engine. Uses no model key.
# See docs/how-to/how-to-run-on-isambard.md.
job_kind=hrr-tests
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap loe_cleanup EXIT
loe_start_engine || exit 1
cd "$hrr_src" || exit 1
stage sync uv sync --locked || exit 1
overall=0
stage gate uv run gate || overall=1
stage e2e uv run gate --only e2e || overall=1
echo "overall=$overall" >>"$receipt/summary.txt"
exit "$overall"

#!/bin/bash
#SBATCH --job-name=loe-hrr-tests
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=03:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Qualifies an HRR commit on the study host: `uv sync --locked` and the full gate inside the
# pinned rootless Docker engine. Uses no model key. The end-to-end tests need a Docker bridge,
# which this host-network engine lacks (HRR #267), so they are qualified by HRR's CI instead.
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
echo "overall=$overall" >>"$receipt/summary.txt"
exit "$overall"

#!/bin/bash
#SBATCH --job-name=loe-canary
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=03:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# One `hrr run` per job file in inputs/jobs/canary/ (one per version): HRR's say-hello canary,
# then one pilot-task trial. scripts/audit_canary.py then checks each run's requests (effort high
# sent, finish reasons, usage, tool calls). Uses the model key. Run folders stay on scratch under
# runs/ (never committed); evidence bundles go to the receipt.
# See docs/how-to/how-to-run-on-isambard.md.
job_kind=canary
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
runs_keep="$LOE_ROOT/runs/$job_kind-$job_id"
trap 'mkdir -p "$runs_keep"; cp -a "$work/runs/." "$runs_keep/" 2>/dev/null; save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_cleanup' EXIT
loe_start_engine || exit 1
load_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1
loe_install_hrr || exit 1
loe_load_key || exit 1
cd "$LOE_REPO/inputs/jobs/canary" || exit 1
hrr_python="$UV_TOOL_DIR/harbor-research-runner/bin/python"
rc=0
for job in *.yaml; do
    arm=${job%.yaml}
    stage "run-$arm" hrr run "$job" --manifest "$LOE_REPO/inputs/harness-manifest.toml" \
        --runs-dir "$work/runs/$arm" --evidence-dir "$receipt/evidence/$arm" || rc=1
    run_dir=$(ls -d "$work/runs/$arm"/*/ | head -1)
    evidence_dir=$(ls -d "$receipt/evidence/$arm"/*/ | head -1)
    "$hrr_python" "$LOE_REPO/scripts/audit_canary.py" "$run_dir" "$evidence_dir" \
        >"$receipt/audit-$arm.txt" 2>&1
    audit_rc=$?
    echo "audit-$arm=$audit_rc" >>"$receipt/summary.txt"
    [ "$audit_rc" = 0 ] || rc=1
done
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

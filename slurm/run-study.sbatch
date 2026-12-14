#!/bin/bash
#SBATCH --job-name=loe-study
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=160G
#SBATCH --time=24:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Runs, or resumes, every block of one study, in block order, inside one allocation.
#   LOE_STUDY=<name>  the study folder inputs/studies/<name>/ (study.toml, block-NN.yaml), committed
#   LOE_STOP_MARGIN_MIN  minutes before the allocation ends to stop launching trials (default 30)
#   LOE_SHARD=<k>/<n>  run only the blocks whose position in block order, counted from 0, is k modulo n
#                      (default 0/1, every block), so n jobs on n different nodes share one study. Each
#                      shard keeps its runs in /tmp/loe-runs/<study>-s<k>of<n> and copies in only its own
#                      blocks' run folders, so shards never overwrite each other's copies on scratch.
# A study folder may hold hrr-ref.txt (its HRR ref, instead of inputs/hrr-ref.txt) and key-file.txt
# (the name of its key file in $SCRATCHDIR/.secrets/, instead of loe-opencode-go.env).
# A block is one job file and one `hrr run`. hrr runs on node-local /tmp (/tmp/loe-runs/<study>,
# the same path in every job, because Harbor records the absolute job folder and a resume in a
# later job must find it at that path; HRR's Slurm guide requires it): trial
# containers mount their log folders from the run folder, and scratch (Lustre) refuses the chown
# that agents' archive extraction needs under rootless Docker. Run folders are copied from scratch
# at start and back after each block and on exit. State lives on scratch in $LOE_ROOT/runs/<study>/:
# <block>.run-id while a block is resumable, <block>.done once hrr exits 0. Evidence bundles
# go to $LOE_ROOT/evidence/<study>/<block>/. hrr exit 2 is either the deadline (submit again to
# resume) or a quota halt (the run's latest `halt` event in run-events.jsonl has reason
# quota_exhausted; older passes of a resumed run do not count): then the job stops, writes
# quota_halt=1 and nothing is resumed or scored until the owner says so. Any other failure, including exit 3
# (finished with a slot that has no valid trial), writes
# <state>/failed; later jobs of the study refuse to start until it is read and removed, so a chain
# of queued jobs (sbatch --dependency=afterany) stops at the first failed block.
# See docs/how-to/how-to-run-on-isambard.md.
job_kind=study
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
study="${LOE_STUDY:?set LOE_STUDY to a folder name under inputs/studies}"
study_dir="$LOE_REPO/inputs/studies/$study"
state="$LOE_ROOT/runs/$study"
evidence="$LOE_ROOT/evidence/$study"
margin_min="${LOE_STOP_MARGIN_MIN:-30}"
shard="${LOE_SHARD:-0/1}"
shard_k="${shard%/*}"
shard_n="${shard#*/}"
case "$shard_k/$shard_n" in
    *[!0-9/]*|/*|*/) echo "refusing: LOE_SHARD=$shard is not k/n" >&2; exit 1 ;;
esac
[ "$shard_k" -lt "$shard_n" ] || { echo "refusing: LOE_SHARD=$shard needs k < n" >&2; exit 1; }
mkdir -p "$state" "$evidence"
printf 'study=%s margin_min=%s shard=%s\n' "$study" "$margin_min" "$shard" >>"$receipt/summary.txt"
[ -f "$state/quota-halt" ] && { echo "refusing: $study halted on quota; see $state/quota-halt" >>"$receipt/summary.txt"; exit 1; }
[ -f "$state/failed" ] && { echo "refusing: a block of $study failed; see $state/failed" >>"$receipt/summary.txt"; exit 1; }

end_epoch="$(date -d "$(squeue -h -j "$job_id" -o %e)" +%s)"
stop_epoch=$((end_epoch - margin_min * 60))
[ "$stop_epoch" -gt "$(date +%s)" ] || { echo "refusing: allocation ends within the margin" >>"$receipt/summary.txt"; exit 1; }
stop_at="$(date -d "@$stop_epoch" --iso-8601=seconds)"
echo "stop_at=$stop_at" >>"$receipt/summary.txt"

runs_local="/tmp/loe-runs/$study"
[ "$shard_n" = 1 ] || runs_local="/tmp/loe-runs/$study-s${shard_k}of$shard_n"
blocks=()
i=0
for job in "$study_dir"/block-*.yaml; do
    [ $((i % shard_n)) = "$shard_k" ] && blocks+=("$(basename "$job" .yaml)")
    i=$((i + 1))
done
mkdir -p "$state/runs"
loe_start_engine || exit 1
trap 'loe_copy_runs "$runs_local" "$state/runs"; save_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1; loe_userns rm -rf "$runs_local" >>"$log" 2>&1; loe_cleanup' EXIT
[ -e "$runs_local" ] && { loe_userns rm -rf "$runs_local" >>"$log" 2>&1 || { echo "refusing: stale $runs_local on $(hostname) cannot be removed" >>"$receipt/summary.txt"; exit 1; }; }
mkdir -p "$runs_local"
for kept in "$state/runs"/*/; do
    case "$kept" in *.copying/) continue ;; esac
    mine=0
    for block in "${blocks[@]}"; do case "$(basename "$kept")" in "$study-$block-"*) mine=1 ;; esac; done
    [ "$mine" = 1 ] && [ -d "$kept" ] && cp -a "$kept" "$runs_local/" 2>>"$log"
done
load_image_cache "$LOE_IMAGE_CACHE" >>"$receipt/cache.log" 2>&1
loe_install_hrr || exit 1
[ -f "$study_dir/key-file.txt" ] && LOE_ENV_FILE="$SCRATCHDIR/.secrets/$(cat "$study_dir/key-file.txt")"
loe_load_key || exit 1
cd "$study_dir" || exit 1

rc=0
for block in "${blocks[@]}"; do
    job="$block.yaml"
    if [ -f "$state/$block.done" ]; then echo "$block=done" >>"$receipt/summary.txt"; continue; fi
    if [ "$(date +%s)" -ge "$stop_epoch" ]; then echo "$block=not_started_deadline" >>"$receipt/summary.txt"; rc=2; break; fi
    if [ -s "$state/$block.run-id" ]; then
        run_id="$(cat "$state/$block.run-id")"
        stage "$block" hrr run --resume "$run_id" --manifest "$LOE_REPO/inputs/harness-manifest.toml" \
            --runs-dir "$runs_local" --evidence-dir "$evidence/$block" --stop-launching-at "$stop_at"
        block_rc=$?
    else
        before="$(ls -1 "$runs_local" 2>/dev/null)"
        stage "$block" hrr run "$job" --manifest "$LOE_REPO/inputs/harness-manifest.toml" \
            --runs-dir "$runs_local" --evidence-dir "$evidence/$block" --stop-launching-at "$stop_at"
        block_rc=$?
        run_id="$(comm -13 <(printf '%s\n' "$before" | sort) <(ls -1 "$runs_local" 2>/dev/null | sort) | tail -1)"
        [ -n "$run_id" ] && printf '%s\n' "$run_id" >"$state/$block.run-id"
    fi
    echo "$block-run-id=$run_id" >>"$receipt/summary.txt"
    loe_copy_runs "$runs_local" "$state/runs"
    case "$block_rc" in
        0|3)
            touch "$state/$block.done"; rm -f "$state/$block.run-id"
            [ "$block_rc" = 3 ] && echo "$block-incomplete_or_unmeasured=1" >>"$receipt/summary.txt" ;;
        2)
            if loe_quota_halt "$runs_local/$run_id/run-events.jsonl"; then
                printf 'job=%s block=%s run=%s\n' "$job_id" "$block" "$run_id" >"$state/quota-halt"
                echo "quota_halt=1" >>"$receipt/summary.txt"
            fi
            rc=2; break ;;
        *)
            printf 'job=%s block=%s run=%s rc=%s\n' "$job_id" "$block" "$run_id" "$block_rc" >"$state/failed"
            rc=1; break ;;
    esac
done
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

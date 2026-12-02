#!/bin/bash
#SBATCH --job-name=loe-clean-node
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=240G
#SBATCH --time=00:30:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Removes work folders that earlier jobs left in node-local /tmp (/tmp/loe-*, owned by this user,
# not this job's own). Rootless containers write files as mapped subuids, which only a process in
# a rootlesskit user namespace can delete, so this starts the pinned engine (which puts rootlesskit
# in place) and deletes through it. Submit once per node:
#   sbatch --nodelist=<node> slurm/clean-node.sbatch
# Receipt: leftover_before, one removed=/failed= line per folder, leftover_after, overall=0 only
# if nothing is left. See docs/how-to/how-to-run-on-isambard.md.
job_kind=clean-node
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
trap 'loe_cleanup' EXIT
loe_start_engine || exit 1

leftovers() { find /tmp -maxdepth 1 -name 'loe-*' -user "$USER" ! -path "$work" | sort; }
echo "leftover_before=$(leftovers | wc -l)" >>"$receipt/summary.txt"
rc=0
for d in $(leftovers); do
    size="$(loe_userns du -sh "$d" 2>/dev/null | cut -f1)"
    loe_userns rm -rf "$d" >>"$log" 2>&1
    if [ -e "$d" ]; then echo "failed=$d" >>"$receipt/summary.txt"; rc=1
    else echo "removed=$d size=$size" >>"$receipt/summary.txt"; fi
done
echo "leftover_after=$(leftovers | wc -l)" >>"$receipt/summary.txt"
echo "overall=$rc" >>"$receipt/summary.txt"
exit "$rc"

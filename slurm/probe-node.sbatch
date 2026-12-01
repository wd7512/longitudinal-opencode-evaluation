#!/bin/bash
#SBATCH --job-name=loe-probe
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:45:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# One small job on one partition: records the node's CPU, memory and /tmp, then runs HRR's
# scripts/slurm/probe-host.sbatch with this study's pinned engine settings. Submitted for every
# partition by slurm/probe-partitions.sh; the partition comes from sbatch --partition.
set -u
umask 077
job_id="${SLURM_JOB_ID:?run this under Slurm}"
# shellcheck source=slurm/env.sh
. "${SLURM_SUBMIT_DIR:?}/slurm/env.sh"
receipt="$LOE_RECEIPTS/${LOE_PROBE_BATCH:?}/$SLURM_JOB_PARTITION"
mkdir -p "$receipt"
{
    printf 'job=%s partition=%s node=%s started=%s\n' "$job_id" "$SLURM_JOB_PARTITION" "$(hostname)" "$(date -Is)"
    printf 'study_commit=%s\n' "$(git -C "$LOE_REPO" rev-parse HEAD)"
    lscpu | sed -n 's/^\(Architecture\|Vendor ID\|Model name\|CPU(s)\|Socket(s)\|Thread(s) per core\):  */\1=/p'
    printf 'mem_total_kb=%s\n' "$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
    printf 'tmp_free=%s\n' "$(df -h --output=avail /tmp | tail -1 | tr -d ' ')"
    printf 'kernel=%s\n' "$(uname -r)"
} >"$receipt/node.txt" 2>&1
hrr_src="/tmp/loe-probe-$job_id-hrr"
git clone --quiet https://github.com/wd7512/harbor-research-runner "$hrr_src" \
    && git -C "$hrr_src" checkout --quiet "${HRR_REF:?}" || exit 1
printf 'hrr_commit=%s\n' "$(git -C "$hrr_src" rev-parse HEAD)" >>"$receipt/node.txt"
HRR_PROBE_DIR="$receipt" HRR_SLURM_DIR="$hrr_src/scripts/slurm" \
    HRR_GATEWAY_URL=https://opencode.ai/zen/go/v1 bash "$hrr_src/scripts/slurm/probe-host.sbatch"
rc=$?
rm -rf "$hrr_src"
exit "$rc"

#!/bin/bash
# Run on a MACS login node from $LOE_REPO: for every partition, records whether Slurm accepts
# a whole-node job and its estimated start, then submits slurm/probe-node.sbatch.
# Results: $LOE_RECEIPTS/probe-<UTC time>/<partition>/{node.txt,hrr-probe-*/summary.txt}
# and $LOE_RECEIPTS/probe-<UTC time>/queue.txt. Usage: HRR_REF=<commit> slurm/probe-partitions.sh
set -u
umask 077
SLURM_SUBMIT_DIR="$PWD"
# shellcheck source=slurm/env.sh
. slurm/env.sh
[ "$(realpath "$PWD")" = "$(realpath "$LOE_REPO")" ] || { echo "run from $LOE_REPO" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "uncommitted changes" >&2; exit 1; }
export LOE_PROBE_BATCH="probe-$(date -u +%Y%m%dT%H%M%SZ)" HRR_REF="${HRR_REF:?}"
out="$LOE_RECEIPTS/$LOE_PROBE_BATCH"
mkdir -p "$out"
for p in $(sinfo -h -o %P | tr -d '*'); do
    whole="$(sbatch --test-only -p "$p" -N1 -n1 --exclusive -t 03:00:00 --wrap=true 2>&1 | tail -1)"
    printf '%s whole_node_test: %s\n' "$p" "$whole" >>"$out/queue.txt"
    printf '%s probe_job=%s\n' "$p" "$(sbatch --parsable -p "$p" slurm/probe-node.sbatch 2>&1)" >>"$out/queue.txt"
done
cat "$out/queue.txt"

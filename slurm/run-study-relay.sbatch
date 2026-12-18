#!/bin/bash
#SBATCH --job-name=loe-study
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=160G
#SBATCH --time=24:00:00
#SBATCH --exclude=x3002c0s20b3m0
#SBATCH --output=../receipts/slurm-%x-%j.out

# slurm/run-study.sbatch, unchanged, for a study whose model is served elsewhere and reached through
# tools/relay: wait until the relay answers on 127.0.0.1:$LOE_RELAY_PORT, then run the study.
# Start the relay into this job as soon as it runs (tools/relay/README.md). If the relay is not up
# within LOE_RELAY_WAIT_MIN minutes (default 30), the job stops before anything starts.
port="${LOE_RELAY_PORT:-18000}"
wait_min="${LOE_RELAY_WAIT_MIN:-30}"
deadline=$(($(date +%s) + wait_min * 60))
echo "relay-gate: job=${SLURM_JOB_ID:-} node=$(hostname) waiting for 127.0.0.1:$port ($(date -Is))"
until curl -sf -m 10 "http://127.0.0.1:$port/v1/models" >/dev/null; do
    if [ "$(date +%s)" -ge "$deadline" ]; then
        echo "relay-gate: no relay after $wait_min min; nothing started"
        exit 1
    fi
    sleep 10
done
echo "relay-gate: relay up ($(date -Is)): $(curl -sf -m 10 "http://127.0.0.1:$port/v1/models" | head -c 300)"
exec bash "$SLURM_SUBMIT_DIR/slurm/run-study.sbatch"

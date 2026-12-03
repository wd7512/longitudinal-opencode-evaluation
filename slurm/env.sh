# shellcheck shell=bash
# Fixed settings shared by every job in this folder. Change them only in a commit, and record
# the reason in docs/how-to/how-to-run-on-isambard.md. Sourced by the .sbatch scripts.

# Host: Isambard 3 MACS, AMD EPYC Milan (x86_64), 64 of a node's 256 CPUs and 160 GB.
# milan refuses whole-node jobs; these must match the #SBATCH lines in every job that sources common.sh.
# 64 CPUs: a block runs at most 4 trials of tasks declaring 1-4 CPUs. At 32, a speedup task's oracle
# (algotune-optimize-matrix-sqrt) failed twice with other tasks running and passed alone (92829,
# 92852, 92903). Containers are not CPU-capped here, so tasks see all 64 (nproc, make -j); every job
# uses the same count, and HRR refuses a run whose machine check saw a different one. 160 GB covers a block's worst case: 4 trials of an 8 GB
# task each killed by HRR at 4x (128 GB) plus about 10 GB for Docker and HRR, so HRR's watchdog
# acts before Slurm's OOM killer; the measured peak was 73 GB (job 92493). Machine checks ask for
# 96 GB: oracle and do-nothing trials need far less. HRR reads the node's total memory, not the job's.
LOE_PARTITION=milan
LOE_CPUS=64
LOE_MEM_MB=163840
LOE_CHECK_MACHINE_MEM_MB=98304
LOE_ARCH=x86_64

# Tools. uv is the pre-staged static build; its tarball sha256 is checked before use.
LOE_UV_DIR="$SCRATCHDIR/tools/uv-x86_64-unknown-linux-gnu"
LOE_UV_TARBALL="$SCRATCHDIR/tools/uv-x86_64-unknown-linux-gnu.tar.gz"
LOE_UV_SHA256=745765a3b6e360ad76743599ae5c42e9278c7edf8bbff9fc76d05bf2623a04dd
LOE_UV_VERSION="uv 0.12.13"

# Docker engine, as started by HRR's scripts/slurm/docker-engine.sh. No fallbacks:
# a node that cannot provide exactly this engine fails the job instead of changing it.
export HRR_ENGINE=rootless-docker
export HRR_STORAGE_DRIVER=overlay2
export HRR_DOCKER_VERSION=29.9.3
export HRR_COMPOSE_VERSION=2.39.4

# Persistent locations on Lustre scratch. Docker data and work folders stay on node-local /tmp.
LOE_ROOT="$SCRATCHDIR/loe"
LOE_REPO="$LOE_ROOT/repo"
LOE_RECEIPTS="$LOE_ROOT/receipts"
LOE_IMAGE_CACHE="$LOE_ROOT/image-cache"
LOE_ENV_FILE="$SCRATCHDIR/.secrets/loe-opencode-go.env"

# Refuse to run unless everything above holds; then print the identity lines for summary.txt.
loe_preflight() {
    local fail=0 mem_mb="$LOE_MEM_MB"
    [ "$job_kind" = check-machine ] && mem_mb="$LOE_CHECK_MACHINE_MEM_MB"
    [ "$(uname -m)" = "$LOE_ARCH" ] || { echo "refusing: arch $(uname -m) != $LOE_ARCH"; fail=1; }
    [ "${SLURM_JOB_PARTITION:-}" = "$LOE_PARTITION" ] || { echo "refusing: partition ${SLURM_JOB_PARTITION:-none} != $LOE_PARTITION"; fail=1; }
    [ "${SLURM_CPUS_PER_TASK:-}" = "$LOE_CPUS" ] || { echo "refusing: cpus ${SLURM_CPUS_PER_TASK:-none} != $LOE_CPUS"; fail=1; }
    [ "${SLURM_MEM_PER_NODE:-}" = "$mem_mb" ] || { echo "refusing: mem ${SLURM_MEM_PER_NODE:-none} != $mem_mb"; fail=1; }
    [ -z "$(git -C "$LOE_REPO" status --porcelain)" ] || { echo "refusing: $LOE_REPO has uncommitted changes"; fail=1; }
    [ "$(sha256sum "$LOE_UV_TARBALL" | cut -d' ' -f1)" = "$LOE_UV_SHA256" ] || { echo "refusing: uv tarball checksum"; fail=1; }
    [ "$("$LOE_UV_DIR/uv" --version | cut -d' ' -f1-2)" = "$LOE_UV_VERSION" ] || { echo "refusing: uv version"; fail=1; }
    [ "$fail" = 0 ] || return 1
    printf 'study_commit=%s\n' "$(git -C "$LOE_REPO" rev-parse HEAD)"
    printf 'node=%s partition=%s arch=%s cpus=%s mem_mb=%s cpu_model=%s\n' "$(hostname)" "$SLURM_JOB_PARTITION" "$(uname -m)" \
        "$SLURM_CPUS_PER_TASK" "$SLURM_MEM_PER_NODE" "$(lscpu | sed -n 's/^Model name: *//p' | tr ' ' _)"
    printf 'uv=%s docker=%s compose=%s engine=%s storage=%s\n' "$LOE_UV_VERSION" \
        "$HRR_DOCKER_VERSION" "$HRR_COMPOSE_VERSION" "$HRR_ENGINE" "$HRR_STORAGE_DRIVER"
}

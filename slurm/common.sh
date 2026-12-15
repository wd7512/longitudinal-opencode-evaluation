# shellcheck shell=bash
# Job prologue shared by the .sbatch scripts. Expects $job_kind. Sets $job_id, $receipt, $work,
# $log, $hrr_commit and $hrr_src, starts nothing. Submit every job from $LOE_REPO.
set -u
umask 077
job_id="${SLURM_JOB_ID:?run this under Slurm}"
# shellcheck source=slurm/env.sh
. "${SLURM_SUBMIT_DIR:?}/slurm/env.sh"
# A study folder may hold mem-mb.txt: its job memory in MB, instead of LOE_MEM_MB (submit with the same --mem).
study_mem_file="$LOE_REPO/inputs/studies/${LOE_STUDY:-none}/mem-mb.txt"
[ -f "$study_mem_file" ] && LOE_MEM_MB="$(cat "$study_mem_file")"
# And partition.txt: its partition, instead of LOE_PARTITION (submit with the same -p).
study_partition_file="$LOE_REPO/inputs/studies/${LOE_STUDY:-none}/partition.txt"
[ -f "$study_partition_file" ] && LOE_PARTITION="$(cat "$study_partition_file")"
if [ "$(realpath "$SLURM_SUBMIT_DIR")" != "$(realpath "$LOE_REPO")" ]; then
    echo "refusing: submit from $LOE_REPO, not $SLURM_SUBMIT_DIR" >&2
    exit 1
fi
receipt="$LOE_RECEIPTS/$job_kind-$job_id"
work="/tmp/loe-$job_kind-$job_id"
log="$receipt/engine.log"
mkdir -p "$receipt" "$work/tmp" "$work/bin"
export TMPDIR="$work/tmp" DOCKER_CONFIG="$work/docker-config"
export PATH="$work/bin:$LOE_UV_DIR:$PATH"
export UV_CACHE_DIR="$work/uv-cache" UV_TOOL_DIR="$work/uv-tools" UV_TOOL_BIN_DIR="$work/bin"
export UV_PYTHON_PREFERENCE=only-managed

{
    printf 'job=%s kind=%s started=%s\n' "$job_id" "$job_kind" "$(date -Is)"
    loe_preflight
} >"$receipt/summary.txt" 2>&1 || { cat "$receipt/summary.txt" >&2; exit 1; }

# HRR: the study's own hrr-ref.txt if it has one, else inputs/hrr-ref.txt, or HRR_REF (a full
# 40-hex commit) only for release qualification.
hrr_ref_file="$LOE_REPO/inputs/studies/${LOE_STUDY:-none}/hrr-ref.txt"
[ -f "$hrr_ref_file" ] || hrr_ref_file="$LOE_REPO/inputs/hrr-ref.txt"
hrr_ref="${HRR_REF:-$(cat "$hrr_ref_file")}"
hrr_src="$work/hrr-src"
# A commit only on a deleted branch (such as a merged pull request's) is not cloned; fetch it by id.
git clone --quiet https://github.com/wd7512/harbor-research-runner "$hrr_src" \
    && { git -C "$hrr_src" checkout --quiet "$hrr_ref" 2>/dev/null \
        || { git -C "$hrr_src" fetch --quiet origin "$hrr_ref" && git -C "$hrr_src" checkout --quiet "$hrr_ref"; }; } \
    || { echo "refusing: cannot check out HRR $hrr_ref" >&2; exit 1; }
hrr_commit="$(git -C "$hrr_src" rev-parse HEAD)"
printf 'hrr_ref=%s hrr_commit=%s\n' "$hrr_ref" "$hrr_commit" >>"$receipt/summary.txt"

# shellcheck source=/dev/null
. "$hrr_src/scripts/slurm/docker-engine.sh"
# shellcheck source=/dev/null
. "$hrr_src/scripts/slurm/registry.sh"

# Run a command inside a rootlesskit user namespace (as namespace root, which owns the mapped
# subuids), so it can read and delete files that rootless containers wrote.
loe_userns() {
    "$work/docker-rootless-extras/rootlesskit" --net=host "$@"
}

# Copy each run folder from node-local /tmp to scratch, reading subuid-owned files through the user
# namespace. Ownership is not kept: scratch (Lustre) refuses chown to mapped subuids. Each folder is
# copied to <name>.copying and then swapped in, so the scratch copy mirrors the node (folders HRR
# moved, such as set-aside trials, do not linger) and a failed copy leaves the previous one intact.
loe_copy_runs() {
    local src name copying failed=0
    mkdir -p "$2"
    for src in "$1"/*/; do
        [ -d "$src" ] || continue
        name="$(basename "$src")"
        case "$name" in *.copying) continue ;; esac
        copying="$2/$name.copying"
        if [ -e "$copying" ]; then chmod -R u+w "$copying"; rm -rf "$copying"; fi
        if loe_userns cp -r --preserve=mode,timestamps "$src" "$copying" >>"$log" 2>&1; then
            if [ -e "$2/$name" ]; then chmod -R u+w "$2/$name"; rm -rf "$2/$name"; fi
            mv "$copying" "$2/$name"
        else
            failed=1
            echo "warning: copy $src -> $2/$name failed; previous copy kept, partial copy in $copying" >>"$receipt/summary.txt"
        fi
    done 2>>"$log"
    return "$failed"
}

# True when the run's latest halt (this pass, not an earlier one of a resumed run) is a quota halt.
loe_quota_halt() {
    python3 - "$1" <<'PY'
import json, sys
halts = []
with open(sys.argv[1]) as events:
    for line in events:
        event = json.loads(line)
        if event.get("type") == "halt":
            halts.append(event)
sys.exit(0 if halts and halts[-1].get("reason") == "quota_exhausted" else 1)
PY
}

loe_cleanup() {
    stop_docker_engine
    # Rootless Docker writes image layers and container files as mapped subuids, which only a
    # process inside a rootlesskit user namespace can delete.
    if [ -x "$work/docker-rootless-extras/rootlesskit" ]; then
        loe_userns rm -rf "$work/data" "$work/exec" "$work/runs" >>"$log" 2>&1 \
            || echo "warning: rootless data not fully removed" >>"$receipt/summary.txt"
    fi
    chmod -R u+w "$work" 2>/dev/null || true
    rm -rf "$work" 2>>"$log"
    if [ -e "$work" ]; then
        echo "warning: $work left on $(hostname)" >>"$receipt/summary.txt"
    else
        echo "work_removed=1" >>"$receipt/summary.txt"
    fi
    printf 'finished=%s\n' "$(date -Is)" >>"$receipt/summary.txt"
}

loe_start_engine() {
    if ! start_docker_engine; then
        echo "engine=none" >>"$receipt/summary.txt"
        return 1
    fi
    if [ "$engine_selected" != "$HRR_ENGINE" ] || [ "$engine_storage_driver" != "$HRR_STORAGE_DRIVER" ]; then
        printf 'refusing: engine %s/%s, expected %s/%s\n' "$engine_selected" "$engine_storage_driver" \
            "$HRR_ENGINE" "$HRR_STORAGE_DRIVER" >>"$receipt/summary.txt"
        return 1
    fi
    printf 'engine=%s storage_driver=%s docker=%s\n' "$engine_selected" "$engine_storage_driver" \
        "$(docker version --format '{{.Server.Version}}')" >>"$receipt/summary.txt"
}

# stage NAME CMD...: log to NAME.log, record NAME=exit code.
stage() {
    local name=$1 rc
    shift
    "$@" >"$receipt/$name.log" 2>&1
    rc=$?
    printf '%s=%s\n' "$name" "$rc" >>"$receipt/summary.txt"
    return "$rc"
}

# Install hrr at $hrr_commit into the job-local tool folder.
loe_install_hrr() {
    stage install uv tool install --quiet \
        "harbor-research-runner @ git+https://github.com/wd7512/harbor-research-runner@$hrr_commit" || return 1
    echo "hrr=$(hrr --version 2>&1)" >>"$receipt/summary.txt"
}

# Export the model key from the mode-600 key file without echoing it.
loe_load_key() {
    if [ "$(stat -c %a "$LOE_ENV_FILE")" != 600 ]; then
        echo "refusing: $LOE_ENV_FILE must have mode 600" >>"$receipt/summary.txt"
        return 1
    fi
    set -a
    # shellcheck disable=SC1090
    . "$LOE_ENV_FILE"
    set +a
}

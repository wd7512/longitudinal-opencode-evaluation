#!/bin/bash
#SBATCH --job-name=loe-repeat-verifier
#SBATCH --partition=milan
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=64
#SBATCH --mem=160G
#SBATCH --time=02:00:00
#SBATCH --output=../receipts/slurm-%x-%j.out

# Re-runs one task's verifier many times on saved patches, to tell a flaky test from a real failure.
#   LOE_REPEAT_JOB=<file name in inputs/repeat-verifier/>  a bash file setting task, tasks_commit,
#   image_archive (in the image cache), runs, parallel and patches (an array of name=path; path is
#   under $LOE_ROOT, or "solution" for the task's reference solution).
# The verifier image is built from the task's tests/ folder at tasks_commit, as the study builds it.
# Each run is a fresh container with no network running /tests/test.sh on one patch, as the
# trial's verifier did. Writes results.tsv (patch, run, reward, failing tests) to the receipt.
# Makes no model requests. See docs/how-to/how-to-run-on-isambard.md.
job_kind=repeat-verifier
# shellcheck source=slurm/common.sh
. "$SLURM_SUBMIT_DIR/slurm/common.sh"
spec="$LOE_REPO/inputs/repeat-verifier/${LOE_REPEAT_JOB:?set LOE_REPEAT_JOB}"
# shellcheck source=/dev/null
. "$spec" || exit 1
printf 'spec=%s task=%s tasks_commit=%s runs=%s parallel=%s\n' "$LOE_REPEAT_JOB" "$task" "$tasks_commit" "$runs" "$parallel" >>"$receipt/summary.txt"
trap loe_cleanup EXIT
loe_start_engine || exit 1
stage load docker load -i "$LOE_IMAGE_CACHE/$image_archive" || exit 1
tasks="$work/tasks"
git clone --quiet https://github.com/wd7512/longitudinal-opencode-tasks "$tasks" \
    && git -C "$tasks" checkout --quiet "$tasks_commit" || { echo "refusing: cannot check out tasks $tasks_commit" >>"$receipt/summary.txt"; exit 1; }
image="loe-repeat-verifier:$job_id"
stage build docker build -t "$image" "$tasks/$task/tests" || exit 1

mkdir -p "$work/patches" "$work/out"
for entry in "${patches[@]}"; do
    name="${entry%%=*}"
    path="${entry#*=}"
    if [ "$path" = solution ]; then src="$tasks/$task/solution/solution.patch"; else src="$LOE_ROOT/$path"; fi
    cp "$src" "$work/patches/$name.patch" || { echo "refusing: no patch $src" >>"$receipt/summary.txt"; exit 1; }
    printf 'patch %s %s sha256=%s\n' "$name" "$path" "$(sha256sum <"$src" | cut -c1-16)" >>"$receipt/summary.txt"
done

one() {
    local name=$1 i=$2 out="$work/out/$1/$2" reward failing
    mkdir -p "$out/artifacts" "$out/verifier"
    cp "$work/patches/$name.patch" "$out/artifacts/model.patch"
    docker run --rm --network none -v "$out/artifacts:/logs/artifacts" -v "$out/verifier:/logs/verifier" \
        "$image" bash /tests/test.sh >"$out/stdout.txt" 2>&1
    reward="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["reward"])' "$out/verifier/reward.json" 2>/dev/null || echo none)"
    failing="$(sed -n 's/^_\{3,\} \(test_[^ ]*\) _\{3,\}$/\1/p' "$out/stdout.txt" | sort -u | paste -sd, -)"
    printf '%s\t%s\t%s\t%s\n' "$name" "$i" "$reward" "${failing:--}"
}
export -f one
export work image
printf 'patch\trun\treward\tfailing\n' >"$receipt/results.tsv"
for entry in "${patches[@]}"; do
    for i in $(seq 1 "$runs"); do printf '%s %s\n' "${entry%%=*}" "$i"; done
done | xargs -P "$parallel" -n 2 bash -c 'one "$0" "$1"' >>"$receipt/results.tsv"
python3 - "$receipt/results.tsv" >>"$receipt/summary.txt" <<'PY'
import collections, csv, sys
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
by = collections.defaultdict(list)
for row in rows:
    by[row["patch"]].append(row)
for name, items in by.items():
    rewards = collections.Counter(row["reward"] for row in items)
    failing = collections.Counter(t for row in items if row["failing"] != "-" for t in row["failing"].split(","))
    print(f"{name}: runs={len(items)} rewards={dict(rewards)} failing={dict(failing)}")
PY
echo "overall=0" >>"$receipt/summary.txt"

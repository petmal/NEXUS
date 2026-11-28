#!/usr/bin/env bash
# Run from the feature checkout. The default preflight makes no provider calls.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
repo=$(git -C "$here" rev-parse --show-toplevel)
mode=${1:---preflight-only}
case $mode in
  --preflight-only|--pilot) ;;
  *) echo "Usage: $0 [--preflight-only|--pilot] [astra|flash|both]" >&2; exit 2 ;;
esac
case ${2:-both} in
  both) models=(astra flash) ;;
  astra|flash) models=("$2") ;;
  *) echo "Choose astra, flash or both." >&2; exit 2 ;;
esac
matrix="$repo/docs/artifact-transfer-matrix.json"
base=${OUTPUT_ROOT:-"$HOME/Downloads"}
mkdir -p -- "$base"
out=$(mktemp -d "$(cd -- "$base" && pwd -P)/nexus-artifact-transfer.XXXXXXXX")
printf 'Trial output: %s\n' "$out"
git -C "$repo" rev-parse HEAD > "$out/revision.txt"
cp -- "$matrix" "$out/matrix.json"
if [[ $mode == --preflight-only ]]; then
  (cd "$repo" && uv run --frozen --all-extras --python 3.14.7 python -m nexus.evaluation.artifact_transfer preflight) < "$matrix" | tee "$out/preflight.json"
  exit 0
fi

mt_dir=$(cd -- "${MINDTRIAL_DIR:-"$HOME/MindTrial"}" && pwd -P)
mt="$mt_dir/mindtrial"
"$mt" version | tee "$out/mindtrial-version.txt"
rev=$(<"$out/revision.txt")
git -C "$repo" diff --quiet HEAD -- src examples/mindtrial docs/artifact-transfer-matrix.json Dockerfile || {
  echo "Commit trial source/config changes on the feature branch so the host and image agree." >&2; exit 1; }
git -C "$repo" archive "$rev" | docker build --build-arg "VCS_REF=$rev" --iidfile "$out/image-id" -
image=$(<"$out/image-id")
docker run --rm -i --network none --entrypoint python "$image" -m nexus.evaluation.artifact_transfer preflight < "$matrix" > "$out/preflight.json"
failed=0
for model in "${models[@]}"; do
  for stage in controls trial; do
    run="$out/$model/$stage"
    python3 "$here/artifact-transfer-runner.py" prepare "$run" "$model" "$stage" "$image"
    # Apply a shared SELinux label only to this new dedicated audit directory.
    docker run --rm --network none -v "$run/private-audits:/audits:z" --entrypoint python "$image" \
      -c 'from pathlib import Path; p=Path("/audits/write-check"); p.touch(exist_ok=False); p.unlink()'
    rc=0
    (cd "$mt_dir" && "$mt" -config="$run/config.yaml" -tasks="$run/tasks.yaml" \
      --debug --interactive=false --json --evaluation-seed=nexus-artifact-transfer-v1 run) || rc=$?
    options=()
    if [[ $stage == controls ]]; then options+=(--require-controls); fi
    if ! docker run --rm --network none -v "$run/private-audits:/audits:ro" --entrypoint python \
      "$image" -m nexus.evaluation.artifact_transfer audits /audits > "$run/verified-attempts.json" ||
      ! python3 "$here/artifact-transfer-runner.py" summarize "$run" "${options[@]}" || (( rc )); then
      echo "$model $stage did not complete cleanly. Retained output: $run" >&2
      failed=1
      break
    fi
  done
done
exit "$failed"

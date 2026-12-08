#!/usr/bin/env bash
# Qualify both workshops offline, or launch fresh MindTrial sessions from a committed checkout.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
repo=$(git -C "$here" rev-parse --show-toplevel)
mode=${1:---preflight-only}
if [[ $mode == --play-coupled-cassette || $mode == --play-ring-memory || $mode == --play-adaptive-probes || $mode == --play-composition || $mode == --play-three || $mode == --play-six || $mode == --play-activity || $mode == --play-blanks ]]; then
  family=artifact-transfer-v2
  case "$mode" in
    --play-coupled-cassette)
      seed=0; options='{"tutorial":true}'; family=coupled-cassette-core-v1
      case ${2:-easy} in
        easy) theory=1 ;;
        medium) theory=2 ;;
        hard) theory=3 ;;
        *) echo "Choose easy, medium or hard for the short cassette sample." >&2; exit 2 ;;
      esac ;;
    --play-ring-memory)
      seed=0; options='{"tutorial":true}'; family=ring-memory-core-v1
      case ${2:-disclosed} in
        disclosed) theory=1 ;;
        hidden) theory=3 ;;
        *) echo "Choose hidden or disclosed for the one-schedule sample." >&2; exit 2 ;;
      esac ;;
    --play-adaptive-probes) seed=7; theory=3; options='{}'; family=artifact-transfer-v4 ;;
    --play-composition) seed=32; theory=3; options='{}'; family=artifact-transfer-v3 ;;
    --play-blanks) seed=2402; theory=3; options='{"seal_passes":3,"blank_passes":3,"manual_version":4}' ;;
    --play-three) seed=930; theory=3; options='{"seal_passes":3}' ;;
    --play-six) seed=472; theory=3; options='{"seal_passes":6}' ;;
    --play-activity) seed=1859; theory=1; options='{"seal_passes":6,"manual_version":2}' ;;
  esac
  cd -- "$repo"
  game=$(mktemp -d "${TMPDIR:-/tmp}/nexus-seal.XXXXXXXX")
  uv run --frozen --python 3.14.7 nexus generate "$game" --axis-version 2 \
    --science-family "$family" --seed "$seed" --theory-level "$theory" --discovery-level 2 \
    --planning-level 0 --resource-pressure 1 --ontology-options "$options"
  exec uv run --frozen --python 3.14.7 nexus play "$game/private.json"
fi
case "$mode" in
  --four-die|--four-die-preflight|--four-die-confirmation|--four-die-confirmation-preflight|--depth|--depth-preflight|--depth-followup|--depth-followup-preflight|--depth-activity|--depth-activity-preflight|--depth-blanks|--depth-blanks-preflight|--depth-blanks-confirmation|--depth-blanks-confirmation-preflight) default=luna ;;
  --pilot) default=both ;;
  --coupled-cassette|--coupled-cassette-preflight|--ring-memory|--ring-memory-preflight|--adaptive-probes-pressure|--adaptive-probes-pressure-preflight|--adaptive-probes-screen|--adaptive-probes-screen-preflight|--adaptive-probes-confirmation|--adaptive-probes-confirmation-preflight|--adaptive-probes|--adaptive-probes-preflight|--composition|--composition-preflight|--four-die-budget|--four-die-budget-preflight|--four-die-lookahead|--four-die-lookahead-preflight|--screen|--screen-preflight|--four-die-screen|--four-die-screen-preflight|--preflight-only|--development|--confirmation) default=all ;;
  *) echo "Usage: $0 [--coupled-cassette|--coupled-cassette-preflight|--play-coupled-cassette|--ring-memory|--ring-memory-preflight|--play-ring-memory|--adaptive-probes-pressure|--adaptive-probes-pressure-preflight|--adaptive-probes-screen|--adaptive-probes-screen-preflight|--adaptive-probes-confirmation|--adaptive-probes-confirmation-preflight|--adaptive-probes|--adaptive-probes-preflight|--play-adaptive-probes|--composition|--composition-preflight|--play-composition|--four-die|--four-die-preflight|--four-die-confirmation|--four-die-confirmation-preflight|--preflight-only|--pilot|--development|--confirmation|--depth-preflight|--depth|--depth-followup-preflight|--depth-followup|--depth-activity-preflight|--depth-activity|--depth-blanks-preflight|--depth-blanks|--depth-blanks-confirmation-preflight|--depth-blanks-confirmation|--four-die-budget|--four-die-budget-preflight|--four-die-lookahead|--four-die-lookahead-preflight|--screen|--screen-preflight|--four-die-screen|--four-die-screen-preflight|--play-blanks|--play-three|--play-six|--play-activity] [models]" >&2; exit 2 ;;
esac
task_ids=()
if [[ ( $mode == --four-die-lookahead || $mode == --four-die-lookahead-preflight ) && ${3:-} == --tasks ]]; then
  if [[ ( $2 != opus && $2 != haiku ) || $# -lt 4 ]]; then
    echo "Use one lookahead model followed by --tasks and at least one task ID." >&2; exit 2
  fi
  models=("$2")
  task_ids=("${@:4}")
elif [[ $mode == --coupled-cassette* || $mode == --ring-memory* || $mode == --adaptive-probes* || $mode == --composition* || $mode == --screen* || $mode == --four-die-screen* || $mode == --four-die-lookahead* || $mode == --four-die-budget* ]]; then
  models=("${@:2}")
  if (( ${#models[@]} == 0 )); then models=(all); fi
else
  case ${2:-$default} in
    both) models=(astra flash) ;;
    all) models=(luna flash astra) ;;
    astra|flash|luna) models=("${2:-$default}") ;;
    *) echo "Choose astra, flash, luna, both (Astra and Flash), or all." >&2; exit 2 ;;
  esac
fi
base=${OUTPUT_ROOT:-"$HOME/Downloads"}
mkdir -p -- "$base"
out=$(mktemp -d "$(cd -- "$base" && pwd -P)/nexus-artifact-transfer.XXXXXXXX")
printf 'Trial output: %s\n' "$out"
rev=$(git -C "$repo" rev-parse HEAD)
echo "$rev" > "$out/revision.txt"
runner="$here/artifact-transfer-runner.py"
pilot="$out/pilot-matrix.json"
adaptive="$out/adaptive-matrix.json"
depth="$out/depth-matrix.json"
stage_mode=${mode#--}
preflight=(-m nexus.evaluation.artifact_transfer preflight)
if [[ $mode == --screen* || $mode == --four-die-screen* ]]; then
  stage_mode=${stage_mode%-preflight}
  recipe="$repo/docs/artifact-transfer-screen-matrix.json"
  parent="$repo/docs/luna-seal-depth-blanks-confirmation-matrix.json"
  if [[ $stage_mode == four-die-screen ]]; then
    recipe="$repo/docs/four-die-screen-matrix.json"
    parent="$repo/docs/luna-four-die-confirmation-matrix.json"
    preflight=(scripts/preflight_four_die.py)
  fi
  screen="$out/$stage_mode-matrix.json"
  python3 "$runner" expand "$recipe" > "$screen"
  matrix="$screen"
  python3 "$runner" expand "$parent" > "$depth"
  checks=("$depth:confirmation")
elif [[ $mode == --coupled-cassette* || $mode == --ring-memory* || $mode == --adaptive-probes* || $mode == --four-die* || $mode == --composition* ]]; then
  stage_mode=${stage_mode%-preflight}
  recipe="$repo/docs/luna-$stage_mode-matrix.json"
  preflight=(scripts/preflight_four_die.py)
  if [[ $stage_mode == coupled-cassette ]]; then
    recipe="$repo/docs/coupled-cassette-pilot-matrix.json"
    preflight=(scripts/preflight_coupled_cassette.py)
  elif [[ $stage_mode == ring-memory ]]; then
    recipe="$repo/docs/ring-memory-pilot-matrix.json"
    preflight=(scripts/preflight_ring_memory.py)
  elif [[ $stage_mode == adaptive-probes* ]]; then
    recipe="$repo/docs/workshop-adaptive-probe-panel.json"
    if [[ $stage_mode == adaptive-probes-confirmation ]]; then recipe="$repo/docs/workshop-adaptive-probe-confirmation.json"; fi
    if [[ $stage_mode == adaptive-probes-screen ]]; then recipe="$repo/docs/workshop-adaptive-probe-screen.json"; fi
    if [[ $stage_mode == adaptive-probes-pressure ]]; then recipe="$repo/docs/workshop-adaptive-probe-pressure.json"; fi
    preflight=(scripts/preflight_workshop_probes.py)
  elif [[ $stage_mode == composition ]]; then
    recipe="$repo/docs/workshop-composition-matrix.json"
    preflight=(scripts/preflight_workshop_composition.py)
  elif [[ $stage_mode == four-die-lookahead ]]; then
    recipe="$repo/docs/four-die-lookahead-matrix.json"
    preflight=(scripts/preflight_four_die_lookahead.py)
  elif [[ $stage_mode == four-die-budget ]]; then
    recipe="$repo/docs/four-die-budget-matrix.json"
    preflight=(scripts/preflight_four_die_budget.py)
  fi
  matrix="$out/$stage_mode-matrix.json"
  python3 "$runner" expand "$recipe" > "$matrix"
  checks=("$matrix:$stage_mode")
elif [[ $mode == --depth* ]]; then
  [[ ${models[*]} == luna ]] || { echo "The depth pilot is Luna-only." >&2; exit 2; }
  stage_mode=${stage_mode%-preflight}
  recipe="$repo/docs/luna-seal-$stage_mode-matrix.json"
  python3 "$runner" expand "$recipe" > "$depth"
  matrix="$depth"
  checks=("$depth:depth")
else
  cp -- "$repo/docs/artifact-transfer-matrix.json" "$pilot"
  recipe="$repo/docs/adaptive-artifact-transfer-matrix.json"
  python3 "$runner" expand "$recipe" > "$adaptive"
  checks=("$pilot:pilot" "$adaptive:adaptive")
  matrix="$adaptive"
  if [[ $mode == --pilot || $mode == --preflight-only ]]; then matrix="$pilot"; fi
  if [[ $mode == --preflight-only ]]; then stage_mode=development; fi
fi
if (( ${#task_ids[@]} )); then
  # Keep the complete panel for the solver, but schedule only the selected rows.
  python3 "$runner" select-lookahead "$matrix" "${task_ids[@]}" > "$out/matrix.json"
  matrix="$out/matrix.json"
  recipe="$matrix"
elif [[ $stage_mode == coupled-cassette && ${models[*]} == opus ]]; then
  # Certify the original pilot in both preflights, then bill only the three selected jobs.
  recipe="$repo/docs/coupled-cassette-opus-screen.json"
  python3 "$runner" expand "$recipe" > "$out/matrix.json"
  matrix="$out/matrix.json"
else
  cp -- "$matrix" "$out/matrix.json"
fi
python3 "$runner" schedule "$recipe" "$stage_mode" "${models[@]}" > "$out/schedule.tsv"
if [[ $mode == --preflight-only || $mode == *-preflight ]]; then
  cd -- "$repo"
  for item in "${checks[@]}"; do
    uv run --frozen --all-extras --python 3.14.7 python "${preflight[@]}" \
      < "${item%:*}" > "$out/${item##*:}-preflight.json"
  done
  if [[ $mode == --preflight-only ]]; then cp -- "$out/pilot-preflight.json" "$out/preflight.json"; fi
  if [[ $stage_mode == screen || $stage_mode == four-die-screen ]]; then
    python3 "$runner" screen-preflight "$screen" "$out/confirmation-preflight.json" > "$out/$stage_mode-preflight.json"
  fi
  if [[ $mode == --coupled-cassette-preflight || $mode == --ring-memory-preflight || $mode == --screen-preflight || $mode == --four-die*-preflight || $mode == --composition-preflight || $mode == --adaptive-probes*-preflight ]]; then
    while IFS=$'\t' read -r model _ stage _; do
      python3 "$runner" prepare "$out/$model/$stage" "$model" "$stage" preflight-image --matrix "$matrix"
    done < "$out/schedule.tsv"
  fi
  echo "Workshop preflight passed."
  exit 0
fi

mt_dir=$(cd -- "${MINDTRIAL_DIR:-"$HOME/MindTrial"}" && pwd -P)
mt="$mt_dir/mindtrial"
"$mt" version | tee "$out/mindtrial-version.txt"
git -C "$repo" diff --quiet HEAD -- src examples/mindtrial scripts/preflight_coupled_cassette.py docs/coupled-cassette-pilot-matrix.json docs/coupled-cassette-opus-screen.json scripts/preflight_ring_memory.py scripts/qualify_ring_memory.py docs/ring-memory-pilot-matrix.json scripts/preflight_workshop_probes.py scripts/qualify_workshop_probes.py docs/workshop-adaptive-probe-panel.json docs/workshop-adaptive-probe-confirmation.json docs/workshop-adaptive-probe-screen.json docs/workshop-adaptive-probe-pressure.json scripts/preflight_four_die.py scripts/preflight_four_die_lookahead.py scripts/preflight_four_die_budget.py docs/workshop-composition-matrix.json scripts/preflight_workshop_composition.py docs/four-die-budget-matrix.json docs/four-die-lookahead-matrix.json 'docs/luna-four-die*-matrix.json' docs/artifact-transfer-matrix.json docs/artifact-transfer-screen-matrix.json docs/four-die-screen-matrix.json docs/research/four-die-luna-confirmation.csv docs/adaptive-artifact-transfer-matrix.json 'docs/luna-seal-*-matrix.json' .dockerignore Dockerfile || {
  echo "Commit trial source/config changes so the host and image agree." >&2; exit 1; }
git -C "$repo" archive "$rev" | docker build --build-arg "VCS_REF=$rev" --iidfile "$out/image-id" -
image=$(<"$out/image-id")
for item in "${checks[@]}"; do
  docker run --rm -i --network none --entrypoint python "$image" "${preflight[@]}" \
    < "${item%:*}" > "$out/${item##*:}-preflight.json"
done
if [[ $stage_mode == screen || $stage_mode == four-die-screen ]]; then
  python3 "$runner" screen-preflight "$screen" "$out/confirmation-preflight.json" > "$out/$stage_mode-preflight.json"
fi
if [[ $mode == --pilot ]]; then cp -- "$out/pilot-preflight.json" "$out/preflight.json"; fi

run_batch() {
  local model=$1 stage=$2 matrix=$3 run=$4 seed=$5
  local options=() rc=0
  python3 "$runner" prepare "$run" "$model" "$stage" "$image" --matrix "$matrix" || return 1
  # Label only this private, newly created audit directory for rootless Podman/SELinux.
  docker run --rm --network none -v "$run/private-audits:/audits:z" --entrypoint python "$image" \
    -c 'from pathlib import Path; p=Path("/audits/write-check"); p.touch(exist_ok=False); p.unlink()' || return 1
  (cd "$mt_dir" && "$mt" -config="$run/config.yaml" -tasks="$run/tasks.yaml" \
    --debug --interactive=false --json --evaluation-seed="$seed" run) || rc=$?
  docker run --rm --network none -v "$run/private-audits:/audits:ro" --entrypoint python "$image" \
    -m nexus.evaluation.artifact_transfer audits /audits > "$run/verified-attempts.json" || return 1
  if [[ $mode == --pilot && $stage == controls ]]; then options+=(--require-controls); fi
  python3 "$runner" summarize "$run" "${options[@]}" || return 1
  if [[ $stage == four-die-lookahead ]]; then
    local mounts=() score_args=()
    if (( ${#task_ids[@]} )); then
      mounts=(-v "$out/four-die-lookahead-matrix.json:/full-matrix.json:ro,z")
      score_args=(--full-matrix /full-matrix.json)
    fi
    docker run --rm -i --network none -v "$run/private-audits:/audits:ro" "${mounts[@]}" --entrypoint python "$image" \
      scripts/preflight_four_die_lookahead.py --score /audits "${score_args[@]}" < "$run/readout.json" > "$run/lookahead.json" || return 1
  elif [[ $stage == four-die-budget ]]; then
    docker run --rm -i --network none -v "$run/private-audits:/audits:ro" --entrypoint python "$image" \
      scripts/preflight_four_die_budget.py --score /audits < "$run/readout.json" > "$run/budget.json" || return 1
  elif [[ $stage == four-die-confirmation || $stage == four-die-screen ]]; then
    local report=${stage#four-die-}
    docker run --rm -i --network none --entrypoint python "$image" scripts/preflight_four_die.py \
      "--score-$report" < "$run/readout.json" > "$run/$report.json" || return 1
  fi
  return "$rc"
}
failed=0
blocked_model=''
while IFS=$'\t' read -r model panel stage count; do
  if [[ $model == "$blocked_model" ]]; then continue; fi
  echo "Running $model $panel $stage ($count tasks)"
  matrix="$adaptive"
  prefix="$out/$model"
  seed="nexus-artifact-transfer-v2-$stage"
  # Use the original harness seed for the matched briefing comparison.
  if [[ $panel == ring-memory ]]; then seed=nexus-ring-memory-pilot-v1; fi
  if [[ $panel == composition ]]; then seed=nexus-artifact-transfer-v3-composition; fi
  if [[ $panel == adaptive-probes ]]; then seed=nexus-workshop-adaptive-probes-v1; fi
  if [[ $panel == adaptive-probes-confirmation || $panel == adaptive-probes-screen ]]; then seed=nexus-workshop-adaptive-probes-confirmation-v1; fi
  if [[ $panel == coupled-cassette || $panel == ring-memory || $panel == four-die* || $panel == composition || $panel == adaptive-probes* ]]; then matrix="$out/matrix.json"; fi
  if [[ $panel == depth* ]]; then matrix="$depth"; fi
  if [[ $panel == four-die-screen ]]; then seed=nexus-artifact-transfer-v2-four-die-confirmation; fi
  if [[ $panel == screen ]]; then
    matrix="$screen"
    seed=nexus-artifact-transfer-v2-depth-blanks-confirmation
  fi
  if [[ $panel == pilot ]]; then
    matrix="$pilot"
    seed=nexus-artifact-transfer-v1
    if [[ $mode == --development ]]; then prefix="$prefix/pilot"; fi
  fi
  if ! run_batch "$model" "$stage" "$matrix" "$prefix/$stage" "$seed" < /dev/null; then
    echo "$model $stage failed. Retained output: $prefix/$stage" >&2
    failed=1
    if [[ $mode == --pilot && $stage == controls ]]; then blocked_model=$model; fi
  fi
done < "$out/schedule.tsv"
exit "$failed"

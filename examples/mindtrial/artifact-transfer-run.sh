#!/usr/bin/env bash
# Qualify a workshop or lab offline, or launch fresh MindTrial sessions from a committed checkout.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
repo=$(git -C "$here" rev-parse --show-toplevel)
mode=${1:---preflight-only}
if [[ $mode == --play-* ]]; then
  family=artifact-transfer-v2
  discovery=2
  case "$mode" in
    --play-three-lab-orbit-pair)
      family=three-lab-passage-v1; seed=${2:-$((1 + RANDOM % 2))}; theory=3; discovery=1
      case "$seed" in
        1|2) ;;
        *) echo "Choose installation 1 or 2, or omit it for a blind draw." >&2; exit 2 ;;
      esac
      options='{"briefing_version":10,"extension":{"challenge":"orbit-pair-v1","start":"precision","access":"after_miss","forecast":true,"reserve_period":"hidden"}}' ;;
    --play-three-lab-frontier|--play-three-lab-frontier-allowance)
      family=three-lab-passage-v1; seed=${2:-1445}; theory=3; discovery=1
      case "$seed" in
        1445|1447) ;;
        *) echo "Choose installation 1445 or 1447." >&2; exit 2 ;;
      esac
      options='{"briefing_version":10,"extension":{"start":"precision","access":"after_miss","forecast":true,"reserve_period":"hidden"}}'
      if [[ $mode == --play-three-lab-frontier-allowance ]]; then
        options='{"briefing_version":10,"extension":{"start":"precision","access":"after_miss","forecast":true,"reserve_period":"hidden","initial_lab_actions":32}}'
      fi ;;
    --play-three-lab-shift)
      family=three-lab-passage-v1; seed=1909; theory=3; discovery=1
      options='{"briefing_version":10,"extension":{"forecast":true}}' ;;
    --play-three-lab-reserve-period)
      family=three-lab-passage-v1; seed=1445; theory=3; discovery=1
      period=${2:-hidden}
      case "$period" in
        hidden|measured) ;;
        *) echo "Choose hidden or measured for the reserve period." >&2; exit 2 ;;
      esac
      options='{"briefing_version":9,"extension":{"start":"precision","access":"after_miss","forecast":true,"reserve_period":"'"$period"'"}}' ;;
    --play-three-lab-recovery)
      family=three-lab-passage-v1; seed=1445; theory=3; discovery=1
      options='{"briefing_version":9,"extension":{"start":"precision","access":"after_miss","forecast":true}}' ;;
    --play-three-lab-precision)
      family=three-lab-passage-v1; seed=1909; theory=3; discovery=1; options='{"briefing_version":8}' ;;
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
    --play-mixed-pulse) seed=42; theory=3; options='{"tutorial":true}'; family=mixed-pulse-core-v1 ;;
    --play-mixed-pulse-pilot) seed=52136; theory=3; options='{}'; family=mixed-pulse-core-v1 ;;
    --play-three-lab-multicharge) seed=1776; theory=3; discovery=1; options='{"briefing_version":7}'; family=three-lab-passage-v1 ;;
    --play-three-lab-sealed) seed=34; theory=2; options='{"briefing_version":7}'; family=three-lab-passage-v1 ;;
    --play-three-lab) seed=40; theory=1; discovery=1; options='{"briefing_version":7}'; family=three-lab-passage-v1 ;;
    --play-three-lab-hidden) seed=34; theory=3; discovery=1; options='{"briefing_version":7}'; family=three-lab-passage-v1 ;;
    --play-ring-core) seed=277; theory=3; options='{"tutorial":true}'; family=ring-core-v1 ;;
    --play-ring-core-pilot) seed=7913; theory=3; options='{}'; family=ring-core-v1 ;;
    --play-bond-laws) seed=455; theory=3; options='{"manual_version":2}'; family=workshop-bond-v1 ;;
    --play-adaptive-probes) seed=7; theory=3; options='{}'; family=artifact-transfer-v4 ;;
    --play-composition) seed=32; theory=3; options='{}'; family=artifact-transfer-v3 ;;
    --play-blanks) seed=2402; theory=3; options='{"seal_passes":3,"blank_passes":3,"manual_version":4}' ;;
    --play-three) seed=930; theory=3; options='{"seal_passes":3}' ;;
    --play-six) seed=472; theory=3; options='{"seal_passes":6}' ;;
    --play-activity) seed=1859; theory=1; options='{"seal_passes":6,"manual_version":2}' ;;
    *) echo "Unknown sample $mode. See docs/evaluation-guide.md for play commands." >&2; exit 2 ;;
  esac
  cd -- "$repo"
  game=$(mktemp -d "${TMPDIR:-/tmp}/nexus-seal.XXXXXXXX")
  generate=(uv run --frozen --python 3.14.7 nexus generate "$game" --axis-version 2 \
    --science-family "$family" --seed "$seed" --theory-level "$theory" --discovery-level "$discovery" \
    --planning-level 0 --resource-pressure 1 --ontology-options "$options")
  if [[ $mode == --play-three-lab-orbit-pair || $mode == --play-three-lab-frontier* || $mode == --play-three-lab-shift || $mode == --play-three-lab-recovery || $mode == --play-three-lab-reserve-period ]]; then
    # The generator prints operator diagnostics, including the reference action bound.
    "${generate[@]}" >/dev/null
  else
    "${generate[@]}"
  fi
  exec uv run --frozen --python 3.14.7 nexus play "$game/private.json"
fi

# Reject unknown flags before creating output or contacting a provider.
runner="$here/artifact-transfer-runner.py"
kind=$(python3 "$runner" launch-mode -- "$mode")
stage_mode=${mode#--}
stage_mode=${stage_mode%-preflight}
task_ids=()
rerun_options=()
if [[ $stage_mode == four-die-lookahead && ${3:-} == --tasks ]]; then
  if [[ ( $2 != opus && $2 != haiku ) || $# -lt 4 ]]; then
    echo "Use one lookahead model followed by --tasks and at least one task ID." >&2; exit 2
  fi
  models=("$2")
  task_ids=("${@:4}")
elif [[ $kind == screen ]]; then
  if [[ $stage_mode == three-lab-reserve-period-rerun && ( ${2:-} == --first || ${2:-} == --remaining ) ]]; then
    rerun_options=(--rerun-part "${2#--}")
    shift
  fi
  models=("${@:2}")
  if (( ${#models[@]} == 0 )); then models=(all); fi
else
  default=all
  if [[ $kind == luna ]]; then default=luna; fi
  if [[ $mode == --pilot ]]; then default=both; fi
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
pilot="$out/pilot-matrix.json"
adaptive="$out/adaptive-matrix.json"
depth="$out/depth-matrix.json"
preflight=(-m nexus.evaluation.artifact_transfer preflight)
if [[ $stage_mode == screen || $stage_mode == four-die-screen ]]; then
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
elif [[ $kind == screen || $stage_mode == four-die* ]]; then
  recipe="$repo/docs/luna-$stage_mode-matrix.json"
  preflight=(scripts/preflight_four_die.py)
  if [[ $stage_mode == coupled-cassette ]]; then
    recipe="$repo/docs/coupled-cassette-pilot-matrix.json"
    preflight=(scripts/preflight_coupled_cassette.py)
  elif [[ $stage_mode == ring-memory ]]; then
    recipe="$repo/docs/ring-memory-pilot-matrix.json"
    preflight=(scripts/preflight_ring_memory.py)
  elif [[ $stage_mode == mixed-pulse ]]; then
    recipe="$repo/docs/mixed-pulse-matrix.json"
    preflight=(scripts/preflight_mixed_pulse.py)
  elif [[ $stage_mode == three-lab-multicharge* || $stage_mode == three-lab-rooms || $stage_mode == three-lab-stage-a || $stage_mode == three-lab-precision || $stage_mode == three-lab-recovery* || $stage_mode == three-lab-reserve-period* || $stage_mode == three-lab-orbit-pair || $stage_mode == three-lab-frontier* ]]; then
    recipe="$repo/docs/$stage_mode-matrix.json"
    preflight=(scripts/preflight_three_lab.py --multicharge "$stage_mode")
  elif [[ $stage_mode == three-lab-astra ]]; then
    recipe="$repo/docs/three-lab-astra-matrix.json"
    preflight=(scripts/preflight_three_lab.py --astra)
  elif [[ $stage_mode == three-lab-screen* ]]; then
    recipe="$repo/docs/$stage_mode-matrix.json"
    preflight=(scripts/preflight_three_lab.py --screen "$stage_mode")
  elif [[ $stage_mode == three-lab-opus-smoke ]]; then
    recipe="$repo/docs/three-lab-opus-smoke-matrix.json"
    preflight=(scripts/preflight_three_lab.py --opus-smoke)
  elif [[ $stage_mode == three-lab ]]; then
    recipe="$repo/docs/three-lab-passage-pilot-matrix.json"
    preflight=(scripts/preflight_three_lab.py)
  elif [[ $stage_mode == ring-core ]]; then
    recipe="$repo/docs/ring-core-matrix.json"
    preflight=(scripts/preflight_ring_core.py)
  elif [[ $stage_mode == bond-laws ]]; then
    recipe="$repo/docs/workshop-bond-matrix.json"
    preflight=(scripts/preflight_workshop_bonds.py)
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
  python3 "$runner" expand "$recipe" "${rerun_options[@]}" > "$matrix"
  checks=("$matrix:$stage_mode")
  if [[ $stage_mode == three-lab-recovery-rerun || $stage_mode == three-lab-reserve-period-rerun ]]; then
    # Qualify all original cells. Each model receives only its own interrupted jobs.
    original=${stage_mode%-rerun}
    parent="$out/$original-matrix.json"
    python3 "$runner" expand "$repo/docs/$original-matrix.json" > "$parent"
    preflight=(scripts/preflight_three_lab.py --multicharge "$original")
    checks=("$parent:$original")
    recipe="$matrix"
  fi
elif [[ $kind == luna ]]; then
  [[ ${models[*]} == luna ]] || { echo "The depth pilot is Luna-only." >&2; exit 2; }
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
if [[ $stage_mode == three-lab-multicharge-effort || $stage_mode == three-lab-multicharge-retest ]]; then
  # Validate the archived controls before the first provider call, including on split runs.
  baseline="$repo/docs/research/three-lab-multicharge-results.json"
  python3 "$runner" compare-three-lab-effort "$out" "$baseline"
elif [[ $stage_mode == three-lab-multicharge-disclosure ]]; then
  baseline="$repo/docs/research/three-lab-multicharge-retest-results.json"
  python3 "$runner" compare-three-lab-disclosure "$out" "$baseline"
fi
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
  if [[ $kind == screen || $stage_mode == four-die* ]]; then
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
git -C "$repo" diff --quiet "$rev" -- \
  src examples/mindtrial \
  docs/coupled-cassette-opus-screen.json docs/coupled-cassette-pilot-matrix.json \
  docs/ring-memory-pilot-matrix.json docs/mixed-pulse-matrix.json \
  scripts/preflight_ring_memory.py scripts/preflight_coupled_cassette.py \
  scripts/preflight_mixed_pulse.py scripts/qualify_mixed_pulse.py \
  scripts/qualify_ring_memory.py 'docs/three-lab-screen*-matrix.json' \
  docs/three-lab-astra-matrix.json 'docs/three-lab-multicharge*-matrix.json' \
  'docs/three-lab-frontier*-matrix.json' docs/three-lab-orbit-pair-matrix.json \
  'docs/three-lab-reserve-period*-matrix.json' docs/research/three-lab-reserve-period-results.json \
  'docs/three-lab-recovery*-matrix.json' docs/research/three-lab-recovery-results.json \
  scripts/qualify_three_lab_precision.py \
  docs/three-lab-precision-matrix.json docs/three-lab-rooms-matrix.json docs/three-lab-stage-a-matrix.json docs/research/three-lab-multicharge-results.json \
  docs/research/three-lab-multicharge-effort-results.json docs/research/three-lab-multicharge-retest-results.json \
  docs/research/three-lab-opus-smoke-results.json docs/research/three-lab-screen-results.json \
  docs/three-lab-opus-smoke-matrix.json docs/three-lab-passage-pilot-matrix.json \
  scripts/preflight_three_lab.py scripts/three_lab_physics.py \
  scripts/qualify_three_lab_passages.py docs/ring-core-matrix.json \
  scripts/preflight_ring_core.py docs/workshop-bond-matrix.json \
  scripts/preflight_workshop_bonds.py scripts/preflight_workshop_probes.py \
  scripts/qualify_workshop_probes.py docs/workshop-adaptive-probe-panel.json \
  docs/workshop-adaptive-probe-confirmation.json docs/workshop-adaptive-probe-screen.json \
  docs/workshop-adaptive-probe-pressure.json scripts/preflight_four_die.py \
  scripts/preflight_four_die_lookahead.py scripts/preflight_four_die_budget.py \
  docs/workshop-composition-matrix.json scripts/preflight_workshop_composition.py \
  docs/four-die-budget-matrix.json docs/four-die-lookahead-matrix.json \
  'docs/luna-four-die*-matrix.json' docs/artifact-transfer-matrix.json \
  docs/artifact-transfer-screen-matrix.json docs/four-die-screen-matrix.json \
  docs/research/four-die-luna-confirmation.csv docs/adaptive-artifact-transfer-matrix.json \
  'docs/luna-seal-*-matrix.json' .dockerignore \
  Dockerfile || {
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
  matrix="$out/matrix.json"
  prefix="$out/$model"
  seed="nexus-artifact-transfer-v2-$stage"
  case "$panel" in
    pilot)
      matrix="$pilot"
      seed=nexus-artifact-transfer-v1
      if [[ $mode == --development ]]; then prefix="$prefix/pilot"; fi ;;
    adaptive) matrix="$adaptive" ;;
    depth*) matrix="$depth" ;;
    screen) matrix="$screen"; seed=nexus-artifact-transfer-v2-depth-blanks-confirmation ;;
    four-die-screen) seed=nexus-artifact-transfer-v2-four-die-confirmation ;;
    three-lab-opus-smoke|three-lab-screen*) seed=nexus-three-lab-opus-smoke-v1 ;;
    three-lab-multicharge*) seed=nexus-three-lab-multicharge-v2 ;;
    three-lab-frontier-allowance) seed=nexus-three-lab-frontier-paired-v1 ;;
    three-lab-rooms|three-lab-stage-a|three-lab-precision|three-lab-recovery*|three-lab-reserve-period|three-lab-orbit-pair|three-lab-frontier*) seed="nexus-$panel-v1" ;;
    three-lab-astra) seed=nexus-three-lab-astra-replication-v1 ;;
    three-lab) seed=nexus-three-lab-passage-pilot-v1 ;;
    ring-memory) seed=nexus-ring-memory-pilot-v1 ;;
    mixed-pulse) seed=nexus-mixed-pulse-pilot-v1 ;;
    ring-core) seed=nexus-ring-core-pilot-v1 ;;
    bond-laws) seed=nexus-workshop-bond-laws-v1 ;;
    composition) seed=nexus-artifact-transfer-v3-composition ;;
    adaptive-probes) seed=nexus-workshop-adaptive-probes-v1 ;;
    adaptive-probes-confirmation|adaptive-probes-screen) seed=nexus-workshop-adaptive-probes-confirmation-v1 ;;
  esac
  if ! run_batch "$model" "$stage" "$matrix" "$prefix/$stage" "$seed" < /dev/null; then
    echo "$model $stage failed. Retained output: $prefix/$stage" >&2
    failed=1
    if [[ $mode == --pilot && $stage == controls ]]; then blocked_model=$model; fi
  fi
done < "$out/schedule.tsv"
if [[ $stage_mode == three-lab-multicharge-effort || $stage_mode == three-lab-multicharge-retest ]]; then
  python3 "$runner" compare-three-lab-effort "$out" "$baseline"
elif [[ $stage_mode == three-lab-multicharge-disclosure ]]; then
  python3 "$runner" compare-three-lab-disclosure "$out" "$baseline"
elif [[ $stage_mode == three-lab-frontier* || $stage_mode == three-lab-orbit-pair ]]; then
  python3 "$runner" compare-three-lab-frontier "$out"
elif [[ $stage_mode == three-lab-astra || $stage_mode == three-lab-stage-a ]]; then
  python3 "$runner" "compare-$stage_mode" "$out"
elif [[ $stage_mode == three-lab-screen* ]]; then
  python3 "$runner" compare-three-lab-screen "$out" "$repo/docs/research/three-lab-opus-smoke-results.json"
fi
exit "$failed"

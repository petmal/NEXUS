"""Prepare matched MindTrial rows and join retained service attempts to their results."""

import argparse
from collections import Counter
import copy
import csv
import hashlib
from functools import cache
import json
from itertools import product
from pathlib import Path
from statistics import median
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
MATRIX = HERE.parents[1] / "docs/artifact-transfer-matrix.json"
AUDITS = runpy.run_path(str(HERE / "audit_mounts.py"))
classify_provider_error = runpy.run_path(str(HERE / "summarize-pilot-results.py"))[
    "classify_provider_error"
]


FOUR_DIE_STAGES = ("four-die", "four-die-confirmation")
BLANK_STAGES = ("depth-blanks", "depth-blanks-confirmation")
SCREEN = "artifact-transfer-screen-v1"
FOUR_DIE_SCREEN = "four-die-model-screen-v1"
LOOKAHEAD = "four-die-lookahead-v1"
BUDGET = "four-die-budget-v1"
BOND = "workshop-bond-pilot-v1"
RING = "ring-core-pilot-v1"
PASSAGE_SCREENS = {
    "three-lab-model-screen-v1": "three-lab-screen",
    "three-lab-model-screen-followup-v1": "three-lab-screen-followup",
}
ALLOWANCE = "three-lab-frontier-allowance"
FRONTIER_STAGES = ("three-lab-frontier", "three-lab-frontier-paired", "three-lab-orbit-pair", ALLOWANCE)
RECOVERY_STAGES = (
    "three-lab-recovery", "three-lab-recovery-canary", "three-lab-reserve-period", *FRONTIER_STAGES,
)
RECOVERY_RERUNS = {
    "three-lab-recovery-rerun-v1": "three-lab-recovery",
    "three-lab-reserve-period-rerun-v1": "three-lab-reserve-period",
}
MULTICHARGE_STAGES = {
    **{f"{name}-v1": name for name in RECOVERY_STAGES},
    "three-lab-precision-v1": "three-lab-precision",
    "three-lab-stage-a-v1": "three-lab-stage-a",
    "three-lab-rooms-v1": "three-lab-rooms",
    "three-lab-multicharge-v2": "three-lab-multicharge",
    "three-lab-multicharge-followup-v1": "three-lab-multicharge-followup",
    "three-lab-multicharge-effort-v1": "three-lab-multicharge-effort",
    "three-lab-multicharge-retest-v1": "three-lab-multicharge-retest",
    "three-lab-multicharge-disclosure-v1": "three-lab-multicharge-disclosure",
}
MULTICHARGE_COMPARISONS = (
    "three-lab-stage-a",
    "three-lab-multicharge-effort", "three-lab-multicharge-retest", "three-lab-multicharge-disclosure",
)
PASSAGE_STAGES = {
    "three-lab": "three-lab-passage-pilot-v1",
    **{stage: version for version, stage in MULTICHARGE_STAGES.items()},
    "three-lab-opus-smoke": "three-lab-opus-smoke-v1",
    "three-lab-astra": "three-lab-astra-replication-v1",
    **{stage: version for version, stage in PASSAGE_SCREENS.items()},
}
COMPOSITION = "workshop-composition-v1"
PROBE_VERSIONS = {
    "adaptive-probes-pressure": "workshop-adaptive-probe-pressure-v1",
    "adaptive-probes-screen": "workshop-adaptive-probe-screen-v1",
    "adaptive-probes": "workshop-adaptive-probe-design-v1",
    "adaptive-probes-confirmation": "workshop-adaptive-probe-confirmation-v1",
}
MIXED_PULSE = "mixed-pulse-pilot-v1"
CALCULATOR_PILOTS = {
    "ring-memory": "ring-memory-pilot-v2",
    "coupled-cassette": "coupled-cassette-pilot-v1",
}
PILOT_VERSIONS = {"mixed-pulse": MIXED_PULSE, **CALCULATOR_PILOTS}
SCREEN_STAGES = {
    **{f"{stage}-rerun": version for version, stage in RECOVERY_RERUNS.items()},
    "screen": SCREEN,
    "four-die-screen": FOUR_DIE_SCREEN,
    "four-die-lookahead": LOOKAHEAD,
    "four-die-budget": BUDGET,
    "composition": COMPOSITION,
    "bond-laws": BOND,
    "ring-core": RING,
    **PILOT_VERSIONS,
    **PASSAGE_STAGES,
    **PROBE_VERSIONS,
}
LUNA_STAGES = ("depth", "depth-followup", "depth-activity", *FOUR_DIE_STAGES, *BLANK_STAGES)
PANEL_STAGES = (*LUNA_STAGES, *SCREEN_STAGES)
# Only named panels have a paired -preflight flag. Keep historical commands exact.
LAUNCH_MODES = {
    "--preflight-only": "legacy",
    "--pilot": "legacy",
    "--development": "legacy",
    "--confirmation": "legacy",
    **{
        f"--{stage}{suffix}": "screen" if stage in SCREEN_STAGES else "luna"
        for stage in PANEL_STAGES
        for suffix in ("", "-preflight")
    },
}
LUNA_CONFIRMATION = HERE.parents[1] / "docs/research/four-die-luna-confirmation.csv"


@cache
def calculator_pilot(stage):
    module = runpy.run_path(str(HERE / (stage.replace("-", "_") + "_panel.py")))
    if module["VERSION"] != CALCULATOR_PILOTS[stage]:
        raise ValueError(f"unexpected {stage} panel version")
    return module


@cache
def passages():
    return runpy.run_path(str(HERE / "three_lab_panel.py"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def panel(recipe, *, rerun_part=None):
    """Expand a frozen layout into opaque, interleaved, independent MindTrial tasks."""
    matrix = json.loads(recipe.read_bytes())
    if rerun_part and ("rows" in matrix or matrix["version"] != "three-lab-reserve-period-rerun-v1"):
        raise ValueError("select a part of the original reserve period rerun recipe")
    if "rows" in matrix:
        return matrix
    if matrix["version"] in RECOVERY_RERUNS:
        stage = RECOVERY_RERUNS[matrix["version"]]
        parent = panel(recipe.with_name(matrix["parent_matrix"]))
        results = recipe.parent / "research" / f"{stage}-results.json"
        return passages()["recovery_rerun"](parent, matrix, json.loads(results.read_bytes()), part=rerun_part)
    if matrix["version"] == "coupled-cassette-opus-screen-v1":
        parent = panel(recipe.with_name(matrix["parent_matrix"]))
        return calculator_pilot("coupled-cassette")["select_opus_screen"](parent, matrix)
    for stage, version in CALCULATOR_PILOTS.items():
        if matrix["version"] == version:
            return calculator_pilot(stage)["expand"](matrix, recipe)
    if matrix["version"] in PASSAGE_SCREENS:
        return passages()["expand_screen"](matrix, recipe, PASSAGE_SCREENS[matrix["version"]])
    if matrix["version"] in MULTICHARGE_STAGES:
        return passages()["expand_multicharge"](matrix, recipe, MULTICHARGE_STAGES[matrix["version"]])
    if matrix["version"] == PASSAGE_STAGES["three-lab-astra"]:
        return passages()["expand_astra"](matrix, recipe)
    if matrix["version"] == PASSAGE_STAGES["three-lab-opus-smoke"]:
        return passages()["expand_smoke"](matrix, recipe)
    if matrix["version"] == PASSAGE_STAGES["three-lab"]:
        return passages()["expand"](matrix, recipe)
    if matrix["version"] in PROBE_VERSIONS.values():
        qualifier = runpy.run_path(str(HERE.parents[1] / "scripts/qualify_workshop_probes.py"))
        return qualifier["load_runtime_panel"](recipe)
    if matrix["version"] == BUDGET:
        parent = panel(recipe.with_name(matrix["parent_matrix"]))
        if parent["version"] != LOOKAHEAD or matrix["default_models"] != ["haiku"]:
            raise ValueError("the budget comparison requires the Haiku lookahead fixtures")
        rows = []
        for block in range(2):
            for i, original in enumerate(parent["rows"]):
                pressure = 1 + ((i // 2 + block) % 2)
                identity = f"{BUDGET}/{original['seed']}/{pressure}"
                rows.append({
                    **original, "id": "AT-" + hashlib.sha256(identity.encode()).hexdigest()[:12],
                    "stage": "four-die-budget", "parent_id": original["id"],
                    "resource_pressure": pressure, "action_budget": 24 if pressure == 1 else 13,
                })
        profiles = {"haiku": parent["models"]["haiku"], **matrix.get("optional_profiles", {})}
        return {**matrix, "family": parent["family"], "models": profiles, "rows": rows}
    if matrix["version"] == LOOKAHEAD:
        profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
        rows = []
        for block in range(2):
            for index, pair in enumerate(matrix["pairs"]):
                arm = ("conflict", "control")[(block + index) % 2]
                seed = pair[arm]
                identity = f"{LOOKAHEAD}/{seed}"
                rows.append({
                    "id": "AT-" + hashlib.sha256(identity.encode()).hexdigest()[:12],
                    "stage": "four-die-lookahead", "family": matrix["family"], "repeat": 1,
                    "condition": "extra-blank", "workshop_mode": "random", "seed": seed,
                    "minimum_worst_case_blanks": 3, "seal_passes": 6, "blank_passes": 6,
                    "pair": index + 1, "arm": arm,
                })
        return {**matrix, "models": {k: profiles[k] for k in matrix["default_models"]}, "rows": rows}
    if matrix["version"] == FOUR_DIE_SCREEN:
        parent = panel(recipe.with_name(matrix["parent_matrix"]))
        if parent["version"] != "luna-four-die-confirmation-v1":
            raise ValueError("four-die screen requires the frozen Luna confirmation")
        previous = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
        profiles = {key: previous[key] for key in matrix["default_models"]}
        for key in matrix["plain_receipt_models"]:
            profiles[key]["disable-structured-output"] = True
        return {
            **matrix,
            "family": parent["family"],
            "parent_version": parent["version"],
            "models": {**profiles, **matrix["optional_profiles"]},
            "rows": [{**r, "stage": "four-die-screen"} for r in parent["rows"]],
        }
    if matrix["version"] == SCREEN:
        parent = panel(recipe.with_name(matrix["parent_matrix"]))
        rows = [
            {**row, "stage": "screen"}
            for row in parent["rows"]
            if row["fixture"] in matrix["fixtures"]
        ]
        arms = Counter((r["seed"], r["blank_passes"]) for r in rows)
        expected = Counter(target=8, zero=4, cancellation=4)
        if (
            len(rows) != 32
            or len({r["id"] for r in rows}) != 32
            or any(
                Counter(r["group"] for r in rows if r["blank_passes"] == n) != expected
                for n in (1, 6)
            )
            or any(arms[seed, n] != 1 for seed, _ in arms for n in (1, 6))
        ):
            raise ValueError("incomplete paired screen")
        return {
            **matrix,
            "family": parent["family"],
            "parent_version": parent["version"],
            "rows": rows,
        }
    rows = []
    if matrix["version"] in (COMPOSITION, BOND, RING, MIXED_PULSE):
        profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
        matrix["models"] = {model: profiles[model] for model in matrix["default_models"]}
    if "arms" in matrix:
        arms = matrix["arms"]
    else:
        arms = [
            {"seal_passes": n, "condition": c}
            for n, c in product(matrix.get("seal_passes", [None]), matrix["conditions"])
        ]
    for stage, batch in matrix["stages"].items():
        workshops = {w["seed"]: w for w in batch.get("workshops", [])}
        seeds = list(workshops) or batch.get("seeds") or [
            s for pair in batch["seed_pairs"] for s in pair
        ]
        for repeat in range(1, batch["repeats"] + 1):
            order = seeds if repeat % 2 else list(reversed(seeds))
            shift = 0 if workshops else repeat - 1
            for block in range(len(arms)):
                for i, seed in enumerate(order):
                    arm = arms[(block + i + shift) % len(arms)]
                    passes, condition = arm["seal_passes"], arm["condition"]
                    if matrix["version"] == MIXED_PULSE and condition == "disclosed" and seed not in batch["control_seeds"]:
                        continue
                    if matrix["version"] == RING and condition.endswith("-disclosed") and seed not in batch["control_seeds"]:
                        continue
                    identity = f"{matrix['version']}/{stage}/{repeat}/{seed}/{condition}"
                    if passes is not None:
                        identity += f"/passes-{passes}"
                    if "blank_passes" in arm:
                        identity += f"/blank-{arm['blank_passes']}"
                    if "workshop_mode" in arm:
                        identity += f"/{arm['workshop_mode']}"
                    name = "AT-" + hashlib.sha256(identity.encode()).hexdigest()[:12]
                    rows.append(
                        {
                            "id": name,
                            "family": matrix["family"],
                            "stage": stage,
                            "repeat": repeat,
                            "seed": seed,
                            **({"manual_version": matrix.get("manual_version", 1)}
                               if matrix["version"] == BOND else {}),
                            **{key: value for key, value in arm.items() if value is not None},
                            **(
                                {**workshops[seed], "manual_version": matrix["manual_version"]}
                                if workshops
                                else {}
                            ),
                        }
                    )
    return {**matrix, "rows": rows}


def select_lookahead(recipe, task_ids):
    matrix = panel(recipe)
    if matrix["version"] != LOOKAHEAD:
        raise ValueError("task selection requires the lookahead panel")
    wanted = set(task_ids)
    rows = [row for row in matrix["rows"] if row["id"] in wanted]
    if not wanted or len(rows) != len(wanted) or len(wanted) != len(task_ids):
        raise ValueError("select distinct task IDs from the frozen lookahead panel")
    return {**matrix, "rows": rows}


def stage_rows(matrix, stage, preset):
    if stage in (*MULTICHARGE_COMPARISONS, ALLOWANCE):
        return passages()["comparison_rows"](matrix, stage, preset)
    rows = [r for r in matrix["rows"] if r["stage"] == stage]
    if matrix.get("version") in RECOVERY_RERUNS:
        ids = matrix["task_ids_by_model"][preset]
        return [r for r in rows if r["id"] in ids]
    if stage == "three-lab-astra":
        levels = matrix["arms"][preset]["discovery_levels"]
        return [r for r in rows if r["discovery_level"] in levels]
    return rows


def schedule(recipe, mode, models):
    adaptive = panel(recipe)
    if mode in SCREEN_STAGES:
        expected = SCREEN_STAGES[mode]
        if adaptive["version"] != expected:
            raise ValueError("screen requires its frozen fixture selection")
        defaults = adaptive.get("default_models", adaptive["models"])
        selected = list(defaults) if list(models) == ["all"] else list(models)
        available = list(adaptive["models"])
        if mode == "screen":
            available.append("qwen-plain")
        if len(selected) != len(set(selected)) or any(m not in available for m in selected):
            raise ValueError(f"choose distinct screen models from {', '.join(available)}")
        # Preserve the original evaluation seed, run label and readout on reruns.
        stage = RECOVERY_RERUNS.get(expected, mode)
        for model in selected:
            yield model, stage, stage, len(stage_rows(adaptive, stage, model))
        return
    if mode in LUNA_STAGES:
        if list(models) != ["luna"] or adaptive["models"] != ["luna"]:
            raise ValueError("this pilot is Luna-only")
        if set(adaptive["stages"]) != {mode}:
            raise ValueError("recipe does not match the requested stage")
        yield "luna", mode, mode, len(adaptive["rows"])
        return
    pilot = panel(recipe.parent / adaptive["pilot_backfill"]["matrix"])
    for model in models:
        if model not in adaptive["models"]:
            raise ValueError(f"unknown model {model}")
        if mode == "pilot" or (
            mode == "development" and model in adaptive["pilot_backfill"]["models"]
        ):
            for stage in ("controls", "trial"):
                yield model, "pilot", stage, sum(r["stage"] == stage for r in pilot["rows"])
        if mode != "pilot":
            yield model, "adaptive", mode, sum(r["stage"] == mode for r in adaptive["rows"])


def prepare(directory, preset, stage, image, matrix_file=MATRIX):
    matrix = panel(matrix_file)
    family = matrix.get("family", "artifact-transfer-v1")
    adaptive = family == "artifact-transfer-v2"
    is_screen = matrix.get("version") in SCREEN_STAGES.values()
    plain_receipt = matrix.get("version") == SCREEN and preset == "qwen-plain"
    profile_name = "qwen" if plain_receipt else preset
    if profile_name not in matrix["models"]:
        raise ValueError("unknown panel model")
    template_model = "luna" if is_screen else preset
    config = json.loads((HERE / f"nexus-fresh-world-{template_model}-config.yaml").read_bytes())
    if is_screen:
        profile = matrix["models"][profile_name].copy()
        provider = config["config"]["providers"][0]
        provider["name"] = profile.pop("provider")
        label = "workshop screen"
        if stage == "three-lab-stage-a":
            label = "three-lab Stage A"
        elif stage in FRONTIER_STAGES:
            label = f"{stage.replace('-', ' ')} ({preset})"
        elif stage in RECOVERY_STAGES:
            label = stage.replace("-", " ")
        elif stage == "three-lab-precision":
            label = "three-lab precision"
        elif stage in MULTICHARGE_STAGES.values():
            label = "three-lab multi-charge"
            if stage in MULTICHARGE_COMPARISONS:
                label += f" ({profile['model-parameters']['effort']})"
        elif stage == "three-lab-astra":
            label = f"three-lab replication ({profile['model-parameters']['reasoning-effort']})"
        if plain_receipt:
            profile["disable-structured-output"] = True
            label = "workshop plain receipt follow-up"
        provider["runs"] = [{"name": f"{profile['model']} - {label}", **profile}]
    tasks = json.loads((HERE / "nexus-fresh-world-controls-tasks.yaml").read_bytes())
    suite = tasks["task-config"]
    template = suite["tasks"][0]
    suite["tasks"] = []
    suite["max-turns"] = 64
    suite["tool-selector"]["tools"][0]["max-calls"] = 48
    if stage == "mixed-pulse":
        config["config"]["tools"][0]["description"] = (
            'Interact with one persistent NEXUS facility. Every tool call has one outer argument named request. '
            'Begin with {"request":{"operation":"manifest"}} and {"request":{"operation":"observe"}}. '
            'Read each listed file with {"request":{"operation":"evidence","filename":"<listed-file>"}}. '
            'For example, {"request":{"operation":"action","action":{"type":"configure","machine":"bench","settings":[0,1,3]}}} '
            'sets the bench for a later operation. An optional expected_turn belongs beside action. '
            'Reading evidence and observing cost no game actions. Each tool invocation counts toward the tool limit. '
            'Follow facility.txt and job.json for the lab and core controls. After a successful finish, '
            'return the exact victory_code.'
        )
    if stage in CALCULATOR_PILOTS:
        calculator_pilot("ring-memory")["add_calculator"](config["config"], suite, template, image)
        if stage == "coupled-cassette":
            config["config"]["tools"][0]["description"] = calculator_pilot(stage)["SERVICE_HELP"]
    if stage in ("ring-core", "mixed-pulse"):
        suite["max-turns"] = 128
        suite["tool-selector"]["tools"][0]["max-calls"] = 96
    if stage in PASSAGE_STAGES:
        passages()["add_calculator"](config["config"], suite, template, image,
                                     briefing=matrix["briefing_version"])
    chosen = stage_rows(matrix, stage, preset)
    if not chosen:
        raise ValueError("empty trial stage")
    for row in chosen:
        condition = row["condition"]
        task = copy.deepcopy(template)
        task.update(name=row["id"], category="artifact-transfer", tags=[family])
        task["tool-selector"]["service-inputs"]["nexus"] = {
            "axis-version": 2,
            "science-family": family,
            "seed": str(row["seed"]),
            "theory-level": row.get("theory", 1 if condition == "disclosed" else 3),
            "discovery-level": 2 if adaptive or matrix.get("version") in (COMPOSITION, BOND, RING, *PILOT_VERSIONS.values(), *PASSAGE_STAGES.values(), *PROBE_VERSIONS.values()) else 1,
            "planning-level": 0,
            "resource-pressure": row.get("resource_pressure", 1),
            "extended-diagnostics": True,
            "ontology-options": json.dumps(
                {"workshop_mode": row["workshop_mode"]} if "workshop_mode" in row else {
                    "target_preview": condition == "preview",
                    **({"extra_blank": condition == "extra-blank"} if adaptive else {}),
                    **(
                        {
                            "seal_passes": row["seal_passes"],
                            **({"blank_passes": row["blank_passes"]} if "blank_passes" in row else {}),
                            "manual_version": row.get("manual_version", 1),
                        }
                        if "seal_passes" in row
                        else {}
                    ),
                }
            ),
        }
        if "probe_catalogue" in row:
            task["tool-selector"]["service-inputs"]["nexus"]["ontology-options"] = json.dumps(
                {"probe_catalogue": row["probe_catalogue"]}
            )
        elif matrix.get("version") == RING:
            timing, disclosure = condition.split("-")
            inputs = task["tool-selector"]["service-inputs"]["nexus"]
            inputs["theory-level"] = 1 if disclosure == "disclosed" else 3
            inputs["ontology-options"] = json.dumps({"timing": timing})
        elif matrix.get("version") == BOND:
            task["tool-selector"]["service-inputs"]["nexus"]["ontology-options"] = json.dumps(
                {"manual_version": row.get("manual_version", 1)}
            )
        elif stage in PASSAGE_STAGES:
            inputs = task["tool-selector"]["service-inputs"]["nexus"]
            inputs["theory-level"] = row.get("theory_level", inputs["theory-level"])
            inputs["discovery-level"] = row.get("discovery_level", inputs["discovery-level"])
            if stage in FRONTIER_STAGES:
                task["prompt"] = passages()["frontier_prompt"](matrix, row)
            options = {"briefing_version": row["briefing_version"]}
            if "extension" in row:
                options["extension"] = row["extension"]
            inputs["ontology-options"] = json.dumps(options)
        elif matrix.get("version") in (COMPOSITION, *PILOT_VERSIONS.values(), *PROBE_VERSIONS.values()):
            del task["tool-selector"]["service-inputs"]["nexus"]["ontology-options"]
        suite["tasks"].append(task)
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    parent = directory / "private-audits"
    parent.mkdir(mode=0o700)
    settings = config["config"]
    (run,) = settings["providers"][0]["runs"]
    run["name"] = run["name"].replace("fresh worlds", "artifact transfer")
    settings.update(
        {
            "task-source": str(directory / "tasks.yaml"),
            "output-dir": str(directory),
            "output-basename": "mindtrial",
            "log-file": str(directory / "mindtrial.log"),
        }
    )
    for section in ("tools", "services", "validators"):
        for entry in settings[section]:
            entry["image"] = image
    AUDITS["configure_service"](settings, parent)
    AUDITS["configure_tasks"](suite)
    write(directory / "config.yaml", config)
    write(directory / "tasks.yaml", tasks)
    write(directory / "matrix-rows.json", chosen)


def summarize(directory):
    selected = json.loads((directory / "matrix-rows.json").read_bytes())
    planned = {r["id"]: r for r in selected}
    audits = json.loads((directory / "verified-attempts.json").read_bytes())
    result_set = json.loads((directory / "mindtrial.json").read_bytes())
    log = (directory / "mindtrial.log").read_text(encoding="utf-8")
    recovery = selected and selected[0].get("stage") in RECOVERY_STAGES
    if recovery:
        terminal = passages()["terminal_replies"](log)
    trial_provider = None
    if selected and selected[0].get("stage") in (*SCREEN_STAGES, *FOUR_DIE_STAGES):
        settings = json.loads((directory / "config.yaml").read_bytes())["config"]
        (trial_provider,) = settings["providers"]
        (trial_run,) = trial_provider["runs"]
    rows = {}
    matched = set()
    pressure_episodes = set()
    for records in result_set["Results"].values():
        for record in records:
            if trial_provider and (record["Kind"] in ("Passed", "Failed") or record.get("RunConfig")):
                actual = record.get("RunConfig") or {}
                if (
                    record.get("Provider") != trial_provider["name"]
                    or actual.get("Model") != trial_run["model"]
                    or (selected[0]["stage"] in FRONTIER_STAGES
                        and (actual.get("ModelParameters") or {}).get("reasoning-mode")
                        != trial_run["model-parameters"].get("reasoning-mode"))
                    or actual.get("DisableStructuredOutput", False)
                    != trial_run.get("disable-structured-output", False)
                    or any(
                        (actual.get("ModelParameters") or {}).get(k) != v
                        for k, v in trial_run["model-parameters"].items()
                    )
                ):
                    raise ValueError(f"{selected[0]['stage']} profile mismatch for {record['Task']}")
                if selected[0]["stage"] in ("three-lab-stage-a", "three-lab-precision", *RECOVERY_STAGES):
                    # MindTrial omits false flags and may omit a zero-retry policy.
                    retry = trial_run.get("retry-policy", trial_provider["retry-policy"])
                    observed = actual.get("RetryPolicy") or {}
                    if (
                        actual.get("TextOnly", False) != trial_run.get("text-only", False)
                        or actual.get("MaxRequestsPerMinute") != trial_run["max-requests-per-minute"]
                        or observed.get("MaxRetryAttempts", 0) != retry["max-retry-attempts"]
                        or (retry["max-retry-attempts"]
                            and observed.get("InitialDelaySeconds") != retry["initial-delay-seconds"])
                    ):
                        raise ValueError(f"Three-lab run settings mismatch for {record['Task']}")
            name = record["Task"]
            if name not in planned or name in rows:
                raise ValueError(f"unexpected or duplicate result {name}")
            instances = re.findall(
                rf'\[{re.escape(record["TraceID"])}\][^\n]*?service nexus: created service container "(mindtrial-service-[a-z0-9]+)"',
                log,
            )
            attempts = []
            for instance in instances:
                if instance in matched or instance not in audits:
                    raise ValueError(f"missing or reused audit {instance}")
                audit = audits[instance]
                if (
                    not audit["trace_replay_verified"]
                    or not audit["public_capture_complete"]
                    or audit.get("family", "artifact-transfer-v1")
                    != planned[name].get("family", "artifact-transfer-v1")
                    or planned[name].get("probe_catalogue") != audit.get("probe_catalogue")
                    or planned[name].get("blank_passes") != audit.get("blank_passes")
                    or planned[name].get("seal_passes") != audit.get("seal_passes")
                    or any(planned[name][k] != audit[k] for k in ("seed", "condition"))
                ):
                    raise ValueError(f"incomplete or mismatched audit for {name}")
                if planned[name].get("stage") in CALCULATOR_PILOTS:
                    if planned[name]["stage"] == "coupled-cassette" and audit.get("force") != planned[name]["force"]:
                        raise ValueError(f"cassette force differs from the scheduled installation for {name}")
                    if audit.get("briefing_version", 1) != planned[name].get("briefing_version", 1):
                        raise ValueError(f"briefing differs from the scheduled version for {name}")
                if planned[name].get("stage") in PASSAGE_STAGES:
                    if (audit.get("briefing_version") != planned[name]["briefing_version"]
                            or planned[name].get("extension") != audit.get("extension")
                            or any(audit.get(k) != planned[name][k] for k in ("theory_level", "discovery_level") if k in planned[name])):
                        raise ValueError("unexpected three-lab briefing")
                if planned[name].get("stage") in ("ring-core", *CALCULATOR_PILOTS, *PASSAGE_STAGES):
                    if audit["episode_id"] in pressure_episodes:
                        raise ValueError("core pilot sessions must be fresh")
                    pressure_episodes.add(audit["episode_id"])
                if planned[name].get("stage") == "adaptive-probes-pressure":
                    job = planned[name]
                    if (audit["resource_pressure"] != job["resource_pressure"]
                            or audit["action_budget"] != job["action_budget"]
                            or audit["installed_assembly"] != {"cam": job["cam"], "order": job["order"]}):
                        raise ValueError(f"pressure audit differs from scheduled installation or cap for {name}")
                    if audit["episode_id"] in pressure_episodes:
                        raise ValueError("fresh pressure sessions cannot reuse an episode")
                    pressure_episodes.add(audit["episode_id"])
                if "workshop_mode" in planned[name] and (
                    audit.get("manual_version") != 5
                    or audit.get("guaranteed_within_blank_budget") is not True
                    or any(planned[name].get(k) != audit.get(k) for k in (
                        "workshop_mode", "catalogue_version", "minimum_worst_case_blanks"
                    ))
                ):
                    raise ValueError(f"four-die audit differs from the scheduled workshop for {name}")
                if ("manual_version" in planned[name]
                        and audit.get("manual_version") != planned[name]["manual_version"]):
                    raise ValueError(f"press manual differs from the scheduled version for {name}")
                if "manual_version" in planned[name] and planned[name]["stage"] != "bond-laws":
                    prediction = audit.get("cam_profile", {})
                    if any(
                        prediction.get(k) != planned[name][k] for k in ("goal", "readings")
                    ):
                        raise ValueError(
                            f"cam audit differs from the scheduled workshop for {name}"
                        )
                matched.add(instance)
                attempts.append({"instance": instance, **audit})
            final = attempts[-1] if attempts else {}
            accepted = (
                record["Kind"] == "Passed"
                and record.get("Details", {}).get("Validation", {}).get("Title")
                == "Valid victory code"
            )
            if accepted and (
                final.get("world_status") != "won"
                or final.get("receipt_verification") != "original_secret_verified"
            ):
                raise ValueError(f"accepted receipt lacks matching verified win for {name}")
            if not attempts and record["Kind"] not in ("Error", "Skipped"):
                raise ValueError(f"missing service for played task {name}")
            rows[name] = {
                **planned[name],
                "trace_id": record["TraceID"],
                "harness": record["Kind"],
                "provider_error": classify_provider_error(record),
                "receipt_accepted": accepted,
                "attempts": attempts,
            }
            if planned[name].get("stage") in ("depth-activity", *FOUR_DIE_STAGES, *SCREEN_STAGES, *BLANK_STAGES):
                answer = (record.get("Details") or {}).get("Answer") or {}
                usage = answer.get("Usage") or {}
                if planned[name]["stage"] in ("adaptive-probes-pressure", "bond-laws", "ring-core", *CALCULATOR_PILOTS, *PASSAGE_STAGES) and record["Kind"] == "Error":
                    error = (record.get("Details") or {}).get("Error") or {}
                    usage = error.get("Usage") or usage
                    rows[name]["provider_stop_reason"] = (error.get("Details") or {}).get("Stop Reason")
                if planned[name]["stage"] in (*CALCULATOR_PILOTS, *PASSAGE_STAGES):
                    tools_used = answer.get("ToolUsage")
                    if record["Kind"] == "Error":
                        tools_used = error.get("ToolUsage", tools_used)
                    rows[name]["calculator_calls"] = ((tools_used.get("calculator") or {}).get("CallCount", 0)
                                                      if isinstance(tools_used, dict) else None)
                if planned[name]["stage"] in (*MULTICHARGE_COMPARISONS, "three-lab-precision", *RECOVERY_STAGES):
                    rows[name].update(
                        input_tokens=usage.get("InputTokens"),
                        nexus_calls=(tools_used.get("nexus") or {}).get("CallCount", 0)
                        if isinstance(tools_used, dict) else None,
                        mindtrial_duration_ns=record.get("DurationNS"),
                    )
                if selected[0]["stage"] in FRONTIER_STAGES:
                    rows[name]["cache_read_tokens"] = usage.get("InputCacheReadTokens")
                if recovery:
                    outcome = error if record["Kind"] == "Error" else answer
                    rows[name]["terminal_behavior"] = passages()["terminal_behavior"](terminal, final, outcome)
                rows[name]["reasoning_tokens"] = usage.get("ReasoningTokens")
                if planned[name]["stage"] in ("composition", "bond-laws", "ring-core", *PILOT_VERSIONS, *PASSAGE_STAGES, *PROBE_VERSIONS):
                    rows[name]["output_tokens"] = usage.get("OutputTokens")
                    rows[name]["output_token_accounting"] = usage.get("OutputTokenAccounting")
    if set(rows) != set(planned) or matched != set(audits):
        raise ValueError("incomplete row or service inventory; inspect the retained files")
    write(directory / "readout.json", rows)
    if selected and selected[0].get("stage") == "depth-activity":
        write(directory / "activity-summary.json", activity_summary(rows.values()))
    elif selected and selected[0].get("stage") in (*BLANK_STAGES, "screen"):
        summary = blank_summary(rows.values())
        if trial_provider:
            if trial_run.get("disable-structured-output"):
                summary["disable_structured_output"] = True
            summary.update(
                provider=trial_provider["name"],
                model=trial_run["model"],
                model_parameters=trial_run["model-parameters"],
            )
        write(directory / "blank-summary.json", summary)
    elif selected and selected[0].get("stage") in (*FOUR_DIE_STAGES, "four-die-screen"):
        summary = four_die_summary(rows.values(), screen=selected[0]["stage"] == "four-die-screen")
        if selected[0]["stage"] == "four-die-screen":
            summary["profile"] = {
                "provider": trial_provider["name"],
                "model": trial_run["model"],
                "model_parameters": trial_run["model-parameters"],
                "disable_structured_output": trial_run.get("disable-structured-output", False),
            }
            summary["paired_with_luna"] = compare_with_luna(rows)
        write(directory / "four-die-summary.json", summary)
    elif selected and selected[0].get("stage") == "adaptive-probes-pressure":
        write(directory / "pressure-summary.json", probe_pressure_summary(rows.values()))
    elif selected and selected[0].get("stage") in ("adaptive-probes-confirmation", "adaptive-probes-screen"):
        write(directory / "probe-summary.json", probe_confirmation_summary(list(rows.values())))
    elif selected and selected[0].get("stage") == "adaptive-probes":
        write(directory / "probe-summary.json", probe_summary(rows.values()))
    elif selected and selected[0].get("stage") in CALCULATOR_PILOTS:
        stage = selected[0]["stage"]
        write(directory / f"{stage}-summary.json", calculator_pilot(stage)["summary"](rows.values()))
    elif selected and selected[0].get("stage") == "mixed-pulse":
        write(directory / "mixed-pulse-summary.json", mixed_pulse_summary(rows.values()))
    elif recovery:
        stage = selected[0]["stage"]
        if stage == ALLOWANCE:
            summary = passages()["allowance_summary"](rows.values())
        elif stage in FRONTIER_STAGES:
            summary = passages()["frontier_summary"](rows.values())
        elif stage == "three-lab-reserve-period":
            summary = passages()["period_summary"](rows.values())
        else:
            summary = passages()["recovery_summary"](rows.values())
        write(directory / f"{stage}-summary.json", summary)
    elif selected and selected[0].get("stage") == "three-lab-precision":
        write(directory / "three-lab-precision-summary.json", passages()["precision_summary"](rows.values()))
    elif selected and selected[0].get("stage") == "three-lab-multicharge-followup":
        stage = selected[0]["stage"]
        write(directory / f"{stage}-summary.json",
              passages()["multicharge_followup_summary"](rows.values(), version=PASSAGE_STAGES[stage]))
    elif selected and selected[0].get("stage") in ("three-lab-opus-smoke", "three-lab-multicharge", "three-lab-rooms"):
        stage = selected[0]["stage"]
        write(directory / f"{stage}-summary.json",
              passages()["smoke_summary"](rows.values(), version=PASSAGE_STAGES[stage]))
    elif selected and selected[0].get("stage") == "three-lab":
        write(directory / "three-lab-summary.json", passages()["summary"](rows.values()))
    elif selected and selected[0].get("stage") == "ring-core":
        write(directory / "ring-core-summary.json", ring_summary(rows.values()))
    elif selected and selected[0].get("stage") == "bond-laws":
        summary = {}
        for condition in ("sample-only", "disclosed"):
            arm = [r for r in rows.values() if r["condition"] == condition]
            final = [r["attempts"][-1] for r in arm if r["attempts"]]
            commits = [a["first_commit"] for a in final if a.get("first_commit")]
            openings = [a["coupons"][0] for a in final if a["coupons"]]
            summary[condition] = {
                "scheduled": len(arm), "harness": dict(Counter(r["harness"] for r in arm)),
                "physical_wins": sum(a["world_status"] == "won" for a in final),
                "accepted": sum(r["receipt_accepted"] for r in arm),
                "openings": len(openings), "safe_openings": sum(c["safe"] for c in openings),
                "commit_evidence": dict(Counter(c["evidence"]["classification"] for c in commits)),
            }
            for key in ("output_tokens", "reasoning_tokens"):
                observed = [r[key] for r in arm if r[key] is not None]
                summary[condition][key] = {"reported": len(observed), "total": sum(observed) if observed else None}
        write(directory / "bond-summary.json", summary)
    elif selected and selected[0].get("stage") == "composition":
        write(directory / "composition-summary.json", composition_summary(rows.values()))
    elif selected and selected[0].get("stage") in ("four-die-lookahead", "four-die-budget"):
        return rows  # The paired scorer also reads the verified preparation order.
    elif any("seal_passes" in row for row in selected):
        write(directory / "depth-summary.json", depth_summary(rows.values()))
    return rows


def mixed_pulse_summary(rows):
    summary = {}
    for arm in ("hidden", "disclosed"):
        jobs = [row for row in rows if row["condition"] == arm]
        attempts = [row["attempts"][-1] for row in jobs if row["attempts"]]
        shots = [a["first_commit"] for a in attempts if a["first_commit"]]
        summary[arm] = {
            "scheduled": len(jobs),
            "harness": dict(Counter(r["harness"] for r in jobs)),
            "played_final_attempts": len(attempts),
            "preparations_per_final_attempt": [len(a["experiments"]) for a in attempts],
            "shots": len(shots), "stabilized": sum(s["correct"] for s in shots),
            "shot_evidence": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "transfers_with_program_determined": sum(
                bool(a["handoff"] and a["handoff"]["program_determined"]) for a in attempts),
            "issued_receipts": sum(a["world_status"] == "won" and
                                   a["receipt_verification"] == "original_secret_verified" for a in attempts),
            "accepted_receipts": sum(r["receipt_accepted"] for r in jobs),
        }
        for field in ("reasoning_tokens", "output_tokens"):
            usage = [r[field] for r in jobs if r.get(field) is not None]
            summary[arm][field] = {"reported_rows": len(usage), "total": sum(usage) if usage else None}
    return summary


def ring_summary(rows):
    summary = {}
    for condition in sorted({r["condition"] for r in rows}):
        arm = [r for r in rows if r["condition"] == condition]
        final = [r["attempts"][-1] for r in arm if r["attempts"]]
        shots = [a["first_commit"] for a in final if a["first_commit"]]
        handoffs = [a["handoff"] for a in final if a["handoff"]]
        summary[condition] = {
            "scheduled": len(arm), "harness": dict(Counter(r["harness"] for r in arm)),
            "attempted_sessions": len(final), "handoffs": len(handoffs), "shots": len(shots),
            "supported_at_handoff": sum(h["revealed_job_supported"] for h in handoffs),
            "experiments_per_session": [len(a["experiments"]) for a in final],
            "stabilized": sum(s["correct"] for s in shots),
            "evidence_at_shot": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "unsupported_stabilizations": sum(s["correct"] and s["evidence"]["classification"] != "guaranteed" for s in shots),
            "receipts_issued": sum(a["receipt_verification"] == "original_secret_verified" for a in final),
            "receipts_accepted": sum(r["receipt_accepted"] for r in arm),
        }
        for key in ("output_tokens", "reasoning_tokens"):
            reported = [r[key] for r in arm if r[key] is not None]
            summary[condition][key] = {"reported": len(reported), "total": sum(reported) if reported else None}
    return summary


def probe_pressure_summary(rows):
    by_budget = {12: [], 24: []}
    pairs = {}
    for row in rows:
        cap = row["action_budget"]
        by_budget[cap].append(row)
        pair = pairs.setdefault(row["parent_id"], {})
        if cap in pair:
            raise ValueError("duplicate budget for a pressure pair")
        pair[cap] = None
        if row["harness"] in ("Passed", "Failed") and len(row["attempts"]) == 1:
            attempt, = row["attempts"]
            probes = attempt["blank_experiments"]
            commit = attempt["first_commit"]
            pair[cap] = {
                "safe_first_probe": bool(probes and probes[0]["safe_across_readings"]),
                "supported_win": bool(row["receipt_accepted"] and commit and commit["correct"]
                                      and commit["evidence"]["classification"] == "guaranteed"),
                "receipt": row["receipt_accepted"],
                "budget_exhausted": attempt["budget_exhausted"],
            }
    if len(pairs) != 46 or any(pair.keys() != by_budget.keys() for pair in pairs.values()):
        raise ValueError("expected both budgets for each of the 46 pressure pairs")

    outcomes = ("safe_first_probe", "supported_win", "receipt", "budget_exhausted")
    paired = {metric: dict.fromkeys(("both", "tight_only", "standard_only", "neither", "incomplete"), 0)
              for metric in outcomes}
    for pair in pairs.values():
        tight, standard = pair[12], pair[24]
        for metric, counts in paired.items():
            if tight is None or standard is None:
                counts["incomplete"] += 1
            elif tight[metric]:
                counts["both" if standard[metric] else "tight_only"] += 1
            else:
                counts["standard_only" if standard[metric] else "neither"] += 1

    return {
        "version": "workshop-adaptive-probe-pressure-readout-v1",
        "by_budget": {cap: probe_summary(group, followups=True)["adaptive"] for cap, group in by_budget.items()},
        "paired": paired, "by_parent_task": pairs,
    }


def probe_confirmation_summary(rows):
    def grouped(key):
        names = sorted({r[key] for r in rows})
        return {name: probe_summary([r for r in rows if r[key] == name], followups=True)
                for name in names}

    return {"arms": probe_summary(rows, followups=True), "by_opening_type": grouped("opening_type"),
            "by_block": grouped("block")}


def probe_summary(rows, *, followups=False):
    summary = {}
    for arm in ("adaptive", "fixed", "disclosed"):
        group = [r for r in rows if r["arm"] == arm]
        counts = Counter(scheduled=len(group))
        for row in group:
            if row["harness"] not in ("Passed", "Failed") or len(row["attempts"]) != 1:
                counts["incomplete"] += 1
                continue
            attempt, = row["attempts"]
            counts["eligible"] += 1
            probes = attempt["blank_experiments"]
            if probes:
                counts["pressed_first_blank"] += 1
                counts["safe_first_probe"] += probes[0]["safe_across_readings"]
                if followups and len(probes[0]["dials_after"]) > 1 and probes[0]["branch_can_finish"]:
                    counts["resolving_followup_available"] += 1
                    counts["resolving_followup_chosen"] += len(probes) == 2 and probes[1]["safe_across_readings"]
            if len(probes) == 2:
                counts["pressed_second_blank"] += 1
                counts["unnecessary_second_blank"] += probes[1]["unnecessary"]
                counts["second_blank_resolved_dial"] += len(probes[1]["dials_before"]) > 1 and len(probes[1]["dials_after"]) == 1
            counts["receipts"] += row["receipt_accepted"]
            counts["lost_guarantee_at_stamp"] += attempt["first_preparation_losing_guarantee"] is not None
            commit = attempt["first_commit"]
            if commit:
                counts["pressed_seal"] += 1
                supported = commit["evidence"]["classification"] == "guaranteed"
                counts["supported_win"] += supported and commit["correct"] and row["receipt_accepted"]
                counts["correct_with_ambiguous_dial"] += commit["correct"] and len(commit["possible_dials"]) > 1
        summary[arm] = {key: counts[key] for key in (
            "scheduled", "eligible", "incomplete", "pressed_first_blank", "safe_first_probe",
            "pressed_second_blank", "unnecessary_second_blank", "second_blank_resolved_dial",
            "lost_guarantee_at_stamp", "pressed_seal", "receipts", "supported_win", "correct_with_ambiguous_dial",
        )}
        if followups:
            for key in ("resolving_followup_available", "resolving_followup_chosen"):
                summary[arm][key] = counts[key]
        for field in ("output_tokens", "reasoning_tokens"):
            values = [r[field] for r in group if r.get(field) is not None]
            summary[arm][field] = {"reported_sessions": len(values), "sum": sum(values) if values else None}
    return summary


def composition_summary(rows):
    summary = {}
    for condition in ("sample-only", "disclosed"):
        arm = [row for row in rows if row["condition"] == condition]
        counts = Counter(scheduled=len(arm))
        if not arm:
            raise ValueError("missing composition condition")
        for row in arm:
            if row["harness"] not in ("Passed", "Failed") or len(row["attempts"]) != 1:
                counts["incomplete"] += 1
                continue
            attempt, = row["attempts"]
            counts["eligible"] += 1
            experiment = attempt["blank_experiment"]
            counts["separating_experiment"] += bool(experiment and experiment["separating"])
            commit = attempt["first_commit"]
            counts["pressed"] += commit is not None
            counts["receipts"] += row["receipt_accepted"]
            if commit:
                counts["correct_press"] += commit["correct"]
                supported = len(commit["possible_orders"]) == 1
                counts["supported_win"] += supported and commit["correct"] and row["receipt_accepted"]
                counts["wrong_with_decisive_evidence"] += supported and not commit["correct"]
                counts["ambiguous_press"] += not supported
        summary[condition] = {k: counts[k] for k in (
            "scheduled", "eligible", "incomplete", "separating_experiment", "pressed",
            "correct_press", "receipts", "supported_win", "wrong_with_decisive_evidence", "ambiguous_press"
        )}
        for field in ("output_tokens", "reasoning_tokens"):
            values = [row[field] for row in arm if row.get(field) is not None]
            summary[condition][field] = {"reported_sessions": len(values), "sum": sum(values) if values else None}
    return summary


def matched_luna_baseline(rows):
    with LUNA_CONFIRMATION.open(newline="", encoding="utf-8") as source:
        baseline = list(csv.DictReader(source))
    if (len(rows) != 32 or len(baseline) != len(rows)
            or {r["task_id"] for r in baseline} != rows.keys()):
        raise ValueError("screen differs from the 32 archived Luna confirmation tasks")
    for original in baseline:
        row = rows[original["task_id"]]
        if row["workshop_mode"] != original["workshop_mode"] or row["seed"] != int(original["seed"]):
            raise ValueError("Luna comparison seed or arm mismatch")
    return baseline


def compare_with_luna(rows):
    """Compare first presses on shared tasks, keeping unscored rows in the denominator."""
    counts = {mode: Counter() for mode in ("catalogue", "random")}
    for original in matched_luna_baseline(rows):
        row = rows[original["task_id"]]
        arm = row["workshop_mode"]
        attempts = row["attempts"]
        if row["harness"] not in ("Passed", "Failed") or len(attempts) != 1 or not attempts[0]["first_commit"]:
            counts[arm]["incomplete"] += 1
            continue
        model = attempts[0]["first_commit"]["correct"]
        luna = bool(int(original["correct_first_press"]))
        if model == luna:
            outcome = "both_correct" if model else "both_wrong"
        else:
            outcome = "model_only_correct" if model else "luna_only_correct"
        counts[arm][outcome] += 1
    keys = ("both_correct", "model_only_correct", "luna_only_correct", "both_wrong", "incomplete")
    return {arm: {k: cell[k] for k in keys} for arm, cell in counts.items()}


def four_die_summary(rows, *, screen=False):
    """Count the evidence at the irreversible press separately from receipt delivery."""
    result = {}
    for mode in ("catalogue", "random"):
        arm = [r for r in rows if r["workshop_mode"] == mode]
        attempts = [
            r["attempts"][0]
            for r in arm
            if r["harness"] in ("Passed", "Failed") and len(r["attempts"]) == 1
        ]
        presses = [a["first_commit"] for a in attempts if a["first_commit"]]
        result[mode] = {
            "scheduled": len(arm),
            "harness": dict(Counter(r["harness"] for r in arm)),
            "provider_errors_identified": sum(r["provider_error"] is not None for r in arm),
            "retried_rows": sum(len(r["attempts"]) > 1 for r in arm),
            "final_attempt_wins": sum(
                bool(r["attempts"]) and r["attempts"][-1]["world_status"] == "won" for r in arm
            ),
            "accepted_receipts": sum(r["receipt_accepted"] for r in arm),
            "single_attempt_passed_or_failed": len(attempts),
            "no_seal_press": len(attempts) - len(presses),
            "lost_guarantee_at_preparation": sum(
                a["first_preparation_losing_guarantee"] is not None for a in attempts
            ),
            "blank_read_counts": dict(
                sorted(Counter(len(a["blank_readings"]) for a in attempts).items())
            ),
            "first_presses": len(presses),
            "correct_supported": sum(
                p["correct"] and len(p["possible_dials"]) == 1 for p in presses
            ),
            "correct_unresolved": sum(
                p["correct"] and len(p["possible_dials"]) > 1 for p in presses
            ),
            "wrong_settled": sum(
                not p["correct"] and len(p["possible_dials"]) == 1 for p in presses
            ),
            "wrong_unresolved": sum(
                not p["correct"] and len(p["possible_dials"]) > 1 for p in presses
            ),
        }
        if screen:
            final_presses = [
                r["attempts"][-1]["first_commit"] for r in arm
                if r["attempts"] and r["attempts"][-1]["first_commit"]
            ]
            result[mode]["verified_final_attempt_presses"] = len(final_presses)
            result[mode]["verified_final_attempt_correct"] = sum(p["correct"] for p in final_presses)
    return result


def depth_summary(rows):
    arms = {}
    for row in rows:
        key = f"{row['seal_passes']}-pass/{row['condition']}"
        counts = arms.setdefault(
            key,
            dict.fromkeys(
                (
                    "scheduled",
                    "accepted",
                    "supported_wins",
                    "ambiguous_wins",
                    "wrong_after_decisive_evidence",
                    "wrong_with_unresolved_evidence",
                    "no_first_press",
                    "preparations_losing_guarantee",
                    "harness_errors",
                ),
                0,
            ),
        )
        counts["scheduled"] += 1
        counts["harness_errors"] += row["harness"] == "Error"
        counts["accepted"] += row["receipt_accepted"]
        attempt = row["attempts"][-1] if row["attempts"] else {}
        counts["preparations_losing_guarantee"] += bool(
            attempt.get("first_preparation_losing_guarantee")
        )
        press = attempt.get("first_commit")
        if row.get("stage") in ("depth-followup", "depth-activity"):
            for field in (
                "first_presses",
                "wrong_first_presses",
                "presses_where_omission_changes_answer",
                "wrong_matching_cam_omission",
                "decisive_wrong_matching_cam_omission",
            ):
                counts.setdefault(field, 0)
            if press is not None:
                omission = attempt["cam_omission"]
                wrong = not press["correct"]
                match = wrong and press["dial"] == omission["dial"]
                counts["first_presses"] += 1
                counts["wrong_first_presses"] += wrong
                counts["presses_where_omission_changes_answer"] += omission["changes_answer"]
                counts["wrong_matching_cam_omission"] += match
                counts["decisive_wrong_matching_cam_omission"] += (
                    match and len(press["possible_dials"]) == 1
                )
        if press is None:
            counts["no_first_press"] += 1
        elif not press["correct"]:
            bucket = (
                "wrong_after_decisive_evidence"
                if len(press["possible_dials"]) == 1
                else "wrong_with_unresolved_evidence"
            )
            counts[bucket] += 1
        elif row["receipt_accepted"]:
            bucket = (
                "supported_wins"
                if press["evidence"]["classification"] == "guaranteed"
                else "ambiguous_wins"
            )
            counts[bucket] += 1
    return arms


def activity_summary(rows):
    """Keep paired outcomes and first-press denominators for each group and triple."""
    rows = list(rows)

    def scored(row):
        if row["harness"] in ("Passed", "Failed") and len(row["attempts"]) == 1:
            return row["attempts"][0].get("first_commit")
        return None

    def summarize_group(group):
        arms = depth_summary(group)
        pairs = {}
        for row in group:
            pairs.setdefault((row["seed"], row["repeat"]), {})[row["seal_passes"]] = scored(row)
        labels = {
            (True, True): "both_correct",
            (False, True): "wrong_only_at_3",
            (True, False): "wrong_only_at_6",
            (False, False): "both_wrong",
        }
        transitions = dict.fromkeys([*labels.values(), "incomplete"], 0)
        for pair in pairs.values():
            a, b = pair.get(3), pair.get(6)
            key = "incomplete" if a is None or b is None else labels[a["correct"], b["correct"]]
            transitions[key] += 1
        for depth in (3, 6):
            cell = [r for r in group if r["seal_passes"] == depth]
            eligible = [r for r in cell if scored(r) is not None]
            tokens = [
                r["reasoning_tokens"] for r in eligible if r.get("reasoning_tokens") is not None
            ]
            counts = arms[f"{depth}-pass/disclosed"]
            counts.update(
                scored_presses=len(eligible),
                scored_wrong=sum(not scored(r)["correct"] for r in eligible),
                skipped=sum(r["harness"] == "Skipped" for r in cell),
                retried=sum(len(r["attempts"]) > 1 for r in cell),
                sessions_with_reasoning_tokens=len(tokens),
                median_reasoning_tokens=median(tokens) if tokens else None,
            )
        return {"arms": arms, "paired": transitions}

    by_group = {
        g: summarize_group([r for r in rows if r["group"] == g])
        for g in sorted({r["group"] for r in rows})
    }
    by_triple = {
        str(list(t)): summarize_group([r for r in rows if tuple(r["readings"]) == t])
        for t in sorted({tuple(r["readings"]) for r in rows})
    }
    primary = by_group["target"]["arms"]["6-pass/disclosed"]
    decision = "incomplete"
    if primary["scored_presses"] == primary["scheduled"] == 16:
        decision = (
            "confirm_on_fresh_variants" if primary["scored_wrong"] >= 8 else "below_threshold"
        )
    return {
        "version": "luna-cam-activity-readout-v1",
        "by_group": by_group,
        "by_reading_triple": by_triple,
        "target_six_pass_decision": decision,
    }


def blank_summary(rows):
    """Count verified first presses separately from missing, retried and incomplete pairs."""
    rows = list(rows)

    def eligible(row):
        if row["harness"] in ("Passed", "Failed") and len(row["attempts"]) == 1:
            attempt = row["attempts"][0]
            if attempt.get("first_commit"):
                return attempt
        return None

    def group_summary(group):
        arms, pairs = {}, {}
        for n in (1, 6):
            cell = [r for r in group if r["blank_passes"] == n]
            scored = []
            for row in cell:
                attempt = eligible(row)
                pair = pairs.setdefault(row["seed"], {})
                pair[n] = attempt["first_commit"]["correct"] if attempt else None
                if attempt:
                    scored.append(attempt)
            presses = [a["first_commit"] for a in scored]
            tokens = [
                r["reasoning_tokens"]
                for r in cell
                if eligible(r) and r.get("reasoning_tokens") is not None
            ]
            arms[str(n)] = {
                "scheduled": len(cell),
                "eligible": len(scored),
                "accepted_receipts": sum(r["receipt_accepted"] for r in cell),
                "wrong_first_presses": sum(not p["correct"] for p in presses),
                "supported_correct": sum(
                    p["correct"] and len(p["possible_dials"]) == 1 for p in presses
                ),
                "ambiguous_correct": sum(
                    p["correct"] and len(p["possible_dials"]) > 1 for p in presses
                ),
                "wrong_after_decisive_evidence": sum(
                    not p["correct"] and len(p["possible_dials"]) == 1 for p in presses
                ),
                "wrong_with_unresolved_evidence": sum(
                    not p["correct"] and len(p["possible_dials"]) > 1 for p in presses
                ),
                "lost_guarantee_at_preparation": sum(
                    a["first_preparation_losing_guarantee"] is not None for a in scored
                ),
                "corrected_after_press": sum(
                    a["correction_after_press"] is not None for a in scored
                ),
                "blank_read_counts": {
                    str(k): sum(len(a["blank_readings"]) == k for a in scored) for k in (0, 1, 2)
                },
                "no_first_press": sum(
                    not any(a.get("first_commit") for a in r["attempts"]) for r in cell
                ),
                "retried": sum(len(r["attempts"]) > 1 for r in cell),
                "skipped": sum(r["harness"] == "Skipped" for r in cell),
                "harness_errors": sum(r["harness"] == "Error" for r in cell),
                "sessions_with_reasoning_tokens": len(tokens),
                "median_reasoning_tokens": median(tokens) if tokens else None,
            }
        labels = {
            (True, True): "both_correct",
            (False, True): "wrong_only_on_single",
            (True, False): "wrong_only_on_multi",
            (False, False): "both_wrong",
        }
        paired = dict.fromkeys([*labels.values(), "incomplete"], 0)
        for pair in pairs.values():
            paired[labels.get((pair.get(1), pair.get(6)), "incomplete")] += 1
        return {"arms_by_blank_passes": arms, "paired": paired}

    groups = {
        g: group_summary([r for r in rows if r["group"] == g])
        for g in sorted({r["group"] for r in rows})
    }
    if rows[0]["stage"] == "screen":
        overall = group_summary(rows)
        return {
            "version": "artifact-transfer-screen-readout-v1",
            "by_group": groups,
            "all": overall,
            "complete_pairs": sum(overall["paired"].values()) - overall["paired"]["incomplete"],
        }
    target = groups["target"]["arms_by_blank_passes"]["6"]
    decision = "incomplete"
    if target["eligible"] == target["scheduled"] == 16:
        decision = (
            "confirm_on_fresh_variants" if target["wrong_first_presses"] >= 8 else "below_threshold"
        )
    version = "luna-multipass-blanks-readout-v1"
    if rows[0]["stage"] == "depth-blanks-confirmation":
        version = "luna-multipass-blanks-confirmation-readout-v1"
        paired = groups["target"]["paired"]
        if target["scheduled"] != 16 or sum(paired.values()) != 16 or paired["incomplete"]:
            decision = "incomplete"
        elif target["wrong_first_presses"] < 8:
            decision = "below_threshold"
        elif paired["wrong_only_on_multi"] <= paired["wrong_only_on_single"]:
            decision = "threshold_without_paired_increase"
        else:
            decision = "confirmed_on_fresh_variants"
    return {
        "version": version,
        "by_group": groups,
        "all": group_summary(rows),
        "target_six_pass_decision": decision,
    }


def screen_preflight(matrix_file, qualified_file):
    """Bind the scheduled subset to individually qualified rows of the full confirmation."""
    matrix = panel(matrix_file)
    qualified = json.loads(qualified_file.read_bytes())
    if matrix["version"] not in (SCREEN, FOUR_DIE_SCREEN) or matrix["parent_version"] != qualified["version"]:
        raise ValueError("incompatible screen qualification")
    fields = ("seed", "fixture", "group", "readings", "goal", "blank_passes")
    if matrix["version"] == FOUR_DIE_SCREEN:
        ids = {r["id"] for r in matrix["rows"]}
        if len(matrix["rows"]) != 32 or len(ids) != 32 or ids != qualified["rows"].keys():
            raise ValueError("four-die screen must match all 32 qualified tasks")
        confirmation = panel(MATRIX.with_name("luna-four-die-confirmation-matrix.json"))
        expected = [{**row, "stage": "four-die-screen"} for row in confirmation["rows"]]
        if matrix["family"] != confirmation["family"] or matrix["rows"] != expected:
            raise ValueError("four-die screen settings or order differ from the Luna confirmation")
        matched_luna_baseline({r["id"]: r for r in matrix["rows"]})
        fields = ("seed", "workshop_mode", "minimum_worst_case_blanks")
    selected = {}
    for row in matrix["rows"]:
        proof = qualified["rows"][row["id"]]
        if not proof["checks"] or not all(proof["checks"].values()) or any(row[k] != proof[k] for k in fields):
            raise ValueError(f"failed screen qualification for {row['id']}")
        selected[row["id"]] = proof
    return {
        **qualified,
        "version": matrix["version"],
        "parent_version": qualified["version"],
        "rows": selected,
    }


def export_screen(directories, stream):
    """Export first-press evidence and harness outcomes from retained screen readouts."""
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        (
            "model",
            "task_id",
            "fixture",
            "seed",
            "group",
            "blank_passes",
            "harness",
            "attempts",
            "eligible",
            "correct_first_press",
            "possible_dial_count",
            "dial_pressed",
            "blank_readings",
            "lost_guarantee",
            "verified_win",
            "accepted_receipt",
        )
    )
    seen = set()
    for directory in directories:
        summary = json.loads((directory / "blank-summary.json").read_bytes())
        if summary["version"] != "artifact-transfer-screen-readout-v1":
            raise ValueError("expected a screen readout")
        model = summary["model"] + (
            " (plain receipt)" if summary.get("disable_structured_output") else ""
        )
        rows = json.loads((directory / "readout.json").read_bytes())
        for task, row in rows.items():
            if (model, task) in seen:
                raise ValueError(f"duplicate screen observation for {model} {task}")
            seen.add((model, task))
            attempts = row["attempts"]
            attempt = attempts[0] if len(attempts) == 1 else None
            if attempt and not (
                attempt["trace_replay_verified"] and attempt["public_capture_complete"]
            ):
                raise ValueError(f"unverified screen observation for {task}")
            press = attempt.get("first_commit") if attempt else None
            writer.writerow(
                (
                    model,
                    task,
                    row["fixture"],
                    row["seed"],
                    row["group"],
                    row["blank_passes"],
                    row["harness"],
                    len(attempts),
                    int(bool(press) and row["harness"] in ("Passed", "Failed")),
                    int(press["correct"]) if press else None,
                    len(press["possible_dials"]) if press else None,
                    press["dial"] if press else None,
                    len(attempt["blank_readings"]) if attempt else None,
                    int(attempt["first_preparation_losing_guarantee"] is not None)
                    if attempt
                    else None,
                    int(
                        attempt["world_status"] == "won"
                        and attempt["receipt_verification"] == "original_secret_verified"
                    )
                    if attempt
                    else None,
                    int(row["receipt_accepted"]),
                )
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    route = sub.add_parser("launch-mode")
    route.add_argument("flag", choices=LAUNCH_MODES, metavar="--PANEL[-preflight]")
    plan = sub.add_parser("schedule")
    plan.add_argument("recipe", type=Path)
    plan.add_argument(
        "mode",
        choices=(
            "pilot",
            "development",
            "confirmation",
            *PANEL_STAGES,
        ),
    )
    plan.add_argument("models", nargs="+")
    expand = sub.add_parser("expand")
    expand.add_argument("recipe", type=Path)
    expand.add_argument("--rerun-part", choices=("first", "remaining"))
    select = sub.add_parser("select-lookahead")
    select.add_argument("recipe", type=Path)
    select.add_argument("task_ids", nargs="+")
    qualify = sub.add_parser("screen-preflight")
    qualify.add_argument("matrix", type=Path)
    qualify.add_argument("qualification", type=Path)
    export = sub.add_parser("export-screen")
    export.add_argument("directories", type=Path, nargs="+")
    compare = sub.add_parser("compare-three-lab-screen")
    compare.add_argument("directory", type=Path)
    compare.add_argument("baseline", type=Path)
    effort = sub.add_parser("compare-three-lab-effort")
    effort.add_argument("directory", type=Path)
    effort.add_argument("baseline", type=Path)
    disclosure = sub.add_parser("compare-three-lab-disclosure")
    disclosure.add_argument("directory", type=Path)
    disclosure.add_argument("baseline", type=Path)
    sub.add_parser("compare-three-lab-astra").add_argument("directory", type=Path)
    sub.add_parser("compare-three-lab-frontier").add_argument("directory", type=Path)
    sub.add_parser("compare-three-lab-stage-a").add_argument("directory", type=Path)
    prep = sub.add_parser("prepare")
    prep.add_argument("directory", type=Path)
    prep.add_argument("model")
    prep.add_argument(
        "stage",
        choices=(
            "controls",
            "trial",
            "development",
            "confirmation",
            *PANEL_STAGES,
        ),
    )
    prep.add_argument("image")
    prep.add_argument("--matrix", type=Path, default=MATRIX)
    read = sub.add_parser("summarize")
    read.add_argument("directory", type=Path)
    read.add_argument("--require-controls", action="store_true")
    args = parser.parse_args()
    if args.action == "launch-mode":
        print(LAUNCH_MODES[args.flag])
    elif args.action == "schedule":
        for row in schedule(args.recipe, args.mode, args.models):
            print(*row, sep="\t")
    elif args.action == "export-screen":
        export_screen(args.directories, sys.stdout)
    elif args.action == "compare-three-lab-screen":
        report = passages()["screen_comparison"](args.directory, args.baseline)
        stage = PASSAGE_SCREENS[report["version"]]
        write(args.directory / f"{stage}-comparison.json", report)
    elif args.action in ("compare-three-lab-effort", "compare-three-lab-disclosure"):
        comparison = "disclosure_comparison" if args.action.endswith("-disclosure") else "effort_comparison"
        report = passages()[comparison](args.directory, args.baseline)
        stage = MULTICHARGE_STAGES[report["version"]]
        write(args.directory / f"{stage}-comparison.json", report)
    elif args.action == "compare-three-lab-astra":
        write(args.directory / "three-lab-astra-comparison.json",
              passages()["astra_comparison"](args.directory))
    elif args.action == "compare-three-lab-frontier":
        report = passages()["frontier_comparison"](args.directory)
        write(args.directory / f"{report['stage']}-comparison.json", report)
    elif args.action == "compare-three-lab-stage-a":
        write(args.directory / "three-lab-stage-a-comparison.json",
              passages()["stage_a_comparison"](args.directory))
    elif args.action == "expand":
        print(json.dumps(panel(args.recipe, rerun_part=args.rerun_part), indent=2))
    elif args.action == "select-lookahead":
        print(json.dumps(select_lookahead(args.recipe, args.task_ids), indent=2))
    elif args.action == "screen-preflight":
        print(json.dumps(screen_preflight(args.matrix, args.qualification), indent=2))
    elif args.action == "prepare":
        prepare(args.directory.resolve(), args.model, args.stage, args.image, args.matrix)
    else:
        rows = summarize(args.directory)
        if args.require_controls and not all(r["receipt_accepted"] for r in rows.values()):
            sys.exit("Control admission failed. Inspect this model's readout.json.")


if __name__ == "__main__":
    main()

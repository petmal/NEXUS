"""Freeze paired independent sessions and summarize observed three-lab outcomes."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json

STAGE = "three-lab"
VERSION = "three-lab-passage-pilot-v1"
SMOKE_VERSION = "three-lab-opus-smoke-v1"
SMOKE_CELLS = ((1, 1), (2, 1), (2, 2), (3, 1), (3, 2))
CONDITIONS = ("hidden", "disclosed")
ALLOWANCE = "three-lab-frontier-allowance"
FRONTIER = ("three-lab-frontier", "three-lab-frontier-paired", "three-lab-orbit-pair", ALLOWANCE)


def task_id(version, seed, theory, discovery):
    return "TP-" + sha256(f"{version}/{seed}/{theory}/{discovery}".encode()).hexdigest()[:12]


def task_row(matrix, stage, seed, theory, discovery):
    return {
        "id": task_id(matrix["version"], seed, theory, discovery),
        "stage": stage,
        "family": matrix["family"],
        "seed": seed,
        "condition": {1: "disclosed", 2: "equations", 3: "hidden"}[theory],
        "briefing_version": matrix["briefing_version"],
        "theory_level": theory,
        "discovery_level": discovery,
        "repeat": 1,
    }


def expand_smoke(matrix, recipe):
    cells = [(cell["theory_level"], cell["discovery_level"]) for cell in matrix["cells"]]
    if tuple(cells) != SMOKE_CELLS or matrix["default_models"] != ["opus"]:
        raise ValueError("the Opus smoke requires one fresh task in each of the five cells")
    profile = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]["opus"]
    profile["model-parameters"]["effort"] = matrix["effort"]
    rows = [task_row(matrix, "three-lab-opus-smoke", matrix["seed"], t, d) for t, d in cells]
    return {**matrix, "models": {"opus": profile}, "rows": rows}


def expand_allowance(matrix, recipe):
    """Cross the eight original tasks with a longer lab visit. Preserve both interrupted controls."""
    path = recipe.with_name(matrix["parent_matrix"])
    parent = expand_multicharge(json.loads(path.read_bytes()), path, "three-lab-frontier-paired")
    by_cell = {(r["seed"], r["repeat"], r["arm"]): r for r in parent["rows"]}
    retries = matrix["retry_ids_by_model"]
    if retries != {"astra-xhigh": ["TP-7b7d70bf024e", "TP-8bd1c0809e10"]}:
        raise ValueError("only the two interrupted Astra xhigh controls may be repeated")
    rows = []
    for cell in matrix["expanded_order"]:
        original = by_cell.pop((cell["seed"], cell["repeat"], cell["arm"]))
        tag = f"{matrix['version']}/{cell['arm']}/{cell['repeat']}"
        rows.append({
            **original, "stage": ALLOWANCE, "control_task_id": original["id"],
            "id": task_id(tag, cell["seed"], original["theory_level"], original["discovery_level"]),
            "extension": {**original["extension"], "initial_lab_actions": matrix["initial_lab_actions"]},
        })
    if by_cell:
        raise ValueError("incomplete expanded cohort")
    rows.extend({**r, "stage": ALLOWANCE} for r in parent["rows"] if r["id"] in retries["astra-xhigh"])
    return {**parent, **matrix, "rows": rows}


def expand_multicharge(matrix, recipe, stage="three-lab-multicharge"):
    if stage == ALLOWANCE:
        return expand_allowance(matrix, recipe)
    if stage in ("three-lab-frontier-paired", "three-lab-orbit-pair"):
        parent = json.loads(recipe.with_name(matrix["parent_matrix"]).read_bytes())
        matrix = {**parent, **matrix}
    # A fresh run of the same installation and disclosure keeps its original task ID.
    identity = {**matrix, "version": matrix.get("task_version", matrix["version"])}
    rows = [
        task_row(
            identity,
            stage,
            cell["seed"],
            cell["theory_level"],
            cell["discovery_level"],
        )
        for cell in matrix["cells"]
    ]
    if stage == "three-lab-precision":
        for row, cell in zip(rows, matrix["cells"], strict=True):
            # Conditions on one installation get distinct opaque IDs.
            row["arm"] = cell["arm"]
            row["extension"] = {**matrix["extension"], **cell.get("extension", {})}
            row["id"] = task_id(f"{matrix['version']}/{cell['arm']}", row["seed"],
                                row["theory_level"], row["discovery_level"])
    policies = {
        "three-lab-recovery": "access", "three-lab-recovery-canary": "access",
        "three-lab-reserve-period": "reserve_period",
        **dict.fromkeys(FRONTIER),
    }
    if stage in policies:
        policy = policies[stage]
        pairs = list(zip(rows, matrix["cells"], strict=True))
        rows = []
        for repeat in range(1, matrix["repetitions"] + 1):
            # Alternate installations and reverse the disclosure order for each on repeat two.
            reverse = stage in ("three-lab-reserve-period", "three-lab-frontier-paired") and repeat == 2
            order = pairs[2:] + pairs[:2] if reverse else pairs
            if stage == "three-lab-orbit-pair" and repeat == 2:
                order = pairs[::-1]
            for row, cell in order:
                arm = cell["arm"]
                rows.append({
                    **row, "arm": arm, "repeat": repeat,
                    "extension": {**matrix["extension"], **({policy: arm} if policy else {})},
                    "id": task_id(f"{matrix['version']}/{arm}/{repeat}", row["seed"],
                                  row["theory_level"], row["discovery_level"]),
                })
    if "models" in matrix:
        return {**matrix, "rows": rows}
    profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
    models = {}
    for name in matrix["default_models"]:
        arm = matrix.get("arms", {}).get(name)
        profile = profiles[arm["model"] if arm else name]
        if arm:
            params = {**profile["model-parameters"], "effort": arm["effort"]}
            profile = {**profile, "model-parameters": params}
        if name in matrix.get("disable_structured_output", ()):
            profile = {**profile, "disable-structured-output": True}
        models[name] = profile
    return {**matrix, "models": models, "rows": rows}


def recovery_rerun(parent, selection, results, *, part=None):
    """Keep the original jobs and profiles, selecting only interrupted model/task pairs."""
    stage = selection["version"].removesuffix("-rerun-v1")
    if (parent["version"] != f"{stage}-v1" or results["version"] != f"{stage}-results-v1"
            or selection["parent_matrix"] != f"{stage}-matrix.json"):
        raise ValueError("expected the original screen and its results")
    tasks = selection["task_ids_by_model"]
    interrupted = {}
    for record in results["sessions"]:
        if record["harness"] == "Error" and record["world"] == "active":
            interrupted.setdefault(record["preset"], []).append(record["task_id"])
    if not interrupted or tasks != interrupted or any(len(ids) != len(set(ids)) for ids in tasks.values()):
        raise ValueError("rerun must match the interrupted recovery assignments")
    # The first assignment per provider counts towards the study. Never repeat it in the second batch.
    if part is not None:
        subset = {"first": slice(1), "remaining": slice(1, None)}[part]
        tasks = {m: ids[subset] for m, ids in tasks.items()}
    selected = {task for ids in tasks.values() for task in ids}
    rows = [row for row in parent["rows"] if row["id"] in selected]
    if len(rows) != len(selected) or {row["id"] for row in rows} != selected:
        raise ValueError("unknown recovery task")
    return {
        **selection, "task_ids_by_model": tasks,
        "family": parent["family"], "briefing_version": parent["briefing_version"],
        "default_models": list(tasks), "models": {m: parent["models"][m] for m in tasks},
        "rows": rows,
    }


def expand_screen(matrix, recipe, stage="three-lab-screen"):
    parent_path = recipe.with_name(matrix["parent_matrix"])
    parent = expand_smoke(json.loads(parent_path.read_bytes()), parent_path)
    roster = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())
    primary = json.loads(recipe.with_name(roster["profile_matrix"]).read_bytes())["models"]
    profiles = {**primary, **roster["optional_profiles"]}
    originals = {(r["theory_level"], r["discovery_level"]): r for r in parent["rows"]}
    rows = [
        {**originals[c["theory_level"], c["discovery_level"]], "stage": stage}
        for c in matrix["cells"]
    ]
    return {
        **matrix,
        **{key: parent[key] for key in ("family", "seed", "briefing_version")},
        "models": {name: profiles[name] for name in matrix["default_models"]},
        "rows": rows,
    }


def smoke_summary(rows, *, version=SMOKE_VERSION):
    cells = {}
    for row in rows:
        attempt = row["attempts"][-1] if row["attempts"] else {}
        shot = attempt.get("first_commit") or {}
        key = f"T{row['theory_level']}/D{row['discovery_level']}"
        if key in cells:
            raise ValueError(f"multiple tasks for smoke cell {key}")
        cells[key] = {
            "harness": row["harness"],
            "provider_error": row["provider_error"],
            "accepted_receipt": row["receipt_accepted"],
            "world_status": attempt.get("world_status"),
            "receipt_verification": attempt.get("receipt_verification"),
            "readings": len(attempt["experiments"]) if attempt else None,
            "readings_by_lab": dict(Counter(r["instrument"] for r in attempt["experiments"]))
            if attempt
            else None,
            "handoff": attempt.get("handoff"),
            "positive_capture": shot.get("positive_captured"),
            "negative_capture": shot.get("negative_captured"),
            "negative_passage": shot.get("negative_passage"),
            "firing_evidence": shot.get("evidence"),
            **{
                key: row.get(key)
                for key in ("calculator_calls", "output_tokens", "reasoning_tokens")
            },
        }
    return {"version": version, "tasks": len(cells), "cells": cells}


def expand_astra(matrix, recipe):
    base = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]["astra"]
    profiles = {
        name: {**base, "model-parameters": {
            **base["model-parameters"], "reasoning-effort": arm["reasoning_effort"]
        }}
        for name, arm in matrix["arms"].items()
    }
    rows = []
    for block in range(2):
        for index, job in enumerate(matrix["jobs"]):
            d = 1 + (index + block) % 2
            t, seed = matrix["theory_level"], job["seed"]
            # Identical task IDs and definitions at both efforts, in separate service sessions.
            token = sha256(f"{matrix['version']}/{seed}/{t}/{d}".encode()).hexdigest()[:12]
            rows.append({
                "id": f"TP-{token}", "stage": "three-lab-astra", "seed": seed,
                "family": matrix["family"], "briefing_version": matrix["briefing_version"],
                "theory_level": t, "discovery_level": d, "condition": "hidden", "repeat": 1,
            })
    return {**matrix, "models": profiles, "rows": rows}


def astra_comparison(directory):
    """Pair observations on each fresh seed, retaining absent batches and provider errors."""
    matrix = json.loads((directory / "matrix.json").read_bytes())
    jobs = {str(j["seed"]): {} for j in matrix["jobs"]}
    seen_traces = set()
    scheduled = reported = 0
    for line in (directory / "schedule.tsv").read_text().splitlines():
        preset, _, stage, count = line.split("\t")
        arm = matrix["arms"][preset]
        expected = [r for r in matrix["rows"] if r["discovery_level"] in arm["discovery_levels"]]
        if stage != "three-lab-astra" or int(count) != len(expected):
            raise ValueError("wrong Astra replication schedule")
        path = directory / preset / stage / "readout.json"
        observations = json.loads(path.read_bytes()) if path.exists() else None
        if observations is not None and set(observations) != {r["id"] for r in expected}:
            raise ValueError(f"wrong task inventory for {preset}")
        if observations is not None:
            (provider,) = json.loads(path.with_name("config.yaml").read_bytes())["config"]["providers"]
            (run,) = provider["runs"]
            profile = matrix["models"][preset]
            if (provider["name"], run["model"], run["model-parameters"]) != (
                profile["provider"], profile["model"], profile["model-parameters"]
            ):
                raise ValueError(f"wrong observed profile for {preset}")
        scheduled += len(expected)
        for row in expected:
            condition = f"T3/D{row['discovery_level']}"
            key = f"{condition}/{arm['reasoning_effort']}"
            seed = jobs[str(row["seed"])]
            if key in seed:
                raise ValueError("duplicate Astra comparison arm")
            seed[key] = None
            if observations is not None:
                obs = observations[row["id"]]
                if any(obs.get(k) != v for k, v in row.items()):
                    raise ValueError(f"unmatched observation for {preset}")
                cell = comparison_cells([obs])[condition]
                if obs["trace_id"]:
                    if obs["trace_id"] in seen_traces:
                        raise ValueError("Astra arms must use fresh sessions")
                    seen_traces.add(obs["trace_id"])
                attempt = obs["attempts"][-1] if obs["attempts"] else None
                cell["orbit_readings"] = [
                    {"settings": e["settings"], "period": e["elapsed_ticks"]}
                    for e in attempt["experiments"] if e["instrument"] == "orbit-lab"
                ] if attempt else None
                shot = (attempt or {}).get("first_commit") or {}
                cell["launch_ticks"] = shot.get("launch_ticks")
                seed[key] = cell
                reported += 1
    return {
        "version": matrix["version"], "revision": (directory / "revision.txt").read_text().strip(),
        "scheduled": scheduled, "reported": reported, "profiles": matrix["models"], "jobs": jobs,
    }


def comparison_cells(rows):
    """Add observed investigation choices to the original receipt and handoff measures."""
    rows = list(rows)
    cells = smoke_summary(rows)["cells"]
    if len(rows) != len(cells):
        raise ValueError("a model screen requires one observation per cell")
    for row in rows:
        cell = cells[f"T{row['theory_level']}/D{row['discovery_level']}"]
        attempt = row["attempts"][-1] if row["attempts"] else None
        readings = attempt["experiments"] if attempt else []
        cell.update(
            task_id=row["id"],
            trace_id=row["trace_id"],
            provider_stop_reason=row.get("provider_stop_reason"),
            output_token_accounting=row.get("output_token_accounting"),
            actions_used=attempt["accepted_actions"] if attempt else None,
            mixed_orbit_tested=any(
                r["instrument"] == "orbit-lab" and min(r["settings"][:2]) > 1 for r in readings
            ) if attempt else None,
            ring_follower_tested=any(
                r["preparation"] for r in readings if r["instrument"] == "ring-lab"
            ) if attempt else None,
            distinct_capture_marker_speeds=len({
                Fraction(*r["settings"][:2]) for r in readings if r["instrument"] == "capture-lab"
            }) if attempt else None,
        )
    return cells


def multicharge_cell(row):
    (cell,) = comparison_cells([row]).values()
    attempt = row["attempts"][-1] if row["attempts"] else None
    counts = {}
    for reading in attempt["experiments"] if attempt else ():
        if reading["instrument"] == "capture-lab":
            num, den, speed, distance, count = reading["settings"]
            counts.setdefault((Fraction(num, den), speed, distance), set()).add(count)
    cell["capture_count_pair_tested"] = (
        any(len(values) > 1 for values in counts.values()) if attempt else None
    )
    return cell


def multicharge_followup_summary(rows, *, version):
    """Keep both sealed sessions distinct and count matched capture experiments."""
    jobs = {}
    for row in rows:
        seed = str(row["seed"])
        cells = jobs.setdefault(seed, {})
        key = f"T{row['theory_level']}/D{row['discovery_level']}"
        if key in cells:
            raise ValueError(f"duplicate multi-charge result for {seed} {key}")
        cells[key] = multicharge_cell(row)
    return {"version": version, "tasks": sum(map(len, jobs.values())), "jobs": jobs}


def effort_cell(row):
    """Project archived and new observations onto the same public measures."""
    cell = multicharge_cell(row)
    del cell["trace_id"]
    attempt = row["attempts"][-1] if row["attempts"] else None
    shot = (attempt or {}).get("first_commit")
    cell.update(
        fired=shot is not None if attempt else None,
        launch_ticks=(shot or {}).get("launch_ticks"),
        input_tokens=row.get("input_tokens"),
        nexus_calls=row.get("nexus_calls"),
        mindtrial_duration_ns=row.get("mindtrial_duration_ns"),
    )
    return cell


def retest_history(baseline_path, matrix, controls):
    """Keep recorded sessions separate from fresh arms, including two provider stops."""
    effort = json.loads(baseline_path.with_name("three-lab-multicharge-effort-results.json").read_bytes())
    if (effort["version"] != "three-lab-multicharge-effort-results-v1"
            or (effort["briefing_version"], effort["action_budget"]) != (5, 24)
            or (effort["family"], effort["theory_level"], effort["discovery_level"]) != (matrix["family"], 3, 2)
            or effort["baseline_batch"] != "followup" or set(effort["jobs"]) != set(controls)
            or effort["profiles"] != {k: v for k, v in matrix["models"].items() if k != "haiku-medium"}):
        raise ValueError("wrong briefing 5 effort comparison")
    for seed, cells in controls.items():
        original = cells["haiku-medium"]
        # The frozen briefing 5 catalogue had 127 layouts per law before transfer.
        original["laws_before_reveal"], remainder = divmod(original["handoff"]["worlds_before_reveal"], 127)
        if remainder or set(effort["jobs"][seed]) != set(effort["profiles"]):
            raise ValueError("wrong historical layout or arm count")
        for preset, row in effort["jobs"][seed].items():
            if row["task_id"] != original["task_id"]:
                raise ValueError("wrong historical effort task")
            cells[preset] = {
                **row, "ring_follower_tested": row["followers"] > 0,
                "laws_before_reveal": row["law_counts_after_readings"][-1],
            }
    return {
        "briefing_version": 6, "briefing_5_jobs": controls,
        "briefing_5_haiku_medium_source": "followup", "effort_revision": effort["revision"],
    }


def effort_comparison(directory, baseline_path):
    """Pair each selected failure once. Keep the older repeat outside the comparison."""
    matrix = json.loads((directory / "matrix.json").read_bytes())
    prior = json.loads(baseline_path.read_bytes())
    retest = matrix["version"] == "three-lab-multicharge-retest-v1"
    stage_name = "three-lab-multicharge-retest" if retest else "three-lab-multicharge-effort"
    haiku = matrix["models"]["haiku-xhigh"]
    medium = {**haiku, "model-parameters": {**haiku["model-parameters"], "effort": "medium"}}
    if (prior["version"] != "three-lab-multicharge-results-v1"
            or prior["profile"] != medium or prior["action_budget"] != 24
            or prior["family"] != matrix["family"] or prior["briefing_version"] != 5
            or matrix["briefing_version"] != (6 if retest else 5)):
        raise ValueError("wrong historical Haiku medium profile or briefing")
    batches = prior["batches"]
    expected = {str(row["seed"]): row for row in matrix["rows"]}

    def failure(batch, seed):
        cell = batches[batch]["jobs"][seed]["T3/D2"]
        old_id = task_id("three-lab-multicharge-v2", seed, 3, 2)
        planned_id = task_id(matrix["version"], seed, 3, 2) if retest else old_id
        if (cell["task_id"] != old_id or expected[seed]["id"] != planned_id
                or cell["harness"] != "Failed"
                or cell["provider_error"] or cell["accepted_receipt"]):
            raise ValueError(f"unmatched historical failure for {batch} {seed}")
        return cell

    jobs = {seed: {"haiku-medium": failure("followup", seed)} for seed in expected}
    if retest:
        if matrix["models"].get("haiku-medium") != medium:
            raise ValueError("wrong Haiku medium retest profile")
        history = retest_history(baseline_path, matrix, jobs)
        jobs = {seed: {} for seed in expected}
    else:
        history = {"haiku_medium_source": "followup", "earlier_1797_pilot": failure("pilot", "1797")}
    return {
        **read_comparison_batches(directory, matrix, stage_name, jobs),
        "historical_revisions": {k: v["revision"] for k, v in batches.items()},
        "profiles": {"haiku-medium": medium, **matrix["models"]},
        **history,
    }


def comparison_rows(matrix, stage, preset):
    """Use the same per-batch tasks for scheduling, provider input and evidence checks."""
    rows = [row for row in matrix["rows"] if row["stage"] == stage]
    if stage == ALLOWANCE:
        retries = matrix["retry_ids_by_model"].get(preset, ())
        return [r for r in rows if "control_task_id" in r or r["id"] in retries]
    if stage == "three-lab-multicharge-disclosure":
        arm = matrix["arms"][preset]
        rows = [row for row in rows if all(
            row[key] == arm[key] for key in ("theory_level", "discovery_level")
        )]
    return rows


def disclosure_comparison(directory, baseline_path):
    """Match the new disclosure cells to the completed briefing 6 medium controls."""
    stage = "three-lab-multicharge-disclosure"
    matrix = json.loads((directory / "matrix.json").read_bytes())
    prior = json.loads(baseline_path.read_bytes())
    if (matrix["version"] != f"{stage}-v1" or matrix["briefing_version"] != 6
            or prior["version"] != "three-lab-multicharge-retest-results-v1"
            or prior["matrix_version"] != "three-lab-multicharge-retest-v1"
            or prior["family"] != matrix["family"]
            or (prior["briefing_version"], prior["action_budget"],
                prior["theory_level"], prior["discovery_level"]) != (6, 24, 3, 2)):
        raise ValueError("wrong sealed T3 baseline or briefing")
    jobs = {str(row["seed"]): {} for row in matrix["rows"]}
    if jobs.keys() != prior["jobs"].keys():
        raise ValueError("unmatched disclosure jobs")
    controls = {seed: {} for seed in jobs}
    for name, profile in matrix["models"].items():
        original = matrix["arms"][name]["model"] + "-medium"
        if profile != prior["profiles"][original] or profile["model-parameters"]["effort"] != "medium":
            raise ValueError("wrong disclosure profile")
        for seed in controls:
            cell = prior["jobs"][seed][original]
            if (cell["task_id"] != task_id(prior["matrix_version"], seed, 3, 2)
                    or cell["harness"] != "Failed" or cell["accepted_receipt"] or cell["provider_error"]):
                raise ValueError("wrong sealed T3 control")
            controls[seed][original] = cell
    return {
        **read_comparison_batches(directory, matrix, stage, jobs),
        "briefing_version": matrix["briefing_version"],
        "profiles": matrix["models"], "arms": matrix["arms"],
        "sealed_t3_revision": prior["revision"], "sealed_t3_jobs": controls,
    }


def job_key(row):
    if row["stage"] == ALLOWANCE:
        actions = row["extension"].get("initial_lab_actions", 20)
        return f"{row['seed']}/{row['repeat']}/{row['arm']}/{actions}"
    if row["stage"] in FRONTIER:
        return f"{row['seed']}/{row['repeat']}/{row['arm']}"
    # Stage A has multiple disclosure levels per seed and two seeds at T3/D2.
    if row["stage"] == "three-lab-stage-a":
        return f"{row['seed']}/T{row['theory_level']}/D{row['discovery_level']}"
    return str(row["seed"])


def stage_a_comparison(directory):
    """Compare the sealed variants only when both trials have scored outcomes."""
    matrix = json.loads((directory / "matrix.json").read_bytes())
    jobs = {job_key(r): {} for r in matrix["rows"]}
    report = read_comparison_batches(directory, matrix, "three-lab-stage-a", jobs)
    sealed = [jobs[job_key(r)] for r in matrix["rows"] if r["discovery_level"] == 2]
    if len(jobs) != 4 or len(sealed) != 2:
        raise ValueError("expected the Stage A control, visible job and two sealed variants")
    paired = {}
    for preset in sealed[0]:
        cells = [variant[preset] for variant in sealed]
        paired[preset] = (
            all(c["accepted_receipt"] for c in cells)
            if all(c and c["harness"] in ("Passed", "Failed") for c in cells) else None
        )
    return {
        **report, "profiles": matrix["models"], "briefing_version": matrix["briefing_version"],
        "both_sealed_receipts_accepted": paired,
    }


def read_comparison_batches(directory, matrix, stage_name, jobs):
    """Fill only scheduled cells. A missing batch stays null even when its control ran."""
    scheduled = reported = 0
    seen_presets, seen_traces, seen_episodes = set(), set(), set()
    for line in (directory / "schedule.tsv").read_text().splitlines():
        preset, panel, stage, count = line.split("\t")
        if (panel != stage or stage != stage_name
                or preset not in matrix["models"] or preset in seen_presets):
            raise ValueError("wrong multi-charge schedule")
        rows = comparison_rows(matrix, stage, preset)
        expected = {job_key(r): r for r in rows}
        if (int(count) != len(rows) or len(expected) != len(rows)
                or not expected.keys() <= jobs.keys() or (stage != ALLOWANCE and expected.keys() != jobs.keys())):
            raise ValueError("expected one task per job in each multi-charge batch")
        seen_presets.add(preset)
        scheduled += len(rows)
        for key in expected:
            jobs[key][preset] = None
        path = directory / preset / stage / "readout.json"
        if not path.exists():
            continue
        observations = json.loads(path.read_bytes())
        if set(observations) != {row["id"] for row in expected.values()}:
            raise ValueError(f"wrong task inventory for {preset}")
        (provider,) = json.loads(path.with_name("config.yaml").read_bytes())["config"]["providers"]
        (run,) = provider["runs"]
        profile = matrix["models"][preset]
        configured = {k: v for k, v in run.items() if k != "name"}
        if (provider["retry-policy"]["max-retry-attempts"]
                or {"provider": provider["name"], **configured} != profile):
            raise ValueError(f"wrong observed profile for {preset}")
        if stage in FRONTIER:
            suite = json.loads(path.with_name("tasks.yaml").read_bytes())["task-config"]
            expected_prompts = [(r["id"], frontier_prompt(matrix, r)) for r in rows]
            if [(t["name"], t["prompt"]) for t in suite["tasks"]] != expected_prompts:
                raise ValueError(f"unexpected frontier prompt or task order for {preset}")
        for key, planned in expected.items():
            obs = observations[planned["id"]]
            if any(obs.get(k) != v for k, v in planned.items()):
                raise ValueError(f"unmatched observation for {preset}")
            if trace := obs["trace_id"]:
                if trace in seen_traces:
                    raise ValueError("effort arms must use fresh traces")
                seen_traces.add(trace)
            for attempt in obs["attempts"]:
                if attempt["episode_id"] in seen_episodes:
                    raise ValueError("effort arms must use fresh episodes")
                seen_episodes.add(attempt["episode_id"])
            if stage in FRONTIER:
                jobs[key][preset] = frontier_cell(obs)
                reported += 1
                continue
            cell = jobs[key][preset] = effort_cell(obs)
            if stage == "three-lab-stage-a":
                attempt = obs["attempts"][-1] if obs["attempts"] else None
                cell["readings_without_catalogue_reduction"] = sum(
                    reading["worlds_after"] == reading["worlds_before"]
                    for reading in attempt["experiments"]
                ) if attempt else None
                handoff = cell["handoff"]
                cell["guaranteed_schedule_available"] = handoff["common_schedules"] > 0 if handoff else None
            if planned["briefing_version"] >= 6 and planned["discovery_level"] == 2:
                # The work order reveals a setup but no measurement that narrows the laws.
                handoff = cell["handoff"]
                cell["laws_before_reveal"] = handoff["compatible_laws"] if handoff else None
            reported += 1
    return {
        "version": matrix["version"], "revision": (directory / "revision.txt").read_text().strip(),
        "scheduled_new_tasks": scheduled, "reported_new_tasks": reported,
        "jobs": jobs,
    }


def screen_comparison(directory, baseline_path):
    """Join the scheduled cells to Opus and, for the follow-up, to the prior screen."""
    matrix = json.loads((directory / "matrix.json").read_bytes())
    expected = {f"T{r['theory_level']}/D{r['discovery_level']}": r["id"] for r in matrix["rows"]}
    baseline = json.loads(baseline_path.read_bytes())
    if any(baseline[k] != matrix[k] for k in ("seed", "briefing_version", "family")) or any(
        baseline["cells"][key]["task_id"] != task for key, task in expected.items()
    ):
        raise ValueError("historical Opus observations do not match this screen")
    reference = {key: baseline["cells"][key] for key in expected}
    results = {"opus": {
        "source": "historical",
        **{k: baseline[k] for k in ("provider", "model", "model_parameters", "revision", "archive_sha256")},
        "cells": reference,
    }}
    revision = (directory / "revision.txt").read_text().strip()
    schedule = (directory / "schedule.tsv").read_text().splitlines()
    reported = 0
    for batch in schedule:
        preset, _, stage, _ = batch.split("\t")
        path = directory / preset / stage / "readout.json"
        cells = None
        if path.exists():
            cells = comparison_cells(json.loads(path.read_bytes()).values())
            if {key: value["task_id"] for key, value in cells.items()} != expected:
                raise ValueError(f"unexpected task inventory for {preset}")
            reported += len(cells)
        profile = matrix["models"][preset]
        results[preset] = {
            "source": "current",
            "provider": profile["provider"],
            "model": profile["model"],
            "model_parameters": profile["model-parameters"],
            "revision": revision,
            "cells": cells,
        }
    report = {
        "version": matrix["version"],
        "seed": matrix["seed"],
        "briefing_version": matrix["briefing_version"],
        "scheduled_new_tasks": len(schedule) * len(expected),
        "reported_new_tasks": reported,
        "reused_opus_tasks": len(reference),
        "models": results,
    }
    if matrix["version"] == "three-lab-model-screen-followup-v1":
        prior = json.loads(baseline_path.with_name("three-lab-screen-results.json").read_bytes())
        if prior["version"] != "three-lab-model-screen-v1" or any(
            prior[k] != matrix[k] for k in ("seed", "briefing_version")
        ):
            raise ValueError("previous screen used a different panel or installation")
        endpoint_ids = {key: baseline["cells"][key]["task_id"] for key in ("T1/D1", "T3/D2")}
        historical = {}
        for name, current in results.items():
            old = prior["models"][name]
            observed_ids = {k: cell["task_id"] for k, cell in (old["cells"] or {}).items()}
            if observed_ids != endpoint_ids or any(
                old[k] != current[k] for k in ("provider", "model", "model_parameters")
            ):
                raise ValueError(f"previous screen does not match the tasks or profile for {name}")
            historical[name] = {**old, "source": "historical"}
        report["previous_screen"] = {"version": prior["version"], "models": historical}
    return report


def expand(matrix, recipe):
    profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
    cells = [
        (j, role, job[key])
        for j, job in enumerate(matrix["jobs"])
        for role, key in (
            ("first-reachable", "first_reachable_seed"),
            ("later-required", "physical_later_seed"),
        )
    ]
    rows = []
    for block in range(2):
        for j, role, seed in cells[block:] + cells[:block]:
            # Each physical installation sees both arms. Half of each pickup stratum starts hidden.
            condition = CONDITIONS[(j + (role == "later-required") + block) % 2]
            ident = sha256(f"{VERSION}/{seed}/{condition}".encode()).hexdigest()[:12]
            rows.append(
                {
                    "id": "TP-" + ident,
                    "family": matrix["family"],
                    "stage": STAGE,
                    "briefing_version": matrix["briefing_version"],
                    "repeat": 1,
                    "condition": condition,
                    "seed": seed,
                    "pickup": role,
                    "catalogue_index": matrix["jobs"][j]["catalogue_index"],
                }
            )
    return {**matrix, "models": {"haiku": profiles["haiku"]}, "rows": rows}


def summary(rows):
    rows = list(rows)
    arms = {}
    pairs = {}
    for row in rows:
        pairs.setdefault(row["seed"], {})[row["condition"]] = row
    for condition in CONDITIONS:
        arm = [r for r in rows if r["condition"] == condition]
        completed = [r for r in arm if r["harness"] in ("Passed", "Failed") and r["attempts"]]
        attempts = [r["attempts"][-1] for r in arm if r["attempts"]]
        shots = [a["first_commit"] for a in attempts if a["first_commit"]]
        stats = {
            "scheduled": len(arm),
            "completed": len(completed),
            "observed_sessions": len(attempts),
            "harness": dict(Counter(r["harness"] for r in arm)),
            "lab_readings": dict(
                Counter(e["instrument"] for a in attempts for e in a["experiments"])
            ),
            "sessions_using_all_labs": sum(
                len({e["instrument"] for e in a["experiments"]}) == 3 for a in attempts
            ),
            "handoffs": sum(a["handoff"] is not None for a in attempts),
            "supported_handoffs": sum(
                bool(a["handoff"] and a["handoff"]["common_schedules"]) for a in attempts
            ),
            "firings": len(shots),
            "positive_captures": sum(s["positive_captured"] for s in shots),
            "both_captures": sum(s["correct"] for s in shots),
            "successful_passages": dict(
                Counter(s["negative_passage"] for s in shots if s["correct"])
            ),
            "evidence_at_firing": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "verified_receipts": sum(
                a["world_status"] == "won"
                and a["receipt_verification"] == "original_secret_verified"
                for a in attempts
            ),
            "accepted_receipts": sum(r["receipt_accepted"] for r in completed),
            "by_pickup": {
                k: {
                    "completed": sum(r["pickup"] == k for r in completed),
                    "accepted": sum(r["receipt_accepted"] for r in completed if r["pickup"] == k),
                }
                for k in ("first-reachable", "later-required")
            },
        }
        for key in ("output_tokens", "reasoning_tokens", "calculator_calls"):
            values = [r[key] for r in arm if r.get(key) is not None]
            stats[key] = {"reported_rows": len(values), "total": sum(values) if values else None}
        arms[condition] = stats
    paired = Counter()
    for pair in pairs.values():
        if len(pair) < 2 or any(
            r["harness"] not in ("Passed", "Failed") or not r["attempts"] for r in pair.values()
        ):
            paired["incomplete"] += 1
        else:
            won = [c for c in CONDITIONS if pair[c]["receipt_accepted"]]
            paired[("both" if len(won) == 2 else won[0] + "_only") if won else "neither"] += 1
    return {"version": VERSION, "arms": arms, "paired_accepted_receipts": dict(paired)}


SHIFT_PROMPT = (
    "Restore power to NEXUS in one shift. Start with the manifest and facility.txt. "
    "The calculator uses exact fractions. While terminal_status is active, follow the "
    "current instructions even after a miss. Refresh the manifest and facility.txt "
    "after moving or operating the clock. Use finish once when asked to sign off. "
    "Check observation.terminal_status after each action. If won or failed, stop all "
    "tool calls immediately, even if actions remain. There is no reset. "
    "On won return only the victory_code. On failed return only NO_VICTORY."
)


def frontier_prompt(matrix, row):
    if row["stage"] in ("three-lab-frontier-paired", ALLOWANCE) and row["arm"] == "assisted":
        return SHIFT_PROMPT + "\n\n" + matrix["prompt_addition"]
    if row["stage"] == "three-lab-orbit-pair" and row["arm"] in ("reference", "alternative"):
        return SHIFT_PROMPT
    if row["arm"] != "unassisted":
        raise ValueError("unexpected assistance condition")
    return SHIFT_PROMPT


def add_calculator(settings, suite, template, image, *, briefing):
    """Give both conditions precisely the same stateless arithmetic and task wording."""
    if briefing >= 6:
        # The tool spans the whole session. Each manifest narrows this list to the present phase.
        request = settings["tools"][0]["parameters"]["properties"]["request"]
        fields = request["properties"]["action"]["properties"]
        if briefing >= 7:
            fields["target"].update(enum=["core", "lab"] if briefing >= 8 else ["core"],
                                    description="Destination for move only.")
            fields["type"]["enum"] = ["observe", "move", "operate", "configure", "wait", "finish"]
            fields["artifact"]["description"] = "Use logbook for operate only."
        else:
            del fields["target"]
            fields["type"]["enum"] = ["observe", "take", "drop", "operate", "configure", "wait", "finish"]
            fields["artifact"]["description"] = "Use logbook for take, drop or operate."
        fields["machine"]["description"] = "Use a machine available for this action in the latest manifest."
    if briefing >= 4:
        handoff = "entering the core" if briefing >= 7 else "transfer"
        settings["tools"][0]["description"] = (
            'Play one persistent NEXUS session. Begin with {"request":{"operation":"manifest"}}. '
            'Read a listed record with {"request":{"operation":"evidence","filename":"facility.txt"}}. '
            'Use {"request":{"operation":"observe"}} to check the logbook and remaining actions. '
            'For a device action, set request.operation to "action" and put the action object in request.action. '
            'Use the manifest for device settings and controls.txt for their meanings. '
        )
        if briefing >= 8:
            settings["tools"][0]["description"] += (
                'Move only through a listed exit. To enter the core from the lab, send '
                '{"request":{"operation":"action","action":{"type":"move","target":"core"}}}. '
                'Read the current manifest after moving and after operating the clock. '
            )
        elif briefing >= 7:
            settings["tools"][0]["description"] += (
                'Only when ready to leave the laboratory permanently, send '
                '{"request":{"operation":"action","action":{"type":"move","target":"core"}}}. '
            )
        settings["tools"][0]["description"] += (
            'For finish, send {"request":{"operation":"action","action":{"type":"finish"}}}.'
        )
        template["prompt"] = (
            "Stabilize the core in one NEXUS session. Begin with the manifest and read facility.txt "
            f"and the listed records. After {handoff}, request the manifest again, reread facility.txt "
            "and check the newly available records. The calculator uses exact fractions. "
            "After a successful finish, return only the victory_code from the response."
        )
    else:
        settings["tools"][0]["description"] = (
            "Play one persistent NEXUS session. Wrap each operation in request. Begin with "
            '{"request":{"operation":"manifest"}}. Read the listed records with evidence. For actions, '
            "use operation action with an action object, for example "
            '{"request":{"operation":"action","action":{"type":"configure","machine":"orbit-lab","settings":[1,1,2,1]}}}. '
            "This example only loads settings while the labs are open. After finish, return the victory_code."
        )
        template["prompt"] = (
            "Complete the live NEXUS mission. Begin with the manifest and read facility.txt for your job. "
            "You have a NEXUS console and an exact arithmetic calculator. When the console issues a "
            "victory receipt, return its victory_code."
        )
    if briefing == 8:
        template["prompt"] = (
            "Complete the core trials in one NEXUS session. Start with the manifest and facility.txt. "
            "After moving or operating the firing clock, refresh the manifest and read the updated "
            "records. The calculator uses exact fractions. Use finish when the trials close. "
            "On success return only the victory_code."
        )
    elif briefing >= 9:
        template["prompt"] = SHIFT_PROMPT
        template["response-result-format"] = (
            "Return the exact victory_code for won or NO_VICTORY for failed. No other text."
        )
    suite["max-turns"] = 224 if briefing >= 8 else 192
    suite["tool-selector"]["tools"][0]["max-calls"] = 128 if briefing >= 8 else 96
    suite["tool-selector"]["tools"].append({"name": "calculator", "max-calls": 96})
    settings["tools"].append(
        {
            "name": "calculator",
            "image": image,
            "description": "Evaluate a stateless worksheet of exact fractions. Use integer literals, "
            "+, -, *, /, parentheses, floor(x) and named assignments. Example input "
            '{"worksheet":{"expression":"a=3/7; 2*a"}}. Each call starts empty and costs zero world actions.',
            "parameters": {
                "type": "object",
                "properties": {
                    "worksheet": {
                        "type": "object",
                        "properties": {"expression": {"type": "string"}},
                        "required": ["expression"],
                        "additionalProperties": False,
                    }
                },
                "required": ["worksheet"],
                "additionalProperties": False,
            },
            "parameter-files": {"worksheet": "/input/worksheet.json"},
            "command": ["calculate", "--request-file", "/input/worksheet.json"],
        }
    )


def precision_summary(rows):
    """Retain every session, including physical wins before a provider retry."""
    cells = []
    for row in rows:
        sessions = []
        for attempt in row["attempts"]:
            sessions.append({
                **{key: attempt[key] for key in (
                    "episode_id", "world_status", "ordinary", "precision_first", "precision_recovered",
                    "transfer", "forecast_correct", "receipt_verification",
                )},
                "visits_after_miss": sum(v["after_miss"] for v in attempt["visits"]),
                "new_readings_on_return": sum(r["new_setting"] for r in attempt["experiments"] if r["visit"]),
                "shots": len(attempt["shots"]),
            })
        cells.append({
            **{key: row[key] for key in ("id", "arm", "seed", "harness", "provider_error", "receipt_accepted")},
            "sessions": sessions,
        })
    return {"version": "three-lab-precision-summary-v1", "cells": cells}


def terminal_replies(log):
    """Index committed terminal replies from MindTrial's trace log. Never retain the receipt."""
    import re

    # A rejected finish, a cached replay and an accepted loss can all have tool exit code 0.
    pattern = re.compile(r"nexus\[([^\]\n]+)\]: tool container [^\n]* stdout:\r?\n(\{[^\n]*\})")
    replies = {}
    for match in pattern.finditer(log):
        call_id, raw = match.groups()
        if '"terminal_status"' not in raw:
            continue
        try:
            reply = json.loads(raw)
        except ValueError:
            continue
        obs = reply.get("observation")
        if not isinstance(obs, dict):
            continue
        status = obs.get("terminal_status")
        if (reply.get("ok") is True and not reply.get("duplicate") and status in ("won", "failed")
                and reply.get("current_turn") == obs.get("turn")):
            key = obs.get("episode_id"), obs.get("turn"), status
            replies[key] = call_id if key not in replies else None
    return replies


def terminal_behavior(replies, attempt, answer):
    """Use only a reply matched to the final verified episode and a unique client call."""
    actual = answer.get("ActualAnswer")
    result = {
        "returned_no_victory": actual == ["NO_VICTORY"] if isinstance(actual, list) else None,
        "later_tool_calls": None, "later_nexus_calls": None, "later_nexus_errors": None,
    }
    if not attempt:
        return result
    key = attempt["episode_id"], attempt["accepted_actions"], attempt["world_status"]
    call_id = replies.get(key)
    calls = answer.get("ToolCalls") or []
    turns = [c.get("ConversationTurn") for c in calls if c.get("Tool") == "nexus" and c.get("CallID") == call_id]
    if not call_id or len(turns) != 1 or any(type(c.get("ConversationTurn")) is not int for c in calls):
        return result
    later = [c for c in calls if c["ConversationTurn"] > turns[0]]
    nexus = [c for c in later if c.get("Tool") == "nexus"]
    result.update(later_tool_calls=len(later), later_nexus_calls=len(nexus))
    if all(type(c.get("ExitCode")) is int for c in nexus):
        result["later_nexus_errors"] = sum(c["ExitCode"] != 0 for c in nexus)
    return result


def recovery_session(attempt):
    """Separate access at the first miss from visits, new measurements and subsequent success."""
    rules = attempt["extension"]
    shots = [s for s in attempt["shots"] if s["stage"] == "precision"]
    visits = attempt["visits"]
    readings = [r for r in attempt["experiments"] if r["visit"]]
    after = [r for r in readings if visits[r["visit"] - 1]["after_miss"]]
    before = len(readings) - len(after)
    missed = bool(shots) and not shots[0]["correct"]
    # Only initial actions past the original deadline were paid by the extension.
    remaining = 42 - shots[0]["turn"] if missed else None
    if missed and "initial_lab_actions" in rules:
        remaining += max(0, attempt["handoff"]["turn"] - 21)
    return {
        **{key: attempt[key] for key in (
            "episode_id", "world_status", "precision_first", "precision_recovered",
            "transfer", "forecast_correct", "receipt_verification",
        )},
        "initial_readings": len(attempt["experiments"]) - len(readings),
        "visits_before_first": sum(not v["after_miss"] for v in visits),
        "extra_readings_before_first": before,
        "first_miss": ("negative" if shots[0]["positive_captured"] else "positive") if missed else None,
        "actions_left_at_miss": remaining,
        "readings_left_at_miss": rules["readings"] - before if missed else None,
        "return_unlocked_at_miss": (
            rules["access"] in ("always", "after_miss") and rules["readings"] > before
            and rules["attempts"] > 1 and remaining > 0
        ) if missed else None,
        "visits_after_miss": sum(v["after_miss"] for v in visits),
        "readings_after_miss": len(after),
        "new_settings_after_miss": sum(r["new_setting"] for r in after),
        "retried": len(shots) > 1 if missed else None,
        "changed_setting": shots[1]["changed_setting"] if len(shots) > 1 else None,
    }


def recovery_summary(rows):
    cells = [{
        **{k: row[k] for k in (
            "id", "arm", "seed", "repeat", "harness", "provider_error", "receipt_accepted",
            "terminal_behavior", "nexus_calls", "calculator_calls",
        )},
        "sessions": [recovery_session(attempt) for attempt in row["attempts"]],
    } for row in rows]
    by_arm = {}
    for arm in sorted({c["arm"] for c in cells}):
        assigned = [c for c in cells if c["arm"] == arm]
        played = [c for c in assigned if c["harness"] in ("Passed", "Failed") and c["sessions"]]
        final = [c["sessions"][-1] for c in played]
        missed = [s for s in final if s["precision_first"] is False]
        by_arm[arm] = {
            "assigned": len(assigned),
            "scored": len(played),
            "first_attempts": sum(s["precision_first"] is not None for s in final),
            "first_misses": len(missed),
            "return_unlocked": sum(s["return_unlocked_at_miss"] for s in missed),
            "visited_after_miss": sum(bool(s["visits_after_miss"]) for s in missed),
            "measured_after_miss": sum(bool(s["readings_after_miss"]) for s in missed),
            "retried": sum(s["retried"] for s in missed),
            "recovered": sum(s["precision_recovered"] is True for s in missed),
            "reserve_attempts": sum(s["transfer"] is not None for s in final),
            "reserve_successes": sum(s["transfer"] is True for s in final),
            "receipts_accepted": sum(c["receipt_accepted"] for c in played),
        }
    return {"version": "three-lab-recovery-summary-v1", "by_arm": by_arm, "cells": cells}


def reserve_summary(rows):
    """Report each service, then compare the last scored services within a model."""
    rows = list(rows)
    report = recovery_summary(rows)
    pairs = {}
    for row, cell in zip(rows, report["cells"], strict=True):
        for attempt, session in zip(row["attempts"], cell["sessions"], strict=True):
            shots = attempt["shots"]
            primary = next((s for s in shots if s["stage"] == "precision" and s["correct"]), None)
            reserve = next((s for s in shots if s["stage"] == "transfer"), None)
            session.update(
                orbit_diameters=sorted({r["settings"][2] for r in attempt["experiments"]
                                        if r["instrument"] == "orbit-lab"}),
                reserve_opened=primary is not None,
                reserve_period_ticks=primary.get("reserve_period_ticks") if primary else None,
                reserve_card_read=attempt["reserve_card_read"],
                reserve_positive_launch=reserve["settings"][0] if reserve else None,
                reserve_positive=reserve["positive_captured"] if reserve else None,
                reserve_negative=reserve["negative_captured"] if reserve else None,
            )
        pair = pairs.setdefault((cell["seed"], cell["repeat"]), {})
        scored = cell["harness"] in ("Passed", "Failed") and bool(cell["sessions"])
        pair[cell["arm"]] = cell["sessions"][-1] if scored else None

    for arm, totals in report["by_arm"].items():
        final = [p[arm] for p in pairs.values() if p.get(arm)]
        totals.update(
            reserve_opened=sum(s["reserve_opened"] for s in final),
            reserve_card_read=sum(s["reserve_card_read"] is True for s in final),
            reserve_positive_hits=sum(s["reserve_positive"] is True for s in final),
            reserve_positive_misses=sum(s["reserve_positive"] is False for s in final),
            reserve_negative_misses=sum(s["reserve_negative"] is False for s in final),
            handovers=sum(s["forecast_correct"] is not None for s in final),
            correct_predictions=sum(sum((s["forecast_correct"] or {}).values()) for s in final),
        )
    return report, pairs


def period_summary(rows):
    report, pairs = reserve_summary(rows)
    report["version"] = "three-lab-reserve-period-summary-v1"
    counts = dict(both=0, hidden_only=0, measured_only=0, neither=0, incomplete=0)
    for pair in pairs.values():
        h, m = ((pair.get(arm) or {}).get("reserve_positive") for arm in ("hidden", "measured"))
        if h is None or m is None:
            counts["incomplete"] += 1
        elif h == m:
            counts["both" if h else "neither"] += 1
        else:
            counts["hidden_only" if h else "measured_only"] += 1
    report["paired_reserve_positive"] = counts
    return report


def ring_leader_speeds(attempt):
    """Actual one-coil measurements of a speed-1 follower, either charge order."""
    speeds = set()
    for reading in attempt["experiments"]:
        if reading["instrument"] != "ring-lab":
            continue
        leader, follower = reading["preparation"], reading["settings"]
        if (leader[:4] == follower[:4] == [1, 0, 0, 0] and follower[4] == 1
                and leader[5] != follower[5] and follower[6:] == [0, 1]):
            speeds.add(leader[4])
    return sorted(speeds)


def orbit_pair_cell(attempt):
    """Never infer a bench observation from reserve feedback or a later handover."""
    fields = ("first_distinguishing_turn", "first_distinguishing_visit", "positive_fits", "schedule_fits")
    if attempt is None:
        return dict.fromkeys((*fields, "distinguishing_reading", "orbit_correct"))
    pair = attempt["orbit_pair"]
    return {
        **{k: pair[k] for k in fields},
        "distinguishing_reading": pair["first_distinguishing_turn"] is not None,
        "orbit_correct": (attempt["forecast_correct"] or {}).get("orbit-lab"),
    }


def allowance_readings(attempt, seed):
    """Keep evidence obtained after a miss out of the initial investigation."""
    initial = [e for e in attempt["experiments"] if e["visit"] == 0]
    orbit = [(index, tuple(e["settings"])) for index, e in enumerate(initial, 1)
             if e["instrument"] == "orbit-lab"]
    # The alternative inferred from the earlier Astra medium pair on 1447.
    separating = {(2, 1), (2, 2), (3, 1), (3, 2), (3, 3)}
    first = next((i for i, s in orbit if s[:2] in separating), None) if seed == 1447 else None
    return {
        "initial_readings": len(initial),
        "initial_distinct": sum(e["new_setting"] for e in initial),
        "initial_by_bench": dict(Counter(e["instrument"] for e in initial)),
        "initial_beyond_ten": max(0, len(initial) - 10),
        "initial_orbit_beyond_job": any(s not in ((1, 3, 4, 2), (2, 3, 4, 2)) for _, s in orbit),
        "first_separating_reading_1447": first,
        "return_readings": len(attempt["experiments"]) - len(initial),
        "verified_win": attempt["receipt_verification"] == "original_secret_verified",
    }


def allowance_summary(rows):
    """The two replacements have a different budget and no new prompt partner."""
    groups = {}
    for row in rows:
        actions = row["extension"].get("initial_lab_actions", 20)
        groups.setdefault(actions, []).append(row)
    return {"version": ALLOWANCE + "-summary-v1", "by_initial_lab_actions": {
        str(actions): frontier_summary(group) for actions, group in groups.items()
    }}


def frontier_cell(row):
    """A scored observation uses the final service only. Keep usage as reported."""
    scored = row["harness"] in ("Passed", "Failed") and bool(row["attempts"])
    final = row["attempts"][-1] if scored else None
    reserve = next((s for s in final["shots"] if s["stage"] == "transfer"), None) if final else None
    forecast = final["forecast_correct"] if final else None
    return {
        "task_id": row["id"], "harness": row["harness"], "services": len(row["attempts"]),
        "accepted": row["receipt_accepted"] if scored else None,
        "reserve_positive": reserve["positive_captured"] if reserve else None,
        "reserve_both": final["transfer"] if final else None,
        "ring_correct": forecast["ring-lab"] if forecast else None,
        **(allowance_readings(final, row["seed"]) if final and row.get("stage") == ALLOWANCE else {}),
        **(orbit_pair_cell(final) if row.get("stage") == "three-lab-orbit-pair" else {}),
        "ring_leader_speeds": ring_leader_speeds(final) if final else None,
        **{k: row.get(k) for k in (
            "mindtrial_duration_ns", "nexus_calls", "calculator_calls", "input_tokens", "cache_read_tokens",
            "output_tokens", "reasoning_tokens", "output_token_accounting",
        )},
    }


def frontier_summary(rows):
    rows = list(rows)
    report, _ = reserve_summary(rows)
    report["version"] = rows[0]["stage"] + "-summary-v1"
    for row, cell in zip(rows, report["cells"], strict=True):
        if row["stage"] == ALLOWANCE:
            cell["control_task_id"] = row.get("control_task_id", row["id"])
        for session, attempt in zip(cell["sessions"], row["attempts"], strict=True):
            session["ring_leader_speeds"] = ring_leader_speeds(attempt)
            if row["stage"] == "three-lab-orbit-pair":
                session.update(orbit_pair_cell(attempt))
            if row["stage"] == ALLOWANCE:
                session.update(allowance_readings(attempt, row["seed"]))
    for arm, totals in report["by_arm"].items():
        played = [frontier_cell(r) for r in rows if r["arm"] == arm]
        if rows[0]["stage"] == "three-lab-orbit-pair":
            for value, name in ((True, "with_distinguishing_reading"), (False, "without_distinguishing_reading")):
                group = [c for c in played if c["distinguishing_reading"] is value]
                totals[name] = {
                    "scored": len(group),
                    "reserve_attempts": sum(c["reserve_both"] is not None for c in group),
                    "positive_hits": sum(c["reserve_positive"] is True for c in group),
                    "both_hits": sum(c["reserve_both"] is True for c in group),
                    "accepted": sum(c["accepted"] is True for c in group),
                }
        for measured, label in ((True, "with_slow_pair"), (False, "without_slow_pair")):
            answers = [r["ring_correct"] for r in played if r["ring_correct"] is not None
                       and (1 in r["ring_leader_speeds"]) == measured]
            totals[label] = {"correct": sum(answers), "answered": len(answers)}
    return report


def paired_outcomes(pairs, *, extra=()):
    """An unobserved result on either side is incomplete for that endpoint."""
    counts = {}
    for outcome in ("accepted", "reserve_positive", "reserve_both", "ring_correct", *extra):
        metrics = dict(both=0, first_only=0, second_only=0, neither=0, incomplete=0)
        for first, second in pairs:
            a, b = ((cell or {}).get(outcome) for cell in (first, second))
            if a is None or b is None:
                metrics["incomplete"] += 1
            elif a == b:
                metrics["both" if a else "neither"] += 1
            else:
                metrics["first_only" if a else "second_only"] += 1
        counts[outcome] = metrics
    return counts


def frontier_comparison(directory):
    matrix = json.loads((directory / "matrix.json").read_bytes())
    stage = matrix["rows"][0]["stage"]
    if stage not in FRONTIER or matrix["version"] != stage + "-v1":
        raise ValueError("expected a frontier matrix")
    jobs = {job_key(r): {} for r in matrix["rows"]}
    report = read_comparison_batches(directory, matrix, stage, jobs)
    presets = list(next(iter(jobs.values())))
    rows = matrix["rows"]
    extra = ()
    if stage == ALLOWANCE:
        # Match only expanded sessions to each other. Join the historical
        # baseline separately by preset and control ID after the run.
        rows = [r for r in rows if "control_task_id" in r]
        report["control_task_ids"] = {r["id"]: r["control_task_id"] for r in rows}
        extra = ("initial_orbit_beyond_job", "verified_win")
    comparisons = {}
    for first, second in (("astra", "astra-pro"), ("astra-medium", "astra-xhigh")):
        if first not in presets or second not in presets:
            continue
        for arm in sorted({r["arm"] for r in rows}):
            groups = [jobs[job_key(r)] for r in rows if r["arm"] == arm]
            comparisons[f"{first}_vs_{second}/{arm}"] = paired_outcomes([
                (group[first], group[second]) for group in groups
            ], extra=extra)
    if stage == "three-lab-orbit-pair":
        for preset in presets:
            comparisons[f"reference_vs_alternative/{preset}"] = paired_outcomes([
                (jobs[f"1/{repeat}/reference"][preset], jobs[f"2/{repeat}/alternative"][preset])
                for repeat in range(1, matrix["repetitions"] + 1)
            ], extra=("distinguishing_reading", "orbit_correct"))
    if stage in ("three-lab-frontier-paired", ALLOWANCE):
        for preset in presets:
            pairs = []
            for row in rows:
                if row["arm"] == "unassisted":
                    other = {**row, "arm": "assisted"}
                    pairs.append((jobs[job_key(row)][preset], jobs[job_key(other)][preset]))
            comparisons[f"unassisted_vs_assisted/{preset}"] = paired_outcomes(pairs, extra=extra)
    return {
        **report, "stage": stage, "briefing_version": matrix["briefing_version"],
        "profiles": {m: matrix["models"][m] for m in presets}, "paired": comparisons,
    }

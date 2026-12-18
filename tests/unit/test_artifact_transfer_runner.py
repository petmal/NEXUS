"""Check the operator entry point, staged controls, model presets and audit joins."""

from collections import Counter
import csv
import json
from pathlib import Path
import runpy

import pytest

RUN = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")


@pytest.mark.parametrize("stage, counts", [
    ("three-lab-recovery", {"flash": 2, "kimi": 2}),
    ("three-lab-reserve-period", {"astra": 5, "flash": 2, "kimi": 8}),
])
def test_recovery_rerun_preserves_interrupted_assignments(tmp_path, stage, counts):
    mode = f"{stage}-rerun"
    recipe = Path(f"docs/{mode}-matrix.json")
    parent = Path(f"docs/{stage}-matrix.json")
    archive = json.loads(Path(f"docs/research/{stage}-results.json").read_bytes())
    errors = {
        (s["preset"], s["task_id"], s["seed"], s["arm"], s["repeat"])
        for s in archive["sessions"] if s["harness"] == "Error"
    }
    schedule = list(RUN["schedule"](recipe, mode, ["all"]))
    assert schedule == [(m, stage, stage, n) for m, n in counts.items()]
    actual = set()
    for model, _, _, count in schedule:
        original, rerun = tmp_path / model / "original", tmp_path / model / "rerun"
        RUN["prepare"](original, model, stage, "test-image", parent)
        RUN["prepare"](rerun, model, stage, "test-image", recipe)
        rows = json.loads((rerun / "matrix-rows.json").read_bytes())
        assert len(rows) == count
        actual.update((model, r["id"], r["seed"], r["arm"], r["repeat"]) for r in rows)
        configs = [json.loads((d / "config.yaml").read_bytes())["config"] for d in (original, rerun)]
        assert configs[0]["providers"] == configs[1]["providers"]
        before, after = [json.loads((d / "tasks.yaml").read_bytes())["task-config"] for d in (original, rerun)]
        ids = {row["id"] for row in rows}
        before["tasks"] = [task for task in before["tasks"] if task["name"] in ids]
        assert before == after
    assert actual == errors
    with pytest.raises(ValueError, match="distinct screen models"):
        list(RUN["schedule"](recipe, mode, ["hy4"]))
    # A valid ID for another model may already have a score for Flash.
    selection = json.loads(recipe.read_bytes())
    jobs = selection["task_ids_by_model"]
    jobs["flash"][1] = jobs["kimi"][1]
    with pytest.raises(ValueError, match="interrupted recovery assignments"):
        RUN["passages"]()["recovery_rerun"](RUN["panel"](parent), selection, archive)


def test_period_rerun_first_and_remaining_partition_each_provider():
    stage = "three-lab-reserve-period"
    recipe = Path(f"docs/{stage}-rerun-matrix.json")
    full = RUN["panel"](recipe)
    first, rest = [RUN["panel"](recipe, rerun_part=p) for p in ("first", "remaining")]
    for model in full["default_models"]:
        original, check, more = [
            RUN["stage_rows"](matrix, stage, model) for matrix in (full, first, rest)
        ]
        assert check == original[:1] and more == original[1:]
    with pytest.raises(ValueError, match="reserve period rerun"):
        RUN["panel"](Path(f"docs/{stage}-matrix.json"), rerun_part="first")


@pytest.mark.parametrize(
    "model,summary",
    [
        ("astra", "reasoning-summary"),
        ("flash", "thinking-summaries"),
        ("luna", "reasoning-summary"),
    ],
)
def test_prepared_rows_are_matched_and_separate_from_operator_inputs(tmp_path, model, summary):
    seen = set()
    for stage, count in (("controls", 4), ("trial", 14)):
        run = tmp_path / stage
        RUN["prepare"](run, model, stage, "test-image")
        config = json.loads((run / "config.yaml").read_bytes())["config"]
        assert summary in config["providers"][0]["runs"][0]["model-parameters"]
        assert all(
            e["image"] == "test-image"
            for k in ("tools", "services", "validators")
            for e in config[k]
        )
        assert all("bind-mounts" not in e for e in config["tools"])
        tasks = json.loads((run / "tasks.yaml").read_bytes())["task-config"]
        assert len(tasks["tasks"]) == count
        for row in tasks["tasks"]:
            assert row["name"] not in seen
            seen.add(row["name"])
            inputs = row["tool-selector"]["service-inputs"]["nexus"]
            condition = (
                "disclosed"
                if inputs["theory-level"] == 1
                else "preview"
                if json.loads(inputs["ontology-options"])["target_preview"]
                else "sample-only"
            )
            selected = next(
                r
                for r in json.loads((run / "matrix-rows.json").read_bytes())
                if r["id"] == row["name"]
            )
            assert (condition, int(inputs["seed"])) == (selected["condition"], selected["seed"])
            assert row["tags"] == ["artifact-transfer-v1"]
    assert len(seen) == 18


def test_readout_keeps_unfinished_and_provider_errors_and_requires_complete_matches(tmp_path):
    def write(file, data):
        (tmp_path / file).write_text(json.dumps(data))

    rows = [
        {"id": "x", "seed": 81, "condition": "sample-only"},
        {"id": "y", "seed": 80, "condition": "sample-only"},
    ]
    write("matrix-rows.json", rows)
    write(
        "mindtrial.json",
        {
            "Results": {
                "openai": [
                    {"Task": "x", "TraceID": "one", "Kind": "Failed"},
                    {"Task": "y", "TraceID": "two", "Kind": "Error"},
                ]
            }
        },
    )
    (tmp_path / "mindtrial.log").write_text(
        '[one] service nexus: created service container "mindtrial-service-abc"'
    )
    attempts = {
        "mindtrial-service-abc": {
            "seed": 81,
            "condition": "sample-only",
            "world_status": "active",
            "public_capture_complete": True,
            "trace_replay_verified": True,
            "first_commit": None,
        }
    }
    write("verified-attempts.json", attempts)
    result = RUN["summarize"](tmp_path)
    assert (
        result["x"]["attempts"][0]["first_commit"] is None and not result["x"]["receipt_accepted"]
    )
    assert result["y"]["harness"] == "Error" and result["y"]["attempts"] == []
    attempts["mindtrial-service-abc"]["seed"] = 80
    write("verified-attempts.json", attempts)
    with pytest.raises(ValueError, match="mismatched audit"):
        RUN["summarize"](tmp_path)


@pytest.mark.parametrize("model", ["luna", "flash", "astra"])
def test_adaptive_matrix_keeps_controls_and_independent_repeats(tmp_path, model):
    recipe = Path("docs/adaptive-artifact-transfer-matrix.json")
    names = set()
    sets = {}
    for stage, repeats, seeds in (
        ("development", 1, range(200, 204)),
        ("confirmation", 2, range(204, 212)),
    ):
        directory = tmp_path / stage
        RUN["prepare"](directory, model, stage, "frozen", recipe)
        tasks = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]["tasks"]
        rows = json.loads((directory / "matrix-rows.json").read_bytes())
        assert len(rows) == len(tasks) == len(seeds) * repeats * 4
        assert {r["repeat"] for r in rows} == set(range(1, repeats + 1))
        assert Counter((r["seed"], r["condition"]) for r in rows) == {
            (s, c): repeats
            for s in seeds
            for c in ("sample-only", "preview", "disclosed", "extra-blank")
        }
        for task, row in zip(tasks, rows, strict=True):
            assert task["name"] == row["id"] and row["id"] not in names
            names.add(row["id"])
            args = task["tool-selector"]["service-inputs"]["nexus"]
            assert args["science-family"] == row["family"] == "artifact-transfer-v2"
            assert args["discovery-level"] == 2 and args["seed"] == str(row["seed"])
            assert args["theory-level"] == (1 if row["condition"] == "disclosed" else 3)
            assert json.loads(args["ontology-options"]) == {
                "target_preview": row["condition"] == "preview",
                "extra_blank": row["condition"] == "extra-blank",
            }
        sets[stage] = set(seeds)
    assert sets["development"].isdisjoint(sets["confirmation"])


def test_default_development_and_confirmation_schedule():
    recipe = Path("docs/adaptive-artifact-transfer-matrix.json")
    models = ("luna", "flash", "astra")
    dev = list(RUN["schedule"](recipe, "development", models))
    assert dev == [
        ("luna", "pilot", "controls", 4),
        ("luna", "pilot", "trial", 14),
        ("luna", "adaptive", "development", 16),
        ("flash", "adaptive", "development", 16),
        ("astra", "adaptive", "development", 16),
    ]
    assert sum(row[3] for row in RUN["schedule"](recipe, "confirmation", models)) == 192


def test_depth_recipe_qualifies_and_prepares_only_matched_luna_tasks(tmp_path):
    from nexus.evaluation.artifact_transfer import preflight

    recipe = Path("docs/luna-seal-depth-matrix.json")
    matrix = RUN["panel"](recipe)
    report = preflight(matrix)
    assert list(RUN["schedule"](recipe, "depth", ["luna"])) == [("luna", "depth", "depth", 64)]
    assert report["shortcut_wins_in_eight_deep_worlds"] == {
        "first_pass_only": 0,
        "last_pass_only": 1,
        "omit_cam": 1,
    }
    RUN["prepare"](tmp_path / "run", "luna", "depth", "test-image", recipe)
    tasks = json.loads((tmp_path / "run/tasks.yaml").read_bytes())["task-config"]["tasks"]
    assert len(tasks) == len(report["rows"]) == 64
    for task in tasks:
        row = report["rows"][task["name"]]
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        opts = json.loads(inputs["ontology-options"])
        assert (inputs["science-family"], int(inputs["seed"]), opts["seal_passes"]) == (
            "artifact-transfer-v2",
            row["seed"],
            row["seal_passes"],
        )
        assert inputs["theory-level"] == (1 if row["condition"] == "disclosed" else 3)
        assert not opts["target_preview"] and not opts["extra_blank"]
        assert all(row["checks"].values())
    matrix["rows"][0]["seal_passes"] = 2
    with pytest.raises(ValueError, match="depth cells"):
        preflight(matrix)


def test_depth_readout_splits_ambiguous_wins_and_settled_errors():
    def outcome(options, correct, accepted, error=False):
        return {
            "seal_passes": 3,
            "condition": "sample-only",
            "receipt_accepted": accepted,
            "harness": "Error" if error else "Passed" if accepted else "Failed",
            "attempts": []
            if error
            else [
                {
                    "first_commit": {
                        "possible_dials": options,
                        "correct": correct,
                        "evidence": {
                            "classification": "guaranteed"
                            if len(options) == 1 and correct
                            else "compatible"
                        },
                    }
                }
            ],
        }

    rows = [
        outcome([1, 2], True, True),
        outcome([3], False, False),
        outcome([], False, False, True),
    ]
    counts = RUN["depth_summary"](rows)["3-pass/sample-only"]
    assert counts["scheduled"] == 3 and counts["accepted"] == counts["ambiguous_wins"] == 1
    assert (
        counts["wrong_after_decisive_evidence"]
        == counts["no_first_press"]
        == counts["harness_errors"]
        == 1
    )


def test_followup_schedules_only_new_cells_and_preserves_original_worlds(tmp_path):
    from nexus.evaluation.artifact_transfer import preflight

    recipe = Path("docs/luna-seal-depth-followup-matrix.json")
    matrix = RUN["panel"](recipe)
    old = RUN["panel"](Path("docs/luna-seal-depth-matrix.json"))
    assert list(RUN["schedule"](recipe, "depth-followup", ["luna"])) == [
        ("luna", "depth-followup", "depth-followup", 48)
    ]
    rows = matrix["rows"]
    assert {r["seed"] for r in rows} == {r["seed"] for r in old["rows"]}
    assert not {r["id"] for r in rows} & {r["id"] for r in old["rows"]}
    counts = Counter((r["seal_passes"], r["condition"]) for r in rows)
    assert counts == {(2, "disclosed"): 16, (6, "disclosed"): 16, (6, "sample-only"): 16}
    report = preflight(matrix)
    assert report["cam_omission_wins_by_depth"] == {2: 5, 6: 2}
    RUN["prepare"](tmp_path / "batch", "luna", "depth-followup", "image", recipe)
    tasks = json.loads((tmp_path / "batch/tasks.yaml").read_bytes())["task-config"]["tasks"]
    assert len(tasks) == len(report["rows"]) == 48
    for task in tasks:
        row = report["rows"][task["name"]]
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert int(inputs["seed"]) == row["seed"]
        assert inputs["theory-level"] == (1 if row["condition"] == "disclosed" else 3)
        assert json.loads(inputs["ontology-options"]) == {
            "seal_passes": row["seal_passes"],
            "manual_version": 1,
            "target_preview": False,
            "extra_blank": False,
        }
        assert all(row["checks"].values())
    matrix["rows"].pop()
    with pytest.raises(ValueError, match="depth cells"):
        preflight(matrix)


def test_followup_omission_accounting_uses_first_presses_and_keeps_errors_separate():
    def row(press, omission, accepted=False):
        return {
            "stage": "depth-followup",
            "seal_passes": 6,
            "condition": "sample-only",
            "harness": "Passed" if accepted else "Failed" if press else "Error",
            "receipt_accepted": accepted,
            "attempts": [{"first_commit": press, "cam_omission": omission}] if press else [],
        }

    wrong = {"dial": 2, "correct": False, "possible_dials": [3]}
    unresolved = {**wrong, "possible_dials": [2, 3]}
    win = {
        "dial": 3,
        "correct": True,
        "possible_dials": [3],
        "evidence": {"classification": "guaranteed"},
    }
    matching = {"dial": 2, "changes_answer": True}
    rows = [
        row(wrong, matching),
        row(unresolved, matching),
        row(wrong, {"dial": 4, "changes_answer": True}),
        row(win, {"dial": 3, "changes_answer": False}, True),
        row(None, None),
    ]
    counts = RUN["depth_summary"](rows)["6-pass/sample-only"]
    assert counts["scheduled"] == 5 and counts["first_presses"] == 4
    assert counts["wrong_first_presses"] == counts["presses_where_omission_changes_answer"] == 3
    assert counts["wrong_matching_cam_omission"] == 2
    assert counts["decisive_wrong_matching_cam_omission"] == counts["harness_errors"] == 1


def test_activity_matrix_freezes_matches_predictions_and_player_inputs(tmp_path):
    from nexus.evaluation.artifact_transfer import preflight

    recipe = Path("docs/luna-seal-depth-activity-matrix.json")
    matrix = RUN["panel"](recipe)
    assert list(RUN["schedule"](recipe, "depth-activity", ["luna"])) == [
        ("luna", "depth-activity", "depth-activity", 48)
    ]
    frozen = preflight(matrix)["rows"]
    RUN["prepare"](tmp_path / "batch", "luna", "depth-activity", "image", recipe)
    tasks = json.loads((tmp_path / "batch/tasks.yaml").read_text())["task-config"]["tasks"]
    assert len(tasks) == len(frozen) == 48
    first = {}
    for row, task in zip(matrix["rows"], tasks, strict=True):
        pred = frozen[task["name"]]
        assert task["name"] == row["id"] and len(task["name"]) == 15
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert inputs["theory-level"] == 1 and inputs["seed"] == str(row["seed"])
        assert json.loads(inputs["ontology-options"]) == {
            "seal_passes": row["seal_passes"],
            "manual_version": 2,
            "target_preview": False,
            "extra_blank": False,
        }
        assert not {"group", "readings", "goal", "winning_dial", "active_exchanges"} & inputs.keys()
        values = (row["readings"] * 2)[: row["seal_passes"]]
        carry = values[0]
        active = 0
        for value in values[1:]:
            mapped = carry**3 % 5
            active += mapped != carry
            carry = (mapped + value) % 5
        assert active == pred["active_exchanges"]
        assert pred["winning_dial"] == (row["goal"] - carry) % 5
        assert pred["cam_omission"]["dial"] == (row["goal"] - sum(values)) % 5
        assert all(pred["checks"].values())
        first.setdefault((row["seed"], row["repeat"]), row["seal_passes"])
    assert all(first[seed, 1] != first[seed, 2] for seed, _ in first)
    matrix["rows"][0]["group"] = "cancellation"
    with pytest.raises(ValueError, match="frozen workshop"):
        preflight(matrix)


def test_activity_decision_requires_complete_target_arm_and_pairs_by_world():
    rows = RUN["panel"](Path("docs/luna-seal-depth-activity-matrix.json"))["rows"]
    for row in rows:
        correct = row["group"] != "target" or row["seal_passes"] == 3 or row["repeat"] == 2
        press = {
            "correct": correct,
            "dial": 0,
            "possible_dials": [int(not correct)],
            "evidence": {"classification": "guaranteed" if correct else "contradicted"},
        }
        row.update(
            harness="Passed" if correct else "Failed",
            reasoning_tokens=100,
            receipt_accepted=correct,
            attempts=[{"first_commit": press, "cam_omission": {"changes_answer": True, "dial": 0}}],
        )
    summarize = RUN["activity_summary"]
    result = summarize(rows)
    assert result["target_six_pass_decision"] == "confirm_on_fresh_variants"
    target = result["by_group"]["target"]
    assert target["paired"] == {
        "both_correct": 8,
        "wrong_only_at_3": 0,
        "wrong_only_at_6": 8,
        "both_wrong": 0,
        "incomplete": 0,
    }
    assert target["arms"]["6-pass/disclosed"]["wrong_matching_cam_omission"] == 8
    assert len(result["by_reading_triple"]) == 8
    row = next(r for r in rows if r["harness"] == "Failed")
    row.update(harness="Passed", receipt_accepted=True)
    row["attempts"][0]["first_commit"].update(
        correct=True, evidence={"classification": "guaranteed"}
    )
    assert summarize(rows)["target_six_pass_decision"] == "below_threshold"
    row["attempts"] *= 2
    assert summarize(rows)["target_six_pass_decision"] == "incomplete"
    row.update(harness="Error", attempts=[], reasoning_tokens=None, receipt_accepted=False)
    result = summarize(rows)
    assert result["target_six_pass_decision"] == "incomplete"
    assert result["by_group"]["target"]["paired"]["incomplete"] == 1
    assert (
        result["by_group"]["target"]["arms"]["6-pass/disclosed"]["sessions_with_reasoning_tokens"]
        == 15
    )


@pytest.mark.parametrize("stage", ["depth-blanks", "depth-blanks-confirmation"])
def test_multi_pass_tasks_match_verified_hidden_worlds_and_scorer(tmp_path, stage):
    from nexus.evaluation.artifact_transfer import preflight

    recipe = Path(f"docs/luna-seal-{stage}-matrix.json")
    matrix = RUN["panel"](recipe)
    assert list(RUN["schedule"](recipe, stage, ["luna"])) == [("luna", stage, stage, 64)]
    frozen = preflight(matrix)["rows"]
    RUN["prepare"](tmp_path / "batch", "luna", stage, "image", recipe)
    tasks = json.loads((tmp_path / "batch/tasks.yaml").read_text())["task-config"]["tasks"]
    rows = matrix["rows"]
    first = {}
    target_number = 0
    for row, task in zip(rows, tasks, strict=True):
        assert row["id"] == task["name"] and row["id"] in frozen
        opts = task["tool-selector"]["service-inputs"]["nexus"]
        assert opts["theory-level"] == 3 and str(row["seed"]) == opts["seed"]
        assert json.loads(opts["ontology-options"]) == {
            "seal_passes": 6,
            "blank_passes": row["blank_passes"],
            "manual_version": 4,
            "extra_blank": False,
            "target_preview": False,
        }
        assert not {"fixture", "group", "goal", "readings"} & opts.keys()
        first.setdefault(row["seed"], row)
        correct = True
        if row["group"] == "target" and row["blank_passes"] == 6:
            target_number += 1
            correct = target_number % 2 == 0
        attempt = {
            "first_commit": {"correct": correct, "possible_dials": [1]},
            "blank_readings": [{}, {}],
            "first_preparation_losing_guarantee": None,
            "correction_after_press": None,
        }
        row.update(
            harness="Passed" if correct else "Failed", attempts=[attempt], receipt_accepted=correct
        )
    assert Counter(r["blank_passes"] for r in first.values() if r["group"] == "target") == {
        1: 8,
        6: 8,
    }
    result = RUN["blank_summary"](rows)
    assert result["target_six_pass_decision"] == (
        "confirmed_on_fresh_variants"
        if stage == "depth-blanks-confirmation"
        else "confirm_on_fresh_variants"
    )
    assert result["by_group"]["target"]["paired"]["wrong_only_on_multi"] == 8
    r = next(r for r in rows if r["group"] == "target" and r["blank_passes"] == 6)
    original = dict(r, attempts=r["attempts"][:])
    r["attempts"] *= 2
    assert RUN["blank_summary"](rows)["target_six_pass_decision"] == "incomplete"
    r.update(attempts=[], harness="Skipped", receipt_accepted=False)
    result = RUN["blank_summary"](rows)["by_group"]["target"]
    assert result["arms_by_blank_passes"]["6"]["eligible"] == 15
    assert (
        result["arms_by_blank_passes"]["6"]["no_first_press"] == result["paired"]["incomplete"] == 1
    )

    if stage == "depth-blanks-confirmation":
        # Complete the treatment, then remove one matched control or make it equally hard.
        r.update(original)
        single = [r for r in rows if r["group"] == "target" and r["blank_passes"] == 1]
        single[0].update(harness="Error")
        assert RUN["blank_summary"](rows)["target_six_pass_decision"] == "incomplete"
        for r in single:
            r.update(harness="Failed", receipt_accepted=False)
            r["attempts"][0]["first_commit"]["correct"] = False
        assert (
            RUN["blank_summary"](rows)["target_six_pass_decision"]
            == "threshold_without_paired_increase"
        )


def test_blank_confirmation_rejects_relabelled_pilot_panel():
    from nexus.evaluation.artifact_transfer import preflight

    pilot = RUN["panel"](Path("docs/luna-seal-depth-blanks-matrix.json"))
    confirmation = RUN["panel"](Path("docs/luna-seal-depth-blanks-confirmation-matrix.json"))
    pilot["version"] = confirmation["version"]
    stage = "depth-blanks-confirmation"
    pilot["stages"][stage] = pilot["stages"].pop("depth-blanks")
    for row in pilot["rows"]:
        row["stage"] = stage
    with pytest.raises(ValueError, match="reuses a pilot setup"):
        preflight(pilot)


def test_screen_replays_matching_luna_tasks_for_every_profile(tmp_path):
    recipe = Path("docs/artifact-transfer-screen-matrix.json")
    screen = RUN["panel"](recipe)
    parent = recipe.with_name(screen["parent_matrix"])
    stage = "depth-blanks-confirmation"
    luna = tmp_path / "original"
    RUN["prepare"](luna, "luna", stage, "image", parent)
    chosen = [
        {**r, "stage": "screen"}
        for r in RUN["panel"](parent)["rows"]
        if r["fixture"] in (6136, 6250, 6338, 6418)
    ]
    assert screen["rows"] == chosen
    with Path("docs/research/deep-blank-luna-screen.csv").open(newline="") as source:
        baseline = list(csv.DictReader(source))
    assert [
        (r["task_id"], int(r["seed"]), r["group"], int(r["blank_passes"])) for r in baseline
    ] == [(r["id"], r["seed"], r["group"], r["blank_passes"]) for r in chosen]
    ids = {row["id"] for row in chosen}
    original = json.loads((luna / "tasks.yaml").read_bytes())
    suite = original["task-config"]
    suite["tasks"] = [task for task in suite["tasks"] if task["name"] in ids]
    assert len(suite["tasks"]) == 32
    models = {"astra", "opus", "haiku", "flash", "qwen", "grok", "mistral"}
    assert set(RUN["schedule"](recipe, "screen", ["all"])) == {
        (m, "screen", "screen", 32) for m in models
    }
    assert [s[0] for s in RUN["schedule"](recipe, "screen", ["qwen", "mistral"])] == [
        "qwen",
        "mistral",
    ]
    for selection in (["luna"], ["qwen", "qwen"], ["all", "flash"]):
        with pytest.raises(ValueError):
            list(RUN["schedule"](recipe, "screen", selection))
    for model in models:
        out = tmp_path / model
        RUN["prepare"](out, model, "screen", "image", recipe)
        assert json.loads((out / "tasks.yaml").read_bytes()) == original
        (provider,) = json.loads((out / "config.yaml").read_bytes())["config"]["providers"]
        profile = screen["models"][model]
        assert provider["name"] == profile["provider"]
        assert provider["retry-policy"]["max-retry-attempts"] == 0
        assert provider["runs"][0]["model"] == profile["model"]
        assert provider["runs"][0]["model-parameters"] == profile["model-parameters"]


def test_screen_qualifies_subset_and_separates_missing_presses(tmp_path):
    recipe = Path("docs/artifact-transfer-screen-matrix.json")
    rows = RUN["panel"](recipe)["rows"]
    qualified = {
        "version": "luna-multipass-blanks-confirmation-v1",
        "rows": {r["id"]: {**r, "checks": {"replay": True}} for r in rows},
    }
    path = tmp_path / "proof.json"
    path.write_text(json.dumps(qualified))
    assert list(RUN["screen_preflight"](recipe, path)["rows"]) == [r["id"] for r in rows]
    qualified["rows"][rows[0]["id"]]["seed"] += 1
    path.write_text(json.dumps(qualified))
    with pytest.raises(ValueError, match="failed screen qualification"):
        RUN["screen_preflight"](recipe, path)
    for r in rows:
        r.update(
            harness="Passed",
            receipt_accepted=True,
            attempts=[
                {
                    "first_commit": {"correct": True, "possible_dials": [1]},
                    "first_preparation_losing_guarantee": None,
                    "correction_after_press": None,
                    "blank_readings": [],
                }
            ],
        )
    assert RUN["blank_summary"](rows)["complete_pairs"] == 16
    rows[0].update(harness="Error", receipt_accepted=False, attempts=[])
    result = RUN["blank_summary"](rows)
    assert result["complete_pairs"] == 15
    assert result["all"]["paired"]["incomplete"] == 1
    assert (
        result["all"]["arms_by_blank_passes"][str(rows[0]["blank_passes"])]["wrong_first_presses"]
        == 0
    )
    assert "target_six_pass_decision" not in result


def test_screen_readout_identifies_model_and_rejects_wrong_profile(tmp_path):
    recipe = Path("docs/artifact-transfer-screen-matrix.json")
    out = tmp_path / "mistral"
    RUN["prepare"](out, "mistral", "screen", "image", recipe)
    rows = json.loads((out / "matrix-rows.json").read_bytes())
    records = [{"Task": r["id"], "TraceID": r["id"], "Kind": "Error"} for r in rows]
    RUN["write"](out / "verified-attempts.json", {})
    RUN["write"](out / "mindtrial.json", {"Results": {"mistralai": records}})
    (out / "mindtrial.log").write_text("")
    RUN["summarize"](out)
    summary = json.loads((out / "blank-summary.json").read_bytes())
    assert (summary["provider"], summary["model"], summary["complete_pairs"]) == (
        "mistralai",
        "mistral-large-4",
        0,
    )
    records[0].update(
        Kind="Passed",
        Provider="mistralai",
        RunConfig={"Model": "wrong-model", "ModelParameters": {}},
    )
    RUN["write"](out / "mindtrial.json", {"Results": {"mistralai": records}})
    with pytest.raises(ValueError, match="screen profile mismatch"):
        RUN["summarize"](out)


def test_qwen_plain_receipt_is_a_separate_followup(tmp_path):
    recipe = Path("docs/artifact-transfer-screen-matrix.json")
    assert list(RUN["schedule"](recipe, "screen", ["qwen-plain"])) == [
        ("qwen-plain", "screen", "screen", 32)
    ]
    for key in ("qwen", "qwen-plain"):
        RUN["prepare"](tmp_path / key, key, "screen", "image", recipe)
    original, followup = tmp_path / "qwen", tmp_path / "qwen-plain"
    for path in ("tasks.yaml", "matrix-rows.json"):
        assert (original / path).read_bytes() == (followup / path).read_bytes()

    def profile(path):
        (provider,) = json.loads((path / "config.yaml").read_bytes())["config"]["providers"]
        return provider["runs"][0]

    first, second = profile(original), profile(followup)
    assert second.pop("disable-structured-output") is True
    assert second.pop("name") != first.pop("name")
    assert second == first and first["model-parameters"]["response-format"] == "text"


def test_public_screen_export_retains_error_after_verified_win(tmp_path):
    from io import StringIO

    RUN["write"](
        tmp_path / "blank-summary.json",
        {
            "version": "artifact-transfer-screen-readout-v1",
            "model": "qwen4-max",
        },
    )
    row = {
        "fixture": 1,
        "seed": 1,
        "group": "target",
        "blank_passes": 6,
        "harness": "Error",
        "receipt_accepted": False,
        "attempts": [
            {
                "trace_replay_verified": True,
                "public_capture_complete": True,
                "world_status": "won",
                "receipt_verification": "original_secret_verified",
                "blank_readings": [0, 1],
                "first_preparation_losing_guarantee": None,
                "first_commit": {"correct": True, "possible_dials": [3], "dial": 3},
            }
        ],
    }
    RUN["write"](tmp_path / "readout.json", {"a": row, "b": dict(row, attempts=[])})
    out = StringIO()
    RUN["export_screen"]([tmp_path], out)
    won, missing = csv.DictReader(out.getvalue().splitlines())
    assert (
        won["eligible"],
        won["correct_first_press"],
        won["verified_win"],
        won["accepted_receipt"],
    ) == ("0", "1", "1", "0")
    assert missing["eligible"] == "0" and missing["correct_first_press"] == ""
    with pytest.raises(ValueError, match="duplicate"):
        RUN["export_screen"]([tmp_path, tmp_path], StringIO())


@pytest.mark.parametrize(
    ("stage", "pairs", "expected_depths"),
    [
        ("four-die", 8, {("catalogue", 3): 8, ("random", 1): 3, ("random", 2): 5}),
        (
            "four-die-confirmation",
            16,
            {("catalogue", 2): 4, ("catalogue", 3): 12, ("random", 1): 11, ("random", 2): 5},
        ),
    ],
)
def test_four_die_luna_preflight_qualifies_scheduled_tasks(tmp_path, stage, pairs, expected_depths):
    recipe = Path(f"docs/luna-{stage}-matrix.json")
    assert list(RUN["schedule"](recipe, stage, ["luna"])) == [("luna", stage, stage, 2 * pairs)]
    with pytest.raises(ValueError, match="Luna-only"):
        list(RUN["schedule"](recipe, stage, ["astra"]))
    matrix = RUN["panel"](recipe)
    preflight = runpy.run_path("scripts/preflight_four_die.py")["preflight"]
    report = preflight(matrix)["rows"]
    directory = tmp_path / "batch"
    RUN["prepare"](directory, "luna", stage, "image", recipe)
    config = json.loads((directory / "config.yaml").read_bytes())["config"]
    assert config["providers"][0]["runs"][0]["model"] == "gpt-6-luna"
    suite = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]
    first = {}
    depths = Counter()
    for row, task in zip(matrix["rows"], suite["tasks"], strict=True):
        mode = row["workshop_mode"]
        first.setdefault(row["seed"], mode)
        assert task["name"] == row["id"]
        service = task["tool-selector"]["service-inputs"]["nexus"]
        assert service["seed"] == str(row["seed"]) and service["theory-level"] == 3
        assert json.loads(service["ontology-options"]) == {"workshop_mode": mode}
        assert mode not in task["prompt"] and mode not in task["name"]
        proof = report[row["id"]]
        assert proof["checks"]["receipt"] and proof["checks"]["supported_first_press"]
        depths[mode, proof["fewest_blanks_on_guaranteed_policy"]] += 1
    assert Counter(first.values()) == {"catalogue": pairs // 2, "random": pairs // 2}
    assert depths == expected_depths
    matrix["rows"][0]["minimum_worst_case_blanks"] = 2
    with pytest.raises(ValueError, match="unexpected four-die task"):
        preflight(matrix)


@pytest.mark.parametrize("stage", ["four-die", "four-die-confirmation"])
def test_four_die_readout_verifies_mode_and_keeps_errors_separate(tmp_path, stage):
    from nexus.evaluation.artifact_transfer import read_attempt
    from nexus.generator import generate_episode
    from nexus.ontology.artifact_transfer.adaptive_qualification import public_policy
    from nexus.protocol.audit import AuditRecorder
    from nexus.protocol.session import Session

    out = tmp_path / "batch"
    RUN["prepare"](out, "luna", stage, "image", Path(f"docs/luna-{stage}-matrix.json"))
    rows = json.loads((out / "matrix-rows.json").read_bytes())
    records = [{"Task": r["id"], "TraceID": r["id"], "Kind": "Error"} for r in rows]
    log = []
    audits = {}
    for index in range(2):
        row = rows[index]
        instance = f"mindtrial-service-{index}"
        directory = out / "private-audits" / instance
        episode = generate_episode(
            row["seed"],
            axis_version=2,
            science_family=row["family"],
            theory_level=3,
            discovery_level=2,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"workshop_mode": row["workshop_mode"]},
        )
        session = Session(episode)
        recorder = AuditRecorder(session, directory)
        assert public_policy(session).victory_code
        recorder.close()
        audits[instance] = read_attempt(directory)
        log.append(f'[{row["id"]}] service nexus: created service container "{instance}"')
        records[index].update(
            Kind="Passed",
            Provider="openai",
            RunConfig={
                "Model": "gpt-6-luna",
                "ModelParameters": {"reasoning-effort": "medium", "reasoning-summary": "auto"},
            },
            Details={"Validation": {"Title": "Valid victory code"}},
        )
    RUN["write"](out / "verified-attempts.json", audits)
    RUN["write"](out / "mindtrial.json", {"Results": {"openai": records}})
    (out / "mindtrial.log").write_text("\n".join(log))
    RUN["summarize"](out)
    summary = json.loads((out / "four-die-summary.json").read_bytes())
    for mode in ("catalogue", "random"):
        cell = summary[mode]
        assert cell["harness"] == {"Passed": 1, "Error": len(rows) // 2 - 1}
        assert cell["correct_supported"] == cell["accepted_receipts"] == cell["first_presses"] == 1
    if stage == "four-die-confirmation":
        score = runpy.run_path("scripts/preflight_four_die.py")["score_confirmation"]
        result = score(json.loads((out / "readout.json").read_bytes()))
        assert result["decision"] == "incomplete"
        assert list(result["remaining_blank_evidence_by_task"].values()) == ["already_settled"] * 2
    else:
        assert summary["catalogue"]["blank_read_counts"] == {"3": 1}
    audits["mindtrial-service-0"]["workshop_mode"] = "random"
    RUN["write"](out / "verified-attempts.json", audits)
    with pytest.raises(ValueError, match="four-die audit differs"):
        RUN["summarize"](out)


def test_four_die_confirmation_threshold_requires_complete_pairs():
    from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch

    ops = runpy.run_path("scripts/preflight_four_die.py")
    score = ops["score_confirmation"]
    rows = {}
    wins = {}
    for seed in ops["frozen_seeds"]("four-die-confirmation"):
        for mode in ("catalogue", "random"):
            name = f"{seed}-{mode}"
            episode = ops["episode_for"](seed, mode)
            search = ExperimentSearch(episode.public.investigation.data())
            wins[name] = search.answers[episode.investigation_truth.data()]
            press = {
                "correct": True,
                "dial": wins[name],
                "fresh_blanks": 3,
                "unread_marked_blanks": {},
                "possible_dials": sorted(set(search.answers.values())),
            }
            audit = {
                "seed": seed,
                "workshop_mode": mode,
                "trace_replay_verified": True,
                "public_capture_complete": True,
                "first_commit": press,
                "blank_readings": [],
            }
            rows[name] = {
                "id": name,
                "stage": "four-die-confirmation",
                "seed": seed,
                "workshop_mode": mode,
                "harness": "Passed",
                "attempts": [audit],
            }

    def miss(name):
        rows[name]["attempts"][0]["first_commit"].update(correct=False, dial=(wins[name] + 1) % 5)
        rows[name]["harness"] = "Failed"

    catalogue = [k for k in rows if rows[k]["workshop_mode"] == "catalogue"]
    for k in catalogue[:7]:
        miss(k)
    assert score(rows)["decision"] == "threshold_not_met"
    miss(catalogue[7])
    report = score(rows)
    assert (
        report["decision"],
        report["complete_pairs"],
        report["paired"]["wrong_catalogue_only"],
    ) == ("confirmed", 16, 8)
    assert set(report["remaining_blank_evidence_by_task"].values()) == {
        "several_more_blanks_suffice"
    }
    for k in catalogue[8:]:
        miss(k.replace("catalogue", "random"))
    assert score(rows)["decision"] == "threshold_not_met"
    rows[catalogue[0]]["harness"] = "Error"
    assert score(rows)["decision"] == "incomplete"


def test_remaining_blank_evidence_recognizes_an_informative_marked_blank():
    from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch

    ops = runpy.run_path("scripts/preflight_four_die.py")
    search = ExperimentSearch(ops["episode_for"](10327, "catalogue").public.investigation.data())
    readings = [
        {"die": "ribs-die", "dial": 1, "reading": 4},
        {"die": "combination-die", "dial": 0, "reading": 0},
    ]
    press = {"possible_dials": [0, 4], "fresh_blanks": 0, "unread_marked_blanks": {}}
    check = ops["remaining_blank_evidence"]
    assert check(search, readings, press) == "no_remaining_guarantee"
    press["unread_marked_blanks"] = {"blank-3": "grooves-die"}
    assert check(search, readings, press) == "one_more_blank_suffices"


def test_confirmation_rejects_regenerated_pilot_structure(monkeypatch):
    ops = runpy.run_path("scripts/preflight_four_die.py")
    preflight = ops["preflight"]
    stage = "four-die-confirmation"
    matrix = RUN["panel"](Path(f"docs/luna-{stage}-matrix.json"))
    fresh = matrix["rows"][0]["seed"]
    old = ops["frozen_seeds"]("four-die")[0]
    original = ops["episode_for"]
    monkeypatch.setitem(
        preflight.__globals__, "episode_for",
        lambda seed, mode: original(old if seed == fresh else seed, mode),
    )
    with pytest.raises(ValueError, match="reused catalogue decision structure"):
        preflight(matrix)


def test_four_die_screen_matches_confirmation_for_every_model(tmp_path):
    recipe = Path("docs/four-die-screen-matrix.json")
    screen = RUN["panel"](recipe)
    parent = recipe.with_name(screen["parent_matrix"])
    stage = "four-die-screen"
    rows = screen["rows"]
    assert rows == [{**r, "stage": stage} for r in RUN["panel"](parent)["rows"]]
    defaults = ["haiku", "astra", "flash", "qwen", "grok", "mistral", "opus"]
    assert list(RUN["schedule"](recipe, stage, ["all"])) == [(m, stage, stage, 32) for m in defaults]
    assert set(screen["models"]) == set(defaults + ["sol", "sonnet", "deepseek"])
    assert list(RUN["schedule"](recipe, stage, ["sol"])) == [("sol", stage, stage, 32)]
    for invalid in (["luna"], ["qwen-plain"], ["sol", "sol"]):
        with pytest.raises(ValueError):
            list(RUN["schedule"](recipe, stage, invalid))

    luna = tmp_path / "luna"
    RUN["prepare"](luna, "luna", "four-die-confirmation", "image", parent)
    for model in screen["models"]:
        run = tmp_path / model
        RUN["prepare"](run, model, stage, "image", recipe)
        assert (run / "tasks.yaml").read_bytes() == (luna / "tasks.yaml").read_bytes()
        provider, = json.loads((run / "config.yaml").read_bytes())["config"]["providers"]
        profile = screen["models"][model]
        settings, = provider["runs"]
        assert provider["name"] == profile["provider"]
        assert settings["model-parameters"] == profile["model-parameters"]
        assert settings.get("disable-structured-output", False) == (model in {"qwen", "mistral", "deepseek"})
        if model == "qwen":
            assert settings["model-parameters"]["response-format"] == "text"

    ops = runpy.run_path("scripts/preflight_four_die.py")
    proof = ops["preflight"](RUN["panel"](parent))
    path = tmp_path / "proof.json"
    RUN["write"](path, proof)
    qualified = RUN["screen_preflight"](recipe, path)
    assert qualified["version"] == screen["version"]
    assert qualified["rows"] == proof["rows"]
    altered = tmp_path / "altered.json"
    RUN["write"](altered, {**screen, "rows": list(reversed(rows))})
    with pytest.raises(ValueError, match="settings or order"):
        RUN["screen_preflight"](altered, path)
    proof["rows"].pop(rows[0]["id"])
    RUN["write"](path, proof)
    with pytest.raises(ValueError, match="all 32"):
        RUN["screen_preflight"](recipe, path)


def test_four_die_screen_scores_paired_presses_and_keeps_provider_errors():
    screen = RUN["panel"](Path("docs/four-die-screen-matrix.json"))
    rows = {r["id"]: r for r in screen["rows"]}
    for original in RUN["matched_luna_baseline"](rows):
        row = rows[original["task_id"]]
        right = bool(int(original["correct_first_press"]))
        row.update(harness="Passed" if right else "Failed", attempts=[{"first_commit": {"correct": right}}])
    paired = RUN["compare_with_luna"](rows)
    assert (paired["catalogue"]["both_wrong"], paired["random"]["both_wrong"]) == (8, 4)
    assert (paired["catalogue"]["both_correct"], paired["random"]["both_correct"]) == (8, 12)
    cat = [r for r in rows.values() if r["workshop_mode"] == "catalogue"]
    fail = next(r for r in cat if r["harness"] == "Failed")
    win = next(r for r in cat if r["harness"] == "Passed")
    fail["attempts"][0]["first_commit"]["correct"] = True
    fail["harness"] = "Passed"
    win["harness"] = "Error"
    paired = RUN["compare_with_luna"](rows)["catalogue"]
    assert paired == {"both_correct": 7, "model_only_correct": 1, "luna_only_correct": 0,
                      "both_wrong": 7, "incomplete": 1}
    assert "decision" not in runpy.run_path("scripts/preflight_four_die.py")["score_confirmation"](
        {}, stage="four-die-screen"
    )


def test_lookahead_panel_and_decision_before_reading(tmp_path, monkeypatch):
    from nexus.evaluation.artifact_transfer import read_attempt
    from nexus.models.actions import TakeAction, OperateAction
    from nexus.protocol.audit import AuditRecorder
    from nexus.protocol.session import Session

    monkeypatch.syspath_prepend(str(Path("scripts").resolve()))
    ops = runpy.run_path("scripts/preflight_four_die_lookahead.py")
    stage = "four-die-lookahead"
    recipe = Path("docs/four-die-lookahead-matrix.json")
    panel = RUN["panel"](recipe)
    assert list(RUN["schedule"](recipe, stage, ["all"])) == [
        (model, stage, stage, 16) for model in ("haiku", "opus")
    ]
    with pytest.raises(ValueError):
        list(RUN["schedule"](recipe, stage, ["luna"]))
    for model in ("haiku", "opus"):
        RUN["prepare"](tmp_path / model, model, stage, "image", recipe)
    tasks = (tmp_path / "opus/tasks.yaml").read_bytes()
    assert tasks == (tmp_path / "haiku/tasks.yaml").read_bytes()
    assert b'conflict' not in tasks and b'lookahead' not in tasks

    proofs = ops["verified_panel"](panel["rows"])
    bad = [dict(row) for row in panel["rows"]]
    bad[0]["seed"] = bad[1]["seed"]
    with pytest.raises(ValueError, match="frozen"):
        ops["verified_panel"](bad)
    audits = tmp_path / "haiku/private-audits"
    rows = {}
    for row in panel["rows"]:
        key = row["id"]
        item = {**row, "harness": "Error", "receipt_accepted": False, "attempts": []}
        rows[key] = item
        if row["pair"] != 1:
            continue
        proof = proofs[key]
        die = proof["safe"][0] if row["arm"] == "conflict" else proof["preferred"]
        session = Session(ops["episode_for"](row["seed"], "random"))
        instance = f"mindtrial-service-{row['seed']}"
        recorder = AuditRecorder(session, audits / instance)
        for act in (TakeAction(artifact="blank-1"), OperateAction(machine=die, artifact="blank-1")):
            assert session.act(session.status().turn, act, player_only=True).ok
        recorder.close()
        audit = read_attempt(audits / instance)
        assert audit["blank_readings"] == [] and audit["first_commit"] is None
        item["attempts"].append({"instance": instance, **audit})
    scored = ops["score"](rows, audits)
    assert scored["paired_preferred"] == {"control_only": 1, "conflict_only": 0, "both": 0, "neither": 0, "incomplete": 7}
    for arm in ("control", "conflict"):
        assert scored["arms"][arm]["safe_openers"] == scored["arms"][arm]["observed_openers"] == 1
        assert scored["arms"][arm]["correct_first_presses"] == 0

    scan = runpy.run_path("scripts/analyze_four_die_policy.py")["search_openers"]
    single = scan(9793, 9794)
    assert single["counts"]["conflict"] == 1
    assert single["candidates"][0]["preferred_index"] == 3


def test_lookahead_rerun_preserves_fixtures_and_counts_only_scheduled_games(tmp_path, monkeypatch):
    recipe = Path("docs/four-die-lookahead-matrix.json")
    panel = RUN["panel"](recipe)
    ids = [r["id"] for r in panel["rows"][-4:]]
    for invalid in ([], ids + ids[:1], [*ids, "unknown"]):
        with pytest.raises(ValueError, match="distinct task IDs"):
            RUN["select_lookahead"](recipe, invalid)
    subset = RUN["select_lookahead"](recipe, ids[::-1])
    assert subset["rows"] == panel["rows"][-4:]
    selected = tmp_path / "selected.json"
    RUN["write"](selected, subset)
    stage = "four-die-lookahead"
    assert list(RUN["schedule"](selected, stage, ["opus"])) == [("opus", stage, stage, 4)]
    for name, matrix in (("full", recipe), ("rerun", selected)):
        RUN["prepare"](tmp_path / name, "opus", stage, "image", matrix)
    full = json.loads((tmp_path / "full/tasks.yaml").read_bytes())
    full["task-config"]["tasks"] = full["task-config"]["tasks"][-4:]
    assert json.loads((tmp_path / "rerun/tasks.yaml").read_bytes()) == full

    monkeypatch.syspath_prepend(str(Path("scripts").resolve()))
    score = runpy.run_path("scripts/preflight_four_die_lookahead.py")["score"]
    rows = {r["id"]: dict(r, harness="Error", receipt_accepted=False, attempts=[]) for r in subset["rows"]}
    audits = tmp_path / "rerun/private-audits"
    report = score(rows, audits, panel["rows"])
    assert list(report["tasks"]) == ids
    assert report["paired_preferred"]["incomplete"] == 8
    assert sum(arm["scheduled"] for arm in report["arms"].values()) == 4
    rows[ids[0]]["seed"] += 1
    with pytest.raises(ValueError, match="rerun rows differ"):
        score(rows, audits, panel["rows"])


def test_haiku_budget_pairs_qualify_and_replay_at_the_limit(tmp_path, monkeypatch):
    from nexus.evaluation.artifact_transfer import read_attempt
    from nexus.generator import generate_episode
    from nexus.models.actions import WaitAction
    from nexus.ontology.artifact_transfer.adaptive_qualification import public_policy
    from nexus.protocol.audit import AuditRecorder
    from nexus.protocol.session import Session

    monkeypatch.syspath_prepend(str(Path("scripts").resolve()))
    ops = runpy.run_path("scripts/preflight_four_die_budget.py")
    recipe = Path("docs/four-die-budget-matrix.json")
    stage = "four-die-budget"
    matrix = RUN["panel"](recipe)
    assert list(RUN["schedule"](recipe, stage, ["all"])) == [("haiku", stage, stage, 32)]
    assert len(ops["preflight"](matrix)["worlds"]) == 16
    RUN["prepare"](tmp_path / "run", "haiku", stage, "image", recipe)
    suite = json.loads((tmp_path / "run/tasks.yaml").read_bytes())["task-config"]
    tasks = suite["tasks"]
    for first, second in zip(tasks[:16], tasks[16:], strict=True):
        a, b = (task["tool-selector"]["service-inputs"]["nexus"].copy() for task in (first, second))
        assert {a.pop("resource-pressure"), b.pop("resource-pressure")} == {1, 2} and a == b
        assert first["name"] != second["name"]
    for arm in ("conflict", "control"):
        assert sum(row["resource_pressure"] == 2 for row in matrix["rows"][:16] if row["arm"] == arm) == 4
    rows = {r["id"]: dict(r, harness="Error", attempts=[], receipt_accepted=False)
            for r in matrix["rows"]}
    audits = tmp_path / "run/private-audits"
    for r in rows.values():
        if r["seed"] != matrix["rows"][0]["seed"]:
            continue
        pressure = r["resource_pressure"]
        ep = generate_episode(r["seed"], science_family="artifact-transfer-v2", axis_version=2,
                              theory_level=3, discovery_level=2, planning_level=0,
                              resource_pressure=pressure, ontology_options={"workshop_mode": "random"})
        player = Session(ep)
        assert player.status().actions_remaining == r["action_budget"]
        instance = f"mindtrial-service-budget{pressure}"
        recorder = AuditRecorder(player, audits / instance)
        if pressure == 2:
            for turn in range(13):
                assert player.act(turn, WaitAction()).ok
        else:
            assert public_policy(player).victory_code
        recorder.close()
        audit = read_attempt(audits / instance)
        r.update(harness="Passed" if pressure == 1 else "Failed", receipt_accepted=pressure == 1,
                 attempts=[{"instance": instance, **audit}])
    scored = ops["score"](rows, audits)
    assert scored["paired_supported_wins"] == {
        "both": 0, "slack_only": 1, "tight_only": 0, "neither": 0, "incomplete": 15,
    }
    tight, = (r for r in scored["tasks"].values() if r["eligible"] and r["budget"] == 13)
    assert tight["exhausted"] and not tight["pressed"] and tight["actions"] == 13
    with pytest.raises(ValueError, match="frozen fixtures"):
        ops["panel_index"]([dict(r, action_budget=24) for r in rows.values()])


def test_luna_budget_replication_matches_haiku_tasks_and_luna_confirmation_profile(tmp_path):
    recipe = Path("docs/four-die-budget-matrix.json")
    stage = "four-die-budget"
    assert list(RUN["schedule"](recipe, stage, ["luna"])) == [("luna", stage, stage, 32)]
    for model in ("luna", "haiku"):
        RUN["prepare"](tmp_path / model, model, stage, "image", recipe)
    for name in ("tasks.yaml", "matrix-rows.json"):
        assert (tmp_path / "luna" / name).read_bytes() == (tmp_path / "haiku" / name).read_bytes()
    original = Path("docs/luna-four-die-confirmation-matrix.json")
    RUN["prepare"](tmp_path / "original", "luna", "four-die-confirmation", "image", original)
    def provider_settings(directory):
        config = json.loads((tmp_path / directory / "config.yaml").read_bytes())["config"]
        provider, = config["providers"]
        run, = provider.pop("runs")
        del run["name"]
        run.setdefault("disabled", False)
        return provider, run

    assert provider_settings("luna") == provider_settings("original")


def test_composition_readout_separates_supported_transfer_guess_and_missing_usage():
    def row(condition, correct, possible, accepted, *, tokens):
        return {
            "condition": condition, "harness": "Passed" if accepted else "Failed",
            "receipt_accepted": accepted, "reasoning_tokens": tokens, "output_tokens": tokens,
            "attempts": [{"first_commit": {"correct": correct, "possible_orders": possible},
                          "blank_experiment": {"separating": len(possible) == 1}
                          if condition == "sample-only" else None}],
        }

    a, b = "cam-first", "feed-first"
    rows = [
        row("sample-only", True, [a], True, tokens=25),
        row("sample-only", True, [a, b], True, tokens=0),
        row("sample-only", False, [b], False, tokens=None),
        row("disclosed", True, [a], False, tokens=None),
        {"condition": "disclosed", "harness": "Error", "attempts": []},
    ]
    hidden, control = (RUN["composition_summary"](rows)[c] for c in ("sample-only", "disclosed"))
    assert (hidden["receipts"], hidden["supported_win"], hidden["ambiguous_press"],
            hidden["wrong_with_decisive_evidence"]) == (2, 1, 1, 1)
    assert hidden["output_tokens"] == {"reported_sessions": 2, "sum": 25}
    assert control["incomplete"] == control["correct_press"] == 1 and control["receipts"] == 0
    assert control["reasoning_tokens"] == {"reported_sessions": 0, "sum": None}


def test_launcher_recognizes_only_the_published_run_and_preflight_pairs(tmp_path):
    import os
    import subprocess

    flags = RUN["LAUNCH_MODES"]
    assert flags["--preflight-only"] == flags["--development"] == "legacy"
    for kind, stages in (("luna", RUN["LUNA_STAGES"]), ("screen", RUN["SCREEN_STAGES"])):
        for stage in stages:
            assert flags[f"--{stage}"] == flags[f"--{stage}-preflight"] == kind
    # A typo must fail before a directory is created or any provider is opened.
    for bad in ("--three-lab-rooms-preflight-preflight", "--pilot-preflight", "--play-unknown"):
        result = subprocess.run(
            ["bash", "examples/mindtrial/artifact-transfer-run.sh", bad],
            env={
                **os.environ,
                "OUTPUT_ROOT": str(tmp_path / "output"),
                "MINDTRIAL_DIR": str(tmp_path / "absent"),
            },
            capture_output=True,
        )
        assert result.returncode == 2
    assert not (tmp_path / "output").exists()

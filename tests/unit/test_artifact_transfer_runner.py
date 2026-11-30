"""Check the operator entry point, staged controls, model presets and audit joins."""

from collections import Counter
import json
from pathlib import Path
import runpy

import pytest

RUN = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")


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

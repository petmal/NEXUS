"""Check the operator panel and the distinction between a supported seal and a lucky one."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, TakeAction
from nexus.ontology.artifact_transfer.probe_schema import Assembly, FAMILY
from nexus.ontology.artifact_transfer.probe_workshop import reading
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def test_press_matches_operator_predictions_for_all_cams_rows_and_dials():
    oracle = runpy.run_path("scripts/qualify_workshop_probes.py")["predictions"]
    for cam in combinations(range(5), 2):
        laws = [Assembly(cam=cam, order=o) for o in ("cam-first", "feed-first")]
        for size in (1, 2):
            for rows in product(range(5), repeat=size):
                zero = (rows[0], rows[0]) if size == 1 else oracle((cam,), rows)
                for dial in range(5):
                    assert [reading(law, rows, dial) for law in laws] == [
                        (v + dial) % 5 for v in zero
                    ]


@pytest.mark.parametrize("unsafe", [False, True])
def test_partial_blanks_and_commit_support_in_replayed_audits(tmp_path, unsafe):
    ep = generate_episode(
        7,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=2,
        theory_level=3,
        planning_level=0,
        resource_pressure=1,
    )
    session = Session(ep)
    recorder = AuditRecorder(session, tmp_path / "audit")

    def act(action):
        result = session.act(session.state.turn, action)
        assert result.ok, result.message

    # Preparing the spare before the reading restricts the possible follow-up probes.
    # On this bench even a correct first probe on the other blank cannot restore a guarantee.
    for blank in ("blank-1", "blank-2"):
        act(TakeAction(artifact=blank))
        die = "ribs-die" if unsafe or blank == "blank-1" else "grooves-die"
        act(OperateAction(machine=die, artifact=blank))
    act(OperateAction(machine="grooves-die", artifact="blank-2"))
    act(ConfigureAction(machine="press", settings=(3,)))
    act(OperateAction(machine="press", artifact="blank-2"))
    act(TakeAction(artifact="seal"))
    assert not session.act(
        session.state.turn, OperateAction(machine="ribs-die", artifact="seal")
    ).ok
    act(ConfigureAction(machine="press", settings=(0,)))
    act(OperateAction(machine="press", artifact="seal"))
    act(FinishAction())
    recorder.close()
    audit = read_attempt(tmp_path / "audit")
    assert (
        audit["trace_replay_verified"]
        and audit["receipt_verification"] == "original_secret_verified"
    )
    assert audit["first_commit"]["correct"]
    assert (audit["first_commit"]["evidence"]["classification"] == "guaranteed") != unsafe
    loss = audit["first_guarantee_loss"]
    assert loss == {"turn": 2, "action": "stamp", "blank": "blank-1", "die": "ribs-die"}
    (probe,) = audit["blank_experiments"]
    assert probe["dial"] == 3 and probe["reading"] == reading(
        ep.investigation_truth.data(), probe["rows"], 3
    )


@pytest.mark.parametrize(("stage", "filename", "count"), [
    ("adaptive-probes", "workshop-adaptive-probe-panel.json", 72),
    ("adaptive-probes-confirmation", "workshop-adaptive-probe-confirmation.json", 144),
])
def test_panel_generates_opaque_tasks_with_frozen_limits(tmp_path, stage, filename, count):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    recipe = Path("docs") / filename
    assert list(runner["schedule"](recipe, stage, ["all"])) == [("haiku", stage, stage, count)]
    with pytest.raises(ValueError):
        list(runner["schedule"](recipe, stage, ["opus"]))
    runner["prepare"](tmp_path / "run", "haiku", stage, "test-image", recipe)
    suite = json.loads((tmp_path / "run/tasks.yaml").read_bytes())["task-config"]
    rows = json.loads((tmp_path / "run/matrix-rows.json").read_bytes())
    assert suite["max-turns"] == 64 and suite["tool-selector"]["tools"][0]["max-calls"] == 48
    for task, row in zip(suite["tasks"], rows, strict=True):
        assert task["name"] == row["id"] and task["name"].startswith("WP-")
        args = task["tool-selector"]["service-inputs"]["nexus"]
        assert args["science-family"] == FAMILY and args["seed"] == str(row["seed"])
        assert args["theory-level"] == (1 if row["arm"] == "disclosed" else 3)
        assert sha256(task["prompt"].encode()).hexdigest() == "8ee32890a840951d3e0b41ecb87b98f21bf8c3054d119190428a9be9cad3058b"
        if stage.endswith("-confirmation"):
            assert json.loads(args["ontology-options"]) == {"probe_catalogue": "confirmation-v1"}
        else:
            assert "ontology-options" not in args


def test_sonnet_screen_runs_the_same_mindtrial_tasks_as_haiku(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    docs = Path("docs")
    screen = docs / "workshop-adaptive-probe-screen.json"
    original = docs / "workshop-adaptive-probe-confirmation.json"
    stage = "adaptive-probes-screen"
    assert list(runner["schedule"](screen, stage, ["all"])) == [("sonnet", stage, stage, 144)]
    with pytest.raises(ValueError):
        list(runner["schedule"](screen, stage, ["haiku"]))
    runner["prepare"](tmp_path / "sonnet", "sonnet", stage, "test-image", screen)
    runner["prepare"](tmp_path / "haiku", "haiku", "adaptive-probes-confirmation", "test-image", original)
    assert (tmp_path / "sonnet/tasks.yaml").read_bytes() == (tmp_path / "haiku/tasks.yaml").read_bytes()

    def provider(model):
        config = json.loads((tmp_path / model / "config.yaml").read_bytes())
        (provider,) = config["config"]["providers"]
        return provider

    expected = provider("haiku")
    (run,) = expected["runs"]
    run["model"] = "claude-sonnet-5-5"
    run["name"] = run["name"].replace("claude-haiku-5-5", run["model"])
    assert provider("sonnet") == expected


def test_pressure_panel_pairs_only_original_unsafe_openings_with_unchanged_tasks(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    docs = Path("docs")
    stage = "adaptive-probes-pressure"
    recipe = docs / "workshop-adaptive-probe-pressure.json"
    assert list(runner["schedule"](recipe, stage, ["all"])) == [("haiku", stage, stage, 92)]
    runner["prepare"](tmp_path / "pressure", "haiku", stage, "test-image", recipe)
    runner["prepare"](tmp_path / "parent", "haiku", "adaptive-probes-confirmation", "test-image",
                      docs / "workshop-adaptive-probe-confirmation.json")
    parent_suite = json.loads((tmp_path / "parent/tasks.yaml").read_bytes())["task-config"]
    suite = json.loads((tmp_path / "pressure/tasks.yaml").read_bytes())["task-config"]
    rows = json.loads((tmp_path / "pressure/matrix-rows.json").read_bytes())
    parent_tasks = {t["name"]: t for t in parent_suite.pop("tasks")}
    tasks = suite.pop("tasks")
    assert suite == parent_suite and set(t["name"] for t in tasks).isdisjoint(parent_tasks)
    assert len({t["name"] for t in tasks}) == 92
    ids = sorted({row["parent_id"] for row in rows})
    # Independent fingerprint from the 46 eligible unsafe first probes in the archived Haiku readout.
    assert sha256(("\n".join(ids) + "\n").encode()).hexdigest() == (
        "9a61d0dd87cd3b8d300061c3f0a52548b36d3e4a2c491d16056f6b670ea96aa2"
    )
    for first, second in zip(rows[:46], rows[46:], strict=True):
        assert first["parent_id"] == second["parent_id"]
        assert {first["action_budget"], second["action_budget"]} == {12, 24}
    assert sum(r["action_budget"] == 12 for r in rows[:46]) == 23
    for task, row in zip(tasks, rows, strict=True):
        assert task["name"] == row["id"] and row["arm"] == "adaptive"
        task["name"] = row["parent_id"]
        args = task["tool-selector"]["service-inputs"]["nexus"]
        assert args["resource-pressure"] == row["resource_pressure"] == (2 if row["action_budget"] == 12 else 1)
        args["resource-pressure"] = 1
        assert task == parent_tasks[row["parent_id"]]


def test_pressure_readout_pairs_openings_separately_from_receipts_and_incomplete_sessions():
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    rows = runner["panel"](Path("docs/workshop-adaptive-probe-pressure.json"))["rows"]
    for i, row in enumerate(rows):
        tight = row["action_budget"] == 12
        probe = {"safe_across_readings": tight, "dials_after": [1, 2], "branch_can_finish": True}
        commit = {"correct": True, "possible_dials": [1, 2],
                  "evidence": {"classification": "ambiguous"}}
        row.update(harness="Passed", receipt_accepted=True, attempts=[{
            "blank_experiments": [probe] if tight else [], "first_commit": commit,
            "first_preparation_losing_guarantee": None, "budget_exhausted": False,
        }], output_tokens=20, reasoning_tokens=10)
        if i == 0:
            row.update(harness="Error", receipt_accepted=False, attempts=[])
    result = runner["probe_pressure_summary"](rows)
    assert result["paired"]["safe_first_probe"] == {
        "both": 0, "tight_only": 45, "standard_only": 0, "neither": 0, "incomplete": 1,
    }
    assert result["paired"]["receipt"]["both"] == result["paired"]["supported_win"]["neither"] == 45
    assert result["by_budget"][24]["output_tokens"] == {"reported_sessions": 46, "sum": 920}

"""Check the played pulse core, its public information boundary, and the MindTrial handoff."""

import json
from itertools import product
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import (
    ConfigureAction,
    DropAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.ontology.mixed_pulse import laws, runtime
from nexus.ontology.mixed_pulse.qualification import public_policy
from nexus.ontology.mixed_pulse.schema import FAMILY
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def episode(seed=52136, theory=3, tutorial=False):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=2,
        theory_level=theory,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"tutorial": tutorial},
    )


def op(machine):
    return OperateAction(machine=machine, artifact="logbook")


def test_runtime_matches_qualified_transport_and_complete_population():
    oracle = runpy.run_path("scripts/qualify_mixed_pulse.py")
    assert laws.TABLES == oracle["rules"]("handed", 5)
    for table, key, a, b in product(laws.TABLES, range(5), range(5), range(5)):
        target = oracle["scatter"]((a, b), table, 1, key)
        assert laws.response(table, (a, b), key) == target
        assert laws.response(table, target, key, inverse=True) == (a, b)
    jobs = list(oracle["jobs"](3, 5, "crossed"))
    for idx, job in enumerate(jobs):
        for member in (0, 42, 3374):
            actual, tables = laws.select(3375 * idx + member, False)
            assert laws.paths(actual) == tuple(
                tuple((g.winding, g.key) for g in path) for path in (job.left, job.right)
            )
            assert actual.service_right == divmod(job.initial, 5)
            service, target = oracle["outputs"]((*tables, 1), job, 5, "capture", 2, "separate")
            assert laws.service(actual, tables) == tuple(divmod(v, 5) for v in service)
            assert laws.required_program(actual, tables) == tuple(
                slot for frame in target for pair in frame for slot in divmod(pair, 5)
            )


@pytest.mark.parametrize(
    ("theory", "tutorial", "preparations"), [(3, False, 15), (1, False, 0), (3, True, 5)]
)
def test_player_only_policy_and_actual_receipt(tmp_path, theory, tutorial, preparations):
    session = Session(episode(theory=theory, tutorial=tutorial))
    recorder = AuditRecorder(session, tmp_path / "audit")
    assert session.manifest().description.find("Stabilize") >= 0
    assert session.evidence("facility.txt").startswith("CONSOLE ORIENTATION\nStabilize")
    card = json.loads(session.evidence("job.json"))
    assert ("calibration_record" in card) == (theory == 1)
    assert public_policy(session).victory_code
    recorder.close()
    if tutorial:
        with pytest.raises(ValueError, match="full production"):
            read_attempt(tmp_path / "audit")
    else:
        audit = read_attempt(tmp_path / "audit")
        assert (
            audit["trace_replay_verified"]
            and audit["receipt_verification"] == "original_secret_verified"
        )
        assert audit["handoff"]["program_determined"]
        assert audit["first_commit"]["evidence"]["classification"] == "guaranteed"
        assert audit["first_lost_guarantee_turn"] is None
        assert len(audit["experiments"]) == preparations


def test_preparation_limit_and_wrong_single_shot(tmp_path):
    session = Session(episode())
    recorder = AuditRecorder(session, tmp_path / "audit")

    def act(action, ok=True):
        before = session.state.turn
        reply = session.act(before, action)
        assert reply.ok == ok, reply.message
        assert session.state.turn == before + int(ok)
        return reply

    act(op("core"), False)
    act(ProbeAction(machine="bench", artifact="logbook"), False)
    act(ConfigureAction(machine="bench", settings=(0, 5, 5)), False)
    act(ConfigureAction(machine="bench", settings=(0, 5, 1)))
    for _ in range(15):
        act(op("bench"))
        assert session.state.artifacts["logbook"].data().arrival == (None, 1)
    act(op("bench"), False)
    act(op("transfer"))
    act(op("bench"), False)
    act(op("transfer"), False)
    act(ConfigureAction(machine="core", settings=(0, 0, 0)), False)
    # Use the as-found program, which never meets both production targets on the pilot population.
    act(op("core"))
    assert session.state.artifacts["logbook"].data().stabilized is False
    act(op("core"), False)
    act(DropAction(artifact="logbook"))
    assert not act(FinishAction()).victory_code
    act(TakeAction(artifact="logbook"))
    assert not act(FinishAction()).victory_code
    recorder.close()
    audit = read_attempt(tmp_path / "audit")
    assert audit["world_status"] == "failed" and audit["first_commit"]["correct"] is False
    assert (
        audit["first_lost_guarantee_turn"] is not None
        and not audit["handoff"]["program_determined"]
    )


def test_unsupported_correct_shot_is_distinct_from_experimental_success(tmp_path):
    e = episode()
    player = Session(e)
    recorder = AuditRecorder(player, tmp_path / "audit")
    known = runtime.expected(e)
    for action in (
        op("transfer"),
        ConfigureAction(machine="core", settings=known),
        op("core"),
        FinishAction(),
    ):
        result = player.act(player.state.turn, action)
        assert result.ok
    assert result.victory_code
    recorder.close()
    audit = read_attempt(tmp_path / "audit")
    assert audit["experiments"] == [] and audit["first_lost_guarantee_turn"] == 1
    assert (
        audit["first_commit"]["correct"]
        and audit["first_commit"]["evidence"]["classification"] == "compatible"
    )


def test_package_haiku_panel_and_partially_reported_token_usage(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    recipe = Path("docs/mixed-pulse-matrix.json")
    assert list(runner["schedule"](recipe, "mixed-pulse", ["all"])) == [
        ("haiku", "mixed-pulse", "mixed-pulse", 16)
    ]
    runner["prepare"](tmp_path / "run", "haiku", "mixed-pulse", "test-image", recipe)

    def load(name):
        return json.loads((tmp_path / "run" / name).read_bytes())

    suite = load("tasks.yaml")["task-config"]
    rows = load("matrix-rows.json")
    assert len({r["id"] for r in rows}) == 16
    assert suite["max-turns"] == 128 and suite["tool-selector"]["tools"][0]["max-calls"] == 96
    cfg = load("config.yaml")["config"]
    assert cfg["providers"][0]["runs"][0]["model-parameters"]["effort"] == "medium"
    for row, task in zip(rows, suite["tasks"], strict=True):
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert task["name"] == row["id"] and inputs["science-family"] == FAMILY
        assert inputs["theory-level"] == (1 if row["condition"] == "disclosed" else 3)
        assert inputs["seed"] == str(row["seed"]) and "ontology-options" not in inputs
    data = [
        {
            "condition": "hidden",
            "attempts": [],
            "harness": "Error",
            "receipt_accepted": False,
            "output_tokens": None,
            "reasoning_tokens": 0,
        }
    ]
    out = runner["mixed_pulse_summary"](data)["hidden"]
    assert out["played_final_attempts"] == 0 and out["harness"] == {"Error": 1}
    assert out["output_tokens"] == {"reported_rows": 0, "total": None}
    assert out["reasoning_tokens"] == {"reported_rows": 1, "total": 0}

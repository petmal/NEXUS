"""Contracts exercised through the same public clocks, instruments and receipts as a player."""

import io
import json
from pathlib import Path
import runpy
import subprocess
import sys

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
import pytest
from pydantic import ValidationError

from nexus.arithmetic import calculate
from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import (
    ACTION_ADAPTER,
    ConfigureAction,
    FIRING_CLOCK,
    FinishAction,
    action_contract,
)
from nexus.ontology.three_lab import guide, runtime
from nexus.ontology.three_lab.installation import catalogue, select
from nexus.ontology.three_lab.qualification import public_policy
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.http import create_single_session_app
from nexus.protocol.session import Session
from nexus.protocol.stdio import run_jsonl

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "docs/three-lab-passage-pilot-matrix.json"


def episode(seed=40, theory=3):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=2,
        theory_level=theory,
        planning_level=0,
        resource_pressure=1,
    )


def test_hidden_and_disclosed_materials_and_device_help():
    assert len(catalogue()) == len(set(catalogue())) == 111
    ep = episode()
    hidden = public_inputs(ep)
    assert hidden == public_inputs(episode(34))
    disclosed = public_inputs(episode(theory=1))
    assert hidden[0] == disclosed[0] and hidden[2:] == disclosed[2:]
    assert hidden[1].pop("calibration.txt") == guide.HIDDEN
    assert disclosed[1].pop("calibration.txt") == guide.calibration(select(40)[1])
    assert hidden[1] == disclosed[1]
    assert hidden[0]["description"].startswith("Stabilize the core")
    assert hidden[1]["facility.txt"].startswith("YOUR JOB")
    devices = hidden[0]["action_contract"]["apparatus"]["devices"]
    for name, device in devices.items():
        assert f"operate {name} logbook" in hidden[1]["controls.txt"]
        if device["settings"]:
            args = device["examples"][0]["action"]["settings"]
            assert not list(Draft202012Validator(device["settings"]["schema"]).iter_errors(args))
            guide.validate(name, args)


def test_reference_receipt_and_evidence_survive_audit(tmp_path):
    session = Session(episode())
    audit = AuditRecorder(session, tmp_path / "audit")
    assert public_policy(session).victory_code
    audit.close()
    result = read_attempt(tmp_path / "audit")
    assert (
        result["world_status"] == "won"
        and result["receipt_verification"] == "original_secret_verified"
    )
    assert result["handoff"]["common_schedules"] > 0
    assert result["first_commit"]["evidence"]["classification"] == "guaranteed"
    assert result["trace_replay_verified"] and result["public_capture_complete"]


def test_absolute_ticks_and_legacy_limits_across_action_transports():
    ep = episode(theory=1)
    action = ConfigureAction(machine=FIRING_CLOCK, settings=(14, 22))
    for value in ([1, "22"], [-1, 22], [True, 22]):
        with pytest.raises(ValidationError):
            ConfigureAction(machine=FIRING_CLOCK, settings=value)
    legacy = {"type": "configure", "machine": "press", "settings": [22]}
    with pytest.raises(ValidationError):
        ACTION_ADAPTER.validate_python(legacy)
    for extended in (False, True):
        validator = Draft202012Validator(
            action_contract(scientific=True, firing_clock=extended)["schema"]
        )
        assert validator.is_valid(action.model_dump(mode="json")) is extended
        assert not validator.is_valid(legacy)
    actions = [a.model_dump(mode="json") for a in runtime.commit(action.settings)]
    client = TestClient(create_single_session_app(ep))
    replies = [
        client.post("/action", json={"expected_turn": i, "action": a}).json()
        for i, a in enumerate(actions)
    ]
    assert all(r["ok"] for r in replies) and replies[-1]["victory_code"]
    run = io.StringIO()
    run_jsonl(
        ep,
        io.StringIO(
            "".join(json.dumps({"operation": "action", "action": a}) + "\n" for a in actions)
        ),
        run,
    )
    assert (
        json.loads(run.getvalue().splitlines()[-1])["victory_code"] == replies[-1]["victory_code"]
    )


def test_phase_boundaries_ring_preparation_and_failed_firing():
    player = Session(episode())

    def act(a):
        return player.act(player.status().turn, a, player_only=True)

    def set_device(name, values):
        return act(ConfigureAction(machine=name, settings=values))

    def use(name):
        return act(runtime.operate(name))

    assert not use(FIRING_CLOCK).ok
    assert set_device("ring-lab", (1, 0, 0, 0, 3, 1, 0, 1)).ok
    assert not use("ring-lab").ok
    assert set_device("ring-lab", (1, 0, 0, 0, 3, 1, 0, 0)).ok and use("ring-lab").ok
    assert not set_device("capture-lab", (3, 2, 1, 1)).ok
    assert set_device("capture-lab", (1, 2, 1, 3)).ok and use("capture-lab").ok
    assert set_device("ring-lab", (0, 1, 0, 0, 1, 0, 0, 1)).ok and not use("ring-lab").ok
    assert set_device("ring-lab", (1, 0, 0, 0, 1, 0, 0, 1)).ok and use("ring-lab").ok
    assert not use("ring-lab").ok
    assert use("transfer").ok and not use("orbit-lab").ok
    assert not set_device(FIRING_CLOCK, (9, 9)).ok and not set_device(FIRING_CLOCK, (9, 42)).ok
    assert not use(FIRING_CLOCK).ok
    for clocks in ((9, 41), (0, 1)):
        assert set_device(FIRING_CLOCK, clocks).ok
    assert use(FIRING_CLOCK).ok and not use(FIRING_CLOCK).ok
    book = player.state.artifacts["logbook"].data()
    assert (
        len(book.readings) == 3
        and not book.shot.positive_captured
        and book.shot.negative_captured is None
    )
    finish = act(FinishAction())
    assert (
        finish.ok and not finish.victory_code and player.state.terminal_status.value == "failed"
    )


def test_terminal_sample_and_calculator_from_player_records(tmp_path):
    from typer.testing import CliRunner
    from nexus.cli import app
    from nexus.io import save_episode

    game = tmp_path / "sample"
    save_episode(episode(theory=1), game)
    result = CliRunner().invoke(
        app,
        ["play", str(game / "private.json")],
        input="\n".join(
            (
                "evidence facility.txt",
                "help capture-lab",
                "help firing-clock",
                "calc half=1/2; half+3/2",
                "operate transfer logbook",
                "configure firing-clock 14 22",
                "operate firing-clock logbook",
                "finish",
                "",
            )
        ),
    )
    assert result.exit_code == 0, result.exception
    for text in (
        "YOUR JOB",
        "Locked until transfer",
        "Closed after transfer",
        "Negative inlet passage",
        "Victory receipt: NX-",
        '"result": "2"',
    ):
        assert text in result.stdout
    assert "Phase: 0" not in result.stdout
    assert calculate("v=4/5; floor(4/v)")["result"] == "5"
    with pytest.raises(ValueError):
        calculate("v+1")


def test_matched_runner_and_accounting(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    assert list(host["schedule"](RECIPE, "three-lab", ["all"])) == [
        ("haiku", "three-lab", "three-lab", 16)
    ]
    panel = host["panel"](RECIPE)
    out = tmp_path / "panel"
    host["prepare"](out, "haiku", "three-lab", "local-image", RECIPE)
    suite = json.loads((out / "tasks.yaml").read_bytes())["task-config"]
    cfg = json.loads((out / "config.yaml").read_bytes())["config"]
    assert {t["name"] for t in cfg["tools"]} == {"nexus", "calculator"}
    assert len({t["prompt"] for t in suite["tasks"]}) == 1
    for row, task in zip(panel["rows"], suite["tasks"], strict=True):
        data = task["tool-selector"]["service-inputs"]["nexus"]
        assert row["id"] == task["name"] and data["seed"] == str(row["seed"])
        assert data["theory-level"] == (3 if row["condition"] == "hidden" else 1)
        assert str(row["seed"]) not in task["prompt"] and "ontology-options" not in data
    assert len({r["seed"] for r in panel["rows"]}) == 8
    data = dict(
        seed=40,
        condition="hidden",
        pickup="later-required",
        receipt_accepted=False,
        harness="Error",
        attempts=[],
        output_tokens=8,
        reasoning_tokens=None,
    )
    stats = host["PASSAGES"]["summary"]([data])
    assert stats["arms"]["hidden"]["completed"] == 0 and stats["paired_accepted_receipts"] == {
        "incomplete": 1
    }
    assert stats["arms"]["hidden"]["output_tokens"]["total"] == 8
    assert stats["arms"]["hidden"]["reasoning_tokens"]["total"] is None
    request = tmp_path / "arithmetic.json"
    request.write_text('{"expression":"a=3/7; 2*a"}')
    command = subprocess.run(
        [str(Path(sys.executable).with_name("nexus")), "calculate", "--request-file", str(request)],
        capture_output=True,
        check=True,
        text=True,
    )
    assert json.loads(command.stdout)["result"] == "6/7"

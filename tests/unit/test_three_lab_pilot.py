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
    WaitAction,
    action_contract,
)
from nexus.ontology.three_lab import guide, runtime
from nexus.ontology.three_lab.installation import catalogue, select
from nexus.ontology.three_lab.qualification import Posterior, public_policy, qualify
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
        ontology_options={"briefing_version": 1},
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
            guide.validate(name, args, 1)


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
    assert finish.ok and not finish.victory_code and player.state.terminal_status.value == "failed"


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
        assert str(row["seed"]) not in task["prompt"] and json.loads(data["ontology-options"]) == {
            "briefing_version": 1
        }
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
    stats = host["passages"]()["summary"]([data])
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


def smoke_episode(t, d, seed=583, **options):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=d,
        theory_level=t,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"briefing_version": 6, **options},
    )


@pytest.mark.parametrize("version", [2, 3, 4, 5, 6])
def test_open_work_order_track_geometry_before_and_after_handoff(version):
    player = Session(smoke_episode(3, 1, 34, briefing_version=version))
    for phase in ("labs", "core"):
        if phase == "core":
            assert player.act(0, runtime.operate("transfer"), player_only=True).ok
        job = json.loads(player.evidence("job.json"))
        assert job["occupied_slots_from_source"] == [1] and job["segment_length"] == 1
        if version >= 3:
            assert job["track_length"] == 5
            brief = player.evidence("facility.txt")
            assert "half a turn apart on the same circular path" in brief
            assert "first return opens one full turn later" in brief
        else:
            assert "track_length" not in job


def test_sealed_job_changes_all_public_transports_only_after_transfer(tmp_path):
    ep = smoke_episode(2, 2)
    clients = TestClient(create_single_session_app(ep))
    initial = clients.get("/manifest").json()
    assert clients.get("/evidence/job.json").status_code == 404
    assert clients.get("/evidence/timing.txt").status_code == 404
    assert "exit speed =" in clients.get("/evidence/calibration.txt").text
    assert "Installed constants" not in clients.get("/evidence/calibration.txt").text
    view = clients.get("/observe").json()
    assert "firing-clock" not in json.dumps([initial, view])
    assert all(
        clients.get("/evidence/" + name).status_code == 200 for name in initial["evidence_files"]
    )
    assert not clients.post(
        "/action",
        json={
            "expected_turn": 0,
            "action": {"type": "configure", "machine": "firing-clock", "settings": [14, 22]},
        },
    ).json()["ok"]
    op = runtime.operate("transfer").model_dump(mode="json")
    assert clients.post("/action", json={"expected_turn": 0, "action": op}).json()["ok"]
    assert "job.json" in clients.get("/manifest").json()["evidence_files"]
    brief = clients.get("/evidence/facility.txt").text
    assert "YOUR CORE TASK" in brief and "half a turn apart on the same circular path" in brief
    job = clients.get("/evidence/job.json").json()
    assert job["occupied_slots_from_source"] == [1, 3]
    assert job["track_length"] == 5 * job["segment_length"] == 10
    assert not clients.post(
        "/action", json={"expected_turn": 1, "action": runtime.operate("ring-lab").model_dump()}
    ).json()["ok"]

    out = io.StringIO()
    ops = [
        {"operation": "manifest"},
        {"operation": "action", "action": op},
        {"operation": "manifest"},
        {"operation": "evidence", "filename": "job.json"},
    ]
    run_jsonl(ep, io.StringIO("".join(json.dumps(o) + "\n" for o in ops)), out)
    initial_view, *replies = [json.loads(line) for line in out.getvalue().splitlines()]
    assert initial_view["observation"] == view
    assert replies[0] == initial and replies[2] == clients.get("/manifest").json()
    assert json.loads(replies[3]["content"]) == clients.get("/evidence/job.json").json()

    hidden = Session(smoke_episode(3, 2))
    recorder = AuditRecorder(hidden, tmp_path / "sealed-audit")
    assert public_policy(hidden).victory_code
    recorder.close()
    audit = read_attempt(tmp_path / "sealed-audit")
    assert (audit["theory_level"], audit["discovery_level"], audit["briefing_version"]) == (3, 2, 6)
    assert audit["receipt_verification"] == "original_secret_verified"
    assert (
        audit["handoff"]["worlds_before_reveal"] == len(catalogue(multi_charge=True))
        and audit["handoff"]["remaining_worlds"] == 1
    )
    assert (
        len(audit["experiments"]) == 4
        and audit["first_commit"]["evidence"]["classification"] == "guaranteed"
    )


@pytest.mark.parametrize(("seed", "elapsed"), [(1776, "1"), (1777, "4/3")])
def test_capture_count_is_controllable_and_recorded(seed, elapsed):
    client = TestClient(create_single_session_app(smoke_episode(3, 2, seed)))
    device = client.get("/manifest").json()["action_contract"]["apparatus"]["devices"][
        "capture-lab"
    ]
    assert device["settings"]["order"][-1] == "packet_count"
    assert "packet_count" in client.get("/evidence/controls.txt").text
    assert "packet_count" not in client.get("/evidence/calibration.txt").text
    validate = Draft202012Validator(device["settings"]["schema"]).is_valid
    example = device["examples"][0]["action"]["settings"]
    assert validate(example) and len(example) == 5

    def configure(turn, values):
        return client.post(
            "/action",
            json={
                "expected_turn": turn,
                "action": {"type": "configure", "machine": "capture-lab", "settings": values},
            },
        ).json()

    # Marker speed 1, packet speed 1, detector distance 2.
    for values in ([1, 1, 1, 2], [1, 1, 1, 2, 0], [1, 1, 1, 2, 4]):
        assert not validate(values) and not configure(0, values)["ok"]
    for turn, count in ((0, 1), (2, 2), (4, 3)):
        values = [1, 1, 1, 2, count]
        assert validate(values) and configure(turn, values)["ok"]
        use = client.post(
            "/action",
            json={"expected_turn": turn + 1, "action": runtime.operate("capture-lab").model_dump()},
        ).json()
        book = next(
            e["details"]["result"]["payload"] for e in use["events"] if "result" in e["details"]
        )
        assert [r["settings"][-1] for r in book["readings"]] == list(range(1, count + 1))
        assert all(r["elapsed_ticks"] == elapsed for r in book["readings"])

    old = Session(smoke_episode(3, 1, seed, briefing_version=3))
    assert "packet_count" not in old.evidence("controls.txt")
    assert "half a circumference minus x" in old.evidence("timing.txt")
    config = ConfigureAction(machine="capture-lab", settings=(1, 1, 1, 2))
    assert not old.act(0, config.model_copy(update={"settings": (*config.settings, 2)})).ok
    assert old.act(0, config).ok and old.act(1, runtime.operate("capture-lab")).ok


@pytest.mark.parametrize("count", [2, 3])
def test_multi_charge_period_reveal_and_reference_replay(count):
    cards = catalogue(multi_charge=True)
    index = next(i for i, j in enumerate(cards) if j.positive_count == count)
    for variant in (0, 2):
        seed = 16 * index + variant
        for discovery in (1, 2):
            ep = smoke_episode(3, discovery, seed, briefing_version=5)
            player = Session(ep)
            prior = runtime.belief(ep.public.investigation)
            if discovery == 2:
                assert "job.json" not in player.manifest().evidence_files
                assert prior.counts()[0] == len(cards) * 16
                assert player.act(0, runtime.operate("transfer")).ok
                prior.observe(runtime.measurement(player.trace[-1]))
            card = json.loads(player.evidence("job.json"))
            assert card["initial_positive_count"] == count
            assert guide.job_from_card(card) == select(seed, multi_charge=True)[0]
            assert len(prior.worlds) == 8 and {w.orbit for w in prior.worlds} == {variant // 2}
            timing = player.evidence("timing.txt")
            assert "No marker has passed through a core coil or been captured" in timing
            assert "orbit diameter stay fixed" in timing and "back edge misses" in timing
            assert "minus x" not in timing and "(3/2)/u" not in timing
            assert qualify(ep).passed
    assert Posterior(None).counts()[0] == 111 * 16


@pytest.mark.parametrize("discovery", [1, 2])
@pytest.mark.parametrize("seed", [1797, 1819])
def test_starting_period_requires_evidence_in_briefing_six(discovery, seed):
    # Flip only the orbit law. The two installations require different decisions.
    games = [smoke_episode(3, discovery, s) for s in (seed, seed ^ 2)]
    assert public_inputs(games[0]) == public_inputs(games[1])
    cards = []
    for game in games:
        player = Session(game)
        belief = runtime.belief(game.public.investigation)
        if discovery == 2:
            assert player.act(0, runtime.operate("transfer")).ok
            belief.observe(runtime.measurement(player.trace[-1]))
        files = {f: player.evidence(f) for f in player.manifest().evidence_files}
        assert "starting_period_ticks" not in str(files) and "core_job" not in str(files)
        assert "The packets start in a steady orbit" in files["timing.txt"]
        assert "No marker has passed through a core coil" in files["timing.txt"]
        cards.append(files)
        assert guide.job_from_card(json.loads(files["job.json"])) == belief.job
        assert len(belief.worlds) == 16 and not belief.common_decisions()
        assert qualify(game).passed
    assert cards[0] == cards[1]
    assert runtime.expected(games[0]) != runtime.expected(games[1])


def test_only_measurements_in_player_logbook_and_live_outcome_only_after_firing():
    game = smoke_episode(3, 2, 1797)
    # A sealed player gets the original directions with no new experiment hints.
    old = Session(smoke_episode(3, 2, 1797, briefing_version=5))
    current = Session(game)
    assert current.manifest().action_contract["reference"] == old.manifest().action_contract["reference"]
    for name in old.manifest().evidence_files:
        assert current.evidence(name) == old.evidence(name)
    assert set(old.observe().carried_artifacts[0].payload) == {
        "phase", "priming_shot", "readings", "shot"
    }
    fresh = (1, 0, 0, 0, 2, 1, 0, 0)
    follower = (1, 0, 0, 0, 2, 1, 0, 1)
    sequence = []
    for machine, settings in (
        ("ring-lab", fresh), ("orbit-lab", (2, 2, 2, 1)), ("ring-lab", follower)
    ):
        sequence.extend((ConfigureAction(machine=machine, settings=settings), runtime.operate(machine)))
    sequence.extend(runtime.physical_plan(game))
    ops = [{"operation": "action", "action": a.model_dump(mode="json")} for a in sequence]
    out = io.StringIO()
    run_jsonl(game, io.StringIO("".join(json.dumps(o) + "\n" for o in ops)), out)
    first, *replies = map(json.loads, out.getvalue().splitlines())
    with TestClient(create_single_session_app(game)) as client:
        initial = client.get("/observe").json()
        assert first["observation"] == initial
        assert initial["carried_artifacts"][0]["payload"] == {"readings": []}
        assert client.get("/evidence/run.json").status_code == 404
        for turn, (op, reply) in enumerate(zip(ops, replies, strict=True)):
            action = op["action"]
            body = {"expected_turn": turn, "action": action}
            http = client.post("/action", json=body).json()
            assert http["ok"] and http["events"] == reply["events"]
            assert http["observation"] == reply["observation"]
            book = http["observation"]["carried_artifacts"][0]["payload"]
            assert set(book) == {"readings"}
            assert len(book["readings"]) == min((turn + 1) // 2, 3)
            if action["type"] != "operate":
                continue
            details = http["events"][0]["details"]
            assert details["result"]["payload"] == book
            if action["machine"] == FIRING_CLOCK:
                result = client.get("/evidence/run.json").json()
                assert details["outcome"] == result and result["negative_captured"]
            else:
                assert "outcome" not in details
                assert "run.json" not in client.get("/manifest").json()["evidence_files"]
        first, orbit, follow = book["readings"]
        assert set(first) == set(orbit) == {"instrument", "settings", "elapsed_ticks"}
        assert follow["preparation"] == first["settings"] == list(fresh)
        assert follow["settings"] == list(follower)
        assert http["victory_code"]


def test_opus_smoke_has_one_session_per_cell_and_zero_retries(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    recipe = ROOT / "docs/three-lab-opus-smoke-matrix.json"
    stage = "three-lab-opus-smoke"
    assert list(host["schedule"](recipe, stage, ["all"])) == [("opus", stage, stage, 5)]
    out = tmp_path / "smoke"
    host["prepare"](out, "opus", stage, "test-image", recipe)
    cfg = json.loads((out / "config.yaml").read_text())["config"]
    (provider,) = cfg["providers"]
    (run,) = provider["runs"]
    assert run["model"] == "claude-opus-5-5" and run["model-parameters"]["effort"] == "medium"
    assert provider["retry-policy"]["max-retry-attempts"] == 0
    suite = json.loads((out / "tasks.yaml").read_text())["task-config"]
    cells = []
    for task in suite["tasks"]:
        inp = task["tool-selector"]["service-inputs"]["nexus"]
        assert inp["seed"] == "583" and json.loads(inp["ontology-options"]) == {
            "briefing_version": 2
        }
        cells.append((inp["theory-level"], inp["discovery-level"]))
    assert cells == [(1, 1), (2, 1), (2, 2), (3, 1), (3, 2)]
    assert len({task["prompt"] for task in suite["tasks"]}) == 1
    assert "firing-clock" not in json.dumps([cfg["tools"], suite["tasks"][0]["prompt"]])
    assert len({task["name"] for task in suite["tasks"]}) == 5


def test_sealed_briefing_and_last_possible_transfer():
    game = smoke_episode(3, 2, 1797)
    assert public_inputs(game) == public_inputs(smoke_episode(3, 2, 1819))
    player = Session(game)
    assert "at least three actions after transfer" in player.evidence("facility.txt")
    for turn in range(20):
        assert player.act(turn, WaitAction()).ok
    transfer, configure, fire, finish = runtime.physical_plan(game)
    for turn, action in enumerate((transfer, configure, fire), start=20):
        assert player.act(turn, action).ok
    contract = player.manifest().action_contract
    assert not contract["apparatus"]["devices"]
    assert {"configure", "operate"}.isdisjoint(row["type"] for row in contract["reference"])
    assert "cannot fire again" in player.evidence("facility.txt")
    assert player.act(23, finish).victory_code


@pytest.mark.parametrize("discovery", [1, 2])
def test_briefing_six_schema_matches_actions_and_terminal_completions(discovery):
    from nexus.models.actions import ProbeAction
    from nexus.render.commands import candidates

    game = smoke_episode(3, discovery, 1819)
    session = Session(game)
    transfer, configure, fire, finish = runtime.physical_plan(game)
    for phase, actions, devices in (
        ("labs", [transfer], ["capture-lab", "orbit-lab", "ring-lab", "transfer"]),
        ("core", [configure, fire], ["firing-clock"]),
        ("fired", [finish], []),
    ):
        contract = session.manifest().action_contract
        schema = contract["schema"]
        verbs = {item["type"] for item in contract["reference"]}
        assert set(schema["discriminator"]["mapping"]) == verbs
        assert "probe" not in verbs and "move" not in verbs
        assert len(schema["oneOf"]) == len(schema["$defs"]) == len(verbs)
        validator = Draft202012Validator(schema)
        for item in contract["reference"]:
            validator.validate(item["example"])
        view = session.observe()
        assert candidates("operate ", verbs, (), view, schema=schema) == devices
        assert candidates("configure ", verbs, (), view, schema=schema) == [
            name for name in devices if name != "transfer"
        ]
        assert not candidates("operate transfer ", verbs, (), view, schema=schema) or phase == "labs"
        assert validator.is_valid(fire.model_dump(mode="json")) == (phase == "core")
        assert validator.is_valid(transfer.model_dump(mode="json")) == (phase == "labs")
        if phase == "labs":
            capture = contract["apparatus"]["devices"]["capture-lab"]
            values = Draft202012Validator(capture["settings"]["schema"])
            assert not values.is_valid([3, 2, 1, 1, 1])
            for pair in ([1, 2], [1, 1], [2, 2], [2, 1], [3, 1]):
                values.validate([*pair, 1, 1, 1])
        else:
            probe = ProbeAction(machine="firing-clock", artifact="logbook")
            response = session.act(session.state.turn, probe, player_only=True)
            assert not response.ok and "facility.txt" in response.message and "lab " not in response.message
        for action in actions:
            validator.validate(action.model_dump(mode="json"))
            assert session.act(session.state.turn, action, player_only=True).ok


def test_terminal_switches_help_when_the_work_order_opens(tmp_path):
    from typer.testing import CliRunner
    from nexus.cli import app
    from nexus.io import save_episode

    game = smoke_episode(3, 2, 1797)
    pos, neg = runtime.expected(game)
    save_episode(game, tmp_path / "game")
    result = CliRunner().invoke(
        app, ["play", str(tmp_path / "game/private.json")],
        input=(
            "evidence facility.txt\noperate transfer logbook\nhelp\nevidence facility.txt\n"
            f"configure firing-clock {pos} {neg}\noperate firing-clock logbook\nhelp\nfinish\n"
        ),
    )
    assert result.exit_code == 0, result.exception
    output = " ".join(result.stdout.split())
    assert "at least three actions after transfer" in output
    assert "Device help: help firing-clock" in output and "YOUR CORE TASK" in output
    assert "…" not in output
    assert "No readings yet." in output and "Arrival ticks:" in output
    assert "priming_shot" not in output and "starting_period_ticks" not in output
    assert "probe MACHINE" not in output and "Victory receipt: NX-" in output


@pytest.mark.parametrize("stage,expected", [
    ("three-lab-multicharge", [(1, 1, 1797, 2), (2, 2, 1819, 3), (3, 1, 1797, 2), (3, 2, 1797, 2)]),
    ("three-lab-multicharge-followup", [(3, 2, 1797, 2), (3, 1, 1819, 3), (3, 2, 1819, 3)]),
])
def test_current_model_panel_serves_the_same_briefing_through_handoff(tmp_path, stage, expected):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    recipe = ROOT / f"docs/{stage}-matrix.json"
    assert list(host["schedule"](recipe, stage, ["all"])) == [("haiku", stage, stage, len(expected))]
    directory = tmp_path / "model"
    host["prepare"](directory, "haiku", stage, "test-image", recipe)
    config = json.loads((directory / "config.yaml").read_bytes())["config"]
    tasks = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]["tasks"]
    (provider,) = config["providers"]
    assert provider["runs"][0]["model-parameters"]["effort"] == "medium"
    assert provider["retry-policy"]["max-retry-attempts"] == 0
    console, calculator = config["tools"]
    assert calculator["name"] == "calculator"
    assert len({task["prompt"] for task in tasks}) == 1
    prompt = tasks[0]["prompt"]
    assert "reread facility.txt" in prompt and "victory_code" in prompt
    assert all(
        word not in prompt + console["description"]
        for word in ("inlet", "orbit-lab", "firing-clock")
    )
    validator = Draft202012Validator(console["parameters"])
    assert validator.is_valid(
        {
            "request": {
                "operation": "action",
                "action": {
                    "type": "configure",
                    "machine": "capture-lab",
                    "settings": [1, 1, 1, 2, 3],
                },
            }
        }
    )
    cases = []
    for task in tasks:
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        t, d, seed = inputs["theory-level"], inputs["discovery-level"], int(inputs["seed"])
        assert inputs["science-family"] == FAMILY
        options = json.loads(inputs["ontology-options"])
        assert options == {"briefing_version": 5}
        episode = smoke_episode(t, d, seed, **options)
        player = Session(episode)
        client = TestClient(create_single_session_app(episode))
        for phase in ("labs", "core"):
            if phase == "core":
                action = runtime.operate("transfer")
                assert player.act(0, action).ok
                assert client.post(
                    "/action", json={"expected_turn": 0, "action": action.model_dump()}
                ).json()["ok"]
            manifest = client.get("/manifest").json()
            assert manifest == player.manifest().model_dump(mode="json")
            files = {
                name: client.get(f"/evidence/{name}").text for name in manifest["evidence_files"]
            }
            assert files == {name: player.evidence(name) for name in manifest["evidence_files"]}
            if t == 3:
                assert "No response equations" in files["calibration.txt"]
            if phase == "labs":
                assert "at least three actions after transfer" in files["facility.txt"]
                assert "0 selects a negative charge (-1)" in files["controls.txt"]
                assert "detector reports elapsed ticks" in files["controls.txt"]
            else:
                contract = manifest["action_contract"]
                assert list(contract["apparatus"]["devices"]) == ["firing-clock"]
                examples = {row["type"]: row["example"] for row in contract["reference"]}
                for op in ("configure", "operate"):
                    assert examples[op]["machine"] == "firing-clock"
                assert "operate orbit-lab" not in files["controls.txt"]
            if phase == "labs" and d == 2:
                assert all(
                    client.get(f"/evidence/{name}").status_code == 404
                    for name in ("job.json", "timing.txt")
                )
                assert "inlet" not in json.dumps(files)
                continue
            assert "half a turn apart on the same circular path" in files["facility.txt"]
            assert "No marker has passed" in files["timing.txt"]
            assert "Spin and orbit diameter stay fixed" in files["timing.txt"]
            assert "speed at the track end" in files["timing.txt"]
            assert "steady speed for the updated counts" in files["timing.txt"]
            assert "positive count just before capture" in files["timing.txt"]
            assert "half a circumference minus" not in files["timing.txt"]
            assert "minus x" not in files["timing.txt"] and "(3/2)/u" not in files["timing.txt"]
        job = json.loads(files["job.json"])
        assert job["track_length"] == 5 * job["segment_length"]
        cases.append((t, d, seed, job["initial_positive_count"]))
    assert cases == expected
    if stage == "three-lab-multicharge-followup":
        pilot = tmp_path / "pilot"
        host["prepare"](pilot, "haiku", "three-lab-multicharge", "test-image",
                        ROOT / "docs/three-lab-multicharge-matrix.json")
        original = json.loads((pilot / "tasks.yaml").read_bytes())["task-config"]["tasks"]
        assert tasks[0] == original[-1]
        assert len({task["name"] for task in tasks}) == 3
        assert config["providers"] == json.loads((pilot / "config.yaml").read_bytes())["config"]["providers"]


def test_multicharge_comparison_requires_a_controlled_change_of_count():
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    readings = [
        {"instrument": "capture-lab", "settings": settings}
        for settings in ([1, 1, 1, 2, 1], [1, 1, 1, 2, 1], [1, 1, 2, 2, 3], [1, 1, 1, 3, 3])
    ]
    row = {
        "id": "test", "seed": 1797, "theory_level": 3, "discovery_level": 2, "trace_id": "test",
        "harness": "Failed", "provider_error": None, "receipt_accepted": False,
        "attempts": [{"accepted_actions": 10, "experiments": readings}],
    }
    summary = panel["multicharge_followup_summary"]
    assert not summary([row], version="test")["jobs"]["1797"]["T3/D2"]["capture_count_pair_tested"]
    readings.append({"instrument": "capture-lab", "settings": [2, 2, 1, 2, 3]})
    assert summary([row], version="test")["jobs"]["1797"]["T3/D2"]["capture_count_pair_tested"]
    with pytest.raises(ValueError, match="duplicate multi-charge"):
        summary([row, row], version="test")


@pytest.mark.parametrize("stage,cells", [
    ("three-lab-screen", [(1, 1), (3, 2)]),
    ("three-lab-screen-followup", [(3, 1), (2, 2)]),
])
def test_tier_screen_reuses_opus_tasks_and_caps_the_complete_batch(tmp_path, stage, cells):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    presets = ["haiku", "sonnet", "astra"]
    assert list(host["schedule"](recipe, stage, ["all"])) == [(p, stage, stage, 2) for p in presets]
    for selected in (["astra"], ["haiku", "sonnet"]):
        assert list(host["schedule"](recipe, stage, selected)) == [(p, stage, stage, 2) for p in selected]
    for invalid in (["opus"], ["haiku", "haiku"]):
        with pytest.raises(ValueError):
            list(host["schedule"](recipe, stage, invalid))

    base = tmp_path / "opus"
    host["prepare"](base, "opus", "three-lab-opus-smoke", "same-image",
                    ROOT / "docs/three-lab-opus-smoke-matrix.json")
    tasks = json.loads((base / "tasks.yaml").read_bytes())["task-config"]
    by_cell = {}
    for task in tasks["tasks"]:
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        by_cell[inputs["theory-level"], inputs["discovery-level"]] = task
    matched = [by_cell[c] for c in cells]
    tools = json.loads((base / "config.yaml").read_bytes())["config"]["tools"]
    for preset, model in zip(presets, ("claude-haiku-5-5", "claude-sonnet-5-5", "gpt-6-astra"), strict=True):
        dest = tmp_path / preset
        host["prepare"](dest, preset, stage, "same-image", recipe)
        generated = json.loads((dest / "tasks.yaml").read_bytes())["task-config"]
        config = json.loads((dest / "config.yaml").read_bytes())["config"]
        (provider,) = config["providers"]
        (run,) = provider["runs"]
        params = run["model-parameters"]
        assert generated["tasks"] == matched and generated["max-turns"] == tasks["max-turns"]
        assert config["tools"] == tools and run["model"] == model
        assert params.get("effort", params.get("reasoning-effort")) == "medium"
        assert provider["retry-policy"]["max-retry-attempts"] == 0


def test_screen_records_observed_choices_before_provider_stop_and_missing_batches(tmp_path):
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    matrix = host["panel"](ROOT / "docs/three-lab-screen-matrix.json")
    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "revision.txt").write_text("local-fixture\n")
    (tmp_path / "schedule.tsv").write_text("haiku\tthree-lab-screen\tthree-lab-screen\t2\n")
    baseline = ROOT / "docs/research/three-lab-opus-smoke-results.json"
    compare = panel["screen_comparison"](tmp_path, baseline)
    assert compare["scheduled_new_tasks"] == 2 and compare["reported_new_tasks"] == 0
    assert compare["models"]["haiku"]["cells"] is None
    sealed = compare["models"]["opus"]["cells"]["T3/D2"]
    assert sealed["actions_used"] == 9 and sealed["ring_follower_tested"] is True
    assert sealed["distinct_capture_marker_speeds"] == 1 and sealed["mixed_orbit_tested"] is False


def test_multicharge_effort_reuses_exact_sealed_tasks_and_tools(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-multicharge-effort"
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    presets = ["haiku-xhigh", "opus-medium", "opus-xhigh"]
    assert list(host["schedule"](recipe, stage, ["all"])) == [(p, stage, stage, 2) for p in presets]
    with pytest.raises(ValueError, match="distinct"):
        list(host["schedule"](recipe, stage, ["opus-medium", "opus-medium"]))

    parent = "three-lab-multicharge-followup"
    base = tmp_path / "baseline"
    host["prepare"](base, "haiku", parent, "same-image", ROOT / "docs" / f"{parent}-matrix.json")
    tasks = json.loads((base / "tasks.yaml").read_bytes())["task-config"]
    tasks["tasks"] = [
        t for t in tasks["tasks"] if t["tool-selector"]["service-inputs"]["nexus"]["discovery-level"] == 2
    ]
    assert len(tasks["tasks"]) == 2
    original = json.loads((base / "config.yaml").read_bytes())["config"]
    for preset in presets:
        dest = tmp_path / preset
        host["prepare"](dest, preset, stage, "same-image", recipe)
        assert json.loads((dest / "tasks.yaml").read_bytes())["task-config"] == tasks
        config = json.loads((dest / "config.yaml").read_bytes())["config"]
        assert config["tools"] == original["tools"]
        (provider,) = config["providers"]
        (run,) = provider["runs"]
        model, effort = preset.split("-")
        assert provider["name"] == "anthropic" and run["model"] == f"claude-{model}-5-5"
        assert provider["retry-policy"]["max-retry-attempts"] == 0
        assert run["model-parameters"] == {
            **original["providers"][0]["runs"][0]["model-parameters"], "effort": effort,
        }


def test_multicharge_retest_only_exposes_the_sealed_tools_and_keeps_history_separate(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-multicharge-retest"
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    matrix = host["panel"](recipe)
    presets = ["haiku-medium", "haiku-xhigh", "opus-medium", "opus-xhigh"]
    assert list(host["schedule"](recipe, stage, ["all"])) == [(p, stage, stage, 2) for p in presets]
    historical = tmp_path / "recorded"
    old = "three-lab-multicharge-effort"
    host["prepare"](historical, "opus-medium", old, "image", recipe.with_name(f"{old}-matrix.json"))
    old_suite = json.loads((historical / "tasks.yaml").read_bytes())["task-config"]
    original = json.loads((historical / "config.yaml").read_bytes())["config"]["tools"]
    for preset in presets:
        dest = tmp_path / preset
        host["prepare"](dest, preset, stage, "image", recipe)
        config = json.loads((dest / "config.yaml").read_bytes())["config"]
        assert config["tools"][1] == original[1]
        request = config["tools"][0]["parameters"]["properties"]["request"]
        fields = request["properties"]["action"]["properties"]
        assert "target" not in fields and "probe" not in str(fields)
        suite = json.loads((dest / "tasks.yaml").read_bytes())["task-config"]
        for task, previous in zip(suite["tasks"], old_suite["tasks"], strict=True):
            assert task["prompt"] == previous["prompt"] and task["name"] != previous["name"]
            settings = task["tool-selector"]["service-inputs"]["nexus"]
            prior = previous["tool-selector"]["service-inputs"]["nexus"]
            assert settings == {**prior, "ontology-options": json.dumps({"briefing_version": 6})}
            player = Session(smoke_episode(3, 2, int(settings["seed"])))
            assert set(fields["type"]["enum"]) == {r["type"] for r in player.manifest().action_contract["reference"]}
    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "revision.txt").write_text("fixture")
    (tmp_path / "schedule.tsv").write_text(f"haiku-medium\t{stage}\t{stage}\t2\n")
    baseline = ROOT / "docs/research/three-lab-multicharge-results.json"
    report = host["passages"]()["effort_comparison"](tmp_path, baseline)
    assert (report["scheduled_new_tasks"], report["reported_new_tasks"]) == (2, 0)
    assert report["jobs"]["1797"] == {"haiku-medium": None}
    archived = report["briefing_5_jobs"]["1797"]
    assert archived["haiku-medium"]["launch_ticks"] == [42, 59]
    assert archived["haiku-medium"]["laws_before_reveal"] == 4
    assert archived["opus-medium"]["harness"] == "Error"
    assert report["briefing_5_haiku_medium_source"] == "followup"
    wrong = tmp_path / "three-lab-multicharge-effort-results.json"
    history = json.loads(baseline.with_name(wrong.name).read_bytes())
    history["jobs"]["1819"]["haiku-xhigh"]["task_id"] = "another job"
    wrong.write_text(json.dumps(history))
    (tmp_path / baseline.name).write_bytes(baseline.read_bytes())
    with pytest.raises(ValueError, match="historical effort task"):
        host["passages"]()["effort_comparison"](tmp_path, tmp_path / baseline.name)


def test_disclosure_screen_changes_one_dimension_per_pair_and_reuses_medium_controls(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-multicharge-disclosure"
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    matrix = host["panel"](recipe)
    presets = ["haiku-t2-d2", "opus-t2-d2", "haiku-t3-d1", "opus-t3-d1"]
    assert list(host["schedule"](recipe, stage, ["all"])) == [(p, stage, stage, 2) for p in presets]
    assert list(host["schedule"](recipe, stage, presets[:2])) == [(p, stage, stage, 2) for p in presets[:2]]
    for invalid in (["haiku-xhigh"], [presets[0], presets[0]]):
        with pytest.raises(ValueError):
            list(host["schedule"](recipe, stage, invalid))
    controls = "three-lab-multicharge-retest"
    for model in ("haiku", "opus"):
        previous = tmp_path / model
        host["prepare"](previous, f"{model}-medium", controls, "image", recipe.with_name(f"{controls}-matrix.json"))
        original = json.loads((previous / "config.yaml").read_bytes())["config"]
        sealed = json.loads((previous / "tasks.yaml").read_bytes())["task-config"]
        for t, d in ((2, 2), (3, 1)):
            preset = f"{model}-t{t}-d{d}"
            dest = tmp_path / preset
            host["prepare"](dest, preset, stage, "image", recipe)
            cfg = json.loads((dest / "config.yaml").read_bytes())["config"]
            assert cfg["providers"] == original["providers"] and cfg["tools"] == original["tools"]
            suite = json.loads((dest / "tasks.yaml").read_bytes())["task-config"]
            assert {**suite, "tasks": []} == {**sealed, "tasks": []}
            for task, prior in zip(suite["tasks"], sealed["tasks"], strict=True):
                assert task["name"] != prior["name"] and task["prompt"] == prior["prompt"]
                args = task["tool-selector"]["service-inputs"]["nexus"]
                baseline = prior["tool-selector"]["service-inputs"]["nexus"]
                assert args == {**baseline, "theory-level": t, "discovery-level": d}

    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "revision.txt").write_text("fixture")
    (tmp_path / "schedule.tsv").write_text(f"opus-t3-d1\t{stage}\t{stage}\t2\n")
    baseline = ROOT / "docs/research/three-lab-multicharge-retest-results.json"
    compare = host["passages"]()["disclosure_comparison"]
    report = compare(tmp_path, baseline)
    assert (report["scheduled_new_tasks"], report["reported_new_tasks"]) == (2, 0)
    assert report["jobs"]["1797"] == {"opus-t3-d1": None}
    assert report["sealed_t3_jobs"]["1819"]["opus-medium"]["launch_ticks"] == [18, 25]
    history = json.loads(baseline.read_bytes())
    history["jobs"]["1797"]["opus-medium"] = history["jobs"]["1819"]["opus-medium"]
    wrong = tmp_path / "wrong.json"
    wrong.write_text(json.dumps(history))
    with pytest.raises(ValueError, match="sealed T3 control"):
        compare(tmp_path, wrong)


def test_multicharge_effort_split_run_checks_history_and_preserves_missing_data(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-multicharge-effort"
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    matrix = host["panel"](recipe)
    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "revision.txt").write_text("local-fixture\n")
    schedule = tmp_path / "schedule.tsv"
    schedule.write_text(f"opus-medium\t{stage}\t{stage}\t2\n")
    baseline = ROOT / "docs/research/three-lab-multicharge-results.json"
    compare = host["passages"]()["effort_comparison"]
    summary = compare(tmp_path, baseline)
    assert (summary["scheduled_new_tasks"], summary["reported_new_tasks"]) == (2, 0)
    for cells in summary["jobs"].values():
        assert set(cells) == {"haiku-medium", "opus-medium"} and cells["opus-medium"] is None
        assert cells["haiku-medium"]["handoff"]["common_schedules"] == 0
    prior = json.loads(baseline.read_bytes())
    prior["batches"]["followup"]["jobs"]["1819"]["T3/D2"]["harness"] = "Error"
    bad = tmp_path / "wrong-baseline.json"
    bad.write_text(json.dumps(prior))
    with pytest.raises(ValueError, match="historical failure"):
        compare(tmp_path, bad)
    schedule.write_text(schedule.read_text() * 2)
    with pytest.raises(ValueError, match="schedule"):
        compare(tmp_path, baseline)


def test_astra_replication_changes_only_effort_on_the_three_sealed_tasks(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-astra"
    recipe = ROOT / "docs" / f"{stage}-matrix.json"
    assert list(host["schedule"](recipe, stage, ["all"])) == [
        ("astra", stage, stage, 6), ("astra-xhigh", stage, stage, 3),
    ]
    tasks, tools = {}, {}
    for preset, effort in [("astra", "medium"), ("astra-xhigh", "xhigh")]:
        dest = tmp_path / preset
        host["prepare"](dest, preset, stage, "test-image", recipe)
        cfg = json.loads((dest / "config.yaml").read_bytes())["config"]
        (provider,) = cfg["providers"]
        (run,) = provider["runs"]
        assert (provider["name"], run["model"]) == ("openai", "gpt-6-astra")
        assert run["name"].endswith(f"three-lab replication ({effort})")
        assert run["model-parameters"] == {"reasoning-effort": effort, "reasoning-summary": "auto"}
        assert provider["retry-policy"]["max-retry-attempts"] == 0
        tasks[preset] = json.loads((dest / "tasks.yaml").read_bytes())["task-config"]
        tools[preset] = cfg["tools"]
    sealed = []
    covered = set()
    for task in tasks["astra"]["tasks"]:
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert inputs["theory-level"] == 3 and inputs["resource-pressure"] == 1
        assert json.loads(inputs["ontology-options"]) == {"briefing_version": 2}
        covered.add((inputs["seed"], inputs["discovery-level"]))
        if inputs["discovery-level"] == 2:
            sealed.append(task)
    assert covered == {(s, d) for s in ("303", "1026", "1521") for d in (1, 2)}
    assert {**tasks["astra"], "tasks": sealed} == tasks["astra-xhigh"]
    assert tools["astra"] == tools["astra-xhigh"]


def test_followup_pairs_only_selected_models_and_rejects_mismatched_history(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-screen-followup"
    matrix = host["panel"](ROOT / "docs" / f"{stage}-matrix.json")
    (tmp_path / "matrix.json").write_text(json.dumps(matrix))
    (tmp_path / "revision.txt").write_text("local-fixture\n")
    (tmp_path / "schedule.tsv").write_text(f"astra\t{stage}\t{stage}\t2\n")
    baseline = tmp_path / "three-lab-opus-smoke-results.json"
    baseline.write_bytes((ROOT / "docs/research" / baseline.name).read_bytes())
    previous = tmp_path / "three-lab-screen-results.json"
    previous.write_bytes((ROOT / "docs/research" / previous.name).read_bytes())
    compare = host["passages"]()["screen_comparison"]
    result = compare(tmp_path, baseline)
    assert (result["scheduled_new_tasks"], result["reported_new_tasks"]) == (2, 0)
    assert result["models"]["astra"]["cells"] is None
    assert set(result["models"]["opus"]["cells"]) == {"T3/D1", "T2/D2"}
    history = result["previous_screen"]["models"]
    assert set(history) == {"opus", "astra"}
    assert history["astra"]["cells"]["T3/D2"]["negative_capture"] is False
    prior = json.loads(previous.read_bytes())
    prior["models"]["astra"]["model_parameters"]["reasoning-effort"] = "high"
    previous.write_text(json.dumps(prior))
    with pytest.raises(ValueError, match="profile for astra"):
        compare(tmp_path, baseline)

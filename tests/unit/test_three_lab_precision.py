"""Linked trials at the player, physics and verified-audit boundaries."""

from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
import runpy

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
import pytest
from typer.testing import CliRunner

from nexus.cli import app
from nexus.engine import canonical_hash, replay
from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.io import save_episode
from nexus.models.actions import ConfigureAction, FinishAction, MoveAction, ProbeAction, WaitAction
from nexus.ontology.three_lab import installation, precision, runtime
from nexus.ontology.three_lab.qualification import decisions, qualify
from nexus.ontology.three_lab.schema import FAMILY
from nexus.ontology.three_lab.series_audit import score_forecast
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.http import create_single_session_app
from nexus.protocol.session import Session
from nexus.protocol.stdio import run_jsonl
from nexus.verification.receipt import victory_receipt

ROOT = Path(__file__).resolve().parents[2]
ORACLE = runpy.run_path(str(ROOT / "scripts/qualify_three_lab_precision.py"))
ENTER = MoveAction(target="core")
RETURN = MoveAction(target="lab")
FIRE = runtime.operate("firing-clock")
FINISH = FinishAction()
RING = ConfigureAction(machine="ring-lab", settings=(1, 0, 0, 0, 1, 1, 0, 0))


def game(seed=1909, *, t=3, d=1, **options):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=d,
        theory_level=t,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"briefing_version": 8, "extension": options},
    )


def clock(*settings):
    return ConfigureAction(machine="firing-clock", settings=settings)


def act(player, *actions):
    for action in actions:
        contract = player.manifest().action_contract
        Draft202012Validator(contract["schema"]).validate(action.model_dump(mode="json"))
        reply = player.act(player.state.turn, action, player_only=True)
        assert reply.ok, reply.message
    return reply


def reject(player, *actions):
    before = canonical_hash(player.state)
    for action in actions:
        assert not player.act(player.state.turn, action, player_only=True).ok
        assert canonical_hash(player.state) == before


def progress(player):
    return player.observe().carried_artifacts[0].payload["progress"]


@pytest.mark.slow
def test_complete_precision_grid_and_each_transfer_against_independent_oracle():
    report = ORACLE["qualify"]()
    assert report["installations"] == 2032
    assert report["ordinary_reuse_on_narrow_eighths"] == {
        "playable": 2030,
        "some_reuse": 1473,
        "all_reusable": 52,
        "ordinary_pairs": 9831,
        "reusable_pairs": 2462,
    }
    assert report["winning_schedules"] == {
        "8 divisions, width 3/8": 18876,
        "8 divisions, width 3/2": 75223,
        "16 divisions, width 3/8": 37473,
        "16 divisions, width 3/2": 150127,
    }


def test_grid_and_options_reject_unplayable_or_ambiguous_inputs():
    for seed in (422, 1442, 422 + 2032):
        with pytest.raises(ValueError, match="16 divisions"):
            game(seed)
        assert qualify(game(seed, divisions=16)).passed
        assert qualify(game(seed, negative_width="3/2")).passed
    for invalid in (
        dict(divisions=12),
        dict(divisions=8.0),
        dict(readings=4),
        dict(attempts=True),
        dict(attempts=0),
        dict(attempts=4),
        dict(negative_width="0.375"),
        dict(transfer=1),
    ):
        with pytest.raises(ValueError):
            game(**invalid)
    assert precision.launch((7, 8, 0), 8) == 8
    assert precision.launch((7, 39, 0), 8) == 39
    assert precision.launch((7, 38, 15), 16) == F(623, 16)
    for settings in ((1, 1, 7), (1, 33, 1), (1, 3, 8), (1, 3), (1, 3, 0, 0)):
        with pytest.raises(ValueError):
            precision.launch(settings, 8)
    # Manufacture exact arrival edges on the continuous track, independent of clock rounding.
    job, law = installation.select(1909, multi_charge=True, show_period=False)
    setup, gain = ORACLE["independent"](job, law.values())
    path = installation.path_for(job, law, 1)
    pos = setup.period - setup.positive
    for lap in (0, 1):
        for y, expected in [(0, lap), (F(3, 8) - F(1, 10**12), lap), (F(3, 8), None)]:
            wait = (setup.circumference * (lap + F(1, 2)) + y) / (setup.updated + gain)
            gap = setup.positive - setup.negative + wait
            assert installation.pickup(job, law, path, pos, gap, F(3, 8))[3] == expected
    at_close = pos + F(3, 2) * setup.period / setup.circumference
    assert not installation.pickup(job, law, path, at_close, 10, F(3, 8))[2]


@pytest.mark.parametrize("seed", range(1984, 2000))
def test_reference_policy_across_every_law_and_both_disclosures(seed):
    for i, args in enumerate([{}, dict(start="precision", transfer=False, attempts=1, access="never")]):
        report = qualify(game(seed, t=1 + (seed + i) % 3, d=1 + i, forecast=True, **args))
        assert report.passed and report.checks["all_firings_supported"]
    law = installation.select(seed, multi_charge=True, show_period=False)[1]
    # The remote stand is outside each local control range. Compute its
    # readings directly from the disclosed equations, independent of measure().
    c = (F(12, 13), F(4, 5))[law.exchange]
    follower = c + (1 - c * c) * 4 / (1 + F(law.retention, 2))
    assert precision.predictions(law) == (
        1 + 4 / follower,
        F(12, 8 + 3 * law.orbit),
        1 / (1 + F(3, 2 + 3 * law.capture)),
    )
    settings = precision.report_settings(law)
    assert all(score_forecast(law, [v * 2 for v in settings]).values())


def test_empirical_prediction_recovery_from_one_new_measurement(tmp_path):
    """The controller only consumes the visible order and bench readings until finished."""
    episode = game(transfer=False)
    player = Session(episode)
    recorder = AuditRecorder(player, tmp_path / "audit")
    card = json.loads(player.evidence("job.json"))

    def sample(machine, *params):
        act(player, ConfigureAction(machine=machine, settings=params), runtime.operate(machine))
        return F(player.observe().carried_artifacts[0].payload["readings"][-1]["elapsed_ticks"])

    slots = [int(i in card["occupied_slots_from_source"]) for i in range(1, 5)]
    lead, trail = card["positive_launch_speed"], card["negative_launch_speed"]
    a = sample("ring-lab", *slots, lead, 1, 0, 0)
    b = sample("ring-lab", *slots, trail, 0, 0, 1)
    impact = 1 / (sample("ring-lab", *slots, lead, 1, 1, 0) - a)
    p, n = card["initial_positive_count"], card["initial_negative_count"]
    d, spin = card["diameter"], card["spin"]
    initial = sample("orbit-lab", p, n, d, spin)
    updated = sample("orbit-lab", p + 1, n, d, spin)
    length = card["segment_length"]
    setup = ORACLE["Setup"](length * a, length * b, initial, 8 * d, 8 * d / updated, impact)
    gains = {(v, u): 1 / sample("capture-lab", v, 1, u, 1, p) - u for v in (1, 3) for u in (1, 2)}
    assert all(gains[v, 1] == gains[v, 2] for v in (1, 3))

    def fit(v, measured):
        return measured + (impact - v) * (gains[3, 1] - measured) / (3 - v)

    def propose(gain, fine=True):
        candidates = ORACLE["predictions"](setup, gain, 8 if fine else 1, F(3, 8) if fine else F(3, 2))
        return max(candidates, key=candidates.get)

    line = fit(1, gains[1, 1])
    act(player, ENTER, clock(*propose(line, False)[:2]), FIRE)
    assert progress(player)["stage"] == "precision"
    act(player, clock(*propose(line)), FIRE, RETURN)
    elapsed = sample("capture-lab", 2, 1, 1, 1, p)
    revised = fit(2, 1 / elapsed - 1)
    reply = act(player, ENTER, clock(*propose(revised)), FIRE, FINISH)
    recorder.close()
    assert reply.victory_code == victory_receipt(episode)
    assert replay(episode, player.trace) == player.state
    _, actual = ORACLE["independent"](
        episode.public.investigation.data().job, episode.investigation_truth.data().values()
    )
    assert line < revised < actual and elapsed == F(3, 5)
    assert propose(revised) == (22, 33, 7)
    audit = read_attempt(tmp_path / "audit")
    assert audit["trace_replay_verified"] and audit["public_capture_complete"]
    assert audit["ordinary"] and audit["precision_first"] is False and audit["precision_recovered"]
    assert audit["visits"] == [{"turn": 24, "after_miss": True}]
    assert audit["experiments"][-1]["new_setting"]
    assert audit["shots"][-1]["changed_setting"] and audit["transfer"] is None
    assert audit["shots"][1]["evidence"]["classification"] == "contradicted"


def test_first_entry_and_shot_deadlines_and_banked_credit(tmp_path):
    episode = game()
    player = Session(episode)
    reject(player, FINISH, FIRE)
    act(player, *([WaitAction()] * 21))
    assert player.state.terminal_status.value == "failed"
    assert player.trace[-1].events[-1].type == "deadline_expired"
    player = Session(episode)
    act(player, ENTER, *([WaitAction()] * 22))
    assert player.trace[-1].events[-1].type == "deadline_expired"
    player = Session(episode)
    audit = AuditRecorder(player, tmp_path / "partial")
    act(player, *([WaitAction()] * 20), ENTER, clock(22, 34), FIRE)
    assert player.state.turn == 23 and player.state.resources.deadline is None
    assert progress(player)["stage"] == "precision"
    act(player, *([WaitAction()] * 17))
    assert player.state.terminal_status.value == "failed"
    audit.close()
    partial = read_attempt(tmp_path / "partial")
    assert partial["ordinary"] is True and partial["precision_first"] is None
    assert partial["transfer"] is None and partial["trace_replay_verified"]
    player = Session(episode)
    act(player, ENTER, clock(0, 1), FIRE)
    reject(player, RETURN, FIRE, clock(22, 34))
    assert not act(player, FINISH).victory_code
    report = decisions(episode.public.investigation, player.trace)
    assert report["ordinary"] is False and report["precision_first"] is None
    assert report["shots"][0]["negative_captured"] is None


@pytest.mark.parametrize(
    "access,before,after",
    [
        ("always", True, True),
        ("never", False, False),
        ("before_first", True, False),
        ("after_miss", False, True),
    ],
)
def test_lock_policy_and_last_attempt(access, before, after):
    ep = game(access=access, attempts=3, d=2)
    session = Session(ep)
    assert "job.json" not in session.manifest().evidence_files
    act(session, ENTER)
    reject(session, RETURN, clock(22, 34, 0), FINISH)
    act(session, clock(22, 34), FIRE)
    assert session.state.machines["firing-clock"].settings is None
    for expected in (before, after, after):
        reject(session, FINISH, FIRE, clock(22, 34), clock(22, 54, 1))
        assert bool(session.observe().exits) == expected
        if expected:
            act(session, RETURN, ENTER)
        else:
            reject(session, RETURN)
        act(session, clock(22, 34, 0), FIRE)
        duplicate = session.act(session.state.turn - 1, FIRE, player_only=True)
        assert duplicate.duplicate
    assert progress(session)["stage"] == "complete"
    assert len(progress(session)["runs"]) == 4
    reject(session, RETURN, FIRE, clock(22, 33, 7))
    assert not act(session, FINISH).victory_code
    audit = decisions(ep.public.investigation, session.trace)
    assert audit["ordinary"] and audit["precision_first"] is False
    assert audit["precision_recovered"] is False and audit["transfer"] is None
    assert audit["shots"][-1]["changed_setting"] is False
    assert replay(ep, session.trace) == session.state
    assert sum(e.type == "work_order" for r in session.trace for e in r.events) == 1


def test_extra_readings_shared_across_visits_and_invalid_followers_are_free():
    s = Session(game(readings=2))
    op = runtime.operate("ring-lab")
    act(s, RING, op, ENTER, clock(22, 34), FIRE, clock(22, 34, 0), RETURN)
    assert not s.observe().carried_artifacts[0].payload["ring_ready"]
    act(s, ConfigureAction(machine="ring-lab", settings=(1, 0, 0, 0, 1, 0, 0, 1)))
    reject(s, op, ProbeAction(machine="ring-lab", artifact="logbook"))
    assert progress(s)["extra_readings"] == 0
    act(s, RING, op, ENTER)
    assert s.state.machines["firing-clock"].settings == (22, 34, 0)
    act(
        s,
        FIRE,
        RETURN,
        ConfigureAction(machine="orbit-lab", settings=(2, 2, 1, 1)),
        runtime.operate("orbit-lab"),
    )
    assert progress(s)["extra_readings"] == 2
    assert all(m.uses_remaining == 0 for m in s.observe().visible_machines)
    assert not s.manifest().action_contract["apparatus"]["devices"]
    reject(s, RING, op, runtime.operate("orbit-lab"))
    act(s, ENTER)
    reject(s, RETURN)
    assert not s.observe().exits


def test_job_replacement_transfer_lock_and_separately_scored_forecasts(tmp_path):
    ep = game(d=2, forecast=True)
    session = Session(ep)
    audit = AuditRecorder(session, tmp_path / "run")
    assert public_inputs(ep) == public_inputs(game(1989, d=2, forecast=True))
    assert not {"clock.json", "job.json", "timing.txt", "run.json"} & set(
        session.manifest().evidence_files
    )
    assert "firing-clock" not in json.dumps(public_inputs(ep))
    act(session, ENTER)
    original = session.evidence("job.json")
    act(session, clock(22, 46), FIRE, clock(22, 33, 7), FIRE)
    assert session.evidence("job.json") != original
    assert progress(session)["stage"] == "transfer"
    reject(session, RETURN, FIRE, FINISH)
    act(session, clock(93, 99, 4), FIRE)
    assert progress(session)["stage"] == "forecast"
    reject(session, RETURN, clock(1, 1, 0), clock(1, 1, 1, 1, 1, 0), FINISH)
    # Supply two correct unreduced values and a deliberately wrong third value.
    act(session, clock(1348, 334, 6, 4, 1, 1), FIRE)
    assert "forecast_correct" not in str(session.observe())
    assert len(json.loads(session.evidence("run.json"))) == 3
    assert act(session, FINISH).victory_code
    audit.close()
    report = read_attempt(tmp_path / "run")
    assert report["precision_first"] and report["precision_recovered"] is None and report["transfer"]
    assert report["forecast_correct"] == {"ring-lab": True, "orbit-lab": True, "capture-lab": False}
    assert report["receipt_verification"] == "original_secret_verified"
    assert report["handoff"]["worlds_before_reveal"] == 2030
    # An ordinary win supported by only a subset still earns credit.
    assert report["shots"][0]["evidence"]["classification"] == "compatible"
    s = Session(game())
    result = act(s, ENTER, clock(22, 46), FIRE, clock(22, 33, 7), FIRE, clock(22, 33, 7), FIRE, FINISH)
    assert not result.victory_code
    assert decisions(s.episode.public.investigation, s.trace)["transfer"] is False


def playthrough():
    return [
        ENTER,
        clock(22, 46),
        FIRE,
        clock(22, 34, 1),
        FIRE,
        RETURN,
        ConfigureAction(machine="capture-lab", settings=(2, 1, 1, 1, 2)),
        runtime.operate("capture-lab"),
        ENTER,
        clock(22, 33, 7),
        FIRE,
        clock(93, 99, 4),
        FIRE,
        clock(674, 167, 3, 2, 5, 8),
        FIRE,
        FINISH,
    ]


def test_every_live_manifest_and_command_on_both_model_transports(tmp_path):
    ep = game(forecast=True, d=2)
    http = TestClient(create_single_session_app(ep))
    save_episode(ep, tmp_path)
    files = {f.name for f in (tmp_path / "attachments").iterdir()}
    assert files == set(http.get("/manifest").json()["evidence_files"])
    assert http.get("/evidence/job.json").status_code == 404
    requests, expected = [], []
    for turn, action in enumerate(playthrough()):
        manifest = http.get("/manifest").json()
        requests.append({"operation": "manifest"})
        expected.append(manifest)
        contract = manifest["action_contract"]
        validator = Draft202012Validator(contract["schema"])
        for entry in contract["reference"]:
            validator.validate(entry["example"])
        for file in manifest["evidence_files"]:
            assert http.get("/evidence/" + file).status_code == 200
        payload = action.model_dump(mode="json")
        validator.validate(payload)
        request = {"expected_turn": turn, "action": payload}
        requests.append({"operation": "action", **request})
        response = http.post("/action", json=request).json()
        assert response["ok"]
        expected.append(response)
    assert response["victory_code"] == victory_receipt(ep)
    out = StringIO()
    run_jsonl(ep, StringIO("".join(json.dumps(r) + "\n" for r in requests)), out)
    _, *actual = map(json.loads, out.getvalue().splitlines())
    assert actual == expected


@pytest.mark.parametrize("width", [60, 100])
def test_terminal_help_and_evidence_follow_the_trial(tmp_path, width):
    ep = game(forecast=True, d=2)
    save_episode(ep, tmp_path)
    commands = ["help", "evidence facility.txt", "evidence job.json"]
    for action in playthrough():
        if action.type == "configure":
            commands.append("help " + action.machine)
        commands.append(
            " ".join(
                str(value)
                for field, values in action.model_dump().items()
                for value in (values if field == "settings" else (values,))
            )
        )
        if action.type in ("operate", "move"):
            commands.extend(["mission", "evidence facility.txt"])
    result = CliRunner().invoke(
        app,
        ["play", str(tmp_path / "private.json")],
        env={"COLUMNS": str(width)},
        input="\n".join(commands) + "\n",
    )
    assert result.exit_code == 0, result.exception
    text = " ".join(result.stdout.split())
    assert text.count("Unknown file") == 1 and "Unknown device" not in text
    assert "permanently" not in text and "One-way exit" not in text and "…" not in text
    for phrase in (
        "move lab",
        "SUB",
        "Negative missed",
        "Trial: transfer",
        "R_NUM",
        "Reference times recorded.",
        "Victory receipt: NX-",
    ):
        assert phrase in text, phrase


def test_mindtrial_launch_contract_and_verified_readout(tmp_path):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    stage = "three-lab-precision"
    recipe = ROOT / "docs/three-lab-precision-matrix.json"
    matrix = host["panel"](recipe)
    assert [n for _, _, _, n in host["schedule"](recipe, stage, ["all"])] == [6] * 4
    before = []
    for preset in matrix["default_models"]:
        directory = tmp_path / preset
        host["prepare"](directory, preset, stage, "test-image", recipe)
        config = json.loads((directory / "config.yaml").read_bytes())["config"]
        tasks = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]["tasks"]
        assert len({t["name"] for t in tasks}) == 6 and len({t["prompt"] for t in tasks}) == 1
        assert "permanently" not in config["tools"][0]["description"]
        before.append(tasks)
        validator = Draft202012Validator(config["tools"][0]["parameters"])
        for action in playthrough():
            validator.validate(
                {"request": {"operation": "action", "action": action.model_dump(mode="json")}}
            )
    assert all(tasks == before[0] for tasks in before)
    for task, row in zip(before[0], matrix["rows"], strict=True):
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert int(inputs["seed"]) == row["seed"] and inputs["science-family"] == FAMILY
        assert (
            inputs["theory-level"] == row["theory_level"]
            and inputs["discovery-level"] == row["discovery_level"]
        )
        assert json.loads(inputs["ontology-options"]) == {
            "briefing_version": 8,
            "extension": row["extension"],
        }
    session = Session(game())
    recorder = AuditRecorder(session, tmp_path / "session")
    act(session, *playthrough()[:-3], FINISH)
    recorder.close()
    audit = read_attempt(tmp_path / "session")
    row = {
        **matrix["rows"][0],
        "harness": "Error",
        "provider_error": "network",
        "receipt_accepted": False,
        "attempts": [audit],
    }
    summary = host["passages"]()["precision_summary"]([row, {**row, "attempts": []}])
    first, missing = summary["cells"]
    (session,) = first["sessions"]
    assert session["ordinary"] and session["precision_recovered"] and session["transfer"]
    assert session["visits_after_miss"] == session["new_readings_on_return"] == 1
    assert not first["receipt_accepted"] and missing["sessions"] == []
    assert (
        public_inputs(game())
        == public_inputs(game(access="never"))
        == public_inputs(game(negative_width="3/2"))
    )


def test_precision_pilot_replays_from_public_commands():
    """Replay the 24 completed assignments without provider logs or original secrets."""
    from nexus.models.actions import ACTION_ADAPTER
    from nexus.render.commands import PlayControls, parse

    research = ROOT / "docs/research"
    report = json.loads((research / "three-lab-precision-results.json").read_bytes())
    matrix = json.loads((research / report["matrix"]).read_bytes())
    cells = {cell["arm"]: cell for cell in matrix["cells"]}
    expected = {(model, arm) for model in matrix["default_models"] for arm in cells}
    assert len(expected) == len(report["sessions"]) == 24
    for row in report["sessions"]:
        expected.remove((row["preset"], row["arm"]))
        cell = cells[row["arm"]]
        assert row["seed"] == cell["seed"]
        rules = matrix["extension"] | cell.get("extension", {})
        episode = game(cell["seed"], t=cell["theory_level"], d=cell["discovery_level"], **rules)
        player = Session(episode)
        for command in row["commands"]:
            action = parse(command, PlayControls(player.manifest()).actions)
            reply = player.act(player.state.turn, ACTION_ADAPTER.validate_python(action), player_only=True)
            assert reply.ok and not reply.duplicate, (row["preset"], row["arm"], command)
        assert row["world"] in ("won", "failed")
        assert player.state.terminal_status.value == row["world"]
        assert row["verified_receipt"] == (row["world"] == "won")
        expected_code = victory_receipt(episode) if row["verified_receipt"] else None
        assert player.status().victory_code == expected_code
        audit = decisions(episode.public.investigation, player.trace)
        assert [e["elapsed_ticks"] for e in audit["experiments"]] == row["elapsed_ticks"]
        for key in ("visits", "ordinary", "precision_first", "precision_recovered", "transfer", "forecast"):
            assert audit[key] == row[key]
        for actual, saved in zip(audit["shots"], row["shots"], strict=True):
            assert actual["evidence"]["compatible_laws"] == saved["compatible_laws"]
            assert list(actual["settings"]) == saved["settings"]
            for key in ("turn", "stage", "positive_captured", "negative_captured"):
                assert actual[key] == saved[key]
        law = episode.investigation_truth.data()
        assert score_forecast(law, audit["forecast"]) == row["forecast_correct"]


def test_1909_fine_clock_control_keeps_every_narrow_solution():
    job, law = installation.select(1909, multi_charge=True, show_period=False)
    for track, counts in ((job, (4, 12)), (precision.transfer_job(job), (16, 67))):
        setup, gain = ORACLE["independent"](track, law.values())
        narrow, wide = (
            ORACLE["predictions"](setup, gain, 8, width).keys() for width in (F(3, 8), F(3, 2))
        )
        assert narrow < wide
        assert (len(narrow), len(wide)) == counts

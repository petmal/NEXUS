"""Linked trials at the player, physics and verified-audit boundaries."""

from collections import Counter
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


def game(seed=1909, *, t=3, d=1, briefing=8, **options):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=d,
        theory_level=t,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"briefing_version": briefing, "extension": options},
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
        dict(reserve_period="measured"),
        dict(briefing=9, transfer=False, reserve_period="hidden"),
        dict(briefing=9, reserve_period="always"),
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


def check_ring_instructions(text):
    for phrase in (
        "five unit segments", "slot 1, one unit from the source",
        "five units from the source (extra 0 for both markers)",
        "Launch a positive leader at speed 4. After it reaches the detector",
        "launch a negative follower at speed 1 without resetting the coil",
        "Time only the follower from its launch to the detector",
    ):
        assert phrase in text
    assert "674/167" not in text and "1922/401" not in text


def test_shift_clarification_preserves_earlier_evidence_and_clock_results():
    old, new = (Session(game(briefing=b, forecast=True)) for b in (9, 10))
    for action in playthrough():
        files = old.manifest().evidence_files
        assert files == new.manifest().evidence_files
        for name in files:
            if name != "facility.txt":
                assert old.evidence(name) == new.evidence(name)
        if progress(new)["stage"] == "handover":
            before, after = (p.evidence("facility.txt") for p in (old, new))
            assert "A positive leader at speed 4 reaches the detector." in before
            assert before.split("2. Orbit.")[1] == after.split("2. Orbit.")[1]
            check_ring_instructions(after)
        act(old, action)
        act(new, action)
        assert progress(new) == progress(old)
        assert new.observe().actions_remaining == old.observe().actions_remaining


def test_return_readings_exclude_initial_bench_work_and_span_revisits():
    s = Session(game(1445, briefing=10, start="precision", access="after_miss", attempts=3))
    assert "Before your first core entry" in s.evidence("facility.txt")
    assert "only after a full-power miss" in s.evidence("facility.txt")
    # Reusing one configuration allows 19 readings before moving on action 21.
    act(s, RING, *[runtime.operate("ring-lab")] * 19)
    assert len(s.observe().carried_artifacts[0].payload["readings"]) == 19
    assert "3 of 3 readings left" in s.evidence("facility.txt")
    act(s, ENTER)
    reject(s, RETURN)
    act(s, clock(0, 1, 0), FIRE, RETURN, RING, runtime.operate("ring-lab"))
    assert "2 of 3 readings left" in s.evidence("facility.txt")
    assert "Before your first" not in s.evidence("facility.txt")
    act(s, ENTER, clock(0, 1, 0), FIRE, RETURN)
    assert "2 of 3 readings left" in s.evidence("facility.txt")
    act(s, ConfigureAction(machine="orbit-lab", settings=(1, 1, 1, 1)), runtime.operate("orbit-lab"))
    assert "1 of 3 readings left" in s.evidence("facility.txt")
    act(s, runtime.operate("ring-lab"))
    assert "No return readings remain." in s.evidence("facility.txt")
    reject(s, runtime.operate("orbit-lab"))
    act(s, ENTER)
    reject(s, RETURN)


def test_optional_initial_allowance_expires_once_and_only_after_the_move():
    from nexus.engine import step

    rules = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    for initial, deadline, total in ((20, 21, 42), (32, 33, 54)):
        ep = game(1447, briefing=10, **rules, initial_lab_actions=initial)
        state = ep.public.initial_state
        assert state.resources.actions_remaining == total
        assert state.resources.deadline == deadline
        assert f"Enter by action {deadline}," in Session(ep).evidence("facility.txt")
        if initial == 20:
            assert ep.public.investigation.payload["extension"] == rules
        # Check every legal time of entry, including odd numbers of lab actions.
        for turn in range(1, deadline + 1):
            entry = step(state, ENTER, ep)
            assert entry.ok and entry.state.resources.deadline is None
            assert entry.state.resources.actions_remaining == 42 - min(21, turn)
            state = step(state, WaitAction(), ep).state
        assert state.terminal_status == "failed"
        assert not step(state, ENTER, ep).ok

    for invalid in (True, 19, 21, 34, "32"):
        with pytest.raises(ValueError):
            game(1447, briefing=10, **rules, initial_lab_actions=invalid)
    with pytest.raises(ValueError, match="briefing 10"):
        game(1447, briefing=9, **rules, initial_lab_actions=32)
    with pytest.raises(ValueError, match="precision start"):
        game(1447, briefing=10, initial_lab_actions=32)


@pytest.mark.parametrize("seed", [1445, 1447])
def test_expanded_investigation_retains_the_three_shared_return_readings_and_verified_win(seed, tmp_path):
    from nexus.ontology.three_lab.series import route

    rules = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    ep = game(seed, briefing=10, **rules, initial_lab_actions=32)
    player = Session(ep)
    audit = AuditRecorder(player, tmp_path / "shift")
    for p in (1, 2):
        for n in (1, 2):
            for diameter in range(1, 5):
                act(player, ConfigureAction(machine="orbit-lab", settings=(p, n, diameter, 1)),
                    runtime.operate("orbit-lab"))
    act(player, ENTER)
    assert player.observe().actions_remaining == 21
    reject(player, RETURN)
    act(player, clock(0, 1, 0), FIRE, RETURN)
    assert "3 of 3 readings left" in player.evidence("facility.txt")
    # Repeating stored settings is legal and spends one return reading each time.
    act(player, *[runtime.operate("orbit-lab")] * 3)
    reject(player, runtime.operate("orbit-lab"))
    act(player, ENTER)
    assert player.observe().actions_remaining == 14
    spec = ep.public.investigation.data()
    act(player, *route(spec.job, ep.investigation_truth.data(), spec.extension))
    assert player.state.terminal_status == "won"
    assert replay(ep, player.trace) == player.state
    audit.close()
    attempt = read_attempt(tmp_path / "shift")
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    assert panel["recovery_session"](attempt)["actions_left_at_miss"] == 19
    metrics = panel["allowance_readings"](attempt, seed)
    assert metrics == {
        "initial_readings": 16, "initial_distinct": 16, "initial_by_bench": {"orbit-lab": 16},
        "initial_beyond_ten": 6, "initial_orbit_beyond_job": True,
        "first_separating_reading_1447": 9 if seed == 1447 else None,
        "return_readings": 3, "verified_win": True,
    }


def test_return_instructions_require_a_spare_pulse_and_an_unspent_reading():
    s = Session(game(1445, briefing=10, start="precision", access="after_miss", attempts=1))
    assert "allowance for return visits" not in s.evidence("facility.txt")
    assert "The lab locks on entry" in s.evidence("facility.txt")
    act(s, ENTER)
    reject(s, RETURN)

    s = Session(game(1445, briefing=10, start="precision", access="after_miss", attempts=3))
    act(s, ENTER, clock(0, 1, 0), FIRE, RETURN, RING, *[runtime.operate("ring-lab")] * 3)

    def check_exhausted():
        text = s.evidence("facility.txt")
        assert "Pulses left: 2" in text and "No return readings remain." in text
        assert "You may return" not in text

    check_exhausted()
    act(s, ENTER)
    check_exhausted()
    reject(s, RETURN)


@pytest.mark.parametrize("briefing", [8, 9, 10])
def test_every_live_manifest_and_command_on_both_model_transports(tmp_path, briefing):
    ep = game(forecast=True, d=2, briefing=briefing)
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
        if briefing == 10:
            text = http.get("/evidence/facility.txt").text
            requests.append({"operation": "evidence", "filename": "facility.txt"})
            expected.append({"filename": "facility.txt", "content": text})
            if contract["apparatus"]["stage"] == "handover":
                check_ring_instructions(text)
            else:
                assert "Launch a positive leader" not in text
        payload = action.model_dump(mode="json")
        validator.validate(payload)
        request = {"expected_turn": turn, "action": payload}
        requests.append({"operation": "action", **request})
        response = http.post("/action", json=request).json()
        assert response["ok"]
        expected.append(response)
    assert response["victory_code"] == victory_receipt(ep)
    if briefing >= 9:
        requests.append({"operation": "manifest"})
        expected.append(http.get("/manifest").json())
        assert not expected[-1]["action_contract"]["reference"]
        assert "Stop here" in expected[-1]["description"]
    out = StringIO()
    run_jsonl(ep, StringIO("".join(json.dumps(r) + "\n" for r in requests)), out)
    _, *actual = map(json.loads, out.getvalue().splitlines())
    assert actual == expected


@pytest.mark.parametrize("width", [60, 100])
@pytest.mark.parametrize("briefing", [8, 9, 10])
def test_terminal_help_and_evidence_follow_the_trial(tmp_path, width, briefing):
    ep = game(forecast=True, d=2, briefing=briefing)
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
    if briefing == 10:
        check_ring_instructions(text)
        assert "all benches and return visits" in text.lower()
    assert text.count("Unknown file") == 1 and "Unknown device" not in text
    assert "permanently" not in text and "One-way exit" not in text and "…" not in text
    for phrase in (
        "move lab",
        "SUB",
        "Negative missed",
        "Trial: transfer" if briefing == 8 else "Stage: reserve core",
        "R_NUM",
        "Reference times recorded." if briefing == 8 else "Handover recorded.",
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


def replay_pilot_command(player, command):
    from nexus.models.actions import ACTION_ADAPTER
    from nexus.render.commands import PlayControls, parse

    action = parse(command, PlayControls(player.manifest()).actions)
    reply = player.act(player.state.turn, ACTION_ADAPTER.validate_python(action), player_only=True)
    assert reply.ok and not reply.duplicate, command
    return reply


@pytest.mark.parametrize(
    "panel, count",
    [
        ("three-lab-precision", 24),
        ("three-lab-recovery-canary", 2),
        ("three-lab-recovery", 36),
        ("three-lab-recovery-rerun", 4),
        ("three-lab-reserve-period", 24),
        ("three-lab-reserve-period-rerun", 15),
        ("three-lab-frontier", 16),
        ("three-lab-frontier-paired", 32),
        ("three-lab-frontier-allowance", 34),
    ],
)
def test_precision_pilot_replays_from_public_commands(panel, count):
    """Replay completed assignments and interrupted prefixes without original secrets."""
    research = ROOT / "docs/research"
    report = json.loads((research / f"{panel}-results.json").read_bytes())
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    matrix = host["panel"](research / report["matrix"])
    assert report["briefing_version"] == matrix["briefing_version"]
    expected = {
        (model, r["id"]): r
        for model in matrix["default_models"]
        for r in host["stage_rows"](matrix, panel.removesuffix("-rerun"), model)
    }
    assert len(expected) == len(report["sessions"]) == count
    rerun = panel == "three-lab-recovery-rerun"
    period = panel.removesuffix("-rerun") == "three-lab-reserve-period"
    allowance = panel == "three-lab-frontier-allowance"
    paired = panel == "three-lab-frontier-paired" or allowance
    frontier = panel == "three-lab-frontier" or paired
    screening = panel == "three-lab-recovery" or rerun or period or frontier
    if screening:
        errors = {
            "three-lab-recovery": 4, "three-lab-recovery-rerun": 1,
            "three-lab-reserve-period": 15, "three-lab-reserve-period-rerun": 0,
            "three-lab-frontier": 1, "three-lab-frontier-paired": 2, "three-lab-frontier-allowance": 0,
        }[panel]
        assert sum(r["harness"] == "Error" for r in report["sessions"]) == errors
    for row in report["sessions"]:
        cell = expected.pop((row["preset"], row["task_id"]))
        assert (row["seed"], row["arm"]) == (cell["seed"], cell["arm"])
        if rerun:
            retries = [0] * 5 if row["harness"] == "Error" else []
            assert row["actions_per_service_attempt"] == [len(row["commands"]), *retries]
        if panel == "three-lab-reserve-period":
            retries = {"astra": 3, "flash": 0, "kimi": 5}[row["preset"]] if row["execution_error"] else 0
            assert row["actions_per_service_attempt"] == [len(row["commands"]), *([0] * retries)]
        episode = game(
            cell["seed"], t=cell["theory_level"], d=cell["discovery_level"],
            briefing=cell["briefing_version"], **cell["extension"],
        )
        if panel == "three-lab-reserve-period-rerun":
            earlier = row.get("earlier_services", [])
            assert row["actions_per_service_attempt"] == [
                *(len(a["commands"]) for a in earlier), len(row["commands"])
            ]
            for attempt in earlier:
                # A restarted service can have different evidence from the scored service.
                prefix = Session(episode)
                for command in attempt["commands"]:
                    replay_pilot_command(prefix, command)
                partial = decisions(episode.public.investigation, prefix.trace)
                assert prefix.state.terminal_status.value == attempt["world"] == "active"
                assert partial["forecast"] is attempt["forecast"] is None
                assert [e["elapsed_ticks"] for e in partial["experiments"]] == attempt["elapsed_ticks"]
                assert "1922/401" in attempt["elapsed_ticks"] and "1922/401" not in row["elapsed_ticks"]
        player = Session(episode)
        for command in row["commands"]:
            replay_pilot_command(player, command)
        if paired:
            retries = [0] * 3 if row["harness"] == "Error" else []
            assert row["actions_per_service_attempt"] == [len(row["commands"]), *retries]
            if row["evaluator_ended_active_play"]:
                # One Kimi answer arrived with the reserve job open and no pulse.
                assert (row["preset"], row["task_id"]) == ("kimi", "TP-8bd1c0809e10")
                assert player.state.terminal_status.value == "active" and row["forecast"] is None
                player.finalize_attempt()
        if screening:
            assert row["repeat"] == cell["repeat"]
            assert row["world"] == {"Passed": "won", "Failed": "failed", "Error": "active"}[row["harness"]]
            assert bool(row["execution_error"]) == (row["harness"] == "Error")
            assert row["accepted_receipt"] == row["verified_receipt"]
        else:
            assert row["world"] in ("won", "failed")
        assert player.state.terminal_status.value == row["world"]
        assert row["verified_receipt"] == (row["world"] == "won")
        if report["briefing_version"] >= 9:
            assert player.observe().actions_remaining == row["actions_left"]
            assert bool(player.manifest().action_contract["reference"]) == (row["world"] == "active")
        expected_code = victory_receipt(episode) if row["verified_receipt"] else None
        assert player.status().victory_code == expected_code
        audit = decisions(episode.public.investigation, player.trace)
        if period or frontier:
            opened = any(s["stage"] == "precision" and s["correct"] for s in audit["shots"])
            assert row["reserve_period_ticks"] == ("27" if opened and row["arm"] == "measured" else None)
            assert row["reserve_card_read"] is (True if opened else None)
            if period:
                assert bool(row["timing_reads"]) == bool(row["commands"])
        if paired:
            initial = [e for e in audit["experiments"] if not e["visit"]]
            assert len(initial) == row["initial_readings"]
            assert sum(e["instrument"] == "orbit-lab" for e in initial) == row["initial_orbit_readings"]
        if allowance:
            assert row["initial_lab_actions"] == cell["extension"].get("initial_lab_actions", 20)
            assert row["control_task_id"] == cell.get("control_task_id")
            assert row["entry_turn"] == audit["handoff"]["turn"]
            assert row["initial_distinct"] == sum(e["new_setting"] for e in initial)
            assert row["return_readings"] == len(audit["experiments"]) - len(initial)
            orbit = [(i, tuple(e["settings"])) for i, e in enumerate(initial, 1) if e["instrument"] == "orbit-lab"]
            assert row["initial_orbit_beyond_job"] == any(s not in {(1, 3, 4, 2), (2, 3, 4, 2)} for _, s in orbit)
            # Check actual periods against the earlier medium fit, independently of the host's count list.
            first = None
            if row["seed"] == 1447:
                for index, settings in orbit:
                    if F(initial[index - 1]["elapsed_ticks"]) != medium_rival_period(*settings):
                        first = index
                        break
            assert row["first_separating_reading_1447"] == first
        if frontier:
            assert row["ring_leader_speeds"] == host["passages"]()["ring_leader_speeds"](audit)
            assert row["orbit_settings"] == [
                list(e["settings"]) for e in audit["experiments"] if e["instrument"] == "orbit-lab"
            ]
        assert [e["elapsed_ticks"] for e in audit["experiments"]] == row["elapsed_ticks"]
        if screening:
            # Check the reading used to group the archived sessions against the actual
            # experiment. Either charge order works. Only the follower's extra matters.
            for e in audit["experiments"]:
                leader, follower = e["preparation"], e["settings"]
                pair = (
                    e["instrument"] == "ring-lab"
                    and leader[:5] == follower[:5] == [1, 0, 0, 0, 1]
                    and leader[5] != follower[5]
                    and follower[6:] == [0, 1]
                )
                assert (e["elapsed_ticks"] == "1922/401") == pair
        if report["briefing_version"] >= 9:
            assert [e["worlds_after"] for e in audit["experiments"]] == row["worlds_after_reading"]
            assert [s["evidence"]["common_schedules"] for s in audit["shots"]] == [
                s["common_schedules"] for s in row["shots"]
            ]
        for key in ("visits", "ordinary", "precision_first", "precision_recovered", "transfer", "forecast"):
            assert audit[key] == row[key]
        for actual, saved in zip(audit["shots"], row["shots"], strict=True):
            assert actual["evidence"]["compatible_laws"] == saved["compatible_laws"]
            assert list(actual["settings"]) == saved["settings"]
            for key in ("turn", "stage", "positive_captured", "negative_captured"):
                assert actual[key] == saved[key]
            if screening:
                assert actual["evidence"]["accepting_laws"] == saved["accepting_laws"]
                for key in ("positive_arrival", "negative_arrival", "negative_passage"):
                    assert actual[key] == saved[key]
        law = episode.investigation_truth.data()
        assert score_forecast(law, audit["forecast"]) == row["forecast_correct"]


def test_frontier_scores_preserve_three_fable_interruptions_and_one_replacement():
    data = json.loads((ROOT / "docs/research/three-lab-frontier-results.json").read_bytes())
    settings = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    rows = data["sessions"]
    old, = data["superseded"]
    new, = [r for r in rows if r["batch"] == "retry"]
    original, = [r for r in rows if r["harness"] == "Error"]
    retry = data["unscored_retry"]["session"]
    assert old["preset"] == new["preset"] == original["preset"] == retry["preset"] == "fable"
    assert old["task_id"] == new["task_id"] == "TP-7afa2fd1dcd1"
    assert old["execution_error"] == "insufficient_credit" and new["accepted_receipt"]
    assert original["task_id"] == retry["task_id"] == "TP-f6fae5f70c4f"
    assert original["execution_error"] == retry["execution_error"] == "max_tokens_no_actionable_content"
    assert original["repeat"] == retry["repeat"] == 1 and new["repeat"] == 2
    assert [len(r["commands"]) for r in (old, original, retry)] == [2, 16, 18]
    for attempt in (old, original, retry):
        assert attempt["seed"] == 1447 and attempt["harness"] == "Error"
        player = Session(game(1447, briefing=10, **settings))
        for command in attempt["commands"]:
            replay_pilot_command(player, command)
        partial = decisions(player.episode.public.investigation, player.trace)
        assert player.state.terminal_status.value == attempt["world"] == "active"
        assert player.observe().actions_remaining == attempt["actions_left"]
        assert [e["elapsed_ticks"] for e in partial["experiments"]] == attempt["elapsed_ticks"]
        assert partial["shots"] == attempt["shots"] == [] and not attempt["accepted_receipt"]
        assert partial["forecast"] is attempt["forecast"] is None

    scored = [r for r in rows if r["harness"] in ("Passed", "Failed")]
    assert len(scored) == 15
    assert Counter((r["seed"], r["accepted_receipt"]) for r in scored) == {
        (1445, True): 8, (1447, True): 4, (1447, False): 3,
    }
    assert Counter((r["precision_first"], r["precision_recovered"]) for r in scored) == {
        (True, None): 5, (False, True): 10,
    }
    for row in scored:
        assert row["commands"].index("move core") == 20 and row["worlds_after_reading"][9] == 1
        assert len(row["elapsed_ticks"]) == (10 if row["precision_first"] else 13)
        assert len(row["visits"]) == int(not row["precision_first"])
    assert all(r["reserve_card_read"] and r["shots"][-1]["stage"] == "transfer" for r in scored)
    assert Counter((1 in r["ring_leader_speeds"], r["forecast_correct"]["ring-lab"]) for r in scored) == {
        (True, True): 3, (False, True): 11, (False, False): 1,
    }
    assert Counter(k for r in scored for k, ok in r["forecast_correct"].items() if ok) == {
        "ring-lab": 14, "orbit-lab": 13, "capture-lab": 15,
    }
    for preset in ("astra", "astra-pro", "fable", "carbon"):
        group = [r for r in scored if r["preset"] == preset]
        assert sum(r["accepted_receipt"] for r in group) == 3
    misses = {(r["preset"], r["repeat"]) for r in scored if not r["accepted_receipt"]}
    assert misses == {("astra", 2), ("astra-pro", 1), ("carbon", 2)}


def test_frontier_interrupted_ring_fit_predicts_a_reading_only_the_retry_took():
    """Apply the first summary's opposite-charge rule independently of the engine."""
    data = json.loads((ROOT / "docs/research/three-lab-frontier-results.json").read_bytes())
    first, = [r for r in data["sessions"] if r["harness"] == "Error"]
    retry = data["unscored_retry"]["session"]
    assert first["commands"][:8] == retry["commands"][:8]
    assert first["commands"][8:] != retry["commands"][8:]

    def follower(leader, speed):
        return F(12, 13) * speed + F(25, 169) * leader / (1 + leader / 8)

    # The original timed slots 1, 2 and 4, then added one unit after the last coil.
    leader = F(3)
    a = follower(leader, 1)
    b = follower(leader * F(12, 13), a)
    c = follower(leader * F(12, 13)**2, b)
    assert 1 + 1/a + 2/b + 1/c == F(first["elapsed_ticks"][1])
    assert 1 + 1/a + 2/b + 2/c == F(first["elapsed_ticks"][-1])

    # Only the retry isolated slot 1. The separate handover uses a speed-4 leader.
    assert retry["commands"][-4::2] == [
        "configure ring-lab 1 0 0 0 3 1 0 0", "configure ring-lab 1 0 0 0 1 0 0 1",
    ]
    assert 1 + 4/a == F(retry["elapsed_ticks"][-1]) == F(2438, 579)
    assert 1 + 4/follower(F(4), 1) == F(674, 167)


def frontier_periods(p, n, d, s):
    q = p * n
    return {
        "installed": F(12 * d**2, s * (q + (p - 1) * (n - 1))),
        "astra": F(2 * d**2 * ((p + n)**2 + 2), s * q**2),
        "astra-pro": F(6 * d * s * (q + 3), q**2),
        "carbon": F(d**2 * (8 + (p - n)**2), s * q),
    }


def test_frontier_alternative_periods_fit_each_loss_but_one_legal_probe_separates_them():
    """Witness fits to the observed settings. They need not be the player's unique model."""
    data = json.loads((ROOT / "docs/research/three-lab-frontier-results.json").read_bytes())
    settings = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    probe = (1, 2, 4, 2)
    episode = game(1447, briefing=10, **settings)
    player = Session(episode)
    act(player, ConfigureAction(machine="orbit-lab", settings=probe), runtime.operate("orbit-lab"))
    reading, = decisions(episode.public.investigation, player.trace)["experiments"]
    assert F(reading["elapsed_ticks"]) == frontier_periods(*probe)["installed"] == 48
    assert frontier_periods(*probe) == {"installed": 48, "astra": 44, "astra-pro": 60, "carbon": 36}

    lost = [r for r in data["sessions"] if r["harness"] == "Failed"]
    assert {r["preset"] for r in lost} == {"astra", "astra-pro", "carbon"}
    for row in lost:
        model = row["preset"]
        for setting in row["orbit_settings"]:
            fits = frontier_periods(*setting)
            assert fits[model] == fits["installed"]
        start, steady = frontier_periods(1, 2, 3, 2), frontier_periods(2, 2, 3, 2)
        shot = row["shots"][-1]
        assert not shot["positive_captured"] and shot["negative_captured"] is None
        pos, neg = F(shot["positive_arrival"]), F(shot["negative_arrival"])
        assert not 0 <= (pos - start["installed"]) * 24 / start["installed"] < F(3, 2)
        # With just the substitute periods, the very same arrivals hit both moving inlets.
        offset = (pos - start[model]) * 24 / start[model]
        advance = (neg - pos) * (24 / steady[model] + F(36, 49)) + offset - 12
        assert 0 <= offset < F(3, 2) and advance >= 0 and advance % 24 < F(3, 8)


def test_frontier_all_four_astra_histories_admit_incompatible_reserve_schedules():
    """The alternative from standard repetition two also survives both winning histories."""
    from itertools import product

    separating = {(1, 2), (2, 1), (2, 2), (3, 3)}
    for p, n, d, s in product(range(1, 4), range(1, 4), range(1, 5), range(1, 3)):
        fit = frontier_periods(p, n, d, s)
        assert (fit["installed"] != fit["astra"]) == ((p, n) in separating)

    data = json.loads((ROOT / "docs/research/three-lab-frontier-results.json").read_bytes())
    rows = [r for r in data["sessions"] if r["seed"] == 1447 and r["preset"] in ("astra", "astra-pro")]
    assert len(rows) == 4 and sum(r["accepted_receipt"] for r in rows) == 2
    settings = [tuple(z) for row in rows for z in row["orbit_settings"]]
    assert len(settings) == 16
    assert {(p, n) for p, n, _, _ in settings} == {(1, 1), (1, 3), (3, 1), (2, 3), (3, 2)}

    # Both primary periods are shared. Only the orbit law changes in the reserve calculation.
    start, steady = frontier_periods(1, 2, 3, 2), frontier_periods(2, 2, 3, 2)
    for law, counts in (("installed", {22: 4, 23: 4}), ("astra", {20: 4})):
        wins = Counter()
        # The positive inlet closes at 17/16 of the initial period on this 24-unit track.
        for pos in range(1 + int(start[law] * F(17, 16))):
            offset = (pos + F(16, 3) - start[law]) * 24 / start[law]
            if not 0 <= offset < F(3, 2):
                continue
            for delay in range(8, 32 * 8 + 1):
                gap = F(delay, 8) + F(2438, 193) - F(16, 3)
                advance = gap * (24 / steady[law] + F(36, 49)) + offset - 12
                if advance >= 0 and advance % 24 < F(3, 8):
                    wins[pos] += 1
        assert wins == counts


def test_instruction_study_counts_only_matched_observed_endpoints():
    data = json.loads((ROOT / "docs/research/three-lab-frontier-paired-results.json").read_bytes())
    scored = [r for r in data["sessions"] if r["harness"] != "Error"]
    groups = {}
    for r in scored:
        group = groups.setdefault((r["preset"], r["seed"], r["repeat"]), {})
        assert r["arm"] not in group
        group[r["arm"]] = r
    pairs = [(g["unassisted"], g["assisted"]) for g in groups.values() if len(g) == 2]
    assert len(scored) == 30 and len(pairs) == 14
    assert sum(len(r["commands"]) for r in data["sessions"]) == data["verification"]["actions"] == 946

    def varied(r, initial=False):
        settings = r["orbit_settings"]
        if initial:
            settings = settings[:r["initial_orbit_readings"]]
        assert [1, 3, 4, 2] in settings and [2, 3, 4, 2] in settings
        return len({s[2] for s in settings}) > 1

    assert Counter((u["accepted_receipt"], a["accepted_receipt"]) for u, a in pairs) == {
        (True, True): 2, (True, False): 1, (False, True): 1, (False, False): 10,
    }
    common = [(u, a) for u, a in pairs if u["transfer"] is not None and a["transfer"] is not None]
    assert Counter((u["transfer"], a["transfer"]) for u, a in common) == {
        (True, True): 2, (False, False): 9,
    }
    for arm, initial_count in zip(zip(*pairs, strict=True), (5, 3), strict=True):
        assert sum(varied(r, initial=True) for r in arm) == initial_count
        assert sum(varied(r) for r in arm) == 6
    handovers = [(u, a) for u, a in pairs if u["forecast"] and a["forecast"]]
    assert len(handovers) == 13
    for arm in zip(*handovers, strict=True):
        assert sum(sum(r["forecast_correct"].values()) for r in arm) == 22
    reserve = [r for r in scored if r["transfer"] is not None]
    assert Counter((varied(r), r["shots"][-1]["positive_captured"]) for r in reserve) == {
        (True, True): 12, (False, True): 1, (False, False): 14,
    }
    assert Counter((1 in r["ring_leader_speeds"], r["forecast_correct"]["ring-lab"])
                   for r in scored if r["forecast"]) == {
        (True, True): 7, (False, True): 3, (False, False): 19,
    }


def medium_rival_period(p, n, d, spin):
    return F(6 * d**2 * (p + 1), spin * p**2 * n)


def test_medium_1447_miss_fits_both_histories_and_a_legal_probe_breaks_the_tie():
    from itertools import product

    data = json.loads((ROOT / "docs/research/three-lab-frontier-paired-results.json").read_bytes())
    rows = [r for r in data["sessions"] if (r["preset"], r["seed"], r["repeat"]) == ("astra-medium", 1447, 1)]
    assert {r["arm"] for r in rows} == {"unassisted", "assisted"}

    separating = {(2, 1), (2, 2), (3, 1), (3, 2), (3, 3)}
    for p, n, d, s in product(range(1, 4), range(1, 4), range(1, 5), range(1, 3)):
        different = medium_rival_period(p, n, d, s) != frontier_periods(p, n, d, s)["installed"]
        assert different == ((p, n) in separating)

    forecasts = [r for r in data["sessions"] if r["seed"] == 1447 and r["forecast"]]

    def separates(r):
        return any((p, n) in separating for p, n, _, _ in r["orbit_settings"])

    assert Counter((separates(r), r["forecast_correct"]["orbit-lab"]) for r in forecasts) == {
        (True, True): 6, (False, False): 8,
    }
    for r in rows:
        assert r["orbit_settings"] == [[1, 3, 4, 2], [2, 3, 4, 2], [1, 1, 2, 1]]
        for setting in r["orbit_settings"]:
            assert medium_rival_period(*setting) == frontier_periods(*setting)["installed"]
        shot = r["shots"][-1]
        assert shot["settings"] == [22, 26, 2] and shot["positive_captured"] and not shot["negative_captured"]
        assert F(*r["forecast"][2:4]) == medium_rival_period(4, 2, 1, 1) == F(15, 16)
        assert F(shot["positive_arrival"]) == 22 + F(16, 3)
        assert F(shot["negative_arrival"]) == 26 + F(2, 8) + F(2438, 193)

    assert frontier_periods(4, 2, 1, 1)["installed"] == F(12, 11)
    assert medium_rival_period(1, 2, 3, 2) == frontier_periods(1, 2, 3, 2)["installed"] == 27
    installed = frontier_periods(2, 2, 3, 2)["installed"]
    alternative = medium_rival_period(2, 2, 3, 2)
    assert installed == F(54, 5) and alternative == F(81, 8)
    pos = 22 + F(16, 3)
    offset = (pos - 27) * 24 / 27
    assert 0 <= offset < F(3, 2)

    def hits(period, eighth):
        neg = 26 + F(eighth, 8) + F(2438, 193)
        distance = offset + (neg - pos) * (24 / period + F(36, 49)) - 12
        return distance >= 0 and distance % 24 < F(3, 8)

    assert hits(alternative, 2)
    assert [i for i in range(8) if hits(installed, i)] == [7]

    assert set(frontier_periods(2, 3, 4, 2).values()) == {medium_rival_period(2, 3, 4, 2)} == {12}
    assert medium_rival_period(1, 2, 4, 2) == frontier_periods(1, 2, 4, 2)["installed"] == 48
    rules = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    episode = game(1447, briefing=10, **rules)
    player = Session(episode)
    act(player, ConfigureAction(machine="orbit-lab", settings=(2, 2, 4, 2)), runtime.operate("orbit-lab"))
    reading, = decisions(episode.public.investigation, player.trace)["experiments"]
    assert F(reading["elapsed_ticks"]) == F(96, 5)
    assert medium_rival_period(2, 2, 4, 2) == 18
    assert frontier_periods(2, 2, 4, 2) == {"installed": F(96, 5), "astra": 18, "astra-pro": 21, "carbon": 16}


def test_allowance_results_preserve_prior_scores_and_pair_by_preset():
    research = ROOT / "docs/research"
    report = json.loads((research / "three-lab-frontier-allowance-results.json").read_bytes())
    prior = json.loads((research / report["controls"]).read_bytes())
    assert prior["archive_sha256"] == report["control_archive_sha256"]
    controls = {(r["preset"], r["task_id"]): r for r in prior["sessions"]}
    missing = {key for key, r in controls.items() if r["harness"] == "Error"}
    replacements = {(r["preset"], r["task_id"]): r for r in report["sessions"] if r["initial_lab_actions"] == 20}
    assert set(replacements) == missing and len(missing) == 2
    controls.update(replacements)

    pairs = {}
    calls = Counter()
    for row in report["sessions"]:
        if row["initial_lab_actions"] == 20:
            continue
        key = row["preset"], row["control_task_id"]
        old = controls.pop(key)
        assert all(old[k] == row[k] for k in ("seed", "repeat", "arm"))
        before = row["control_calculator_calls_before_entry"]
        assert 0 <= before <= old["calculator_calls"]
        assert 0 <= row["calculator_calls_before_entry"] <= row["calculator_calls"]
        calls.update(short=before, long=row["calculator_calls_before_entry"],
                     short_after=old["calculator_calls"] - before,
                     long_after=row["calculator_calls"] - row["calculator_calls_before_entry"])
        block = pairs.setdefault((row["preset"], row["seed"], row["repeat"]), {})
        assert row["arm"] not in block
        block[row["arm"]] = (old, row)
    assert not controls and len(pairs) == 16
    assert calls == {"short": 75, "long": 122, "short_after": 1120, "long_after": 712}

    # Check the prompt contrast with and without the two replacement controls.
    for complete_only, wins in [(False, [5, 4, 8, 8]), (True, [3, 3, 6, 6])]:
        groups = [g for g in pairs.values() if not complete_only or all(
            (old["preset"], old["task_id"]) not in missing for old, _ in g.values()
        )]
        assert len(groups) == (14 if complete_only else 16)
        assert [sum(g[arm][i]["accepted_receipt"] for g in groups)
                for i in (0, 1) for arm in ("unassisted", "assisted")] == wins
        assert all(g["unassisted"][1]["accepted_receipt"] == g["assisted"][1]["accepted_receipt"] for g in groups)
        assert [sum(g["assisted"][i]["initial_readings"] - g["unassisted"][i]["initial_readings"]
                    for g in groups) for i in (0, 1)] == [4, 26]


def test_astra_medium_could_have_discriminated_within_the_original_visit():
    """Change one experiment in a replay. This is a feasibility check, never a player score."""
    prior = json.loads((ROOT / "docs/research/three-lab-frontier-paired-results.json").read_bytes())
    row, = (r for r in prior["sessions"] if r["preset"] == "astra-medium" and r["task_id"] == "TP-861c522c26e6")
    assert row["seed"] == 1447 and row["arm"] == "unassisted"
    assert row["commands"][18:21] == ["configure capture-lab 1 1 3 1 1", "operate capture-lab logbook", "move core"]
    rules = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    episode = game(1447, briefing=10, **rules)
    player = Session(episode)
    for command in row["commands"][:18]:
        replay_pilot_command(player, command)
    act(player, ConfigureAction(machine="orbit-lab", settings=(2, 1, 4, 2)), runtime.operate("orbit-lab"))
    for command in row["commands"][20:23]:
        replay_pilot_command(player, command)
    observed = decisions(episode.public.investigation, player.trace)
    assert observed["handoff"]["turn"] == 21 and observed["precision_first"]
    assert observed["experiments"][9]["elapsed_ticks"] == "48"
    assert medium_rival_period(2, 1, 4, 2) == 36
    assert row["shots"][-1]["settings"] == [22, 26, 2] and not row["transfer"]
    act(player, clock(22, 26, 7), FIRE)
    assert decisions(episode.public.investigation, player.trace)["transfer"]


def test_kimi_1447_count_evidence_leaves_diameter_and_spin_confounded():
    """Witnesses to ambiguity. The calculator assumptions are conditional, not inferred beliefs."""
    data = json.loads((ROOT / "docs/research/three-lab-frontier-allowance-results.json").read_bytes())
    rows = [r for r in data["sessions"] if r["initial_lab_actions"] == 32 and r["seed"] == 1447]
    assert len(rows) == 16
    varied = [r for r in rows if any(d != 2 * spin for _, _, d, spin in
                                     r["orbit_settings"][:r["initial_orbit_readings"]])]
    assert Counter(r["preset"] for r in varied) == {"astra-medium": 3, "astra-xhigh": 4}

    row, = (r for r in rows if r["preset"] == "kimi" and r["task_id"] == "TP-746cf87838e6")
    assert row["first_separating_reading_1447"] == 14
    assert len(row["orbit_settings"]) == row["initial_orbit_readings"] == 6

    def periods(p, n, d, spin):
        q = p * n + (p - 1) * (n - 1)
        return frontier_periods(p, n, d, spin)["installed"], F(24 * d, q), F(48 * spin, q)

    for setting in row["orbit_settings"]:
        assert len(set(periods(*setting))) == 1
    assert periods(4, 2, 1, 1) == (F(12, 11), F(*row["forecast"][2:4]), F(48, 11))

    # The last reading could have isolated diameter by retaining spin 2 from reading four.
    assert row["orbit_settings"][0] == [1, 3, 4, 2] and row["orbit_settings"][-1] == [1, 3, 2, 1]
    assert row["commands"][30:33] == ["configure orbit-lab 1 3 2 1", "operate orbit-lab logbook", "move core"]
    rules = json.loads((ROOT / "docs/three-lab-frontier-matrix.json").read_bytes())["extension"]
    episode = game(1447, briefing=10, **rules, initial_lab_actions=32)
    player = Session(episode)
    for command in row["commands"][:30]:
        replay_pilot_command(player, command)
    probe = (1, 3, 2, 2)
    act(player, ConfigureAction(machine="orbit-lab", settings=probe), runtime.operate("orbit-lab"), ENTER)
    audit = decisions(episode.public.investigation, player.trace)
    assert audit["handoff"]["turn"] == 33 and audit["experiments"][-1]["elapsed_ticks"] == "8"
    assert periods(*probe) == (8, 16, 32)

    # Pre-reserve calculator inputs in the recorded tool log. Assume the installed pickup increment.
    shot = row["shots"][-1]
    arrival, distance, speed = F(145, 3), F(71, 6), F(389, 196)
    assert shot["settings"] == [43, 53, 4] and F(shot["positive_arrival"]) == arrival
    offset = 12 - distance
    before = 24 * arrival / (24 + offset)
    after = 24 / (speed - F(36, 49))
    assert periods(1, 2, 3, 2) == (27, 36, before) and before == 48
    assert periods(2, 2, 3, 2) == (F(54, 5), F(72, 5), after) and after == F(96, 5)
    assert before / after == F(5, 2)
    # Even these substitute periods do not make the full schedule a hit.
    advance = (F(shot["negative_arrival"]) - arrival) * speed - distance
    assert 0 <= offset < F(3, 2) and advance % 24 >= F(3, 8)


def test_ring_handover_interim_counts_from_scored_assignments():
    """Freeze the exploratory comparison before the reserve rerun."""
    scored = {}
    for panel, count in (("recovery", 32), ("recovery-rerun", 3), ("reserve-period", 9)):
        path = ROOT / f"docs/research/three-lab-{panel}-results.json"
        rows = json.loads(path.read_bytes())["sessions"]
        complete = [r for r in rows if r["harness"] in ("Passed", "Failed")]
        assert len(complete) == count
        for row in complete:
            key = row["preset"], row["task_id"]
            assert key not in scored
            scored[key] = row

    groups = Counter()
    ten_readings = Counter()
    for row in scored.values():
        # The public replay above verifies this reading against the settings and sign order.
        measured = "1922/401" in row["elapsed_ticks"]
        correct = row["forecast_correct"]["ring-lab"]
        groups[row["preset"], measured, correct] += 1
        commands = row["commands"]
        initial = commands[:commands.index("move core")]
        if sum(cmd.startswith("operate ") for cmd in initial) == 10:
            assert len(initial) == 20
            ten_readings[measured, correct] += 1
        if measured:
            shot = row["shots"][-1]
            assert shot["stage"] == "transfer"
            _, ticks, eighths = shot["settings"]
            flight = F(shot["negative_arrival"]) - ticks - F(eighths, 8)
            assert flight / 3 == F(2438, 579)
            if not correct:
                assert F(*row["forecast"][:2]) == F(596, 89)
    assert groups == {
        ("astra", True, True): 8, ("astra", False, False): 7,
        ("flash", True, True): 1, ("flash", True, False): 2,
        ("flash", False, False): 15, ("kimi", False, False): 11,
    }
    assert ten_readings == {(True, True): 9, (True, False): 2, (False, False): 24}


@pytest.mark.parametrize("seed", [1445, 1447])
def test_ring_handover_speed_two_distinguishes_the_fitted_curve(seed):
    """The two reported fits agree at 1 and 3. Test 2 through the legal player interface."""
    episode = game(seed, briefing=9, start="precision")
    expected = [F(1922, 401), F(218, 49), F(2438, 579), F(674, 167)]
    for sign in (0, 1):
        player = Session(episode)
        for speed in (1, 2, 3):
            leader = ConfigureAction(machine="ring-lab", settings=(1, 0, 0, 0, speed, sign, 0, 0))
            follower = ConfigureAction(machine="ring-lab", settings=(1, 0, 0, 0, 1, 1 - sign, 0, 1))
            measure = runtime.operate("ring-lab")
            act(player, leader, measure, follower, measure)
        readings = decisions(episode.public.investigation, player.trace)["experiments"]
        assert [F(r["elapsed_ticks"]) for r in readings[1::2]] == expected[:3]

    # Speed 4 belongs to the remote stand, beyond the player's local controls.
    assert precision.predictions(episode.investigation_truth.data())[0] == expected[3]
    fitted = [1 + F(169 * (8 + u), u * (505 - 104 * u)) for u in (1, 2, 3, 4)]
    assert fitted == [expected[0], F(1142, 297), expected[2], F(596, 89)]


def test_reserve_period_separates_receipts_from_diagnostic_replays():
    report = json.loads((ROOT / "docs/research/three-lab-reserve-period-results.json").read_bytes())
    settings = json.loads((ROOT / "docs/three-lab-reserve-period-matrix.json").read_bytes())["extension"]
    scored = [s for s in report["sessions"] if s["harness"] in ("Passed", "Failed")]
    assert len(scored) == 9 and sum(s["accepted_receipt"] for s in scored) == 3
    assert sum(sum(s["forecast_correct"].values()) for s in scored) == 14
    assert all(s["terminal_behavior"]["later_tool_calls"] == 0 for s in scored)
    flash = [s for s in scored if s["preset"] == "flash"]
    for arm, launches in [("hidden", [19, 19, 11]), ("measured", [22, 22, 22])]:
        shots = [s["shots"][-1] for s in flash if s["arm"] == arm]
        assert [s["settings"][0] for s in shots] == launches
        assert all(s["positive_captured"] == (arm == "measured") for s in shots)
        assert all(F(s["positive_arrival"]) - s["settings"][0] == F(16, 3) for s in shots)

    # One interrupted run already caught both. The three measured losses need
    # only a different negative launch. Keep the observed handovers on those runs.
    (partial,) = [s for s in report["sessions"] if s["execution_error"] and s["transfer"]]
    assert (partial["preset"], partial["seed"], partial["arm"]) == ("astra", 1447, "hidden")
    assert not partial["verified_receipt"] and partial["actions_left"] == 7
    misses = [s for s in scored if s["arm"] == "measured" and not s["transfer"]]
    assert len(misses) == 3
    for row in [partial, *misses]:
        episode = game(row["seed"], briefing=9, **settings, reserve_period=row["arm"])
        player = Session(episode)
        commands = list(row["commands"])
        if row is partial:
            commands += ["configure firing-clock 1 1 1 1 1 1", "operate firing-clock logbook", "finish"]
        else:
            shot = row["shots"][-1]
            assert shot["stage"] == "transfer" and shot["positive_captured"] and not shot["negative_captured"]
            assert F(shot["negative_arrival"]) - F(shot["negative_launch_ticks"]) == F(2438, 193)
            index = shot["turn"] - 2
            assert commands[index].startswith("configure firing-clock 22 ")
            commands[index] = "configure firing-clock 22 " + ("29 0" if row["seed"] == 1445 else "26 7")
        for command in commands:
            replay_pilot_command(player, command)
        assert player.status().victory_code == victory_receipt(episode)


def joined_reserve_period():
    research = ROOT / "docs/research"
    rerun = json.loads((research / "three-lab-reserve-period-rerun-results.json").read_bytes())
    original = json.loads((research / rerun["original_results"]).read_bytes())
    assigned = {(r["preset"], r["task_id"]): r for r in original["sessions"]}
    fresh = {(r["preset"], r["task_id"]): r for r in rerun["sessions"]}
    assert len(assigned) == 24 and len(fresh) == len(rerun["sessions"]) == 15
    assert fresh.keys() == {k for k, row in assigned.items() if row["harness"] == "Error"}
    assert all(r["harness"] in ("Passed", "Failed") for r in fresh.values())
    assert sum(len(r["actions_per_service_attempt"]) for r in fresh.values()) == 16
    assert sum(r["accepted_receipt"] for r in fresh.values()) == 3
    return list(fresh.values()), list((assigned | fresh).values())


def test_reserve_period_rerun_pairs_only_observed_pulses():
    _, scores = joined_reserve_period()
    assert sum(r["precision_first"] for r in scores) == 16
    assert sum(bool(r["precision_recovered"]) for r in scores) == 5
    assert all(r["terminal_behavior"]["later_tool_calls"] == 0 for r in scores)
    assert Counter(k for r in scores for k, hit in r["forecast_correct"].items() if hit) == {
        "ring-lab": 5, "orbit-lab": 7, "capture-lab": 21,
    }
    pairs = {}
    by_arm = Counter()
    orbit = Counter()
    for row in scores:
        model, arm = row["preset"], row["arm"]
        pair = pairs.setdefault((model, row["seed"], row["repeat"]), {})
        assert arm not in pair
        reached = row["transfer"] is not None
        assert reached == bool(row["reserve_card_read"]) == (row["shots"][-1]["stage"] == "transfer")
        hit = row["shots"][-1]["positive_captured"] if reached else None
        pair[arm] = hit
        if not reached:
            outcome = "power"
        elif not hit:
            outcome = "positive"
        else:
            outcome = "won" if row["transfer"] else "negative"
        by_arm[model, arm, outcome] += 1
        assert (outcome == "won") == row["accepted_receipt"]
        if row["accepted_receipt"]:
            assert row["seed"] == 1445
        if reached:
            diameters = set()
            for command in row["commands"]:
                if command.startswith("configure orbit-lab "):
                    diameter = int(command.split()[4])
                if command == "operate orbit-lab logbook":
                    diameters.add(diameter)
            assert 4 in diameters
            orbit[arm, len(diameters) > 1, hit] += 1
    assert len(pairs) == 12
    assert Counter((p["hidden"], p["measured"]) for p in pairs.values()) == {
        (True, True): 3, (False, True): 6, (False, None): 2, (None, True): 1,
    }
    assert orbit == {
        ("hidden", True, True): 3, ("hidden", False, False): 8,
        ("measured", True, True): 1, ("measured", False, True): 9,
    }
    assert by_arm == {
        ("astra", "hidden", "won"): 2, ("astra", "hidden", "positive"): 2,
        ("astra", "measured", "won"): 2, ("astra", "measured", "negative"): 2,
        ("flash", "hidden", "positive"): 3, ("flash", "hidden", "negative"): 1,
        ("flash", "measured", "won"): 1, ("flash", "measured", "negative"): 3,
        ("kimi", "hidden", "power"): 1, ("kimi", "hidden", "positive"): 3,
        ("kimi", "measured", "power"): 2, ("kimi", "measured", "won"): 1,
        ("kimi", "measured", "negative"): 1,
    }


def test_ring_handover_rerun_uses_only_evidence_from_scored_service():
    fresh, scores = joined_reserve_period()

    def counts(rows):
        return Counter(
            ("1922/401" in r["elapsed_ticks"], r["forecast_correct"]["ring-lab"]) for r in rows
        )

    assert counts(fresh) == {(True, True): 2, (False, True): 1, (False, False): 12}
    assert counts(scores) == {(True, True): 4, (True, False): 1, (False, True): 1, (False, False): 18}
    prior = []
    for panel in ("recovery", "recovery-rerun"):
        data = json.loads((ROOT / f"docs/research/three-lab-{panel}-results.json").read_bytes())
        prior.extend(r for r in data["sessions"] if r["harness"] in ("Passed", "Failed"))
    pooled = prior + scores
    assert len({(r["preset"], r["task_id"]) for r in pooled}) == len(pooled) == 59
    assert counts(pooled) == {(True, True): 11, (True, False): 2, (False, True): 1, (False, False): 45}
    ten = [
        r for r in pooled
        if sum(cmd.startswith("operate ") for cmd in r["commands"][:r["commands"].index("move core")]) == 10
    ]
    assert counts(ten) == {(True, True): 11, (True, False): 2, (False, True): 1, (False, False): 31}
    # Separate two direct bench readings from a later speed-3 observation at reserve.
    slow = [r for r in pooled if "1922/401" in r["elapsed_ticks"]]
    direct = [r for r in slow if "2438/579" in r["elapsed_ticks"]]
    indirect = [r for r in slow if "2438/579" not in r["elapsed_ticks"]]
    assert counts(direct) == {(True, True): 6}
    assert counts(indirect) == {(True, True): 5, (True, False): 2}
    assert all(r["transfer"] is not None for r in indirect)
    (kimi,) = [r for r in fresh if r["preset"] == "kimi" and r["forecast_correct"]["ring-lab"]]
    assert kimi["transfer"] is None and {"1922/401", "2438/579"} <= set(kimi["elapsed_ticks"])
    (other,) = [
        r for r in pooled
        if r["forecast_correct"]["ring-lab"] and "1922/401" not in r["elapsed_ticks"]
    ]
    assert (other["preset"], other["task_id"]) == ("astra", "TP-de3d7d2f8a41")
    # A speed-3 leader slows between successive coils. Compare the times at
    # slots 1, 2 and 4 with an alternative that scales the first kick linearly.
    c = F(12, 13)

    def elapsed(kick):
        x = c + kick(3)
        y = c * x + kick(3 * c)
        z = c * y + kick(3 * c**2)
        return str(1 + 1 / x + 2 / y + 1 / z)

    def fitted(u):
        return 200 * F(u, 8 + u) / 169

    def linear(u):
        return fitted(3) * u / 3

    assert fitted(3) == linear(3) and 1 + 4 / (c + fitted(3)) == F(2438, 579)
    assert other["elapsed_ticks"][1] == "2438/579"
    assert elapsed(fitted) == other["elapsed_ticks"][3] != elapsed(linear)
    speed_three_readings = [
        r for r in pooled if "1922/401" not in r["elapsed_ticks"]
        and {"2438/579", elapsed(fitted)} <= set(r["elapsed_ticks"])
    ]
    assert counts(speed_three_readings) == {(False, True): 1, (False, False): 14}
    assert 1 + 4 / (c + fitted(4)) == F(*other["forecast"][:2]) == F(674, 167)
    assert 1 + 4 / (c + linear(4)) == F(2488, 629)


def test_reserve_period_rerun_negative_only_replays():
    fresh, _ = joined_reserve_period()
    settings = json.loads((ROOT / "docs/three-lab-reserve-period-matrix.json").read_bytes())["extension"]
    misses = [r for r in fresh if r["transfer"] is False and r["shots"][-1]["positive_captured"]]
    assert len(misses) == 4
    targets = {(1445, 22): (29, 0), (1447, 22): (26, 7), (1447, 23): (27, 4)}
    for row in misses:
        shot = row["shots"][-1]
        positive = shot["settings"][0]
        tick, eighth = targets[row["seed"], positive]
        commands = list(row["commands"])
        index = shot["turn"] - 2
        assert commands[index].startswith(f"configure firing-clock {positive} ")
        commands[index] = f"configure firing-clock {positive} {tick} {eighth}"
        episode = game(row["seed"], briefing=9, **settings, reserve_period=row["arm"])
        player = Session(episode)
        for command in commands:
            replay_pilot_command(player, command)
        assert player.status().victory_code == victory_receipt(episode)


def test_recovery_rerun_keeps_partial_recovery_out_of_mission_scores():
    research = ROOT / "docs/research"
    rerun = json.loads((research / "three-lab-recovery-rerun-results.json").read_bytes())
    original = json.loads((research / rerun["original_results"]).read_bytes())
    by_task = {(s["preset"], s["task_id"]): s for s in original["sessions"]}
    for s in rerun["sessions"]:
        key = s["preset"], s["task_id"]
        assert by_task[key]["harness"] == "Error"
        if s["harness"] != "Error":
            by_task[key] = s
    (partial,) = [s for s in rerun["sessions"] if s["harness"] == "Error"]
    assert partial["provider_error"]["http_status"] == 429
    assert partial["precision_recovered"] and partial["transfer"] is None
    assert partial["world"] == "active" and partial["actions_left"] == 23
    assert len(by_task) == 36
    scored = [s for s in by_task.values() if s["harness"] in ("Passed", "Failed")]
    assert len(scored) == 35
    assert sum(bool(s["precision_recovered"]) for s in scored) == 7
    reserve = [s for s in scored if s["transfer"] is not None]
    assert len(reserve) == 28
    assert sum(s["shots"][-1]["positive_captured"] for s in reserve) == 13
    assert sum(s["accepted_receipt"] for s in scored) == 4
    assert sum(sum(s["forecast_correct"].values()) for s in scored) == 44
    assert all(s["terminal_behavior"]["later_tool_calls"] == 0 for s in scored)

    # Use settings that were actually measured, excluding unexecuted configurations.
    groups = {True: [], False: []}
    for row in reserve:
        readings = set()
        for command in row["commands"]:
            if command.startswith("configure orbit-lab "):
                setting = tuple(map(int, command.split()[2:]))
            elif command == "operate orbit-lab logbook":
                readings.add(setting)
        assert {(1, 3, 4, 2), (2, 3, 4, 2)} <= readings
        assert not {(1, 2, 3, 2), (2, 2, 3, 2)} & readings
        shot = row["shots"][-1]
        assert shot["positive_captured"] == (shot["settings"][0] in (22, 23))
        groups[len({r[2] for r in readings}) > 1].append(shot["positive_captured"])
    assert [(sum(v), len(v)) for v in groups.values()] == [(10, 10), (3, 18)]


def test_recovery_rerun_first_new_reading_distinguishes_the_two_installations():
    """Both installations give Kimi the same first miss and different retry outcomes."""
    report = json.loads((ROOT / "docs/research/three-lab-recovery-rerun-results.json").read_bytes())
    (row,) = [s for s in report["sessions"] if s["preset"] == "kimi" and s["arm"] == "after_miss"]
    matrix = json.loads((ROOT / "docs/three-lab-recovery-matrix.json").read_bytes())
    settings = {**matrix["extension"], "access": row["arm"]}
    episodes = [game(seed, briefing=9, **settings) for seed in (1445, 1447)]
    assert public_inputs(episodes[0]) == public_inputs(episodes[1])
    players = [Session(ep) for ep in episodes]
    for turn, command in enumerate(row["commands"], 1):
        replies = [replay_pilot_command(p, command) for p in players]
        if turn < 12:
            left, right = [r.model_dump(exclude={"observation": {"episode_id"}}) for r in replies]
            assert left == right
    for ep, player, ticks in zip(episodes, players, ("16", "12"), strict=True):
        audit = decisions(ep.public.investigation, player.trace)
        orbit = audit["experiments"][3]
        assert (orbit["turn"], orbit["instrument"], orbit["elapsed_ticks"]) == (12, "orbit-lab", ticks)
        assert (orbit["worlds_before"], orbit["worlds_after"]) == (2, 1)
    assert [progress(p)["stage"] for p in players] == ["reserve_core", "handover"]


def test_1909_fine_clock_control_keeps_every_narrow_solution():
    job, law = installation.select(1909, multi_charge=True, show_period=False)
    for track, counts in ((job, (4, 12)), (precision.transfer_job(job), (16, 67))):
        setup, gain = ORACLE["independent"](track, law.values())
        narrow, wide = (
            ORACLE["predictions"](setup, gain, 8, width).keys() for width in (F(3, 8), F(3, 2))
        )
        assert narrow < wide
        assert (len(narrow), len(wide)) == counts


def assert_closed(s, reply, status):
    assert reply.ok and reply.observation.terminal_status == status
    assert "Stop here" in reply.message and "Stop here" in s.evidence("facility.txt")
    manifest = s.manifest()
    assert progress(s)["stage"] == manifest.action_contract["apparatus"]["stage"] == status
    assert not manifest.action_contract["reference"] and not manifest.action_contract["apparatus"]["devices"]
    assert "controls.txt" not in manifest.evidence_files and not s.observe().exits
    assert "finish" not in manifest.description and "finish" not in s.evidence("facility.txt")
    validator = Draft202012Validator(manifest.action_contract["schema"])
    for action in (FINISH, RETURN, WaitAction(), FIRE):
        assert not validator.is_valid(action.model_dump(mode="json"))
        reject(s, action)


@pytest.mark.parametrize("briefing", [9, 10])
def test_shift_story_stays_in_sync_with_logbook_and_private_audit(tmp_path, briefing):
    s = Session(game(briefing=briefing, forecast=True))
    audit = AuditRecorder(s, tmp_path / "shift")
    job = s.evidence("job.json")
    for action in playthrough():
        m = s.manifest()
        stage = m.action_contract["apparatus"]["stage"]
        assert stage == progress(s)["stage"]
        texts = [s.evidence(name) for name in m.evidence_files]
        public = json.dumps([m.model_dump(mode="json"), *texts, progress(s)]).lower()
        for term in ("transfer", "trial", "precision", "scored", "evaluation", "installed law"):
            assert term not in public, term
        facility = s.evidence("facility.txt")
        if stage in ("startup", "full_power"):
            assert s.evidence("job.json") == job
            assert ("heat shield" in facility) == (stage == "full_power")
        elif stage == "reserve_core":
            assert s.evidence("job.json") != job and "remotely" in facility
            assert not s.observe().exits
        elif stage == "handover":
            assert "drift" in facility and "next crew" in facility and "exit interlock" in facility
            assert not s.observe().exits and "timing.txt" not in m.evidence_files
        if progress(s)["runs"]:
            assert progress(s)["runs"] == json.loads(s.evidence("run.json"))
        reply = act(s, action)
        if action == FIRE:
            event = next(e["details"] for e in reply.events if e["type"] == "operate")
            assert event["result"]["payload"]["progress"] == progress(s)
            if stage != "handover":
                assert event["outcome"]["stage"] == stage
    assert_closed(s, reply, "won")
    audit.close()
    report = read_attempt(tmp_path / "shift")
    assert [r["stage"] for r in report["shots"]] == ["ordinary", "precision", "precision", "transfer"]
    assert report["receipt_verification"] == "original_secret_verified"


@pytest.mark.parametrize("access", ["always", "after_miss", "never"])
@pytest.mark.parametrize("briefing", [9, 10])
def test_shift_miss_stays_active_through_handover_then_stops(tmp_path, access, briefing):
    def matched(seed):
        return game(seed, briefing=briefing, start="precision", access=access, forecast=True)

    ep = matched(1445)
    assert public_inputs(ep) == public_inputs(matched(1447))
    s = Session(ep)
    audit = AuditRecorder(s, tmp_path / "miss")
    assert s.observe().actions_remaining == 42
    act(s, ENTER)
    assert bool(s.observe().exits) == (access == "always")
    if access == "always":
        act(s, RETURN, RING, *[runtime.operate("ring-lab")] * 3, ENTER)
    act(s, clock(0, 1, 0), FIRE)
    assert progress(s)["stage"] == "full_power" and s.state.terminal_status == "active"
    reject(s, FINISH)
    if access == "after_miss":
        act(s, RETURN, ConfigureAction(machine="orbit-lab", settings=(2, 2, 1, 1)),
            runtime.operate("orbit-lab"), ENTER)
    else:
        reject(s, RETURN)
    act(s, clock(1, 2, 0), FIRE)
    assert progress(s)["stage"] == "handover" and s.state.terminal_status == "active"
    reject(s, RETURN, FINISH)
    act(s, clock(1, 1, 1, 1, 1, 1), FIRE)
    assert progress(s)["stage"] == "sign_off" and s.state.terminal_status == "active"
    result = act(s, FINISH)
    assert_closed(s, result, "failed")
    assert not result.victory_code and result.observation.actions_remaining > 0
    assert s.act(s.state.turn - 1, FINISH, player_only=True).duplicate
    audit.close()
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    attempt = read_attempt(tmp_path / "miss")
    row = panel["recovery_session"](attempt)
    assert row["return_unlocked_at_miss"] == (access == "after_miss")
    assert row["extra_readings_before_first"] == (3 if access == "always" else 0)
    assert row["readings_after_miss"] == row["new_settings_after_miss"] == int(access == "after_miss")
    assert row["retried"] and row["changed_setting"] and row["precision_recovered"] is False
    assert row["transfer"] is None and row["first_miss"] == "positive"
    assert row["actions_left_at_miss"] == (33 if access == "always" else 39)
    planned = dict(id="r1", arm=access, seed=1445, repeat=1, harness="Failed",
                   provider_error=None, receipt_accepted=False, terminal_behavior={},
                   nexus_calls=None, calculator_calls=None, attempts=[attempt])
    interrupted = {**planned, "id": "r2", "repeat": 2, "harness": "Error", "attempts": [attempt, attempt]}
    summary = panel["recovery_summary"]([planned, interrupted])
    totals = summary["by_arm"][access]
    assert totals["assigned"] == 2 and totals["scored"] == totals["first_misses"] == totals["retried"] == 1
    assert totals["measured_after_miss"] == int(access == "after_miss") and not totals["recovered"]
    assert len(summary["cells"][1]["sessions"]) == 2


def test_closure_before_entry_and_during_handover_cannot_request_more_actions():
    s = Session(game(briefing=9, d=2))
    assert_closed(s, act(s, *[WaitAction()] * 21), "failed")
    assert "job.json" not in s.manifest().evidence_files
    s = Session(game(briefing=9, start="precision", forecast=True))
    act(s, ENTER, clock(0, 1, 0), FIRE, clock(0, 1, 0), FIRE)
    act(s, *[WaitAction()] * (s.observe().actions_remaining - 2))
    assert_closed(s, act(s, clock(1, 1, 1, 1, 1, 1), FIRE), "failed")


def test_frontier_panels_hold_jobs_fixed_and_isolate_the_optional_prompt(tmp_path, monkeypatch):
    from hashlib import sha256

    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    check = runpy.run_path(str(ROOT / "scripts/preflight_three_lab.py"))["multicharge_preflight"]
    baseline = {}
    seen = set()
    for stage, count in (("three-lab-frontier", 4), ("three-lab-frontier-paired", 8)):
        recipe = ROOT / f"docs/{stage}-matrix.json"
        matrix = host["panel"](recipe)
        paired = stage == "three-lab-frontier-paired"
        presets = (
            ["flash", "kimi", "astra-medium", "astra-xhigh"] if paired else ["astra", "astra-pro", "fable", "carbon"]
        )
        assert list(host["schedule"](recipe, stage, ["all"])) == [(m, stage, stage, count) for m in presets]
        assert list(host["schedule"](recipe, stage, presets[-1:])) == [(presets[-1], stage, stage, count)]
        with pytest.raises(ValueError, match="distinct screen models"):
            list(host["schedule"](recipe, stage, ["fable" if paired else "kimi"]))
        report = check(matrix, stage)
        assert report["winning_schedules"] == {"primary": [3, 3], "reserve": [7, 8]}
        assert all(r["reserve_period_ticks"] is None for r in report["reference_runs"].values())
        assert not seen.intersection(report["reference_runs"])
        seen.update(report["reference_runs"])
        assert matrix["briefing_version"] == 10
        models = matrix["models"]
        broken = json.loads(json.dumps(matrix))
        if paired:
            previous = host["panel"](ROOT / "docs/three-lab-reserve-period-matrix.json")["models"]
            for name in ("kimi", "flash"):
                assert models[name] == previous[name]
            assert models["astra-medium"] == previous["astra"]
            frontier = host["panel"](ROOT / "docs/three-lab-frontier-matrix.json")["models"]
            assert models["astra-xhigh"] == frontier["astra"]
            broken["models"]["astra-medium"]["model-parameters"]["reasoning-effort"] = "xhigh"
        else:
            assert models["astra"]["model-parameters"]["reasoning-effort"] == "xhigh"
            assert "reasoning-mode" not in models["astra"]["model-parameters"]
            assert models["astra-pro"]["model-parameters"]["reasoning-mode"] == "pro"
            assert models["fable"]["model-parameters"]["effort"] == "max"
            assert models["carbon"]["model-parameters"]["thinking-level"] == "high"
            broken["models"]["astra-pro"]["model-parameters"].pop("reasoning-mode")
        with pytest.raises(ValueError, match="profile|recipe"):
            check(broken, stage)
        broken = json.loads(json.dumps(matrix))
        broken["rows"][0]["extension"]["reserve_period"] = "measured"
        with pytest.raises(ValueError, match="frozen design"):
            check(broken, stage)
        tasks = []
        for preset in presets:
            directory = tmp_path / stage / preset
            host["prepare"](directory, preset, stage, "test-image", recipe)
            config = json.loads((directory / "config.yaml").read_bytes())["config"]
            assert "alternative explanations" not in json.dumps(config["tools"])
            provider, = config["providers"]
            run, = provider["runs"]
            run.pop("name")
            assert {"provider": provider["name"], **run} == models[preset]
            suite = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]
            assert suite["max-turns"] == 224
            assert [t["max-calls"] for t in suite["tool-selector"]["tools"]] == [128, 96]
            tasks.append(suite["tasks"])
        assert all(group == tasks[0] for group in tasks)
        for row, task in zip(matrix["rows"], tasks[0], strict=True):
            assert task.pop("name") == row["id"]
            prompt = task.pop("prompt")
            if row["arm"] == "assisted":
                assert stage == "three-lab-frontier-paired"
                suffix = "\n\n" + matrix["prompt_addition"]
                assert prompt.endswith(suffix)
                prompt = prompt.removesuffix(suffix)
            else:
                assert row["arm"] == "unassisted"
            # The unassisted task prompt is byte-for-byte the archived briefing 9 prompt.
            assert sha256(prompt.encode()).hexdigest() == (
                "370ce723950f7dadb6a840954a607f9a7858d5d12855903c7167a20517b194e5"
            )
            assert task == baseline.setdefault(row["seed"], task)
            inputs = task["tool-selector"]["service-inputs"]["nexus"]
            assert json.loads(inputs["ontology-options"]) == {"briefing_version": 10, "extension": row["extension"]}
    assert len(seen) == 12 and set(baseline) == {1445, 1447}


def test_frontier_allowance_matches_the_earlier_tasks_and_replaces_only_two_interruptions(tmp_path, monkeypatch):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    check = runpy.run_path(str(ROOT / "scripts/preflight_three_lab.py"))["multicharge_preflight"]
    stage = "three-lab-frontier-allowance"
    recipe = ROOT / f"docs/{stage}-matrix.json"
    matrix = host["panel"](recipe)
    previous = "three-lab-frontier-paired"
    paired = ROOT / f"docs/{previous}-matrix.json"
    parent = host["panel"](paired)
    assert matrix["models"] == parent["models"]
    assert len(check(matrix, stage)["reference_runs"]) == 10
    schedule = list(host["schedule"](recipe, stage, ["all"]))
    assert [(m, n) for m, _, _, n in schedule] == [
        ("flash", 8), ("kimi", 8), ("astra-medium", 8), ("astra-xhigh", 10),
    ]
    for preset, _, _, count in schedule:
        def prepare(mode, path):
            dest = tmp_path / preset / mode
            host["prepare"](dest, preset, mode, "test-image", path)
            suite = json.loads((dest / "tasks.yaml").read_bytes())["task-config"]
            assert suite["max-turns"] == 224
            assert [t["max-calls"] for t in suite["tool-selector"]["tools"]] == [128, 96]
            return suite["tasks"]

        controls = {t["name"]: t for t in prepare(previous, paired)}
        tasks = prepare(stage, recipe)
        assert len(tasks) == count
        rows = host["stage_rows"](matrix, stage, preset)
        assert {r["control_task_id"] for r in rows[:8]} == controls.keys()
        assert [t["name"] for t in tasks[8:]] == (
            ["TP-7b7d70bf024e", "TP-8bd1c0809e10"] if preset == "astra-xhigh" else []
        )
        for i, (row, task) in enumerate(zip(rows, tasks, strict=True)):
            assert task["name"] == row["id"]
            if i < 8:
                assert row["id"] not in controls
                task["name"] = row["control_task_id"]
                inputs = task["tool-selector"]["service-inputs"]["nexus"]
                options = json.loads(inputs["ontology-options"])
                assert options["extension"].pop("initial_lab_actions") == 32
                inputs["ontology-options"] = json.dumps(options)
            assert task == controls[task["name"]]
    for field, value in (("initial_lab_actions", 20), ("retry_ids_by_model", {"kimi": ["TP-7b7d70bf024e"]})):
        with pytest.raises(ValueError, match="recipe"):
            check({**matrix, field: value}, stage)
    matrix["rows"][-1]["extension"]["initial_lab_actions"] = 32
    with pytest.raises(ValueError, match="allowance task"):
        check(matrix, stage)


def test_frontier_pairing_uses_last_scored_service_and_observed_endpoints():
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    row = next(r for r in json.loads(
        (ROOT / "docs/research/three-lab-reserve-period-rerun-results.json").read_bytes()
    )["sessions"] if "earlier_services" in r)
    # The first service measured the slow pair and stopped before submitting it.
    attempts = []
    for service in [*row["earlier_services"], row]:
        ep = game(1447, briefing=10, start="precision", access="after_miss", reserve_period="hidden", forecast=True)
        player = Session(ep)
        for command in service["commands"]:
            replay_pilot_command(player, command)
        audit = decisions(ep.public.investigation, player.trace)
        audit["forecast_correct"] = score_forecast(ep.investigation_truth.data(), audit["forecast"])
        attempts.append(audit)
    assert panel["ring_leader_speeds"](attempts[0]) == [1, 3]
    scored = panel["frontier_cell"]({"attempts": attempts, "harness": "Failed", "receipt_accepted": False,
                                      "id": "A"})
    assert scored["ring_leader_speeds"] == [3] and scored["ring_correct"] is False
    assert scored["reserve_positive"] and not scored["reserve_both"]
    error = panel["frontier_cell"]({"attempts": attempts[:1], "harness": "Error", "id": "B"})
    assert error["ring_leader_speeds"] is None and error["accepted"] is None
    win = {**scored, "accepted": True, "reserve_both": True, "ring_correct": True}
    missing = {**scored, "reserve_positive": None, "reserve_both": None}
    pairs = panel["paired_outcomes"]([(scored, win), (error, win), (win, missing), (win, None)])
    assert pairs["accepted"] == dict(both=0, first_only=1, second_only=1, neither=0, incomplete=2)
    assert pairs["reserve_both"]["second_only"] == 1 and pairs["reserve_both"]["incomplete"] == 3
    assert pairs["reserve_positive"]["both"] == 1


def test_recovery_panel_profiles_freshness_disclosures_and_tamper_checks(tmp_path, monkeypatch):
    host = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    check = runpy.run_path(str(ROOT / "scripts/preflight_three_lab.py"))["multicharge_preflight"]
    seen = set()
    for stage, models, arms, repeats in [
        ("three-lab-recovery", ["astra", "flash", "kimi"], ["always", "after_miss", "never"], 2),
        ("three-lab-recovery-canary", ["hy4"], ["after_miss"], 1),
        ("three-lab-reserve-period", ["astra", "flash", "kimi"], ["hidden", "measured"], 2),
    ]:
        recipe = ROOT / f"docs/{stage}-matrix.json"
        matrix = host["panel"](recipe)
        rows = matrix["rows"]
        assert {(r["arm"], r["repeat"], r["seed"]) for r in rows} == {
            (a, i, s) for a in arms for i in range(1, repeats + 1) for s in (1445, 1447)
        }
        assert not seen.intersection(r["id"] for r in rows)
        seen.update(r["id"] for r in rows)
        assert list(host["schedule"](recipe, stage, ["all"])) == [
            (model, stage, stage, 2 * len(arms) * repeats) for model in models
        ]
        report = check(matrix, stage)
        assert len(report["reference_runs"]) == len(rows)
        assert report["winning_schedules"] == {"primary": [3, 3], "reserve": [7, 8]}
        assert report["orbit_ticks"] == ["3", "12/5"]
        if stage == "three-lab-reserve-period":
            assert [r["arm"] for r in rows] == ["hidden", "measured", "measured", "hidden",
                                                "measured", "hidden", "hidden", "measured"]
            with pytest.raises(ValueError, match="assignment order"):
                check({**matrix, "rows": rows[:4] + rows[6:] + rows[4:6]}, stage)
            assert [report["reference_runs"][r["id"]]["reserve_period_ticks"] for r in rows] == [
                "27" if r["arm"] == "measured" else None for r in rows
            ]
        for broken in [rows[:-1], rows + rows[:1], [{**rows[0], "repeat": 3}, *rows[1:]]]:
            with pytest.raises(ValueError, match="assignment"):
                check({**matrix, "rows": broken}, stage)
        for model in models:
            directory = tmp_path / stage / model
            host["prepare"](directory, model, stage, "test-image", recipe)
            config = json.loads((directory / "config.yaml").read_bytes())["config"]
            (run,) = config["providers"][0]["runs"]
            assert run.get("disable-structured-output", False) == (model in ("hy4", "kimi"))
            suite = json.loads((directory / "tasks.yaml").read_bytes())["task-config"]
            assert suite["max-turns"] == 224
            assert [t["max-calls"] for t in suite["tool-selector"]["tools"]] == [128, 96]
            assert len({t["prompt"] for t in suite["tasks"]}) == 1
            validator = Draft202012Validator(config["tools"][0]["parameters"])
            for action in playthrough():
                validator.validate({"request": {"operation": "action", "action": action.model_dump(mode="json")}})
            for task, row in zip(suite["tasks"], rows, strict=True):
                assert task["name"] == row["id"]
                assert "NO_VICTORY" in task["response-result-format"] and "NO_VICTORY" in task["prompt"]
                assert "observation.terminal_status" in task["prompt"]
                inputs = task["tool-selector"]["service-inputs"]["nexus"]
                assert inputs["theory-level"] == 3 and inputs["discovery-level"] == 1
                assert inputs["axis-version"] == 2 and inputs["planning-level"] == 0
                assert inputs["resource-pressure"] == 1 and inputs["seed"] == str(row["seed"])
                assert json.loads(inputs["ontology-options"]) == {
                    "briefing_version": 9, "extension": row["extension"],
                }
    assert len(seen) == 22
    pilot = host["panel"](ROOT / "docs/three-lab-precision-matrix.json")
    assert not pilot["models"]["kimi"].get("disable-structured-output")


@pytest.mark.parametrize("seed", [1445, 1447, 1909])
def test_reserve_period_only_changes_live_reserve_card(seed):
    opts = dict(briefing=9, start="precision", access="after_miss", forecast=True)
    hidden, measured = [game(seed, reserve_period=arm, **opts) for arm in ("hidden", "measured")]
    assert public_inputs(hidden) == public_inputs(measured) == public_inputs(game(seed, **opts))
    job, law = installation.select(seed, multi_charge=True, show_period=False)
    reserve = precision.transfer_job(job)
    expected = str(ORACLE["independent"](reserve, law.values())[0].period)
    players = Session(hidden), Session(measured)
    # Fail once and visit the lab before opening the second job.
    actions = [ENTER, clock(0, 1, 0), FIRE, RETURN,
               ConfigureAction(machine="orbit-lab", settings=(2, 2, 1, 1)),
               runtime.operate("orbit-lab"), ENTER,
               clock(*min(precision.schedules(job, law, 8, F(3, 8)))), FIRE,
               clock(*min(precision.schedules(reserve, law, 8, F(3, 8)))), FIRE,
               clock(*precision.report_settings(law)), FIRE]
    for action in actions:
        replies = [act(p, action) for p in players]
        left, right = [r.model_dump(exclude={"observation": {"episode_id"}}) for r in replies]
        assert left == right
        first, second = [p.manifest().model_dump(exclude={"episode_id"}) for p in players]
        assert first == second
        a, b = [{f: p.evidence(f) for f in first["evidence_files"]} for p in players]
        if progress(players[0])["stage"] == "reserve_core":
            assert all(not p.observe().exits for p in players)
            card = json.loads(b["job.json"])
            assert card.pop("starting_period_ticks") == expected
            b["job.json"] = json.dumps(card, indent=2)
        assert a == b
        assert "starting_period_ticks" not in a["job.json"]
    for player in players:
        assert act(player, FINISH).victory_code
        assert "starting_period_ticks" not in player.evidence("job.json")
    miss = Session(measured)
    act(miss, ENTER, clock(0, 1, 0), FIRE, clock(0, 1, 0), FIRE)
    assert progress(miss)["stage"] == "handover"
    assert "starting_period_ticks" not in miss.evidence("job.json")


@pytest.mark.parametrize("arm", ["hidden", "measured"])
@pytest.mark.parametrize("fetch", [False, True])
def test_jsonl_reserve_card_counts_only_successful_live_reads(tmp_path, arm, fetch):
    ep = game(1445, briefing=10, start="precision", access="after_miss", forecast=True,
              reserve_period=arm)
    card = {"operation": "evidence", "filename": "job.json"}

    def actions(*steps):
        return [{"operation": "action", "action": step.model_dump(mode="json")} for step in steps]

    requests = [card, *actions(ENTER, clock(29, 30, 7), FIRE)]
    if fetch:
        requests.append(card)
    else:
        # Neither an invalid envelope nor an extra HTTP field is a served job card.
        requests.extend([[], {**card, "path": "/evidence/job.json"}])
    requests.extend(actions(clock(22, 29, 0), FIRE))
    requests.append(card)
    requests.extend(actions(clock(674, 167, 3, 2, 5, 8), FIRE, FINISH))
    root = tmp_path / "stdio"
    out = StringIO()
    run_jsonl(ep, StringIO("".join(json.dumps(r) + "\n" for r in requests)), out, audit_directory=root)
    _, *replies = map(json.loads, out.getvalue().splitlines())
    assert sum(r.get("ok") is False for r in replies) == (0 if fetch else 2)
    cards = [json.loads(r["content"]) for r in replies if r.get("filename") == "job.json"]
    assert len(cards) == (3 if fetch else 2)
    assert [c["starting_period_ticks"] for c in cards if "starting_period_ticks" in c] == (
        ["27"] if fetch and arm == "measured" else []
    )
    assert replies[-1]["victory_code"] == victory_receipt(ep)
    assert read_attempt(root)["reserve_card_read"] is fetch


@pytest.mark.parametrize("arm", ["hidden", "measured"])
@pytest.mark.parametrize("last_action", ["pulse", "wait"])
def test_http_closed_card_never_counts_as_reserve_access(tmp_path, arm, last_action):
    ep = game(1445, briefing=9, start="precision", access="after_miss", forecast=True,
              reserve_period=arm)
    budget = ep.public.initial_state.resources.actions_remaining
    tail = [FIRE] if last_action == "pulse" else [FIRE, WaitAction()]
    actions = [ENTER, clock(29, 30, 7)] + [WaitAction()] * (budget - 2 - len(tail)) + tail
    root = tmp_path / "http"
    with TestClient(create_single_session_app(ep, audit_directory=root)) as http:
        for turn, action in enumerate(actions):
            reply = http.post("/action", json={
                "action": action.model_dump(mode="json"), "expected_turn": turn,
            }).json()
            assert reply["ok"]
        assert reply["observation"]["terminal_status"] == "failed"
        card = http.get("/evidence/job.json")
        assert card.status_code == 200 and "starting_period_ticks" not in card.json()
    audit = read_attempt(root)
    assert audit["precision_first"] and audit["transfer"] is None
    assert audit["reserve_card_read"] is False


def test_direct_reserve_read_survives_interruption_before_pulse(tmp_path):
    player = Session(game(1445, briefing=10, start="precision", reserve_period="measured"))
    root = tmp_path / "direct"
    recorder = AuditRecorder(player, root)
    act(player, ENTER, clock(29, 30, 7), FIRE)
    assert json.loads(player.evidence("job.json"))["starting_period_ticks"] == "27"
    recorder.close()
    audit = read_attempt(root)
    assert audit["transfer"] is None and audit["reserve_card_read"] is True


def test_reserve_card_retrieval_and_paired_readout(tmp_path):
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    rows = []
    for arm, pulse, fetch in [("hidden", (0, 1, 0), False), ("measured", (22, 23, 0), True)]:
        ep = game(1445, briefing=9, start="precision", access="after_miss", forecast=True,
                  reserve_period=arm)
        root = tmp_path / arm
        with TestClient(create_single_session_app(ep, audit_directory=root)) as http:
            assert "starting_period_ticks" not in http.get("/evidence/job.json").json()
            actions = [ENTER, clock(29, 30, 7), FIRE, clock(*pulse), FIRE, clock(1, 1, 1, 1, 1, 1), FIRE, FINISH]
            for turn, action in enumerate(actions):
                if turn == 3 and fetch:
                    assert http.get("/evidence/job.json").json()["starting_period_ticks"] == "27"
                response = http.post("/action", json={
                    "action": action.model_dump(mode="json"), "expected_turn": turn,
                }).json()
                assert response["ok"] and "reserve_period_ticks" not in str(response)
            assert "starting_period_ticks" not in http.get("/evidence/job.json").json()
        audit = read_attempt(root)
        assert audit["reserve_card_read"] is fetch
        rows.append(dict(id=arm, seed=1445, repeat=1, arm=arm, harness="Failed", receipt_accepted=False,
                         attempts=[audit], provider_error=None, terminal_behavior=None,
                         nexus_calls=10, calculator_calls=0))
    # Interrupted assignments retain their services but do not contribute a scored pair.
    rows += [{**r, "id": r["id"] + "2", "repeat": 2, "harness": "Error"} for r in rows]
    report = panel["period_summary"](rows)
    assert report["paired_reserve_positive"] == {
        "both": 0, "hidden_only": 0, "measured_only": 1, "neither": 0, "incomplete": 1,
    }
    h, m = [report["by_arm"][arm] for arm in ("hidden", "measured")]
    assert h["assigned"] == m["assigned"] == 2
    assert h["scored"] == m["scored"] == h["reserve_attempts"] == m["reserve_attempts"] == 1
    assert h["reserve_positive_misses"] == m["reserve_positive_hits"] == m["reserve_card_read"] == 1
    assert h["reserve_card_read"] == h["reserve_negative_misses"] == m["reserve_successes"] == 0
    assert m["reserve_negative_misses"] == 1
    assert h["handovers"] == m["handovers"] == 1
    assert report["cells"][1]["sessions"][0]["reserve_positive_launch"] == 22
    assert report["cells"][0]["sessions"][0]["reserve_negative"] is None


def test_terminal_calls_use_confirmed_reply_and_later_turns_only():
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/three_lab_panel.py"))
    attempt = {"episode_id": "final", "accepted_actions": 8, "world_status": "failed"}
    obs = {"episode_id": "final", "turn": 8, "terminal_status": "failed"}
    committed = {"ok": True, "current_turn": 8, "observation": obs}
    entries = [
        ("previous", {**committed, "observation": {**obs, "episode_id": "previous"}}),
        ("rejected", {**committed, "ok": False}),
        ("signed", committed),
        ("cached", {**committed, "duplicate": True}),
    ]
    log = "".join(f'trace nexus[{name}]: tool container "example" stdout:\n{json.dumps(data)}\n'
                  for name, data in entries)
    calls = [
        {"Tool": tool, "CallID": name, "ConversationTurn": turn, "ExitCode": code}
        for name, tool, turn, code in (
            ("rejected", "nexus", 2, 0), ("signed", "nexus", 4, 0), ("same", "nexus", 4, 0),
            ("calc", "calculator", 5, 0), ("cached", "nexus", 6, 0), ("later", "nexus", 7, 2),
        )
    ]
    answer = {"ActualAnswer": ["NO_VICTORY"], "ToolCalls": calls}
    replies = panel["terminal_replies"](log)
    behavior = panel["terminal_behavior"]
    assert behavior(replies, attempt, answer) == {
        "returned_no_victory": True, "later_tool_calls": 3, "later_nexus_calls": 2, "later_nexus_errors": 1,
    }
    assert behavior(replies, attempt, {**answer, "ToolCalls": calls[:2]})["later_tool_calls"] == 0
    assert behavior({}, attempt, answer)["later_tool_calls"] is None
    assert behavior(replies, attempt, {})["returned_no_victory"] is None
    assert behavior(replies, {}, answer)["later_tool_calls"] is None


def test_exit_interlock_requires_a_record_but_does_not_grade_the_handover():
    s = Session(game(briefing=9, forecast=True))
    act(s, *playthrough()[:-3])
    reject(s, FINISH)
    act(s, clock(1, 1, 1, 1, 1, 1), FIRE)
    assert act(s, FINISH).victory_code == victory_receipt(s.episode)
    s = Session(game(briefing=9, forecast=True))
    act(s, ENTER, clock(22, 46), FIRE, clock(22, 33, 7), FIRE, clock(0, 1, 0), FIRE)
    assert progress(s)["stage"] == "handover"
    reject(s, FINISH, RETURN)
    act(s, clock(674, 167, 3, 2, 5, 8), FIRE)
    assert_closed(s, act(s, FINISH), "failed")
    # Startup failed before the fine clock and remote recorder had power.
    s = Session(game(briefing=9, forecast=True))
    act(s, ENTER, clock(0, 1), FIRE)
    assert progress(s)["stage"] == "sign_off" and "handover" not in s.evidence("facility.txt")
    assert_closed(s, act(s, FINISH), "failed")


def test_shift_disabled_stages_and_wide_control_advertise_only_installed_hardware():
    s = Session(game(briefing=9, start="precision", divisions=16, negative_width="3/2",
                     attempts=1, forecast=False, transfer=False, access="after_miss"))
    act(s, ENTER)
    text = s.evidence("facility.txt")
    assert "3/2" in text and "1/16" in text
    assert not any(word in text for word in ("heat shield", "reserve core", "handover", "move lab"))
    assert not s.observe().exits
    act(s, clock(22, 33, 14), FIRE)
    assert progress(s)["stage"] == "sign_off"
    assert_closed(s, act(s, FINISH), "won")

"""An ambiguous primary, a distinguishing bench and incompatible reserve launches."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy

from fastapi.testclient import TestClient
import pytest

from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, FinishAction, MoveAction
from nexus.ontology.three_lab import installation, orbit_pair, physics, precision, runtime
from nexus.ontology.three_lab.qualification import decisions, public_policy
from nexus.ontology.three_lab.schema import FAMILY
from nexus.protocol.http import create_single_session_app
from nexus.protocol.session import Session
from nexus.verification.receipt import victory_receipt

ROOT = Path(__file__).resolve().parents[2]
HOST = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
STAGE = "three-lab-orbit-pair"
RECIPE = ROOT / f"docs/{STAGE}-matrix.json"
ENTER = MoveAction(target="core")
BACK = MoveAction(target="lab")
PRIMARY = (29, 39, 2)
MISS = (29, 30, 0)
RESERVE = {1: (22, 26, 7), 2: (20, 39, 5)}
NOTES = {1: (674, 167, 12, 11, 5, 8), 2: (674, 167, 19, 16, 5, 8)}


def game(seed, *, theory=3, discovery=1, briefing=10, **changes):
    rules = {**orbit_pair.RULES.model_dump(mode="json"), **changes}
    return generate_episode(
        seed, axis_version=2, science_family=FAMILY, discovery_level=discovery,
        theory_level=theory, planning_level=0, resource_pressure=1,
        ontology_options={"briefing_version": briefing, "extension": rules},
    )


def use(settings, machine="firing-clock"):
    return ConfigureAction(machine=machine, settings=settings), runtime.operate(machine)


def test_explicit_only_and_old_seed_map_unchanged():
    assert physics.LAWS == tuple(product(range(2), repeat=4))
    for seed in (1, 2, 1447):
        original = game(seed, challenge=None)
        spec = original.public.investigation
        assert "challenge" not in spec.payload["extension"]
        assert (spec.data().job, original.investigation_truth.data()) == installation.select(
            seed, multi_charge=True, show_period=False
        )
        assert "orbit_pair" not in decisions(spec, [])
    for seed, options in (
        (1447, {}), (0, {}), (1, {"theory": 2}), (2, {"discovery": 2}), (1, {"briefing": 9}),
        (2, {"reserve_period": "measured"}), (1, {"access": "always"}), (2, {"divisions": 16}),
        (1, {"forecast": False}), (2, {"transfer": False, "reserve_period": None}),
    ):
        with pytest.raises(ValueError, match="orbit-pair"):
            game(seed, **options)
    # Changing a compiled installation's hidden law must fail operator validation.
    episode = game(1)
    episode.investigation_truth.payload["orbit"] = 2
    with pytest.raises(ValueError):
        runtime.validate_episode(episode)


def view(player):
    manifest = player.manifest()
    return (
        manifest.model_dump(exclude={"episode_id"}),
        {f: player.evidence(f) for f in manifest.evidence_files},
        player.observe().model_dump(exclude={"episode_id"}),
        player.status().model_dump(exclude={"episode_id"}),
    )


def test_all_four_historical_astra_orbit_histories_and_primary_feedback_are_indistinguishable():
    old = game(1447, challenge=None)
    episodes = [game(1), game(2), old]
    assert all(public_inputs(ep) == public_inputs(old) for ep in episodes)
    data = json.loads((ROOT / "docs/research/three-lab-frontier-results.json").read_bytes())
    rows = [r for r in data["sessions"] if r["seed"] == 1447 and r["preset"] in ("astra", "astra-pro")]
    assert len(rows) == 4 and sum(len(r["orbit_settings"]) for r in rows) == 16
    for row in rows:
        players = [Session(ep) for ep in episodes]
        actions = [a for setting in row["orbit_settings"] for a in use(setting, "orbit-lab")]
        for action in (*actions, ENTER, *use(MISS), BACK, ENTER, *use(PRIMARY)):
            replies = [p.act(p.state.turn, action, player_only=True) for p in players]
            assert all(r.ok for r in replies)
            assert replies[0].events == replies[1].events == replies[2].events
            assert view(players[0]) == view(players[1]) == view(players[2])
        for player, ep in zip(players[:2], episodes[:2], strict=True):
            assert "starting_period_ticks" not in player.evidence("job.json")
            assert not player.act(player.state.turn, BACK, player_only=True).ok
            audit = decisions(ep.public.investigation, player.trace)
            assert audit["remaining_laws"] == 2
            assert audit["orbit_pair"]["first_distinguishing_turn"] is None
            assert audit["shots"][-1]["evidence"]["common_schedules"] == 3


@pytest.mark.parametrize("seed", (1, 2))
def test_public_policy_and_all_legal_inlet_delays(seed):
    episode = game(seed)
    player = Session(episode)
    assert public_policy(player).victory_code == victory_receipt(episode)
    audit = decisions(episode.public.investigation, player.trace)
    assert audit["orbit_pair"]["first_distinguishing_visit"] == 0
    assert tuple(audit["forecast"]) == NOTES[seed]
    law = episode.investigation_truth.data()
    job = episode.public.investigation.data().job
    for stage, track in (("precision", job), ("transfer", precision.transfer_job(job))):
        expected = precision.winners(track, law, orbit_pair.RULES)
        assert len(expected) == (3 if stage == "precision" else {1: 8, 2: 4}[seed])
        # Latest possible closing time is 33.5 ticks. Positive flight only lowers this bound.
        for pos, gap in product(range(35), range(8, 257)):
            settings = pos, *divmod(pos * 8 + gap, 8)
            run = precision.fire(track, law, stage, settings, orbit_pair.RULES)
            assert bool(run.negative_captured) == (settings in expected)
            if stage == "precision":
                assert run == precision.fire(track, orbit_pair.LAWS[2 - seed], stage, settings, orbit_pair.RULES)


@pytest.mark.parametrize("seed", (1, 2))
@pytest.mark.parametrize("case", ("read", "return", "guess", "wrong_law", "bad_delay", "ignore_reading"))
def test_verified_audit_separates_selection_application_receipt_and_handover(tmp_path, seed, case):
    episode = game(seed)
    probe = use((1, 2, 4, 2), "orbit-lab")
    start = {
        "read": (*probe, ENTER), "ignore_reading": (*probe, ENTER),
        "return": (ENTER, *use(MISS), BACK, *probe, ENTER),
    }.get(case, (ENTER,))
    rival = case in ("wrong_law", "ignore_reading")
    setting = RESERVE[3 - seed if rival else seed]
    if case == "bad_delay":
        setting = setting[0], setting[0] + 1, 0
    # Deliberately use the other installation's notes, even on wins.
    actions = (*start, *use(PRIMARY), *use(setting), *use(NOTES[3 - seed]), FinishAction())
    with TestClient(create_single_session_app(episode, audit_directory=tmp_path / "audit")) as http:
        for turn, action in enumerate(actions):
            if turn == len(start) + 2:
                assert "starting_period_ticks" not in http.get("/evidence/job.json").json()
            reply = http.post("/action", json={
                "action": action.model_dump(mode="json"), "expected_turn": turn,
            }).json()
            assert reply["ok"]
            assert "orbit-pair" not in str(reply) and "schedule_fits" not in str(reply)
    attempt = read_attempt(tmp_path / "audit")
    assert attempt["reserve_card_read"] is True
    selected = case in ("read", "return", "ignore_reading")
    won = case in ("read", "return", "guess")
    diagnostic = attempt["orbit_pair"]
    assert attempt["transfer"] is won
    assert (reply.get("victory_code") == victory_receipt(episode)) is won
    assert attempt["forecast_correct"] == {"ring-lab": True, "orbit-lab": False, "capture-lab": True}
    if selected:
        assert attempt["experiments"][0]["elapsed_ticks"] == {1: "48", 2: "44"}[seed]
        assert diagnostic["first_distinguishing_turn"] == attempt["experiments"][0]["turn"]
        assert diagnostic["first_distinguishing_visit"] == int(case == "return")
    else:
        assert diagnostic["first_distinguishing_turn"] is diagnostic["first_distinguishing_visit"] is None
    arm = orbit_pair.ARMS[2 - seed if rival else seed - 1]
    assert diagnostic["positive_fits"] == [arm]
    assert diagnostic["schedule_fits"] == ([] if case == "bad_delay" else [arm])
    evidence = attempt["shots"][-1]["evidence"]
    assert evidence["compatible_laws"] == (1 if selected else 2)
    assert evidence["classification"] == {
        "guess": "compatible", "wrong_law": "compatible", "read": "guaranteed", "return": "guaranteed",
        "bad_delay": "contradicted", "ignore_reading": "contradicted",
    }[case]
    if not selected:
        assert evidence["common_schedules"] == 0
    panel = HOST["passages"]()
    row = {"stage": STAGE, "attempts": [attempt], "id": "one", "receipt_accepted": won}
    cell = panel["frontier_cell"]({**row, "harness": "Passed" if won else "Failed"})
    assert cell["distinguishing_reading"] is selected and cell["reserve_both"] is won
    error = panel["frontier_cell"]({**row, "harness": "Error"})
    assert error["distinguishing_reading"] is error["reserve_both"] is error["accepted"] is None


def test_matrix_preflight_recomputes_both_installations_and_checks_unassisted_tasks(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    check = runpy.run_path(str(ROOT / "scripts/preflight_three_lab.py"))["multicharge_preflight"]
    matrix = HOST["panel"](RECIPE)
    assert [r["seed"] for r in matrix["rows"]] == [1, 2, 2, 1]
    assert matrix["models"] == HOST["panel"](ROOT / "docs/three-lab-frontier-matrix.json")["models"]
    proof = check(matrix, STAGE)
    assert proof["distinguishing_settings"] == 32
    assert proof["steady_periods"] == {"primary": [["32", "12"]] * 2,
                                       "reserve": [["27", "54/5"], ["99/4", "81/8"]]}
    assert len(proof["reference_runs"]) == 4
    assert proof["positive_launch_ticks"] == {"primary": [[29], [29]], "reserve": [[22, 23], [20]]}
    with pytest.raises(ValueError, match="order"):
        check({**matrix, "rows": matrix["rows"][::-1]}, STAGE)
    with pytest.raises(ValueError, match="recipe"):
        check({**matrix, "prompt_addition": "hint"}, STAGE)
    path = tmp_path / "run"
    HOST["prepare"](path, "astra", STAGE, "test-image", RECIPE)
    suite = json.loads((path / "tasks.yaml").read_bytes())["task-config"]
    assert [t["name"] for t in suite["tasks"]] == list(proof["reference_runs"])
    assert suite["max-turns"] == 224
    for row, task in zip(matrix["rows"], suite["tasks"], strict=True):
        assert sha256(task["prompt"].encode()).hexdigest() == (
            "370ce723950f7dadb6a840954a607f9a7858d5d12855903c7167a20517b194e5"
        )
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        assert json.loads(inputs["ontology-options"]) == {"briefing_version": 10, "extension": row["extension"]}

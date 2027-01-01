"""An ambiguous primary, a distinguishing bench and incompatible reserve launches."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy

from fastapi.testclient import TestClient
import pytest

from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ACTION_ADAPTER, ConfigureAction, FinishAction, MoveAction
from nexus.ontology.three_lab import installation, orbit_pair, physics, precision, runtime
from nexus.ontology.three_lab.qualification import decisions, public_policy
from nexus.ontology.three_lab.schema import FAMILY
from nexus.ontology.three_lab.series_audit import score_forecast
from nexus.protocol.http import create_single_session_app
from nexus.protocol.session import Session
from nexus.render.commands import PlayControls, parse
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
    rows = [r for r in recorded_sessions("three-lab-frontier")
            if r["seed"] == 1447 and r["preset"] in ("astra", "astra-pro")]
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


def recorded_sessions(stage=STAGE):
    path = ROOT / f"docs/research/{stage}-results.json"
    return json.loads(path.read_bytes())["sessions"]


def test_recorded_orbit_pair_games_replay_including_both_interrupted_prefixes():
    matrix = HOST["panel"](RECIPE)
    expected = {
        (preset, cell["id"]): cell
        for preset in matrix["default_models"]
        for cell in HOST["stage_rows"](matrix, STAGE, preset)
    }
    for row in recorded_sessions():
        cell = expected.pop((row["preset"], row["task_id"]))
        for key in ("seed", "arm", "repeat"):
            assert row[key] == cell[key]
        episode = game(row["seed"])
        player = Session(episode)
        for command in row["commands"]:
            action = parse(command, PlayControls(player.manifest()).actions)
            reply = player.act(player.state.turn, ACTION_ADAPTER.validate_python(action), player_only=True)
            assert reply.ok and not reply.duplicate, command
        assert player.observe().actions_remaining == row["actions_left"]
        assert player.state.terminal_status.value == row["world"] == {
            "Passed": "won", "Failed": "failed", "Error": "active",
        }[row["harness"]]
        won = row["world"] == "won"
        assert row["accepted_receipt"] == row["verified_receipt"] == won
        assert player.status().victory_code == (victory_receipt(episode) if won else None)
        audit = decisions(episode.public.investigation, player.trace)
        for key in ("orbit_pair", "visits", "precision_first", "precision_recovered", "transfer", "forecast"):
            assert audit[key] == row[key]
        assert score_forecast(episode.investigation_truth.data(), audit["forecast"]) == row["forecast_correct"]
        readings = audit["experiments"]
        assert [e["elapsed_ticks"] for e in readings] == row["elapsed_ticks"]
        assert [e["worlds_after"] for e in readings] == row["worlds_after_reading"]
        assert sum(e["visit"] == 0 for e in readings) == row["initial_readings"]
        orbits = [e for e in readings if e["instrument"] == "orbit-lab"]
        assert [list(e["settings"]) for e in orbits] == row["orbit_settings"]
        assert sum(e["visit"] == 0 for e in orbits) == row["initial_orbit_readings"]
        for reading in orbits:
            measured = Fraction(reading["elapsed_ticks"])
            assert candidate_periods(*reading["settings"])[row["arm"]] == measured
        assert HOST["passages"]()["ring_leader_speeds"](audit) == row["ring_leader_speeds"]
        for actual, saved in zip(audit["shots"], row["shots"], strict=True):
            assert list(actual["settings"]) == saved["settings"]
            fields = {**actual, **actual["evidence"]}
            for key in saved.keys() - {"settings"}:
                assert fields[key] == saved[key]
    assert not expected


def test_recorded_orbit_pair_outcomes_distinguish_observed_shots_from_scores():
    rows = recorded_sessions()
    interrupted = [r for r in rows if r["harness"] == "Error"]
    assert {(r["preset"], r["seed"], r["repeat"], r["transfer"]) for r in interrupted} == {
        ("fable", 2, 1, None), ("fable", 2, 2, False),
    }
    assert all(r["forecast"] is None and r["execution_error"] == "max_tokens_no_actionable_content"
               for r in interrupted)
    scores = {(r["preset"], r["repeat"], r["seed"]): r for r in rows if r["harness"] != "Error"}
    assert len(scores) == 14
    assert all(r["transfer"] is not None and r["reserve_card_read"] for r in scores.values())
    assert all(r["initial_readings"] == 10 for r in scores.values())
    assert Counter((r["precision_first"], len(r["elapsed_ticks"])) for r in scores.values()) == {
        (True, 10): 2, (False, 13): 12,
    }
    assert all([1, 2] not in [s[:2] for s in r["orbit_settings"]] for r in scores.values())
    paired = [(scores[m, rep, 1], r) for (m, rep, seed), r in scores.items() if seed == 2]
    assert Counter((a["transfer"], b["transfer"]) for a, b in paired) == {
        (True, False): 4, (False, False): 2,
    }
    # Distinguishing evidence is assessed before any reserve feedback.
    assert Counter((r["seed"], r["orbit_pair"]["first_distinguishing_visit"], r["transfer"])
                   for r in scores.values()) == {
        (1, 0, True): 1, (1, 1, True): 5, (1, None, False): 2,
        (2, 1, False): 2, (2, None, False): 4,
    }
    alternatives = [b for _, b in paired]
    assert all(not r["shots"][-1]["positive_captured"] and r["shots"][-1]["negative_captured"] is None
               for r in alternatives)
    assert Counter((tuple(r["orbit_pair"]["positive_fits"]), tuple(r["orbit_pair"]["schedule_fits"]))
                   for r in alternatives) == {
        (("reference",), ("reference",)): 2, (("reference",), ()): 2, ((), ()): 2,
    }


def candidate_periods(p, n, d, s):
    """Two actual laws and six witness fits from the three studies. No runtime solver."""
    q = p * n
    return {
        "reference": Fraction(12 * d**2, s * (q + (p - 1) * (n - 1))),
        "alternative": Fraction(2 * d**2 * ((p + n)**2 + 2), s * q**2),
        "medium": Fraction(6 * d**2 * (p + 1), s * p**2 * n),
        "pro": Fraction(6 * d * s * (q + 3), q**2),
        "carbon1": Fraction(d**2 * (p + 1) * (n + 1) * (s + 1)**2, q**2 * s**2),
        "carbon2": Fraction(3 * d**3 * (2 + abs(p - n)), s**3 * q),
        "fable": Fraction(3 * d**3 * (p + 1), s**2 * p**2 * n),
        "earlier_carbon": Fraction(d**2 * (8 + (p - n)**2), s * q),
    }


def fitting_orbit_rules(arm, readings):
    compatible = set(candidate_periods(1, 3, 4, 2))
    for settings in readings:
        periods = candidate_periods(*settings)
        compatible &= {k for k, t in periods.items() if t == periods[arm]}
    return compatible


def test_astra_access_and_reserve_results_across_unassisted_studies():
    strata = Counter()
    for stage in ("three-lab-frontier", STAGE):
        scores = {(r["preset"], r["seed"], r["repeat"]): r for r in recorded_sessions(stage)}
        for (preset, seed, repeat), standard in scores.items():
            if preset != "astra":
                continue
            pro = scores["astra-pro", seed, repeat]
            for row in (standard, pro):
                returned = bool(row["visits"])
                assert returned == (not row["precision_first"])
                assert len(row["elapsed_ticks"]) == (13 if returned else 10)
                assert row["transfer"] is not None
            assert pro["orbit_settings"][:3] == [[1, 3, 4, 2], [2, 3, 4, 2], [1, 1, 2, 1]]
            extra_visit = bool(standard["visits"]) and not pro["visits"]
            assert not pro["visits"] or standard["visits"]
            strata[extra_visit, standard["transfer"], pro["transfer"]] += 1
            if standard["transfer"] != pro["transfer"]:
                assert seed == (1447 if stage == "three-lab-frontier" else 1)
                if extra_visit:
                    assert pro["shots"][-1]["settings"] == [40, 48, 5]
                    assert "pro" in fitting_orbit_rules("reference", pro["orbit_settings"])
                    assert "pro" not in fitting_orbit_rules("reference", standard["orbit_settings"])
    assert strata == {
        (False, True, True): 1, (False, False, False): 1,
        (False, True, False): 1, (False, False, True): 1,
        (True, True, True): 1, (True, False, False): 1, (True, True, False): 2,
    }


def test_carbon_reading_that_cannot_separate_a_and_b_eliminates_three_other_fits():
    games = {(r["preset"], r["repeat"]): r["orbit_settings"]
             for r in recorded_sessions() if r["arm"] == "alternative"}
    probe = [3, 2, 1, 1]
    assert probe in games["carbon", 2]
    periods = candidate_periods(*probe)
    assert periods["reference"] == periods["alternative"] == Fraction(3, 2)
    for key, rival in [
        (("astra-pro", 1), "medium"),
        (("carbon", 1), "carbon1"),
        (("fable", 2), "fable"),  # Fired but never submitted a handover.
    ]:
        readings = games[key]
        assert fitting_orbit_rules("alternative", readings) == {"alternative", rival}
        assert fitting_orbit_rules("alternative", [*readings, probe]) == {"alternative"}
    # Combine one actual reading from each Carbon game with no extra budget.
    other = [2, 2, 3, 1]
    assert other in games["carbon", 1]
    assert fitting_orbit_rules("alternative", [other, probe]) == {"alternative"}


def test_every_recorded_reserve_pulse_works_under_a_rule_consistent_with_prior_readings():
    """Counterfactual consistency alone cannot establish what a player inferred."""
    before = candidate_periods(1, 2, 3, 2)
    after = candidate_periods(2, 2, 3, 2)
    fits = Counter()
    for row in recorded_sessions():
        if row["transfer"] is None:
            continue
        compatible = fitting_orbit_rules(row["arm"], row["orbit_settings"])
        # All rules give 32 and 12 on the primary. Change only steady reserve periods.
        pos, neg, sub = row["shots"][-1]["settings"]
        first = pos + Fraction(16, 3)
        second = neg + Fraction(sub, 8) + Fraction(2438, 193)
        assert first == Fraction(row["shots"][-1]["positive_arrival"])
        assert second == Fraction(row["shots"][-1]["negative_arrival"])
        winning = set()
        for key in compatible:
            offset = (first - before[key]) * 24 / before[key]
            advance = offset + (second - first) * (24 / after[key] + Fraction(36, 49)) - 12
            if 0 <= offset < Fraction(3, 2) and advance >= 0 and advance % 24 < Fraction(3, 8):
                winning.add(key)
        assert (row["arm"] in winning) == row["transfer"]
        assert len(winning) == 1
        witness, = winning
        fits[row["arm"], row["harness"], witness] += 1
    assert fits == {
        ("reference", "Passed", "reference"): 6,
        ("reference", "Failed", "medium"): 1,
        ("reference", "Failed", "pro"): 1,
        ("alternative", "Failed", "reference"): 2,
        ("alternative", "Failed", "medium"): 2,
        ("alternative", "Failed", "carbon1"): 1,
        ("alternative", "Failed", "carbon2"): 1,
        ("alternative", "Error", "fable"): 1,
    }


def test_one_changed_count_distinguishes_either_installation_from_all_six_witnesses():
    for p in (1, 2):
        assert set(candidate_periods(p, 3, 4, 2).values()) == {32 if p == 1 else 12}
    previous = candidate_periods(2, 2, 4, 2)
    assert previous["alternative"] == previous["medium"] == previous["fable"] == 18
    distinguishing = set()
    for setting in product(range(1, 4), range(1, 4), range(1, 5), range(1, 3)):
        periods = candidate_periods(*setting)
        counts = Counter(periods.values())
        if all(counts[periods[arm]] == 1 for arm in ("reference", "alternative")):
            distinguishing.add(setting)
    assert distinguishing == {
        (p, n, d, s) for (p, n, s), d in product(((2, 1, 2), (3, 3, 1), (3, 3, 2)), range(1, 5))
    }
    probe = (2, 1, 4, 2)
    assert set(candidate_periods(*probe).values()) == {36, 44, 48, 54, 60}
    for seed, expected in ((1, 48), (2, 44)):
        episode = game(seed)
        player = Session(episode)
        for action in use(probe, "orbit-lab"):
            assert player.act(player.state.turn, action, player_only=True).ok
        reading, = decisions(episode.public.investigation, player.trace)["experiments"]
        assert Fraction(reading["elapsed_ticks"]) == candidate_periods(*probe)[orbit_pair.ARMS[seed - 1]] == expected


def test_benchmark_evidence_and_historical_rivals():
    study = runpy.run_path(str(ROOT / "scripts/analyze_three_lab_benchmark.py"))
    records = [json.loads(line) for line in study["DATA"].read_text().splitlines()]
    rows, tables = study["panel"](records)
    assert tables == study["TABLES"].read_text()
    assert study["figure"](rows) == (ROOT / "docs/assets/three-lab-benchmark.svg").read_text()
    for setting in product(range(1, 4), range(1, 4), range(1, 5), (1, 2)):
        assert study["periods"](*setting) == tuple(candidate_periods(*setting).values())

    standard = [r for r in rows if r["stage"] < 5]
    assert Counter(r["score"] for r in standard) == {1: 47, 0: 96, None: 9}
    reserve = [r for r in standard if r["score"] is not None and r["shot"]]
    assert Counter((r["varied"], r["path"]) for r in reserve) == {
        (True, "W"): 47, (True, "N"): 3, (True, "P"): 8, (False, "P"): 58,
    }
    assert sum(r.get("linear_win", False) for r in reserve) == 5
    kimi = next(r for r in reserve if r["slot"] == "kimi-standard-936-1")
    assert kimi["linear_win"] and kimi["linear_forecast"] and not kimi["prediction"]
    assert kimi["capture"] and kimi["ring"] and not kimi["hit"]
    assert {r["preset"] for r in rows if r["seed"] == 2 and r["win"]} == {"opus", "carbon"}
    fits = [r["gain_fits"] for r in rows if r["score"] is not None and r.get("gain_ambiguous")]
    assert Counter(map(tuple, fits)) == {(False, True): 5, (False, False): 1}

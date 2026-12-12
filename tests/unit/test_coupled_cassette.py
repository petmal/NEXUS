"""Phase, player-facing experiments, one-shot audit and matched operator entry points."""

from collections import Counter
from fractions import Fraction
import json
from math import ceil
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, FinishAction
from nexus.ontology.coupled_cassette import physics, runtime
from nexus.ontology.coupled_cassette.qualification import public_policy
from nexus.ontology.coupled_cassette.schema import FAMILY
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "docs/coupled-cassette-pilot-matrix.json"


def episode(seed=58, theory=3, tutor=False):
    return generate_episode(
        seed,
        axis_version=2,
        science_family=FAMILY,
        discovery_level=2,
        theory_level=theory,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"tutorial": tutor},
        verifier_secret="cassette-regression",
    )


def act(player, action):
    return player.act(player.status().turn, action, player_only=True)


def get_reading(player, machine, settings):
    assert act(player, ConfigureAction(machine=machine, settings=settings)).ok
    response = act(player, runtime.operate(machine))
    assert response.ok, response.message
    return player.state.artifacts["logbook"].data().reading


def test_lab_measures_time_only_and_followup_survives_an_orbit_reading():
    player = Session(episode(0, 1, True))
    fresh = (1, 2, 0, 0, 2, 1, 0, 0)
    original = get_reading(player, "ring-lab", fresh)
    shifted = get_reading(player, "ring-lab", (*fresh[:6], 2, 0))
    # Both crossings share a circuit, retention is one and entry speed is two.
    outgoing = Fraction(2 * (12**2 - 5**2), 13**2)
    assert 2 / (Fraction(shifted.elapsed) - Fraction(original.elapsed)) == outgoing
    get_reading(player, "orbit-lab", (1, 1, 2, 1, 1))
    retained = get_reading(player, "ring-lab", (1, 2, 0, 0, 1, 1, 0, 1))
    assert retained.elapsed is None and retained.preparation == (*fresh[:6], 2, 0)
    turn = player.status().turn
    response = act(player, runtime.operate("ring-lab"))
    assert not response.ok and player.status().turn == turn
    for piece in (original, shifted, retained):
        assert set(piece.model_dump()) == {"instrument", "settings", "preparation", "elapsed"}


def test_preparation_privacy_and_mixed_composition_witness():
    left, right = (episode(v) for v in (58, 59))
    assert public_inputs(left) == public_inputs(right)
    reference, alternate = (Session(e) for e in (left, right))
    assert (
        get_reading(reference, "orbit-lab", (1, 2, 1, 1, 0)).elapsed
        == get_reading(alternate, "orbit-lab", (1, 2, 1, 1, 0)).elapsed
        == "12"
    )
    a, b = (get_reading(p, "orbit-lab", (2, 2, 1, 1, 0)).elapsed for p in (reference, alternate))
    assert (Fraction(12) / Fraction(a), Fraction(12) / Fraction(b)) == (2, Fraction(5, 2))
    docs = {n: reference.evidence(n) for n in reference.manifest().evidence_files}
    assert (
        docs["facility.txt"].startswith("YOUR JOB") and json.loads(docs["calibration.json"]) is None
    )
    assert all("MindTrial" not in t and "retained current" not in t for t in docs.values())
    assert "exact fractions" in reference.manifest().action_contract["apparatus"].values()
    lm, rm = (Session(episode(v, 2)) for v in (58, 59))
    assert json.loads(lm.evidence("calibration.json")) == json.loads(
        rm.evidence("calibration.json")
    )
    assert set(json.loads(lm.evidence("calibration.json"))["installation"]) == {"e", "ring_pairs"}


def test_arrivals_preserve_fractional_phase_and_use_half_open_gates():
    j = physics.SAMPLE
    # At the exact positive return, u=4/3, new balance=8/3 and entry speed=10/3.
    elapsed = Fraction(16, 6)
    for late, expected in ((0, True), (1, False)):
        f = (Fraction(2), Fraction(2) + elapsed - 2 + late, Fraction(2))
        assert physics.capture(j, 0, f, 10, 2)[2:] == (True, expected)
    assert physics.capture(j, 0, (Fraction(3), Fraction(3), Fraction(2)), 10, 2)[2:] == (
        False,
        None,
    )
    # A positive hit half a tick late moves two thirds of a track unit before the kick.
    d = Fraction(8) - Fraction(2, 3)
    second = Fraction(25, 2) + 2 * d / 6
    assert physics.capture(j, 0, (Fraction(5, 2), second - 14, Fraction(2)), 10, 4)[2:] == (
        True,
        True,
    )


@pytest.mark.parametrize("theory", (1, 2, 3))
def test_receipt_and_prospective_evidence(theory, tmp_path):
    e = episode(986, theory)
    player = Session(e)
    recorder = AuditRecorder(player, tmp_path / "trial")
    result = public_policy(player)
    recorder.close()
    row = read_attempt(tmp_path / "trial")
    assert result.victory_code and row["receipt_verification"] == "original_secret_verified"
    assert row["first_commit"]["positive_captured"] and row["first_commit"]["negative_captured"]
    assert row["first_commit"]["evidence"]["classification"] == "guaranteed"
    assert len(row["experiments"]) == (0 if theory == 1 else 2)
    assert row["handoff"]["guaranteed_programs"] > 0


def test_switching_force_invalidates_a_winning_program_and_firing_is_irreversible(tmp_path):
    p = Session(episode(59))
    program = runtime.expected(episode(58))
    recorder = AuditRecorder(p, tmp_path / "wrong")
    assert act(p, runtime.operate("transfer")).ok
    assert not act(p, runtime.operate("orbit-lab")).ok
    assert not act(p, runtime.operate("core")).ok
    for invalid in ((1, 1, 0, 0, 1, 0, 0, 0), (0, 0, 0, 0, 1, 1, 9, 2)):
        assert not act(p, ConfigureAction(machine="core", settings=invalid)).ok
    assert act(p, ConfigureAction(machine="core", settings=program)).ok
    assert act(p, runtime.operate("core")).ok
    assert not act(p, runtime.operate("core")).ok
    assert not act(p, ConfigureAction(machine="core", settings=program)).ok
    assert act(p, FinishAction()).ok and p.status().status.value == "failed"
    recorder.close()
    row = read_attempt(tmp_path / "wrong")
    assert (
        row["first_commit"]["positive_captured"]
        and row["first_commit"]["negative_captured"] is False
    )
    assert row["first_commit"]["evidence"]["classification"] == "compatible"


def test_frozen_task_expansion_and_computation_access(tmp_path):
    runner = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    matrix = runner["panel"](RECIPE)
    runner["prepare"](tmp_path / "batch", "haiku", "coupled-cassette", "test-image", RECIPE)
    suite = json.loads((tmp_path / "batch/tasks.yaml").read_bytes())["task-config"]
    config = json.loads((tmp_path / "batch/config.yaml").read_bytes())["config"]
    assert [
        (p["name"], p["runs"][0]["model-parameters"]["effort"]) for p in config["providers"]
    ] == [("anthropic", "medium")]
    assert [t["name"] for t in config["tools"]] == ["nexus", "calculator"]
    assert suite["tool-selector"]["tools"] == [
        {"name": t, "max-calls": 96} for t in ("nexus", "calculator")
    ]
    tasks = suite["tasks"]
    assert len({t["name"] for t in tasks}) == 24 and len({t["prompt"] for t in tasks}) == 1
    configs = [t["tool-selector"]["service-inputs"]["nexus"] for t in tasks]
    assert Counter(s["theory-level"] for s in configs) == {1: 8, 2: 8, 3: 8}
    for s, row in zip(configs, matrix["rows"], strict=True):
        assert s["theory-level"] == row["theory"] and s["seed"] == str(row["seed"])
        assert s["science-family"] == FAMILY and "ontology-options" not in s
    for seed in {s["seed"] for s in configs}:
        assert {s["theory-level"] for s in configs if s["seed"] == seed} == {1, 2, 3}


def test_summary_distinguishes_physical_wins_from_missing_receipts_and_provider_errors():
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/coupled_cassette_panel.py"))
    shot = {
        "correct": True,
        "positive_captured": True,
        "negative_captured": True,
        "evidence": {"classification": "compatible"},
    }
    sample = {
        "condition": "hard",
        "catalogue_index": 3,
        "output_tokens": 12,
        "receipt_accepted": False,
    }
    rows = [
        {
            **sample,
            "force": 0,
            "harness": "Failed",
            "attempts": [
                {
                    "first_commit": shot,
                    "handoff": {},
                    "world_status": "active",
                    "receipt_verification": None,
                    "experiments": [],
                }
            ],
        },
        {**sample, "force": 1, "harness": "Error", "attempts": [], "output_tokens": None},
    ]
    hard = panel["summary"](rows)["arms"]["hard"]
    assert (
        hard["both_captures"] == 1
        and hard["accepted_receipts"] == 0
        and hard["verified_receipts"] == 0
    )
    assert hard["paired_accepted_receipts"] == {"incomplete": 1}
    assert hard["output_tokens"] == {"reported_rows": 1, "total": 12}
    assert hard["reasoning_tokens"] == {"reported_rows": 0, "total": None}


def test_opus_screen_replays_three_haiku_hard_jobs_with_the_same_settings(tmp_path):
    runner = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    screen = RECIPE.with_name("coupled-cassette-opus-screen.json")
    stage = "coupled-cassette"
    assert list(runner["schedule"](screen, stage, ["opus"])) == [("opus", stage, stage, 3)]
    assert list(runner["schedule"](RECIPE, stage, ["all"])) == [("haiku", stage, stage, 24)]

    suites, profiles = {}, {}
    for model, recipe in (("haiku", RECIPE), ("opus", screen)):
        batch = tmp_path / model
        runner["prepare"](batch, model, stage, "test-image", recipe)
        suites[model] = json.loads((batch / "tasks.yaml").read_bytes())["task-config"]
        config = json.loads((batch / "config.yaml").read_bytes())["config"]
        (provider,) = config["providers"]
        (run,) = provider["runs"]
        profiles[model] = (provider["name"], run["model-parameters"], config["tools"])
        assert run["model"] == f"claude-{model}-5-5"

    assert profiles["opus"] == profiles["haiku"]
    originals = {task["name"]: task for task in suites["haiku"].pop("tasks")}
    selected = suites["opus"].pop("tasks")
    assert suites["opus"] == suites["haiku"]
    assert [t["tool-selector"]["service-inputs"]["nexus"]["seed"] for t in selected] == [
        "986", "59", "437"
    ]
    for task in selected:
        assert task == originals[task["name"]]
        assert task["tool-selector"]["service-inputs"]["nexus"]["theory-level"] == 3

    rows = runner["panel"](screen)["rows"]
    for row in rows:
        row.update(harness="Error", attempts=[], receipt_accepted=False)
    stats = runner["calculator_pilot"]("coupled-cassette")["summary"](rows)["arms"]
    assert set(stats) == {"hard"}
    assert stats["hard"]["scheduled"] == 3 and stats["hard"]["completed"] == 0
    assert "paired_accepted_receipts" not in stats["hard"]


def test_historical_fixed_rack_shortcut_and_cassette_coverage():
    """Reproduce the empirical policy and the separate best-cassette upper bound."""
    jobs = json.loads(RECIPE.read_bytes())["jobs"]

    def wins(seed):
        job, law = physics.select(seed)
        rack = (1, 2, 3, 4)
        transit = physics.ring_time(law.rings, job, (*rack, 2, 1, 0, 0))
        tick = ceil(job.starting_period - transit)
        digits = tuple(map(int, f"{tick:03d}"))
        return [physics.fire(job, law, (*rack, c, *digits)).stabilized for c in (1, 2, 3)]

    sample = [wins(seed) for job in jobs for seed in job["seed_pair"]]
    assert [sum(column) for column in zip(*sample)] == [4, 4, 0]
    assert sum(map(any, sample)) == 8
    per_setup = 2 * len(physics.INSTALLATIONS)
    population = [
        wins(job["catalogue_index"] * per_setup + member)
        for job in jobs
        for member in range(per_setup)
    ]
    assert len(population) == 504
    assert sum(w[1] for w in population) == 223
    assert sum(map(any, population)) == 476

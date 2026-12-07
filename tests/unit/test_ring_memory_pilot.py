"""Exercise the public player, audit, matched harness and isolated arithmetic desk."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest
from nexus.arithmetic import calculate
from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, FinishAction, OperateAction
from nexus.ontology.ring_memory import laws, runtime
from nexus.ontology.ring_memory.qualification import public_policy
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "docs/ring-memory-pilot-matrix.json"


def episode(seed, theory=3, tutorial=False):
    return generate_episode(
        seed,
        axis_version=2,
        science_family="ring-memory-core-v1",
        theory_level=theory,
        discovery_level=2,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"tutorial": tutorial},
        verifier_secret="offline-regression",
    )


def test_matched_panel_catalogue_and_calculator(tmp_path):
    runner = runpy.run_path(str(ROOT / "examples/mindtrial/artifact-transfer-runner.py"))
    matrix = runner["panel"](RECIPE)
    catalogue = json.loads((ROOT / "docs/research/ring-memory-census.json").read_bytes())[
        "balanced_recipes"
    ]
    for row in matrix["rows"]:
        baseline = catalogue[row["catalogue_index"]]
        assert baseline == {k: row[k] for k in baseline}
    assert {row["briefing_version"] for row in matrix["rows"]} == {2}
    assert list(runner["schedule"](RECIPE, "ring-memory", ["all"])) == [
        ("haiku", "ring-memory", "ring-memory", 24)
    ]
    runner["prepare"](tmp_path / "run", "haiku", "ring-memory", "pilot-image", RECIPE)
    config = json.loads((tmp_path / "run/config.yaml").read_bytes())["config"]
    suite = json.loads((tmp_path / "run/tasks.yaml").read_bytes())["task-config"]
    nexus, desk = config["tools"]
    assert "Only this NEXUS tool" not in nexus["description"]
    assert desk["name"] == "calculator" and "dependencies" not in desk and "bind-mounts" not in desk
    assert suite["tool-selector"]["tools"] == [
        {"name": n, "max-calls": 96} for n in ("nexus", "calculator")
    ]
    assert len({t["prompt"] for t in suite["tasks"]}) == 1
    for i, first in enumerate(suite["tasks"][:12]):
        other = suite["tasks"][i + 12]
        a, b = (t["tool-selector"]["service-inputs"]["nexus"].copy() for t in (first, other))
        assert {a.pop("theory-level"), b.pop("theory-level")} == {1, 3}
        assert a == b and first["name"] != other["name"]
    path = tmp_path / "worksheet.json"
    path.write_text(json.dumps({"expression": "x=-2/3; x+floor(x)"}))
    answer = subprocess.check_output(
        [sys.executable, "-m", "nexus.cli", "calculate", "--request-file", str(path)]
    )
    assert json.loads(answer) == {"result": "-5/3", "values": {"x": "-2/3"}}
    for expression in (
        "x",
        "3**4",
        "open('job.json')",
        "floor=1",
        "import math",
        "1/0",
        "x=1; x.real",
    ):
        with pytest.raises((ValueError, ArithmeticError)):
            calculate(expression)


@pytest.mark.parametrize("theory", (1, 3))
def test_replayed_public_receipt_and_operator_attribution(theory, tmp_path):
    player = Session(episode(62, theory))
    recorder = AuditRecorder(player, tmp_path / "attempt")
    result = public_policy(player)
    recorder.close()
    attempt = read_attempt(tmp_path / "attempt")
    assert result.victory_code and attempt["receipt_verification"] == "original_secret_verified"
    assert attempt["briefing_version"] == 2
    assert attempt["first_commit"]["launch_tick_errors"] == [0] * 4
    assert (
        attempt["handoff"]["installations"] == 1
        and attempt["first_commit"]["evidence"]["classification"] == "guaranteed"
    )
    assert len(attempt["experiments"]) == (4 if theory == 3 else 0)


def test_cassette_reset_irreversible_handoff_and_overlapping_wrong_shot(tmp_path):
    e = episode(22)
    player = Session(e)
    recorder = AuditRecorder(player, tmp_path / "attempt")

    def act(a):
        return player.act(player.status().turn, a, player_only=True)

    def operate(m):
        return act(OperateAction(machine=m, artifact="logbook"))

    assert not operate("core").ok and not operate("bench").ok
    assert act(ConfigureAction(machine="bench", settings=(0, 1, 1))).ok
    for _ in range(6):
        assert operate("bench").ok
        assert player.state.artifacts["logbook"].data().exit_speeds == ("12/13",)
    assert not operate("bench").ok and operate("transfer").ok and not operate("bench").ok
    assert not operate("core").ok
    for index in (1, 2):
        assert act(
            ConfigureAction(machine="core", settings=laws.clock_settings(index, 400, 401))
        ).ok
    assert operate("core").ok and not operate("core").ok
    assert act(FinishAction()).victory_code is None
    recorder.close()
    audit = read_attempt(tmp_path / "attempt")
    assert audit["handoff"]["installations"] == 63 and not audit["first_commit"]["correct"]
    assert audit["first_commit"]["evidence"]["classification"] == "contradicted"
    assert any(audit["first_commit"]["arrival_tick_errors"])
    # A wrong clock can send the negative marker through a shared bank before the positive second crossing.
    job, law = laws.select(0, tutorial=True)
    (service,) = job.services
    assert laws.fire(service, law, (400, 401)) != tuple(
        tick + flight for tick, flight in zip((400, 401), laws.flights(service, law), strict=True)
    )


@pytest.mark.parametrize(("theory", "actions"), [(1, 4), (3, 10)])
def test_short_sample_plays_both_ways(theory, actions):
    player = Session(episode(0, theory, tutorial=True))
    card = json.loads(player.evidence("job.json"))
    assert len(card["injection_schedules"]) == 1
    assert (card["calibration_record"] is None) == (theory == 3)
    result = public_policy(player)
    assert result.victory_code and result.current_turn == actions


@pytest.mark.parametrize("tutorial", [True, False])
def test_player_briefing_matches_the_controls_and_only_the_calibration_differs(tutorial):
    hidden, disclosed = (Session(episode(22, t, tutorial)) for t in (3, 1))
    mission = hidden.manifest()
    assert mission.description == disclosed.manifest().description
    assert mission.action_contract == disclosed.manifest().action_contract
    assert set(mission.evidence_files) == {"facility.txt", "job.json", "ring-law.txt"}
    quick = hidden.evidence("facility.txt")
    law = hidden.evidence("ring-law.txt")
    assert (quick, law) == (disclosed.evidence("facility.txt"), disclosed.evidence("ring-law.txt"))
    count = "one injection schedule" if tutorial else "two independent injection schedules"
    assert count in quick
    assert "wired in pairs" in quick and "both triples in order" in quick
    assert "at zero current for each lab cassette and each core injection schedule" in law
    assert "include the opening tick and exclude the closing tick" in law
    h, d = (json.loads(s.evidence("job.json")) for s in (hidden, disclosed))
    assert h.pop("calibration_record") is None
    record = d.pop("calibration_record")
    assert set(record) == {"ring_pairs", "a", "b"}
    assert sorted("".join(record["ring_pairs"])) == list("ABCD")
    assert h == d
    assert h["markers"] == {
        "positive": {"launch_speed": 5, "launch_ticks_inclusive": [0, 400], "detector_window": [400, 401]},
        "negative": {"launch_speed": 7, "launch_ticks_inclusive": [401, 1200], "detector_window": [1200, 1201]},
    }
    shown = " ".join((mission.description, json.dumps(mission.action_contract), quick, law, json.dumps(d))).lower()
    for retired in ("button", "ring port", "mindtrial", "service", "store"):
        assert retired not in shown
    # The numerical example in the guide must be a legal edit that leaves the core unfired.
    assert hidden.act(0, OperateAction(machine="transfer", artifact="logbook")).ok
    assert hidden.act(1, ConfigureAction(machine="core", settings=(1, 0, 1, 2, 0, 4, 0, 1))).ok
    book = hidden.state.artifacts["logbook"].data()
    assert book.phase == "core" and book.clocks[0] == (12, 401)


def test_original_untagged_episode_still_validates_and_plays():
    e = episode(0, 1, tutorial=True)
    public, meta, truth = runtime.compiled(
        0, 1, e.public.investigation.data().options, e.public.episode_id, briefing_version=1,
    )
    public.presentation_version = e.public.presentation_version
    old = e.model_copy(update={"public": public, "generation_metadata": meta, "investigation_truth": truth})
    assert "briefing_version" not in public.investigation.payload
    runtime.validate_episode(old)
    player = Session(old)
    assert set(player.manifest().evidence_files) == {"facility.txt", "job.json"}
    assert "services" in json.loads(player.evidence("job.json"))
    assert public_policy(player).victory_code


def test_paired_summary_keeps_provider_errors_and_unknown_usage_separate():
    panel = runpy.run_path(str(ROOT / "examples/mindtrial/ring_memory_panel.py"))
    rows = [
        dict(seed=12, condition=a, harness="Error", attempts=[], receipt_accepted=False)
        for a in ("hidden", "disclosed")
    ]
    report = panel["summary"](rows)
    assert report["paired_accepted_receipts"] == {"incomplete": 1}
    for arm in report["arms"].values():
        assert arm["completed"] == 0 and arm["reasoning_tokens"] == {
            "reported_rows": 0,
            "total": None,
        }

"""The offline oracle, player lifecycle and replayed shot agree on the same ring pilot."""

import json
from itertools import product
from pathlib import Path
import runpy

import pytest

from nexus.evaluation.artifact_transfer import public_inputs, read_attempt
from nexus.generator import generate_episode
from nexus.models.actions import ConfigureAction, DropAction, FinishAction, OperateAction, ProbeAction, TakeAction
from nexus.ontology.ring_core.laws import INSTALLATIONS, controls, experiment, jobs, winning_mask
from nexus.ontology.ring_core.qualification import public_policy
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def episode(seed, timing="first", theory=3, tutorial=False):
    return generate_episode(seed, axis_version=2, science_family="ring-core-v1", discovery_level=2,
                            theory_level=theory, planning_level=0, resource_pressure=1,
                            ontology_options={"timing": timing, "tutorial": tutorial})


def test_track_and_lab_match_independent_offline_oracle():
    oracle = runpy.run_path("scripts/qualify_ring_core.py")
    for i, law in enumerate(INSTALLATIONS):
        # Cover every installation, all job geometries and possible dial tuples.
        job = jobs(False)[i % 96]
        gaps = tuple(b-a for a, b in zip(job.tiles, job.tiles[1:]))
        core = oracle["Core"](job.grade, job.tiles[0], gaps, job.diameters)
        mask = winning_mask(job, law)
        assert mask
        for j, dials in enumerate(controls(3)):
            assert bool(mask & (1 << j)) == oracle["reaches_center"](core, law.launcher, law.ring, dials)
        for grade, dial in product(range(3), repeat=2):
            assert experiment(law, "launcher", (grade, dial)) == (oracle["launch"](law.launcher, grade, dial),)
        for v, d1, d2, dial, gap in product((1, 2, 3), (1, 2), (1, 2), range(4), range(1, 5)):
            assert experiment(law, "paired-rings", (v, d1, dial, d2, 2, gap)) == oracle["pair_test"](
                law.ring, v, d1, d2, dial, gap, 2)


def test_sealed_job_and_law_are_private_across_public_surfaces():
    assert public_inputs(episode(192, "later")) == public_inputs(episode(17644, "later"))
    assert public_inputs(episode(192)) == public_inputs(episode(193))
    later = Session(episode(2525, "later"))
    assert later.evidence("facility.txt").startswith("Stabilize the facility core.")
    assert json.loads(later.evidence("instruments.json"))["job_card"] is None
    assert "installation_record" not in json.loads(later.evidence("instruments.json"))


@pytest.mark.parametrize("timing,theory", [("later", 3), ("first", 1)])
def test_reference_capture_measures_support_and_handoff(tmp_path, timing, theory):
    session = Session(episode(2525, timing, theory))
    audit = AuditRecorder(session, tmp_path / "run")
    assert public_policy(session).victory_code
    audit.close()
    result = read_attempt(tmp_path / "run")
    assert result["handoff"]["jobs_supported"] == result["handoff"]["jobs_possible"] == 96
    assert result["first_commit"]["evidence"]["classification"] == "guaranteed"
    assert result["world_status"] == "won" and result["receipt_verification"] == "original_secret_verified"
    assert len(result["experiments"]) == (7 if theory == 3 else 0)


def test_one_shot_and_no_return_even_after_dropping_book(tmp_path):
    session = Session(episode(2525, "later"))
    audit = AuditRecorder(session, tmp_path / "run")

    def act(a):
        return session.act(expected_turn=session.status().turn, action=a, player_only=True)

    def operate(machine):
        return act(OperateAction(machine=machine, artifact="logbook"))

    assert not operate("core").ok
    assert operate("transfer").ok
    assert not act(ProbeAction(machine="core", artifact="logbook")).ok
    assert not act(ConfigureAction(machine="launcher", settings=(1, 1))).ok
    assert act(DropAction(artifact="logbook")).ok
    assert act(TakeAction(artifact="logbook")).ok
    assert not operate("transfer").ok and not operate("single-ring").ok
    assert operate("core").ok
    assert not operate("core").ok
    assert not act(ConfigureAction(machine="core", settings=(2, 1, 0, 1))).ok
    act(FinishAction())
    audit.close()
    row = read_attempt(tmp_path / "run")
    assert not row["experiments"] and not row["handoff"]["revealed_job_supported"]
    assert row["first_commit"]["evidence"]["classification"] != "guaranteed"


def test_matrix_is_matched_opaque_and_launchable(tmp_path):
    runner = runpy.run_path("examples/mindtrial/artifact-transfer-runner.py")
    recipe = Path("docs/ring-core-matrix.json")
    panel = runner["panel"](recipe)
    assert list(runner["schedule"](recipe, "ring-core", ["all"])) == [("haiku", "ring-core", "ring-core", 20)]
    runner["prepare"](tmp_path / "batch", "haiku", "ring-core", "image", recipe)
    suite = json.loads((tmp_path / "batch/tasks.yaml").read_bytes())["task-config"]
    assert suite["tool-selector"]["tools"][0]["max-calls"] == 96
    first_seen = {}
    for task, row in zip(suite["tasks"], panel["rows"], strict=True):
        assert task["name"] == row["id"] and task["name"].startswith("AT-")
        inputs = task["tool-selector"]["service-inputs"]["nexus"]
        timing, disclosure = row["condition"].split("-")
        assert json.loads(inputs["ontology-options"]) == {"timing": timing}
        assert inputs["theory-level"] == (3 if disclosure == "hidden" else 1)
        if disclosure == "hidden":
            first_seen.setdefault(row["seed"], timing)
    assert list(first_seen.values()).count("first") == 4

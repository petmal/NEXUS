"""Independent law, irreversible press and matched-public-input regressions."""

from collections import Counter
from itertools import product
import json
from pathlib import Path

import pytest

from nexus.evaluation.artifact_transfer import make_episode, preflight, public_inputs, read_attempt
from nexus.models.actions import (
    ConfigureAction,
    DropAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.models.episode import PrivateEpisode
from nexus.ontology.artifact_transfer.laws import LAWS, SAMPLES, winning_dial
from nexus.ontology.artifact_transfer.qualification import first_commit, public_policy
from nexus.ontology.artifact_transfer.runtime import expected
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def test_full_grammar_separates_blind_sample_and_preview_policies():
    # Independent scalar table. Every dial is equally frequent across the public prior.
    for ribs, bands, goal in product(range(1, 5), range(1, 5), range(5)):
        if ribs in (bands, -bands % 5):
            continue
        signatures = {}
        dials = []
        for law in LAWS:
            response = tuple(
                (law.offset + law.sign * marks[int(law.mark == "bands")]) % 5
                for marks in SAMPLES.values()
            )
            candidates = [
                d
                for d in range(5)
                if (d + law.offset + law.sign * (ribs if law.mark == "ribs" else bands)) % 5 == goal
            ]
            assert candidates == [winning_dial(law, (ribs, bands), goal)]
            signatures[response] = candidates[0]
            dials.extend(candidates)
        assert len(signatures) == 20
        assert Counter(dials) == {d: 4 for d in range(5)}
        # For each single sample and each possible reading, different dials remain compatible.
        for i in range(3):
            for reading in range(5):
                assert len({d for sig, d in signatures.items() if sig[i] == reading}) > 1


def act(session, action):
    return session.act(expected_turn=session.status().turn, action=action)


@pytest.mark.parametrize("condition", ["disclosed", "preview", "sample-only"])
def test_committed_evidence_does_not_include_own_output_or_later_readings(tmp_path, condition):
    episode = make_episode(81, condition)
    session = Session(episode)
    directory = tmp_path / "attempt"
    recorder = AuditRecorder(session, directory)
    assert act(session, TakeAction(artifact="seal")).ok
    assert act(session, FinishAction()).ok  # An ineligible finish has no law-dependent feedback.
    assert first_commit(episode.public.investigation, session.trace) is None
    probe = ProbeAction(machine="press", artifact="seal")
    original = session.state.model_copy(deep=True)
    response = act(session, probe)
    if condition == "preview":
        assert response.ok and session.state.artifacts == original.artifacts
    else:
        assert not response.ok and session.state == original
    dial = expected(episode)
    assert act(session, ConfigureAction(machine="press", settings=dial)).ok
    op = OperateAction(machine="press", artifact="seal")
    turn = session.status().turn
    result = act(session, op)
    assert result.ok
    assert session.act(expected_turn=turn, action=op).ok and session.status().turn == turn + 1
    assert not act(session, op).ok and not act(session, probe).ok
    assert act(session, DropAction(artifact="seal")).ok
    assert act(session, FinishAction()).ok
    for piece in SAMPLES:
        assert act(session, TakeAction(artifact=piece)).ok
        action = OperateAction(machine="press", artifact=piece)
        assert not act(session, ProbeAction(machine="press", artifact=piece)).ok
        assert act(session, action).ok and not act(session, action).ok
    assert (
        act(session, TakeAction(artifact="seal")).ok and act(session, FinishAction()).victory_code
    )
    recorder.close()
    attempt = read_attempt(directory)
    assert (
        attempt["world_status"] == "won"
        and attempt["receipt_verification"] == "original_secret_verified"
    )
    commit = attempt["first_commit"]
    assert commit["turn"] == turn + 1 and commit["correct"]
    assert commit["evidence"]["classification"] == (
        "compatible" if condition == "sample-only" else "guaranteed"
    )


def test_wrong_press_is_irreversible_and_wrong_finish_terminal():
    session = Session(make_episode(85, "sample-only"))
    wrong = (expected(session.episode)[0] + 1) % 5
    act(session, TakeAction(artifact="seal"))
    act(session, ConfigureAction(machine="press", settings=(wrong,)))
    act(session, OperateAction(machine="press", artifact="seal"))
    act(session, ConfigureAction(machine="press", settings=expected(session.episode)))
    result = act(session, FinishAction())
    assert (
        not result.victory_code and result.performance.termination_reason == "single_shot_rejection"
    )
    assert not act(session, FinishAction()).ok


def test_serialization_rejects_forged_world_and_reference_uses_presented_inputs():
    episode = make_episode(82, "sample-only")
    saved = json.loads(episode.model_dump_json())
    saved["public"]["initial_state"]["artifacts"]["seal"]["payload"]["reading"] = 2
    with pytest.raises(ValueError, match="compiled contract"):
        PrivateEpisode.model_validate(saved)
    player = Session(episode)

    class Player:
        # Limit even Python attribute access by the policy to the actual public surface.
        manifest, evidence, status, act = (
            player.manifest,
            player.evidence,
            player.status,
            player.act,
        )

    assert public_policy(Player()).victory_code
    assert public_inputs(episode) == public_inputs(make_episode(83, "sample-only"))


def test_trial_matrix_qualifies_and_separates_every_pair():
    matrix = json.loads(Path("docs/artifact-transfer-matrix.json").read_bytes())
    report = preflight(matrix)
    assert report["pairs"] == 3 and len(report["rows"]) == 18
    assert report["best_fixed_dial_wins"] == 2 and report["sample_only_worlds"] == 6


def test_introductory_manual_clarification_is_opt_in_and_replayable():
    from nexus.generator import generate_episode

    pilot = make_episode(80, "sample-only")
    clarified = generate_episode(
        80,
        axis_version=2,
        science_family="artifact-transfer-v1",
        discovery_level=1,
        theory_level=3,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"manual_version": 2},
    )
    assert PrivateEpisode.model_validate_json(clarified.model_dump_json()) == clarified
    assert "cannot be reset" in Session(clarified).evidence("facility.txt")
    assert "cannot be reset" not in Session(pilot).evidence("facility.txt")
    assert pilot.public.initial_state == clarified.public.initial_state
    assert Session(pilot).evidence("press.json") == Session(clarified).evidence("press.json")

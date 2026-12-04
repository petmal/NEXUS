"""Exercise both four-die setup sources through the compiled workshop and player evidence."""

from itertools import product
import json

import pytest

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode, qualify_episode
from nexus.models.actions import OperateAction, TakeAction
from nexus.ontology.artifact_transfer import four_die
from nexus.ontology.artifact_transfer.adaptive_generation import validate_episode
from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import public_policy
from nexus.protocol.audit import AuditRecorder
from nexus.protocol.session import Session


def workshop(seed, mode, theory=3, **overrides):
    return generate_episode(
        seed,
        axis_version=2,
        science_family="artifact-transfer-v2",
        discovery_level=2,
        theory_level=theory,
        planning_level=0,
        resource_pressure=1,
        ontology_options={"workshop_mode": mode, **overrides},
    )


@pytest.mark.parametrize(
    ("mode", "seed", "depth"),
    [
        ("catalogue", 2, 3),
        ("catalogue", 17, 3),
        ("random", 2, 1),
        ("random", 3, None),
        ("random", 7, 3),
    ],
)
def test_modes_qualification_replay_and_audit(monkeypatch, tmp_path, mode, seed, depth):
    if mode == "random":
        monkeypatch.setattr(
            four_die, "catalogue", lambda: pytest.fail("random loaded the catalogue")
        )
    ep = workshop(seed, mode)
    validate_episode(ep)
    cert = ep.generation_metadata.investigation_certificate
    assert cert["minimum_worst_case_blanks"] == depth
    assert cert["workshop_mode"] == mode
    assert ("catalogue_version" in cert) == (mode == "catalogue")
    session = Session(ep)
    manual = json.loads(session.evidence("press.json"))
    assert len(manual["blanks"]) == 3 and len(manual["dies"]) == 4
    assert manual["seal_passes"] == manual["blank_passes"] == 6
    assert set(manual["cam_mountings"]) == {"1-2", "2-3"} and manual["disclosed"] is None
    assert "workshop_mode" not in manual and "catalogue" not in session.evidence("press.json")
    assert "four marking dies" in session.evidence("facility.txt")
    assert qualify_episode(ep).passed == (depth is not None)
    if depth is None:
        assert not cert["guaranteed_within_blank_budget"] and "reference_action_upper" not in cert
        return
    audit = AuditRecorder(session, tmp_path / "attempt")
    assert public_policy(session).victory_code
    audit.close()
    result = read_attempt(tmp_path / "attempt")
    assert result["workshop_mode"] == mode and result["minimum_worst_case_blanks"] == depth
    assert result["first_commit"]["evidence"]["classification"] == "guaranteed"
    assert result["first_preparation_losing_guarantee"] is None


@pytest.mark.parametrize("seed", [0, 2])
def test_fourth_die_uses_factory_cam_on_every_piece(seed):
    ep = workshop(seed, "random", theory=1)
    player = Session(ep)
    data = json.loads(player.evidence("press.json"))
    law = data["disclosed"]
    order, layout = data["mark_order"], data["layout"]

    def expected(marks):
        carry = 0
        for step in range(6):
            if step:
                a, b = map(int, law["cam_mount"].split("-"))
                carry = {a: b, b: a}.get(carry, carry)
            s = marks[order.index(layout["selector"])]
            role = "response_one" if law["regime"] else "response_zero"
            r = marks[order.index(layout[role])]
            carry = (
                carry
                + layout["offset"]
                + layout["sign"] * (law["regime"] * s + law["coupling"] * r)
            ) % 5
            marks = marks[1:] + marks[:1]
        return carry

    for artifact in ["blank-1", "seal"]:
        assert player.act(
            expected_turn=player.status().turn, action=TakeAction(artifact=artifact)
        ).ok
        if artifact == "blank-1":
            stamp = OperateAction(machine="combination-die", artifact=artifact)
            assert player.act(expected_turn=player.status().turn, action=stamp).ok
            assert not player.act(expected_turn=player.status().turn, action=stamp).ok
        action = OperateAction(machine="press", artifact=artifact)
        result = player.act(expected_turn=player.status().turn, action=action)
        payload = result.events[0]["details"]["result"]["payload"]
        marks = data["seal_marks"] if artifact == "seal" else data["dies"]["combination-die"]
        assert payload["marks"] == marks and payload["reading"] == expected(marks)


def test_stock_and_mechanism_are_reproducible_and_independent():
    for seed in range(12):
        catalogued = four_die.select(seed, "catalogue")
        random = four_die.select(seed, "random")
        assert catalogued == four_die.select(seed, "catalogue")
        assert random == four_die.select(seed, "random")
        assert catalogued[2:4] == random[2:4]  # Separate seed streams for the job target and truth.
    rows = four_die.catalogue()
    assert len(set(rows)) * 3 == 9528
    assert all(row[0] in (0, 1) and len(set(row[4:])) == 4 for row in rows)


@pytest.mark.parametrize("seed", range(8))
def test_catalogue_policies_depend_on_both_previous_readings(seed):
    search = ExperimentSearch(workshop(seed, "catalogue").public.investigation.data())
    laws = search.laws
    assert search.fixed(laws, ()) <= 3
    assert search.best(laws, 2) <= 6 and search.best(laws, 3) == 8
    pairs = tuple(product(search.dies, repeat=2))
    assert all(
        any(search.best(g, 1) < len(g) for g in search.groups(laws, panel)) for panel in pairs
    )
    assert all(
        any(max(search.fixed(g, p) for p in pairs) < len(g) for g in search.groups(laws, [die]))
        for die in search.dies
    )


def test_four_die_options_reject_conflicting_controls():
    for options in ({"blank_passes": 1}, {"extra_blank": False}, {"target_preview": True}):
        with pytest.raises(ValueError, match="four-die modes require"):
            workshop(1, "catalogue", **options)

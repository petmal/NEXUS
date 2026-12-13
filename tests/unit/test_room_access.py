"""A one-way entrance, two-way interior and shared personal equipment."""

from io import StringIO
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from typer.testing import CliRunner

from nexus.cli import app
from nexus.engine import canonical_hash, execute_with_trace, replay, step
from nexus.io import load_private, save_episode
from nexus.models.actions import DropAction, MoveAction, TakeAction
from nexus.models.episode import PrivateEpisode
from nexus.models.world import INVENTORY, Room
from nexus.presentation import evidence, evidence_files
from nexus.protocol.http import create_app, create_single_session_app
from nexus.protocol.session import Session
from nexus.protocol.stdio import run_jsonl
from nexus.render.commands import candidates
from nexus.render.observer import _room_exits
from nexus.solver import solve
from nexus.solver.belief import solve_compressed_physical
from test_rules_engine import build_episode


def example():
    episode = build_episode()
    public = episode.public
    public.rooms["R2"] = Room(id="R2", label="Annex")
    public.directed_edges = (("R0", "R1"),)
    public.edges = (("R1", "R2"),)
    public.evidence_files = {"common": "shared", "start": "front", "order": "back"}
    public.evidence_rooms = {"start": ("R0",), "order": ("R1", "R2")}
    artifact = public.initial_state.artifacts["A1"]
    artifact.location = INVENTORY
    artifact.always_carried = True
    episode.generation_metadata.guaranteed_policy_action_count = 3
    return PrivateEpisode.model_validate(episode.model_dump())


def test_one_way_paths_and_equipment_are_respected_by_both_solvers():
    episode = example()
    session = Session(episode)
    assert _room_exits(episode) == {"R0": ("R1",), "R1": ("R2",), "R2": ("R1",)}
    assert candidates("drop ", ("drop",), (), session.observe()) == []
    for action in (TakeAction(artifact="A1"), DropAction(artifact="A1")):
        before = canonical_hash(session.state)
        assert not session.act(0, action).ok
        assert canonical_hash(session.state) == before
    enter = MoveAction(target="R1")
    assert session.act(0, enter).observation.exits == ("R2",)
    assert session.act(0, enter).duplicate
    before = canonical_hash(session.state)
    assert not session.act(1, MoveAction(target="R0")).ok
    assert canonical_hash(session.state) == before
    assert session.act(1, MoveAction(target="R2")).ok
    assert session.act(2, enter).ok
    assert session.state.resources.actions_remaining == 5
    for solver in (solve, solve_compressed_physical):
        solution = solver(episode)
        assert solution.solvable and len(solution.plan) == 3
        final, trace = execute_with_trace(episode, list(solution.plan))
        assert final.artifacts["A1"].always_carried and final.terminal_status == "won"
        assert replay(episode, trace) == final
        reverse = example()
        reverse.public.directed_edges = (("R1", "R0"),)
        assert not solver(reverse).solvable


@pytest.mark.parametrize("changes", [
    {"directed_edges": (("R0", "missing"),)},
    {"directed_edges": (("R0", "R0"),)},
    {"directed_edges": (("R1", "R2"),)},
    {"directed_edges": (("R0", "R1"), ("R1", "R0"))},
    {"evidence_rooms": {"order": ("nowhere",)}},
    {"evidence_rooms": {"missing": ("R0",)}},
    {"evidence_rooms": {"order": ()}},
])
def test_malformed_room_rules_rejected(changes):
    data = example().model_dump()
    data["public"].update(changes)
    with pytest.raises(ValidationError):
        PrivateEpisode.model_validate(data)


def test_legacy_encoding_and_portable_objects_unchanged():
    episode = build_episode()
    for key in ("directed_edges", "always_carried", "local_configuration", "evidence_rooms"):
        assert key not in episode.model_dump_json()
    state = step(episode.public.initial_state, TakeAction(artifact="A1"), episode).state
    assert step(state, DropAction(artifact="A1"), episode).ok
    episode.public.initial_state.artifacts["A1"].always_carried = True
    with pytest.raises(ValidationError, match="always-carried"):
        PrivateEpisode.model_validate(episode.model_dump())


def test_scoped_evidence_export_terminal_and_jsonl(tmp_path):
    episode = example()
    assert evidence_files(episode.public) == {"common": "shared", "start": "front"}
    with pytest.raises(KeyError):
        evidence(episode.public, "order")
    save_episode(episode, tmp_path)
    assert load_private(tmp_path / "private.json") == episode
    assert "order" not in (tmp_path / "manifest.json").read_text()
    assert sorted(p.name for p in (tmp_path / "attachments").iterdir()) == ["common", "start"]
    result = CliRunner().invoke(app, ["play", str(tmp_path / "private.json")],
        input="evidence order\nmove R1\nmission\nevidence order\nevidence start\nquit\n")
    assert result.exit_code == 0, result.exception
    assert "common, order" in result.stdout and result.stdout.count("Unknown file.") == 2
    requests = [
        {"operation": "manifest"},
        {"operation": "evidence", "filename": "order"},
        {"operation": "action", "expected_turn": 0, "action": {"type": "move", "target": "R1"}},
        {"operation": "manifest"},
        {"operation": "evidence", "filename": "order"},
    ]
    output = StringIO()
    run_jsonl(episode, StringIO("".join(json.dumps(r) + "\n" for r in requests)), output)
    initial, a, b, c, d, e = map(json.loads, output.getvalue().splitlines())
    assert initial["observation"]["exits"] == ["R1"]
    assert a["evidence_files"] == ["common", "start"]
    assert b["ok"] is False and "back" not in str(b) and c["ok"]
    assert d["evidence_files"] == ["common", "order"] and e["content"] == "back"


@pytest.mark.parametrize("multiple", [False, True])
def test_direct_http_reads_follow_the_session_room(multiple):
    episode = example()
    client = TestClient((create_app if multiple else create_single_session_app)(episode))
    def open_session():
        return "/sessions/" + client.post("/sessions").json()["session_id"] if multiple else ""

    path = open_session()
    other = open_session() if multiple else None
    assert client.get(path + "/evidence/order").status_code == 404
    assert client.post(path + ("/actions" if multiple else "/action"), json={
        "expected_turn": 0, "action": {"type": "move", "target": "R1"},
    }).json()["ok"]
    assert client.get(path + "/manifest").json()["evidence_files"] == ["common", "order"]
    assert client.get(path + "/evidence/order").text == "back"
    assert client.get(path + "/evidence/start").status_code == 404
    if other:
        for base in ("", other):
            assert client.get(base + "/evidence/order").status_code == 404
            assert client.get(base + "/manifest").json()["evidence_files"] == ["common", "start"]

"""Offline benchmark uploads must preserve denominators, joins and private boundaries."""

import csv
import importlib.util
import io
import json
import stat
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SPEC = importlib.util.spec_from_file_location(
    "benchmark_archive", ROOT / "examples/mindtrial/benchmark/archive.py"
)
archive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(archive)


def _attempt(slot, number, score, world, cost):
    return {
        "slot": slot, "number": number, "state": "finished", "reserved": "0",
        "started": 0, "ended": 3, "stderr": "private diagnostic",
        "result": {
            "score": score, "kind": {1: "Passed", 0: "Failed", None: "Error"}[score],
            "world": world, "receipt_accepted": score == 1,
            "validator": "Valid victory code" if score else "Invalid victory code",
            "metrics": {"trace_replay_verified": True, "precision_first": False,
                        "game_metrics_verified": True, "public_capture_complete": True,
                        "precision_recovered": True, "forecast_correct": {"ring": True}},
            "cost": cost, "cost_unknown": cost is None, "raw_response": "private payload",
            "evidence": [{"kind": "shot", "turn": 8, "negative_launch_ticks": "247/8",
                          "unused": "private note"}],
        },
    }


@pytest.fixture
def snapshot():
    matrix = json.loads((ROOT / "docs/NEXUS-three-lab-matrix-v1.json").read_text())
    slots = {game["slot"]: {"state": "pending", "score": None, "selected": None,
                            "reason": "", "deadline": None} for game in matrix["assignments"]}
    first, second = (g["slot"] for g in matrix["assignments"] if g["pair"] == "astra-s1")
    slots[first].update(state="scored", score=1, selected=2)
    slots[second].update(state="scored", score=0, selected=1)
    slots["control"] = {"state": "scored", "score": 1, "selected": 1}
    return {
        "run_id": "fixture-1", "revision": 1, "slots": slots, "matrix": matrix,
        "manifest": {"nexus_commit": "a" * 40, "secrets": ["private key"]},
        "attempts": [_attempt("control", 1, 1, "won", "0.1"),
                     _attempt(first, 1, None, "active", "2"),
                     _attempt(first, 2, 1, "won", "3"),
                     _attempt(second, 1, 0, "won", None)],
        "budget": {"wallets": {"openai": {"spent": "5.1", "balance": "private balance"}},
                   "totals": {"spent": "5.1", "unknown": 1}},
    }


def _read(path):
    with zipfile.ZipFile(path) as bundle:
        return {name: bundle.read(name) for name in bundle.namelist()}


def test_scopes_keep_pair_order_controls_charge_uncertainty_and_attempts(tmp_path, snapshot):
    path = archive.publish(tmp_path, snapshot)
    meta = archive.verify(path)
    assert meta["status"] == "PARTIAL" and meta["closed"] == 2 and meta["planned"] == 160
    assert meta["scored"] == 2 and meta["complete_pairs"] == 1 and meta["unknown_costs"] == 1
    assert path.stat().st_mode & 0o077 == 0
    files = _read(path)
    for name in [b"private note", b"private key", b"private diagnostic", b"private balance",
                 b"private payload", b"api-key", b"OPENAI_API_KEY"]:
        assert name not in b"".join(files.values())
    summary = json.loads(files["summary.json"])
    assert summary["reported_usd"] == "5.1" and summary["wins"] == 1
    assert summary["initial_wins"] == 0 and summary["physical_wins"] == 2
    assert summary["panels"]["standard"]["planned"] == 152
    assert summary["panels"]["orbit"]["planned"] == 8
    assert summary["panels"]["standard"]["common_tasks"] == []
    rows = list(csv.DictReader(io.StringIO(files["pairs.csv"].decode())))
    assert len(rows) == 80 and rows[0]["wins"] == "1" and rows[1]["wins"] == ""
    assert any(json.loads(line)["control"] for line in files["attempts.jsonl"].splitlines())
    assert json.loads(files["evidence.jsonl"].splitlines()[1])["events"][0]["negative_launch_ticks"] == "247/8"

    pair = archive.publish(tmp_path, snapshot, pair="astra-s1")
    assert pair.parent.name == "pairs"
    assert archive.verify(pair)["attempts"] == 3
    data = _read(pair)
    assert json.loads(data["summary.json"])["reported_usd"] == "5"
    assert json.loads(data["budget.json"])["scope"] == "entire_run"
    games = list(csv.DictReader(io.StringIO(data["games.csv"].decode())))
    assert [x["seed"] for x in games] == ["1445", "1447"]
    assert games[1]["score"] == "0" and games[1]["world"] == "won"
    stage = archive.publish(tmp_path, snapshot, stage=5)
    assert stage.parent.name == "stages" and archive.verify(stage)["planned"] == 8
    assert path.exists()


def test_republish_after_crash_preserves_prior_checkpoint(tmp_path, snapshot, monkeypatch):
    initial = archive.publish(tmp_path, snapshot)
    with pytest.raises(FileExistsError):
        archive.publish(tmp_path, snapshot)
    for slot in snapshot["slots"].values():
        if slot["state"] == "pending":
            slot.update(state="unscored", reason="=unsafe()")
    snapshot["revision"] += 1

    def interrupt(path):
        raise OSError("interrupted validation")

    with monkeypatch.context() as m:
        m.setattr(archive, "verify", interrupt)
        with pytest.raises(OSError, match="interrupted validation"):
            archive.publish(tmp_path, snapshot)
    assert list(tmp_path.glob("*.zip")) == [initial] and not list(tmp_path.glob("*.tmp"))
    final = archive.publish(tmp_path, snapshot)
    assert archive.verify(final)["status"] == "FINAL"
    assert b"'=unsafe()" in _read(final)["games.csv"]
    assert (tmp_path / "history" / initial.name).is_file()
    assert not initial.exists()


@pytest.mark.parametrize("fault", [
    "key", "receipt", "unsafe_id", "missing", "duplicate", "unverified", "reused_trace", "gap"
])
def test_fail_closed_on_bad_ledger(tmp_path, snapshot, fault):
    result = snapshot["attempts"][2]["result"]
    if fault == "reused_trace":
        result["trace"] = snapshot["attempts"][3]["result"]["trace"] = "same"
    elif fault == "gap":
        snapshot["attempts"].pop(1)
    elif fault == "key":
        config = snapshot["matrix"]["control"]["provider_config"]
        config["client-config"]["api-key"] = "do not export"
    elif fault == "receipt":
        result["evidence"][0]["calculator_result"] = "NX-ABCD-ABCD-ABCD-ABCD"
    elif fault == "unsafe_id":
        snapshot["run_id"] = "../elsewhere"
    elif fault == "missing":
        snapshot["attempts"].pop()
    elif fault == "duplicate":
        snapshot["attempts"].append(snapshot["attempts"][1])
    elif fault == "unverified":
        result["metrics"]["trace_replay_verified"] = False
    with pytest.raises(ValueError):
        archive.publish(tmp_path, snapshot)
    assert not list(tmp_path.glob("*.zip"))


@pytest.mark.parametrize("fault", ["truncated", "path", "symlink", "digest", "rehashed_score"])
def test_verify_rejects_bad_zip_even_after_rehashing(tmp_path, snapshot, fault):
    path = archive.publish(tmp_path, snapshot)
    contents = _read(path)
    if fault == "truncated":
        path.write_bytes(path.read_bytes()[:-12])
    else:
        if fault == "path":
            contents["../bad"] = contents.pop("README.md")
        if fault == "digest":
            contents["README.md"] += b"extra"
        if fault == "rehashed_score":
            summary = json.loads(contents["summary.json"])
            summary["wins"] += 1
            contents["summary.json"] = archive._json(summary)
            manifest = json.loads(contents.pop("manifest.json"))
            del contents["SHA256SUMS"]
            manifest["members"] = archive._digests(contents)
            contents["manifest.json"] = archive._json(manifest)
            contents["SHA256SUMS"] = archive._checksums(contents)
        with zipfile.ZipFile(path, "w") as bundle:
            for name, payload in contents.items():
                entry = zipfile.ZipInfo(name)
                if fault == "symlink" and name == "games.csv":
                    entry.external_attr = stat.S_IFLNK << 16
                bundle.writestr(entry, payload)
    with pytest.raises(ValueError):
        archive.verify(path)


def test_late_charge_replaces_estimate_and_active_reservation_is_separate(tmp_path, snapshot):
    snapshot["attempts"][1]["settled"] = "2.12"
    snapshot["attempts"][3]["settled"] = "1.10"
    pending = next(s for s, v in snapshot["slots"].items() if v["state"] == "pending")
    snapshot["slots"][pending]["state"] = "running"
    snapshot["attempts"].append({
        "slot": pending, "number": 1, "state": "running", "reserved": "12", "result": {},
    })
    snapshot["budget"]["totals"].update(spent="6.32", reserved="12", unknown=0)
    path = archive.publish(tmp_path, snapshot)
    summary = json.loads(_read(path)["summary.json"])
    assert summary["reported_usd"] == "6.32" and summary["unknown_costs"] == 0
    lines = [json.loads(line) for line in _read(path)["attempts.jsonl"].splitlines()]
    assert lines[1]["estimate"] == "2" and lines[1]["cost"] == "2.12"
    assert lines[3]["cost_basis"] == "settled"
    assert lines[4]["cost_basis"] == "pending" and lines[4]["cost"] is None
    snapshot["budget"]["totals"]["spent"] = "8.32"
    with pytest.raises(ValueError, match="budget"):
        archive.publish(tmp_path, snapshot)


def test_glm_route_revision_preserves_evidence_and_costs_but_replaces_scores(tmp_path, snapshot):
    slots = [g["slot"] for g in snapshot["matrix"]["assignments"] if g["pair"] == "glm-s1"]
    provider = snapshot["matrix"]["presets"]["glm"]["provider_config"]["runs"][0]["model-parameters"]
    provider["provider"] = {"require_parameters": True, "only": ["reka", "modal"]}
    snapshot["manifest"]["recovery"] = {"starts": 39}
    snapshot["manifest"]["glm_revision"] = {
        "approval": "private approval", "slots": slots, "renders": {s: "a"*64 for s in slots},
        "provider": {"require_parameters": True}, "starts": 41,
    }
    for slot in slots:
        snapshot["attempts"].append(dict(_attempt(slot, 1, 0, "failed", "1"),
                                         superseded=True, settled="0.25"))
    snapshot["budget"]["totals"]["spent"] = "5.60"
    files = _read(archive.publish(tmp_path, snapshot))
    assert b"private approval" not in files["manifest.json"]
    assert json.loads(files["manifest.json"])["glm_revision"]["provider"] == {"require_parameters": True}
    rows = [r for r in csv.DictReader(io.StringIO(files["games.csv"].decode())) if r["slot"] in slots]
    assert all(r["world"] == r["kind"] == r["initial_score"] == "" for r in rows)
    old = [json.loads(line) for line in files["attempts.jsonl"].splitlines()[-2:]]
    assert all(r["superseded"] and r["score"] == 0 and r["cost"] == "0.25" for r in old)
    assert all(json.loads(line)["events"] for line in files["evidence.jsonl"].splitlines()[-2:])

    first, second = slots
    snapshot["slots"][first].update(state="scored", selected=1, score=0)
    with pytest.raises(ValueError, match="invalid selected score"):
        archive.publish(tmp_path, snapshot, pair="glm-s1")
    snapshot["attempts"].extend([_attempt(first, 2, 1, "won", "1"),
                                 _attempt(second, 2, None, "active", "1"),
                                 _attempt(second, 3, 0, "failed", "1")])
    snapshot["slots"][first].update(selected=2, score=1)
    snapshot["slots"][second].update(state="scored", selected=3, score=0)
    pair = archive.publish(tmp_path, snapshot, pair="glm-s1")
    assert archive.verify(pair)["complete_pairs"] == 1
    summary = json.loads(_read(pair)["summary.json"])
    assert summary["initial_wins"] == summary["initial_scored"] == summary["wins"] == 1
    assert summary["scored"] == 2 and summary["attempts"] == 5 and summary["reported_usd"] == "3.50"

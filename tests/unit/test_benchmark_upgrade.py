"""Exercise a stopped study without a provider account or container engine."""

from copy import deepcopy
import json
from pathlib import Path
import runpy
import sqlite3
import sys

import pytest

HOST = Path(__file__).resolve().parents[2] / "examples/mindtrial"
sys.path.insert(0, str(HOST))
try:
    from benchmark import archive, ledger, policy, render, runtime, supervisor, upgrade
    main = runpy.run_path(str(HOST / "three-lab-benchmark.py"))["main"]
finally:
    sys.path.pop(0)

PRO = "pro-standard-1445-1"
KIMI = "kimi-standard-1447-1"
GROK = "grok-standard-1445-1"


@pytest.fixture()
def stopped(tmp_path, monkeypatch):
    root = tmp_path / "state"
    root.mkdir(mode=0o700)
    matrix = render.load_matrix(runtime.MATRIX)
    old = dict(run_id="test", output=str(tmp_path / "out"), state_dir=str(root),
               limits=ledger.limits(matrix), workers=3, image="original", runner_sha256=upgrade.RUNNER,
               nexus_commit=upgrade.REVISION, evaluation_seed="42", mindtrial="fake", docker_host="local",
               renders=render.compile_matrix(matrix, "original", legacy=True))
    Path(old["output"]).mkdir()
    state = ledger.new_state(matrix, old, "test")
    reports = {}
    for slot, category, world, score in [
        ("control", "scored", "won", 1), (GROK, "scored", "failed", 0),
        (PRO, "unknown", "active", None), (KIMI, "transient", "active", None),
    ]:
        game = ledger.games(state)[slot]
        a = policy.reserve(state, game, 1)
        result = dict(kind={1: "Passed", 0: "Failed", None: "Error"}[score], score=score, world=world,
                      tool_count=1, cost="0.12", cost_unknown=slot == KIMI, receipt_accepted=bool(score),
                      provider_called=True, category=category, trace=slot, service="service-" + slot, evidence=[],
                      metrics=dict(trace_replay_verified=True, public_capture_complete=True,
                                   game_metrics_verified=True))
        policy.finish(state, a, result, 2, jitter=4)
        directory = supervisor.folder(root, a)
        render.render(directory, matrix, game, "original", legacy=True)
        data = {"TraceID": slot, "Details": {"Error": {"Message": upgrade.TIMEOUT}}}
        ledger.save(directory / "results/mindtrial.json", {"Results": {"deepseek": [data]}})
        (directory / "results/execution.log").write_text("example")
        reports[slot] = result

    def identity(image, *, image_revision):
        assert image_revision == upgrade.REVISION and image == old["image"]
        return dict(image=image, runner_sha256="new", nexus_commit="host")

    monkeypatch.setattr(runtime, "identity", identity)
    monkeypatch.setattr(runtime, "command", lambda *args, **kw: "[]")
    monkeypatch.setattr(runtime.reconcile, "read_attempt", lambda d, m, g, *args: reports[g["slot"]])
    monkeypatch.setattr(runtime, "require_space", lambda *args: None)
    for a in state["attempts"]:
        supervisor.inspect_attempt(root, state, a)
    reports[KIMI] = dict(reports[KIMI], cost_unknown=False)
    ledger.save(root / "manifest.json", old)
    with ledger.writer(root) as db:
        ledger.commit(db, state, "snapshot")
    return root, state, ["upgrade", "--state-dir", str(root), "--from-digest", ledger.digest(old),
                         "--settle", GROK, "1", "0.08"]


def test_upgrade_preserves_seals_retries_and_paid_gate(stopped, monkeypatch):
    root, old, args = stopped
    evidence = {p: p.read_bytes() for p in root.rglob("complete.json")}
    assert ledger.budget(old)["totals"]["unknown"] == 1
    assert main(args) == 0
    with ledger.writer(root) as db:
        first = ledger.load(db)
    assert main(args) == 0
    with ledger.writer(root) as db:
        state = ledger.load(db)
    with sqlite3.connect(root / "ledger.before-upgrade.db") as copy:
        assert ledger.load(copy) == old
    assert state["attempts"] == first["attempts"] and len(state["attempts"]) == 4
    assert json.loads((root / "manifest.json").read_bytes()) == old["manifest"]
    assert all(p.read_bytes() == content for p, content in evidence.items())
    prior = archive.verify(Path(state["last_zip"]))["prior"]
    assert prior["attempts"][PRO]["1"]["render"] == old["manifest"]["renders"][PRO]
    assert prior["attempts"][KIMI]["1"]["cost_unknown"] and "approval" not in prior
    assert not state["holds"] and ledger.budget(state)["totals"]["unknown"] == 0
    assert ledger.last(state, GROK)["settled"] == "0.08"
    assert ledger.last(state, GROK)["result"]["cost"] == "0.12"
    assert state["slots"][GROK] == old["slots"][GROK]
    assert state["slots"][KIMI] == old["slots"][KIMI]
    assert state["slots"][PRO]["state"] == "waiting"
    assert not {PRO, KIMI} & {g["slot"] for g in policy.candidates(state, 100)}
    approval = ledger.digest(state["manifest"])
    resume = ["resume", "--state-dir", str(root), "--through-stage", "1", "--approve"]
    with pytest.raises(ValueError, match="approval"):
        main([*resume, ledger.digest(old["manifest"])])
    for wallet in state["matrix"]["budget"]["wallets"].values():
        monkeypatch.setenv(wallet["key_env"], "dummy")

    def cycle(root, db, current, **kwargs):
        assert kwargs["until_stage"] == 1
        ready = {g["slot"]: g for g in policy.candidates(current, 10000)}
        assert GROK not in ready and "control" not in ready
        for slot in (PRO, KIMI):
            assert policy.reserve(current, ready[slot], 10000)["paid_number"] == 2
        return 2

    monkeypatch.setattr(supervisor, "cycle", cycle)
    assert main([*resume, approval]) == 2
    (root / "attempts" / KIMI / "1/results/execution.log").write_text("changed")
    with pytest.raises(ValueError, match="changed after verification"):
        main([*resume, approval])


def test_upgrade_rejects_corrupt_evidence_without_committing(stopped):
    root, old, args = stopped
    (root / "attempts" / PRO / "1/complete.json").write_text("{}")
    with pytest.raises(ValueError, match="changed after verification"):
        main(args)
    with ledger.writer(root) as db:
        assert ledger.load(db) == old


def test_no_replacement_for_other_errors_or_existing_scores(stopped):
    root, old, _ = stopped
    state = deepcopy(old)
    a = ledger.last(state, PRO)
    raw = supervisor.folder(root, a) / "results/mindtrial.json"
    raw.write_text(raw.read_text().replace(upgrade.TIMEOUT, "different error"))
    upgrade._retry_timeout(root, state, ledger.games(state)[PRO])
    assert state == old
    state["slots"][GROK].update(state="pending", selected=None, score=None)
    with pytest.raises(ValueError, match=GROK):
        upgrade._check_slots(state)

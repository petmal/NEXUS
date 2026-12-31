"""The paid gate, retry policy and crash boundaries are exercised with no credentials."""

from decimal import Decimal
import json
import os
from pathlib import Path
from types import SimpleNamespace
import runpy
import sys
import time

import pytest

HOST = Path(__file__).resolve().parents[2] / "examples/mindtrial"
sys.path.insert(0, str(HOST))
try:
    from benchmark import archive, health, ledger, policy, render, runtime, supervisor
    cli = runpy.run_path(str(HOST / "three-lab-benchmark.py"))
finally:
    sys.path.pop(0)


def outcome(score=1, world="won", category="scored", cost="0.10", **extra):
    return dict(kind={None: "Error", 1: "Passed", 0: "Failed"}[score],
                validator="Valid victory code" if score else "Mission not complete",
                receipt_accepted=bool(score), tool_count=1, category=category, world=world, score=score,
                metrics=dict(trace_replay_verified=True, game_metrics_verified=True,
                             public_capture_complete=True),
                cost=cost, **extra)


@pytest.fixture()
def state(tmp_path):
    matrix = render.load_matrix(runtime.MATRIX)
    manifest = dict(workers=3, limits=ledger.limits(matrix), output=str(tmp_path / "uploads"))
    return ledger.new_state(matrix, manifest, "unit-run")


@pytest.fixture()
def admitted(state):
    policy.finish(state, policy.reserve(state, render.CONTROL, 0), outcome(), 2)
    return state


def test_control_is_gated_and_consumed_once(state):
    assert policy.candidates(state, 0) == [render.CONTROL]
    a = policy.reserve(state, render.CONTROL, 0)
    assert not policy.candidates(state, 0)
    policy.finish(state, a, outcome(0, "failed"), 1)
    assert not policy.candidates(state, 999999)
    assert state["holds"]["all"] == "control_failed"


def test_no_dispatch_when_starting_funds_fail(state):
    state["manifest"]["limits"]["google"] = "1"
    assert not policy.candidates(state, 5)
    assert ledger.budget(state)["wallets"]["google"]["state"] == "HOLD"


@pytest.mark.parametrize("bad", [-1, True, "NaN", "Infinity", "USD"])
def test_reject_malformed_cap(bad):
    with pytest.raises(ValueError):
        ledger.money(bad)


def test_cycle_all_slots_with_one_per_account_and_pair_order(admitted):
    state = admitted
    index, done = ledger.games(state), set()
    stages = []
    while policy.candidates(state, 50):
        active, wallets = [], set()
        for _ in range(3):
            ready = policy.candidates(state, 50)
            if not ready:
                break
            g = ready[0]
            w = ledger.wallet(state["matrix"], g)
            assert w not in wallets
            wallets.add(w)
            if g["position"] == 2:
                assert (g["pair"], 1) in done
            stages.append(g["stage"])
            active.append(policy.reserve(state, g, 50))
        assert not policy.candidates(state, 50)
        for a in reversed(active):
            g = index[a["slot"]]
            done.add((g["pair"], g["position"]))
            policy.finish(state, a, outcome(), 51)
    assert stages == sorted(stages) and len(done) == 160
    assert supervisor.report(state, 50)["pairs"] == 80
    assert len(state["attempts"]) == 161


def test_waits_resume_retry_cost_and_an_already_decided_mission(admitted, tmp_path):
    state = admitted
    g = next(g for g in policy.candidates(state, 10) if g["preset"] == "opus")
    a = policy.reserve(state, g, 10)
    policy.finish(state, a, outcome(None, "active", "transient", "2",
                                   retry_after_ns=7200000000000), 100, jitter=300)
    assert a["deadline"] == 7300
    with ledger.writer(tmp_path) as db:
        ledger.commit(db, state, "test")
        state = ledger.load(db)
        with pytest.raises(ValueError, match="another coordinator"):
            with ledger.writer(tmp_path):
                pytest.fail("overlapping runner")
    assert g not in policy.candidates(state, 7299)
    assert all(x["pair"] != g["pair"] for x in policy.candidates(state, 7299))
    a = policy.reserve(state, g, 7300)
    policy.finish(state, a, outcome(0, "failed", cost="3"), 7400)
    assert state["slots"][g["slot"]]["selected"] == 2
    wallet = ledger.budget(state)["wallets"]["anthropic"]
    assert Decimal(wallet["spent"]) == 5 and Decimal(wallet["retries"]) == 3
    with pytest.raises(ValueError):
        policy.reserve(state, g, 20000)


@pytest.mark.parametrize("world,category", [
    ("won", "transient"), ("failed", "transient"), ("won", "limitation"),
    ("active", "billing"), ("active", "unknown"), ("active", "permanent"),
    ("active", "skipped"), ("active", "infrastructure"),
])
def test_no_replacement(admitted, world, category):
    state = admitted
    g = policy.candidates(state, 1)[0]
    a = policy.reserve(state, g, 1)
    policy.finish(state, a, outcome(None, world, category), 2)
    assert g not in policy.candidates(state, 10**9)


def test_retry_exhaustion_and_jitter(admitted):
    g = next(g for g in policy.candidates(admitted, 10) if g["preset"] == "opus")
    for when in (10, 1830, 12650):
        a = policy.reserve(admitted, g, when)
        policy.finish(admitted, a, outcome(None, "active", "transient"), when, jitter=20)
        if when == 1830:
            assert a["deadline"] == 12650
    assert admitted["slots"][g["slot"]]["state"] == "unscored"
    assert g not in policy.candidates(admitted, 50000)


def test_gap_preserves_score_and_settlement_replaces_estimate(admitted):
    g = policy.candidates(admitted, 1)[0]
    a = policy.reserve(admitted, g, 1)
    policy.finish(admitted, a, outcome(cost_unknown=True), 2)
    assert admitted["slots"][g["slot"]]["score"] == 1
    assert not policy.candidates(admitted, 3)
    a["settled"] = "1.25"
    assert Decimal(ledger.budget(admitted)["totals"]["spent"]) == Decimal("1.35")
    assert policy.candidates(admitted, 4) and g not in policy.candidates(admitted, 4)


@pytest.mark.parametrize("unknown", [True, False])
def test_global_budget_hold_stops_instead_of_waiting(admitted, tmp_path, capsys, unknown):
    g = next(g for g in policy.candidates(admitted, 10) if g["preset"] == "kimi")
    a = policy.reserve(admitted, g, 10)
    policy.finish(admitted, a, outcome(None, "active", "transient", "1" if unknown else "700",
                                      cost_unknown=unknown), 20, jitter=0)
    with ledger.writer(tmp_path) as db:
        assert supervisor.cycle(tmp_path, db, admitted, clock=lambda: 30,
                                sleep=lambda _: pytest.fail("slept through a hold")) == 3
    snapshot = json.loads((tmp_path / "progress.json").read_bytes())
    assert snapshot["waiting_until"] is None
    # The previous runner left an apparent wake-up time even after exiting.
    supervisor.display(dict(snapshot, waiting_until=a["deadline"]))
    text = capsys.readouterr().out
    assert "Global budget hold" in text and "Next check" not in text
    a["settled"] = "1"
    progress = supervisor.report(admitted, 30)
    assert progress["waiting_until"] == a["deadline"]
    supervisor.display(progress)
    assert "Next check" in capsys.readouterr().out


def test_outage_is_bounded_and_wallet_specific(admitted, monkeypatch):
    monkeypatch.setattr(health, "status", lambda *_: "outage")
    assert not health.ready(admitted, "anthropic", 0)
    assert admitted["outages"]["anthropic"]["until"] == 900
    assert policy.candidates(admitted, 10)
    assert not health.ready(admitted, "anthropic", 11000)
    assert admitted["holds"] == {"anthropic": "outage"}
    for account in ("openai", "google"):
        health.record_transport(admitted, account, 500)
    monkeypatch.setattr(health, "connected", lambda: True)
    assert not health.online(admitted, 501)
    assert not health.online(admitted, 800)
    assert health.online(admitted, 801) and admitted["serial_trial"]


def test_crash_before_release_vs_after_release(state, tmp_path):
    with ledger.writer(tmp_path) as db:
        a = policy.reserve(state, render.CONTROL, 1)
        supervisor.folder(tmp_path, a).mkdir(parents=True)
        ledger.commit(db, state, "reserved")
        supervisor.recover(tmp_path, db, state)
        assert state["attempts"] == []
        a = policy.reserve(state, render.CONTROL, 2)
        a.update(state="running", pid=os.getpid(), process=supervisor.identity(os.getpid()))
        state["slots"]["control"]["state"] = "running"
        ledger.commit(db, state, "release")
        supervisor.recover(tmp_path, db, state)
        assert not supervisor.monitor(tmp_path, db, state, {}, 3)
        assert not policy.candidates(state, 4)
        a["process"] = "stale-pid"
        assert supervisor.monitor(tmp_path, db, state, {}, 5)
        assert a["state"] == "quarantined" and not policy.candidates(state, 6)
        assert ledger.budget(state)["totals"]["unknown"] == 1


def test_private_key_isolation_and_real_gate(state, tmp_path, monkeypatch):
    directory = tmp_path / "attempts/control/1"
    monkeypatch.setenv("OPENAI_API_KEY", "dummy-openai")
    monkeypatch.setenv("GOOGLE_API_KEY", "dummy-google")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://invalid.invalid")
    monkeypatch.setenv("DOCKER_API_VERSION", "9")
    manifest = state["manifest"]
    manifest.update(mindtrial=sys.executable, mindtrial_sha256=runtime.checksum(sys.executable),
                    docker_host="unix:///nonexistent")
    monkeypatch.setattr(runtime, "prepare", lambda d, *args: d.mkdir(parents=True))
    monkeypatch.setattr(runtime, "invocation", lambda *args: [
        sys.executable, "-c", "import os; print(sorted(os.environ))"])
    with ledger.writer(tmp_path) as db:
        child = supervisor.launch(tmp_path, db, state, render.CONTROL, time.time())
        assert child.wait(timeout=10) == 0
        keys = (directory / "stdout").read_text()
        assert "OPENAI_API_KEY" in keys
        assert not any(k in keys for k in ("GOOGLE_API_KEY", "OPENAI_BASE_URL", "DOCKER_API_VERSION"))
        assert b"dummy-openai" not in ledger.canonical(ledger.load(db))
        monkeypatch.setattr(supervisor, "inspect_attempt", lambda *_: outcome())
        supervisor.monitor(tmp_path, db, state, {"control": child}, time.time())
        supervisor.recover(tmp_path, db, state)
        assert len(state["attempts"]) == 1
        path = supervisor.publish(db, state)
        assert archive.verify(path)["status"] == "PARTIAL"


def test_preflight_approval_and_conflicting_run_refused(tmp_path, monkeypatch):
    entry = cli["main"]
    root = tmp_path / "state"
    args = ["--state-dir", str(root)]
    with pytest.raises(ValueError, match="preflight"):
        entry(["run", *args, "--approve", "no"])
    monkeypatch.setattr(runtime, "identity", lambda image: {"image": "nexus:test"})
    monkeypatch.setattr(runtime, "preflight", lambda *args: {"concurrent": 1})
    monkeypatch.setattr(runtime, "require_space", lambda *args, **kwargs: None)
    monkeypatch.setattr(render, "compile_matrix", lambda *args: {"control": "abc"})
    limits = tmp_path / "limits.json"
    limits.write_text(json.dumps(ledger.limits(render.load_matrix(runtime.MATRIX))))
    preflight = ["preflight", *args, "--output-root", str(tmp_path / "zip"), "--limits", str(limits)]
    assert entry(preflight) == 0
    manifest = json.loads((root / "manifest.json").read_bytes())
    paid = [*args, "--approve", ledger.digest(manifest)]
    with pytest.raises(ValueError, match="approval"):
        entry(["run", *args, "--approve", "different"])
    for key in ledger.limits(render.load_matrix(runtime.MATRIX)):
        wallet = render.load_matrix(runtime.MATRIX)["budget"]["wallets"][key]
        monkeypatch.setenv(wallet["key_env"], "dummy")
    monkeypatch.setattr(supervisor, "cycle", lambda *args, **kwargs: 2)
    assert entry(["run", *paid]) == 2
    with pytest.raises(ValueError, match="initializes once"):
        entry(["run", *paid])
    with pytest.raises(ValueError, match="already exists"):
        entry(preflight)
    assert entry(["resume", *paid]) == 2


def test_pause_while_preparing_never_releases_worker(state, tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "dummy")
    state["manifest"].update(mindtrial=sys.executable, mindtrial_sha256=runtime.checksum(sys.executable),
                             docker_host="unix:///nonexistent")

    def prepare(directory, *args):
        directory.mkdir(parents=True)
        (tmp_path / "pause").touch()

    monkeypatch.setattr(runtime, "prepare", prepare)
    marker = tmp_path / "released"
    monkeypatch.setattr(runtime, "invocation", lambda *_: [
        sys.executable, "-c", f"open({str(marker)!r},'w').close()"])
    with ledger.writer(tmp_path) as db:
        assert supervisor.launch(tmp_path, db, state, render.CONTROL, 0) is None
        assert not marker.exists() and ledger.load(db)["attempts"] == []
        assert policy.candidates(state, 1) == [render.CONTROL]


def test_lost_file_requires_settlement_and_can_only_close(admitted, tmp_path):
    state = admitted
    game = policy.candidates(state, 1)[0]
    a = policy.reserve(state, game, 1)
    policy.quarantine(state, a, 5)
    args = cli["parse"](["close", "--state-dir", str(tmp_path), game["slot"]])
    with ledger.writer(tmp_path) as db:
        with pytest.raises(ValueError, match="settle"):
            cli["maintain"](tmp_path, db, state, args)
        a["settled"] = "2.01"
        cli["maintain"](tmp_path, db, state, args)
        assert not policy.candidates(state, 1000)
        cli["maintain"](tmp_path, db, state, cli["parse"](
            ["release", "--state-dir", str(tmp_path), "all"]))
        assert game not in policy.candidates(state, 1000)
        assert state["slots"][game["slot"]]["state"] == "unscored"


def test_proven_no_call_failure_can_only_be_requeued_explicitly(state, tmp_path):
    a = policy.reserve(state, render.CONTROL, 1)
    policy.finish(state, a, outcome(None, None, "infrastructure", cost="0", provider_called=False), 2)
    assert not policy.candidates(state, 3)
    with ledger.writer(tmp_path) as db:
        args = cli["parse"](["requeue", "--state-dir", str(tmp_path), "control"])
        cli["maintain"](tmp_path, db, state, args)
        a = policy.reserve(state, render.CONTROL, 4)
        assert a["number"] == 2 and a["paid_number"] == 1
        policy.finish(state, a, outcome(0, "failed"), 5)
        with pytest.raises(ValueError, match="pre-provider"):
            cli["maintain"](tmp_path, db, state, args)


def test_missing_or_duplicate_wallet_and_headroom(tmp_path, admitted):
    path = tmp_path / "caps.json"
    path.write_text('{"openai":5,"openai":9}')
    with pytest.raises(ValueError, match="duplicate"):
        ledger.limits(admitted["matrix"], path)
    path.write_text('{"openai":5}')
    with pytest.raises(ValueError, match="nine"):
        ledger.limits(admitted["matrix"], path)
    admitted["manifest"]["limits"]["google"] = "100"
    assert policy.candidates(admitted, 12)
    assert all(ledger.wallet(admitted["matrix"], g) != "google"
               for g in policy.candidates(admitted, 12))


def test_ledger_preserves_reservation_once(admitted):
    before = ledger.budget(admitted)["totals"]
    g = policy.candidates(admitted, 1)[0]
    a = policy.reserve(admitted, g, 1)
    during = ledger.budget(admitted)["totals"]
    assert Decimal(during["forecast"]) == Decimal(before["forecast"])
    assert Decimal(during["reserved"]) == Decimal(a["reserved"])
    policy.finish(admitted, a, outcome(cost=a["reserved"]), 2)
    after = ledger.budget(admitted)["totals"]
    assert Decimal(after["forecast"]) == Decimal(before["forecast"])
    assert Decimal(after["reserved"]) == 0


def test_zero_exit_missing_results_does_not_qualify(tmp_path, state):
    directory = tmp_path / "session"
    render.render(directory, state["matrix"], render.CONTROL, "nexus:test")
    state["manifest"]["renders"] = {"control": render.fingerprint(directory)}
    with pytest.raises(ValueError, match="missing attempt artifacts"):
        runtime.collect(directory, state["matrix"], render.CONTROL, state["manifest"])


def test_status_and_first_control_only_cycle(tmp_path, state, monkeypatch):
    Path(state["manifest"]["output"]).mkdir()
    monkeypatch.setattr(health, "status", lambda *_: "unknown")
    monkeypatch.setattr(runtime, "require_space", lambda *_: None)
    monkeypatch.setattr(supervisor, "inspect_attempt", lambda *_: outcome())
    calls = []

    def dispatch(root, db, saved, game, now, *_):
        calls.append(game["slot"])
        a = policy.reserve(saved, game, now)
        a["state"] = saved["slots"][game["slot"]]["state"] = "running"
        return SimpleNamespace(poll=lambda: 0, wait=lambda: 0)

    # The fake child is already gone. The next monitor pass must reconcile, not relaunch.
    monkeypatch.setattr(supervisor, "launch", dispatch)
    with ledger.writer(tmp_path) as db:
        assert supervisor.cycle(tmp_path, db, state, max_new=1,
                                sleep=lambda _: None) == 2
    assert calls == ["control"]
    assert state["slots"]["control"]["score"] == 1
    assert archive.verify(Path(state["last_zip"]))["planned"] == 160


def test_opening_approval_keeps_financial_and_operator_gates(admitted):
    state = admitted
    first, second = scope = ["glm-standard-1445-1", "glm-standard-1447-1"]
    game = ledger.games(state)[first]
    state["manifest"]["opening_slots"] = scope
    limits = state["manifest"]["limits"]
    pair = 2 * ledger.baseline(state["matrix"], game)
    limits["openrouter"] = str(pair - Decimal(".01"))
    assert not policy.candidates(state, 1)
    limits["openrouter"] = str(pair)
    assert ledger.budget(state)["wallets"]["openrouter"]["state"] == "HOLD"
    for hold in ("all", "glm", "openrouter"):
        state["holds"][hold] = "manual"
        assert not policy.candidates(state, 1)
        del state["holds"][hold]
    state["cooldown"]["glm"] = 2
    assert not policy.candidates(state, 1)
    assert policy.candidates(state, 2) == [game]
    with pytest.raises(ValueError, match="ineligible"):
        policy.reserve(state, ledger.games(state)[second], 2)
    a = policy.reserve(state, game, 2)
    assert not policy.candidates(state, 3)
    policy.finish(state, a, outcome(cost=str(pair)), 4)
    assert not policy.candidates(state, 5)
    limits["openrouter"] = "74"
    a["result"]["cost_unknown"] = True
    assert not policy.candidates(state, 6)
    a["settled"] = str(pair)
    assert policy.candidates(state, 7) == [ledger.games(state)[second]]
    a["settled"] = "700"
    assert ledger.budget(state)["totals"]["state"] == "HOLD"
    assert not policy.candidates(state, 8)
    a["settled"] = str(pair)
    last = policy.reserve(state, ledger.games(state)[second], 9)
    policy.finish(state, last, outcome(None, "failed", "transient"), 10)
    assert state["cooldown"]["glm"] > 10
    assert supervisor.report(state, 10)["waiting_until"] is None
    assert not policy.candidates(state, 100000)


def test_corrected_glm_route_keeps_spending_and_physical_start_limit(admitted):
    state = admitted
    first, second = scope = ["glm-standard-1445-1", "glm-standard-1447-1"]
    state["manifest"]["opening_slots"] = scope
    for slot in scope:
        a = policy.reserve(state, ledger.games(state)[slot], 10)
        policy.finish(state, a, outcome(0, "failed", cost="8"), 11)
        a["superseded"] = True
    for slot in scope:
        state["slots"][slot].update(state="pending", score=None, selected=None)
    state["manifest"]["glm_revision"] = {"slots": scope}
    state["matrix"] = render.revise_glm(state["matrix"])
    game = ledger.games(state)[first]
    assert ledger.forecast(state)[first] == ledger.baseline(state["matrix"], game)
    assert ledger.budget(state)["wallets"]["openrouter"]["spent"] == "16"
    a = policy.reserve(state, game, 20)
    assert (a["number"], a["paid_number"]) == (2, 1)
    policy.finish(state, a, outcome(None, "active", "transient"), 21, jitter=0)
    assert state["slots"][first]["deadline"] == 1821
    assert not policy.candidates(state, 1820)
    retry = policy.reserve(state, game, 1821)
    assert (retry["number"], retry["paid_number"]) == (3, 2)
    policy.finish(state, retry, outcome(None, "active", "transient"), 1822)
    assert state["slots"][first]["state"] == "unscored"
    assert policy.candidates(state, 100000) == [ledger.games(state)[second]]
    assert supervisor.report(state, 100000)["replacements"] == 1

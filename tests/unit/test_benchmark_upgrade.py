"""Exercise a stopped study without a provider account or container engine."""

from copy import deepcopy
import json
from pathlib import Path
import runpy
import sqlite3
import sys
from types import SimpleNamespace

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


def test_opening_scope_preserves_recovery_and_stops_after_two_games(stopped, monkeypatch):
    root, _, args = stopped
    host = runtime.identity
    monkeypatch.setattr(runtime, "identity", lambda *a, **kw: dict(
        host(*a, **kw), nexus_commit=upgrade.RECOVERY_REVISION, runner_sha256=upgrade.RECOVERY_RUNNER))
    assert main(args) == 0
    monkeypatch.setattr(runtime, "identity", host)
    with ledger.writer(root) as db:
        state = ledger.load(db)
        approval = ledger.digest(state["manifest"])
        command = ["scope-opening", "--state-dir", str(root), "--from-digest", approval]
        with pytest.raises(ValueError, match="other Stage 1 games"):
            upgrade.scope_opening(root, state, approval)
        while g := next((g for g in policy.candidates(state, 50000)
                         if g["stage"] == 1 and g["preset"] != "glm"), None):
            a = policy.reserve(state, g, 50000)
            error = g["preset"] in {"mistral", "ds"} and g["seed"] == 1445
            result = dict(kind="Error" if error else "Failed", world="failed", tool_count=1,
                          category="limitation" if error else "scored", score=None if error else 0,
                          cost="0.25", cost_unknown=False, evidence=[],
                          metrics=dict(trace_replay_verified=True, public_capture_complete=True,
                                       game_metrics_verified=True))
            policy.finish(state, a, result, 50001)
        for a in state["attempts"]:
            if a["slot"].startswith(("hy-", "wonder-")):
                a["settled"] = "12" if a["slot"].startswith("wonder-") else "1"
        ledger.commit(db, state, "settle")
    assert ledger.budget(state)["wallets"]["openrouter"]["state"] == "HOLD"
    assert len(state["attempts"]) == 39
    assert all(g["stage"] > 1 for g in policy.candidates(state, 50002))
    original_backup = (root / "ledger.before-upgrade.db").read_bytes()
    results = {(a["slot"], a["number"]): a["result"] for a in state["attempts"]}
    monkeypatch.setattr(supervisor, "inspect_attempt", lambda r, s, a: results[a["slot"], a["number"]])
    with pytest.raises(ValueError, match="approval"):
        main([*command[:-1], "wrong"])
    with monkeypatch.context() as patch:
        patch.setattr(supervisor, "inspect_attempt", lambda *_: {})
        with pytest.raises(ValueError, match="changed result"):
            main(command)
    with ledger.writer(root) as db:
        assert ledger.load(db) == state
    assert main(command) == 0
    assert main(command) == 0
    with ledger.writer(root) as db:
        scoped = ledger.load(db)
    with sqlite3.connect(root / "ledger.before-opening.db") as backup:
        assert ledger.load(backup) == state
    assert (root / "ledger.before-upgrade.db").read_bytes() == original_backup
    assert scoped["slots"] == state["slots"] and scoped["attempts"] == state["attempts"]
    assert ledger.budget(scoped) == ledger.budget(state)
    assert scoped["manifest"]["prior"] == state["manifest"]["prior"]
    meta = archive.verify(Path(scoped["last_zip"]))
    assert meta["recovery"]["starts"] == 39 and "approval" not in meta["recovery"]
    expected = ["glm-standard-1445-1", "glm-standard-1447-1"]
    assert meta["opening_slots"] == expected
    resume = ["resume", "--state-dir", str(root), "--approve"]
    with pytest.raises(ValueError, match="approval"):
        main([*resume, approval])
    for wallet in state["matrix"]["budget"]["wallets"].values():
        monkeypatch.setenv(wallet["key_env"], "dummy")
    launches = []

    def dispatch(root, db, current, game, now, *_):
        launches.append(game["slot"])
        a = policy.reserve(current, game, now)
        results[a["slot"], 1] = dict(results[GROK, 1], trace=a["slot"], service="service-" + a["slot"])
        a["state"] = current["slots"][a["slot"]]["state"] = "running"
        return SimpleNamespace(poll=lambda: 0, wait=lambda: 0)

    monkeypatch.setattr(supervisor, "launch", dispatch)
    cycle = supervisor.cycle
    monkeypatch.setattr(supervisor, "cycle", lambda *a, **kw: cycle(*a, **kw, sleep=lambda _: None))
    digest = ledger.digest(scoped["manifest"])
    # A resume without a command-line stage bound must still stop at the approved pair.
    for _ in range(2):
        assert main([*resume, digest]) == 2
    with ledger.writer(root) as db:
        final = ledger.load(db)
    assert launches == expected
    assert final["attempts"][:39] == state["attempts"]
    assert supervisor.report(final, 100000)["stages"] == ["38/38", "0/38", "0/38", "0/38", "0/8"]
    assert archive.verify(Path(final["last_zip"]))["scored"] == 36


@pytest.fixture()
def closed_opening(stopped):
    root, original, args = stopped
    assert main(args) == 0
    with ledger.writer(root) as db:
        state = ledger.load(db)
        manifest = state["manifest"]
        scope = ["glm-standard-1445-1", "glm-standard-1447-1"]
        answers = {(a["slot"], a["number"]): a["result"] for a in state["attempts"]}
        while game := next((g for g in policy.candidates(state, 50000) if g["stage"] == 1), None):
            a = policy.reserve(state, game, 50000)
            slot = game["slot"]
            result = dict(answers[GROK, 1], trace="opening-" + slot, service="initial-" + slot)
            if game["preset"] in {"ds", "mistral"} and game["seed"] == 1445:
                result.update(score=None, kind="Error", category="limitation")
            policy.finish(state, a, result, 50001)
            answers[slot, a["number"]] = result
            if slot in scope:
                a["settled"] = "0.17"
                render.render(supervisor.folder(root, a), state["matrix"], game, manifest["image"])
        manifest.update(nexus_commit=upgrade.OPENING_REVISION, runner_sha256=upgrade.OPENING_RUNNER,
                        opening_slots=scope, recovery={"starts": 39})
        ledger.commit(db, state, "opening")
    return root, original, state, answers, scope


def test_revise_only_settled_glm_pair_and_resume_once_per_slot(closed_opening, monkeypatch):
    root, original, state, answers, scope = closed_opening
    manifest = state["manifest"]
    approval = ledger.digest(manifest)
    change = ["revise-glm", "--state-dir", str(root), "--from-digest", approval, "--openrouter-limit", "90"]
    resume = ["resume", "--state-dir", str(root), "--approve"]
    backup = root / "ledger.before-glm-revision.db"
    assert len(state["attempts"]) == 41
    assert supervisor.report(state, 50002)["counts"] == {"pending": 122, "scored": 36, "unscored": 2}

    def collect(directory, matrix, game, current, *, original=None):
        slot, number = game["slot"], int(directory.name)
        if slot in scope:
            expected = original["render"] if original else current["renders"][slot]
            assert render.fingerprint(directory) == expected
            route = render.glm_parameters(matrix)["provider"]
            if number == 1:
                assert original and route == {"require_parameters": True}
            else:
                assert not original
                assert route == {"require_parameters": True, "allow_fallbacks": False,
                                 "only": ["reka", "modal"], "order": ["reka", "modal"]}
        return answers[slot, number]

    monkeypatch.setattr(runtime, "collect", collect)
    with pytest.raises(ValueError, match="approval"):
        main([*change[:4], "wrong", *change[5:]])
    missing = deepcopy(state)
    del ledger.last(missing, scope[1])["settled"]
    with pytest.raises(ValueError, match="settled GLM"):
        upgrade.revise_glm(root, missing, approval, "90")
    with monkeypatch.context() as patch:
        patch.setattr(runtime, "collect", lambda *a, **kw: {})
        with pytest.raises(ValueError, match="changed result"):
            main(change)
    assert not backup.exists()
    with ledger.writer(root) as db:
        assert ledger.load(db) == state
    assert main(change) == 0
    with ledger.writer(root) as db:
        revised = ledger.load(db)
    assert revised["manifest"]["limits"] == dict(manifest["limits"], openrouter="90")
    assert ledger.budget(revised)["totals"]["spent"] == ledger.budget(state)["totals"]["spent"]
    assert ledger.budget(revised)["totals"]["limit"] == ledger.budget(state)["totals"]["limit"]
    assert revised["attempts"] == [dict(a, superseded=True) if a["slot"] in scope else a
                                   for a in state["attempts"]]
    assert {s for s in revised["slots"] if state["slots"][s] != revised["slots"][s]} == set(scope)
    assert {s for s, h in manifest["renders"].items() if h != revised["manifest"]["renders"][s]} == {
        g["slot"] for g in state["matrix"]["assignments"] if g["preset"] == "glm"}
    assert archive.verify(Path(revised["last_zip"]))["scored"] == 34
    new = ledger.digest(revised["manifest"])
    with pytest.raises(ValueError, match="approval"):
        main([*resume, approval])
    for wallet in state["matrix"]["budget"]["wallets"].values():
        monkeypatch.setenv(wallet["key_env"], "dummy")

    launches = []

    def launch(root, db, current, game, now, *_):
        slot = game["slot"]
        a = policy.reserve(current, game, now)
        launches.append(slot)
        assert a["number"] == 2 and a["paid_number"] == 1
        render.render(supervisor.folder(root, a), current["matrix"], game, manifest["image"])
        answers[slot, 2] = dict(answers[slot, 1], trace="new-" + slot, service="new-service-" + slot)
        a["state"] = current["slots"][slot]["state"] = "running"
        return SimpleNamespace(poll=lambda: 0, wait=lambda: 0)

    cycle = supervisor.cycle
    monkeypatch.setattr(supervisor, "launch", launch)
    monkeypatch.setattr(supervisor, "cycle", lambda *a, **kw: cycle(*a, **kw, sleep=lambda _: None))
    for expected in (scope[:1], scope, scope):
        assert main([*resume, new, "--max-new", "1"]) == 2
        assert launches == expected
        assert main(change) == 0
    with ledger.writer(root) as db:
        final = ledger.load(db)
    with sqlite3.connect(backup) as copy:
        assert ledger.load(copy) == state
    assert json.loads((root / "manifest.json").read_bytes()) == original["manifest"]
    assert ledger.digest(final["manifest"]) == new
    assert final["attempts"][:41] == revised["attempts"]
    assert all(row["selected"] == 2 if k in scope else row == state["slots"][k]
               for k, row in final["slots"].items())
    assert not policy.candidates(final, 100000)
    assert archive.verify(Path(final["last_zip"]))["scored"] == 36


def test_extend_study_preserves_opening_and_resumes_every_later_stage(closed_opening, monkeypatch):
    root, original, state, answers, scope = closed_opening
    assert upgrade.revise_glm(root, state, ledger.digest(state["manifest"]), "90")
    state["manifest"].update(nexus_commit=upgrade.GLM_REVISION, runner_sha256=upgrade.GLM_RUNNER)
    previous = ledger.digest(state["manifest"])
    for slot in scope:
        a = policy.reserve(state, ledger.games(state)[slot], 60000)
        answers[slot, 2] = dict(answers[slot, 1], trace="retest-" + slot, service="new-" + slot)
        policy.finish(state, a, answers[slot, 2], 60001)
    # One charge is already reconciled, the other is still an estimate.
    ledger.last(state, scope[0])["settled"] = "0.9100"
    with ledger.writer(root) as db:
        ledger.commit(db, state, "retest")
    settled = deepcopy(state)
    ledger.last(settled, scope[1])["settled"] = "1.02"
    expected = upgrade.opening_digest(settled)
    extend = ["extend-study", "--state-dir", str(root), "--from-digest", previous,
              "--opening-digest", expected, "--settle", scope[0], "2", "0.91",
              "--settle", scope[1], "2", "1.02"]
    backup = root / "ledger.before-continuation.db"
    monkeypatch.setattr(supervisor, "inspect_attempt", lambda root, state, a: answers[a["slot"], a["number"]])
    for index, value, problem in [(4, "old", "approval"), (6, "wrong", "settlements"),
                                  (9, "1", "replacements"), (10, "0.92", "settlement differs"),
                                  (12, GROK, "replacements")]:
        bad = extend.copy()
        bad[index] = value
        with pytest.raises(ValueError, match=problem):
            main(bad)
    with monkeypatch.context() as patch:
        patch.setattr(supervisor, "inspect_attempt", lambda *a: {})
        with pytest.raises(ValueError, match="changed result"):
            main(extend)
    with ledger.writer(root) as db:
        assert ledger.load(db) == state
    assert not backup.exists()
    assert main(extend) == 0
    with ledger.writer(root) as db:
        ready = ledger.load(db)
    assert ready["slots"] == state["slots"] and ready["attempts"] == settled["attempts"]
    assert ledger.budget(ready) == ledger.budget(settled)
    assert ready["matrix"] == state["matrix"]
    assert ready["manifest"]["renders"] == state["manifest"]["renders"]
    meta = archive.verify(Path(ready["last_zip"]))
    assert "opening_slots" not in meta
    assert meta["continuation"] == dict(nexus_commit=upgrade.GLM_REVISION, runner_sha256=upgrade.GLM_RUNNER, starts=43)
    resume = ["resume", "--state-dir", str(root), "--approve"]
    with pytest.raises(ValueError, match="approval"):
        main([*resume, previous])
    with pytest.raises(ValueError, match="frozen"):
        main(["settle", "--state-dir", str(root), GROK, "1", "0.1"])
    for wallet in ready["matrix"]["budget"]["wallets"].values():
        monkeypatch.setenv(wallet["key_env"], "dummy")
    launches = []

    def launch(root, db, current, game, now, *_):
        slot = game["slot"]
        a = policy.reserve(current, game, now)
        assert game["stage"] > 1 and a["number"] == 1
        launches.append(slot)
        answers[slot, 1] = dict(answers[GROK, 1], trace=slot, service="later-" + slot, cost="0.01")
        a["state"] = current["slots"][slot]["state"] = "running"
        return SimpleNamespace(poll=lambda: 0, wait=lambda: 0)

    cycle = supervisor.cycle
    monkeypatch.setattr(supervisor, "launch", launch)
    monkeypatch.setattr(supervisor.health, "ready", lambda *a: True)
    monkeypatch.setattr(supervisor, "cycle", lambda *a, **kw: cycle(*a, **kw, sleep=lambda _: None))
    digest = ledger.digest(ready["manifest"])
    assert main([*resume, digest, "--max-new", "1"]) == 2
    assert len(launches) == 1 and ledger.games(ready)[launches[0]]["stage"] == 2
    assert main(extend) == 0
    assert main([*resume, digest, "--through-stage", "5"]) == 0
    assert main([*resume, digest]) == 0
    with ledger.writer(root) as db:
        final = ledger.load(db)
    assert len(launches) == len(set(launches)) == 122
    assert final["attempts"][:43] == settled["attempts"]
    assert upgrade.opening_digest(final) == expected
    assert ledger.digest(final["manifest"]) == digest
    assert archive.verify(Path(final["last_zip"]))["closed"] == 160
    assert json.loads((root / "manifest.json").read_bytes()) == original["manifest"]
    with sqlite3.connect(backup) as copy:
        assert ledger.load(copy) == state


def test_recover_only_the_verified_remaining_games(closed_opening, monkeypatch):
    root, _, state, answers, glm = closed_opening
    assert upgrade.revise_glm(root, state, ledger.digest(state["manifest"]), "90")
    state["manifest"].update(nexus_commit=upgrade.GLM_REVISION, runner_sha256=upgrade.GLM_RUNNER)
    for slot in glm:
        a = policy.reserve(state, ledger.games(state)[slot], 60000)
        result = dict(answers[GROK, 1], trace="new-" + slot, service="new-service-" + slot)
        policy.finish(state, a, result, 60001)
    assert upgrade.extend_study(root, state, ledger.digest(state["manifest"]), upgrade.opening_digest(state), [])
    state["manifest"].update(nexus_commit=upgrade.CONTINUATION_REVISION,
                             runner_sha256=upgrade.CONTINUATION_RUNNER)
    timeout = "pro-standard-938-1"
    scope = [g["slot"] for g in state["matrix"]["assignments"]
             if g["preset"] in {"grok", "pro", "mistral"} and g["stage"] in {3, 4}
             and g["slot"] != "mistral-standard-936-2"] + [timeout]
    for game in state["matrix"]["assignments"]:
        slot = game["slot"]
        if game["stage"] == 1 or (slot in scope and slot != timeout):
            continue
        a = dict(slot=slot, number=1, paid_number=1, started=70000, state="running", result={})
        state["attempts"].append(a)
        result = dict(answers[GROK, 1], trace=slot, service="service-" + slot)
        if slot == timeout:
            result.update(kind="Error", score=None, category="unknown", world="active")
            raw = supervisor.folder(root, a) / "results/mindtrial.json"
            raw.parent.mkdir(parents=True)
            row = {"TraceID": slot, "Details": {"Error": {"Message": upgrade.TIMEOUT}}}
            ledger.save(raw, {"Results": {"deepseek": [row]}})
        if game["preset"] == "mistral" and game["seed"] == 936:
            result.update(kind="Error", score=None, category="limitation", cost="2.40")
        policy.finish(state, a, result, 70001)
    assert state["holds"] == {"pro": "unknown", "mistral": "repeated_limitation"}
    with ledger.writer(root) as db:
        ledger.commit(db, state, "paused")
    before = ledger.digest(state["manifest"])
    digest = upgrade.progress_digest(state, scope, len(state["attempts"]))
    args = ["finish-study", "--state-dir", str(root), "--from-digest", before,
            "--progress-digest", digest, "--xai-limit", "80", "--mistral-limit", "20"]
    backup = root / "ledger.before-completion.db"
    monkeypatch.setattr(supervisor, "inspect_attempt", lambda root, s, a: a["result"])
    for pos, value, error in [(4, "wrong", "approval"), (6, "stale", "results"),
                              (8, "1", "limits"), (10, "6", "limits")]:
        bad = args.copy()
        bad[pos] = value
        with pytest.raises(ValueError, match=error):
            main(bad)
    for field, bad in [("TraceID", "wrong"), ("Details", {"Error": {"Message": "other error"}})]:
        ledger.save(raw, {"Results": {"deepseek": [{**row, field: bad}]}})
        with pytest.raises(ValueError, match="unverified"):
            main(args)
    ledger.save(raw, {"Results": {"deepseek": [row]}})
    with ledger.writer(root) as db:
        assert ledger.load(db) == state
    assert not backup.exists()
    assert main(args) == main(args) == 0
    with sqlite3.connect(backup) as copy:
        assert ledger.load(copy) == state
    with ledger.writer(root) as db:
        ready = ledger.load(db)
    assert ready["manifest"]["completion"]["slots"] == sorted(scope)
    assert ready["holds"] == {} and ready["slots"][timeout]["state"] == "waiting"
    assert all(ready["slots"][k] == v for k, v in state["slots"].items() if k != timeout)
    assert all(a["result"] == b["result"] for a, b in zip(ready["attempts"], state["attempts"], strict=True))
    assert policy.candidates(ready, 100000) == [ledger.games(state)[timeout]]
    assert policy.reserve(ready, ledger.games(state)[timeout], 100000)["number"] == 2
    assert ledger.forecast(ready)["mistral-standard-938-2"] == ledger.money("2.40")
    old = "grok-standard-938-1"
    ready["slots"][old]["state"] = "pending"
    assert old not in [g["slot"] for g in policy.candidates(ready, 100000)]
    with pytest.raises(ValueError, match="prior results"):
        upgrade.check_completion(ready)
    assert archive.verify(Path(ready["last_zip"]))["completion"]["slots"] == sorted(scope)


def test_continue_only_confirmed_mistral_post_failure_limits(tmp_path):
    slot = "mistral-standard-938-2"
    result = dict(trace="matching", cost="2.1", score=None, category="limitation", world="failed",
                  metrics={"terminal": {"later_tool_calls": 70}})
    a = dict(slot=slot, number=1, state="finished", result=result)
    state = dict(holds={"mistral": "repeated_limitation"}, manifest={"completion": {"slots": [slot]}},
                 matrix=render.load_matrix(runtime.MATRIX))
    raw = supervisor.folder(tmp_path, a) / "results/mindtrial.json"
    raw.parent.mkdir(parents=True)
    message = "failed to generate response: maximum conversation turns exceeded: exceeded limit of 224"
    for trace, text, allowed in [("other", message, False), ("matching", "format error", False),
                                 ("matching", message, True)]:
        row = {"TraceID": trace, "Details": {"Error": {"Message": text}}}
        ledger.save(raw, {"Results": {"mistralai": [row]}})
        assert supervisor._expected_turn_limit(tmp_path, state, a) is allowed
    for change in [dict(world="active"), dict(cost_unknown=True), dict(metrics={"terminal": {}})]:
        assert not supervisor._expected_turn_limit(tmp_path, state, dict(a, result={**result, **change}))
    assert not supervisor._expected_turn_limit(tmp_path, dict(state, manifest={}), a)

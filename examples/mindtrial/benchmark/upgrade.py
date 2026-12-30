"""One offline host upgrade for the original three-lab runner. No new study or engine."""

import json
from pathlib import Path
import sqlite3

from . import ledger, policy, render, runtime, supervisor

REVISION = "5e0d7affa7bbe8f55c6a1e2e65cdbf3b4f9c2f81"
RUNNER = "90e3162c31f1f6b31fe7acc8cfbe71d01856476d47dcabcb9dfe9e6d4239dcbf"
TIMEOUT = ("failed to generate response: error decoding response: "
           "failed to read response body: context deadline exceeded")


def _check_slots(state):
    """Require one matching choice per scored slot, including losses and the control."""
    if state["slots"]["control"]["score"] != 1 or state["slots"].keys() != ledger.games(state).keys():
        raise ValueError("missing control or assignments")
    for slot, row in state["slots"].items():
        starts = [a for a in state["attempts"] if a["slot"] == slot]
        if (row["state"] in ledger.ACTIVE | {"quarantined"}
                or (row["state"] == "pending" and starts)
                or (row["state"] != "pending" and not starts)):
            raise ValueError(f"drain or repair {slot} before upgrade")
        scores = [(a["number"], a["result"]["score"]) for a in starts if a["result"]["score"] is not None]
        if row["state"] == "scored":
            if scores != [(row["selected"], row["score"])]:
                raise ValueError(f"inconsistent score for {slot}")
        elif scores or row["selected"] is not None or row["score"] is not None:
            raise ValueError(f"unselected score for {slot}")


def _retry_timeout(root, state, game):
    """Release only the old DeepSeek client's verified response-body timeout."""
    slot, preset = game["slot"], game["preset"]
    row = state["slots"][slot]
    if (ledger.wallet(state["matrix"], game) != "deepseek" or row["state"] != "held"
            or row["reason"] != "unknown" or state["holds"].get(preset) != "unknown"):
        return
    a = ledger.last(state, slot)
    r = a["result"]
    if (r["kind"] != "Error" or r["category"] != "unknown" or r["world"] != "active"
            or not r["provider_called"] or ledger.unresolved(a) or a.get("unpaid")):
        return
    raw = supervisor.folder(root, a) / "results/mindtrial.json"
    result, = json.loads(raw.read_bytes())["Results"]["deepseek"]
    error = result["Details"]["Error"]
    if result["TraceID"] != r["trace"] or error.get("FromValidation") or error["Message"] != TIMEOUT:
        return
    policy.schedule_retry(state, a, a["ended"], until=state["cooldown"].get("deepseek", 0))
    if row["state"] == "waiting":
        row["reason"] = "deepseek_request_timeout"
        del state["holds"][preset]


def apply(root, db, state, previous, settlement):
    """Commit once after verifying every seal. The old manifest and attempt files stay intact."""
    matrix = render.load_matrix(runtime.MATRIX)
    if (previous["nexus_commit"] != REVISION or previous["runner_sha256"] != RUNNER
            or previous != state["manifest"] or previous["state_dir"] != str(root)
            or previous["run_id"] != state["run_id"] or state["matrix"] != matrix):
        raise ValueError("not an original three-lab preflight and ledger")
    if any(a["state"] != "finished" or supervisor.running(a) for a in state["attempts"]):
        raise ValueError("drain and verify every start before upgrading")
    _check_slots(state)
    runtime.require_space(root, Path(previous["output"]))
    current = runtime.identity(previous["image"], image_revision=REVISION)
    for k, value in current.items():
        if k not in {"runner_sha256", "nexus_commit", "modules"} and previous[k] != value:
            raise ValueError(f"{k} changed since preflight")
    if previous["renders"] != render.compile_matrix(matrix, previous["image"], legacy=True):
        raise ValueError("original input hashes differ")
    renders = render.compile_matrix(matrix, previous["image"])
    changed = {k for k, v in renders.items() if previous["renders"][k] != v}
    if changed != {k for k, g in ledger.games(state).items() if ledger.wallet(matrix, g) == "deepseek"}:
        raise ValueError("unexpected change to benchmark inputs")

    prior = dict(approval=ledger.digest(previous), nexus_commit=REVISION, runner_sha256=RUNNER, attempts={})
    for a in state["attempts"]:
        slot = a["slot"]
        prior["attempts"].setdefault(slot, {})[str(a["number"])] = dict(
            render=previous["renders"][slot], cost_unknown=a["result"]["cost_unknown"])
    state["manifest"] = dict(previous, prior=prior, renders=renders,
                             runner_sha256=current["runner_sha256"], nexus_commit=current["nexus_commit"])
    supervisor.verify_finished(root, state, upgrading=True)
    for game in matrix["assignments"]:
        _retry_timeout(root, state, game)
    if settlement:
        slot, number, amount = settlement
        a, = [v for v in state["attempts"] if v["slot"] == slot and v["number"] == int(number)]
        if "settled" in a and ledger.money(a["settled"]) != ledger.money(amount):
            raise ValueError("attempt already settled at a different amount")
        a["settled"] = str(ledger.money(amount))
        prior["settlement"] = dict(slot=slot, number=a["number"], usd=a["settled"])

    backup = root / "ledger.before-upgrade.db"
    with sqlite3.connect(backup) as copy:
        db.backup(copy)
    copy.close()
    ledger.commit(db, state, "upgrade")

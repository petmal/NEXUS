"""Offline host transitions for a drained three-lab study. No new study or engine."""

import json
from pathlib import Path
import sqlite3

from . import ledger, policy, render, runtime, supervisor

REVISION = "5e0d7affa7bbe8f55c6a1e2e65cdbf3b4f9c2f81"
RUNNER = "90e3162c31f1f6b31fe7acc8cfbe71d01856476d47dcabcb9dfe9e6d4239dcbf"
RECOVERY_REVISION = "ed6bb9d5626192291ab91afaedb28b7f9c1bd0e1"
RECOVERY_RUNNER = "b87e13ea22be530acfc269a98c6bf6954ef4b41e16c29283d6c3d741330fe896"
OPENING_REVISION = "f8e1d064ec7e063d47c499732e08e0de94499259"
OPENING_RUNNER = "2b259b6ef79adbc0c9ef68c7966afb9bb670329cc3fa1111d35249fc26019a1f"
GLM_REVISION = "1ade972450b33ec1c2f0403fee6d847f6adfb7e2"
GLM_RUNNER = "9b50090893add23e766be7b52c4cd75eac595646c1e5f935c2b7539fee48a2cf"
CONTINUATION_REVISION = "7879bc3cad104268f17a2089b2f2b17733315e6f"
CONTINUATION_RUNNER = "a3a3077b903975b799ce3c1030f4ca2f5625c62d2d2de84079a94f3ea9123833"
TIMEOUT = ("failed to generate response: error decoding response: "
           "failed to read response body: context deadline exceeded")


def _check_slots(state):
    """Require one matching choice per scored slot, including losses and the control."""
    if state["slots"]["control"]["score"] != 1 or state["slots"].keys() != ledger.games(state).keys():
        raise ValueError("missing control or assignments")
    for slot, row in state["slots"].items():
        starts = [a for a in state["attempts"] if a["slot"] == slot and not a.get("superseded")]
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
    """Release only a verified DeepSeek response-body timeout in an undecided game."""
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


def scope_opening(root, state, approval):
    """Pin the recovered study to its final GLM pair with the existing wallet limits."""
    manifest = state["manifest"]
    original = json.loads((root / "manifest.json").read_bytes())
    prior = manifest.get("prior", {})
    if (prior.get("approval") != ledger.digest(original) or prior["nexus_commit"] != REVISION
            or manifest["state_dir"] != str(root) or manifest["run_id"] != state["run_id"]
            or state["matrix"] != render.load_matrix(runtime.MATRIX)):
        raise ValueError("expected the recovered study and its original preflight")
    if any(a["state"] != "finished" or supervisor.running(a) for a in state["attempts"]):
        raise ValueError("drain and verify every start before changing scope")
    _check_slots(state)
    if "opening_slots" in manifest:
        if manifest["recovery"]["approval"] != approval:
            raise ValueError("wrong recovery approval")
        return False
    if (ledger.digest(manifest) != approval or manifest["nexus_commit"] != RECOVERY_REVISION
            or manifest["runner_sha256"] != RECOVERY_RUNNER):
        raise ValueError("wrong recovery approval or host revision")
    opening = []
    for g in state["matrix"]["assignments"]:
        slot = g["slot"]
        status = state["slots"][slot]["state"]
        if g["stage"] == 1 and g["preset"] != "glm":
            if status not in ledger.CLOSED:
                raise ValueError("finish all other Stage 1 games before restricting to GLM")
        elif status != "pending":
            raise ValueError("expected the GLM pair and later stages untouched")
        elif g["stage"] == 1:
            opening.append(slot)
    if len(opening) != 2:
        raise ValueError("missing opening GLM pair")
    recovery = dict(approval=approval, nexus_commit=manifest["nexus_commit"],
                    runner_sha256=manifest["runner_sha256"], starts=len(state["attempts"]))
    current = runtime.identity(manifest["image"], image_revision=REVISION)
    state["manifest"] = dict(manifest, recovery=recovery, opening_slots=opening,
                             nexus_commit=current["nexus_commit"], runner_sha256=current["runner_sha256"])
    return True


def revise_glm(root, state, approval, openrouter_limit):
    """Replace the opening GLM condition once, keeping its paid evidence and scoped approval."""
    manifest = state["manifest"]
    prior = manifest.get("prior", {})
    original = json.loads((root / "manifest.json").read_bytes())
    if (prior.get("approval") != ledger.digest(original) or prior["nexus_commit"] != REVISION
            or manifest["state_dir"] != str(root) or manifest["run_id"] != state["run_id"]):
        raise ValueError("expected the original preflight and matching study")
    if any(a["state"] != "finished" or supervisor.running(a) for a in state["attempts"]):
        raise ValueError("drain and verify every start before revising GLM")
    limit = ledger.money(openrouter_limit)
    _check_slots(state)
    if revision := manifest.get("glm_revision"):
        if revision["approval"] != approval or limit != ledger.money(manifest["limits"]["openrouter"]):
            raise ValueError("different GLM revision approval or allocation")
        return False
    if (ledger.digest(manifest) != approval or manifest["nexus_commit"] != OPENING_REVISION
            or manifest["runner_sha256"] != OPENING_RUNNER
            or state["matrix"] != render.load_matrix(runtime.MATRIX)):
        raise ValueError("wrong opening approval, matrix or host revision")

    games = state["matrix"]["assignments"]
    glm = [g["slot"] for g in games if g["preset"] == "glm"]
    scope = [g["slot"] for g in games if g["stage"] == 1 and g["preset"] == "glm"]
    if manifest.get("opening_slots") != scope or len(scope) != 2:
        raise ValueError("expected the restricted Stage 1 GLM pair")
    for game in games:
        status = state["slots"][game["slot"]]["state"]
        if status not in (ledger.CLOSED if game["stage"] == 1 else {"pending"}):
            raise ValueError("expected exactly Stage 1 closed and no later games")
    if state["holds"] or any(ledger.unresolved(a) for a in state["attempts"]):
        raise ValueError("resolve outstanding holds or charges before revising GLM")
    for slot in scope:
        starts = [a for a in state["attempts"] if a["slot"] == slot]
        if (len(starts) != 1 or state["slots"][slot]["selected"] != 1
                or starts[0]["result"]["kind"] != "Failed" or "settled" not in starts[0]):
            raise ValueError("expected two settled GLM losses on the original route")

    revised = render.revise_glm(state["matrix"])
    renders = render.compile_matrix(revised, manifest["image"])
    old = manifest["renders"]
    if (old != render.compile_matrix(state["matrix"], manifest["image"])
            or {k for k in renders if renders[k] != old[k]} != set(glm)):
        raise ValueError("expected only the eight GLM inputs to change")
    current = runtime.identity(manifest["image"], image_revision=REVISION)
    revision = dict(approval=approval, nexus_commit=manifest["nexus_commit"],
                    runner_sha256=manifest["runner_sha256"], starts=len(state["attempts"]),
                    slots=scope, renders={k: old[k] for k in scope},
                    provider=render.glm_parameters(state["matrix"])["provider"])
    state["manifest"] = dict(manifest, glm_revision=revision, renders=renders,
                             limits=dict(manifest["limits"], openrouter=str(limit)),
                             nexus_commit=current["nexus_commit"], runner_sha256=current["runner_sha256"])
    state["matrix"] = revised
    for slot in scope:
        ledger.last(state, slot)["superseded"] = True
        state["slots"][slot].update(state="pending", selected=None, score=None,
                                    reason="glm_route_revised", deadline=None)
    _check_slots(state)
    return True


def opening_digest(state):
    """Bind the control and opening decisions to their ordered traces and settled amounts."""
    keys = {"control"} | {g["slot"] for g in state["matrix"]["assignments"] if g["stage"] == 1}
    slots = {k: [v["state"], v["score"], v["selected"], v["reason"]]
             for k, v in state["slots"].items() if k in keys}
    starts = [[a["slot"], a["number"], a["result"]["trace"], a["result"]["score"],
               bool(a.get("superseded")), str(ledger.money(a["settled"]).normalize()) if "settled" in a else None]
              for a in state["attempts"] if a["slot"] in keys]
    return ledger.digest([state["run_id"], slots, starts])


def extend_study(root, state, approval, expected, settlements):
    """Enable ordinary scheduling after a verified opening, without reselecting any game."""
    manifest = state["manifest"]
    prior = manifest.get("prior", {})
    if (prior.get("approval") != ledger.digest(json.loads((root / "manifest.json").read_bytes()))
            or prior["nexus_commit"] != REVISION or manifest["state_dir"] != str(root)
            or manifest["run_id"] != state["run_id"]):
        raise ValueError("expected the original preflight and matching study")
    if any(a["state"] != "finished" or supervisor.running(a) for a in state["attempts"]):
        raise ValueError("drain and verify every start before extending the study")
    continuation = manifest.get("continuation")
    if continuation:
        if continuation["approval"] != approval or continuation["opening_digest"] != expected:
            raise ValueError("different continuation approval or opening digest")
    elif (ledger.digest(manifest) != approval or manifest["nexus_commit"] != GLM_REVISION
          or manifest["runner_sha256"] != GLM_RUNNER
          or manifest.get("opening_slots") != manifest.get("glm_revision", {}).get("slots")):
        raise ValueError("expected the restricted GLM revision and its approval")

    games = state["matrix"]["assignments"]
    scope = [g["slot"] for g in games if g["stage"] == 1 and g["preset"] == "glm"]
    if manifest.get("glm_revision", {}).get("slots") != scope or len(scope) != 2:
        raise ValueError("expected both revised GLM games")
    if not continuation:
        _check_slots(state)
        if any(state["slots"][g["slot"]]["state"] not in (ledger.CLOSED if g["stage"] == 1 else {"pending"})
               for g in games):
            raise ValueError("expected Stage 1 closed and all later games pending")
    for slot, number, amount in settlements:
        if slot not in scope or int(number) != 2 or state["slots"][slot]["selected"] != 2:
            raise ValueError("only the selected GLM replacements can be settled on extension")
        a = ledger.last(state, slot)
        if not a or a["number"] != 2 or a.get("superseded"):
            raise ValueError("missing GLM replacement")
        amount = ledger.money(amount)
        if "settled" in a:
            if ledger.money(a["settled"]) != amount:
                raise ValueError("existing GLM settlement differs")
        elif not continuation:
            a["settled"] = str(amount)
    if opening_digest(state) != expected:
        raise ValueError("Stage 1 results or settlements differ from the expected opening")
    if continuation:
        return False
    if state["holds"] or any(ledger.unresolved(a) for a in state["attempts"]):
        raise ValueError("resolve outstanding holds or charges before extending the study")
    current = runtime.identity(manifest["image"], image_revision=REVISION)
    continuation = dict(approval=approval, opening_digest=expected, starts=len(state["attempts"]),
                        nexus_commit=manifest["nexus_commit"], runner_sha256=manifest["runner_sha256"])
    state["manifest"] = dict(manifest, continuation=continuation, nexus_commit=current["nexus_commit"],
                             runner_sha256=current["runner_sha256"])
    del state["manifest"]["opening_slots"]
    return True


def progress_digest(state, scope, starts):
    """Bind the reviewed decisions and ordered evidence, independent of later settlements."""
    decisions = {k: [r["state"], r["score"], r["selected"], r["reason"]]
                 for k, r in state["slots"].items() if k not in scope}
    history = [[a["slot"], a["number"], a["result"]["trace"], a["result"]["score"],
                bool(a.get("superseded")), a["result"]["cost"]] for a in state["attempts"][:starts]]
    return ledger.digest([state["run_id"], decisions, history])


def check_completion(state):
    if completion := state["manifest"].get("completion"):
        if progress_digest(state, completion["slots"], completion["starts"]) != completion["progress_digest"]:
            raise ValueError("prior results changed after recovery")


def finish_study(root, state, approval, expected, xai_limit, mistral_limit):
    """Recover the interrupted continuation with a new, limited paid approval."""
    manifest = state["manifest"]
    original = json.loads((root / "manifest.json").read_bytes())
    if ("continuation" not in manifest or "opening_slots" in manifest
            or manifest["prior"]["approval"] != ledger.digest(original)
            or manifest["state_dir"] != str(root) or manifest["run_id"] != state["run_id"]
            or opening_digest(state) != manifest["continuation"]["opening_digest"]):
        raise ValueError("expected the original preflight and verified opening")
    if any(a["state"] != "finished" or supervisor.running(a) for a in state["attempts"]):
        raise ValueError("drain and verify every start before recovery")
    limits = dict(manifest["limits"], xai=str(ledger.money(xai_limit)), mistralai=str(ledger.money(mistral_limit)))
    if completion := manifest.get("completion"):
        if (completion["approval"] != approval or completion["progress_digest"] != expected
                or limits != manifest["limits"]):
            raise ValueError("different recovery approval, results or limits")
        check_completion(state)
        return False
    if (ledger.digest(manifest) != approval or manifest["nexus_commit"] != CONTINUATION_REVISION
            or manifest["runner_sha256"] != CONTINUATION_RUNNER):
        raise ValueError("wrong continuation approval or host revision")
    _check_slots(state)
    index = ledger.games(state)
    scope = sorted(k for k, r in state["slots"].items() if r["state"] not in ledger.CLOSED)
    n = len(state["attempts"])
    if (progress_digest(state, scope, n) != expected
            or {index[k]["preset"] for k in scope} != {"pro", "grok", "mistral"}
            or any(index[k]["stage"] <= 1 for k in scope)
            or state["holds"] != {"pro": "unknown", "mistral": "repeated_limitation"}
            or any(ledger.unresolved(a) for a in state["attempts"])):
        raise ValueError("unexpected results, remaining games, holds or charges")
    blocked = [k for k in scope if state["slots"][k]["state"] != "pending"]
    if (len(blocked) != 1 or index[blocked[0]]["preset"] != "pro"
            or state["slots"][blocked[0]]["state"] != "held"
            or ledger.last(state, blocked[0])["number"] != 1):
        raise ValueError("expected one interrupted first DeepSeek Pro start")
    slot = blocked[0]
    _retry_timeout(root, state, index[slot])
    if state["slots"][slot]["state"] != "waiting":
        raise ValueError("unverified DeepSeek timeout")
    del state["holds"]["mistral"]
    current = runtime.identity(manifest["image"], image_revision=REVISION)
    completion = dict(approval=approval, progress_digest=expected, starts=n, slots=scope,
                      nexus_commit=manifest["nexus_commit"], runner_sha256=manifest["runner_sha256"])
    state["manifest"] = dict(manifest, completion=completion, limits=limits,
                             nexus_commit=current["nexus_commit"], runner_sha256=current["runner_sha256"])
    funds = ledger.budget(state)
    if any(row["state"] == "HOLD" for row in [funds["totals"], *funds["wallets"].values()]):
        raise ValueError("remaining games exceed approved limits")
    return True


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

    backup_and_commit(db, state, root / "ledger.before-upgrade.db", "upgrade")


def backup_and_commit(db, state, backup, event):
    with sqlite3.connect(backup) as copy:
        db.backup(copy)
    copy.close()
    ledger.commit(db, state, event)

"""Admit, monitor and reconcile individual starts without retrying a completed game."""

from collections import Counter
from datetime import datetime
import json
import os
from pathlib import Path
from statistics import median
import signal
import subprocess
import sys
import time

from . import archive, health, ledger, policy, render, runtime

# exec retains the process identity written to SQLite. EOF without a release byte exits unpaid.
GATE = """
import os, sys
if os.read(0, 1) != b'!':
    raise SystemExit(125)
os.execv(sys.argv[1], sys.argv[1:])
"""


def identity(pid):
    try:
        stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        if stat[0] == "Z":
            return None
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip() + "/" + stat[19]
    except FileNotFoundError:
        return None


def folder(root, a):
    return root / "attempts" / a["slot"] / str(a["number"])


def running(a):
    return a.get("process") and identity(a["pid"]) == a["process"]


def launch(root, db, state, game, now, cancelled=lambda: False):
    manifest, matrix = state["manifest"], state["matrix"]
    w = ledger.wallet(matrix, game)
    key = matrix["budget"]["wallets"][w]["key_env"]
    credential = os.environ.get(key, "").strip()
    if not credential:
        raise ValueError(f"missing {key}")
    if runtime.checksum(manifest["mindtrial"]) != manifest["mindtrial_sha256"]:
        raise ValueError("MindTrial changed after approval")
    a = policy.reserve(state, game, now)
    slot = a["slot"]
    ledger.commit(db, state, "reserve", slot)
    directory = folder(root, a)
    runtime.prepare(directory, matrix, game, manifest)
    env = runtime.worker_env(manifest)
    env[key] = credential
    # No terminal, other provider variables, parent proxy settings or service credentials.
    with (directory / "stdout").open("xb") as out, (directory / "stderr").open("xb") as err:
        child = subprocess.Popen([sys.executable, "-I", "-c", GATE, *runtime.invocation(manifest, directory)],
                                 env=env, cwd=directory, start_new_session=True, stdin=subprocess.PIPE,
                                 stdout=out, stderr=err)
    try:
        if cancelled() or (root / "pause").exists():
            child.stdin.close()
            child.wait(timeout=10)
            cancel_reserved(root, db, state, a)
            return None
        a.update(state="running", pid=child.pid, process=identity(child.pid))
        if not a["process"]:
            raise ValueError("worker stopped before dispatch")
        state["slots"][slot].update(state="running")
        ledger.commit(db, state, "release", slot)
        child.stdin.write(b"!")
    finally:
        child.stdin.close()
    print(f"Started {slot} #{a['number']} on {w}", flush=True)
    return child


def estimate_remaining(state, now, funds):
    """Rough lower bound using observed wall time and the longest serialized queue."""
    if state["holds"] or any(r["state"] == "HOLD" for r in [*funds["wallets"].values(), funds["totals"]]):
        return None
    samples, by_wallet = [], {}
    index = ledger.games(state)
    for a in state["attempts"]:
        if (a["slot"] != "control" and a["state"] == "finished" and not a.get("superseded")
                and a["result"].get("score") is not None):
            duration = a["ended"] - a["started"]
            if duration > 0:
                samples.append(duration)
                name = ledger.wallet(state["matrix"], index[a["slot"]])
                by_wallet.setdefault(name, []).append(duration)
    if not samples:
        return None
    queues = Counter()
    for k, row in state["slots"].items():
        if row["state"] not in ledger.CLOSED:
            w = ledger.wallet(state["matrix"], index[k])
            queues[w] += median(by_wallet.get(w, samples))
    if not queues:
        return 0
    for w in queues:
        queues[w] += max(0, state["cooldown"].get(w, 0) - now)
    return round(max(max(queues.values()), sum(queues.values()) / state["manifest"]["workers"]))


def report(state, now, path=None):
    slots = {k: v for k, v in state["slots"].items() if k != "control"}
    counts = Counter(v["state"] for v in slots.values())
    closed = counts["scored"] + counts["unscored"]
    pairs = Counter(g["pair"] for g in state["matrix"]["assignments"]
                    if slots[g["slot"]]["state"] == "scored")
    delays = [r["deadline"] for r in slots.values() if (r["deadline"] or 0) > now]
    delays.extend(t for t in state["cooldown"].values() if t > now)
    delays.extend(r["until"] for r in state["outages"].values() if r.get("until", 0) > now)
    if "connectivity" in state:
        delays.append(state["connectivity"]["until"])
    active = [a["slot"] for a in state["attempts"] if a["state"] in ledger.ACTIVE]
    funds = ledger.budget(state)
    scope = state["manifest"].get("opening_slots")
    if (funds["totals"]["state"] == "HOLD" or "all" in state["holds"]
            or (scope is not None and all(slots[k]["state"] in ledger.CLOSED for k in scope))):
        # Preserve deadlines in the ledger, but stop waiting when the scope is complete.
        delays.clear()
    stage = Counter(g["stage"] for g in state["matrix"]["assignments"]
                    if slots[g["slot"]]["state"] in ledger.CLOSED)
    stages = [f"{stage[x['stage']]}/{x['games']}" for x in state["matrix"]["stages"]]
    result = dict(run_id=state["run_id"], revision=state["revision"], updated=now, counts=dict(counts),
                  closed=closed, scheduled=len(slots), pairs=sum(n == 2 for n in pairs.values()),
                  stages=stages, active=active, holds=state["holds"], budget=funds,
                  control=state["slots"]["control"]["state"], waiting_until=min(delays, default=None),
                  starts=len(state["attempts"]), replacements=sum(a["paid_number"] > 1 and not a.get("unpaid") for a in state["attempts"]),
                  outages=state["outages"], last_zip=state["last_zip"],
                  remaining_seconds=estimate_remaining(state, now, funds))
    if path:
        ledger.save(path, result)
    return result


def display(progress, verbose=False):
    total = progress["budget"]["totals"]
    rows = progress["budget"]["wallets"]
    text = (f"{progress['closed']}/{progress['scheduled']} closed, "
            f"{progress['counts'].get('scored', 0)} scored, {progress['pairs']} pairs, "
            f"{len(progress['active'])} active, {progress['replacements']} retries. "
            f"USD {float(total['spent']):.2f} spent or estimated, "
            f"{float(total['reserved']):.2f} reserved, "
            f"{float(total['forecast']):.2f}/{total['limit']} projected. "
            f"{total['unknown']} unresolved.")
    holds = {k: v["state"] for k, v in rows.items() if v["state"] == "HOLD"}
    if total["state"] == "HOLD":
        holds["total"] = "HOLD"
    if holds or progress["holds"]:
        text += " Holds " + str({**holds, **progress["holds"]})
    if progress.get("remaining_seconds") is not None:
        text += f" Approx. {progress['remaining_seconds'] / 3600:.1f}h remaining."
    if total["state"] == "HOLD":
        text += " Global budget hold. No automatic restart."
    elif progress["waiting_until"] and "all" not in progress["holds"]:
        text += " Next check " + datetime.fromtimestamp(progress["waiting_until"]).isoformat(timespec="seconds")
    print(text, flush=True)
    if verbose:
        print("Stages", *progress["stages"], "Control", progress["control"],
              "Active", *progress["active"], "States", progress["counts"])
        for w, r in rows.items():
            print(f"{w:12} {r['state']:9}", " ".join(f"{k}={float(r[k]):.2f}" for k in
                  ("spent", "reserved", "forecast", "limit", "headroom")), f"unknown={r['unknown']}")
        print("Latest cumulative ZIP", progress["last_zip"] or "pending")


def publish(db, state, *, stage=None, pair=None):
    ledger.commit(db, state, "snapshot")
    path = archive.publish(Path(state["manifest"]["output"]), dict(state, budget=ledger.budget(state)),
                           pair=pair, stage=stage)
    if stage is None and pair is None:
        state["last_zip"] = str(path)
    ledger.commit(db, state, "published")
    print(f"Verified {path} ({path.stat().st_size} bytes)", flush=True)
    return path


def checkpoints(db, state, final=False):
    """Publish each completed or deferred group once per distinct ledger decision."""
    groups = {}
    for g in state["matrix"]["assignments"]:
        for key in (g["pair"], g["stage"]):
            groups.setdefault(key, []).append(g["slot"])
    checkpoint = final
    for key, members in groups.items():
        rows = [state["slots"][s] for s in members]
        if not final and any(row["state"] not in ledger.CLOSED for row in rows):
            continue
        if not any(row["state"] != "pending" for row in rows):
            continue
        adjustments = [(a["slot"], a["number"], a["settled"]) for a in state["attempts"]
                       if "settled" in a and a["slot"] in members]
        signature = ledger.digest([rows, adjustments])
        if state["published"].get(str(key)) == signature:
            continue
        if isinstance(key, int):
            publish(db, state, stage=key)
            checkpoint = True
        else:
            publish(db, state, pair=key)
        state["published"][str(key)] = signature
    if checkpoint:
        publish(db, state)


def inspect_attempt(root, state, a):
    game = ledger.games(state)[a["slot"]]
    manifest = state["manifest"]
    previous = manifest.get("prior", {}).get("attempts", {})
    original = previous.get(a["slot"], {}).get(str(a["number"]))
    matrix = state["matrix"]
    if a.get("superseded"):
        # The old run snapshot and sealed files must still match the original GLM preset.
        revision = manifest["glm_revision"]
        matrix = render.load_matrix(runtime.MATRIX)
        original = {"render": revision["renders"][a["slot"]], "cost_unknown": a["result"]["cost_unknown"]}
    return runtime.collect(folder(root, a), matrix, game, manifest, original=original)


def verify_finished(root, state, *, upgrading=False):
    seen = set()
    for a in state["attempts"]:
        if a["state"] != "finished":
            continue
        actual = inspect_attempt(root, state, a)
        if (upgrading and a["result"]["cost_unknown"]
                and actual == dict(a["result"], cost_unknown=False)):
            a["result"] = actual
        if actual != a["result"]:
            raise ValueError(f"changed result for {a['slot']} #{a['number']}")
        for key in ("trace", "service"):
            value = a["result"].get(key)
            if value and value in seen:
                raise ValueError("reused trace or service")
            if value:
                seen.add(value)


def cancel_reserved(root, db, state, a):
    # No release marker was persisted. The gated process cannot make a provider call.
    directory = folder(root, a)
    if directory.exists():
        directory.rename(directory.with_name("unreleased-" + os.urandom(4).hex()))
    state["attempts"].remove(a)
    row = state["slots"][a["slot"]]
    row.update(state="pending" if a["paid_number"] == 1 else "waiting")
    ledger.commit(db, state, "unreleased", a["slot"])


def recover(root, db, state):
    for a in list(state["attempts"]):
        if a["state"] == "reserved":
            cancel_reserved(root, db, state, a)
    verify_finished(root, state)


def _expected_turn_limit(root, state, a):
    """Only the reviewed post-failure Mistral loop can continue past a repeated limit."""
    completion = state["manifest"].get("completion")
    result = a["result"]
    if (not completion or a["slot"] not in completion["slots"]
            or state["holds"].get("mistral") != "repeated_limitation"
            or ledger.games(state)[a["slot"]]["preset"] != "mistral"
            or result["category"] != "limitation" or result["world"] != "failed"
            or ledger.unresolved(a) or not result["metrics"].get("terminal", {}).get("later_tool_calls")):
        return False
    row, = json.loads((folder(root, a) / "results/mindtrial.json").read_bytes())["Results"]["mistralai"]
    return (row["TraceID"] == result["trace"] and row["Details"]["Error"]["Message"] ==
            "failed to generate response: maximum conversation turns exceeded: exceeded limit of 224")


def reconcile_exit(root, db, state, a, now):
    slot = a["slot"]
    a["state"] = state["slots"][slot]["state"] = "verifying"
    ledger.commit(db, state, "verify", slot)
    try:
        result = inspect_attempt(root, state, a)
        policy.finish(state, a, result, now)
        if _expected_turn_limit(root, state, a):
            del state["holds"]["mistral"]
            print(f"{slot} hit the post-failure turn limit. Keeping it closed unscored.", flush=True)
        account = ledger.wallet(state["matrix"], ledger.games(state)[slot])
        if result["category"] in {"unknown", "transient"}:
            state["outages"].pop(account, None)
            if result["category"] == "unknown":
                health.record_transport(state, account, now)
        state.pop("serial_trial", None)
        print(f"{slot} #{a['number']} {result['kind']} world={result['world']} "
              f"cost={result['cost']} {state['slots'][slot]['state']}", flush=True)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        policy.quarantine(state, a, now)
        print(f"Quarantined {slot} ({type(exc).__name__}). Inspect {folder(root, a)}", flush=True)
    ledger.commit(db, state, "reconciled", slot)


def monitor(root, db, state, children, now, abort=False):
    changed = False
    for a in state["attempts"]:
        if a["state"] not in ledger.ACTIVE:
            continue
        slot = a["slot"]
        child = children.get(slot)
        if child:
            a["exit_code"] = child.poll()
        if not running(a):
            if child:
                a["exit_code"] = children.pop(slot).wait()
            reconcile_exit(root, db, state, a, now)
            changed = True
            continue
        path = folder(root, a)
        logs = [path / "stdout", path / "stderr", path / "results/execution.log"]
        silence = now - max([a["started"]] + [p.stat().st_mtime for p in logs if p.is_file()])
        if (abort or silence >= 5400) and not a.get("interrupted"):
            a["interrupted"] = True
            ledger.commit(db, state, "interrupt", slot)
            if running(a):
                os.killpg(a["pid"], signal.SIGINT)
        elif silence >= 3600 and not a.get("stalled"):
            a["stalled"] = True
            print("Stalled worker, inspect", path, flush=True)
        elif silence >= 1200 and not a.get("warned"):
            a["warned"] = True
            print("Quiet worker", slot, flush=True)
    return changed


def cycle(root, db, state, *, max_new=None, until_stage=5, clock=time.time, sleep=time.sleep):
    """Drive the ledger. A second interrupt explicitly asks to abort active sessions."""
    children = {}
    pause = root / "pause"
    signals = []

    def stop(signum, frame):
        signals.append(signum)
        print("Draining" if len(signals) == 1 else "Interrupting workers", flush=True)

    old = {s: signal.signal(s, stop) for s in (signal.SIGINT, signal.SIGTERM)}
    started, next_report = 0, 0
    manifest, matrix = state["manifest"], state["matrix"]
    output = Path(manifest["output"])
    try:
        while True:
            now = clock()
            changed = monitor(root, db, state, children, now, len(signals) > 1)
            if changed:
                checkpoints(db, state)
            if now >= next_report or changed:
                if active_wait := state.get("connectivity"):
                    if state.get("last_connectivity") != active_wait:
                        state["last_connectivity"] = dict(active_wait)
                        ledger.commit(db, state, "connectivity")
                display(report(state, now, root / "progress.json"))
                next_report = now + 60
            active = any(a["state"] in ledger.ACTIVE for a in state["attempts"])
            drain = signals or pause.exists() or (max_new is not None and started >= max_new)
            launched = False
            if not drain and "all" not in state["holds"] and not (active and state.get("serial_trial")):
                if health.online(state, now):
                    for game in policy.candidates(state, now):
                        if game.get("stage", 0) > until_stage:
                            break
                        w = ledger.wallet(matrix, game)
                        if not health.ready(state, w, now):
                            ledger.commit(db, state, "outage", game["slot"])
                            continue
                        try:
                            runtime.require_space(root, output)
                            child = launch(root, db, state, game, clock(), lambda: bool(signals))
                        except (OSError, ValueError, subprocess.SubprocessError) as exc:
                            # Stop admission and drain workers on setup or storage failure.
                            pending = ledger.last(state, game["slot"])
                            if pending and pending["state"] == "reserved":
                                cancel_reserved(root, db, state, pending)
                            state["holds"]["all"] = "setup_failed"
                            ledger.commit(db, state, "setup_failed", game["slot"])
                            print(f"Dispatch failed for {game['slot']} ({type(exc).__name__}). "
                                  "Inspect private files and run the offline checks.", flush=True)
                            break
                        if child is None:
                            break
                        children[game["slot"]] = child
                        started += 1
                        launched = True
                        next_report = 0
                        break
            if launched:
                sleep(2)
                continue
            if active:
                sleep(2)
                continue
            if drain or "all" in state["holds"] or signals or pause.exists():
                break
            progress = report(state, now)
            if progress["closed"] == progress["scheduled"]:
                break
            if progress["waiting_until"]:
                sleep(max(1, min(10, progress["waiting_until"] - now)))
                continue
            # The first probe can defer one route, opening a later eligible stage.
            if any(g.get("stage", 0) <= until_stage for g in policy.candidates(state, now)):
                continue
            break
        checkpoints(db, state, final=True)
        final = report(state, clock(), root / "progress.json")
        display(final, verbose=True)
        if (final["budget"]["totals"]["state"] == "HOLD" or "all" in state["holds"]
                or any(s["state"] == "quarantined" for s in state["slots"].values())):
            return 3
        return 0 if final["closed"] == final["scheduled"] else 2
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)

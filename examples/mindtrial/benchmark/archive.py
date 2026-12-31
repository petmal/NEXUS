"""Offline, revisioned analysis exports. Only projected ledger data crosses this boundary."""

import csv
import hashlib
import html
import io
import json
import os
import re
import stat
import tempfile
import uuid
import zipfile
import zlib
from collections import defaultdict
from copy import deepcopy
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

SCHEMA = "nexus-three-lab-analysis-v1"
MEMBERS = {
    "README.md", "summary.html", "summary.json", "manifest.json", "matrix.json",
    "games.csv", "pairs.csv", "attempts.jsonl", "evidence.jsonl", "budget.json", "SHA256SUMS",
}
README = """# NEXUS three-lab benchmark

Open summary.html offline. Read summary.json for the full breakdown. Compare the standard
and orbit panels separately. Scheduled coverage includes missing assignments. Scored
coverage includes only admitted Passed (1) and Failed (0) verdicts. Blank scores are
unassessed. Physical wins and accepted submissions are different observations. A pair
requires both scores. Orbit always runs A then B and cannot establish an order effect.

games.csv uses the selected attempt, or the last attempt for diagnostics when unscored.
pairs.csv preserves the scheduled order and gaps. Use attempts.jsonl and evidence.jsonl
for all starts in scope. Control attempts appear only in cumulative exports and never
count as games. Empty evidence means unavailable. Amounts in USD are estimates unless
reconciled. Partial usage may understate costs. An unknown cost is never a free start.
budget.json covers the entire run, including on a pair or stage export.

Use the latest verified cumulative revision. To combine overlapping exports, join by
run_id, slot and attempt number, retaining the latest revision for corrections. Never
add overlapping subtotals. matrix.json records the full frozen design. The manifest
identifies the committed templates and normalized renders. Only structured evidence
is included. Private logs, receipts, transcripts and audit material stay on the host.
Checksums and joins verify archive integrity. Independent replay requires private audits.
"""
GLM_NOTE = """
The GLM routing correction is recorded in manifest.json under glm_revision. The
two original opening attempts used its provider settings. They remain in the
attempt and evidence files when in scope, with their original scores and costs.
Rows marked superseded in attempts.jsonl count toward spending and start counts
only. Game metrics and initial scores use the revised route in matrix.json.
For these two slots attempt 2 is the first attempt under the revised settings.
"""
SOURCE = ("mindtrial_version mindtrial_sha256 nexus_commit image matrix_sha256 "
          "evaluation_seed runner_sha256 created_at modules renders workers")
ASSIGNMENT = "slot pair stage position preset condition seed repeat law task"
DECISION = "state score reason selected deadline"
MONEY = ("baseline spent reserved forecast limit headroom unknown control retries state "
         "closed_spend closed_baseline")
RESULT = ("kind trace service world score category retry_after_ns provider_called "
          "request_ns elapsed_ns stop_reason validator receipt_accepted tool_count")
USAGE = ("input output cache_read cache_write reasoning input_accounting output_accounting "
         "total_input total_output")
METRICS = ("trace_replay_verified public_capture_complete game_metrics_verified "
           "public_responses_semantically_verified accepted_actions exchange_count precision_first "
           "precision_recovered transfer forecast_correct reserve_card_read recovery terminal "
           "orbit_pair ring_leader_speeds first_distinguishing_turn first_distinguishing_visit "
           "tool_errors calculator_errors")
EVENT = ("kind index turn visit instrument settings preparation measurement new_setting "
         "after_miss positive_captured negative_captured correct stage positive_arrival "
         "negative_arrival negative_launch_ticks negative_passage tool status operation action "
         "terminal_status calculator_input calculator_result calculator_error duration_ns "
         "target machine observation_turn room actions_remaining "
         "exit_code accepted duplicate distinguishing forecast")
PRIVATE = re.compile(
    r"NX-(?:[A-Z2-7]{4}-){3}[A-Z2-7]{4}|(?:sk-|xai-|AIza|gh[pousr]_)[a-z0-9_-]{12,}"
    r"|\bbearer\s+\S+|\bhttps?://[^/\s]+@|\b(?:api[-_]?key|password|secret|token)\s*[:=]\s*\S"
    r"|(?:^|/)(?:private-audits|private\.json|\.secrets)(?:/|$)", re.I,
)


def _pick(record, fields):
    return {key: record[key] for key in fields.split() if key in record}


def _screen(value):
    """Reject secrets even in nested, otherwise public tool fields."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower().replace("-", "_") in {
                "verifier_secret", "secret", "api_key", "authorization", "password",
                "victory_code", "receipt", "access_token", "private_key", "raw_response",
            }:
                raise ValueError("private field in analysis data")
            _screen(key)
            _screen(item)
    elif isinstance(value, list):
        for item in value:
            _screen(item)
    elif isinstance(value, str) and PRIVATE.search(value):
        raise ValueError("private value in analysis data")


def _matrix(source):
    # This is the validated public recipe, never a rendered provider configuration.
    matrix = deepcopy(_pick(source, "version as_of sources protocol execution control budget stages presets assignments"))
    for entry in [matrix["control"], *matrix["presets"].values()]:
        client = entry["provider_config"]["client-config"]
        if client.pop("api-key", ""):
            raise ValueError("matrix contains credentials")
    for wallet in matrix["budget"]["wallets"].values():
        wallet.pop("key_env", None)
    matrix["assignments"] = [_pick(game, ASSIGNMENT) for game in matrix["assignments"]]
    return matrix


def _scope(meta, matrix):
    stage, pair = meta["stage"], meta["pair"]
    if stage is not None and pair is not None:
        raise ValueError("select a single archive scope")
    games = [game for game in matrix["assignments"]
             if (stage is None or game["stage"] == stage) and (pair is None or game["pair"] == pair)]
    if not games or len({g["slot"] for g in games}) != len(games):
        raise ValueError("empty or duplicate archive scope")
    return games


def _project(snapshot, stage, pair):
    matrix = _matrix(snapshot["matrix"])
    meta = {
        **_pick(snapshot["manifest"], SOURCE),
        "schema": SCHEMA, "archive_id": uuid.uuid4().hex, "run_id": snapshot["run_id"],
        "revision": snapshot["revision"], "published_at": datetime.now(UTC).isoformat(),
        "scope": "stage" if stage is not None else "pair" if pair is not None else "cumulative",
        "stage": stage, "pair": pair,
    }
    meta["checks"] = _pick(snapshot["manifest"].get("checks", {}),
                           "verified_installations orbit_pair_verified local_sessions")
    matrix["templates"] = {
        "at_commit": meta.get("nexus_commit"), "source_dir": "examples/mindtrial",
        "prompt_and_calculator": "three_lab_panel.py", "renderer": "benchmark/render.py",
        "controls": "nexus-fresh-world-controls-tasks.yaml",
        "tools": "nexus-fresh-world-luna-config.yaml",
        "per_slot_hashes": "manifest.json/renders",
    }
    keys = [g["slot"] for g in _scope(meta, matrix)]
    if meta["scope"] == "cumulative":
        keys.append("control")
        if set(snapshot["slots"]) != set(keys):
            raise ValueError("unmatched slot in ledger")
    if prior := snapshot["manifest"].get("prior"):
        meta["prior"] = _pick(prior, "nexus_commit runner_sha256")
        meta["prior"]["attempts"] = {
            k: {n: _pick(a, "render cost_unknown") for n, a in prior["attempts"][k].items()}
            for k in keys if k in prior["attempts"]
        }
    if recovery := snapshot["manifest"].get("recovery"):
        meta["recovery"] = _pick(recovery, "nexus_commit runner_sha256 starts")
    if continuation := snapshot["manifest"].get("continuation"):
        meta["continuation"] = _pick(continuation, "nexus_commit runner_sha256 starts")
    if completion := snapshot["manifest"].get("completion"):
        meta["completion"] = _pick(completion, "nexus_commit runner_sha256 starts slots")
    if "opening_slots" in snapshot["manifest"]:
        meta["opening_slots"] = snapshot["manifest"]["opening_slots"]
    if revision := snapshot["manifest"].get("glm_revision"):
        meta["glm_revision"] = {
            **_pick(revision, "nexus_commit runner_sha256 starts slots"),
            "renders": {k: revision["renders"][k] for k in revision["slots"]},
            "provider": _pick(revision["provider"], "require_parameters"),
        }
    for field in ("holds", "cooldown"):
        meta[field] = {key: value for key, value in snapshot.get(field, {}).items()
                       if key in matrix["presets"] or key in matrix["budget"]["wallets"] or key == "all"}
    meta["slots"] = {slot: _pick(snapshot["slots"][slot], DECISION) for slot in keys}
    attempts, evidence = [], []
    for record in snapshot["attempts"]:
        slot = record["slot"]
        if slot not in snapshot["slots"]:
            raise ValueError("orphan attempt")
        if slot not in meta["slots"]:
            continue
        result = record.get("result") or {}
        identity = {"run_id": meta["run_id"], "slot": slot, "number": record["number"]}
        events = [_pick(event, EVENT) for event in result.get("evidence", [])]
        reserved = record["state"] in ("reserved", "running", "verifying")
        cost = record.get("settled", result.get("cost"))
        if reserved:
            basis = "pending"
        elif "settled" in record:
            basis = "settled"
        elif cost is None:
            basis = "unknown"
        else:
            basis = "partial" if result.get("cost_unknown") else "estimate"
        evidence.append({**identity, "events": events})
        attempts.append({
            **identity, "control": slot == "control", "events": len(events),
            **_pick(record, "state started ended reserved jitter deadline exit_code interrupted stalled superseded"),
            **_pick(result, RESULT),
            "estimate": result.get("cost"), "cost": None if reserved else cost,
            "cost_basis": basis, "cost_unknown": basis in ("unknown", "partial"),
            "metrics": _pick(result.get("metrics", {}), METRICS),
            "usage": _pick(result.get("usage", {}), USAGE),
        })
    budget = snapshot["budget"]
    accounting = {
        "scope": "entire_run", "currency": "USD", "totals": _pick(budget["totals"], MONEY),
        "wallets": {k: _pick(v, MONEY) for k, v in budget["wallets"].items()
                    if k in matrix["budget"]["wallets"]},
    }
    return meta, matrix, attempts, evidence, accounting


def _tables(meta, matrix, attempts, evidence):
    run, slots = meta["run_id"], meta["slots"]
    revised = set(meta.get("glm_revision", {}).get("slots", []))
    if "glm_revision" in meta and revised != {
        g["slot"] for g in matrix["assignments"] if g["preset"] == "glm" and g["stage"] == 1
    }:
        raise ValueError("invalid GLM revision scope")
    index = defaultdict(dict)
    for row, proof in zip(attempts, evidence, strict=True):
        slot, number = row["slot"], row["number"]
        if (slot not in slots or type(number) is not int or number < 1 or number in index[slot]
                or row["run_id"] != run or row["control"] != (slot == "control")
                or row.get("superseded", False) is not (slot in revised and number == 1)
                or any(row[k] != proof[k] for k in ("run_id", "slot", "number"))
                or row["events"] != len(proof["events"])):
            raise ValueError("invalid attempt or evidence join")
        index[slot][number] = row
    if any(set(items) != set(range(1, len(items) + 1)) for items in index.values()):
        raise ValueError("missing attempt in sequence")
    games, grouped = [], defaultdict(list)
    selected_ids = set()
    for game in _scope(meta, matrix):
        key = game["slot"]
        decision, history = slots[key], index[key]
        starts = len(history)
        if key in revised:
            if not history:
                raise ValueError("missing original GLM attempt")
            # Preserve the original in attempts and costs, never as a fallback game result.
            del history[1]
        score, selected = decision["score"], decision["selected"]
        admitted = decision["state"] == "scored"
        if admitted:
            row = history.get(selected)
            if (not row or type(selected) is not int or type(score) is not int or score not in (0, 1)
                    or row.get("score") != score or row["kind"] != ("Passed" if score else "Failed")
                    or not all(row["metrics"].get(k) is True for k in
                               ("trace_replay_verified", "public_capture_complete", "game_metrics_verified"))
                    or (score and (row.get("world") != "won" or not row.get("receipt_accepted")
                                   or row.get("validator") != "Valid victory code"))):
                raise ValueError("invalid selected score")
            for key_name in ("trace", "service"):
                if row.get(key_name):
                    identity = (key_name, row[key_name])
                    if identity in selected_ids:
                        raise ValueError("score reuses a trace or service")
                    selected_ids.add(identity)
        else:
            if score is not None or selected is not None:
                raise ValueError("score without admission")
            row = history[max(history)] if history else {}
        metrics = row.get("metrics", {})
        forecast = metrics.get("forecast_correct")
        result = {
            "run_id": run, **_pick(game, ASSIGNMENT), **_pick(decision, DECISION), "attempts": starts,
            "initial_score": score if selected == min(history, default=None) else None,
            **{k: row.get(k) for k in ("kind", "world", "validator", "receipt_accepted", "category")},
            **{k: metrics.get(k) for k in ("trace_replay_verified", "precision_first",
                "precision_recovered", "transfer", "first_distinguishing_turn")},
            "handover": all(forecast.values()) if forecast else None,
        }
        games.append(result)
        grouped[game["pair"]].append(result)
    pairs = []
    for key, rows in grouped.items():
        if [g["position"] for g in rows] != [1, 2] or len({g["preset"] for g in rows}) != 1:
            raise ValueError("invalid pair membership")
        a, b = rows
        complete = None not in (a["score"], b["score"])
        pairs.append({
            "run_id": run, "pair": key, **_pick(a, "stage preset condition repeat"),
            "first": a["slot"], "second": b["slot"], "first_score": a["score"],
            "second_score": b["score"], "complete": complete,
            "wins": a["score"] + b["score"] if complete else None,
        })
    return games, pairs


def _counts(rows):
    scored = [g for g in rows if g["score"] is not None]
    wins = sum(g["score"] for g in scored)
    return {
        "planned": len(rows), "scored": len(scored), "wins": wins,
        "closed": sum(g["state"] in ("scored", "unscored") for g in rows),
        "initial_wins": sum(g["initial_score"] == 1 for g in rows),
        "initial_scored": sum(g["initial_score"] is not None for g in rows),
        "physical_wins": sum(g["world"] == "won" for g in rows if g["state"] != "quarantined"),
        "wins_per_scheduled": wins / len(rows) if rows else None,
        "wins_per_scored": wins / len(scored) if scored else None,
        **{key: {"true": sum(g[key] is True for g in scored),
                 "observed": sum(g[key] is not None for g in scored)}
           for key in ("precision_first", "precision_recovered", "transfer", "handover")},
        "distinguishing_readings": sum(g["first_distinguishing_turn"] is not None for g in scored),
    }


def _summary(games, pairs, attempts):
    summary = {
        **_counts(games), "pairs": len(pairs), "complete_pairs": sum(r["complete"] for r in pairs),
        "both_won": sum(r["wins"] == 2 for r in pairs), "attempts": len(attempts),
        "unknown_costs": sum(r["cost_unknown"] for r in attempts),
        "reported_usd": str(sum(Decimal(str(r["cost"])) for r in attempts if r.get("cost") is not None)),
        "panels": {},
    }
    for panel in sorted({g["condition"] for g in games}):
        rows = [g for g in games if g["condition"] == panel]
        by_model, by_task = defaultdict(list), defaultdict(list)
        for g in rows:
            by_model[g["preset"]].append(g)
            by_task[g["task"]].append(g)
        common = {k for k, batch in by_task.items()
                  if len(batch) == len(by_model) and all(g["score"] is not None for g in batch)}
        summary["panels"][panel] = {
            **_counts(rows), "common_tasks": sorted(common),
            "presets": {name: {**_counts(batch),
                "common_wins": sum(g["score"] for g in batch if g["task"] in common)}
                for name, batch in by_model.items()},
            "installations": {task: {**_pick(batch[0], "seed repeat law"), **_counts(batch)}
                              for task, batch in by_task.items()},
        }
    return summary


def _html(meta, summary):
    rows = []
    for panel, data in summary["panels"].items():
        for preset, counts in sorted(data["presets"].items()):
            rows.append(f"<tr><td>{html.escape(panel)}</td><td>{html.escape(preset)}</td>"
                        f"<td>{counts['scored']} / {counts['planned']}</td>"
                        f"<td>{counts['wins']} / {counts['scored']}</td>"
                        f"<td>{counts['physical_wins']}</td>"
                        f"<td>{counts['common_wins']} / {len(data['common_tasks'])}</td></tr>")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>NEXUS benchmark</title>
<style>body{{font:16px system-ui;max-width:62rem;margin:3rem auto;padding:0 1rem;color:#16334a}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:.45rem;text-align:left}}
th{{background:#16334a;color:white}}tr:nth-child(even){{background:#ebf4f4}}</style>
<h1>NEXUS three-lab benchmark</h1>
<p>{html.escape(meta['run_id'])} · {meta['scope']} · revision {meta['revision']}</p>
<p>{summary['closed']} of {summary['planned']} games closed · {summary['complete_pairs']} of
{summary['pairs']} pairs complete · {summary['unknown_costs']} attempts with unresolved cost</p>
<table><thead><tr><th>Panel</th><th>Preset</th><th>Scored / planned</th><th>Wins / scored</th>
<th>Physical wins</th><th>Wins / common</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p>Common games have a score for every preset in that panel and scope. Physical wins can
include a failed submission. Controls and unscored attempts earn no points.</p></html>
""".encode()


def _csv(rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow("'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@"))
                        else v for v in row.values())
    return out.getvalue().encode()


def _json(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n").encode()


def _digests(files):
    return {name: {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
            for name, data in files.items()}


def _checksums(files):
    return "".join(f"{item['sha256']}  {name}\n" for name, item in sorted(_digests(files).items())).encode()


def _files(meta, matrix, attempts, evidence, budget):
    _screen([meta, matrix, attempts, evidence, budget])
    if type(meta["revision"]) is not int or meta["revision"] < 0:
        raise ValueError("invalid archive revision")
    games, pairs = _tables(meta, matrix, attempts, evidence)
    summary = _summary(games, pairs, attempts)
    if meta["scope"] == "cumulative":
        totals = budget["totals"]
        if (Decimal(summary["reported_usd"]) != Decimal(totals["spent"])
                or summary["unknown_costs"] != totals["unknown"]):
            raise ValueError("budget differs from attempt costs")
    files = {
        "README.md": (README + (GLM_NOTE if "glm_revision" in meta else "")).encode(),
        "matrix.json": _json(matrix),
        "attempts.jsonl": b"".join(map(_json, attempts)),
        "evidence.jsonl": b"".join(map(_json, evidence)),
        "games.csv": _csv(games), "pairs.csv": _csv(pairs), "budget.json": _json(budget),
        "summary.json": _json(summary), "summary.html": _html(meta, summary),
    }
    meta.update(_pick(summary, "planned closed scored unknown_costs attempts complete_pairs"))
    meta["replayed_attempts"] = sum(r["metrics"].get("trace_replay_verified") is True
                                    for r in attempts)
    meta["attempts_with_evidence"] = sum(r["events"] > 0 for r in attempts)
    meta["status"] = "FINAL" if summary["closed"] == summary["planned"] else "PARTIAL"
    meta["members"] = _digests(files)
    files["manifest.json"] = _json(meta)
    files["SHA256SUMS"] = _checksums(files)
    return files


def verify(path: Path) -> dict:
    """Check ZIP integrity, then rebuild all derived views from decisions and evidence."""
    try:
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if (len(entries) != len(MEMBERS) or set(archive.namelist()) != MEMBERS
                    or any(stat.S_ISLNK(entry.external_attr >> 16) for entry in entries)
                    or sum(entry.file_size for entry in entries) > 256 * 1024**2):
                raise ValueError("unsafe archive members")
            files = {entry.filename: archive.read(entry) for entry in entries}  # checks CRCs
        if files.pop("SHA256SUMS") != _checksums(files):
            raise ValueError("invalid archive checksums")
        meta = json.loads(files.pop("manifest.json"))
        if meta["schema"] != SCHEMA or meta["members"] != _digests(files):
            raise ValueError("invalid archive manifest")
        if meta["scope"] != ("stage" if meta["stage"] is not None else
                             "pair" if meta["pair"] is not None else "cumulative"):
            raise ValueError("invalid archive scope")
        matrix = json.loads(files["matrix.json"])
        slots = {g["slot"] for g in _scope(meta, matrix)}
        if meta["scope"] == "cumulative":
            slots.add("control")
        if set(meta["slots"]) != slots:
            raise ValueError("unmatched archive slots")
        attempts, evidence = ([json.loads(line) for line in files[name].splitlines()]
                              for name in ("attempts.jsonl", "evidence.jsonl"))
        expected = _files(dict(meta), matrix, attempts, evidence, json.loads(files["budget.json"]))
        if json.loads(expected.pop("manifest.json")) != meta:
            raise ValueError("invalid archive totals")
        expected.pop("SHA256SUMS")
        if files != expected:
            raise ValueError("inconsistent archive views")
        return meta
    except (zipfile.BadZipFile, zlib.error, TypeError, KeyError, AttributeError,
            RuntimeError, ArithmeticError, EOFError) as exc:
        raise ValueError("invalid analysis archive") from exc


def _sync(directory):
    fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _destination(output, meta, matrix):
    run = meta["run_id"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", run):
        raise ValueError("invalid run identity")
    if meta["scope"] == "cumulative":
        tag = f"{meta['status']}_{meta['closed']:03d}of{meta['planned']}"
    else:
        games = _scope(meta, matrix)
        seeds = sorted({g["seed"] for g in games})
        label = "orbit-AB" if games[0]["condition"] == "orbit" else "-".join(map(str, seeds))
        if meta["scope"] == "stage":
            tag = f"stage-{meta['stage']}_{label}"
        else:
            preset = matrix["presets"][games[0]["preset"]]["provider_config"]["runs"][0]["name"]
            tag = f"{label}_{preset}_rep{games[0]['repeat']}"
        if not re.fullmatch(r"[A-Za-z0-9_-]+", tag):
            raise ValueError("invalid archive label")
        output = output / (meta["scope"] + "s")
    return output / f"NEXUS_three-lab_{run}_{tag}_r{meta['revision']:03d}_ANALYSIS.zip"


def publish(output: Path, snapshot: dict, *, pair: str | None = None, stage: int | None = None) -> Path:
    """Write snapshots using the supervisor's exclusive coordinator lock and fresh revision."""
    meta, matrix, attempts, evidence, budget = _project(snapshot, stage, pair)
    files = _files(meta, matrix, attempts, evidence, budget)
    destination = _destination(output, meta, matrix)
    folder = destination.parent
    if output.is_symlink() or folder.is_symlink() or (output / "history").is_symlink():
        raise ValueError("unsafe archive directory")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if destination.exists() or (output / "history" / destination.name).exists():
        raise FileExistsError(destination)
    fd, name = tempfile.mkstemp(dir=folder, suffix=".tmp")
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for member, data in files.items():
                    archive.writestr(member, data)
            stream.flush()
            os.fsync(stream.fileno())
        verify(temp)
        os.replace(temp, destination)
        _sync(folder)
    finally:
        temp.unlink(missing_ok=True)
    if folder == output:
        history = output / "history"
        history.mkdir(mode=0o700, exist_ok=True)
        for prior in output.glob(f"NEXUS_three-lab_{meta['run_id']}_*_ANALYSIS.zip"):
            if prior != destination and not (history / prior.name).exists():
                prior.rename(history / prior.name)
        _sync(history)
        _sync(output)
    return destination

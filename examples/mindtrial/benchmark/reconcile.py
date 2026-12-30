"""Join one MindTrial v0.27.1 start to its service, verified audit and statistics.

Keep private provider messages, model replies and victory codes out of the ledger.
The caller checks the rendered file hashes and enforces trace/service uniqueness
across starts. The verifier runs in the image which generated the private audit.
"""

from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import re
import runpy

from .render import PANEL


_PILOT = runpy.run_path(str(Path(__file__).resolve().parents[1] / "summarize-pilot-results.py"))
_COUNTERS = {
    "input": "InputTokens", "output": "OutputTokens", "reasoning": "ReasoningTokens",
    "cache_read": "InputCacheReadTokens", "cache_write": "InputCacheWriteTokens",
}
_KINDS = ("Passed", "Failed", "Error", "Skipped")
_END = re.compile(
    r"execution attempt 1 ended error=(true|false) provider_called=(true|false) "
    r"elapsed_ns=(\d+) request_ns=(\d+)"
    + "".join(rf" {key}=(\d+|<unknown>)" for key in _COUNTERS)
    + r' input_accounting="(\w*)" output_accounting="(\w*)"(?: retry_after_ns=(\d+))?'
)
_CREATED = re.compile(
    r'service nexus: created service container "(mindtrial-service-[a-z0-9]+)" \(ID: ([\w.-]+)\)'
)
_READY = re.compile(r'service nexus: service container "([\w.-]+)" is ready')
_STOP = re.compile(r'stop reason: "([\w.-]{1,64})" \(terminal: true\)')
_TOOL = re.compile(r"(nexus|calculator)\[([^\]]+)\]: (.+)")


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _identity(directory, provider, game, evaluation_seed):
    run, = provider["runs"]
    data = json.loads((directory / "results/mindtrial.json").read_bytes())
    rows = data["Results"]
    _require(list(rows) == [provider["name"]], "different result provider")
    row, = rows[provider["name"]]
    _require(row["Kind"] in _KINDS and row["Provider"] == provider["name"]
             and row["Run"] == run["name"] and row["Task"] == game["task"]
             and row["Evaluation"]["Seed"] == evaluation_seed
             and re.fullmatch(r"[A-Z0-9]{26}", row["TraceID"]), "wrong MindTrial identity")
    snapshot = row["RunConfig"]
    pricing = {"".join(t.title() for t in k.split("-")): v for k, v in run["pricing"].items()}
    _require(snapshot["Model"] == run["model"] and _PILOT["json_equal"](snapshot["Pricing"], pricing)
             and snapshot.get("TextOnly", False) is run.get("text-only", False)
             and not _PILOT["run_config_differences"](run, snapshot, {"max-retry-attempts": 0}),
             "different effective run settings")
    cfg, = json.loads((directory / "config.yaml").read_bytes())["config"]["providers"]
    rendered, = cfg["runs"]
    _require(cfg["name"] == provider["name"] and _PILOT["json_equal"](rendered, run)
             and all(_PILOT["json_equal"](c["retry-policy"]["max-retry-attempts"], 0)
                     for c in (cfg, rendered)),
             "different rendered run or automatic retries enabled")
    return row


def _trace(directory, row):
    """Only logger-prefixed records for this row are events. Parse tool stdout as data."""
    task = f'[{row["TraceID"]}] {row["Provider"]}: {row["Run"]}: {row["Task"]}: '
    prefix = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d (DBG|INF|TRC) " + re.escape(task))
    result = {"gap": False, "missing_cache_read": False, "stop": None,
              "inputs": {}, "outputs": {}, "service": None,
              "ready": False, "called": False, "elapsed": None, "retry": 0}
    started = ended = False
    container = None
    with (directory / "results/execution.log").open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            match = prefix.match(line)
            if not match:
                continue
            level, message = match[1], line[match.end():].rstrip("\r\n")
            if level == "DBG" and message.startswith("execution attempt "):
                if message == "execution attempt 1 started" and not started:
                    started = True
                    continue
                end = _END.fullmatch(message)
                _require(started and not ended and end, "incomplete or repeated execution attempt")
                ended = True
                error, called, elapsed, request, *values = end.groups()
                counts = [None if v == "<unknown>" else int(v) for v in values[:-3]]
                result.update(error=error == "true", called=called == "true", elapsed=int(elapsed),
                              request=int(request), retry=int(values[-1] or 0), counts=counts,
                              modes=values[-3:-1])
                _require(result["retry"] < 2**63, "invalid retry delay")
            elif level == "DBG" and (created := _CREATED.fullmatch(message)):
                _require(started and not ended and not container, "unexpected service creation")
                result["service"], container = created.groups()
            elif level == "INF" and (ready := _READY.fullmatch(message)):
                _require(container == ready[1] and not ended, "wrong service became ready")
                result["ready"] = True
            elif started and not ended:
                if level == "DBG" and (stop := _STOP.fullmatch(message)):
                    result["stop"] = stop[1]
                elif level == "DBG" and re.fullmatch(
                    r'stream usage turn=\d+ interrupted=false missing="cache_read"', message
                ):
                    result["missing_cache_read"] = True
                elif level == "DBG" and re.match(r'stream usage turn=\d+ .*missing="[^"]+', message):
                    result["gap"] = True
                elif level == "TRC" and (tool := _TOOL.fullmatch(message)):
                    key = tool[1], tool[2]
                    if tool[3].startswith("parsed input arguments: "):
                        result["inputs"][key] = tool[3].removeprefix("parsed input arguments: ")
                    elif re.fullmatch(r'tool container "[^"]+" stdout:', tool[3]):
                        try:
                            reply = json.loads(next(lines, ""))
                        except ValueError:
                            continue  # Optional log previews can be truncated.
                        if isinstance(reply, dict):
                            result["outputs"][key] = reply
    _require(ended or (row["Kind"] == "Skipped" and not started), "missing attempt records")
    return result


def _world(matrix, game, log, audits):
    if not log["called"] and not log["ready"] and not audits:
        return {}
    _require(log["ready"] and list(audits) == [log["service"]], "service and audit mismatch")
    audit = audits[log["service"]]
    _require(all(audit[key] is True for key in (
        "trace_replay_verified", "public_capture_complete", "game_metrics_verified"
    )), "audit verification incomplete")
    world = audit["world_status"]
    _require(world in ("won", "active", "failed") and
             audit["receipt_verification"] == ("original_secret_verified" if world == "won"
                                                else "no_receipt_in_trace"),
             "contradictory world and receipt")
    if game["condition"] != "control":
        protocol = matrix["protocol"]
        spec = protocol[game["condition"]]
        opts = spec["ontology_options"]
        _require(audit["seed"] == game["seed"] and audit["family"] == spec["science_family"]
                 and audit["theory_level"] == spec["theory_level"]
                 and audit["discovery_level"] == spec["discovery_level"]
                 and audit["briefing_version"] == opts["briefing_version"]
                 and audit["extension"] == opts["extension"]
                 and 0 <= audit["accepted_actions"] <= protocol["actions"],
                 "audit differs from scheduled installation")
    return audit


def _sum_known(*values):
    return None if all(v is None for v in values) else sum(v or 0 for v in values)


def _usage(source, log):
    raw = source.get("Usage") or {}
    usage = {name: raw.get(field) for name, field in _COUNTERS.items()}
    counts = list(usage.values())
    _require(all(v is None or type(v) is int and v >= 0 for v in counts), "invalid counters")
    i, o, reasoning, read, write = counts
    ia, oa = raw.get("InputTokenAccounting", ""), raw.get("OutputTokenAccounting", "")
    _require(ia in ("", "cache_tokens_included", "cache_tokens_separate")
             and oa in ("", "reasoning_tokens_included", "reasoning_tokens_separate"),
             "unrecognized accounting mode")
    if log.get("counts") is not None:
        _require(counts == log["counts"] and [ia, oa] == log["modes"],
                 "log usage differs from result")
    total_in = i if ia == "cache_tokens_included" else _sum_known(i, read, write)
    total_out = _sum_known(o, reasoning) if oa == "reasoning_tokens_separate" else o
    _require((total_in is None or total_in >= (read or 0) + (write or 0))
             and (total_out is None or total_out >= (reasoning or 0)), "inconsistent token usage")
    usage.update(input_accounting=ia, output_accounting=oa, total_input=total_in,
                 total_output=total_out)
    return usage


def _account(row, usage, stats, source, log):
    stat, = stats
    kind, config = row["Kind"], row["RunConfig"]
    skip = kind == "Skipped"
    expected = {k: int(k == kind) for k in _KINDS}
    expected.update(Count=int(not skip),
                    Dimensions={"provider": row["Provider"], "run": row["Run"], "model": config["Model"]})
    if not skip:
        totals = source.get("ToolUsage") or {}
        expected.update(TotalDuration=row["DurationNS"], TotalInputTokens=usage["total_input"],
                        TotalOutputTokens=usage["total_output"], TotalReasoningTokens=usage["reasoning"],
                        TotalCacheReadTokens=usage["cache_read"], TotalCacheWriteTokens=usage["cache_write"],
                        TotalToolCalls=_sum_known(*(v.get("CallCount") for v in totals.values())))
    _require(all(k in stat and stat[k] == v for k, v in expected.items()), "statistics mismatch")
    if not log["called"]:
        _require(not source.get("Usage") and not source.get("ToolCalls")
                 and stat["EstimatedCandidateCost"] is None, "unexpected pre-provider usage")
        return "0", False

    # stats omits skipped work entirely. Preserve any real calls as unresolved.
    estimate = stat["EstimatedCandidateCost"]
    if estimate is None or skip:
        return None, True
    _require(type(estimate) in (float, int) and Decimal(str(estimate)).is_finite()
             and estimate >= 0 and stat["CandidateCostCurrency"] == "USD", "invalid cost")
    rates = {k: Decimal(str(v)) for k, v in config["Pricing"].items() if k != "Currency"}
    i, o = rates["InputPerMillion"], rates["OutputPerMillion"]
    read, write, reasoning = (usage[k] or 0 for k in ("cache_read", "cache_write", "reasoning"))
    total_in, total_out = usage["total_input"], usage["total_output"]
    if total_in is None or total_out is None:
        return str(estimate), True
    amount = ((total_in - read - write) * i + (total_out - reasoning) * o
              + read * rates.get("CacheReadPerMillion", i)
              + write * rates.get("CacheWritePerMillion", i)
              + reasoning * rates.get("ReasoningPerMillion", o)) / 1_000_000
    _require(abs(Decimal(str(estimate)) - amount) <= max(Decimal("1e-12"), amount * Decimal("1e-12")),
             "statistics price mismatch")
    # With inclusive inputs the estimate already charges the full input rate for
    # unreported reads. Only a missing discount can safely leave the hold clear.
    unpriced_read = log["missing_cache_read"] and (
        usage["input_accounting"] != "cache_tokens_included" or rates.get("CacheReadPerMillion", i) > i
    )
    partial = log["gap"] or unpriced_read or usage["input"] is None or usage["output"] is None
    return format(amount, "f"), partial


def _category(kind, provider, error, stop, log):
    if kind in ("Passed", "Failed"):
        return "scored"
    if kind == "Skipped":
        return "skipped"
    if not log["called"] or error.get("FromValidation"):
        return "infrastructure"
    # The transient flag is advisory. In particular, schema failures can carry it.
    message = error.get("Message", "")
    if (error.get("ResponseParsing") or (stop or "").lower() in {
        "schema_enforcement_failed", "refusal", "max_tokens", "model_context_window_exceeded",
        "length", "content_filter", "max_output_tokens",
    } or "model response contained no actionable content" in message
            or "maximum conversation turns exceeded" in message
            or "maximum call limit" in message):
        return "limitation"

    # Parse transport headers and machine error codes only from the adapter error,
    # never by searching task prose, raw response content or the full log.
    prefix, brace, payload = message.partition("{")
    # Anthropic also returns 529 Overloaded, outside the generic status names.
    status = re.search(r'POST "[^"]+": ([45]\d\d)\b', prefix) or _PILOT["HTTP_ERROR"].search(prefix)
    http = int(status[1] or status[2]) if status else None
    codes = set()
    if brace:
        try:
            body = json.loads(brace + payload)
        except ValueError:
            body = {}
        if isinstance(body, dict):
            obj = body.get("error", body)
            if isinstance(obj, dict):
                codes = {str(obj.get(k, "")).lower() for k in ("code", "type", "status")}
    if http == 402 or codes.intersection({
        "enforced_spend_limit_reached", "insufficient_quota", "insufficient_balance",
        "billing_hard_limit_reached", "credit_balance_too_low", "quota_exceeded",
    }):
        return "billing"
    if codes.intersection({"context_length_exceeded", "context_window_exceeded"}):
        return "limitation"
    if http in (400, 401, 403, 404, 422) or codes.intersection({
        "model_not_found", "invalid_api_key", "unsupported_parameter", "permission_denied",
    }):
        return "permanent"
    # The scheduler checks world_status separately. A decided world can still
    # establish that this route needs a cooldown, but can never be replayed.
    if (error.get("Transient") is True and (
        http in (408, 429) or http is not None and http >= 500
        or (provider == "anthropic" and "overloaded_error" in codes and "200 OK" in prefix)
        or "failed to assemble streaming response" in prefix
    )):
        return "transient"
    return "unknown"


def _tool_evidence(source, log, audit):
    calls = source.get("ToolCalls", [])
    ran = Counter(c["Tool"] for c in calls if c.get("DurationNS") is not None)
    reported = {k: v["CallCount"] for k, v in source.get("ToolUsage", {}).items() if v["CallCount"]}
    _require(ran == reported, "executed tool counts differ")
    if audit:
        _require(0 <= audit["accepted_actions"] <= ran["nexus"], "too few recorded NEXUS calls")
    # Providers can reuse call IDs. Only associate unique IDs with log previews.
    ids = Counter((c["Tool"], c["CallID"]) for c in calls)
    evidence, replies = [], {}
    for index, call in enumerate(calls, 1):
        tool, cid, status = call["Tool"], call["CallID"], call["Status"]
        _require(tool in ("nexus", "calculator") and cid and status in (
            "success", "nonzero_exit", "empty_output", "timeout", "invalid_arguments",
            "infrastructure_error"), "unexpected tool or status")
        key = tool, cid
        args = log["inputs"].get(key, "") if ids[key] == 1 else ""
        output = log["outputs"].get(key, {}) if ids[key] == 1 else {}
        item = dict(kind="tool", tool=tool, index=index, turn=call["ConversationTurn"],
                    status=status, duration_ns=call.get("DurationNS"), exit_code=call.get("ExitCode"))
        if tool == "calculator":
            # Discard invalid free text, comments and long identifiers from worksheets.
            expression = re.fullmatch(r"map\[worksheet:map\[expression:([A-Za-z0-9_ +*/();=-]{1,4096})]]", args)
            if expression and not re.search(
                r"[A-Za-z_]\w{16}|[A-Za-z_]{7,}|NX-|sk-|key\s*=|secret\s*=|token\s*=",
                expression[1], re.I,
            ):
                item["calculator_input"] = expression[1]
            if output:
                item["calculator_error"] = "error" in output
                if re.fullmatch(r"-?\d+(?:/\d+)?", str(output.get("result"))):
                    item["calculator_result"] = output["result"]
        else:
            operation = re.search(r"\boperation:(manifest|observe|status|check|action|evidence)\b", args)
            action = re.search(r"\btype:(move|operate|finish|configure|wait|observe)\b", args)
            if operation:
                item["operation"] = operation[1]
            if action:
                item["action"] = action[1]
            if target := re.search(r"\btarget:(lab|core)\b", args):
                item["target"] = target[1]
            if machine := re.search(r"\bmachine:(firing-clock|orbit-lab|ring-lab|capture-lab)\b", args):
                item["machine"] = machine[1]
            if settings := re.search(r"\bsettings:\[(-?\d{1,10}(?: -?\d{1,10}){0,7})\]", args):
                item["settings"] = [int(v) for v in settings[1].split()]
            obs = output.get("observation") or {}
            if obs.get("room") in ("lab", "core"):
                item["room"] = obs["room"]
            if type(obs.get("turn")) is int:
                item["observation_turn"] = obs["turn"]
            if type(obs.get("actions_remaining")) is int:
                item["actions_remaining"] = obs["actions_remaining"]
            if "episode_id" in obs or "episode_id" in output:
                _require(obs.get("episode_id", output.get("episode_id")) == audit["episode_id"],
                         "tool reply from another episode")
            if "ok" in output:
                item.update(accepted=output["ok"] is True, duplicate=bool(output.get("duplicate")))
            state = obs.get("terminal_status")
            if state in ("active", "failed", "won"):
                item["terminal_status"] = state
                if (state != "active" and item.get("accepted") and not item.get("duplicate")
                        and output.get("current_turn") == obs.get("turn")):
                    position = obs.get("episode_id"), obs.get("turn"), state
                    replies[position] = cid if position not in replies else None
        evidence.append(item)
    metrics = {
        "tool_errors": sum(e["status"] != "success" for e in evidence),
        "calculator_errors": sum(bool(e.get("calculator_error")) for e in evidence),
        "terminal": PANEL["terminal_behavior"](replies, audit, source),
    }
    return metrics, evidence


def _measurements(audit, orbit, metrics, evidence):
    """Compare only measurements from the corresponding family of rival laws."""
    metrics.update({key: audit[key] for key in (
        "precision_first", "precision_recovered", "transfer", "forecast_correct", "reserve_card_read",
    )})
    recovery = PANEL["recovery_session"](audit)
    recovery.pop("episode_id")
    metrics.update(recovery=recovery, ring_leader_speeds=PANEL["ring_leader_speeds"](audit),
                   first_distinguishing_turn=None, first_distinguishing_visit=None)
    counts = {(1, 2), (2, 1), (2, 2), (3, 3)} if orbit else {(2, 2), (2, 3), (3, 2), (3, 3)}
    if orbit:
        metrics["orbit_pair"] = PANEL["orbit_pair_cell"](audit)
    events = []
    for reading in audit["experiments"]:
        distinguishing = (reading["instrument"] == "orbit-lab"
                          and tuple(reading["settings"][:2]) in counts)
        if distinguishing and metrics["first_distinguishing_turn"] is None:
            metrics.update(first_distinguishing_turn=reading["turn"],
                           first_distinguishing_visit=reading["visit"])
        events.append(dict(kind="experiment", measurement=reading["elapsed_ticks"],
                           distinguishing=distinguishing, **{k: reading[k] for k in (
                               "turn", "visit", "instrument", "settings", "preparation", "new_setting")}))
    for visit in audit["visits"]:
        events.append(dict(kind="visit", turn=visit["turn"], after_miss=visit["after_miss"]))
    for shot in audit["shots"]:
        events.append(dict(kind="shot", **{k: shot[k] for k in (
            "turn", "stage", "settings", "positive_arrival", "negative_arrival",
            "negative_launch_ticks", "negative_passage", "positive_captured",
            "negative_captured", "correct")}))
    evidence.extend(sorted(events, key=lambda event: event["turn"]))
    if audit["forecast"] is not None:
        evidence.append(dict(kind="handover", forecast=audit["forecast"]))


def read_attempt(directory: Path, matrix: dict, game: dict, evaluation_seed: str,
                 audits: dict, stats: list) -> dict:
    """Return a single sanitized ledger entry or reject inconsistent evidence."""
    try:
        return _read(directory, matrix, game, evaluation_seed, audits, stats)
    except (AttributeError, KeyError, TypeError, IndexError, ArithmeticError, OSError) as exc:
        raise ValueError("malformed or missing attempt evidence") from exc


def _read(directory, matrix, game, seed, audits, stats):
    control = game["condition"] == "control"
    preset = matrix["control"] if control else matrix["presets"][game["preset"]]
    row = _identity(directory, preset["provider_config"], game, seed)
    kind, details = row["Kind"], row["Details"]
    log = _trace(directory, row)
    audit = _world(matrix, game, log, audits)
    world = audit.get("world_status")
    error = details.get("Error", {})
    submitted = kind in ("Passed", "Failed") or error.get("FromValidation") is True
    source = details["Answer"] if submitted else error
    if kind != "Skipped":
        _require(log["request"] == row["DurationNS"] and log["error"] != submitted,
                 "execution outcome differs from log")

    score = None
    validator = None
    if kind in ("Passed", "Failed"):
        validation = details["Validation"]
        validator = "Mission not complete"
        if world == "won":
            validator = "Valid victory code" if kind == "Passed" else "Invalid victory code"
        # The custom validator finalizes unfinished games, which irreversibly
        # changes active to failed without consuming another player action.
        _require(log["called"] and not error and world in ("won", "failed")
                 and (world == "won" or kind == "Failed")
                 and validation.get("Method") == "custom" and validation["Title"] == validator,
                 "validator and verified outcome disagree")
        score = int(kind == "Passed")
    usage = _usage(source, log)
    cost, unknown = _account(row, usage, stats, source, log)
    metrics, evidence = _tool_evidence(source, log, audit)
    if audit:
        metrics.update({k: audit.get(k) for k in (
            "trace_replay_verified", "public_capture_complete", "game_metrics_verified",
            "public_responses_semantically_verified", "accepted_actions", "exchange_count")})
        if not control:
            _measurements(audit, game["condition"] == "orbit", metrics, evidence)
    reasons = error.get("Details", {}).get("Stop Reason") or []
    stop = reasons[-1] if isinstance(reasons, list) and reasons else log["stop"]
    if stop is not None and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", stop):
        stop = None
    category = _category(kind, row["Provider"], error, stop, log)
    if any(e.get("status") in ("timeout", "infrastructure_error") for e in evidence):
        category, score = "infrastructure", None
    return dict(kind=kind, trace=row["TraceID"], service=log["service"], world=world,
                score=score, category=category, retry_after_ns=log["retry"], cost=cost,
                cost_unknown=unknown, provider_called=log["called"], request_ns=log.get("request"),
                elapsed_ns=log["elapsed"], stop_reason=stop, validator=validator,
                receipt_accepted=score == 1, tool_count=len(source.get("ToolCalls", [])),
                usage=usage, metrics=metrics, evidence=evidence)

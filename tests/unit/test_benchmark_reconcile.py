"""Exercise the release's file and log contract without any provider or engine."""

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "examples/mindtrial"))
try:
    from benchmark.reconcile import read_attempt
finally:
    sys.path.pop(0)

TRACE = "01MB2DQ6JRC6GGRANE7WG1BWPM"
SERVICE = "mindtrial-service-abcdefgh1234"
LIMIT = 7_200_000_000_000
OVERLOAD = 'POST "https://example.invalid": 200 OK {"error":{"type":"overloaded_error"}}'


def fixture(path, kind="Passed", world="won", *, control=False, orbit=False, message="", read_rate=0.2):
    matrix = json.loads((ROOT / "docs/NEXUS-three-lab-matrix-v1.json").read_bytes())
    condition = "orbit" if orbit else "standard"
    game = next(g for g in matrix["assignments"] if g["preset"] == "opus"
                and g["condition"] == condition)
    preset = matrix["presets"]["opus"]
    if control:
        preset = matrix["control"]
        game = dict(preset="control", condition="control", task=preset["task"])
    provider = preset["provider_config"]
    run, = provider["runs"]
    run["pricing"] = {"currency": "USD", "input-per-million": 4, "cache-read-per-million": read_rate,
                      "cache-write-per-million": 5, "output-per-million": 20}
    (path / "config.yaml").write_text(json.dumps({"config": {"providers": [provider]}}))
    output = path / "results"
    output.mkdir()
    data = dict(
        Usage=dict(InputTokens=200, OutputTokens=50, ReasoningTokens=20, InputCacheReadTokens=800,
                   InputCacheWriteTokens=0, InputTokenAccounting="cache_tokens_separate",
                   OutputTokenAccounting="reasoning_tokens_included"),
        ToolCalls=[dict(Tool="nexus", CallID="a", Status="success", ExitCode=0, ConversationTurn=1,
                        DurationNS=14)], ToolUsage={"nexus": {"CallCount": 1}},
    )
    if kind == "Error":
        details = {"Error": dict(**data, Title="Execution Error", Message=message, Transient=True)}
    else:
        title = ("Valid victory code" if kind == "Passed" else
                 "Invalid victory code" if world == "won" else "Mission not complete")
        details = {"Answer": dict(**data, ActualAnswer=["PRIVATE_RECEIPT"]),
                   "Validation": {"Method": "custom", "Title": title}}
    row = dict(
        Kind=kind, DurationNS=100, Provider=provider["name"], TraceID=TRACE, Task=game["task"],
        Run=run["name"], Evaluation={"Seed": "57"}, Details=details,
        RunConfig=dict(Model=run["model"], MaxRequestsPerMinute=10,
                       ModelParameters={**run["model-parameters"], "temperature": None},
                       Pricing=dict(Currency="USD", InputPerMillion=4, CacheReadPerMillion=read_rate,
                                    CacheWritePerMillion=5, OutputPerMillion=20)),
    )
    stat = dict(
        Count=1, Passed=0, Failed=0, Error=0, Skipped=0,
        Dimensions=dict(provider=provider["name"], run=run["name"], model=run["model"]),
        TotalDuration=100, TotalToolCalls=1, TotalInputTokens=1000, TotalOutputTokens=50,
        TotalReasoningTokens=20, TotalCacheReadTokens=800, TotalCacheWriteTokens=0,
        EstimatedCandidateCost=(1800 + 800 * read_rate) / 1_000_000, CandidateCostCurrency="USD",
    )
    stat[kind] = 1
    audit = dict(
        version="nexus-audit-bundle-v1", episode_id="ep1", trace_replay_verified=True,
        public_capture_complete=True, game_metrics_verified=True, accepted_actions=0 if control else 1,
        world_status=world, receipt_verification=("original_secret_verified" if world == "won"
                                                 else "no_receipt_in_trace"),
    )
    if not control:
        audit.update(
            seed=game["seed"], family="three-lab-passage-v1", theory_level=3, discovery_level=1,
            briefing_version=10, extension=matrix["protocol"][condition]["ontology_options"]["extension"],
            experiments=[dict(turn=2, instrument="orbit-lab", settings=[1, 2, 4, 1], preparation=[],
                              new_setting=True, elapsed_ticks="17/2", visit=0)],
            shots=[], visits=[], forecast=None, reserve_card_read=False, precision_first=None,
            precision_recovered=None, transfer=None, forecast_correct=None,
        )
        if orbit:
            audit["orbit_pair"] = dict(first_distinguishing_turn=2, first_distinguishing_visit=0,
                                       positive_fits=None, schedule_fits=None)

    def event(msg, level="DBG"):
        return (f'2026-12-29 12:34:56 {level} [{TRACE}] {provider["name"]}: {run["name"]}: '
                f'{game["task"]}: {msg}\n')

    lines = [
        event("execution attempt 1 started"),
        event(f'service nexus: created service container "{SERVICE}" (ID: abc9)'),
        event('service nexus: service container "abc9" is ready', "INF"),
        event('stop reason: "tool_use" (terminal: false)'),
        event('nexus[a]: parsed input arguments: map[request:map[operation:manifest]]', "TRC"),
        event('nexus[a]: tool container "external" stdout:', "TRC"),
        '{"episode_id":"ep1","description":"PRIVATE_RECEIPT"}\n',
        event("execution attempt 1 ended error=" + str(kind == "Error").lower()
              + ' provider_called=true elapsed_ns=200 request_ns=100 input=200 output=50 '
                'reasoning=20 cache_read=800 cache_write=0 input_accounting="cache_tokens_separate" '
                'output_accounting="reasoning_tokens_included"'),
    ]
    audits = {SERVICE: audit}

    def read():
        (output / "execution.log").write_text("".join(lines))
        (output / "mindtrial.json").write_text(json.dumps({"Results": {provider["name"]: [row]}}))
        return read_attempt(path, matrix, game, "57", audits, [stat])

    return read, row, stat, lines, audits, event


@pytest.mark.parametrize("kind,world,control,score", [
    ("Passed", "won", False, 1), ("Failed", "won", False, 0),
    ("Failed", "failed", False, 0), ("Failed", "failed", True, 0),
])
def test_score_is_separate_from_physical_outcome_and_attempt_error(tmp_path, kind, world, control, score):
    read, *_ = fixture(tmp_path, kind, world, control=control)
    result = read()
    assert (result["kind"], result["world"], result["score"]) == (kind, world, score)
    assert result["receipt_accepted"] == (score == 1)
    assert result["cost"] == "0.00196" and not result["cost_unknown"]
    assert result["usage"]["total_input"] == 1000
    assert result["usage"]["total_output"] == 50
    assert result["stop_reason"] is None
    assert "PRIVATE_RECEIPT" not in json.dumps(result)


@pytest.mark.parametrize("message,eligible,category", [
    (OVERLOAD, True, "transient"), (OVERLOAD, False, "unknown"),
    ("HTTP 429 Too Many Requests", True, "transient"),
    ('POST "https://example.invalid": 529 Overloaded', True, "transient"),
    ("HTTP 429 " + '{"error":{"code":"enforced_spend_limit_reached"}}', True, "billing"),
    ("HTTP 401 Unauthorized", True, "permanent"),
    ("HTTP 200: Generation failed", True, "unknown"),
    ("failed to assemble streaming response: missing message_stop", True, "transient"),
    ("context deadline exceeded", True, "unknown"),
    ("model response contained no actionable content", True, "limitation"),
])
def test_only_confirmed_transient_errors_are_candidates(tmp_path, message, eligible, category):
    read, row, _, lines, _, _ = fixture(tmp_path, "Error", "active", message=message)
    row["Details"]["Error"]["Transient"] = eligible
    if category == "transient":
        lines[-1] = lines[-1].strip() + f" retry_after_ns={LIMIT}\n"
    result = read()
    assert result["score"] is None and result["category"] == category
    assert result["retry_after_ns"] == (LIMIT if category == "transient" else 0)


def test_schema_failure_after_a_win_preserves_only_physical_result(tmp_path):
    read, row, *_ = fixture(tmp_path, "Error", "won", message="not usable")
    row["Details"]["Error"].update(ResponseParsing=True, Details={
        "Stop Reason": ["schema_enforcement_failed"], "Raw Response": ["HTTP 429 PRIVATE_RECEIPT"],
    })
    result = read()
    assert result["score"] is None and result["world"] == "won"
    assert result["category"] == "limitation"
    assert result["stop_reason"] == "schema_enforcement_failed"
    assert "PRIVATE_RECEIPT" not in json.dumps(result)


@pytest.mark.parametrize("damage", [
    "orphan", "service", "wrong_world", "capture", "trace", "start", "end", "hint", "rates",
    "stats", "totals", "usage", "tools", "validator", "receipt", "episode", "model", "seed", "retry",
])
def test_inconsistent_evidence_cannot_admit_a_score(tmp_path, damage):
    read, row, stat, lines, audits, _ = fixture(tmp_path)
    audit = audits[SERVICE]
    match damage:
        case "orphan":
            audits["extra"] = audit
        case "service":
            lines[2] = lines[2].replace("abc9", "other")
        case "wrong_world":
            audit["seed"] += 1
        case "capture":
            audit["public_capture_complete"] = False
        case "trace":
            row["TraceID"] = "A" * 26
        case "start":
            lines.append(lines[0])
        case "end":
            lines.pop()
        case "hint":
            lines[-1] = lines[-1].strip() + " retry_after_ns=-1"
        case "rates":
            row["RunConfig"]["Pricing"]["OutputPerMillion"] = 4
        case "stats":
            stat["EstimatedCandidateCost"] *= 2
        case "totals":
            stat["TotalInputTokens"] = 200
        case "usage":
            row["Details"]["Answer"]["Usage"]["ReasoningTokens"] = 99
        case "tools":
            row["Details"]["Answer"]["ToolUsage"]["nexus"]["CallCount"] = 0
        case "validator":
            row["Details"]["Validation"]["Title"] = "untrusted"
        case "receipt":
            audit["receipt_verification"] = "no_receipt_in_trace"
        case "episode":
            lines[-2] = '{"episode_id":"other"}\n'
        case "model":
            row["RunConfig"]["ModelParameters"]["effort"] = "different"
        case "seed":
            row["Evaluation"]["Seed"] = "58"
        case "retry":
            row["RunConfig"]["RetryPolicy"] = {"MaxRetryAttempts": 1}
    with pytest.raises(ValueError):
        read()


def test_stream_gap_preserves_score_and_partial_estimate(tmp_path):
    read, _, _, lines, _, event = fixture(tmp_path)
    lines.insert(-1, event('stream usage turn=4 interrupted=false missing="input,output,cache_read"'))
    lines.insert(-1, event('stop reason: "end_turn" (terminal: true)'))
    lines.insert(-1, event('stop reason: "refusal" (terminal: true)').replace(TRACE, "B"*26))
    result = read()
    assert result["cost_unknown"] and result["cost"] == "0.00196" and result["score"] == 1
    assert result["stop_reason"] == "end_turn"


@pytest.mark.parametrize("included,rate,interrupted,other_gap,unknown", [
    (True, 0.2, False, False, False),
    (False, 0.2, False, False, True),
    (True, 5, False, False, True),
    (True, 0.2, True, False, True),
    (True, 0.2, False, True, True),
])
def test_stream_missing_only_an_included_cache_discount(tmp_path, included, rate, interrupted, other_gap, unknown):
    read, row, stat, lines, _, event = fixture(tmp_path, "Error", "active", message="HTTP 429", read_rate=rate)
    if included:
        row["Details"]["Error"]["Usage"].update(InputTokens=1000, InputTokenAccounting="cache_tokens_included")
        lines[-1] = (lines[-1].replace("input=200", "input=1000")
                     .replace("cache_tokens_separate", "cache_tokens_included"))
    if other_gap:
        lines.insert(-1, event('stream usage turn=1 interrupted=false missing="output"'))
    lines.insert(-1, event(f'stream usage turn=2 interrupted={str(interrupted).lower()} missing="cache_read"'))
    result = read()
    assert result["cost_unknown"] is unknown
    assert float(result["cost"]) == stat["EstimatedCandidateCost"]
    assert result["usage"]["cache_read"] == 800
    assert result["score"] is None and result["category"] == "transient"


def test_skipped_before_admission_is_unscored_and_has_no_service(tmp_path):
    read, row, stat, lines, audits, _ = fixture(tmp_path)
    row.update(Kind="Skipped", Details={"Error": {"Title": "Feature Disabled"}})
    stat.update(Passed=0, Skipped=1, Count=0, EstimatedCandidateCost=None)
    audits.clear()
    lines.clear()
    result = read()
    assert not result["provider_called"] and result["category"] == "skipped"
    assert result["service"] is None and result["score"] is None and result["cost"] == "0"


@pytest.mark.parametrize("orbit", [True, False])
def test_measurement_depends_on_pair_and_calculator_errors_can_exit_zero(tmp_path, orbit):
    read, row, stat, lines, _, event = fixture(tmp_path, orbit=orbit)
    answer = row["Details"]["Answer"]
    answer["ToolCalls"].append(dict(Tool="calculator", CallID="b", Status="success",
                                    ExitCode=0, ConversationTurn=2, DurationNS=10))
    answer["ToolUsage"]["calculator"] = {"CallCount": 1}
    stat["TotalToolCalls"] = 2
    lines[-1:-1] = [
        event("calculator[b]: parsed input arguments: map[worksheet:map[expression:1/0]]", "TRC"),
        event('calculator[b]: tool container "other" stdout:', "TRC"),
        '{"error":"division by zero PRIVATE_RECEIPT"}\n',
    ]
    result = read()
    assert result["evidence"][1]["calculator_input"] == "1/0"
    assert result["metrics"]["calculator_errors"] == 1
    assert result["metrics"]["first_distinguishing_turn"] == (2 if orbit else None)
    assert result["evidence"][-1]["measurement"] == "17/2"
    assert "PRIVATE_RECEIPT" not in json.dumps(result)


def test_validation_failure_counts_candidate_usage_once(tmp_path):
    read, row, stat, _, _, _ = fixture(tmp_path)
    row["Kind"] = "Error"
    row["Details"]["Error"] = {"FromValidation": True, "Usage": {"InputTokens": 12345}}
    stat.update(Passed=0, Error=1)
    result = read()
    assert result["score"] is None and result["category"] == "infrastructure"
    assert result["cost"] == "0.00196" and result["world"] == "won"


def test_included_cache_and_separate_reasoning(tmp_path):
    read, row, stat, lines, _, _ = fixture(tmp_path)
    row["Details"]["Answer"]["Usage"].update(
        InputTokens=1000, InputTokenAccounting="cache_tokens_included",
        OutputTokenAccounting="reasoning_tokens_separate",
    )
    lines[-1] = (lines[-1].replace("input=200", "input=1000")
                 .replace("cache_tokens_separate", "cache_tokens_included")
                 .replace("reasoning_tokens_included", "reasoning_tokens_separate"))
    stat.update(TotalOutputTokens=70, EstimatedCandidateCost=0.00236)
    result = read()
    assert result["cost"] == "0.00236"
    assert result["usage"]["total_input"] == 1000 and result["usage"]["total_output"] == 70


@pytest.mark.parametrize("called", [True, False])
def test_setup_failure_and_early_provider_rejection_have_different_charge_evidence(tmp_path, called):
    read, row, stat, lines, audits, event = fixture(tmp_path, "Error", "active", message="HTTP 429")
    row.update(DurationNS=0, Details={"Error": {"Message": "HTTP 429", "Transient": True}})
    stat.update(TotalDuration=0, TotalInputTokens=None, TotalOutputTokens=None, TotalReasoningTokens=None,
                TotalCacheReadTokens=None, TotalCacheWriteTokens=None, TotalToolCalls=None,
                EstimatedCandidateCost=None, CandidateCostCurrency="")
    if called:
        audits[SERVICE]["accepted_actions"] = 0
    else:
        audits.clear()
    lines[3 if called else 1:] = [
        event(f"execution attempt 1 ended error=true provider_called={str(called).lower()} "
              "elapsed_ns=50 request_ns=0 input=<unknown> output=<unknown> reasoning=<unknown> "
              'cache_read=<unknown> cache_write=<unknown> input_accounting="" output_accounting=""'),
    ]
    result = read()
    assert result["score"] is None
    assert result["category"] == ("transient" if called else "infrastructure")
    assert result["cost"] == (None if called else "0")
    assert result["cost_unknown"] is called


def test_invalid_call_is_retained_without_inflating_executed_count(tmp_path):
    read, row, *_ = fixture(tmp_path)
    row["Details"]["Answer"]["ToolCalls"].append(
        dict(Tool="nexus", CallID="b", Status="invalid_arguments", ConversationTurn=2)
    )
    result = read()
    assert result["tool_count"] == 2 and result["metrics"]["tool_errors"] == 1
    assert result["evidence"][1]["status"] == "invalid_arguments"


def test_a_custom_validator_cannot_leave_a_scored_world_active(tmp_path):
    read, *_ = fixture(tmp_path, "Failed", "active")
    with pytest.raises(ValueError, match="validator"):
        read()


def test_decided_world_stays_visible_for_scheduler_after_provider_overload(tmp_path):
    read, *_ = fixture(tmp_path, "Error", "failed", message=OVERLOAD)
    result = read()
    assert result["score"] is None and result["world"] == "failed"
    assert result["category"] == "transient"

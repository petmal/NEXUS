"""Pure scheduling decisions. Only a coordinator holding the ledger lock can spend."""

from collections import Counter
import math
import secrets

from .ledger import ACTIVE, CLOSED, budget, forecast, games, last, money, unresolved, wallet
from .render import CONTROL

OPENING = ("helium", "haiku", "hy")


def _opening_fits(state, funds, scope):
    """Keep the full forecast visible, but fund only the approved opening slots."""
    row = funds["wallets"]["openrouter"]
    prices = forecast(state)
    remaining = sum(prices[slot] for slot in scope
                    if state["slots"][slot]["state"] not in CLOSED | ACTIVE)
    return (not row["unknown"] and
            money(row["spent"]) + money(row["reserved"]) + remaining <= money(row["limit"]))


def candidates(state, now):
    """Only the first unfinished slot per preset is eligible, including across stages."""
    matrix = state["matrix"]
    funds = budget(state)
    if funds["totals"]["state"] == "HOLD" or "all" in state["holds"]:
        return []
    slots = state["slots"]
    scope = state["manifest"].get("opening_slots")
    if scope is not None and (slots["control"]["state"] != "scored"
                              or not _opening_fits(state, funds, scope)):
        return []
    if slots["control"]["state"] != "scored":
        account = wallet(matrix, CONTROL)
        if slots["control"]["state"] == "pending" and all(
                row["state"] != "HOLD" for row in funds["wallets"].values()):
            return [CONTROL] if account not in state["holds"] else []
        return []
    if slots["control"]["score"] != 1:
        return []

    index = games(state)
    active = [index[k] for k, v in slots.items() if v["state"] in ACTIVE]
    if len(active) >= state["manifest"]["workers"]:
        return []
    busy = {wallet(matrix, g) for g in active}
    seen, eligible = set(), []
    counts = Counter()
    completion = state["manifest"].get("completion")
    for g in matrix["assignments"]:
        if completion and g["slot"] not in completion["slots"]:
            continue
        if scope is not None and g["slot"] not in scope:
            continue
        p = g["preset"]
        w = wallet(matrix, g)
        row = slots[g["slot"]]
        if row["state"] in CLOSED:
            continue
        counts[w] += 1
        if p in seen:
            continue
        seen.add(p)
        if (w in busy or w in state["holds"] or p in state["holds"]
                or (scope is None and funds["wallets"][w]["state"] == "HOLD")
                or state["cooldown"].get(w, 0) > now or state["cooldown"].get(p, 0) > now
                or state["outages"].get(w, {}).get("until", 0) > now
                or (row["deadline"] or 0) > now or row["state"] not in ("waiting", "pending")):
            continue
        eligible.append(g)

    if not eligible:
        return []
    stage = min(g["stage"] for g in eligible + active)
    eligible = [g for g in eligible if g["stage"] == stage]
    recent = {wallet(matrix, index[a["slot"]]): i for i, a in enumerate(state["attempts"])
              if a["slot"] != "control"}

    def priority(g):
        w = wallet(matrix, g)
        first = g["preset"] in OPENING and w not in recent
        return (not first, g["position"] != 2, w in recent, -counts[w], recent.get(w, -1))

    return sorted(eligible, key=priority)


def _start_limit(state, slot):
    if slot == "control":
        return 1
    # Restart retry numbering for the corrected configuration. Its predecessor
    # still consumed one of the study's three paid starts for this slot.
    replaced = slot in state["manifest"].get("glm_revision", {}).get("slots", ())
    return state["matrix"]["execution"]["max_paid_starts_per_slot"] - int(replaced)


def reserve(state, game, now):
    slot = game["slot"]
    if game not in candidates(state, now):
        raise ValueError("ineligible dispatch")
    prev = last(state, slot)
    starts = 1 if not prev else prev["number"] + 1
    paid_number = 1 + sum(v["slot"] == slot and not v.get("unpaid") and not v.get("superseded")
                          for v in state["attempts"])
    if paid_number > _start_limit(state, slot):
        raise ValueError("start limit reached")
    attempt = dict(slot=slot, number=starts, paid_number=paid_number, state="reserved", reserved=str(forecast(state)[slot]),
                   started=now, ended=None, result={})
    state["slots"][slot].update(state="reserved", reason="", deadline=None)
    state["attempts"].append(attempt)
    return attempt


def quarantine(state, attempt, now, reason="integrity"):
    attempt.update(state="quarantined", ended=now)
    state["slots"][attempt["slot"]].update(state="quarantined", reason=reason,
                                           score=None, selected=None)
    state["holds"]["all"] = reason


def schedule_retry(state, a, now, *, jitter=None, until=0):
    """Keep the paid start and schedule a fresh history only for an undecided game."""
    policy = state["matrix"]["execution"]
    if a["result"].get("world") == "active" and a["paid_number"] < _start_limit(state, a["slot"]):
        jitter = secrets.randbelow(policy["jitter_seconds"][1] + 1) if jitter is None else jitter
        deadline = max(now + policy["retry_wait_seconds"][a["paid_number"] - 1] + jitter, until)
        a.update(jitter=jitter, deadline=deadline)
        state["slots"][a["slot"]].update(state="waiting", deadline=deadline)


def finish(state, a, result, now, jitter=None):
    """Preserve the physical outcome, score and costs independently of retry policy."""
    index = games(state)
    slot = a["slot"]
    row = state["slots"][slot]
    g = index[slot]
    w, p = wallet(state["matrix"], g), g["preset"]
    category, score = result["category"], result["score"]
    if a["state"] not in ACTIVE | {"quarantined"}:
        raise ValueError("attempt already reconciled")
    for old in state["attempts"]:
        if old is not a and any(result.get(k) and result[k] == old["result"].get(k)
                                for k in ("trace", "service")):
            raise ValueError("duplicate trace or service")
    a.update(result=result, ended=now, state="finished")
    row.update(reason=category, deadline=None)
    a["unpaid"] = (result.get("provider_called") is False and result.get("world") is None
                   and category == "infrastructure" and not unresolved(a)
                   and money(result["cost"]) == 0)
    if slot == "control":
        ok = (score == 1 and result["kind"] == "Passed" and result.get("receipt_accepted")
              and result["world"] == "won" and result.get("tool_count", 0) > 0
              and not unresolved(a))
        if not ok:
            row.update(state="held", reason="control_failed")
            state["holds"]["all"] = "control_failed"
        else:
            row.update(state="scored", score=1, selected=a["number"])
        return
    if score is not None:
        row.update(state="scored", score=score, selected=a["number"])
        if result.get("tool_count") == 0:
            state["holds"][p] = "zero_calls"
        return

    row["state"] = "unscored"
    if category in {"infrastructure", "skipped"}:
        row["state"] = "held"
        state["holds"]["all" if category == "infrastructure" else p] = category
    elif category in {"permanent", "billing"}:
        state["holds"][w if category == "billing" else p] = category
    elif category == "unknown":
        if result.get("world") not in {"won", "failed"}:
            row["state"] = "held"
            state["holds"][p] = category
    elif category == "transient":
        policy = state["matrix"]["execution"]
        recent = [v for v in state["attempts"] if v["state"] == "finished"
                  and wallet(state["matrix"], index[v["slot"]]) == w][-5:]
        repeated = sum(v["result"].get("category") == "transient" for v in recent) >= 2
        waits = policy["retry_wait_seconds"]
        hint = math.ceil(result.get("retry_after_ns", 0) / 1_000_000_000)
        cooldown = max(hint, waits[1 if repeated or a["paid_number"] > 1 else 0])
        scope = w if repeated or w != "openrouter" else p
        state["cooldown"][scope] = max(now + cooldown, state["cooldown"].get(scope, 0))
        schedule_retry(state, a, now, jitter=jitter,
                       until=max(state["cooldown"][scope], state["cooldown"].get(w, 0)))
    elif category == "limitation":
        recent = [v["result"] for v in state["attempts"] if v["state"] == "finished"
                  and index[v["slot"]]["preset"] == p][-5:]
        same = [r.get("category") == category and r.get("stop_reason") == result.get("stop_reason")
                for r in recent]
        if sum(same) >= 3 or (len(same) >= 2 and all(same[-2:])
                              and all(not r.get("tool_count") for r in recent[-2:])):
            state["holds"][p] = "repeated_limitation"
    else:
        raise ValueError("invalid error classification")

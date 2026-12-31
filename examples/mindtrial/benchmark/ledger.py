"""Durable single-coordinator ledger and fee reservations. All amounts are USD."""

from collections import Counter, defaultdict
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from statistics import median
import tempfile
import time

from .render import CONTROL

CLOSED = {"scored", "unscored"}
ACTIVE = {"reserved", "running", "verifying"}
ZERO = Decimal(0)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def save(path, obj):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(canonical(obj) + b"\n")
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextmanager
def writer(root):
    """The lock covers verification, launches and publication, including between commits."""
    with (root / "coordinator.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("another coordinator owns this run") from None
        with sqlite3.connect(root / "ledger.db") as db:
            db.executescript("""
                PRAGMA synchronous=FULL;
                CREATE TABLE IF NOT EXISTS current(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT);
                CREATE TABLE IF NOT EXISTS events(revision INTEGER PRIMARY KEY, utc REAL,
                                                  event TEXT, slot TEXT, reason TEXT);
            """)
            yield db
        db.close()


def load(db):
    row = db.execute("SELECT body FROM current").fetchone()
    return json.loads(row[0]) if row else None


def commit(db, state, event, slot=""):
    state["revision"] += 1
    state["updated"] = time.time()
    reason = state["slots"].get(slot, {}).get("reason")
    with db:
        db.execute("INSERT INTO events VALUES (?,?,?,?,?)",
                   (state["revision"], state["updated"], event, slot, reason))
        db.execute("INSERT OR REPLACE INTO current VALUES (1,?)", (canonical(state),))


def money(value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("invalid dollar amount") from None
    if not amount.is_finite() or not 0 <= amount <= 1_000_000:
        raise ValueError("invalid dollar amount")
    return amount


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate wallet name")
    return result


def limits(matrix, path=None):
    # Operator allocations never enter the repository or provider config.
    wallets = matrix["budget"]["wallets"]
    values = {k: v["planning_cap_usd"] for k, v in wallets.items()}
    if path is not None:
        supplied = json.loads(Path(path).read_bytes(), parse_float=Decimal, object_pairs_hook=_unique)
        if not isinstance(supplied, dict) or supplied.keys() != values.keys():
            raise ValueError("limits file must contain exactly the nine wallet names")
        values = supplied
    return {k: str(money(v)) for k, v in values.items()}


def new_state(matrix, manifest, run_id):
    slots = {item["slot"]: {"state": "pending", "score": None, "selected": None,
                            "reason": "", "deadline": None}
             for item in [CONTROL, *matrix["assignments"]]}
    return dict(run_id=run_id, manifest=manifest, matrix=matrix, revision=0, slots=slots,
                attempts=[], holds={}, cooldown={}, outages={}, published={}, last_zip=None)


def wallet(matrix, game):
    return (matrix["control"] if game == CONTROL else matrix["presets"][game["preset"]])["wallet"]


def baseline(matrix, game):
    if game == CONTROL:
        return money(matrix["control"]["allowance_usd"])
    costs = matrix["presets"][game["preset"]]["planning_costs"]
    return money(costs[game["condition"]]["baseline_usd"])


def games(state):
    return {g["slot"]: g for g in [CONTROL, *state["matrix"]["assignments"]]}


def last(state, slot):
    return next((a for a in reversed(state["attempts"]) if a["slot"] == slot), None)


def _charge(a):
    result = a["result"]
    return money(a.get("settled", result.get("cost") or 0))


def unresolved(a):
    return a["state"] not in ACTIVE and "settled" not in a and (
        a["result"].get("cost") is None or a["result"].get("cost_unknown", False))


def forecast(state):
    """Price a remaining start once. Preserve its frozen allocation even after cheap games."""
    matrix, index = state["matrix"], games(state)
    history = defaultdict(list)
    peak = Counter()
    completion = state["manifest"].get("completion")
    for a in state["attempts"]:
        g = index[a["slot"]]
        if (completion and a["state"] == "finished" and not unresolved(a)
                and not a.get("superseded") and g != CONTROL):
            # Expensive terminal limitations consume credit even without a score.
            peak[g["preset"]] = max(peak[g["preset"]], _charge(a))
        if (a["state"] == "finished" and not a.get("superseded") and a["result"].get("score") is not None
                and not unresolved(a) and g != CONTROL):
            history[g["preset"], g["condition"]].append(_charge(a))
    prices = {}
    for slot, g in index.items():
        samples = history[g["preset"], g["condition"]]
        floor = peak[g["preset"]] if completion and slot in completion["slots"] else ZERO
        prices[slot] = max(baseline(matrix, g), median(samples) if len(samples) >= 2 else ZERO, floor)
    return prices


def budget(state):
    matrix, index, prices = state["matrix"], games(state), forecast(state)
    limits_ = state["manifest"]["limits"]
    names = {k: wallet(matrix, g) for k, g in index.items()}
    rows = {w: Counter() for w in limits_}
    for a in state["attempts"]:
        slot = a["slot"]
        row = rows[names[slot]]
        if a["state"] in ACTIVE:
            row["reserved"] += money(a["reserved"])
            continue
        charge = _charge(a)
        row["spent"] += charge
        if unresolved(a):
            # A partial numeric estimate is not an upper bound on a missing debit.
            row["unknown"] += 1
            row["reserved"] += max(ZERO, money(a["reserved"]) - charge)
        if slot == "control":
            row["control"] += charge
        elif a.get("paid_number", a["number"]) > 1:
            row["retries"] += charge
        if charge > baseline(matrix, index[slot]) * 2:
            row["watch"] = 1
        if state["slots"][slot]["state"] in CLOSED and slot != "control":
            row["closed_spend"] += charge

    for slot, g in index.items():
        row = rows[names[slot]]
        status = state["slots"][slot]["state"]
        if g != CONTROL:
            row["baseline"] += baseline(matrix, g)
            if status in CLOSED:
                row["closed_baseline"] += baseline(matrix, g)
        if status not in CLOSED | ACTIVE | {"quarantined"}:
            row["future"] += prices[slot]
    for w, row in rows.items():
        row["limit"] = money(limits_[w])
    total = Counter()
    for row in rows.values():
        total.update(row)
    total["limit"] = min(total["limit"], money(matrix["budget"]["totals"]["planning_cap_usd"]))

    def summary(row):
        row["forecast"] = row["spent"] + row["reserved"] + row["future"]
        row["headroom"] = row["limit"] - row["forecast"]
        status = "ON TRACK"
        if row["headroom"] < 0 or row["unknown"]:
            status = "HOLD"
        elif (row["watch"] or row["forecast"] > row["limit"] * Decimal(".9")
              or row["closed_spend"] > row["closed_baseline"]):
            status = "WATCH"
        fields = ("baseline", "spent", "reserved", "forecast", "limit", "headroom",
                  "control", "retries", "closed_spend", "closed_baseline")
        return {**{k: str(row[k]) for k in fields}, "unknown": row["unknown"], "state": status}

    wallets = {w: summary(row) for w, row in rows.items()}
    totals = summary(total)
    # One unpriced exposure has no defensible global upper bound.
    return {"wallets": wallets, "totals": totals}

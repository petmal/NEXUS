"""Best-effort read-only service health. Unknown is different from a reported outage."""

from datetime import datetime
import json
import ssl
import socket
import urllib.request

FEEDS = {
    "openai": ("status.openai.com", ("responses", "responses api", "api - responses")),
    "anthropic": ("status.claude.com", ("claude api", "claude api (api.anthropic.com)", "api.anthropic.com")),
    "mistralai": ("status.mistral.ai", ("completion api", "chat completions", "chat completion api")),
}


def status(wallet, now):
    if wallet not in FEEDS:
        return "unknown"
    host, names = FEEDS[wallet]
    try:
        with urllib.request.urlopen(f"https://{host}/api/v2/summary.json", timeout=4) as stream:
            raw = stream.read(1_000_001)
        if len(raw) > 1_000_000:
            return "unknown"
        data = json.loads(raw)
        updated = datetime.fromisoformat(data["page"]["updated_at"]).timestamp()
        if abs(now - updated) > 86400:
            return "unknown"
        states = {c["status"] for c in data["components"] if c["name"].lower() in names}
        if states.intersection({"major_outage", "partial_outage", "under_maintenance"}):
            return "outage"
        if "degraded_performance" in states:
            return "degraded"
        return "ok" if states == {"operational"} else "unknown"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return "unknown"


def ready(state, wallet, now):
    if wallet not in FEEDS:
        return True
    record = state["outages"].get(wallet, {})
    if record.get("until", 0) > now:
        return False
    if now - record.get("at", -301) < 300:
        return True
    result = status(wallet, now)
    current = dict(at=now, status=result)
    state["outages"][wallet] = current
    if result == "outage" or (result == "unknown" and "since" in record):
        current["since"] = record.get("since", now)
        current["until"] = now + (1800 if "since" in record else 900)
        if now - current["since"] >= 10800:
            state["holds"][wallet] = "outage"
        return False
    return True


def connected():
    try:
        for host in ("api.openai.com", "api.anthropic.com"):
            with socket.create_connection((host, 443), timeout=5) as raw:
                with ssl.create_default_context().wrap_socket(raw, server_hostname=host):
                    pass
    except OSError:
        return False
    return True


def record_transport(state, wallet, now):
    errors = state.setdefault("transport", {})
    errors[wallet] = now
    if sum(now - stamp < 300 for stamp in errors.values()) > 1:
        state["connectivity"] = {"checks": 0, "until": now}


def online(state, now):
    check = state.get("connectivity")
    if not check:
        return True
    if check["until"] <= now:
        check["checks"] = check["checks"] + 1 if connected() else 0
        check["until"] = now + 300
        if check["checks"] >= 2:
            del state["connectivity"]
            state["serial_trial"] = True
            return True
    return False

"""Operator-side schedule and matched comparison for the two-lab cassette pilot (stdlib only)."""

from collections import Counter
from hashlib import sha256
import json

VERSION = "coupled-cassette-pilot-v1"
OPUS_SCREEN = "coupled-cassette-opus-screen-v1"
STAGE = "coupled-cassette"
CONDITIONS = ("easy", "medium", "hard")
SERVICE_HELP = """Play one persistent NEXUS session. Begin with the manifest, observe the facility, and read its listed records. The facility record explains the job and the controls record defines each instrument setting. Every call takes one outer request object.

{"request":{"operation":"manifest"}}
{"request":{"operation":"observe"}}
{"request":{"operation":"evidence","filename":"facility.txt"}}

Use an action request to configure or operate a machine. Use the machine name and numeric settings specified in the controls. Operating a machine uses the carried logbook. The manifest gives the action syntax. The calculator is available separately for exact arithmetic. After firing, call finish. On success, return the actual victory_code."""


def expand(matrix, recipe):
    profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
    jobs = matrix["jobs"]
    rows = []
    for block in range(len(CONDITIONS)):
        for slot in range(2 * len(jobs)):
            j = (slot + block) % len(jobs)
            job = jobs[j]
            force = (slot // len(jobs) + j) % 2
            condition = CONDITIONS[(j + force + block) % len(CONDITIONS)]
            seed = job["seed_pair"][force]
            identity = sha256(f"{VERSION}/{seed}/{condition}".encode()).hexdigest()[:12]
            rows.append(
                {
                    "id": "CC-" + identity,
                    "family": matrix["family"],
                    "stage": STAGE,
                    "briefing_version": matrix["briefing_version"],
                    "repeat": 1,
                    "block": block + 1,
                    "condition": condition,
                    "theory": CONDITIONS.index(condition) + 1,
                    "catalogue_index": job["catalogue_index"],
                    "negative_speed": job["negative_speed"],
                    "seed": seed,
                    "force": force,
                }
            )
    return {**matrix, "models": {"haiku": profiles["haiku"]}, "rows": rows}


def select_opus_screen(parent, selection):
    """Replay the selected Hard jobs with only the Anthropic model ID changed."""
    by_id = {r["id"]: r for r in parent["rows"]}
    ids = selection["task_ids"]
    if parent["version"] != VERSION or len(ids) != 3 or len(set(ids)) != 3:
        raise ValueError("the Opus screen requires three distinct cassette pilot jobs")
    rows = [by_id[task_id] for task_id in ids]
    if any(r["condition"] != "hard" or r["theory"] != 3 for r in rows):
        raise ValueError("the Opus screen requires original Hard jobs")
    profile = {**parent["models"]["haiku"], "model": selection["model"]}
    return {
        "version": VERSION,
        "family": parent["family"],
        "models": {"opus": profile},
        "default_models": ["opus"],
        "rows": [{**r, "screen": OPUS_SCREEN} for r in rows],
    }


def summary(rows):
    rows = list(rows)
    targeted = bool(rows) and all(r.get("screen") == OPUS_SCREEN for r in rows)
    arms = {}
    for condition in (("hard",) if targeted else CONDITIONS):
        selected = [r for r in rows if r["condition"] == condition]
        completed = [r for r in selected if r["harness"] in ("Passed", "Failed") and r["attempts"]]
        attempts = [r["attempts"][-1] for r in completed]
        shots = [a["first_commit"] for a in attempts if a["first_commit"]]
        pairs = {}
        for row in selected:
            pair = pairs.setdefault(row["catalogue_index"], {})
            if row["force"] in pair:
                raise ValueError("duplicate force in cassette pair")
            pair[row["force"]] = row
        matched = Counter()
        for pair in pairs.values():
            if len(pair) != 2 or not all(r in completed for r in pair.values()):
                matched["incomplete"] += 1
            else:
                won = sum(r["receipt_accepted"] for r in pair.values())
                matched[("neither", "one", "both")[won]] += 1
        stats = {
            "scheduled": len(selected),
            "completed": len(completed),
            "harness": dict(Counter(r["harness"] for r in selected)),
            "handoffs": sum(a["handoff"] is not None for a in attempts),
            "shots": len(shots),
            "positive_captures": sum(s["positive_captured"] for s in shots),
            "negative_pickups_reached": sum(s["negative_captured"] is not None for s in shots),
            "both_captures": sum(s["correct"] for s in shots),
            "verified_receipts": sum(
                a["world_status"] == "won"
                and a["receipt_verification"] == "original_secret_verified"
                for a in attempts
            ),
            "accepted_receipts": sum(r["receipt_accepted"] for r in completed),
            "paired_accepted_receipts": dict(matched),
            "shot_evidence": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "sessions_measuring_both_labs": sum(
                {e["instrument"] for e in a["experiments"]} == {"ring-lab", "orbit-lab"}
                for a in attempts
            ),
            "sessions_measuring_mixed_packet_counts": sum(
                any(e["mixed_packet_counts"] for e in a["experiments"]) for a in attempts
            ),
        }
        for key in ("output_tokens", "reasoning_tokens", "calculator_calls"):
            values = [r[key] for r in selected if r.get(key) is not None]
            stats[key] = {"reported_rows": len(values), "total": sum(values) if values else None}
        if targeted:
            del stats["paired_accepted_receipts"]  # Each setup contributes only one force.
        arms[condition] = stats
    return {"version": OPUS_SCREEN if targeted else VERSION, "arms": arms}

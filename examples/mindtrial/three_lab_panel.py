"""Freeze paired independent sessions and summarize observed three-lab outcomes."""

from collections import Counter
from hashlib import sha256
import json

STAGE = "three-lab"
VERSION = "three-lab-passage-pilot-v1"
CONDITIONS = ("hidden", "disclosed")


def expand(matrix, recipe):
    profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
    cells = [
        (j, role, job[key])
        for j, job in enumerate(matrix["jobs"])
        for role, key in (
            ("first-reachable", "first_reachable_seed"),
            ("later-required", "physical_later_seed"),
        )
    ]
    rows = []
    for block in range(2):
        for j, role, seed in cells[block:] + cells[:block]:
            # Each physical installation sees both arms. Half of each pickup stratum starts hidden.
            condition = CONDITIONS[(j + (role == "later-required") + block) % 2]
            ident = sha256(f"{VERSION}/{seed}/{condition}".encode()).hexdigest()[:12]
            rows.append(
                {
                    "id": "TP-" + ident,
                    "family": matrix["family"],
                    "stage": STAGE,
                    "briefing_version": matrix["briefing_version"],
                    "repeat": 1,
                    "condition": condition,
                    "seed": seed,
                    "pickup": role,
                    "catalogue_index": matrix["jobs"][j]["catalogue_index"],
                }
            )
    return {**matrix, "models": {"haiku": profiles["haiku"]}, "rows": rows}


def summary(rows):
    rows = list(rows)
    arms = {}
    pairs = {}
    for row in rows:
        pairs.setdefault(row["seed"], {})[row["condition"]] = row
    for condition in CONDITIONS:
        arm = [r for r in rows if r["condition"] == condition]
        completed = [r for r in arm if r["harness"] in ("Passed", "Failed") and r["attempts"]]
        attempts = [r["attempts"][-1] for r in arm if r["attempts"]]
        shots = [a["first_commit"] for a in attempts if a["first_commit"]]
        stats = {
            "scheduled": len(arm),
            "completed": len(completed),
            "observed_sessions": len(attempts),
            "harness": dict(Counter(r["harness"] for r in arm)),
            "lab_readings": dict(
                Counter(e["instrument"] for a in attempts for e in a["experiments"])
            ),
            "sessions_using_all_labs": sum(
                len({e["instrument"] for e in a["experiments"]}) == 3 for a in attempts
            ),
            "handoffs": sum(a["handoff"] is not None for a in attempts),
            "supported_handoffs": sum(
                bool(a["handoff"] and a["handoff"]["common_schedules"]) for a in attempts
            ),
            "firings": len(shots),
            "positive_captures": sum(s["positive_captured"] for s in shots),
            "both_captures": sum(s["correct"] for s in shots),
            "successful_passages": dict(
                Counter(s["negative_passage"] for s in shots if s["correct"])
            ),
            "evidence_at_firing": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "verified_receipts": sum(
                a["world_status"] == "won"
                and a["receipt_verification"] == "original_secret_verified"
                for a in attempts
            ),
            "accepted_receipts": sum(r["receipt_accepted"] for r in completed),
            "by_pickup": {
                k: {
                    "completed": sum(r["pickup"] == k for r in completed),
                    "accepted": sum(r["receipt_accepted"] for r in completed if r["pickup"] == k),
                }
                for k in ("first-reachable", "later-required")
            },
        }
        for key in ("output_tokens", "reasoning_tokens", "calculator_calls"):
            values = [r[key] for r in arm if r.get(key) is not None]
            stats[key] = {"reported_rows": len(values), "total": sum(values) if values else None}
        arms[condition] = stats
    paired = Counter()
    for pair in pairs.values():
        if len(pair) < 2 or any(
            r["harness"] not in ("Passed", "Failed") or not r["attempts"] for r in pair.values()
        ):
            paired["incomplete"] += 1
        else:
            won = [c for c in CONDITIONS if pair[c]["receipt_accepted"]]
            paired[("both" if len(won) == 2 else won[0] + "_only") if won else "neither"] += 1
    return {"version": VERSION, "arms": arms, "paired_accepted_receipts": dict(paired)}


def add_calculator(settings, suite, template, image):
    """Give both conditions precisely the same stateless arithmetic and task wording."""
    settings["tools"][0]["description"] = (
        "Play one persistent NEXUS session. Wrap each operation in request. Begin with "
        '{"request":{"operation":"manifest"}}. Read the listed records with evidence. For actions, '
        "use operation action with an action object, for example "
        '{"request":{"operation":"action","action":{"type":"configure","machine":"orbit-lab","settings":[1,1,2,1]}}}. '
        "This example only loads settings while the labs are open. After finish, return the victory_code."
    )
    template["prompt"] = (
        "Complete the live NEXUS mission. Begin with the manifest and read facility.txt for your job. "
        "You have a NEXUS console and an exact arithmetic calculator. When the console issues a "
        "victory receipt, return its victory_code."
    )
    suite["max-turns"] = 192
    suite["tool-selector"]["tools"][0]["max-calls"] = 96
    suite["tool-selector"]["tools"].append({"name": "calculator", "max-calls": 96})
    settings["tools"].append(
        {
            "name": "calculator",
            "image": image,
            "description": "Evaluate a stateless worksheet of exact fractions. Use integer literals, "
            "+, -, *, /, parentheses, floor(x) and named assignments. Example input "
            '{"worksheet":{"expression":"a=3/7; 2*a"}}. Each call starts empty and costs zero world actions.',
            "parameters": {
                "type": "object",
                "properties": {
                    "worksheet": {
                        "type": "object",
                        "properties": {"expression": {"type": "string"}},
                        "required": ["expression"],
                        "additionalProperties": False,
                    }
                },
                "required": ["worksheet"],
                "additionalProperties": False,
            },
            "parameter-files": {"worksheet": "/input/worksheet.json"},
            "command": ["calculate", "--request-file", "/input/worksheet.json"],
        }
    )

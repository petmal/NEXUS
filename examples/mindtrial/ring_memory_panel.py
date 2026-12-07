"""Operator-side ring pilot recipe, matched calculator and paired readout (stdlib only)."""

from collections import Counter, defaultdict
from hashlib import sha256
import json

VERSION = "ring-memory-pilot-v2"
STAGE = "ring-memory"
ARMS = ("hidden", "disclosed")


def expand(matrix, recipe):
    profiles = json.loads(recipe.with_name(matrix["profile_matrix"]).read_bytes())["models"]
    rows = []
    for block in range(2):
        for i, job in enumerate(matrix["jobs"]):
            condition = ARMS[(i + block) % 2]
            identity = f"{VERSION}/{job['seed']}/{condition}"
            rows.append(
                {
                    "id": "RM-" + sha256(identity.encode()).hexdigest()[:12],
                    "family": matrix["family"],
                    "stage": STAGE,
                    "repeat": 1,
                    "briefing_version": matrix["briefing_version"],
                    **job,
                    "condition": condition,
                    "block": block + 1,
                }
            )
    return {**matrix, "models": {"haiku": profiles["haiku"]}, "rows": rows}


def add_calculator(settings, suite, template, image):
    (tool,) = settings["tools"]
    tool["description"] = tool["description"].replace(
        "Only this NEXUS tool is available; no external computation or source\naccess is available.",
        "Use the separate calculator for exact arithmetic on your numbers.",
    )
    template["prompt"] = (
        "Complete the live NEXUS mission and return its actual victory receipt. Begin with manifest "
        "and observe, then read the listed evidence. You have the NEXUS tool and an exact-fraction "
        "calculator. The calculator is a stateless worksheet. Track experimental readings, "
        "remaining actions and irreversible operations. Call finish and return exactly the actual victory_code."
    )
    suite["max-turns"] = 192
    suite["tool-selector"]["tools"][0]["max-calls"] = 96
    suite["tool-selector"]["tools"].append({"name": "calculator", "max-calls": 96})
    settings["tools"].append(
        {
            "name": "calculator",
            "image": image,
            "description": "Exact rational arithmetic on the numbers you enter. Within one worksheet use "
            "integer literals, +, -, *, /, parentheses, floor(x) and named assignments. "
            'Example: {"worksheet":{"expression":"x=3/7; y=2*x; floor(8+y)"}}. Each call '
            "starts empty and costs zero world actions. It returns named values and the last result.",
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


def summary(rows):
    pairs = defaultdict(dict)
    arms = {}
    for row in rows:
        pairs[row["seed"]][row["condition"]] = row
    for arm in ARMS:
        jobs = [pair[arm] for pair in pairs.values()]
        completed = [r for r in jobs if r["harness"] in ("Passed", "Failed") and r["attempts"]]
        attempts = [r["attempts"][-1] for r in completed]
        shots = [a["first_commit"] for a in attempts if a["first_commit"]]
        transfers = [a["handoff"] for a in attempts if a["handoff"]]
        arm_stats = {
            "scheduled": len(jobs),
            "harness": dict(Counter(r["harness"] for r in jobs)),
            "completed": len(completed),
            "retries": sum(max(0, len(r["attempts"]) - 1) for r in jobs),
            "experiments_per_completed_session": [len(a["experiments"]) for a in attempts],
            "two_priming_speeds_used": sum(
                len({e["settings"][1] for e in a["experiments"] if len(e["settings"]) == 6}) == 2
                for a in attempts
            ),
            "handoffs": len(transfers),
            "handoffs_with_unique_law": sum(h["installations"] == 1 for h in transfers),
            "handoffs_with_unique_program": sum(h["programs"] == 1 for h in transfers),
            "shots": len(shots),
            "physical_successes": sum(s["correct"] for s in shots),
            "shot_evidence": dict(Counter(s["evidence"]["classification"] for s in shots)),
            "verified_receipts": sum(
                a["world_status"] == "won"
                and a["receipt_verification"] == "original_secret_verified"
                for a in attempts
            ),
            "accepted_receipts": sum(r["receipt_accepted"] for r in completed),
        }
        for field in ("output_tokens", "reasoning_tokens", "calculator_calls"):
            reported = [r[field] for r in jobs if r.get(field) is not None]
            arm_stats[field] = {
                "reported_rows": len(reported),
                "total": sum(reported) if reported else None,
            }
        arms[arm] = arm_stats
    paired = Counter()
    for pair in pairs.values():
        if not all(
            pair[a]["harness"] in ("Passed", "Failed") and pair[a]["attempts"] for a in ARMS
        ):
            paired["incomplete"] += 1
            continue
        wins = [a for a in ARMS if pair[a]["receipt_accepted"]]
        paired["both" if len(wins) == 2 else wins[0] + "_only" if wins else "neither"] += 1
    return {"arms": arms, "paired_accepted_receipts": dict(paired)}

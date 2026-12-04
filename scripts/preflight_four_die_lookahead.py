"""Qualify competing openers and score the first irreversible blank preparation."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import prod
from pathlib import Path
import re
import sys

import networkx as nx

from preflight_four_die import decision_structure, episode_for
from nexus.evaluation.artifact_transfer import read_attempt
from nexus.io import load_trace
from nexus.ontology.artifact_transfer.adaptive_laws import FOUR_DIES, ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.provenance import source_digest

MATRIX = Path(__file__).resolve().parents[1] / "docs/four-die-lookahead-matrix.json"
ARMS = ("conflict", "control")


def opener_proof(search, installed):
    laws = search.laws
    rankings = {}
    coverage = {}
    installed_settled_within_budget = {}
    splits = {}
    for die in search.dies:
        groups = search.groups(laws, [die])
        sizes = sorted(map(len, groups))
        splits[die] = sizes
        rankings[die] = {
            "smallest_group": min(sizes) if len(sizes) > 1 else 0,
            "largest_group": -max(sizes),
            "entropy": -prod(k**k for k in sizes),
            "immediate_dial": search.fixed(laws, [die]),
        }
        coverage[die] = sum(search.best(group, 2) for group in groups)
        branch = next(group for group in groups if installed in group)
        installed_settled_within_budget[die] = search.best(branch, 2) == len(branch)
    choices = {
        rule: [
            die
            for die, rank in rankings.items()
            if rank[rule] == max(r[rule] for r in rankings.values())
        ]
        for rule in next(iter(rankings.values()))
    }
    (preferred,) = choices["smallest_group"]
    return {
        "preferred": preferred,
        "preferred_split": splits[preferred],
        "top_choices": choices,
        "optimal_correct_out_of_eight_by_opener": coverage,
        "safe": [d for d, n in coverage.items() if n == len(laws)],
        "installed_reading_allows_guarantee": installed_settled_within_budget[preferred],
        "minimum_worst_case_blanks": search.minimum_blanks(laws, 3),
        "best_fixed_three_out_of_eight": max(
            search.fixed(laws, panel) for panel in combinations(search.dies, 3)
        ),
    }


def verified_panel(rows):
    recipe = json.loads(MATRIX.read_bytes())
    expected = {(i, arm): pair[arm] for i, pair in enumerate(recipe["pairs"], 1) for arm in ARMS}
    if (
        len(expected) != 16
        or len(set(expected.values())) != 16
        or len(rows) != 16
        or len({r["id"] for r in rows}) != 16
        or {(r["pair"], r["arm"]): r["seed"] for r in rows} != expected
    ):
        raise ValueError("expected the frozen eight distinct pairs")
    proofs = {}
    pairs = {}
    graphs = []
    for row in rows:
        if (
            row["stage"] != "four-die-lookahead"
            or row["family"] != "artifact-transfer-v2"
            or row["workshop_mode"] != "random"
            or row["condition"] != "extra-blank"
            or row["repeat"] != 1
            or row["minimum_worst_case_blanks"] != 3
            or (row["seal_passes"], row["blank_passes"]) != (6, 6)
        ):
            raise ValueError("lookahead settings differ from the frozen comparison")
        episode = episode_for(row["seed"], "random")
        spec = episode.public.investigation.data()
        installed = episode.investigation_truth.data()
        search = ExperimentSearch(spec)
        proof = opener_proof(search, installed)
        conflict = row["arm"] == "conflict"
        if (
            proof["minimum_worst_case_blanks"] != 3
            or proof["best_fixed_three_out_of_eight"] >= 8
            or len(proof["safe"]) != 3
            or (proof["preferred"] not in proof["safe"]) != conflict
            or proof["installed_reading_allows_guarantee"] == conflict
            or proof["optimal_correct_out_of_eight_by_opener"][proof["preferred"]]
            != (7 if conflict else 8)
        ):
            raise ValueError(f"lookahead contrast failed for {row['id']}")
        graph = decision_structure(search)
        if any(
            nx.is_isomorphic(graph, other, node_match=lambda a, b: a["kind"] == b["kind"])
            for other in graphs
        ):
            raise ValueError("duplicate decision structure")
        graphs.append(graph)
        report = qualify(episode)
        if not report.passed:
            raise ValueError(f"reference replay failed for {row['id']}: {report.errors}")
        proof.update(
            seed=row["seed"],
            pair=row["pair"],
            arm=row["arm"],
            goal=spec.goal,
            mechanism=installed.model_dump(),
            winning_dial=search.answers[installed],
            checks=report.checks,
        )
        pairs.setdefault(row["pair"], {})[row["arm"]] = proof
        proofs[row["id"]] = proof
    for pair in pairs.values():
        if any(
            pair["conflict"][k] != pair["control"][k]
            for k in ("preferred_split", "mechanism", "goal")
        ):
            raise ValueError("paired mechanisms, goals or opening split sizes differ")
    for arm in ARMS:
        group = [p[arm] for p in pairs.values()]
        if (
            len({json.dumps(r["mechanism"], sort_keys=True) for r in group}) != 8
            or sorted(Counter(r["preferred"] for r in group).values()) != [2] * 4
            or any(
                sorted(Counter(r[k] for r in group).values()) != [1, 1, 2, 2, 2]
                for k in ("goal", "winning_dial")
            )
        ):
            raise ValueError("unbalanced lookahead panel")
    return proofs


def first_preparation(trace, commit):
    for record in trace:
        if commit and record.turn >= commit["turn"]:
            break
        for event in record.events:
            details = event.details
            if (
                event.type == "operate"
                and details.get("machine") in FOUR_DIES
                and details.get("artifact", "").startswith("blank-")
                and "result" in details
            ):
                return {"turn": record.turn, "die": details["machine"]}
    return None


def score(rows, audits, full_panel=None):
    if any(key != row["id"] for key, row in rows.items()):
        raise ValueError("task ID mismatch")
    if full_panel is None:
        proofs = verified_panel(list(rows.values()))
    else:
        proofs = verified_panel(full_panel)
        planned = {r["id"]: r for r in full_panel}
        if not rows or any(
            key not in planned or any(row.get(k) != v for k, v in planned[key].items())
            for key, row in rows.items()
        ):
            raise ValueError("rerun rows differ from the qualified panel")
    used = set()
    outcomes = {}
    primary = {p["pair"]: {} for p in proofs.values()}
    totals = {arm: Counter() for arm in ARMS}
    for key, row in rows.items():
        p = proofs[key]
        counts = totals[row["arm"]]
        counts["scheduled"] += 1
        counts["accepted_receipts"] += int(row["receipt_accepted"])
        counts["harness_errors"] += row["harness"] == "Error"
        prep = None
        for attempt in row["attempts"]:
            instance = attempt["instance"]
            if not re.fullmatch(r"mindtrial-service-[a-z0-9]+", instance) or instance in used:
                raise ValueError("invalid or reused private audit")
            used.add(instance)
            path = audits / instance
            audit = read_attempt(path)
            if (
                {"instance": instance, **audit} != attempt
                or audit["seed"] != row["seed"]
                or audit["workshop_mode"] != "random"
            ):
                raise ValueError(f"verified audit mismatch for {key}")
            if len(row["attempts"]) == 1:
                press = audit["first_commit"]
                prep = first_preparation(load_trace(path / "trace.jsonl"), press)
                if press:
                    counts["physical_first_presses"] += 1
                    counts["correct_first_presses"] += int(press["correct"])
                    counts["supported_correct"] += (
                        press["correct"] and len(press["possible_dials"]) == 1
                    )
        top = None
        if prep:
            die = prep["die"]
            top = die == p["preferred"]
            safe = die in p["safe"]
            counts["observed_openers"] += 1
            counts["preferred_openers"] += top
            counts["safe_openers"] += safe
            loss = row["attempts"][0]["first_preparation_losing_guarantee"]
            if (loss is not None and loss["turn"] == prep["turn"]) == safe:
                raise ValueError("opener disagrees with replayed guarantee")
            prep.update(
                safe=safe,
                preferred=top,
                compatible_rules=[
                    rule for rule, choices in p["top_choices"].items() if die in choices
                ],
            )
        outcomes[key] = {
            "pair": row["pair"],
            "arm": row["arm"],
            "seed": row["seed"],
            "opener": prep,
        }
        primary[row["pair"]][row["arm"]] = top
    if used != {p.name for p in audits.glob("mindtrial-service-*")}:
        raise ValueError("unmatched audit inventory")
    paired = Counter()
    for pair in primary.values():
        conflict, control = (pair.get(a) for a in ARMS)
        if conflict is None or control is None:
            paired["incomplete"] += 1
        else:
            paired[
                {
                    (False, True): "control_only",
                    (True, False): "conflict_only",
                    (True, True): "both",
                    (False, False): "neither",
                }[conflict, control]
            ] += 1
    metrics = (
        "scheduled",
        "observed_openers",
        "preferred_openers",
        "safe_openers",
        "physical_first_presses",
        "correct_first_presses",
        "supported_correct",
        "accepted_receipts",
        "harness_errors",
    )
    return {
        "version": "four-die-lookahead-readout-v1",
        "arms": {arm: {k: v[k] for k in metrics} for arm, v in totals.items()},
        "paired_preferred": {
            k: paired[k] for k in ("control_only", "conflict_only", "both", "neither", "incomplete")
        },
        "tasks": outcomes,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", metavar="AUDITS", type=Path)
    parser.add_argument("--full-matrix", type=Path, help="qualify all pairs when scoring a task subset")
    args = parser.parse_args()
    data = json.load(sys.stdin)
    if args.score:
        full_panel = json.loads(args.full_matrix.read_bytes())["rows"] if args.full_matrix else None
        result = score(data, args.score, full_panel)
    else:
        if data["version"] != "four-die-lookahead-v1":
            raise ValueError("unexpected matrix version")
        result = {
            "version": data["version"],
            "runtime_source_sha256": source_digest(),
            "rows": verified_panel(data["rows"]),
        }
    print(json.dumps(result, indent=2))

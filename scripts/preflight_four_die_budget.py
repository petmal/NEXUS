"""Qualify and compare matched 13- and 24-action workshops."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
from math import inf
from pathlib import Path
import sys

from nexus.evaluation.artifact_transfer import read_attempt
from nexus.generator import generate_episode
from nexus.io import load_private, load_trace
from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.provenance import source_digest
from preflight_four_die_lookahead import MATRIX, first_preparation, opener_proof

CAPS = {1: 24, 2: 13}


def minimum_actions(search):
    """Worst case over laws, best adaptive policy, starting at dial zero with three blanks."""
    @cache
    def cost(laws, blanks):
        answers = {search.answers[law] for law in laws}
        if len(answers) == 1:
            # Take the seal, press, finish. A nonzero final dial costs one configuration.
            return 3 + int(0 not in answers)
        if not blanks:
            return inf
        # Take, stamp and press a fresh blank. Its dial shifts every reading equally,
        # so postponing configuration until the answer is known attains the lower bound.
        return min(
            (3 + max(cost(group, blanks - 1) for group in groups)
             for die in search.dies if len(groups := search.groups(laws, [die])) > 1),
            default=inf,
        )

    return cost(search.laws, 3)


def panel_index(rows):
    parent = json.loads(MATRIX.read_bytes())
    expected = {(seed, pressure): (pair, arm) for pair, worlds in enumerate(parent["pairs"], 1)
                for arm, seed in worlds.items() for pressure in CAPS}
    lookup = {}
    for row in rows:
        seed, pressure = row["seed"], row["resource_pressure"]
        key = (seed, pressure)
        task = "AT-" + sha256(f"four-die-budget-v1/{seed}/{pressure}".encode()).hexdigest()[:12]
        if (key in lookup or expected.get(key) != (row["pair"], row["arm"])
                or row["id"] != task or row["stage"] != "four-die-budget"
                or row["action_budget"] != CAPS[pressure] or row["workshop_mode"] != "random"
                or row["family"] != "artifact-transfer-v2" or row["condition"] != "extra-blank"
                or (row["repeat"], row["seal_passes"], row["blank_passes"],
                    row["minimum_worst_case_blanks"]) != (1, 6, 6, 3)):
            raise ValueError("budget comparison differs from the frozen fixtures")
        lookup[key] = row
    if lookup.keys() != expected.keys():
        raise ValueError("expected both budgets for each of the 16 frozen worlds")
    return lookup


def preflight(matrix):
    if matrix["version"] != "four-die-budget-v1" or set(matrix["models"]) not in (
        {"haiku"}, {"haiku", "luna"}
    ):
        raise ValueError("expected the frozen four-die action-budget comparison")
    lookup = panel_index(matrix["rows"])
    worlds = {}
    for seed in sorted({seed for seed, _ in lookup}):
        surfaces = []
        for pressure, cap in CAPS.items():
            ep = generate_episode(
                seed, axis_version=2, science_family="artifact-transfer-v2", theory_level=3,
                discovery_level=2, planning_level=0, resource_pressure=pressure,
                ontology_options={"workshop_mode": "random"},
            )
            public = ep.public.model_dump(mode="json", exclude={"episode_id"})
            budget = public["initial_state"]["resources"].pop("actions_remaining")
            surfaces.append((public, ep.investigation_truth))
            report = qualify(ep)
            if budget != cap or ep.generation_metadata.action_budget != cap or not report.passed:
                raise ValueError(f"reference policy or action budget failed for {seed}, R{pressure}")
        if surfaces[0] != surfaces[1]:
            raise ValueError(f"the two budgets changed the workshop at seed {seed}")
        minimum = minimum_actions(ExperimentSearch(ep.public.investigation.data()))
        if minimum != 13:
            raise ValueError(f"13 actions is not the exact guaranteed minimum at seed {seed}")
        worlds[seed] = {"minimum_guaranteed_actions": minimum, "paired_budgets": list(CAPS.values())}
    return {"runtime_source_sha256": source_digest(), "worlds": worlds}


def score(rows, audits):
    lookup = panel_index(rows.values())
    tasks = {}
    inventory = set()
    for row in lookup.values():
        task = row["id"]
        if rows.get(task) != row:
            raise ValueError("task ID mismatch")
        item = {"seed": row["seed"], "budget": row["action_budget"], "arm": row["arm"],
                "harness": row["harness"], "accepted": row["receipt_accepted"],
                "attempt_count": len(row["attempts"]), "eligible": False}
        for attempt in row["attempts"]:
            instance = attempt["instance"]
            if not instance.startswith("mindtrial-service-") or Path(instance).name != instance or instance in inventory:
                raise ValueError("invalid or reused audit")
            inventory.add(instance)
            path = audits / instance
            audit = read_attempt(path)
            ep = load_private(path / "private.json")
            if ({**audit, "instance": instance} != attempt or audit["seed"] != row["seed"]
                    or ep.generation_metadata.resource_pressure != row["resource_pressure"]
                    or ep.public.initial_state.resources.actions_remaining != row["action_budget"]):
                raise ValueError("audit and scheduled action budget differ")
            if len(row["attempts"]) != 1:
                continue
            trace = load_trace(path / "trace.jsonl")
            commit = audit["first_commit"]
            loss = audit["first_preparation_losing_guarantee"]
            opener = first_preparation(trace, commit)
            item.update(
                eligible=row["harness"] in ("Passed", "Failed"),
                first_die=opener["die"] if opener else None,
                safe_opener=(opener["die"] in opener_proof(
                    ExperimentSearch(ep.public.investigation.data()), ep.investigation_truth.data()
                )["safe"] if opener else None),
                first_lost_guarantee=loss, actions=audit["accepted_actions"],
                blank_readings=len(audit["blank_readings"]), pressed=commit is not None,
                dial_options=commit["possible_dials"] if commit else None,
                correct_press=commit["correct"] if commit else None,
                extra_actions_through_press=(
                    commit["turn"] - (3 * len(audit["blank_readings"]) + 2 + int(commit["dial"] != 0))
                    if commit else None
                ),
                supported_win=bool(commit and commit["correct"] and len(commit["possible_dials"]) == 1
                                   and row["receipt_accepted"]),
                exhausted=any(e.type == "budget_exhausted" for r in trace for e in r.events),
            )
        tasks[task] = item
    if inventory != {p.name for p in audits.glob("mindtrial-service-*")}:
        raise ValueError("unmatched service audit")
    pairs = Counter()
    for seed in {seed for seed, _ in lookup}:
        slack, tight = (tasks[lookup[seed, p]["id"]] for p in (1, 2))
        if not (slack["eligible"] and tight["eligible"]):
            pairs["incomplete"] += 1
        else:
            pairs[{(True, True): "both", (True, False): "slack_only",
                   (False, True): "tight_only", (False, False): "neither"}[
                       slack["supported_win"], tight["supported_win"]]] += 1
    return {"paired_supported_wins": {k: pairs[k] for k in
            ("both", "slack_only", "tight_only", "neither", "incomplete")}, "tasks": tasks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", metavar="AUDITS", type=Path)
    args = parser.parse_args()
    data = json.load(sys.stdin)
    print(json.dumps(score(data, args.score) if args.score else preflight(data), indent=2))

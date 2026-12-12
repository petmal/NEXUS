"""Check the frozen cohorts, emitted player materials and exact reference receipts offline."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

from qualify_three_lab_passages import assess, wins
from three_lab_physics import earliest_continuous, jobs
from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.three_lab import guide
from nexus.ontology.three_lab.installation import (
    INLET_LENGTH,
    LIFETIME,
    catalogue,
    fire,
    select,
    winners,
)
from nexus.ontology.three_lab.physics import LAWS
from nexus.ontology.three_lab.qualification import ALL, qualify
from nexus.ontology.three_lab.schema import FAMILY

DOCS = Path(__file__).resolve().parents[1] / "docs"
RECIPE = "three-lab-passage-pilot-matrix.json"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def census_events(job):
    table = wins(job, ((INLET_LENGTH, LIFETIME),))[INLET_LENGTH]
    return [event for entries in table.values() for event in entries]


def check_live_winners(job, events):
    for idx, law in enumerate(ALL):
        oracle = {(action, lap + 1) for action, lap, i, *_ in events if i == idx}
        runtime = {(a, fire(job, law, a).negative_passage) for a in winners(job, law)}
        check(
            oracle and oracle == runtime,
            "live winning schedules or passage numbers differ from census",
        )


def check_full_catalogue():
    """Rebuild the public selection, including its order, for the qualifying slow-marker grid."""
    selected = []
    depths = Counter()
    for job in jobs((1,)):
        events = census_events(job)
        if len({event[2] for event in events}) != len(ALL):
            continue
        if not any(
            (lap := earliest_continuous(job, bits, INLET_LENGTH, LIFETIME)) is not None and lap > 0
            for bits in LAWS
        ):
            continue
        check_live_winners(job, events)
        depths[assess(events, "recurring")["depth"]] += 1
        selected.append(job)
    check(tuple(selected) == catalogue(), "packaged catalogue differs from the full qualification")
    return {
        "eligible_public_jobs": len(selected),
        "installations_per_job": len(ALL),
        "worlds": len(selected) * len(ALL),
        "public_jobs_by_worst_case_readings": dict(sorted(depths.items())),
    }


def preflight(matrix):
    recipe = json.loads((DOCS / RECIPE).read_bytes())
    profile = json.loads((DOCS / recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    check(
        all(matrix.get(k) == v for k, v in recipe.items())
        and matrix["models"] == {"haiku": profile}
        and (profile["provider"], profile["model"], profile["model-parameters"]["effort"])
        == ("anthropic", "claude-haiku-5-5", "medium"),
        "wrong panel or provider settings",
    )
    jobs, rows = recipe["jobs"], matrix["rows"]
    check(
        len(catalogue()) == len(set(catalogue())) == 111 and len(ALL) == 16,
        "changed Hard catalogue",
    )
    check(
        len(jobs) == len({j["structure"] for j in jobs}) == 4 and len(rows) == 16,
        "unexpected panel size",
    )
    physical = {}
    for job_info in jobs:
        i = job_info["catalogue_index"]
        job = catalogue()[i]
        events = census_events(job)
        check_live_winners(job, events)
        stats = assess(events, "recurring")
        check(
            stats["signature"] == job_info["structure"] and stats["depth"] == 4,
            "unqualified structure",
        )
        early, late = job_info["first_reachable_seed"], job_info["physical_later_seed"]
        sets = []
        for seed, role in ((early, "first-reachable"), (late, "later-required")):
            actual, law = select(seed)
            check(seed not in physical and actual == job and seed // 16 == i, "public job differs")
            sets.append(winners(job, law))
            k = earliest_continuous(job, law.values(), INLET_LENGTH, LIFETIME)
            first = min(fire(job, law, pair).negative_passage for pair in sets[-1])
            check(
                k is not None
                and ((k == 0 and first == 1) if seed == early else (k > 0 and first > 1)),
                "wrong pickup reachability stratum",
            )
            physical[seed] = (i, role)
        check(sets[0].isdisjoint(sets[1]), "one guess solves both paired installations")
    check(
        len({s % 16 for s in physical}) == 8
        and all(sum(LAWS[s % 16][b] for s in physical) == 4 for b in range(4)),
        "imbalanced law choices",
    )
    receipt_counts = Counter()
    first_arms = Counter()
    scheduled = set()
    baselines = {}
    for row in rows:
        seed, arm = row["seed"], row["condition"]
        i, role = physical[seed]
        tid = "TP-" + sha256(f"{recipe['version']}/{seed}/{arm}".encode()).hexdigest()[:12]
        check(
            row
            == {
                "id": tid,
                "family": FAMILY,
                "stage": "three-lab",
                "repeat": 1,
                "briefing_version": 1,
                "condition": arm,
                "seed": seed,
                "pickup": role,
                "catalogue_index": i,
            }
            and (seed, arm) not in scheduled
            and arm in ("disclosed", "hidden"),
            "wrong matched row",
        )
        if not any(s == seed for s, _ in scheduled):
            first_arms[role, arm] += 1
        scheduled.add((seed, arm))
        ep = generate_episode(
            seed,
            axis_version=2,
            science_family=FAMILY,
            discovery_level=2,
            theory_level=1 if arm == "disclosed" else 3,
            planning_level=0,
            resource_pressure=1,
        )
        manifest, files, view, status = public_inputs(ep)
        _, expected_law = select(seed)
        check(
            files.pop("calibration.txt")
            == guide.calibration(expected_law if arm == "disclosed" else None),
            "disclosure differs from installation",
        )
        common = manifest, files, view, status
        check(
            baselines.setdefault(i, common) == common, "public materials differ outside calibration"
        )
        report = qualify(ep)
        check(report.passed, f"{tid} failed receipt replay: {report.errors}")
        receipt_counts[arm] += 1
    check(set(first_arms.values()) == {2} and len(first_arms) == 4, "arm order is unbalanced")
    return {
        "version": recipe["version"],
        "jobs": len(jobs),
        "eligible_catalogue_worlds": 111 * 16,
        "selected_installations": len(physical),
        "counterfactuals_checked": len(jobs) * 16,
        "reference_receipts": dict(receipt_counts),
        "positive_inlet_width": str(F(3, 2)),
        "maximum_emission_gap": LIFETIME,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalogue", action="store_true", help="rebuild the 111-job public catalogue"
    )
    args = parser.parse_args()
    print(
        json.dumps(
            check_full_catalogue() if args.catalogue else preflight(json.load(sys.stdin)), indent=2
        )
    )

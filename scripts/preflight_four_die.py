"""Admit the matched Luna panel by playing each four-die workshop through to a receipt."""

from collections import Counter, defaultdict
import json
import sys

from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.adaptive_laws import ExperimentSearch
from nexus.ontology.artifact_transfer.adaptive_qualification import qualify
from nexus.ontology.artifact_transfer.four_die import CATALOGUE_VERSION
from nexus.provenance import source_digest


def fewest_safe_blanks(search, installed, candidates, remaining):
    """Shortest path for this mechanism among policies that guarantee every branch."""
    if len({search.answers[law] for law in candidates}) == 1:
        return 0
    # The caller starts with a solvable setup. Each recursive choice preserves solvability.
    safe_children = (
        group
        for die in search.dies
        if search.guaranteed(candidates, remaining - 1, [die])
        for group in search.groups(candidates, [die])
        if installed in group
    )
    return 1 + min(
        fewest_safe_blanks(search, installed, group, remaining - 1) for group in safe_children
    )


def preflight(matrix):
    rows = matrix["rows"]
    depths = {"catalogue": 3, "random": 2}
    pairs = defaultdict(dict)
    ids = {r["id"] for r in rows}
    if (
        matrix["version"] != "luna-four-die-v1"
        or matrix["models"] != ["luna"]
        or len(rows) != 16
        or len(ids) != 16
    ):
        raise ValueError("expected 16 distinct Luna four-die tasks")

    dials = defaultdict(Counter)
    report = {}
    for row in rows:
        seed, mode = row["seed"], row["workshop_mode"]
        if (
            mode not in depths
            or mode in pairs[seed]
            or row["stage"] != "four-die"
            or row["family"] != matrix["family"]
            or matrix["family"] != "artifact-transfer-v2"
            or row["condition"] != "extra-blank"
            or row["repeat"] != 1
            or row["blank_passes"] != 6
            or row["seal_passes"] != 6
            or row["minimum_worst_case_blanks"] != depths[mode]
            or row.get("catalogue_version") != (CATALOGUE_VERSION if mode == "catalogue" else None)
        ):
            raise ValueError(f"unexpected four-die task {row['id']}")
        episode = generate_episode(
            seed,
            axis_version=2,
            science_family=row["family"],
            theory_level=3,
            discovery_level=2,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"workshop_mode": mode},
        )
        spec = episode.public.investigation.data()
        law = episode.investigation_truth.data()
        cert = episode.generation_metadata.investigation_certificate
        if (
            cert["minimum_worst_case_blanks"] != depths[mode]
            or cert.get("catalogue_version") != row.get("catalogue_version")
            or cert["workshop_mode"] != mode
            or not cert["guaranteed_within_blank_budget"]
        ):
            raise ValueError(f"generated workshop differs from scheduled arm for seed {seed}")
        replay = qualify(episode)
        if not replay.passed:
            raise ValueError(f"{seed} {mode}: {replay.errors}")
        search = ExperimentSearch(spec)
        winning = search.answers[law]
        dials[mode][winning] += 1
        pairs[seed][mode] = (law, spec.goal)
        report[row["id"]] = {
            "seed": seed,
            "workshop_mode": mode,
            "mechanism": law.model_dump(),
            "goal": spec.goal,
            "winning_dial": winning,
            "minimum_worst_case_blanks": depths[mode],
            "fewest_blanks_on_guaranteed_policy": fewest_safe_blanks(search, law, search.laws, 3),
            "policy_blanks_used": (replay.metrics["actions"] - 4) // 3,
            "checks": replay.checks,
        }
    if len(pairs) != 8 or any(
        set(pair) != depths.keys() or pair["random"] != pair["catalogue"] for pair in pairs.values()
    ):
        raise ValueError("expected eight pairs with identical mechanisms and goals")
    paired = [p["catalogue"] for p in pairs.values()]
    if (
        len({law for law, _ in paired}) != 8
        or sorted(Counter(goal for _, goal in paired).values()) != [1, 1, 2, 2, 2]
        or any(len(counts) != 5 or max(counts.values()) != 2 for counts in dials.values())
    ):
        raise ValueError("unbalanced mechanisms, targets or winning dials")
    return {"version": matrix["version"], "runtime_source_sha256": source_digest(), "rows": report}


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

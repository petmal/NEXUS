"""Verify the frozen Haiku jobs, all legal installations and the public calibration briefing."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.bond_workshop.laws import FULL, PRIOR, signature
from nexus.ontology.bond_workshop.policy import after, outcome_groups, score
from nexus.ontology.bond_workshop.qualification import qualify
from nexus.ontology.bond_workshop.schema import FAMILY

RECIPE = Path(__file__).resolve().parents[1] / "docs/workshop-bond-matrix.json"


def best_sample_coverage(worlds, remaining, targets, sampled, left):
    """Maximize supported installations globally, then on the scheduled subset to break ties."""
    if any(worlds & target == worlds for target in targets):
        return worlds.bit_count(), (worlds & sampled).bit_count()
    if not left:
        return 0, 0
    return max(coverage_after(worlds, remaining, targets, sampled, left, p) for p in remaining)


def coverage_after(worlds, remaining, targets, sampled, left, probe):
    rest = tuple(p for p in remaining if p != probe)
    return tuple(
        map(
            sum,
            zip(
                *(
                    best_sample_coverage(branch, rest, targets, sampled, left - 1)
                    for branch in (worlds & probe, worlds & ~probe)
                    if branch
                )
            ),
        )
    )


def preflight(matrix):
    recipe = json.loads(RECIPE.read_bytes())
    stage = "bond-laws"
    seeds = recipe["stages"][stage]["seeds"]
    profiles = json.loads(RECIPE.with_name(recipe["profile_matrix"]).read_bytes())["models"]
    expected = {
        (seed, cond): "AT-"
        + sha256(f"{recipe['version']}/{stage}/1/{seed}/{cond}".encode()).hexdigest()[:12]
        for seed in seeds
        for cond in recipe["conditions"]
    }
    actual = {(r["seed"], r["condition"]): r["id"] for r in matrix["rows"]}
    if (
        matrix["version"] != recipe["version"]
        or matrix.get("manual_version") != recipe["manual_version"]
        or matrix["family"] != FAMILY
        or matrix["models"] != {"haiku": profiles["haiku"]}
        or len(matrix["rows"]) != len(expected)
        or actual != expected
        or any(
            r["stage"] != stage
            or r["repeat"] != 1
            or r["family"] != FAMILY
            or r.get("manual_version") != recipe["manual_version"]
            for r in matrix["rows"]
        )
    ):
        raise ValueError("expected the frozen paired Haiku panel")

    benches = sorted({s // 8 for s in seeds})
    safe_positions, strata, selected_laws = Counter(), Counter(), Counter()
    results = {}
    for bench in benches:
        surfaces = []
        sampled = [seed % 8 for seed in seeds if seed // 8 == bench]
        if (
            len(sampled) != 4
            or {s // 2 for s in sampled} != set(range(4))
            or sum(s % 2 for s in sampled) != 2
        ):
            raise ValueError("each bench must balance matchings and rule forms")
        selected_laws.update(sampled)
        for i, law in enumerate(PRIOR):
            seed = 8 * bench + i
            panels = []
            for theory in (3, 1):
                episode = generate_episode(
                    seed,
                    axis_version=2,
                    science_family=FAMILY,
                    theory_level=theory,
                    discovery_level=2,
                    planning_level=0,
                    resource_pressure=1,
                    ontology_options={"manual_version": recipe["manual_version"]},
                )
                proof = qualify(episode)
                if not proof.passed or episode.investigation_truth.data().law() != law:
                    raise ValueError(f"reference failed on seed {seed}, T{theory}: {proof}")
                inputs = list(public_inputs(episode))
                record = json.loads(inputs[1].pop("press.json"))
                given = record.pop("disclosed")
                if given != (
                    episode.investigation_truth.data().model_dump(mode="json")
                    if theory == 1
                    else None
                ):
                    raise ValueError("incorrect public disclosure")
                panels.append((inputs, record))
            if panels[0] != panels[1]:
                raise ValueError("a paired control changed more than the disclosure")
            surfaces.append(panels[0])
        if any(s != surfaces[0] for s in surfaces[1:]):
            raise ValueError("initial surface disclosed the installation")
        book = surfaces[0][1]
        probes = tuple(signature(p) for p in book["coupons"].values())
        targets = outcome_groups(tuple(map(signature, book["seal_pockets"])), FULL)
        scores = [after(FULL, probes, targets, 3, p) for p in probes]
        safe = [i for i, (n, _) in enumerate(scores) if n == 8]
        fixed = max(score(FULL, subset, targets, 3)[1] for subset in combinations(probes, 3))
        top = min(abs(p.bit_count() - 4) for p in probes)
        entropy = max(s for p, s in zip(probes, scores) if abs(p.bit_count() - 4) == top)
        subset = sum(1 << i for i in sampled)
        sampled_supported = max(
            coverage_after(FULL, probes, targets, subset, 3, p)[1]
            for p in probes
            if abs(p.bit_count() - 4) == top
        )
        if entropy[0] < 8 and sampled_supported == len(sampled):
            raise ValueError("selected jobs hide the ambiguity after an entropy opening")
        if len(safe) != 2 or fixed != 7 or max(t.bit_count() for t in targets) != 2:
            raise ValueError("pilot must match blind accuracy and fixed-probe recovery")
        strata[entropy[0] == 8] += 1
        safe_positions.update(safe)
        results[bench] = {
            "safe_coupons": [f"coupon-{i + 1}" for i in safe],
            "best_entropy_supported_correct": entropy,
            "best_fixed_correct": fixed,
            "best_entropy_supported_on_scheduled_four": sampled_supported,
        }
    if (
        len(benches) != 4
        or set(safe_positions.values()) != {2}
        or len(safe_positions) != 4
        or strata != {True: 2, False: 2}
        or selected_laws != dict.fromkeys(range(8), 2)
    ):
        raise ValueError("unbalanced frozen panel")
    return {
        "manual_version": recipe["manual_version"],
        "jobs": len(expected),
        "reference_replays": 16 * len(benches),
        "benches": results,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

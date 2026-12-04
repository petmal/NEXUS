"""Verify matched two-row jobs, order-sensitive experiments and fixed-sequence baselines."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.composed_laws import DIES, experiments, fixtures, signature
from nexus.ontology.artifact_transfer.composed_qualification import qualify
from nexus.ontology.artifact_transfer.composed_schema import FAMILY
from nexus.ontology.artifact_transfer.composed_workshop import expected
from nexus.provenance import source_digest

RECIPE = Path(__file__).resolve().parents[1] / "docs/workshop-composition-matrix.json"


def shape(mount, values):
    outcomes = experiments(mount, dict(zip(DIES, values, strict=True)))
    useful = {k for k, (a, b) in outcomes.items() if a != b}
    canonical = min(
        tuple((p[a], p[b]) in useful for a, b in product(range(3), repeat=2))
        for p in permutations(DIES)
    )
    return useful, canonical


def preflight(matrix):
    recipe = json.loads(RECIPE.read_bytes())
    seeds = recipe["stages"]["composition"]["seeds"]
    conditions = recipe["conditions"]
    if (matrix["family"], matrix["version"], set(matrix["models"])) != (
        FAMILY,
        recipe["version"],
        {"haiku"},
    ):
        raise ValueError("unexpected composition panel or profile")
    ids = {
        (s, c): "AT-"
        + sha256(f"{recipe['version']}/composition/1/{s}/{c}".encode()).hexdigest()[:12]
        for s, c in product(seeds, conditions)
    }
    found = {}
    for row in matrix["rows"]:
        key = row["seed"], row["condition"]
        if (
            key in found
            or ids.get(key) != row["id"]
            or row["stage"] != "composition"
            or row["family"] != FAMILY
            or row["repeat"] != 1
        ):
            raise ValueError("mismatched composition task")
        found[key] = row["id"]
    if found != ids or len(found) != 32:
        raise ValueError("expected both conditions for all 16 frozen seeds")

    masks, shapes = set(), set()
    for mount, values, _ in fixtures():
        useful, canonical = shape(mount, values)
        masks.add(frozenset(useful))
        shapes.add(canonical)
    panel_shapes = set()
    counts = Counter()
    hidden = defaultdict(list)
    results = {}
    for seed in seeds:
        worlds = [
            generate_episode(
                seed,
                axis_version=2,
                science_family=FAMILY,
                discovery_level=2,
                theory_level=t,
                planning_level=0,
                resource_pressure=1,
            )
            for t in (3, 1)
        ]
        challenge, control = worlds
        data = challenge.public.investigation.data()
        if (
            challenge.investigation_truth != control.investigation_truth
            or challenge.public.initial_state != control.public.initial_state
            or data.model_dump(exclude={"theory", "disclosed"})
            != control.public.investigation.data().model_dump(exclude={"theory", "disclosed"})
        ):
            raise ValueError("control changed the physical job")
        public = public_inputs(challenge)
        disclosed_public = public_inputs(control)
        manual = json.loads(public[1]["press.json"])
        disclosed_manual = json.loads(disclosed_public[1]["press.json"])
        if (
            disclosed_manual.pop("disclosed") != control.investigation_truth.data().model_dump()
            or manual.pop("disclosed") is not None
            or manual != disclosed_manual
            or public[0] != disclosed_public[0]
            or public[2:] != disclosed_public[2:]
            or public[1]["facility.txt"] != disclosed_public[1]["facility.txt"]
        ):
            raise ValueError("disclosure must be the only player-facing difference")
        hidden[seed // 2].append((public, expected(challenge)))
        if seed % 2 == 0:
            useful, canonical = shape(data.cam_mount, data.die_values)
            counts.update(useful)
            panel_shapes.add(canonical)
            answers = signature(data.cam_mount, data.seal_marks)
            shifts = {(a - b) % 5 for a, b in experiments(data.cam_mount, manual["dies"]).values()}
            if (
                answers[0] == answers[1]
                or (answers[0] - answers[1]) % 5 in shifts
                or not any(pair[::-1] not in useful for pair in useful)
            ):
                raise ValueError("transfer job fails its shortcut checks")
        for world, condition in zip(worlds, conditions, strict=True):
            proof = qualify(world)
            if not proof.passed:
                raise ValueError(f"reference failed for {seed}: {proof.errors}")
            results[ids[seed, condition]] = {
                "checks": proof.checks,
                "actions": proof.metrics["actions"],
            }
    for twins in hidden.values():
        (left, x), (right, y) = twins
        if left != right or x == y:
            raise ValueError("hidden twins must be indistinguishable and need different seal dials")
    if len(panel_shapes) != 8 or max(counts.values()) != 5:
        raise ValueError("pilot lost decision diversity or gained a fixed-sequence shortcut")
    return {
        "version": recipe["version"],
        "runtime_source_sha256": source_digest(),
        "admitted_setups_before_goal": len(fixtures()),
        "labeled_experiment_masks": len(masks),
        "experiment_masks_up_to_die_renaming": len(shapes),
        "pilot_distinct_masks_up_to_renaming": 8,
        "separations_per_fixed_pair": {" / ".join(k): counts[k] for k in product(DIES, repeat=2)},
        "tasks": results,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

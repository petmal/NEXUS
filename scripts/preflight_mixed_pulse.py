"""Verify the frozen five-slot panel against the independent census and actual player sessions."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import qualify_mixed_pulse as offline
from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.mixed_pulse import laws, qualification
from nexus.ontology.mixed_pulse.schema import FAMILY
from nexus.provenance import source_digest

RECIPE = Path(__file__).resolve().parents[1] / "docs/mixed-pulse-matrix.json"


def preflight(matrix):
    recipe = json.loads(RECIPE.read_bytes())
    stage = "mixed-pulse"
    batch = recipe["stages"][stage]
    profile = json.loads(RECIPE.with_name(recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    rows = []
    for block in range(2):
        for i, seed in enumerate(batch["seeds"]):
            arm = recipe["conditions"][(block + i) % 2]
            if arm == "disclosed" and seed not in batch["control_seeds"]:
                continue
            key = f"{recipe['version']}/{stage}/1/{seed}/{arm}"
            rows.append(
                {
                    "id": "AT-" + sha256(key.encode()).hexdigest()[:12],
                    "family": FAMILY,
                    "stage": stage,
                    "repeat": 1,
                    "seed": seed,
                    "condition": arm,
                }
            )
    if matrix != {**recipe, "models": {"haiku": profile}, "rows": rows}:
        raise ValueError("expected the exact frozen mixed-pulse panel and Haiku profile")
    solver = offline.Solver("handed", 3, 5, "recoil")
    jobs = list(offline.jobs(3, 5, "crossed"))
    structures = set()
    reports = {}
    for seed in batch["seeds"]:
        setup, member = divmod(seed, len(solver.laws))
        job = jobs[setup]
        observations, programs = zip(
            *(offline.outputs(law, job, 5, "capture", 2, "separate") for law in solver.laws),
            strict=True,
        )
        compatible = [i for i, v in enumerate(observations) if v == observations[member]]
        mask = sum(1 << i for i in compatible)
        result = solver.solve(mask, offline.restrict(offline.partition(programs), mask))
        if result.depth != recipe["minimum_experiments"][str(seed)] or result.shape in structures:
            raise ValueError("duplicate structure or changed minimum experimental depth")
        structures.add(result.shape)
        matched_inputs = None
        for row in (r for r in rows if r["seed"] == seed):
            hidden = row["condition"] == "hidden"
            game = generate_episode(
                seed,
                axis_version=2,
                science_family=FAMILY,
                discovery_level=2,
                theory_level=3 if hidden else 1,
                planning_level=0,
                resource_pressure=1,
            )
            spec = game.public.investigation.data()
            truth = game.investigation_truth.data()
            target = tuple(
                x for frame in programs[member] for rail in frame for x in divmod(rail, 5)
            )
            if (
                spec.service_arrivals != tuple(divmod(v, 5) for v in observations[member])
                or truth.tables != solver.laws[member][:-1]
                or laws.required_program(spec.job, truth.tables) != target
            ):
                raise ValueError("runtime differs from the census")
            inputs = public_inputs(game)
            card = json.loads(inputs[1]["job.json"])
            if ("calibration_record" in card) == hidden or card["preparations"] != 15:
                raise ValueError("incorrect public disclosure or preparation budget")
            if hidden:
                # An alternative installation with the identical public job and log must expose identical inputs.
                other = next(i for i in compatible if programs[i] != programs[member])
                twin = generate_episode(
                    setup * len(solver.laws) + other,
                    axis_version=2,
                    science_family=FAMILY,
                    discovery_level=2,
                    theory_level=3,
                    planning_level=0,
                    resource_pressure=1,
                )
                if inputs != public_inputs(twin):
                    raise ValueError("hidden installations disagree on a public surface")
            card.pop("calibration_record", None)
            inputs[1]["job.json"] = json.dumps(card, indent=2)
            if matched_inputs is not None and inputs != matched_inputs:
                raise ValueError("matched arms differ beyond the supplied calibration")
            matched_inputs = inputs
            proof = qualification.qualify(game)
            if not proof.passed:
                raise ValueError(f"{row['id']}: {proof.errors}")
            reports[row["id"]] = {
                "seed": seed,
                "condition": row["condition"],
                "hidden_minimum_worst_case": result.depth,
                "reference_actions": proof.metrics["actions"],
                "checks": proof.checks,
            }
    solver.close()
    return {
        "version": recipe["version"],
        "source_sha256": source_digest(),
        "structures": len(structures),
        "rows": reports,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

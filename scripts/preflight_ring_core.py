"""Admit only the frozen matched ring-core panel; run the public policy through each game."""

from hashlib import sha256
import json
from pathlib import Path
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.ring_core.qualification import qualify
from nexus.ontology.ring_core.schema import FAMILY
from nexus.provenance import source_digest

RECIPE = Path(__file__).resolve().parents[1] / "docs/ring-core-matrix.json"


def preflight(matrix):
    recipe = json.loads(RECIPE.read_bytes())
    plan = recipe["stages"]["ring-core"]
    model = json.loads(RECIPE.with_name(recipe["profile_matrix"]).read_bytes())["models"]["haiku"]
    version = recipe["version"]
    expected = {
        (s, c): "AT-" + sha256(f"{version}/ring-core/1/{s}/{c}".encode()).hexdigest()[:12]
        for s in plan["seeds"] for c in recipe["conditions"]
        if c.endswith("-hidden") or s in plan["control_seeds"]
    }
    if (matrix["version"] != version or matrix["models"] != {"haiku": model}
            or matrix["family"] != FAMILY or len(matrix["rows"]) != len(expected)
            or {(r["seed"], r["condition"]): r["id"] for r in matrix["rows"]} != expected
            or any(r != {"id": r["id"], "stage": "ring-core", "family": FAMILY, "repeat": 1,
                         "seed": r["seed"], "condition": r["condition"]} for r in matrix["rows"])):
        raise ValueError("expected the frozen ring-core panel")
    truths, reports, later = {}, {}, None
    for row in matrix["rows"]:
        seed, cond = row["seed"], row["condition"]
        timing, disclosure = cond.split("-")
        episode = generate_episode(seed, axis_version=2, science_family=FAMILY, discovery_level=2,
                                   theory_level=3 if disclosure == "hidden" else 1, planning_level=0,
                                   resource_pressure=1, ontology_options={"timing": timing})
        truth = episode.investigation_truth
        if truth != truths.setdefault(seed, truth):
            raise ValueError("matched rows change the live installation or job")
        inputs = public_inputs(episode)
        manual = json.loads(inputs[1]["instruments.json"])
        job = truth.data().job.model_dump(mode="json")
        if manual["job_card"] != (job if timing == "first" else None):
            raise ValueError("incorrect job card visibility")
        if ("installation_record" in manual) != (disclosure == "disclosed"):
            raise ValueError("incorrect law disclosure")
        if cond == "later-hidden":
            if later is not None and inputs != later:
                raise ValueError("a public surface reveals the sealed job or installation")
            later = inputs
        report = qualify(episode)
        if not report.passed:
            raise ValueError(f'{row["id"]} failed public replay: {report.errors}')
        reports[row["id"]] = {"seed": seed, "condition": cond, "actions": report.metrics["actions"],
                              "checks": report.checks}
    return {"version": version, "runtime_source_sha256": source_digest(), "rows": reports}


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

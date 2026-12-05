"""Bind the frozen design to the player interface, assembly, budgets and replayed receipt."""

from hashlib import sha256
import json
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.composed_laws import DIES
from nexus.ontology.artifact_transfer.probe_qualification import qualify
from nexus.ontology.artifact_transfer.probe_schema import FAMILY
from nexus.provenance import source_digest

from qualify_workshop_probes import CONFIRMATION_PANEL, CONFIRMATION_VERSION, PANEL, runtime_panel


def preflight(matrix):
    profile = json.loads((PANEL.parent / "artifact-transfer-screen-matrix.json").read_bytes())
    recipe = CONFIRMATION_PANEL if matrix["version"] == CONFIRMATION_VERSION else PANEL
    expected = runtime_panel(json.loads(recipe.read_bytes()), profile["models"]["haiku"])
    if matrix != json.loads(json.dumps(expected)):
        raise ValueError("matrix differs from the frozen operator panel")

    surfaces = {}
    receipts = {}
    for row in matrix["rows"]:
        disclosed = row["arm"] == "disclosed"
        episode = generate_episode(
            row["seed"],
            axis_version=2,
            science_family=FAMILY,
            theory_level=1 if disclosed else 3,
            discovery_level=2,
            planning_level=0,
            resource_pressure=1,
            ontology_options={"probe_catalogue": row["probe_catalogue"]} if "probe_catalogue" in row else {},
        )
        surface = public_inputs(episode)
        manual = json.loads(surface[1]["press.json"])
        variable_fields = {"cam_options", "dies", "seal_marks", "goal", "disclosed"}
        # Digest of the wording delivered in all 72 pilot HTTP captures.
        wording = [surface[0]["description"], surface[0]["action_contract"], surface[1]["facility.txt"],
                   {k: v for k, v in manual.items() if k not in variable_fields}]
        digest = sha256(json.dumps(wording, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        if digest != "94eca82144408a846d9b93bf4a3cc53e37f8811dcea422d54127ddcbcf63008c":
            raise ValueError(f"{row['id']}: workshop instructions differ from the pilot")
        truth = {"cam": row["cam"], "order": row["order"]}
        if episode.investigation_truth.data().model_dump(mode="json") != truth:
            raise ValueError(f"{row['id']}: wrong installation")
        if (
            manual["cam_options"] != row["cam_options"]
            or manual["seal_marks"] != row["seal"]
            or manual["goal"] != row["goal"]
            or manual["dies"] != dict(zip(DIES, row["die_values"], strict=True))
            or manual["blanks"] != ["blank-1", "blank-2"]
            or manual.pop("disclosed") != (truth if disclosed else None)
            or episode.public.initial_state.resources.actions_remaining != matrix["world_actions"]
        ):
            raise ValueError(f"{row['id']}: player manual, inventory or budget differs from design")
        surface[1]["press.json"] = manual
        key = (row["block"], "fixed" if row["arm"] == "fixed" else "adaptive")
        if surfaces.setdefault(key, surface) != surface:
            raise ValueError(f"{row['id']}: matched installations have different public inputs")
        proof = qualify(episode)
        if not proof.passed:
            raise ValueError(f"{row['id']}: {proof.errors}")
        receipts[row["id"]] = {"checks": proof.checks, **proof.metrics}
    return {
        "version": matrix["version"],
        "runtime_source_sha256": source_digest(),
        "public_jobs": len(surfaces),
        "tasks": receipts,
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

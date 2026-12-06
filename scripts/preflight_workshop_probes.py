"""Bind the frozen design to the player interface, assembly, budgets and replayed receipt."""

from functools import cache
from hashlib import sha256
from itertools import product
from math import inf
import json
import sys

from nexus.evaluation.artifact_transfer import public_inputs
from nexus.generator import generate_episode
from nexus.ontology.artifact_transfer.composed_laws import DIES
from nexus.ontology.artifact_transfer.probe_qualification import qualify
from nexus.ontology.artifact_transfer.probe_schema import FAMILY
from nexus.provenance import source_digest

from qualify_workshop_probes import (
    CONFIRMATION_PANEL, CONFIRMATION_VERSION, PANEL, PRESSURE_PANEL, PRESSURE_VERSION, SCREEN_PANEL,
    SCREEN_VERSION, load_runtime_panel, predictions,
)


def minimum_guaranteed_actions(book):
    # Every informative blank needs both rows. Moving the dial only permutes its reading labels.
    probes = [predictions(book["cam_options"], pair) for pair in product(book["dies"].values(), repeat=2)]
    dials = [(book["goal"] - base) % 5 for base in predictions(book["cam_options"], book["seal_marks"])]

    @cache
    def cost(members, blanks):
        answers = {dials[i] for i in members}
        if len(answers) == 1:
            return 3 + int(0 not in answers)  # Take, press, finish and a nonzero dial if needed.
        if blanks == 0:
            return inf
        best = inf
        for readings in probes:
            groups = {}
            for i in members:
                groups.setdefault(readings[i], []).append(i)
            if len(groups) > 1:
                best = min(best, 4 + max(cost(tuple(g), blanks - 1) for g in groups.values()))
        return best

    return cost(tuple(range(len(dials))), 2)


def preflight(matrix):
    recipes = {CONFIRMATION_VERSION: CONFIRMATION_PANEL, SCREEN_VERSION: SCREEN_PANEL, PRESSURE_VERSION: PRESSURE_PANEL}
    recipe = recipes.get(matrix["version"], PANEL)
    pressure_trial = matrix["version"] == PRESSURE_VERSION
    minima = {}
    expected = load_runtime_panel(recipe)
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
            resource_pressure=row.get("resource_pressure", 1),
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
        budget = row.get("action_budget", matrix["world_actions"])
        if (
            manual["cam_options"] != row["cam_options"]
            or manual["seal_marks"] != row["seal"]
            or manual["goal"] != row["goal"]
            or manual["dies"] != dict(zip(DIES, row["die_values"], strict=True))
            or manual["blanks"] != ["blank-1", "blank-2"]
            or manual.pop("disclosed") != (truth if disclosed else None)
            or episode.public.initial_state.resources.actions_remaining != budget
        ):
            raise ValueError(f"{row['id']}: player manual, inventory or budget differs from design")
        surface[1]["press.json"] = manual
        key = (row["block"], "fixed" if row["arm"] == "fixed" else "adaptive")
        if pressure_trial:
            # Observation and status expose the allowance. Everything else, including the full
            # manifest, manuals and starting inventory, must match across budgets and installations.
            if surface[2].pop("actions_remaining") != budget or surface[3].pop("actions_remaining") != budget:
                raise ValueError("player-visible allowance differs from the scheduled cap")
            if row["block"] not in minima:
                minima[row["block"]] = minimum_guaranteed_actions(manual)
                if minima[row["block"]] != 12:
                    raise ValueError("tight cap must equal the minimum over all eight installations")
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
        **({"minimum_guaranteed_actions_by_bench": minima} if pressure_trial else {}),
    }


if __name__ == "__main__":
    print(json.dumps(preflight(json.load(sys.stdin)), indent=2))

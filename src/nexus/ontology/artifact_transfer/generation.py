"""Matched artifact laws, deterministic public records and compiled-world validation."""

import json
import secrets

from nexus.generator.randomness import rng_for
from nexus.models.domain import DomainArtifact, DomainInvestigation
from nexus.models.episode import PublicEpisode
from nexus.models.goals import GoalKind, GoalPredicate
from nexus.models.world import Machine, Resources, Room, WorldState
from nexus.ontology.experiments import compile_experiment

from .laws import SAMPLES
from .schema import FAMILY, Investigation, Law, Specimen

DESCRIPTION = (
    "Press the unique seal to its required output, carry it, and finish to open the exit interlock."
)
BUDGET = 24


def selection(seed):
    pair, member = divmod(seed, 2)
    rng = rng_for(pair, FAMILY, "pair")
    # Distinct magnitudes keep both mark choice and sign consequential on the seal.
    ribs, bands = rng.choice(
        [(r, b) for r in range(1, 5) for b in range(1, 5) if r != b and r != (-b) % 5]
    )
    goal = rng.randrange(5)
    marks = ("ribs", "bands")
    law = Law(
        mark=marks[member ^ rng.randrange(2)], sign=rng.choice((-1, 1)), offset=rng.randrange(5)
    )
    return (ribs, bands), goal, law


def records(spec):
    preview = (
        "Probe the carried, unpressed seal on press to preview its output at the current dial. "
        "The seal stays unpressed."
        if spec.target_preview
        else "The seal has no preview."
    )
    contents = {
        "facility.txt": DESCRIPTION + f" The required seal output is {spec.goal}. "
        "The press and four pieces are in workshop. Each piece carries two visible counts, "
        "ribs then bands. The three calibration pieces are expendable. "
        "Read press.json for the law and controls.",
        "press.json": json.dumps(
            {
                "seal_marks": spec.seal_marks,
                "goal": spec.goal,
                "disclosed": (spec.disclosed.model_dump() if spec.disclosed else None),
                "samples": SAMPLES,
                "mark_order": ["ribs", "bands"],
                "law": "Output is (dial + offset + sign times the responsive mark) modulo 5, "
                "the remainder from 0 to 4. The same fixed law acts on every piece. "
                "Exactly one of ribs or bands is responsive, sign is -1 or +1, and offset "
                "is 0 through 4. A non-null disclosed record gives the active law.",
                "controls": "Take an individual piece. Configure press with one integer [dial] from "
                "0 through 4. The dial starts at 0. Operate press on a carried fresh piece "
                "to press it permanently and see its output. Each piece accepts one pressing. "
                "Calibration pieces cannot be previewed. " + preview,
                "finish": "Carry the pressed seal in workshop and call finish. A wrong pressed seal "
                "ends the attempt at eligible finish. Finishing without a carried, pressed seal "
                "spends a turn and does not test the dial. Wait has no physical effect.",
            },
            sort_keys=True,
        ),
    }
    if spec.manual_version == 2:
        contents["facility.txt"] += (
            " You may carry several pieces. A pressed piece cannot be reset or pressed again,"
            " even if you drop it and pick it up. Changing the dial affects the next pressing."
        )
    return contents


def compiled(seed, theory, preview, episode_id, manual_version=1):
    marks, goal, law = selection(seed)
    spec = Investigation(
        manual_version=manual_version,
        theory=theory,
        goal=goal,
        seal_marks=marks,
        target_preview=preview,
        disclosed=law if theory == 1 else None,
    )
    if preview and theory != 3:
        raise ValueError("target preview control requires T3")
    pieces = {name: Specimen(marks=values) for name, values in {**SAMPLES, "seal": marks}.items()}
    upper = 4 if theory == 1 else 5 if preview else 10
    return workshop(FAMILY, episode_id, spec, law, pieces, records(spec), upper)


def workshop(
    family, episode_id, spec, law, pieces, evidence, upper, dies=(), *, certificate=None,
    pressure=1, tight_budget=13, description=DESCRIPTION,
    press_settings=(0,), press_uses=None,
):
    budget = tight_budget if pressure == 2 else BUDGET
    machines = {
        "press": Machine(
            id="press", room_id="workshop", settings=press_settings, uses_remaining=press_uses
        ),
        **{die: Machine(id=die, room_id="workshop", uses_remaining=None) for die in dies},
    }
    public = PublicEpisode(
        episode_id=episode_id,
        description=description,
        rooms={"workshop": Room(id="workshop", label="Press workshop")},
        edges=(),
        phase_modulus=1,
        goal=GoalPredicate(kind=GoalKind.MISSION_ACCEPTED),
        initial_state=WorldState(
            agent_room="workshop",
            artifacts={
                name: DomainArtifact(
                    ontology=family,
                    id=name,
                    location="workshop",
                    payload=piece.model_dump(mode="json"),
                )
                for name, piece in pieces.items()
            },
            machines=machines,
            resources=Resources(actions_remaining=budget),
        ),
        investigation=DomainInvestigation(ontology=family, payload=spec.model_dump(mode="json")),
        evidence_files=evidence,
    )
    return compile_experiment(
        public, law, upper=upper, tool_limit=48, pressure=pressure, certificate=certificate
    )


def generate_episode(
    seed,
    *,
    discovery_level,
    theory_level,
    planning_level,
    resource_pressure,
    verifier_secret,
    options,
):
    axes = (discovery_level, theory_level, planning_level, resource_pressure)
    if any(type(n) is not int for n in (seed, *axes)) or axes not in ((1, 1, 0, 1), (1, 3, 0, 1)):
        raise ValueError("artifact transfer supports T1/T3, D1, P0, R1")
    experiment = compiled(
        seed, theory_level, options.target_preview, secrets.token_hex(16), options.manual_version
    )
    return experiment.as_episode(seed, verifier_secret)


def validate_episode(episode):
    source = episode.public
    spec = source.investigation.data()
    if type(episode.construction_seed) is not int:
        raise ValueError("artifact transfer requires its construction seed")
    expected = compiled(
        episode.construction_seed,
        spec.theory,
        spec.target_preview,
        source.episode_id,
        spec.manual_version,
    )
    expected.validate(episode)

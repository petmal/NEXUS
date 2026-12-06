"""Two calibration blanks and a choice of cam plates in a two-row press."""

import json
import secrets
from typing import NamedTuple

from nexus.models.episode import PrivateEpisode

from . import runtime as shared
from .composed_laws import DIES
from .composed_schema import Piece
from .composed_workshop import (
    measurement as measurement,
    measurement_features as measurement_features,
)
from .composed_workshop import public_contract as two_row_contract
from .generation import validate_compiled, workshop
from .laws import Belief
from .probe_schema import FAMILY, Assembly, GenerationOptions, Investigation
from .runtime import (
    assess_mission as assess_mission,
    configure as configure,
    log_terminal as log_terminal,
    mission_machine as mission_machine,
    mission_room as mission_room,
    mission_tracker as mission_tracker,
    performance_style as performance_style,
    requires_single_session as requires_single_session,
    spawn as spawn,
    submitted as submitted,
    termination_reason as termination_reason,
    validate_probe as validate_probe,
)

BLANKS = ("blank-1", "blank-2")


class Bench(NamedTuple):
    cams: tuple
    dies: tuple
    seals: tuple
    goal: int


# Catalogue of public benches. Each supports every listed cam in either drive order.
BENCHES = (
    Bench(((0, 1), (0, 3), (1, 4), (2, 4)), (1, 4, 2), ((3, 3), (2, 3)), 1),
    Bench(((0, 2), (1, 2), (1, 4), (3, 4)), (0, 2, 3), ((4, 1), (0, 4)), 3),
    Bench(((0, 1), (1, 2), (1, 3), (2, 3)), (4, 2, 0), ((3, 4), (0, 1)), 4),
    Bench(((0, 1), (0, 4), (1, 2), (3, 4)), (4, 2, 3), ((1, 1), (0, 3)), 2),
)
CONFIRMATION_BENCHES = (
    Bench(((0, 4), (1, 2), (2, 4), (3, 4)), (2, 0, 3), ((4, 4), (1, 3)), 1),
    Bench(((0, 1), (0, 2), (0, 3), (1, 3)), (1, 3, 4), ((0, 2), (1, 2)), 1),
    Bench(((0, 1), (0, 3), (1, 3), (2, 4)), (2, 3, 4), ((0, 0), (3, 0)), 3),
    Bench(((0, 1), (0, 4), (1, 2), (2, 3)), (3, 1, 2), ((0, 0), (1, 4)), 3),
    Bench(((0, 1), (0, 3), (1, 2), (3, 4)), (2, 1, 4), ((0, 0), (1, 0)), 4),
    Bench(((0, 4), (1, 3), (1, 4), (2, 3)), (0, 1, 2), ((1, 3), (4, 2)), 4),
    Bench(((0, 3), (0, 4), (1, 2), (1, 3)), (4, 1, 2), ((0, 4), (3, 1)), 2),
    Bench(((0, 2), (1, 4), (2, 3), (3, 4)), (1, 0, 2), ((3, 2), (3, 3)), 2),
)

BRIEF = (
    "Carry the commissioned seal, press it to the required reading and finish in the workshop. "
    "Two expendable calibration blanks are on the bench. Read press.json for this job."
)


def reading(law, rows, dial=0):
    reg = rows[0]
    if len(rows) == 2:
        cam_first = law.order == "cam-first"
        if not cam_first:
            reg = (reg + rows[1]) % 5
        a, b = law.cam
        if reg == a:
            reg = b
        elif reg == b:
            reg = a
        if cam_first:
            reg += rows[1]
    return (reg + dial) % 5


class ProbeBelief(Belief):
    response = staticmethod(reading)

    def __init__(self, cams, marks, goal, disclosed):
        super().__init__(marks, goal, disclosed)
        self.laws = (
            (disclosed,)
            if disclosed
            else tuple(
                Assembly(cam=cam, order=order)
                for cam in cams
                for order in ("cam-first", "feed-first")
            )
        )


def manual(spec):
    return {
        "goal": spec.goal,
        "seal_marks": spec.seal_marks,
        "blanks": BLANKS,
        "dies": dict(zip(DIES, spec.die_values, strict=True)),
        "cam_options": spec.cam_options,
        "disclosed": spec.disclosed.model_dump() if spec.disclosed else None,
        "controls": "Take a blank and operate a die on it to stamp one row with that die's value. "
        "Each blank accepts one or two rows in order. You may reuse any die, even on the same "
        "blank. Zero counts as a row. The seal already carries its two rows in the order shown. "
        "Configure press with one dial from 0 to 4. It starts at 0. Operate press on a carried "
        "piece with at least one row to see its reading and fix it permanently. Each piece "
        "accepts one pressing. You may carry all three pieces.",
        "drive": "On each pressing the register starts with row 1. A one-row piece goes straight "
        "to the gauge. For a two-row piece the cam and feed each act once on the current register. "
        "The installed cam is one pair in cam_options. For a pair [a, b], the cam changes a to b "
        "and b to a, and passes every other register value through. The feed adds row 2 to the "
        "register modulo 5. In cam-first order, apply the cam to row 1, then add row 2. In "
        "feed-first order, add the rows modulo 5, then apply the cam. Every listed cam can have "
        "either order. The same cam and order serve both blanks and the seal for the entire job. "
        "When present, disclosed gives both. The gauge displays (final register + dial) modulo 5.",
        "finish": "Carry the pressed seal and call finish in workshop. Its reading must equal "
        "goal. A wrong seal ends the attempt at eligible finish. Changing the dial after pressing "
        "cannot change the impression.",
    }


def compiled(seed, theory, episode_id, options=GenerationOptions(), *, pressure=1):
    if pressure not in (1, 2):
        raise ValueError("two-blank press supports resource pressure 1 or 2")
    confirmation = options.probe_catalogue == "confirmation-v1"
    benches = CONFIRMATION_BENCHES if confirmation else BENCHES
    bench = benches[(seed // 16) % len(benches)]
    seal = bench.seals[(seed // 8) % 2]
    law = Assembly(cam=bench.cams[(seed // 2) % 4], order=("cam-first", "feed-first")[seed % 2])
    spec = Investigation(
        theory=theory,
        cam_options=bench.cams,
        die_values=bench.dies,
        seal_marks=seal,
        goal=bench.goal,
        disclosed=law if theory == 1 else None,
    )
    return workshop(
        FAMILY,
        episode_id,
        spec,
        law,
        {**dict.fromkeys(BLANKS, Piece()), "seal": Piece(marks=seal)},
        {"facility.txt": BRIEF, "press.json": json.dumps(manual(spec), sort_keys=True)},
        4 if theory == 1 else 12,
        DIES,
        certificate=options.model_dump(exclude_defaults=True), pressure=pressure, tight_budget=12,
    )


def generate_episode(
    seed, *, discovery_level, theory_level, planning_level, resource_pressure, verifier_secret,
    options=GenerationOptions(),
):
    axes = discovery_level, theory_level, planning_level, resource_pressure
    if any(type(n) is not int for n in (seed, *axes)) or axes[:3] not in ((2, 1, 0), (2, 3, 0)):
        raise ValueError("two-blank press supports D2, T1/T3, P0, R1/R2")
    if verifier_secret == "":
        raise ValueError("verifier secret must not be empty")
    public, meta, truth = compiled(seed, theory_level, secrets.token_hex(16), options, pressure=resource_pressure)
    return PrivateEpisode(
        public=public,
        rules={},
        machine_rules={},
        construction_seed=seed,
        investigation_truth=truth,
        generation_metadata=meta,
        verifier_secret=verifier_secret or secrets.token_hex(32),
    )


def validate_episode(episode):
    if type(episode.construction_seed) is not int:
        raise ValueError("two-blank press needs its construction seed")
    certificate = episode.generation_metadata.investigation_certificate or {}
    options = GenerationOptions(probe_catalogue=certificate.get("probe_catalogue", "pilot"))
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed,
            episode.public.investigation.data().theory,
            episode.public.episode_id,
            options, pressure=episode.generation_metadata.resource_pressure,
        ),
    )


def transform(artifact, machine, episode, instrument_settings=None):
    piece = artifact.data()
    if piece.dial is not None:
        raise ValueError("this piece has already been pressed")
    if machine in DIES:
        if artifact.id not in BLANKS or len(piece.marks) >= 2:
            raise ValueError("only an unpressed blank with an empty row accepts a die")
        value = episode.public.investigation.data().die_values[DIES.index(machine)]
        new = Piece(marks=(*piece.marks, value))
    else:
        if machine != "press" or not piece.marks:
            raise ValueError("the press requires at least one stamped row")
        (dial,) = instrument_settings
        value = reading(episode.investigation_truth.data(), piece.marks, dial)
        new = Piece(marks=piece.marks, dial=dial, reading=value)
    return artifact.model_copy(update={"payload": new.model_dump(mode="json")})


def belief(spec):
    spec = spec.data()
    return ProbeBelief(spec.cam_options, spec.seal_marks, spec.goal, spec.disclosed)


def expected(episode):
    spec = episode.public.investigation.data()
    return ((spec.goal - reading(episode.investigation_truth.data(), spec.seal_marks)) % 5,)


def physical_plan(episode):
    return shared.seal_plan(expected(episode))


def public_contract(spec):
    contract = two_row_contract(spec)
    contract["ontology"]["family"] = FAMILY
    return contract

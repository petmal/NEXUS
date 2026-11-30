"""The marking dies set a blank's marks once. The workshop press supplies its reading."""

from . import runtime as workshop
from .adaptive_generation import validate_episode as validate_episode
from .adaptive_laws import DIES, PressBelief, seal_reading
from .adaptive_schema import FAMILY, Specimen

# The exit, inventory, dial, and single-shot press protocol are shared with the introductory room.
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


def transform(artifact, machine, episode, instrument_settings=None):
    piece = artifact.data()
    if machine in DIES:
        if piece.marks is not None:
            raise ValueError("only a fresh blank accepts a marking die")
        new = Specimen(marks=DIES[machine])
    else:
        if machine != "press" or piece.marks is None or piece.dial is not None:
            raise ValueError("the press requires a marked piece that has never been pressed")
        (dial,) = instrument_settings
        law = episode.investigation_truth.data()
        spec = episode.public.investigation.data()
        passes = (spec.seal_passes or 1) if artifact.id == "seal" else 1
        new = Specimen(
            marks=piece.marks,
            dial=dial,
            reading=seal_reading(spec.layout, law, piece.marks, dial, passes),
        )
    return artifact.model_copy(update={"payload": new.model_dump(mode="json")})


def expected(episode):
    spec = episode.public.investigation.data()
    zero = seal_reading(
        spec.layout, episode.investigation_truth.data(), spec.seal_marks, 0, spec.seal_passes or 1
    )
    return ((spec.goal - zero) % 5,)


def physical_plan(episode):
    return workshop.seal_plan(expected(episode))


def belief(spec):
    data = spec.data()
    return PressBelief(
        data.layout, data.seal_marks, data.goal, data.disclosed, data.seal_passes or 1
    )


def measurement(record):
    if getattr(record.action, "machine", None) == "press":
        return workshop.measurement(record)
    return None


def measurement_features(item):
    return (
        tuple(DIES.values()).index(tuple(item.sample["marks"])) if item.calibration else 3,
        item.calibration,
    )


def public_contract(spec):
    contract = workshop.public_contract(spec)
    contract["ontology"]["family"] = FAMILY
    for row in contract["reference"]:
        if row["type"] in ("take", "drop"):
            row["example"]["artifact"] = "blank-1"
        elif row["type"] == "operate":
            row.update(
                description="Operate a die on a carried fresh blank to mark it permanently, "
                "or operate press on a carried, marked, unpressed piece to read it once.",
                example={"type": "operate", "machine": "press", "artifact": "seal"},
            )
    return contract

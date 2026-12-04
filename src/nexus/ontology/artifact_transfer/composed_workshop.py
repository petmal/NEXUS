"""Two stamps on one blank expose the order of the cam and feed inside the press."""

import json
import secrets

from nexus.generator.randomness import rng_for
from nexus.models.episode import PrivateEpisode

from .composed_laws import DIES, MECHANISMS, DriveBelief, fixtures, reading
from .composed_schema import FAMILY, Investigation, Piece
from .generation import validate_compiled, workshop
from . import runtime as shared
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

BRIEF = (
    "Carry the commissioned seal, press it to the required reading, and finish in the workshop. "
    "Read press.json for this two-row order. A single blank is available for calibration."
)


def manual(spec):
    return {
        "goal": spec.goal,
        "seal_marks": spec.seal_marks,
        "blank": "blank-1",
        "dies": dict(zip(DIES, spec.die_values, strict=True)),
        "installed_cam": spec.cam_mount,
        "disclosed": spec.disclosed.model_dump() if spec.disclosed else None,
        "controls": "Take blank-1 and operate a die on it to stamp one row with the value in "
        "dies. You may stamp a second row before pressing, including with the same die. "
        "Rows retain their order. Zero is a stamped value. The seal already has both rows "
        "in the order shown. Operate press once on a carried piece with one or two rows. "
        "It displays the reading and fixes the impression permanently. There is no preview. "
        "Configure press with one dial from 0 to 4. It starts at 0.",
        "drive": "A single row gives its stamped value. For two rows, the first value starts "
        "the register. The press then uses its cam and feed once each. The cam swaps the two "
        "register values named by installed_cam and leaves the others alone. The feed adds "
        "the second row value to the register modulo 5. The drive is assembled cam-first "
        "or feed-first for the entire job. A disclosed order, when present, identifies it. "
        "Every pressing starts afresh. The gauge adds the configured dial to the final "
        "register modulo 5, for either kind of piece.",
        "finish": "Carry the pressed seal and call finish in workshop. Its reading must equal "
        "goal. A wrong seal ends the attempt at eligible finish. Dial changes after pressing "
        "cannot change the impression. You can carry both pieces.",
    }


def compiled(seed, theory, episode_id):
    pair, member = divmod(seed, 2)
    bank = fixtures()
    cycle, index = divmod(pair, len(bank))
    mount, values, seal = bank[index]
    goal = (cycle + rng_for(index, FAMILY, "goal").randrange(5)) % 5
    law = MECHANISMS[member ^ rng_for(pair, FAMILY, "drive").randrange(2)]
    spec = Investigation(
        theory=theory,
        cam_mount=mount,
        die_values=values,
        seal_marks=seal,
        goal=goal,
        disclosed=law if theory == 1 else None,
    )
    return workshop(
        FAMILY,
        episode_id,
        spec,
        law,
        {"blank-1": Piece(), "seal": Piece(marks=seal)},
        {"facility.txt": BRIEF, "press.json": json.dumps(manual(spec), sort_keys=True)},
        4 if theory == 1 else 8,
        DIES,
    )


def generate_episode(
    seed, *, discovery_level, theory_level, planning_level, resource_pressure, verifier_secret
):
    axes = discovery_level, theory_level, planning_level, resource_pressure
    if any(type(n) is not int for n in (seed, *axes)) or axes not in ((2, 1, 0, 1), (2, 3, 0, 1)):
        raise ValueError("two-row workshop supports D2, T1/T3, P0, R1")
    if verifier_secret == "":
        raise ValueError("verifier secret must not be empty")
    public, meta, truth = compiled(seed, theory_level, secrets.token_hex(16))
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
        raise ValueError("two-row workshop needs its construction seed")
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed,
            episode.public.investigation.data().theory,
            episode.public.episode_id,
        ),
    )


def transform(artifact, machine, episode, instrument_settings=None):
    piece = artifact.data()
    spec = episode.public.investigation.data()
    if piece.dial is not None:
        raise ValueError("this piece has already been pressed")
    if machine in DIES:
        if artifact.id != "blank-1" or len(piece.marks) >= 2:
            raise ValueError("only an unpressed blank with an empty row accepts a die")
        new = Piece(marks=(*piece.marks, spec.die_values[DIES.index(machine)]))
    else:
        if machine != "press" or not piece.marks:
            raise ValueError("the press requires at least one stamped row")
        (dial,) = instrument_settings
        value = reading(spec.cam_mount, episode.investigation_truth.data(), piece.marks, dial)
        new = Piece(marks=piece.marks, dial=dial, reading=value)
    return artifact.model_copy(update={"payload": new.model_dump(mode="json")})


def belief(spec):
    data = spec.data()
    return DriveBelief(data.cam_mount, data.seal_marks, data.goal, data.disclosed)


def expected(episode):
    spec = episode.public.investigation.data()
    zero = reading(spec.cam_mount, episode.investigation_truth.data(), spec.seal_marks)
    return ((spec.goal - zero) % 5,)


def physical_plan(episode):
    return shared.seal_plan(expected(episode))


def measurement(record):
    if getattr(record.action, "machine", None) == "press":
        return shared.measurement(record)
    return None


def measurement_features(item):
    rows = item.sample["marks"]
    return (rows[0] if len(rows) == 1 else 5 + 5 * rows[0] + rows[1], item.calibration)


def public_contract(spec):
    contract = shared.public_contract(spec)
    contract["ontology"]["family"] = FAMILY
    for row in contract["reference"]:
        if row["type"] in ("take", "drop"):
            row["example"]["artifact"] = "blank-1"
        elif row["type"] == "operate":
            row.update(
                description="Operate a die to append a row to a carried unpressed blank, "
                "or operate press on a carried stamped piece once.",
                example={"type": "operate", "machine": "press", "artifact": "seal"},
            )
    return contract

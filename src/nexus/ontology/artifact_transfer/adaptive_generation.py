"""Matched routes and permanent specimen preparation in the press workshop."""

from functools import cache
from itertools import permutations, product
import json
import secrets

from nexus.generator.randomness import rng_for
from nexus.models.episode import PrivateEpisode

from .adaptive_laws import CAM_TABLES, LAWS, MARKS, ExperimentSearch, marking_dies, reading, seal_reading
from . import four_die
from .adaptive_schema import FAMILY, Investigation, Law, Layout, Specimen
from .generation import DESCRIPTION, validate_compiled, workshop

ROUTES = tuple(permutations(MARKS))

ORIGINAL_SEAL_PRESS = (
    "A blank makes one pass at the configured dial. The seal makes seal_passes internal "
    "passes in one operation. For each pass calculate the single-pass output at dial 0. "
    "The first such output becomes the carry. Before each later pass rotate the mark "
    "counts left: [ribs, bands, grooves] becomes [bands, grooves, ribs]. The layout "
    "and press settings stay fixed. The cam exchanges carry positions 2 and 3 and "
    "leaves 0, 1 and 4 alone. Add that cam output to the new single-pass output and "
    "reduce modulo 5 for the next carry. Add the configured dial to the final carry "
    "once and reduce modulo 5. Only the final reading appears."
)

AUTOMATIC_SEAL_PRESS = (
    "Choose the dial setting and operate the press once on the seal you are carrying. "
    "The press runs all the passes automatically. The seal_passes field gives the pass count. "
    "A calibration blank makes one pass at the configured dial. "
    "For the seal, the press uses the single-pass output at dial 0 on every pass. "
    "It stores the first output as the carry, a single number from 0 to 4. "
    "Before each later pass the press rotates the current mark counts one place left, "
    "so [ribs, bands, grooves] becomes [bands, grooves, ribs]. "
    "The layout, regime and coupling stay fixed. "
    "On each later pass, a part inside the press called the cam acts on the previous carry. "
    "It turns 2 into 3 and 3 into 2. A carry of 0, 1 or 4 passes through unchanged. "
    "The press adds the cam output to the single-pass output for the rotated marks "
    "and takes the remainder modulo 5 as the new carry. "
    "After the last pass it adds your dial setting to the carry once and displays "
    "the remainder modulo 5. Only this final reading is visible."
)


@cache
def cam_layouts(route):
    """Admit only fixtures where every mechanism needs its own dial at every pass count."""
    selector, zero, one = route
    choices = []
    for offset, sign in product(range(5), (-1, 1)):
        layout = Layout(
            selector=selector, response_zero=zero, response_one=one, offset=offset, sign=sign
        )
        for marks in product(range(1, 5), repeat=3):
            if all(
                len({seal_reading(layout, law, marks, 0, n) for law in LAWS}) == 4
                for n in (1, 2, 3, 6)
            ):
                choices.append((layout, marks))
    return tuple(choices)


def selection(seed, *, cam=False):
    pair, member = divmod(seed, 2)
    rng = rng_for(pair, FAMILY, "layout")
    selector, zero, one = ROUTES[pair % len(ROUTES)]
    layout = Layout(
        selector=selector,
        response_zero=zero,
        response_one=one,
        offset=rng.randrange(5),
        sign=rng.choice((-1, 1)),
    )
    marks = rng.choice(
        [
            m
            for m in product(range(1, 5), repeat=3)
            if len({reading(layout, law, m) for law in LAWS}) == len(LAWS)
        ]
    )
    goal = rng.randrange(5)
    regime = member ^ rng.randrange(2)
    couplings = (rng.randrange(2), rng.randrange(2))
    if cam:
        # The same fixture and truth are selected for all pass counts and controls.
        layout, marks = rng_for(pair, FAMILY, "seal-cam-v1").choice(
            cam_layouts((selector, zero, one))
        )
    return layout, marks, goal, Law(regime=regime, coupling=couplings[regime])


def records(spec, blanks):
    preview = (
        "Probe press on the carried fresh seal to see its reading without pressing it."
        if spec.target_preview
        else "The seal has no preview."
    )
    manual = {
        "goal": spec.goal,
        "mark_order": MARKS,
        "seal_marks": spec.seal_marks,
        "blanks": blanks,
        "dies": marking_dies(spec),
        "layout": spec.layout.model_dump(),
        "disclosed": spec.disclosed.model_dump() if spec.disclosed else None,
        "law": (
            "Every piece uses the same two press settings: regime and coupling are each 0 or 1. "
            "The layout names three marks. S is the count of its selector mark on the piece. "
            "R is the count of response_zero's mark in regime 0, or response_one's mark in "
            "regime 1. Output = (dial + offset + sign × (regime × S + coupling × R)) modulo 5, "
            "the remainder from 0 through 4. Offset and sign are listed in layout. "
            "A non-null disclosed record supplies both press settings."
        ),
        "controls": (
            "Take a blank and operate a marking die on it to apply that die's marks permanently. "
            "The die gives no press reading. Only a fresh blank accepts a die. The seal already "
            "has its marks. Configure press with one dial from 0 through 4; it starts at 0. "
            "Operate press on a carried, marked piece to read its output. Once pressed, a piece "
            "cannot be reset or pressed again, even if dropped and picked up. You may change the "
            "dial for the next piece. Calibration pieces have no preview. " + preview
        ),
        "finish": (
            "You may carry several pieces. Carry the pressed seal in workshop and call finish. "
            "Its reading must equal the goal. A wrong seal ends the attempt at eligible finish. "
            "Finishing without a carried, pressed seal spends a turn and does not test the dial."
        ),
    }
    blank_brief = ""
    if spec.seal_passes is not None:
        manual["seal_passes"] = spec.seal_passes
        manual["law"] = manual["law"].replace("Output =", "Single-pass output =")
        if spec.manual_version < 4:
            manual["seal_press"] = (
                ORIGINAL_SEAL_PRESS if spec.manual_version == 1 else AUTOMATIC_SEAL_PRESS
            )
        if spec.manual_version == 3:
            manual["blank_press"] = (
                "A marked calibration blank makes exactly one pass at your configured dial. "
                "The press immediately displays that single-pass output. "
                "Only the seal uses the seal_passes setting and the cam between passes."
            )
            blank_brief = " A calibration blank stops after one pass. The pass count applies only to the seal."
        if spec.manual_version >= 4:
            cam_text = (
                "A part called the cam changes the previous carry: 2 becomes 3, 3 becomes 2, "
                "and 0, 1 and 4 stay the same. "
            )
            if spec.workshop_mode:
                manual["cam_mountings"] = list(CAM_TABLES)
                cam_text = (
                    "A cam inside the press acts on the previous carry. It is factory-mounted "
                    "in one of two positions for this whole order. Mount 2-3 exchanges carry "
                    "values 2 and 3. Mount 1-2 exchanges 1 and 2. Each leaves all other values "
                    "alone. Every blank and the seal use the same installed mounting. "
                )
            manual["marking"] = (
                "The dies table lists the exact mark counts each die stamps in mark_order. "
                "A die can stamp more than one type of mark."
            )
            manual["blank_passes"] = spec.blank_passes
            manual["press_cycle"] = (
                "Operate the press once on the carried, marked piece. The press runs its entire "
                "cycle automatically. The first pass uses the piece's original mark counts. "
                "Each pass uses the single-pass output at dial 0. The first output becomes the "
                "carry, a number from 0 to 4. Before each later pass, rotate the mark counts "
                "one place left: [ribs, bands, grooves] becomes [bands, grooves, ribs]. "
                "The layout, regime and coupling stay fixed. " + cam_text +
                "Add the cam output to the new single-pass output modulo 5 for the new carry. "
                "After the last pass the press adds the configured dial once, modulo 5. "
                "Only this final reading appears. Each piece starts with its own fresh carry."
            )
            manual["seal_press"] = f"The seal runs {spec.seal_passes} passes of the press cycle."
            manual["blank_press"] = (
                "A marked blank stops after one pass. It displays the single-pass output at your dial."
                if spec.blank_passes == 1
                else f"A marked blank runs all {spec.blank_passes} passes of the same cycle as the seal."
            )
            blank_brief = f" {manual['blank_press']} {manual['seal_press']}"
    die_count = "four" if spec.workshop_mode else "three"
    return {
        "facility.txt": DESCRIPTION + f" The required seal output is {spec.goal}. In workshop, "
        f"the press stands beside {die_count} marking dies and {len(blanks)} blank calibration pieces. "
        "Each piece bears counts of ribs, bands and grooves after marking. The seal already "
        f"carries all three marks.{blank_brief} Read press.json for the layout and controls.",
        "press.json": json.dumps(manual, sort_keys=True),
    }


def compiled(
    seed, theory, preview, extra, episode_id, seal_passes=None, manual_version=1, blank_passes=None,
    workshop_mode=None, pressure=1,
):
    if pressure not in (1, 2) or (pressure == 2 and not workshop_mode):
        raise ValueError("R2 requires a four-die workshop")
    if theory == 1 and preview:
        raise ValueError("the direct preview control requires T3")
    faces = None
    if workshop_mode:
        layout, marks, goal, law, faces = four_die.select(seed, workshop_mode)
    else:
        layout, marks, goal, law = selection(seed, cam=seal_passes is not None)
    spec = Investigation(
        workshop_mode=workshop_mode, die_faces=faces,
        theory=theory,
        seal_passes=seal_passes,
        blank_passes=blank_passes,
        manual_version=manual_version if seal_passes is not None else 1,
        goal=goal,
        seal_marks=marks,
        layout=layout,
        target_preview=preview,
        extra_blank=extra,
        disclosed=law if theory == 1 else None,
    )
    blanks = ("blank-1", "blank-2", "blank-3") if extra else ("blank-1", "blank-2")
    pieces = {name: Specimen() for name in blanks}
    pieces["seal"] = Specimen(marks=marks)
    upper = 4 if theory == 1 else 5 if preview else 10
    certificate = {}
    if workshop_mode:
        search = ExperimentSearch(spec)
        candidates = (law,) if theory == 1 else search.laws
        depth = search.minimum_blanks(candidates, 3)
        upper = 4 + 3 * depth if depth is not None else None
        certificate = {"workshop_mode": workshop_mode, "minimum_worst_case_blanks": depth,
                       "guaranteed_within_blank_budget": depth is not None}
        if workshop_mode == "catalogue":
            certificate["catalogue_version"] = four_die.CATALOGUE_VERSION
    return workshop(
        FAMILY, episode_id, spec, law, pieces, records(spec, blanks), upper, marking_dies(spec),
        certificate=certificate, pressure=pressure,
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
    if any(type(n) is not int for n in (seed, *axes)) or (discovery_level != 2 or theory_level not in (1, 3) or planning_level != 0):
        raise ValueError("adaptive artifact transfer supports T1/T3, D2, P0, R1 (four dies also support R2)")
    if verifier_secret == "":
        raise ValueError("verifier secret must not be empty")
    public, meta, truth = compiled(
        seed,
        theory_level,
        options.target_preview,
        options.extra_blank,
        secrets.token_hex(16),
        options.seal_passes,
        options.manual_version,
        options.blank_passes,
        options.workshop_mode, resource_pressure,
    )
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
    spec = episode.public.investigation.data()
    if type(episode.construction_seed) is not int:
        raise ValueError("missing workshop construction seed")
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed,
            spec.theory,
            spec.target_preview,
            spec.extra_blank,
            episode.public.episode_id,
            spec.seal_passes,
            spec.manual_version,
            spec.blank_passes,
            spec.workshop_mode, episode.generation_metadata.resource_pressure,
        ),
    )

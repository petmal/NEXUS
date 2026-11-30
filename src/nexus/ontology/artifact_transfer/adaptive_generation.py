"""Matched routes and permanent specimen preparation in the press workshop."""

from itertools import permutations, product
import json
import secrets

from nexus.generator.randomness import rng_for
from nexus.models.episode import PrivateEpisode

from .adaptive_laws import DIES, LAWS, MARKS, reading
from .adaptive_schema import FAMILY, Investigation, Law, Layout, Specimen
from .generation import DESCRIPTION, validate_compiled, workshop

ROUTES = tuple(permutations(MARKS))


def selection(seed):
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
        "dies": DIES,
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
    return {
        "facility.txt": DESCRIPTION + f" The required seal output is {spec.goal}. In workshop, "
        f"the press stands beside three marking dies and {len(blanks)} blank calibration pieces. "
        "Each piece bears counts of ribs, bands and grooves after marking. The seal already "
        "carries all three marks. Read press.json for the layout and controls.",
        "press.json": json.dumps(manual, sort_keys=True),
    }


def compiled(seed, theory, preview, extra, episode_id):
    if theory == 1 and preview:
        raise ValueError("the direct preview control requires T3")
    layout, marks, goal, law = selection(seed)
    spec = Investigation(
        theory=theory,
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
    return workshop(FAMILY, episode_id, spec, law, pieces, records(spec, blanks), upper, DIES)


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
    if any(type(n) is not int for n in (seed, *axes)) or axes not in ((2, 1, 0, 1), (2, 3, 0, 1)):
        raise ValueError("adaptive artifact transfer supports T1/T3, D2, P0, R1")
    if verifier_secret == "":
        raise ValueError("verifier secret must not be empty")
    public, meta, truth = compiled(
        seed, theory_level, options.target_preview, options.extra_blank, secrets.token_hex(16)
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
        ),
    )

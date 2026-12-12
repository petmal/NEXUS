"""Exact matched census of first and recurring pickups in the proposed three-lab core."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import asdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import ceil
import json
from multiprocessing import get_context
from pathlib import Path

from three_lab_physics import (
    LAWS,
    earliest_continuous,
    flight,
    jobs,
    pickup_increment,
    ring_reading,
    schedules,
    passage,
    transfer_speed,
    steady_period,
)

SCENARIOS = (
    (F(1, 2), 16),
    (F(1), 8),
    *((a, life) for a in (F(1), F(3, 2), F(2)) for life in (16, 32, 64)),
)
ALL = (1 << len(LAWS)) - 1
NAMES = ("fresh", "follow", "orbit", "capture")
LABS = {"ring": (0, 1), "orbit": (2,), "capture": (3,)}


def groups(columns):
    by_reading = defaultdict(int)
    for i, law in enumerate(LAWS):
        by_reading[tuple(law[j] for j in columns)] |= 1 << i
    return tuple(by_reading.values())


def observable_axes():
    """Check that four real readings attain the finite-family information upper bounds."""
    by_law = []
    for kind, retention, orbit, uptake in LAWS:
        fresh = ring_reading(kind, retention, (1,), 1, 2, 1)
        follow = ring_reading(kind, retention, (1,), 1, 3, -1, preparation=(2, 1, 0))
        steady = steady_period(2, 2, 2, 1, orbit)
        straight = 2 / (1 + pickup_increment(F(2), uptake))
        by_law.append((fresh, follow, steady, straight))
    for cols in ((0,), (0, 1), (2,), (3,)):
        observed = defaultdict(int)
        for i, readings in enumerate(by_law):
            observed[tuple(readings[j] for j in cols)] |= 1 << i
        assert set(observed.values()) == set(groups(cols))
    return len(set(by_law))


def maximal(masks):
    kept = []
    for mask in sorted(set(masks), key=lambda m: (-m.bit_count(), m)):
        if mask and all(mask & prior != mask for prior in kept):
            kept.append(mask)
    return tuple(sorted(kept))


PARTS = tuple(groups((i,)) for i in range(4))


@cache
def decision(masks, domain=ALL):
    @cache
    def solve(known, used, budget):
        if any(known & m == known for m in masks):
            return (0,) * known.bit_count(), ("leaf", known.bit_count())
        if budget == 0:
            return None
        choices = []
        for i, (left, right) in enumerate(PARTS):
            if used & (1 << i) or (i == 1 and not used & 1):
                continue
            children = [
                solve(known & m, used | (1 << i), budget - 1) for m in (left, right) if known & m
            ]
            if any(child is None for child in children):
                continue
            depths = tuple(sorted((d + 1 for ds, _ in children for d in ds), reverse=True))
            tree = (NAMES[i], tuple(sorted((t for _, t in children), key=repr)))
            choices.append(((sum(depths), depths), tree))
        if not choices:
            return None
        cost = min(c for c, _ in choices)
        trees = tuple(sorted((t for c, t in choices if c == cost), key=repr))
        return cost[1], ("choose", trees)

    for budget in range(5):
        solution = solve(domain, 0, budget)
        if solution is not None:
            depths, tree = solution
            return list(depths), digest(repr(tree))
    raise ValueError("no guaranteed four-reading policy")


def digest(value):
    return sha256(value.encode()).hexdigest()[:24]


def best(masks, group):
    return max(((group & m).bit_count() for m in masks), default=0)


def pair_witnesses(masks, missing, domain):
    seen = 0
    keep = tuple(i for i in range(4) if i not in missing)
    for group in groups(keep):
        members = [1 << i for i in range(len(LAWS)) if group & domain & (1 << i)]
        for a, b in combinations(members, 2):
            pair = a | b
            if not any(m & pair == pair for m in masks):
                seen |= pair
    return seen


def wins(job, scenarios):
    """Enumerate emissions with the largest physical lifetime once per aperture."""
    limits = {a: max(life for w, life in scenarios if w == a) for a, _ in scenarios}
    tables = {a: defaultdict(list) for a in limits}
    for i, (kind, retention, orbit, uptake) in enumerate(LAWS):
        for gap in range(1, max(limits.values()) + 1):
            shot = flight(job.mount, job.length, job.positive, job.negative, kind, retention, gap)
            if shot is None:
                continue
            for aperture, table in tables.items():
                if gap > limits[aperture]:
                    continue
                for action, lap, frozen, launch in schedules(
                    job, shot, gap, orbit, uptake, aperture
                ):
                    table[gap].append((action, lap, i, shot.overtook, frozen, launch))
    return tables


def assess(events, rule, domain=ALL):
    actions, gap_masks = defaultdict(int), defaultdict(int)
    early, late, over, ordinary = 0, 0, 0, 0
    frozen_fit = launch_fit = 0
    earliest = {}
    for action, lap, i, overtook, frozen, launch in events:
        bit = 1 << i
        if not domain & bit:
            continue
        earliest[i] = min(earliest.get(i, lap), lap)
        if frozen is not None and (rule == "recurring" or frozen == 0):
            frozen_fit |= bit
        if launch is not None and (rule == "recurring" or launch == 0):
            launch_fit |= bit
        actions[action] |= bit
        gap_masks[action[1] - action[0]] |= bit
        if lap:
            late |= bit
        else:
            early |= bit
        if overtook:
            over |= bit
        else:
            ordinary |= bit
    masks = maximal(actions.values())
    possible = early | late
    row = dict(
        solved=possible.bit_count(),
        early_only=(early & ~late).bit_count(),
        later_only=(late & ~early).bit_count(),
        both=(early & late).bit_count(),
        any_overtake=over.bit_count(),
        only_overtake=(over & ~ordinary).bit_count(),
        signature=digest(str(masks)),
        eligible=possible == domain,
        wins=sum(m.bit_count() for m in actions.values()),
        blind=best(masks, domain),
        fixed_gap=best(gap_masks.values(), domain),
    )
    row.update(
        frozen_overlap=frozen_fit.bit_count(),
        launch_overlap=launch_fit.bit_count(),
        earliest_pass=dict(sorted(Counter(earliest.values()).items())),
    )
    if row["eligible"]:
        depths, tree = decision(masks, domain)
        row.update(depth=depths[0], leaf_depth=depths, tree=tree)
        witnesses = []
        for lab, omitted in LABS.items():
            known = tuple(i for i in range(4) if i not in omitted)
            row["without_" + lab] = sum(best(masks, group) for group in groups(known))
            witness = pair_witnesses(masks, omitted, domain)
            witnesses.append(witness)
            row["witness_" + lab] = witness.bit_count()
        row["without_follow"] = sum(best(masks, g) for g in groups((0, 2, 3)))
        row["hard"] = all(witnesses)
        row["all_witness_worlds"] = (witnesses[0] & witnesses[1] & witnesses[2]).bit_count()
    return row


# Subcatalogues share the same jobs, apparatus, clocks and physical parameters.
DOMAINS = {
    "literal": groups((0,))[0] & groups((3,))[0],
    "fixed_exchange": groups((0,))[0],
    "fixed_uptake": groups((3,))[0],
}


def rival_check(job, events, aperture, life):
    """A continuous pickup law equal on every permitted capture-bench measurement."""
    actual = defaultdict(set)
    for clocks, _, idx, *_ in events:
        actual[idx].add(clocks)
    changed = co_solvable = disjoint = 0
    for idx, (kind, retention, orbit, uptake) in enumerate(LAWS):
        alternative = actual[idx].copy()
        different = False
        for gap in range(1, life + 1):
            shot = flight(job.mount, job.length, job.positive, job.negative, kind, retention, gap)
            if shot is None or shot.impact >= 1:
                continue
            # A below-range impact transfers a fraction v of the normal increment.
            u = transfer_speed(
                job.diameter, job.spin, job.count, orbit, uptake, shot.impact, job.positive_count
            )
            different = True
            u -= (1 - shot.impact) * pickup_increment(shot.impact, uptake)
            initial = job.circumference / job.period
            delta = gap + shot.negative_time - shot.positive_time
            for start in range(
                max(0, ceil(job.period - shot.positive_time)),
                ceil(job.period + aperture / initial - shot.positive_time),
            ):
                offset = initial * (start + shot.positive_time - job.period)
                if passage(offset, delta, u, job.circumference, aperture) is not None:
                    alternative.add((start, start + gap))
                else:
                    alternative.discard((start, start + gap))
        changed += different
        co_solvable += bool(actual[idx] and alternative)
        disjoint += bool(actual[idx] and alternative and actual[idx].isdisjoint(alternative))
    return {
        "tested": len(LAWS),
        "below_range_impact": changed,
        "co_solvable": co_solvable,
        "disjoint_despite_identical_labs": disjoint,
    }


def run_card(job):
    scenarios = ((F(3, 2), 32),) if job.negative == 1 else SCENARIOS
    tables = wins(job, scenarios)
    result, witnesses, controls = {}, {}, {}
    rival = {}
    for aperture, life in scenarios:
        events = [e for gap, entries in tables[aperture].items() if gap <= life for e in entries]
        first = [e for e in events if e[1] == 0]
        for rule, entries in (("first", first), ("recurring", events)):
            result[(str(aperture), life, rule)] = assess(entries, rule)
            if aperture == F(3, 2) and life == 32:
                for label, domain in DOMAINS.items():
                    controls[label, rule] = assess(entries, rule, domain)
        if (
            aperture == F(3, 2)
            and life == 32
            and result[(str(aperture), life, "recurring")]["eligible"]
        ):
            rival = rival_check(job, events, aperture, life)
            first_laws = {e[2] for e in first}
            for label, subset in (
                ("later_only", [e for e in events if e[1] and e[2] not in first_laws]),
                ("winning_overtake", [e for e in events if e[3]]),
            ):
                if subset:
                    action, lap, idx, *_ = min(subset, key=lambda e: (e[1], e[0], e[2]))
                    witnesses[label] = dict(
                        job=asdict(job), law=LAWS[idx], clocks=action, later_revolutions=lap
                    )
    continuous = {}
    for minimum in (0, 1):
        ct = Counter()
        base = (str(F(3, 2)), 32)
        digital = {
            e[2] for gap, es in tables[F(3, 2)].items() if gap <= 32 for e in es if e[1] == 0
        }
        for i, law in enumerate(LAWS):
            k = earliest_continuous(job, law, F(3, 2), 32, minimum)
            key = "unwinnable" if k is None else ("first" if k == 0 else "later_only")
            ct[key] += 1
            if i in digital:
                assert k == 0
            if result[(*base, "recurring")]["eligible"]:
                ct["eligible_" + key] += 1
                if minimum == 0 and key == "later_only" and "physical_later_only" not in witnesses:
                    choices = [
                        e
                        for gap, entries in tables[F(3, 2)].items()
                        if gap <= 32
                        for e in entries
                        if e[2] == i
                    ]
                    action, lap, *_ = min(choices, key=lambda e: (e[1], e[0]))
                    witnesses["physical_later_only"] = dict(
                        job=asdict(job), law=law, clocks=action, later_revolutions=lap
                    )
                if i not in digital:
                    ct["integer_later_only_now_" + key] += 1
        continuous[minimum] = ct
    # These fields make the targeted public catalogue selectable from the per-card CSV.
    row = result[("3/2", 32, "recurring")]
    row["continuous_later_only_worlds"] = continuous[0]["later_only"]
    row["physical_late_catalogue"] = row["eligible"] and row["continuous_later_only_worlds"] > 0
    return job, result, witnesses, controls, rival, continuous


def count_values(rows, key):
    return dict(sorted(Counter(r[key] for r in rows).items()))


def summary(rows, domain=ALL):
    eligible = [r for r in rows if r["eligible"]]
    out = dict(
        cards=len(rows),
        worlds=domain.bit_count() * len(rows),
        solved=sum(r["solved"] for r in rows),
        raw_structures=len({r["signature"] for r in rows}),
        eligible_cards=len(eligible),
        later_only_raw=sum(r["later_only"] for r in rows),
        any_overtake_raw=sum(r["any_overtake"] for r in rows),
    )
    if not eligible:
        return out
    unique = {r["signature"]: r for r in eligible}
    out.update(
        eligible_worlds=len(eligible) * domain.bit_count(),
        structures=len(unique),
        optimal_tree_shapes=len({r["tree"] for r in eligible}),
        depth_by_card=count_values(eligible, "depth"),
        depth_by_structure=count_values(unique.values(), "depth"),
        leaf_depth_worlds=dict(
            sorted(Counter(d for r in eligible for d in r["leaf_depth"]).items())
        ),
        all_three_cards=sum(r["hard"] for r in eligible),
        earliest_pass_worlds=dict(
            sorted(sum((Counter(r["earliest_pass"]) for r in eligible), Counter()).items())
        ),
    )
    for key in (
        "blind",
        "fixed_gap",
        "without_ring",
        "without_orbit",
        "without_capture",
        "witness_ring",
        "witness_orbit",
        "witness_capture",
        "all_witness_worlds",
        "later_only",
        "early_only",
        "both",
        "any_overtake",
        "only_overtake",
        "wins",
        "frozen_overlap",
        "launch_overlap",
        "without_follow",
    ):
        out[key] = sum(r[key] for r in eligible)
    return out


def census(workers, cards_path=None):
    assert observable_axes() == len(LAWS)
    if workers == 1:
        all_cards = [run_card(job) for job in jobs((1, 3, 5))]
    else:
        with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
            all_cards = list(pool.map(run_card, jobs((1, 3, 5)), chunksize=4))
    by_card = [r for r in all_cards if r[0].negative != 1]
    results = {}
    for aperture, life in SCENARIOS:
        key = (str(aperture), life)
        paired = [(r[(*key, "first")], r[(*key, "recurring")]) for _, r, *_ in by_card]
        results[f"aperture={aperture},lifetime={life}"] = {
            "first": summary([a for a, _ in paired]),
            "recurring": summary([b for _, b in paired]),
            "recurring_on_first_eligible": summary([b for a, b in paired if a["eligible"]]),
        }
    examples = {}
    for _, _, witnesses, *_ in all_cards:
        for key, value in witnesses.items():
            examples.setdefault(key, value)
    if cards_path:
        flat = []
        for job, bundles, *_ in all_cards:
            for (aperture, life, rule), row in bundles.items():
                flat.append(dict(**asdict(job), aperture=aperture, lifetime=life, rule=rule, **row))
        with cards_path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, sorted(set().union(*(r.keys() for r in flat))))
            writer.writeheader()
            writer.writerows(flat)
    tracks = {(j.mount, j.length, j.positive, j.negative) for j in jobs()}
    ordering = {}
    for life in sorted({life for _, life in SCENARIOS}):
        total = passed = diverted = 0
        for track in tracks:
            for kind, retention in sorted(set(law[:2] for law in LAWS)):
                for gap in range(1, life + 1):
                    shot = flight(*track, kind, retention, gap)
                    total += 1
                    diverted += shot is None
                    passed += shot is not None and shot.overtook
        ordering[life] = dict(trials=total, negative_first_at_a_coil=passed, diverted=diverted)

    def compare(cards):
        key = ("3/2", 32)
        paired = [(r[(*key, "first")], r[(*key, "recurring")]) for _, r, *_ in cards]
        controls = {
            label: {
                rule: summary([c[label, rule] for _, _, _, c, *_ in cards], domain)
                for rule in ("first", "recurring")
            }
            for label, domain in DOMAINS.items()
        }
        return dict(
            first=summary([a for a, _ in paired]),
            recurring=summary([b for _, b in paired]),
            recurring_on_first_eligible=summary([b for a, b in paired if a["eligible"]]),
            physical_late_catalogue=summary(
                [
                    entry[1][(*key, "recurring")]
                    for entry in cards
                    if entry[-1][0]["eligible_later_only"]
                ]
            ),
            capture_rival=sum((Counter(entry[-2]) for entry in cards), Counter()),
            continuous_clock={
                str(m): sum((entry[-1][m] for entry in cards), Counter()) for m in (0, 1)
            },
            law_controls=controls,
        )

    speed_cohorts = {
        name: compare([r for r in all_cards if r[0].negative in velocities])
        for name, velocities in (
            ("original", (3, 5)),
            ("slow", (1,)),
            ("held_out_fast", (5,)),
            ("combined", (1, 3, 5)),
        )
    }
    return dict(
        version="three-lab-passages-v1",
        matched_speed_cohorts=speed_cohorts,
        installations=len(LAWS),
        scenarios=results,
        crossing_order=ordering,
        examples=examples,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cards", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(census(args.workers, args.cards), indent=2) + "\n")

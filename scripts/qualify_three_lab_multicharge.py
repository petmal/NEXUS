"""Qualify core jobs against a capture kick divided by the packet's initial charge count."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import ceil
import json
from pathlib import Path

from qualify_three_lab_passages import ALL, decision, maximal, pair_witnesses
from three_lab_physics import LAWS, flight, jobs, pickup_increment, steady_period
from nexus.ontology.three_lab.installation import (
    INLET_LENGTH,
    LIFETIME,
    catalogue,
    installation,
    winners,
)

CATALOGUE = (
    Path(__file__).resolve().parents[1] / "src/nexus/ontology/three_lab/multi-charge-catalogue.json"
)
COLUMNS = [
    "slots",
    "segment_length",
    "positive_speed",
    "negative_speed",
    "diameter",
    "spin",
    "negative_count",
    "positive_count",
]


def schedules(job, p, bits):
    """Enumerate both predictions independently of the live pickup and winner functions."""
    kind, retention, orbit, uptake = bits
    c = job.circumference
    period = steady_period(p, job.count, job.diameter, job.spin, orbit)
    initial_speed = c / period
    balanced = c / steady_period(p + 1, job.count, job.diameter, job.spin, orbit)
    actual, inertia = set(), set()
    for gap in range(1, LIFETIME + 1):
        path = flight(job.mount, job.length, job.positive, job.negative, kind, retention, gap)
        if path is None:
            continue
        interval = gap + path.negative_time - path.positive_time
        kick = pickup_increment(path.impact, uptake)
        start = max(0, ceil(period - path.positive_time))
        stop = ceil(period + INLET_LENGTH / initial_speed - path.positive_time)
        for pos in range(start, stop):
            offset = (pos + path.positive_time - period) * initial_speed
            for speed, accepted in ((balanced + kick, actual), (balanced + kick / p, inertia)):
                first_open = (F(c, 2) - offset) / speed
                if (
                    interval >= first_open
                    and (interval - first_open) % (c / speed) < INLET_LENGTH / speed
                ):
                    accepted.add((pos, pos + gap))
    return actual, inertia


def open_card(wins, indexes):
    """Group clocks by the installations they solve after the work order opens."""
    masks, normalized = defaultdict(int), defaultdict(int)
    for local, i in enumerate(indexes):
        for clocks in wins[i]:
            masks[clocks] |= 1 << i
            normalized[clocks] |= 1 << local
    best_blind = max(mask.bit_count() for mask in masks.values())
    domain = sum(1 << i for i in indexes)
    leaves, _ = decision(maximal(masks.values()), domain)
    return maximal(normalized.values()), best_blind, leaves


def without_period(expected):
    """Re-score exactly the same installations with both orbit responses on one card."""
    signatures, depths, worst = set(), Counter(), Counter()
    blind_wins = orbit_required = 0
    for wins in expected:
        masks, blind, leaves = open_card(wins, range(len(LAWS)))
        signatures.add(masks)
        depths.update(leaves)
        worst[max(leaves)] += 1
        blind_wins += blind
        orbit_required += pair_witnesses(masks, (2,), ALL).bit_count()
    return {
        "public_cards": len(expected),
        "structures": len(signatures),
        "worlds": len(LAWS) * len(expected),
        "best_blind_wins": blind_wins,
        "cards_by_worst_case_readings": dict(sorted(worst.items())),
        "worlds_by_optimal_readings": dict(sorted(depths.items())),
        "worlds_with_disjoint_orbit_alternative": orbit_required,
    }


def qualify_grid():
    rows, expected = [], []
    counts, structures, depths = Counter(), set(), Counter()
    blind_wins = 0
    for job in jobs((1, 3)):
        for p in (2, 3):
            counts[p, "examined"] += 1
            wins = []
            for bits in LAWS:
                actual, rival = schedules(job, p, bits)
                if not actual or not rival or not actual.isdisjoint(rival):
                    break
                wins.append(actual)
            if len(wins) != len(LAWS):
                continue
            counts[p, "disjoint"] += 1
            cards = []
            # Preserve the original selection with a measured period (briefings 4 and 5).
            for orbit in (0, 1):
                indexes = [i for i, bits in enumerate(LAWS) if bits[2] == orbit]
                signature, best_blind, leaves = open_card(wins, indexes)
                if best_blind > 2 or max(leaves) != 3:
                    break
                cards.append((signature, best_blind, leaves))
            if len(cards) != 2:
                continue
            rows.append(
                [
                    list(job.mount),
                    job.length,
                    job.positive,
                    job.negative,
                    job.diameter,
                    job.spin,
                    job.count,
                    p,
                ]
            )
            expected.append(wins)
            counts[p, "selected"] += 1
            for signature, blind, leaves in cards:
                structures.add(signature)
                blind_wins += blind
                depths.update(leaves)
    report = {
        "by_positive_count": {
            p: {k: counts[p, k] for k in ("examined", "disjoint", "selected")} for p in (2, 3)
        },
        "public_cards": 2 * len(rows),
        "structures": len(structures),
        "worlds": len(LAWS) * len(rows),
        "best_blind_wins": blind_wins,
        "worlds_by_optimal_readings": dict(sorted(depths.items())),
    }
    report["without_starting_period"] = without_period(expected)
    return {"columns": COLUMNS, "jobs": rows}, expected, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the packaged selection")
    args = parser.parse_args()
    data, expected, report = qualify_grid()
    if args.write:
        lines = ",\n".join("    " + json.dumps(row) for row in data["jobs"])
        CATALOGUE.write_text(
            '{\n  "columns": ' + json.dumps(COLUMNS) + ',\n  "jobs": [\n' + lines + "\n  ]\n}\n"
        )
    elif data != json.loads(CATALOGUE.read_text()):
        raise ValueError("packaged multi-charge catalogue differs from the qualification")
    for orbit in (0, 1, None):
        cards = catalogue(multi_charge=True, orbit=orbit)[len(catalogue()) :]
        for job, schedules_by_law in zip(cards, expected, strict=True):
            for bits, clock_pairs in zip(LAWS, schedules_by_law, strict=True):
                if orbit in (None, bits[2]) and winners(job, installation(bits)) != clock_pairs:
                    raise ValueError(
                        f"live and independently enumerated schedules disagree for {job} {bits}"
                    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

"""Independent physical checks of the lab-to-core qualification and frozen census."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
import json
from math import comb, gcd
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[2]
API = runpy.run_path(str(ROOT / "scripts/qualify_lab_core.py"))
FROZEN = ROOT / "docs/research/lab-core-census.json"


def test_lab_and_core_are_disjoint_and_every_target_has_one_minimum_batch():
    lab = set(API["LAB"])
    assert len(API["JOBS"]) == 240
    for point in API["CORE"]:
        assert point not in lab and max(point) > max(max(p) for p in lab)
    for law in API["surfaces"]():
        for job in API["JOBS"]:
            a, b = (law.strength(p) for p in job)
            left, right = API["recipe"](law.strength, job)
            assert 1 <= min(left, right) <= max(left, right) <= 64
            assert left * a == right * b
            assert gcd(left, right) == 1
            assert API["reading"](law.strength, (*job, left, right)) == 0


def test_matched_controls_distinguish_interaction_from_meter_effects():
    def separate(p):
        return sum(p) - 1

    def interacting(p):
        return p[0] * p[1]

    for axis_stock in [p for p in API["LAB"] if 1 in p]:
        assert separate(axis_stock) == interacting(axis_stock)
    diagnostic = ((2, 2), (1, 1), 1, 1)
    assert [API["reading"](fn, diagnostic) for fn in (separate, interacting)] == [2, 3]
    job = ((4, 2), (1, 4))
    assert [API["recipe"](fn, job) for fn in (separate, interacting)] == [(4, 5), (1, 2)]
    assert API["recipe"](interacting, ((4, 2), (1, 5))) == (5, 8)


def test_depth_histogram_from_raw_observations_and_transfer_vectors():
    laws = API["surfaces"]()
    cards = API["CARDS"]
    tasks = API["JOBS"]
    # Use the ratio of physical strengths, not the qualification's law IDs as terminal labels.
    signatures = []
    for law in laws:
        signatures.append(
            tuple(
                (
                    law.strength(p) // gcd(law.strength(p), law.strength(q)),
                    law.strength(q) // gcd(law.strength(p), law.strength(q)),
                )
                for p, q in tasks
            )
        )
    obs = [[n * f.strength(p) - m * f.strength(q) for f in laws] for p, q, n, m in cards]

    @cache
    def depth(rows, remaining):
        if all(signatures[r] == signatures[rows[0]] for r in rows):
            return 0
        best = 10
        for c in remaining:
            parts = defaultdict(list)
            for r in rows:
                parts[obs[c][r]].append(r)
            if len(parts) > 1:
                tail = tuple(k for k in remaining if k != c)
                best = min(best, 1 + max(depth(tuple(g), tail) for g in parts.values()))
        return best

    counts = Counter()
    for bench in combinations(range(len(cards)), 5):
        d = depth(tuple(range(len(laws))), bench)
        counts[str(d) if d < 10 else "unresolved"] += 1
    assert dict(counts) == json.loads(FROZEN.read_bytes())["extended"]["all"]["benches_by_depth"]


def test_unrestricted_mixture_fingerprint_and_extrapolation_counterexample():
    laws = API["surfaces"]()
    assert len({12 * law.strength((3, 1)) - law.strength((3, 3)) for law in laws}) == 18

    assert len({3 * law.strength((3, 3)) - 2 * law.strength((1, 3)) for law in laws}) == 18

    def rival(p):
        x, y = p
        return x * y + (x - 1) * (x - 2) * (x - 3) // 6

    for p in API["LAB"]:
        assert rival(p) == p[0] * p[1]
    assert rival((4, 1)) == 5
    assert API["recipe"](rival, ((4, 2), (1, 4))) == (4, 9)


def test_seven_raw_observations_transfer_to_every_level_five_job():
    cards = [((x, y), (1, 1), 1, 1) for x, y in ((2, 1), (3, 1), (1, 2), (1, 3), (2, 2))]
    jobs = [j for j in API["JOBS"] if all(5 in p for p in j)]
    count = 0
    free_batch_readings = set()
    for law, k, t in product(API["surfaces"](), (0, 1), (0, 1)):

        def physical(p):
            return law.strength(p) + k * comb(p[0] - 1, 3) + t * comb(p[1] - 1, 3)

        free_batch_readings.add(
            (3 * physical((3, 3)) - 2 * physical((1, 3)), 2 * physical((4, 1)) - physical((1, 4)))
        )
        # Independent finite differences, without the catalogue solver or its matrix inverse.
        a, r, b, s, mixed = (API["reading"](physical, c) for c in cards)

        def base(p):
            u, v = p[0] - 1, p[1] - 1
            return (
                1
                + a * u
                + b * v
                + (r - 2 * a) * comb(u, 2)
                + (s - 2 * b) * comb(v, 2)
                + (mixed - a - b) * u * v
            )

        dx, dy = (
            API["reading"](physical, (p, (1, 1), 1, 1)) + 1 - base(p) for p in ((4, 1), (1, 4))
        )

        def recovered(p):
            return base(p) + dx * comb(p[0] - 1, 3) + dy * comb(p[1] - 1, 3)

        for job in jobs:
            n, m = API["recipe"](recovered, job)
            assert 0 < n <= 64 and 0 < m <= 64 and gcd(n, m) == 1
            assert API["reading"](physical, (*job, n, m)) == 0
            count += 1
    assert count == 5184
    assert len(free_batch_readings) == 72


def test_range_lab_depth_with_both_necessary_checks_taken_first():
    base_cards = API["CARDS"]
    laws = [law for base in API["surfaces"]() for law in API["range_laws"](base)]
    # Both range bits can affect unseen targets. No original cartridge sees either bit.
    # Once both checks have been taken, which original load completes identification?
    groups = defaultdict(list)
    for i, law in enumerate(laws):
        groups[law.strength((4, 1)), law.strength((1, 4))].append(i)
    readings = [[API["reading"](law.strength, card) for law in laws] for card in base_cards]

    def identifies(group, subset):
        return len({tuple(readings[c][i] for c in subset) for i in group}) == len(group)

    counts = Counter()
    for bench in combinations(range(len(base_cards)), 5):
        if API["inverse"](tuple(API["design_row"](base_cards[i]) for i in bench)) is None:
            continue
        if all(any(identifies(group, (c,)) for c in bench) for group in groups.values()):
            counts["3"] += 1
        else:
            assert any(
                all(identifies(group, pair) for group in groups.values())
                for pair in combinations(bench, 2)
            )
            counts["4"] += 1
    assert counts == {"3": 599, "4": 5}
    assert (
        dict(counts)
        == json.loads(FROZEN.read_bytes())["range_checks_unknown_law"]["all"]["benches_by_depth"]
    )


@pytest.mark.slow
def test_exact_census_is_reproducible():
    assert json.loads(json.dumps(API["report"]())) == json.loads(FROZEN.read_bytes())

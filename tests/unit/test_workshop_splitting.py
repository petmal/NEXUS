"""Independent scan-level checks for the offline missing-fragment experiment."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product
import json
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[2]
API = runpy.run_path(str(ROOT / "scripts/qualify_workshop_splitting.py"))


@pytest.mark.parametrize("dim,selective", tuple(product((2, 3), (False, True))))
def test_scan_conservation_candidate_privacy_and_compression(dim, selective):
    for target, field in product(API["STOCK"], range(2)):
        laws = API["installations"](dim, selective, target, field)
        visible, tray = API["commission"](dim, target, field, laws)
        assert API["commission"](dim, target, field, reversed(laws)) == (visible, tray)
        assert len(laws) == (2 if dim == 2 else 9) * (4 if selective else 1)
        for card, f in product(API["STOCK"], range(2)):
            spectra = {}
            parent = API["scan"](dim, card)
            for law in laws:
                pair = API["split"](dim, card, f, law)
                weights, grades = law
                if selective and grades[card[0]] != f:
                    assert pair is None
                    continue
                normal = (1, -weights[f]) if dim == 2 else (*weights, 1)
                assert all(min(v) >= 0 for v in pair)

                def conserved(left, right):
                    return (
                        sum(
                            (x + y - p) * n
                            for x, y, p, n in zip(left, right, parent, normal, strict=True)
                        )
                        == 0
                    )

                assert conserved(*pair)
                last_total = sum(v[-1] for v in pair)
                assert spectra.setdefault(last_total, pair) == pair
                if card == target and f == field:
                    assert [v for v in tray if conserved(visible, v)] == [pair[1]]


def raw_policy_oracle(target, field, stock):
    """Use full physical scans and candidate IDs, without normalized masks or geometry."""
    laws = API["installations"](3, True, target, field)
    label = [API["split"](3, target, field, law)[1] for law in laws]
    obs = {(c, f): [API["split"](3, c, f, law) for law in laws] for c in stock for f in (0, 1)}

    def group(rows, c, f):
        buckets = defaultdict(list)
        for i in rows:
            buckets[obs[c, f][i]].append(i)
        return list(map(tuple, buckets.values()))

    @cache
    def budget(rows, cards, left):
        if len({label[i] for i in rows}) == 1:
            return True
        if not left:
            return False
        return any(
            all(budget(g, tuple(j for j in cards if j != c), left - 1) for g in group(rows, c, f))
            for c in cards
            for f in (0, 1)
        )

    rows = tuple(range(len(laws)))
    best_fixed = 0
    for fs in product((0, 1), repeat=len(stock)):
        groups = defaultdict(Counter)
        for i, result in enumerate(label):
            signature = tuple(obs[c, f][i] for c, f in zip(stock, fs, strict=True))
            groups[signature][result] += 1
        best_fixed = max(best_fixed, sum(max(c.values()) for c in groups.values()))
    return next(d for d in range(5) if budget(rows, stock, d)), best_fixed


def test_independent_policy_witness_for_both_fields_all_target_grades():
    for grade, f in product(range(3), (0, 1)):
        cards = tuple(((grade + g) % 3, k) for g, k in ((0, 1), (1, 1), (1, 2), (2, 1)))
        target = (grade, 0)
        assert raw_policy_oracle(target, f, cards) == (3, 24)
        laws = API["installations"](3, True, target, f)
        answers = API["partition"]([API["split"](3, target, f, law)[1] for law in laws])
        queries = tuple(
            tuple(
                API["partition"]([API["split"](3, c, field, law) for law in laws])
                for field in (0, 1)
            )
            for c in cards
        )
        result, stopping, correct, _ = API["analyze_table"](answers, queries, {})
        assert (result.depth, correct, result.greedy) == (3, 24, 24)
        assert sum(stopping) == 36 and len(stopping) == 4


def test_census_reproduces_the_four_populations_and_distinct_depths():
    frozen = json.loads((ROOT / "docs/research/workshop-splitting-census.json").read_bytes())
    for d, mode in product((2, 3), ("active", "selective")):
        calc = API["census"](d, mode == "selective")
        assert json.loads(json.dumps(calc)) == frozen[f"{d}d-{mode}"]
        c = calc["counts"]
        assert c["last_counter_sufficient_worlds"] == c["solvable_worlds"] == c["worlds"]
        assert sum(calc["setups_by_depth"].values()) == c["setups"] == 7920
        assert sum(calc["structures_by_depth"].values()) == calc["structures"]
        assert sum(calc["stopping_worlds_on_solvable_setups"].values()) == c["worlds"]
        assert c["rank_matches_minimum_setups"] == c["setups"]

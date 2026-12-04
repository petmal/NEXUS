"""Cross-check the design census and frozen jobs using direct reading-to-dial tables."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path
import runpy

import pytest

API = runpy.run_path(
    str(Path(__file__).resolve().parents[2] / "scripts/qualify_workshop_probes.py")
)


def readings(cams, rows):
    x, y = rows
    values = []
    for left, right in cams:
        for order in ("cam-first", "feed-first"):
            r = x
            steps = ("cam", "feed") if order == "cam-first" else ("feed", "cam")
            for part in steps:
                if part == "feed":
                    r = (r + y) % 5
                elif r in (left, right):
                    r = left + right - r
            values.append(r)
    return tuple(values)


def buckets(indices, observations):
    groups = {}
    for i in indices:
        groups.setdefault(observations[i], []).append(i)
    return groups.values()


def oracle(cams, dies, seal, goal):
    dials = [(goal - r) % 5 for r in readings(cams, seal)]
    truths = range(len(dials))
    probes = [readings(cams, p) for p in product(dies, repeat=2)]

    def certain(group):
        return len({dials[i] for i in group}) == 1

    safe = {}
    for first, response in enumerate(probes):
        branches = []
        for group in buckets(truths, response):
            choices = tuple(
                i for i, obs in enumerate(probes) if all(certain(b) for b in buckets(group, obs))
            )
            if not choices:
                break
            branches.append((tuple(group), () if certain(group) else choices))
        else:
            safe[first] = branches

    fixed_correct = fixed_supported = 0
    for a, b in combinations_with_replacement(probes, 2):
        groups = list(buckets(truths, list(zip(a, b, strict=True))))
        fixed_correct = max(
            fixed_correct, sum(max(Counter(dials[i] for i in g).values()) for g in groups)
        )
        fixed_supported = max(fixed_supported, sum(len(g) for g in groups if certain(g)))
    if certain(truths):
        kind = "zero"
    elif any(all(certain(b) for b in buckets(truths, probe)) for probe in probes):
        kind = "one"
    elif fixed_supported == len(dials):
        kind = "fixed_two"
    elif safe:
        kind = "adaptive_two"
    else:
        kind = "over_budget"
    return kind, safe, (fixed_correct, fixed_supported)


def test_all_adjacent_jobs_match_oracle_and_ignore_die_names():
    cams = API["ADJACENT"]
    signatures = {p: API["predictions"](cams, p) for p in API["ALL_ROWS"]}
    shapes = set()
    counts = Counter()
    for dies in combinations(range(5), 3):
        bench = API["Bench"](cams, dies, signatures)
        for seal, outputs in signatures.items():
            kind, branches, fixed = oracle(cams, dies, seal, 3)
            actual, strategies = bench.strategies(outputs)
            assert actual == kind
            counts[kind] += 6
            if kind == "adaptive_two":
                assert strategies == branches
                assert bench.fixed_limits(outputs) == fixed
                shape = API["structure"](branches, 3)
                for renamed in permutations(dies):
                    other = API["Bench"](cams, renamed, signatures).strategies(outputs)[1]
                    assert API["structure"](other, 3) == shape
                shapes.add(shape)
    assert counts == {"one": 552, "fixed_two": 774, "adaptive_two": 162, "over_budget": 12}
    assert len(shapes) == 25


def test_panel_and_both_fixed_accuracy_bounds():
    recipe = json.loads(API["PANEL"].read_bytes())
    proof = API["panel_proof"](recipe)
    assert Counter(row["arm"] for row in proof["rows"]) == {
        "adaptive": 32,
        "fixed": 32,
        "disclosed": 8,
    }
    for block, result in zip(recipe["blocks"], proof["blocks"], strict=True):
        cams, dies = block["cams"], block["die_values"]
        kind, safe, limits = oracle(cams, dies, block["adaptive_seal"], block["goal"])
        assert kind == "adaptive_two" and limits == (7, 6)
        for ties in result["optimal_recovery_after_greedy_opener"].values():
            assert max(v["correct"] for v in ties) == 7
            assert max(v["supported"] for v in ties) == 6
        assert limits == (result["best_fixed_correct"], result["best_fixed_supported"])
        (index,) = safe
        assert result["safe_first_stamps"] == [tuple(product(dies, repeat=2))[index]]
        assert sum(len(g) for g, probes in safe[index] if probes) == 7
        assert oracle(cams, dies, block["fixed_seal"], block["goal"])[0] == "fixed_two"

    recipe["blocks"][0]["fixed_seal"] = recipe["blocks"][0]["adaptive_seal"]
    with pytest.raises(ValueError, match="does not separate"):
        API["panel_proof"](recipe)

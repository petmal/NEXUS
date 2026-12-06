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


def oracle(cams, dies, seal, goal, read=readings):
    dials = [(goal - r) % 5 for r in read(cams, seal)]
    truths = range(len(dials))
    probes = [read(cams, p) for p in product(dies, repeat=2)]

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


def test_confirmation_uses_fresh_balanced_structures_against_direct_oracle():
    recipe = json.loads(API["CONFIRMATION_PANEL"].read_bytes())
    matrix = API["panel_proof"](recipe)
    seen = set()
    for panel in (json.loads(API["PANEL"].read_bytes()), recipe):
        for b in panel["blocks"]:
            for field in ("adaptive_seal", "fixed_seal"):
                kind, safe, _ = oracle(b["cams"], b["die_values"], b[field], b["goal"])
                assert kind == ("adaptive_two" if field == "adaptive_seal" else "fixed_two")
                shape = API["structure"](safe, 3)
                assert shape not in seen
                seen.add(shape)
    assert len(seen) == 24
    assert Counter((r["arm"], r["opening_type"]) for r in matrix["rows"]) == {
        (arm, group): n for arm, n in (("adaptive", 32), ("fixed", 32), ("disclosed", 8))
        for group in ("repeated", "distinct")
    }
    for group in ("repeated", "distinct"):
        blocks = [b for b in matrix["blocks"] if b["opening_type"] == group]
        assert sorted(b["fixed_safe_openings"] for b in blocks) == [2, 3, 5, 5]
        assert sorted(b["second_under_every_safe_opener"] for b in blocks) == [6, 7, 7, 7]
        for block in blocks:
            (opening,) = block["safe_first_stamps"]
            assert (opening[0] == opening[1]) == (group == "repeated")


def test_replacement_cam_census_and_tempting_opening_ties(monkeypatch):
    scripts = Path(__file__).resolve().parents[2] / "scripts"
    monkeypatch.syspath_prepend(str(scripts))
    import qualify_workshop_disjoint_cam as replacement

    def read(cams, rows):
        outputs = []
        for cam in cams:
            for steps in (("cam", "feed"), ("feed", "cam")):
                register = rows[0]
                for step in steps:
                    if step == "feed":
                        register = (register + rows[1]) % 5
                    else:
                        for pair in cam:
                            if register in pair:
                                register = sum(pair) - register
                                break
                outputs.append(register)
        return tuple(outputs)

    menus = set(replacement.mixed_menus())
    assert len(menus) == 1800 and len(replacement.DOUBLE_CAMS) == 15
    for double in replacement.DOUBLE_CAMS:
        assert len(set(double[0] + double[1])) == 4
        menu = (*replacement.SINGLE_CAMS[:3], double)
        assert replacement.press_signatures(menu) == {p: read(menu, p) for p in API["ALL_ROWS"]}

    menu = (((0, 1),), ((0, 2),), ((3, 4),), ((0, 1), (2, 3)))
    assert menu in menus
    dies = (0, 1, 2)
    seal = (3, 3)
    choices = tuple(product(dies, repeat=2))
    kind, safe, _ = oracle(menu, dies, seal, 0, read)
    assert kind == "adaptive_two" and {choices[i] for i in safe} == {(1, 2)}

    # Score the actual second-reading groups directly, including early resolution.
    targets = read(menu, seal)
    probes = {p: read(menu, p) for p in choices}
    for first, expected in [((1, 0), (4, 2)), ((0, 1), (2, 1)), ((1, 2), (0, 0))]:
        unresolved = wrong = 0
        for branch in buckets(range(8), probes[first]):
            losses = []
            for second in probes.values():
                sizes = [Counter(targets[i] for i in group) for group in buckets(branch, second)]
                losses.append((
                    sum(counts.total() for counts in sizes if len(counts) > 1),
                    sum(counts.total() - max(counts.values()) for counts in sizes),
                ))
            unresolved += min(a for a, _ in losses)
            wrong += min(b for _, b in losses)
        assert (unresolved, wrong) == expected

    summary = replacement.census([menu])
    example = summary["some_tie_example"]
    assert example["safe_openings"] == [(1, 2)] and example["seal"] == seal
    losses = {p["rows"]: (p["unresolved"], p["wrong"]) for p in example["tempting_openings"]}
    assert losses[1, 0] == (4, 2) and losses[0, 1] == (2, 1)
    assert summary["all_tempting_openings_meet_gate"]["named_setups"] == 0
    assert summary["some_tempting_opening_meets_gate"]["named_setups"] > 0

"""Exhaust the original and replacement four-cam menus without playing live games."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import factorial

from qualify_workshop_probes import ALL_ROWS, CAM_PAIRS, RULES, Bench, second_use, structure


SINGLE_CAMS = tuple((pair,) for pair in CAM_PAIRS)
DOUBLE_CAMS = tuple(
    (first, second)
    for first, second in combinations(CAM_PAIRS, 2)
    if set(first).isdisjoint(second)
)
LABELINGS = factorial(3)
GOALS = 5
INSTALLATIONS = 8


def mixed_menus():
    for singles in combinations(SINGLE_CAMS, 3):
        for double in DOUBLE_CAMS:
            yield (*singles, double)


def press_signatures(menu):
    permutations = []
    for cam in menu:
        swap = list(range(5))
        for left, right in cam:
            swap[left], swap[right] = right, left
        permutations.append(swap)
    # Keep the installation index identical for every probe and the seal.
    return {
        (a, b): tuple(
            reading for swap in permutations
            for reading in ((swap[a] + b) % 5, swap[(a + b) % 5])
        )
        for a, b in ALL_ROWS
    }


def qualifies(loss):
    unresolved, wrong = loss
    return 3 * unresolved >= INSTALLATIONS and 5 * wrong >= INSTALLATIONS


def best_loss(losses):
    # Separate objectives. The two best follow-ups or opening ties may differ.
    unresolved, wrong = zip(*losses, strict=True)
    return min(unresolved), min(wrong)


def histogram(counts):
    return [
        {"unresolved": u, "wrong": w, "named_setups": n}
        for (u, w), n in sorted(counts.items())
    ]


def population(named_setups, shapes):
    return {
        "named_setups": named_setups,
        "structures": len(shapes),
        "physical_worlds": named_setups * GOALS * INSTALLATIONS,
    }


def census(menus):
    classes = Counter()
    adaptive_shapes, strict_shapes, admitted_shapes, some_tie_shapes = set(), set(), set(), set()
    best = {rule: Counter() for rule in (*RULES, "union")}
    example = None
    some_tie_count = forced_second = 0
    uniform_unresolved = uniform_wrong = Fraction(0)
    for menu in menus:
        signatures = press_signatures(menu)
        for dies in combinations(range(5), 3):
            bench = Bench(menu, dies, signatures)
            for seal, target in signatures.items():
                kind, safe = bench.strategies(target)
                classes[kind] += LABELINGS
                if kind != "adaptive_two":
                    continue
                shape = structure(safe, len(dies))
                adaptive_shapes.add(shape)
                ties = bench.greedy(target)
                top = sorted(set().union(*ties.values()))
                if safe.keys() & set(top):
                    continue
                strict_shapes.add(shape)
                _, forced = second_use(safe)
                forced_second += forced * LABELINGS
                losses = {}
                for i in top:
                    result = bench.recovery(i, target)
                    losses[i] = (INSTALLATIONS - result["supported"], INSTALLATIONS - result["correct"])
                robust = best_loss(losses.values())
                best["union"][robust] += LABELINGS
                for rule, indices in ties.items():
                    best[rule][best_loss([losses[i] for i in indices])] += LABELINGS
                if qualifies(robust):
                    admitted_shapes.add(shape)
                if any(qualifies(loss) for loss in losses.values()):
                    some_tie_count += LABELINGS
                    some_tie_shapes.add(shape)
                    if example is None:
                        example = {
                            "menu": menu, "dies": dies, "seal": seal,
                            "safe_openings": [bench.probes[i] for i in safe],
                            "tempting_openings": [
                                {"rows": bench.probes[i], "rules": [r for r in RULES if i in ties[r]],
                                 "unresolved": pair[0], "wrong": pair[1]}
                                for i, pair in losses.items()
                            ],
                        }
                # First draw a setup uniformly, then a distinct top opening uniformly.
                uniform_unresolved += Fraction(sum(u for u, _ in losses.values()) * LABELINGS, len(top))
                uniform_wrong += Fraction(sum(w for _, w in losses.values()) * LABELINGS, len(top))
    strict_count = best["union"].total()
    installation_count = strict_count * INSTALLATIONS
    admitted_count = sum(n for loss, n in best["union"].items() if qualifies(loss))
    return {
        "named_setups": classes.total(), "physical_worlds": classes.total() * GOALS * INSTALLATIONS,
        "setup_classes": dict(sorted(classes.items())),
        "adaptive": population(classes["adaptive_two"], adaptive_shapes),
        "all_three_rules_miss": population(strict_count, strict_shapes),
        "best_tempting_opening": {r: histogram(scores) for r, scores in best.items()},
        "all_tempting_openings_meet_gate": population(admitted_count, admitted_shapes),
        "some_tempting_opening_meets_gate": population(some_tie_count, some_tie_shapes),
        "uniform_top_opening_risk": {
            "unresolved": str(uniform_unresolved / installation_count),
            "wrong": str(uniform_wrong / installation_count),
        } if strict_count else None,
        "second_blank_required_under_every_safe_opening": {
            "installations": forced_second, "total_in_filtered_setups": installation_count,
        },
        "some_tie_example": example,
    }


if __name__ == "__main__":
    print(json.dumps({
        "version": "workshop-disjoint-cam-census-v1",
        "goals_per_setup": GOALS,
        "installations_per_goal": INSTALLATIONS,
        "pilot_thresholds": {"unresolved_fraction": "1/3", "wrong_fraction": "1/5"},
        "single_swap_baseline": census(combinations(SINGLE_CAMS, 4)),
        "one_double_swap_replacement": census(mixed_menus()),
    }, indent=2))

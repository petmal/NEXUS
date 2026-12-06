"""Exhaustive, host-only qualification of a calibration lab and a one-shot core."""

import argparse
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
import json
from math import comb, gcd
from pathlib import Path

Point = tuple[int, ...]
REFERENCE = (1, 1)
LAB = tuple(product(range(1, 4), repeat=2))
CORE = tuple(p for p in product(range(1, 6), repeat=2) if max(p) > 3)
JOBS = tuple(permutations(CORE, 2))
# Stock positions, followed by the counts placed in the two sockets.
CARDS = tuple((p, REFERENCE, 1, 1) for p in LAB if p != REFERENCE) + (
    ((2, 3), (3, 2), 1, 1),
    ((3, 3), (2, 2), 1, 2),
    ((2, 2), (1, 3), 2, 1),
    ((3, 1), (2, 3), 2, 1),
)


def features(point):
    u, v = (n - 1 for n in point)
    return u, v, comb(u, 2), comb(v, 2), u * v


def dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


@dataclass(frozen=True)
class Law:
    name: str
    strength: Callable[[Point], int]


def surfaces():
    laws = []
    for (a, c), (b, d), cross in product(
        ((0, 0), (1, 0), (1, 1)), ((1, 0), (2, 0), (1, 1)), (0, 1)
    ):
        coefficients = (a, b, c, d, cross)
        laws.append(Law(str(coefficients), lambda p, w=coefficients: 1 + dot(w, features(p))))
    return tuple(laws)


BASIC = (Law("second meter", lambda p: p[1]), Law("meter product", lambda p: p[0] * p[1]))


def reading(strength, card):
    left, right, n, m = card
    return n * strength(left) - m * strength(right)


def recipe(strength, job):
    a, b = map(strength, job)
    divisor = gcd(a, b)
    return b // divisor, a // divisor


def design_row(card):
    left, right, n, m = card
    return tuple(n * a - m * b for a, b in zip(features(left), features(right), strict=True))


def inverse(rows):
    """Exact inverse or None for a singular calibration design."""
    size = len(rows)
    aug = [
        list(map(Fraction, row)) + [Fraction(i == j) for j in range(size)]
        for i, row in enumerate(rows)
    ]
    for j in range(size):
        pivot = next((i for i in range(j, size) if aug[i][j]), None)
        if pivot is None:
            return None
        aug[j], aug[pivot] = aug[pivot], aug[j]
        aug[j] = [v / aug[j][j] for v in aug[j]]
        for i in range(size):
            if i != j and (factor := aug[i][j]):
                aug[i] = [v - factor * t for v, t in zip(aug[i], aug[j], strict=True)]
    return tuple(tuple(row[size:]) for row in aug)


def fit(matrix_inverse, cards, readings):
    adjusted = [r - (n - m) for (_, _, n, m), r in zip(cards, readings, strict=True)]
    return tuple(dot(row, adjusted) for row in matrix_inverse)


def buckets(labels, members):
    groups = defaultdict(list)
    for i in members:
        groups[labels[i]].append(i)
    return tuple(sorted(tuple(g) for g in groups.values()))


def modal_count(labels):
    return max(Counter(labels).values())


def shortcut_audit(laws, answers):
    """Target-side ablations get the true law for free, then lose a meter."""
    scores = Counter()
    for law, row in zip(laws, answers, strict=True):
        for axis in range(2):
            groups = defaultdict(list)
            for (p, q), result in zip(JOBS, row, strict=True):
                groups[p[axis], q[axis]].append(result)
            scores[f"only_core_meter_{axis + 1}_known_law"] += sum(
                map(modal_count, groups.values())
            )
        for job, result in zip(JOBS, row, strict=True):
            nearest = tuple(tuple(min(v, 3) for v in p) for p in job)
            scores["nearest_lab_stock_known_strength"] += recipe(law.strength, nearest) == result
        counts = Counter(row)
        scores["same_law_changed_job_different_recipe_pairs"] += comb(len(row), 2) - sum(
            comb(n, 2) for n in counts.values()
        )
    scores["same_law_job_pairs"] = len(laws) * comb(len(JOBS), 2)
    columns = tuple(zip(*answers, strict=True))
    scores["blind_known_job"] = sum(map(modal_count, columns))
    scores["same_job_law_pairs"] = len(JOBS) * comb(len(laws), 2)
    scores["same_job_different_law_different_recipe_pairs"] = sum(
        comb(len(col), 2) - sum(comb(n, 2) for n in Counter(col).values()) for col in columns
    )
    scores["jobs_with_law_witness"] = sum(len(set(col)) > 1 for col in columns)
    scores["best_always_one_catalogue_law"] = max(
        sum(Counter(col)[pred] for col, pred in zip(columns, row, strict=True)) for row in answers
    )
    scores["law_job_worlds"] = len(laws) * len(JOBS)
    return dict(sorted(scores.items()))


def unrestricted_lab(laws, answers):
    """Information bound for any two lab lots and independently adjustable counts."""
    strengths = tuple(tuple(law.strength(p) for law in laws) for p in LAB)
    members = tuple(range(len(laws)))
    candidates = []
    # With positive strengths <= scale, this allowed batch decodes both strengths.
    scale = max(max(row) for row in strengths)
    for i, j in combinations(range(len(LAB)), 2):
        groups = buckets(tuple(zip(strengths[i], strengths[j], strict=True)), members)
        encoded = tuple(scale * a - b for a, b in zip(strengths[i], strengths[j], strict=True))
        assert buckets(encoded, members) == groups
        score = sum(
            sum(modal_count(col) for col in zip(*(answers[k] for k in g), strict=True))
            for g in groups
        )
        candidates.append((score, len(groups), i, j))
    score, classes, left, right = max(candidates)
    # Find the smallest socket capacity that identifies every law, when one exists.
    by_capacity = {}
    for limit in range(1, scale + 1):
        distinct, card = max(
            (
                len({n * a - m * b for a, b in zip(strengths[i], strengths[j], strict=True)}),
                (LAB[i], LAB[j], n, m),
            )
            for i, j in permutations(range(len(LAB)), 2)
            for n, m in product(range(1, limit + 1), repeat=2)
            if max(n, m) == limit
        )
        by_capacity[str(limit)] = distinct
        if distinct == len(laws):
            break
    return {
        "distinct_readings_at_exact_capacity": by_capacity,
        "last_capacity_witness": card,
        "one_probe_correct": score,
        "law_job_worlds": len(laws) * len(JOBS),
        "distinct_readings": classes,
        "witness": [LAB[left], LAB[right], scale, 1],
    }


def extrapolation_controls(laws, answers):
    # These rivals agree at every lab point, under every permitted batch size.
    def rival(fn):
        return lambda p: fn(p) + comb(p[0] - 1, 3)

    changed = 0
    for law, row in zip(laws, answers, strict=True):
        other = rival(law.strength)
        assert all(other(p) == law.strength(p) for p in LAB)
        changed += sum(recipe(other, job) != r for job, r in zip(JOBS, row, strict=True))
    return changed


def census(laws):
    members = tuple(range(len(laws)))
    readings = tuple(tuple(reading(law.strength, c) for law in laws) for c in CARDS)
    answers = tuple(tuple(recipe(law.strength, job) for job in JOBS) for law in laws)
    # Every law has a different complete transfer policy, verified from physical recipes.
    assert len(set(answers)) == len(laws)
    outside_menu = Law("unlisted interaction", lambda p: 1 + dot((2, 2, 1, 1, -1), features(p)))
    shape_ids = {}

    def shape_id(key):
        return shape_ids.setdefault(key, len(shape_ids))

    @cache
    def best_guess(group):
        return sum(modal_count(col) for col in zip(*(answers[i] for i in group), strict=True))

    @cache
    def children(group, card):
        return buckets(readings[card], group)

    @cache
    def decision(group, bench):
        """Anonymous informative decision tree, worst depth, and realized stop depths."""
        if len(group) == 1:
            return shape_id(("ready",)), 0, (0,), ()
        options = set()
        best = None
        for card in bench:
            parts = children(group, card)
            if len(parts) == 1:
                continue
            # A used card is constant on every child and cannot be selected again.
            sub = [decision(g, bench) for g in parts]
            options.add(tuple(sorted(x[0] for x in sub)))
            if any(depth is None for _, depth, _, _ in sub):
                continue
            stops = tuple(sorted(t + 1 for _, _, vals, _ in sub for t in vals))
            tree = tuple(sorted(x[3] for x in sub))
            cost = max(stops), sum(stops), tuple(reversed(stops)), tree
            if best is None or cost < best[0]:
                best = cost, stops
        if not options:
            return shape_id(("unresolved", len(group))), None, (), ()
        shape = shape_id(("choice", tuple(sorted(options))))
        return (shape, best[0][0], best[1], best[0][3]) if best else (shape, None, (), ())

    @cache
    def capped(group, bench, left):
        # One policy chosen before the new stock appears, modal guess after it appears.
        if len(group) == 1 or not left:
            return best_guess(group)
        return max(
            (
                sum(capped(g, bench, left - 1) for g in parts)
                for c in bench
                if len(parts := children(group, c)) > 1
            ),
            default=best_guess(group),
        )

    def stats():
        return {
            "benches": 0,
            "shapes": defaultdict(set),
            "policy_shapes": set(),
            "depth": Counter(),
            "stops": Counter(),
            "scores": Counter(),
            "fixed_depth": Counter(),
        }

    all_benches, calibrated, deep = stats(), stats(), stats()
    for bench in combinations(range(len(CARDS)), 5):
        cards = tuple(CARDS[i] for i in bench)
        inv = inverse(tuple(map(design_row, cards)))
        if inv is not None:
            for law in (*laws, outside_menu):
                coefficients = fit(inv, cards, [reading(law.strength, c) for c in cards])
                # Validate every novel material, including one law outside the planner's menu.
                assert all(1 + dot(coefficients, features(p)) == law.strength(p) for p in CORE)
        shape, depth, stops, policy_tree = decision(members, bench)
        label = "unresolved" if depth is None else str(depth)
        one_probe = capped(members, bench, 1)
        two_probes = capped(members, bench, 2)
        full = buckets(tuple(tuple(readings[c][i] for c in bench) for i in members), members)
        all_five = sum(best_guess(g) for g in full)
        fixed = next(
            (
                k
                for k in range(1, 6)
                if any(
                    len({tuple(readings[c][i] for c in subset) for i in members}) == len(laws)
                    for subset in combinations(bench, k)
                )
            ),
            None,
        )
        populations = [all_benches]
        if inv is not None:
            populations.append(calibrated)
            if depth >= 3:
                populations.append(deep)
        for stat in populations:
            stat["benches"] += 1
            stat["shapes"][label].add(shape)
            if depth is not None:
                stat["policy_shapes"].add(policy_tree)
            stat["depth"][label] += 1
            stat["stops"].update(map(str, stops))
            stat["fixed_depth"][str(fixed) if fixed else "unresolved"] += 1
            stat["scores"].update(
                {
                    "best_one_probe_correct": one_probe,
                    "best_two_probes_correct": two_probes,
                    "all_five_correct": all_five,
                }
            )

    def summarize(stat):
        n = stat["benches"]
        return {
            "benches": n,
            "worlds": n * len(laws) * len(JOBS),
            "structures": sum(map(len, stat["shapes"].values())),
            "solvable_selected_policy_shapes": len(stat["policy_shapes"]),
            "structures_by_depth": {k: len(v) for k, v in sorted(stat["shapes"].items())},
            "benches_by_depth": dict(sorted(stat["depth"].items())),
            "realized_stops_solvable_bench_law_pairs": dict(sorted(stat["stops"].items())),
            "fixed_plan_minimum": dict(sorted(stat["fixed_depth"].items())),
            **stat["scores"],
        }

    return {
        "laws": len(laws),
        "jobs": len(JOBS),
        "shortcut_counts": shortcut_audit(laws, answers),
        "all": summarize(all_benches),
        "full_rank": summarize(calibrated),
        "full_rank_depth_at_least_three": summarize(deep),
        "freely_adjustable_lab": unrestricted_lab(laws, answers),
        "cubic_rival_changes_recipe": extrapolation_controls(laws, answers),
    }


def range_checks(laws):
    """Isolate extrapolation ambiguity after an oracle has supplied the base surface."""
    check_points = ((4, 1), (1, 4))
    held_out = [job for job in JOBS if all(5 in p for p in job)]
    scores = Counter()
    for base in laws:
        recipes, checks = [], []
        for x, y in product((0, 1), repeat=2):

            def extended(p, x=x, y=y):
                return base.strength(p) + x * comb(p[0] - 1, 3) + y * comb(p[1] - 1, 3)

            assert all(extended(p) == base.strength(p) for p in LAB)
            checks.append(tuple(extended(p) - 1 for p in check_points))
            recipes.append([recipe(extended, j) for j in held_out])
        for name, indices in (
            ("original", ()),
            ("x_check", (0,)),
            ("y_check", (1,)),
            ("both", (0, 1)),
        ):
            groups = buckets([tuple(row[i] for i in indices) for row in checks], range(4))
            scores[name] += sum(
                sum(modal_count(col) for col in zip(*(recipes[k] for k in g), strict=True))
                for g in groups
            )
    return {"law_job_worlds": len(laws) * 4 * len(held_out), "jobs": len(held_out), **scores}


def report():
    data = {name: census(laws) for name, laws in (("two_rules", BASIC), ("extended", surfaces()))}
    extended = surfaces()
    pairs = zip(extended[::2], extended[1::2], strict=True)
    data["extended"]["interaction_pairs"] = {
        "pairs_times_jobs": len(extended) // 2 * len(JOBS),
        "different_recipe": sum(
            recipe(a.strength, j) != recipe(b.strength, j) for a, b in pairs for j in JOBS
        ),
    }
    data["range_checks_given_base_law"] = range_checks(extended)
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    encoded = json.dumps(report(), indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()

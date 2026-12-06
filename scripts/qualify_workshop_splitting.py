"""Exact, provider-free census of the missing-fragment design. No runtime registration."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
from statistics import median

DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))
STOCK = tuple(product(range(3), range(len(DIRECTIONS))))  # susceptibility grade, fixture


def installations(dim, selective, target, field):
    grades = product(range(2), repeat=3) if selective else [(None,) * 3]
    weights = [(1, -1), (-1, 1)] if dim == 2 else list(product(range(1, 4), repeat=2))
    return [(w, g) for g in grades if g[target[0]] in (None, field) for w in weights]


def scan(dim, card):
    grade, fixture = card
    if dim == 2:
        return (12 + 2 * fixture, 16 + 6 * grade)
    return (12 + 2 * fixture, 16 + fixture, 72 + 12 * grade)


def split(dim, card, field, law):
    """Return two measured fragments, or an inert reading on the spent cartridge."""
    weights, affinity = law
    grade, fixture = card
    if affinity[grade] not in (None, field):
        return None
    k = 1 + grade
    if dim == 2:
        delta = (k, k * weights[field])
    else:
        u, v = DIRECTIONS[fixture]
        k *= 1 if field == 0 else -1
        delta = (k * u, k * v, -k * (weights[0] * u + weights[1] * v))
    parent = scan(dim, card)
    visible = tuple(x // 2 for x in parent)
    missing = tuple(x - known + d for x, known, d in zip(parent, visible, delta, strict=True))
    return visible, missing


def signature(dim, card, field, fragments):
    """Lossless for a known card and field. None is the public inert response."""
    if fragments is None:
        return None
    delta = [x + y - p for x, y, p in zip(*fragments, scan(dim, card), strict=True)]
    if dim == 2:
        return delta[1] // delta[0]
    scale = (card[0] + 1) * (1 if field == 0 else -1)
    return -delta[2] // scale


def commission(dim, target, field, laws):
    """The recorder saw an active split. Generate the public tray before choosing its truth."""
    splits = [split(dim, target, field, law) for law in laws]
    (visible,) = {left for left, _ in splits}
    tray = tuple(sorted({right for _, right in splits}))
    return visible, tray


def last_counter_equivalent(dim, card, field, laws):
    scans = [split(dim, card, field, law) for law in laws]
    readings = [None if pair is None else sum(fragment[-1] for fragment in pair) for pair in scans]
    return partition(scans) == partition(readings)


def partition(values):
    buckets = defaultdict(int)
    for i, value in enumerate(values):
        buckets[value] |= 1 << i
    return tuple(sorted(buckets.values()))


def intersect(worlds, groups):
    return tuple(s for group in groups if (s := worlds & group))


@dataclass(frozen=True)
class Result:
    depth: int  # 5 means no guarantee within the four cartridges
    greedy: int  # correct with optimal guesses and the best ties at maximum entropy
    shape: int


def analyze_table(answers, queries, shape_ids):
    full = sum(answers)
    available = tuple(range(len(queries)))

    @cache
    def solve(worlds, remaining):
        sizes = tuple(sorted(s.bit_count() for s in intersect(worlds, answers)))
        if len(sizes) == 1 or not remaining:
            branches = ()
            depth = 0 if len(sizes) == 1 else 5
            greedy = max(sizes)
        else:
            choices = []
            for i in remaining:
                rest = tuple(j for j in remaining if j != i)
                for q in queries[i]:
                    groups = intersect(worlds, q)
                    children = tuple(solve(g, rest) for g in groups)
                    depth = min(5, 1 + max(c.depth for c in children))
                    entropy_key = prod(g.bit_count() ** g.bit_count() for g in groups)
                    choices.append(
                        (
                            depth,
                            entropy_key,
                            sum(c.greedy for c in children),
                            tuple(sorted(c.shape for c in children)),
                        )
                    )
            depth = min(c[0] for c in choices)
            ent = min(c[1] for c in choices)
            greedy = max(c[2] for c in choices if c[1] == ent)
            # Across both fields a cartridge can be consumed only once.
            branches = tuple(
                sorted(
                    tuple(sorted((choices[i][3], choices[i + 1][3])))
                    for i in range(0, len(choices), 2)
                )
            )
        shape = (sizes, branches)
        ident = shape_ids.setdefault(shape, len(shape_ids))
        return Result(depth, greedy, ident)

    # A shallow branch may spend slack within the root's worst-case limit to save
    # experiments on average. Optimize stopping over the entire minimax policy class.
    @cache
    def stopping(worlds, remaining, limit):
        n = worlds.bit_count()
        if len(intersect(worlds, answers)) == 1:
            return 0, (n,)
        candidates = []
        for i in remaining:
            rest = tuple(j for j in remaining if j != i)
            for q in queries[i]:
                groups = intersect(worlds, q)
                if all(solve(g, rest).depth < limit for g in groups):
                    children = [stopping(g, rest, limit - 1) for g in groups]
                    usage = (0, *map(sum, zip_padded([row[1] for row in children])))
                    padded = usage + (0,) * (5 - len(usage))
                    candidates.append((n + sum(row[0] for row in children), padded[::-1], usage))
        cost, _, usage = min(candidates)
        return cost, usage

    optimum = solve(full, available)
    usage = stopping(full, available, optimum.depth)[1] if optimum.depth <= 4 else ()
    # A fixed four-experiment policy chooses a field for each cartridge before any readings.
    fixed_correct = fixed_certain = 0
    for plan in product(*queries):
        groups = [full]
        for q in plan:
            groups = [g for w in groups for g in intersect(w, q)]
        leaves = [[p.bit_count() for p in intersect(g, answers)] for g in groups]
        fixed_correct = max(fixed_correct, sum(max(p) for p in leaves))
        fixed_certain = max(fixed_certain, sum(sum(p) for p in leaves if len(p) == 1))
    stopping.cache_clear()
    solve.cache_clear()
    return optimum, usage, fixed_correct, fixed_certain


def zip_padded(rows):
    length = max(map(len, rows))
    return zip(*(r + (0,) * (length - len(r)) for r in rows), strict=True)


def heuristics(dim, target, cards, outcomes, answers):
    """Give lookup/nearest all compatible calibration readings, even beyond budget."""
    votes = Counter(answers)
    order = (
        [0] * len(cards)
        if dim == 2
        else [
            sum(abs(x - y) for x, y in zip(DIRECTIONS[c[1]], DIRECTIONS[target[1]], strict=True))
            for c in cards
        ]
    )
    copies = nearest = 0
    for i, correct in enumerate(answers):
        estimates = []
        for j, card in enumerate(cards):
            for field in range(2):
                q = outcomes[card, field][i]
                if q is not None:
                    # For the 2D oracle, signs of the two fields are opposite.
                    estimates.append((order[j], -q if dim == 2 and field else q))
        copies += any(distance == 0 for distance, _ in estimates)
        distance = min(d for d, _ in estimates)
        near = [q for d, q in estimates if d == distance]
        value = median(near)
        prediction = min(votes, key=lambda q: (abs(q - value), -votes[q], q))
        nearest += prediction == correct
    return copies, nearest


def geometry_policies(dim, target, cards, laws, answers, outcomes):
    """Predict by a slope or plane. Plan using only reaction/no-reaction, independent of weights."""
    gates = tuple(dict.fromkeys(g for _, g in laws))

    def needed(seen):
        if not seen:
            return 1 if dim == 2 else 2
        return int(dim == 3 and target[1] not in seen and len(seen) == 1)

    @cache
    def rank_depth(possible, remaining, seen):
        if needed(seen) == 0:
            return 0
        if not remaining:
            return 5
        best = 5
        for i in remaining:
            grade, fixture = cards[i]
            rest = tuple(k for k in remaining if k != i)
            for f in range(2):
                parts = defaultdict(list)
                for g in possible:
                    parts[g[grade] in (None, f)].append(g)
                costs = [
                    rank_depth(tuple(group), rest, seen | {fixture} if reacted else seen)
                    for reacted, group in parts.items()
                ]
                best = min(best, 1 + max(costs))
        return best

    # A concrete one-step policy maximizes expected immediate rank gain. Ties
    # prefer a more probable reaction, then fixture / target-relative grade / field order.
    def myopic(possible, remaining, seen):
        values = Counter(answers[i] for i in possible)
        if needed(seen) == 0 or not remaining:
            return max(values.values()), len(possible) if len(values) == 1 else 0
        choices = []
        for j in remaining:
            grade, fixture = cards[j]
            gain = needed(seen) - needed(seen | {fixture})
            for f in range(2):
                obs = outcomes[cards[j], f]
                hits = sum(obs[i] is not None for i in possible)
                choices.append((-gain * hits, -hits, fixture, grade, f, j))
        *_, f, j = min(choices)
        rest = tuple(k for k in remaining if k != j)
        groups = defaultdict(list)
        for i in possible:
            groups[outcomes[cards[j], f][i]].append(i)
        leaves = [
            myopic(group, rest, seen | {cards[j][1]} if q is not None else seen)
            for q, group in groups.items()
        ]
        return tuple(map(sum, zip(*leaves, strict=True)))

    remaining = tuple(range(len(cards)))
    d = rank_depth(gates, remaining, frozenset())
    correct, certain = myopic(tuple(range(len(laws))), remaining, frozenset())
    rank_depth.cache_clear()
    return d, correct, certain


def census(dim, selective):
    counts = Counter()
    by_depth = Counter()
    rank_histogram = Counter()
    structures = defaultdict(set)
    usage = Counter()
    shape_ids, tables, hard_shapes = {}, {}, set()
    examples = {}
    diagnostics = defaultdict(set)
    qualified_stops = Counter()
    diagnostic_stops = Counter()
    diagnostic_depths = Counter()
    # All three target grades and both target fields give equivalent normalized tables.
    # A uniform relabelling of grades/fields maps the conditional prior bijectively.
    for fixture in range(len(DIRECTIONS)):
        target = (0, fixture)
        laws = installations(dim, selective, target, 0)
        n = len(laws)
        outcomes = {
            (card, f): tuple(signature(dim, card, f, split(dim, card, f, law)) for law in laws)
            for card in STOCK
            for f in range(2)
        }
        qs = {k: partition(v) for k, v in outcomes.items()}
        answers = outcomes[target, 0]
        _, tray = commission(dim, target, 0, laws)
        tray_ablation = len({v[-1] for v in tray}) == len(tray)
        last_only = {
            (card, f): last_counter_equivalent(dim, card, f, laws)
            for card in STOCK
            for f in range(2)
        }
        goal = partition(answers)
        assert goal == partition([tray.index(split(dim, target, 0, law)[1]) for law in laws])
        assert None not in answers
        for cards in combinations([c for c in STOCK if c != target], 4):
            queries = tuple(sorted(tuple(qs[c, f] for f in range(2)) for c in cards))
            key = (goal, queries)
            if key not in tables:
                tables[key] = analyze_table(goal, queries, shape_ids)
            result, usage_histogram, fixed, fixed_certain = tables[key]
            d = result.depth
            by_depth[d] += 6
            structures[d].add(result.shape)
            counts["setups"] += 6
            counts["worlds"] += 6 * n
            if d > 4:
                continue
            counts["solvable_worlds"] += 6 * n
            if tray_ablation and all(last_only[c, f] for c in cards for f in range(2)):
                counts["last_counter_sufficient_worlds"] += 6 * n
            counts["blind_correct"] += 6 * max(g.bit_count() for g in goal)
            counts["fixed_correct"] += 6 * fixed
            counts["fixed_certain"] += 6 * fixed_certain
            counts["fixed_guaranteed_setups"] += 6 * (fixed == n)
            counts["greedy_correct"] += 6 * result.greedy
            counts["greedy_guaranteed_setups"] += 6 * (result.greedy == n)
            copies, near = heuristics(dim, target, cards, outcomes, answers)
            counts["oracle_copy_covered"] += 6 * copies
            counts["oracle_nearest_correct"] += 6 * near
            counts["oracle_copy_guaranteed_setups"] += 6 * (copies == n)
            for k, v in enumerate(usage_histogram):
                usage[k] += 6 * v
            rank_depth, simple_correct, simple_certain = geometry_policies(
                dim, target, cards, laws, answers, outcomes
            )
            rank_histogram[rank_depth] += 6
            counts["rank_matches_minimum_setups"] += 6 * (rank_depth == d)
            counts["myopic_rank_correct"] += 6 * simple_correct
            counts["myopic_rank_certain"] += 6 * simple_certain
            counts["myopic_rank_guaranteed_setups"] += 6 * (simple_certain == n)
            hard = d >= 3 and fixed < n and copies == 0
            if hard:
                counts["hard_setups"] += 6
                hard_shapes.add(result.shape)
                counts["hard_worlds"] += 6 * n
                counts["hard_fixed_correct"] += 6 * fixed
                counts["hard_greedy_correct"] += 6 * result.greedy
                counts["hard_myopic_rank_correct"] += 6 * simple_correct
                counts["hard_nearest_correct"] += 6 * near
                counts["hard_blind_correct"] += 6 * max(g.bit_count() for g in goal)
                counts["hard_greedy_guaranteed_setups"] += 6 * (result.greedy == n)
                for k, v in enumerate(usage_histogram):
                    qualified_stops[k] += 6 * v
                if result.greedy < n:
                    diagnostics[d].add(result.shape)
                    diagnostic_depths[d] += 6
                    for k, v in enumerate(usage_histogram):
                        diagnostic_stops[k] += 6 * v
                    counts["diagnostic_setups"] += 6
                    counts["diagnostic_worlds"] += 6 * n
                    for metric, correct in [
                        ("blind", max(g.bit_count() for g in goal)),
                        ("fixed", fixed),
                        ("greedy", result.greedy),
                        ("nearest", near),
                        ("myopic_rank", simple_correct),
                    ]:
                        counts[f"diagnostic_{metric}_correct"] += 6 * correct
                if "hard" not in examples:
                    examples["hard"] = dict(
                        target=target,
                        field=0,
                        cartridges=cards,
                        depth=d,
                        worlds=n,
                        fixed_correct=fixed,
                        greedy_correct=result.greedy,
                    )
    return {
        "counts": dict(sorted(counts.items())),
        "structures": sum(map(len, structures.values())),
        "setups_by_depth": dict(sorted(by_depth.items())),
        "structures_by_depth": {d: len(s) for d, s in sorted(structures.items())},
        "rank_policy_setups_by_depth": dict(sorted(rank_histogram.items())),
        "stopping_worlds_on_solvable_setups": dict(sorted(usage.items())),
        "hard_structures": len(hard_shapes),
        "hard_stopping_worlds": dict(sorted(qualified_stops.items())),
        "diagnostic_setups_by_depth": dict(sorted(diagnostic_depths.items())),
        "diagnostic_stopping_worlds": dict(sorted(diagnostic_stops.items())),
        "diagnostic_structures_by_depth": {d: len(s) for d, s in sorted(diagnostics.items())},
        "examples": examples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = {
        f"{d}d-{mode}": census(d, mode == "selective")
        for d in (2, 3)
        for mode in ("active", "selective")
    }
    encoded = json.dumps(data, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()

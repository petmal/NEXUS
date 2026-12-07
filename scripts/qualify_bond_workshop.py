"""Exhaust the plate stock, deduplicate decision tables and regenerate the opt-in catalogue."""

import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path

from nexus.ontology.bond_workshop.laws import FULL, PRIOR, RULES, SOCKETS, STOCK, bonds, signature
from nexus.ontology.bond_workshop.policy import after, outcome_groups, score

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "src/nexus/ontology/bond_workshop/catalogue.json"
REPORT = ROOT / "docs/research/workshop-bond-census.json"


def row_permutations(coupons):
    """Observed four-bit rows after each permutation of coupon names."""
    return [
        tuple(sum((bool(m & (1 << i)) << j) for j, m in enumerate(order)) for i in range(8))
        for order in permutations(coupons)
    ]


def structure(rows, groups):
    # Relabel installations and winning vectors. Retain the meaning of bond/loose.
    members = [tuple(i for i in range(8) if (1 << i) & group) for group in groups]
    return min(tuple(sorted(tuple(sorted(row[i] for i in ids)) for ids in members)) for row in rows)


def transfer_gate(groups, coupons, seal):
    # Rule form changes the commission at every matching. Matching matters under each rule.
    return (
        max(g.bit_count() for g in groups) <= 3
        and all(not any((g >> i) & 3 == 3 for g in groups) for i in range(0, 8, 2))
        and all(sum(bool(g & parity) for g in groups) >= 2 for parity in (0x55, 0xAA))
        and all((q ^ s) != FULL for q in coupons for s in seal)
    )


def third_firings(worlds, coupons, targets, left):
    """Fewest installations reaching sample three under one safe policy with early stopping."""
    if any(worlds & target == worlds for target in targets):
        return 0
    if left == 1:
        return worlds.bit_count()
    return min(
        sum(
            third_firings(branch, tuple(m for m in coupons if m != mask), targets, left - 1)
            for branch in (worlds & mask, worlds & ~mask)
            if branch
        )
        for mask in coupons
        if after(worlds, coupons, targets, left, mask)[0] == worlds.bit_count()
    )


def without_archive():
    """Keep the identical 14 cartridges and admit all twelve installations."""
    laws = tuple(product(permutations(SOCKETS), RULES))
    masks = [sum(1 << i for i, law in enumerate(laws) if bonds(packet, law)) for packet in STOCK]
    worlds = (1 << len(laws)) - 1
    with_four = with_three = 0
    for q in combinations(range(len(masks)), 4):
        probes = tuple(masks[i] for i in q)
        classes = outcome_groups(probes, worlds)
        # A pocket can transfer only if its outcome is constant within each observable class.
        identified = [
            m
            for i, m in enumerate(masks)
            if i not in q and all((group & m) in (0, group) for group in classes)
        ]
        for seal in combinations(identified, 3):
            with_four += 1
            groups = outcome_groups(seal, worlds)
            with_three += score(worlds, probes, groups, 3)[0] == len(laws)
    return {
        "setups_solvable_using_all_four_coupons": with_four,
        "setups_solvable_with_three_coupons": with_three,
    }


def census():
    masks = tuple(map(signature, STOCK))
    named = Counter()
    shapes = {d: set() for d in range(2, 6)}
    admitted = {}
    entropy_loss = Counter()
    fixed_accuracy = Counter()
    counts = Counter()
    for q in combinations(range(len(masks)), 4):
        qs = tuple(masks[i] for i in q)
        rows = row_permutations(qs)
        for t in combinations((i for i in range(len(masks)) if i not in q), 3):
            seal = tuple(masks[i] for i in t)
            groups = outcome_groups(seal, FULL)
            depth = next((d for d in range(5) if score(FULL, qs, groups, d)[0] == 8), 5)
            shape = structure(rows, groups)
            shapes.setdefault(depth, set()).add(shape)
            named[depth] += 1
            if depth != 3 or not transfer_gate(groups, qs, seal):
                continue
            fixed = max(score(FULL, s, groups, 3)[1] for s in combinations(qs, 3))
            if fixed == 8:
                continue
            imbalance = min(abs(m.bit_count() - 4) for m in qs)
            top = [after(FULL, qs, groups, 3, m) for m in qs if abs(m.bit_count() - 4) == imbalance]
            loss = (8 - max(x[0] for x in top), 8 - max(x[1] for x in top))
            entropy_loss[loss] += 1
            fixed_accuracy[fixed] += 1
            counts["admitted"] += 1
            if loss[0]:
                counts["entropy_misses"] += 1
            # Within an equivalent table, keep the first lexicographic public setup.
            admitted.setdefault(shape, (q, t, loss))
    catalogue = [[list(q), list(t)] for q, t, _ in admitted.values()]
    hard = [i for i, (_, _, loss) in enumerate(admitted.values()) if loss[0]]
    third = Counter(
        third_firings(
            FULL, tuple(masks[k] for k in q), outcome_groups(tuple(masks[k] for k in t), FULL), 3
        )
        for q, t in catalogue
    )
    return catalogue, {
        "minimum_third_firings_per_eight_catalogue_worlds": dict(sorted(third.items())),
        "version": "bond-stock-v1",
        "same_stock_without_archived_firing": without_archive(),
        "physical_laws_per_setup": len(PRIOR),
        "depth": {
            str(k) if k != 5 else "unsolvable": {"setups": named[k], "structures": len(v)}
            for k, v in sorted(shapes.items())
        },
        "admitted_setups": counts["admitted"],
        "admitted_structures": len(admitted),
        "entropy_miss_setups": counts["entropy_misses"],
        "entropy_miss_catalogue_indices": hard,
        "best_entropy_opening_losses_out_of_eight": [
            {"unresolved": u, "wrong": w, "setups": n} for (u, w), n in sorted(entropy_loss.items())
        ],
        "best_fixed_three_correct_out_of_eight": dict(sorted(fixed_accuracy.items())),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="refresh the frozen catalogue and census"
    )
    args = parser.parse_args()
    catalogue, report = census()
    for path, data in ((CATALOGUE, catalogue), (REPORT, report)):
        if args.write:
            if path == CATALOGUE:
                path.write_text("[\n" + ",\n".join(json.dumps(v) for v in data) + "\n]\n")
            else:
                path.write_text(json.dumps(data, indent=2) + "\n")
        elif json.loads(path.read_text()) != json.loads(json.dumps(data)):
            raise SystemExit(f"census disagrees with {path.name}")
    print(json.dumps(report, indent=2))

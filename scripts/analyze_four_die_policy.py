"""Check a one-step die selection rule on the frozen workshop catalogue and Luna pilot."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations
import json
from pathlib import Path

from nexus.ontology.artifact_transfer.adaptive_laws import MOUNTED_LAWS, seal_reading
from nexus.ontology.artifact_transfer.adaptive_schema import Layout
from nexus.ontology.artifact_transfer.four_die import FACES, ROUTES, catalogue, select


@cache
def reading_groups(layout, marks):
    groups = {}
    for i, law in enumerate(MOUNTED_LAWS):
        value = seal_reading(layout, law, marks, 0, 6)
        groups[value] = groups.get(value, 0) | (1 << i)
    return tuple(sorted(groups.values()))


@cache
def check_policy(answers, dies):
    # A group is a bit mask of mechanisms. Equal dial-zero seal readings need equal dials.
    @cache
    def guaranteed(candidates, blanks, rule):
        if any(candidates & group == candidates for group in answers):
            return True
        if not blanks:
            return False
        splits = [tuple(candidates & group for group in die if candidates & group) for die in dies]
        if rule == "optimal":
            return any(all(guaranteed(g, blanks - 1, rule) for g in split) for split in splits)
        scores = [min(g.bit_count() for g in split) if len(split) > 1 else 0 for split in splits]
        best = max(scores)
        return best > 0 and all(
            guaranteed(g, blanks - 1, rule)
            for split, score in zip(splits, scores, strict=True)
            if score == best
            for g in split
        )

    prior = (1 << len(MOUNTED_LAWS)) - 1
    safe = [die for die in dies if all(guaranteed(g, 2, "optimal") for g in die)]
    three_five = [die for die in dies if sorted(g.bit_count() for g in die) == [3, 5]]
    return {
        "setups": 1,
        "unique_three_five_and_sole_safe_opener": len(three_five) == 1 and three_five == safe,
        "smallest_group_rule_guarantees_all_ties": guaranteed(prior, 3, "smallest-group"),
    }


def score(layout, marks, faces):
    return check_policy(
        reading_groups(layout, marks), tuple(sorted(reading_groups(layout, face) for face in faces))
    )


@cache
def indistinguishable_pairs(groups):
    """Mark each pair of mechanisms which has the same reading."""
    return sum(1 << index for index, (a, b) in enumerate(combinations(range(8), 2))
               if any((group >> a) & (group >> b) & 1 for group in groups))


def search_openers(start, stop):
    """Find random-mode seeds with a unique preferred opener at adaptive depth three."""
    counts = Counter()
    candidates = []
    for seed in range(start, stop):
        layout, marks, _, installed, faces = select(seed, "random")
        answers = reading_groups(layout, marks)
        dies = [reading_groups(layout, face) for face in faces]
        different_dials = ~indistinguishable_pairs(answers)
        same_reading = [indistinguishable_pairs(die) for die in dies]
        if any(not (different_dials & a & b & c) for a, b, c in combinations(same_reading, 3)):
            continue  # At least one fixed three-die panel settles the dial.

        def settled(mask):
            return any(mask & group == mask for group in answers)

        def with_one(mask):
            return any(all(settled(mask & reading) for reading in die) for die in dies)

        def with_two(mask):
            return any(all(with_one(mask & reading) for reading in die if mask & reading)
                       for die in dies)

        if with_two(255):
            continue
        safe = [i for i, die in enumerate(dies) if all(with_two(mask) for mask in die)]
        if not safe:
            continue
        counts["depth_three_without_fixed_panel"] += 1
        ranks = [min(x.bit_count() for x in die) if len(die) > 1 else 0 for die in dies]
        preferred = [i for i, rank in enumerate(ranks) if rank == max(ranks)]
        if len(preferred) != 1:
            continue
        top, = preferred
        arm = "control" if top in safe else "conflict"
        counts[arm] += 1
        actual = next(mask for mask in dies[top] if mask & (1 << MOUNTED_LAWS.index(installed)))
        exposed = not with_two(actual)
        if exposed:
            counts["conflict_on_installed_branch"] += 1
        candidates.append({"seed": seed, "arm": arm, "safe_openers": len(safe),
                           "preferred_index": top, "preferred_reading_loses_guarantee": exposed})
    return {"start": start, "stop_exclusive": stop, "setups": stop - start,
            "counts": dict(counts), "candidates": candidates}


def main():
    totals = Counter()
    for route, offset, sign, seal, *faces in catalogue():
        selector, zero, one = ROUTES[route]
        layout = Layout(
            selector=selector, response_zero=zero, response_one=one, offset=offset, sign=sign
        )
        result = score(layout, FACES[seal], [FACES[f] for f in faces])
        # Each stored row represents three cyclic renamings with identical reading partitions.
        totals.update({k: 3 * v for k, v in result.items()})

    root = Path(__file__).resolve().parents[1]
    recipe = json.loads((root / "docs/luna-four-die-matrix.json").read_bytes())
    pilot = Counter()
    for seed in recipe["stages"]["four-die"]["seeds"]:
        layout, marks, _, _, faces = select(seed, "catalogue")
        pilot.update(score(layout, marks, faces))
    print(json.dumps({"catalogue": totals, "pilot": pilot}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", nargs=2, type=int, metavar=("START", "STOP"))
    args = parser.parse_args()
    if args.scan is None:
        main()
    else:
        start, stop = args.scan
        if not 0 <= start < stop:
            parser.error("choose a nonempty, nonnegative seed interval")
        print(json.dumps(search_openers(start, stop), indent=2))

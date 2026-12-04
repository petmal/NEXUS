"""Enumerate the six-pass high-usage catalogue using the runtime press law (no model calls)."""

import argparse
import json
from collections import defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path

from nexus.ontology.artifact_transfer.adaptive_laws import MOUNTED_LAWS, seal_reading
from nexus.ontology.artifact_transfer.adaptive_schema import Layout
from nexus.ontology.artifact_transfer.four_die import CATALOGUE_FILE, FACES, ROUTES

ALL = 255  # One bit per possible mechanism.
PAIRS = tuple(combinations(range(8), 2))


def partition(readings):
    return tuple(
        sorted(sum(1 << i for i, v in enumerate(readings) if v == value) for value in set(readings))
    )


def indistinguishable(groups):
    return sum(
        1 << i
        for i, (a, b) in enumerate(PAIRS)
        if any(g & (1 << a) and g & (1 << b) for g in groups)
    )


def candidate_stocks(probes, answer):
    """All four probes must be jointly sufficient, with every triple still ambiguous."""
    conflict = ~indistinguishable(answer)
    same = [indistinguishable(p) & conflict for p in probes]

    @cache
    def sharing(pairs):
        return sum(1 << i for i, edges in enumerate(same) if edges & pairs)

    for a, b in combinations(range(len(same)), 2):
        ab = same[a] & same[b]
        if not ab:
            continue
        for c in range(b + 1, len(same)):
            abc = ab & same[c]
            if not abc:
                continue
            # d must preserve a conflict for each other triple and remove all
            # conflicts shared by a,b,c. Enumerate just those surviving fourth dies.
            rest = (
                sharing(ab)
                & sharing(same[a] & same[c])
                & sharing(same[b] & same[c])
                & ~sharing(abc)
            ) >> (c + 1)
            while rest:
                bit = rest & -rest
                yield a, b, c, c + bit.bit_length()
                rest ^= bit


def high_usage(stock, answers):
    def hits(s):
        return max((s & g).bit_count() for g in answers)

    def split(s, p):
        return tuple(s & g for g in p if s & g)

    def resolves(s, p):
        return all(hits(g) == g.bit_count() for g in split(s, p))

    def one_left(s):
        return any(resolves(s, p) for p in stock)

    # A policy that fixes either pair of tests in advance must fail somewhere.
    pairs = tuple(combinations(stock, 2))
    if any(all(one_left(x & y) for x in p for y in q if x & y) for p, q in pairs):
        return False
    if any(
        all(any(all(resolves(x, q) for x in split(g, p)) for p, q in pairs) for g in first)
        for first in stock
    ):
        return False
    if (
        max(
            sum(max(sum(hits(x) for x in split(g, q)) for q in stock) for g in first)
            for first in stock
        )
        > 6
    ):
        return False

    # Minimize mechanisms reaching blank three over all guaranteed strategies.
    def last_count(g):
        return min(
            (
                sum(x.bit_count() for x in split(g, q) if hits(x) < x.bit_count())
                for q in stock
                if all(one_left(x) for x in split(g, q))
            ),
            default=9,
        )

    used = min(sum(last_count(g) for g in first) for first in stock)
    return 7 <= used <= 8


def rows():
    # A cyclic relabeling of all marks commutes with the pass rotation.
    for route_id, route in enumerate(ROUTES[:2]):
        for offset, sign in product(range(5), (-1, 1)):
            layout = Layout(
                selector=route[0],
                response_zero=route[1],
                response_one=route[2],
                offset=offset,
                sign=sign,
            )
            groups = [
                partition([seal_reading(layout, law, m, 0, 6) for law in MOUNTED_LAWS])
                for m in FACES
            ]
            ids = defaultdict(list)
            for i, p in enumerate(groups[1:], 1):
                if len(p) > 1:
                    ids[p].append(i)
            probes = tuple(ids)
            seals = defaultdict(list)
            for i, m in enumerate(FACES):
                if min(m) and max(map(int.bit_count, groups[i])) <= 3:
                    seals[groups[i]].append(i)
            for answer, seal_ids in seals.items():
                for indices in candidate_stocks(probes, answer):
                    stock = tuple(probes[i] for i in indices)
                    if high_usage(stock, answer):
                        for faces in product(*(ids[p] for p in stock)):
                            for seal in seal_ids:
                                yield (route_id, offset, sign, seal, *sorted(faces))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the packaged catalogue")
    args = parser.parse_args()
    entries = sorted(rows())
    if len(entries) != 3176 or len(set(entries)) != len(entries):
        raise RuntimeError("incomplete or duplicate catalogue")
    content = "[\n" + ",\n".join(json.dumps(e, separators=(",", ":")) for e in entries) + "\n]\n"
    path = (
        Path(__file__).resolve().parents[1]
        / "src/nexus/ontology/artifact_transfer"
        / CATALOGUE_FILE
    )
    if args.write:
        path.write_text(content)
    elif path.read_text() != content:
        raise SystemExit("packaged catalogue differs from enumeration")
    print(f"{len(entries) * 3:,} physical setups verified")


if __name__ == "__main__":
    main()

"""Exact public experiment selection with separate certification and best-guess objectives."""

from collections import Counter
from functools import lru_cache


def outcome_groups(order_masks, worlds):
    groups = Counter()
    while worlds:
        bit = worlds & -worlds
        worlds ^= bit
        groups[tuple(bool(bit & mask) for mask in order_masks)] |= bit
    return tuple(sorted(groups.values()))


@lru_cache(maxsize=131072)
def score(worlds, coupons, targets, left):
    """Number of installations resolved, and correct with an optimal guess (separate optima)."""
    size = worlds.bit_count()
    plurality = max((worlds & target).bit_count() for target in targets)
    if plurality == size:
        return size, size
    choices = [
        after(worlds, coupons, targets, left, mask)
        for mask in coupons
        if left and worlds & mask and worlds & ~mask
    ]
    return tuple(map(max, zip(*choices))) if choices else (0, plurality)


def after(worlds, coupons, targets, left, mask):
    remaining = tuple(m for m in coupons if m != mask)
    branches = [w for w in (worlds & mask, worlds & ~mask) if w]
    return tuple(map(sum, zip(*(score(w, remaining, targets, left - 1) for w in branches))))

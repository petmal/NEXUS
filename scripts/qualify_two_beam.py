"""Offline census of an exact pulse counter and a one-shot two-track repair."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
from typing import NamedTuple


class Track(NamedTuple):
    length: int
    grade: int
    field: int


class Law(NamedTuple):
    drag_grade: int
    drag_interval: int
    background: str
    field: str


class Flight(NamedTuple):
    ticks: int
    exit_speed: int
    lost: int


LOSS = ("none", "distance", "time")
LAWS = tuple(Law(*p) for p in product(range(2), (2, 3), LOSS, LOSS))
FULL = (1 << len(LAWS)) - 1
SETTINGS = tuple(product(range(1, 4), range(8, 13)))  # entrance ring dial, emitted count
PAIRS = tuple(product(SETTINGS, repeat=2))
STARTS = tuple(product(((1, 12), (2, 12), (3, 12)), repeat=2))
PATHS = tuple(product(range(2, 6), range(2)))
OUT = Path(__file__).resolve().parents[1] / "docs/research/two-beam-census.json"


def loss(rule, length, ticks):
    if rule == "distance":
        return length // 2
    if rule == "time":
        return ticks // 6
    return 0


@cache
def flight(law, track, dial):
    velocity, ticks = dial, 0
    for tile in range(1, track.length + 1):
        ticks += 6 // velocity
        if track.grade == law.drag_grade and tile % law.drag_interval == 0:
            velocity = max(1, velocity - 1)
    lost = loss(law.background, track.length, ticks)
    if track.field:
        lost += loss(law.field, track.length, ticks)
    return Flight(ticks, velocity, lost)


def reading(law, track, dial, count=16):
    f = flight(law, track, dial)
    arrived = max(0, count - f.lost)
    return (f.ticks if arrived else None), arrived


def counter(law, track, dial, count, spacing, start, end):
    """Read an exact [start,end) window on a prepared pulse emitted from tick zero.

    The source cycles through ten racks. Each marker has a fixed endurance tag; it
    disappears if its tag is at or below accumulated exposure. Spacing zero is a bunch.
    """
    f = flight(law, track, dial)
    tags = sorted(range(1, count + 1), key=lambda tag: ((tag - 1) % 10, tag))
    bins = Counter()
    for j, tag in enumerate(tags):
        arrival = j * spacing + f.ticks
        if tag > f.lost and start <= arrival < end:
            bins[arrival] += 1
    return tuple(sorted(bins.items()))


def log(left, right, lag, ql, qr):
    nl, nr = max(0, ql - left.lost), max(0, qr - right.lost)
    if not nl or not nr:
        return ("missing", bool(nl), bool(nr))
    delta = left.ticks - (lag + right.ticks)
    if delta:
        return ("timing", delta)
    return ("collision", nl - nr, nl * left.exit_speed - nr * right.exit_speed)


STABLE = ("collision", 0, 0)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def groups(values):
    parts = defaultdict(int)
    for i, v in enumerate(values):
        parts[v] |= 1 << i
    return tuple(sorted(parts.values()))


@cache
def tests(lengths):
    families = defaultdict(set)
    for n, grade, field, dial in product(lengths, range(2), range(2), (1, 2, 3)):
        t = Track(n, grade, field)
        part = groups(reading(law, t, dial) for law in LAWS)
        if len(part) > 1:
            families["on" if field else "off"].add(part)
    return tuple((kind, p) for kind, parts in sorted(families.items()) for p in sorted(parts))


@cache
def partitions(mask, queries):
    # Canonicalize interventions that induce the same labelled branches on this belief.
    return tuple(
        sorted(
            {
                (kind, branch)
                for kind, parts in queries
                if len(branch := tuple(sorted(p & mask for p in parts if p & mask))) > 1
            }
        )
    )


def winsets(left, right, lag):
    wins, readings = [], []
    for law in LAWS:
        a = {s: flight(law, left, s) for s in (1, 2, 3)}
        b = {s: flight(law, right, s) for s in (1, 2, 3)}
        mask = 0
        for dl, dr in product(a, b):
            left_flight, right_flight = a[dl], b[dr]
            if (
                left_flight.ticks != right_flight.ticks + lag
                or left_flight.exit_speed != right_flight.exit_speed
            ):
                continue
            for nl in range(8, 13):
                nr = nl - left_flight.lost + right_flight.lost
                if 8 <= nr <= 12 and nl > left_flight.lost:
                    i = ((dl - 1) * 5 + nl - 8) * 15 + (dr - 1) * 5 + nr - 8
                    mask |= 1 << i
        wins.append(mask)
        readings.append(
            tuple(
                log(a[left_setting[0]], b[right_setting[0]], lag, left_setting[1], right_setting[1])
                for left_setting, right_setting in STARTS
            )
        )
    return tuple(wins), tuple(zip(*readings, strict=True))


class Node(NamedTuple):
    shape: int
    depth: int | None
    stops: tuple[int, ...]


class Census:
    def __init__(self):
        self.worlds = self.roots = 0
        self.depths = Counter()
        self.world_depths = Counter()
        self.realized = Counter()
        self.shapes = defaultdict(set)
        self.metrics = Counter()

    def add(self, root, mask):
        depth = str(root.depth) if root.depth is not None else "unresolved"
        n = mask.bit_count()
        self.worlds += n
        self.roots += 1
        self.shapes[depth].add(root.shape)
        self.depths[depth] += 1
        self.world_depths[depth] += n
        for i, v in enumerate(root.stops):
            self.realized[i] += v

    def report(self):
        return {
            "worlds": self.worlds,
            "public_roots": self.roots,
            "depth_two_worlds_without_fixed_pair": self.metrics[
                "depth_two_worlds_without_fixed_pair"
            ],
            "structures": sum(map(len, self.shapes.values())),
            "structures_by_depth": {k: len(v) for k, v in sorted(self.shapes.items())},
            "public_roots_by_depth": dict(self.depths),
            "worlds_by_root_depth": dict(self.world_depths),
            "realized_worlds_by_tests": dict(self.realized),
            "metrics": dict(self.metrics),
        }


def cover(wins, members):
    masks = iter(wins[i] for i in bits(members))
    common = next(masks)
    for mask in masks:
        common &= mask
        if not common:
            break
    return common


def planner(wins, queries, intern):
    @cache
    def solve(mask):
        n = mask.bit_count()
        if cover(wins, mask):
            return Node(intern(("ready", n)), 0, (n,))
        shapes, best, result = set(), None, ()
        for kind, branch in partitions(mask, queries):
            kids = tuple(solve(b) for b in branch)
            shapes.add((kind, tuple(sorted(k.shape for k in kids))))
            if any(k.depth is None for k in kids):
                continue
            dist = (0,) + tuple(
                sum(k.stops[i] for k in kids if len(k.stops) > i)
                for i in range(1 + max(k.depth for k in kids))
            )
            key = (len(dist) - 1, sum(i * v for i, v in enumerate(dist)), tuple(reversed(dist)))
            if best is None or key < best:
                best, result = key, dist
        return Node(
            intern(("choices", tuple(sorted(shapes))) if shapes else ("stuck", n)),
            best[0] if best else None,
            result,
        )

    return solve


def fixed_pair_checker(wins, queries):
    parts = tuple(sorted({p for _, p in queries}))

    @cache
    def ready(mask):
        return bool(cover(wins, mask))

    @cache
    def fixed(mask):
        for i, first in enumerate(parts):
            unresolved = [m for part in first if (m := part & mask) and not ready(m)]
            for second in parts[i + 1 :]:
                if all(ready(b) for m in unresolved for part in second if (b := part & m)):
                    return True
        return False

    return fixed


def joint_partition(queries):
    return groups(
        tuple(next(i for i, m in enumerate(p) if m >> j & 1) for _, p in queries)
        for j in range(len(LAWS))
    )


def score_blind(wins, members):
    """Best correct count for one common submission, plus evidence-certified correct count."""
    if cover(wins, members):
        n = members.bit_count()
        return n, n
    support = Counter(i for j in bits(members) for i in bits(wins[j]))
    return max(support.values(), default=0), 0


def transport(intern):
    census = Census()
    for n, grade, field, dial in product(range(2, 6), range(2), range(2), (1, 2, 3)):
        query = Track(n, grade, field)
        outcomes = [reading(law, query, dial, 12) for law in LAWS]
        mapping = {v: 1 << i for i, v in enumerate(sorted(set(outcomes)))}
        wins = tuple(mapping[v] for v in outcomes)
        lab = tests(tuple(i for i in range(1, 7) if i != n))
        solve = planner(wins, lab, intern)
        node = solve(FULL)
        if node.depth == 2 and not fixed_pair_checker(wins, lab)(FULL):
            census.metrics["depth_two_worlds_without_fixed_pair"] += FULL.bit_count()
        census.add(node, FULL)
        census.metrics["no_test_correct"] += score_blind(wins, FULL)[0]
        off = joint_partition(tuple(q for q in lab if q[0] == "off"))
        census.metrics["off_only_correct"] += sum(score_blind(wins, m)[0] for m in off)
        census.metrics["off_only_supported"] += sum(score_blind(wins, m)[1] for m in off)
        solve.cache_clear()
    return census.report()


def restrictions(start):
    single = sum(
        1 << i
        for i, (left_setting, right_setting) in enumerate(PAIRS)
        if left_setting == start[0] or right_setting == start[1]
    )
    equal = sum(
        1 << i
        for i, (left_setting, right_setting) in enumerate(PAIRS)
        if left_setting == right_setting
    )
    copy = sum(1 << PAIRS.index(pair) for pair in set(((start[0],) * 2, (start[1],) * 2)))
    return single, equal, copy


def identification(lengths):
    # Keep one actual instrument setup per distinct partition for fixed-plan witnesses.
    representatives = {}
    menus = [(Track(n, g, f), d) for n, g, f, d in product(lengths, range(2), range(2), (1, 2, 3))]
    for track, dial in menus:
        part = groups(reading(law, track, dial) for law in LAWS)
        representatives.setdefault(part, (track, dial))
    full = len(LAWS)
    raw = {setup: tuple(reading(law, *setup) for law in LAWS) for setup in menus}
    pairs = [
        (a, b)
        for a, b in combinations(menus, 2)
        if len(set(zip(raw[a], raw[b], strict=True))) == full
    ]
    for count in range(1, 4):
        for candidate in combinations(representatives, count):
            if len(joint_partition(tuple(("counter", p) for p in candidate))) == full:
                return {
                    "fixed_minimum": count,
                    "example": [representatives[p] for p in candidate],
                    "single_probe_max_classes": max(map(len, representatives)),
                    "identifying_literal_pairs": len(pairs),
                    "literal_pairs": pairs,
                }
    raise ValueError("rack cannot identify all installations in three fixed tests")


def preparation(roots, lengths, calibration):
    """Job and as-found log are both sealed until the laboratory closes."""
    setups = {}
    for n, g, f, d in product(lengths, range(2), range(2), (1, 2, 3)):
        track = Track(n, g, f)
        p = groups(reading(law, track, d) for law in LAWS)
        setups.setdefault(p, (track, d))

    @cache
    def ready(mask):
        if mask.bit_count() <= 1:
            return True
        for members, wins in roots:
            sub = members & mask
            if sub and not cover(wins, sub):
                return False
        return True

    @cache
    def adaptive(mask):
        if ready(mask):
            return 0
        return 1 + min(
            max(adaptive(sub) for sub in branches)
            for _, branches in partitions(mask, tests(lengths))
        )

    depth = adaptive(FULL)
    fixed = calibration["fixed_minimum"]
    example = calibration["example"]
    for size in range(depth, fixed):
        for combo in combinations(setups, size):
            if all(ready(m) for m in joint_partition(tuple(("counter", p) for p in combo))):
                fixed, example = size, [setups[p] for p in combo]
                break
        if fixed == size:
            break
    return {"adaptive_worst_case": depth, "fixed_minimum": fixed, "fixed_example": example}


def core_census(lengths, intern):
    queries = tests(lengths)
    off = joint_partition(tuple(q for q in queries if q[0] == "off"))
    gates = [restrictions(s) for s in STARTS]
    slow = sum(
        1 << i
        for i, (left_setting, right_setting) in enumerate(PAIRS)
        if left_setting[0] == right_setting[0] == 1
    )
    fixed_speed = tuple(
        sum(
            1 << i
            for i, (left_setting, right_setting) in enumerate(PAIRS)
            if (left_setting[0], right_setting[0]) == (d, e)
        )
        for d, e in product((1, 2, 3), repeat=2)
    )
    strict, promised, no_coast = Census(), Census(), Census()
    raw = Counter()
    uniform_roots, promised_roots = set(), set()
    witness = None
    depth_witness = None
    for left_path, right_path, lag in product(PATHS, PATHS, (-3, 0, 3)):
        # Orient by the field: a global mirror has the same rooted experiment problem.
        left, right = Track(*left_path, 0), Track(*right_path, 1)
        wins, logs = winsets(left, right, lag)
        repairable = sum(1 << i for i, m in enumerate(wins) if m)
        raw["geometries"] += 1
        slow_misses = 6 * left.length != lag + 6 * right.length
        raw["slow_misses_geometries"] += slow_misses
        raw["universally_repairable_geometries"] += repairable == FULL
        raw["universally_repairable_slow_misses_geometries"] += slow_misses and repairable == FULL
        raw["worlds"] += len(LAWS) * len(STARTS)
        solve = planner(wins, queries, intern)
        fixed = fixed_pair_checker(wins, queries)
        for start, entries, (single, equal, copy) in zip(STARTS, logs, gates, strict=True):
            raw["stable_as_found"] += entries.count(STABLE)
            observed = defaultdict(int)
            for i, val in enumerate(entries):
                observed[val] |= 1 << i
            for log_value, group in observed.items():
                if log_value == STABLE:
                    continue
                members = group & repairable
                raw["physically_unrepairable_faults"] += (group ^ members).bit_count()
                if not members:
                    continue
                promised_roots.add((members, wins))
                if repairable == FULL:
                    uniform_roots.add((members, wins))
                node = solve(members)
                metrics = Counter()
                if node.depth == 2 and not fixed(members):
                    metrics["depth_two_worlds_without_fixed_pair"] += members.bit_count()
                    metrics["depth_two_roots_without_fixed_pair"] += 1
                # Pick a pair of ring speeds based only on the log, then grant perfect charge calibration.
                metrics["preselected_speeds_oracle_charges_correct"] += max(
                    sum(bool(wins[i] & mask) for i in bits(members)) for mask in fixed_speed
                )
                blind, certain = score_blind(wins, members)
                metrics.update(log_only_correct=blind, log_only_supported=certain)
                for o in off:
                    if sub := o & members:
                        b, c = score_blind(wins, sub)
                        metrics.update(off_and_log_correct=b, off_and_log_supported=c)
                        if witness is None and repairable == FULL and sub.bit_count() > 1:
                            pair = next(
                                (
                                    (a, b)
                                    for a in bits(sub)
                                    for b in bits(sub)
                                    if a < b
                                    and not wins[a] & wins[b]
                                    and wins[a] & single == wins[b] & single == 0
                                ),
                                None,
                            )
                            if pair:
                                a, b = pair
                                for n, g, d in product(lengths, range(2), (1, 2, 3)):
                                    probe = Track(n, g, 1)
                                    values = [reading(LAWS[i], probe, d) for i in pair]
                                    if values[0] != values[1]:
                                        witness = {
                                            "left": left,
                                            "right": right,
                                            "lag": lag,
                                            "start": start,
                                            "fault": log_value,
                                            "laws": [LAWS[i] for i in pair],
                                            "lab": {"track": probe, "dial": d, "readings": values},
                                            "example_repairs": [
                                                PAIRS[next(bits(wins[i]))] for i in pair
                                            ],
                                            "winning_counts": [wins[i].bit_count() for i in pair],
                                        }
                                        break
                for i in bits(members):
                    metrics["both_slowest_empirical_correct"] += bool(wins[i] & slow)
                    metrics["both_beams_necessary"] += not bool(wins[i] & single)
                    metrics["one_beam_oracle_correct"] += bool(wins[i] & single)
                    metrics["equal_settings_oracle_correct"] += bool(wins[i] & equal)
                    metrics["copy_as_found_oracle_correct"] += bool(wins[i] & copy)
                populations = [promised]
                if repairable == FULL:
                    populations.append(strict)
                if slow_misses:
                    populations.append(no_coast)
                for census in populations:
                    census.add(node, members)
                    census.metrics.update(metrics)
                if (
                    node.depth
                    and repairable == FULL
                    and (depth_witness is None or node.depth > depth_witness["depth"])
                ):
                    depth_witness = {
                        "left": left,
                        "right": right,
                        "lag": lag,
                        "as_found": start,
                        "fault": log_value,
                        "remaining": members.bit_count(),
                        "depth": node.depth,
                    }
        solve.cache_clear()
    calibration = identification(lengths)
    return {
        "rack_identification": calibration,
        "sealed_job_uniform": preparation(uniform_roots, lengths, calibration),
        "sealed_job_repairability_promised": preparation(promised_roots, lengths, calibration),
        "raw_stage2": dict(raw),
        "uniformly_repairable": strict.report(),
        "announced_repairability": promised.report(),
        "slow_arrivals_mismatch_with_promise": no_coast.report(),
        "confounded_fault_witness": witness,
        "deepest_uniform_root": depth_witness,
    }


def calculate():
    registry = {}

    def intern(key):
        return registry.setdefault(key, len(registry))

    full = core_census((1, 2, 3, 4, 5, 6), intern)
    reduced = core_census((1, 2, 3, 5, 6), intern)
    return {
        "version": "two-beam-qualification-v1",
        "stage1": transport(intern),
        **full,
        "without_four_tile_fixture": reduced,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the frozen census")
    args = parser.parse_args()
    result = json.dumps(calculate(), indent=2, sort_keys=True) + "\n"
    if args.write:
        OUT.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()

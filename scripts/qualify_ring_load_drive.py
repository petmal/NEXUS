"""Exact offline census for a single ring with held-out loads and drive levels."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path


LAB = tuple(product(range(1, 4), (1, 2)))
CORE = tuple(product(range(4, 7), range(3, 6)))
JOBS = tuple(combinations(CORE, 2))
FULL = tuple(range(len(LAB)))
AXES = frozenset(i for i, (load, drive) in enumerate(LAB) if load == 1 or drive == 1)
# Coefficients in the shifted basis (1, load-1, drive-1, (load-1)*(drive-1)).
EXAMPLE = ((2, 1, 1, 0), (2, 1, 1, 1))
FACTORIAL = tuple(product((1, 2, 3), range(3), range(3), (-1, 0, 1)))
TRIM_LIMIT = 64


def subsets(items):
    for size in range(len(items) + 1):
        yield from combinations(items, size)


def usable(rack):
    """Two distinct loads at each drive identify every separately affine law."""
    return all(sum(LAB[i][1] == drive for i in rack) >= 2 for drive in (1, 2))


def kick(law, point):
    base, load_gain, drive_gain, interaction = law
    x, y = (n - 1 for n in point)
    return base + load_gain * x + drive_gain * y + interaction * x * y


def extrapolate(observations, point):
    """A player can extend two measured lines in load, then extend in drive."""
    m, d = point
    values = []
    for level in (1, 2):
        (m1, k1), (m2, k2) = sorted(
            (load, k) for (load, drive), k in observations.items() if drive == level
        )[:2]
        values.append(k1 + Fraction(m - m1, m2 - m1) * (k2 - k1))
    return values[0] + (d - 1) * (values[1] - values[0])


def partition(labels):
    groups = defaultdict(int)
    for i, label in enumerate(labels):
        groups[label] |= 1 << i
    return tuple(groups.values())


@dataclass(frozen=True)
class Decision:
    shape: int
    optimal_shape: int
    # Number of installations stopping at each depth on the selected minimax policy.
    stops: tuple[int, ...]
    # Maximum number correct with 0, 1, 2, 3, or 4 adaptive experiments and a guess.
    capped: tuple[int, ...]


def combine_stops(children):
    levels = max(len(child.stops) for child in children)
    totals = [0] * (levels + 1)
    for child in children:
        for i, count in enumerate(child.stops, 1):
            totals[i] += count
    return tuple(totals)


def policy_order(stops):
    return len(stops), sum(i * n for i, n in enumerate(stops)), tuple(reversed(stops))


class Catalogue:
    def __init__(self, laws):
        self.all = (1 << len(laws)) - 1
        self.readings = tuple(tuple(kick(law, point) for point in LAB) for law in laws)
        # Every subset is tiny (at most 6 tests). Cache the full fixed-panel partitions.
        self.blocks = {
            subset: partition(tuple(row[i] for i in subset) for row in self.readings)
            for subset in subsets(FULL)
        }
        self.probes = [self.blocks[(i,)] for i in FULL]
        self.shapes = {}
        self.optimal_shapes = {}

    def search(self, rack, axes, targets):
        """Stop as soon as the entire ordered trim pair is determined."""
        partitions = [self.probes[i] for i in rack]

        @cache
        def visit(mask):
            size = mask.bit_count()
            guess = max((block & mask).bit_count() for block in targets)
            if size == guess:
                leaf = ("ready", size)
                return Decision(
                    self.shapes.setdefault(leaf, len(self.shapes)), 0, (size,), (size,) * 5
                )

            choices = set()
            for probe in partitions:
                blocks = tuple(sorted(mask & group for group in probe if mask & group))
                if len(blocks) > 1:
                    choices.add(blocks)
            if not choices:
                raise ValueError("all remaining experiments leave incompatible core programs")
            branches = [tuple(visit(group) for group in choice) for choice in choices]
            stops = min((combine_stops(kids) for kids in branches), key=policy_order)
            # Sort child IDs while retaining multiplicity; merge equivalent experiments.
            key = (
                "choices",
                tuple(sorted({tuple(sorted(k.shape for k in kids)) for kids in branches})),
            )
            best = tuple(
                sorted(
                    {
                        tuple(sorted(k.optimal_shape for k in kids))
                        for kids in branches
                        if 1 + max(len(k.stops) for k in kids) == len(stops)
                    }
                )
            )
            capped = (guess,) + tuple(
                max(sum(child.capped[cap] for child in kids) for kids in branches)
                for cap in range(4)
            )
            return Decision(
                self.shapes.setdefault(key, len(self.shapes)),
                self.optimal_shapes.setdefault(best, 1 + len(self.optimal_shapes)),
                stops,
                capped,
            )

        result = visit(self.all)
        # Once every axis reading is public, any remaining informative test is mixed.
        after_axes = [visit(group) for group in self.blocks[axes]]
        mixed_stops = combine_stops(after_axes)[1:]  # revealing the axes is free here
        visit.cache_clear()
        return result, mixed_stops


def success_counts(blocks, targets):
    """Return the modal program's wins and the wins guaranteed by its transcript."""
    correct, guaranteed = 0, 0
    for group in blocks:
        modal = max((group & t).bit_count() for t in targets)
        correct += modal
        if modal == group.bit_count():
            guaranteed += modal
    return correct, guaranteed


def add_certificate_depths(totals, catalogue, rack_subsets, targets):
    """Per installation, the fewest mixed tests that could certify it, with all axes free."""
    remaining = catalogue.all
    for mixed, subset in rack_subsets:
        certain = 0
        for group in catalogue.blocks[subset]:
            if any(group & t == group for t in targets):
                certain |= group
        newly_certain = remaining & certain
        if newly_certain:
            totals[mixed] += newly_certain.bit_count()
            remaining ^= newly_certain
        if not remaining:
            return
    raise AssertionError("the complete rack must certify every installation")


def audit(laws, racks, jobs):
    catalogue = Catalogue(laws)
    shapes_by_depth = defaultdict(set)
    setups_per_shape = Counter()
    optimal_shapes = set()
    required, fixed, realized = Counter(), Counter(), Counter()
    certificates, shortcuts, capped = Counter(), Counter(), Counter()
    envelope_tests, envelope_mixed = Counter(), Counter()
    adaptive_advantage = 0
    supported_sweep = 0
    mixed_required, mixed_realized = Counter(), Counter()
    for rack in racks:
        assert usable(rack)
        axes = tuple(i for i in rack if i in AXES)
        # Hold either coordinate at any available value and measure the entire line.
        lines = {
            tuple(i for i in rack if LAB[i][axis] == LAB[j][axis]) for axis in (0, 1) for j in rack
        }
        rack_subsets = tuple(subsets(rack))
        with_axes = sorted((len(set(s) - AXES), s) for s in rack_subsets if set(axes) <= set(s))
        # These four-test interpolation panels are valid for the entire public envelope.
        public_panels = [s for s in rack_subsets if usable(s)]
        public_mixed = min(len(set(s) - AXES) for s in public_panels)
        envelope_tests[min(map(len, public_panels))] += len(laws) * len(jobs)
        envelope_mixed[public_mixed] += len(laws) * len(jobs)
        tables = [{LAB[i]: row[i] for i in rack} for row in catalogue.readings]
        # Manhattan distance, with ties in (load, drive) order.
        nearest = {
            point: min(
                (LAB[i] for i in rack),
                key=lambda p: (abs(p[0] - point[0]) + abs(p[1] - point[1]), p),
            )
            for point in CORE
        }
        for table, law in zip(tables, laws, strict=True):
            for point in CORE:
                target = kick(law, point)
                assert -TRIM_LIMIT <= target <= TRIM_LIMIT
                assert extrapolate(table, point) == target

        for job in jobs:
            programs = [tuple(kick(law, p) for p in job) for law in laws]
            targets = partition(programs)
            result, mixed_stops = catalogue.search(rack, axes, targets)
            mixed_required[len(mixed_stops) - 1] += len(laws)
            for i, n in enumerate(mixed_stops):
                if n:
                    mixed_realized[i] += n
            depth = len(result.stops) - 1
            shapes_by_depth[depth].add(result.shape)
            setups_per_shape[result.shape] += 1
            optimal_shapes.add(result.optimal_shape)
            required[depth] += len(laws)
            for i, n in enumerate(result.stops):
                if n:
                    realized[i] += n
            for cap, n in enumerate(result.capped):
                capped[cap] += n

            fixed_depth = next(
                len(s)
                for s in rack_subsets
                if success_counts(catalogue.blocks[s], targets)[0] == len(laws)
            )
            fixed[fixed_depth] += len(laws)
            adaptive_advantage += fixed_depth > depth
            add_certificate_depths(certificates, catalogue, with_axes, targets)
            axis_wins, _ = success_counts(catalogue.blocks[axes], targets)
            shortcuts["best_after_all_available_axes"] += axis_wins
            # In a tie for physical success, prefer the sweep with more supported wins.
            line_wins, line_certain = max(
                success_counts(catalogue.blocks[line], targets) for line in lines
            )
            shortcuts["best_single_fixed_coordinate_sweep"] += line_wins
            supported_sweep += line_certain
            for law, table, program in zip(laws, tables, programs, strict=True):
                shortcuts["copy_nearest"] += tuple(table[nearest[p]] for p in job) == program
                shortcuts["oracle_copy_any_measured_reading_per_job"] += all(
                    value in table.values() for value in program
                )
                shortcuts["known_main_effects_assume_additive"] += (
                    tuple(kick((*law[:3], 0), p) for p in job) == program
                )
                shortcuts["oracle_same_trim_for_both"] += len(set(program)) == 1

    return {
        "laws": len(laws),
        "racks": len(racks),
        "job_cards": len(jobs),
        "public_setups": len(racks) * len(jobs),
        "worlds": len(laws) * len(racks) * len(jobs),
        "structures": sum(map(len, shapes_by_depth.values())),
        "structures_by_required_tests": {k: len(v) for k, v in sorted(shapes_by_depth.items())},
        "structures_by_number_of_public_setups": dict(
            sorted(Counter(setups_per_shape.values()).items())
        ),
        "optimal_only_structures_ignoring_leaf_sizes": len(optimal_shapes),
        "worlds_by_required_tests": dict(sorted(required.items())),
        "worlds_by_fixed_guarantee": dict(sorted(fixed.items())),
        "setups_with_adaptive_worst_case_advantage": adaptive_advantage,
        "worlds_by_realized_tests": dict(sorted(realized.items())),
        "worlds_by_minimum_mixed_certificate_with_axes_free": dict(sorted(certificates.items())),
        "worlds_by_worst_case_mixed_tests_with_axes_free": dict(sorted(mixed_required.items())),
        "worlds_by_realized_mixed_tests_with_axes_free": dict(sorted(mixed_realized.items())),
        "public_envelope_worlds_by_required_tests": dict(sorted(envelope_tests.items())),
        "public_envelope_worlds_by_mixed_tests_needed": dict(sorted(envelope_mixed.items())),
        "best_correct_worlds_by_adaptive_cap": dict(sorted(capped.items())),
        "supported_worlds_on_best_single_fixed_coordinate_sweep": supported_sweep,
        "shortcut_correct_worlds": dict(sorted(shortcuts.items())),
    }


def census():
    racks = tuple(s for s in subsets(FULL) if usable(s))
    return {
        "version": "single-ring-load-drive-v1",
        "lab": LAB,
        "core": CORE,
        "min_trim": -TRIM_LIMIT,
        "max_trim": TRIM_LIMIT,
        "example_laws": EXAMPLE,
        "factorial_coefficients": [[1, 2, 3], [0, 1, 2], [0, 1, 2], [-1, 0, 1]],
        "example_fixed_job": audit(EXAMPLE, (FULL,), (((5, 3),),)),
        "example_paired": audit(EXAMPLE, (FULL,), JOBS),
        "factorial_one_job": audit(FACTORIAL, (FULL,), tuple((p,) for p in CORE)),
        "factorial_paired": audit(FACTORIAL, (FULL,), JOBS),
        "factorial_paired_varied_racks": audit(FACTORIAL, racks, JOBS),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write the full JSON census to a file")
    args = parser.parse_args()
    report = json.dumps(census(), indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()

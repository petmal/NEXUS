"""Exact offline pre-qualification of ring memory and held-out beam schedules."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path


PORTS = range(4)
PAIRS = tuple(combinations_with_replacement(PORTS, 2))
ROUTES = tuple(permutations(PORTS, 2))
CARDS = tuple(a + b for a in ROUTES for b in ROUTES)
GEOMETRIES = ((3, 4), (11, 17), (58, 152))
LAB = tuple(product((1, 2, 3), repeat=2))
CONTROL = (5, 5)
TRANSFER = (5, 7)
ORIGINAL = (4, 3, 5)
GENTLE = (12, 5, 13)
GATES = (400, 1200)


def gram(mounts, i, j):
    """Two oriented windings share a store exactly when their bank IDs agree."""
    a, b = mounts[i], mounts[j]
    if not a or abs(a) != abs(b):
        return 0
    return 1 if a == b else -1


MATCHINGS = ((1, 1, 2, 2), (1, 2, 1, 2), (1, 2, 2, 1))
RETENTION = tuple(product(range(7), range(3)))
SPEED_FAMILIES = {"known-wiring", "known-retention", "wiring-and-retention"}


@cache
def laws(family):
    if family in SPEED_FAMILIES:
        layouts = MATCHINGS[:1] if family == "known-wiring" else MATCHINGS
        curves = ((0, 0),) if family == "known-retention" else RETENTION
        return tuple((m, a, b) for m in layouts for a, b in curves)
    if family == "global":
        return ((0, 0, 0, 0), (1, 2, 3, 4))
    if family == "local":
        return tuple(
            tuple((i + 1) * bit for i, bit in enumerate(bits)) for bits in product((0, 1), repeat=4)
        )
    banks = {"one-bank": 1, "two-bank": 2, "three-bank": 3}[family]
    signed = tuple(s * n for n in range(1, banks + 1) for s in (-1, 1))
    unique = {}
    for mounts in product(signed, repeat=4):
        key = tuple(gram(mounts, i, j) for i, j in PAIRS)
        unique.setdefault(key, mounts)
    return tuple(unique.values())


def cross(mount, charge, speed, currents, ring):
    """Integer units scaled by denominator**4 for four sequential crossings."""
    if charge == 0:
        return speed
    c, s, den = ring
    slot = abs(mount)
    direction = charge if mount > 0 else -charge
    current = currents[slot]
    out = (c * speed - direction * s * current) // den
    if mount:
        currents[slot] = (direction * s * speed + c * current) // den
    return out


@cache
def coefficients(mounts, route, ring):
    # The ledger is linear. Two formal basis inputs give the four leg speeds
    # for every launch pair. Zero basis inputs are not physical trial launches.
    result = []
    for first, second in ((1, 0), (0, 1)):
        currents = [0] * 5
        legs = []
        for start, charge, path in ((first, 1, route[:2]), (second, -1, route[2:])):
            speed = start * ring[2] ** 4
            for port in path:
                speed = cross(mounts[port], charge, speed, currents, ring)
                legs.append(speed)
        result.append(tuple(legs))
    return tuple(zip(*result, strict=True))


def program(transfer, den, geometry, speeds, width=1, scale=1):
    """Inverse exact flight into half-open gates. Scale multiplies all speeds."""
    legs = [a * speeds[0] + b * speeds[1] for a, b in transfer]
    if min(legs) <= 0:
        return None
    result = []
    for target, v, w in zip(GATES, legs[::2], legs[1::2], strict=True):
        # Sum the two rational flight times, scale time inversely, then floor.
        num = den**4 * (geometry[0] * w + geometry[1] * v)
        bottom = v * w * width
        if scale != 1:
            num *= scale.denominator
            bottom *= scale.numerator
        result.append(target - width * (num // bottom))
    if result[0] < 0 or result[1] < GATES[0] + width:
        return None
    return tuple(result)


def relabel(cards):
    mapping = {}
    return tuple(tuple(mapping.setdefault(i, len(mapping)) for i in card) for card in cards)


def canonical(cards):
    forward = relabel(cards)
    if len(cards) == 1:
        return forward
    return min(forward, relabel(reversed(cards)))


def partition(labels):
    blocks = defaultdict(int)
    for i, label in enumerate(labels):
        blocks[label] |= 1 << i
    return tuple(sorted(blocks.values()))


def split(mask, partition_):
    return tuple(sorted(b for group in partition_ if (b := group & mask)))


def common_partition(partitions):
    result = partitions[0]
    for part in partitions[1:]:
        result = tuple(sorted(m for a in result for b in part if (m := a & b)))
    return result


@dataclass(frozen=True)
class Decision:
    shape: int
    optimal_shape: int
    stops: tuple[int, ...]
    caps: tuple[int, ...]


def schedule_order(stops):
    return len(stops), sum(i * n for i, n in enumerate(stops)), tuple(reversed(stops))


class Bench:
    def __init__(self, mechanisms, tests, shapes, optimal_shapes):
        self.all = (1 << len(mechanisms)) - 1
        self.shapes = shapes
        self.optimal_shapes = optimal_shapes
        # Equivalent tests give the same partition of possible installations.
        self.tests = tuple(sorted(t for t in tests if len(t) > 1))
        self.fixed = []
        for size in range(len(self.tests) + 1):
            levels = set()
            for tests in combinations(self.tests, size):
                levels.add(common_partition(tests) if tests else (self.all,))
            self.fixed.append(levels)
        self.full = next(iter(self.fixed[-1]))
        self.splits = {}
        self.results = {}

    def decision(self, targets):
        """Stop on agreement about the core program. Capped policies may guess."""
        if targets in self.results:
            return self.results[targets]
        depth_limit = len(self.tests)

        @cache
        def visit(mask):
            n = mask.bit_count()
            guess = max((t & mask).bit_count() for t in targets)
            if n == guess:
                leaf = ("ready", n)
                return Decision(
                    self.shapes.setdefault(leaf, len(self.shapes)),
                    0,
                    (n,),
                    (n,) * (depth_limit + 1),
                )
            if mask not in self.splits:
                self.splits[mask] = {parts for t in self.tests if len(parts := split(mask, t)) > 1}
            children = [tuple(visit(b) for b in parts) for parts in self.splits[mask]]
            candidates = []
            for kids in children:
                counts = [0] * (1 + max(len(k.stops) for k in kids))
                for k in kids:
                    for level, num in enumerate(k.stops, 1):
                        counts[level] += num
                candidates.append(tuple(counts))
            stops = min(candidates, key=schedule_order)
            tree = tuple(sorted({tuple(sorted(k.shape for k in ks)) for ks in children}))
            optimal = tuple(
                sorted(
                    {
                        tuple(sorted(k.optimal_shape for k in ks))
                        for ks, stop in zip(children, candidates, strict=True)
                        if len(stop) == len(stops)
                    }
                )
            )
            caps = (guess,) + tuple(
                max(sum(k.caps[d] for k in kids) for kids in children) for d in range(depth_limit)
            )
            return Decision(
                self.shapes.setdefault(("choices", tree), len(self.shapes)),
                self.optimal_shapes.setdefault(optimal, len(self.optimal_shapes) + 1),
                stops,
                caps,
            )

        def certain(block):
            return any((t & block) == block for t in targets)

        if not all(map(certain, self.full)):
            result = None
        else:
            result = visit(self.all)
            forced = self.all
            certificates = Counter()
            fixed = None
            for depth, partitions in enumerate(self.fixed):
                for parts in partitions:
                    if fixed is None and all(map(certain, parts)):
                        fixed = depth
                    for b in parts:
                        if b & forced and certain(b):
                            certificates[depth] += (b & forced).bit_count()
                            forced &= ~b
                if fixed is not None and not forced:
                    break
            result = (result, fixed, certificates)
        visit.cache_clear()
        self.results[targets] = result
        return result


@dataclass(frozen=True)
class Card:
    targets: tuple[int, ...]
    nearest: int
    any_scale: int
    constant_fits: tuple[int, ...] = ()


@cache
def evaluate(family, ring, route, geometry, speeds, width):
    # Always admit or reject the WHOLE public setup, independent of hidden truth.
    mechanisms = laws(family)
    outcomes = []
    nearest = any_scale = 0
    near = min(LAB, key=lambda p: (abs(Fraction(p[1], p[0]) - Fraction(speeds[1], speeds[0])), p))
    for i, mounts in enumerate(mechanisms):
        mat = coefficients(mounts, route, ring)
        answer = program(mat, ring[2], geometry, speeds, width)
        if answer is None:
            return None
        outcomes.append(answer)
        for probe in LAB:
            proposal = program(mat, ring[2], geometry, probe, width, Fraction(speeds[0], probe[0]))
            if proposal == answer:
                any_scale |= 1 << i
                if probe == near:
                    nearest |= 1 << i
    return Card(partition(outcomes), nearest, any_scale)


class Census:
    def __init__(self, family):
        self.family = family
        self.mechanisms = laws(family)
        self.benches = {}
        self.shapes = {}
        self.optimal = {}
        self.seen = {}
        self.seen_optimal = set()
        self.totals = Counter()
        self.hist = defaultdict(Counter)

    def bench(self, rack):
        """A speed rack lists enabled speeds. A wiring-only rack names one omitted pair."""
        if rack not in self.benches:
            if self.family in SPEED_FAMILIES:
                levels = (1, 2, 3) if rack is None else rack
                tests = {
                    part
                    for v, blocks in enumerate(speed_tests(self.family), 1)
                    if v in levels
                    for part in blocks
                }
            else:
                tests = {
                    partition(gram(law, *p) for law in self.mechanisms) for p in PAIRS if p != rack
                }
            self.benches[rack] = Bench(self.mechanisms, tests, self.shapes, self.optimal)
        return self.benches[rack]

    def add(self, cards, weight, rack=None):
        self.totals["public_draws"] += weight
        if None in cards:
            self.totals["public_infeasible"] += weight
            return
        bench = self.bench(rack)
        targets = common_partition([c.targets for c in cards])
        decision = bench.decision(targets)
        if decision is None:
            self.totals["public_lab_ambiguous"] += weight
            return
        result, fixed, certificates = decision
        d = len(result.stops) - 1
        self.seen[result.shape] = d
        self.seen_optimal.add(result.optimal_shape)
        self.totals["public_qualified"] += weight
        self.totals["public_adaptive_saves_worst_case"] += weight * (fixed > d)
        self.hist["public_minimax"][d] += weight
        self.hist["public_fixed"][fixed] += weight
        for i, n in enumerate(result.stops):
            self.hist["world_realized"][i] += weight * n
        for i, n in certificates.items():
            self.hist["world_shortest_certificate"][i] += weight * n
        for i in range(7):
            self.hist["world_best_guess_with_cap"][i] += (
                weight * result.caps[min(i, len(result.caps) - 1)]
            )
        nearest = bench.all
        any_scale = bench.all
        for card in cards:
            nearest &= card.nearest
            any_scale &= card.any_scale
        if cards[0].constant_fits:
            levels = rack if rack is not None else (1, 2, 3)
            scores = []
            for v in levels:
                wins = bench.all
                for card in cards:
                    wins &= card.constant_fits[v - 1]
                scores.append(wins.bit_count())
            self.totals["known_wiring_best_constant_fit_wins"] += weight * max(scores)
        self.totals["nearest_scaled_replay_wins"] += weight * nearest.bit_count()
        self.totals["oracle_any_scaled_replay_wins"] += weight * any_scale.bit_count()
        return result.shape

    def report(self):
        n = len(self.mechanisms)
        self.hist["structures_by_minimax"] = Counter(self.seen.values())
        return dict(
            laws=n,
            structures=len(self.seen),
            optimal_structures=len(self.seen_optimal),
            worlds_drawn=n * self.totals["public_draws"],
            worlds_qualified=n * self.totals["public_qualified"],
            **self.totals,
            **{key: dict(sorted(v.items())) for key, v in self.hist.items()},
        )


@cache
def speed_tests(family):
    mechanisms = laws(family)
    return tuple(
        tuple(
            partition(Fraction(8 * gram(m, *pair), 8 + a + b * v) for m, a, b in mechanisms)
            for pair in PAIRS
        )
        for v in (1, 2, 3)
    )


@cache
def retained_flights(banks, a, b, speeds, geometry, high_loss=False, decimals=None):
    # The active part survives the crossing; its remaining energy is deposited
    # locally. Both the particle and the field use their pre-crossing values.
    c, s = Fraction(12, 13), Fraction(5, 13)
    currents = [Fraction(0)] * 2
    flights = []
    for speed, charge, route in zip(speeds, (1, -1), (banks[:2], banks[2:]), strict=True):
        travel = Fraction(0)
        for bank, length in zip(route, geometry, strict=True):
            v, old = speed, currents[bank]
            speed = c * v - charge * s * old
            if speed <= 0:
                return None
            new = charge * s * v + c * old
            extra = max(0, v - 3) if high_loss else 0
            currents[bank] = 8 * new / (8 + a + b * v + extra)
            if decimals is not None:
                speed = round(speed, decimals)
                currents[bank] = round(currents[bank], decimals)
            travel += length / speed
        flights.append(travel)
    return tuple(flights)


def release_times(flights, scale=1):
    if flights is None:
        return None
    first, second = (t - (f // scale) for t, f in zip(GATES, flights, strict=True))
    return (first, second) if first >= 0 and second > GATES[0] else None


@cache
def speed_card(family, route, geometry, speeds):
    outcomes = []
    nearest = any_scale = 0
    constant_fits = [0] * 3
    ratio = Fraction(speeds[1], speeds[0])
    near = min(LAB, key=lambda p: (abs(Fraction(p[1], p[0]) - ratio), p))
    for i, (m, a, b) in enumerate(laws(family)):
        # Relabel only the two unmarked energy banks, never the public ring ports.
        banks = relabel((tuple(m[port] for port in route),))[0]
        answer = release_times(retained_flights(banks, a, b, speeds, geometry))
        if answer is None:
            return None
        outcomes.append(answer)
        for lab_speed in (1, 2, 3):
            fitted = retained_flights(banks, a + b * lab_speed, 0, speeds, geometry)
            if release_times(fitted) == answer:
                constant_fits[lab_speed - 1] |= 1 << i
        for p in LAB:
            guess = release_times(
                retained_flights(banks, a, b, p, geometry), Fraction(speeds[0], p[0])
            )
            if guess == answer:
                any_scale |= 1 << i
                if p == near:
                    nearest |= 1 << i
    return Card(partition(outcomes), nearest, any_scale, tuple(constant_fits))


@cache
def single_speed_limits(targets, one_speed):
    scores = []
    possible = 0
    for blocks in one_speed:
        wins = 0
        for block in blocks:
            modal = max((t & block).bit_count() for t in targets)
            wins += modal
            if modal == block.bit_count():
                possible |= block
        scores.append(wins)
    return max(scores), possible.bit_count()


def add_speed_limits(census, targets, weight, one_speed):
    best, certifiable = single_speed_limits(targets, tuple(one_speed))
    n = len(census.mechanisms)
    census.totals["public_needs_two_priming_speeds"] += weight * (best < n)
    census.totals["world_no_one_speed_certificate"] += weight * (n - certifiable)
    census.totals["best_single_speed_sweep_wins"] += weight * best


def speed_population(family, speeds, paired=False, geometries=GEOMETRIES, other_speeds=None):
    census = Census(family)
    if other_speeds is not None:
        rows = product(CARDS, repeat=2)
    elif paired:
        rows = combinations(CARDS, 2)
    else:
        rows = ((card,) for card in CARDS)
    counts = Counter()
    for r in rows:
        key = r if family == "known-wiring" else (relabel(r) if other_speeds else canonical(r))
        counts[key] += 1
    one_speed = [common_partition(blocks) for blocks in speed_tests(family)]
    for group, weight in counts.items():
        for geometry in geometries:
            cards = [
                speed_card(family, r, geometry, other_speeds if i and other_speeds else speeds)
                for i, r in enumerate(group)
            ]
            census.add(cards, weight)
            if None in cards:
                continue
            targets = common_partition([c.targets for c in cards])
            add_speed_limits(census, targets, weight, one_speed)
    return census.report()


def population(
    family, ring, speeds, geometries=GEOMETRIES, *, routes="all", pair=False, width=1, missing=False
):
    if pair:
        panel = combinations(CARDS, 2)
    else:
        pool = (c for c in CARDS if routes != "same" or c[:2] == c[2:])
        panel = ((c,) for c in pool)
    orbits = Counter(canonical(cards) for cards in panel)
    omissions = tuple(combinations(PORTS, 2)) if missing else (None,)
    census = Census(family)
    for group, weight in orbits.items():
        for geometry in geometries:
            cards = [evaluate(family, ring, card, geometry, speeds, width) for card in group]
            for omitted in omissions:
                census.add(cards, weight, omitted)
    return census.report()


def geometry_pairs(missing=False, require_long=False):
    # Both jobs are independently drawn from every distinct route/length card.
    pool = tuple(product(GEOMETRIES, CARDS))
    grouped = Counter()
    for (g1, a), (g2, b) in combinations(pool, 2):
        if require_long and GEOMETRIES[-1] not in (g1, g2):
            continue
        key = canonical((a, b)) if g1 == g2 else relabel((a, b))
        grouped[(g1, g2, key)] += 1
    census = Census("two-bank")
    omissions = tuple(combinations(PORTS, 2)) if missing else (None,)
    for (g1, g2, (a, b)), weight in grouped.items():
        cards = (
            evaluate("two-bank", GENTLE, a, g1, TRANSFER, 1),
            evaluate("two-bank", GENTLE, b, g2, TRANSFER, 1),
        )
        for omitted in omissions:
            census.add(cards, weight, omitted)
    return census.report()


def withheld(family, ring, geometry):
    # Lab closes before any card is drawn. Partition by the entire vector of
    # programs; restoring label permutations here is essential for this test.
    eligible = [
        card
        for r in CARDS
        if (card := evaluate(family, ring, r, geometry, TRANSFER, 1)) is not None
    ]
    partition_ = common_partition([c.targets for c in eligible])
    bench = Census(family).bench(None)
    result, fixed, cert = bench.decision(partition_)
    return dict(
        eligible_cards=len(eligible),
        distinct_answer_vectors=len(partition_),
        worst_case=len(result.stops) - 1,
        fixed=fixed,
        realized=result.stops,
        shortest_certificates=dict(cert),
        best_guess_all_cards=result.caps,
    )


def corridor_jobs(restricted, representatives=None):
    # Two independently routed services on different lengths of the same track.
    # Each combination has the same number of labelled public draws.
    family = "wiring-and-retention"
    counts = Counter(relabel((a, b)) for a, b in product(CARDS, repeat=2))
    census = Census(family)
    all_speed_tests = [common_partition(blocks) for blocks in speed_tests(family)]
    racks = tuple(combinations((1, 2, 3), 2)) if restricted else ((1, 2, 3),)
    for (a, b), weight in counts.items():
        for first, second in product(range(1, 5), range(5, 9)):
            cards = (
                speed_card(family, a, (29 * first, 76 * first), TRANSFER),
                speed_card(family, b, (29 * second, 76 * second), TRANSFER),
            )
            for rack in racks:
                shape = census.add(cards, weight, rack)
                if shape is not None and representatives is not None:
                    representatives.setdefault(shape, (a, b, first, second, rack))
                if shape is not None:
                    targets = common_partition([c.targets for c in cards])
                    add_speed_limits(
                        census, targets, weight, [all_speed_tests[v - 1] for v in rack]
                    )
    return census.report()


def withheld_corridors():
    family = "wiring-and-retention"
    census = Census(family)
    # Any two different answer vectors differ on at least one legal paired job.
    cards = [speed_card(family, r, (29 * m, 76 * m), TRANSFER) for r in CARDS for m in range(1, 9)]
    entire = common_partition([card.targets for card in cards])
    racks = ((1, 2, 3), *combinations((1, 2, 3), 2))
    rows = {}
    for rack in racks:
        root, fixed, cert = census.bench(rack).decision(entire)
        rows[",".join(map(str, rack))] = dict(
            distinct_answer_vectors=len(entire),
            worst_case=len(root.stops) - 1,
            fixed=fixed,
            realized=root.stops,
            shortest_certificates=dict(cert),
            best_guess_all_cards=root.caps,
        )
    return rows


def compact_catalogue(recipes):
    family = "wiring-and-retention"
    census = Census(family)
    tests = [common_partition(blocks) for blocks in speed_tests(family)]
    high_conflicts = ambiguous_cards = 0
    rounding_successes = Counter()
    entries = []
    for a, b, first, second, rack in sorted(recipes):
        layout = ((a, (29 * first, 76 * first)), (b, (29 * second, 76 * second)))
        cards = [speed_card(family, r, g, TRANSFER) for r, g in layout]
        census.add(cards, 1, rack)
        add_speed_limits(
            census, common_partition([c.targets for c in cards]), 1, [tests[v - 1] for v in rack]
        )
        ambiguous = 0
        for mounts, offset, slope in laws(family):
            conflict = False
            rounded = dict.fromkeys((2, 3, 4), True)
            for route, geometry in layout:
                banks = relabel((tuple(mounts[p] for p in route),))[0]
                actual = [
                    release_times(retained_flights(banks, offset, slope, TRANSFER, geometry, high))
                    for high in (False, True)
                ]
                assert None not in actual
                conflict |= actual[0] != actual[1]
                for places in rounded:
                    pred = retained_flights(
                        banks, offset, slope, TRANSFER, geometry, decimals=places
                    )
                    rounded[places] &= release_times(pred) == actual[0]
            ambiguous += conflict
            rounding_successes.update(places for places, wins in rounded.items() if wins)
        high_conflicts += ambiguous
        ambiguous_cards += bool(ambiguous)
        entries.append(
            {
                "routes": ["".join("ABCD"[p] for p in r) for r in (a, b)],
                "length_multipliers": (first, second),
                "lab_speeds": rack,
            }
        )
    return (
        census.report(),
        entries,
        dict(rounding_successes),
        {
            "public_setups_with_indistinguishable_conflict": ambiguous_cards,
            "installation_job_pairs_with_different_programs": high_conflicts,
            "base_installation_job_pairs": len(recipes) * len(laws(family)),
        },
    )


def literal_arrivals(speeds, delay, geometry, active):
    """Original two physical rings, one launch dial, exact detector times."""
    c, s = Fraction(4, 5), Fraction(3, 5)
    charge = (1, -1)
    times = [Fraction(0), Fraction(delay)]
    speeds = list(speeds)
    for length in geometry:
        current = 0
        for i in sorted(range(2), key=lambda i: (times[i], i)):
            v = speeds[i]
            speeds[i] = c * v - s * charge[i] * current
            current = s * charge[i] * v + c * current if active else 0
            if speeds[i] <= 0:
                return None
            times[i] += length / speeds[i]
    return tuple(times)


def literal():
    cases = {}
    for u, w in ((1, 1), CONTROL, TRANSFER):
        for geometry in GEOMETRIES:
            maps = []
            for active in (False, True):
                dials = defaultdict(set)
                for d in range(1, 161):
                    t = literal_arrivals((u, w), d, geometry, active)
                    if t is not None:
                        dials[t].add(d)
                maps.append(dials)
            cold, live = maps
            windows = []
            for exact in maps:
                ticks = defaultdict(set)
                for times, delays in exact.items():
                    ticks[tuple(t // 1 for t in times)].update(delays)
                windows.append(ticks)
            cold_ticks, live_ticks = windows
            fair_ticks = cold_ticks.keys() & live_ticks.keys()
            close = sorted(t for t in fair_ticks if 1 <= t[1] - t[0] <= 10)
            example = close[0] if close else None
            shared = cold.keys() & live.keys()
            integral = sum(all(v.denominator == 1 for v in t) for t in shared)
            easy = sum(bool(cold[t] & live[t]) for t in shared)
            cases[f"{u},{w}/{geometry[0]},{geometry[1]}"] = {
                "union_targets": len(cold.keys() | live.keys()),
                "shared_targets": len(shared),
                "one_tick_gate": {
                    "union_targets": len(cold_ticks.keys() | live_ticks.keys()),
                    "shared_targets": len(fair_ticks),
                    "shared_with_blind_dial": sum(
                        bool(cold_ticks[t] & live_ticks[t]) for t in fair_ticks
                    ),
                    "shared_targets_one_to_ten_ticks_apart": len(close),
                    "closest_example": None
                    if example is None
                    else {
                        "gate_ticks": list(example),
                        "locked_delays": sorted(cold_ticks[example]),
                        "active_delays": sorted(live_ticks[example]),
                    },
                },
                "shared_integer_targets": integral,
                "shared_with_blind_dial": easy,
                "structures": int(easy > 0) + int(len(shared) > easy),
                "worlds": 2 * len(shared),
            }
    witnesses = {}
    for speeds, target in (((1, 1), (310, 320)), (CONTROL, (62, 64))):
        witnesses[str(target)] = [
            [
                d
                for d in range(1, 161)
                if literal_arrivals(speeds, d, GEOMETRIES[-1], live) == target
            ]
            for live in (False, True)
        ]
    return {"cases": cases, "witness_dials_locked_then_active": witnesses}


def run():
    rows = {}
    for family in ("global", "local", "one-bank", "two-bank", "three-bank"):
        for name, speeds in (("scale", CONTROL), ("transfer", TRANSFER)):
            rows[f"{family}/{name}"] = population(family, ORIGINAL, speeds)
    for ring_name, ring in (("original", ORIGINAL), ("gentle", GENTLE)):
        rows[f"{ring_name}/same-route"] = population("global", ring, TRANSFER, routes="same")
        rows[f"{ring_name}/linked-same-route"] = population(
            "two-bank", ring, TRANSFER, routes="same"
        )
        rows[f"{ring_name}/linked-medium"] = population(
            "two-bank", ring, TRANSFER, (GEOMETRIES[1],)
        )
    for name, speeds in (("scale", CONTROL), ("transfer", TRANSFER)):
        rows[f"gentle/{name}"] = population("two-bank", GENTLE, speeds)
    rows["gentle/three-bank"] = population("three-bank", GENTLE, TRANSFER)
    rows["gentle/coarse"] = population("two-bank", GENTLE, TRANSFER, width=8)
    rows["gentle/missing-pair"] = population("two-bank", GENTLE, TRANSFER, missing=True)
    rows["gentle/two-jobs"] = population("two-bank", GENTLE, TRANSFER, (GEOMETRIES[1],), pair=True)
    rows["gentle/long-one-job"] = population("two-bank", GENTLE, TRANSFER, (GEOMETRIES[2],))
    rows["gentle/long-two-jobs"] = population(
        "two-bank", GENTLE, TRANSFER, (GEOMETRIES[2],), pair=True
    )
    rows["gentle/two-jobs-varied"] = geometry_pairs()
    rows["gentle/one-long-of-two"] = geometry_pairs(require_long=True)
    rows["gentle/two-jobs-varied-missing"] = geometry_pairs(missing=True)
    for family in sorted(SPEED_FAMILIES):
        for name, speeds in (("scale", CONTROL), ("transfer", TRANSFER)):
            rows[f"retention/{family}/{name}"] = speed_population(family, speeds)
    for name, geometry in (
        ("medium", GEOMETRIES[1]),
        ("long", GEOMETRIES[2]),
        ("longer", (232, 608)),
    ):
        for family in ("known-retention", "wiring-and-retention"):
            rows[f"retention/{name}/{family}"] = speed_population(
                family, TRANSFER, paired=True, geometries=(geometry,)
            )
    rows["retention/two-speed-jobs"] = speed_population(
        "wiring-and-retention", TRANSFER, geometries=(GEOMETRIES[2],), other_speeds=(7, 5)
    )
    recipes = {}
    rows["retention/corridors-full"] = corridor_jobs(False)
    rows["retention/corridors-two-speeds"] = corridor_jobs(True, recipes)
    balanced, entries, rounding, high_loss = compact_catalogue(tuple(recipes.values()))
    rows["retention/structure-balanced"] = balanced
    return {
        "version": 1,
        "balanced_recipes": entries,
        "balanced_rounding_correct": rounding,
        "high_only_rival": high_loss,
        "corridor_job_withheld": withheld_corridors(),
        "literal": literal(),
        "rows": rows,
        "withheld": {
            f: withheld(f, GENTLE, GEOMETRIES[1])
            for f in ("local", "one-bank", "two-bank", "three-bank")
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = json.dumps(run(), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(payload)
    else:
        print(payload, end="")

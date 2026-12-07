"""Offline qualification of two-grade pulse timing, local scattering and opposed core tracks."""

import argparse
from collections import Counter, defaultdict
from functools import cache, lru_cache
from itertools import combinations, permutations, product
import json
from typing import NamedTuple


@cache
def pulses(k):
    return tuple(product(range(k), repeat=2))


def rules(kind, k):
    """Enumerate distinct gap maps of the allowed cyclic windows, including wraparound."""
    phases = tuple(range(k))
    tables = set()
    directions = (1,) if kind == "resonant" else (1, -1)
    widths = (3,) if kind == "wide" else (2, 3)
    for start, width, step in product(phases, widths, directions):
        window = tuple((start + i) % k for i in range(width))
        table = list(phases)
        for i, v in enumerate(window):
            table[v] = window[(i + step) % width]
        tables.add(tuple(table))
    return tuple(sorted(tables))


def local_installations(kind, n, k):
    tables = rules("handed" if kind == "shared" else kind, k)
    if kind != "shared":
        return product(tables, repeat=n)
    # Translated windows share a width and direction, but can start at different slots.
    families = defaultdict(list)
    for table in tables:
        key = min(
            tuple((table[(i + offset) % k] - offset) % k for i in range(k)) for offset in range(k)
        )
        families[key].append(table)
    return (row for family in families.values() for row in product(family, repeat=n))


class Gate(NamedTuple):
    winding: int
    key: int


def scatter(pulse, table, weight_a, key):
    """One pair of exact arrival slots in the following clock frame."""
    k = len(table)
    a, b = pulse
    relative = (b - a - key) % k
    change = table[relative] - relative
    # Solve for the shift of A that preserves weight_a*A + (3-weight_a)*B.
    shift = (-(3 - weight_a) * pow(3, -1, k) * change) % k
    return (a + shift) % k, (b + shift + change) % k


@lru_cache(maxsize=32768)
def mapping(law, path):
    """Index by encoded input (k*A+B) and return the encoded arrival slots."""
    result = []
    k = len(law[0])
    for p in pulses(k):
        for winding, key in path:
            p = scatter(p, law[winding], law[-1], key)
        result.append(k * p[0] + p[1])
    return tuple(result)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def partition(values):
    groups = defaultdict(int)
    for i, v in enumerate(values):
        groups[v] |= 1 << i
    return tuple(sorted(groups.values()))


def phase_difference(left, right, k):
    # For each grade the exact signed histogram identifies the two slots if they differ.
    # Coincident equal-grade arrivals cancel and leave all bins zero.
    return tuple(
        None if a == b else (a, b) for a, b in zip(pulses(k)[left], pulses(k)[right], strict=True)
    )


class Job(NamedTuple):
    left: tuple
    right: tuple
    source: int
    initial: int
    target: int


def jobs(n, k, wiring):
    """Winding names are assigned in order along the reference rail."""
    left = tuple(Gate(i, 0) for i in range(n))
    for order in permutations(range(n)):
        if wiring == "crossed" and (order[0] == 0 or order[-1] == n - 1):
            continue
        for pin, check in product(range(k), (0, 1)):
            right = tuple(Gate(w, pin if i == 0 else 0) for i, w in enumerate(order))
            # The reference emits at (0,0); the trim arm starts at (check,1).
            yield Job(left, right, 0, k * check + 1, 1)


class Result(NamedTuple):
    shape: int
    depth: int
    stops: tuple


class Solver:
    """Exact public-belief decision tree for uniquely accepted trim settings."""

    def __init__(self, kind, n, k, mount):
        self.laws = tuple(
            (*ts, mode)
            for ts in local_installations(kind, n, k)
            for mode in ((1, 2) if mount == "hidden" else (1,))
        )
        self.queries = tuple(
            partition(
                scatter((0, d), installation[w], installation[-1], 0) for installation in self.laws
            )
            for w, d in product(range(n), range(k))
        )
        # Give each experiment its own fixed-width field in a full transcript. XOR can
        # then identify the experiments that separate a pair of rival repairs.
        stride = max(len(q) for q in self.queries).bit_length()
        self.code = [0] * len(self.laws)
        self.low = sum(1 << (i * stride) for i in range(len(self.queries)))
        self.stride = stride
        for qi, groups in enumerate(self.queries):
            for v, p in enumerate(groups):
                for i in bits(p):
                    self.code[i] |= v << (qi * stride)
        self.shapes = {}

        @lru_cache(maxsize=150000)
        def children(mask):
            return tuple(
                sorted(
                    {
                        s
                        for q in self.queries
                        if len(s := tuple(sorted(y for p in q if (y := p & mask)))) > 1
                    }
                )
            )

        def intern(key):
            return self.shapes.setdefault(key, len(self.shapes))

        @lru_cache(maxsize=200000)
        def solve(mask, targets):
            if len(targets) == 1:
                count = mask.bit_count()
                return Result(intern(("ready", count)), 0, (count,))
            options = set()
            best = None
            for ch in children(mask):
                kids = [solve(child, restrict(targets, child)) for child in ch]
                options.add(tuple(sorted(k.shape for k in kids)))
                depth = 1 + max(k.depth for k in kids)
                stops = (0,) + tuple(
                    sum(k.stops[j] for k in kids if j < len(k.stops)) for j in range(depth)
                )
                key = (depth, sum(i * v for i, v in enumerate(stops)), tuple(reversed(stops)))
                if best is None or key < best[0]:
                    best = key, stops
            if best is None:
                raise ValueError("indistinguishable installations require different settings")
            return Result(intern(("choices", tuple(sorted(options)))), best[0][0], best[1])

        @lru_cache(maxsize=150000)
        def capped(mask, targets, left):
            guess = max(p.bit_count() for p in targets)
            if len(targets) == 1 or left == 0:
                return guess
            return max(
                sum(capped(c, restrict(targets, c), left - 1) for c in ch) for ch in children(mask)
            )

        self.solve, self.capped, self.children = solve, capped, children

    def fixed(self, mask, targets):
        """A nonadaptive panel must distinguish every pair requiring different repairs."""
        relevant = set()
        for target in targets:
            for i in bits(target):
                for j in bits(mask ^ target):
                    if i < j:
                        relevant.add(self.difference(i, j))
        clauses = []
        for m in sorted(relevant, key=int.bit_count):
            if all(c & m != c for c in clauses):
                clauses.append(m)
        return hitting(tuple(sorted(clauses)))

    @lru_cache(maxsize=400000)
    def difference(self, i, j):
        z = self.code[i] ^ self.code[j]
        return self.low & sum_or(z >> shift for shift in range(self.stride))

    def close(self):
        self.children.cache_clear()
        self.solve.cache_clear()
        self.capped.cache_clear()
        self.difference.cache_clear()
        self.shapes.clear()


def sum_or(values):
    out = 0
    for v in values:
        out |= v
    return out


def restrict(targets, mask):
    return tuple(sorted(y for t in targets if (y := t & mask)))


def optimal_shapes(shapes, roots):
    """Ignore leaf multiplicity and keep only worst-case-optimal experiments at each node."""
    simpler = {}
    projected = {}
    # Interning visits child nodes before parents, including when the DP cache evicts entries.
    for key, original in shapes.items():
        if key[0] == "ready":
            depth, signature = 0, ("ready",)
        else:
            options = [
                (
                    1 + max(projected[c][0] for c in children),
                    tuple(sorted(projected[c][1] for c in children)),
                )
                for children in key[1]
            ]
            depth = min(d for d, _ in options)
            signature = ("choices", tuple(sorted({shape for d, shape in options if d == depth})))
        projected[original] = depth, simpler.setdefault(signature, len(simpler))
    return {d: len({projected[r][1] for r in ids}) for d, ids in sorted(roots.items())}


@lru_cache(maxsize=100000)
def hitting(clauses):
    if not clauses:
        return 0
    smallest = min(clauses, key=int.bit_count)
    return 1 + min(hitting(tuple(c for c in clauses if not (c >> j) & 1)) for j in bits(smallest))


class Tally:
    def __init__(self):
        self.depth = Counter()
        self.real = Counter()
        self.shapes = defaultdict(set)
        self.scores = Counter()
        self.fixed = Counter()
        self.sweeps = Counter()
        self.pairs = Counter()
        self.setups = 0
        self.roots = 0
        self.witness = None

    def report(self):
        return {
            "setups": self.setups,
            "public_problems": self.roots,
            "worlds": sum(self.depth.values()),
            "structures": sum(map(len, self.shapes.values())),
            "structures_by_depth": {k: len(v) for k, v in sorted(self.shapes.items())},
            "worlds_by_required_depth": dict(sorted(self.depth.items())),
            "realized_tests": dict(sorted(self.real.items())),
            "fixed_minimum": dict(sorted(self.fixed.items())),
            "full_winding_sweeps": dict(sorted(self.sweeps.items())),
            "two_spacing_visits": dict(sorted(self.pairs.items())),
            "scores": dict(self.scores),
            "branch_witness": self.witness,
        }


def cells(mask, query):
    return tuple(c for p in query if (c := mask & p))


def adaptive_witness(s, job, mask, targets, d, fixed_depth, k):
    """Two first readings for which no common second probe preserves the optimum."""
    if d < 2 or fixed_depth <= d:
        return None

    def depth(c):
        return s.solve(c, restrict(targets, c)).depth

    for first, query in enumerate(s.queries):
        arms = cells(mask, query)
        if max(map(depth, arms)) != d - 1:
            continue
        seconds = []
        for c in arms:
            if depth(c) < d - 1:
                continue
            safe = [
                i for i, q in enumerate(s.queries) if all(depth(h) <= d - 2 for h in cells(c, q))
            ]
            seconds.append((c, safe))
        for (a, sa), (b, sb) in combinations(seconds, 2):
            if set(sa).isdisjoint(sb):
                winding, slot = divmod(first, k)

                def entry(c, safe):
                    law = s.laws[next(bits(c))]
                    reading = scatter((0, slot), law[winding], law[-1], 0)
                    return {
                        "reading": reading,
                        "installations": c.bit_count(),
                        "safe_second": [divmod(i, k) for i in safe],
                    }

                return {
                    "trim_order": [g.winding for g in job.right],
                    "trim_key": job.right[0].key,
                    "initial_trim": pulses(k)[job.initial],
                    "law_index_in_root": next(bits(mask)),
                    "root_size": mask.bit_count(),
                    "depth": d,
                    "fixed_depth": fixed_depth,
                    "first": (winding, slot),
                    "branches": [entry(a, sa), entry(b, sb)],
                }
    return None


def sweep_queries(s, n, k):
    # Repeating all spacings on one winding has exactly this joint observation.
    return [
        partition(
            tuple(
                (s.code[i] >> (j * s.stride)) % (1 << s.stride) for j in range(w * k, (w + 1) * k)
            )
            for i in range(len(s.laws))
        )
        for w in range(n)
    ]


def full_sweep_depth(mask, targets, sweeps):
    if len(targets) == 1:
        return 0
    return 1 + min(
        max(full_sweep_depth(c, restrict(targets, c), sweeps) for c in parts)
        for q in sweeps
        if len(parts := cells(mask, q)) > 1
    )


def paired_depth_solver(s, n, k):
    queries = [
        tuple(x & y for x in s.queries[a] for y in s.queries[b] if x & y)
        for w in range(n)
        for a, b in combinations(range(w * k, (w + 1) * k), 2)
    ]

    @lru_cache(maxsize=100000)
    def feasible(mask, targets, budget):
        if len(targets) == 1:
            return True
        if budget == 0:
            return False
        for q in queries:
            parts = cells(mask, q)
            if len(parts) > 1 and all(
                feasible(c, restrict(targets, c), budget - 1)
                for c in sorted(parts, key=int.bit_count, reverse=True)
            ):
                return True
        return False

    def minimum(mask, targets, lower, upper):
        return next(d for d in range(lower, upper + 1) if feasible(mask, targets, d))

    return minimum


def outputs(law, job, k, goal, loads, log_mode):
    left = mapping(law, job.left)
    right = mapping(law, job.right)
    service = (left[job.source], right[job.initial])
    observed = service if log_mode == "separate" else phase_difference(*service, k)
    if log_mode == "service-card":
        observed = (observed, scatter((0, 0), law[0], law[-1], 0))
    if goal == "capture":
        # The demanded grade A slot is zero, so the encoded arrival is the grade B slot.
        target = tuple(
            (left.index((job.target + f) % k), right.index((job.target + f) % k))
            for f in range(loads)
        )
    else:
        target = tuple(right.index(left[(job.target + f) % k]) for f in range(loads))
    return observed, target


def invariant_audit(laws, logs, targets):
    """Give an oracle every winding's spacing table. Can it ignore the recoil rule?"""
    by_log = defaultdict(set)
    repairs = defaultdict(Counter)
    for law, observed, repair in zip(laws, logs, targets, strict=True):
        by_log[observed].add(law[-1])
        repairs[observed, law[:-1]][repair] += 1
    return {
        "initial_log_allows_both_invariants": sum(len(by_log[x]) == 2 for x in logs),
        "gap_tables_and_log_correct": sum(max(group.values()) for group in repairs.values()),
        "gap_tables_and_log_guaranteed": sum(
            group.total() for group in repairs.values() if len(group) == 1
        ),
    }


def screen(case):
    kind, n, k, mount, goal, loads, wiring, log_mode = case
    s = Solver(kind, n, k, mount)
    tally = Tally()
    sweeps = sweep_queries(s, n, k) if case == CASES["four-clock"] else ()
    paired_depth = paired_depth_solver(s, n, k) if sweeps else None
    for job in jobs(n, k, wiring):
        tally.setups += 1
        logs, targets = zip(
            *(outputs(law, job, k, goal, loads, log_mode) for law in s.laws), strict=True
        )
        target_groups = partition(targets)
        if mount == "hidden":
            tally.scores.update(invariant_audit(s.laws, logs, targets))
        if goal == "capture":
            preset_a, preset_b = pulses(k)[job.initial]
            left_program = tuple((job.source + f) % k for f in range(loads))
            right_program = tuple(k * preset_a + (preset_b + f) % k for f in range(loads))
            for t in targets:
                left, right = zip(*t, strict=True)
                tally.scores["both_programs_must_change"] += (
                    left != left_program and right != right_program
                )
                tally.scores["identical_programs_work"] += left == right
                tally.scores["untouched_programs_work"] += (
                    left == left_program and right == right_program
                )
        for m in partition(logs):
            local = restrict(target_groups, m)
            root = s.solve(m, local)
            count = m.bit_count()
            tally.roots += 1
            tally.depth[root.depth] += count
            tally.shapes[root.depth].add(root.shape)
            tally.real.update({i: v for i, v in enumerate(root.stops) if v})
            tally.scores["log_only_correct"] += max(v.bit_count() for v in local)
            for cap, field in ((2, "best_two_correct"), (3, "best_three_correct")):
                tally.scores[field] += count if root.depth <= cap else s.capped(m, local, cap)
            f = s.fixed(m, local)
            tally.fixed[f] += count
            tally.scores["fixed_exceeds_adaptive"] += count * (f > root.depth)
            if sweeps:
                lower = full_sweep_depth(m, local, sweeps)
                tally.sweeps[lower] += count
                tally.pairs[paired_depth(m, local, lower, root.depth)] += count
                if tally.witness is None:
                    witness = adaptive_witness(s, job, m, local, root.depth, f, k)
                    if witness:
                        witness["service_log"] = logs[witness.pop("law_index_in_root")]
                        tally.witness = witness
    report = tally.report()
    if case in (FOUR, CASES["five-clock"], CASES["five-service-card"]):
        report["optimal_shapes_by_depth"] = optimal_shapes(s.shapes, tally.shapes)
    s.close()
    mapping.cache_clear()
    hitting.cache_clear()
    return report


class Case(NamedTuple):
    family: str
    windings: int
    slots: int
    mount: str
    goal: str
    production_frames: int
    wiring: str
    service_log: str


FOUR = Case("handed", 3, 4, "recoil", "capture", 2, "crossed", "gauges")
CASES = {
    "two-windings": FOUR._replace(windings=2),
    "match-only": FOUR._replace(goal="match", production_frames=1),
    "one-frame": FOUR._replace(production_frames=1),
    "one-direction": FOUR._replace(family="resonant"),
    "shared-response": FOUR._replace(family="shared"),
    "fixed-width": FOUR._replace(family="wide"),
    "five-fixed-width": FOUR._replace(family="wide", slots=5),
    "all-orders": FOUR._replace(wiring="all"),
    "four-clock": FOUR,
    "full-telemetry": FOUR._replace(service_log="separate"),
    "four-service-card": FOUR._replace(service_log="service-card"),
    "five-service-card": FOUR._replace(slots=5, service_log="service-card"),
    "hidden-invariant": FOUR._replace(mount="hidden"),
    "five-clock": FOUR._replace(slots=5),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, help="enumerate a single complete recipe")
    args = parser.parse_args()
    names = (args.case,) if args.case else CASES
    report = {name: {"case": dict(CASES[name]._asdict()), **screen(CASES[name])} for name in names}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

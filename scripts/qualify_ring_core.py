"""Offline qualification of discrete marker tracks, independent labs and one-shot core jobs."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
from typing import NamedTuple


class Core(NamedTuple):
    grade: int
    runup: int
    gaps: tuple[int, ...]
    sizes: tuple[int, ...]


class Rack(NamedTuple):
    grades: tuple
    gaps: tuple


LAUNCH = tuple(product(range(3), (-1, 1)))
BASE = tuple(product((0, 1), (-1, 1), (0, 1)))
ECHO = tuple(product((0, 1), repeat=2))
RACKS = tuple(
    Rack(g, h) for g, h in product(combinations(range(3), 2), combinations(range(1, 5), 2))
)


def launch(law, grade, setting):
    offset, tilt = law
    return 1 + (setting + offset + tilt * grade) % 3


def ring(law, speed, size, setting, gap=0):
    bias, slope, diameter, near, far = law
    echo = (near if gap <= 2 else far) if gap else 0
    return (setting + bias + slope * (speed - 1) + diameter * (size - 1) + echo) % 4


def pair_test(law, speed, outer, center, setting, gap, last=0, response=ring):
    """The feeder places the moving marker on the first ring. Report both activations."""
    outgoing = response(law, speed, outer, setting)
    if not outgoing or gap % outgoing:
        return outgoing, None
    return outgoing, response(law, outgoing, center, last, gap)


def traverse(job, speed, law, settings, response=ring):
    """Advance between exact landings. A zero register holds its position on the next tick."""
    distance = job.runup
    active = 0
    used_gaps = []
    for i, (size, setting) in enumerate(zip(job.sizes, settings, strict=True)):
        if i:
            distance += job.gaps[i - 1]
        if distance % speed:
            continue
        gap = distance if active else 0
        speed = response(law, speed, size, setting, gap)
        if active:
            used_gaps.append(gap)
        active += 1
        distance = 0
        if speed == 0:
            return i == len(job.sizes) - 1, active, tuple(used_gaps)
    return False, active, tuple(used_gaps)


def reaches_center(job, launch_law, ring_law, controls):
    return traverse(job, launch(launch_law, job.grade, controls[0]), ring_law, controls[1:])[0]


def cores(n):
    if n == 1:
        geometry = [(distance, ()) for distance in range(3, 9)]
    elif n == 2:
        geometry = [(d, (g,)) for d, g in product((2, 3, 4), range(1, 5))]
    else:
        geometry = [(d, (g, 5 - g)) for d, g in product((3, 6), range(1, 5))]
    return tuple(
        Core(g, d, gaps, sizes)
        for g, (d, gaps), sizes in product(range(3), geometry, product((1, 2), repeat=n))
    )


def controls(n):
    return product(range(3), *([range(4)] * n))


def rings(coupled):
    return tuple((*base, *echo) for base, echo in product(BASE, ECHO if coupled else ((0, 0),)))


def indices(bits):
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits ^= low


def partition(readings):
    groups = defaultdict(int)
    for i, val in enumerate(readings):
        groups[val] |= 1 << i
    return tuple(sorted(groups.values()))


def measurements(rack, laws, paired_lab):
    """Collapse queries only when all possible laws give the same observation partition."""
    launch_parts = {partition(launch(law, g, 0) for law in LAUNCH) for g in rack.grades}
    singles = {
        partition(ring(law, v, d, 0) for law in laws) for v, d in product(range(1, 4), (1, 2))
    }
    pairs = set()
    if paired_lab:
        for v, a, b, d, g in product(range(1, 4), (1, 2), (1, 2), range(4), rack.gaps):
            pairs.add(partition(pair_test(law, v, a, b, d, g) for law in laws))
    return tuple(sorted(launch_parts)), tuple(sorted(singles)), tuple(sorted(pairs))


def win_tables(job, laws):
    panels, bypass = [], []
    # The local transition is independent of how the launcher produced its input speed.
    literal = defaultdict(int)
    for settings in product(range(4), repeat=len(job.sizes)):
        speeds = {}
        for speed in (1, 2, 3):
            wins = skips = 0
            seen = defaultdict(int)
            for i, law in enumerate(laws):
                ok, active, gaps = traverse(job, speed, law, settings)
                if ok:
                    wins |= 1 << i
                    if active < len(job.sizes):
                        skips |= 1 << i
                    seen[frozenset(gaps)] |= 1 << i
            speeds[speed] = wins, skips, seen
        for dial in range(3):
            won = skipped = 0
            for i, law in enumerate(LAUNCH):
                wins, skips, seen = speeds[launch(law, job.grade, dial)]
                off = i * len(laws)
                won |= wins << off
                skipped |= skips << off
                for gaps, members in seen.items():
                    literal[gaps] |= members << off
            panels.append(won)
            bypass.append(skipped)

    # Multiple controls can work in one world. Keep every maximal coverage set.
    def maximal(items):
        keep = []
        for item in sorted(set(items), key=int.bit_count, reverse=True):
            if item and all(item & other != item for other in keep):
                keep.append(item)
        return tuple(sorted(keep))

    return maximal(panels), maximal(bypass), dict(literal)


def belief_graph(parts, size):
    """All reachable subsets for one lab, with physically distinct readouts anonymized."""
    transitions = {}

    def visit(state):
        if state in transitions:
            return
        moves = {tuple(sorted(state & b for b in p if state & b)) for p in parts}
        transitions[state] = tuple(sorted(m for m in moves if len(m) > 1))
        for m in transitions[state]:
            for sub in m:
                visit(sub)

    visit((1 << size) - 1)
    return transitions


class Beliefs:
    """Rectangle of launch and ring laws. Experiments in one lab leave the other intact."""

    def __init__(self, rack, laws, pair):
        launches, singles, pairs = measurements(rack, laws, pair)
        lgraph = belief_graph(launches, len(LAUNCH))
        rgraph = belief_graph(singles + pairs, len(laws))
        states = sorted(product(lgraph, rgraph), key=lambda s: s[0].bit_count() * s[1].bit_count())
        index = {s: i for i, s in enumerate(states)}
        self.supports = []
        self.weights = []
        self.moves = []
        for left, right in states:
            support = sum(right << (i * len(laws)) for i in indices(left))
            self.supports.append(support)
            self.weights.append(support.bit_count())
            self.moves.append(
                [(0, tuple(index[sub, right] for sub in m)) for m in lgraph[left]]
                + [(1, tuple(index[left, sub] for sub in m)) for m in rgraph[right]]
            )


class Result(NamedTuple):
    shape: int
    depth: int | None
    stops: tuple
    capped: tuple


def evaluate(graph, scores, jobs, shapes):
    """scores[i] counts correct law/job worlds after the best target-specific commit."""

    def intern(key):
        return shapes.setdefault(key, len(shapes))

    @cache
    def solve(i):
        weight = graph.weights[i]
        if scores[i] == weight * jobs:
            return intern(("safe", weight)), 0, (weight,)
        if not graph.moves[i]:
            return intern(("stuck", weight)), None, ()
        options = set()
        best = None
        for lab, children in graph.moves[i]:
            rows = [solve(j) for j in children]
            options.add((lab, tuple(sorted(row[0] for row in rows))))
            if any(row[1] is None for row in rows):
                continue
            depth = 1 + max(row[1] for row in rows)
            counts = [0] * (depth + 1)
            for _, _, child_counts in rows:
                for d, n in enumerate(child_counts, 1):
                    counts[d] += n
            stops = tuple(counts)
            cost = depth, sum(d * n for d, n in enumerate(stops)), stops[::-1]
            if best is None or cost < best[0]:
                best = cost, stops
        shape = intern(("probe", tuple(sorted(options))))
        return (shape, best[0][0], best[1]) if best else (shape, None, ())

    @cache
    def capped(i, remaining):
        if not remaining or scores[i] == jobs * graph.weights[i]:
            return scores[i]
        return max(
            (sum(capped(j, remaining - 1) for j in child) for _, child in graph.moves[i]),
            default=scores[i],
        )

    root = len(graph.moves) - 1
    shape, depth, stops = solve(root)
    result = Result(shape, depth, stops, tuple(capped(root, k) for k in range(4)))
    solve.cache_clear()
    capped.cache_clear()
    return result


class Population:
    def __init__(self):
        self.worlds = self.roots = 0
        self.shapes = defaultdict(set)
        self.depths = Counter()
        self.stops = Counter()
        self.capped = Counter()

    def record(self, result, laws, jobs=1):
        self.roots += 1
        self.worlds += laws * jobs
        d = str(result.depth) if result.depth is not None else "unresolved"
        self.shapes[d].add(result.shape)
        self.depths[d] += 1
        for i, n in enumerate(result.stops):
            if n:
                self.stops[str(i)] += n * jobs
        self.capped.update({str(i): v for i, v in enumerate(result.capped)})

    def summary(self):
        return dict(
            roots=self.roots,
            worlds=self.worlds,
            structures=sum(map(len, self.shapes.values())),
            structures_by_worst_depth={k: len(s) for k, s in sorted(self.shapes.items())},
            roots_by_worst_depth=dict(sorted(self.depths.items())),
            stops_in_guaranteed_worlds=dict(sorted(self.stops.items())),
            best_correct_with_probe_cap=dict(sorted(self.capped.items())),
        )


def best_commit(support, table):
    return max(((support & winning).bit_count() for winning in table), default=0)


def evidence_audit(jobs, tables, laws):
    """Idealized interventions grant exact hidden component values, then allow a best guess."""
    worlds = tuple(product(LAUNCH, laws))
    disclosures = {
        "none": lambda emitter, ring_law: (),
        "launch_only": lambda emitter, ring_law: emitter,
        "ring_only": lambda emitter, ring_law: ring_law,
        "launch_and_singles": lambda emitter, ring_law: (emitter, ring_law[:3]),
        "launch_singles_and_near": lambda emitter, ring_law: (emitter, ring_law[:4]),
        "launch_singles_and_far": lambda emitter, ring_law: (emitter, ring_law[:3], ring_law[4]),
    }
    for size in (1, 2):
        disclosures[f"all_except_other_diameter_{size}_tested"] = lambda emitter, r, d=size: (
            emitter,
            r[1],
            r[0] + (d - 1) * r[2],
            *r[3:],
        )
    counts = {}
    for name, disclose in disclosures.items():
        groups = partition(disclose(*w) for w in worlds)
        correct = certain = guaranteed_jobs = 0
        for job in jobs:
            table = tables[job][0]
            job_certain = 0
            for g in groups:
                n = best_commit(g, table)
                correct += n
                if n == g.bit_count():
                    certain += n
                    job_certain += n
            guaranteed_jobs += job_certain == len(worlds)
        counts[name] = dict(
            best_correct=correct, supported_worlds=certain, guaranteed_jobs=guaranteed_jobs
        )
    return dict(jobs=len(jobs), worlds=len(jobs) * len(worlds), disclosures=counts)


def twin_audit(jobs, laws, tables):
    """Matched law pairs with no shared physical winner despite identical other-lab evidence."""
    nr = len(laws)
    worlds = len(LAUNCH) * nr
    families = {
        "change_launch": [
            sum(1 << (j * nr + i % nr) for j in range(len(LAUNCH))) for i in range(worlds)
        ],
        "change_ring": [((1 << nr) - 1) << (i // nr * nr) for i in range(worlds)],
    }
    totals = {k: Counter() for k in families}
    for job in jobs:
        neighbors = [0] * worlds
        for m in tables[job][0]:
            for i in indices(m):
                neighbors[i] |= m
        for name, family in families.items():
            disjoint = pairs = 0
            for i, related in enumerate(family):
                higher = related >> (i + 1)
                pairs += higher.bit_count()
                disjoint += (higher & ~(neighbors[i] >> (i + 1))).bit_count()
            totals[name].update(pairs=pairs, disjoint=disjoint, jobs_with_witness=int(disjoint > 0))
    return totals


def matched_echo(jobs, laws, tables):
    """All winning settings count on both sides of a matched intervention."""
    pairs = disjoint = 0
    example = None
    for job in jobs:
        win = tables[job][0]
        for li, launch_law in enumerate(LAUNCH):
            for ri, law in enumerate(laws):
                # Flip exactly the bit appropriate to this core's gap.
                rival = list(law)
                j = 3 if job.gaps[-1] <= 2 else 4
                if rival[j]:
                    continue
                rival[j] = 1
                other = laws.index(tuple(rival))
                a, b = li * len(laws) + ri, li * len(laws) + other
                pairs += 1
                if any((m >> a) & 1 and (m >> b) & 1 for m in win):
                    continue
                disjoint += 1
                if example is None and not tables[job][1]:
                    example = dict(
                        job=job._asdict(),
                        launch=launch_law,
                        rings=[law, rival],
                        winning_settings=[
                            [
                                c
                                for c in controls(len(job.sizes))
                                if reaches_center(job, launch_law, r, c)
                            ]
                            for r in (law, tuple(rival))
                        ],
                    )
    return dict(pairs=pairs, disjoint=disjoint, example=example)


def fixed_full_lab(jobs, tables, laws):
    """Minimum fixed target-later plan on the fully stocked compulsory three-ring core."""
    launches, singles, pairs = measurements(Rack((0, 1, 2), (1, 2, 3, 4)), laws, True)
    nr = len(laws)

    @cache
    def sufficient(group):
        return all(any(winners & group == group for winners in tables[job][0]) for job in jobs)

    def one_launch_suffices(part):
        return all(
            sufficient(sum(1 << (i * nr + j) for i in indices(block)))
            for block in part
            for j in range(nr)
        )

    # Even complete ring disclosure leaves jobs ambiguous after any one launcher test.
    assert not any(one_launch_suffices(p) for p in launches)
    assert any(
        all((a & b).bit_count() <= 1 for a in p for b in q) for p, q in combinations(launches, 2)
    )

    @cache
    def good_ring(block):
        return all(sufficient(block << (i * nr)) for i in range(len(LAUNCH)))

    def refine(part, obs):
        return tuple(sorted(a & b for a in part for b in obs if a & b))

    actions = set(singles + pairs)
    layers = {((1 << nr) - 1,)}
    seen = set(layers)
    for k in range(len(laws)):
        if any(all(good_ring(b) for b in part) for part in layers):
            # Two launcher readings identify all launch laws, so both lower bounds are attained together.
            return {"launcher_tests": 2, "ring_tests": k, "total_tests": 2 + k}
        layers = {refine(part, obs) for part in layers for obs in actions} - seen
        seen.update(layers)
        if not layers:
            break
    raise AssertionError("full lab cannot guarantee transfer")


def run_study(n_rings, coupled):
    laws = rings(coupled)
    jobs = cores(n_rings)
    tables = {j: win_tables(j, laws) for j in jobs}
    all_worlds = (1 << (len(LAUNCH) * len(laws))) - 1
    assert all(union_masks(win) == all_worlds for win, _, _ in tables.values())
    required = [j for j in jobs if not tables[j][1]]
    populations = {
        f"{part}_{timing}": Population()
        for part in ("all", "qualified", "full_lab")
        for timing in ("first", "later")
    }
    shapes = {}

    # Scores depend on the surviving laws and physical wins, never on query names.
    @cache
    def score(table, support):
        return best_commit(support, table)

    copying = Counter()
    full_rack = Rack((0, 1, 2), (1, 2, 3, 4))
    for rack in (*RACKS, full_rack):
        graph = Beliefs(rack, laws, n_rings > 1)
        broad = not coupled or min(rack.gaps) <= 2 < max(rack.gaps)
        groups = (
            {"full_lab": required}
            if rack == full_rack
            else {"all": jobs, "qualified": required if broad else []}
        )
        totals = {p: [0] * len(graph.supports) for p in groups}
        outcomes = {}
        for job in jobs:
            win, _, paths = tables[job]
            if win not in outcomes:
                scores = tuple(score(win, state) for state in graph.supports)
                outcomes[win] = scores, evaluate(graph, scores, 1, shapes)
            scores, outcome = outcomes[win]
            for part, group in groups.items():
                if job not in group:
                    continue
                if job.grade in rack.grades:
                    copying[part] += union_masks(
                        support
                        for gaps, support in paths.items()
                        if not coupled or gaps.issubset(rack.gaps)
                    ).bit_count()
                populations[part + "_first"].record(outcome, len(laws) * len(LAUNCH))
                totals[part] = [a + b for a, b in zip(totals[part], scores, strict=True)]
        for part, group in groups.items():
            if group:
                outcome = evaluate(graph, totals[part], len(group), shapes)
                populations[part + "_later"].record(outcome, len(laws) * len(LAUNCH), len(group))
    result = dict(
        laws=len(laws) * len(LAUNCH),
        jobs=len(jobs),
        racks=len(RACKS),
        jobs_without_winning_bypass=len(required),
        exact_local_table_coverage=dict(copying),
        timing={k: v.summary() for k, v in populations.items()},
        ablations=evidence_audit(jobs, tables, laws),
        qualified_ablations=evidence_audit(required, tables, laws),
        qualified_matched_labs=twin_audit(required, laws, tables),
    )
    if coupled:
        result["flip_relevant_echo_only"] = matched_echo(jobs, laws, tables)
    if n_rings == 3:
        result["full_lab_later_fixed"] = fixed_full_lab(required, tables, laws)
    score.cache_clear()
    return result


def union_masks(items):
    whole = 0
    for item in items:
        whole |= item
    return whole


def empirical_controller(job, release, pair_readout):
    """Target-first, full stock. Search for two unit-speed legs and a stationary finish."""
    v = release(job.grade, 0)
    attempts = 1
    outer, middle, center = job.sizes
    first, second = job.gaps
    for a in range(4):
        out, mid = pair_readout(v, outer, middle, a, first, 0)
        attempts += 1
        if out == 1:
            break
    else:
        raise ValueError("no measured unit-speed feed")
    for b in range(4):
        if b:
            _, mid = pair_readout(v, outer, middle, a, first, b)
            attempts += 1
        if mid == 1:
            break
    else:
        raise ValueError("no unit-speed middle setting")
    # Reuse the proven feeder to present the center ring with the measured arrival state.
    for c in range(4):
        _, settled = pair_readout(v, outer, center, a, second, c)
        attempts += 1
        if settled == 0:
            return (0, a, b, c), attempts
    raise ValueError("no measured stationary setting")


def empirical_cost():
    counts = Counter()
    for job in cores(3):
        if job.runup != 6:
            continue
        for emitter, law in product(LAUNCH, rings(True)):
            ctl, attempts = empirical_controller(
                job, lambda g, d: launch(emitter, g, d), lambda *args: pair_test(law, *args)
            )
            assert reaches_center(job, emitter, law, ctl)
            counts[str(attempts)] += 1
    return dict(sorted(counts.items(), key=lambda row: int(row[0])))


def portability_checks():
    """An unlisted law, an observationally identical alternative boundary, and a third-ring foil."""

    def emitter(grade, setting):
        return 1 + ((-setting if grade == 1 else setting) + grade * grade) % 3

    def unlisted(_, speed, size, setting, gap=0):
        shift = (0, 2, 0, 3, 1)[gap] + (speed == 2) if gap else 0
        return (size + speed * speed + (setting if size == 1 else -setting) + shift) % 4

    # Populate only from displays on the launcher, singles and configurable two-ring rig.
    released = {(grade, d): emitter(grade, d) for grade, d in product(range(3), range(3))}
    transitions = {
        (v, size, d, 0): unlisted(None, v, size, d)
        for v, size, d in product(range(1, 4), (1, 2), range(4))
    }
    for v, a, b, first, last, g in product(
        range(1, 4), (1, 2), (1, 2), range(4), range(4), range(1, 5)
    ):
        out, second = pair_test(None, v, a, b, first, g, last, unlisted)
        if second is not None:
            key = (out, b, last, g)
            assert transitions.setdefault(key, second) == second

    def from_readings(_, v, size, d, g):
        return transitions[v, size, d, g]

    counts = Counter()
    for job in cores(3):
        if job.runup != 6:
            continue
        counts["held_out_jobs"] += 1
        for setting in controls(3):
            speed = released[job.grade, setting[0]]
            won, _, _ = traverse(job, speed, None, setting[1:], from_readings)
            if won:
                assert traverse(job, speed, None, setting[1:], unlisted)[0]
                counts["replay_wins"] += 1
                break

    # Cutoffs at 1 and 2 cannot be separated by any paired rig on a rack offering gaps 1 and 4.
    # Enumerate the core submissions under both when the physical gaps are 2 and 3.
    law = (0, 1, 1, 1, 0)

    def earlier(r, v, size, d, gap=0):
        shifted = (1 if gap == 1 else 0) if gap else 0
        return (ring(r, v, size, d) + shifted) % 4

    for v, a, b, first, last, g in product(range(1, 4), (1, 2), (1, 2), range(4), range(4), (1, 4)):
        assert pair_test(law, v, a, b, first, g, last) == pair_test(
            law, v, a, b, first, g, last, earlier
        )
    job = Core(0, 6, (2, 3), (1, 2, 1))
    winner_sets = []
    for response in (ring, earlier):
        winner_sets.append(
            {
                ctl
                for ctl in controls(3)
                if traverse(job, launch(LAUNCH[0], job.grade, ctl[0]), law, ctl[1:], response)[0]
            }
        )
    assert all(winner_sets) and winner_sets[0].isdisjoint(winner_sets[1])
    return dict(
        full_lab_empirical_probe_counts=empirical_cost(),
        unlisted_local_law=dict(counts),
        boundary_witness=dict(
            job=job._asdict(),
            tested_gaps=[1, 4],
            launch=LAUNCH[0],
            ring=law,
            winners_by_cutoff_2_then_1=[len(x) for x in winner_sets],
            common_winners=0,
        ),
    )


def report():
    studies = {
        name: run_study(n_rings, coupled)
        for name, n_rings, coupled in (
            ("single", 1, False),
            ("independent", 2, False),
            ("spacing", 2, True),
            ("three_rings", 3, True),
        )
    }
    studies["portability"] = portability_checks()
    return studies


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    data = report()
    output = json.dumps(data, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        print(output, end="")


if __name__ == "__main__":
    main()

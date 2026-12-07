"""Independent physics, adaptive and fixed-panel oracles for the mixed-pulse census."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
Q = runpy.run_path(str(ROOT / "scripts/qualify_mixed_pulse.py"))
CENSUS = ROOT / "docs/research/mixed-pulse-census.json"


def test_additive_mixture_leaves_the_old_two_test_decoder_intact():
    old = runpy.run_path(str(ROOT / "scripts/qualify_two_beam.py"))
    tests = (old["Track"](4, 0, 0), old["Track"](4, 1, 1))
    signatures = {tuple(old["reading"](law, track, 3) for track in tests) for law in old["LAWS"]}
    assert len(signatures) == len(old["LAWS"]) == 36


def test_table_free_transfer_to_a_pair_of_new_tracks():
    # Outside the qualified window family. The player has only observed single-ring readouts.
    tables = ((2, 3, 0, 1), (1, 2, 3, 0), (3, 2, 1, 0))
    assert all(t not in Q["rules"]("handed", 4) for t in tables)
    for weight in (1, 2):
        readings = [[Q["scatter"]((0, d), t, weight, 0) for d in range(4)] for t in tables]
        for job in Q["jobs"](3, 4, "crossed"):
            for path in (job.left, job.right):
                learned = []
                for a, b in product(range(4), repeat=2):
                    for winding, key in path:
                        u, v = readings[winding][(b - a - key) % 4]
                        a, b = (a + u) % 4, (a + key + v) % 4
                    learned.append(4 * a + b)
                assert tuple(learned) == Q["mapping"]((*tables, weight), path)


def test_scattering_by_exhaustive_conservation_and_relative_spacing():
    for k in (4, 5):
        pairs = tuple(product(range(k), repeat=2))
        tables = Q["rules"]("handed", k)
        assert len(tables) == 3 * k
        assert len(set(Q["local_installations"]("shared", 3, k))) == 3 * k**3
        for table, weight, key in product(tables, (1, 2), range(k)):
            outputs = []
            for a, b in pairs:
                allowed = [
                    (u, v)
                    for u, v in pairs
                    if (v - u - key) % k == table[(b - a - key) % k]
                    and (weight * (a - u) + (3 - weight) * (b - v)) % k == 0
                ]
                actual = Q["scatter"]((a, b), table, weight, key)
                assert allowed == [actual]
                # Relative input spacing covers every launch offset and mounting key in the lab.
                u, v = Q["scatter"]((0, (b - a - key) % k), table, weight, 0)
                assert actual == ((a + u) % k, (a + key + v) % k)
                assert k + min(actual) > max(a, b)
                outputs.append(actual)
            assert set(outputs) == set(pairs)


def test_detector_equivalence_and_program_replay():
    for k in (4, 5):
        pairs = tuple(product(range(k), repeat=2))
        for left, right in product(range(k * k), repeat=2):
            a, b = pairs[left]
            c, d = pairs[right]
            # Two independent signed gauges at each actual tick.
            counts = [int(a == i) + int(b == i) - int(c == i) - int(d == i) for i in range(k)]
            drift = [
                int(a == i) + 2 * int(b == i) - int(c == i) - 2 * int(d == i) for i in range(k)
            ]
            grade_b = [y - x for x, y in zip(counts, drift, strict=True)]
            grade_a = [x - z for x, z in zip(counts, grade_b, strict=True)]

            def slots(v):
                return (v.index(1), v.index(-1)) if any(v) else None

            assert Q["phase_difference"](left, right, k) == (slots(grade_a), slots(grade_b))
        for job in Q["jobs"](2, k, "crossed"):
            for tables in Q["local_installations"]("handed", 2, k):
                law = (*tables, 1)
                _, program = Q["outputs"](law, job, k, "capture", 2, "gauges")
                for frame, (left, right) in enumerate(program):
                    for path, setting in ((job.left, left), (job.right, right)):
                        out = pairs[setting]
                        for winding, key in path:
                            out = Q["scatter"](out, tables[winding], 1, key)
                        assert out == (0, frame + 1)


def test_five_slot_signed_gauges_and_full_timestamps_identify_the_same_public_roots():
    k = 5
    pairs = tuple(product(range(k), repeat=2))
    for trim_a in (0, 1):
        exact = {}
        for i, (a, b) in enumerate(pairs):
            if (a + 2 * b) % k:
                continue
            for j, (c, d) in enumerate(pairs):
                if (c + 2 * d) % k != (trim_a + 2) % k:
                    continue
                signed = Q["phase_difference"](i, j, k)
                assert exact.setdefault(signed, (i, j)) == (i, j)


def test_disjoint_second_probes_and_fixed_depth_from_public_transcripts():
    case = json.loads(CENSUS.read_text())["four-clock"]
    w = case["branch_witness"]
    job = next(
        j
        for j in Q["jobs"](3, 4, "crossed")
        if [g.winding for g in j.right] == w["trim_order"]
        and j.right[0].key == w["trim_key"]
        and list(divmod(j.initial, 4)) == w["initial_trim"]
    )
    rows = []
    for tables in Q["local_installations"]("handed", 3, 4):
        observed, target = Q["outputs"]((*tables, 1), job, 4, "capture", 2, "gauges")
        if json.loads(json.dumps(observed)) == w["service_log"]:
            readings = tuple(
                Q["scatter"]((0, d), table, 1, 0) for table in tables for d in range(4)
            )
            rows.append((readings, target))
    root = tuple(range(len(rows)))
    queries = range(12)
    assert len(root) == w["root_size"]

    def partition(ids, query):
        parts = defaultdict(list)
        for i in ids:
            parts[rows[i][0][query]].append(i)
        return {out: tuple(members) for out, members in parts.items()}

    @cache
    def can(ids, remaining):
        if len({rows[i][1] for i in ids}) == 1:
            return True
        if not remaining:
            return False
        return any(
            all(can(branch, remaining - 1) for branch in groups.values())
            for q in queries
            if len(groups := partition(ids, q)) > 1
        )

    def fixed_wins(panel):
        observed = {}
        for readings, solution in rows:
            val = tuple(readings[q] for q in panel)
            if observed.setdefault(val, solution) != solution:
                return False
        return True

    depth = w["depth"]
    assert can(root, depth) and not can(root, depth - 1)
    fixed = w["fixed_depth"]
    assert any(fixed_wins(p) for p in combinations(queries, fixed))
    assert not any(fixed_wins(p) for p in combinations(queries, fixed - 1))
    winding, slot = w["first"]
    arms = partition(root, 4 * winding + slot)
    assert all(can(branch, depth - 1) for branch in arms.values())
    second = []
    for entry in w["branches"]:
        ids = arms[tuple(entry["reading"])]
        assert len(ids) == entry["installations"]
        safe = [
            q
            for q in queries
            if all(can(branch, depth - 2) for branch in partition(ids, q).values())
        ]
        assert [list(divmod(q, 4)) for q in safe] == entry["safe_second"]
        second.append(set(safe))
    assert all(second) and second[0].isdisjoint(second[1])


def test_frozen_population_totals_and_small_recipe():
    data = json.loads(CENSUS.read_text())
    assert set(data) == set(Q["CASES"])
    shapes = {
        ("ready", 1): 0,
        ("ready", 2): 1,
        ("choices", ((0, 1),)): 2,
        ("choices", ((0, 0), (1, 1))): 3,
        ("choices", ((0, 0), (0, 3))): 4,
    }
    assert Q["optimal_shapes"](shapes, {0: {0, 1}, 1: {2, 3, 4}}) == {0: 1, 1: 1}
    for name, row in data.items():
        case = Q["CASES"][name]
        assert case._asdict() == row["case"]
        if name in ("four-clock", "five-clock", "five-service-card"):
            assert all(
                0 < count <= row["structures_by_depth"][depth]
                for depth, count in row["optimal_shapes_by_depth"].items()
            )
        laws = sum(1 for _ in Q["local_installations"](case.family, case.windings, case.slots))
        assert row["worlds"] == row["setups"] * laws * (2 if case.mount == "hidden" else 1)
        assert row["setups"] == sum(1 for _ in Q["jobs"](case.windings, case.slots, case.wiring))
        assert (
            sum(row["structures_by_depth"].values()) == row["structures"] <= row["public_problems"]
        )
        for field in ("worlds_by_required_depth", "realized_tests", "fixed_minimum"):
            assert sum(row[field].values()) == row["worlds"]
        for depth in range(1, 8):

            def tail(field):
                return sum(v for k, v in row[field].items() if int(k) >= depth)

            assert (
                tail("realized_tests") <= tail("worlds_by_required_depth") <= tail("fixed_minimum")
            )
        score = row["scores"]
        assert (
            score["log_only_correct"]
            <= score["best_two_correct"]
            <= score["best_three_correct"]
            <= row["worlds"]
        )
    four = data["four-clock"]
    assert all(
        sum(four[k].values()) == four["worlds"]
        for k in ("two_spacing_visits", "full_winding_sweeps")
    )
    small = Q["CASES"]["two-windings"]
    assert (
        json.loads(json.dumps({"case": small._asdict(), **Q["screen"](small)}))
        == data["two-windings"]
    )

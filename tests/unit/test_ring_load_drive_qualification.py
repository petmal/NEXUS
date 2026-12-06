"""Independent transfer witnesses, transcript search, and frozen census checks."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[2]
API = runpy.run_path(str(ROOT / "scripts/qualify_ring_load_drive.py"))
CENSUS = ROOT / "docs/research/ring-load-drive-census.json"


def raw_reading(law, point):
    # Evaluate in raw load and drive coordinates, independently of the shifted-basis scorer.
    c, a, b, h = law
    m, d = point
    return (c - a - b + h) + (a - h) * m + (b - h) * d + h * m * d


def test_every_rack_has_a_public_prediction_or_an_indistinguishable_rival():
    lab, core = API["LAB"], API["CORE"]
    valid = 0
    for rack in API["subsets"](tuple(range(6))):
        points = [lab[i] for i in rack]
        sample = {p: 6 - 2 * p[0] + p[1] + 2 * p[0] * p[1] for p in points}
        sparse = next((d for d in (1, 2) if sum(p[1] == d for p in points) < 2), None)
        if sparse is None:
            valid += 1
            for m, d in core:
                assert API["extrapolate"](sample, (m, d)) == 6 - 2 * m + d + 2 * m * d
            assert API["usable"](rack)
        else:
            m0 = next((m for m, d in points if d == sparse), 1)
            d0 = 3 - sparse

            def shift(m, d):
                return (m - m0) * (d - d0)

            assert all(shift(*p) == 0 for p in points)
            assert all(shift(*p) != 0 for p in core)
            for law in API["FACTORIAL"]:
                assert all(-64 <= raw_reading(law, p) + shift(*p) <= 64 for p in core)
            assert not API["usable"](rack)
    assert valid == 16


def transcript_oracle(lab_rows, answers, identifiers):
    """Group by displayed integer readings, retaining counts and best guesses on each branch."""

    @cache
    def visit(members):
        outcomes = Counter(answers[i] for i in members)
        modal = max(outcomes.values())
        if modal == len(members):
            key = ("done", modal)
            return identifiers.setdefault(key, len(identifiers)), (modal,) * 5
        options = set()
        best = [modal] * 5
        for q in range(len(lab_rows[0])):
            buckets = defaultdict(list)
            for i in members:
                buckets[lab_rows[i][q]].append(i)
            if len(buckets) <= 1:
                continue
            branches = [visit(tuple(v)) for v in buckets.values()]
            options.add(tuple(sorted(shape for shape, _ in branches)))
            for cap in range(1, 5):
                best[cap] = max(best[cap], sum(scores[cap - 1] for _, scores in branches))
        key = ("experiments", frozenset(options))
        return identifiers.setdefault(key, len(identifiers)), tuple(best)

    result = visit(tuple(range(len(lab_rows))))
    visit.cache_clear()
    return result


def test_full_bench_against_direct_transcripts_and_shortcut_counts():
    data = json.loads(CENSUS.read_text())["factorial_paired"]
    laws, lab = API["FACTORIAL"], API["LAB"]
    rows = [tuple(raw_reading(law, p) for p in lab) for law in laws]
    ids, shapes, totals = {}, Counter(), Counter()
    by_axes = defaultdict(list)
    for i, row in enumerate(rows):
        by_axes[tuple(n for p, n in zip(lab, row, strict=True) if 1 in p)].append(i)
    axis_guess = axis_certain = copy = sweep_guess = sweep_certain = 0
    for job in combinations(API["CORE"], 2):
        answers = [tuple(raw_reading(law, p) for p in job) for law in laws]
        shape, caps = transcript_oracle(rows, answers, ids)
        shapes[shape] += 1
        totals.update(dict(enumerate(caps)))
        for members in by_axes.values():
            counts = Counter(answers[i] for i in members)
            axis_guess += max(counts.values())
            axis_certain += len(members) if len(counts) == 1 else 0
        # A single sweep at load 3 attains the full bench's best line for every card.
        by_sweep = defaultdict(Counter)
        for row, pair in zip(rows, answers, strict=True):
            by_sweep[row[-2:]][pair] += 1
        sweep_guess += sum(max(counts.values()) for counts in by_sweep.values())
        sweep_certain += sum(
            sum(counts.values()) for counts in by_sweep.values() if len(counts) == 1
        )
        copy += sum(set(pair) <= set(row) for pair, row in zip(answers, rows, strict=True))
    assert len(shapes) == data["structures"] == 2
    assert sorted(shapes.values()) == [3, 33]
    assert {str(i): n for i, n in totals.items()} == data["best_correct_worlds_by_adaptive_cap"]
    assert axis_certain == 0
    assert axis_guess == data["shortcut_correct_worlds"]["best_after_all_available_axes"] == 972
    assert (
        sweep_guess == data["shortcut_correct_worlds"]["best_single_fixed_coordinate_sweep"] == 1764
    )
    assert sweep_certain == data["supported_worlds_on_best_single_fixed_coordinate_sweep"] == 900
    assert copy == data["shortcut_correct_worlds"]["oracle_copy_any_measured_reading_per_job"]


def test_frozen_all_panels_and_mixed_certificates():
    data = json.loads(CENSUS.read_text())
    assert json.loads(json.dumps(API["census"]())) == data
    assert data["example_fixed_job"]["best_correct_worlds_by_adaptive_cap"]["1"] == 2
    assert data["example_paired"]["structures"] == 1
    varied = data["factorial_paired_varied_racks"]
    assert varied["worlds"] == 16 * 36 * 81
    assert varied["structures"] == varied["optimal_only_structures_ignoring_leaf_sizes"] == 25
    # Verify individual-world certificates via sets of answers after each possible single mixed test.
    one_mixed = 0
    ids, roots, capped = {}, set(), Counter()
    for rack in API["subsets"](tuple(range(6))):
        if not API["usable"](rack):
            continue
        points = [API["LAB"][i] for i in rack]
        laws = API["FACTORIAL"]
        lab_rows = [tuple(raw_reading(law, p) for p in points) for law in laws]
        axes = [p for p in points if 1 in p]
        tests = [[*axes, p] for p in points if 1 not in p]
        for job in API["JOBS"]:
            answers = [tuple(raw_reading(law, p) for p in job) for law in laws]
            shape, scores = transcript_oracle(lab_rows, answers, ids)
            roots.add(shape)
            capped.update(dict(enumerate(scores)))
            certain = set()
            for tests_used in tests:
                groups = defaultdict(list)
                for i, law in enumerate(laws):
                    groups[tuple(raw_reading(law, p) for p in tests_used)].append(i)
                for group in groups.values():
                    if len({answers[i] for i in group}) == 1:
                        certain.update(group)
            one_mixed += len(certain)
    assert len(roots) == varied["structures"]
    assert {str(k): n for k, n in capped.items()} == varied["best_correct_worlds_by_adaptive_cap"]
    assert varied["worlds_by_minimum_mixed_certificate_with_axes_free"] == {
        "1": one_mixed,
        "2": varied["worlds"] - one_mixed,
    }

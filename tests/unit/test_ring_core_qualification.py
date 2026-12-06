"""Check the proposed marker track independently at tick and public-policy level."""

from itertools import product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
A = runpy.run_path(str(ROOT / "scripts/qualify_ring_core.py"))
CENSUS = ROOT / "docs/research/ring-core-census.json"


def tick_run(job, speed, law, settings, third_shift=0):
    """Advance a single tick, count exact ring contacts, then check one further tick."""
    positions = [job.runup]
    for g in job.gaps:
        positions.append(positions[-1] + g)
    pos = 0
    hits = []
    for _ in range(positions[-1] + 2):
        pos += speed
        if pos > positions[-1]:
            break
        if pos in positions:
            i = positions.index(pos)
            distance = pos - hits[-1] if hits else 0
            bias, response, size, near, far = law
            change = (near if distance <= 2 else far) if hits else 0
            speed = (
                settings[i]
                + bias
                + response * (speed - 1)
                + size * (job.sizes[i] - 1)
                + change
                + (third_shift if len(hits) == 2 else 0)
            ) % 4
            hits.append(pos)
        if speed == 0:
            return pos == positions[-1] and pos + speed == pos, hits
    return False, hits


def test_tick_oracle_acceptance_including_skips_and_persistent_stop():
    for n in (1, 2, 3):
        for job in A["cores"](n)[::11]:
            for law in A["rings"](True)[::3]:
                for knobs in product(range(4), repeat=n):
                    for speed in (1, 2, 3):
                        expected, hits = tick_run(job, speed, law, knobs)
                        actual, active, gaps = A["traverse"](job, speed, law, knobs)
                        assert (actual, active, gaps) == (
                            expected,
                            len(hits),
                            tuple(y - x for x, y in zip(hits, hits[1:])),
                        )


def test_all_player_settings_agree_with_compressed_lab_partitions():
    laws = A["rings"](True)
    rack = A["Rack"]((0, 1), (1, 4))
    emitter, single, pair = A["measurements"](rack, laws, True)
    partition = A["partition"]
    assert set(emitter) == {
        partition(A["launch"](law, g, d) for law in A["LAUNCH"])
        for g, d in product(rack.grades, range(3))
    }
    assert set(single) == {
        partition(A["ring"](law, v, s, d) for law in laws)
        for v, s, d in product(range(1, 4), (1, 2), range(4))
    }
    assert set(pair) == {
        partition(A["pair_test"](law, v, a, b, i, g, j) for law in laws)
        for v, a, b, i, g, j in product(range(1, 4), (1, 2), (1, 2), range(4), rack.gaps, range(4))
    }


def test_overlap_terminal_and_before_handoff_guesses():
    # One ring law, two launcher laws. On job 1 the same setting wins both laws.
    class Graph:
        weights = [1, 1, 2]
        moves = [[], [], [(0, (0, 1))]]

    assert A["best_commit"](3, (1, 3)) == 2
    first = A["evaluate"](Graph(), (1, 1, 2), 1, {})
    later = A["evaluate"](Graph(), (2, 2, 3), 2, {})
    assert first.depth == 0 and first.capped[0] == 2
    assert later.depth == 1 and later.capped[:2] == (3, 4) and later.stops == (0, 2)


def test_same_lab_transcripts_different_required_core_settings():
    job = A["Core"](1, 6, (2, 3), (1, 2, 1))
    for rr in A["rings"](True):
        settings = []
        for shift in (0, 1):
            settings.append(
                {
                    c
                    for c in A["controls"](3)
                    if tick_run(
                        job, A["launch"](A["LAUNCH"][0], job.grade, c[0]), rr, c[1:], shift
                    )[0]
                }
            )
        assert all(settings) and settings[0].isdisjoint(settings[1])
    report = json.loads(CENSUS.read_bytes())
    assert report["portability"] == json.loads(json.dumps(A["portability_checks"]()))


def test_frozen_core_counts_and_one_ring_public_policy():
    data = json.loads(CENSUS.read_bytes())
    assert json.loads(json.dumps(A["run_study"](1, False))) == data["single"]
    for name in ("single", "independent", "spacing", "three_rings"):
        for v in data[name]["timing"].values():
            assert sum(v["roots_by_worst_depth"].values()) == v["roots"]
            assert sum(v["structures_by_worst_depth"].values()) == v["structures"]
            if "unresolved" not in v["roots_by_worst_depth"]:
                assert sum(v["stops_in_guaranteed_worlds"].values()) == v["worlds"]
            assert list(v["best_correct_with_probe_cap"].values()) == sorted(
                v["best_correct_with_probe_cap"].values()
            )

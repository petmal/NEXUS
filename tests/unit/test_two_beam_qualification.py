"""Independent marker flights, exhaustive repair controls and fixed calibration witnesses."""

from itertools import product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
Q = runpy.run_path(str(ROOT / "scripts/qualify_two_beam.py"))


def tick(law, track, dial):
    position = ticks = 0
    velocity = dial
    while position < 6 * track.length:
        ticks += 1
        position += velocity
        if position % (6 * law.drag_interval) == 0 and track.grade == law.drag_grade:
            velocity = max(1, velocity - 1)
    dose = {"none": 0, "distance": track.length // 2, "time": ticks // 6}
    return ticks, velocity, dose[law.background] + track.field * dose[law.field]


def test_lossless_detector_counts_true_arrivals_and_late_tail():
    # Emit one marker every tenth of a second for ten seconds. Field erosion removes
    # ninety markers in this intentionally long instrument check outside the core panel.
    t = Q["Track"](90, 0, 1)
    law = Q["Law"](1, 2, "none", "time")
    arrivals = Q["counter"](law, t, 1, 100, 1, 0, 640)
    assert arrivals == tuple((tick, 1) for tick in range(549, 640, 10))
    assert sum(n for _, n in arrivals) == 10
    off = t._replace(field=0)
    assert len(Q["counter"](law, off, 1, 100, 1, 0, 550)) == 10
    assert len(Q["counter"](law, off, 1, 100, 1, 0, 640)) == 100
    assert Q["counter"](law, off, 1, 100, 0, 0, 541) == ((540, 100),)


def test_tick_physics_and_all_legal_repairs():
    for track, dial, law in product(
        (Q["Track"](*p) for p in product(range(1, 7), range(2), range(2))),
        (1, 2, 3),
        Q["LAWS"],
    ):
        assert tick(law, track, dial) == Q["flight"](law, track, dial)
    for a, b, lag in product(Q["PATHS"], Q["PATHS"], (-3, 0, 3)):
        left, right = Q["Track"](*a, 0), Q["Track"](*b, 1)
        wins, logs = Q["winsets"](left, right, lag)
        for i, law in enumerate(Q["LAWS"]):

            def endpoints(track, delay):
                rows = {}
                for dial, count in Q["SETTINGS"]:
                    time, speed, lost = tick(law, track, dial)
                    n = max(0, count - lost)
                    rows[dial, count] = time + delay, n, n * speed
                return rows

            left_end, right_end = endpoints(left, 0), endpoints(right, lag)
            for j, (u, v) in enumerate(Q["PAIRS"]):
                assert bool(wins[i] & (1 << j)) == (
                    left_end[u][1] > 0 and left_end[u] == right_end[v]
                )
            for j, (u, v) in enumerate(Q["STARTS"]):
                t, n, p = left_end[u]
                s, m, q = right_end[v]
                expected = ("timing", t - s) if t != s else ("collision", n - m, p - q)
                assert logs[j][i] == expected  # both initial pulses always have survivors


def test_frozen_census_and_fault_witness():
    census = json.loads((ROOT / "docs/research/two-beam-census.json").read_text())
    assert json.loads(json.dumps(Q["calculate"]())) == census
    raw = census["raw_stage2"]
    promised = census["announced_repairability"]
    assert (
        raw["worlds"]
        == raw["physically_unrepairable_faults"] + raw["stable_as_found"] + promised["worlds"]
    )
    for population in (
        "stage1",
        "uniformly_repairable",
        "announced_repairability",
        "slow_arrivals_mismatch_with_promise",
    ):
        row = census[population]
        assert sum(row["realized_worlds_by_tests"].values()) == row["worlds"]
        assert sum(row["structures_by_depth"].values()) == row["structures"]
    witness = census["confounded_fault_witness"]
    laws = [Q["Law"](*x) for x in witness["laws"]]
    wins, _ = Q["winsets"](
        Q["Track"](*witness["left"]), Q["Track"](*witness["right"]), witness["lag"]
    )
    a, b = [wins[Q["LAWS"].index(x)] for x in laws]
    assert a and b and a & b == 0
    for n, g, d in product(range(1, 7), range(2), (1, 2, 3)):
        assert tick(laws[0], Q["Track"](n, g, 0), d) == tick(laws[1], Q["Track"](n, g, 0), d)
    for panel in (census, census["without_four_tile_fixture"]):
        sequence = panel["rack_identification"]["example"]
        observed = {
            tuple(Q["reading"](law, Q["Track"](*t), d) for t, d in sequence) for law in Q["LAWS"]
        }
        assert len(observed) == len(Q["LAWS"])


def test_slow_fallback_is_executable_from_two_observations():
    for a, b, lag in product(Q["PATHS"], Q["PATHS"], (-3, 0, 3)):
        left, right = Q["Track"](*a, 0), Q["Track"](*b, 1)
        for law in Q["LAWS"]:
            # No fitted drag, background or field coefficient is consulted by this player.
            t, nl = Q["reading"](law, left, 1)
            s, nr = Q["reading"](law, right, 1)
            options = [
                (left_count, right_count)
                for left_count, right_count in product(range(8, 13), repeat=2)
                if t == lag + s and left_count - (16 - nl) == right_count - (16 - nr) > 0
            ]
            arrival_l, _, loss_l = tick(law, left, 1)
            arrival_r, _, loss_r = tick(law, right, 1)
            direct = [
                (left_count, right_count)
                for left_count, right_count in product(range(8, 13), repeat=2)
                if Q["log"](
                    Q["Flight"](arrival_l, 1, loss_l),
                    Q["Flight"](arrival_r, 1, loss_r),
                    lag,
                    left_count,
                    right_count,
                )
                == Q["STABLE"]
            ]
            assert options == direct


def test_two_experiments_are_necessary_on_the_public_witness():
    data = json.loads((ROOT / "docs/research/two-beam-census.json").read_text())
    w = data["deepest_uniform_root"]
    wins, logs = Q["winsets"](Q["Track"](*w["left"]), Q["Track"](*w["right"]), w["lag"])
    initial = Q["STARTS"].index(tuple(map(tuple, w["as_found"])))
    candidates = [i for i, val in enumerate(logs[initial]) if val == tuple(w["fault"])]
    assert len(candidates) == w["remaining"]

    def ready(members):
        return any(all((wins[i] >> j) & 1 for i in members) for j in range(len(Q["PAIRS"])))

    assert not ready(candidates)
    for n, g, f, d in product(range(1, 7), range(2), range(2), (1, 2, 3)):
        groups = {}
        for i in candidates:
            val = Q["reading"](Q["LAWS"][i], Q["Track"](n, g, f), d)
            groups.setdefault(val, []).append(i)
        assert any(not ready(group) for group in groups.values())

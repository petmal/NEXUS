"""Exact checks of the offline three-lab census and its finite-family information model."""

from fractions import Fraction as F
from math import ceil
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def modules():
    import importlib

    with pytest.MonkeyPatch.context() as mp:
        mp.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
        yield (
            importlib.import_module("three_lab_physics"),
            importlib.import_module("qualify_three_lab_passages"),
        )


def test_real_gap_partitions_agree_with_event_queue_including_order_ties(modules):
    p, _ = modules
    for mount in p.MOUNTS:
        for kind, retention in ((0, 0), (1, 1)):
            track = (mount, 3, 2, 5, kind, retention)
            blocks = p.continuous_flights(*track, 8)
            probes = {F(i, 4) for i in range(1, 33)}
            for lo, _, hi, _, *_ in blocks:
                probes.update((lo, hi, (lo + hi) / 2))
            for gap in sorted(probes - {F(0)}):
                times = [
                    e[4:]
                    for e in blocks
                    if (e[0] < gap or e[0] == gap and e[1]) and (gap < e[2] or gap == e[2] and e[3])
                ]
                actual = p.flight(*track, gap)
                assert times == [(actual.positive_time, actual.negative_time, actual.impact)]


def test_first_pass_unreachable_on_integer_clock_but_later_pass_wins(modules):
    p, _ = modules
    j = p.Job((1,), 1, 2, 3, 2, 1, 2)
    law = (0, 0, 1, 1)
    C, period, aperture = j.circumference, j.period, F(3, 2)
    in_speed = C / period
    found = set()
    for g in range(1, 33):
        shot = p.flight(j.mount, j.length, j.positive, j.negative, *law[:2], g)
        actual = {(a, k) for a, k, _, _ in p.schedules(j, shot, g, *law[2:], aperture)}
        # Independent oracle: build the absolute-time pickup windows explicitly.
        post = C / p.steady_period(2, j.count, j.diameter, j.spin, 1) + p.pickup_increment(
            shot.impact, 1
        )
        expected = set()
        for t in range(ceil(period + aperture / in_speed)):
            plus = t + shot.positive_time
            if not period <= plus < period + aperture / in_speed:
                continue
            opening = plus + (F(C, 2) - (plus - period) * in_speed) / post
            negative = t + g + shot.negative_time
            k = 0
            while opening <= negative:
                if negative < opening + aperture / post:
                    expected.add(((t, t + g), k))
                opening += C / post
                k += 1
        assert expected == actual
        found |= actual
    assert ((23, 34), 1) in found and all(k > 0 for _, k in found)
    assert p.earliest_continuous(j, law, aperture, 32, minimum_gap=1) == 0


def test_capture_windows_keep_their_physical_endpoints(modules):
    p, _ = modules
    # Half a circumference from capture, speed two on a circle of length sixteen.
    assert p.passage(0, 4, 2, 16, 1) == 0
    assert p.passage(0, F(9, 2), 2, 16, 1) is None
    assert p.passage(0, 12, 2, 16, 1) == 1
    assert p.passage(0, -1, 2, 16, 1) is None
    assert isinstance(p.pickup_increment(2, 1), F)


def test_every_added_installation_distinguishes_count_scaled_capture(modules):
    from qualify_three_lab_multicharge import schedules
    from nexus.ontology.three_lab.installation import catalogue, installation, winners

    physics, _ = modules
    start = len(catalogue())
    for bits in physics.LAWS:
        cards = catalogue(multi_charge=True, orbit=bits[2])[start:]
        assert {j.positive_count for j in cards} == {2, 3}
        for job in cards:
            actual, rival = schedules(job, job.positive_count, bits)
            assert actual and rival and actual.isdisjoint(rival)
            assert actual == winners(job, installation(bits))


def test_omitting_the_period_requires_orbit_evidence_on_every_added_card(modules):
    from qualify_three_lab_multicharge import without_period
    from nexus.ontology.three_lab.installation import catalogue, installation, winners

    physics, _ = modules
    layouts = catalogue(multi_charge=True, orbit=None)[len(catalogue()):]
    wins = [[winners(job, installation(bits)) for bits in physics.LAWS] for job in layouts]
    assert without_period(wins) == {
        "public_cards": 16,
        "structures": 15,
        "worlds": 256,
        "best_blind_wins": 31,
        "cards_by_worst_case_readings": {4: 16},
        "worlds_by_optimal_readings": {3: 46, 4: 210},
        "worlds_with_disjoint_orbit_alternative": 256,
    }


def test_reading_depth_includes_priming_and_omitted_lab_witnesses(modules):
    p, q = modules
    assert q.observable_axes() == len(p.LAWS) == 16
    # Only retention matters here, but a fresh positive must precede the follower.
    assert set(q.decision(q.groups((1,)))[0]) == {2}
    assert set(q.decision(tuple(1 << i for i in range(16)))[0]) == {4}
    assert q.pair_witnesses(q.groups((1,)), (0, 1), q.ALL) == q.ALL
    assert q.pair_witnesses(q.groups((1,)), (3,), q.ALL) == 0
    for v in (1, 2, 3):
        for h in (0, 1):
            assert p.pickup_increment(v, h) * min(1, v) == p.pickup_increment(v, h)
    half = F(1, 2)
    assert len({p.pickup_increment(half, h) * factor for h in (0, 1) for factor in (1, half)}) == 4


def test_slow_negative_physically_misses_every_first_pickup(modules):
    p, _ = modules
    job = p.Job((1,), 1, 3, 1, 2, 1, 3)
    law = (0, 0, 0, 0)
    life, aperture = 32, F(3, 2)
    # The positive reaches the only coil first, even at an arbitrarily short release delay.
    blocks = p.continuous_flights(job.mount, 1, 3, 1, 0, 0, life)
    assert len(blocks) == 1
    lo, lc, hi, hc, tp, tn, v = blocks[0]
    assert (lo, lc, hi, hc) == (0, False, 32, True)
    post = p.transfer_speed(2, 1, 3, 0, 0, v)
    assert tn - tp > (F(job.circumference, 2) + aperture) / post
    assert p.earliest_continuous(job, law, aperture, life) == 1
    shot = p.flight(job.mount, 1, 3, 1, 0, 0, 3)
    assert ((15, 18), 1) in {(a, k) for a, k, _, _ in p.schedules(job, shot, 3, 0, 0, aperture)}

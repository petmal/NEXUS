"""Independent schedule enumeration and continuous-clock qualification for the pilot physics."""

from fractions import Fraction as F
from functools import cache
from math import ceil
from pathlib import Path
import sys

# The offline qualification also runs with a stock Python and an uninstalled checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nexus.ontology.three_lab.physics import (  # noqa: E402
    LAWS as LAWS, MOUNTS as MOUNTS, Job as Job, exchange, flight as flight, jobs as jobs,
    passage as passage, pickup_increment as pickup_increment, ring_reading as ring_reading,
    steady_period as steady_period, transfer_speed,
)


def schedules(job, shot, gap, orbit, uptake, aperture):
    """All viable integer clock pairs; attach diagnostics for two incorrect timing laws."""
    period, circumference = job.period, job.circumference
    initial = circumference / period
    speed = transfer_speed(
        job.diameter, job.spin, job.count, orbit, uptake, shot.impact, job.positive_count
    )
    wait = gap + shot.negative_time - shot.positive_time
    if wait <= 0:
        return
    begin = max(0, ceil(period - shot.positive_time))
    end = ceil(period + aperture / initial - shot.positive_time)
    for start in range(begin, end):
        offset = initial * (start + shot.positive_time - period)
        lap = passage(offset, wait, speed, circumference, aperture)
        if lap is not None:
            launch_model = transfer_speed(
                job.diameter, job.spin, job.count, orbit, uptake, job.positive, job.positive_count
            )
            frozen = passage(offset, wait, initial, circumference, aperture)
            launch = passage(offset, wait, launch_model, circumference, aperture)
            yield (start, start + gap), lap, frozen, launch


@cache
def continuous_flights(slots, length, positive, negative, kind, retention, lifetime):
    """Partition 0 < release gap <= lifetime at all physical crossing-order changes."""
    # An independent coil is touched at most twice. Condition on each order locally.
    branches = [(F(0), False, F(lifetime), True, F(0), F(0), F(positive), F(negative))]
    prev = 0
    for slot in slots:
        distance = (slot - prev) * length
        following = []
        for lo, lc, hi, hc, tp, tn, vp, vn in branches:
            tp, tn = tp + distance / vp, tn + distance / vn
            split = tp - tn
            for plus_first in (True, False):
                left, lclosed, right, rclosed = lo, lc, hi, hc
                if plus_first and split > lo:
                    left, lclosed = split, True
                if not plus_first and split <= hi:
                    right, rclosed = split, False
                if left > right or (left == right and not (lclosed and rclosed)):
                    continue
                if plus_first:
                    out_p, current = exchange(kind, retention, vp, 1, F(0))
                    out_n, _ = exchange(kind, retention, vn, -1, current)
                else:
                    out_n, current = exchange(kind, retention, vn, -1, F(0))
                    out_p, _ = exchange(kind, retention, vp, 1, current)
                if min(out_p, out_n) > 0:
                    following.append((left, lclosed, right, rclosed, tp, tn, out_p, out_n))
        branches, prev = following, slot
    tail = (5 - prev) * length
    return tuple(
        (lo, lc, hi, hc, tp + tail / vp, tn + tail / vn, vp)
        for lo, lc, hi, hc, tp, tn, vp, vn in branches
    )


def earliest_continuous(job, law, aperture, lifetime, minimum_gap=0):
    """Existence proof over real release clocks, including boundaries at tied crossings."""
    kind, retention, orbit, uptake = law
    c, period = job.circumference, job.period
    initial = c / period
    earliest = None
    for lo, _, hi, hc, tp, tn, impact in continuous_flights(
        job.mount, job.length, job.positive, job.negative, kind, retention, lifetime
    ):
        if minimum_gap > hi or (minimum_gap == hi and not hc):
            continue
        lo = max(lo, minimum_gap)
        # Start clock >= 0; positive capture offset ranges over [smallest, aperture).
        smallest = max(0, initial * (tp - period))
        if smallest >= aperture:
            continue
        speed = transfer_speed(
            job.diameter, job.spin, job.count, orbit, uptake, impact, job.positive_count
        )
        low = speed * (lo + tn - tp) - F(c, 2) + smallest
        high = speed * (hi + tn - tp) - F(c, 2) + aperture
        k = max(0, (low - aperture) // c + 1)
        if k * c < high and (earliest is None or k < earliest):
            earliest = k
    return earliest

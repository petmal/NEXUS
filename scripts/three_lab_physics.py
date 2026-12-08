"""Exact, offline proposal for a fixed independent-coil track and instantaneous capture."""

from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import ceil

# Ring exchange is a signed rotation. b=0 retains the whole induced current.
COILS = ((F(12, 13), F(5, 13)), (F(4, 5), F(3, 5)))
LAWS = tuple(product(range(2), repeat=4))  # exchange, retention, orbit, capture
MOUNTS = ((1,), (1, 3), (2, 4), (1, 2, 4), (1, 2, 3, 4))


@dataclass(frozen=True)
class Job:
    mount: tuple
    length: int
    positive: int
    negative: int
    diameter: int
    spin: int
    count: int

    @property
    def circumference(self):
        return 8 * self.diameter

    @property
    def period(self):
        return steady_period(1, self.count, self.diameter, self.spin, 0)


def jobs(negative_speeds=(3, 5)):
    return (
        Job(*args)
        for args in product(MOUNTS, (1, 2, 3), (2, 3), negative_speeds, (2, 3, 4), (1, 2), (2, 3))
    )


def exchange(kind, retention, v, q, current):
    c, s = COILS[kind]
    return c * v - s * q * current, (s * q * v + c * current) * 8 / (8 + retention * v)


@cache
def steady_period(p, n, diameter, spin, orbit):
    return F(12 * diameter**2, spin * (p * n + orbit * (p - 1) * (n - 1)))


def pickup_increment(v, uptake):
    return F(v) if uptake == 0 else F(v) / (1 + v)


def ring_reading(kind, retention, slots, length, speed, q, extra=0, preparation=None):
    """Time one fresh marker or one follower. Coils in slots keep their own currents."""
    currents = [F(0)] * 4
    shots = [preparation, (speed, q, extra)] if preparation else [(speed, q, extra)]
    for launch, sign, drift in shots:
        v, elapsed, previous = F(launch), F(0), 0
        for slot in slots:
            elapsed += (slot - previous) * length / v
            v, currents[slot - 1] = exchange(kind, retention, v, sign, currents[slot - 1])
            if v <= 0:
                return None
            previous = slot
        elapsed += ((5 - previous) * length + drift) / v
    return elapsed


@dataclass(frozen=True)
class Flight:
    positive_time: F
    negative_time: F  # relative to its own emission
    impact: F
    overtook: bool  # negative crossed a coil strictly before positive


@cache
def flight(slots, length, positive, negative, kind, retention, gap):
    """Merge two time-ordered streams of crossings. Coils act at points; ties go to +."""
    speed = [F(positive), F(negative)]
    when = [slots[0] * length / speed[0], gap + slots[0] * length / speed[1]]
    index, currents, events = [0, 0], [F(0)] * len(slots), [[], []]
    while index != [len(slots), len(slots)]:
        i = min((m for m in (0, 1) if index[m] < len(slots)), key=lambda m: (when[m], m))
        k = index[i]
        events[i].append(when[i])
        speed[i], currents[k] = exchange(kind, retention, speed[i], 1 - 2 * i, currents[k])
        if speed[i] <= 0:
            return None
        index[i] += 1
        dest = slots[k + 1] if k + 1 < len(slots) else 5
        when[i] += (dest - slots[k]) * length / speed[i]
    return Flight(
        when[0], when[1] - gap, speed[0], any(b < a for a, b in zip(*events, strict=True))
    )


@cache
def transfer_speed(diameter, spin, count, orbit, uptake, impact):
    balanced = 8 * diameter / steady_period(2, count, diameter, spin, orbit)
    return balanced + pickup_increment(impact, uptake)


def passage(offset, wait, speed, circumference, aperture):
    """Zero-based negative passage, or None outside its half-open physical inlet."""
    if wait <= 0:
        return None
    distance = speed * wait - (F(circumference, 2) - offset)
    lap, remainder = divmod(distance, circumference)
    return lap if lap >= 0 and remainder < aperture else None


def schedules(job, shot, gap, orbit, uptake, aperture):
    """All viable integer clock pairs; attach diagnostics for two incorrect timing laws."""
    period, circumference = job.period, job.circumference
    initial = circumference / period
    speed = transfer_speed(job.diameter, job.spin, job.count, orbit, uptake, shot.impact)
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
                job.diameter, job.spin, job.count, orbit, uptake, job.positive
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
        speed = transfer_speed(job.diameter, job.spin, job.count, orbit, uptake, impact)
        low = speed * (lo + tn - tp) - F(c, 2) + smallest
        high = speed * (hi + tn - tp) - F(c, 2) + aperture
        k = max(0, (low - aperture) // c + 1)
        if k * c < high and (earliest is None or k < earliest):
            earliest = k
    return earliest

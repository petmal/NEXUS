"""Exact motion on the fixed three-lab track and its orbital pickups."""

from dataclasses import dataclass, field
from fractions import Fraction as F
from functools import cache
from itertools import product
from typing import ClassVar

# Ring exchange is a signed rotation. b=0 retains the whole induced current.
COILS = ((F(12, 13), F(5, 13)), (F(4, 5), F(3, 5)))
LAWS = tuple(product(range(2), repeat=4))  # exchange, retention, orbit, capture
MOUNTS = ((1,), (1, 3), (2, 4), (1, 2, 4), (1, 2, 3, 4))
TRACK_SEGMENTS = 5


@dataclass(frozen=True)
class Track:
    mount: tuple[int, ...]
    length: int
    positive: int
    negative: int
    diameter: int
    spin: int
    count: int
    positive_count: ClassVar[int] = 1

    @property
    def circumference(self):
        return 8 * self.diameter

    def period_for(self, orbit):
        return steady_period(self.positive_count, self.count, self.diameter, self.spin, orbit)


@dataclass(frozen=True)
class Job(Track):
    """Original track with one initial positive charge."""

    @property
    def period(self):
        return self.period_for(0)


@dataclass(frozen=True, kw_only=True)
class MultiChargeLayout(Track):
    """A work order with counts and geometry only. The installed orbit response is hidden."""

    positive_count: int = field()


@dataclass(frozen=True, kw_only=True)
class MultiChargeJob(MultiChargeLayout):
    starting_period_ticks: str

    @property
    def period(self):
        return F(self.starting_period_ticks)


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
    if orbit == 2:
        # Restricted to the matched challenge. Keep LAWS and the seed radix unchanged.
        return F(2 * diameter**2 * ((p + n)**2 + 2), spin * (p * n)**2)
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
        elapsed += ((TRACK_SEGMENTS - previous) * length + drift) / v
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
        dest = slots[k + 1] if k + 1 < len(slots) else TRACK_SEGMENTS
        when[i] += (dest - slots[k]) * length / speed[i]
    return Flight(
        when[0], when[1] - gap, speed[0], any(b < a for a, b in zip(*events, strict=True))
    )


@cache
def transfer_speed(diameter, spin, count, orbit, uptake, impact, positive_count=1):
    balanced = 8 * diameter / steady_period(positive_count + 1, count, diameter, spin, orbit)
    return balanced + pickup_increment(impact, uptake)


def passage(offset, wait, speed, circumference, aperture):
    """Zero-based negative passage, or None outside its half-open physical inlet."""
    if wait <= 0:
        return None
    distance = speed * wait - (F(circumference, 2) - offset)
    lap, remainder = divmod(distance, circumference)
    return lap if lap >= 0 and remainder < aperture else None

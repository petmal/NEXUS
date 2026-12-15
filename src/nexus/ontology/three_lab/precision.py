"""Exact clock, independent trials and a held-out instrument check for briefing 8."""

from fractions import Fraction as F
from functools import lru_cache
from math import ceil

from .installation import (
    INLET_LENGTH,
    LIFETIME,
    catalogue,
    installation,
    measure,
    path_for,
    pickup,
)
from .physics import LAWS, transfer_speed
from .schema import Run


def launch(settings, divisions):
    """Decode an absolute NEG whole tick and an unsigned fraction of one tick."""
    if len(settings) != 3 or not 0 <= settings[2] < divisions:
        raise ValueError(f"enter POS NEG SUB with SUB from 0 to {divisions - 1}")
    pos, whole, sub = settings
    negative = whole + F(sub, divisions)
    if pos < 0 or not 1 <= negative - pos <= LIFETIME:
        raise ValueError("negative launch must be 1 to 32 ticks after POS, including SUB")
    return negative


def fire(job, law, stage, settings, rules):
    pos = settings[0]
    ordinary = stage == "ordinary"
    negative = settings[1] if ordinary else launch(settings, rules.divisions)
    gap = negative - pos
    path = path_for(job, law, gap)
    width = INLET_LENGTH if ordinary else F(rules.negative_width)
    first, second, hit, lap = pickup(job, law, path, pos, gap, width)
    return Run(
        stage=stage,
        settings=settings,
        negative_launch_ticks=str(negative),
        positive_arrival=str(first),
        negative_arrival=str(second),
        positive_captured=hit,
        negative_captured=(lap is not None) if hit else None,
        negative_passage=None if lap is None else lap + 1,
    )


@lru_cache(maxsize=8192)
def schedules(job, law, divisions, width):
    """All precision settings on a qualified track. No scan over possible clock values."""
    path = path_for(job, law, 1)
    # At the minimum gap the positive marker gets every coil first (including ties).
    # A larger gap only delays the follower, preserving each crossing by induction.
    if path.overtook:
        raise ValueError("track requires a gap-dependent flight model")
    period = job.period_for(law.orbit)
    before = job.circumference / period
    after = transfer_speed(
        job.diameter, job.spin, job.count, law.orbit, law.capture, path.impact, job.positive_count
    )
    start = period - path.positive_time
    result = set()
    for pos in range(max(0, ceil(start)), ceil(start + INLET_LENGTH / before)):
        offset = (pos - start) * before
        opening = (
            pos + path.positive_time - path.negative_time + (job.circumference // 2 - offset) / after
        )
        while opening <= pos + LIFETIME:
            # [open, close) intersects the closed launch-delay interval.
            lo = max((pos + 1) * divisions, ceil(opening * divisions))
            stop = min((pos + LIFETIME) * divisions + 1, ceil((opening + width / after) * divisions))
            result.update((pos, *divmod(i, divisions)) for i in range(lo, stop))
            opening += job.circumference / after
    return frozenset(result)


def winners(job, law, rules):
    return schedules(job, installation(law.values()), rules.divisions, F(rules.negative_width))


@lru_cache(maxsize=127)
def _starts(track):
    # The widest and finest grid contains every allowed schedule.
    return {s[0] for bits in LAWS for s in schedules(track, installation(bits), 16, INLET_LENGTH)}


@lru_cache(maxsize=127)
def transfer_job(job):
    """Fixed by layout alone. Choose a different track with disjoint first launch times."""
    jobs = catalogue(multi_charge=True, orbit=None)

    index = jobs.index(job)
    original = _starts(job)
    # Walk a permutation of the 127 layouts instead of clustering on the next mount.
    for distance in range(len(jobs)):
        other = jobs[(37 * index + 53 * distance + 1) % len(jobs)]
        if (
            other.mount != job.mount
            and original.isdisjoint(_starts(other))
            and all(schedules(other, installation(bits), 8, F(3, 8)) for bits in LAWS)
        ):
            return other
    raise ValueError("no independent transfer track")


def predictions(law):
    """Three blind reference measurements beyond the accessible bench settings."""
    return (
        measure(law, "ring-lab", (1, 0, 0, 0, 1, 0, 0, 1), (1, 0, 0, 0, 4, 1, 0, 0)),
        measure(law, "orbit-lab", (4, 2, 1, 1)),
        measure(law, "capture-lab", (3, 2, 1, 1, 1)),
    )


def report_settings(law):
    return tuple(n for x in predictions(law) for n in (x.numerator, x.denominator))


def check_forecast(values):
    if len(values) != 6 or not all(1 <= v <= 10**9 for v in values):
        raise ValueError("enter three positive numerator/denominator pairs, each integer at most 10^9")
    return tuple(F(n, d) for n, d in zip(values[::2], values[1::2], strict=True))

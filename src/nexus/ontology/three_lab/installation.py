"""Select prequalified public jobs and measure the installed law on each instrument."""

from fractions import Fraction as F
from functools import cache, lru_cache
import json
from math import ceil
from pathlib import Path

from .physics import (
    LAWS,
    Job,
    MultiChargeJob,
    MultiChargeLayout,
    flight,
    passage,
    pickup_increment,
    ring_reading,
    steady_period,
    transfer_speed,
)
from .schema import Installation, Shot

LIFETIME = 32
INLET_LENGTH = F(3, 2)
LABS = ("ring-lab", "orbit-lab", "capture-lab")


@cache
def catalogue(*, multi_charge=False, orbit=0):
    if not multi_charge:
        rows = json.loads(Path(__file__).with_name("catalogue.json").read_bytes())["jobs"]
        return tuple(Job(tuple(slots), *values) for slots, *values in rows)
    rows = json.loads(Path(__file__).with_name("multi-charge-catalogue.json").read_bytes())["jobs"]
    added = []
    for slots, length, pos, neg, diameter, spin, n, p in rows:
        track = (tuple(slots), length, pos, neg, diameter, spin, n)
        if orbit is None:
            added.append(MultiChargeLayout(*track, positive_count=p))
        else:
            period = steady_period(p, n, diameter, spin, orbit)
            added.append(MultiChargeJob(*track, positive_count=p, starting_period_ticks=str(period)))
    return catalogue() + tuple(added)


def select(seed, *, multi_charge=False, show_period=True):
    index, variant = divmod(seed, len(LAWS))
    law = installation(LAWS[variant])
    jobs = catalogue(multi_charge=multi_charge, orbit=law.orbit if show_period else None)
    return jobs[index % len(jobs)], law


def installation(bits):
    return Installation(exchange=bits[0], retention=bits[1], orbit=bits[2], capture=bits[3])


def measure(law, machine, settings, preparation=()):
    if machine == "orbit-lab":
        p, n, diameter, spin = settings
        return steady_period(p, n, diameter, spin, law.orbit)
    if machine == "capture-lab":
        # The packet's pre-capture charge count is recorded but does not change its speed gain.
        numerator, denominator, baseline, distance = settings[:4]
        return distance / (baseline + pickup_increment(F(numerator, denominator), law.capture))
    slots = tuple(i for i, present in enumerate(settings[:4], 1) if present)
    speed, sign, drift, _ = settings[4:]
    prior = (preparation[4], 2 * preparation[5] - 1, preparation[6]) if preparation else None
    return ring_reading(law.exchange, law.retention, slots, 1, speed, 2 * sign - 1, drift, prior)


def pickup(job, law, path, start, gap, negative_width=INLET_LENGTH):
    positive = start + path.positive_time
    negative = start + gap + path.negative_time
    period = job.period_for(law.orbit)
    initial_speed = job.circumference / period
    offset = initial_speed * (positive - period)
    hit = 0 <= offset < INLET_LENGTH
    lap = None
    if hit:
        new_speed = transfer_speed(
            job.diameter,
            job.spin,
            job.count,
            law.orbit,
            law.capture,
            path.impact,
            job.positive_count,
        )
        lap = passage(offset, negative - positive, new_speed, job.circumference, negative_width)
    return positive, negative, hit, lap


def path_for(job, law, gap):
    path = flight(
        job.mount, job.length, job.positive, job.negative, law.exchange, law.retention, gap
    )
    if path is None:
        raise ValueError("the qualified core track failed to deliver a marker")
    return path


def fire(job, law, clocks):
    t, second = clocks
    gap = second - t
    positive, negative, hit, lap = pickup(job, law, path_for(job, law, gap), t, gap)
    return Shot(
        launch_ticks=clocks,
        positive_arrival=str(positive),
        negative_arrival=str(negative),
        positive_captured=hit,
        negative_captured=(lap is not None) if hit else None,
        negative_passage=None if lap is None else lap + 1,
    )


@lru_cache(maxsize=4096)
def winners(job, law):
    result = set()
    period = job.period_for(law.orbit)
    close = period * (1 + INLET_LENGTH / job.circumference)
    for gap in range(1, LIFETIME + 1):
        path = path_for(job, law, gap)
        for start in range(
            max(0, ceil(period - path.positive_time)), ceil(close - path.positive_time)
        ):
            if pickup(job, law, path, start, gap)[3] is not None:
                result.add((start, start + gap))
    return frozenset(result)

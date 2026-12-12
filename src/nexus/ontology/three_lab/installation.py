"""Select prequalified public jobs and measure the installed law on each instrument."""

from fractions import Fraction as F
from functools import cache, lru_cache
import json
from math import ceil
from pathlib import Path

from .physics import (
    LAWS,
    Job,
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
def catalogue():
    rows = json.loads(Path(__file__).with_name("catalogue.json").read_bytes())["jobs"]
    return tuple(Job(tuple(slots), *values) for slots, *values in rows)


def select(seed):
    index, law = divmod(seed, len(LAWS))
    return catalogue()[index % len(catalogue())], installation(LAWS[law])


def installation(bits):
    return Installation(exchange=bits[0], retention=bits[1], orbit=bits[2], capture=bits[3])


def measure(law, machine, settings, preparation=()):
    if machine == "orbit-lab":
        p, n, diameter, spin = settings
        return steady_period(p, n, diameter, spin, law.orbit)
    if machine == "capture-lab":
        numerator, denominator, baseline, distance = settings
        return distance / (baseline + pickup_increment(F(numerator, denominator), law.capture))
    slots = tuple(i for i, present in enumerate(settings[:4], 1) if present)
    speed, sign, drift, _ = settings[4:]
    prior = (preparation[4], 2 * preparation[5] - 1, preparation[6]) if preparation else None
    return ring_reading(law.exchange, law.retention, slots, 1, speed, 2 * sign - 1, drift, prior)


def pickup(job, law, path, start, gap):
    positive = start + path.positive_time
    negative = start + gap + path.negative_time
    initial_speed = job.circumference / job.period
    offset = initial_speed * (positive - job.period)
    hit = 0 <= offset < INLET_LENGTH
    lap = None
    if hit:
        new_speed = transfer_speed(
            job.diameter, job.spin, job.count, law.orbit, law.capture, path.impact
        )
        lap = passage(offset, negative - positive, new_speed, job.circumference, INLET_LENGTH)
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


@lru_cache(maxsize=2048)
def winners(job, law):
    result = set()
    close = job.period * (1 + INLET_LENGTH / job.circumference)
    for gap in range(1, LIFETIME + 1):
        path = path_for(job, law, gap)
        for start in range(
            max(0, ceil(job.period - path.positive_time)), ceil(close - path.positive_time)
        ):
            if pickup(job, law, path, start, gap)[3] is not None:
                result.add((start, start + gap))
    return frozenset(result)

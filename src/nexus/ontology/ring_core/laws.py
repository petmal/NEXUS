"""Local transitions and the discrete track on which a marker travels."""

from functools import cache
from itertools import product

from .schema import Installation, Job

LAUNCHERS = tuple(product(range(3), (-1, 1)))
RINGS = tuple(product(range(2), (-1, 1), range(2), range(2), range(2)))
INSTALLATIONS = tuple(Installation(launcher=a, ring=b) for a, b in product(LAUNCHERS, RINGS))
LABS = ("launcher", "single-ring", "paired-rings")
RANGES = {
    "launcher": (range(3), range(3)),
    "single-ring": (range(1, 4), range(1, 3), range(4)),
    "paired-rings": (range(1, 4), range(1, 3), range(4), range(1, 3), range(4), range(1, 5)),
}


@cache
def jobs(tutorial):
    if tutorial:
        return tuple(Job(grade=g, tiles=(6,), diameters=(d,)) for g, d in product(range(3), (1, 2)))
    return tuple(Job(grade=g, tiles=(6, 6 + gap, 11), diameters=sizes)
                 for g, gap, sizes in product(range(3), range(1, 5), product((1, 2), repeat=3)))


def speed(law, grade, dial):
    offset, tilt = law
    return 1 + (dial + offset + tilt * grade) % 3


def response(law, incoming, diameter, dial, gap=0):
    bias, slope, gain, near, far = law
    echo = 0 if gap == 0 else near if gap <= 2 else far
    return (dial + bias + slope * (incoming - 1) + gain * (diameter - 1) + echo) % 4


def experiment(law, bench, settings):
    if bench == "launcher":
        return (speed(law.launcher, *settings),)
    if bench == "single-ring":
        return (response(law.ring, *settings),)
    incoming, size1, dial1, size2, dial2, gap = settings
    first = response(law.ring, incoming, size1, dial1)
    second = None
    if first and gap % first == 0:
        second = response(law.ring, first, size2, dial2, gap)
    return first, second


def stabilized(job, law, settings):
    velocity = speed(law.launcher, job.grade, settings[0])
    return stops_on_center(job, law.ring, velocity, settings[1:])


def stops_on_center(job, ring, velocity, dials):
    tile, previous = 0, None
    while velocity and tile < job.tiles[-1]:
        tile += velocity
        if tile in job.tiles:
            i = job.tiles.index(tile)
            gap = 0 if previous is None else tile - previous
            velocity = response(ring, velocity, job.diameters[i], dials[i], gap)
            previous = tile
    return tile == job.tiles[-1] and velocity == 0


@cache
def controls(n):
    return tuple(product(range(3), *([range(4)] * n)))


@cache
def ring_mask(job, ring, velocity):
    return sum(1 << i for i, dials in enumerate(product(range(4), repeat=len(job.tiles)))
               if stops_on_center(job, ring, velocity, dials))


@cache
def winning_mask(job, law):
    block = 4 ** len(job.tiles)
    return sum(ring_mask(job, law.ring, speed(law.launcher, job.grade, dial)) << (block * dial)
               for dial in range(3))

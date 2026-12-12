"""Exact ring dynamics. Each store outlives a crossing and resets between services."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import floor

from .schema import Job, Law, Service

PORTS = "ABCD"
PAIRINGS = ((0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0))
INSTALLATIONS = tuple(Law(stores=s, a=a, b=b) for s, a, b in product(PAIRINGS, range(7), range(3)))
ROUTES = tuple("".join(route) for route in permutations(PORTS, 2))
CARDS = tuple(product(ROUTES, repeat=2))
RACKS = tuple(combinations((1, 2, 3), 2))
GATES = (400, 1200)
CASSETTES = 6


def select(seed, tutorial=False):
    if tutorial:
        return Job(
            lab_speeds=(1, 2), services=(Service(routes=("AB", "BA"), distances=(29, 76)),)
        ), INSTALLATIONS[4]
    # Independent mixed-radix digits give every public card all 63 installations.
    n, member = divmod(seed, len(INSTALLATIONS))
    n, rack = divmod(n, len(RACKS))
    n, short = divmod(n, 4)
    n, long = divmod(n, 4)
    n, first = divmod(n, len(CARDS))
    _, second = divmod(n, len(CARDS))
    services = tuple(
        Service(routes=CARDS[i], distances=(29 * m, 76 * m))
        for i, m in ((first, short + 1), (second, long + 5))
    )
    return Job(lab_speeds=RACKS[rack], services=services), INSTALLATIONS[member]


def exchange(v, q, current, a, b):
    """Return exit speed and retained current from the same pre-crossing state."""
    outgoing = (12 * v - 5 * q * current) / 13
    induced = (5 * q * v + 12 * current) / 13
    return outgoing, 8 * induced / (8 + a + b * v)


def crossing(law, stores, port, v, q):
    bank = law.stores[port]
    outgoing, stores[bank] = exchange(v, q, stores[bank], law.a, law.b)
    return outgoing


def bench(law, settings):
    stores = [Fraction(0), Fraction(0)]
    readings = []
    for start in range(0, len(settings), 3):
        port, speed, polarity = settings[start : start + 3]
        readings.append(str(crossing(law, stores, port, Fraction(speed), 2 * polarity - 1)))
    return tuple(readings)


@lru_cache(maxsize=65536)
def flights(service, law):
    stores = [Fraction(0), Fraction(0)]
    travel = []
    for route, launch, charge in zip(service.routes, (5, 7), (1, -1), strict=True):
        elapsed = Fraction(0)
        speed = Fraction(launch)
        for port, distance in zip(route, service.distances, strict=True):
            speed = crossing(law, stores, PORTS.index(port), speed, charge)
            if speed <= 0:
                raise ValueError("this route cannot reach its detector")
            elapsed += distance / speed
        travel.append(elapsed)
    return tuple(travel)


def fire(service, law, clocks):
    """Order crossings by their actual times, including on an incorrectly timed shot."""
    stores = [Fraction(0), Fraction(0)]
    times = [Fraction(t) for t in clocks]
    speeds = [Fraction(5), Fraction(7)]
    legs = [0, 0]
    for _ in range(4):
        i = min((p for p in (0, 1) if legs[p] < 2), key=lambda p: (times[p], p))
        leg = legs[i]
        port = PORTS.index(service.routes[i][leg])
        speeds[i] = crossing(law, stores, port, speeds[i], 1 if i == 0 else -1)
        times[i] += service.distances[leg] / speeds[i]
        legs[i] += 1
    return tuple(times)


def program(job, law):
    return tuple(
        gate - floor(flight)
        for service in job.services
        for gate, flight in zip(GATES, flights(service, law), strict=True)
    )


def clock_settings(index, positive, negative):
    return (index, *(int(d) for d in f"{positive:03}{negative:04}"))


def clock_actions(ticks):
    from nexus.models.actions import ConfigureAction

    for i in range(0, len(ticks), 2):
        yield ConfigureAction(
            machine="core", settings=clock_settings(1 + i // 2, *ticks[i : i + 2])
        )

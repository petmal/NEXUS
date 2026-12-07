"""Five-slot local timing, deterministic installations and direct/inverse track transport."""

from functools import cache, lru_cache
from itertools import product

from .schema import Job

TARGETS = ((0, 1), (0, 2))
ORDERS = ((1, 2, 0), (2, 0, 1), (2, 1, 0))
OFF = 5  # Source selector for omitting one grade on the bench only.


def winding_tables():
    stock = set()
    for start, width, direction in product(range(5), (2, 3), (1, -1)):
        window = [(start + offset) % 5 for offset in range(width)]
        table = list(range(5))
        for i, slot in enumerate(window):
            table[slot] = window[(i + direction) % width]
        stock.add(tuple(table))
    return tuple(sorted(stock))


TABLES = winding_tables()


@cache
def installations(count):
    return tuple(product(TABLES, repeat=count))


def select(seed, tutorial):
    count = 1 if tutorial else 3
    setup, member = divmod(seed, len(installations(count)))
    orders = ((0,),) if tutorial else ORDERS
    order, preset = divmod(setup % (len(orders) * 10), 10)
    key, right_a = divmod(preset, 2)
    return Job(
        right_order=orders[order], entrance_key=key, service_right=(right_a, 1)
    ), installations(count)[member]


def response(table, pair, key=0, *, inverse=False):
    a, b = pair
    gap = (b - a - key) % 5
    # 3 is invertible modulo five. Preserve A+2B while changing the relative spacing.
    change = (table.index(gap) if inverse else table[gap]) - gap
    shift = (-4 * change) % 5
    return (a + shift) % 5, (b + shift + change) % 5


def bench(tables, settings):
    winding, a, b = settings
    if OFF in (a, b):
        return None if a == OFF else a, None if b == OFF else b
    return response(tables[winding], (a, b))


def paths(job):
    left = tuple((i, 0) for i in range(len(job.right_order)))
    right = tuple((w, job.entrance_key if i == 0 else 0) for i, w in enumerate(job.right_order))
    return left, right


def transit(tables, path, pair, *, inverse=False):
    for winding, key in reversed(path) if inverse else path:
        pair = response(tables[winding], pair, key, inverse=inverse)
    return pair


def service(job, tables):
    left, right = paths(job)
    return transit(tables, left, (0, 0)), transit(tables, right, job.service_right)


def fire(job, tables, settings):
    left, right = paths(job)
    return tuple(
        (
            transit(tables, left, settings[i : i + 2]),
            transit(tables, right, settings[i + 2 : i + 4]),
        )
        for i in (0, 4)
    )


@lru_cache(maxsize=32768)
def required_program(job, tables):
    return tuple(
        slot
        for target in TARGETS
        for rail in paths(job)
        for slot in transit(tables, rail, target, inverse=True)
    )


@lru_cache(maxsize=64)
def compatible(job, arrivals):
    return tuple(
        law for law in installations(len(job.right_order)) if service(job, law) == arrivals
    )


def calibration(tables):
    return tuple(tuple(response(table, (0, d)) for d in range(5)) for table in tables)

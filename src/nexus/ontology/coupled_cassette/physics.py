"""Exact arrival and pickup laws for the two physically separate benches and the core."""

from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import ceil

from nexus.ontology.ring_memory.laws import INSTALLATIONS, crossing, exchange

from .schema import Installation, Job, Shot

# Public operating conditions from the twelve qualified three-cassette structures.
CATALOGUE = tuple(
    Job(
        segment_length=length,
        negative_speed=v,
        diameter=d,
        spin=s,
        negative_count=n,
        starting_period=p,
        first_gap=g,
    )
    for length, v, d, s, n, p, g in (
        (1, 3, 3, 1, 2, 108, 14),
        (1, 3, 3, 1, 3, 72, 12),
        (1, 3, 3, 1, 3, 108, 14),
        (1, 5, 3, 1, 2, 108, 15),
        (1, 5, 3, 1, 3, 108, 14),
        (3, 3, 3, 1, 3, 72, 14),
        (3, 3, 3, 1, 3, 108, 16),
        (3, 3, 3, 2, 3, 54, 13),
        (3, 5, 2, 1, 3, 48, 13),
        (3, 5, 3, 1, 3, 72, 16),
        (3, 5, 3, 1, 3, 108, 18),
        (3, 5, 3, 2, 3, 54, 15),
    )
)
SAMPLE = Job(
    segment_length=1,
    negative_speed=3,
    diameter=2,
    spin=1,
    negative_count=2,
    starting_period=12,
    first_gap=3,
)
HORIZON = 192
# Four slot entries in track order. Zero leaves a slot empty.
LAYOUTS = tuple(sorted(set(permutations((0, 0, 0, 0, 1, 2, 3, 4), 4))))


def period(diameter, spin, positive, negative, exponent, scale, interaction):
    strength = positive * negative + interaction * (positive - 1) * (negative - 1)
    return Fraction(scale * diameter**exponent, spin * strength)


@lru_cache(maxsize=24)
def orbit_settings(job):
    # Starting with one positive makes the measured period independent of the capture rule.
    (settings,) = [
        (e, k)
        for e, k in product((1, 2), (12, 24, 36))
        if period(job.diameter, job.spin, 1, job.negative_count, e, k, 0) == job.starting_period
    ]
    return settings


def select(seed, tutorial=False):
    card, member = divmod(seed, 2 * len(INSTALLATIONS))
    ring, interaction = divmod(member, 2)
    job = SAMPLE if tutorial else CATALOGUE[card % len(CATALOGUE)]
    exponent, scale = orbit_settings(job)
    return job, Installation(
        rings=INSTALLATIONS[ring], exponent=exponent, scale=scale, interaction=interaction
    )


def track(layout):
    if len(layout) != 4 or any(port not in range(5) for port in layout):
        raise ValueError("enter four slot values, 0 for empty or 1 through 4 for rings A through D")
    rings = [port for port in layout if port]
    if len(set(rings)) != len(rings):
        raise ValueError("a ring can occupy only one slot")
    return tuple((i, port - 1) for i, port in enumerate(layout, 1) if port)


def validate_settings(machine, settings, job):
    if machine == "orbit-lab":
        if len(settings) != 5 or any(
            v not in r
            for v, r in zip(
                settings,
                (range(1, 4), range(1, 4), range(1, 5), range(1, 3), range(4)),
                strict=True,
            )
        ):
            raise ValueError(
                "enter positive count 1..3, negative count 1..3, diameter 1..4, spin 1..2, injection speed 0..3"
            )
    elif machine == "ring-lab":
        if (
            len(settings) != 8
            or settings[4] not in (1, 2, 3)
            or settings[5] not in (0, 1)
            or settings[6] not in (0, 1, 2)
            or settings[7] not in (0, 1)
        ):
            raise ValueError(
                "enter four slots, speed 1..3, sign 0/1, extra drift 0..2 and fresh/follow 0/1"
            )
        track(settings[:4])
    elif machine == "core":
        if (
            len(settings) != 8
            or settings[4] not in (1, 2, 3)
            or any(x not in range(10) for x in settings[5:])
        ):
            raise ValueError(
                "enter four slots, cassette 1..3 and three decimal digits for the first launch tick"
            )
        track(settings[:4])
        if launch_tick(settings) + gap_for(job, settings[4]) > HORIZON:
            raise ValueError("both launches must be at ticks from 0 through 192")
    else:
        raise ValueError("transfer takes no settings")


def launch_tick(program):
    return 100 * program[5] + 10 * program[6] + program[7]


def gap_for(job, cassette):
    return job.first_gap + cassette - 1


def _flight(rings, route, length, speed, sign, currents, extra):
    elapsed, previous = Fraction(0), 0
    speed = Fraction(speed)
    for slot, port in route:
        elapsed += (slot - previous) * length / speed
        speed = crossing(rings, currents, port, speed, sign)
        if speed <= 0:
            return None
        previous = slot
    return elapsed + ((5 - previous) * length + extra) / speed


def ring_time(rings, job, settings, preparation=()):
    currents = [Fraction(0), Fraction(0)]
    for shot in (preparation, settings) if preparation else (settings,):
        layout = track(shot[:4])
        speed, polarity, extra, _ = shot[4:]
        elapsed = _flight(
            rings, layout, job.segment_length, speed, 2 * polarity - 1, currents, extra
        )
        if elapsed is None:
            return None
    return elapsed


def orbit_time(law, settings):
    p, n, d, s, injection = settings
    args = law.exponent, law.scale, law.interaction
    steady = period(d, s, p, n, *args)
    if not injection:
        return steady
    circumference = 8 * d
    entry = circumference / steady + injection
    balance = circumference / period(d, s, p + 1, n, *args)
    return circumference / (entry + balance)


@lru_cache(maxsize=65536)
def _pair_flight(slots, banks, a, b, length, negative_speed, gap):
    # Only the order of shared circuits along this route affects a flight.
    currents = [Fraction(0), Fraction(0)]
    speeds = [Fraction(2), Fraction(negative_speed)]
    times = [Fraction(0), Fraction(gap)]
    pos = [0, 0]
    if not slots:
        return Fraction(5 * length, 2), Fraction(5 * length, negative_speed), speeds[0]
    for i in (0, 1):
        times[i] += slots[0] * length / speeds[i]
    while pos[0] < len(slots) or pos[1] < len(slots):
        i = min((i for i in (0, 1) if pos[i] < len(slots)), key=lambda i: (times[i], i))
        j = pos[i]
        bank = banks[j]
        speeds[i], currents[bank] = exchange(speeds[i], 1 - 2 * i, currents[bank], a, b)
        if speeds[i] <= 0:
            times[i] = None
            pos[i] = len(slots)
            continue
        pos[i] += 1
        dest = slots[pos[i]] if pos[i] < len(slots) else 5
        times[i] += (dest - slots[j]) * length / speeds[i]
    minus = None if times[1] is None else times[1] - gap
    return times[0], minus, speeds[0]


@lru_cache(maxsize=2048)
def route_key(layout, stores):
    route = track(layout)
    banks = tuple(stores[port] for _, port in route)
    return tuple(slot for slot, _ in route), tuple(bank ^ banks[0] for bank in banks)


def core_flights(job, rings, layout, gap):
    return _pair_flight(
        *route_key(layout, rings.stores),
        rings.a,
        rings.b,
        job.segment_length,
        job.negative_speed,
        gap,
    )


def capture(job, interaction, flight, clock, gap):
    tp, tn, delivered = flight
    plus = None if tp is None else clock + tp
    minus = None if tn is None else clock + gap + tn
    c = 8 * job.diameter
    initial = Fraction(c, job.starting_period)
    positive = plus is not None and 0 <= plus - job.starting_period < min(1, c / (4 * initial))
    negative = None
    if positive:
        remaining = Fraction(c, 2) - initial * (plus - job.starting_period)
        # At the same diameter/spin the balanced speed scales by the new charge strength.
        n = job.negative_count
        balance = initial * Fraction(2 * n + interaction * (n - 1), n)
        opens = plus + 2 * remaining / (initial + delivered + balance)
        negative = minus is not None and 0 <= minus - opens < min(1, c / (4 * balance))
    return plus, minus, positive, negative


def fire(job, law, program):
    clock, gap = launch_tick(program), gap_for(job, program[4])
    result = capture(
        job, law.interaction, core_flights(job, law.rings, program[:4], gap), clock, gap
    )
    plus, minus, positive, negative = result
    return Shot(
        program=program,
        arrivals=tuple(None if t is None else str(t) for t in (plus, minus)),
        positive_captured=positive,
        negative_captured=negative,
        stabilized=positive and negative is True,
    )


@lru_cache(maxsize=65536)
def winning_clock(job, interaction, flight, gap):
    if flight[0] is None:
        return None
    clock = ceil(job.starting_period - flight[0])
    if (
        not 0 <= clock <= HORIZON - gap
        or capture(job, interaction, flight, clock, gap)[3] is not True
    ):
        return None
    return clock // 100, (clock // 10) % 10, clock % 10


@lru_cache(maxsize=2048)
def winning_programs(job, law):
    programs = set()
    for layout in LAYOUTS:
        for cassette in (1, 2, 3):
            gap = gap_for(job, cassette)
            digits = winning_clock(
                job, law.interaction, core_flights(job, law.rings, layout, gap), gap
            )
            if digits is not None:
                programs.add((*layout, cassette, *digits))
    return frozenset(programs)

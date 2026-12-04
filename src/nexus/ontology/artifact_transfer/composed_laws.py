"""Enumerate two-part drives, legal stamp sequences and transferable jobs."""

from functools import cache
from itertools import permutations, product

from .adaptive_laws import CAM_TABLES, MARKS
from .composed_schema import Mechanism
from .laws import Belief

DIES = tuple(f"{name}-die" for name in MARKS)
MECHANISMS = (Mechanism(order="cam-first"), Mechanism(order="feed-first"))


def reading(mount, mechanism, rows, dial=0):
    value = rows[0]
    if len(rows) == 2:
        cam = CAM_TABLES[mount]
        feed = rows[1]
        value = cam[value] + feed if mechanism.order == "cam-first" else cam[(value + feed) % 5]
    return (value + dial) % 5


def signature(mount, rows):
    return tuple(reading(mount, law, rows) for law in MECHANISMS)


def experiments(mount, dies):
    return {
        pair: signature(mount, tuple(dies[name] for name in pair))
        for pair in product(dies, repeat=2)
    }


@cache
def fixtures():
    """All jobs with an informative reversal and no direct or dial-shifted blank copy."""
    accepted = []
    for mount in CAM_TABLES:
        for values in permutations(range(5), len(DIES)):
            predictions = experiments(mount, dict(zip(DIES, values, strict=True)))
            separating = {pair for pair, (a, b) in predictions.items() if a != b}
            if not any(pair[::-1] not in separating for pair in separating):
                continue
            differences = {(a - b) % 5 for a, b in predictions.values()}
            for seal in product(range(5), repeat=2):
                a, b = signature(mount, seal)
                if a != b and (a - b) % 5 not in differences:
                    accepted.append((mount, values, seal))
    return tuple(accepted)


class DriveBelief(Belief):
    def __init__(self, mount, seal, goal, disclosed):
        super().__init__(seal, goal, disclosed)
        self.mount = mount
        self.laws = (disclosed,) if disclosed else MECHANISMS

    def response(self, law, marks, dial):
        return reading(self.mount, law, marks, dial)

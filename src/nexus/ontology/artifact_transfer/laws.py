"""Finite grammar and exact public-evidence updates for the artifact press."""

from itertools import product

from .schema import Law

SAMPLES = {"blank": (0, 0), "ribbed": (1, 0), "banded": (0, 1)}
LAWS = tuple(
    Law(mark=m, sign=s, offset=b) for m, s, b in product(("ribs", "bands"), (-1, 1), range(5))
)


def output(law, marks, dial):
    ribs, bands = marks
    return (dial + law.offset + law.sign * (ribs if law.mark == "ribs" else bands)) % 5


def winning_dial(law, marks, goal):
    return (goal - output(law, marks, 0)) % 5


class Belief:
    response = staticmethod(output)

    def __init__(self, marks, goal, disclosed):
        self.marks = marks
        self.goal = goal
        self.laws = LAWS if disclosed is None else (disclosed,)

    def seal_response(self, law, marks, dial):
        return self.response(law, marks, dial)

    def decisions(self):
        return tuple(
            ((self.goal - self.seal_response(law, self.marks, 0)) % 5,) for law in self.laws
        )

    def counts(self):
        return len(self.laws), len(set(self.decisions()))

    def common_decisions(self):
        decisions = set(self.decisions())
        return tuple(decisions) if len(decisions) == 1 else ()

    def accepting_count(self, decision):
        return self.decisions().count(decision)

    def supports(self, decision):
        return decision in self.common_decisions()

    def observe(self, item):
        data = item.sample
        response = self.seal_response if item.instrument == "seal" else self.response
        self.laws = tuple(
            law
            for law in self.laws
            if response(law, data["marks"], data["dial"]) == data["reading"]
        )
        if not self.laws:
            raise ValueError("press reading contradicts the public laws")

    def exclude_target(self, decision):
        if decision is not None:
            self.laws = tuple(
                law for law, candidate in zip(self.laws, self.decisions()) if candidate != decision
            )
            if not self.laws:
                raise ValueError("finish rejection contradicts press readings")

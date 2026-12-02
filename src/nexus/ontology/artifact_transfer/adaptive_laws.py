"""Candidate press mechanisms, their public readings and attainable decisions."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product

from .adaptive_schema import Law
from .laws import Belief

MARKS = ("ribs", "bands", "grooves")
DIES = {f"{mark}-die": tuple(int(i == j) for j in range(3)) for i, mark in enumerate(MARKS)}
LAWS = tuple(Law(regime=h, coupling=p) for h, p in product(range(2), repeat=2))


CAM_TABLES = {"2-3": (0, 1, 3, 2, 4), "1-2": (0, 2, 1, 3, 4)}
MOUNTED_LAWS = tuple(
    law.model_copy(update={"cam_mount": mount}) for mount in CAM_TABLES for law in LAWS
)
FOUR_DIES = (*DIES, "combination-die")


# Patterns are written in response_zero, selector, response_one order, then relabeled
# into physical mark order. Both arms at a given seal depth use the same dies.
CALIBRATION_PATTERNS = {
    3: ((2, 0, 0), (0, 2, 1), (2, 0, 2)),
    6: ((1, 0, 1), (0, 2, 0), (0, 1, 2)),
}


def marking_dies(spec):
    if spec.die_faces is not None:
        return dict(zip(FOUR_DIES, spec.die_faces, strict=True))
    if spec.blank_passes is None:
        return DIES
    roles = (spec.layout.response_zero, spec.layout.selector, spec.layout.response_one)
    return {
        f"{role}-die": tuple(pattern[roles.index(mark)] for mark in MARKS)
        for role, pattern in zip(roles, CALIBRATION_PATTERNS[spec.seal_passes], strict=True)
    }


def reading(layout, law, marks, dial=0):
    selector = marks[MARKS.index(layout.selector)]
    response = marks[MARKS.index(layout.response_one if law.regime else layout.response_zero)]
    return (
        dial + layout.offset + layout.sign * (law.regime * selector + law.coupling * response)
    ) % 5


def seal_reading(layout, law, marks, dial, passes):
    # The cam acts on the carry between passes. The operator dial is added only at the exit.
    cam = CAM_TABLES[law.cam_mount or "2-3"]
    carry = reading(layout, law, marks)
    for _ in range(1, passes):
        marks = marks[1:] + marks[:1]
        carry = (cam[carry] + reading(layout, law, marks)) % 5
    return (dial + carry) % 5


class PressBelief(Belief):
    def __init__(self, layout, marks, goal, disclosed, passes=1, blank_passes=1, candidates=LAWS):
        self.blank_passes = blank_passes
        self.passes = passes
        self.layout = layout
        self.marks = marks
        self.goal = goal
        self.laws = candidates if disclosed is None else (disclosed,)

    def seal_response(self, law, marks, dial):
        return seal_reading(self.layout, law, marks, dial, self.passes)

    def response(self, law, marks, dial):
        return seal_reading(self.layout, law, marks, dial, self.blank_passes)


class ExperimentSearch:
    """Optimal supported predictions, counting equiprobable worlds. Dial shifts preserve partitions."""

    def __init__(self, spec):
        self.spec = spec
        laws = MOUNTED_LAWS if spec.workshop_mode else LAWS
        self._build(spec.layout, spec.seal_marks, spec.goal, spec.blank_passes or 1,
                   spec.seal_passes or 1, marking_dies(spec), laws)

    @classmethod
    def from_manual(cls, manual, belief):
        search = cls.__new__(cls)
        search.spec = None
        search._build(belief.layout, belief.marks, belief.goal, belief.blank_passes, belief.passes,
                     manual["dies"], belief.laws)
        return search

    def _build(self, layout, marks, goal, blank_passes, seal_passes, dies, laws):
        self.dies = tuple(dies)
        self.laws = laws
        self.cells = {
            (die, law): seal_reading(layout, law, face, 0, blank_passes)
            for die, face in dies.items() for law in laws
        }
        self.answers = {
            law: (goal - seal_reading(layout, law, marks, 0, seal_passes)) % 5 for law in laws
        }
        # Each layout owns its memo table.
        self.best = cache(self._best)

    def groups(self, laws, panel):
        groups = defaultdict(list)
        for law in laws:
            groups[tuple(self.cells[die, law] for die in panel)].append(law)
        return [tuple(group) for group in groups.values()]

    def fixed(self, laws, panel):
        return sum(
            max(Counter(self.answers[law] for law in group).values())
            for group in self.groups(laws, panel)
        )

    def _best(self, laws, blanks):
        if not blanks or len({self.answers[law] for law in laws}) == 1:
            return self.fixed(laws, ())
        return max(
            sum(self.best(group, blanks - 1) for group in self.groups(laws, [die])) for die in self.dies
        )

    def minimum_blanks(self, laws, budget):
        return next((n for n in range(budget + 1) if self.best(laws, n) == len(laws)), None)

    def best_die(self, laws, blanks):
        return max(self.dies, key=lambda die: sum(
            self.best(group, blanks - 1) for group in self.groups(laws, [die])
        ))

    def guaranteed(self, laws, blanks, prepared):
        # Already marked blanks can be read without consuming a fresh preparation.
        return all(self.best(group, blanks) == len(group) for group in self.groups(laws, prepared))

    def baselines(self):
        # Greedy splits minimize the largest group; ties follow the published mark order.
        def greedy(laws, blanks):
            if not blanks:
                return self.fixed(laws, ())
            partitions = (self.groups(laws, [die]) for die in self.dies)
            groups = min(partitions, key=lambda groups: max(map(len, groups)))
            return sum(greedy(group, blanks - 1) for group in groups)

        return {
            "worlds": len(self.laws),
            "blind": self.fixed(self.laws, ()),
            "fixed_two": max(self.fixed(self.laws, panel) for panel in product(self.dies, repeat=2)),
            "greedy_two": greedy(self.laws, 2),
            "adaptive_two": self.best(self.laws, 2),
            "fixed_three": max(self.fixed(self.laws, panel) for panel in product(self.dies, repeat=3)),
        }

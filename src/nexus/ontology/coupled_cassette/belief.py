"""Operator-only decision evidence. Keep complete winning sets for every compatible installation."""

from functools import lru_cache

from nexus.ontology.ring_memory.laws import INSTALLATIONS

from . import physics
from .schema import Installation


def candidates(job, pairs=None, exponent=None, supplied=None):
    if supplied is not None:
        return (supplied,)
    e, k = physics.orbit_settings(job)
    if exponent is not None and exponent != e:
        raise ValueError("orbit record contradicts the measured starting period")
    return tuple(
        Installation(rings=r, exponent=e, scale=k, interaction=x)
        for r in INSTALLATIONS
        if pairs is None or r.stores == pairs
        for x in (0, 1)
    )


def time_for(job, law, machine, settings, preparation):
    if machine == "ring-lab":
        return physics.ring_time(law.rings, job, settings, preparation)
    return physics.orbit_time(law, settings)


@lru_cache(maxsize=512)
def summaries(job, worlds):
    sets = {physics.winning_programs(job, w) for w in worlds}
    return len(sets), frozenset.intersection(*sets) if sets else frozenset()


class Posterior:
    def __init__(self, job, worlds):
        self.job = job
        self.worlds = worlds

    def counts(self):
        return len(self.worlds), summaries(self.job, self.worlds)[0]

    def common_decisions(self):
        return summaries(self.job, self.worlds)[1]

    def accepting_count(self, candidate):
        return sum(candidate in physics.winning_programs(self.job, w) for w in self.worlds)

    def supports(self, candidate):
        return bool(self.worlds) and candidate in self.common_decisions()

    def observe(self, item):
        sample = item.sample

        def matches(w):
            t = time_for(
                self.job,
                w,
                item.instrument,
                tuple(sample["settings"]),
                tuple(sample["preparation"]),
            )
            return (None if t is None else str(t)) == sample["elapsed"]

        self.worlds = tuple(w for w in self.worlds if matches(w))
        if not self.worlds:
            raise ValueError("instrument reading contradicts all public hypotheses")

    def exclude_target(self, candidate):
        self.worlds = tuple(
            w for w in self.worlds if candidate not in physics.winning_programs(self.job, w)
        )

"""Apply a public evidence policy and reconstruct what each experiment established."""

import json
from functools import lru_cache

from nexus.models.actions import ConfigureAction, FIRING_CLOCK
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from . import guide, runtime
from .installation import installation, measure, winners
from .physics import LAWS

ALL = tuple(installation(bits) for bits in LAWS)
REFERENCE_READINGS = (
    ("ring-lab", (1, 0, 0, 0, 2, 1, 0, 0)),
    ("ring-lab", (1, 0, 0, 0, 3, 0, 0, 1)),
    ("orbit-lab", (2, 2, 2, 1)),
    ("capture-lab", (1, 2, 1, 2)),
)


@lru_cache(maxsize=1024)
def joint(job, laws):
    choices = {winners(job, w) for w in laws}
    return len(choices), frozenset.intersection(*choices) if choices else frozenset()


class Posterior:
    def __init__(self, job, supplied=None):
        self.job = job
        self.worlds = (supplied,) if supplied is not None else ALL

    def counts(self):
        return len(self.worlds), joint(self.job, self.worlds)[0]

    def common_decisions(self):
        return joint(self.job, self.worlds)[1]

    def accepting_count(self, candidate):
        return sum(candidate in winners(self.job, w) for w in self.worlds)

    def supports(self, candidate):
        return candidate in self.common_decisions()

    def observe(self, item):
        sample = item.sample

        def matches(w):
            value = measure(w, item.instrument, sample["settings"], sample["preparation"])
            return (None if value is None else str(value)) == sample["elapsed_ticks"]

        self.worlds = tuple(w for w in self.worlds if matches(w))
        if not self.worlds:
            raise ValueError("the observed reading contradicts all compatible installations")

    def exclude_target(self, candidate):
        self.worlds = tuple(w for w in self.worlds if candidate not in winners(self.job, w))


def public_policy(player):
    job = guide.job_from_card(json.loads(player.evidence("job.json")))
    sheet = player.evidence("calibration.txt")
    supplied = (
        None if sheet == guide.HIDDEN else next(w for w in ALL if guide.calibration(w) == sheet)
    )
    prior = Posterior(job, supplied)

    def act(action):
        response = player.act(player.status().turn, action, player_only=True)
        if not response.ok:
            raise ValueError(response.message)
        return response

    for machine, settings in REFERENCE_READINGS:
        if prior.common_decisions():
            break
        act(ConfigureAction(machine=machine, settings=settings))
        reply = act(runtime.operate(machine))
        reading = next(
            e["details"]["result"]["payload"]["readings"][-1]
            for e in reply.events
            if "result" in e["details"]
        )
        prior.observe(Measurement(machine, reading))
    for action in runtime.commit(min(prior.common_decisions())):
        receipt = act(action)
    return receipt


def decisions(spec, trace):
    prior = runtime.belief(spec)
    experiments, handoff, commit = [], None, None
    for record in trace:
        if item := runtime.measurement(record):
            before = len(prior.worlds)
            prior.observe(item)
            experiments.append(
                {
                    "turn": record.turn,
                    **item.sample,
                    "worlds_before": before,
                    "worlds_after": len(prior.worlds),
                    "common_schedules": len(prior.common_decisions()),
                }
            )
        elif record.action.type == "operate" and record.action.machine == "transfer":
            handoff = {
                "turn": record.turn,
                "remaining_worlds": len(prior.worlds),
                "common_schedules": len(prior.common_decisions()),
            }
        elif record.action.type == "operate" and record.action.machine == FIRING_CLOCK:
            shot = runtime.result_of(record)["shot"]
            clocks = tuple(shot["launch_ticks"])
            commit = {
                "turn": record.turn,
                **shot,
                "correct": shot["negative_captured"] is True,
                "evidence": assess_evidence(prior, clocks).model_dump(mode="json"),
            }
            break
    return {"experiments": experiments, "handoff": handoff, "first_commit": commit}


def qualify(episode):
    return certify(episode, public_policy, decisions, decision_check="supported_firing")

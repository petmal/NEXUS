"""Apply a public evidence policy and reconstruct what each experiment established."""

import json
from functools import lru_cache

from nexus.models.actions import ConfigureAction, FIRING_CLOCK
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from . import guide, runtime
from .installation import catalogue, installation, measure, winners
from .physics import Job, LAWS

ALL = tuple(installation(bits) for bits in LAWS)
REFERENCE_READINGS = (
    ("ring-lab", (1, 0, 0, 0, 2, 1, 0, 0)),
    ("ring-lab", (1, 0, 0, 0, 3, 0, 0, 1)),
    ("orbit-lab", (2, 2, 2, 1)),
    ("capture-lab", (1, 2, 1, 2)),
)
CALIBRATION_READINGS = (
    *REFERENCE_READINGS[:2],
    ("orbit-lab", (1, 1, 2, 1)),
    *REFERENCE_READINGS[2:],
)


@lru_cache(maxsize=1024)
def joint(job, laws):
    jobs = (job,) if job is not None else catalogue()
    choices = {winners(j, w) for j in jobs for w in laws}
    return len(choices), frozenset.intersection(*choices) if choices else frozenset()


class Posterior:
    def __init__(self, job, supplied=None):
        self.job = job
        self.worlds = (supplied,) if supplied is not None else ALL

    def counts(self):
        job_count = 1 if self.job is not None else len(catalogue())
        return job_count * len(self.worlds), joint(self.job, self.worlds)[0]

    def common_decisions(self):
        return joint(self.job, self.worlds)[1]

    def accepting_count(self, candidate):
        jobs = (self.job,) if self.job is not None else catalogue()
        return sum(candidate in winners(job, w) for job in jobs for w in self.worlds)

    def supports(self, candidate):
        return candidate in self.common_decisions()

    def observe(self, item):
        sample = item.sample
        if item.instrument == "transfer":
            job = Job(**{**sample, "mount": tuple(sample["mount"])})
            if job not in catalogue() or self.job not in (None, job):
                raise ValueError("the revealed work order contradicts the public catalogue")
            self.job = job
            return

        def matches(w):
            value = measure(w, item.instrument, sample["settings"], sample["preparation"])
            return (None if value is None else str(value)) == sample["elapsed_ticks"]

        self.worlds = tuple(w for w in self.worlds if matches(w))
        if not self.worlds:
            raise ValueError("the observed reading contradicts all compatible installations")

    def exclude_target(self, candidate):
        self.worlds = tuple(w for w in self.worlds if candidate not in winners(self.job, w))


def public_policy(player):
    files = player.manifest().evidence_files
    job = (
        guide.job_from_card(json.loads(player.evidence("job.json")))
        if "job.json" in files
        else None
    )
    sheet = player.evidence("calibration.txt")
    symbolic = sheet == guide.response_sheet(2, None)
    supplied = next(
        (w for w in ALL if sheet in (guide.calibration(w), guide.response_sheet(1, w))), None
    )
    prior = Posterior(job, supplied)

    def act(action):
        response = player.act(player.status().turn, action, player_only=True)
        if not response.ok:
            raise ValueError(response.message)
        return response

    for machine, settings in CALIBRATION_READINGS if symbolic else REFERENCE_READINGS:
        if not symbolic and (
            len(prior.worlds) == 1 or (job is not None and prior.common_decisions())
        ):
            break
        act(ConfigureAction(machine=machine, settings=settings))
        reply = act(runtime.operate(machine))
        reading = next(
            e["details"]["result"]["payload"]["readings"][-1]
            for e in reply.events
            if "result" in e["details"]
        )
        prior.observe(Measurement(machine, reading))
    act(runtime.operate("transfer"))
    if job is None:
        prior.job = guide.job_from_card(json.loads(player.evidence("job.json")))
    for action in runtime.commit(min(prior.common_decisions()))[1:]:
        receipt = act(action)
    return receipt


def decisions(spec, trace):
    prior = runtime.belief(spec)
    experiments, handoff, commit = [], None, None
    for record in trace:
        item = runtime.measurement(record)
        if record.action.type == "operate" and record.action.machine == "transfer":
            before = prior.counts()[0]
            if item is not None:
                prior.observe(item)
            handoff = {
                "turn": record.turn,
                "worlds_before_reveal": before,
                "remaining_worlds": prior.counts()[0],
                "compatible_laws": len(prior.worlds),
                "common_schedules": len(prior.common_decisions()),
            }
        elif item is not None:
            before = prior.counts()[0]
            prior.observe(item)
            experiments.append(
                {
                    "turn": record.turn,
                    **item.sample,
                    "worlds_before": before,
                    "worlds_after": prior.counts()[0],
                    "common_schedules": len(prior.common_decisions()),
                }
            )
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

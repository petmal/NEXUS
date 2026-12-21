"""Apply a public evidence policy and reconstruct what each experiment established."""

import json
from functools import lru_cache
from pydantic import TypeAdapter

from nexus.models.actions import ConfigureAction, FIRING_CLOCK
from nexus.ontology.certification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from . import guide, runtime
from .installation import catalogue, installation, measure, winners
from .physics import LAWS, MultiChargeJob
from .schema import CoreJob

ALL = tuple(installation(bits) for bits in LAWS)
JOB_RECORD = TypeAdapter(CoreJob)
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


def possible_installations(job, laws, multi_charge):
    for law in laws:
        jobs = (job,) if job is not None else catalogue(multi_charge=multi_charge, orbit=law.orbit)
        for candidate in jobs:
            yield candidate, law


@lru_cache(maxsize=1024)
def joint(job, laws, multi_charge):
    choices = {winners(j, w) for j, w in possible_installations(job, laws, multi_charge)}
    return len(choices), frozenset.intersection(*choices) if choices else frozenset()


class Posterior:
    def __init__(self, job, supplied=None, *, multi_charge=False):
        self.job = None
        self.multi_charge = multi_charge
        self.worlds = (supplied,) if supplied is not None else ALL
        if job is not None:
            self.reveal(job)

    def reveal(self, job):
        # Only historical multi-charge orders include a measured period.
        measured = isinstance(job, MultiChargeJob)
        worlds = tuple(
            w
            for w in self.worlds
            if job in catalogue(multi_charge=self.multi_charge, orbit=w.orbit if measured else None)
        )
        if not worlds or self.job not in (None, job):
            raise ValueError("the revealed work order contradicts the public catalogue")
        self.job, self.worlds = job, worlds

    def counts(self):
        job_count = 1 if self.job is not None else len(catalogue(multi_charge=self.multi_charge))
        return job_count * len(self.worlds), joint(self.job, self.worlds, self.multi_charge)[0]

    def common_decisions(self):
        return joint(self.job, self.worlds, self.multi_charge)[1]

    def accepting_count(self, candidate):
        return sum(
            candidate in winners(j, w)
            for j, w in possible_installations(self.job, self.worlds, self.multi_charge)
        )

    def supports(self, candidate):
        return candidate in self.common_decisions()

    def observe(self, item):
        sample = item.sample
        if item.instrument == "transfer":
            self.reveal(JOB_RECORD.validate_python(sample))
            return

        def matches(w):
            value = measure(w, item.instrument, sample["settings"], sample.get("preparation", ()))
            return (None if value is None else str(value)) == sample["elapsed_ticks"]

        self.worlds = tuple(w for w in self.worlds if matches(w))
        if not self.worlds:
            raise ValueError("the observed reading contradicts all compatible installations")

    def exclude_target(self, candidate):
        self.worlds = tuple(w for w in self.worlds if candidate not in winners(self.job, w))


def public_policy(player):
    manifest = player.manifest()
    capture = manifest.action_contract["apparatus"]["devices"]["capture-lab"]
    multi_charge = "packet_count" in capture["settings"]["order"]
    job = (
        guide.job_from_card(json.loads(player.evidence("job.json")))
        if "job.json" in manifest.evidence_files
        else None
    )
    sheet = player.evidence("calibration.txt")
    symbolic = sheet == guide.response_sheet(2, None)
    supplied = next(
        (w for w in ALL if sheet in (guide.calibration(w), guide.response_sheet(1, w))), None
    )
    prior = Posterior(job, supplied, multi_charge=multi_charge)

    def act(action):
        response = player.act(player.status().turn, action, player_only=True)
        if not response.ok:
            raise ValueError(response.message)
        return response

    linked = "stage" in manifest.action_contract["apparatus"]
    if linked and job is not None and not symbolic and supplied is None:
        from . import orbit_pair

        # Same policy for indistinguishable public jobs, including ordinary catalogue runs.
        # Vary the other responses independently. Recognizing the alternative orbit
        # must not disclose the ring or pickup law to this solver.
        if job == orbit_pair.primary():
            prior.worlds += tuple(w.model_copy(update={"orbit": 2}) for w in ALL if w.orbit == 1)
    for machine, settings in CALIBRATION_READINGS if symbolic else REFERENCE_READINGS:
        if not symbolic and (
            len(prior.worlds) == 1 or (not linked and job is not None and prior.common_decisions())
        ):
            break
        if not symbolic and machine == "orbit-lab" and len({w.orbit for w in prior.worlds}) == 1:
            continue
        if machine == "capture-lab" and multi_charge:
            settings = (*settings, 1)
        act(ConfigureAction(machine=machine, settings=settings))
        reply = act(runtime.operate(machine))
        reading = next(
            e["details"]["result"]["payload"]["readings"][-1]
            for e in reply.events
            if "result" in e["details"]
        )
        prior.observe(Measurement(machine, reading))
    rooms = any(r["type"] == "move" for r in manifest.action_contract["reference"])
    act(runtime.handoff(rooms))
    if job is None:
        prior.reveal(guide.job_from_card(json.loads(player.evidence("job.json"))))
    if linked:
        return finish_series(player, act, prior)
    actions = runtime.commit(min(prior.common_decisions()))[1:]
    for action in actions:
        receipt = act(action)
    return receipt


def finish_series(player, act, prior):
    """Read each job only once the player receives it. Recompute on a new track."""
    from fractions import Fraction
    from nexus.models.actions import FinishAction
    from . import precision

    law, = prior.worlds
    for _ in range(5):
        stage = player.manifest().action_contract["apparatus"]["stage"]
        if stage in ("complete", "sign_off"):
            return act(FinishAction())
        if stage in ("ordinary", "startup"):
            settings = min(prior.common_decisions())
        elif stage in ("forecast", "handover"):
            settings = precision.report_settings(law)
        else:
            job = guide.job_from_card(json.loads(player.evidence("job.json")))
            clock = json.loads(player.evidence("clock.json"))
            settings = min(precision.schedules(job, law, clock["divisions"],
                                                Fraction(clock["negative_width"])))
        act(ConfigureAction(machine=FIRING_CLOCK, settings=settings))
        act(runtime.operate(FIRING_CLOCK))
    raise ValueError("reference policy exceeded four trials")


def decisions(spec, trace):
    if spec.payload.get("extension"):
        from . import series_audit
        return series_audit.decisions(spec, trace)
    prior = runtime.belief(spec)
    experiments, handoff, commit = [], None, None
    for record in trace:
        item = runtime.measurement(record)
        if runtime.is_handoff(record.action):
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

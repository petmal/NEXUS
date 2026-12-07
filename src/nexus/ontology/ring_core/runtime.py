"""Two remote laboratories and one irreversible live-core firing."""

import secrets
from dataclasses import dataclass

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, action_contract
from nexus.models.episode import PrivateEpisode
from nexus.models.world import INVENTORY, Machine, TerminalStatus
from nexus.ontology.artifact_transfer.generation import validate_compiled, workshop
from nexus.ontology.artifact_transfer.runtime import (
    log_terminal as log_terminal, performance_style as performance_style,
    requires_single_session as requires_single_session, spawn as spawn,
)
from nexus.ontology.inference import Measurement

from . import guide
from .laws import INSTALLATIONS, LABS, RANGES, controls, experiment, jobs, stabilized, winning_mask
from .schema import FAMILY, Investigation, Job, Logbook, Truth

BUDGET = 64


def compiled(seed, theory, options, episode_id):
    idx, member = divmod(seed, len(INSTALLATIONS))
    stock = jobs(options.tutorial)
    job, law = stock[idx % len(stock)], INSTALLATIONS[member]
    known_job = job if options.timing == "first" else None
    spec = Investigation(theory=theory, options=options, job=known_job,
                         disclosed=law if theory == 1 else None)
    public, meta, truth = workshop(
        FAMILY, episode_id, spec, Truth(installed=law, job=job), {"logbook": Logbook(job=known_job)},
        guide.records(spec), 4 if theory == 1 else 18,
    )
    public.description = guide.BRIEF
    public.rooms["workshop"] = public.rooms["workshop"].model_copy(update={"label": "Facility control room"})
    state = public.initial_state
    state.artifacts["logbook"].location = INVENTORY
    defaults = {k: tuple(r.start for r in rs) for k, rs in RANGES.items()}
    defaults.update(transfer=None, core=(0,) * (len(job.tiles) + 1))
    state.machines = {k: Machine(id=k, room_id="workshop", settings=v,
                                 uses_remaining=1 if k in ("transfer", "core") else None)
                      for k, v in defaults.items()}
    state.resources.actions_remaining = BUDGET
    meta.machine_count = len(defaults)
    meta.action_budget = BUDGET
    meta.resource_allowance = BUDGET - meta.guaranteed_policy_action_count
    meta.recommended_tool_call_limit = 96
    meta.investigation_certificate["action_budget"] = BUDGET
    return public, meta, truth


def generate_episode(seed, *, discovery_level, theory_level, planning_level, resource_pressure,
                     verifier_secret, options):
    axes = (discovery_level, theory_level, planning_level, resource_pressure)
    if any(type(i) is not int for i in (seed, *axes)) or axes not in ((2, 1, 0, 1), (2, 3, 0, 1)):
        raise ValueError("ring core supports D2, T1/T3, P0, R1")
    if verifier_secret == "":
        raise ValueError("empty verifier secret")
    public, meta, truth = compiled(seed, theory_level, options, secrets.token_hex(16))
    return PrivateEpisode(public=public, investigation_truth=truth, generation_metadata=meta,
                          rules={}, machine_rules={}, construction_seed=seed,
                          verifier_secret=verifier_secret or secrets.token_hex(32))


def validate_episode(episode):
    spec = episode.public.investigation.data()
    if type(episode.construction_seed) is not int:
        raise ValueError("missing ring-core construction seed")
    validate_compiled(episode, *compiled(episode.construction_seed, spec.theory, spec.options,
                                         episode.public.episode_id))


def require_access(phase, machine):
    if machine in (*LABS, "transfer") and phase == "lab":
        return
    if machine == "core" and phase == "core":
        return
    raise ValueError(f"{machine} is unavailable in the {phase} phase")


def configure(episode, state, action):
    book = state.artifacts["logbook"].data()
    require_access(book.phase, action.machine)
    ranges = RANGES.get(action.machine)
    if action.machine == "core":
        ranges = (range(3),) + (range(4),) * len(book.job.tiles)
    if not ranges or len(ranges) != len(action.settings) or any(
        v not in r for v, r in zip(action.settings, ranges, strict=True)
    ):
        raise ValueError(f"invalid settings for {action.machine}; see instruments.json")
    state.machines[action.machine].settings = action.settings


def validate_probe(spec, artifact):
    raise ValueError("use operate with logbook to run an experiment; the core permits one live shot")


def transform(artifact, machine, episode, instrument_settings=None):
    book = artifact.data()
    require_access(book.phase, machine)
    truth = episode.investigation_truth.data()
    if machine == "transfer":
        result = Logbook(phase="core", job=truth.job)
    elif machine == "core":
        result = Logbook(phase="fired", job=truth.job, settings=instrument_settings,
                         stabilized=stabilized(truth.job, truth.installed, instrument_settings))
    else:
        result = Logbook(job=book.job, settings=instrument_settings,
                         readings=experiment(truth.installed, machine, instrument_settings))
    return artifact.model_copy(update={"payload": result.model_dump(mode="json")})


def submitted(state):
    book = state.artifacts["logbook"].data()
    return book.settings if book.phase == "fired" else None


def assess_mission(episode, state):
    item = state.artifacts["logbook"]
    eligible = item.location == INVENTORY and item.data().phase == "fired"
    state.mission_accepted = eligible and item.data().stabilized is True
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def mission_machine(spec):
    return "core"


def mission_room(spec):
    return "workshop"


def expected(episode):
    truth = episode.investigation_truth.data()
    return next(s for s in controls(len(truth.job.tiles)) if stabilized(truth.job, truth.installed, s))


def physical_plan(episode):
    return (OperateAction(machine="transfer", artifact="logbook"),
            ConfigureAction(machine="core", settings=expected(episode)),
            OperateAction(machine="core", artifact="logbook"), FinishAction())


def result_of(record):
    return next(e.details["result"]["payload"] for e in record.events if "result" in e.details)


def measurement(record):
    if record.action.type == "operate" and record.action.machine != "core":
        machine = record.action.machine
        return Measurement(machine, result_of(record), calibration=machine in LABS)
    return None


def measurement_features(item):
    return (*LABS, "transfer").index(item.instrument), item.calibration


@dataclass
class Tracker:
    carried: bool = True
    shot: tuple | None = None

    def observe(self, record):
        action = record.action
        if action.type in ("take", "drop"):
            self.carried = action.type == "take"
        elif action.type == "operate" and action.machine == "core":
            self.shot = tuple(result_of(record)["settings"])

    def attempted(self):
        return self.shot if self.carried else None


def mission_tracker(public):
    return Tracker()


class Posterior:
    """All installations and still-possible jobs. Each world can accept multiple settings."""

    def __init__(self, spec):
        self.laws = (spec.disclosed,) if spec.disclosed else INSTALLATIONS
        self.jobs = (spec.job,) if spec.job else jobs(spec.options.tutorial)

    def masks(self):
        return (winning_mask(job, law) for job in self.jobs for law in self.laws)

    def counts(self):
        return len(self.jobs) * len(self.laws), len(set(self.masks()))

    def common_decisions(self):
        settings = controls(len(self.jobs[0].tiles))
        mask = (1 << len(settings)) - 1
        for winners in self.masks():
            mask &= winners
            if not mask:
                return ()
        return tuple(s for i, s in enumerate(settings) if mask & (1 << i))

    def accepting_count(self, candidate):
        return sum(stabilized(job, law, candidate) for job in self.jobs for law in self.laws)

    def supports(self, candidate):
        return candidate is not None and self.accepting_count(candidate) == len(self.jobs) * len(self.laws)

    def observe(self, item):
        if item.instrument == "transfer":
            job = Job.model_validate(item.sample["job"])
            if job not in self.jobs:
                raise ValueError("handoff contradicts public jobs")
            self.jobs = (job,)
        else:
            self.laws = tuple(law for law in self.laws
                              if experiment(law, item.instrument, item.sample["settings"])
                              == tuple(item.sample["readings"]))
            if not self.laws:
                raise ValueError("lab reading contradicts installed family")

    def exclude_target(self, candidate):
        if candidate is not None:
            (job,) = self.jobs
            self.laws = tuple(law for law in self.laws if not stabilized(job, law, candidate))


def belief(spec):
    return Posterior(spec.data())


def public_contract(spec):
    contract = action_contract(scientific=True)
    refs = {r["type"]: r for r in contract["reference"] if r["type"] not in ("move", "probe")}
    for k in ("take", "drop"):
        refs[k]["example"]["artifact"] = "logbook"
    refs["configure"].update(description="Store all settings in order on an available instrument.",
                             example={"type": "configure", "machine": "launcher", "settings": [0, 0]})
    refs["operate"].update(description="Use an available instrument with the carried logbook.",
                           example={"type": "operate", "machine": "launcher", "artifact": "logbook"})
    refs["finish"]["description"] = "Close the core job while carrying the fired logbook."
    contract.update(reference=tuple(refs.values()), ontology={"family": FAMILY, "mission": guide.BRIEF})
    return contract


def termination_reason(spec, state, trace):
    if state.terminal_status == TerminalStatus.FAILED and trace and trace[-1].action.type == "finish":
        if submitted(state) is not None and state.artifacts["logbook"].location == INVENTORY:
            return "single_shot_rejection"
    return None

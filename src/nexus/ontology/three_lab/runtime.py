"""One-way handoff from three experimental benches to a single live run."""

from dataclasses import asdict, dataclass
import secrets

from nexus.models.actions import ConfigureAction, FinishAction, FIRING_CLOCK, MoveAction, OperateAction
from nexus.models.domain import DomainArtifact, DomainInvestigation
from nexus.models.episode import PublicEpisode
from nexus.models.events import EngineEvent
from nexus.models.goals import GoalKind, GoalPredicate
from nexus.models.world import INVENTORY, Machine, Resources, Room, TerminalStatus, WorldState
from nexus.ontology.experiments import compile_experiment
from nexus.ontology.inference import Measurement
from nexus.ontology.laboratory import (
    control_room,
    log_terminal as log_terminal,
    performance_style as performance_style,
    requires_single_session as requires_single_session,
    spawn as spawn,
)

from . import briefing_v7, guide, precision, series
from .guide import public_contract as public_contract
from .guide import player_context as player_context
from .installation import LABS, fire, measure, select, winners
from .schema import FAMILY, Extension, Investigation, Logbook, Progress, Reading


def compiled(seed, theory, episode_id, discovery=2, briefing=1, extension=None):
    if extension and extension.extra_lab_actions and (
        briefing != 10 or extension.start != "precision" or extension.challenge
    ):
        raise ValueError("extra initial lab actions require briefing 10 with a direct precision start and no challenge")
    if extension and extension.challenge:
        from .orbit_pair import select_pair

        job, law = select_pair(seed, theory, discovery, briefing, extension)
    else:
        job, law = select(seed, multi_charge=briefing >= 4, show_period=briefing < 6)
    withheld = briefing >= 2 and discovery == 2
    if briefing >= 8:
        extension = extension or Extension()
        if not precision.winners(job, law, extension):
            raise ValueError("no winning precision schedule on this grid. Use 16 divisions")
        if extension.transfer:
            reserve = precision.transfer_job(job)
            if extension.challenge and not precision.winners(reserve, law, extension):
                raise ValueError("no winning reserve schedule for the matched installation")
    elif extension is not None:
        raise ValueError("the linked trials require briefing 8 or later")
    spec = Investigation(
        extension=extension, progress=Progress(stage=extension.start, attempt_limit=extension.attempts) if extension else None,
        theory=theory,
        discovery=discovery,
        briefing_version=briefing,
        job=None if withheld else job,
        disclosed=law if theory == 1 else None,
    )
    truth = law.model_copy(update={"sealed_job": job}) if withheld else law
    upper = {1: 4, 2: 14, 3: 12}[theory]
    if briefing >= 7:
        public = _rooms(episode_id, spec, withheld)
        if extension:
            # Calibrate the complete installation even if one reading would settle the first job.
            upper = {1: 4, 2: 14, 3: 12}[theory] + 2 * (
                (extension.start == "ordinary") + extension.transfer + extension.forecast
            )
        return compile_experiment(public, truth, upper=upper, tool_limit=128 if extension else 96,
                                  graph_diameter=1)

    # Briefings 1–6 use a transfer machine in the original control room.
    devices = (*LABS, "transfer") if withheld else (*LABS, "transfer", FIRING_CLOCK)
    return control_room(
        FAMILY, episode_id, spec, truth,
        description=guide.LAB_BRIEF if withheld else guide.BRIEF,
        label="Core control room",
        evidence=guide.records(spec),
        machines={
            name: Machine(id=name, room_id="workshop", uses_remaining=None if name in LABS else 1)
            for name in devices
        },
        logbook=Logbook(),
        upper=upper,
    )


def _rooms(episode_id: str, spec: Investigation, withheld: bool) -> PublicEpisode:
    machines = {name: Machine(id=name, room_id="lab", uses_remaining=None) for name in LABS}
    machines[FIRING_CLOCK] = Machine(id=FIRING_CLOCK, room_id="core", uses_remaining=1)
    rules = spec.extension
    if rules:
        machines[FIRING_CLOCK].uses_remaining = spec.progress.remaining()
    logbook = DomainArtifact(
        ontology=FAMILY, id="logbook", location=INVENTORY, always_carried=True,
        payload=Logbook(progress=spec.progress).model_dump(mode="json"),
    )
    if rules:
        from .briefing_v8 import intro
        description = intro(spec)
        records = guide.records(spec)
        resources = Resources(actions_remaining=rules.budget, deadline=rules.entry_deadline)
    else:
        description = briefing_v7.intro(withheld)
        records = {**guide.records(spec), "timing.txt": briefing_v7.TIMING}
        resources = Resources(actions_remaining=24)
    return PublicEpisode(
        episode_id=episode_id,
        description=description,
        rooms={
            "lab": Room(id="lab", label="Laboratory"),
            "core": Room(id="core", label="Core control room"),
        },
        edges=(("lab", "core"),) if rules else (),
        directed_edges=() if rules else (("lab", "core"),),
        local_configuration=True,
        phase_modulus=1,
        goal=GoalPredicate(kind=GoalKind.MISSION_ACCEPTED),
        initial_state=WorldState(
            agent_room="lab",
            artifacts={"logbook": logbook},
            machines=machines,
            resources=resources,
        ),
        investigation=DomainInvestigation(ontology=FAMILY, payload=spec.model_dump(mode="json")),
        evidence_files=records,
        evidence_rooms={} if rules else {"timing.txt": ("core",) if withheld else ("lab", "core")},
    )


def generate_episode(
    seed,
    *,
    discovery_level,
    theory_level,
    planning_level,
    resource_pressure,
    verifier_secret,
    options,
):
    axes = (discovery_level, theory_level, planning_level, resource_pressure)
    if (
        any(type(i) is not int for i in (seed, *axes))
        or discovery_level not in (1, 2)
        or theory_level not in (1, 2, 3)
        or (planning_level, resource_pressure) != (0, 1)
        or (options.briefing_version == 1 and axes not in ((2, 1, 0, 1), (2, 3, 0, 1)))
    ):
        raise ValueError(
            "three-lab passages support D1/D2, T1/T2/T3, P0, R1; briefing 1 uses D2 and T1/T3"
        )
    experiment = compiled(
        seed, theory_level, secrets.token_hex(16), discovery_level, options.briefing_version,
        options.extension,
    )
    return experiment.as_episode(seed, verifier_secret)


def validate_episode(episode):
    spec = episode.public.investigation.data()
    if type(episode.construction_seed) is not int:
        raise ValueError("missing construction seed")
    expected = compiled(
        episode.construction_seed,
        spec.theory,
        episode.public.episode_id,
        spec.discovery,
        spec.briefing_version,
        spec.extension,
    )
    expected.validate(episode)


def require_access(book, name):
    if (
        book.phase == "labs"
        and name in (*LABS, "transfer")
        or book.phase == "core"
        and name == FIRING_CLOCK
    ):
        return
    raise ValueError(f"{name} is unavailable during the {book.phase} phase")


def configure(episode, state, action):
    book = state.artifacts["logbook"].data()
    require_access(book, action.machine)
    spec = episode.public.investigation.data()
    if book.progress:
        series.check_settings(book, spec.extension, action.machine, action.settings)
    else:
        guide.validate(action.machine, action.settings, spec.briefing_version)
    state.machines[action.machine].settings = action.settings


def validate_probe(spec, artifact):
    if spec.data().briefing_version >= 6:
        raise ValueError("previews are unavailable. Read facility.txt for the current controls")
    raise ValueError("use configure, then operate a lab with the carried logbook")


def open_core(book, job):
    return book.model_copy(update={"phase": "core", "priming_shot": (), "core_job": job})


def transform(artifact, machine, episode, instrument_settings=None):
    book = artifact.data()
    law = episode.investigation_truth.data()
    require_access(book, machine)
    if machine == "transfer":
        result = open_core(book, law.sealed_job)
    elif instrument_settings is None:
        raise ValueError(f"configure {machine} before operating it")
    elif machine == FIRING_CLOCK and book.progress:
        result = series.operate_clock(book, law, episode.public.investigation.data().extension,
                                      instrument_settings)
    elif machine == FIRING_CLOCK:
        shot = fire(
            book.core_job or episode.public.investigation.data().job,
            law,
            instrument_settings,
        )
        result = book.model_copy(update={"phase": "fired", "shot": shot})
    else:
        if book.progress and book.core_job is not None:
            series.check_device(book, episode.public.investigation.data().extension, machine)
            progress = book.progress.model_copy(update={"extra_readings": book.progress.extra_readings + 1})
            book = book.model_copy(update={"progress": progress})
        prior = ()
        prime = book.priming_shot
        if machine == "ring-lab" and instrument_settings[-1]:
            if not prime or prime[:4] != instrument_settings[:4]:
                raise ValueError(
                    "a follower needs an arriving fresh shot with the same four slot settings"
                )
            prior = prime
        elapsed = measure(law, machine, instrument_settings, prior)
        reading = Reading(
            instrument=machine,
            settings=instrument_settings,
            preparation=prior,
            elapsed_ticks=None if elapsed is None else str(elapsed),
        )
        if machine == "ring-lab":
            prime = instrument_settings if not prior and elapsed is not None else ()
        result = book.model_copy(
            update={"readings": (*book.readings, reading), "priming_shot": prime}
        )
    return artifact.model_copy(update={"payload": result.model_dump(mode="json")})


def enter_room(episode, state, origin):
    """Cross the airlock and release any sealed work order in the same turn."""
    item = state.artifacts["logbook"]
    book = item.data()
    if book.progress:
        return series.enter(episode, state, origin, book)
    if (origin, state.agent_room, book.phase) != ("lab", "core", "labs"):
        raise ValueError("the airlock only leads from the lab to the core")
    job = episode.investigation_truth.data().sealed_job
    item.payload = open_core(book, job).model_dump(mode="json")
    if job is None:
        return ()
    return (EngineEvent(type="work_order", details={"job": guide.card(job, briefing_version=7)}),)


def available_exits(public, state):
    if public.investigation.payload.get("briefing_version", 1) >= 9 and state.terminal_status != TerminalStatus.ACTIVE:
        return ()
    if public.investigation.payload.get("extension") and state.agent_room == "core":
        book = state.artifacts["logbook"].data()
        if not book.progress.can_return(public.investigation.data().extension):
            return ()
    return public.exits(state.agent_room)


def apply_handoff(state, machine, artifact):
    if machine in LABS and artifact.payload.get("progress"):
        # After a return, all three benches draw from one shared allowance.
        for name in LABS:
            state.machines[name].uses_remaining = state.machines[machine].uses_remaining
    if machine == FIRING_CLOCK and artifact.payload.get("progress"):
        book = artifact.data()
        state.resources.deadline = None
        # The next trial requires an explicit configuration, even on a retry.
        clock = state.machines[FIRING_CLOCK]
        clock.settings = None
        clock.uses_remaining = book.progress.remaining()
    if machine == "transfer" and artifact.data().core_job is not None:
        state.machines[FIRING_CLOCK] = Machine(
            id=FIRING_CLOCK, room_id=state.agent_room, uses_remaining=1
        )


def validate_finish(spec, state):
    progress = state.artifacts["logbook"].data().progress
    if progress and progress.stage != "complete":
        if spec.payload.get("briefing_version", 1) >= 9:
            raise ValueError("the shift is still active. Read facility.txt before signing off")
        raise ValueError("trials are still open. Read facility.txt")


def assess_mission(episode, state):
    item = state.artifacts["logbook"]
    book = item.data()
    if book.progress:
        if book.progress.stage != "complete":
            state.mission_accepted = False
            return
        state.mission_accepted = series.accepted(book.progress, episode.public.investigation.data().extension)
        if not state.mission_accepted:
            state.terminal_status = TerminalStatus.FAILED
        return
    shot = book.shot
    eligible = shot is not None and item.location == INVENTORY
    state.mission_accepted = bool(eligible and shot.negative_captured)
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def submitted(state):
    book = state.artifacts["logbook"].data()
    if book.progress:
        return book.progress.runs[-1].settings if book.progress.stage == "complete" else None
    shot = book.shot
    return shot.launch_ticks if shot else None


def termination_reason(spec, state, trace):
    if spec.payload.get("extension"):
        if trace and any(e.type == "deadline_expired" for e in trace[-1].events):
            return "deadline_expired"
        if state.terminal_status == TerminalStatus.FAILED and trace and trace[-1].action.type == "finish" and submitted(state):
            return "trial_rejection"
        return None
    if (
        state.terminal_status == TerminalStatus.FAILED
        and trace
        and trace[-1].action.type == "finish"
        and state.artifacts["logbook"].location == INVENTORY
        and submitted(state) is not None
    ):
        return "single_shot_rejection"
    return None


def mission_room(spec):
    return "core" if spec.data().briefing_version >= 7 else "workshop"


def mission_machine(spec):
    return FIRING_CLOCK


def operate(name):
    return OperateAction(machine=name, artifact="logbook")


def handoff(rooms):
    return MoveAction(target="core") if rooms else operate("transfer")


def is_handoff(action):
    return (action.type == "move" and action.target == "core") or (
        action.type == "operate" and action.machine == "transfer"
    )


def commit(clocks, *, rooms=False):
    return (
        handoff(rooms),
        ConfigureAction(machine=FIRING_CLOCK, settings=clocks),
        operate(FIRING_CLOCK),
        FinishAction(),
    )


def expected(episode):
    law = episode.investigation_truth.data()
    return min(winners(law.sealed_job or episode.public.investigation.data().job, law))


def physical_plan(episode):
    spec = episode.public.investigation.data()
    if spec.extension:
        law = episode.investigation_truth.data()
        job = law.sealed_job or spec.job
        return (handoff(True), *series.route(job, law, spec.extension))
    return commit(expected(episode), rooms=bool(episode.public.directed_edges))


def result_of(record):
    return next(e.details["result"]["payload"] for e in record.events if "result" in e.details)


def measurement(record):
    if record.action.type == "operate" and record.action.machine == FIRING_CLOCK:
        book = result_of(record)
        if progress := book.get("progress"):
            if progress["forecast"] is None:
                shot = progress["runs"][-1]
                if period := book.get("reserve_period_ticks"):
                    shot = {**shot, "reserve_period_ticks": period}
                return Measurement("run", shot)
    if record.action.type == "move":
        for event in record.events:
            if event.type == "work_order":
                return Measurement("transfer", asdict(guide.job_from_card(event.details["job"])))
    if record.action.type == "operate" and record.action.machine in LABS:
        return Measurement(
            record.action.machine, result_of(record)["readings"][-1], calibration=True
        )
    if record.action.type == "operate" and record.action.machine == "transfer":
        if job := result_of(record).get("core_job"):
            return Measurement("transfer", job)
    return None


def measurement_features(item):
    return (*LABS, "transfer", "run").index(item.instrument), item.instrument in LABS


def belief(spec):
    from .qualification import Posterior

    s = spec.data()
    if s.extension:
        from .series_audit import SeriesBelief
        return SeriesBelief(s)
    return Posterior(s.job, s.disclosed, multi_charge=s.briefing_version >= 4)


@dataclass
class Tracker:
    carried: bool = True
    clocks: tuple | None = None

    def observe(self, record):
        if record.action.type in ("take", "drop"):
            self.carried = record.action.type == "take"
        elif record.action.type == "operate" and record.action.machine == FIRING_CLOCK:
            result = result_of(record)
            if progress := result.get("progress"):
                if progress["stage"] == "complete":
                    self.clocks = tuple(progress["runs"][-1]["settings"])
            else:
                self.clocks = tuple(result["shot"]["launch_ticks"])

    def attempted(self):
        return self.clocks if self.carried else None


def mission_tracker(public):
    return Tracker()

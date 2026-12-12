"""One-way handoff from two timed lab instruments to the guided core."""

from dataclasses import dataclass
import secrets

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction
from nexus.models.episode import PrivateEpisode
from nexus.models.world import INVENTORY, Machine, TerminalStatus
from nexus.ontology.artifact_transfer.generation import validate_compiled, workshop
from nexus.ontology.artifact_transfer.runtime import (
    log_terminal as log_terminal,
    performance_style as performance_style,
    requires_single_session as requires_single_session,
    spawn as spawn,
)
from nexus.ontology.inference import Measurement

from . import guide, physics
from .belief import Posterior, candidates, time_for
from .guide import public_contract as public_contract
from .schema import FAMILY, Investigation, Logbook, Reading

LABS = ("ring-lab", "orbit-lab")


def compiled(seed, theory, options, episode_id):
    job, law = physics.select(seed, options.tutorial)
    spec = Investigation(
        theory=theory,
        options=options,
        job=job,
        known_pairs=law.rings.stores if theory <= 2 else None,
        known_exponent=law.exponent if theory <= 2 else None,
        supplied=law if theory == 1 else None,
    )
    public, meta, truth = workshop(
        FAMILY,
        episode_id,
        spec,
        law,
        {"logbook": Logbook()},
        guide.records(spec),
        4 if theory == 1 else 8,
    )
    public.description = guide.BRIEF
    public.rooms["workshop"] = public.rooms["workshop"].model_copy(
        update={"label": "Facility control room"}
    )
    state = public.initial_state
    state.artifacts["logbook"].location = INVENTORY
    state.machines = {
        m: Machine(id=m, room_id="workshop", uses_remaining=n)
        for m, n in (("ring-lab", 8), ("orbit-lab", 8), ("transfer", 1), ("core", 1))
    }
    meta.machine_count = len(state.machines)
    meta.recommended_tool_call_limit = 96
    return public, meta, truth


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
        or theory_level not in (1, 2, 3)
        or axes != (2, theory_level, 0, 1)
    ):
        raise ValueError("coupled cassette supports D2, T1/T2/T3, P0, R1")
    if verifier_secret == "":
        raise ValueError("empty verifier secret")
    public, meta, truth = compiled(seed, theory_level, options, secrets.token_hex(16))
    return PrivateEpisode(
        public=public,
        investigation_truth=truth,
        generation_metadata=meta,
        rules={},
        machine_rules={},
        construction_seed=seed,
        verifier_secret=verifier_secret or secrets.token_hex(32),
    )


def validate_episode(episode):
    spec = episode.public.investigation.data()
    if type(episode.construction_seed) is not int:
        raise ValueError("missing coupled-cassette construction seed")
    validate_compiled(
        episode,
        *compiled(episode.construction_seed, spec.theory, spec.options, episode.public.episode_id),
    )


def check_phase(book, machine):
    if (
        book.phase == "labs"
        and machine in (*LABS, "transfer")
        or book.phase == "core"
        and machine == "core"
    ):
        return
    raise ValueError(f"{machine} is unavailable in the {book.phase} phase")


def configure(episode, state, action):
    book = state.artifacts["logbook"].data()
    check_phase(book, action.machine)
    physics.validate_settings(
        action.machine, action.settings, episode.public.investigation.data().job
    )
    state.machines[action.machine].settings = action.settings


def validate_probe(spec, artifact):
    raise ValueError("configure a lab instrument and operate it on the carried logbook")


def transform(artifact, machine, episode, instrument_settings=None):
    book = artifact.data()
    check_phase(book, machine)
    job = episode.public.investigation.data().job
    law = episode.investigation_truth.data()
    if machine == "transfer":
        result = Logbook(phase="core")
    elif instrument_settings is None:
        raise ValueError(f"configure {machine} before operating it")
    elif machine == "core":
        result = Logbook(phase="fired", shot=physics.fire(job, law, instrument_settings))
    else:
        prior = ()
        prime = book.priming_shot
        if machine == "ring-lab" and instrument_settings[-1]:
            if not prime:
                raise ValueError("a follow-up requires an arriving fresh ring-lab shot")
            prior = prime
        t = time_for(job, law, machine, instrument_settings, prior)
        reading = Reading(
            instrument=machine,
            settings=instrument_settings,
            preparation=prior,
            elapsed=None if t is None else str(t),
        )
        if machine == "ring-lab":
            prime = instrument_settings if not prior and t is not None else ()
        result = Logbook(priming_shot=prime, reading=reading)
    return artifact.model_copy(update={"payload": result.model_dump(mode="json")})


def submitted(state):
    shot = state.artifacts["logbook"].data().shot
    return shot.program if shot else None


def assess_mission(episode, state):
    item = state.artifacts["logbook"]
    shot = item.data().shot
    eligible = shot is not None and item.location == INVENTORY
    state.mission_accepted = eligible and shot.stabilized
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def termination_reason(spec, state, trace):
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
    return "workshop"


def mission_machine(spec):
    return "core"


def expected(episode):
    return min(
        physics.winning_programs(
            episode.public.investigation.data().job, episode.investigation_truth.data()
        )
    )


def operate(machine):
    return OperateAction(machine=machine, artifact="logbook")


def commit(program):
    return (
        operate("transfer"),
        ConfigureAction(machine="core", settings=program),
        operate("core"),
        FinishAction(),
    )


def physical_plan(episode):
    return commit(expected(episode))


def belief(spec):
    s = spec.data()
    return Posterior(s.job, candidates(s.job, s.known_pairs, s.known_exponent, s.supplied))


def result_of(record):
    return next(e.details["result"]["payload"] for e in record.events if "result" in e.details)


def measurement(record):
    if record.action.type == "operate" and record.action.machine in LABS:
        return Measurement(record.action.machine, result_of(record)["reading"], calibration=True)
    return None


def measurement_features(item):
    return (
        LABS.index(item.instrument),
        item.instrument == "ring-lab" or item.sample["settings"][-1] != 0,
    )


@dataclass
class Tracker:
    carried: bool = True
    program: tuple | None = None

    def observe(self, record):
        if record.action.type in ("take", "drop"):
            self.carried = record.action.type == "take"
        elif record.action.type == "operate" and record.action.machine == "core":
            self.program = tuple(result_of(record)["shot"]["program"])

    def attempted(self):
        return self.program if self.carried else None


def mission_tracker(public):
    return Tracker()

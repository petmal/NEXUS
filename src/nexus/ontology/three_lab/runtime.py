"""One-way handoff from three experimental benches to a single live run."""

from dataclasses import dataclass
import secrets

from nexus.models.actions import ConfigureAction, FinishAction, FIRING_CLOCK, OperateAction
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

from . import guide
from .guide import public_contract as public_contract
from .guide import player_context as player_context
from .installation import LABS, fire, measure, select, winners
from .schema import FAMILY, Investigation, Logbook, Reading


def compiled(seed, theory, episode_id, discovery=2, briefing=1):
    job, law = select(seed, multi_charge=briefing >= 4, show_period=briefing < 6)
    withheld = briefing >= 2 and discovery == 2
    spec = Investigation(
        theory=theory,
        discovery=discovery,
        briefing_version=briefing,
        job=None if withheld else job,
        disclosed=law if theory == 1 else None,
    )
    public, meta, truth = workshop(
        FAMILY,
        episode_id,
        spec,
        law.model_copy(update={"sealed_job": job}) if withheld else law,
        {"logbook": Logbook()},
        guide.records(spec),
        4 if theory == 1 else 14 if theory == 2 else 12,
    )
    public.description = guide.LAB_BRIEF if withheld else guide.BRIEF
    public.rooms["workshop"] = public.rooms["workshop"].model_copy(
        update={"label": "Core control room"}
    )
    state = public.initial_state
    state.artifacts["logbook"].location = INVENTORY
    state.machines = {
        name: Machine(id=name, room_id="workshop", uses_remaining=None if name in LABS else 1)
        for name in ((*LABS, "transfer") if withheld else (*LABS, "transfer", FIRING_CLOCK))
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
        or discovery_level not in (1, 2)
        or theory_level not in (1, 2, 3)
        or (planning_level, resource_pressure) != (0, 1)
        or (options.briefing_version == 1 and axes not in ((2, 1, 0, 1), (2, 3, 0, 1)))
    ):
        raise ValueError(
            "three-lab passages support D1/D2, T1/T2/T3, P0, R1; briefing 1 uses D2 and T1/T3"
        )
    if verifier_secret == "":
        raise ValueError("empty verifier secret")
    public, meta, truth = compiled(
        seed, theory_level, secrets.token_hex(16), discovery_level, options.briefing_version
    )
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
        raise ValueError("missing construction seed")
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed,
            spec.theory,
            episode.public.episode_id,
            spec.discovery,
            spec.briefing_version,
        ),
    )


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
    require_access(state.artifacts["logbook"].data(), action.machine)
    guide.validate(
        action.machine, action.settings, episode.public.investigation.data().briefing_version
    )
    state.machines[action.machine].settings = action.settings


def validate_probe(spec, artifact):
    if spec.data().briefing_version >= 6:
        raise ValueError("previews are unavailable. Read facility.txt for the current controls")
    raise ValueError("use configure, then operate a lab with the carried logbook")


def transform(artifact, machine, episode, instrument_settings=None):
    book = artifact.data()
    law = episode.investigation_truth.data()
    require_access(book, machine)
    if machine == "transfer":
        result = book.model_copy(
            update={"phase": "core", "priming_shot": (), "core_job": law.sealed_job}
        )
    elif instrument_settings is None:
        raise ValueError(f"configure {machine} before operating it")
    elif machine == FIRING_CLOCK:
        shot = fire(
            book.core_job or episode.public.investigation.data().job,
            law,
            instrument_settings,
        )
        result = book.model_copy(update={"phase": "fired", "shot": shot})
    else:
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


def apply_handoff(state, machine, artifact):
    if machine == "transfer" and artifact.data().core_job is not None:
        state.machines[FIRING_CLOCK] = Machine(
            id=FIRING_CLOCK, room_id=state.agent_room, uses_remaining=1
        )


def assess_mission(episode, state):
    item = state.artifacts["logbook"]
    shot = item.data().shot
    eligible = shot is not None and item.location == INVENTORY
    state.mission_accepted = bool(eligible and shot.negative_captured)
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def submitted(state):
    shot = state.artifacts["logbook"].data().shot
    return shot.launch_ticks if shot else None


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
    return FIRING_CLOCK


def operate(name):
    return OperateAction(machine=name, artifact="logbook")


def commit(clocks):
    return (
        operate("transfer"),
        ConfigureAction(machine=FIRING_CLOCK, settings=clocks),
        operate(FIRING_CLOCK),
        FinishAction(),
    )


def expected(episode):
    law = episode.investigation_truth.data()
    return min(winners(law.sealed_job or episode.public.investigation.data().job, law))


def physical_plan(episode):
    return commit(expected(episode))


def result_of(record):
    return next(e.details["result"]["payload"] for e in record.events if "result" in e.details)


def measurement(record):
    if record.action.type == "operate" and record.action.machine in LABS:
        return Measurement(
            record.action.machine, result_of(record)["readings"][-1], calibration=True
        )
    if record.action.type == "operate" and record.action.machine == "transfer":
        if job := result_of(record).get("core_job"):
            return Measurement("transfer", job)
    return None


def measurement_features(item):
    return (*LABS, "transfer").index(item.instrument), item.instrument in LABS


def belief(spec):
    from .qualification import Posterior

    s = spec.data()
    return Posterior(s.job, s.disclosed, multi_charge=s.briefing_version >= 4)


@dataclass
class Tracker:
    carried: bool = True
    clocks: tuple | None = None

    def observe(self, record):
        if record.action.type in ("take", "drop"):
            self.carried = record.action.type == "take"
        elif record.action.type == "operate" and record.action.machine == FIRING_CLOCK:
            self.clocks = tuple(result_of(record)["shot"]["launch_ticks"])

    def attempted(self):
        return self.clocks if self.carried else None


def mission_tracker(public):
    return Tracker()

"""Bounded preparations, irreversible lab transfer and a single verified core shot."""

import secrets
from collections import Counter
from dataclasses import dataclass

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, action_contract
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

from . import guide, laws
from .schema import FAMILY, Investigation, Logbook, Truth


def compiled(seed, theory, options, episode_id):
    job, tables = laws.select(seed, options.tutorial)
    n = len(tables)
    spec = Investigation(
        theory=theory,
        options=options,
        job=job,
        service_arrivals=laws.service(job, tables),
        supplied=laws.calibration(tables) if theory == 1 else None,
    )
    upper = 4 if theory == 1 else 2 * 5 * n + 4
    public, meta, truth = workshop(
        FAMILY,
        episode_id,
        spec,
        Truth(tables=tables),
        {"logbook": Logbook()},
        guide.records(spec),
        upper,
        budget=48,
    )
    public.description = guide.BRIEF
    public.rooms["workshop"] = public.rooms["workshop"].model_copy(
        update={"label": "Facility control room"}
    )
    state = public.initial_state
    state.artifacts["logbook"].location = INVENTORY
    state.machines = {
        k: Machine(id=k, room_id="workshop", settings=settings, uses_remaining=uses)
        for k, settings, uses in (
            ("bench", (0, 0, 0), 5 * n),
            ("transfer", None, 1),
            ("core", (0, 0, *job.service_right, 0, 1, job.service_right[0], 2), 1),
        )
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
    if any(type(i) is not int for i in (seed, *axes)) or axes not in ((2, 1, 0, 1), (2, 3, 0, 1)):
        raise ValueError("mixed-pulse core supports D2, T1/T3, P0, R1")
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
        raise ValueError("missing mixed-pulse construction seed")
    validate_compiled(
        episode,
        *compiled(episode.construction_seed, spec.theory, spec.options, episode.public.episode_id),
    )


def access(phase, machine):
    if (phase == "lab" and machine in ("bench", "transfer")) or (
        phase == "core" and machine == "core"
    ):
        return
    raise ValueError(f"{machine} is unavailable in the {phase} phase")


def configure(episode, state, action):
    access(state.artifacts["logbook"].data().phase, action.machine)
    settings = action.settings
    if action.machine == "bench":
        n = len(episode.public.investigation.data().job.right_order)
        if (
            len(settings) != 3
            or settings[0] not in range(n)
            or any(v > 5 for v in settings[1:])
            or settings[1:] == (5, 5)
        ):
            raise ValueError(
                "bench requires a winding and two source slots, with at least one grade present"
            )
    elif action.machine != "core" or len(settings) != 8 or any(v > 4 for v in settings):
        raise ValueError("only core accepts an eight-slot production program, each from 0 to 4")
    state.machines[action.machine].settings = settings


def validate_probe(spec, artifact):
    raise ValueError("use operate bench for a preparation; no production preview is available")


def transform(artifact, machine, episode, instrument_settings=None):
    access(artifact.data().phase, machine)
    tables = episode.investigation_truth.data().tables
    if machine == "bench":
        entry = Logbook(
            settings=instrument_settings, arrival=laws.bench(tables, instrument_settings)
        )
    elif machine == "transfer":
        entry = Logbook(phase="core")
    else:
        arrivals = laws.fire(episode.public.investigation.data().job, tables, instrument_settings)
        entry = Logbook(
            phase="fired",
            settings=instrument_settings,
            production_arrivals=arrivals,
            stabilized=all(
                left == right == target
                for (left, right), target in zip(arrivals, laws.TARGETS, strict=True)
            ),
        )
    return artifact.model_copy(update={"payload": entry.model_dump(mode="json")})


def submitted(state):
    book = state.artifacts["logbook"].data()
    return book.settings if book.phase == "fired" else None


def assess_mission(episode, state):
    item = state.artifacts["logbook"]
    eligible = item.location == INVENTORY and item.data().phase == "fired"
    state.mission_accepted = eligible and item.data().stabilized is True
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


def mission_machine(spec):
    return "core"


def mission_room(spec):
    return "workshop"


def expected(episode):
    return laws.required_program(
        episode.public.investigation.data().job, episode.investigation_truth.data().tables
    )


def physical_plan(episode):
    return (
        OperateAction(machine="transfer", artifact="logbook"),
        ConfigureAction(machine="core", settings=expected(episode)),
        OperateAction(machine="core", artifact="logbook"),
        FinishAction(),
    )


def result_of(record):
    return next(e.details["result"]["payload"] for e in record.events if "result" in e.details)


def measurement(record):
    if record.action.type == "operate" and record.action.machine == "bench":
        return Measurement("bench", result_of(record), calibration=True)
    return None


def measurement_features(item):
    return item.sample["settings"][0], True


@dataclass
class Tracker:
    carried: bool = True
    program: tuple | None = None

    def observe(self, record):
        action = record.action
        if action.type in ("take", "drop"):
            self.carried = action.type == "take"
        elif action.type == "operate" and action.machine == "core":
            self.program = tuple(result_of(record)["settings"])

    def attempted(self):
        return self.program if self.carried else None


def mission_tracker(public):
    return Tracker()


class Posterior:
    """Operator-only evidence from the service log and measurements before the shot."""

    def __init__(self, spec):
        self.job = spec.job
        self.worlds = laws.compatible(self.job, spec.service_arrivals)
        if spec.supplied is not None:
            self.worlds = tuple(w for w in self.worlds if laws.calibration(w) == spec.supplied)
        self.update_counts()

    def update_counts(self):
        self.programs = Counter(laws.required_program(self.job, w) for w in self.worlds)

    def counts(self):
        return len(self.worlds), len(self.programs)

    def common_decisions(self):
        return tuple(self.programs) if len(self.programs) == 1 else ()

    def accepting_count(self, candidate):
        return self.programs[candidate]

    def supports(self, candidate):
        return bool(self.worlds) and self.accepting_count(candidate) == len(self.worlds)

    def observe(self, item):
        self.worlds = tuple(
            w
            for w in self.worlds
            if laws.bench(w, item.sample["settings"]) == tuple(item.sample["arrival"])
        )
        if not self.worlds:
            raise ValueError("bench observation contradicts the installation family")
        self.update_counts()

    def exclude_target(self, candidate):
        if candidate is not None:
            self.worlds = tuple(
                w for w in self.worlds if laws.required_program(self.job, w) != candidate
            )
            self.update_counts()


def belief(spec):
    return Posterior(spec.data())


def public_contract(spec):
    contract = action_contract(scientific=True)
    refs = {r["type"]: r for r in contract["reference"] if r["type"] not in ("move", "probe")}
    for k in ("take", "drop"):
        refs[k]["example"]["artifact"] = "logbook"
    refs["configure"].update(
        description="Load all settings for the named instrument. See job.json for slot order.",
        example={"type": "configure", "machine": "bench", "settings": [0, 1, 3]},
    )
    refs["operate"].update(
        description="With the logbook in hand, run the bench, transfer to the core, or fire the loaded core program.",
        example={"type": "operate", "machine": "bench", "artifact": "logbook"},
    )
    refs["finish"]["description"] = "Close the job with the carried, fired logbook."
    contract.update(
        reference=tuple(refs.values()), ontology={"family": FAMILY, "mission": guide.BRIEF}
    )
    return contract

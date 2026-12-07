"""Low-speed measurements and a single joint production firing."""

from collections import Counter
from dataclasses import dataclass
import secrets

from nexus.models.actions import FinishAction, OperateAction, action_contract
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

from . import guide, guide_v1, laws
from .schema import FAMILY, Investigation, Logbook


def compiled(seed, theory, options, episode_id, *, briefing_version=2):
    job, law = laws.select(seed, options.tutorial)
    spec = Investigation(
        theory=theory, options=options, job=job, supplied=law if theory == 1 else None,
        briefing_version=briefing_version,
    )
    manual = guide_v1 if briefing_version == 1 else guide
    upper = 3 + len(job.services) + (8 if theory == 3 else 0)
    public, meta, truth = workshop(
        FAMILY, episode_id, spec, law, {"logbook": Logbook()}, manual.records(spec), upper
    )
    public.description = manual.BRIEF
    public.rooms["workshop"] = public.rooms["workshop"].model_copy(
        update={"label": "Facility control room"}
    )
    state = public.initial_state
    state.artifacts["logbook"].location = INVENTORY
    state.machines = {
        name: Machine(id=name, room_id="workshop", uses_remaining=uses)
        for name, uses in (("bench", laws.CASSETTES), ("transfer", 1), ("core", 1))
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
        raise ValueError("ring-memory core supports D2, T1/T3, P0, R1")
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
        raise ValueError("missing ring-memory construction seed")
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed, spec.theory, spec.options, episode.public.episode_id,
            briefing_version=spec.briefing_version,
        ),
    )


def access(phase, machine):
    if (phase == "lab" and machine in ("bench", "transfer")) or (
        phase == "core" and machine == "core"
    ):
        return
    raise ValueError(f"{machine} is unavailable in the {phase} phase")


def configure(episode, state, action):
    item = state.artifacts["logbook"]
    book = item.data()
    access(book.phase, action.machine)
    settings = action.settings
    spec = episode.public.investigation.data()
    job = spec.job
    if action.machine == "bench":
        if (
            len(settings) not in (3, 6)
            or any(p > 3 for p in settings[::3])
            or any(v not in job.lab_speeds for v in settings[1::3])
            or any(q > 1 for q in settings[2::3])
        ):
            if spec.briefing_version == 1:
                raise ValueError("use one or two [port 0..3, rack speed, polarity 0/1] triples")
            raise ValueError("use one or two triples: ring 0..3, a listed lab speed, charge setting 0 or 1")
    elif action.machine == "core":
        if (
            len(settings) != 8
            or not 1 <= settings[0] <= len(job.services)
            or any(d > 9 for d in settings[1:])
        ):
            label = "service" if spec.briefing_version == 1 else "schedule"
            raise ValueError(f"use [{label} number, three positive clock digits, four negative clock digits]")
        _, a, b, c, w, x, y, z = settings
        ticks = (100 * a + 10 * b + c, 1000 * w + 100 * x + 10 * y + z)
        if not (0 <= ticks[0] <= 400 and 401 <= ticks[1] <= 1200):
            raise ValueError("positive launch must be 0..400 and negative launch 401..1200")
        clocks = list(book.clocks)
        clocks[settings[0] - 1] = ticks
        state.artifacts["logbook"] = item.model_copy(
            update={
                "payload": book.model_copy(update={"clocks": tuple(clocks)}).model_dump(mode="json")
            }
        )
    else:
        raise ValueError("transfer takes no settings")
    state.machines[action.machine].settings = settings


def validate_probe(spec, artifact):
    raise ValueError("operate bench on the logbook to measure exit speeds")


def transform(artifact, machine, episode, instrument_settings=None):
    book = artifact.data()
    access(book.phase, machine)
    spec = episode.public.investigation.data()
    job = spec.job
    law = episode.investigation_truth.data()
    if machine == "bench":
        if instrument_settings is None:
            raise ValueError("configure bench before using a cassette")
        entry = Logbook(
            settings=instrument_settings, exit_speeds=laws.bench(law, instrument_settings)
        )
    elif machine == "transfer":
        entry = Logbook(phase="core", clocks=(None,) * len(job.services))
    else:
        if any(c is None for c in book.clocks):
            label = "service" if spec.briefing_version == 1 else "schedule"
            raise ValueError(f"set both launch clocks for every {label} before firing")
        arrivals = [
            laws.fire(s, law, clocks) for s, clocks in zip(job.services, book.clocks, strict=True)
        ]
        entry = Logbook(
            phase="fired",
            clocks=book.clocks,
            arrivals=tuple(tuple(map(str, pair)) for pair in arrivals),
            stabilized=all(
                g <= v < g + 1 for pair in arrivals for g, v in zip(laws.GATES, pair, strict=True)
            ),
        )
    return artifact.model_copy(update={"payload": entry.model_dump(mode="json")})


def submitted(state):
    book = state.artifacts["logbook"].data()
    return tuple(t for clocks in book.clocks for t in clocks) if book.phase == "fired" else None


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
    return laws.program(episode.public.investigation.data().job, episode.investigation_truth.data())


def physical_plan(episode):
    return (
        OperateAction(machine="transfer", artifact="logbook"),
        *laws.clock_actions(expected(episode)),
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
    return item.sample["settings"][1], True


@dataclass
class Tracker:
    carried: bool = True
    program: tuple | None = None

    def observe(self, record):
        action = record.action
        if action.type in ("take", "drop"):
            self.carried = action.type == "take"
        elif action.type == "operate" and action.machine == "core":
            self.program = tuple(t for pair in result_of(record)["clocks"] for t in pair)

    def attempted(self):
        return self.program if self.carried else None


def mission_tracker(public):
    return Tracker()


class Posterior:
    def __init__(self, spec):
        self.job = spec.job
        self.worlds = (spec.supplied,) if spec.supplied is not None else laws.INSTALLATIONS
        self.update_counts()

    def update_counts(self):
        self.programs = Counter(laws.program(self.job, w) for w in self.worlds)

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
            if laws.bench(w, item.sample["settings"]) == tuple(item.sample["exit_speeds"])
        )
        if not self.worlds:
            raise ValueError("measurement contradicts the available installations")
        self.update_counts()

    def exclude_target(self, candidate):
        if candidate is not None:
            self.worlds = tuple(w for w in self.worlds if laws.program(self.job, w) != candidate)
            self.update_counts()


def belief(spec):
    return Posterior(spec.data())


def public_contract(spec):
    contract = action_contract(scientific=True)
    refs = {r["type"]: r for r in contract["reference"] if r["type"] not in ("move", "probe")}
    for k in ("take", "drop"):
        refs[k]["example"]["artifact"] = "logbook"
    # Standalone command help has no selected job or speed rack yet.
    data = spec.data() if spec is not None else None
    original = data is not None and data.briefing_version == 1
    example_speed = data.job.lab_speeds[0] if data is not None else 1
    refs["configure"].update(
        description=(
            "Load bench pulses or set one service's launch clocks. See facility.txt." if original
            else "Set a lab marker's ring, speed and charge, or the two launch times for one injection schedule."
        ),
        example={
            "type": "configure",
            "machine": "bench",
            "settings": [0, example_speed, 1],
        },
    )
    refs["operate"].update(
        description=(
            "Use the carried logbook to run a cassette, transfer, or fire the core." if original
            else "Use the carried logbook with bench to run an experiment, transfer to close the lab, or core to fire."
        ),
        example={"type": "operate", "machine": "transfer", "artifact": "logbook"},
    )
    refs["finish"]["description"] = "Close the facility job with the fired logbook in hand."
    contract.update(
        reference=tuple(refs.values()),
        ontology={"family": FAMILY, "mission": guide_v1.BRIEF if original else guide.BRIEF, "calculator": "exact fractions"},
    )
    return contract

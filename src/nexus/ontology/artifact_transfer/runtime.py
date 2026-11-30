"""One-use pieces; the engine owns locality, transactionality, costs and receipts."""

import logging
from dataclasses import dataclass

from nexus.models.actions import (
    ConfigureAction,
    FinishAction,
    OperateAction,
    TakeAction,
    action_contract,
)
from nexus.models.world import INVENTORY, TerminalStatus
from nexus.ontology.inference import Measurement

from .generation import validate_episode as validate_episode
from .laws import Belief, output, winning_dial
from .schema import FAMILY, Specimen

performance_style = "mission"
requires_single_session = True


def spawn(stock, artifact_id):
    raise ValueError("the workshop holds individual pieces only")


def configure(episode, state, action):
    if action.machine != "press" or len(action.settings) != 1 or action.settings[0] not in range(5):
        raise ValueError("configure press with one dial from 0 through 4")
    state.machines["press"].settings = action.settings


def validate_probe(spec, artifact):
    if artifact.id != "seal" or not spec.data().target_preview:
        raise ValueError("this piece has no preview")


def transform(artifact, machine, episode, instrument_settings=None):
    if artifact.data().dial is not None:
        raise ValueError("this piece has already been pressed")
    if machine != "press" or not instrument_settings:
        raise ValueError("a configured press is required")
    marks = artifact.data().marks
    (dial,) = instrument_settings
    data = Specimen(
        marks=marks, dial=dial, reading=output(episode.investigation_truth.data(), marks, dial)
    )
    return artifact.model_copy(update={"payload": data.model_dump(mode="json")})


def mission_machine(spec):
    return "press"


def mission_room(spec):
    return "workshop"


def expected(episode):
    spec = episode.public.investigation.data()
    return (winning_dial(episode.investigation_truth.data(), spec.seal_marks, spec.goal),)


def submitted(state):
    dial = state.artifacts["seal"].data().dial
    return None if dial is None else (dial,)


def assess_mission(episode, state):
    seal = state.artifacts["seal"]
    eligible = seal.location == INVENTORY and submitted(state) is not None
    state.mission_accepted = (
        eligible and seal.data().reading == episode.public.investigation.data().goal
    )
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def termination_reason(spec, state, trace):
    if (
        state.terminal_status == TerminalStatus.FAILED
        and trace
        and trace[-1].action.type == "finish"
        and state.artifacts["seal"].location == INVENTORY
        and submitted(state) is not None
    ):
        return "single_shot_rejection"
    return None


def physical_plan(episode):
    return seal_plan(expected(episode))


def seal_plan(dial):
    return (
        TakeAction(artifact="seal"),
        ConfigureAction(machine="press", settings=dial),
        OperateAction(machine="press", artifact="seal"),
        FinishAction(),
    )


def belief(spec):
    data = spec.data()
    return Belief(data.seal_marks, data.goal, data.disclosed)


def measurement(record):
    action = record.action
    if action.type not in ("operate", "probe"):
        return None
    event = next(e for e in record.events if "result" in e.details)
    return Measurement(
        action.artifact, event.details["result"]["payload"], calibration=action.artifact != "seal"
    )


def measurement_features(item):
    return ("blank", "ribbed", "banded", "seal").index(item.instrument), item.calibration


@dataclass
class Tracker:
    carried: bool = False
    dial: tuple[int, ...] | None = None

    def observe(self, record):
        action = record.action
        if getattr(action, "artifact", None) == "seal":
            if action.type in ("take", "drop"):
                self.carried = action.type == "take"
            elif action.type == "operate":
                self.dial = (measurement(record).sample["dial"],)

    def attempted(self):
        return self.dial if self.carried else None


def mission_tracker(public):
    return Tracker()


def public_contract(spec):
    contract = action_contract(scientific=True)
    preview = spec is not None and spec.data().target_preview
    for row in contract["reference"]:
        if row["type"] == "configure":
            row.update(
                description="Set press to one dial from 0 through 4.",
                example={"type": "configure", "machine": "press", "settings": [0]},
            )
        elif row["type"] == "probe":
            row.update(
                description="Only an enabled preview on the carried, fresh seal returns a reading. See press.json.",
                example={"type": "probe", "machine": "press", "artifact": "seal"},
            )
        elif row["type"] == "operate":
            row.update(
                description="Press a carried, fresh piece once and read its output.",
                example={"type": "operate", "machine": "press", "artifact": "ribbed"},
            )
        elif row["type"] == "take":
            row["example"] = {"type": "take", "artifact": "blank"}
        elif row["type"] == "drop":
            row["example"] = {"type": "drop", "artifact": "blank"}
    if spec is not None and not preview:
        contract["reference"] = tuple(
            row for row in contract["reference"] if row["type"] != "probe"
        )
    contract["reference"] = tuple(row for row in contract["reference"] if row["type"] != "move")
    contract["ontology"] = {
        "family": FAMILY,
        "target_preview": None if spec is None else preview,
        "mission": "Carry the pressed seal at the required output and finish.",
    }
    return contract


def log_terminal(spec, calibration_count, no_signal_count, after_resolved_count, first_classes):
    logging.getLogger("nexus.diagnostics").info(
        "artifact_transfer_terminal calibration_readings=%s", calibration_count
    )

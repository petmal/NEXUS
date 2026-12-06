"""Single-use workshop pieces under a shared qualitative bond law."""

from dataclasses import dataclass
from functools import cache
import json
from pathlib import Path
import secrets

from nexus.models.actions import action_contract
from nexus.models.episode import PrivateEpisode
from nexus.models.world import INVENTORY, TerminalStatus
from nexus.ontology.artifact_transfer.generation import validate_compiled, workshop
from nexus.ontology.artifact_transfer.runtime import (
    log_terminal as log_terminal,
    mission_machine as mission_machine,
    mission_room as mission_room,
    performance_style as performance_style,
    requires_single_session as requires_single_session,
    seal_plan,
    spawn as spawn,
)
from nexus.ontology.inference import Measurement

from . import guide
from .laws import PEGS, PRIOR, SOCKETS, STOCK, bonds, predictions
from .schema import FAMILY, GenerationOptions, Installation, Investigation, Piece

COUPONS = tuple(f"coupon-{i}" for i in range(1, 5))
ORIGINAL_BRIEF = (
    "Commission the three-pocket seal. Set its three routing switches to the results its pockets "
    "will produce, press the carried seal, and call finish while carrying it in the workshop. "
    "Read press.json for the stock, joining rules and press controls."
)


def original_manual(spec):
    return {
        "job": "Each seal pocket holds one packet. Set one switch per pocket in the order shown: "
        "0 routes loose material, 1 routes bonded material. All three routes must match.",
        "pegs": PEGS,
        "sockets": SOCKETS,
        "matching": "Each peg type fits exactly one socket type. Each socket type fits exactly "
        "one peg type. A pair consists of a peg and its matching socket in the same "
        "pocket. Chips in different pockets never interact.",
        "rules": {
            "one-pair": "A packet bonds if it contains at least one matching pair. Extra chips may remain.",
            "all-paired": "A packet bonds if every chip in it belongs to a matching pair in that pocket.",
        },
        "record": "The workshop fired one packet containing just ash and arch. It stayed loose. "
        "The same matching and one of the two listed rules apply to every pocket of "
        "every coupon and the seal. If supplied, sockets_for_pegs lists the partner "
        "of each peg in the printed pegs order.",
        "disclosed": None if spec.disclosed is None else spec.disclosed.model_dump(),
        "coupons": dict(zip(COUPONS, spec.coupons, strict=True)),
        "seal_pockets": spec.seal,
        "controls": "Take a piece before you operate press on it. A firing permanently fixes that "
        "piece and displays one reading per pocket: 0 loose or 1 bonded. Each coupon "
        "has one pocket. The seal has three. All pieces are preloaded. The press "
        "has four firings in total, including the seal firing. Configure press with "
        "three switches, initially [0, 0, 0]. They route the seal output and never "
        "affect a bond reading. The seal records the switch settings at firing.",
        "finish": "Carry the fired seal in the workshop and call finish. A wrong routing ends "
        "the attempt when you finish with the fired seal. An ineligible finish spends a turn.",
    }


@cache
def catalogue():
    return json.loads(Path(__file__).with_name("catalogue.json").read_bytes())


def compiled(seed, theory, episode_id, manual_version=2):
    index, member = divmod(seed, len(PRIOR))
    coupons, seal = catalogue()[index % len(catalogue())]
    partners, rule = PRIOR[member]
    law = Installation(sockets_for_pegs=partners, rule=rule)
    spec = Investigation(
        manual_version=manual_version,
        theory=theory,
        coupons=tuple(STOCK[i] for i in coupons),
        seal=tuple(STOCK[i] for i in seal),
        disclosed=law if theory == 1 else None,
    )
    pieces = {
        name: Piece(pockets=(packet,)) for name, packet in zip(COUPONS, spec.coupons, strict=True)
    }
    pieces["seal"] = Piece(pockets=spec.seal)
    if manual_version == 1:
        brief = ORIGINAL_BRIEF
        records = {"facility.txt": brief, "press.json": json.dumps(original_manual(spec), sort_keys=True)}
    else:
        brief = guide.BRIEF
        records = {
            "facility.txt": guide.orientation(),
            "press.json": json.dumps(guide.manual(spec, COUPONS), indent=2),
        }
    public, meta, truth = workshop(
        FAMILY,
        episode_id,
        spec,
        law,
        pieces,
        records,
        4 if theory == 1 else 10,
    )
    public.description = brief
    press = public.initial_state.machines["press"]
    press.settings, press.uses_remaining = (0, 0, 0), 4
    return public, meta, truth


def generate_episode(
    seed, *, discovery_level, theory_level, planning_level, resource_pressure, verifier_secret,
    options=GenerationOptions(),
):
    axes = (discovery_level, theory_level, planning_level, resource_pressure)
    if any(type(n) is not int for n in (seed, *axes)) or axes not in ((2, 1, 0, 1), (2, 3, 0, 1)):
        raise ValueError("bond workshop supports D2, T1/T3, P0, R1")
    if verifier_secret == "":
        raise ValueError("verifier secret must not be empty")
    public, meta, truth = compiled(seed, theory_level, secrets.token_hex(16), options.manual_version)
    return PrivateEpisode(
        public=public,
        generation_metadata=meta,
        investigation_truth=truth,
        construction_seed=seed,
        rules={},
        machine_rules={},
        verifier_secret=verifier_secret or secrets.token_hex(32),
    )


def validate_episode(episode):
    if type(episode.construction_seed) is not int:
        raise ValueError("the bond workshop requires its construction seed")
    spec = episode.public.investigation.data()
    validate_compiled(
        episode,
        *compiled(
            episode.construction_seed,
            spec.theory,
            episode.public.episode_id,
            spec.manual_version,
        ),
    )


def configure(episode, state, action):
    if (
        action.machine != "press"
        or len(action.settings) != 3
        or any(v not in (0, 1) for v in action.settings)
    ):
        raise ValueError("configure press with three switches, each 0 or 1")
    state.machines["press"].settings = action.settings


def validate_probe(spec, artifact):
    raise ValueError("there is no preview; firing permanently fixes the piece")


def transform(artifact, machine, episode, instrument_settings=None):
    piece = artifact.data()
    if machine != "press" or piece.readings is not None:
        raise ValueError("operate press on a fresh carried piece")
    reading = predictions(episode.investigation_truth.data().law(), piece.pockets)
    result = Piece(
        pockets=piece.pockets,
        readings=reading,
        routing=instrument_settings if artifact.id == "seal" else None,
    )
    return artifact.model_copy(update={"payload": result.model_dump(mode="json")})


def expected(episode):
    return predictions(
        episode.investigation_truth.data().law(), episode.public.investigation.data().seal
    )


def submitted(state):
    return state.artifacts["seal"].data().routing


def assess_mission(episode, state):
    seal = state.artifacts["seal"]
    eligible = seal.location == INVENTORY and submitted(state) is not None
    state.mission_accepted = eligible and submitted(state) == seal.data().readings
    if eligible and not state.mission_accepted:
        state.terminal_status = TerminalStatus.FAILED


def physical_plan(episode):
    return seal_plan(expected(episode))


def measurement(record):
    if record.action.type != "operate" or record.action.artifact == "seal":
        return None
    payload = next(e.details["result"]["payload"] for e in record.events if "result" in e.details)
    return Measurement(record.action.artifact, payload, calibration=True)


def measurement_features(item):
    return COUPONS.index(item.instrument), True


@dataclass
class Tracker:
    carried: bool = False
    routing: tuple | None = None

    def observe(self, record):
        action = record.action
        if getattr(action, "artifact", None) == "seal":
            if action.type in ("take", "drop"):
                self.carried = action.type == "take"
            elif action.type == "operate":
                self.routing = next(
                    tuple(e.details["result"]["payload"]["routing"])
                    for e in record.events
                    if "result" in e.details
                )

    def attempted(self):
        return self.routing if self.carried else None


def mission_tracker(public):
    return Tracker()


class Posterior:
    def __init__(self, seal, disclosed):
        self.seal = seal
        self.laws = (disclosed.law(),) if disclosed is not None else PRIOR

    def decisions(self):
        return tuple(predictions(law, self.seal) for law in self.laws)

    def counts(self):
        return len(self.laws), len(set(self.decisions()))

    def common_decisions(self):
        ds = set(self.decisions())
        return tuple(ds) if len(ds) == 1 else ()

    def accepting_count(self, candidate):
        return self.decisions().count(candidate)

    def supports(self, candidate):
        return candidate in self.common_decisions()

    def observe(self, item):
        (packet,), (reading,) = item.sample["pockets"], item.sample["readings"]
        self.laws = tuple(law for law in self.laws if bonds(packet, law) == reading)
        if not self.laws:
            raise ValueError("coupon reading contradicts the public record")

    def exclude_target(self, candidate):
        if candidate is not None:
            self.laws = tuple(law for law in self.laws if predictions(law, self.seal) != candidate)


def belief(spec):
    spec = spec.data()
    return Posterior(spec.seal, spec.disclosed)


def public_contract(spec):
    contract = action_contract(scientific=True)
    refs = {row["type"]: row for row in contract["reference"]}
    for name in ("take", "drop"):
        refs[name]["example"]["artifact"] = "coupon-1"
    refs["configure"].update(
        description="Set the three seal routing switches, one per pocket.",
        example={"type": "configure", "machine": "press", "settings": [0, 0, 0]},
    )
    refs["operate"].update(
        description="Fire a carried, fresh piece once and see its pocket readings.",
        example={"type": "operate", "machine": "press", "artifact": "coupon-1"},
    )
    contract["reference"] = tuple(
        row for name, row in refs.items() if name not in ("move", "probe")
    )
    brief = ORIGINAL_BRIEF if spec is not None and spec.data().manual_version == 1 else guide.BRIEF
    contract["ontology"] = {"family": FAMILY, "mission": brief}
    return contract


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

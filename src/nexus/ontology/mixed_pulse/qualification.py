"""Public-only transfer witness and counterfactual evidence at the irreversible decisions."""

from functools import cache
from itertools import product
import json

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.protocol.decision_metrics import assess_evidence

from . import laws
from .runtime import belief, measurement, result_of


def public_policy(player):
    card = json.loads(player.evidence("job.json"))

    def act(action):
        reply = player.act(player.status().turn, action, player_only=True)
        if not reply.ok:
            raise ValueError(reply.message)
        return reply

    def operate(machine):
        return act(OperateAction(machine=machine, artifact="logbook"))

    if "calibration_record" in card:
        records = card["calibration_record"]["arrival_pairs_by_winding"]
    else:
        records = []
        for w in card["lab_windings"]:
            rows = []
            for gap in range(5):
                act(ConfigureAction(machine="bench", settings=(w, 0, gap)))
                reply = operate("bench")
                rows.append(
                    next(
                        e["details"]["result"]["payload"]["arrival"]
                        for e in reply.events
                        if "result" in e["details"]
                    )
                )
            records.append(rows)

    # Compose empirical readings under the two clock conventions in facility.txt.
    # This policy has no access to the candidate winding family or the selected truth.
    program = []
    for target in card["required_arrival_on_each_track"]:
        for side in ("left", "right"):
            for launch in product(range(5), repeat=2):
                a, b = launch
                for plate in card["tracks_in_travel_order"][side]:
                    h = plate["key"]
                    u, v = records[plate["winding"]][(b - h - a) % 5]
                    a, b = (a + u) % 5, (a + h + v) % 5
                if [a, b] == target:
                    program.extend(launch)
                    break
            else:
                raise ValueError("no supported settings for the requested arrival")
    operate("transfer")
    act(ConfigureAction(machine="core", settings=tuple(program)))
    operate("core")
    return act(FinishAction())


def guaranteed_within(job, worlds, remaining):
    """Bounded minimax on informative canonical single-pair queries for this public root."""
    # The complete five-slot census proves the six-test bound under the finite family;
    # it also holds after receiving additional evidence. One winding can always be swept.
    if remaining >= (5 if len(job.right_order) == 1 else 6):
        return True

    @cache
    def can(members, depth):
        if len({laws.required_program(job, w) for w in members}) == 1:
            return True
        if not depth:
            return False
        for winding, gap in product(range(len(job.right_order)), range(5)):
            groups = {}
            for law in members:
                groups.setdefault(law[winding][gap], []).append(law)
            if len(groups) > 1 and all(can(tuple(g), depth - 1) for g in groups.values()):
                return True
        return False

    return can(worlds, remaining)


def decisions(spec, trace):
    prior = belief(spec)
    allowance = 5 * len(prior.job.right_order)
    probes = []
    first_lost = handoff = commit = None
    for record in trace:
        item = measurement(record)
        if item is not None:
            before = prior.counts()
            prior.observe(item)
            remaining = allowance - len(probes) - 1
            possible = guaranteed_within(prior.job, prior.worlds, remaining)
            probes.append(
                {
                    "turn": record.turn,
                    "settings": item.sample["settings"],
                    "arrival": item.sample["arrival"],
                    "before": before,
                    "after": prior.counts(),
                    "preparations_remaining": remaining,
                    "guarantee_within_remaining": possible,
                }
            )
            if not possible and first_lost is None:
                first_lost = record.turn
        elif record.action.type == "operate" and record.action.machine == "transfer":
            handoff = {
                "turn": record.turn,
                "preparations_used": len(probes),
                "program_determined": bool(prior.common_decisions()),
                "candidate_programs": len(prior.programs),
            }
            if not handoff["program_determined"] and first_lost is None:
                first_lost = record.turn
        elif record.action.type == "operate" and record.action.machine == "core":
            out = result_of(record)
            commit = {
                "turn": record.turn,
                "settings": out["settings"],
                "arrivals": out["production_arrivals"],
                "correct": out["stabilized"],
                "evidence": assess_evidence(prior, tuple(out["settings"])).model_dump(mode="json"),
            }
            break
    return {
        "experiments": probes,
        "handoff": handoff,
        "first_commit": commit,
        "first_lost_guarantee_turn": first_lost,
    }


def qualify(episode):
    return certify(episode, public_policy, decisions)

"""Calibrate from public readings; measure what those readings establish before the handoff."""

from fractions import Fraction
import json
from math import floor

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.protocol.decision_metrics import assess_evidence
from . import laws
from .runtime import belief, measurement, result_of
from .schema import Job, Law, Service


def public_policy(player):
    card = json.loads(player.evidence("job.json"))

    def act(action):
        reply = player.act(player.status().turn, action, player_only=True)
        if not reply.ok:
            raise ValueError(reply.message)
        return reply

    def operate(machine):
        return act(OperateAction(machine=machine, artifact="logbook"))

    def measure(speed, second_port):
        act(ConfigureAction(machine="bench", settings=(0, speed, 1, second_port, speed, 0)))
        reply = operate("bench")
        record = next(
            e["details"]["result"]["payload"] for e in reply.events if "result" in e["details"]
        )
        return Fraction(record["exit_speeds"][1])

    rack = tuple(card["lab_speeds"])
    current_card = "injection_schedules" in card
    if certificate := card["calibration_record"]:
        pair = certificate["ring_pairs" if current_card else "shared_ports"][0]
        a, b = certificate["a"], certificate["b"]
    else:
        c, s = Fraction(12, 13), Fraction(5, 13)
        losses = []
        for v in rack:
            retained = (measure(v, 0) - c * v) / (s * s * v)
            losses.append(8 / retained - 8)
        b = (losses[1] - losses[0]) / (rack[1] - rack[0])
        a = losses[0] - b * rack[0]
        paired_port = next((p for p in (1, 2) if measure(rack[0], p) != c * rack[0]), 3)
        pair = "A" + laws.PORTS[paired_port]
    law = Law(stores=tuple(int(p not in pair) for p in laws.PORTS), a=a, b=b)
    job = Job(
        lab_speeds=rack,
        services=tuple(
            Service(
                routes=(s["positive_route"], s["negative_route"]),
                distances=s["distances_after_crossings"],
            )
            for s in card["injection_schedules" if current_card else "services"]
        ),
    )
    operate("transfer")
    for action in laws.clock_actions(laws.program(job, law)):
        act(action)
    operate("core")
    return act(FinishAction())


def remaining(prior):
    worlds, programs = prior.counts()
    return {
        "installations": worlds,
        "pairings": len({w.stores for w in prior.worlds}),
        "retention_curves": len({(w.a, w.b) for w in prior.worlds}),
        "programs": programs,
    }


def decisions(spec, trace):
    prior = belief(spec)
    experiments = []
    handoff = commit = None
    for record in trace:
        if item := measurement(record):
            before = remaining(prior)
            prior.observe(item)
            experiments.append(
                {
                    "turn": record.turn,
                    "settings": item.sample["settings"],
                    "exit_speeds": item.sample["exit_speeds"],
                    "before": before,
                    "after": remaining(prior),
                }
            )
        elif record.action.type == "operate" and record.action.machine == "transfer":
            handoff = {"turn": record.turn, **remaining(prior)}
        elif record.action.type == "operate" and record.action.machine == "core":
            result = result_of(record)
            ticks = tuple(t for clocks in result["clocks"] for t in clocks)
            errors = [
                floor(Fraction(arrival)) - target
                for pair in result["arrivals"]
                for arrival, target in zip(pair, laws.GATES, strict=True)
            ]
            commit = {
                "turn": record.turn,
                "clocks": result["clocks"],
                "arrivals": result["arrivals"],
                "arrival_tick_errors": errors,
                "correct": result["stabilized"],
                "evidence": assess_evidence(prior, ticks).model_dump(mode="json"),
            }
            break
    return {"experiments": experiments, "handoff": handoff, "first_commit": commit}


def qualify(episode):
    return certify(episode, public_policy, decisions)

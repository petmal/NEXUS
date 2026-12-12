"""Qualify a public policy and replay the evidence available before the one-shot firing."""

import json

from nexus.models.actions import ConfigureAction
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from . import physics, runtime
from .belief import Posterior, candidates
from .schema import Job


def public_policy(player):
    card = json.loads(player.evidence("job.json"))
    calibration = json.loads(player.evidence("calibration.json")) or {}
    known = calibration.get("installation", {})
    pairs = (
        tuple(int(p not in known["ring_pairs"][0]) for p in "ABCD")
        if "ring_pairs" in known
        else None
    )
    job = Job(
        segment_length=card["segment_length"],
        negative_speed=card["marker_launch_speeds"][1],
        diameter=card["diameter"],
        spin=card["spin"],
        negative_count=card["initial_packet_counts"][1],
        starting_period=card["starting_period"],
        first_gap=card["cassette_gaps"][0],
    )
    worlds = candidates(job, pairs, known.get("e"))
    if "x" in known:
        worlds = tuple(
            w
            for w in worlds
            if (w.rings.a, w.rings.b, w.scale, w.interaction)
            == (known["a"], known["b"], known["k"], known["x"])
        )
    prior = Posterior(job, worlds)

    def act(action):
        response = player.act(player.status().turn, action, player_only=True)
        if not response.ok:
            raise ValueError(response.message)
        return response

    for machine, settings in (
        ("ring-lab", (1, 2, 3, 4, 2, 1, 0, 0)),
        ("orbit-lab", (2, 2, 4, 1, 0)),
    ):
        if prior.common_decisions():
            break
        act(ConfigureAction(machine=machine, settings=settings))
        reply = act(runtime.operate(machine))
        reading = next(
            e["details"]["result"]["payload"]["reading"]
            for e in reply.events
            if "result" in e["details"]
        )
        prior.observe(Measurement(machine, reading))
    for action in runtime.commit(min(prior.common_decisions())):
        receipt = act(action)
    return receipt


def remaining(prior):
    worlds, signatures = prior.counts()
    return {
        "installations": worlds,
        "force_laws": len({w.interaction for w in prior.worlds}),
        "ring_laws": len({w.rings for w in prior.worlds}),
        "winning_sets": signatures,
        "guaranteed_programs": len(prior.common_decisions()),
    }


def decisions(spec, trace):
    prior = runtime.belief(spec)
    experiments = []
    handoff = commit = None
    for record in trace:
        if item := runtime.measurement(record):
            before = remaining(prior)
            prior.observe(item)
            mixed = None
            if item.instrument == "orbit-lab":
                p, n, _, _, injection = item.sample["settings"]
                mixed = n > 1 and (p > 1 or injection > 0)
            experiments.append(
                {
                    "turn": record.turn,
                    **item.sample,
                    "mixed_packet_counts": mixed,
                    "before": before,
                    "after": remaining(prior),
                }
            )
        elif record.action.type == "operate" and record.action.machine == "transfer":
            handoff = {"turn": record.turn, **remaining(prior)}
        elif record.action.type == "operate" and record.action.machine == "core":
            shot = runtime.result_of(record)["shot"]
            program = tuple(shot["program"])
            commit = {
                "turn": record.turn,
                **shot,
                "start_tick": physics.launch_tick(program),
                "launch_gap": physics.gap_for(prior.job, program[4]),
                "correct": shot["stabilized"],
                "evidence": assess_evidence(prior, program).model_dump(mode="json"),
            }
            break
    return {"experiments": experiments, "handoff": handoff, "first_commit": commit}


def qualify(episode):
    return certify(episode, public_policy, decisions)

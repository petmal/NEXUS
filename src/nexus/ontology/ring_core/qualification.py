"""Replay the two-stage mission and score decisions against the qualified family."""

import json

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from .laws import INSTALLATIONS, experiment, jobs, winning_mask
from .runtime import belief, measurement, result_of
from .schema import Installation, Job


def public_policy(player):
    """A bounded calibration witness; reads only the delivered manual and instrument responses."""
    manual = json.loads(player.evidence("instruments.json"))
    record = manual.get("installation_record")
    laws = INSTALLATIONS if not record else (
        Installation(launcher=record["launcher"], ring=record["ring"]),)

    def act(action):
        reply = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not reply.ok:
            raise ValueError(reply.message)
        return reply

    def operate(machine):
        reply = act(OperateAction(machine=machine, artifact="logbook"))
        return next(e["details"]["result"]["payload"] for e in reply.events if "result" in e["details"])

    def test(machine, settings):
        nonlocal laws
        act(ConfigureAction(machine=machine, settings=settings))
        readings = tuple(operate(machine)["readings"])
        laws = tuple(law for law in laws if experiment(law, machine, settings) == readings)
        return readings

    if not record:
        for grade in (0, 1):
            test("launcher", (grade, 0))
        (bias,) = test("single-ring", (1, 1, 0))
        test("single-ring", (2, 1, 0))
        test("single-ring", (1, 2, 0))
        for gap in (1, 4):
            test("paired-rings", (1, 1, (1 - bias) % 4, 1, 0, gap))
    (installed,) = laws
    job = Job.model_validate(operate("transfer")["job"])
    from .laws import controls, stabilized

    settings = next(s for s in controls(len(job.tiles)) if stabilized(job, installed, s))
    act(ConfigureAction(machine="core", settings=settings))
    operate("core")
    return act(FinishAction())


def decisions(spec, trace):
    prior = belief(spec)
    experiments, handoff, commit = [], None, None
    for record in trace:
        action = record.action
        if action.type != "operate":
            continue
        result = result_of(record)
        if action.machine == "core":
            commit = {"turn": record.turn, "settings": result["settings"], "correct": result["stabilized"],
                      "evidence": assess_evidence(prior, tuple(result["settings"])).model_dump(mode="json")}
            break
        if action.machine == "transfer":
            # Score preparation across all possible later jobs and on the actual job separately.
            eligible_jobs = jobs(spec.data().options.tutorial)
            ready = 0
            for job in eligible_jobs:
                overlap = winning_mask(job, prior.laws[0])
                for law in prior.laws[1:]:
                    overlap &= winning_mask(job, law)
                    if not overlap:
                        break
                ready += bool(overlap)
            handoff = {"turn": record.turn, "laws_remaining": len(prior.laws),
                       "jobs_supported": ready, "jobs_possible": len(eligible_jobs),
                       "job": result["job"]}
            prior.observe(measurement(record))
            handoff["revealed_job_supported"] = bool(prior.common_decisions())
        else:
            before = len(prior.laws)
            prior.observe(Measurement(action.machine, result, calibration=True))
            experiments.append({"turn": record.turn, "bench": action.machine,
                                "settings": result["settings"], "readings": result["readings"],
                                "before": before, "after": len(prior.laws)})
    return {"experiments": experiments, "handoff": handoff, "first_commit": commit}


def qualify(episode):
    return certify(episode, public_policy, decisions)

"""Certify a public policy and locate irreversible decisions in a replay."""

import json

from nexus.generator.qualify import QualificationReport
from nexus.models.actions import (
    ConfigureAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.ontology.certification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from .adaptive_laws import LAWS, MOUNTED_LAWS, ExperimentSearch, PressBelief
from .adaptive_runtime import belief, measurement
from .adaptive_schema import Layout, Law


def decisions(spec, trace):
    data = spec.data()
    prior = belief(spec)
    search = ExperimentSearch(data)
    blanks = 3 if data.extra_blank else 2
    prepared = {}
    blank_readings = []
    first_loss = None
    commit = None
    for record in trace:
        a = record.action
        if a.type == "operate" and a.machine in search.dies:
            had_guarantee = (not data.workshop_mode or
                             search.guaranteed(prior.laws, blanks, prepared.values()))
            prepared[a.artifact] = a.machine
            blanks -= 1
            if (
                had_guarantee and first_loss is None
                and not data.target_preview
                and not search.guaranteed(prior.laws, blanks, prepared.values())
            ):
                first_loss = {"turn": record.turn, "artifact": a.artifact, "die": a.machine}
        item = measurement(record)
        if item is None:
            continue
        if a.type == "operate" and a.artifact == "seal":
            dial = item.sample["dial"]
            commit = {
                "turn": record.turn,
                "dial": dial,
                "correct": item.sample["reading"] == data.goal,
                "evidence": assess_evidence(prior, (dial,)).model_dump(mode="json"),
            }
            if data.seal_passes is not None:
                commit["possible_dials"] = sorted({d for (d,) in prior.decisions()})
                commit["fresh_blanks"] = blanks
                commit["unread_marked_blanks"] = dict(prepared)
                commit["distinguishing_dies"] = [
                    die for die in search.dies if len(search.groups(prior.laws, [die])) > 1
                ]
            break
        die = prepared.pop(a.artifact, None)
        prior.observe(item)
        if data.blank_passes is not None and die is not None:
            blank_readings.append(
                {
                    "turn": record.turn,
                    "die": die,
                    "dial": item.sample["dial"],
                    "reading": item.sample["reading"],
                    "possible_dials": sorted({d for (d,) in prior.decisions()}),
                }
            )
    result = {"first_preparation_losing_guarantee": first_loss, "first_commit": commit}
    if data.blank_passes is not None:
        result["blank_readings"] = blank_readings
    return result


def public_policy(player):
    data = json.loads(player.evidence("press.json"))
    layout = Layout.model_validate(data["layout"])
    law = Law.model_validate(data["disclosed"]) if data["disclosed"] else None
    prior = PressBelief(
        layout,
        data["seal_marks"],
        data["goal"],
        law,
        data.get("seal_passes", 1),
        data.get("blank_passes", 1),
        MOUNTED_LAWS if "cam_mountings" in data else LAWS,
    )
    contract = player.manifest().action_contract
    preview = contract.get("apparatus", contract.get("ontology"))["target_preview"]

    def act(action):
        result = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not result.ok:
            raise ValueError(result.message)
        return result

    def measure(action):
        result = act(action)
        payload = next(
            e["details"]["result"]["payload"] for e in result.events if "result" in e["details"]
        )
        prior.observe(Measurement(action.artifact, payload))

    act(TakeAction(artifact="seal"))
    if preview:
        measure(ProbeAction(machine="press", artifact="seal"))
    search = ExperimentSearch.from_manual(data, prior) if "cam_mountings" in data else None
    depth = len(data["blanks"])
    if search:
        depth = search.minimum_blanks(prior.laws, depth)
        if depth is None:
            raise ValueError("no public policy guarantees the seal dial with three blanks")
    for index, blank in enumerate(data["blanks"][:depth]):
        if prior.common_decisions():
            break

        # Choose the public partition with the smallest largest remaining group.
        def worst_group(marks):
            outcomes = [prior.response(law, marks, 0) for law in prior.laws]
            return max(outcomes.count(v) for v in outcomes)

        die = (search.best_die(prior.laws, depth - index) if search else
               min(data["dies"], key=lambda name: worst_group(data["dies"][name])))
        act(TakeAction(artifact=blank))
        act(OperateAction(machine=die, artifact=blank))
        measure(OperateAction(machine="press", artifact=blank))
    (dial,) = prior.common_decisions()
    act(ConfigureAction(machine="press", settings=dial))
    act(OperateAction(machine="press", artifact="seal"))
    return act(FinishAction())


def qualify(episode):
    if episode.generation_metadata.investigation_certificate.get("guaranteed_within_blank_budget") is False:
        return QualificationReport(passed=False, checks={"guaranteed_within_blank_budget": False},
                                   errors=("no public policy guarantees the seal dial with three blanks",))
    return certify(episode, public_policy, decisions)

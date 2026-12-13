"""Public-policy qualification and decision-time evidence for the two-row workshop."""

import json

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, TakeAction
from nexus.ontology.certification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from .composed_laws import DIES, DriveBelief, experiments
from .composed_schema import Mechanism
from .composed_workshop import belief, measurement


def decisions(spec, trace):
    prior = belief(spec)
    data = spec.data()
    predictions = experiments(data.cam_mount, dict(zip(DIES, data.die_values, strict=True)))
    useful = [pair for pair, (a, b) in predictions.items() if a != b]
    stamps = []
    loss = None
    first_loss = None
    experiment = None
    commit = None
    for record in trace:
        action = record.action
        if getattr(action, "machine", None) in DIES:
            stamps.append(action.machine)
            if (
                len(prior.laws) > 1
                and loss is None
                and not any(pair[: len(stamps)] == tuple(stamps) for pair in useful)
            ):
                loss = {"turn": record.turn, "die": action.machine}
                first_loss = {**loss, "action": "stamp"}
        item = measurement(record)
        if item is None:
            continue
        dial = item.sample["dial"]
        if action.artifact == "seal":
            commit = {
                "turn": record.turn,
                "dial": dial,
                "correct": item.sample["reading"] == data.goal,
                "possible_dials": sorted(d[0] for d in prior.decisions()),
                "possible_orders": [law.order for law in prior.laws],
                "evidence": assess_evidence(prior, (dial,)).model_dump(mode="json"),
            }
            if len(prior.laws) > 1 and not first_loss:
                first_loss = {"turn": record.turn, "action": "press_seal"}
            break
        prior.observe(item)
        if len(prior.laws) > 1 and not first_loss:
            first_loss = {"turn": record.turn, "action": "press_blank"}
        experiment = {
            "turn": record.turn,
            "dies": list(stamps),
            "dial": dial,
            "reading": item.sample["reading"],
            "separating": tuple(stamps) in useful,
            "possible_orders": [law.order for law in prior.laws],
        }
    return {
        "first_commit": commit,
        "blank_experiment": experiment,
        "first_preparation_losing_guarantee": loss,
        "first_guarantee_loss": first_loss,
    }


def public_policy(player):
    book = json.loads(player.evidence("press.json"))
    law = Mechanism.model_validate(book["disclosed"]) if book["disclosed"] else None
    prior = DriveBelief(book["installed_cam"], book["seal_marks"], book["goal"], law)

    def act(action):
        result = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not result.ok:
            raise ValueError(result.message)
        return result

    if not law:
        blank = book["blank"]
        experiments_by_die = experiments(book["installed_cam"], book["dies"])
        pair = next(pair for pair, (a, b) in experiments_by_die.items() if a != b)
        act(TakeAction(artifact=blank))
        for die in pair:
            act(OperateAction(machine=die, artifact=blank))
        result = act(OperateAction(machine="press", artifact=blank))
        payload = next(
            e["details"]["result"]["payload"] for e in result.events if "result" in e["details"]
        )
        prior.observe(Measurement(blank, payload))
    (dial,) = prior.common_decisions()
    act(TakeAction(artifact="seal"))
    act(ConfigureAction(machine="press", settings=dial))
    act(OperateAction(machine="press", artifact="seal"))
    return act(FinishAction())


def qualify(episode):
    return certify(episode, public_policy, decisions)

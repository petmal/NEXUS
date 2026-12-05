"""Apply a public strategy and audit the evidence before each irreversible firing."""

import json

from nexus.models.actions import ConfigureAction, FinishAction, OperateAction, TakeAction
from nexus.ontology.artifact_transfer.qualification import certify
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence

from .laws import FULL, PRIOR, signature
from .policy import after, outcome_groups
from .runtime import COUPONS, Posterior, belief, measurement
from .schema import Installation


def choices(prior, available, left):
    worlds = sum(1 << PRIOR.index(law) for law in prior.laws)
    masks = tuple(available.values())
    targets = outcome_groups(tuple(map(signature, prior.seal)), FULL)
    return {name: after(worlds, masks, targets, left, mask) for name, mask in available.items()}


def public_policy(player):
    book = json.loads(player.evidence("press.json"))
    disclosed = Installation.model_validate(book["disclosed"]) if book["disclosed"] else None
    prior = Posterior(book["seal_pockets"], disclosed)
    available = {name: signature(p) for name, p in book["coupons"].items()}

    def act(action):
        reply = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not reply.ok:
            raise ValueError(reply.message)
        return reply

    left = 3
    while not prior.common_decisions() and left:
        scores = choices(prior, available, left)
        name = next(name for name, (resolved, _) in scores.items() if resolved == len(prior.laws))
        act(TakeAction(artifact=name))
        reply = act(OperateAction(machine="press", artifact=name))
        sample = next(
            e["details"]["result"]["payload"] for e in reply.events if "result" in e["details"]
        )
        prior.observe(Measurement(name, sample, calibration=True))
        del available[name]
        left -= 1
    (route,) = prior.common_decisions()
    act(TakeAction(artifact="seal"))
    act(ConfigureAction(machine="press", settings=route))
    act(OperateAction(machine="press", artifact="seal"))
    return act(FinishAction())


def decisions(spec, trace):
    data = spec.data()
    prior = belief(spec)
    available = dict(zip(COUPONS, map(signature, data.coupons), strict=True))
    coupons = []
    commit = None
    for record in trace:
        action = record.action
        if action.type != "operate":
            continue
        if action.artifact == "seal":
            result = next(
                e.details["result"]["payload"] for e in record.events if "result" in e.details
            )
            route = tuple(result["routing"])
            commit = {
                "turn": record.turn,
                "routing": route,
                "correct": route == tuple(result["readings"]),
                "rule_forms_remaining": sorted({r for _, r in prior.laws}),
                "matchings_remaining": len({p for p, _ in prior.laws}),
                "evidence": assess_evidence(prior, route).model_dump(mode="json"),
            }
            break
        item = measurement(record)
        left = 3 - len(coupons)
        # Spending the seal's fourth firing prevents victory even if the law was known.
        safe = left > 0 and choices(prior, available, left)[action.artifact][0] == len(prior.laws)
        before = prior.counts()
        prior.observe(item)
        del available[action.artifact]
        coupons.append(
            {
                "coupon": action.artifact,
                "turn": record.turn,
                "safe": safe,
                "reading": item.sample["readings"][0],
                "before": before,
                "after": prior.counts(),
            }
        )
    return {"first_commit": commit, "coupons": coupons}


def qualify(episode):
    return certify(episode, public_policy, decisions)

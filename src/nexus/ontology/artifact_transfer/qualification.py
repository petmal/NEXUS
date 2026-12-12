"""Play a guaranteed policy using only delivered records and action responses."""

import json

from nexus.engine.replay import replay
from nexus.generator.qualify import QualificationReport
from nexus.models.actions import (
    ConfigureAction,
    FinishAction,
    OperateAction,
    ProbeAction,
    TakeAction,
)
from nexus.models.episode import PrivateEpisode
from nexus.ontology.inference import Measurement
from nexus.protocol.decision_metrics import assess_evidence
from nexus.protocol.session import Session
from nexus.verification.receipt import victory_receipt

from .laws import Belief
from .runtime import belief, measurement
from .schema import Law


def first_commit(spec, trace):
    prior = belief(spec)
    for record in trace:
        item = measurement(record)
        if item is None:
            continue
        if record.action.type == "operate" and record.action.artifact == "seal":
            evidence = assess_evidence(prior, (item.sample["dial"],))
            return {
                "turn": record.turn,
                "dial": item.sample["dial"],
                "correct": item.sample["reading"] == spec.data().goal,
                "evidence": evidence.model_dump(mode="json"),
            }
        prior.observe(item)
    return None


def public_policy(player):
    manifest = player.manifest()
    files = {name: player.evidence(name) for name in manifest.evidence_files}
    data = json.loads(files["press.json"])
    disclosed = Law.model_validate(data["disclosed"]) if data["disclosed"] is not None else None
    prior = Belief(data["seal_marks"], data["goal"], disclosed)
    apparatus = manifest.action_contract
    preview = apparatus.get("apparatus", apparatus.get("ontology"))["target_preview"]

    def act(action):
        result = player.act(expected_turn=player.status().turn, action=action, player_only=True)
        if not result.ok:
            raise ValueError(result.message)
        return result

    act(TakeAction(artifact="seal"))
    for name in ("seal",) if preview else data["samples"]:
        if prior.common_decisions():
            break
        if preview:
            result = act(ProbeAction(machine="press", artifact="seal"))
        else:
            act(TakeAction(artifact=name))
            result = act(OperateAction(machine="press", artifact=name))
        payload = next(
            e["details"]["result"]["payload"] for e in result.events if "result" in e["details"]
        )
        prior.observe(Measurement(name, payload))
    (decision,) = prior.common_decisions()
    act(ConfigureAction(machine="press", settings=decision))
    act(OperateAction(machine="press", artifact="seal"))
    return act(FinishAction())


def qualify(episode):
    return certify(
        episode, public_policy, lambda spec, trace: {"first_commit": first_commit(spec, trace)}
    )


def certify(episode, policy, audit, *, decision_check="supported_first_press"):
    episode = PrivateEpisode.model_validate_json(episode.model_dump_json())
    session = Session(episode)
    result = policy(session)
    decisions = audit(episode.public.investigation, session.trace)
    commit = decisions["first_commit"]
    checks = {
        decision_check: commit is not None
        and commit["correct"]
        and commit["evidence"]["classification"] == "guaranteed",
        "receipt": result.victory_code == victory_receipt(episode),
        "within_bound": result.current_turn
        <= episode.generation_metadata.guaranteed_policy_action_count,
        "replay": replay(episode, session.trace) == session.state,
    }
    if "first_preparation_losing_guarantee" in decisions:
        checks["preparations_preserve_guarantee"] = (
            decisions["first_preparation_losing_guarantee"] is None
        )
    return QualificationReport(
        passed=all(checks.values()),
        checks=checks,
        errors=tuple(k for k, ok in checks.items() if not ok),
        metrics={"actions": result.current_turn},
    )

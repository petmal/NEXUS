"""Replay checks shared by experiments with one irreversible submission."""

from nexus.engine.replay import replay
from nexus.generator.qualify import QualificationReport
from nexus.models.episode import PrivateEpisode
from nexus.protocol.session import Session
from nexus.verification.receipt import victory_receipt


def certify(episode, policy, audit, *, decision_check="supported_first_press"):
    """Check the public policy's decision, receipt, action bound and complete replay.

    The default check name is part of historical qualification reports.
    """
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
    if "shots" in decisions:
        checks["all_firings_supported"] = all(
            shot["correct"] and shot["evidence"]["classification"] == "guaranteed"
            for shot in decisions["shots"]
        )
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

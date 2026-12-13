"""Common logbook runtime and the original single-room laboratory layout."""

import logging

from pydantic import BaseModel

from nexus.models.domain import DomainArtifact, DomainInvestigation
from nexus.models.episode import PublicEpisode
from nexus.models.goals import GoalKind, GoalPredicate
from nexus.models.world import INVENTORY, Machine, Resources, Room, WorldState
from nexus.ontology.experiments import CompiledExperiment, compile_experiment

performance_style = "mission"
requires_single_session = True


def spawn(stock, artifact_id):
    raise ValueError("laboratories have no specimen stock")


def log_terminal(spec, calibration_count, no_signal_count, after_resolved_count, first_classes):
    logging.getLogger("nexus.diagnostics").info(
        "laboratory_terminal family=%s calibration_readings=%s", spec.ontology, calibration_count
    )


def control_room(
    family: str,
    episode_id: str,
    spec: BaseModel,
    law: BaseModel,
    *,
    description: str,
    evidence: dict[str, str],
    machines: dict[str, Machine],
    logbook: BaseModel,
    upper: int,
    budget: int = 24,
    label: str = "Facility control room",
) -> CompiledExperiment:
    # "workshop" is part of the published room and action records for these games.
    public = PublicEpisode(
        episode_id=episode_id,
        description=description,
        rooms={"workshop": Room(id="workshop", label=label)},
        edges=(),
        phase_modulus=1,
        goal=GoalPredicate(kind=GoalKind.MISSION_ACCEPTED),
        initial_state=WorldState(
            agent_room="workshop",
            artifacts={
                "logbook": DomainArtifact(
                    ontology=family, id="logbook", location=INVENTORY,
                    payload=logbook.model_dump(mode="json"),
                )
            },
            machines=machines,
            resources=Resources(actions_remaining=budget),
        ),
        investigation=DomainInvestigation(ontology=family, payload=spec.model_dump(mode="json")),
        evidence_files=evidence,
    )
    return compile_experiment(public, law, upper=upper, tool_limit=96)

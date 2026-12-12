from __future__ import annotations

from nexus.ontology.catalog import runtime_for
from nexus.models.episode import PublicEpisode
from nexus.models.observation import Observation, VisibleItem, VisibleStock
from nexus.models.domain import DomainArtifact, DomainStock
from nexus.models.world import INVENTORY, WorldState
from nexus.presentation import CONSOLE_VERSIONS, room_label


def _neighbors(episode: PublicEpisode, room_id: str) -> tuple[str, ...]:
    result: set[str] = set()
    for left, right in episode.edges:
        if left == room_id:
            result.add(right)
        elif right == room_id:
            result.add(left)
    return tuple(sorted(result))


def observation(episode: PublicEpisode, state: WorldState) -> Observation:
    room_id = state.agent_room
    def visible(item):
        if episode.presentation_version in CONSOLE_VERSIONS and isinstance(item, (DomainArtifact, DomainStock)):
            model = VisibleStock if isinstance(item, DomainStock) else VisibleItem
            values = item.model_dump(exclude={"ontology", "version"})
            from nexus.presentation.console import REGISTER_WORLDS, project_artifact
            project_artifact(episode, values)
            if isinstance(item, DomainArtifact) and item.ontology in REGISTER_WORLDS:
                values["reading_label"] = "Seal display (x0; 5 signals collapse)"
            return model.model_validate(values)
        return item.model_copy(deep=True)

    visible_artifacts = tuple(
        sorted(
            (visible(a) for a in state.artifacts.values() if a.location == room_id),
            key=lambda a: a.id,
        )
    )
    carried = tuple(
        sorted(
            (visible(a) for a in state.artifacts.values() if a.location == INVENTORY),
            key=lambda a: a.id,
        )
    )
    machines = tuple(
        sorted(
            (m.model_copy(deep=True) for m in state.machines.values() if m.room_id == room_id),
            key=lambda m: m.id,
        )
    )
    include_static_context = episode.protocol_version == "nexus-0.1"
    return Observation(
        episode_id=episode.episode_id,
        turn=state.turn,
        room=room_id,
        room_label=room_label(episode, room_id),
        exits=_neighbors(episode, room_id),
        phase=state.phase,
        actions_remaining=state.resources.actions_remaining,
        visible_artifacts=visible_artifacts,
        carried_artifacts=carried,
        visible_machines=machines,
        terminal_status=state.terminal_status,
        visible_stocks=tuple(visible(s) for s in state.stocks.values() if s.location == room_id),
        controller_settings=(state.controller_settings if episode.investigation is not None
                             and room_id == runtime_for(episode.investigation).mission_room(episode.investigation) else None),
        goal=episode.goal.model_dump(mode="json") if include_static_context else None,
        evidence_files=(
            tuple(sorted(episode.evidence_files)) if include_static_context else None
        ),
    )

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nexus.models.domain import DomainArtifact, DomainStock, DomainInvestigation, DomainTruth
from nexus.models.actions import action_contract
from nexus.models.goals import GoalPredicate
from nexus.models.rules import Effect
from nexus.models.world import Room, WorldState
from nexus.presentation import CONSOLE_VERSIONS, DEVICE_VERSIONS, ROLE_VERSIONS, PresentationVersion
from nexus.models.investigation import InvestigationSpec, InvestigationTruth
from nexus.models.network import NetworkSample, NetworkSpec, NetworkStock, NetworkTruth


class PublicEpisode(BaseModel):
    """Non-secret compiled episode data used by the trusted runner.

    This model intentionally contains canonical initial state and is therefore
    not the player-facing manifest. Use PlayerManifest for data safe to hand to
    an evaluated agent.
    """

    model_config = ConfigDict(extra="forbid")

    protocol_version: str = "nexus-0.2"
    episode_id: str
    presentation_version: PresentationVersion | None = Field(default=None, exclude_if=lambda v: v is None)
    description: str
    rooms: dict[str, Room]
    edges: tuple[tuple[str, str], ...]
    directed_edges: tuple[tuple[str, str], ...] = Field(default=(), exclude_if=lambda v: not v)
    local_configuration: bool = Field(default=False, strict=True, exclude_if=lambda v: not v)
    phase_modulus: int = Field(default=4, ge=1)
    initial_state: WorldState
    goal: GoalPredicate
    evidence_files: dict[str, str] = Field(default_factory=dict)
    evidence_rooms: dict[str, tuple[str, ...]] = Field(default_factory=dict, exclude_if=lambda v: not v)
    investigation: InvestigationSpec | NetworkSpec | DomainInvestigation | None = Field(default=None, exclude_if=lambda v: v is None)

    def exits(self, room: str) -> tuple[str, ...]:
        """Outgoing destinations shared by movement, maps and path search."""
        adjacent = {b if room == a else a for a, b in self.edges if room in (a, b)}
        adjacent.update(b for a, b in self.directed_edges if room == a)
        return tuple(sorted(adjacent))

    def evidence_in(self, room: str) -> dict[str, str]:
        """Unscoped records are global. A scoped record requires a listed room."""
        return {
            name: content for name, content in self.evidence_files.items()
            if self.has_evidence(name, room)
        }

    def has_evidence(self, name: str, room: str) -> bool:
        return name in self.evidence_files and (
            name not in self.evidence_rooms or room in self.evidence_rooms[name]
        )

    @model_validator(mode="after")
    def validate_world(self) -> "PublicEpisode":
        for filename in self.evidence_files:
            # Attachments are flat files, not paths or URL fragments. Validate
            # compiled input before any filesystem write or evidence endpoint.
            if (
                not filename or filename in (".", "..")
                or any(c in filename for c in ("/", "\\", "\x00", ":"))
                or any(ord(c) < 32 for c in filename)
            ):
                raise ValueError("evidence filenames must be safe, nonempty basenames")
        if self.initial_state.agent_room not in self.rooms:
            raise ValueError("agent starts in unknown room")
        for name, locations in self.evidence_rooms.items():
            if name not in self.evidence_files or not locations or set(locations) - self.rooms.keys():
                raise ValueError(f"invalid evidence rooms for {name!r}")
        for left, right in (*self.edges, *self.directed_edges):
            if left not in self.rooms or right not in self.rooms or left == right:
                raise ValueError(f"invalid edge {(left, right)!r}")
        if self.directed_edges:
            pairs = {frozenset(edge) for edge in self.edges}
            for edge in self.directed_edges:
                if frozenset(edge) in pairs:
                    raise ValueError(f"duplicate or conflicting directed edge {edge!r}")
                pairs.add(frozenset(edge))
        room_ids = set(self.rooms)
        for artifact in self.initial_state.artifacts.values():
            if artifact.location != "@inventory" and artifact.location not in room_ids:
                raise ValueError(f"artifact {artifact.id} has unknown location")
        for machine in self.initial_state.machines.values():
            if machine.room_id not in room_ids:
                raise ValueError(f"machine {machine.id} has unknown room")
        if isinstance(self.investigation, DomainInvestigation):
            for item in (*self.initial_state.artifacts.values(), *self.initial_state.stocks.values()):
                if not isinstance(item, (DomainArtifact, DomainStock)) or item.ontology != self.investigation.ontology:
                    raise ValueError("domain entity and investigation must match")
        else:
            if any(isinstance(item, (DomainArtifact, DomainStock)) for item in
                   (*self.initial_state.artifacts.values(), *self.initial_state.stocks.values())):
                raise ValueError("domain entities require their domain investigation")
            network = isinstance(self.investigation, NetworkSpec)
            if self.investigation is None and (
                self.initial_state.stocks
                or any(isinstance(item, DomainArtifact) or item.sample is not None for item in self.initial_state.artifacts.values())
            ):
                raise ValueError("scientific specimens require an investigation specification")
            if any(isinstance(stock, NetworkStock) != network
                   for stock in self.initial_state.stocks.values()):
                raise ValueError("specimen stock and investigation families must match")
            if any(isinstance(item.sample, NetworkSample) != network
                   for item in self.initial_state.artifacts.values() if item.sample is not None):
                raise ValueError("specimen sample and investigation families must match")
        for key, stock in self.initial_state.stocks.items():
            if key != stock.id or stock.location not in room_ids or key in self.initial_state.artifacts:
                raise ValueError("invalid specimen stock")
        return self


class PlayerManifest(BaseModel):
    """Player-safe episode metadata. Contains no canonical world state or latent rules."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    protocol_version: str
    episode_id: str
    presentation_version: PresentationVersion | None = Field(default=None, exclude_if=lambda v: v is None)
    description: str
    goal: GoalPredicate
    evidence_files: tuple[str, ...] = ()
    action_contract: dict = Field(default_factory=dict)

    @classmethod
    def from_episode(cls, episode: PublicEpisode) -> "PlayerManifest":
        from nexus.ontology.catalog import runtime_for
        from nexus.presentation import description

        controls = (runtime_for(episode.investigation).public_contract(episode.investigation)
                    if episode.investigation is not None else action_contract())
        if episode.presentation_version in CONSOLE_VERSIONS:
            from nexus.presentation.console import contract
            controls = contract(controls)
        if episode.presentation_version in DEVICE_VERSIONS:
            from nexus.presentation.devices import public_catalog
            if episode.presentation_version in ROLE_VERSIONS:
                from nexus.presentation.laboratory_v6 import public_catalog
            devices = public_catalog(getattr(episode.investigation, "ontology", None))
            if devices:
                controls["apparatus"]["devices"] = devices
        return cls(
            protocol_version=episode.protocol_version,
            episode_id=episode.episode_id,
            presentation_version=episode.presentation_version,
            description=description(episode),
            goal=episode.goal,
            evidence_files=tuple(sorted(episode.evidence_in(episode.initial_state.agent_room))),
            action_contract=controls,
        )


class GenerationMetadata(BaseModel):
    """Trusted operator metadata produced and mechanically checked during generation."""

    model_config = ConfigDict(extra="forbid")

    # generation_attempt is retained for compatibility and mirrors scenario_family_attempt.
    generation_attempt: int = 0
    scenario_family_id: str = ""
    scenario_family_attempt: int = 0
    topology_attempt: int = 0

    theory_level: int = Field(default=0, ge=0, le=3)
    discovery_level: int = 0
    planning_level: int = 1
    resource_pressure: int = 0
    planning_dependency_artifact_id: str | None = None
    planning_dependency_action_cost: int = 0
    machine_count: int = 1
    room_count: int = 0
    graph_diameter: int = 0

    candidate_rules_before_evidence: int = 0
    candidate_rules_after_evidence: int = 0
    evidence_candidate_counts: dict[str, int] = Field(default_factory=dict)
    evidence_rows: int = 0
    evidence_rows_by_machine: dict[str, int] = Field(default_factory=dict)
    mission_relevant_prediction_counts: dict[str, int] = Field(default_factory=dict)
    direct_target_example: bool = False
    required_probe_count: int = 0
    viable_causal_hypotheses: int = 0

    transformation_phases: dict[str, int] = Field(default_factory=dict)
    requires_both_machines: bool = False
    reverse_order_reaches_goal: bool = False

    epistemic_artifact_id: str | None = None
    distractor_artifact_id: str | None = None
    epistemic_machine_id: str | None = None
    distractor_machine_id: str | None = None
    epistemic_probe_outcomes: int = 0
    distractor_probe_outcomes: int = 0
    epistemic_probe_action_cost: int = 0
    distractor_probe_action_cost: int = 0
    constructed_probe_outcomes: int = 0
    direct_probe_action_cost: int = 0
    constructor_action_cost: int = 0
    distractor_action_cost: int = 0

    estimated_reference_actions: int = 0
    optimal_action_count: int = 0
    guaranteed_policy_action_count: int = 0
    guaranteed_policy_witness: dict[str, object] = Field(default_factory=dict)
    action_budget: int = 0
    exploration_allowance: int = 0
    resource_allowance: int = 0
    budget_profile: Literal["standard", "diagnostic-plus6"] = Field(
        default="standard", exclude_if=lambda v: v == "standard"
    )
    recommended_tool_call_limit: int = 0

    rule_ast_nodes: int = 0
    rule_ast_depth: int = 0
    rule_ast_nodes_by_machine: dict[str, int] = Field(default_factory=dict)
    rule_ast_depth_by_machine: dict[str, int] = Field(default_factory=dict)

    solver_visited_states: int = 0
    solver_max_frontier_size: int = 0
    investigation_certificate: dict[str, object] | None = Field(default=None, exclude_if=lambda v: v is None)


class PrivateEpisode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    public: PublicEpisode
    rules: dict[str, Effect]
    machine_rules: dict[str, str]
    verifier_secret: str
    construction_seed: int | None = None
    reference_plan: tuple[dict, ...] = ()
    generation_metadata: GenerationMetadata = Field(default_factory=GenerationMetadata)
    investigation_truth: InvestigationTruth | NetworkTruth | DomainTruth | None = Field(default=None, exclude_if=lambda v: v is None)

    @model_validator(mode="after")
    def validate_private_links(self) -> "PrivateEpisode":
        from nexus.ontology.catalog import definition_for

        if self.generation_metadata.budget_profile != "standard" and (
            not isinstance(self.public.investigation, DomainInvestigation)
            or not definition_for(self.public.investigation).diagnostic_budget
        ):
            raise ValueError("diagnostic budget profile is unsupported by this family")
        if (self.public.investigation is None) != (self.investigation_truth is None):
            raise ValueError("scientific apparatus requires private truth and public specification")
        if isinstance(self.public.investigation, DomainInvestigation):
            if not isinstance(self.investigation_truth, DomainTruth) or self.investigation_truth.ontology != self.public.investigation.ontology:
                raise ValueError("domain specification and truth must match")
            from nexus.ontology.catalog import runtime_for
            runtime_for(self.public.investigation).validate_episode(self)
        elif isinstance(self.investigation_truth, DomainTruth):
            raise ValueError("domain truth requires domain specification")
        if isinstance(self.public.investigation, NetworkSpec) != isinstance(self.investigation_truth, NetworkTruth):
            raise ValueError("scientific specification and truth families must match")
        if isinstance(self.public.investigation, NetworkSpec) and (
            (self.public.investigation.version == "resonant-network-v1")
            != (self.investigation_truth.resonance is not None)
        ):
            raise ValueError("resonance specification and truth must match")
        for machine_id, rule_id in self.machine_rules.items():
            if machine_id not in self.public.initial_state.machines:
                raise ValueError(f"machine rule references unknown machine {machine_id}")
            if rule_id not in self.rules:
                raise ValueError(f"machine {machine_id} references unknown rule {rule_id}")
        return self

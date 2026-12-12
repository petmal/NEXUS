"""Small structural contracts for trusted ontology implementations.

An adapter is stateless. Only configure/assess_mission may mutate the engine's
private working copy, as may the optional apply_handoff(state, machine, transformed)
when a successful operation opens another station. No adapter owns turns, resource consumption or receipts.
Public projections accept no private episode. Inference sees observations, never
selected truth. New domains keep payload validation in data-only schema modules.

validate_probe(public_spec, artifact) optionally rejects a preview before transformation;
it must use only public eligibility and leave both arguments unchanged.

Optional capabilities (queried structurally): mission_tracker(public) follows
committed physical state for terminal inference; requires_single_session=True
rejects reset-capable HTTP serving for bounded-attempt profiles. Neither changes
the engine action protocol or requires family-name branches.

decision_witness(posterior, attempted, earlier_trace) optionally supplies a typed
public-evidence witness for private operator reports. It receives no hidden truth
and must explain compatible/contradicted decisions before finish feedback.

checker_available(spec) and check_construction(spec, observations, build) expose an
explicit optional public-evidence assistance condition. They receive no private
episode or selected truth. termination_reason(spec, state, trace) optionally names
a family-defined terminal policy without altering canonical engine actions.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from nexus.ontology.inference import Belief, Measurement

if TYPE_CHECKING:
    from nexus.models.actions import Action, ConfigureAction
    from nexus.models.domain import DomainArtifact, DomainInvestigation, DomainStock
    from nexus.models.episode import PrivateEpisode
    from nexus.models.events import TraceRecord
    from nexus.models.investigation import InvestigationSpec, SpecimenStock
    from nexus.models.network import NetworkSpec, NetworkStock
    from nexus.models.world import Artifact, WorldState

    type ScientificSpec = InvestigationSpec | NetworkSpec | DomainInvestigation
    type ScientificArtifact = Artifact | DomainArtifact
    type ScientificStock = SpecimenStock | NetworkStock | DomainStock


class ScientificRuntime(Protocol):
    performance_style: str

    def validate_episode(self, episode: PrivateEpisode) -> None: ...

    def spawn(self, stock: ScientificStock, artifact_id: str) -> ScientificArtifact: ...
    def transform(
        self,
        artifact: ScientificArtifact,
        machine: str,
        episode: PrivateEpisode,
        instrument_settings: tuple[int, ...] | None = None,
    ) -> ScientificArtifact: ...
    def configure(
        self, episode: PrivateEpisode, state: WorldState, action: ConfigureAction
    ) -> None: ...
    def assess_mission(self, episode: PrivateEpisode, state: WorldState) -> None: ...
    def public_contract(self, spec: ScientificSpec) -> dict: ...
    def mission_room(self, spec: ScientificSpec) -> str: ...
    def mission_machine(self, spec: ScientificSpec) -> str: ...
    def expected(self, episode: PrivateEpisode) -> tuple[int, ...]: ...
    def submitted(self, state: WorldState) -> tuple[int, ...] | None: ...
    def physical_plan(self, episode: PrivateEpisode) -> tuple[Action, ...]: ...
    def belief(self, spec: ScientificSpec) -> Belief: ...
    def measurement(self, record: TraceRecord) -> Measurement | None: ...
    def log_terminal(
        self,
        spec: ScientificSpec,
        calibration_count: int,
        no_signal_count: int,
        after_resolved_count: int,
        first_classes: int | None,
    ) -> None: ...

"""Compilation and replay invariants for bounded, single-session experiments."""

import secrets
from typing import NamedTuple

from pydantic import BaseModel

from nexus.models.domain import DomainInvestigation, DomainTruth
from nexus.models.episode import GenerationMetadata, PrivateEpisode, PublicEpisode


class CompiledExperiment(NamedTuple):
    public: PublicEpisode
    metadata: GenerationMetadata
    truth: DomainTruth

    def as_episode(self, seed: int, verifier_secret: str | None) -> PrivateEpisode:
        if verifier_secret == "":
            raise ValueError("verifier secret must not be empty")
        return PrivateEpisode(
            public=self.public,
            generation_metadata=self.metadata,
            investigation_truth=self.truth,
            construction_seed=seed,
            rules={},
            machine_rules={},
            verifier_secret=verifier_secret or secrets.token_hex(32),
        )

    def validate(self, episode: PrivateEpisode) -> None:
        # Presentation is selected independently of the world and construction seed.
        expected = self.public.model_copy(
            update={"presentation_version": episode.public.presentation_version}
        )
        if (
            episode.public != expected
            or episode.generation_metadata != self.metadata
            or episode.investigation_truth != self.truth
            or episode.rules
            or episode.machine_rules
            or episode.reference_plan
        ):
            raise ValueError(f"{self.truth.ontology} world differs from its compiled contract")


def compile_experiment(
    public: PublicEpisode,
    law: BaseModel,
    *,
    upper: int | None,
    tool_limit: int,
    pressure: int = 1,
    graph_diameter: int = 0,
    certificate: dict | None = None,
) -> CompiledExperiment:
    """Derive the run contract from the final, validated starting state."""
    investigation = public.investigation
    budget = public.initial_state.resources.actions_remaining
    if not isinstance(investigation, DomainInvestigation) or budget is None:
        raise ValueError("an experiment requires a domain investigation and an action budget")
    spec = investigation.data()
    family = investigation.ontology
    metadata = GenerationMetadata(
        scenario_family_id=family,
        theory_level=spec.theory,
        discovery_level=spec.discovery,
        planning_level=0,
        resource_pressure=pressure,
        room_count=len(public.rooms),
        graph_diameter=graph_diameter,
        machine_count=len(public.initial_state.machines),
        action_budget=budget,
        guaranteed_policy_action_count=upper or 0,
        resource_allowance=budget - upper if upper is not None else 0,
        recommended_tool_call_limit=tool_limit,
        investigation_certificate={
            "family": family,
            "experimental": True,
            "calibrated_axes": False,
            **({"reference_action_upper": upper} if upper is not None else {}),
            **(certificate or {}),
            "action_budget": budget,
        },
    )
    truth = DomainTruth(ontology=family, payload=law.model_dump(mode="json"))
    return CompiledExperiment(public, metadata, truth)

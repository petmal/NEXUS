"""Versioned player records, installed responses and persistent measurement state."""

from typing import Literal
from pydantic import Field

from nexus.ontology.artifact_transfer.schema import Payload
from .physics import Job, MultiChargeJob, MultiChargeLayout

FAMILY = "three-lab-passage-v1"
CoreJob = MultiChargeJob | MultiChargeLayout | Job


class Installation(Payload):
    exchange: Literal[0, 1]
    retention: Literal[0, 1]
    orbit: Literal[0, 1]
    capture: Literal[0, 1]
    sealed_job: CoreJob | None = Field(default=None, exclude_if=lambda v: v is None)

    def values(self):
        return self.exchange, self.retention, self.orbit, self.capture


class Options(Payload):
    briefing_version: Literal[1, 2, 3, 4, 5, 6, 7] = 7


class Investigation(Payload):
    experimental: Literal[True] = True
    briefing_version: Literal[1, 2, 3, 4, 5, 6, 7] = 1
    # Set only on the player projection after the one-way transfer.
    console_phase: Literal["labs", "core", "fired"] = Field(default="labs", exclude_if=lambda v: v == "labs")
    discovery: Literal[1, 2] = 2
    theory: Literal[1, 2, 3]
    job: CoreJob | None
    disclosed: Installation | None


class Reading(Payload):
    instrument: str
    settings: tuple[int, ...]
    preparation: tuple[int, ...] = ()
    elapsed_ticks: str | None


class Shot(Payload):
    launch_ticks: tuple[int, int]
    positive_arrival: str
    negative_arrival: str
    positive_captured: bool
    negative_captured: bool | None
    negative_passage: int | None


class Logbook(Payload):
    phase: Literal["labs", "core", "fired"] = "labs"
    priming_shot: tuple[int, ...] = ()
    readings: tuple[Reading, ...] = ()
    shot: Shot | None = None
    core_job: CoreJob | None = Field(default=None, exclude_if=lambda v: v is None)


SCHEMAS = {"truth": Installation, "investigation": Investigation, "artifact": Logbook}

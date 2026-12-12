"""Versioned player records, installed responses and persistent measurement state."""

from typing import Literal

from nexus.ontology.artifact_transfer.schema import Payload
from .physics import Job

FAMILY = "three-lab-passage-v1"


class Installation(Payload):
    exchange: Literal[0, 1]
    retention: Literal[0, 1]
    orbit: Literal[0, 1]
    capture: Literal[0, 1]

    def values(self):
        return self.exchange, self.retention, self.orbit, self.capture


class Investigation(Payload):
    experimental: Literal[True] = True
    briefing_version: Literal[1] = 1
    discovery: Literal[2] = 2
    theory: Literal[1, 3]
    job: Job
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


SCHEMAS = {"truth": Installation, "investigation": Investigation, "artifact": Logbook}

from typing import Literal

from pydantic import StrictBool

from nexus.ontology.artifact_transfer.schema import Payload
from nexus.ontology.ring_memory.schema import Law as RingLaw

FAMILY = "coupled-cassette-core-v1"
CONDITIONS = ("easy", "medium", "hard")


class Job(Payload):
    segment_length: int
    negative_speed: int
    diameter: int
    spin: int
    negative_count: int
    starting_period: int
    first_gap: int


class Installation(Payload):
    rings: RingLaw
    exponent: int
    scale: int
    interaction: Literal[0, 1]


class Options(Payload):
    tutorial: StrictBool = False


class Investigation(Payload):
    theory: Literal[1, 2, 3]
    briefing_version: Literal[1] = 1
    discovery: Literal[2] = 2
    experimental: Literal[True] = True
    options: Options
    job: Job
    known_pairs: tuple[int, ...] | None
    known_exponent: int | None
    supplied: Installation | None


class Reading(Payload):
    instrument: Literal["ring-lab", "orbit-lab"]
    settings: tuple[int, ...]
    preparation: tuple[int, ...] = ()
    elapsed: str | None


class Shot(Payload):
    program: tuple[int, ...]
    arrivals: tuple[str | None, str | None]
    positive_captured: bool
    negative_captured: bool | None
    stabilized: bool


class Logbook(Payload):
    phase: Literal["labs", "core", "fired"] = "labs"
    priming_shot: tuple[int, ...] = ()
    reading: Reading | None = None
    shot: Shot | None = None


SCHEMAS = {"truth": Installation, "investigation": Investigation, "artifact": Logbook}

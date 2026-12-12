from typing import Literal
from pydantic import Field, StrictBool
from nexus.ontology.artifact_transfer.schema import Payload

FAMILY = "ring-memory-core-v1"
Pair = tuple[int, int]


class Service(Payload):
    routes: tuple[str, str]
    distances: Pair


class Job(Payload):
    lab_speeds: Pair
    services: tuple[Service, ...]


class Law(Payload):
    stores: tuple[int, int, int, int]
    a: int
    b: int


class Options(Payload):
    tutorial: StrictBool = False


class Investigation(Payload):
    briefing_version: Literal[1, 2] = Field(default=1, exclude_if=lambda v: v == 1)
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    experimental: Literal[True] = True
    options: Options
    job: Job
    supplied: Law | None


class Logbook(Payload):
    phase: Literal["lab", "core", "fired"] = "lab"
    settings: tuple[int, ...] = ()
    exit_speeds: tuple[str, ...] = ()
    clocks: tuple[Pair | None, ...] = ()
    arrivals: tuple[tuple[str, str], ...] = ()
    stabilized: bool | None = None


SCHEMAS = {"truth": Law, "investigation": Investigation, "artifact": Logbook}

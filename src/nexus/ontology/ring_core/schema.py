"""Wire types for the installation, its public job card and its reusable logbook."""

from typing import Literal

from nexus.ontology.artifact_transfer.schema import Payload

FAMILY = "ring-core-v1"
Timing = Literal["first", "later"]


class Job(Payload):
    grade: int
    tiles: tuple[int, ...]
    diameters: tuple[int, ...]


class Installation(Payload):
    launcher: tuple[int, int]
    ring: tuple[int, int, int, int, int]


class Truth(Payload):
    installed: Installation
    job: Job


class Options(Payload):
    timing: Timing = "first"
    tutorial: bool = False


class Investigation(Payload):
    experimental: Literal[True] = True
    discovery: Literal[2] = 2
    theory: Literal[1, 3]
    options: Options
    job: Job | None
    disclosed: Installation | None


class Logbook(Payload):
    phase: Literal["lab", "core", "fired"] = "lab"
    job: Job | None = None
    settings: tuple[int, ...] = ()
    readings: tuple[int | None, ...] = ()
    stabilized: bool | None = None


SCHEMAS = {"truth": Truth, "investigation": Investigation, "artifact": Logbook}

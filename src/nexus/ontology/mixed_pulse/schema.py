"""Persisted mixed-pulse episode and logbook records."""

from typing import Literal
from pydantic import StrictBool
from nexus.ontology.artifact_transfer.schema import Cell, Payload

FAMILY = "mixed-pulse-core-v1"
Pair = tuple[Cell, Cell]
Reading = tuple[Cell | None, Cell | None]
Table = tuple[Cell, Cell, Cell, Cell, Cell]
Program = tuple[Cell, Cell, Cell, Cell, Cell, Cell, Cell, Cell]


class Job(Payload):
    right_order: tuple[int, ...]
    entrance_key: Cell
    service_right: Pair


class Options(Payload):
    tutorial: StrictBool = False


class Truth(Payload):
    tables: tuple[Table, ...]


class Investigation(Payload):
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    experimental: Literal[True] = True
    options: Options
    job: Job
    service_arrivals: tuple[Pair, Pair]
    supplied: tuple[tuple[Pair, ...], ...] | None


class Logbook(Payload):
    phase: Literal["lab", "core", "fired"] = "lab"
    settings: tuple[int, ...] = ()
    arrival: Reading | None = None
    production_arrivals: tuple[tuple[Pair, Pair], ...] = ()
    stabilized: bool | None = None


SCHEMAS = {"truth": Truth, "investigation": Investigation, "artifact": Logbook}

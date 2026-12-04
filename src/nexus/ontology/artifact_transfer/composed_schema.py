"""Two-row jobs in the press workshop."""

from typing import Annotated, Literal

from pydantic import Field

from .adaptive_schema import CamMount
from .schema import Cell, Payload

FAMILY = "artifact-transfer-v3"
Order = Literal["cam-first", "feed-first"]


class Mechanism(Payload):
    order: Order


class Piece(Payload):
    marks: Annotated[tuple[Cell, ...], Field(max_length=2)] = ()
    dial: Cell | None = None
    reading: Cell | None = None


class Investigation(Payload):
    manual_version: Literal[1, 2] = Field(default=1, exclude_if=lambda v: v == 1)
    experimental: Literal[True] = True
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    target_preview: Literal[False] = False
    cam_mount: CamMount
    die_values: tuple[Cell, Cell, Cell]
    seal_marks: tuple[Cell, Cell]
    goal: Cell
    disclosed: Mechanism | None


SCHEMAS = {"artifact": Piece, "investigation": Investigation, "truth": Mechanism}

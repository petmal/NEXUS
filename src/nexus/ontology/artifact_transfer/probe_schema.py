"""The installed cam and assembly order in a two-blank workshop."""

from typing import Literal

from .composed_schema import Order, Piece
from .schema import Cell, Marks, Payload

FAMILY = "artifact-transfer-v4"


class GenerationOptions(Payload):
    probe_catalogue: Literal["pilot", "confirmation-v1"] = "pilot"


class Assembly(Payload):
    cam: Marks
    order: Order


class Investigation(Payload):
    experimental: Literal[True] = True
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    target_preview: Literal[False] = False
    cam_options: tuple[Marks, Marks, Marks, Marks]
    die_values: tuple[Cell, Cell, Cell]
    seal_marks: Marks
    goal: Cell
    disclosed: Assembly | None


SCHEMAS = {"artifact": Piece, "investigation": Investigation, "truth": Assembly}

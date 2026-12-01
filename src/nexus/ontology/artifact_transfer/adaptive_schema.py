"""Player-visible die layout and private press settings in the adaptive workshop."""

from typing import Annotated, Literal

from pydantic import Field, StrictBool, StrictInt, field_validator

from .schema import Cell, Payload

FAMILY = "artifact-transfer-v2"
Mark = Literal["ribs", "bands", "grooves"]
Marks = tuple[Cell, Cell, Cell]


class Layout(Payload):
    selector: Mark
    response_zero: Mark
    response_one: Mark
    offset: Cell
    sign: Literal[-1, 1]


class Law(Payload):
    regime: Literal[0, 1]
    coupling: Literal[0, 1]


class Specimen(Payload):
    marks: Marks | None = None
    dial: Cell | None = None
    reading: Cell | None = None


class GenerationOptions(Payload):
    manual_version: Literal[1, 2, 3] = 3
    target_preview: StrictBool = False
    extra_blank: StrictBool = False
    # Absence preserves the original compiled payload and player manual.
    seal_passes: Annotated[StrictInt, Field(ge=1, le=6)] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @field_validator("seal_passes")
    @classmethod
    def qualified_pass_count(cls, value):
        if value not in (None, 1, 2, 3, 6):
            raise ValueError("the cam workshop supports 1, 2, 3 or 6 seal passes")
        return value


class Investigation(GenerationOptions):
    # Archived workshops predate the seal manual revision field.
    manual_version: Literal[1, 2, 3] = Field(default=1, exclude_if=lambda v: v == 1)
    experimental: Literal[True] = True
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    goal: Cell
    seal_marks: Marks
    layout: Layout
    disclosed: Law | None


SCHEMAS = {"artifact": Specimen, "investigation": Investigation, "truth": Law}

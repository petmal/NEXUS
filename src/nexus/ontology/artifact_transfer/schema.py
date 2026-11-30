"""Public specimen records, bounded law grammar and generation options."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt

FAMILY = "artifact-transfer-v1"
Cell = Annotated[StrictInt, Field(ge=0, le=4)]
Marks = tuple[Cell, Cell]


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Law(Payload):
    mark: Literal["ribs", "bands"]
    sign: Literal[-1, 1]
    offset: Cell


class Specimen(Payload):
    marks: Marks
    dial: Cell | None = None
    reading: Cell | None = None


class Investigation(Payload):
    manual_version: Literal[1, 2] = Field(default=1, exclude_if=lambda v: v == 1)
    theory: Literal[1, 3]
    discovery: Literal[1] = 1
    goal: Cell
    seal_marks: Marks
    target_preview: StrictBool
    disclosed: Law | None
    experimental: Literal[True] = True


class GenerationOptions(Payload):
    manual_version: Literal[1, 2] = 1
    target_preview: StrictBool = False


SCHEMAS = {"artifact": Specimen, "investigation": Investigation, "truth": Law}

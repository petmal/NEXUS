"""Player-visible die layout and private press settings in the adaptive workshop."""

from typing import Annotated, Literal

from pydantic import Field, StrictBool, StrictInt, field_validator, model_validator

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


WorkshopMode = Literal["catalogue", "random"]
CamMount = Literal["2-3", "1-2"]
FourFaces = tuple[Marks, Marks, Marks, Marks]


class Law(Payload):
    regime: Literal[0, 1]
    coupling: Literal[0, 1]
    cam_mount: CamMount | None = Field(default=None, exclude_if=lambda v: v is None)


class Specimen(Payload):
    marks: Marks | None = None
    dial: Cell | None = None
    reading: Cell | None = None


class GenerationOptions(Payload):
    workshop_mode: WorkshopMode | None = Field(default=None, exclude_if=lambda v: v is None)
    manual_version: Literal[1, 2, 3, 4, 5] = 3
    target_preview: StrictBool = False
    extra_blank: StrictBool = False
    # Absence preserves the original compiled payload and player manual.
    seal_passes: Annotated[StrictInt, Field(ge=1, le=6)] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    blank_passes: StrictInt | None = Field(default=None, exclude_if=lambda v: v is None)

    @model_validator(mode="before")
    @classmethod
    def four_die_defaults(cls, data):
        if isinstance(data, dict) and data.get("workshop_mode") is not None:
            return {"manual_version": 5, "seal_passes": 6, "blank_passes": 6, "extra_blank": True, **data}
        return data

    @model_validator(mode="after")
    def calibration_cycle(self):
        if self.workshop_mode is not None or self.manual_version == 5:
            if not (self.workshop_mode and self.manual_version == 5 and self.seal_passes == 6
                    and self.blank_passes == 6 and self.extra_blank and not self.target_preview):
                raise ValueError("four-die modes require manual 5, six passes, three blanks and no preview")
        elif self.manual_version == 4:
            if self.seal_passes not in (3, 6) or self.blank_passes not in (1, self.seal_passes):
                raise ValueError("manual 4 requires a 3- or 6-pass seal and one or matching blank passes")
        elif self.blank_passes is not None:
            raise ValueError("blank_passes requires manual_version 4")
        return self

    @field_validator("seal_passes")
    @classmethod
    def qualified_pass_count(cls, value):
        if value not in (None, 1, 2, 3, 6):
            raise ValueError("the cam workshop supports 1, 2, 3 or 6 seal passes")
        return value


class Investigation(GenerationOptions):
    # Archived workshops predate the seal manual revision field.
    manual_version: Literal[1, 2, 3, 4, 5] = Field(default=1, exclude_if=lambda v: v == 1)
    experimental: Literal[True] = True
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    goal: Cell
    seal_marks: Marks
    layout: Layout
    disclosed: Law | None
    die_faces: FourFaces | None = Field(default=None, exclude_if=lambda v: v is None)

    @model_validator(mode="after")
    def workshop_faces(self):
        if (self.die_faces is not None) != (self.workshop_mode is not None):
            raise ValueError("a four-die workshop requires its four public faces")
        if self.die_faces and (len(set(self.die_faces)) != 4 or (0, 0, 0) in self.die_faces):
            raise ValueError("die faces must be distinct and nonempty")
        return self


SCHEMAS = {"artifact": Specimen, "investigation": Investigation, "truth": Law}

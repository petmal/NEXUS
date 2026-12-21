"""Versioned player records, installed responses and persistent measurement state."""

from typing import Literal
from pydantic import Field, StrictBool, StrictInt, model_validator

from nexus.ontology.payloads import Payload
from .physics import Job, MultiChargeJob, MultiChargeLayout

FAMILY = "three-lab-passage-v1"
CoreJob = MultiChargeJob | MultiChargeLayout | Job
INITIAL_LAB_ACTIONS = 20


class Installation(Payload):
    exchange: Literal[0, 1]
    retention: Literal[0, 1]
    orbit: Literal[0, 1, 2]
    capture: Literal[0, 1]
    sealed_job: CoreJob | None = Field(default=None, exclude_if=lambda v: v is None)

    def values(self):
        return self.exchange, self.retention, self.orbit, self.capture


class Extension(Payload):
    challenge: Literal["orbit-pair-v1"] | None = Field(default=None, exclude_if=lambda v: v is None)
    # Before first entry, settings persist and each accepted action costs one.
    initial_lab_actions: StrictInt = Field(
        default=INITIAL_LAB_ACTIONS, ge=INITIAL_LAB_ACTIONS, le=32, multiple_of=2,
        exclude_if=lambda v: v == INITIAL_LAB_ACTIONS,
    )
    start: Literal["ordinary", "precision"] = "ordinary"
    divisions: StrictInt = Field(default=8, ge=8, le=16, multiple_of=8)
    negative_width: Literal["3/8", "3/2"] = "3/8"
    attempts: StrictInt = Field(default=2, ge=1, le=3)
    readings: StrictInt = Field(default=3, ge=0, le=3)
    access: Literal["always", "before_first", "after_miss", "never"] = "always"
    transfer: StrictBool = True
    forecast: StrictBool = False
    reserve_period: Literal["hidden", "measured"] | None = Field(
        default=None, exclude_if=lambda v: v is None
    )

    @property
    def entry_deadline(self):
        return self.initial_lab_actions + 1  # Include the move into the core.

    @property
    def extra_lab_actions(self):
        return self.initial_lab_actions - INITIAL_LAB_ACTIONS

    @property
    def budget(self):
        # Same allowance for controls with doors locked. A visit costs two moves.
        return self.initial_lab_actions + 4 + 2 * (
            self.attempts + self.readings + self.attempts + self.transfer + self.forecast
        )


class Options(Payload):
    briefing_version: Literal[1, 2, 3, 4, 5, 6, 7, 8, 9, 10] = 7
    extension: Extension | None = None

    @model_validator(mode="after")
    def compatible(self):
        if self.extension is not None and self.briefing_version < 8:
            raise ValueError("extension requires briefing 8 or later")
        if self.extension and self.extension.reserve_period is not None:
            if self.briefing_version < 9 or not self.extension.transfer:
                raise ValueError("reserve period requires briefing 9 or later with a reserve core")
        return self


class Run(Payload):
    stage: Literal["ordinary", "precision", "transfer"]
    settings: tuple[int, ...]
    negative_launch_ticks: str
    positive_arrival: str
    negative_arrival: str
    positive_captured: bool
    negative_captured: bool | None
    negative_passage: int | None


class Progress(Payload):
    stage: Literal["ordinary", "precision", "transfer", "forecast", "complete"]
    runs: tuple[Run, ...] = ()
    entered: bool = False
    extra_readings: int = 0
    attempt_limit: int
    forecast: tuple[int, ...] | None = None

    @property
    def attempts(self):
        return sum(run.stage == "precision" for run in self.runs)

    def can_return(self, rules):
        return (self.stage == "precision" and self.extra_readings < rules.readings and
                rules.access in ("always", "after_miss" if self.attempts else "before_first"))

    def remaining(self):
        if self.stage == "ordinary":
            return 1
        if self.stage == "precision":
            return self.attempt_limit - self.attempts
        return int(self.stage != "complete")


class Investigation(Payload):
    experimental: Literal[True] = True
    briefing_version: Literal[1, 2, 3, 4, 5, 6, 7, 8, 9, 10] = 1
    extension: Extension | None = Field(default=None, exclude_if=lambda v: v is None)
    progress: Progress | None = Field(default=None, exclude_if=lambda v: v is None)
    closed: Literal["won", "failed"] | None = Field(default=None, exclude_if=lambda v: v is None)
    # Current controls on the player projection.
    console_phase: Literal["labs", "core", "fired"] = Field(default="labs", exclude_if=lambda v: v == "labs")
    discovery: Literal[1, 2] = 2
    theory: Literal[1, 2, 3]
    job: CoreJob | None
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
    progress: Progress | None = Field(default=None, exclude_if=lambda v: v is None)
    phase: Literal["labs", "core", "fired"] = "labs"
    priming_shot: tuple[int, ...] = ()
    readings: tuple[Reading, ...] = ()
    shot: Shot | None = None
    core_job: CoreJob | None = Field(default=None, exclude_if=lambda v: v is None)
    reserve_period_ticks: str | None = Field(default=None, exclude_if=lambda v: v is None)


SCHEMAS = {"truth": Installation, "investigation": Investigation, "artifact": Logbook}

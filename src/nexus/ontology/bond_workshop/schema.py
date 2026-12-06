"""Validated episode data for the three-pocket bond press."""

from typing import Annotated, Literal
from pydantic import Field, StrictInt

from nexus.ontology.artifact_transfer.schema import Payload

FAMILY = "workshop-bond-v1"
Socket = Literal["arch", "cup", "ring"]
Chip = Literal["ash", "birch", "cedar", "arch", "cup", "ring"]
Packet = Annotated[tuple[Chip, ...], Field(min_length=2, max_length=4)]
Bit = Annotated[StrictInt, Field(ge=0, le=1)]
Routing = tuple[Bit, Bit, Bit]


class Installation(Payload):
    sockets_for_pegs: tuple[Socket, Socket, Socket]
    rule: Literal["one-pair", "all-paired"]

    def law(self):
        return self.sockets_for_pegs, self.rule


class Piece(Payload):
    pockets: tuple[Packet, ...]
    readings: tuple[Bit, ...] | None = None
    routing: Routing | None = None


class GenerationOptions(Payload):
    manual_version: Literal[1, 2] = 2


class Investigation(Payload):
    manual_version: Literal[1, 2] = Field(default=1, exclude_if=lambda v: v == 1)
    experimental: Literal[True] = True
    theory: Literal[1, 3]
    discovery: Literal[2] = 2
    coupons: tuple[Packet, Packet, Packet, Packet]
    seal: tuple[Packet, Packet, Packet]
    disclosed: Installation | None


SCHEMAS = {"investigation": Investigation, "artifact": Piece, "truth": Installation}

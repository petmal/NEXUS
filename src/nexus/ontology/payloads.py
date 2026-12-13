"""Lazy role validation through the single trusted ontology registration."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from nexus.ontology.catalog import BUILTINS


class Payload(BaseModel):
    """Immutable fields for experimental records with a closed vocabulary."""

    model_config = ConfigDict(extra="forbid", frozen=True)


Cell = Annotated[StrictInt, Field(ge=0, le=4)]


def schema_for(ontology: str, role: str):
    definition = BUILTINS.get(ontology)
    if definition is None or role not in definition.schemas:
        raise ValueError(f"unsupported ontology payload: {ontology}/{role}")
    return definition.schemas[role]

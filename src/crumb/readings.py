"""What the lid sends: one reading every five minutes."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, AwareDatetime, BaseModel, Field

JAR_MM = 180.0
"""How far the sensor in the lid sees when the jar is empty."""

Moment = Annotated[AwareDatetime, AfterValidator(lambda at: at.astimezone(UTC))]
"""A time with its zone, kept in UTC."""


class Reading(BaseModel):
    """As the sensor said it, right or wrong: clean.py is where it's judged."""

    at: Moment = Field(default_factory=lambda: datetime.now(UTC))
    celsius: float = Field(allow_inf_nan=False)
    gap_mm: float = Field(ge=0, allow_inf_nan=False, description="From the lid down to the dough")

"""A jar for the tests: rises smoothly, and is wrong only where a test says so."""

import math
from datetime import UTC, datetime, timedelta

from crumb.readings import JAR_MM, Reading

FED = datetime(2026, 12, 1, 8, tzinfo=UTC)


def after(hours: float) -> datetime:
    return FED + timedelta(hours=hours)


def rising(hours: float, peak: float = 6, celsius: float = 24) -> list[Reading]:
    """A reading every five minutes: 50 mm of dough doubles at the peak, then sinks."""
    readings = []
    for step in range(round(hours * 12) + 1):
        up = math.sin(math.pi / 2 * step / 12 / peak) ** 2
        gap = JAR_MM - 50 * (1 + up)
        readings.append(Reading(at=after(step / 12), celsius=celsius, gap_mm=gap))
    return readings


def wrong(readings: list[Reading], spot: int, **said: float) -> list[Reading]:
    return [r.model_copy(update=said) if i == spot else r for i, r in enumerate(readings)]

"""Two days of a made-up jar, so crumb can be seen with no jar, no sensor and no flour."""

import math
import random
from datetime import datetime, timedelta
from typing import NamedTuple

from crumb.readings import JAR_MM, Reading

EVERY = timedelta(minutes=5)
START_MM = 55.0


class Kitchen(NamedTuple):
    celsius: float
    peak_hours: float
    fed_hours_ago: tuple[float, ...]


WARM = Kitchen(celsius=24, peak_hours=6.5, fed_hours_ago=(48, 24, 6.75))
COLD = Kitchen(celsius=17, peak_hours=11, fed_hours_ago=(48, 24, 8))


def feedings(kitchen: Kitchen, now: datetime) -> list[datetime]:
    return [now - timedelta(hours=hours) for hours in kitchen.fed_hours_ago]


def two_days(kitchen: Kitchen, now: datetime) -> list[Reading]:
    # Seeded: the same jar every time, or nobody could talk about what they saw.
    dice = random.Random(1807)
    meals = feedings(kitchen, now)
    readings = []
    at = meals[0]
    while at <= now:
        fed_at = max(meal for meal in meals if meal <= at)
        height = START_MM * (1 + risen((at - fed_at) / timedelta(hours=1), kitchen.peak_hours))
        warmth = kitchen.celsius + math.sin(at.hour / 24 * math.tau) + dice.gauss(0, 0.1)
        gap = JAR_MM - height + dice.gauss(0, 0.6)
        readings.append(Reading(at=at, celsius=round(warmth, 1), gap_mm=round(gap, 1)))
        at += EVERY
    return with_mistakes(readings, dice)


def risen(hours: float, peak_hours: float) -> float:
    """A slow start, a steep middle, a round top; then it sinks for the rest of the day."""
    if hours <= peak_hours:
        return 1.1 * math.sin(math.pi / 2 * hours / peak_hours) ** 2
    return 1.1 * math.exp(-(hours - peak_hours) / 5)


def with_mistakes(readings: list[Reading], dice: random.Random) -> list[Reading]:
    """What real sensors say now and then. crumb must not fall for any of it."""
    for spot in dice.sample(range(20, len(readings) - 20, 8), 9):
        wrong = dice.choice(
            [
                {"gap_mm": 15.0},  # a hand
                {"gap_mm": 8190.0},  # the lid is off, and nothing is in sight
                {"celsius": 85.0},  # the thermometer has just woken up
            ]
        )
        readings[spot] = readings[spot].model_copy(update=wrong)
    return readings

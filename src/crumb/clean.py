"""Throws out what the sensor got wrong, before anything is worked out from it."""

import pandas as pd

from crumb.readings import JAR_MM

COLDEST, HOTTEST = 0.0, 45.0
"""Dough outside these is frozen or cooked. The thermometer says 85 when it has just woken up."""

JUMP_MM = 12.0
"""Dough climbs a few millimetres between two readings. A hand doesn't wait for that."""


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    in_jar = frame["gap_mm"].between(1, JAR_MM)
    in_kitchen = frame["celsius"].between(COLDEST, HOTTEST)
    frame = frame[in_jar & in_kitchen]

    # A hand is in and out again in a reading or two: the 20 minutes on each side outvote it.
    around = frame.rolling("40min", on="at", center=True, closed="both")["gap_mm"].median()
    return frame[(frame["gap_mm"] - around).abs() <= JUMP_MM]

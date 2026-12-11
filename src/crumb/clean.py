"""Throws out what the sensor got wrong, before anything is worked out from it."""

import pandas as pd

from crumb.readings import JAR_MM

COLDEST, HOTTEST = 0.0, 45.0
"""Dough outside these is frozen or cooked. The thermometer says 85 when it has just woken up."""


def clean(frame: pd.DataFrame) -> pd.DataFrame:
    in_jar = frame["gap_mm"].between(1, JAR_MM)
    in_kitchen = frame["celsius"].between(COLDEST, HOTTEST)
    return frame[in_jar & in_kitchen]

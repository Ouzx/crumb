"""Throws out what the sensor got wrong, before anything is worked out from it."""

import polars as pl

from crumb.readings import JAR_MM

COLDEST, HOTTEST = 0.0, 45.0
"""Dough outside these is frozen or cooked. The thermometer says 85 when it has just woken up."""

JUMP_MM = 12.0
"""Dough climbs a few millimetres between two readings. A hand doesn't wait for that."""


def clean(frame: pl.DataFrame) -> pl.DataFrame:
    in_jar = pl.col("gap_mm").is_between(1, JAR_MM)
    in_kitchen = pl.col("celsius").is_between(COLDEST, HOTTEST)
    frame = frame.filter(in_jar & in_kitchen)

    # A hand is in and out again in a reading or two: the 20 minutes on each side outvote it.
    around = pl.col("gap_mm").median().rolling("at", period="40m", offset="-20m", closed="both")
    return frame.filter((pl.col("gap_mm") - around).abs() <= JUMP_MM)

"""How far the dough has risen since it was fed, and whether it's over the top."""

from datetime import datetime, timedelta
from typing import NamedTuple

import polars as pl

from crumb.readings import JAR_MM

SETTLING = timedelta(minutes=30)
REAL_RISE = 40.0
FALLEN = 3.0


class Peak(NamedTuple):
    at: datetime
    rise: float


def rise_since(frame: pl.DataFrame, fed_at: datetime) -> pl.DataFrame:
    """Adds the dough's height, and its rise in percent of where it started."""
    # Five readings averaged, as the sensor is a millimetre off either way.
    height = (JAR_MM - pl.col("gap_mm")).rolling_mean(5, center=True, min_samples=1)
    # The start is the lowest of its first half hour of readings: some press "fed" before they pour.
    settled = pl.col("at").min().clip(lower_bound=fed_at) + SETTLING
    start = pl.col("height_mm").filter(pl.col("at") <= settled).min()
    return frame.with_columns(height_mm=height).with_columns(
        rise=(pl.col("height_mm") / start - 1) * 100
    )


def find_peak(risen: pl.DataFrame) -> Peak | None:
    """The top, once the dough has clearly come down from it."""
    highest = risen["rise"].arg_max()
    if highest is None:
        return None
    top = risen.row(highest, named=True)
    if top["rise"] < REAL_RISE:
        return None
    if risen["rise"][-1] > top["rise"] - FALLEN:
        return None
    return Peak(top["at"], top["rise"])

"""How far the dough has risen since it was fed, and whether it's over the top."""

from datetime import datetime, timedelta
from typing import NamedTuple

import pandas as pd

from crumb.readings import JAR_MM

SETTLING = timedelta(minutes=30)
REAL_RISE = 40.0
FALLEN = 3.0


class Peak(NamedTuple):
    at: datetime
    rise: float


def rise_since(frame: pd.DataFrame, fed_at: datetime) -> pd.DataFrame:
    """Adds the dough's height, and its rise in percent of where it started."""
    # Five readings averaged, as the sensor is a millimetre off either way.
    height = (JAR_MM - frame["gap_mm"]).rolling(5, center=True, min_periods=1).mean()
    # The start is the lowest of its first half hour of readings: some press "fed" before they pour.
    settled = max(fed_at, frame["at"].min()) + SETTLING
    start = height[frame["at"] <= settled].min()
    return frame.assign(height_mm=height, rise=(height / start - 1) * 100)


def find_peak(risen: pd.DataFrame) -> Peak | None:
    """The top, once the dough has clearly come down from it."""
    if risen.empty:
        return None
    top = risen.loc[risen["rise"].idxmax()]
    if top["rise"] < REAL_RISE:
        return None
    if risen["rise"].iloc[-1] > top["rise"] - FALLEN:
        return None
    return Peak(top["at"].to_pydatetime(), float(top["rise"]))

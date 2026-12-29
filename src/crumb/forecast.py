"""Says when a dough that is still rising will peak, so nobody has to sit up with it."""

from datetime import timedelta
from enum import StrEnum

import numpy as np
import pandas as pd

from crumb.rise import REAL_RISE, Peak

ENOUGH = 30
"""Readings, so two and a half hours of them. Any fewer show no shape."""

LATELY = timedelta(minutes=90)
COLD_KITCHEN = 20.0


class Unsure(StrEnum):
    TOO_SOON = "too soon"
    STALLED = "stalled"


def predict(risen: pd.DataFrame) -> Peak | Unsure:
    if len(risen) < ENOUGH:
        return Unsure.TOO_SOON

    lately = risen[risen["at"] >= risen["at"].iloc[-1] - LATELY]["rise"]
    if lately.iloc[-1] < REAL_RISE and lately.iloc[-1] - lately.iloc[0] < 2:
        return Unsure.STALLED

    if risen["celsius"].mean() < COLD_KITCHEN:
        # Cold dough takes its time to bend: before seven hours a guess can be hours off.
        return top_of(risen, trust_after=timedelta(hours=7))

    return top_of(risen, trust_after=timedelta(hours=4))


def top_of(risen: pd.DataFrame, trust_after: timedelta) -> Peak | Unsure:
    """Dough rises slow, fast, slow. A cubic bends the same way: fit one, and find its top."""
    start, last = risen["at"].iloc[0], risen["at"].iloc[-1]
    # Some dough sleeps for an hour first, and a cubic can't sleep: start where it moves.
    awake = risen[risen["rise"].cummax() > 5]
    if last - start < trust_after or len(awake) < ENOUGH:
        return Unsure.TOO_SOON

    hours = (awake["at"] - start).dt.total_seconds().to_numpy() / 3600
    curve = np.poly1d(np.polyfit(hours, awake["rise"].to_numpy(), 3))
    now = hours[-1]
    tops = [t.real for t in curve.deriv().roots if not t.imag and curve.deriv(2)(t.real) < 0]
    if not tops:
        return Unsure.TOO_SOON
    top = max(tops[0], now)
    return Peak(start.to_pydatetime() + timedelta(hours=float(top)), float(curve(top)))


def roughly(ahead: timedelta) -> timedelta:
    """To the half hour: the fit is no better than that, and shouldn't sound it."""
    half = timedelta(minutes=30)
    return max(round(ahead / half), 1) * half

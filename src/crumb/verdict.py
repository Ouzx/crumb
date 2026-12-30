"""Turns the rise into the one thing a baker asks: wait, bake or feed?"""

from datetime import datetime, timedelta
from enum import StrEnum

import pandas as pd
from pydantic import BaseModel

from crumb.forecast import Unsure, predict, roughly
from crumb.rise import Peak, find_peak

QUIET = timedelta(minutes=30)
BAKE_WINDOW = timedelta(hours=2)
A_DAY = timedelta(hours=24)


class State(StrEnum):
    UNFED = "unfed"
    SILENT = "silent"
    RISING = "rising"
    BAKE = "bake"
    HUNGRY = "hungry"


class Verdict(BaseModel):
    state: State
    headline: str
    detail: str
    expected: Peak | None = None

    def __str__(self) -> str:
        return f"{self.headline}\n{self.detail}\n"


def decide(name: str, fed_at: datetime | None, risen: pd.DataFrame, now: datetime) -> Verdict:
    if fed_at is None:
        return Verdict(
            state=State.UNFED,
            headline=f"Nobody has fed {name} yet.",
            detail="Feed it, say so here, and the clock starts.",
        )

    heard = risen["at"].max() if len(risen) else fed_at
    if now - heard > QUIET:
        return Verdict(
            state=State.SILENT,
            headline=f"{name}'s lid has gone quiet.",
            detail=f"No good reading for {span(now - heard)}. Is it on the jar, and charged?",
        )

    peak = find_peak(risen)
    if peak and now - peak.at <= BAKE_WINDOW:
        return Verdict(
            state=State.BAKE,
            headline=f"{name} peaked {span(now - peak.at)} ago. Bake now.",
            detail=f"It rose {peak.rise:.0f}% and has just begun to sink.",
        )

    if peak or now - fed_at > A_DAY:
        return Verdict(
            state=State.HUNGRY,
            headline=f"{name} is hungry. Feed it.",
            detail=f"The last meal was {span(now - fed_at)} ago.",
        )

    return wait(name, fed_at, risen, now)


def wait(name: str, fed_at: datetime, risen: pd.DataFrame, now: datetime) -> Verdict:
    up = risen["rise"].iloc[-1] if len(risen) else 0
    so_far = f"Up {max(up, 0):.0f}% in {span(now - fed_at)}"
    expected = predict(risen)
    if expected == Unsure.TOO_SOON:
        return Verdict(
            state=State.RISING,
            headline=f"{name} is still rising. Wait.",
            detail=f"{so_far}. Too soon to say when it peaks.",
        )
    if expected == Unsure.STALLED:
        return Verdict(
            state=State.RISING,
            headline=f"{name} is stuck. Find it a warmer spot.",
            detail=f"{so_far}, and hardly any of it lately.",
        )
    return Verdict(
        state=State.RISING,
        headline=f"{name} peaks in about {span(roughly(expected.at - now))}.",
        detail=f"{so_far}.",
        expected=expected,
    )


def span(time: timedelta) -> str:
    """A time as you'd say it: "20 minutes", "3 hours 5 minutes"."""
    hours, minutes = divmod(round(time.total_seconds() / 60), 60)
    parts = [(hours, "hour"), (minutes, "minute")]
    said = [f"{n} {unit}{'' if n == 1 else 's'}" for n, unit in parts if n]
    return " ".join(said) or "a moment"

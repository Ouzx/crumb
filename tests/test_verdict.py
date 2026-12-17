import sqlite3
from datetime import timedelta

import pytest

from crumb.rise import rise_since
from crumb.store import keep, load
from crumb.verdict import State, decide, span
from tests.jar import FED, after, rising


@pytest.mark.parametrize(
    ("hours", "state", "says"),
    [
        (3, State.RISING, "Up 48% in 3 hours"),
        (7, State.BAKE, "peaked 1 hour ago"),
        (9, State.HUNGRY, "Feed it"),
    ],
)
def test_what_to_do(db: sqlite3.Connection, hours: float, state: State, says: str) -> None:
    keep(db, rising(hours))
    risen = rise_since(load(db, FED, after(hours)), FED)
    verdict = decide("Doris", FED, risen, after(hours))
    assert verdict.state == state
    assert says in str(verdict)


def test_a_lid_that_stopped_talking_is_not_a_calm_starter(db: sqlite3.Connection) -> None:
    keep(db, rising(3))
    risen = rise_since(load(db, FED, after(5)), FED)
    assert decide("Doris", FED, risen, after(5)).state == State.SILENT


def test_flat_for_a_day_is_hungry(db: sqlite3.Connection) -> None:
    keep(db, rising(25, peak=1000))
    risen = rise_since(load(db, FED, after(25)), FED)
    assert decide("Doris", FED, risen, after(25)).state == State.HUNGRY


@pytest.mark.parametrize(
    ("minutes", "said"),
    [(0, "a moment"), (1, "1 minute"), (60, "1 hour"), (125, "2 hours 5 minutes")],
)
def test_times_are_said_as_people_say_them(minutes: int, said: str) -> None:
    assert span(timedelta(minutes=minutes)) == said

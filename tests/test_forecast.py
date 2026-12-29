import sqlite3
from datetime import timedelta

import pytest

from crumb.forecast import Unsure, predict, roughly
from crumb.rise import Peak, rise_since
from crumb.store import keep, load
from tests.jar import FED, after, rising


def predicted(db: sqlite3.Connection, hours: float, **jar: float) -> Peak | Unsure:
    keep(db, rising(hours, **jar))
    return predict(rise_since(load(db, FED, after(hours)), FED))


@pytest.mark.parametrize(
    ("hours", "peak", "celsius"),
    [
        pytest.param(4, 6, 24, id="warm"),
        pytest.param(8, 11, 17, id="cold"),
        pytest.param(10, 11, 17, id="cold and nearly there"),
    ],
)
def test_the_peak_is_called_ahead_of_time(
    db: sqlite3.Connection, hours: float, peak: float, celsius: float
) -> None:
    said = predicted(db, hours, peak=peak, celsius=celsius)
    assert isinstance(said, Peak)
    assert abs(said.at - after(peak)) < timedelta(hours=1)


def test_a_cold_kitchen_needs_a_longer_look(db: sqlite3.Connection) -> None:
    assert predicted(db, 5, peak=11, celsius=17) == Unsure.TOO_SOON


def test_two_hours_are_too_few(db: sqlite3.Connection) -> None:
    assert predicted(db, 2) == Unsure.TOO_SOON


def test_dough_that_stopped_low_is_stalled(db: sqlite3.Connection) -> None:
    assert predicted(db, 5, peak=100) == Unsure.STALLED


@pytest.mark.parametrize(("minutes", "said"), [(0, 30), (40, 30), (50, 60), (170, 180)])
def test_a_forecast_is_said_to_the_half_hour(minutes: int, said: int) -> None:
    assert roughly(timedelta(minutes=minutes)) == timedelta(minutes=said)

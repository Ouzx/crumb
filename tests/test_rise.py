import sqlite3
from datetime import timedelta

import pytest

from crumb.rise import find_peak, rise_since
from crumb.store import keep, load
from tests.jar import FED, after, rising


def test_dough_that_doubled_rose_a_hundred_percent(db: sqlite3.Connection) -> None:
    keep(db, rising(6))
    assert rise_since(load(db, FED, after(6)), FED)["rise"].max() == pytest.approx(100, abs=2)


def test_no_peak_while_it_rises(db: sqlite3.Connection) -> None:
    keep(db, rising(6))
    assert find_peak(rise_since(load(db, FED, after(6)), FED)) is None


def test_the_peak_is_the_top_it_came_down_from(db: sqlite3.Connection) -> None:
    keep(db, rising(7))
    peak = find_peak(rise_since(load(db, FED, after(7)), FED))
    assert peak is not None
    assert abs(peak.at - after(6)) <= timedelta(minutes=5)


def test_a_lid_that_speaks_up_late_still_has_a_start(db: sqlite3.Connection) -> None:
    keep(db, [reading for reading in rising(6) if reading.at > after(1)])
    assert rise_since(load(db, FED, after(6)), FED)["rise"].min() == pytest.approx(0, abs=2)

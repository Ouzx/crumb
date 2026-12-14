import sqlite3
from datetime import timedelta

from crumb import store
from tests.jar import FED, after, rising


def test_keeps_readings_oldest_first(db: sqlite3.Connection) -> None:
    store.keep(db, reversed(rising(1)))
    assert list(store.load(db, FED, after(1))["at"]) == [r.at for r in rising(1)]


def test_a_reading_sent_twice_is_kept_once(db: sqlite3.Connection) -> None:
    store.keep(db, rising(1))
    store.keep(db, rising(1))
    assert len(store.load(db, FED, after(1))) == 13


def test_a_reading_from_the_future_waits(db: sqlite3.Connection) -> None:
    store.keep(db, rising(2))
    assert len(store.load(db, FED, after(1))) == 13


def test_the_last_feeding_counts(db: sqlite3.Connection) -> None:
    assert store.last_feeding(db, FED) is None
    store.feed(db, FED - timedelta(days=1))
    store.feed(db, FED)
    assert store.last_feeding(db, after(1)) == FED

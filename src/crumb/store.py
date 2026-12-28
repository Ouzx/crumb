"""The jar's memory: a SQLite file with every reading and every feeding."""

import sqlite3
from collections.abc import Iterable
from datetime import UTC, datetime

import polars as pl

from crumb.readings import Reading

# Times are whole seconds since 1970, so SQLite compares them as numbers.
SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (at INTEGER PRIMARY KEY, celsius REAL, gap_mm REAL);
CREATE TABLE IF NOT EXISTS feedings (at INTEGER PRIMARY KEY);
"""


def connect(path: str) -> sqlite3.Connection:
    # FastAPI may open and close a request's connection on two different threads.
    db = sqlite3.connect(path, check_same_thread=False)
    db.executescript(SCHEMA)
    return db


def keep(db: sqlite3.Connection, readings: Iterable[Reading]) -> None:
    """A lid that got no answer sends its reading again, so the same second is kept once."""
    rows = [(int(r.at.timestamp()), r.celsius, r.gap_mm) for r in readings]
    with db:
        db.executemany("INSERT OR REPLACE INTO readings VALUES (?, ?, ?)", rows)


def feed(db: sqlite3.Connection, at: datetime) -> None:
    with db:
        db.execute("INSERT OR IGNORE INTO feedings VALUES (?)", (int(at.timestamp()),))


def last_feeding(db: sqlite3.Connection, now: datetime) -> datetime | None:
    query = "SELECT max(at) FROM feedings WHERE at <= ?"
    (at,) = db.execute(query, (int(now.timestamp()),)).fetchone()
    return None if at is None else datetime.fromtimestamp(at, UTC)


_kept: dict[tuple[str, int, int | None], pl.DataFrame] = {}
"""The last frame read, by its file, its start and its newest reading."""


def load(db: sqlite3.Connection, since: datetime, until: datetime) -> pl.DataFrame:
    """The readings between two times, oldest first. One from a clock that runs ahead waits."""
    start, end = int(since.timestamp()), int(until.timestamp())
    path = db.execute("PRAGMA database_list").fetchone()[2]
    (newest,) = db.execute("SELECT max(at) FROM readings WHERE at <= ?", (end,)).fetchone()
    key = (path, start, newest)
    # Every open page asks again, mostly for the same rows. A database in memory has no path.
    if not path or key not in _kept:
        _kept.clear()
        _kept[key] = scan(db, start, end)
    return _kept[key]


def scan(db: sqlite3.Connection, start: int, end: int) -> pl.DataFrame:
    query = "SELECT at, celsius, gap_mm FROM readings WHERE at BETWEEN ? AND ? ORDER BY at"
    rows = db.execute(query, (start, end)).fetchall()
    schema = {"at": pl.Int64, "celsius": pl.Float64, "gap_mm": pl.Float64}
    at = pl.from_epoch("at").dt.replace_time_zone("UTC")
    return pl.DataFrame(rows, schema, orient="row").with_columns(at)

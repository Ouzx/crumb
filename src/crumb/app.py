"""The web side: the lid posts here."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from typing import Annotated

from fastapi import Depends, FastAPI

from crumb import store
from crumb.readings import Reading

app = FastAPI(title="crumb")


def jar_db() -> Iterator[sqlite3.Connection]:
    with closing(store.connect(os.environ.get("CRUMB_DB", "crumb.db"))) as db:
        yield db


Db = Annotated[sqlite3.Connection, Depends(jar_db)]


@app.post("/readings", status_code=201)
def post_reading(reading: Reading, db: Db) -> Reading:
    store.keep(db, [reading])
    return reading

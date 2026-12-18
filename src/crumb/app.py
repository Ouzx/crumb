"""The web side: the lid posts here, and a person looks here."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime
from typing import Annotated

import pandas as pd
from fastapi import Depends, FastAPI, Header
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response

from crumb import store
from crumb.clean import clean
from crumb.page import render
from crumb.readings import Reading
from crumb.rise import rise_since
from crumb.verdict import decide

app = FastAPI(title="crumb")


def jar_db() -> Iterator[sqlite3.Connection]:
    with closing(store.connect(os.environ.get("CRUMB_DB", "crumb.db"))) as db:
        yield db


def clock() -> datetime:
    return datetime.now(UTC)


Db = Annotated[sqlite3.Connection, Depends(jar_db)]
Now = Annotated[datetime, Depends(clock)]


@app.post("/readings", status_code=201)
def post_reading(reading: Reading, db: Db) -> Reading:
    store.keep(db, [reading])
    return reading


@app.post("/feedings")
def post_feeding(db: Db, now: Now) -> RedirectResponse:
    store.feed(db, now)
    return RedirectResponse("/", status_code=303)


@app.get("/")
def look(db: Db, now: Now, accept: Annotated[str, Header()] = "") -> Response:
    """A page for a browser, two lines of text for anything else."""
    name = os.environ.get("CRUMB_NAME", "Doris")
    fed_at = store.last_feeding(db, now)
    risen = pd.DataFrame()
    if fed_at:
        risen = rise_since(clean(store.load(db, fed_at, now)), fed_at)
    verdict = decide(name, fed_at, risen, now)
    if "text/html" in accept:
        return HTMLResponse(render(name, verdict, risen, now), headers={"Vary": "Accept"})
    return PlainTextResponse(str(verdict), headers={"Vary": "Accept"})

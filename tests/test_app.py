import sqlite3
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from crumb import store
from crumb.app import app, clock, jar_db
from tests.jar import FED, after

NOW = after(0)


@pytest.fixture
def client(db: sqlite3.Connection) -> Iterator[TestClient]:
    app.dependency_overrides = {jar_db: lambda: db, clock: lambda: NOW}
    yield TestClient(app)
    app.dependency_overrides = {}


def test_a_new_jar_asks_to_be_fed(client: TestClient) -> None:
    assert client.get("/").text.startswith("Nobody has fed Doris yet.")


def test_a_meal_starts_the_clock(client: TestClient) -> None:
    answer = client.post("/feedings")
    assert "Doris is still rising" in answer.text


def test_the_lid_posts_a_reading(client: TestClient, db: sqlite3.Connection) -> None:
    said = {"at": FED.isoformat(), "celsius": 23.5, "gap_mm": 120}
    assert client.post("/readings", json=said).status_code == 201
    assert len(store.load(db, FED, NOW)) == 1
    assert client.post("/readings", json={"celsius": "warm"}).status_code == 422

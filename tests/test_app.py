import sqlite3
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from crumb import demo, store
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


def test_the_button_feeds(client: TestClient) -> None:
    answer = client.post("/feedings", headers={"Accept": "text/html"})
    assert "Doris is still rising" in answer.text


def test_the_lid_posts_a_reading(client: TestClient, db: sqlite3.Connection) -> None:
    said = {"at": FED.isoformat(), "celsius": 23.5, "gap_mm": 120}
    assert client.post("/readings", json=said).status_code == 201
    assert len(store.load(db, FED, NOW)) == 1
    assert client.post("/readings", json={"celsius": "warm"}).status_code == 422


@pytest.mark.parametrize(
    ("kitchen", "says"),
    [(demo.WARM, "Bake now"), (demo.COLD, "peaks in about")],
)
def test_the_demo_sees_through_its_mistakes(
    client: TestClient, db: sqlite3.Connection, kitchen: demo.Kitchen, says: str
) -> None:
    store.keep(db, demo.two_days(kitchen, NOW))
    for meal in demo.feedings(kitchen, NOW):
        store.feed(db, meal)
    assert says in client.get("/").text
    page = client.get("/", headers={"Accept": "text/html"}).text
    assert says in page
    assert "<polyline" in page

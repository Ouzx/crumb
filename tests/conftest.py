import sqlite3
from collections.abc import Iterator

import pytest

from crumb.store import connect


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    db = connect(":memory:")
    yield db
    db.close()

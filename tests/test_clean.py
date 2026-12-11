import sqlite3

import pytest

from crumb.clean import clean
from crumb.store import keep, load
from tests.jar import FED, after, rising, wrong


@pytest.mark.parametrize(
    "said",
    [
        pytest.param({"gap_mm": 15.0}, id="a hand in the jar"),
        pytest.param({"gap_mm": 8190.0}, id="the lid is off"),
        pytest.param({"gap_mm": 0.0}, id="dough on the sensor"),
        pytest.param({"celsius": 85.0}, id="the thermometer just woke up"),
        pytest.param({"celsius": -127.0}, id="the thermometer came loose"),
    ],
)
@pytest.mark.parametrize("spot", [0, 20, 48])
def test_a_wrong_reading_is_thrown_out(
    db: sqlite3.Connection, spot: int, said: dict[str, float]
) -> None:
    readings = wrong(rising(4), spot, **said)
    keep(db, readings)
    good = [r.at for i, r in enumerate(readings) if i != spot]
    assert list(clean(load(db, FED, after(4)))["at"]) == good


def test_a_real_rise_stays_whole(db: sqlite3.Connection) -> None:
    keep(db, rising(12, peak=4))
    assert len(clean(load(db, FED, after(12)))) == 145

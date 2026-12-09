from crumb.readings import Reading


def test_a_time_is_kept_in_utc() -> None:
    said = {"at": "2026-12-01T09:00:00+01:00", "celsius": 23.5, "gap_mm": 121}
    assert Reading.model_validate(said).at.isoformat() == "2026-12-01T08:00:00+00:00"


import json
from datetime import datetime

from schedule_sender.state.serialization import (
    ScheduleSnapshot,
    snapshot_from_json,
    snapshot_to_json,
)


def test_snapshot_round_trip_with_none(make_session):
    session = make_session(
        room=None,
        online_url=None,
        group=None,
        building=None,
    )

    snapshot = ScheduleSnapshot(
        sessions_by_source={"Fake source": [session]},
        taken_at=datetime(2026, 10, 1, 12, 0),
    )

    restored = snapshot_from_json(snapshot_to_json(snapshot))

    assert restored == snapshot


def test_snapshot_round_trip_with_values(make_session):
    session = make_session(
        room="Room 42",
        online_url="https://example.invalid/meeting",
        group="A1",
        building="Fictional Building",
    )

    snapshot = ScheduleSnapshot(
        sessions_by_source={"Fake source": [session]},
        taken_at=datetime(2026, 10, 1, 12, 0),
    )

    restored = snapshot_from_json(snapshot_to_json(snapshot))

    assert restored == snapshot


def test_json_contains_version(make_session):
    snapshot = ScheduleSnapshot(
        sessions_by_source={"Fake source": [make_session()]},
        taken_at=datetime(2026, 10, 1),
    )

    data = json.loads(snapshot_to_json(snapshot))

    assert data["version"] == 1


from datetime import datetime
from pathlib import Path

import pytest

from schedule_sender.state.local_store import LocalStateStore
from schedule_sender.state.serialization import ScheduleSnapshot


def test_load_missing_file(tmp_path: Path):
    store = LocalStateStore(tmp_path / "state.json")

    assert store.load() is None


def test_save_and_load(tmp_path: Path, make_session):
    store = LocalStateStore(tmp_path / "state.json")

    snapshot = ScheduleSnapshot(
        sessions_by_source={
            "Fake source": [make_session()]
        },
        taken_at=datetime(2026, 10, 1, 12, 0),
    )

    store.save(snapshot)

    loaded = store.load()

    assert loaded == snapshot


def test_corrupt_json(tmp_path: Path):
    path = tmp_path / "state.json"

    path.write_text(
        "{ invalid json",
        encoding="utf-8",
    )

    store = LocalStateStore(path)

    with pytest.raises(ValueError):
        store.load()

    assert path.read_text(
        encoding="utf-8"
    ) == "{ invalid json"

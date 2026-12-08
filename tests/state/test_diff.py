
from datetime import datetime, time

from schedule_sender.state.diff import Change, diff
from schedule_sender.state.serialization import ScheduleSnapshot


def make_snapshot(sessions, source="Fake timetable"):
    return ScheduleSnapshot(
        sessions_by_source={source: sessions},
        taken_at=datetime(2026, 10, 1, 12, 0),
    )


def test_first_run(make_session):
    new = make_snapshot([make_session()])
    assert diff(None, new) == []


def test_added_session(make_session):
    session = make_session()
    result = diff(make_snapshot([]), make_snapshot([session]))
    assert result == [Change("added", None, session)]


def test_removed_session(make_session):
    session = make_session()
    result = diff(make_snapshot([session]), make_snapshot([]))
    assert result == [Change("removed", session, None)]


def test_changed_room(make_session):
    before = make_session(room="F-101")
    after = make_session(room="F-202")

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert result == [Change("changed", before, after)]


def test_changed_end_time(make_session):
    before = make_session(end=time(10, 30))
    after = make_session(end=time(11, 0))

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert result == [Change("changed", before, after)]


def test_changed_building(make_session):
    before = make_session(building="Building A")
    after = make_session(building="Building B")

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert result == [Change("changed", before, after)]


def test_changed_online_url(make_session):
    before = make_session(online_url=None)
    after = make_session(online_url="https://example.invalid/meeting")

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert result == [Change("changed", before, after)]


def test_time_move_is_added_and_removed(make_session):
    before = make_session(start=time(9, 0))
    after = make_session(start=time(10, 0))

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert len(result) == 2
    assert {change.kind for change in result} == {"added", "removed"}


def test_subject_case_and_spaces_are_ignored(make_session):
    before = make_session(subject="Imaginary Algorithms")
    after = make_session(subject="  imaginary   algorithms ")

    result = diff(make_snapshot([before]), make_snapshot([after]))

    assert result == []


def test_missing_source_is_skipped(make_session):
    session = make_session(source="Old timetable")

    old = ScheduleSnapshot(
        sessions_by_source={"Old timetable": [session]},
        taken_at=datetime(2026, 10, 1),
    )

    new = ScheduleSnapshot(
        sessions_by_source={},
        taken_at=datetime(2026, 10, 2),
    )

    assert diff(old, new) == []


def test_changes_are_sorted_by_date_time_subject(make_session):
    later = make_session(
        subject="Zebra Subject",
        start=time(11, 0),
    )
    earlier = make_session(
        subject="Alpha Subject",
        start=time(9, 0),
    )

    result = diff(
        make_snapshot([]),
        make_snapshot([later, earlier]),
    )

    assert [change.after.subject for change in result] == [
        "Alpha Subject",
        "Zebra Subject",
    ]

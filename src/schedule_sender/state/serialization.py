
import json
from dataclasses import dataclass
from datetime import date, datetime, time

from schedule_sender.models.models import Session


@dataclass(frozen=True)
class ScheduleSnapshot:
    sessions_by_source: dict[str, list[Session]]
    taken_at: datetime


def snapshot_to_json(snapshot: ScheduleSnapshot) -> str:
    """Convert schedule snapshot to JSON."""

    sessions = {}

    for source, source_sessions in snapshot.sessions_by_source.items():
        sessions[source] = []

        for session in source_sessions:
            sessions[source].append(
                {
                    "program": session.program,
                    "course": session.course,
                    "week": session.week,
                    "date": session.date.isoformat(),
                    "start": session.start.isoformat(),
                    "end": session.end.isoformat(),
                    "subject": session.subject,
                    "room": session.room,
                    "source": session.source,
                    "online_url": session.online_url,
                    "group": session.group,
                    "building": session.building,
                }
            )

    data = {
        "version": 1,
        "taken_at": snapshot.taken_at.isoformat(),
        "sessions_by_source": sessions,
    }

    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
    )


def snapshot_from_json(text: str) -> ScheduleSnapshot:
    """Restore schedule snapshot from JSON."""

    try:
        data = json.loads(text)

        if data.get("version") != 1:
            raise ValueError("Unsupported snapshot version")

        sessions_by_source = {}

        for source, source_sessions in data["sessions_by_source"].items():
            sessions_by_source[source] = []

            for item in source_sessions:
                session = Session(
                    program=item["program"],
                    course=item["course"],
                    week=item["week"],
                    date=date.fromisoformat(item["date"]),
                    start=time.fromisoformat(item["start"]),
                    end=time.fromisoformat(item["end"]),
                    subject=item["subject"],
                    room=item["room"],
                    source=item["source"],
                    online_url=item.get("online_url"),
                    group=item.get("group"),
                    building=item.get("building"),
                )

                sessions_by_source[source].append(session)

        return ScheduleSnapshot(
            sessions_by_source=sessions_by_source,
            taken_at=datetime.fromisoformat(data["taken_at"]),
        )

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError("Invalid schedule snapshot JSON") from error

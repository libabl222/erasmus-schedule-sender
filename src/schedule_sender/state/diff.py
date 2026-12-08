
import re
from dataclasses import dataclass
from typing import Literal

from schedule_sender.models.models import Session
from schedule_sender.state.serialization import ScheduleSnapshot


@dataclass(frozen=True)
class Change:
    kind: Literal["added", "removed", "changed"]
    before: Session | None
    after: Session | None


def normalize(value: str) -> str:
    """Normalize text for comparison."""
    return re.sub(r"\s+", " ", value).strip().casefold()


def session_key(session: Session) -> tuple:
    """Create unique key for a session."""
    return (
        normalize(session.program),
        session.course,
        normalize(session.subject),
        session.group,
        session.date,
        session.start,
    )


def sort_key(change: Change) -> tuple:
    """Create deterministic sort key for changes."""
    session = change.after or change.before

    return (
        session.date,
        session.start,
        normalize(session.subject),
        normalize(session.program),
        session.course,
        session.group or "",
        change.kind,
        session.room or "",
        session.building or "",
        session.source,
    )


def diff(
    old: ScheduleSnapshot | None,
    new: ScheduleSnapshot,
) -> list[Change]:
    """Compare two schedule snapshots."""

    if old is None:
        return []

    changes = []

    for source in sorted(new.sessions_by_source):
        new_sessions = new.sessions_by_source[source]
        old_sessions = old.sessions_by_source.get(source, [])

        old_map = {
            session_key(session): session
            for session in old_sessions
        }

        new_map = {
            session_key(session): session
            for session in new_sessions
        }

        for key in old_map.keys() - new_map.keys():
            changes.append(
                Change(
                    kind="removed",
                    before=old_map[key],
                    after=None,
                )
            )

        for key in new_map.keys() - old_map.keys():
            changes.append(
                Change(
                    kind="added",
                    before=None,
                    after=new_map[key],
                )
            )

        for key in old_map.keys() & new_map.keys():
            before = old_map[key]
            after = new_map[key]

            fields = (
                "end",
                "room",
                "building",
                "online_url",
            )

            if any(
                getattr(before, field) != getattr(after, field)
                for field in fields
            ):
                changes.append(
                    Change(
                        kind="changed",
                        before=before,
                        after=after,
                    )
                )

    return sorted(changes, key=sort_key)


from datetime import date, time

import pytest

from schedule_sender.models.models import Session


@pytest.fixture
def make_session():
    def _make_session(**overrides):
        values = {
            "program": "Fictional Informatics",
            "course": 2,
            "week": "W03",
            "date": date(2026, 10, 12),
            "start": time(9, 0),
            "end": time(10, 30),
            "subject": "Imaginary Algorithms",
            "room": "F-101",
            "source": "Fictional timetable",
            "online_url": None,
            "group": None,
            "building": None,
        }

        values.update(overrides)

        return Session(**values)

    return _make_session

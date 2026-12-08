
import os
import tempfile
from pathlib import Path
from typing import Protocol

from schedule_sender.state.serialization import (
    ScheduleSnapshot,
    snapshot_from_json,
    snapshot_to_json,
)


class StateStore(Protocol):

    def load(self) -> ScheduleSnapshot | None:
        ...

    def save(self, snapshot: ScheduleSnapshot) -> None:
        ...


class LocalStateStore:

    def __init__(self, path: Path):
        self.path = Path(path)

    def load(self) -> ScheduleSnapshot | None:

        if not self.path.exists():
            return None

        try:
            text = self.path.read_text(encoding="utf-8")
            return snapshot_from_json(text)

        except ValueError as error:
            raise ValueError(
                f"Cannot read state file {self.path}: {error}"
            ) from error

    def save(self, snapshot: ScheduleSnapshot) -> None:

        self.path.parent.mkdir(parents=True, exist_ok=True)

        text = snapshot_to_json(snapshot)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                delete=False,
                suffix=".tmp",
            ) as temp_file:

                temp_path = Path(temp_file.name)

                temp_file.write(text)
                temp_file.flush()
                os.fsync(temp_file.fileno())

            os.replace(temp_path, self.path)

        except OSError:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise

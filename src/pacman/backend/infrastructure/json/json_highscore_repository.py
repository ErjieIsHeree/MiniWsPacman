"""Highscore repository backed by a JSON file."""

import json
import sys
from pathlib import Path
from typing import override

from pydantic import ValidationError

from pacman.backend.domain.exceptions import (
    HighscoreSaveError,
    InvalidHighscoreError,
)
from pacman.backend.domain.repositories.highscore_repository import (
    HighscoreRepository,
)
from pacman.backend.domain.value_objects.highscore import Highscore
from pacman.backend.infrastructure.json.const.highscore_example import (
    HIGHSCORE_EXAMPLE,
)
from pacman.backend.infrastructure.json.file_reader import (
    FileReadError,
    read_small_text,
)
from pacman.backend.infrastructure.json.schemas.highscore import (
    highscore_entries_adapter,
)


class JsonHighscoreRepository(HighscoreRepository):
    """Store the highscore table in a JSON file."""

    @override
    def create_example(self, file_path: str) -> None:
        """Write an example highscore file with sample scores.

        Args:
            file_path: Path of the file to write.

        Raises:
            HighscoreSaveError: If the file can't be written.
        """
        try:
            _ = Path(file_path).write_text(HIGHSCORE_EXAMPLE, encoding="utf-8")
        except (OSError, ValueError) as err:
            raise HighscoreSaveError(
                f"Can't write '{file_path}': {err}"
            ) from err

    @override
    def create(self, file_path: str, highscores: Highscore) -> None:
        """Save a highscore table as a JSON list, best score first.

        Each entry is written as ``{"name": ..., "score": ...}`` and the
        previous content of the file is replaced.

        Args:
            file_path: Path of the file to write.
            highscores: Highscore table to save.

        Raises:
            HighscoreSaveError: If the file can't be written.
        """
        serializable_hs: list[dict[str, str | int]] = []

        # Turn the list[tuple[str, int]]
        # into list[dict["name": str, "score": int]]
        for hs in highscores.ordered():
            serializable_hs.append({"name": hs[0], "score": hs[1]})
        text = json.dumps(serializable_hs)
        try:
            _ = Path(file_path).write_text(text, encoding="utf-8")
        except (OSError, ValueError) as err:
            raise HighscoreSaveError(
                f"Can't write '{file_path}': {err}"
            ) from err

    @override
    def get(self, file_path: str) -> Highscore:
        """Return the highscore table stored in a JSON file.

        Entries with a wrong shape are skipped. If the file can't be
        read, is not a JSON list or breaks a highscore rule, a warning
        is printed and an empty table is returned.

        Args:
            file_path: Path of the file to read.

        Returns:
            The stored highscores, or an empty table on any error.
        """
        # Get the data out of file
        try:
            text = read_small_text(file_path)
        except FileReadError as err:
            print(
                (
                    f"[WARNING]: Can't read '{file_path}': {err}. "
                    "Using an empty highscore table."
                ),
                file=sys.stderr,
            )
            return Highscore()

        # Validate the data
        try:
            entries = highscore_entries_adapter.validate_json(text)
            data = tuple((e.name, e.score) for e in entries)
        except ValidationError as e:
            reason = e.errors()[0]["msg"]
            print(
                (
                    f"[WARNING]: '{file_path}': {reason}. "
                    "Using an empty highscore table."
                ),
                file=sys.stderr,
            )
            return Highscore()
        try:
            return Highscore(data)
        except InvalidHighscoreError as err:
            print(
                (
                    f"[WARNING]: '{file_path}': {err}. "
                    "Using an empty highscore table."
                ),
                file=sys.stderr,
            )
            return Highscore()

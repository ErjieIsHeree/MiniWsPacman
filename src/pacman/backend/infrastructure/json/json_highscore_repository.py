import json
from pathlib import Path
from typing import override

from pacman.backend.domain.repositories.highscore_repository import (
    HighscoreRepository,
)
from pacman.backend.domain.value_objects.highscore import Highscore
from pacman.backend.infrastructure.json.schemas.highscore import (
    highscore_entries_adapter,
)


class JsonHighscoreRepository(HighscoreRepository):
    # TODO Check cases: IOError
    @override
    def create(self, file_path: str, highscores: Highscore) -> None:
        serializable_hs: list[dict[str, str | int]] = []

        # Turn the list[tuple[str, int]] into list[dict["name": str, "score": int]]
        for hs in highscores.ordered():
            serializable_hs.append({"name": hs[0], "score": hs[1]})

        # Writes the new list into the file highscore.json
        path = Path(file_path)
        _ = path.write_text(json.dumps(serializable_hs))

    # TODO Check what happen when file type mismatch or too big file
    @override
    def get(self, file_path: str) -> Highscore:
        # Get the data out of file
        # TODO control file errors
        path = Path(file_path)
        text = path.read_text(encoding="utf-8")

        # Validate the data
        data: list[tuple[str, int]] = []
        try:
            entries = highscore_entries_adapter.validate_json(text)
            data = [(e.name, e.score) for e in entries]
        except Exception:
            print("[ERROR]: Invalid Highscore json content")
        return Highscore(data)

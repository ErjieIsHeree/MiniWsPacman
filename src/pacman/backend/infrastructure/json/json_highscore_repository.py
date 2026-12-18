import json
from pathlib import Path
from typing import override

from pydantic import TypeAdapter

from pacman.backend.domain.repositories.highscore_repository import (
    HighscoreRepository,
)
from pacman.backend.domain.value_objects.highscore import Highscore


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
        path = Path(file_path)
        text = path.read_text(encoding="utf-8")

        # Validate the data structure
        unsafe_datas: list[dict[str, int | str]] = TypeAdapter(
            list[dict[str, int | str]]
        ).validate_json(text)

        # Validate the data
        data: list[tuple[str, int]] = []
        for ud in unsafe_datas:
            if isinstance(ud["name"], str) and isinstance(
                ud["score"], int
            ):  # !! This raises an error if key doesnt exist
                data.append((ud["name"], ud["score"]))
            else:
                raise TypeError(
                    f"Invalid type in highscore.json: {ud['name']} - {ud['score']}"
                )
        return Highscore(data)

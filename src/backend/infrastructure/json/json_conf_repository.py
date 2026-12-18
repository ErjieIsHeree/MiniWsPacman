import json
from pathlib import Path
from typing import override

from pydantic import TypeAdapter

from src.backend.domain.repositories.conf_repository import ConfRepository
from src.backend.domain.value_objects.game_conf import GameConf
from src.backend.domain.value_objects.level_conf import LevelConf


class JsonConfRepository(ConfRepository):
    # TODO this function
    @override
    def create(self, file_path: str, game_conf: GameConf) -> None:
        """Return the game configuration.

        Returns:
            The configuration of the whole game.
        """

    # TODO this function
    @override
    def get(self, file_path: str) -> GameConf:
        """Return the highscore table.

        Returns:
            The stored highscores.
        """
        return GameConf()

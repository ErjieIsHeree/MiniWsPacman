"""Repository interface for the game configuration."""

from abc import ABC, abstractmethod

from pacman.backend.domain.value_objects.game_conf import GameConf


class ConfRepository(ABC):
    """Provide the game configuration.

    Implementations live in the infrastructure layer.
    """

    @abstractmethod
    def create(self, file_path: str, game_conf: GameConf) -> None:
        """Return the game configuration.

        Returns:
            The configuration of the whole game.
        """

    @abstractmethod
    def get(self, file_path: str) -> GameConf:
        """Return the highscore table.

        Returns:
            The stored highscores.
        """

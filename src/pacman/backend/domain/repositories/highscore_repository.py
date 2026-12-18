"""Repository interface for the highscore table."""

from abc import ABC, abstractmethod

from pacman.backend.domain.value_objects.highscore import Highscore


class HighscoreRepository(ABC):
    """Provide the highscore table.

    Implementations live in the infrastructure layer.
    """

    @abstractmethod
    def create(self, file_path: str, highscores: Highscore) -> None:
        """Return the game configuration.

        Returns:
            The configuration of the whole game.
        """

    @abstractmethod
    def get(self, file_path: str) -> Highscore:
        """Return the highscore table.

        Returns:
            The stored highscores.
        """

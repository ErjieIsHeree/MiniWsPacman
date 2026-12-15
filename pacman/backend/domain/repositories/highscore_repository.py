"""Repository interface for the highscore table."""

from abc import ABC, abstractmethod

from pacman.backend.domain.value_objects.highscore import Highscore


class HighscoreRepository(ABC):
    """Provide the highscore table.

    Implementations live in the infrastructure layer.
    """

    @abstractmethod
    def get(self) -> Highscore:
        """Return the highscore table.

        Returns:
            The stored highscores.
        """

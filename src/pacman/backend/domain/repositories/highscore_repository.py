"""Repository interface for the highscore table."""

from abc import ABC, abstractmethod

from pacman.backend.domain.value_objects.highscore import Highscore


class HighscoreRepository(ABC):
    """Load and save the highscore table.

    Implementations live in the infrastructure layer.
    """

    @abstractmethod
    def create_example(self, file_path: str) -> None:
        """Write an example highscore file with sample scores.

        Args:
            file_path: Path of the file to write.

        Raises:
            HighscoreSaveError: If the file can't be written.
        """

    @abstractmethod
    def create(self, file_path: str, highscores: Highscore) -> None:
        """Save a highscore table, replacing the content of the file.

        Args:
            file_path: Path of the file to write.
            highscores: Highscore table to save.

        Raises:
            HighscoreSaveError: If the file can't be written.
        """

    @abstractmethod
    def get(self, file_path: str) -> Highscore:
        """Return the highscore table stored in a file.

        An unreadable or invalid file gives an empty table, with a
        warning.

        Args:
            file_path: Path of the file to read.

        Returns:
            The stored highscores.
        """

"""Repository interface for the game configuration."""

from abc import ABC, abstractmethod

from pacman.backend.domain.value_objects.game_conf import GameConf


class ConfRepository(ABC):
    """Load the game configuration and write an example of it.

    Implementations live in the infrastructure layer.
    """

    @abstractmethod
    def create_example(self, file_path: str) -> None:
        """Write an example configuration file with default values.

        Args:
            file_path: Path of the file to write.

        Raises:
            ConfigSaveError: If the file can't be written.
        """

    @abstractmethod
    def get(self, file_path: str) -> GameConf:
        """Return the game configuration stored in a file.

        Missing or invalid values are replaced by their defaults, with a
        warning.

        Args:
            file_path: Path of the file to read.

        Returns:
            The configuration of the whole game.

        Raises:
            InvalidConfigError: If the default configuration itself
                breaks a game rule.
        """

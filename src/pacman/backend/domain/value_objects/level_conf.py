"""Level configuration value object and its validation rules."""

from dataclasses import dataclass

from pacman.backend.domain.exceptions import InvalidConfigError, check_max_min


@dataclass(frozen=True)
class LevelConf:
    """Configuration of a single level.

    Immutable: build a new instance to change any value.

    Attributes:
        width: Maze width, in cells.
        height: Maze height, in cells.
        pacgums: Number of pacgums placed in the maze.
        max_time: Time limit of the level, in seconds.
        seed: Seed used to generate the maze of this level.
    """

    # Own rules
    MAX_WIDTH: int = 0
    MIN_WIDTH: int = 0
    MAX_HEIGHT: int = 0
    MIN_HEIGHT: int = 0
    MIN_PACGUMS: int = 0
    MAX_PACGUMS: int = 0
    MAX_MAX_TIME: int = 0
    MIN_MAX_TIME: int = 0
    MAX_SEED: int = 0
    MIN_SEED: int = 0
    # Own rules

    # TODO MAKE VALIDATION FOR EVERY SINGLE DATA
    width: int = 20
    height: int = 20
    pacgums: int = 42
    max_time: int = 90
    seed: int = 42  # !! Must be 42 for level 1

    def __post_init__(self) -> None:
        """Validate the level invariants.

        No checks yet: the limits are still to be defined.
        """
        check_max_min(
            "Width",
            self.width,
            self.MIN_WIDTH,
            self.MAX_WIDTH,
            InvalidConfigError,
        )
        check_max_min(
            "Height",
            self.height,
            self.MIN_HEIGHT,
            self.MAX_HEIGHT,
            InvalidConfigError,
        )
        check_max_min(
            "Pacgums",
            self.pacgums,
            self.MIN_PACGUMS,
            self.MAX_PACGUMS,
            InvalidConfigError,
        )
        check_max_min(
            "Max time",
            self.max_time,
            self.MIN_MAX_TIME,
            self.MAX_MAX_TIME,
            InvalidConfigError,
        )
        check_max_min(
            "Seed", self.seed, self.MIN_SEED, self.MAX_SEED, InvalidConfigError
        )

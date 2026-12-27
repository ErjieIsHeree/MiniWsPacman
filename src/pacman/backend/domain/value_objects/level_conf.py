"""Level configuration value object and its validation rules."""

from dataclasses import dataclass

from pacman.backend.domain.exceptions import InvalidConfigError, check_max_min


@dataclass(frozen=True)
class LevelConf:
    """Configuration of a single level.

    Immutable: build a new instance to change any value.

    Attributes:
        MAX_WIDTH: Biggest maze width, in cells.
        MIN_WIDTH: Smallest maze width, in cells.
        MAX_HEIGHT: Biggest maze height, in cells.
        MIN_HEIGHT: Smallest maze height, in cells.
        MIN_PACGUMS: Fewest pacgums a level can have.
        MAX_PACGUMS: Most pacgums a level can have.
        MAX_MAX_TIME: Longest time limit, in seconds.
        MIN_MAX_TIME: Shortest time limit, in seconds.
        MAX_SEED: Biggest seed allowed.
        MIN_SEED: Smallest seed allowed.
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
    seed: int = 42  # !! Maybe delete this one

    def __post_init__(self) -> None:
        """Validate the level invariants.

        Raises:
            InvalidConfigError: If the width, height, pacgums, time limit
                or seed are out of their limits.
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

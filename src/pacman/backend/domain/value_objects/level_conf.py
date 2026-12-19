"""Level configuration value object and its validation rules."""

from dataclasses import dataclass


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

    # TODO MAKE VALIDATION FOR EVERY SINGLE DATA
    # !! Missing or invalid values, clamp to safe defaults
    width: int = 20
    height: int = 20
    pacgums: int = 42
    max_time: int = 90
    seed: int = 42  # Must be 42 for level 1

    def __post_init__(self) -> None:
        """Validate the level invariants.

        No checks yet: the limits are still to be defined.
        """

"""Game-wide configuration value object and its validation rules."""

from dataclasses import dataclass, field
from typing import ClassVar

from pacman.backend.domain.exceptions import InvalidConfigError
from pacman.backend.domain.value_objects.level_conf import LevelConf


def _check_min(name: str, value: int, min_value: int) -> None:
    """Check that a configuration value reaches its minimum.

    Args:
        name: Name of the value, shown in the error message.
        value: Value to check.
        min_value: Smallest allowed value.

    Raises:
        InvalidConfigError: If ``value`` is under ``min_value``.
    """
    if value < min_value:
        raise InvalidConfigError(
            f"{name} can't be under {min_value} ({value})."
        )


@dataclass(frozen=True)
class GameConf:
    """Configuration of the whole game.

    Immutable: build a new instance to change any value.

    Attributes:
        MIN_LEVELS: Smallest number of levels a game can have.
        MIN_POINTS_PER_PACGUM: Smallest score for eating a pacgum.
        MIN_POINTS_PER_SUPER_PACGUM: Smallest score for eating a
            super-pacgum.
        MIN_POINTS_PER_GHOST: Smallest score for eating a ghost.
        highscore_filename: Name of the file that stores the highscores.
        level_conf_defaults: Level settings used when a level has no
            specific entry in ``level_conf``.
        level_conf: Level settings by level number, as a string key.
        levels: Total number of levels in the game.
        lives: Number of lives the player starts with.
        points_per_pacgum: Score earned by eating a pacgum.
        points_per_super_pacgum: Score earned by eating a super-pacgum.
        points_per_ghost: Score earned by eating an edible ghost.
    """

    # Subject rules
    MIN_LEVELS: ClassVar[int] = 10
    MIN_POINTS_PER_PACGUM: ClassVar[int] = 0
    MIN_POINTS_PER_SUPER_PACGUM: ClassVar[int] = 0
    MIN_POINTS_PER_GHOST: ClassVar[int] = 0
    # Subject rules

    # TODO MAKE VALIDATION FOR EVERY SINGLE DATA
    # !! Missing or invalid values, clamp to safe defaults
    highscore_filename: str = "highscore.json"
    level_conf_defaults: LevelConf = field(default_factory=LevelConf)
    level_conf: dict[str, LevelConf] = field(
        default_factory=lambda: {"1": LevelConf()}
    )
    levels: int = 15
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200

    def __post_init__(self) -> None:
        """Validate the game configuration invariants.

        Raises:
            InvalidConfigError: If there are fewer than 10 levels or any
                score per item is negative.
        """

        # Subject rules
        _check_min("Levels", self.levels, self.MIN_LEVELS)
        _check_min(
            "Pacgum points", self.points_per_pacgum, self.MIN_POINTS_PER_PACGUM
        )
        _check_min(
            "Super-Pacgum points",
            self.points_per_super_pacgum,
            self.MIN_POINTS_PER_SUPER_PACGUM,
        )
        _check_min(
            "Ghosts points", self.points_per_ghost, self.MIN_POINTS_PER_GHOST
        )
        # Own rules

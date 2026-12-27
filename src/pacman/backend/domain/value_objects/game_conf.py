"""Game-wide configuration value object and its validation rules."""

import sys
from dataclasses import dataclass, field
from typing import ClassVar

from pacman.backend.domain.exceptions import InvalidConfigError, check_max_min
from pacman.backend.domain.value_objects.level_conf import LevelConf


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
        MAX_LEVELS: Biggest number of levels a game can have.
        MAX_POINTS_PER_PACGUM: Biggest score for eating a pacgum.
        MAX_POINTS_PER_SUPER_PACGUM: Biggest score for eating a
            super-pacgum.
        MAX_POINTS_PER_GHOST: Biggest score for eating a ghost.
        MAX_LIVES: Biggest number of lives the player can start with.
        MIN_LIVES: Smallest number of lives the player can start with.
        HIGHSCORES_FILENAME_MIN_LENGHT: Fewest characters allowed in
            ``highscore_filename``.
        HIGHSCORES_FILENAME_MAX_LENGHT: Most characters allowed in
            ``highscore_filename``.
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
    # Own rules TODO Test and define
    MAX_LEVELS: ClassVar[int] = 0
    MAX_POINTS_PER_PACGUM: ClassVar[int] = 0
    MAX_POINTS_PER_SUPER_PACGUM: ClassVar[int] = 0
    MAX_POINTS_PER_GHOST: ClassVar[int] = 0
    MAX_LIVES: int = 0
    MIN_LIVES: int = 0
    HIGHSCORES_FILENAME_MIN_LENGHT: int = 0
    HIGHSCORES_FILENAME_MAX_LENGHT: int = 0
    # Own rules

    # TODO validar casos (nombre extraño, largo)
    highscore_filename: str = "highscore.json"
    level_conf_defaults: LevelConf = field(default_factory=LevelConf)
    # TODO validar str de este dict de abajo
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

        A level number of ``level_conf`` that is not between 1 and
        ``levels`` only prints a warning.

        Raises:
            InvalidConfigError: If a key of ``level_conf`` is not a
                number, or if the lives, the length of the file name, the
                levels or any score per item are out of their limits.
        """

        for level_str in self.level_conf:
            try:
                level = int(level_str)
            except ValueError as err:
                raise InvalidConfigError(
                    f"level_conf: {level_str!r} is not a level number."
                ) from err
            if not 1 <= level <= self.levels:
                print(
                    f"[WARNING] level_conf: level {level} does not exist "
                    f"(valid levels: 1 to {self.levels}). Its settings will "
                    "be ignored.",
                    file=sys.stderr,
                )

        check_max_min(
            "Lives",
            self.lives,
            self.MIN_LIVES,
            self.MAX_LIVES,
            InvalidConfigError,
        )
        check_max_min(
            "Highscores file name",
            len(self.highscore_filename),
            self.HIGHSCORES_FILENAME_MIN_LENGHT,
            self.HIGHSCORES_FILENAME_MAX_LENGHT,
            InvalidConfigError,
        )
        check_max_min(
            "Levels",
            self.levels,
            self.MIN_LEVELS,
            self.MAX_LEVELS,
            InvalidConfigError,
        )
        check_max_min(
            "Pacgum points",
            self.points_per_pacgum,
            self.MIN_POINTS_PER_PACGUM,
            self.MAX_POINTS_PER_PACGUM,
            InvalidConfigError,
        )
        check_max_min(
            "Super-Pacgum points",
            self.points_per_super_pacgum,
            self.MIN_POINTS_PER_SUPER_PACGUM,
            self.MAX_POINTS_PER_SUPER_PACGUM,
            InvalidConfigError,
        )
        check_max_min(
            "Ghosts points",
            self.points_per_ghost,
            self.MIN_POINTS_PER_GHOST,
            self.MAX_POINTS_PER_GHOST,
            InvalidConfigError,
        )

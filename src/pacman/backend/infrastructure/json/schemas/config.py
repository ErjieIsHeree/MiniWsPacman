"""Shape of the JSON configuration file.

Every field is optional: ``None`` means "not given (or dropped because
it was invalid)", so the domain default is used. Default values and
limits are defined in the domain: here they are only read.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from pacman.backend.domain.value_objects import GameConf, LevelConf


class LevelConfigEntrySchema(BaseModel):
    """Settings of one level, as written in the configuration file.

    Attributes:
        model_config: Pydantic settings. Types are not converted.
        width: Maze width, in cells.
        height: Maze height, in cells.
        pacgums: Number of pacgums placed in the maze.
        max_time: Time limit of the level, in seconds.
        seed: Seed used to generate the maze.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    width: int | None = Field(
        default=None,
        ge=LevelConf.MIN_WIDTH,
        le=LevelConf.MAX_WIDTH
        )
    height: int | None = Field(
        default=None,
        ge=LevelConf.MIN_HEIGHT,
        le=LevelConf.MAX_HEIGHT
        )
    pacgums: int | None = Field(
        default=None,
        ge=LevelConf.MIN_PACGUMS,
        le=LevelConf.MAX_PACGUMS
        )
    max_time: int | None = Field(
        default=None,
        ge=LevelConf.MIN_MAX_TIME,
        le=LevelConf.MAX_MAX_TIME
        )
    seed: int | None = Field(
        default=None,
        ge=LevelConf.MIN_SEED,
        le=LevelConf.MAX_SEED
        )


class ConfigEntrySchema(BaseModel):
    """Whole configuration file, as written by the user.

    Attributes:
        model_config: Pydantic settings. Types are not converted.
        highscore_filename: Name of the file that stores the highscores.
        levels: Total number of levels in the game.
        lives: Number of lives the player starts with.
        points_per_pacgum: Score earned by eating a pacgum.
        points_per_super_pacgum: Score earned by eating a super-pacgum.
        points_per_ghost: Score earned by eating an edible ghost.
        level_conf_defaults: Settings of the levels without their own
            entry in ``level_conf``.
        level_conf: Level settings by level number, as a string key.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    highscore_filename: str | None = Field(
        default=None,
        max_length=GameConf.HIGHSCORES_FILENAME_MAX_LENGHT,
        min_length=GameConf.HIGHSCORES_FILENAME_MIN_LENGHT
        )
    levels: int | None = Field(
        default=None,
        ge=GameConf.MIN_LEVELS,
        le=GameConf.MAX_LEVELS
        )
    lives: int | None = Field(
        default=None,
        ge=GameConf.MIN_LIVES,
        le=GameConf.MAX_LIVES
        )
    points_per_pacgum: int | None = Field(
        default=None,
        ge=GameConf.MIN_POINTS_PER_PACGUM,
        le=GameConf.MAX_POINTS_PER_PACGUM
        )
    points_per_super_pacgum: int | None = Field(
        default=None,
        ge=GameConf.MIN_POINTS_PER_SUPER_PACGUM,
        le=GameConf.MAX_POINTS_PER_SUPER_PACGUM
        )
    points_per_ghost: int | None = Field(
        default=None,
        ge=GameConf.MIN_POINTS_PER_GHOST,
        le=GameConf.MAX_POINTS_PER_GHOST
        )
    level_conf_defaults: LevelConfigEntrySchema | None = Field(
        default=None)
    level_conf: dict[str, LevelConfigEntrySchema] | None = Field(
        default=None)


config_entries_adapter: TypeAdapter[ConfigEntrySchema] = TypeAdapter(
    ConfigEntrySchema
)
raw_config_adapter: TypeAdapter[dict[str, object]] = TypeAdapter(
    dict[str, object]
)

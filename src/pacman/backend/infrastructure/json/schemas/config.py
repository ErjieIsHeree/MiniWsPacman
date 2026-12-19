"""Shape of the JSON configuration file.

Every field is optional: ``None`` means "not given (or dropped because
it was invalid)", so the domain default is used. Default values and
game rules live only in the domain, never here.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from pacman.backend.domain.value_objects import GameConf, LevelConf


class LevelConfigEntrySchema(BaseModel):
    """Settings of one level, as written in the configuration file."""

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    width: int | None = Field(
        default=None,
        ge=LevelConf.MAX_WIDTH,
        le=LevelConf.MAX_WIDTH
        )
    height: int | None = Field(
        default=None,
        ge=LevelConf.MAX_HEIGHT,
        le=LevelConf.MIN_HEIGHT
        )
    pacgums: int | None = Field(
        default=None,
        ge=LevelConf.MAX_PACGUMS,
        le=LevelConf.MIN_PACGUMS
        )
    max_time: int | None = Field(
        default=None,
        ge=LevelConf.MAX_MAX_TIME,
        le=LevelConf.MIN_MAX_TIME
        )
    seed: int | None = Field(
        default=None,
        ge=LevelConf.MAX_SEED,
        le=LevelConf.MIN_SEED
        )


class ConfigEntrySchema(BaseModel):
    """Whole configuration file, as written by the user."""

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    highscore_filename: str | None = Field(
        default=None,
        max_length=GameConf.HIGHSCORES_FILENAME_MAX_LENGHT,
        min_length=GameConf.HIGHSCORES_FILENAME_MIN_LENGHT
        )
    levels: int | None = Field(
        default=None,
        ge=GameConf.MAX_LEVELS,
        le=GameConf.MIN_LEVELS
        )
    lives: int | None = Field(
        default=None,
        ge=GameConf.MAX_LIVES,
        le=GameConf.MIN_LIVES
        )
    points_per_pacgum: int | None = Field(
        default=None,
        ge=GameConf.MAX_POINTS_PER_PACGUM,
        le=GameConf.MIN_POINTS_PER_PACGUM
        )
    points_per_super_pacgum: int | None = Field(
        default=None,
        ge=GameConf.MAX_POINTS_PER_SUPER_PACGUM,
        le=GameConf.MIN_POINTS_PER_SUPER_PACGUM
        )
    points_per_ghost: int | None = Field(
        default=None,
        ge=GameConf.MAX_POINTS_PER_GHOST,
        le=GameConf.MIN_POINTS_PER_GHOST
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

"""Shape of the JSON configuration file.

Every field is optional: ``None`` means "not given (or dropped because
it was invalid)", so the domain default is used. Default values and
game rules live only in the domain, never here.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, TypeAdapter


class LevelConfigEntrySchema(BaseModel):
    """Settings of one level, as written in the configuration file."""

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    width: int | None = None
    height: int | None = None
    pacgums: int | None = None
    max_time: int | None = None
    seed: int | None = None


class ConfigEntrySchema(BaseModel):
    """Whole configuration file, as written by the user."""

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)

    highscore_filename: str | None = None
    levels: int | None = None
    lives: int | None = None
    points_per_pacgum: int | None = None
    points_per_super_pacgum: int | None = None
    points_per_ghost: int | None = None
    level_conf_defaults: LevelConfigEntrySchema | None = None
    level_conf: dict[str, LevelConfigEntrySchema] | None = None


config_entries_adapter: TypeAdapter[ConfigEntrySchema] = TypeAdapter(
    ConfigEntrySchema
)
raw_config_adapter: TypeAdapter[dict[str, object]] = TypeAdapter(
    dict[str, object]
)

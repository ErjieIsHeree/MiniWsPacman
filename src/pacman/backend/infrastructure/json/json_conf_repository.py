"""Configuration repository backed by a JSON file with comments."""

import sys
from dataclasses import replace
from pathlib import Path
from typing import cast, override

from pydantic import BaseModel, ValidationError

from pacman.backend.domain.exceptions import (
    ConfigSaveError,
    InvalidConfigError,
)
from pacman.backend.domain.repositories.conf_repository import ConfRepository
from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.backend.domain.value_objects.level_conf import LevelConf
from pacman.backend.infrastructure.json.const.config_example import (
    CONFIG_EXAMPLE,
)
from pacman.backend.infrastructure.json.file_reader import (
    FileReadError,
    read_small_text,
)
from pacman.backend.infrastructure.json.schemas.config import (
    ConfigEntrySchema,
    config_entries_adapter,
    raw_config_adapter,
)


# TODO Check this amazing function from AI
def _to_game_conf(entries: ConfigEntrySchema) -> GameConf:
    """Build the domain config, using domain defaults for missing values.

    Each level in ``level_conf`` starts from ``level_conf_defaults`` and
    only overrides the values it gives.

    Args:
        entries: Validated content of the configuration file.

    Returns:
        The configuration of the whole game.

    Raises:
        InvalidConfigError: If a value breaks a game rule.
    """
    level_defaults = LevelConf()
    if entries.level_conf_defaults is not None:
        level_defaults = replace(
            level_defaults,
            **entries.level_conf_defaults.model_dump(exclude_none=True),
        )

    values = entries.model_dump(
        exclude_none=True, exclude={"level_conf_defaults", "level_conf"}
    )
    values["level_conf_defaults"] = level_defaults
    if entries.level_conf is not None:
        values["level_conf"] = {
            num: replace(level_defaults, **level.model_dump(exclude_none=True))
            for num, level in entries.level_conf.items()
        }
    return GameConf(**values)


# TODO Check this amazing function from AI
def _drop_key(data: dict[str, object], loc: tuple[int | str, ...]) -> None:
    """Remove the value at ``loc`` so its domain default is used.

    Args:
        data: Raw configuration, changed in place.
        loc: Path to the value, as given by a pydantic error, such as
            ``("level_conf", "5", "width")``.
    """
    node = data
    for key in loc[:-1]:
        node = cast(dict[str, object], node[str(key)])
    del node[str(loc[-1])]


# TODO Check this amazing function from AI
def _warn_missing(model: BaseModel, prefix: str = "") -> None:
    """Warn about every field without a valid value, so its default is used.

    Args:
        model: Validated part of the configuration to check.
        prefix: Text put before each field name in the warning, to show
            where the field is, such as ``"level_conf_defaults."``.
    """
    for name in type(model).model_fields:
        if getattr(model, name) is None:
            print(
                (
                    f"[WARNING]: Config {prefix}{name}: no valid value given."
                    " Using default."
                ),
                file=sys.stderr,
            )


class JsonConfRepository(ConfRepository):
    """Store the game configuration in a JSON file with comments.

    Lines starting with ``#`` are comments and are ignored.
    """

    @override
    def create_example(self, file_path: str) -> None:
        """Write an example configuration file, with a comment per key.

        Args:
            file_path: Path of the file to write.

        Raises:
            ConfigSaveError: If the file can't be written.
        """
        try:
            _ = Path(file_path).write_text(CONFIG_EXAMPLE, encoding="utf-8")
        except (OSError, ValueError) as err:
            raise ConfigSaveError(f"Can't write '{file_path}': {err}") from err

    @override
    def get(self, file_path: str) -> GameConf:
        """Return the game configuration stored in a JSON file.

        Lines starting with ``#`` are ignored. Every missing or invalid
        value is reported with a warning and replaced by its default. If
        the file can't be read or the result breaks a game rule, the
        whole default configuration is used.

        Args:
            file_path: Path of the file to read.

        Returns:
            The configuration of the whole game.

        Raises:
            InvalidConfigError: If the default configuration itself
                breaks a game rule.
        """
        # Get text from json
        try:
            text = read_small_text(file_path)
        except FileReadError as err:
            print(
                f"[WARNING]: Can't read '{file_path}': {err}. Using default.",
                file=sys.stderr,
            )
            return GameConf()

        # Blank out comments, keeping line numbers
        txt_no_cmts: str = "\n".join(
            "" if line.lstrip().startswith("#") else line
            for line in text.splitlines()
        )

        # Validate JSON structure and warn if it is invalid
        try:
            data = raw_config_adapter.validate_json(txt_no_cmts)
        except ValidationError as e:
            reason = e.errors()[0]["msg"]
            print(
                f"[WARNING]: '{file_path}': {reason}. Using default.",
                file=sys.stderr,
            )
            return GameConf()

        # Warn about invalid data
        try:
            entries = config_entries_adapter.validate_python(data)
        except ValidationError as e:
            for issue in e.errors():
                key_path = ".".join(str(part) for part in issue["loc"])
                print(
                    f"[WARNING]: Config {key_path}: {issue['msg']}.",
                    file=sys.stderr,
                )
                _drop_key(data, issue["loc"])
            entries = config_entries_adapter.validate_python(data)

        # Warn about missing data
        _warn_missing(entries)
        if entries.level_conf_defaults is not None:
            _warn_missing(entries.level_conf_defaults, "level_conf_defaults.")
        try:
            return _to_game_conf(entries)
        except InvalidConfigError as err:
            print(
                f"[WARNING]: Config: {err} Using default.",
                file=sys.stderr,
            )
            return GameConf()

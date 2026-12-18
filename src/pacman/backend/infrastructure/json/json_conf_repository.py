import logging
from dataclasses import replace
from pathlib import Path
from typing import cast, override

from pydantic import ValidationError

from pacman.backend.domain.repositories.conf_repository import ConfRepository
from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.backend.domain.value_objects.level_conf import LevelConf
from pacman.backend.infrastructure.exceptions import ConfigUnavailableError
from pacman.backend.infrastructure.json.schemas.config import (
    ConfigEntrySchema,
    config_entries_adapter,
    raw_config_adapter,
)


# TODO Check this amazing function from AI
def _to_game_conf(entries: ConfigEntrySchema) -> GameConf:
    """Build the domain config, using domain defaults for missing values."""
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


def _drop_key(data: dict[str, object], loc: tuple[int | str, ...]) -> None:
    """Remove the value at ``loc`` so its domain default is used."""
    node = data
    for key in loc[:-1]:
        node = cast(dict[str, object], node[str(key)])
    del node[str(loc[-1])]


class JsonConfRepository(ConfRepository):
    # TODO this function
    @override
    def create(self, file_path: str, game_conf: GameConf) -> None:
        """Return the game configuration.

        Returns:
            The configuration of the whole game.
        """

    @override
    def get(self, file_path: str) -> GameConf:
        # Get text from json
        # TODO control file errors
        try:
            text = Path(file_path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            raise ConfigUnavailableError(
                f"Can't read '{file_path}': {err}"
            ) from err

        # Clear comments
        txt_no_cmts: str = "\n".join(
            line
            for line in text.splitlines()
            if not line.lstrip().startswith("#")
        )

        # Validate data
        try:
            data = raw_config_adapter.validate_json(txt_no_cmts)
        except ValidationError as err:
            raise ConfigUnavailableError(
                f"'{file_path}' is not a JSON object"
            ) from err
        try:
            entries = config_entries_adapter.validate_python(data)
        except ValidationError as e:
            for err in e.errors():
                key_path = ".".join(str(part) for part in err["loc"])
                logging.warning(
                    "Config %s: %s. Using default.", key_path, err["msg"]
                )
                _drop_key(data, err["loc"])
            entries = config_entries_adapter.validate_python(data)
        return _to_game_conf(entries)

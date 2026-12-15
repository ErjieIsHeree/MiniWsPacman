"""Immutable domain objects defined only by their values."""

from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.backend.domain.value_objects.level_conf import LevelConf

__all__: list[str] = ["GameConf", "LevelConf"]

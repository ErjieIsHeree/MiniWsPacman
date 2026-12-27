"""Domain layer: game rules, value objects and repository interfaces."""

# from pacman.backend.domain.entities
# from pacman.backend.domain.repositories
from pacman.backend.domain.exceptions import (
    ConfigSaveError,
    HighscoreSaveError,
    InvalidConfigError,
    InvalidHighscoreError,
    MazeGenerationError,
)
from pacman.backend.domain.value_objects import GameConf, LevelConf

__all__: list[str] = [
    "ConfigSaveError",
    "GameConf",
    "HighscoreSaveError",
    "InvalidConfigError",
    "InvalidHighscoreError",
    "LevelConf",
    "MazeGenerationError",
]

"""Functions the frontend uses to load the data of the game.

Loading errors are printed to the console and replaced by default values
when possible.
"""

import sys

from pacman.backend.application.use_cases.game_load_f import GameLoad
from pacman.backend.domain.exceptions import MazeGenerationError
from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.backend.domain.value_objects.highscore import Highscore
from pacman.backend.domain.value_objects.level_conf import LevelConf
from pacman.backend.infrastructure.json.json_conf_repository import (
    JsonConfRepository,
)
from pacman.backend.infrastructure.json.json_highscore_repository import (
    JsonHighscoreRepository,
)

g_load = GameLoad(
    conf_repo=JsonConfRepository(),
    hs_repo=JsonHighscoreRepository()
    )


def load_config(file_path: str) -> GameConf:
    """Return the game configuration stored in a file.

    Args:
        file_path: Path of the configuration file.

    Returns:
        The configuration of the whole game.

    Raises:
        ConfigSaveError: If the example file, used when the configuration
            can't be loaded, can't be written.
        InvalidConfigError: If the example file breaks a game rule.
    """
    return g_load.get_config(file_path)


def load_maze(level_conf: LevelConf, random: bool) -> str:
    """Generate the maze of a level.

    If the generator fails, the error is printed.

    Args:
        level_conf: Settings of the level: size and seed of the maze.
        random: Whether to use a random seed instead of the one in
            ``level_conf``.

    Returns:
        The result of the generator, or an empty string if it fails.
    """
    try:
        return g_load.get_maze(level_conf, random)
    except MazeGenerationError as err:
        print(f"[ERROR]: {err}", file=sys.stderr)
        return ""


def load_highscore(game_conf: GameConf) -> Highscore:
    """Return the highscore table of the game.

    Args:
        game_conf: Game configuration, with the name of the highscore
            file.

    Returns:
        The stored highscores.

    Raises:
        HighscoreSaveError: If the example file, used when the table
            can't be loaded, can't be written.
    """
    return g_load.get_highscore(game_conf)

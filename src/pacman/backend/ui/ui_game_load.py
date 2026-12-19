from pacman.backend.application.use_cases.game_load_f import GameLoad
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


"""Every exception is handled cleanly with error messages to the console
and taking default values in case it happens"""


def load_config(file_path: str) -> GameConf:
    return g_load.get_config(file_path)


def load_maze(level_conf: LevelConf) -> str:
    """This one could return an empty string if the maze loader fails."""
    return g_load.get_maze(level_conf)


def load_highscore(game_conf: GameConf) -> Highscore:
    return g_load.get_highscore(game_conf)

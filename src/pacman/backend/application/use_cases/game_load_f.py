"""Use case that provides the game configuration."""

import random
import sys

# This probably shouldnt be here, but Im kinda lazy to add another infra
from mazegenerator import MazeGenerator

from pacman.backend.domain.repositories.conf_repository import ConfRepository
from pacman.backend.domain.repositories.highscore_repository import (
    HighscoreRepository,
)
from pacman.backend.domain.value_objects.game_conf import GameConf, LevelConf
from pacman.backend.domain.value_objects.highscore import Highscore


class GameLoad:
    # TODO Define min and max seeds
    MIN_SEED: int = 0
    MAX_SEED: int = 0

    def __init__(
        self, conf_repo: ConfRepository, hs_repo: HighscoreRepository
    ):
        self.conf_repo = conf_repo
        self.hs_repo = hs_repo
        self.rng = random

    def get_config(self, file_path: str) -> GameConf:
        try:
            return self.conf_repo.get(file_path)
        except Exception as err:
            # TODO create specific exception
            print(err, file=sys.stderr)
            self.conf_repo.create_example("config.json")
            return self.conf_repo.get("config.json")

    def get_maze(self, level_conf: LevelConf, random: bool) -> str:
        try:
            return MazeGenerator(
                size=(level_conf.width, level_conf.height),
                seed=(
                    level_conf.seed
                    if not random
                    else self.rng.randint(self.MIN_SEED, self.MAX_SEED)
                ),
            ).generate(level_conf.seed)
        except Exception as err:
            # TODO create specific exception
            print(err, file=sys.stderr)
            return ""

    def get_highscore(self, game_config: GameConf) -> Highscore:
        try:
            return self.hs_repo.get(game_config.highscore_filename)
        except Exception as err:
            # TODO create specific exception
            print(err, file=sys.stderr)
            self.hs_repo.create_example(game_config.highscore_filename)
            return self.hs_repo.get(game_config.highscore_filename)

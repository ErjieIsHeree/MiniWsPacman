"""Use case that loads the configuration, mazes and highscores."""

import random
import sys

# This probably shouldnt be here, but Im kinda lazy to add another infra
from mazegenerator import MazeGenerator

from pacman.backend.domain.exceptions import (
    InvalidConfigError,
    InvalidHighscoreError,
    MazeGenerationError,
)
from pacman.backend.domain.repositories.conf_repository import ConfRepository
from pacman.backend.domain.repositories.highscore_repository import (
    HighscoreRepository,
)
from pacman.backend.domain.value_objects.game_conf import GameConf, LevelConf
from pacman.backend.domain.value_objects.highscore import Highscore


class GameLoad:
    """Load everything the game needs before starting.

    Attributes:
        MIN_SEED: Smallest random seed for a maze.
        MAX_SEED: Biggest random seed for a maze.
        conf_repo: Repository of the game configuration.
        hs_repo: Repository of the highscore table.
        rng: Generator of random numbers used for the seeds.
    """

    # TODO Define min and max seeds
    MIN_SEED: int = 0
    MAX_SEED: int = 0

    def __init__(
        self, conf_repo: ConfRepository, hs_repo: HighscoreRepository
    ):
        """Create the use case.

        Args:
            conf_repo: Repository of the game configuration.
            hs_repo: Repository of the highscore table.
        """
        self.conf_repo = conf_repo
        self.hs_repo = hs_repo
        self.rng = random

    def get_config(self, file_path: str) -> GameConf:
        """Return the game configuration stored in a file.

        If it can't be loaded, the error is printed, ``config.json`` is
        overwritten with the example configuration and that one is loaded.

        Args:
            file_path: Path of the configuration file.

        Returns:
            The configuration of the whole game.

        Raises:
            ConfigSaveError: If the example file can't be written.
            InvalidConfigError: If the example file breaks a game rule.
        """
        try:
            return self.conf_repo.get(file_path)
        except InvalidConfigError as err:
            print(err, file=sys.stderr)
            self.conf_repo.create_example("config.json")
            return self.conf_repo.get("config.json")

    def get_maze(self, level_conf: LevelConf, random: bool) -> str:
        """Generate the maze of a level.

        Args:
            level_conf: Settings of the level: size and seed of the maze.
            random: Whether to use a random seed instead of the one in
                ``level_conf``.

        Returns:
            The result of the generator.

        Raises:
            MazeGenerationError: If the generator fails.
        """
        try:
            seed = self.rng.randint(self.MIN_SEED, self.MAX_SEED)
            return MazeGenerator(
                size=(level_conf.width, level_conf.height),
                seed=(
                    level_conf.seed
                    if not random
                    else seed
                ),
            ).generate(seed)
        except Exception as err:
            raise MazeGenerationError(
                f"Can't generate the maze: {err!r}"
            ) from err

    def get_highscore(self, game_config: GameConf) -> Highscore:
        """Return the highscore table of the game.

        If it can't be loaded, the error is printed, the file is
        overwritten with the example table and that one is loaded.

        Args:
            game_config: Game configuration, with the name of the
                highscore file.

        Returns:
            The stored highscores.

        Raises:
            HighscoreSaveError: If the example file can't be written.
        """
        try:
            return self.hs_repo.get(game_config.highscore_filename)
        except InvalidHighscoreError as err:
            print(err, file=sys.stderr)
            self.hs_repo.create_example(game_config.highscore_filename)
            return self.hs_repo.get(game_config.highscore_filename)

"""Use case that provides the game configuration."""

from pacman.backend.domain.value_objects.game_conf import GameConf


def get_config() -> GameConf:
    """Return the game configuration.

    Returns:
        The configuration of the whole game.
    """
    return GameConf()

"""Pac-Man game package."""

from pacman.backend import game_start


def main(file_path: str) -> None:
    """Run the Pac-Man game.

    Entry point used by ``pac-man.py`` and the ``pacman`` script.

    Args:
        file_path: Path of the configuration file.
    """
    game_start(file_path)

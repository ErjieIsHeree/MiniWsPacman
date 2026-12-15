"""Pac-Man game package."""

from pacman.backend import game_start


def main() -> None:
    """Run the Pac-Man game.

    Entry point used by ``pac-man.py`` and the ``pacman`` script.
    """
    game_start()

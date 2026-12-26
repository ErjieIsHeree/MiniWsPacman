"""Pac-Man game package."""

from src.pacman.frontend.game_start_screen import game_start_screen


def main(file_path: str) -> None:
    """Run the Pac-Man game.

    Entry point used by ``pac-man.py`` and the ``pacman`` script.

    Args:
        file_path: Path of the configuration file.
    """
    game_start_screen(file_path)

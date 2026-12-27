"""Pac-Man game package."""

from pacman.frontend.game_start_screen import game_start_screen


def main(file_path: str) -> None:
    """Run the Pac-Man game.

    Entry point used by ``pac-man.py`` and the ``pacman`` script.

    Args:
        file_path: Path of the configuration file.

    Raises:
        SystemExit: If the window fails, with a clear message.
    """
    game_start_screen(file_path)

"""Pac-Man game package."""

from pacman.frontend.launcher import launch


def main(file_path: str) -> None:
    """Run the Pac-Man game.

    Entry point used by ``pac-man.py`` and the ``pacman`` script.

    Args:
        file_path: Path of the configuration file.

    Raises:
        SystemExit: If the window fails, with a clear message.
    """
    launch(file_path)

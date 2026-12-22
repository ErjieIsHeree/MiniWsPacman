"""Entry point: check the command line and start the game."""
import sys

from pacman.backend.infrastructure.json.json_conf_repository import (
    JsonConfRepository,
)
from pacman.frontend.app import App
from pacman.frontend.maze_loader import MazeLoadError


def main() -> None:
    """Run the game with the config file given on the command line."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py <config.json>", file=sys.stderr)
        sys.exit(1)

    conf = JsonConfRepository().get(sys.argv[1])

    try:
        app = App(conf)
    except (MazeLoadError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    app.run()


if __name__ == "__main__":
    main()
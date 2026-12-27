"""Start of the interface: creates the screens and connects them."""

from pacman.backend.domain.value_objects.highscore import Highscore
from pacman.backend.infrastructure.json.json_highscore_repository import (
    JsonHighscoreRepository,
)
from pacman.frontend.core.app import App
from pacman.frontend.core.theme import (
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from pacman.frontend.core.window import Window, WindowError
from pacman.frontend.screens.highscores import HighscoresScreen
from pacman.frontend.screens.instructions import InstructionsScreen
from pacman.frontend.screens.main_menu import MainMenuScreen, MenuOption

HIGHSCORE_FILENAME: str = "highscore.json"


def launch(file_path: str) -> None:
    """Open the window on the main menu until the player exits.

    Args:
        file_path: Path of the configuration file. Not used yet.

    Raises:
        SystemExit: If the window fails, with a clear message.
    """
    # TODO Use load_config(file_path) and load_highscore() when the MAX
    # values of LevelConf and GameConf are defined. With them at 0, every
    # configuration is rejected and config.json is overwritten.
    highscores = JsonHighscoreRepository().get(HIGHSCORE_FILENAME)
    try:
        with Window(WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT) as window:
            app = App(window)
            app.run(_create_menu(app, highscores))
    except WindowError as err:
        raise SystemExit(f"[ERROR]: {err}") from err


def _create_menu(app: App, highscores: Highscore) -> MainMenuScreen:
    """Create the main menu, with the action of each option.

    Args:
        app: Application that opens and closes the screens.
        highscores: Highscore table of the game.

    Returns:
        The main menu.
    """

    def start_game() -> None:
        """Start a new game. For now, it only shows a message."""
        # TODO Replace with app.open(<game screen>) when it is ready
        menu.show_notice("THE GAME SCREEN IS NOT READY YET")

    def view_highscores() -> None:
        """Open the highscores screen."""
        app.open(HighscoresScreen(highscores, app.back))

    def view_instructions() -> None:
        """Open the instructions screen."""
        app.open(InstructionsScreen(app.back))

    scores = highscores.ordered()
    menu = MainMenuScreen(
        options=(
            MenuOption("START GAME", start_game),
            MenuOption("VIEW HIGHSCORES", view_highscores),
            MenuOption("INSTRUCTIONS", view_instructions),
            MenuOption("EXIT", app.quit),
        ),
        best_score=scores[0][1] if scores else 0,
    )
    return menu

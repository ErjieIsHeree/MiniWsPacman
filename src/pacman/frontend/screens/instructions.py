"""Screen with the controls and rules of the game."""

from collections.abc import Callable
from typing import override

from pacman.frontend.core.canvas import Canvas
from pacman.frontend.core.keys import BACK_KEYS
from pacman.frontend.core.screen import Screen
from pacman.frontend.core.sprites import draw_frame
from pacman.frontend.core.theme import (
    BACKGROUND,
    CYAN,
    PELLET,
    WHITE,
    YELLOW,
)

LEFT: int = 80
LINE_HEIGHT: int = 28

# TODO Agree the pause key with the game screen
CONTROLS: tuple[str, ...] = (
    "ARROWS OR WASD: MOVE PAC-MAN",
    "P: PAUSE AND RESUME",
)
# At most 53 characters per line, or it will not fit
RULES: tuple[str, ...] = (
    "EAT ALL THE PACGUMS TO WIN THE LEVEL",
    "SUPER-PACGUMS MAKE GHOSTS EDIBLE FOR A SHORT TIME",
    "EAT EDIBLE GHOSTS TO GET EXTRA POINTS",
    "YOU LOSE A LIFE WHEN A GHOST TOUCHES YOU",
    "FINISH EACH LEVEL BEFORE THE TIME RUNS OUT",
    "COMPLETE ALL THE LEVELS TO WIN THE GAME",
    "THE GAME IS OVER WHEN YOU HAVE NO LIVES LEFT",
)


class InstructionsScreen(Screen):
    """Static page that explains how to play."""

    def __init__(self, on_back: Callable[[], None]) -> None:
        """Create the screen.

        Args:
            on_back: Function called to leave the screen.
        """
        self._on_back: Callable[[], None] = on_back

    @override
    def on_key(self, key: int) -> None:
        """Leave the screen if the key is one of the back keys.

        Args:
            key: Key code.
        """
        if key in BACK_KEYS:
            self._on_back()

    @override
    def draw(self, canvas: Canvas) -> None:
        """Paint the controls and the rules.

        Args:
            canvas: Canvas to paint on.
        """
        canvas.clear(BACKGROUND)
        canvas.text_centered(50, "INSTRUCTIONS", YELLOW, scale=6)
        self._draw_section(canvas, 135, "CONTROLS", CONTROLS)
        self._draw_section(canvas, 270, "RULES", RULES)
        draw_frame(canvas, "ESC: BACK")

    def _draw_section(
        self, canvas: Canvas, y: int, title: str, lines: tuple[str, ...]
    ) -> None:
        """Paint a title and its list of lines.

        Args:
            canvas: Canvas to paint on.
            y: Top row of the title.
            title: Title of the section.
            lines: Lines shown under the title.
        """
        canvas.text(LEFT, y, title, CYAN, scale=3)
        for index, line in enumerate(lines):
            line_y = y + 40 + index * LINE_HEIGHT
            canvas.rect(LEFT, line_y + 4, 6, 6, PELLET)
            canvas.text(LEFT + 20, line_y, line, WHITE)

"""Main menu of the game."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import override

from pacman.frontend.core.canvas import Canvas
from pacman.frontend.core.font import text_width
from pacman.frontend.core.keys import CONFIRM_KEYS, DOWN_KEYS, UP_KEYS
from pacman.frontend.core.screen import Screen
from pacman.frontend.core.sprites import draw_chase, draw_frame, draw_pacman
from pacman.frontend.core.theme import (
    BACKGROUND,
    ORANGE,
    PELLET,
    WHITE,
    YELLOW,
)

OPTION_SCALE: int = 4


@dataclass(frozen=True)
class MenuOption:
    """One option of the menu.

    Attributes:
        label: Text of the option.
        action: Function called when the option is chosen.
    """

    label: str
    action: Callable[[], None]


class MainMenuScreen(Screen):
    """Title, best score and a list of options moved with the keyboard."""

    def __init__(self, options: Sequence[MenuOption], best_score: int) -> None:
        """Create the menu with the first option selected.

        Args:
            options: Options from top to bottom. At least one.
            best_score: Highest score of the table, shown at the top.

        Raises:
            ValueError: If there are no options.
        """
        if not options:
            raise ValueError("The menu needs at least one option")
        self._options: tuple[MenuOption, ...] = tuple(options)
        self._best_score: int = best_score
        self._selected: int = 0
        self._seconds: float = 0.0
        self._notice: str = ""

    def show_notice(self, text: str) -> None:
        """Show a message under the options until the selection moves.

        Args:
            text: Message to show.
        """
        self._notice = text

    @override
    def on_key(self, key: int) -> None:
        """Move the selection or choose the selected option.

        The list is circular: going down from the last option selects the
        first one.

        Args:
            key: Key code.
        """
        if key in UP_KEYS:
            self._move(-1)
        elif key in DOWN_KEYS:
            self._move(1)
        elif key in CONFIRM_KEYS:
            self._options[self._selected].action()

    @override
    def update(self, seconds: float) -> None:
        """Advance the animations.

        Args:
            seconds: Time since the previous frame.
        """
        self._seconds += seconds

    @override
    def draw(self, canvas: Canvas) -> None:
        """Paint the menu.

        Args:
            canvas: Canvas to paint on.
        """
        canvas.clear(BACKGROUND)
        canvas.text_centered(42, f"HIGH SCORE {self._best_score}", WHITE)
        canvas.text_centered(85, "PAC-MAN", YELLOW, scale=11)
        draw_chase(canvas, 215, self._seconds)
        for index, option in enumerate(self._options):
            self._draw_option(canvas, 275 + index * 52, option, index)
        if self._notice:
            canvas.text_centered(505, self._notice, ORANGE)
        draw_frame(canvas, "UP/DOWN: MOVE   ENTER: SELECT")

    def _move(self, step: int) -> None:
        """Move the selection and hide the message.

        Args:
            step: Number of options to move. Negative goes up.
        """
        self._selected = (self._selected + step) % len(self._options)
        self._notice = ""

    def _draw_option(
        self, canvas: Canvas, y: int, option: MenuOption, index: int
    ) -> None:
        """Paint an option, with Pac-Man next to it if it is selected.

        Args:
            canvas: Canvas to paint on.
            y: Top row of the text.
            option: Option to paint.
            index: Position of the option in the list.
        """
        selected = index == self._selected
        color = YELLOW if selected else PELLET
        canvas.text_centered(y, option.label, color, OPTION_SCALE)
        if selected:
            width = text_width(option.label, OPTION_SCALE)
            text_x = (canvas.width - width) // 2
            draw_pacman(canvas, text_x - 34, y + 14, 14, self._seconds)

"""Screen with the 10 best scores."""

from collections.abc import Callable
from typing import override

from pacman.backend.domain.value_objects.highscore import Highscore
from pacman.frontend.core.canvas import Canvas
from pacman.frontend.core.keys import BACK_KEYS
from pacman.frontend.core.screen import Screen
from pacman.frontend.core.sprites import draw_frame
from pacman.frontend.core.theme import (
    BACKGROUND,
    CYAN,
    MUTED,
    WHITE,
    YELLOW,
)

MAX_ROWS: int = 10
TEXT_SCALE: int = 3
RANK_RIGHT: int = 190
NAME_LEFT: int = 260
SCORE_RIGHT: int = 660


class HighscoresScreen(Screen):
    """Table with the position, name and score of the best players."""

    def __init__(
        self, highscores: Highscore, on_back: Callable[[], None]
    ) -> None:
        """Create the screen.

        Args:
            highscores: Highscore table to show.
            on_back: Function called to leave the screen.
        """
        self._scores: list[tuple[str, int]] = highscores.ordered()[:MAX_ROWS]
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
        """Paint the table, or a message if there are no scores.

        Args:
            canvas: Canvas to paint on.
        """
        canvas.clear(BACKGROUND)
        canvas.text_centered(50, "HIGHSCORES", YELLOW, scale=6)
        if self._scores:
            self._draw_row(canvas, 125, ("RANK", "NAME", "SCORE"), CYAN)
        else:
            canvas.text_centered(290, "NO SCORES YET", MUTED, TEXT_SCALE)
        for index, (name, score) in enumerate(self._scores):
            row = (str(index + 1), name.strip() or "---", str(score))
            color = YELLOW if index == 0 else WHITE
            self._draw_row(canvas, 165 + index * 37, row, color)
        draw_frame(canvas, "ESC: BACK")

    def _draw_row(
        self, canvas: Canvas, y: int, row: tuple[str, str, str], color: int
    ) -> None:
        """Paint a row of the table.

        Args:
            canvas: Canvas to paint on.
            y: Top row of the text.
            row: Texts of the position, name and score columns.
            color: Color of the text.
        """
        rank, name, score = row
        canvas.text_right(RANK_RIGHT, y, rank, color, TEXT_SCALE)
        canvas.text(NAME_LEFT, y, name, color, TEXT_SCALE)
        canvas.text_right(SCORE_RIGHT, y, score, color, TEXT_SCALE)

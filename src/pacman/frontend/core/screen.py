"""Common interface of every screen of the game."""

from abc import ABC, abstractmethod

from pacman.frontend.core.canvas import Canvas


class Screen(ABC):
    """One screen of the game, such as the menu or the highscores."""

    @abstractmethod
    def on_key(self, key: int) -> None:
        """React to a pressed key.

        Args:
            key: Key code. See ``pacman.frontend.core.keys``.
        """

    @abstractmethod
    def draw(self, canvas: Canvas) -> None:
        """Paint the whole screen.

        Args:
            canvas: Canvas to paint on. It keeps the previous frame.
        """

    def update(self, seconds: float) -> None:
        """Advance animations and logic. By default, it does nothing.

        Args:
            seconds: Time since the previous frame.
        """

"""Navigation between screens."""

from pacman.frontend.core.canvas import Canvas
from pacman.frontend.core.screen import Screen
from pacman.frontend.core.window import Window


class App:
    """Stack of screens. Only the last one gets keys and is painted.

    Opening a screen keeps the previous one below, untouched, so going
    back returns to it as it was.
    """

    def __init__(self, window: Window) -> None:
        """Create the app, with no screens yet.

        Args:
            window: Open window where the screens are shown.
        """
        self._window: Window = window
        self._screens: list[Screen] = []

    def open(self, screen: Screen) -> None:
        """Show a screen on top of the current one.

        Args:
            screen: Screen to show.
        """
        self._screens.append(screen)

    def back(self) -> None:
        """Return to the previous screen. The first one is never closed."""
        if len(self._screens) > 1:
            self._screens.pop()

    def quit(self) -> None:
        """Close the application."""
        self._window.quit()

    def run(self, first_screen: Screen) -> None:
        """Show the first screen and stay until the application is closed.

        Args:
            first_screen: Screen shown at the start.

        Raises:
            WindowError: If a screen fails.
        """
        self.open(first_screen)
        self._window.run(self._on_key, self._on_frame)

    def _on_key(self, key: int) -> None:
        """Send a pressed key to the current screen.

        Args:
            key: Key code.
        """
        self._screens[-1].on_key(key)

    def _on_frame(self, canvas: Canvas, seconds: float) -> None:
        """Update and paint the current screen.

        Args:
            canvas: Canvas to paint on.
            seconds: Time since the previous frame.
        """
        screen = self._screens[-1]
        screen.update(seconds)
        screen.draw(canvas)

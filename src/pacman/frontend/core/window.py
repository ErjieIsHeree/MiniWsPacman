"""MLX window. This is the only module that talks to the MLX library."""

import time
from collections.abc import Callable
from types import TracebackType
from typing import Any, Self

from mlx import Mlx

from pacman.frontend.core.canvas import BYTES_PER_PIXEL, Canvas

FRAME_SECONDS: float = 1 / 30
# Longest step given to the screens, so a freeze does not cause a jump
MAX_STEP_SECONDS: float = 0.1
IDLE_SECONDS: float = 0.002

# X11 events and masks (see X.h)
EVENT_KEY_PRESS: int = 2
MASK_KEY_PRESS: int = 1
EVENT_CLOSE: int = 33


class WindowError(Exception):
    """Raised when the window can't be opened or stops because of an error."""


class Window:
    """Window with a single image where every frame is painted.

    Use it as a context manager, so its resources are always released.
    """

    def __init__(self, title: str, width: int, height: int) -> None:
        """Store the window settings. It is opened by ``with``.

        Args:
            title: Text of the title bar.
            width: Window width, in pixels.
            height: Window height, in pixels.
        """
        self._title: str = title
        self._width: int = width
        self._height: int = height
        self._mlx: Mlx | None = None
        self._mlx_ptr: int | None = None
        self._win_ptr: int | None = None
        self._img_ptr: int | None = None
        self._canvas: Canvas | None = None
        self._error: Exception | None = None
        self._last_frame: float = 0.0

    def __enter__(self) -> Self:
        """Open the window.

        Returns:
            This window.

        Raises:
            WindowError: If MLX, the window or its image can't be created.
        """
        try:
            self._open()
        except Exception as err:
            self._close()
            raise WindowError(f"Can't open the window: {err}") from err
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Release the window, whether there was an error or not.

        Args:
            exc_type: Type of the exception raised inside ``with``, if any.
            exc: Exception raised inside ``with``, if any.
            traceback: Traceback of that exception, if any.
        """
        self._close()

    def run(
        self,
        on_key: Callable[[int], None],
        on_frame: Callable[[Canvas, float], None],
    ) -> None:
        """Show the window until ``quit`` is called or the user closes it.

        Args:
            on_key: Called with the key code when a key is pressed.
            on_frame: Called to paint each frame, with the canvas and the
                seconds since the previous frame.

        Raises:
            WindowError: If the window is not open, or if ``on_key`` or
                ``on_frame`` fail.
        """
        mlx, mlx_ptr, win_ptr = self._mlx, self._mlx_ptr, self._win_ptr
        canvas = self._canvas
        if (
            mlx is None
            or mlx_ptr is None
            or win_ptr is None
            or canvas is None
        ):
            raise WindowError("The window is not open")

        def key_pressed(key: int, _param: Any) -> None:
            """Handle a pressed key.

            Args:
                key: Key code.
                _param: Object given to MLX with the hook. Not used.
            """
            self._guard(lambda: on_key(key))

        def close_pressed(_param: Any) -> None:
            """Handle the close button of the window.

            Args:
                _param: Object given to MLX with the hook. Not used.
            """
            self.quit()

        def loop(_param: Any) -> None:
            """Handle each turn of the MLX loop.

            Args:
                _param: Object given to MLX with the hook. Not used.
            """
            self._guard(lambda: self._next_frame(canvas, on_frame))

        self._last_frame = time.monotonic()
        mlx.mlx_hook(
            win_ptr, EVENT_KEY_PRESS, MASK_KEY_PRESS, key_pressed, self
        )
        mlx.mlx_hook(win_ptr, EVENT_CLOSE, 0, close_pressed, self)
        mlx.mlx_loop_hook(mlx_ptr, loop, self)
        mlx.mlx_loop(mlx_ptr)
        if self._error is not None:
            raise WindowError(
                f"Unexpected error: {self._error!r}"
            ) from self._error

    def quit(self) -> None:
        """Stop the main loop, so ``run`` returns."""
        if self._mlx is not None and self._mlx_ptr is not None:
            self._mlx.mlx_loop_exit(self._mlx_ptr)

    def _guard(self, action: Callable[[], None]) -> None:
        """Run an action called by MLX and stop the loop if it fails.

        An exception can't cross the C code of MLX: Python would print a
        traceback and go on. It is saved here and raised by ``run``.

        Args:
            action: Function to run.
        """
        if self._error is not None:
            return
        try:
            action()
        except Exception as err:
            self._error = err
            self.quit()

    def _next_frame(
        self, canvas: Canvas, on_frame: Callable[[Canvas, float], None]
    ) -> None:
        """Paint a frame if it is time to, or rest for a moment.

        Args:
            canvas: Canvas of the window image.
            on_frame: Function that paints the frame.
        """
        now = time.monotonic()
        elapsed = now - self._last_frame
        if elapsed < FRAME_SECONDS:
            # Short rest: MLX reads one event each time around the loop
            time.sleep(IDLE_SECONDS)
            return
        self._last_frame = now
        on_frame(canvas, min(elapsed, MAX_STEP_SECONDS))
        if (
            self._mlx is not None
            and self._mlx_ptr is not None
            and self._win_ptr is not None
            and self._img_ptr is not None
        ):
            self._mlx.mlx_put_image_to_window(
                self._mlx_ptr, self._win_ptr, self._img_ptr, 0, 0
            )

    def _open(self) -> None:
        """Create the MLX connection, the window and its image.

        Raises:
            WindowError: If any of them can't be created.
        """
        self._mlx = Mlx()
        self._mlx_ptr = self._mlx.mlx_init()
        if self._mlx_ptr is None:
            raise WindowError("MLX could not start")
        self._win_ptr = self._mlx.mlx_new_window(
            self._mlx_ptr, self._width, self._height, self._title
        )
        if self._win_ptr is None:
            raise WindowError("MLX could not create the window")
        self._img_ptr = self._mlx.mlx_new_image(
            self._mlx_ptr, self._width, self._height
        )
        if self._img_ptr is None:
            raise WindowError("MLX could not create the image")
        data, bits, size_line, pixel_format = self._mlx.mlx_get_data_addr(
            self._img_ptr
        )
        if bits != BYTES_PER_PIXEL * 8:
            raise WindowError(f"unsupported depth of {bits} bits per pixel")
        self._canvas = Canvas(
            data, self._width, self._height, size_line, pixel_format == 0
        )

    def _close(self) -> None:
        """Release everything that was created, in reverse order."""
        # The canvas points to the image memory: drop it first
        self._canvas = None
        if self._mlx is None or self._mlx_ptr is None:
            return
        if self._img_ptr is not None:
            self._mlx.mlx_destroy_image(self._mlx_ptr, self._img_ptr)
            self._img_ptr = None
        if self._win_ptr is not None:
            self._mlx.mlx_destroy_window(self._mlx_ptr, self._win_ptr)
            self._win_ptr = None
        self._mlx.mlx_release(self._mlx_ptr)
        self._mlx_ptr = None

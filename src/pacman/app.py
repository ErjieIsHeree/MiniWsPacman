"""Main application: MLX window, event hooks and main loop."""
import time
from typing import Any

from mlx import Mlx
from pacman.game import Game
from pacman.renderer import YELLOW, Renderer

TILE = 32
FRAME_TIME = 1 / 60

KEY_ESC = 65307
KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
KEY_W, KEY_A, KEY_S, KEY_D = ord("w"), ord("a"), ord("s"), ord("d")

KEY_TO_DIR = {
    KEY_UP: "UP", KEY_W: "UP",
    KEY_DOWN: "DOWN", KEY_S: "DOWN",
    KEY_LEFT: "LEFT", KEY_A: "LEFT",
    KEY_RIGHT: "RIGHT", KEY_D: "RIGHT",
}
EVENT_KEY_PRESS, MASK_KEY_PRESS = 2, 1
EVENT_CLOSE = 33


class App:
    """Owns the window, the renderer and the main loop"""
    def __init__(self) -> None:
        """Load the first maze and open the window"""
        self.game = Game(pacgum_count=42) # here can change the number of pacgums
        self.m = Mlx()
        self.mlx_ptr = self.m.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError("cannot connect to the display")

        width = self.game.grid.width * TILE
        height = self.game.grid.height * TILE
        self.win = self.m.mlx_new_window(self.mlx_ptr, width, height,
                                         "Pac-Man")
        if not self.win:
            self.m.mlx_release(self.mlx_ptr)
            raise RuntimeError("cannot open the window")
        self.renderer = Renderer(self.m, self.mlx_ptr, self.win, TILE)
        self.renderer.build_background(self.game.grid,
                                       self.game.pacgums,
                                       self.game.super_pacgums)
        # dots currently drawn on the background (to erase the eaten ones)
        self.drawn = self.game.pacgums | self.game.super_pacgums
        self.pacman_img = self.renderer.make_rect(TILE - 8, TILE - 8, YELLOW)
        self.last = time.monotonic()

    def on_key(self, keycode: int, param: Any) -> None:
        """ESC quits."""
        if keycode == KEY_ESC:
            self.m.mlx_loop_exit(self.mlx_ptr)
        elif keycode in KEY_TO_DIR:
            self.game.set_direction(KEY_TO_DIR[keycode])

    def on_close(self, param: Any) -> None:
        """windows close button quits"""
        self.m.mlx_loop_exit(self.mlx_ptr)

    def on_frame(self, param: Any) -> None:
        """Draw one frame, then wait so we run at about 60 fps."""
        now = time.monotonic()   # Current time in seconds (always increasing)
        dt = min(now - self.last, 0.1)   # Time elapsed since the previous frame
        self.last = now   # Remember this frame's time for the next frame

        # game rules: move Pac-Man, eat, count down the power effect
        self.game.update(dt)

        # erase the dots the game says are gone
        left = self.game.pacgums | self.game.super_pacgums
        eaten = self.drawn - left
        for (gx, gy) in eaten:
            self.renderer.erase_dot(gx, gy)
        self.drawn -= eaten

        self.renderer.draw_background()  # Draw the maze and pacgums; this also covers the previous frame
        # draw Pac-Man where the game says it is
        p = self.game.pacman
        self.renderer.draw_sprite(self.pacman_img, p.x, p.y)
        self.renderer.draw_text(10, 20, f"SCORE: {self.game.score}")
        spent = time.monotonic() - now    # Time spent on this frame so far
        if spent < FRAME_TIME:   # Frame finished early: sleep the rest to keep about 60 fps
            time.sleep(FRAME_TIME - spent)

    def run(self) -> None:
        """Register the hooks and run the main loop until the user quits."""
        self.m.mlx_hook(self.win, EVENT_KEY_PRESS, MASK_KEY_PRESS,
                        self.on_key, None)
        self.m.mlx_hook(self.win, EVENT_CLOSE, 0, self.on_close, None)
        self.m.mlx_loop_hook(self.mlx_ptr, self.on_frame, None)
        try:
            self.m.mlx_loop(self.mlx_ptr)
        finally:
            self.renderer.destroy()
            self.m.mlx_destroy_window(self.mlx_ptr, self.win)
            self.m.mlx_release(self.mlx_ptr)

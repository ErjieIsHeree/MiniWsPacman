"""Main application: MLX window, event hooks and main loop."""
import time
from typing import Any

from mlx import Mlx
from pacman.frontend.game import Game
from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.frontend.renderer import (BLACK, GREEN, ORANGE, PURPLE, RED, SCARED,
                                      YELLOW, Renderer)

TILE = 32
HUD_HEIGHT = 30
FRAME_TIME = 1 / 60

KEY_ESC = 65307
KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
KEY_W, KEY_A, KEY_S, KEY_D = ord("w"), ord("a"), ord("s"), ord("d")
KEY_C = ord("c")
KEY_1, KEY_2, KEY_3 = ord("1"), ord("2"), ord("3")
KEY_4, KEY_5 = ord("4"), ord("5")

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
    def __init__(self, conf: GameConf) -> None:
        """Load the first level from the config and open the window."""
        level = conf.level_conf.get("1", conf.level_conf_defaults)
        self.game = Game(width=level.width,
                         height=level.height,
                         pacgum_count=level.pacgums,
                         seed=level.seed,
                         points_per_pacgum=conf.points_per_pacgum,
                         points_per_super_pacgum=conf.points_per_super_pacgum,
                         points_per_ghost=conf.points_per_ghost,
                         lives=conf.lives)
        self.m = Mlx()
        self.mlx_ptr = self.m.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError("cannot connect to the display")

        width = self.game.grid.width * TILE
        height = self.game.grid.height * TILE + HUD_HEIGHT
        self.win = self.m.mlx_new_window(self.mlx_ptr, width, height,
                                         "Pac-Man")
        if not self.win:
            self.m.mlx_release(self.mlx_ptr)
            raise RuntimeError("cannot open the window")
        self.renderer = Renderer(self.m, self.mlx_ptr, self.win, TILE,
                                 HUD_HEIGHT)
        self.renderer.build_background(self.game.grid,
                                       self.game.pacgums,
                                       self.game.super_pacgums)
        # dots currently drawn on the background (to erase the eaten ones)
        self.drawn = self.game.pacgums | self.game.super_pacgums
        self.pacman_imgs = {
            name: self.renderer.make_pacman(TILE - 8, name)
            for name in ("UP", "DOWN", "LEFT", "RIGHT")
        }
        self.ghost_imgs = [self.renderer.make_ghost(TILE - 8, color)
                           for color in (RED, GREEN, PURPLE, ORANGE)]
        self.scared_img = self.renderer.make_ghost(TILE - 8, SCARED)
        self.cheat_mode = False
        self.hud_bar = self.renderer.make_rect(width, HUD_HEIGHT, BLACK)
        self.last_hud: list[str] = []
        self.last = time.monotonic()

    def on_key(self, keycode: int, param: Any) -> None:
        """ESC quits, arrows/WASD move, C toggles cheat mode."""
        if keycode == KEY_ESC:
            self.m.mlx_loop_exit(self.mlx_ptr)
        elif keycode in KEY_TO_DIR:
            self.game.set_direction(KEY_TO_DIR[keycode])
        elif keycode == KEY_C:
            self.cheat_mode = not self.cheat_mode
        elif self.cheat_mode:
            self.on_cheat_key(keycode)

    def on_cheat_key(self, keycode: int) -> None:
        """Cheat keys, only active in cheat mode."""
        if keycode == KEY_1:
            self.game.invincible = not self.game.invincible
        elif keycode == KEY_2:
            self.game.ghosts_frozen = not self.game.ghosts_frozen
        elif keycode == KEY_3:
            self.game.cheat_clear_level()
        elif keycode == KEY_4:
            self.game.cheat_add_life()
        elif keycode == KEY_5:
            self.game.fast = not self.game.fast

    def on_close(self, param: Any) -> None:
        """windows close button quits"""
        self.m.mlx_loop_exit(self.mlx_ptr)

    def on_frame(self, param: Any) -> None:
        """Draw one frame, then wait so we run at about 60 fps."""
        now = time.monotonic()   # Current time in seconds (always increasing)
        dt = min(now - self.last, 0.1)   # Time elapsed since the previous frame
        self.last = now   # Remember this frame's time for the next frame

        # game rules: move Pac-Man, eat, count down the power effect
        if not self.game.level_cleared and not self.game.game_over:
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
        self.renderer.draw_sprite(self.pacman_imgs[p.facing], p.x, p.y)
        for ghost, img in zip(self.game.ghosts, self.ghost_imgs):
            if ghost.eaten:
                continue
            if self.game.powered:
                img = self.scared_img
            self.renderer.draw_sprite(img, ghost.x, ghost.y)

        cheats = ["CHEAT"] if self.cheat_mode else []
        if self.cheat_mode and self.game.invincible:
            cheats.append("INV")
        if self.cheat_mode and self.game.ghosts_frozen:
            cheats.append("FRZ")
        if self.cheat_mode and self.game.fast:
            cheats.append("FAST")
        hud = [f"SCORE: {self.game.score}",
               f"LIVES: {self.game.lives}",
               " ".join(cheats)]
        if hud != self.last_hud:
            self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                           self.hud_bar, 0, 0)
            for i, text in enumerate(hud):
                self.renderer.draw_text(10 + i * 150, 8, text)
            self.last_hud = hud

        # messages in the middle of the maze
        w = self.game.grid.width * TILE
        h = self.game.grid.height * TILE
        if self.game.level_cleared:
            self.renderer.draw_text(w // 2 - 36, HUD_HEIGHT + h // 2,
                                    "LEVEL CLEAR!", YELLOW)
        if self.game.game_over:
            self.renderer.draw_text(w // 2 - 27, HUD_HEIGHT + h // 2,
                                    "GAME OVER", RED)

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

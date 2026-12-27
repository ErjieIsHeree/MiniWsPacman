"""Main application: MLX window, event hooks and main loop."""
import time
from typing import Any

from mlx import Mlx
from pacman.frontend.game import Game
from pacman.backend.domain.value_objects.game_conf import GameConf
from pacman.frontend.renderer import (DARK, BLACK, GREEN, ORANGE, PURPLE, RED, SCARED,
                                      YELLOW, Renderer)

MAX_TILE = 32            # cell size in pixels when the maze is small
MIN_TILE = 16            # never smaller, or the sprites become unreadable
MAX_WINDOW_W = 960      # keep the window inside the screen
MAX_WINDOW_H = 700
HUD_HEIGHT = 30
FOOTER_HEIGHT = 30
PLAYING, RESULT = "PLAYING", "RESULT"
PANEL_W, PANEL_H = 300, 240
FRAME_TIME = 1 / 60

KEY_ENTER = 65293
KEY_ESC = 65307
KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
KEY_W, KEY_A, KEY_S, KEY_D = ord("w"), ord("a"), ord("s"), ord("d")
KEY_C = ord("c")
KEY_1, KEY_2, KEY_3 = ord("1"), ord("2"), ord("3")
KEY_4, KEY_5, KEY_6 = ord("4"), ord("5"), ord("6")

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
        """Open a window big enough for every level, then load level 1."""
        self.conf = conf
        levels = [self._level(n) for n in range(1, conf.levels + 1)]
        max_w = max(lv.width for lv in levels)
        max_h = max(lv.height for lv in levels)
        bars = HUD_HEIGHT + FOOTER_HEIGHT
        # biggest cell size that still fits the biggest level on screen
        self.tile = min(MAX_TILE,
                        MAX_WINDOW_W // max_w,
                        (MAX_WINDOW_H - bars) // max_h)
        self.tile = max(MIN_TILE, self.tile)

        width = max_w * self.tile
        maze_height = max_h * self.tile
        self.win_w = width
        self.maze_h = maze_height
        height = HUD_HEIGHT + maze_height + FOOTER_HEIGHT
        self.footer_y = HUD_HEIGHT + maze_height
        self.m = Mlx()
        self.mlx_ptr = self.m.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError("cannot connect to the display")
        self.win = self.m.mlx_new_window(self.mlx_ptr, width, height,
                                         "Pac-Man")
        if not self.win:
            self.m.mlx_release(self.mlx_ptr)
            raise RuntimeError("cannot open the window")
        self.renderer = Renderer(self.m, self.mlx_ptr, self.win, self.tile,
                                 HUD_HEIGHT)

        # images made once, used by every level
        self.pacman_imgs = {
            name: self.renderer.make_pacman(self.tile - 8, name)
            for name in ("UP", "DOWN", "LEFT", "RIGHT")
        }
        self.ghost_imgs = [self.renderer.make_ghost(self.tile - 8, color)
                           for color in (RED, GREEN, PURPLE, ORANGE)]
        self.scared_img = self.renderer.make_ghost(self.tile - 8, SCARED)
        self.hud_bar = self.renderer.make_rect(width, HUD_HEIGHT, BLACK)
        # covers the maze area when a smaller level replaces a bigger one
        self.maze_clear = self.renderer.make_rect(width, maze_height, BLACK)

        self.last_hud: list[str] = []
        self.cheat_mode = False
        self.state = PLAYING
        self.result_title = ""
        self.menu_items: list[str] = []
        self.selected = 0
        self.shown: int | None = None      # which item was drawn last time
        self.panel = self.renderer.make_rect(PANEL_W, PANEL_H, DARK)
        self.load_level(1, score=0, lives=conf.lives)        # ★
        self.last = time.monotonic()

    # ---------- levels ----------
    def _level(self, n: int) -> Any:
        """Return the config of level n (or the defaults if it is missing)."""
        return self.conf.level_conf.get(str(n), self.conf.level_conf_defaults)

    def load_level(self, n: int, score: int, lives: int) -> None:
        """Start level n, keeping the score and the lives."""
        level = self._level(n)
        self.level_num = n
        self.game = Game(width=level.width,
                         height=level.height,
                         pacgum_count=level.pacgums,
                         seed=level.seed,
                         points_per_pacgum=self.conf.points_per_pacgum,
                         points_per_super_pacgum=self.conf.points_per_super_pacgum,
                         points_per_ghost=self.conf.points_per_ghost,
                         lives=lives,
                         score=score,
                         max_time=level.max_time)
        self.renderer.build_background(self.game.grid,
                                       self.game.pacgums,
                                       self.game.super_pacgums)
        # dots currently drawn on the background (to erase the eaten ones)
        self.drawn = self.game.pacgums | self.game.super_pacgums
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.maze_clear, 0, HUD_HEIGHT)
        self.state = PLAYING
        self.last_hud = []          # force the HUD to be redrawn

    def open_result(self) -> None:
        """Switch to the result screen: title and buttons depend on the end."""
        if self.game.game_over:
            self.result_title = "GAME OVER"
            self.menu_items = ["RANKING", "MAIN MENU"]
        elif self.level_num >= self.conf.levels:
            self.result_title = "YOU WIN!"
            self.menu_items = ["RANKING", "MAIN MENU"]
        else:
            self.result_title = "LEVEL CLEAR!"
            self.menu_items = ["NEXT LEVEL", "RANKING", "MAIN MENU"]
        self.selected = 0
        self.shown = None
        self.state = RESULT
        # clear the maze and both HUD bars, the panel is drawn on black
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.maze_clear, 0, HUD_HEIGHT)
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.hud_bar, 0, 0)
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.hud_bar, 0, self.footer_y)

    def result_frame(self) -> None:
        """Draw the result panel, only when the selection changed."""
        if self.shown == self.selected:
            return
        x = (self.win_w - PANEL_W) // 2
        y = HUD_HEIGHT + (self.maze_h - PANEL_H) // 2
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.panel, x, y)
        g = self.game
        self.renderer.draw_text(x + 20, y + 20, self.result_title, YELLOW)
        self.renderer.draw_text(x + 20, y + 60, f"SCORE  {g.score}")
        self.renderer.draw_text(x + 20, y + 85, f"TIME   {int(g.elapsed)} s")
        self.renderer.draw_text(x + 20, y + 110, f"LIVES  {g.lives}")
        for i, item in enumerate(self.menu_items):
            if i == self.selected:
                self.renderer.draw_text(x + 20, y + 150 + i * 25,
                                        "> " + item, YELLOW)
            else:
                self.renderer.draw_text(x + 20, y + 150 + i * 25,
                                        "  " + item)
        self.shown = self.selected

    def on_key(self, keycode: int, param: Any) -> None:
        """ESC quits; other keys depend on the current state."""
        if keycode == KEY_ESC:
            self.m.mlx_loop_exit(self.mlx_ptr)
        elif self.state == RESULT:
            self.on_result_key(keycode)
        elif keycode in KEY_TO_DIR:
            self.game.set_direction(KEY_TO_DIR[keycode])
        elif keycode == KEY_C:
            self.cheat_mode = not self.cheat_mode
        elif self.cheat_mode:
            self.on_cheat_key(keycode)

    def on_result_key(self, keycode: int) -> None:
        """Up/down choose a button, Enter presses it."""
        n = len(self.menu_items)
        if keycode in (KEY_UP, KEY_W):
            self.selected = (self.selected - 1) % n
        elif keycode in (KEY_DOWN, KEY_S):
            self.selected = (self.selected + 1) % n
        elif keycode == KEY_ENTER:
            self.choose(self.menu_items[self.selected])

    def choose(self, item: str) -> None:
        """Do what the chosen button says."""
        if item == "NEXT LEVEL":
            self.load_level(self.level_num + 1,
                            self.game.score, self.game.lives)
        else:
            # TODO: open the ranking / main menu of the team lead
            self.m.mlx_loop_exit(self.mlx_ptr)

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
        elif keycode == KEY_6:
            self.game.cheat_add_time()

    def on_close(self, param: Any) -> None:
        """windows close button quits"""
        self.m.mlx_loop_exit(self.mlx_ptr)

    def on_frame(self, param: Any) -> None:
        """Draw one frame, then wait so we run at about 60 fps."""
        now = time.monotonic()   # Current time in seconds (always increasing)
        dt = min(now - self.last, 0.1)   # Time elapsed since the previous frame
        self.last = now   # Remember this frame's time for the next frame

        if self.state == PLAYING:
            self.play_frame(dt)
        else:
            self.result_frame()

        spent = time.monotonic() - now
        if spent < FRAME_TIME:
            time.sleep(FRAME_TIME - spent)

    def play_frame(self, dt: float) -> None:
        """Update the game and draw the maze, the characters and the HUD."""
        self.game.update(dt)
        if self.game.level_cleared or self.game.game_over:
            self.open_result()
            return
        # erase the dots the game says are gone
        left = self.game.pacgums | self.game.super_pacgums
        eaten = self.drawn - left
        for (gx, gy) in eaten:
            self.renderer.erase_dot(gx, gy)
        self.drawn -= eaten

        # maze, Pac-Man, ghosts
        self.renderer.draw_background()
        p = self.game.pacman
        self.renderer.draw_sprite(self.pacman_imgs[p.facing], p.x, p.y)
        for ghost, img in zip(self.game.ghosts, self.ghost_imgs):
            if ghost.eaten:
                continue
            if self.game.powered:
                img = self.scared_img
            self.renderer.draw_sprite(img, ghost.x, ghost.y)

        # HUD: score/lives/level on top, time/cheats at the bottom
        cheats = ["CHEAT"] if self.cheat_mode else []
        if self.cheat_mode and self.game.invincible:
            cheats.append("INV")
        if self.cheat_mode and self.game.ghosts_frozen:
            cheats.append("FRZ")
        if self.cheat_mode and self.game.fast:
            cheats.append("FAST")
        top = [f"SCORE: {self.game.score}",
               f"LIVES: {self.game.lives}",
               f"LEVEL: {self.level_num}"]
        bottom = [f"TIME: {int(self.game.time_left)}",
                  " ".join(cheats)]
        hud = top + bottom
        if hud != self.last_hud:
            self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                           self.hud_bar, 0, 0)
            self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                           self.hud_bar, 0, self.footer_y)
            for i, text in enumerate(top):
                self.renderer.draw_text(10 + i * 150, 8, text)
            for i, text in enumerate(bottom):
                self.renderer.draw_text(10 + i * 150, self.footer_y + 8,
                                        text)
            self.last_hud = hud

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

"""All MLX drawing for the game"""
import math
from typing import Any

from mlx import Mlx

from pacman.frontend.maze_loader import (WALL_E, WALL_N, WALL_S, WALL_W,
                                Grid)

# the color of the maze and the wall thickness in pixels
BLACK = bytes([0x00, 0x00, 0x00, 0xFF])
BLUE = bytes([0xFF, 0x00, 0x00, 0xFF])
DARK = bytes([0x60, 0x10, 0x10, 0xFF])
WHITE = bytes([0xFF, 0xFF, 0xFF, 0xFF])
YELLOW = bytes([0x00, 0xFF, 0xFF, 0xFF])
RED = bytes([0x30, 0x30, 0xE0, 0xFF])
GREEN = bytes([0x40, 0xC0, 0x40, 0xFF])
PURPLE = bytes([0xC0, 0x40, 0xA0, 0xFF])
ORANGE = bytes([0x20, 0x90, 0xF0, 0xFF])
SCARED = bytes([0x80, 0x20, 0x20, 0xFF])     # dark blue: frightened ghosts
WALL = 3
MOUTH_HALF_ANGLE = 35
DIR_VECTORS = {"RIGHT": (1, 0), "LEFT": (-1, 0),
               "UP": (0, -1), "DOWN": (0, 1)}

def fill_rect(data: Any, size_line: int, x: int, y: int,
              width: int, height: int, color: bytes) -> None:
    """Paint a rectangle into an image's pixel buffer"""
    for row in range(y, y + height):
        start = row * size_line + x * 4
        data[start:start + width * 4] = color * width


class Renderer:
    """Owns every MLX image and draws them on the window."""

    def __init__(self, m: Mlx, mlx_ptr: Any, win: Any, tile: int,
                 top: int = 0) -> None:
        """Keep the MLX handles and the cell size in pixels."""
        self.m = m
        self.mlx_ptr = mlx_ptr
        self.win = win
        self.tile = tile
        self.images: list[Any] = []
        self.background: Any = None
        self.bg_data: Any = None
        self.bg_line = 0
        self.top = top

    def make_rect(self, width: int, height: int, color: bytes) -> Any:
        """Create an MLX image filled with one color."""
        img = self.m.mlx_new_image(self.mlx_ptr, width, height)
        data, _, size_line, _ = self.m.mlx_get_data_addr(img)
        self.m.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE, img)
        fill_rect(data, size_line, 0, 0, width, height, color)
        self.images.append(img)
        return img

    def make_pacman(self, size: int, facing: str) -> Any:
        """Create a yellow circle with a mouth opening towards `facing`."""
        img = self.m.mlx_new_image(self.mlx_ptr, size, size)
        data, _, size_line, _ = self.m.mlx_get_data_addr(img)
        self.m.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE, img)

        ux, uy = DIR_VECTORS[facing]          # where the mouth points
        c = (size - 1) / 2                    # center of the image
        r = size / 2                          # radius
        cos_mouth = math.cos(math.radians(MOUTH_HALF_ANGLE))

        for y in range(size):
            for x in range(size):
                dx, dy = x - c, y - c      # from the center to this pixel
                dist = math.hypot(dx, dy)     # how far from the center
                inside = dist <= r
                in_mouth = dist > 0 and dx * ux + dy * uy > dist * cos_mouth
                color = YELLOW if inside and not in_mouth else BLACK
                off = y * size_line + x * 4
                data[off:off + 4] = color

        self.images.append(img)
        return img

    def make_ghost(self, size: int, color: bytes) -> Any:
        """Create a ghost: round head, square body and two white eyes."""
        img = self.m.mlx_new_image(self.mlx_ptr, size, size)
        data, _, size_line, _ = self.m.mlx_get_data_addr(img)
        self.m.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE, img)

        c = (size - 1) / 2
        r = size / 2
        eye_r = r * 0.25
        eyes = [(c - r * 0.4, c - r * 0.15), (c + r * 0.4, c - r * 0.15)]

        for y in range(size):
            for x in range(size):
                dx, dy = x - c, y - c
                head = dy <= 0 and math.hypot(dx, dy) <= r   # top: half circle
                body = dy > 0 and abs(dx) <= r            # bottom: square
                eye = any(math.hypot(x - ex, y - ey) <= eye_r
                          for ex, ey in eyes)
                if eye and (head or body):
                    pixel = WHITE
                elif head or body:
                    pixel = color
                else:
                    pixel = BLACK
                off = y * size_line + x * 4
                data[off:off + 4] = pixel

        self.images.append(img)
        return img

    def build_background(self, grid: Grid,
                         pacgums: set[tuple[int, int]],
                         super_pacgums: set[tuple[int, int]]) -> None:
        """Draw the maze, pacgums and super-pacgums into one image."""
        t = self.tile
        width, height = grid.width * t, grid.height * t

        if self.background is not None:
            self.m.mlx_destroy_image(self.mlx_ptr, self.background)
        img = self.m.mlx_new_image(self.mlx_ptr, width, height)
        data, _, size_line, _ = self.m.mlx_get_data_addr(img)
        self.m.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE, img)
        fill_rect(data, size_line, 0, 0, width, height, BLACK)
        for y in range(grid.height):
            for x in range(grid.width):
                px, py = x * t, y * t
                if grid.is_blocked(x, y):
                    fill_rect(data, size_line, px, py, t, t, DARK)
                    continue
                if grid.has_wall(x, y, WALL_N):
                    fill_rect(data, size_line, px, py, t, WALL, BLUE)
                if grid.has_wall(x, y, WALL_S):
                    fill_rect(data, size_line, px, py + t - WALL,
                              t, WALL, BLUE)
                if grid.has_wall(x, y, WALL_W):
                    fill_rect(data, size_line, px, py, WALL, t, BLUE)
                if grid.has_wall(x, y, WALL_E):
                    fill_rect(data,
                              size_line, px + t - WALL, py,
                              WALL, t, BLUE)
        for (gx, gy) in pacgums:
            self._paint_dot(data, size_line, gx, gy, 6, WHITE)
        for (gx, gy) in super_pacgums:
            self._paint_dot(data, size_line, gx, gy, 16, WHITE)

        self.background = img
        self.bg_data = data
        self.bg_line = size_line

    def _paint_dot(self, data: Any, size_line: int, gx: int, gy: int,
                   size: int, color: bytes) -> None:
        """Paint a round dot of diameter `size` centered in cell (gx, gy)."""
        left = gx * self.tile + self.tile // 2 - size // 2
        top = gy * self.tile + self.tile // 2 - size // 2
        c = (size - 1) / 2                    # center of the dot
        r = size / 2                          # radius
        for y in range(size):
            for x in range(size):
                if math.hypot(x - c, y - c) <= r:
                    off = (top + y) * size_line + (left + x) * 4
                    data[off:off + 4] = color

    def erase_dot(self, gx: int, gy: int) -> None:
        """Erase the pacgum or super-pacgum drawn in cell (gx, gy)."""
        self.m.mlx_sync(self.mlx_ptr, Mlx.SYNC_IMAGE_WRITABLE,
                        self.background)
        self._paint_dot(self.bg_data, self.bg_line, gx, gy, 16, BLACK)

    def draw_background(self) -> None:
        """Put the maze image on the window(covers the previous frame)."""
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win,
                                       self.background, 0, self.top)

    def draw_sprite(self, img: Any, x: float, y: float) -> None:
        """Put a sprite on cell position (x, y); floats allowed."""
        margin = 4
        px = int(x * self.tile) + margin
        py = int(y * self.tile) + margin + self.top
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win, img, px, py)

    def draw_text(self, x: int, y: int, text: str,
                  color: int = WHITE) -> None:
        """Write text at pixel position (x, y)."""
        value = int.from_bytes(color[:3], "big")
        self.m.mlx_string_put(self.mlx_ptr, self.win, x, y, value, text)

    def destroy(self) -> None:
        """Free every image. Call before destroying the window."""
        for img in self.images:
            self.m.mlx_destroy_image(self.mlx_ptr, img)
        self.images.clear()
        if self.background is not None:
            self.m.mlx_destroy_image(self.mlx_ptr, self.background)
            self.background = None

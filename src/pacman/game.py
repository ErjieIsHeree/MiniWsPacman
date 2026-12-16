"""Game rules and state. No MLX in this file."""
import random

from pacman.maze_loader import load_maze
from pacman.pacgum import Pos, place_pacgums, remove_pacgum
from pacman.pacman import Pacman

POWER_PLAYER_SPEED = 1.25   # Pac-Man moves 25% faster
POWER_GHOST_SPEED = 0.5     # ghosts move at half speed


class Game:
    """Everything about one game: maze, pacgums, score."""

    def __init__(self, pacgum_count: int = 0,
                 points_per_pacgum: int = 10,
                 points_per_super_pacgum: int = 50,
                 power_duration: float = 7.0,
                 pacman_speed: float = 4.0,
                 seed: int = 42) -> None:
        """Create the first level."""
        # TODO (KAN-30): take these values from MazeConf
        self.points_per_pacgum = points_per_pacgum
        self.points_per_super_pacgum = points_per_super_pacgum
        self.power_duration = power_duration
        self.power_time_left = 0.0        # > 0 while the effect is on
        self.rng = random.Random(seed)
        # TODO (KAN-30): take the size from MazeConf
        self.grid = load_maze(15, 15, seed)
        self.score = 0
        self.spawn = self._find_spawn()
        self.super_pacgums = self._corners()
        self.pacgums = place_pacgums(self.grid,
                                     self.super_pacgums | {self.spawn},
                                     pacgum_count, self.rng)
        self.pacman = Pacman(self.spawn, pacman_speed)

    def _find_spawn(self) -> Pos:
        """Return the open cell closest to the center of the maze."""
        cx = self.grid.width // 2
        cy = self.grid.height // 2
        if not self.grid.is_blocked(cx, cy):
            return (cx, cy)
        # the center is a '42' cell: pick the closest open cell instead
        open_cells = [(x, y)
                      for y in range(self.grid.height)
                      for x in range(self.grid.width)
                      if not self.grid.is_blocked(x, y)]
        return min(open_cells,
                   key=lambda c: abs(c[0] - cx) + abs(c[1] - cy))

    def _corners(self) -> set[Pos]:
        """Return the 4 corners of the maze."""
        right = self.grid.width - 1
        bottom = self.grid.height - 1
        return {(0, 0), (right, 0), (0, bottom), (right, bottom)}

    def eat_pacgum(self, pos: Pos) -> bool:
        """Eat the pacgum at pos and add its points. True if eaten."""
        if remove_pacgum(self.pacgums, pos):
            self.score += self.points_per_pacgum
            return True
        return False

    def eat_super_pacgum(self, pos: Pos) -> bool:
        """Eat the super-pacgum at pos: add points and start the effect."""
        if remove_pacgum(self.super_pacgums, pos):
            self.score += self.points_per_super_pacgum
            self.power_time_left = self.power_duration
            return True
        return False

    def set_direction(self, name: str) -> None:
        """Called by the front-end when a direction key is pressed."""
        self.pacman.set_direction(name)

    def update(self, dt: float) -> None:
        """Advance the game by dt seconds."""
        if self.power_time_left > 0:
            self.power_time_left -= dt
            if self.power_time_left < 0:
                self.power_time_left = 0.0
        # move Pac-Man (faster while the super-pacgum effect is on)
        factor = POWER_PLAYER_SPEED if self.powered else 1.0
        self.pacman.update(dt, self.grid, factor)

        # eat whatever is on the cell Pac-Man is in
        cell = self.pacman.cell
        self.eat_pacgum(cell)
        self.eat_super_pacgum(cell)        

    @property
    def powered(self) -> bool:
        """True while the super-pacgum effect is on."""
        return self.power_time_left > 0

    @property
    def level_cleared(self) -> bool:
        """True when every pacgum and super-pacgum has been eaten."""
        return not self.pacgums and not self.super_pacgums



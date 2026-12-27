"""Game rules and state. No MLX in this file."""
import random

from pacman.frontend.maze_loader import load_maze
from pacman.frontend.pacgum import Pos, place_pacgums, remove_pacgum
from pacman.frontend.pacman import Pacman
from pacman.frontend.ghost import Ghost

POWER_PLAYER_SPEED = 1.25   # Pac-Man moves 25% faster
POWER_GHOST_SPEED = 0.5     # ghosts move at half speed


class Game:
    """Everything about one game: maze, pacgums, score."""

    def __init__(self, width: int = 15, 
                 height: int = 15,
                 pacgum_count: int = 0,
                 points_per_pacgum: int = 10,
                 points_per_super_pacgum: int = 50,
                 power_duration: float = 7.0,
                 pacman_speed: float = 4.0,
                 ghost_speed: float = 3.0,
                 points_per_ghost: int = 200,
                 ghost_respawn: float = 5.0,
                 lives: int = 3,
                 max_time: float = 90.0,
                 score: int = 0,
                 seed: int = 42) -> None:
        """Create the first level."""
        self.points_per_pacgum = points_per_pacgum
        self.points_per_super_pacgum = points_per_super_pacgum
        self.power_duration = power_duration
        self.power_time_left = 0.0        # > 0 while the effect is on
        self.rng = random.Random(seed)
        self.grid = load_maze(width, height, seed)
        self.score = score
        self.time_left = max_time
        self.elapsed = 0.0
        self.spawn = self._find_spawn()
        self.super_pacgums = self._corners()
        self.pacgums = place_pacgums(self.grid,
                                     self.super_pacgums | {self.spawn},
                                     pacgum_count, self.rng)
        self.pacman = Pacman(self.spawn, pacman_speed)
        self.points_per_ghost = points_per_ghost
        self.ghost_respawn = ghost_respawn
        self.lives = lives
        self.ghosts = [Ghost(corner, ghost_speed, self.rng)
                       for corner in sorted(self.super_pacgums)]
        self.invincible = False
        self.ghosts_frozen = False
        self.fast = False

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
        self.time_left = max(0.0, self.time_left - dt)
        self.elapsed += dt 
        if self.power_time_left > 0:
            self.power_time_left -= dt
            if self.power_time_left < 0:
                self.power_time_left = 0.0
        # move Pac-Man (faster while the super-pacgum effect is on)
        factor = POWER_PLAYER_SPEED if self.powered else 1.0
        if self.fast:
            factor *= 2
        self.pacman.update(dt, self.grid, factor)

        # eat whatever is on the cell Pac-Man is in
        cell = self.pacman.cell
        self.eat_pacgum(cell)
        self.eat_super_pacgum(cell)
        ghost_factor = POWER_GHOST_SPEED if self.powered else 1.0
        if not self.ghosts_frozen:
            for ghost in self.ghosts:
                ghost.update(dt, self.grid, cell, self.powered, ghost_factor)
        self._check_collisions()

    def _touches(self, ghost: Ghost) -> bool:
        """True if the ghost is on (almost) the same spot as Pac-Man."""
        p = self.pacman
        return abs(ghost.x - p.x) + abs(ghost.y - p.y) < 0.5

    def _check_collisions(self) -> None:
        """Eat frightened ghosts, or lose a life when a ghost catches us."""
        for ghost in self.ghosts:
            if ghost.eaten or not self._touches(ghost):
                continue
            if self.powered:
                self.score += self.points_per_ghost
                ghost.get_eaten(self.ghost_respawn)
            elif not self.invincible:
                self.lose_life()
                return

    def lose_life(self) -> None:
        """Lose a life and put everybody back at the start."""
        self.lives -= 1
        self.pacman.reset()
        for ghost in self.ghosts:
            ghost.reset()

    def cheat_clear_level(self) -> None:
        """Cheat: remove every dot so the level is cleared."""
        self.pacgums.clear()
        self.super_pacgums.clear()

    def cheat_add_life(self) -> None:
        """Cheat: one more life."""
        self.lives += 1

    def cheat_add_time(self) -> None:
        """Cheat: 30 more seconds for this level."""
        self.time_left += 30

    @property
    def game_over(self) -> bool:
        """True when no lives are left or the time is up."""
        return self.lives <= 0 or self.time_left <= 0

    @property
    def powered(self) -> bool:
        """True while the super-pacgum effect is on."""
        return self.power_time_left > 0

    @property
    def level_cleared(self) -> bool:
        """True when every pacgum and super-pacgum has been eaten."""
        return not self.pacgums and not self.super_pacgums

"""Ghosts: movement on the grid and how they pick a direction."""
import random
from collections import deque

from pacman.frontend.maze_loader import Grid
from pacman.frontend.pacman import DIRECTIONS, OPPOSITE

Pos = tuple[int, int]

def first_step(grid: Grid, start: Pos, goal: Pos) -> str | None:
    """Return the first direction of a shortest path start -> goal (BFS)."""
    if start == goal:
        return None
    came: dict[Pos, tuple[Pos, str]] = {}
    queue = deque([start])
    seen = {start}
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            break
        for name, (dx, dy, wall) in DIRECTIONS.items():
            nxt = (x + dx, y + dy)
            if not grid.has_wall(x, y, wall) and nxt not in seen:
                seen.add(nxt)
                came[nxt] = ((x, y), name)
                queue.append(nxt)
    if goal not in came:
        return None
    cell = goal
    while True:
        prev, name = came[cell]
        if prev == start:
            return name
        cell = prev


class Ghost:
    """One ghost: chases Pac-Man, runs away when frightened."""

    def __init__(self, home: Pos, speed: float,
                 rng: random.Random) -> None:
        """Start in its home corner, standing still."""
        self.home = home
        self.speed = speed
        self.rng = rng
        self.respawn_left = 0.0       # > 0 while eaten
        self.reset()

    def reset(self) -> None:
        """Go back to the home corner."""
        self.cx, self.cy = self.home
        self.x, self.y = float(self.cx), float(self.cy)
        self.direction: str | None = None

    @property
    def eaten(self) -> bool:
        """True while waiting to respawn after being eaten."""
        return self.respawn_left > 0

    def get_eaten(self, delay: float) -> None:
        """Called when Pac-Man eats this ghost."""
        self.respawn_left = delay
        self.reset()

    def _options(self, grid: Grid) -> list[str]:
        """Directions without a wall, not going back unless forced."""
        names = [n for n, (_, _, wall) in DIRECTIONS.items()
                 if not grid.has_wall(self.cx, self.cy, wall)]
        if self.direction is not None and len(names) > 1:
            back = OPPOSITE[self.direction]
            names = [n for n in names if n != back]
        return names

    def _choose(self, grid: Grid, target: Pos, frightened: bool) -> None:
        """Choose a valid direction: move away from the target when frightened,
            otherwise follow the shortest path with a 90% probability or move randomly."""
        options = self._options(grid)
        if not options:
            self.direction = None
            return

        if frightened:
            # run away: the direction that ends farthest from the target
            def distance(name: str) -> int:
                dx, dy, _ = DIRECTIONS[name]
                return (abs(self.cx + dx - target[0])
                        + abs(self.cy + dy - target[1]))
            self.direction = max(options, key=distance)
            return

        # chase: follow the shortest path, with a bit of randomness
        step = first_step(grid, (self.cx, self.cy), target)
        if step in options and self.rng.random() < 0.9:
            self.direction = step
        else:
            self.direction = self.rng.choice(options)

    def update(self, dt: float, grid: Grid, target: Pos,
               frightened: bool, speed_factor: float = 1.0) -> None:
        """Move for dt seconds, or count down while eaten."""
        if self.eaten:
            self.respawn_left = max(0.0, self.respawn_left - dt)
            return
        step = self.speed * speed_factor * dt
        while step > 0:
            if self.direction is None:
                self._choose(grid, target, frightened)
                if self.direction is None:
                    return
            dx, dy, _ = DIRECTIONS[self.direction]
            tx, ty = self.cx + dx, self.cy + dy
            dist = abs(tx - self.x) + abs(ty - self.y)
            if step < dist:
                self.x += dx * step
                self.y += dy * step
                return
            self.x, self.y = float(tx), float(ty)
            self.cx, self.cy = tx, ty
            step -= dist
            self._choose(grid, target, frightened)

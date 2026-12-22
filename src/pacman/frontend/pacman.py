from pacman.frontend.maze_loader import WALL_E, WALL_N, WALL_S, WALL_W, Grid

Pos = tuple[int, int]

# name: (dx, dy, wall to check when leaving a cell that way)
DIRECTIONS: dict[str, tuple[int, int, int]] = {
    "UP": (0, -1, WALL_N),
    "DOWN": (0, 1, WALL_S),
    "LEFT": (-1, 0, WALL_W),
    "RIGHT": (1, 0, WALL_E),
}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}

class Pacman:
    """Position, direction and movement of Pac-man"""

    def __init__(self, spawn: Pos, speed: float = 4.0) -> None:
        """Stand still on the spawn cell."""
        self.speed = speed
        self.spawn = spawn
        self.reset()

    def reset(self) -> None:
        """Go back to spawn cell, standing still"""
        self.cx, self.cy = self.spawn
        self.x, self.y = float(self.cx), float(self.cy)
        self.direction: str | None = None
        self.next_direction: str | None = None
        self.facing = "RIGHT"

    @property
    def cell(self) -> Pos:
        """The cell Pac-Man is mostly in (used for eating)"""
        return (round(self.x), round(self.y))

    def set_direction(self, name: str) -> None:
        """Remember the last key pressed; reverse at once if opposite."""
        self.next_direction = name
        if self.direction is not None and name == OPPOSITE[self.direction]:
            dx, dy, _ = DIRECTIONS[self.direction]
            self.cx, self.cy = self.cx + dx, self.cy + dy
            self.direction = name
            self.facing = name

    def _can_go(self, grid: Grid, name: str) -> bool:
        """True if there is no wall on side `name` of the current cell."""
        _, _, wall = DIRECTIONS[name]
        return not grid.has_wall(self.cx, self.cy, wall)

    def _choose(self, grid: Grid) -> None:
        """At a cell center: turn to the last key if possible, else keep."""
        for name in (self.next_direction, self.direction):
            if name is not None and self._can_go(grid, name):
                self.direction = name
                self.facing = name
                return
        self.direction = None

    def update(self, dt: float, grid: Grid, speed_factor: float = 1.0) -> None:
        """Move along the corridors for dt seconds."""
        step = self.speed * speed_factor * dt       # how far we may go
        while step > 0:
            if self.direction is None:              # standing still
                self._choose(grid)
                if self.direction is None:
                    return
            dx, dy, _ = DIRECTIONS[self.direction]
            tx, ty = self.cx + dx, self.cy + dy     # the cell we walk to
            dist = abs(tx - self.x) + abs(ty - self.y) # Manhattan Distance，no need to judge to where, because one of them must is 0
            if step < dist:                         # not there yet
                self.x += dx * step
                self.y += dy * step
                return
            # we reach the center of the next cell
            self.x, self.y = float(tx), float(ty)
            self.cx, self.cy = tx, ty
            step -= dist
            self._choose(grid)

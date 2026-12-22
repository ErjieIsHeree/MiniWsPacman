"""Pacgums: where to place them and eating them."""
import random

from pacman.frontend.maze_loader import Grid

Pos = tuple[int, int]


def place_pacgums(grid: Grid, excluded: set[Pos], count: int,
                  rng: random.Random) -> set[Pos]:
    """Return the cells that get a pacgum.
    """
    # collect every cell that can get a pacgum
    free: list[Pos] = []
    for y in range(grid.height):
        for x in range(grid.width):
            if not grid.is_blocked(x, y) and (x, y) not in excluded:
                free.append((x, y))

    # 0 or too many: fill every free cell (the max the map can have)
    if count <= 0 or count >= len(free):
        return set(free)
    # otherwise pick `count` random cells
    return set(rng.sample(free, count))


def remove_pacgum(pacgums: set[Pos], pos: Pos) -> bool:
    """Remove the pacgum at pos if there is one. Return True if removed."""
    if pos not in pacgums:
        return False
    pacgums.remove(pos)
    return True

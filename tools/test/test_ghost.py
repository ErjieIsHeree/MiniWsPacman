import random
from pacman.frontend.ghost import Ghost
from pacman.frontend.ghost import first_step
from pacman.frontend.maze_loader import load_maze

grid = load_maze(15, 15, 42)
print("first step:", first_step(grid, (0, 0), (7, 7)))     # RIGHT
print("same cell:", first_step(grid, (3, 3), (3, 3)))      # None

g = Ghost((0, 0), 3.0, random.Random(0))
reached = None
for i in range(60 * 20):
    g.update(1 / 60, grid, (7, 7), False)
    assert not grid.is_blocked(g.cx, g.cy)
    if (g.cx, g.cy) == (7, 7) and reached is None:
        reached = round(i / 60, 1)
print("reached (7, 7) after", reached, "s")                # about 4.7 s

g = Ghost((7, 6), 3.0, random.Random(0))
for _ in range(60 * 5):
    g.update(1 / 60, grid, (7, 7), True)
print("fleeing, distance:", abs(g.cx - 7) + abs(g.cy - 7))  # far away

g.get_eaten(5.0)
print("eaten:", g.eaten, (g.cx, g.cy))                      # True (7, 6)
for _ in range(60 * 5 + 1):
    g.update(1 / 60, grid, (7, 7), False)
print("after 5 s:", g.eaten) 
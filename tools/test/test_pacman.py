from pacman.frontend.maze_loader import load_maze
from pacman.frontend.pacman import Pacman

grid = load_maze(15, 15, 42)
p = Pacman((7, 7))

for _ in range(60):
    p.update(1 / 60, grid)
print("no key:", p.x, p.y, p.direction)        # no key: 7.0 7.0 None

p.set_direction("RIGHT")                        # (7, 7) has a wall on the east
for _ in range(60):
    p.update(1 / 60, grid)
print("right:", p.x, p.y, p.direction)          # right: 7.0 7.0 None

p.set_direction("UP")
for _ in range(180):                            # 3 seconds
    p.update(1 / 60, grid)
print("up:", round(p.x, 2), round(p.y, 2), p.direction)   # up: 7.0 3.0 None

p.reset()
p.set_direction("UP")
for _ in range(10):
    p.update(1 / 60, grid)
y1 = p.y
p.set_direction("DOWN")                         # reverse in the middle
for _ in range(5):
    p.update(1 / 60, grid)
print("reverse:", round(y1, 2), "->", round(p.y, 2), p.direction)
# reverse: 6.33 -> 6.67 DOWN
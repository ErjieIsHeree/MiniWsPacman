from pacman.frontend.game import Game

g = Game()
print("start:", g.score, len(g.pacgums), g.pacman.cell)
# start: 0 202 (7, 7)

g.set_direction("UP")
for _ in range(60):                  # 1 second
    g.update(1 / 60)
print("1s up:", g.pacman.cell, g.score, len(g.pacgums))
# 1s up: (7, 3) 40 198        ← ate 4 pacgums on the way

for _ in range(60):
    g.update(1 / 60)
print("2s:", g.pacman.cell, g.pacman.direction, g.score)
# 2s: (7, 3) None 40          ← stopped at the wall, nothing more to eat

# put Pac-Man on a corner by hand to test the super-pacgum
g.pacman.cx, g.pacman.cy = 0, 0
g.pacman.x, g.pacman.y = 0.0, 0.0
g.update(1 / 60)
print("corner:", g.score, g.powered, len(g.super_pacgums))
# corner: 90 True 3           ← +50 points, power on, 3 left
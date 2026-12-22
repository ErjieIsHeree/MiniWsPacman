from pacman.frontend.game import Game

g = Game()
print("ghosts:", [(gh.cx, gh.cy) for gh in g.ghosts], "lives:", g.lives)
# ghosts: [(0, 0), (0, 14), (14, 0), (14, 14)] lives: 3

# Pac-Man stands still: the ghosts come and catch him
t = 0
while g.lives == 3 and t < 60 * 30:
    g.update(1 / 60)
    t += 1
print("caught after", round(t / 60, 1), "s, lives:", g.lives,
      "pacman:", g.pacman.cell)
# caught after 4.5 s, lives: 2 pacman: (7, 7)

# powered: put a ghost right on Pac-Man
g = Game()
g.power_time_left = 5.0
gh = g.ghosts[0]
gh.cx, gh.cy = g.pacman.cx, g.pacman.cy
gh.x, gh.y = g.pacman.x, g.pacman.y
g.update(1 / 60)
print("ate ghost:", g.score, gh.eaten, (gh.cx, gh.cy), "lives:", g.lives)
# ate ghost: 200 True (0, 0) lives: 3

# last life
g = Game(lives=1)
gh = g.ghosts[0]
gh.cx, gh.cy = g.pacman.cx, g.pacman.cy
gh.x, gh.y = g.pacman.x, g.pacman.y
g.update(1 / 60)
print("game over:", g.game_over, g.lives)
# game over: True 0

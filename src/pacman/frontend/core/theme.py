"""Window size and colors used by the whole interface.

Colors are integers in 0xAARRGGBB format.
"""

WINDOW_TITLE: str = "Pac-Man"
WINDOW_WIDTH: int = 800
WINDOW_HEIGHT: int = 600

BACKGROUND: int = 0xFF05050F
WALL: int = 0xFF2121DE
WHITE: int = 0xFFFFFFFF
MUTED: int = 0xFF9A9AC0
YELLOW: int = 0xFFFFE600
PELLET: int = 0xFFFFB8AE
RED: int = 0xFFFF0000
PINK: int = 0xFFFFB8FF
CYAN: int = 0xFF00FFFF
ORANGE: int = 0xFFFFB852

GHOST_COLORS: tuple[int, ...] = (RED, PINK, CYAN, ORANGE)

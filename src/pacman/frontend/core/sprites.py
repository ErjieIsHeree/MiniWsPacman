"""Characters and decorations shared by the screens."""

from math import isqrt

from pacman.frontend.core.canvas import Canvas
from pacman.frontend.core.theme import (
    BACKGROUND,
    GHOST_COLORS,
    MUTED,
    PELLET,
    WALL,
    WHITE,
    YELLOW,
)

# How open the mouth is in each animation step. The lower the number, the
# wider the mouth. None is a closed mouth.
MOUTH_STEPS: tuple[float | None, ...] = (None, 2.0, 1.0, 2.0)
MOUTH_STEPS_PER_SECOND: int = 12


def draw_pacman(
    canvas: Canvas, cx: int, cy: int, radius: int, seconds: float
) -> None:
    """Paint Pac-Man looking to the right.

    Args:
        canvas: Canvas to paint on.
        cx: Column of the center.
        cy: Row of the center.
        radius: Radius, in pixels.
        seconds: Time of the animation, used to move the mouth.
    """
    step = int(seconds * MOUTH_STEPS_PER_SECOND) % len(MOUTH_STEPS)
    mouth = MOUTH_STEPS[step]
    for dy in range(-radius, radius + 1):
        half = isqrt(radius * radius - dy * dy)
        # The right side of each row stops where the mouth starts
        right = half if mouth is None else min(half, int(abs(dy) * mouth))
        canvas.rect(cx - half, cy + dy, half + right + 1, 1, YELLOW)


def draw_ghost(
    canvas: Canvas, cx: int, cy: int, radius: int, color: int
) -> None:
    """Paint a ghost looking to the right.

    Args:
        canvas: Canvas to paint on.
        cx: Column of the center.
        cy: Row of the center.
        radius: Half of the ghost size, in pixels.
        color: Color of the body.
    """
    left, size = cx - radius, 2 * radius + 1
    foot_width, foot_height = size // 3, radius // 3

    # Round head, square body and three pointed feet
    canvas.disc(cx, cy, radius, color)
    canvas.rect(left, cy, size, radius - foot_height + 1, color)
    canvas.rect(
        left, cy + radius - foot_height + 1, size, foot_height, BACKGROUND
    )
    for foot in range(3):
        for row in range(foot_height):
            canvas.rect(
                left + foot * foot_width + row,
                cy + radius - foot_height + 1 + row,
                foot_width - 2 * row,
                1,
                color,
            )

    eye = max(radius // 4, 1)
    for eye_x in (cx - radius // 3, cx + radius // 2):
        canvas.disc(eye_x, cy - eye, eye, WHITE)
        canvas.rect(eye_x, cy - eye, eye, eye, WALL)


def draw_chase(canvas: Canvas, y: int, seconds: float) -> None:
    """Paint the ghosts chasing Pac-Man, who eats a row of pacgums.

    Args:
        canvas: Canvas to paint on.
        y: Row of the center of the characters.
        seconds: Time of the animation.
    """
    radius, gap, speed = 13, 44, 110
    # Long enough for the last ghost to leave before starting again
    path = canvas.width + gap * (len(GHOST_COLORS) + 1)
    pacman_x = int(seconds * speed) % path

    for pellet_x in range(40, canvas.width - 20, 24):
        if pellet_x > pacman_x:
            canvas.rect(pellet_x - 2, y - 2, 4, 4, PELLET)
    draw_pacman(canvas, pacman_x, y, radius, seconds)
    for index, color in enumerate(GHOST_COLORS, start=1):
        draw_ghost(canvas, pacman_x - index * gap, y, radius, color)


def draw_frame(canvas: Canvas, hint: str) -> None:
    """Paint the maze-like border and the key hints at the bottom.

    Args:
        canvas: Canvas to paint on.
        hint: Keys available on the screen.
    """
    width, height = canvas.width, canvas.height
    # Hide whatever was painted outside the border
    canvas.outline(0, 0, width, height, 12, BACKGROUND)
    canvas.outline(12, 12, width - 24, height - 24, 3, WALL)
    canvas.outline(19, 19, width - 38, height - 38, 2, WALL)
    canvas.text_centered(height - 45, hint, MUTED)

"""Key codes sent by MLX (X11 keysyms) used by the interface."""

KEY_SPACE: int = 0x20
KEY_S: int = 0x73
KEY_W: int = 0x77
KEY_RETURN: int = 0xFF0D
KEY_ESCAPE: int = 0xFF1B
KEY_UP: int = 0xFF52
KEY_DOWN: int = 0xFF54
KEY_PAD_ENTER: int = 0xFF8D

UP_KEYS: frozenset[int] = frozenset({KEY_UP, KEY_W})
DOWN_KEYS: frozenset[int] = frozenset({KEY_DOWN, KEY_S})
CONFIRM_KEYS: frozenset[int] = frozenset(
    {KEY_RETURN, KEY_PAD_ENTER, KEY_SPACE}
)
# Without the confirm keys: holding Enter would open and close a screen
BACK_KEYS: frozenset[int] = frozenset({KEY_ESCAPE})

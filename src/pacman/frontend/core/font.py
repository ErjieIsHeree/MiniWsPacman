"""Arcade-style bitmap font of 5x7 pixels per character.

Each character is 7 bytes, one per row from top to bottom. The 5 lowest
bits of a byte are the pixels of the row, the highest one on the left.
For example, 0x11 is 10001: only the first and last pixels are painted.
"""

GLYPH_WIDTH: int = 5
GLYPH_HEIGHT: int = 7
# One empty column between characters
GLYPH_ADVANCE: int = GLYPH_WIDTH + 1

_GLYPHS: dict[str, bytes] = {
    char: bytes.fromhex(rows)
    for char, rows in {
        " ": "00000000000000",
        "A": "0E11111F111111",
        "B": "1E11111E11111E",
        "C": "0E11101010110E",
        "D": "1E11111111111E",
        "E": "1F10101E10101F",
        "F": "1F10101E101010",
        "G": "0E11101711110F",
        "H": "1111111F111111",
        "I": "0E04040404040E",
        "J": "0702020202120C",
        "K": "11121418141211",
        "L": "1010101010101F",
        "M": "111B1515111111",
        "N": "11111915131111",
        "O": "0E11111111110E",
        "P": "1E11111E101010",
        "Q": "0E11111115120D",
        "R": "1E11111E141211",
        "S": "0F10100E01011E",
        "T": "1F040404040404",
        "U": "1111111111110E",
        "V": "11111111110A04",
        "W": "1111111515150A",
        "X": "11110A040A1111",
        "Y": "1111110A040404",
        "Z": "1F01020408101F",
        "0": "0E11131519110E",
        "1": "040C040404040E",
        "2": "0E11010204081F",
        "3": "1F02040201110E",
        "4": "02060A121F0202",
        "5": "1F101E0101110E",
        "6": "0608101E11110E",
        "7": "1F010204080808",
        "8": "0E11110E11110E",
        "9": "0E11110F01020C",
        ".": "00000000000C0C",
        ",": "000000000C0408",
        ":": "000C0C000C0C00",
        "-": "0000001F000000",
        "/": "00010204081000",
        "!": "04040404000004",
        "?": "0E110102040004",
    }.items()
}


def glyph(char: str) -> bytes:
    """Return the pixel rows of a character.

    Lowercase letters use the uppercase drawing.

    Args:
        char: A single character.

    Returns:
        The 7 rows of the character, or those of ``?`` if the font does
        not have it.
    """
    return _GLYPHS.get(char.upper(), _GLYPHS["?"])


def text_width(text: str, scale: int) -> int:
    """Return the width of a text once painted.

    Args:
        text: Text to measure.
        scale: Size of each font pixel, in screen pixels.

    Returns:
        The width in screen pixels, without the last empty column.
    """
    if not text:
        return 0
    return (len(text) * GLYPH_ADVANCE - 1) * scale

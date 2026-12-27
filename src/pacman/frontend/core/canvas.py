"""Drawing of basic shapes and text on an image buffer."""

from math import isqrt
from typing import Literal

from pacman.frontend.core.font import (
    GLYPH_ADVANCE,
    GLYPH_WIDTH,
    glyph,
    text_width,
)

BYTES_PER_PIXEL: int = 4


class Canvas:
    """Paint on the memory of an image of 32 bits per pixel.

    It does not depend on MLX: it only needs a writable buffer. Anything
    outside the image is cut, so painting there is always safe.

    Attributes:
        width: Image width, in pixels.
        height: Image height, in pixels.
    """

    def __init__(
        self,
        data: memoryview,
        width: int,
        height: int,
        size_line: int,
        little_endian: bool,
    ) -> None:
        """Create a canvas over an existing buffer.

        Args:
            data: Writable bytes of the image.
            width: Image width, in pixels.
            height: Image height, in pixels.
            size_line: Bytes per image row. It can be more than
                ``width * 4``.
            little_endian: Whether the pixels are stored as B, G, R, A.
                Otherwise they are stored as A, R, G, B.
        """
        self.width: int = width
        self.height: int = height
        self._data: memoryview = data
        self._size_line: int = size_line
        self._byte_order: Literal["little", "big"] = (
            "little" if little_endian else "big"
        )

    def clear(self, color: int) -> None:
        """Paint the whole image with one color.

        Args:
            color: Color in 0xAARRGGBB format.
        """
        self.rect(0, 0, self.width, self.height, color)

    def rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
        """Paint a filled rectangle.

        Args:
            x: Left column.
            y: Top row.
            w: Width, in pixels.
            h: Height, in pixels.
            color: Color in 0xAARRGGBB format.
        """
        left, right = max(x, 0), min(x + w, self.width)
        top, bottom = max(y, 0), min(y + h, self.height)
        if left >= right or top >= bottom:
            return
        # Copying a whole row at once is much faster than pixel by pixel
        row = color.to_bytes(BYTES_PER_PIXEL, self._byte_order) * (
            right - left
        )
        for line in range(top, bottom):
            start = line * self._size_line + left * BYTES_PER_PIXEL
            self._data[start:start + len(row)] = row

    def outline(
        self, x: int, y: int, w: int, h: int, thickness: int, color: int
    ) -> None:
        """Paint the border of a rectangle, towards the inside.

        Args:
            x: Left column.
            y: Top row.
            w: Width, in pixels.
            h: Height, in pixels.
            thickness: Width of the border, in pixels.
            color: Color in 0xAARRGGBB format.
        """
        self.rect(x, y, w, thickness, color)
        self.rect(x, y + h - thickness, w, thickness, color)
        self.rect(x, y, thickness, h, color)
        self.rect(x + w - thickness, y, thickness, h, color)

    def disc(self, cx: int, cy: int, radius: int, color: int) -> None:
        """Paint a filled circle.

        Args:
            cx: Column of the center.
            cy: Row of the center.
            radius: Radius, in pixels.
            color: Color in 0xAARRGGBB format.
        """
        for dy in range(-radius, radius + 1):
            half = isqrt(radius * radius - dy * dy)
            self.rect(cx - half, cy + dy, 2 * half + 1, 1, color)

    def text(
        self, x: int, y: int, text: str, color: int, scale: int = 2
    ) -> None:
        """Paint a text.

        Args:
            x: Left column.
            y: Top row.
            text: Text to paint.
            color: Color in 0xAARRGGBB format.
            scale: Size of each font pixel, in screen pixels.
        """
        for index, char in enumerate(text):
            char_x = x + index * GLYPH_ADVANCE * scale
            for row, bits in enumerate(glyph(char)):
                for column in range(GLYPH_WIDTH):
                    if bits & (1 << (GLYPH_WIDTH - 1 - column)):
                        self.rect(
                            char_x + column * scale,
                            y + row * scale,
                            scale,
                            scale,
                            color,
                        )

    def text_centered(
        self, y: int, text: str, color: int, scale: int = 2
    ) -> None:
        """Paint a text in the horizontal center of the image.

        Args:
            y: Top row.
            text: Text to paint.
            color: Color in 0xAARRGGBB format.
            scale: Size of each font pixel, in screen pixels.
        """
        x = (self.width - text_width(text, scale)) // 2
        self.text(x, y, text, color, scale)

    def text_right(
        self, right: int, y: int, text: str, color: int, scale: int = 2
    ) -> None:
        """Paint a text that ends at a given column.

        Args:
            right: Column where the text ends.
            y: Top row.
            text: Text to paint.
            color: Color in 0xAARRGGBB format.
            scale: Size of each font pixel, in screen pixels.
        """
        self.text(right - text_width(text, scale), y, text, color, scale)

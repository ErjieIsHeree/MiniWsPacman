# """Manual test of the MLX graphics library."""

# from mlx import Mlx


# def rgb(r: int, g: int, b: int, a: int = 255):
#     """Pack ARGB channels into a single 32-bit color.

#     Args:
#         r: Red channel, from 0 to 255.
#         g: Green channel, from 0 to 255.
#         b: Blue channel, from 0 to 255.
#         a: Alpha channel, from 0 to 255.

#     Returns:
#         The color as an integer in 0xAARRGGBB format.
#     """
#     return (a << 24) | (r << 16) | (g << 8) | b


# def get_offset(x: int, y: int, line: int, bpp: int) -> int:
#     """Return the byte offset of a pixel inside an image buffer.

#     Args:
#         x: Pixel column.
#         y: Pixel row.
#         line: Size of one image row, in bytes.
#         bpp: Bits per pixel of the image.

#     Returns:
#         Index of the first byte of the pixel in the buffer.
#     """
#     return y * line + x * (bpp // 8)


# def color_bytes(color, fmt):
#     """Convert a 32-bit color into 4 bytes in the image byte order.

#     Args:
#         color: Color in 0xAARRGGBB format.
#         fmt: Image endianness: 0 for little-endian, otherwise big-endian.

#     Returns:
#         The color as 4 bytes.
#     """
#     return color.to_bytes(4, "little" if fmt == 0 else "big")


# def put_pixel(data, line, bpp, fmt, w, h, x, y, color):
#     """Paint 100 consecutive pixels of a row, starting at (x, y).

#     Nothing is painted if (x, y) is outside the image.

#     Args:
#         data: Image buffer from ``mlx_get_data_addr``.
#         line: Size of one image row, in bytes.
#         bpp: Bits per pixel of the image.
#         fmt: Image endianness: 0 for little-endian, otherwise big-endian.
#         w: Image width, in pixels.
#         h: Image height, in pixels.
#         x: Column of the first pixel.
#         y: Row of the pixels.
#         color: Color in 0xAARRGGBB format.
#     """
#     if 0 <= x < w and 0 <= y < h:
#         off = get_offset(x, y, line, bpp)
#         data[off : off + 4 * 100] = color_bytes(color, fmt) * 100


# def game_test(WIN_W: int = 640, WIN_H: int = 480) -> None:
#     """Open a window and draw a red line to check that MLX works.

#     Args:
#         WIN_W: Window width, in pixels.
#         WIN_H: Window height, in pixels.

#     Raises:
#         SystemExit: If MLX, the window or the image cannot be created.
#     """
#     m = Mlx()

#     # Sync with graphic system
#     mlx_ptr = m.mlx_init()

#     if mlx_ptr is None:
#         raise SystemExit("[ERROR]: Failure initializing MLX")

#     # Create a window  and receive its pointer
#     win_ptr = m.mlx_new_window(mlx_ptr, WIN_W, WIN_H, "Hello, window!")
#     if win_ptr is None:
#         raise SystemExit("[ERROR]: Failure creating the window")

#     # Creates a image and get its memory
#     img_w, img_h = 320, 240
#     img = m.mlx_new_image(mlx_ptr, img_w, img_h)
#     if img is None:
#         raise SystemExit("[ERROR]: Failure creating the image")

#     # Edit the image
#     data, bpp, line, fmt = m.mlx_get_data_addr(img)
#     put_pixel(data, line, bpp, fmt, img_w, img_h, 50, 50, rgb(255, 0, 0))

#     # Showing image
#     m.mlx_put_image_to_window(mlx_ptr, win_ptr, img, 50, 50)

#     m.mlx_loop(mlx_ptr)


# if __name__ == "__main__":
#     game_test()

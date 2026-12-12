"""App icon: a figure fading out from the bottom up on a purple tile, plus two sparkles."""
import io
import math
import sys

import cairocffi as cairo
from PIL import Image

SIZES = [16, 24, 32, 48, 64, 128, 256]


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def star(c, x, y, s):
    """Four-point sparkle centred on (x, y)."""
    pts = [(x, y - s), (x + s, y), (x, y + s), (x - s, y)]
    c.move_to(*pts[0])
    for i in range(4):
        nx, ny = pts[(i + 1) % 4]
        c.curve_to(x, y, x, y, nx, ny)
    c.close_path()


def draw(n):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
    c = cairo.Context(surf)
    c.scale(n / 256, n / 256)
    rounded(c, 8, 8, 240, 240, 54)
    bg = cairo.LinearGradient(0, 0, 256, 256)
    bg.add_color_stop_rgb(0, 0.43, 0.16, 0.85)
    bg.add_color_stop_rgb(1, 0.12, 0.23, 0.54)
    c.set_source(bg)
    c.fill_preserve()
    c.clip()
    fade = cairo.LinearGradient(0, 70, 0, 222)
    fade.add_color_stop_rgba(0, 1, 1, 1, 1)
    fade.add_color_stop_rgba(0.42, 1, 1, 1, 0.95)
    fade.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(fade)
    c.arc(128, 98, 36, 0, 2 * math.pi)
    c.fill()
    c.move_to(50, 250)
    c.curve_to(50, 178, 88, 146, 128, 146)
    c.curve_to(168, 146, 206, 178, 206, 250)
    c.close_path()
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.95)
    star(c, 200, 62, 20)
    star(c, 58, 54, 12)
    c.fill()
    buf = io.BytesIO()
    surf.write_to_png(buf)
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGBA")


def sidebar(path):
    """164x314 side image for the installer's welcome/finish pages."""
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 164, 314)
    c = cairo.Context(surf)
    bg = cairo.LinearGradient(0, 0, 164, 314)
    bg.add_color_stop_rgb(0, 0.36, 0.13, 0.75)
    bg.add_color_stop_rgb(1, 0.09, 0.16, 0.42)
    c.set_source(bg)
    c.paint()
    buf = io.BytesIO()
    draw(96).save(buf, "PNG")
    buf.seek(0)
    c.set_source_surface(cairo.ImageSurface.create_from_png(buf), 34, 60)
    c.paint()
    c.set_source_rgb(1, 1, 1)
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(19)
    for i, word in enumerate(("Invisibility", "Cloak")):
        w = c.text_extents(word)[4]  # x_advance
        c.move_to((164 - w) / 2, 196 + i * 24)
        c.show_text(word)
    buf = io.BytesIO()
    surf.write_to_png(buf)
    Image.open(buf).convert("RGB").save(path, "BMP")


if __name__ == "__main__":
    images = [draw(n) for n in SIZES]
    images[-1].save(sys.argv[1], format="ICO", sizes=[(n, n) for n in SIZES], append_images=images[:-1])
    sidebar(sys.argv[1].replace("icon.ico", "sidebar.bmp"))

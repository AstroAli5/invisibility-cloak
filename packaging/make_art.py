"""Draws the brand art: a pixel-art ghost made of a red cloth, with a chunk erased by a selection
marquee down to the transparency checkerboard. Writes packaging/icon.ico, packaging/sidebar.bmp,
docs/logo.png and docs/banner.png.

Run from the repo root: python3 packaging/make_art.py
Needs pillow, cairocffi, and the fonts Inter and Press Start 2P (SIL OFL) installed for fontconfig.
"""
import io
import math
from pathlib import Path

import cairocffi as cairo
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
G = 32                                   # the sprite is drawn on a 32 x 32 pixel grid
PAL = dict(outline=(42, 10, 20), fill=(232, 56, 79), shade=(186, 34, 62), shine=(255, 140, 152),
           white=(255, 255, 255), grey=(206, 206, 212), ant=(20, 20, 20), spark=(255, 230, 107))
TILT = math.radians(-11)
MARQUEE = (17, 17, 27, 28)               # x0, y0, x1, y1 of the selection that erased the chunk


def ghost(x, y):
    """(inside?, u) for a point, in the upright ghost's frame: round head, three-drip hem."""
    dx, dy = x - 15.5, y - 16.5
    u = 15.5 + dx * math.cos(TILT) - dy * math.sin(TILT)
    v = 16.5 + dx * math.sin(TILT) + dy * math.cos(TILT)
    if v < 12.5:
        return (u - 15.5) ** 2 + (v - 12.5) ** 2 <= 9.2 ** 2, u
    half = 9.2 + (v - 12.5) * 0.06
    if abs(u - 15.5) > half:
        return False, u
    t = (u - (15.5 - half)) / (2 * half / 3) - 0.5
    return v <= 24.6 + 2.6 * (0.5 + 0.5 * math.cos(2 * math.pi * t)), u


def sprite():
    img = Image.new("RGBA", (G, G), (0, 0, 0, 0))
    px = img.load()
    put = lambda x, y, c: px.__setitem__((x, y), PAL[c] + (255,))
    x0, y0, x1, y1 = MARQUEE
    in_sel = lambda x, y: x0 < x < x1 and y0 < y < y1
    body = [[ghost(x + .5, y + .5)[0] for x in range(G)] for y in range(G)]
    for y in range(G):
        for x in range(G):
            if in_sel(x, y):
                continue
            if body[y][x]:
                put(x, y, "shade" if ghost(x + .5, y + .5)[1] > 20.5 else "fill")
            elif any(0 <= x + a < G and 0 <= y + b < G and body[y + b][x + a] and not in_sel(x + a, y + b)
                     for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                put(x, y, "outline")
    for y in range(y0 + 1, y1):                       # erased: transparency checkerboard
        for x in range(x0 + 1, x1):
            put(x, y, "white" if (x + y) % 2 else "grey")
    border = ([(x, y0) for x in range(x0, x1 + 1)] + [(x1, y) for y in range(y0 + 1, y1 + 1)] +
              [(x, y1) for x in range(x1 - 1, x0 - 1, -1)] + [(x0, y) for y in range(y1 - 1, y0, -1)])
    for i, (x, y) in enumerate(border):               # marching ants
        put(x, y, "ant" if i // 2 % 2 == 0 else "white")
    for x, y in ((10, 6), (11, 5), (12, 5), (9, 7), (9, 8)):
        put(x, y, "shine")
    for x, y in ((11, 12), (12, 12), (11, 13), (12, 13), (11, 14), (12, 14), (17, 12), (18, 12), (19, 13)):
        put(x, y, "outline")                          # one eye wide open, one deadpan
    put(11, 12, "white")
    for x, y in ((29, 19), (28, 22), (30, 24), (29, 27), (30, 29)):
        put(x, y, "fill")                             # erased pixels drifting away
    for x, y in ((25, 3), (24, 4), (25, 4), (26, 4), (25, 5)):
        put(x, y, "spark")
    return img


def scaled(img, size):
    """Pixel-perfect at multiples of 32; box-filtered for the in-between icon sizes."""
    if size % G == 0:
        return img.resize((size, size), Image.NEAREST)
    return img.resize((G * 12, G * 12), Image.NEAREST).resize((size, size), Image.BOX)


def to_image(s):
    buf = io.BytesIO()
    s.write_to_png(buf)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def text(c, s, x, y, size, rgba, family, center_w=None):
    c.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    if center_w:
        x = (center_w - c.text_extents(s)[4]) / 2
    c.move_to(x, y)
    c.set_source_rgba(*rgba)
    c.show_text(s)


def backdrop(c, w, h, cell):
    c.set_source_rgb(.06, .05, .10); c.paint()
    g = cairo.RadialGradient(w / 2, h * .38, 0, w / 2, h * .38, w * .55)
    g.add_color_stop_rgba(0, .55, .16, .30, .35); g.add_color_stop_rgba(1, .55, .16, .30, 0)
    c.set_source(g); c.paint()
    c.set_source_rgba(1, 1, 1, .045); c.set_line_width(1)
    for x in range(0, w, cell):
        c.move_to(x + .5, 0); c.line_to(x + .5, h)
    for y in range(0, h, cell):
        c.move_to(0, y + .5); c.line_to(w, y + .5)
    c.stroke()


def banner(icon, path):
    W, H = 1280, 640
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    backdrop(c, W, H, 32)
    text(c, "INVISIBILITY CLOAK", 0, 420, 50, (1, 1, 1, 1), "Press Start 2P", W)
    text(c, "Hold up a cloth. Watch it disappear. Live, on your webcam.", 0, 486, 28, (1, 1, 1, .74), "Inter", W)
    text(c, "WINDOWS 10/11  *  REAL-TIME  *  OPEN SOURCE", 0, 558, 14, (1, .55, .65, .9), "Press Start 2P", W)
    img = to_image(s)
    img.alpha_composite(scaled(icon, 256), ((W - 256) // 2, 70))
    img.convert("RGB").save(path, "PNG")


def sidebar(icon, path):
    """164x314 side image for the installer's welcome/finish pages."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 164, 314)
    c = cairo.Context(s)
    backdrop(c, 164, 314, 16)
    text(c, "INVISIBILITY", 0, 214, 11, (1, 1, 1, 1), "Press Start 2P", 164)
    text(c, "CLOAK", 0, 234, 11, (1, 1, 1, 1), "Press Start 2P", 164)
    img = to_image(s)
    img.alpha_composite(scaled(icon, 96), (34, 72))
    img.convert("RGB").save(path, "BMP")


if __name__ == "__main__":
    icon = sprite()
    scaled(icon, 256).save(ROOT / "docs" / "logo.png")
    sizes = [16, 24, 32, 48, 64, 128, 256]
    imgs = [scaled(icon, n) for n in sizes]
    imgs[-1].save(ROOT / "packaging" / "icon.ico", format="ICO", sizes=[(n, n) for n in sizes], append_images=imgs[:-1])
    sidebar(icon, ROOT / "packaging" / "sidebar.bmp")
    banner(icon, ROOT / "docs" / "banner.png")
    print("wrote docs/logo.png, docs/banner.png, packaging/icon.ico, packaging/sidebar.bmp")

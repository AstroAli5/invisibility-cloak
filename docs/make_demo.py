"""Regenerates the README visuals from the real app.

Draws an illustrated room and a person holding a red cloth, plays it to Chrome as a fake webcam,
drives the app page, and saves genuine app output: docs/before.png, docs/after.png, docs/demo.gif,
plus docs/banner.png. Needs: cairocffi, pillow, playwright, google-chrome, ffmpeg, and a Linux build
of the app (go build -o dist/cloak-linux .).
"""
import io
import math
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import cairocffi as cairo
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
W, H, FPS = 1280, 720, 15
EMPTY_S, PERSON_S = 3, 9


def rgb(c, r, g, b, a=1):
    c.set_source_rgba(r / 255, g / 255, b / 255, a)


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def draw_room():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    wall = cairo.LinearGradient(0, 0, 0, H)
    wall.add_color_stop_rgb(0, 238 / 255, 232 / 255, 220 / 255)
    wall.add_color_stop_rgb(1, 222 / 255, 214 / 255, 198 / 255)
    c.set_source(wall)
    c.paint()
    # window with sky and distant hills
    rgb(c, 248, 248, 245); c.rectangle(860, 80, 340, 400); c.fill()
    sky = cairo.LinearGradient(0, 96, 0, 464)
    sky.add_color_stop_rgb(0, 120 / 255, 180 / 255, 235 / 255)
    sky.add_color_stop_rgb(1, 205 / 255, 228 / 255, 245 / 255)
    c.set_source(sky); c.rectangle(876, 96, 308, 368); c.fill()
    rgb(c, 150, 175, 200)
    c.move_to(876, 400)
    for i in range(0, 309, 22):
        c.line_to(876 + i, 380 - 28 * math.sin(i / 40) - 10 * math.sin(i / 13))
    c.line_to(1184, 464); c.line_to(876, 464); c.close_path(); c.fill()
    rgb(c, 248, 248, 245); c.rectangle(1026, 96, 8, 368); c.fill()
    rgb(c, 230, 226, 218); c.rectangle(848, 476, 364, 14); c.fill()
    # framed poster
    rgb(c, 50, 52, 60); c.rectangle(470, 110, 190, 230); c.fill()
    rgb(c, 245, 240, 228); c.rectangle(482, 122, 166, 206); c.fill()
    rgb(c, 30, 140, 140); c.arc(540, 200, 44, 0, 2 * math.pi); c.fill()
    rgb(c, 230, 185, 60); c.arc(596, 258, 34, 0, 2 * math.pi); c.fill()
    rgb(c, 40, 60, 120); c.rectangle(500, 290, 130, 10); c.fill()
    # shelf with books
    rgb(c, 205, 178, 130); c.rectangle(70, 320, 360, 16); c.fill()
    x = 90
    for w_, h_, col in ((26, 96, (40, 60, 120)), (22, 82, (30, 130, 130)), (30, 104, (230, 185, 60)),
                        (20, 88, (110, 80, 160)), (28, 98, (70, 140, 80)), (24, 76, (40, 60, 120))):
        rgb(c, *col); c.rectangle(x, 320 - h_, w_, h_); c.fill(); x += w_ + 4
    rgb(c, 250, 250, 250); rounded(c, 330, 270, 54, 50, 8); c.fill()
    rgb(c, 60, 150, 80)
    for a in (-0.9, -0.3, 0.3, 0.9):
        c.save(); c.translate(357, 272); c.rotate(a); c.scale(1, 2.4); c.arc(0, -14, 12, 0, 2 * math.pi); c.restore(); c.fill()
    # floor plant
    rgb(c, 70, 150, 85)
    for a in (-1.1, -0.6, -0.15, 0.3, 0.8, 1.2):
        c.save(); c.translate(150, 560); c.rotate(a); c.scale(1, 3.2); c.arc(0, -22, 20, 0, 2 * math.pi); c.restore(); c.fill()
    rgb(c, 236, 236, 232); rounded(c, 105, 540, 90, 110, 14); c.fill()
    # desk
    desk = cairo.LinearGradient(0, 610, 0, H)
    desk.add_color_stop_rgb(0, 214 / 255, 188 / 255, 142 / 255)
    desk.add_color_stop_rgb(1, 196 / 255, 168 / 255, 122 / 255)
    c.set_source(desk); c.rectangle(0, 610, W, H - 610); c.fill()
    rgb(c, 180, 152, 108); c.rectangle(0, 610, W, 5); c.fill()
    return s


def draw_person(c, t):
    cx = W / 2 + 50 * math.sin(2 * math.pi * t / 3)
    # hoodie body and arms
    rgb(c, 45, 55, 82)
    c.move_to(cx - 190, H); c.curve_to(cx - 190, 420, cx - 120, 360, cx, 360)
    c.curve_to(cx + 120, 360, cx + 190, 420, cx + 190, H); c.close_path(); c.fill()
    # head and hair
    rgb(c, 205, 150, 115); c.rectangle(cx - 26, 300, 52, 70); c.fill()
    rgb(c, 224, 172, 140); c.arc(cx, 255, 72, 0, 2 * math.pi); c.fill()
    rgb(c, 40, 30, 26)
    for i in range(14):
        a = math.pi + i * math.pi / 13
        c.arc(cx + 70 * math.cos(a), 238 + 62 * math.sin(a), 26, 0, 2 * math.pi); c.fill()
    # the red cloth, gently waving, with vertical folds
    top, bottom, half = 400, 640, 170
    folds = cairo.LinearGradient(cx - half, 0, cx + half, 0)
    for i in range(9):
        shade = (205, 35, 45) if i % 2 == 0 else (160, 24, 34)
        folds.add_color_stop_rgb(i / 8, *(v / 255 for v in shade))
    c.set_source(folds)
    c.move_to(cx - half, top)
    c.line_to(cx + half, top)
    for i in range(0, 2 * half + 1, 10):
        x = cx + half - i
        c.line_to(x + 6 * math.sin(t * 3 + i / 30), bottom + 10 * math.sin(t * 4 + i / 45))
    c.close_path(); c.fill()
    # hands on the top corners
    rgb(c, 224, 172, 140)
    for hx in (cx - half + 6, cx + half - 6):
        c.arc(hx, top + 4, 24, 0, 2 * math.pi); c.fill()


def make_feed(path):
    room = draw_room()
    frames = EMPTY_S * FPS + PERSON_S * FPS
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", path],
                          stdin=subprocess.PIPE)
    for f in range(frames):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_source_surface(room); c.paint()
        if f >= EMPTY_S * FPS:
            draw_person(c, f / FPS)
        s.flush()
        ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close()
    assert ff.wait() == 0


def capture(feed, out):
    server = subprocess.Popen([str(ROOT / "dist" / "cloak-linux")], stdout=subprocess.PIPE, text=True)
    url = server.stdout.readline().strip()
    videos = Path.home() / "Videos" / "Invisibility Cloak"
    shutil.rmtree(videos, ignore_errors=True)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=[
                "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                f"--use-file-for-fake-video-capture={feed}"])
            page = b.new_page(viewport={"width": 1280, "height": 820}, device_scale_factor=1)
            page.goto(url)
            page.wait_for_function("W > 0", timeout=15000)
            red = lambda: page.evaluate("(() => { const d = sctx.getImageData(SW >> 1, 250, 1, 1).data; return d[0] > 140 && d[1] < 80; })()")

            def wait_for(want, timeout=20):
                end = time.time() + timeout
                while red() != want:
                    assert time.time() < end, "fake camera loop never switched"
                    time.sleep(0.02)

            wait_for(True); wait_for(False)            # the empty room just started
            page.keyboard.press("b"); page.evaluate("countdownEnd = performance.now()")
            page.wait_for_function("haveBg", timeout=5000)
            wait_for(True)                             # person is back with the cloth
            page.wait_for_timeout(400)
            box = page.locator("#out").bounding_box()
            k = min(box["width"] / 1280, box["height"] / 720)
            page.mouse.click(box["x"] + (box["width"] - 1280 * k) / 2 + 640 * k,
                             box["y"] + (box["height"] - 720 * k) / 2 + 520 * k)
            page.wait_for_function("target !== null")
            page.evaluate("document.getElementById('toast').classList.remove('show')")
            page.keyboard.press(" "); page.wait_for_timeout(200)
            page.screenshot(path=str(out / "before.png"))
            page.keyboard.press(" "); page.wait_for_timeout(200)
            page.screenshot(path=str(out / "after.png"))
            page.keyboard.press(" ")                   # clip: 1.5 s plain, then the cloak switches on
            page.keyboard.press("r"); page.wait_for_timeout(1500)
            page.keyboard.press(" "); page.wait_for_timeout(4000)
            page.keyboard.press("r")
            page.wait_for_function("document.getElementById('toast').textContent.startsWith('Saved')")
            b.close()
    finally:
        server.terminate()
    clip = next(videos.glob("*.mp4"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(clip), "-vf",
                    "fps=12,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=sierra2_4a",
                    str(out / "demo.gif")], check=True)


def banner(out):
    """1280x640 social preview: icon, name, tagline and a crop of the real 'after' shot."""
    import sys
    sys.path.insert(0, str(ROOT / "packaging"))
    from make_icon import draw as draw_icon
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 640)
    c = cairo.Context(s)
    bg = cairo.LinearGradient(0, 0, 1280, 640)
    bg.add_color_stop_rgb(0, 0.13, 0.06, 0.30)
    bg.add_color_stop_rgb(1, 0.05, 0.10, 0.25)
    c.set_source(bg); c.paint()
    icon = draw_icon(150)
    shot = Image.open(out / "after.png").convert("RGB").crop((200, 110, 1080, 690)).resize((560, 369), Image.LANCZOS)
    for img, (x, y) in ((icon, (80, 120)), (shot, (650, 136))):
        buf = io.BytesIO(); img.save(buf, "PNG"); buf.seek(0)
        surf = cairo.ImageSurface.create_from_png(buf)
        if img is shot:
            c.save(); rounded(c, x, y, 560, 369, 18); c.clip()
        c.set_source_surface(surf, x, y); c.paint()
        if img is shot:
            c.restore()
    c.set_source_rgba(1, 1, 1, 1)
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(64); c.move_to(80, 350); c.show_text("Invisibility")
    c.move_to(80, 422); c.show_text("Cloak")
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_source_rgba(1, 1, 1, 0.78); c.set_font_size(24)
    c.move_to(80, 478); c.show_text("Hold up a cloth. Disappear.")
    c.move_to(80, 512); c.show_text("Real time, on your webcam.")
    c.set_source_rgba(1, 1, 1, 0.5); c.set_font_size(18)
    c.move_to(80, 566); c.show_text("Windows 10 / 11  ·  free  ·  open source")
    c.set_source_rgba(1, 1, 1, 0.65); c.set_font_size(16)
    c.move_to(650, 540); c.show_text("Real app output: the red cloth shows the room behind it")
    s.write_to_png(str(out / "banner.png"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        feed = os.path.join(d, "demo.y4m")
        make_feed(feed)
        capture(feed, DOCS)
    banner(DOCS)
    for f in ("before.png", "after.png", "demo.gif", "banner.png"):
        print(f, os.path.getsize(DOCS / f) // 1024, "KB")

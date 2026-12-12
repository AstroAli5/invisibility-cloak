"""End-to-end test: drives the real app page in Chrome with a fake webcam and checks every feature.

Run from the repo root after `go build -o dist/cloak-linux .`:  python3 tests/e2e.py
Needs playwright (pip), google-chrome and ffmpeg.
"""
import glob
import os
import shutil
import subprocess
import sys
import time
import urllib.request

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "dist" / "cloak-linux")
FEED = str(ROOT / "tests" / "feed.y4m")
OUT = os.path.expanduser("~/Videos/Invisibility Cloak")
SHOTS = str(ROOT / "tests" / "shots")

ROOM_AT_CLOTH = (130, 117, 78)   # wall colour behind the cloth centre
RED, GREY = (220, 30, 30), (128, 128, 128)


def near(px, rgb, tol=28):
    return all(abs(a - b) <= tol for a, b in zip(px, rgb))


def main():
    if not os.path.exists(FEED):
        subprocess.run([sys.executable, str(ROOT / "tests" / "make_feed.py"), FEED], check=True)
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(SHOTS, exist_ok=True)
    server = subprocess.Popen([APP], stdout=subprocess.PIPE, text=True)
    url = server.stdout.readline().strip()
    addr = url.split("//")[1].rstrip("/")
    print("server", url)
    try:
        # the save endpoint must refuse requests that don't come from the app's own page
        for headers in ({}, {"Origin": "https://evil.example"}):
            req = urllib.request.Request(f"{url}save?name=x.png", data=b"x", headers=headers, method="POST")
            try:
                urllib.request.urlopen(req)
                raise AssertionError(f"save accepted foreign request {headers}")
            except urllib.error.HTTPError as e:
                assert e.code == 403, e.code
        print("ok  save endpoint rejects foreign requests")

        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=[
                "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                f"--use-file-for-fake-video-capture={FEED}", "--autoplay-policy=no-user-gesture-required"])
            page = browser.new_page(viewport={"width": 1280, "height": 820})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: m.type == "error" and errors.append(m.text))
            page.goto(url)
            page.wait_for_function("W > 0", timeout=15000)
            W, H = page.evaluate("[W, H]")
            sx = W / 640
            cloth = (int((639 - 320) * sx), int(225 * sx))    # mirrored feed coords -> app coords
            body = (int((639 - 210) * sx), int(100 * sx))
            poster = (int((639 - 80) * sx), int(90 * sx))           # green poster on the wall
            bluebox = (int((639 - 540) * sx), int(265 * sx))        # blue box in the room
            print("ok  camera running", W, H)

            raw = lambda x, y: page.evaluate(f"Array.from(sctx.getImageData({x >> 1},{y >> 1},1,1).data.slice(0,3))")
            shown = lambda x, y: page.evaluate(f"Array.from(ctx.getImageData({x},{y},1,1).data.slice(0,3))")

            def wait_phase(rgb, timeout=10):
                end = time.time() + timeout
                while time.time() < end:
                    if near(raw(*cloth), rgb):
                        return
                    time.sleep(0.03)
                raise AssertionError(f"feed never showed {rgb}, last {raw(*cloth)}")

            # pure colour logic: grey is rejected, red split across hue 178/2 stays red
            checks = page.evaluate("""() => {
              const patch = rgb => { const a = new Uint8ClampedArray(11 * 11 * 4);
                for (let i = 0; i < 121; i++) a.set([...rgb, 255], i * 4); return a; };
              const red = pickColor(patch([205, 35, 45]), 11, 11, 5, 5), grey = pickColor(patch([128, 128, 128]), 11, 11, 5, 5);
              return {redFold: colourMatch(red, 160, 24, 34, 1), redSkin: colourMatch(red, 224, 172, 140, 1),
                      redGrey: colourMatch(red, 128, 128, 128, 1), greyLighter: colourMatch(grey, 150, 150, 150, 1),
                      greyBlack: colourMatch(grey, 30, 30, 30, 1), greySkin: colourMatch(grey, 224, 172, 140, 1)};
            }""")
            assert checks == {"redFold": True, "redSkin": False, "redGrey": False,
                              "greyLighter": True, "greyBlack": False, "greySkin": False}, checks
            print("ok  colour matching: folds match, skin/other shades do not, greys work")

            # step 1: start the background grab right as the empty-room part of the loop begins
            page.screenshot(path=f"{SHOTS}/1-start.png")
            wait_phase(RED)
            wait_phase(ROOM_AT_CLOTH)
            page.keyboard.press("b")
            assert page.evaluate("countdownEnd > 0"), "B should start the countdown"
            page.wait_for_timeout(300)
            page.screenshot(path=f"{SHOTS}/2-countdown.png")
            page.evaluate("countdownEnd = performance.now()")  # skip the rest of the 3 s countdown
            page.wait_for_function("haveBg", timeout=5000)
            print("ok  background captured")

            # step 2: clicking the room is refused, clicking the cloth works
            wait_phase(RED)
            box = page.locator("#out").bounding_box()
            k = min(box["width"] / W, box["height"] / H)
            click = lambda x, y: page.mouse.click(box["x"] + (box["width"] - W * k) / 2 + x * k,
                                                  box["y"] + (box["height"] - H * k) / 2 + y * k)
            click(*poster)
            page.wait_for_function("document.getElementById('toast').textContent.includes('part of the room')", timeout=3000)
            assert page.evaluate("target === null"), "a click on the room must not set the cloak colour"
            print("ok  clicking the room is refused")
            wait_phase(RED)
            click(*cloth)
            page.wait_for_function("target !== null", timeout=3000)
            print("ok  cloak colour picked", page.evaluate("target"))
            page.wait_for_timeout(250)
            assert near(raw(*cloth), RED), "feed should still show the cloth"
            got = shown(*cloth)
            assert near(got, ROOM_AT_CLOTH), f"cloth should show the wall behind it, got {got}"
            assert near(shown(*body), GREY), f"rest of the person stays visible, got {shown(*body)}"
            page.screenshot(path=f"{SHOTS}/3-invisible.png")
            print("ok  cloth is invisible, person still visible")

            # the room can never vanish, even when the cloak colour matches part of it (the blue box)
            saved = page.evaluate("target")
            page.evaluate("""() => { const a = new Uint8ClampedArray(11 * 11 * 4);
              for (let i = 0; i < 121; i++) a.set([40, 70, 200, 255], i * 4); target = pickColor(a, 11, 11, 5, 5); maskF.fill(0); }""")
            page.wait_for_timeout(300)
            assert near(shown(*bluebox), raw(*bluebox)), f"room pixel changed: {shown(*bluebox)} vs {raw(*bluebox)}"
            page.evaluate("t => { target = t; maskF.fill(0); }", saved)
            wait_phase(RED)
            page.wait_for_timeout(250)
            print("ok  room stays put even when the cloak colour matches it")

            # Space toggles the effect
            page.keyboard.press(" ")
            page.wait_for_timeout(250)
            wait_phase(RED)
            page.wait_for_timeout(150)
            assert near(shown(*cloth), RED), f"cloak off should show the red cloth, got {shown(*cloth)}"
            page.screenshot(path=f"{SHOTS}/4-cloak-off.png")
            page.keyboard.press(" ")
            print("ok  space toggles the cloak")

            # record ~3 s, then a photo
            page.keyboard.press("r")
            page.wait_for_timeout(300)
            assert page.evaluate("recorder !== null"), "R should start recording"
            page.screenshot(path=f"{SHOTS}/5-recording.png")
            page.wait_for_timeout(2700)
            page.keyboard.press("r")
            page.wait_for_function("document.getElementById('toast').textContent.startsWith('Saved cloak-')", timeout=5000)
            print("ok  recording saved:", page.text_content("#toast"))
            time.sleep(1.1)  # photo gets a different timestamp
            wait_phase(RED)
            page.keyboard.press("s")
            page.wait_for_function("document.getElementById('toast').textContent.includes('.png')", timeout=5000)
            print("ok  photo saved:", page.text_content("#toast"))
            assert not errors, errors
            print("ok  no page errors")
            browser.close()
    finally:
        server.terminate()

    files = sorted(glob.glob(f"{OUT}/*"))
    print("files:", [os.path.basename(f) + f" ({os.path.getsize(f)} B)" for f in files])
    clip = next(f for f in files if f.endswith((".mp4", ".webm")))
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration",
                            "-of", "compact", clip], capture_output=True, text=True).stdout
    print("clip:", probe.strip().replace("\n", " | "))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "1.5", "-i", clip, "-frames:v", "1", f"{SHOTS}/6-clip-frame.png"])
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    sys.exit(main())

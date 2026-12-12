"""Dark-room test: a dim, blue-tinted, noisy webcam (a room at night). The room must stay put and the cloth
must vanish. Run from the repo root after `go build -o dist/cloak-linux .`:  python3 tests/dark_room.py
"""
import subprocess, sys, time
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FEED = "/tmp/dark-room.y4m"
W, H, FPS = 640, 360, 10
rng = np.random.default_rng(1)
room = np.zeros((H, W, 3), np.float32)
room[:] = np.linspace(60, 200, W)[None, :, None] * np.array([1, 0.9, 0.6])
room[40:140, 40:120] = (40, 170, 60); room[200:330, 480:600] = (40, 70, 200); room[250:360, 150:500] = (90, 60, 40)
person = room.copy(); person[60:360, 200:440] = (128, 128, 128); person[150:300, 240:400] = (220, 30, 30)
person[300:360, 220:420] = (25, 25, 30)                      # dark shirt
def dark(img):                                                 # night: dim, blue cast, sensor noise
    f = img * 0.35 * np.array([0.8, 0.9, 1.3]) + rng.normal(0, 8, img.shape)
    return np.clip(f, 0, 255).astype(np.uint8)
frames = [dark(room) for _ in range(30)] + [dark(person) for _ in range(30)]
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                "-i", "-", "-pix_fmt", "yuv420p", FEED], input=b"".join(f.tobytes() for f in frames), check=True)

server = subprocess.Popen([str(ROOT / "dist" / "cloak-linux")], stdout=subprocess.PIPE, text=True)
url = server.stdout.readline().strip()
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-fake-ui-for-media-stream",
            "--use-fake-device-for-media-stream", "--use-file-for-fake-video-capture=" + FEED])
        pg = b.new_page(viewport={"width": 1280, "height": 820})
        pg.goto(url); pg.wait_for_function("W > 0")
        redish = lambda: pg.evaluate("(() => { const d = sctx.getImageData(160, 112, 1, 1).data; return d[0] > d[2] + 25; })()")
        def wait(v):
            end = time.time() + 15
            while redish() != v:
                assert time.time() < end; time.sleep(0.02)
        wait(True); wait(False)
        pg.evaluate("countdownEnd = performance.now()"); pg.wait_for_function("haveBg")
        wait(True); pg.wait_for_timeout(300)
        pg.evaluate("clicks.push([160, 112])")                  # centre of the cloth (mirrored, half-res)
        pg.wait_for_function("target !== null"); pg.wait_for_timeout(1200)
        stats = pg.evaluate("""() => {
          let room = 0, roomN = 0, cloth = 0, clothN = 0;
          for (let y = 0; y < SH; y++) for (let x = 0; x < SW; x++) {
            const fx = 639 - x * 2, fy = y * 2, m = maskA[y * SW + x];
            const inPerson = fx >= 190 && fx < 450 && fy >= 50;
            const inCloth = fx >= 250 && fx < 390 && fy >= 160 && fy < 290;
            if (!inPerson) { room += m; roomN++; }
            if (inCloth) { cloth += m; clothN++; }
          }
          return {roomCloaked: room / roomN, clothCloaked: cloth / clothN};
        }""")
        b.close()
finally:
    server.terminate()
print(stats)
assert stats["roomCloaked"] < 0.002, stats
assert stats["clothCloaked"] > 0.9, stats
print("ok  dark room: nothing in the room vanished, the whole cloth did")

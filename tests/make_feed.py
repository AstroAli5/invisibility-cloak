"""Fake webcam feed: 3 s empty room, then 3 s of a grey 'person' holding a red cloth. Loops in Chrome."""
import subprocess
import sys

import numpy as np

W, H, FPS = 640, 360, 10
ROOM = np.zeros((H, W, 3), np.uint8)
ROOM[:] = np.linspace(60, 200, W, dtype=np.uint8)[None, :, None] * np.array([1, 0.9, 0.6])  # warm gradient wall
ROOM[40:140, 40:120] = (40, 170, 60)      # green poster, left
ROOM[200:330, 480:600] = (40, 70, 200)    # blue box, right
ROOM[250:360, 150:500] = (90, 60, 40)     # brown desk behind the person

person = ROOM.copy()
person[60:360, 200:440] = (128, 128, 128)  # grey person
person[150:300, 240:400] = (220, 30, 30)   # red cloth

frames = [ROOM] * (3 * FPS) + [person] * (3 * FPS)
ff = subprocess.run(
    ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-pix_fmt", "yuv420p", sys.argv[1]],
    input=b"".join(f.tobytes() for f in frames))
sys.exit(ff.returncode)

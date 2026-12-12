<div align="center">

<img src="docs/banner.png" alt="Invisibility Cloak: hold up a cloth and disappear, in real time on your webcam" width="100%">

[![Build](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml/badge.svg)](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/v/release/AstroAli5/invisibility-cloak?color=7c3aed&label=release)](https://github.com/AstroAli5/invisibility-cloak/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/AstroAli5/invisibility-cloak/total?color=2563eb)](https://github.com/AstroAli5/invisibility-cloak/releases)
![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)

### [⬇&nbsp; Download for Windows](https://github.com/AstroAli5/invisibility-cloak/releases/latest/download/InvisibilityCloak-Setup.exe)

<sub>2.2 MB · no admin rights · nothing leaves your PC</sub>

<br>

<img src="docs/demo.gif" alt="Demo: a person holds up a red cloth, then the cloth turns see-through and shows the room behind it" width="720">

</div>

## What it does

Hold up a cloth in one bright colour and it turns **see-through**: you see the room behind it, live on your webcam. It's the movie invisibility-cloak trick, done with computer vision in under 500 lines.

- 🎯 **Any bright colour**: click the cloth and the app learns its colour (red works best in most rooms)
- ⚡ **Real time and private**: everything runs on your PC, nothing is uploaded
- 🎬 **Record clips and photos**: MP4 videos and PNG photos go straight to `Videos › Invisibility Cloak`
- 🪶 **Tiny and clean**: one small installer, Start menu and desktop shortcuts, uninstalls from Settings

| Cloak off | Cloak on |
|---|---|
| ![The app with the cloak off: a person holding a red cloth](docs/before.png) | ![The app with the cloak on: the cloth shows the wall and desk behind it](docs/after.png) |

## How to use

1. **Install** with [`InvisibilityCloak-Setup.exe`](https://github.com/AstroAli5/invisibility-cloak/releases/latest). If Windows says *"Windows protected your PC"*, click **More info → Run anyway** (the app isn't code-signed).
2. **Capture the background**: click **Capture background** (or press **B**) and get completely out of the camera's view during the 3-second countdown.
3. **Come back with a bright cloth** (red, green or blue; not grey, white or black) and **click on it** in the video.
4. You're invisible. Press **R** to record.

| Key | Does |
|:---:|---|
| <kbd>B</kbd> | Capture the empty room |
| *click* | Pick the cloak colour |
| <kbd>Space</kbd> | Cloak on / off |
| <kbd>R</kbd> | Start / stop recording |
| <kbd>S</kbd> | Save a photo |

> [!TIP]
> Keep the camera still and the light steady. If you move either, capture the background again. Anything in the room with the cloth's colour disappears too, so pick a colour your room doesn't have.

## How it works

```mermaid
flowchart LR
    cam([Webcam frame]) --> hsv[Mirror, shrink,<br/>convert to HSV]
    hsv --> test{Close to the cloth's hue<br/>and colourful enough?}
    test --> mask[Mask]
    mask --> clean[Erode + dilate<br/>+ soft edges]
    plate[(Empty-room plate<br/>average of 10 frames)] --> swap
    clean --> swap[Swap masked pixels<br/>for the room]
    swap --> out([Screen and recording])
```

The app is a small Go program that opens a window with Windows' built-in **Edge WebView2** engine and serves it one page from `127.0.0.1`. That page does the computer vision in plain JavaScript:

- **Mask**: each frame is checked at half resolution. A pixel counts as cloak when its hue is within the tolerance of the colour you clicked and it is saturated and bright enough, so grey walls and shadows stay put. Hue wraps around, so red works on both sides of 0°.
- **Clean up**: an erode removes speckles, a dilate swallows the cloth's edges, and a blur softens the cut.
- **Composite**: the masked area is punched out of the live frame and the saved empty-room plate shows through.
- **Record**: `MediaRecorder` captures the canvas as H.264 MP4, and the Go side writes it to your Videos folder.

## Build from source

Builds from Linux, with no network needed (dependencies live in [`third_party/`](third_party)):

```bash
sudo apt install nsis binutils-mingw-w64-x86-64   # plus Go 1.24+
./build.sh        # → dist/InvisibilityCloak.exe and dist/InvisibilityCloak-Setup.exe
```

End-to-end test, which drives the real page in Chrome with a fake webcam and checks every feature:

```bash
go build -o dist/cloak-linux . && python3 tests/e2e.py
```

Every push is built and tested by [GitHub Actions](.github/workflows/build.yml). Pushing a `vX.Y.Z` tag publishes a release with both `.exe` files.

<details>
<summary><b>Project layout</b></summary>

```
├── web/index.html          the whole app UI + computer vision
├── server.go               local page server, saves clips and photos
├── main_windows.go         the window (WebView2), DPI, sizing
├── main_other.go           dev server for Linux/macOS
├── packaging/              icon, version info, installer script
├── tests/                  end-to-end test + fake webcam feed
├── docs/                   README images (made by docs/make_demo.py from the real app)
├── third_party/            go-webview2 (patched), go-winloader, x/sys
└── build.sh                one-command Windows build
```

</details>

## Credits

- Inspired by a computer-vision reel by [chrisoh.zip](https://www.instagram.com/chrisoh.zip/).
- Window powered by [go-webview2](https://github.com/jchv/go-webview2) by John Chadwick.

## License

[MIT](LICENSE) © 2026 Ali Mohamed

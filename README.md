<div align="center">

<img src="docs/logo.png" width="128" alt="Invisibility Cloak logo: a pixel-art red ghost with a chunk erased to the transparency checkerboard">

# Invisibility Cloak

Hold up a bright cloth and it turns see-through on your webcam, in real time.

[![Build](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml/badge.svg)](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/v/release/AstroAli5/invisibility-cloak?color=e8384f&label=release)](https://github.com/AstroAli5/invisibility-cloak/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/AstroAli5/invisibility-cloak/total?color=38bdf8)](https://github.com/AstroAli5/invisibility-cloak/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)

<a href="https://github.com/AstroAli5/invisibility-cloak/releases/latest/download/InvisibilityCloak-Setup.exe"><img src="https://img.shields.io/badge/Download%20for%20Windows-e8384f?style=for-the-badge" height="40" alt="Download for Windows"></a>

<sub>For Windows 10 and 11. The installer is 2.2 MB and doesn't need admin rights.</sub>

[Quick start](#quick-start) · [How it works](#how-it-works) · [Build from source](#build-from-source) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

</div>

<!-- DEMO: a real recording of the cloak goes here (docs/demo.gif) -->

## What it does

You capture your empty room once, then hold up a cloth in one bright colour and click it. The app swaps every pixel of that colour for the room behind it, so the cloth looks transparent. It's the old movie trick, done with a webcam and some colour maths.

Only things that weren't there when you captured the room can turn invisible, so the room itself never disappears, even in a dim room at night. That also means the cloth can be any colour, black and white included, as long as it's different from what you're wearing. Clips save as MP4 and photos as PNG, both to `Videos\Invisibility Cloak`. Everything runs on your PC, so the camera feed never goes online.

<a id="quick-start"></a>

## Quick start

1. Download [`InvisibilityCloak-Setup.exe`](https://github.com/AstroAli5/invisibility-cloak/releases/latest) and run it. The app is new and isn't code-signed yet, so your browser and Windows will both be cautious:
   - Chrome may hold the file and say it "isn't commonly downloaded". Open the downloads list (the arrow at the top right of Chrome) and choose **Keep**. In Edge, choose **Keep**, then **Keep anyway**.
   - When you run it, Windows may warn that it "protected your PC". Click **More info**, then **Run anyway**.
2. Press **Capture background** (or <kbd>B</kbd>) and get completely out of the camera's view during the 3-second countdown.
3. Come back holding a cloth in one solid colour that's different from your clothes, and click on it in the video. The cloth turns see-through.
4. Press <kbd>R</kbd> to record.

| Key | Action |
|:---:|---|
| <kbd>B</kbd> | Capture the empty room |
| click | Pick the cloak colour |
| <kbd>Space</kbd> | Cloak on / off |
| <kbd>R</kbd> | Start / stop recording |
| <kbd>S</kbd> | Save a photo |

> [!TIP]
> Keep the camera still and the light steady. If either changes, the app pauses the cloak and asks you to capture the background again. Pick a cloth colour that's different from your clothes and skin, because anything of yours in that colour turns invisible too.

<a id="how-it-works"></a>

## How it works

```mermaid
flowchart LR
    cam([Webcam frame]) --> hsv[Mirror, shrink,<br/>smooth noise]
    hsv --> test{In front of the room<br/>and the cloth's colour?}
    test --> mask[Mask]
    mask --> clean[Erode + dilate<br/>+ soft edges]
    plate[(Empty-room plate<br/>average of 10 frames)] --> test
    plate --> swap
    clean --> swap[Swap masked pixels<br/>for the room]
    swap --> out([Screen and recording])
```

The app is a small Go program that opens a window with Windows' built-in Edge WebView2 engine and serves it one page from `127.0.0.1`. The computer vision happens in that page, in plain JavaScript.

Each frame is shrunk to half size and slightly blurred to calm webcam noise. A pixel counts as cloak only when it differs from the saved empty room, so nothing that was already in the room can vanish, and when its colour is close to the colour you clicked. Colour is compared as brightness plus chroma divided by brightness, which keeps a cloth's shadows and folds matching its lit parts and lets greys, whites and blacks work. The bar for "different from the room" scales with the room's brightness, because a dark room squashes all colours together. Open and close passes clean up speckles and fill holes, the mask is smoothed over a few frames so it doesn't flicker, and a blur softens the cut. The masked area is then punched out of the live frame so the saved empty-room plate shows through. Recording uses `MediaRecorder` on the canvas, and the Go side writes the file to your Videos folder.

<a id="build-from-source"></a>

## Build from source

The Windows build runs on Linux and needs no network, because the Go dependencies are vendored in [`third_party/`](third_party).

```bash
sudo apt install nsis binutils-mingw-w64-x86-64   # plus Go 1.24+
./build.sh        # writes dist/InvisibilityCloak.exe and dist/InvisibilityCloak-Setup.exe
```

The end-to-end test drives the real page in Chrome with a fake webcam and checks the mask, the background swap, recording and photos:

```bash
pip install playwright numpy
go build -o dist/cloak-linux . && python3 tests/e2e.py
```

[GitHub Actions](.github/workflows/build.yml) builds and tests every push. Pushing a `vX.Y.Z` tag publishes a release with both `.exe` files.

<details>
<summary>Project layout</summary>

```
├── web/index.html        the app UI and the computer vision
├── server.go             local page server; saves clips and photos
├── main_windows.go       the window (WebView2), DPI, sizing
├── main_other.go         dev server for Linux/macOS
├── packaging/            installer script, version info, icon and art (make_art.py)
├── tests/                end-to-end test and fake webcam feed
├── third_party/          go-webview2 (patched), go-winloader, x/sys
└── build.sh              Windows build
```

</details>

## Contributing

Bug reports and pull requests are welcome. Read the [contributing guide](CONTRIBUTING.md) first and follow the [code of conduct](CODE_OF_CONDUCT.md). To report a security problem, see [SECURITY.md](SECURITY.md).

## Credits

The idea comes from a computer-vision reel by [chrisoh.zip](https://www.instagram.com/chrisoh.zip/). The window uses [go-webview2](https://github.com/jchv/go-webview2) by John Chadwick, and the banner title is set in [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) (SIL Open Font License).

## License

[MIT](LICENSE) © 2026 Ali Mohamed

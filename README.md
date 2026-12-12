<div align="center">

<img src="docs/logo.png" width="128" alt="Invisibility Cloak logo: a pixel-art red ghost with a chunk erased to the transparency checkerboard">

# Invisibility Cloak

**Hold up a cloth. Watch it disappear. Live, on your webcam.**

[![Build](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml/badge.svg)](https://github.com/AstroAli5/invisibility-cloak/actions/workflows/build.yml)
[![Release](https://img.shields.io/github/v/release/AstroAli5/invisibility-cloak?color=e8384f&label=release)](https://github.com/AstroAli5/invisibility-cloak/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/AstroAli5/invisibility-cloak/total?color=38bdf8)](https://github.com/AstroAli5/invisibility-cloak/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e)](LICENSE)

<a href="https://github.com/AstroAli5/invisibility-cloak/releases/latest/download/InvisibilityCloak-Setup.exe"><img src="https://img.shields.io/badge/%E2%AC%87%EF%B8%8F%20%20Download%20for%20Windows-e8384f?style=for-the-badge" height="40" alt="Download for Windows"></a>

<sub>Windows 10 / 11 · 2.2 MB · no admin rights · nothing leaves your PC</sub>

[Quick start](#quick-start) · [How it works](#how-it-works) · [Build from source](#build-from-source) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

</div>

<!-- DEMO: a real recording of the cloak goes here (docs/demo.gif) -->

<br>

## ✨ Features

<table>
<tr>
<td width="50%"><b>🎯 Any colour cloak</b><br>Click your cloth and the app learns its colour. Red, green, blue: whatever your room doesn't have.</td>
<td width="50%"><b>⚡ Real time, fully local</b><br>Every frame is processed on your PC. No account, no upload, no internet needed.</td>
</tr>
<tr>
<td><b>🎬 Record and snap</b><br>Save MP4 clips and PNG photos straight to <code>Videos › Invisibility Cloak</code>.</td>
<td><b>🪶 Tiny and clean</b><br>2.2 MB installer, Start menu and desktop shortcuts, uninstalls from Settings in one click.</td>
</tr>
<tr>
<td><b>🧠 Smart colour check</b><br>Refuses grey, white and black picks that would make random parts of the room vanish.</td>
<td><b>🔓 Open source</b><br>Under 500 lines of app code, MIT licensed, built and tested by CI on every push.</td>
</tr>
</table>

<a id="quick-start"></a>

## 🚀 Quick start

1. **Download** [`InvisibilityCloak-Setup.exe`](https://github.com/AstroAli5/invisibility-cloak/releases/latest) and run it.
   If Windows shows *"Windows protected your PC"*, click **More info → Run anyway** (the app isn't code-signed yet).
2. **Capture the background**: press **Capture background** (or <kbd>B</kbd>) and get completely out of the camera's view for the 3-second countdown.
3. **Come back holding a bright cloth** and **click on it** in the video.
4. **You're invisible.** Press <kbd>R</kbd> to record it.

| Key | Action |
|:---:|---|
| <kbd>B</kbd> | Capture the empty room |
| *click* | Pick the cloak colour |
| <kbd>Space</kbd> | Cloak on / off |
| <kbd>R</kbd> | Start / stop recording |
| <kbd>S</kbd> | Save a photo |

> [!TIP]
> **Getting a clean effect:** keep the camera still and the light steady, and use one bright, solid colour (red works in most rooms). Anything in the room with the cloth's colour disappears too. If you move the camera, capture the background again.

<a id="how-it-works"></a>

## 🧠 How it works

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

The app is a small **Go** program that opens a window with Windows' built-in **Edge WebView2** engine and serves it a single page from `127.0.0.1`. That page does the computer vision in plain JavaScript:

- **Mask**: each frame is checked at half resolution. A pixel counts as cloak when its hue is within the tolerance of the colour you clicked and it is saturated and bright enough, so walls and shadows stay put. Hue wraps around, so red works on both sides of 0°.
- **Clean up**: an erode removes speckles, a dilate swallows the cloth's edges, and a blur softens the cut.
- **Composite**: the masked area is punched out of the live frame, and the saved empty-room plate shows through.
- **Record**: `MediaRecorder` captures the canvas as MP4, and the Go side writes it to your Videos folder.

<a id="build-from-source"></a>

## 🛠️ Build from source

Cross-builds from Linux, fully offline (dependencies are vendored in [`third_party/`](third_party)):

```bash
sudo apt install nsis binutils-mingw-w64-x86-64   # plus Go 1.24+
./build.sh        # → dist/InvisibilityCloak.exe + dist/InvisibilityCloak-Setup.exe
```

Run the end-to-end test, which drives the real page in Chrome with a fake webcam and checks every feature:

```bash
pip install playwright numpy
go build -o dist/cloak-linux . && python3 tests/e2e.py
```

Every push is built and tested by [GitHub Actions](.github/workflows/build.yml). Pushing a `vX.Y.Z` tag publishes a release with both `.exe` files.

<details>
<summary><b>Project layout</b></summary>

```
├── web/index.html        the whole app UI and computer vision
├── server.go             local page server; saves clips and photos
├── main_windows.go       the window (WebView2), DPI, sizing
├── main_other.go         dev server for Linux/macOS
├── packaging/            installer script, version info, icon and art (make_art.py)
├── tests/                end-to-end test and fake webcam feed
├── third_party/          go-webview2 (patched), go-winloader, x/sys
└── build.sh              one-command Windows build
```

</details>

## 🤝 Contributing

Bug reports, ideas and pull requests are welcome. Start with the [contributing guide](CONTRIBUTING.md), and please follow the [code of conduct](CODE_OF_CONDUCT.md). Found a security issue? See [SECURITY.md](SECURITY.md).

## 💜 Credits

- Inspired by a computer-vision reel by [chrisoh.zip](https://www.instagram.com/chrisoh.zip/).
- Window powered by [go-webview2](https://github.com/jchv/go-webview2) by John Chadwick.
- Banner title set in [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) (SIL Open Font License).

## 📄 License

[MIT](LICENSE) © 2026 Ali Mohamed

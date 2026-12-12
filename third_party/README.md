# Third-party code

Copied in so the app builds offline with `GOPROXY=off`. Each keeps its own license file.

| Folder | Source | Version | License |
|---|---|---|---|
| `go-webview2` | [jchv/go-webview2](https://github.com/jchv/go-webview2) | master @ 5659883 (Feb 2026) | MIT |
| `go-winloader` | [jchv/go-winloader](https://github.com/jchv/go-winloader) | master (2025) | ISC |
| `sys` | [golang/sys](https://github.com/golang/sys) | v0.30.0, trimmed to `windows/` | BSD-3-Clause |

## Patches to go-webview2

- `pkg/edge/chromium.go`: `PermissionRequested` passed the permission kind by value instead of by
  pointer, so the kind was never read and per-kind permissions never applied. Fixed.
- `webview.go`: allows the camera, so the app opens without a permission prompt. The window only
  ever shows the app's own page, served from `127.0.0.1`.

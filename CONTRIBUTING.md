# Contributing

Small fixes can go straight to a pull request. For bigger changes, open an issue first so we can agree on the approach before you put time into it.

## Setup

You need Go 1.24+ and Python 3. The Windows build also needs `nsis` and `binutils-mingw-w64-x86-64` on Linux.

```bash
./build.sh                                             # Windows app and installer in dist/
go build -o dist/cloak-linux . && ./dist/cloak-linux   # dev server: open the printed URL in Chrome
```

Most of the app lives in [`web/index.html`](web/index.html), so you can work on it in a normal browser with the dev server and build the `.exe` at the end.

## Pull requests

Run the end-to-end test before you open one: `pip install playwright numpy && python3 tests/e2e.py`. Keep each pull request to one fix or feature, say how you tested it, and attach a screenshot or GIF if the change is visual. Add a line to [CHANGELOG.md](CHANGELOG.md) under an "Unreleased" heading.

## Bugs

Use the [bug report form](https://github.com/AstroAli5/invisibility-cloak/issues/new?template=bug_report.yml) and include your Windows version, the app version and, if you can, a screenshot.

Contributions are licensed under the [MIT License](LICENSE).

# Contributing

Thanks for wanting to make Invisibility Cloak better! Small fixes are welcome straight away. For bigger
changes, please open an issue first so we can agree on the approach before you spend time on it.

## Getting set up

You need Go 1.24+, Python 3, and on Linux `nsis` and `binutils-mingw-w64-x86-64` for the Windows build.

```bash
./build.sh                                   # Windows app + installer in dist/
go build -o dist/cloak-linux . && ./dist/cloak-linux   # dev server: open the printed URL in Chrome
```

Most of the app lives in [`web/index.html`](web/index.html), so you can iterate in a normal browser with the dev
server and only build the `.exe` when you're done.

## Before you open a pull request

- Run the end-to-end test: `pip install playwright numpy && python3 tests/e2e.py`
- Keep changes focused: one fix or feature per pull request.
- Describe what changed and how you tested it. Add a screenshot or GIF for anything visual.
- Add a line to [CHANGELOG.md](CHANGELOG.md) under a new "Unreleased" heading.

## Reporting bugs

Use the [bug report form](https://github.com/AstroAli5/invisibility-cloak/issues/new?template=bug_report.yml).
Include your Windows version, the app version, and a screenshot if you can.

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).

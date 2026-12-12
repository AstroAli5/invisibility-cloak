# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [1.2.0] - 2026-12-13

### Changed
- Only things in front of the saved room can turn invisible, so the room no longer disappears in a dim room or when part of it shares the cloth's colour.
- Any colour cloth works, including black, white and grey, as long as it differs from your clothes.
- Detection copes with dark, noisy webcams: the "in front of the room" bar scales with brightness and the image is smoothed before comparing.
- The cloak flickers less and its edges are softer.
- When the room no longer matches the saved background (lights changed, camera moved), the cloak pauses and asks you to capture it again.
- Clicking the room instead of the cloth shows a hint and keeps the current colour.

### Removed
- The check that refused grey, white and black picks. It isn't needed anymore.

## [1.1.0] - 2026-12-12

First public release.

### Added
- Capture the empty room, click a bright cloth, and the cloth turns see-through in real time.
- Click-to-pick cloak colour, tolerance slider, and cloak on/off toggle.
- MP4 recording and PNG photos, saved to `Videos › Invisibility Cloak`.
- Per-user installer with Start menu and desktop shortcuts and a clean uninstaller.
- New app icon and installer artwork.
- GitHub Actions: build, end-to-end test and automatic releases.

### Changed
- Stricter colour check: grey, white and black picks are refused with a clear message.
- Narrower tolerance range, so the cloak no longer eats unrelated parts of the room.
- Clearer on-screen steps for capturing the background.

[1.2.0]: https://github.com/AstroAli5/invisibility-cloak/releases/tag/v1.2.0
[1.1.0]: https://github.com/AstroAli5/invisibility-cloak/releases/tag/v1.1.0

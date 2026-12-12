# Security Policy

## Supported versions

Only the [latest release](https://github.com/AstroAli5/invisibility-cloak/releases/latest) receives fixes.

## Reporting a vulnerability

Please **don't** open a public issue. Report it privately through
[GitHub's private vulnerability reporting](https://github.com/AstroAli5/invisibility-cloak/security/advisories/new)
with steps to reproduce. You'll get a reply as soon as possible, and credit in the release notes if you'd like.

## How the app handles your data

- The camera feed is processed only on your PC. Nothing is uploaded, and the app needs no internet connection.
- The app's page is served from `127.0.0.1` and only accepts save requests from its own window.
- Clips and photos are written only to `Videos\Invisibility Cloak`.

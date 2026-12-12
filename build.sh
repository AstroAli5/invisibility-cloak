#!/usr/bin/env bash
# Builds dist/InvisibilityCloak.exe and dist/InvisibilityCloak-Setup.exe from Linux.
# Needs: Go 1.24+, nsis, binutils-mingw-w64-x86-64. No network: every dependency is in third_party/.
set -euo pipefail
cd "$(dirname "$0")"

VERSION="${VERSION:-$(cat VERSION)}"
IFS=. read -r MAJOR MINOR PATCH <<<"$VERSION"
export GOFLAGS=-mod=mod GOPROXY=off GOTOOLCHAIN=local
mkdir -p dist

# icon + version info, linked into the .exe as a Windows resource
sed "s/@VER_COMMA@/$MAJOR,$MINOR,$PATCH,0/g; s/@VER@/$VERSION/g" packaging/app.rc > dist/app.rc
x86_64-w64-mingw32-windres --preprocessor=cpp --preprocessor-arg=-xc --preprocessor-arg=-DRC_INVOKED \
  --include-dir packaging dist/app.rc -O coff -o rsrc_windows_amd64.syso

GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o dist/InvisibilityCloak.exe .
makensis -V2 -DVERSION="$VERSION" packaging/installer.nsi

echo "Built v$VERSION:" && ls -la dist/*.exe

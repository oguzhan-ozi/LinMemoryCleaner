#!/bin/sh
# Builds the AppImage. Needs appimagetool (https://github.com/AppImage/appimagetool).
# NOTE: the AppImage uses the system python3 + PyGObject + GTK 4 + libadwaita (it does not bundle them).
set -e
cd "$(dirname "$0")/.."
python3 packaging/build.py appdir
TOOL=$(command -v appimagetool || true)
[ -n "$TOOL" ] || TOOL=${APPIMAGETOOL:-}
[ -n "$TOOL" ] || { echo "appimagetool not found: dist/AppDir is ready, package it yourself or set APPIMAGETOOL."; exit 1; }
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" dist/AppDir dist/LinMemoryCleaner-x86_64.AppImage

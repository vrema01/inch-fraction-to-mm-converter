#!/usr/bin/env bash
# Create portable zip packages for sharing (macOS host).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

OUT="$ROOT/release-packages"
rm -rf "$OUT"
mkdir -p "$OUT"

VERSION="$(python3 -c "import sys; sys.path.insert(0,'src'); from measurement_converter import __version__; print(__version__)")"
echo "Packaging version $VERSION ..."

# Ensure Mac app is built
if [[ ! -d "$ROOT/dist/MeasurementConverter.app" ]]; then
  echo "Building macOS app first..."
  ./scripts/build.sh
fi

# --- macOS app zip ---
MAC_STAGE="$OUT/mac-stage"
rm -rf "$MAC_STAGE"
mkdir -p "$MAC_STAGE"
cp -R "$ROOT/dist/MeasurementConverter.app" "$MAC_STAGE/"
# brief note for Mac users
cat > "$MAC_STAGE/README-macOS.txt" <<EOF
Measurement Converter $VERSION (macOS)

Double-click MeasurementConverter.app to run.

If macOS says the app can't be opened:
  System Settings → Privacy & Security → Open Anyway

Fully offline. No Python install required.
EOF
(
  cd "$MAC_STAGE"
  ditto -c -k --sequesterRsrc --keepParent MeasurementConverter.app \
    "$OUT/MeasurementConverter-${VERSION}-macOS.zip" 2>/dev/null \
    || zip -r "$OUT/MeasurementConverter-${VERSION}-macOS.zip" MeasurementConverter.app README-macOS.txt
  # also include the readme in zip if ditto was used alone
  zip -u "$OUT/MeasurementConverter-${VERSION}-macOS.zip" README-macOS.txt 2>/dev/null || true
)

# --- Source zip (for Windows / Linux builds) ---
SRC_STAGE="$OUT/MeasurementConverter"
rm -rf "$SRC_STAGE"
mkdir -p "$SRC_STAGE"
rsync -a \
  --exclude '.venv' \
  --exclude 'build' \
  --exclude 'dist' \
  --exclude 'release-packages' \
  --exclude '.git' \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  --exclude '.DS_Store' \
  --exclude 'assets/icon.iconset' \
  "$ROOT/" "$SRC_STAGE/"

cp "$ROOT/DISTRIBUTE.md" "$SRC_STAGE/HOW_TO_BUILD.txt" 2>/dev/null || true
(
  cd "$OUT"
  zip -r "MeasurementConverter-${VERSION}-source.zip" MeasurementConverter \
    -x "*.DS_Store"
)

# --- Combined portable folder on Desktop-friendly path ---
COMBINED="$OUT/MeasurementConverter-portable"
rm -rf "$COMBINED"
mkdir -p "$COMBINED"
cp "$OUT/MeasurementConverter-${VERSION}-macOS.zip" "$COMBINED/"
cp "$OUT/MeasurementConverter-${VERSION}-source.zip" "$COMBINED/"
cp "$ROOT/DISTRIBUTE.md" "$COMBINED/"
cp "$ROOT/README.md" "$COMBINED/"
cat > "$COMBINED/START_HERE.txt" <<EOF
Measurement Converter $VERSION — portable package
================================================

FOR THIS MAC (or another Mac):
  Unzip  MeasurementConverter-${VERSION}-macOS.zip
  Open   MeasurementConverter.app

FOR WINDOWS OR LINUX:
  Unzip  MeasurementConverter-${VERSION}-source.zip
  Follow DISTRIBUTE.md  (or HOW_TO_BUILD.txt inside the source zip)

  Short version:
    Windows:  scripts\build.bat
    Linux:    ./scripts/build.sh

  Then run the file under dist/

Offline desktop app — mm ↔ inches for woodworking / 3D printing.
EOF

(
  cd "$OUT"
  zip -r "MeasurementConverter-${VERSION}-portable.zip" MeasurementConverter-portable
)

echo ""
echo "Packages ready in: $OUT"
ls -lh "$OUT"/*.zip
echo ""
echo "Share this file with all machines:"
echo "  $OUT/MeasurementConverter-${VERSION}-portable.zip"

#!/usr/bin/env bash
# Build a standalone executable for the current platform.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

VENV="$ROOT/.venv"
if [[ ! -d "$VENV" ]]; then
  python3 -m venv "$VENV"
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate"
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements-build.txt
python -m PyInstaller --noconfirm MeasurementConverter.spec

echo ""
echo "Build complete."
ls -la "$ROOT/dist" || true
if [[ "$(uname -s)" == "Darwin" ]]; then
  echo ""
  echo "macOS app (if present): $ROOT/dist/MeasurementConverter.app"
  echo "Run from source anytime: ./scripts/run.sh"
fi

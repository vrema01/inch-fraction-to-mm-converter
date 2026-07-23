# Measurement Converter

**Standalone offline desktop app** for converting **millimeters ↔ inches** (to **1/16″** precision).  
Built for woodworking and 3D printing. No browser, no internet required.

**Repository:** [vrema01/inch-fraction-to-mm-converter](https://github.com/vrema01/inch-fraction-to-mm-converter)

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

---

## Features

- Live **mm → imperial** and **imperial → mm** conversion
- Feet, whole inches, and **1/16″** fraction dropdown
- Quick mm presets: **1, 2, 4, 6, 10, 20, 50**
- Conversion history (about 4 rows visible; click to reuse)
- **Auto-copies the mm number** only (e.g. `12.7`, not the full equation)
- **Light / dark** mode toggle (preference saved in `~/.measurement_converter.json`)
- Modern rounded UI ([CustomTkinter](https://github.com/TomSchimansky/CustomTkinter))
- Fully offline native window — not a browser wrapper

---

## Run from source

Requires **Python 3.9+** with Tkinter (on Linux: `sudo apt-get install python3-tk`).

```bash
git clone https://github.com/vrema01/inch-fraction-to-mm-converter.git
cd inch-fraction-to-mm-converter
./scripts/run.sh
```

### Windows

```bat
scripts\run.bat
```

These scripts create a local `.venv` and install dependencies automatically.

---

## Build a standalone app

After building, end users do **not** need Python.

```bash
# macOS / Linux
./scripts/build.sh
```

```bat
REM Windows
scripts\build.bat
```

| Platform | Output |
|----------|--------|
| macOS | `dist/MeasurementConverter.app` |
| Windows | `dist/MeasurementConverter/MeasurementConverter.exe` |
| Linux | `dist/MeasurementConverter/MeasurementConverter` |

> **Windows / Linux:** keep the whole `dist/MeasurementConverter/` folder together (onedir layout).

### Portable package (USB / NAS)

On a Mac:

```bash
./scripts/package.sh
```

Creates zips under `release-packages/`:

| Zip | Use on |
|-----|--------|
| `MeasurementConverter-*-macOS.zip` | Mac — double-click the app |
| `MeasurementConverter-*-source.zip` | Windows / Linux — unzip and run `scripts\build.bat` or `./scripts/build.sh` |
| `MeasurementConverter-*-portable.zip` | All of the above + docs |

Full step-by-step: **[DISTRIBUTE.md](DISTRIBUTE.md)**

### GitHub Actions (all platforms)

Push a version tag to build Windows, macOS, and Linux binaries:

```bash
git tag v1.0.0
git push origin v1.0.0
```

Workflow: [`.github/workflows/build.yml`](.github/workflows/build.yml)

---

## Tests

```bash
python3 tests/test_convert.py
```

---

## Project layout

```
inch-fraction-to-mm-converter/
├── src/measurement_converter/   # app source
│   ├── app.py                   # CustomTkinter UI
│   ├── convert.py               # conversion math
│   └── __main__.py
├── assets/                      # icons
├── scripts/
│   ├── run.sh / run.bat         # run from source
│   ├── build.sh / build.bat     # PyInstaller build
│   └── package.sh               # portable zips (macOS host)
├── MeasurementConverter.spec
├── DISTRIBUTE.md                # cross-platform packaging guide
├── tests/
└── README.md
```

---

## Notes

- Conversion uses **1 in = 25.4 mm**, rounded to the nearest **1/16″**.
- Theme preference is stored at `~/.measurement_converter.json`.
- Older simple `converter.py` scripts (if present in history) are superseded by this package.

## License

MIT — free to use, share, and modify. See [LICENSE](LICENSE).

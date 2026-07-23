# Distributing Measurement Converter

Run this app on **macOS**, **Windows**, and **Linux**.

Source and docs: https://github.com/vrema01/inch-fraction-to-mm-converter

## Portable package contents

| Item | Use on |
|------|--------|
| `MeasurementConverter-*-macOS.zip` | Mac — unzip and double-click the `.app` |
| `MeasurementConverter-*-source.zip` | Windows / Linux / Mac — source + build scripts |
| `README.md` | How to run and build |

Create the package on a Mac with:

```bash
./scripts/package.sh
```

## Windows

1. Install [Python 3.9+](https://www.python.org/downloads/) (check **Add Python to PATH**).
2. Unzip the **source** zip.
3. Build:

```bat
cd inch-fraction-to-mm-converter
scripts\build.bat
```

4. Run:

```
dist\MeasurementConverter\MeasurementConverter.exe
```

Keep the whole `dist\MeasurementConverter\` folder when copying the app elsewhere.

## Linux

```bash
# Debian/Ubuntu
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-tk python3-pip

git clone https://github.com/vrema01/inch-fraction-to-mm-converter.git
cd inch-fraction-to-mm-converter
chmod +x scripts/*.sh
./scripts/build.sh
./dist/MeasurementConverter/MeasurementConverter
```

## macOS

- **Prebuilt:** unzip `MeasurementConverter-*-macOS.zip` and open `MeasurementConverter.app`  
  If blocked: **System Settings → Privacy & Security → Open Anyway**
- **From source:**

```bash
./scripts/build.sh
open dist/MeasurementConverter.app
```

## Run from source (any OS, no PyInstaller)

```bash
# Mac / Linux
./scripts/run.sh

# Windows
scripts\run.bat
```

## GitHub Releases (all 3 OSes)

```bash
git tag v1.0.0
git push origin v1.0.0
```

The workflow in `.github/workflows/build.yml` builds Windows, macOS, and Linux artifacts and attaches them to the release.

## Version

See `src/measurement_converter/__init__.py`.

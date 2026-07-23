# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec — build with: pyinstaller MeasurementConverter.spec

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

block_cipher = None
root = Path(SPECPATH)

icon_png = root / "assets" / "icon.png"
icon_icns = root / "assets" / "icon.icns"
icon_ico = root / "assets" / "icon.ico"

datas = []
binaries = []
hiddenimports = []

if icon_png.is_file():
    datas.append((str(icon_png), "assets"))

# Bundle CustomTkinter assets/themes
ctk_datas, ctk_binaries, ctk_hidden = collect_all("customtkinter")
datas += ctk_datas
binaries += ctk_binaries
hiddenimports += ctk_hidden

if sys.platform == "win32" and icon_ico.is_file():
    exe_icon = str(icon_ico)
elif sys.platform == "darwin" and icon_icns.is_file():
    exe_icon = str(icon_icns)
elif icon_png.is_file():
    exe_icon = str(icon_png)
else:
    exe_icon = None

a = Analysis(
    ["src/measurement_converter/__main__.py"],
    pathex=[str(root / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="MeasurementConverter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=exe_icon,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="MeasurementConverter",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="MeasurementConverter.app",
        icon=exe_icon,
        bundle_identifier="com.mvredenburg.measurementconverter",
        info_plist={
            "CFBundleName": "Measurement Converter",
            "CFBundleDisplayName": "Measurement Converter",
            "CFBundleShortVersionString": "1.0.0",
            "CFBundleVersion": "1.0.0",
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "11.0",
        },
    )

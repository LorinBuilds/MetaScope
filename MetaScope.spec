
# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve()

datas = []
binaries = []
hiddenimports = []

# Application assets
assets = ROOT / "assets"
if assets.exists():
    datas.append((str(assets), "assets"))

# Collect required package resources
packages = [
    "customtkinter",
    "tkinterdnd2",
    "PIL",
    "pillow_heif",
    "fitz",
    "pymediainfo",
    "mutagen",
    "piexif",
    "exifread",
    "jdatetime",
    "docx",
    "openpyxl",
    "pptx",
    "xlsxwriter",
]

for package in packages:
    try:
        d, b, h = collect_all(package)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as exc:
        print(f"Warning: {package}: {exc}")

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MetaScope",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(
        ROOT / "assets" / "icons" /
        "MetaScope_App_Icon_1024.ico"
    ),
)

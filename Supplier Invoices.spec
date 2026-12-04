# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

a = Analysis(
    ['src/main_window.py'],
    pathex=['src'],
    binaries=[],
    datas=[('logo.png', '.'), ('logo_icon.png', '.')] + collect_data_files('tzdata'),
    hiddenimports=['tzdata', 'cryptography', 'cffi'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
# QR reading uses still images. The ffmpeg helper is only for video and is about 30 MB.
a.binaries = [entry for entry in a.binaries if "ffmpeg" not in entry[0].lower()]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='POLICALCO Invoice Organization',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo.ico',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='POLICALCO Invoice Organization',
)

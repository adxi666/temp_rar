# -*- mode: python ; coding: utf-8 -*-
import os
from pathlib import Path

# Collect all templates
templates_dir = Path('templates')
datas = [
    ('templates', 'templates'), 
    ('imagesrc.jpg', '.'),
    ('Ryo', 'Ryo'),
]

a = Analysis(
    ['web_app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=['flask', 'werkzeug'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='filecompresstool_web',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

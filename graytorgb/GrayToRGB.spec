# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path


project_dir = Path.cwd()
package_dir = project_dir / 'graytorgb'

datas = [
    (str(package_dir / 'runtime_assets'), 'graytorgb/runtime_assets'),
    (str(package_dir / 'runtime_assets' / 'tcl' / 'tcl8.6'), '_tcl_data'),
    (str(package_dir / 'runtime_assets' / 'tcl' / 'tk8.6'), '_tk_data'),
]

hiddenimports = [
    '_tkinter',
    'tkinterdnd2',
    'PIL',
    'PIL.Image',
    'PIL.ImageTk',
]


a = Analysis(
    [str(package_dir / 'main.py')],
    pathex=[str(project_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='GrayToRGB',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(package_dir / 'app.ico'),
    version=str(package_dir / 'version_info.txt'),
)

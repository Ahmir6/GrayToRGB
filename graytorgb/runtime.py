from __future__ import annotations

import os
import platform
import sys
from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parent
RUNTIME_DIR_NAME = 'runtime_assets'


def get_resource_root() -> Path:
    """Return the directory that contains bundled runtime resources."""
    if getattr(sys, 'frozen', False):
        meipass = getattr(sys, '_MEIPASS', None)
        if meipass:
            root = Path(meipass) / 'graytorgb' / RUNTIME_DIR_NAME
            if root.exists():
                return root

    return PACKAGE_DIR / RUNTIME_DIR_NAME


def configure_python_runtime() -> None:
    python_root = get_resource_root() / 'python'
    if python_root.exists():
        python_root_str = str(python_root)
        if python_root_str not in sys.path:
            sys.path.insert(0, python_root_str)


def configure_tcl_runtime() -> None:
    resource_root = get_resource_root()
    bundled_tcl = resource_root / 'tcl'
    tcl_library = bundled_tcl / 'tcl8.6'
    tk_library = bundled_tcl / 'tk8.6'

    if tcl_library.exists() and 'TCL_LIBRARY' not in os.environ:
        os.environ['TCL_LIBRARY'] = str(tcl_library)
    if tk_library.exists() and 'TK_LIBRARY' not in os.environ:
        os.environ['TK_LIBRARY'] = str(tk_library)


def get_tkdnd_platform_dir() -> Path | None:
    system = platform.system()
    if system == 'Windows':
        machine = os.environ.get('PROCESSOR_ARCHITECTURE', platform.machine())
    else:
        machine = platform.machine()

    mapping = {
        ('Darwin', 'arm64'): 'osx-arm64',
        ('Darwin', 'x86_64'): 'osx-x64',
        ('Linux', 'aarch64'): 'linux-arm64',
        ('Linux', 'x86_64'): 'linux-x64',
        ('Windows', 'ARM64'): 'win-arm64',
        ('Windows', 'AMD64'): 'win-x64',
        ('Windows', 'x86'): 'win-x86',
    }
    platform_dir = mapping.get((system, machine))
    if not platform_dir:
        return None

    candidate = get_resource_root() / 'tkdnd' / platform_dir
    return candidate if candidate.exists() else None


def configure_tkdnd_runtime() -> None:
    from tkinterdnd2 import TkinterDnD

    bundled_tkdnd = get_tkdnd_platform_dir()
    if bundled_tkdnd is None:
        return

    original_require = TkinterDnD._require

    def _patched_require(tkroot):
        tkroot.tk.call('lappend', 'auto_path', str(bundled_tkdnd))
        return original_require(tkroot)

    TkinterDnD._require = _patched_require

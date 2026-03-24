from __future__ import annotations

from pathlib import Path
import shutil
import uuid

from graytorgb import runtime


TMP_ROOT = Path(__file__).parent / '_runtime_tmp_runtime'


def _make_case_dir() -> Path:
    case_dir = TMP_ROOT / uuid.uuid4().hex
    case_dir.mkdir(parents=True, exist_ok=True)
    return case_dir



def test_get_resource_root_uses_runtime_assets_when_not_frozen(monkeypatch) -> None:
    monkeypatch.delattr(runtime.sys, '_MEIPASS', raising=False)
    monkeypatch.setattr(runtime.sys, 'frozen', False, raising=False)

    root = runtime.get_resource_root()

    assert root == runtime.PACKAGE_DIR / runtime.RUNTIME_DIR_NAME



def test_get_resource_root_uses_meipass_when_frozen(monkeypatch) -> None:
    case_dir = _make_case_dir()
    try:
        monkeypatch.setattr(runtime.sys, 'frozen', True, raising=False)
        monkeypatch.setattr(runtime.sys, '_MEIPASS', str(case_dir), raising=False)
        (case_dir / 'graytorgb' / runtime.RUNTIME_DIR_NAME).mkdir(parents=True)

        root = runtime.get_resource_root()

        assert root == case_dir / 'graytorgb' / runtime.RUNTIME_DIR_NAME
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)



def test_get_tkdnd_platform_dir_returns_existing_platform_dir(monkeypatch) -> None:
    case_dir = _make_case_dir()
    try:
        platform_root = case_dir / 'graytorgb' / runtime.RUNTIME_DIR_NAME / 'tkdnd' / 'win-x64'
        platform_root.mkdir(parents=True)
        monkeypatch.setattr(runtime.sys, 'frozen', True, raising=False)
        monkeypatch.setattr(runtime.sys, '_MEIPASS', str(case_dir), raising=False)
        monkeypatch.setenv('PROCESSOR_ARCHITECTURE', 'AMD64')
        monkeypatch.setattr(runtime.platform, 'system', lambda: 'Windows')

        path = runtime.get_tkdnd_platform_dir()

        assert path == platform_root
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)

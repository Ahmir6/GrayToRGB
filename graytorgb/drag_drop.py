from __future__ import annotations

import re
from pathlib import Path

SUPPORTED_DROP_FORMATS = {'.png', '.jpg', '.jpeg', '.bmp'}


def parse_drop_files(raw_data: str) -> list[str]:
    """Parse tkinterdnd2 drop payloads into normalized file paths."""
    if not raw_data:
        return []

    if '\n' in raw_data:
        parts = [part.strip() for part in raw_data.splitlines() if part.strip()]
    else:
        parts = [match or plain for match, plain in re.findall(r'\{([^{}]+)\}|([^\s]+)', raw_data)]

    return [part.strip() for part in parts if part.strip()]


def filter_supported_paths(paths: list[str]) -> list[str]:
    """Keep only supported image file paths."""
    return [path for path in paths if Path(path).suffix.lower() in SUPPORTED_DROP_FORMATS]


def chunk_paths(paths: list[str], group_size: int = 3) -> list[list[str]]:
    """Split paths into complete fixed-size groups."""
    groups: list[list[str]] = []
    for index in range(0, len(paths), group_size):
        group = paths[index:index + group_size]
        if len(group) == group_size:
            groups.append(group)
    return groups

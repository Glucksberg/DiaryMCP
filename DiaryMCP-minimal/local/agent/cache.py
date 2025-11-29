"""Local cache helpers for DiaryMCP."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from shared.utils import ensure_directory


class LocalCache:
    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()
        self.base_dir = ensure_directory(self.project_root / ".diary" / "cache")

    def _path(self, name: str) -> Path:
        return self.base_dir / name

    def write_json(self, name: str, payload: Dict[str, Any]) -> Path:
        path = self._path(name)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return path

    def read_json(self, name: str) -> Optional[Dict[str, Any]]:
        path = self._path(name)
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None

    def clear(self) -> None:
        for path in self.base_dir.glob("*.json"):
            try:
                path.unlink()
            except OSError:
                continue

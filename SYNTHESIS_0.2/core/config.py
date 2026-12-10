"""Load and persist user configuration."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "camera": {"index": 0, "width": 1280, "height": 720, "backend": "auto"},
    "ui": {"theme": "dark", "window_width": 1440, "window_height": 900},
    "telemetry": {"enabled": True, "history_seconds": 10},
}

class ConfigManager:
    def __init__(self, path: Path | None = None):
        self.path = path or (Path.home() / ".synthesis" / "config.json")
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._write(DEFAULT_CONFIG)
            return json.loads(json.dumps(DEFAULT_CONFIG))
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError("Configuration root must be an object")
            return self._merge(DEFAULT_CONFIG, loaded)
        except (json.JSONDecodeError, OSError, ValueError):
            # Keep a recoverable copy instead of silently overwriting user data.
            backup = self.path.with_suffix(".invalid.json")
            try:
                self.path.replace(backup)
            except OSError:
                pass
            self._write(DEFAULT_CONFIG)
            return json.loads(json.dumps(DEFAULT_CONFIG))

    @staticmethod
    def _merge(default: dict[str, Any], supplied: dict[str, Any]) -> dict[str, Any]:
        result = json.loads(json.dumps(default))
        for key, value in supplied.items():
            if isinstance(value, dict) and isinstance(result.get(key), dict):
                result[key].update(value)
            else:
                result[key] = value
        return result

    def _write(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        temp.replace(self.path)

    def get(self, dotted_key: str, default: Any = None) -> Any:
        value: Any = self.data
        for part in dotted_key.split("."):
            if not isinstance(value, dict) or part not in value:
                return default
            value = value[part]
        return value

    def set(self, dotted_key: str, value: Any) -> None:
        parts = dotted_key.split(".")
        target = self.data
        for part in parts[:-1]:
            target = target.setdefault(part, {})
        target[parts[-1]] = value
        self._write(self.data)

import json
from core.config import ConfigManager

def test_creates_default_config(tmp_path):
    path = tmp_path / "config.json"
    config = ConfigManager(path)
    assert config.get("camera.index") == 0
    assert path.exists()

def test_set_persists_nested_value(tmp_path):
    path = tmp_path / "config.json"
    config = ConfigManager(path)
    config.set("camera.index", 2)
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["camera"]["index"] == 2

def test_merges_missing_defaults(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"camera":{"index":1}}', encoding="utf-8")
    config = ConfigManager(path)
    assert config.get("camera.index") == 1
    assert config.get("ui.theme") == "dark"

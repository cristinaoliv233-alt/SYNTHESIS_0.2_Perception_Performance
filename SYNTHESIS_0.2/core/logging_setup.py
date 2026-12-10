import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

def configure_logging() -> Path:
    log_dir = Path.home() / ".synthesis" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "synthesis.log"
    root = logging.getLogger()
    if not root.handlers:
        root.setLevel(logging.INFO)
        handler = RotatingFileHandler(log_path, maxBytes=2_000_000, backupCount=3, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s"))
        root.addHandler(handler)
    return log_path

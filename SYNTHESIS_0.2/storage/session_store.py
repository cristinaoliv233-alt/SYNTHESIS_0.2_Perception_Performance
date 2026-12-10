"""Local session metadata; video recording is deliberately not automatic."""
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

class SessionStore:
    def __init__(self, base_dir: Path | None = None):
        self.base_dir = base_dir or (Path.home() / ".synthesis" / "sessions")
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def create_session(self, camera_index: int, width: int, height: int) -> Path:
        session_id = str(uuid4())
        session_dir = self.base_dir / session_id
        session_dir.mkdir(parents=True, exist_ok=False)
        metadata = {
            "session_id": session_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "camera_index": camera_index,
            "frame_width": width,
            "frame_height": height,
            "video_recording": False,
            "schema_version": "1.0"
        }
        (session_dir / "session.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return session_dir

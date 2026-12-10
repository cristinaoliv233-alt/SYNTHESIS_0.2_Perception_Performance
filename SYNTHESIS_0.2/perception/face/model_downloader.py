"""Non-blocking-friendly, atomic download of the official MediaPipe task model."""
from __future__ import annotations
from pathlib import Path
from urllib.request import Request, urlopen
import logging, os
log=logging.getLogger(__name__)
MODEL_URL="https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
def ensure_model(model_path: str|Path, timeout: float=30.0) -> Path:
    path=Path(model_path); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.stat().st_size>1_000_000:return path
    temp=path.with_suffix(path.suffix+".download")
    request=Request(MODEL_URL,headers={"User-Agent":"SYNTHESIS/0.2 model setup"})
    try:
        with urlopen(request,timeout=timeout) as response, temp.open("wb") as out:
            if response.status != 200: raise RuntimeError(f"Model server returned HTTP {response.status}")
            total=0
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                total+=len(chunk)
                if total>250*1024*1024: raise RuntimeError("Model download exceeded safety limit")
                out.write(chunk)
        if total<1_000_000: raise RuntimeError("Downloaded model is unexpectedly small")
        os.replace(temp,path)
        return path
    except Exception:
        try: temp.unlink(missing_ok=True)
        except OSError: pass
        log.exception("Could not download MediaPipe FaceLandmarker model")
        raise

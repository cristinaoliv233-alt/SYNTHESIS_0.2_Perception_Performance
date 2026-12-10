# SYNTHESIS 0.2 — Perception & Performance

Windows desktop Human Motion Intelligence foundation built with PySide6, OpenCV and MediaPipe Tasks.

## Included
- Low-latency camera backend selection (Windows: DirectShow → Media Foundation → OpenCV default) and one-frame capture buffer request.
- Typed face/hand/pose/perception schemas with JSON serialization and VRM-oriented expression weights.
- FaceLandmarker VIDEO inference on a dedicated QThread. The UI submits only the latest frame; inference never runs on the GUI thread.
- Automatic HTTPS download of the official FaceLandmarker task model into `models/` when missing. Download is atomic and bounded; first download requires internet access.
- Face telemetry, lightweight landmark overlay and mirror mode.
- Fusion boundary prepared for future hand and pose engines.

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m app.main
```

The FaceLandmarker model is downloaded on first enable/start, from Google's official MediaPipe model hosting. The download runs in the perception worker, not the UI thread. If the machine is offline, camera capture remains available and the Face Tracking error is shown in the status bar.

## Tests
```powershell
pytest -q
```

## Performance notes
`CAP_PROP_BUFFERSIZE=1` is a best-effort driver request; some Windows drivers ignore it. DirectShow is attempted first on Windows, followed by Media Foundation and OpenCV's default backend. Actual capture-read latency and FPS are displayed separately from MediaPipe inference latency. The <30 ms / ~30 FPS target depends on camera, USB bandwidth, driver, resolution and CPU/GPU; it is not guaranteed by software configuration alone.

## Data contracts
`FaceData.head_rotation` uses yaw/pitch/roll in degrees. `FaceData.blendshapes` uses normalized values in [0,1], including VRM-oriented aliases `happy`, `smile`, `blink_l`, `blink_r`, `aa`, `mouth_open`, `brow_up` and `surprised`. `to_dict()` / `to_json()` serialize nested schema dataclasses.

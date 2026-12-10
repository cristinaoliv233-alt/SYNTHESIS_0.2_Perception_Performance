# SYNTHESIS 0.2 Architecture

```text
OpenCV CameraWorker (QThread)
        │ BGR frame + capture FPS/read latency
        ▼
PySide6 MainWindow ── latest frame ──► FaceWorker (QThread)
        │                                  │ MediaPipe FaceLandmarker VIDEO
        │                                  ▼
        │                           PerceptionFrame
        │                                  ▼
        └── VideoView ◄── overlay       PerceptionFusion

Future: HandData + PoseData → fusion → VRM retargeting → Three.js renderer
```

The camera and perception workers are independent. `FaceWorker.submit_frame()` overwrites its pending frame so inference cannot build an unbounded queue when the model is slower than the camera. Model download and task initialization happen inside the perception thread. The UI receives only structured results and lightweight overlay coordinates.

`FaceData` rotation is extracted from the facial transformation matrix after SVD orthonormalization. Euler convention is XYZ extraction with output named yaw (Y), pitch (X), roll (Z), in degrees. Validate coordinate conventions against the eventual VRM rig during retargeting; sign/axis correction may be avatar-specific.

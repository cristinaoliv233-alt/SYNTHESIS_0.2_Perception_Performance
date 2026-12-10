"""Latest-frame perception worker; inference never executes on the GUI thread."""
from __future__ import annotations
import threading, time, logging
from PySide6.QtCore import QThread, Signal
from core.schemas import PerceptionFrame
from perception.face.face_tracker import FaceTracker
log=logging.getLogger(__name__)
class FaceWorker(QThread):
    perception_ready=Signal(object); error=Signal(str); model_ready=Signal()
    def __init__(self,model_path="models/face_landmarker.task",parent=None):
        super().__init__(parent); self.model_path=model_path; self._lock=threading.Lock(); self._latest=None; self._sequence=0; self._enabled=True
    def submit_frame(self,frame,camera_latency_ms:float=0.0):
        with self._lock:
            self._latest=(frame.copy(),float(camera_latency_ms),time.monotonic_ns()); self._sequence+=1
    def set_enabled(self,enabled:bool): self._enabled=bool(enabled)
    def run(self):
        tracker=None; last_seq=0; last_ts=0
        try:
            tracker=FaceTracker(self.model_path,running_mode="VIDEO",download_model=True); self.model_ready.emit()
            while not self.isInterruptionRequested():
                with self._lock:
                    item=self._latest; seq=self._sequence
                if item is None or seq==last_seq:
                    self.msleep(2); continue
                last_seq=seq; frame,camera_latency,timestamp_ns=item
                if not self._enabled: continue
                started=time.perf_counter(); timestamp_ms=max(last_ts+1,int(timestamp_ns/1_000_000)); last_ts=timestamp_ms
                face,overlay=tracker.process(frame,timestamp_ms)
                latency=(time.perf_counter()-started)*1000.0
                self.perception_ready.emit((PerceptionFrame(timestamp_ns=timestamp_ns,face=face,inference_latency_ms=latency,camera_latency_ms=camera_latency),overlay))
        except Exception as exc:
            log.exception("Face perception worker failed"); self.error.emit(str(exc))
        finally:
            if tracker: tracker.close()

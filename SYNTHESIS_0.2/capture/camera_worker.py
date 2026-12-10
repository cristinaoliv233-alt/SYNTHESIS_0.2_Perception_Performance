"""Camera reader isolated from the Qt GUI thread; prefers low-latency Windows APIs."""
from __future__ import annotations
import logging, platform, time
import cv2
from PySide6.QtCore import QThread, Signal
from core.telemetry import FPSCounter
log = logging.getLogger(__name__)

class CameraWorker(QThread):
    frame_ready = Signal(object, float, float)
    camera_error = Signal(str)
    camera_opened = Signal(int, int)
    camera_closed = Signal()
    def __init__(self, camera_index: int, width: int, height: int, parent=None, backend: str = "auto"):
        super().__init__(parent); self.camera_index=camera_index; self.width=width; self.height=height; self.backend=backend
    @staticmethod
    def backend_candidates(backend: str = "auto") -> list[int]:
        if backend != "auto":
            selected={"dshow":cv2.CAP_DSHOW,"msmf":cv2.CAP_MSMF,"any":cv2.CAP_ANY}.get(backend.lower(),cv2.CAP_ANY)
            return [selected]
        if platform.system() == "Windows": return [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
        return [cv2.CAP_ANY]
    def _open_capture(self):
        for backend in self.backend_candidates(self.backend):
            cap=cv2.VideoCapture(self.camera_index, backend)
            if cap.isOpened():
                log.info("Camera %s opened with backend %s", self.camera_index, backend)
                return cap
            cap.release()
        return cv2.VideoCapture(self.camera_index)
    def run(self) -> None:
        cap=None
        try:
            cap=self._open_capture()
            if not cap.isOpened(): self.camera_error.emit(f"Não foi possível abrir a câmara {self.camera_index}."); return
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH,self.width); cap.set(cv2.CAP_PROP_FRAME_HEIGHT,self.height)
            actual_w=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); actual_h=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.camera_opened.emit(actual_w,actual_h); fps_counter=FPSCounter()
            while not self.isInterruptionRequested():
                started=time.perf_counter(); ok,frame=cap.read(); latency=(time.perf_counter()-started)*1000.0
                if not ok or frame is None:
                    self.camera_error.emit("A câmara deixou de fornecer frames."); break
                self.frame_ready.emit(frame,fps_counter.tick(),latency)
        except Exception as exc:
            log.exception("Camera worker failed"); self.camera_error.emit(f"Erro na captura: {exc}")
        finally:
            if cap is not None: cap.release()
            self.camera_closed.emit()

from __future__ import annotations
import logging
from PySide6.QtCore import Qt,Slot
from PySide6.QtWidgets import (QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QComboBox,QFrame,QGridLayout,QStatusBar,QCheckBox)
from core.config import ConfigManager
from capture.camera_manager import CameraManager
from storage.session_store import SessionStore
from ui.widgets.video_view import VideoView
from workers.face_worker import FaceWorker
from fusion import PerceptionFusion
log=logging.getLogger(__name__)
class MetricCard(QFrame):
    def __init__(self,title,value="—"):
        super().__init__(); self.setObjectName("metricCard"); layout=QVBoxLayout(self); self.title=QLabel(title.upper()); self.title.setObjectName("metricTitle"); self.value=QLabel(value); self.value.setObjectName("metricValue"); layout.addWidget(self.title); layout.addWidget(self.value)
    def set_value(self,value):self.value.setText(value)
class MainWindow(QMainWindow):
    def __init__(self,config:ConfigManager):
        super().__init__(); self.config=config; self.camera=CameraManager(self); self.sessions=SessionStore(); self.face_worker=None; self.fusion=PerceptionFusion()
        self.setWindowTitle("SYNTHESIS — Human Motion Intelligence"); self.resize(config.get("ui.window_width",1440),config.get("ui.window_height",900)); self._build_ui()
        self.camera.frame_ready.connect(self._on_frame); self.camera.error.connect(self._on_camera_error); self.camera.opened.connect(self._on_camera_opened); self.camera.closed.connect(self._on_camera_closed)
        self.statusBar().showMessage("Ready · Local mode · Camera inactive")
    def _build_ui(self):
        central=QWidget(); self.setCentralWidget(central); root=QVBoxLayout(central); root.setContentsMargins(22,18,22,18); root.setSpacing(16)
        header=QHBoxLayout(); brand=QVBoxLayout(); title=QLabel("SYNTHESIS"); title.setObjectName("brandTitle"); subtitle=QLabel("HUMAN MOTION INTELLIGENCE PLATFORM  /  DESKTOP 0.2"); subtitle.setObjectName("subtitle"); brand.addWidget(title); brand.addWidget(subtitle); header.addLayout(brand); header.addStretch(); self.status_pill=QLabel("●  SYSTEM READY"); self.status_pill.setObjectName("statusPill"); header.addWidget(self.status_pill); root.addLayout(header)
        body=QHBoxLayout(); body.setSpacing(16); self.video=VideoView(); body.addWidget(self.video,3)
        side=QFrame(); side.setObjectName("sidePanel"); side.setMinimumWidth(285); side_layout=QVBoxLayout(side); side_layout.setSpacing(10)
        panel_title=QLabel("CAPTURE CONTROL"); panel_title.setObjectName("sectionTitle"); side_layout.addWidget(panel_title); side_layout.addWidget(QLabel("Input device"))
        self.camera_select=QComboBox()
        for idx in range(5):self.camera_select.addItem(f"Camera {idx}",idx)
        current=int(self.config.get("camera.index",0)); self.camera_select.setCurrentIndex(max(0,self.camera_select.findData(current))); side_layout.addWidget(self.camera_select)
        self.start_button=QPushButton("▶   Start camera"); self.start_button.setObjectName("primaryButton"); self.start_button.clicked.connect(self.start_camera); side_layout.addWidget(self.start_button)
        self.stop_button=QPushButton("■   Stop camera"); self.stop_button.setObjectName("secondaryButton"); self.stop_button.setEnabled(False); self.stop_button.clicked.connect(self.stop_camera); side_layout.addWidget(self.stop_button)
        side_layout.addSpacing(8); side_layout.addWidget(QLabel("PERCEPTION"))
        self.face_toggle=QCheckBox("Face Tracking"); self.face_toggle.setChecked(True); self.face_toggle.toggled.connect(self._set_face_enabled); side_layout.addWidget(self.face_toggle)
        self.mesh_toggle=QCheckBox("Overlay da Malha Facial"); self.mesh_toggle.toggled.connect(self.video.set_mesh_overlay); side_layout.addWidget(self.mesh_toggle)
        self.mirror_toggle=QCheckBox("Modo Espelho"); self.mirror_toggle.setChecked(bool(self.config.get("ui.mirror",False))); self.mirror_toggle.toggled.connect(self.video.set_mirror); self.video.set_mirror(self.mirror_toggle.isChecked()); side_layout.addWidget(self.mirror_toggle)
        side_layout.addSpacing(8); side_layout.addWidget(QLabel("LIVE TELEMETRY")); grid=QGridLayout()
        self.fps_card=MetricCard("Capture FPS"); self.latency_card=MetricCard("Camera read"); self.resolution_card=MetricCard("Resolution"); self.frames_card=MetricCard("Frames received","0")
        for widget,pos in [(self.fps_card,(0,0)),(self.latency_card,(0,1)),(self.resolution_card,(1,0)),(self.frames_card,(1,1))]:grid.addWidget(widget,*pos)
        side_layout.addLayout(grid); side_layout.addWidget(QLabel("FACE TELEMETRY")); face_grid=QGridLayout()
        self.yaw_card=MetricCard("Yaw"); self.pitch_card=MetricCard("Pitch"); self.roll_card=MetricCard("Roll"); self.expression_card=MetricCard("Dominant expression","—"); self.ai_latency_card=MetricCard("AI inference","—")
        for w,p in [(self.yaw_card,(0,0)),(self.pitch_card,(0,1)),(self.roll_card,(1,0)),(self.expression_card,(1,1)),(self.ai_latency_card,(2,0))]:face_grid.addWidget(w,*p)
        side_layout.addLayout(face_grid); side_layout.addStretch(); note=QLabel("LOCAL-FIRST\nNo video is recorded automatically. Face inference runs on a dedicated worker."); note.setObjectName("mutedNote"); note.setWordWrap(True); side_layout.addWidget(note); body.addWidget(side,1); root.addLayout(body,1)
        footer=QHBoxLayout(); footer.addWidget(QLabel("ENGINE STATUS")); self.engine_status=QLabel("Capture: idle  ·  Pose: reserved  ·  Hands: reserved  ·  Face: ready  ·  Avatar: planned"); self.engine_status.setObjectName("footerText"); footer.addWidget(self.engine_status,1); root.addLayout(footer)
        self.setStatusBar(QStatusBar()); self.setStyleSheet("""
            QMainWindow,QWidget{background:#0b1018;color:#e7edf5;font-family:'Segoe UI';font-size:13px;} #brandTitle{font-size:27px;font-weight:800;letter-spacing:3px;color:#f1f6fc;} #subtitle,#footerText,#metricTitle,#mutedNote{color:#8191a6;} #subtitle{font-size:10px;letter-spacing:1.5px;} #statusPill{color:#66d9ad;background:#10251f;border:1px solid #1d5945;border-radius:10px;padding:8px 12px;font-weight:700;} #sidePanel,#metricCard{background:#111a27;border:1px solid #263447;border-radius:12px;} #sectionTitle{font-size:15px;font-weight:700;letter-spacing:1px;} #metricCard{padding:7px;} #metricTitle{font-size:9px;font-weight:700;} #metricValue{font-size:17px;font-weight:700;color:#8ce5c0;} QComboBox{background:#172333;border:1px solid #34445a;border-radius:7px;padding:9px;} QPushButton{border-radius:8px;padding:11px;font-weight:700;} #primaryButton{background:#176c59;color:white;} #primaryButton:hover{background:#21866d;} #secondaryButton{background:#202d3e;color:#dce7f3;border:1px solid #35465b;} #secondaryButton:disabled{color:#617084;} QCheckBox{spacing:8px;color:#cbd6e3;} #mutedNote{font-size:11px;} QStatusBar{color:#8b9bb0;border-top:1px solid #263447;}
        """)
    @Slot()
    def start_camera(self):
        index=int(self.camera_select.currentData()); self.config.set("camera.index",index)
        self.camera.start(index,int(self.config.get("camera.width",1280)),int(self.config.get("camera.height",720)),str(self.config.get("camera.backend","auto")))
        self._start_face_worker(); self.start_button.setEnabled(False); self.stop_button.setEnabled(True); self.status_pill.setText("●  CAMERA STARTING"); self.statusBar().showMessage(f"Opening camera {index}…")
    def _start_face_worker(self):
        if not self.face_toggle.isChecked():return
        if self.face_worker and self.face_worker.isRunning():return
        self.face_worker=FaceWorker(parent=self); self.face_worker.perception_ready.connect(self._on_perception); self.face_worker.error.connect(self._on_face_error); self.face_worker.model_ready.connect(lambda:self.statusBar().showMessage("FaceLandmarker model ready")); self.face_worker.start()
    @Slot(bool)
    def _set_face_enabled(self,enabled):
        if self.face_worker:self.face_worker.set_enabled(enabled)
        elif enabled and self.camera.is_running:self._start_face_worker()
        if not enabled:self.video.show_frame(self.video._last_frame) if self.video._last_frame is not None else None
    @Slot()
    def stop_camera(self):
        self.camera.stop(); self._stop_face_worker(); self.start_button.setEnabled(True); self.stop_button.setEnabled(False); self.status_pill.setText("●  SYSTEM READY"); self.statusBar().showMessage("Camera stopped")
    def _stop_face_worker(self):
        worker=self.face_worker
        if worker:
            worker.requestInterruption(); worker.wait(5000); self.face_worker=None
    @Slot(object,float,float)
    def _on_frame(self,frame,fps,latency_ms):
        self.video.show_frame(frame); h,w=frame.shape[:2]; self.fps_card.set_value(f"{fps:.1f}"); self.latency_card.set_value(f"{latency_ms:.1f} ms"); self.resolution_card.set_value(f"{w} × {h}"); self.frames_card.set_value(str(int(self.frames_card.value.text())+1))
        if self.face_worker and self.face_toggle.isChecked():self.face_worker.submit_frame(frame,latency_ms)
    @Slot(object)
    def _on_perception(self,payload):
        frame,overlay=payload; self.fusion.update(frame); rot=frame.face.head_rotation
        self.yaw_card.set_value(f"{rot.yaw:.1f}°"); self.pitch_card.set_value(f"{rot.pitch:.1f}°"); self.roll_card.set_value(f"{rot.roll:.1f}°")
        expressions={k:v for k,v in frame.face.blendshapes.items() if k in ("happy","blink_l","blink_r","aa","brow_up","surprised")}; dominant=max(expressions,key=expressions.get) if expressions and frame.face.detected else "—"
        self.expression_card.set_value(dominant); self.ai_latency_card.set_value(f"{frame.inference_latency_ms:.1f} ms")
        if self.video._last_frame is not None:self.video.show_frame(self.video._last_frame,overlay)
    @Slot(int,int)
    def _on_camera_opened(self,width,height):
        self.status_pill.setText("●  CAMERA ONLINE"); self.statusBar().showMessage(f"Camera active · {width} × {height}")
        try:self.sessions.create_session(int(self.camera_select.currentData()),width,height)
        except OSError:log.exception("Could not create session metadata")
    @Slot(str)
    def _on_camera_error(self,message):self.statusBar().showMessage(message); self.status_pill.setText("●  CAMERA ERROR"); self.start_button.setEnabled(True); self.stop_button.setEnabled(False)
    @Slot(str)
    def _on_face_error(self,message):self.statusBar().showMessage(f"Face Tracking: {message}")
    @Slot()
    def _on_camera_closed(self):
        if not self.camera.is_running:self.start_button.setEnabled(True); self.stop_button.setEnabled(False)
    def closeEvent(self,event):
        self.camera.stop(); self._stop_face_worker(); self.config.set("ui.window_width",self.width()); self.config.set("ui.window_height",self.height()); self.config.set("ui.mirror",self.mirror_toggle.isChecked()); event.accept()

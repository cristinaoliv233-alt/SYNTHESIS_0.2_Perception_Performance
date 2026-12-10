import cv2
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage,QPixmap
from PySide6.QtWidgets import QLabel
class VideoView(QLabel):
    def __init__(self,parent=None):
        super().__init__(parent); self.setAlignment(Qt.AlignmentFlag.AlignCenter); self.setMinimumSize(640,360)
        self.setText("CAMERA OFFLINE\n\nInicia a captura para visualizar a câmara."); self.setStyleSheet("background:#090d14; color:#7f91a8; border:1px solid #263244; border-radius:12px; font-size:15px;")
        self.mirror=False; self.mesh_overlay=False; self._last_frame=None; self._landmarks=[]
    def set_mirror(self,enabled:bool): self.mirror=enabled; self._render()
    def set_mesh_overlay(self,enabled:bool): self.mesh_overlay=enabled; self._render()
    def show_frame(self,frame,landmarks=None): self._last_frame=frame.copy(); self._landmarks=landmarks or []; self._render()
    def _render(self):
        if self._last_frame is None:return
        frame=self._last_frame.copy()
        if self.mesh_overlay and self._landmarks:
            # Lightweight landmark overlay; intentionally avoids expensive tessellation on the UI thread.
            for x,y in self._landmarks[::3]: cv2.circle(frame,(int(x),int(y)),1,(80,220,180),-1,cv2.LINE_AA)
        if self.mirror: frame=cv2.flip(frame,1)
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); h,w,c=rgb.shape
        image=QImage(rgb.data,w,h,c*w,QImage.Format.Format_RGB888).copy()
        self.setPixmap(QPixmap.fromImage(image).scaled(self.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
    def resizeEvent(self,event): super().resizeEvent(event); self._render()

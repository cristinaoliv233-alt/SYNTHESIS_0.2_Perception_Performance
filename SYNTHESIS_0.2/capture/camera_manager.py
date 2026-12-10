from PySide6.QtCore import QObject, Signal
from capture.camera_worker import CameraWorker
class CameraManager(QObject):
    frame_ready=Signal(object,float,float); error=Signal(str); opened=Signal(int,int); closed=Signal()
    def __init__(self,parent=None): super().__init__(parent); self.worker=None
    @property
    def is_running(self): return self.worker is not None and self.worker.isRunning()
    def start(self,index:int,width:int,height:int,backend:str="auto"):
        if self.is_running: self.stop()
        worker=CameraWorker(index,width,height,self,backend)
        worker.frame_ready.connect(self.frame_ready); worker.camera_error.connect(self.error)
        worker.camera_opened.connect(self.opened); worker.camera_closed.connect(self.closed)
        self.worker=worker; worker.start()
    def stop(self):
        worker=self.worker
        if worker is None:return
        if worker.isRunning(): worker.requestInterruption(); worker.wait(3000)
        self.worker=None

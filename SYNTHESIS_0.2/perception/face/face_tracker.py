"""MediaPipe Tasks FaceLandmarker adapter with VRM expression mapping."""
from __future__ import annotations
import math, time
from pathlib import Path
from typing import Any
import cv2, numpy as np
from core.schemas import FaceData, BoundingBox, HeadRotation, Landmark
from perception.face.model_downloader import ensure_model

BLENDSHAPE_MAP={
 "happy":("mouthSmileLeft","mouthSmileRight"), "smile":("mouthSmileLeft","mouthSmileRight"),
 "blink_l":("eyeBlinkLeft",), "blink_r":("eyeBlinkRight",),
 "aa":("jawOpen",), "mouth_open":("jawOpen",), "brow_up":("browInnerUp","browOuterUpLeft","browOuterUpRight"),
 "surprised":("jawOpen","eyeWideLeft","eyeWideRight","browInnerUp"),
}
def map_blendshapes(categories: Any) -> dict[str,float]:
    values={}
    for item in categories or []:
        name=getattr(item,"category_name",None) or getattr(item,"display_name",None)
        if name: values[str(name)]=max(0.0,min(1.0,float(getattr(item,"score",0.0))))
    result={}
    for target,names in BLENDSHAPE_MAP.items():
        scores=[values.get(n,0.0) for n in names]
        result[target]=max(scores) if target in ("blink_l","blink_r","aa","mouth_open") else (sum(scores)/len(scores) if scores else 0.0)
    return result

def rotation_matrix_to_euler(matrix: Any) -> HeadRotation:
    """Convert a 3x3/4x4 rotation matrix to XYZ Euler angles (degrees)."""
    m=np.asarray(matrix,dtype=float)
    if m.shape==(4,4): m=m[:3,:3]
    if m.shape!=(3,3): raise ValueError("Rotation matrix must be 3x3 or 4x4")
    # Orthonormalize noisy MediaPipe matrices before extracting Euler angles.
    u,_,vt=np.linalg.svd(m); r=u@vt
    if np.linalg.det(r)<0: u[:,-1]*=-1; r=u@vt
    sy=math.sqrt(r[0,0]**2+r[1,0]**2); singular=sy<1e-6
    if not singular:
        x=math.atan2(r[2,1],r[2,2]); y=math.atan2(-r[2,0],sy); z=math.atan2(r[1,0],r[0,0])
    else:
        x=math.atan2(-r[1,2],r[1,1]); y=math.atan2(-r[2,0],sy); z=0.0
    return HeadRotation(yaw=math.degrees(y),pitch=math.degrees(x),roll=math.degrees(z))

class FaceTracker:
    def __init__(self, model_path: str|Path="models/face_landmarker.task", running_mode: str="VIDEO", download_model: bool=True):
        self.model_path=Path(model_path); self.running_mode=running_mode.upper(); self._landmarker=None; self._vision=None; self._mp_image=None
        if download_model and (not self.model_path.exists() or self.model_path.stat().st_size<1_000_000): ensure_model(self.model_path)
        self._create_task()
    def _create_task(self):
        try:
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            mode=vision.RunningMode.VIDEO if self.running_mode=="VIDEO" else vision.RunningMode.IMAGE
            options=vision.FaceLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=str(self.model_path)),running_mode=mode,num_faces=1,output_face_blendshapes=True,output_facial_transformation_matrixes=True)
            self._landmarker=vision.FaceLandmarker.create_from_options(options); self._vision=vision; self._mp=mp
        except ImportError as exc: raise RuntimeError("MediaPipe não está instalado. Instale requirements.txt.") from exc
    def process(self, bgr_frame: np.ndarray, timestamp_ms: int|None=None) -> tuple[FaceData,list[tuple[int,int]]]:
        rgb=cv2.cvtColor(bgr_frame,cv2.COLOR_BGR2RGB)
        image=self._mp.Image(image_format=self._mp.ImageFormat.SRGB,data=rgb)
        if self.running_mode=="VIDEO": result=self._landmarker.detect_for_video(image,int(timestamp_ms if timestamp_ms is not None else time.monotonic()*1000))
        else: result=self._landmarker.detect(image)
        if not result.face_landmarks:return FaceData(),[]
        points=result.face_landmarks[0]; h,w=bgr_frame.shape[:2]
        landmarks=[Landmark(float(p.x),float(p.y),float(p.z)) for p in points]
        xy=[(int(max(0,min(w-1,p.x*w))),int(max(0,min(h-1,p.y*h)))) for p in points]
        xs=[p[0] for p in xy]; ys=[p[1] for p in xy]
        bbox=BoundingBox(min(xs)/w,min(ys)/h,(max(xs)-min(xs))/w,(max(ys)-min(ys))/h)
        blend=map_blendshapes(result.face_blendshapes[0] if result.face_blendshapes else [])
        rotation=HeadRotation()
        if result.facial_transformation_matrixes:
            mat=np.asarray(result.facial_transformation_matrixes[0])
            rotation=rotation_matrix_to_euler(mat)
        return FaceData(True,bbox,rotation,landmarks,blend,1.0),xy
    def close(self):
        if self._landmarker is not None:self._landmarker.close(); self._landmarker=None

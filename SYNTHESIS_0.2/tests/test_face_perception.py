import json, math
import numpy as np
from core.schemas import FaceData, HandData, PoseData, PerceptionFrame, Landmark, to_dict, to_json
from perception.face.face_tracker import map_blendshapes, rotation_matrix_to_euler

def test_identity_rotation_matrix_converts_to_zero_degrees():
    result=rotation_matrix_to_euler(np.eye(4))
    assert abs(result.yaw)<1e-6 and abs(result.pitch)<1e-6 and abs(result.roll)<1e-6

def test_z_rotation_maps_to_roll_degrees():
    angle=math.radians(30); matrix=np.eye(4); matrix[0,0]=math.cos(angle); matrix[0,1]=-math.sin(angle); matrix[1,0]=math.sin(angle); matrix[1,1]=math.cos(angle)
    result=rotation_matrix_to_euler(matrix)
    assert abs(result.roll-30)<0.01

def test_blendshape_mapping_is_normalized_and_vrm_named():
    class Category:
        def __init__(self,name,score):self.category_name=name;self.score=score
    mapped=map_blendshapes([Category("mouthSmileLeft",0.8),Category("mouthSmileRight",0.6),Category("eyeBlinkLeft",1.4),Category("jawOpen",0.4)])
    assert mapped["happy"]==0.7 and mapped["smile"]==0.7
    assert mapped["blink_l"]==1.0 and mapped["aa"]==0.4
    assert set(("happy","smile","blink_l","blink_r","aa","mouth_open","brow_up","surprised"))<=set(mapped)
    assert all(0<=v<=1 for v in mapped.values())

def test_perception_schemas_serialize_to_json():
    frame=PerceptionFrame(timestamp_ns=123,face=FaceData(detected=True,landmarks_2d=[Landmark(.1,.2)]),hands=[HandData(detected=True)],pose=PoseData(detected=True))
    payload=json.loads(to_json(frame))
    assert payload["face"]["detected"] is True
    assert payload["face"]["landmarks_2d"][0]["x"]==.1
    assert payload["hands"][0]["detected"] is True

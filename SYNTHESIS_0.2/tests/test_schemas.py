from core.schemas import Landmark, ModalityResult, UnifiedHumanFrame, SCHEMA_VERSION

def test_empty_human_frame_has_schema_version():
    frame = UnifiedHumanFrame.empty(1234)
    assert frame.schema_version == SCHEMA_VERSION
    assert frame.timestamp_ns == 1234
    assert frame.subject_id == "subject_001"

def test_modality_result_keeps_landmarks():
    point = Landmark(0.1, 0.2, 0.3, 0.9)
    result = ModalityResult(100, [point], 0.9)
    assert result.landmarks[0].z == 0.3

"""Typed, JSON-serializable perception contracts with VRM-friendly semantics."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict, is_dataclass
from typing import Any
import json
SCHEMA_VERSION = "0.2"

@dataclass(slots=True)
class Landmark:
    x: float
    y: float
    z: float = 0.0
    visibility: float | None = None

@dataclass(slots=True)
class ModalityResult:
    timestamp_ns: int
    landmarks: list[Landmark] = field(default_factory=list)
    confidence: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(slots=True)
class HeadRotation:
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0

@dataclass(slots=True)
class BoundingBox:
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0

@dataclass(slots=True)
class FaceData:
    detected: bool = False
    bbox: BoundingBox | None = None
    head_rotation: HeadRotation = field(default_factory=HeadRotation)
    landmarks_2d: list[Landmark] = field(default_factory=list)
    # Normalized VRM-oriented expression weights in [0, 1].
    blendshapes: dict[str, float] = field(default_factory=lambda: {
        "happy": 0.0, "smile": 0.0, "blink_l": 0.0, "blink_r": 0.0,
        "aa": 0.0, "mouth_open": 0.0, "brow_up": 0.0, "surprised": 0.0,
    })
    confidence: float = 0.0

@dataclass(slots=True)
class HandData:
    detected: bool = False
    handedness: str = "unknown"
    landmarks: list[Landmark] = field(default_factory=list)
    confidence: float = 0.0

@dataclass(slots=True)
class PoseData:
    detected: bool = False
    landmarks: list[Landmark] = field(default_factory=list)
    confidence: float = 0.0

@dataclass(slots=True)
class PerceptionFrame:
    schema_version: str = SCHEMA_VERSION
    timestamp_ns: int = 0
    face: FaceData = field(default_factory=FaceData)
    hands: list[HandData] = field(default_factory=list)
    pose: PoseData = field(default_factory=PoseData)
    inference_latency_ms: float = 0.0
    camera_latency_ms: float | None = None

@dataclass(slots=True)
class UnifiedHumanFrame:
    schema_version: str
    timestamp_ns: int
    subject_id: str
    body: ModalityResult | None = None
    left_hand: ModalityResult | None = None
    right_hand: ModalityResult | None = None
    face: ModalityResult | None = None
    tracking_id: int | None = None
    @classmethod
    def empty(cls, timestamp_ns: int, subject_id: str = "subject_001") -> "UnifiedHumanFrame":
        return cls(SCHEMA_VERSION, timestamp_ns, subject_id)

def to_dict(value: Any) -> Any:
    """Convert nested schema dataclasses to plain JSON-compatible values."""
    if is_dataclass(value): return {k: to_dict(v) for k, v in asdict(value).items()}
    if isinstance(value, dict): return {str(k): to_dict(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [to_dict(v) for v in value]
    return value

def to_json(value: Any, **kwargs: Any) -> str:
    return json.dumps(to_dict(value), ensure_ascii=False, **kwargs)

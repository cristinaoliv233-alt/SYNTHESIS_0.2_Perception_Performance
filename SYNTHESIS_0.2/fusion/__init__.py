"""Cross-modality aggregation boundary; hands and pose slots are reserved."""
from core.schemas import PerceptionFrame
class PerceptionFusion:
    def __init__(self): self.latest: PerceptionFrame|None=None
    def update(self, frame: PerceptionFrame) -> PerceptionFrame:
        self.latest=frame
        return frame

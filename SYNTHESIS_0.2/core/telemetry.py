"""Small, dependency-light capture telemetry primitives."""
from collections import deque
from dataclasses import dataclass
from time import monotonic

@dataclass(frozen=True, slots=True)
class CaptureStats:
    fps: float
    latency_ms: float
    width: int
    height: int
    frames: int

class FPSCounter:
    def __init__(self, window: int = 60):
        self._times = deque(maxlen=max(2, window))
        self.frames = 0

    def tick(self, now: float | None = None) -> float:
        current = monotonic() if now is None else now
        self._times.append(current)
        self.frames += 1
        if len(self._times) < 2:
            return 0.0
        elapsed = self._times[-1] - self._times[0]
        return (len(self._times) - 1) / elapsed if elapsed > 0 else 0.0

from core.telemetry import FPSCounter

def test_fps_counter_calculates_rate():
    counter = FPSCounter()
    assert counter.tick(1.0) == 0.0
    assert abs(counter.tick(1.1) - 10.0) < 1e-9

def test_fps_counter_handles_non_increasing_timestamps():
    counter = FPSCounter()
    counter.tick(2.0)
    assert counter.tick(2.0) == 0.0

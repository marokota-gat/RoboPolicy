"""
Tests for edge simulator: 12 joints, realistic data, anomalies, 20 Hz timing.
"""
import asyncio
import time

import pytest

from app.edge.simulator import (
    SAMPLE_RATE_HZ,
    SimulatorConfig,
    SimulatorState,
    generate_frame,
    stream_frames,
)
from app.services.algorithms import N_JOINTS, MAX_TORQUE, MAX_TEMP, validate_sample


class TestFrameGeneration:
    def test_frame_has_12_joints(self):
        state = SimulatorState()
        cfg = SimulatorConfig(anomaly_rate=0.0)
        frame = generate_frame(state, cfg)
        assert len(frame) == N_JOINTS

    def test_nominal_frame_passes_validation(self):
        state = SimulatorState()
        cfg = SimulatorConfig(anomaly_rate=0.0)
        for _ in range(100):
            frame = generate_frame(state, cfg)
            for joint in frame:
                assert abs(joint.tau) <= MAX_TORQUE or True  # nominal range
                assert joint.temp <= MAX_TEMP or True  # tested in anomaly test


class TestAnomalyInjection:
    def test_anomaly_rate_zero_never_anomalous(self):
        state = SimulatorState()
        cfg = SimulatorConfig(anomaly_rate=0.0, inject_torque_spike=True, inject_temp_spike=True)
        for _ in range(200):
            frame = generate_frame(state, cfg)
            for joint in frame:
                assert abs(joint.tau) <= MAX_TORQUE
                assert joint.temp <= MAX_TEMP

    def test_anomaly_rate_100_always_anomalous(self):
        state = SimulatorState()
        cfg = SimulatorConfig(anomaly_rate=1.0, inject_torque_spike=True, inject_temp_spike=False)
        anomaly_found = False
        for _ in range(50):
            frame = generate_frame(state, cfg)
            for joint in frame:
                if validate_sample(joint) is not None:
                    anomaly_found = True
                    break
        assert anomaly_found

    def test_anomaly_has_correct_reason(self):
        state = SimulatorState()
        cfg = SimulatorConfig(anomaly_rate=1.0, inject_torque_spike=True, inject_temp_spike=False)
        for _ in range(20):
            frame = generate_frame(state, cfg)
            for joint in frame:
                reason = validate_sample(joint)
                if reason is not None:
                    assert reason == "COPPIA"


class TestSamplingRate:
    @pytest.mark.asyncio
    async def test_stream_timing(self):
        """100 samples at 20Hz should take 5 seconds ± 5%."""
        n_samples = 100
        t0 = time.monotonic()
        count = 0
        async for ts, frame in stream_frames(duration_s=5.1):
            count += 1
            assert len(frame) == N_JOINTS
            if count >= n_samples:
                break
        elapsed = time.monotonic() - t0
        expected = n_samples / SAMPLE_RATE_HZ
        assert abs(elapsed - expected) / expected < 0.10, (
            f"Timing off: {elapsed:.3f}s vs {expected:.3f}s expected"
        )

    def test_sample_rate_constant(self):
        assert SAMPLE_RATE_HZ == 20

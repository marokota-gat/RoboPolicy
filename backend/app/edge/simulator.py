"""
Edge simulator for Unitree Go2 — 12 joints at 20 Hz.

Replaces the real unitree_sdk2_python SDK for development/testing.
Generates realistic torque, angular velocity, and temperature data
including out-of-range values to exercise the validation logic.
"""
from __future__ import annotations

import asyncio
import math
import random
import time
from dataclasses import dataclass, field
from typing import AsyncIterator

from app.services.algorithms import JointSample, N_JOINTS, TS, MAX_TORQUE, MAX_TEMP

SAMPLE_RATE_HZ = 20
PERIOD_S = 1.0 / SAMPLE_RATE_HZ  # 50 ms

# Baseline joint parameters (realistic Unitree Go2 ranges)
_TORQUE_MEAN = [15.0, 18.0, 12.0, 15.0, 18.0, 12.0,
                 8.0, 10.0,  6.0,  8.0, 10.0,  6.0]
_OMEGA_MEAN = [1.5, 1.2, 2.0, 1.5, 1.2, 2.0,
                0.8, 1.0, 1.5, 0.8, 1.0, 1.5]
_TEMP_MEAN = [45.0, 48.0, 43.0, 45.0, 48.0, 43.0,
               38.0, 40.0, 36.0, 38.0, 40.0, 36.0]


@dataclass
class SimulatorConfig:
    anomaly_rate: float = 0.02           # fraction of samples with anomalies
    torque_noise_std: float = 3.0        # N·m
    omega_noise_std: float = 0.2         # rad/s
    temp_drift_rate: float = 0.01        # °C per sample (slow heating)
    inject_torque_spike: bool = True
    inject_temp_spike: bool = True


@dataclass
class SimulatorState:
    temps: list[float] = field(default_factory=lambda: list(_TEMP_MEAN))
    step: int = 0


def _make_sample(
    joint_idx: int,
    state: SimulatorState,
    cfg: SimulatorConfig,
) -> JointSample:
    tau = _TORQUE_MEAN[joint_idx] + random.gauss(0, cfg.torque_noise_std)
    omega = _OMEGA_MEAN[joint_idx] + random.gauss(0, cfg.omega_noise_std)
    # Slow thermal drift
    state.temps[joint_idx] += cfg.temp_drift_rate
    temp = state.temps[joint_idx] + random.gauss(0, 1.5)

    # Inject anomalies with low probability
    if random.random() < cfg.anomaly_rate:
        if cfg.inject_torque_spike and random.random() < 0.5:
            tau = random.uniform(MAX_TORQUE + 0.1, MAX_TORQUE + 20.0)
        elif cfg.inject_temp_spike:
            temp = random.uniform(MAX_TEMP + 0.1, MAX_TEMP + 30.0)

    return JointSample(tau=tau, omega=omega, temp=temp)


def generate_frame(
    state: SimulatorState,
    cfg: SimulatorConfig,
) -> list[JointSample]:
    """Generate one timestep (12 joints) synchronously."""
    state.step += 1
    return [_make_sample(i, state, cfg) for i in range(N_JOINTS)]


async def stream_frames(
    duration_s: float | None = None,
    cfg: SimulatorConfig | None = None,
) -> AsyncIterator[tuple[float, list[JointSample]]]:
    """
    Async generator yielding (timestamp, frame) at 20 Hz.

    duration_s=None streams indefinitely.
    Each iteration sleeps to honour the 50 ms period.
    """
    cfg = cfg or SimulatorConfig()
    state = SimulatorState()
    end_time = time.monotonic() + duration_s if duration_s else None

    while True:
        t_start = time.monotonic()
        if end_time and t_start >= end_time:
            return
        frame = generate_frame(state, cfg)
        yield t_start, frame
        elapsed = time.monotonic() - t_start
        sleep_s = max(0.0, PERIOD_S - elapsed)
        await asyncio.sleep(sleep_s)

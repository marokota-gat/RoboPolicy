"""
Unit tests for core algorithms: E_Wh, W, sconto formulas.
Verifies correctness against analytically computed expected values.
Performance: 72,000 samples (1h at 20Hz) must complete in <10ms.
"""
import time

import pytest

from app.services.algorithms import (
    JointSample,
    N_JOINTS,
    TS,
    compute_energy_and_wear,
    compute_importo_finale,
    compute_sconto_token,
    compute_sconto_totale,
    compute_sconto_usura,
    validate_sample,
    _thermal_factor,
)


def _make_frame(tau: float, omega: float, temp: float) -> list[JointSample]:
    return [JointSample(tau=tau, omega=omega, temp=temp) for _ in range(N_JOINTS)]


class TestThermalFactor:
    def test_below_60(self):
        assert _thermal_factor(59.9) == 1.00

    def test_at_60(self):
        assert _thermal_factor(60.0) == 1.25

    def test_between_60_80(self):
        assert _thermal_factor(70.0) == 1.25

    def test_at_80(self):
        assert _thermal_factor(80.0) == 1.75

    def test_above_80(self):
        assert _thermal_factor(100.0) == 1.75


class TestValidateSample:
    def test_valid(self):
        assert validate_sample(JointSample(tau=25.0, omega=1.0, temp=40.0)) is None

    def test_torque_exceeded(self):
        assert validate_sample(JointSample(tau=50.1, omega=1.0, temp=40.0)) == "COPPIA"

    def test_temp_exceeded(self):
        assert validate_sample(JointSample(tau=25.0, omega=1.0, temp=100.1)) == "TEMPERATURA"

    def test_exactly_at_torque_threshold(self):
        # >50 not >=50, so exactly 50 is valid
        assert validate_sample(JointSample(tau=50.0, omega=1.0, temp=40.0)) is None


class TestEnergyCalc:
    def test_constant_power_single_timestep(self):
        # P = tau * omega * N_JOINTS = 10 * 2 * 12 = 240 W
        # E = 240 * 0.05 = 12 J
        # E_Wh = 12 / 3600 ≈ 0.003333 Wh
        frame = _make_frame(tau=10.0, omega=2.0, temp=40.0)
        E_Wh, _ = compute_energy_and_wear([frame])
        expected = (10.0 * 2.0 * N_JOINTS * TS) / 3600.0
        assert abs(E_Wh - expected) < 1e-10

    def test_zero_velocity_zero_energy(self):
        frame = _make_frame(tau=20.0, omega=0.0, temp=40.0)
        E_Wh, _ = compute_energy_and_wear([frame])
        assert E_Wh == 0.0

    def test_energy_accumulates_over_steps(self):
        frame = _make_frame(tau=5.0, omega=3.0, temp=30.0)
        n_steps = 100
        E_Wh, _ = compute_energy_and_wear([frame] * n_steps)
        expected = (5.0 * 3.0 * N_JOINTS * TS * n_steps) / 3600.0
        assert abs(E_Wh - expected) < 1e-8


class TestWearCalc:
    def test_wear_with_f1(self):
        # tau=10, omega=2, T=40°C (f=1.00), 1 step, 12 joints
        # W = 12 * |10|*|2|*0.05*1.00 = 12.0
        frame = _make_frame(tau=10.0, omega=2.0, temp=40.0)
        _, W = compute_energy_and_wear([frame])
        expected = N_JOINTS * 10.0 * 2.0 * TS * 1.00
        assert abs(W - expected) < 1e-10

    def test_wear_with_thermal_penalty_125(self):
        # T=70°C → f=1.25
        frame = _make_frame(tau=10.0, omega=2.0, temp=70.0)
        _, W = compute_energy_and_wear([frame])
        expected = N_JOINTS * 10.0 * 2.0 * TS * 1.25
        assert abs(W - expected) < 1e-10

    def test_wear_with_thermal_penalty_175(self):
        # T=85°C → f=1.75
        frame = _make_frame(tau=10.0, omega=2.0, temp=85.0)
        _, W = compute_energy_and_wear([frame])
        expected = N_JOINTS * 10.0 * 2.0 * TS * 1.75
        assert abs(W - expected) < 1e-10


class TestPerformance:
    def test_72k_samples_under_10ms(self):
        """72,000 samples (1 hour at 20 Hz) must compute in <10 ms."""
        # 1h * 3600s/h * 20Hz = 72,000 steps
        frame = _make_frame(tau=15.0, omega=1.5, temp=50.0)
        samples = [frame] * 72_000
        t0 = time.perf_counter()
        compute_energy_and_wear(samples)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        assert elapsed_ms < 10.0, f"Calcolo troppo lento: {elapsed_ms:.2f} ms (target <10 ms)"


class TestScontoFormulas:
    def test_sconto_token_zero(self):
        assert compute_sconto_token(0.0) == 0.0

    def test_sconto_token_max(self):
        assert abs(compute_sconto_token(100.0) - 0.30) < 1e-10

    def test_sconto_token_half(self):
        assert abs(compute_sconto_token(50.0) - 0.15) < 1e-10

    def test_sconto_usura_zero_wear(self):
        # W=0 → max maintenance discount
        assert abs(compute_sconto_usura(0.0, 10000.0) - 0.20) < 1e-10

    def test_sconto_usura_at_soglia(self):
        # W = W_soglia → 0
        assert compute_sconto_usura(10000.0, 10000.0) == 0.0

    def test_sconto_usura_over_soglia(self):
        # W > W_soglia → clamped to 0
        assert compute_sconto_usura(15000.0, 10000.0) == 0.0

    def test_sconto_totale_capped(self):
        # s_tok=0.30, s_man=0.20 → should be capped at 0.40
        assert compute_sconto_totale(0.30, 0.20) == 0.40

    def test_sconto_totale_sum(self):
        assert abs(compute_sconto_totale(0.10, 0.15) - 0.25) < 1e-10

    def test_importo_finale(self):
        # canone_base=10000 (100€), s_tot=0.10 → importo=9000 (90€)
        assert compute_importo_finale(10000, 0.10) == 9000

    def test_importo_finale_no_discount(self):
        assert compute_importo_finale(10000, 0.0) == 10000

    def test_importo_finale_max_discount(self):
        assert compute_importo_finale(10000, 0.40) == 6000

"""
Core algorithms for energy and wear index calculation.

Performance target: full session (~72,000 samples, 12 joints) < 10 ms.
"""
from __future__ import annotations

from dataclasses import dataclass

TS = 0.05  # 50 ms sampling period [s]
N_JOINTS = 12

MAX_TORQUE = 50.0   # N·m — validation threshold
MAX_TEMP = 100.0    # °C  — validation threshold

MAX_TOK = 0.30
MAX_MAN = 0.20
MAX_TOT = 0.40


@dataclass(slots=True)
class JointSample:
    tau: float    # torque [N·m]
    omega: float  # angular velocity [rad/s]
    temp: float   # temperature [°C]


def _thermal_factor(temp: float) -> float:
    if temp < 60.0:
        return 1.00
    if temp < 80.0:
        return 1.25
    return 1.75


def validate_sample(sample: JointSample) -> str | None:
    """Return anomaly reason string if sample is invalid, else None."""
    if abs(sample.tau) > MAX_TORQUE:
        return "COPPIA"
    if sample.temp > MAX_TEMP:
        return "TEMPERATURA"
    return None


def compute_energy_and_wear(
    samples: list[list[JointSample]],
) -> tuple[float, float]:
    """
    Compute E_Wh and W from a list of timesteps.

    samples[k] is a list of N_JOINTS JointSample for timestep k.
    Only valid samples (already filtered) are expected here.

    Returns:
        (E_Wh, W) — energy in Wh, wear index (dimensionless).
    """
    E_J = 0.0
    W = 0.0
    for step in samples:
        P_t = 0.0
        W_t = 0.0
        for joint in step:
            tau_abs = abs(joint.tau)
            omega_abs = abs(joint.omega)
            f = _thermal_factor(joint.temp)
            P_t += joint.tau * joint.omega
            W_t += tau_abs * omega_abs * TS * f
        E_J += P_t * TS
        W += W_t
    E_Wh = E_J / 3600.0
    return E_Wh, W


def compute_sconto_token(mu30: float) -> float:
    """s_tok = (mu30 / 100) * MAX_tok.  mu30 in [0, 100]."""
    return (mu30 / 100.0) * MAX_TOK


def compute_sconto_usura(W: float, W_soglia: float) -> float:
    """s_man = max(0, 1 - W/W_soglia) * MAX_man."""
    return max(0.0, 1.0 - W / W_soglia) * MAX_MAN


def compute_sconto_totale(s_tok: float, s_man: float) -> float:
    """s_tot = min(s_tok + s_man, MAX_tot)."""
    return min(s_tok + s_man, MAX_TOT)


def compute_importo_finale(canone_base_centesimi: int, s_tot: float) -> int:
    """importo_finale = canone_base * (1 - s_tot) in centesimi, rounded."""
    return round(canone_base_centesimi * (1.0 - s_tot))

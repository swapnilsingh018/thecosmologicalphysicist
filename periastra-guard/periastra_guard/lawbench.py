"""Reproducible 4-Regime LawBench Suite & RLVR Deterministic Verifier.

Evaluates conservation-law closure, Second-Law admissibility, split-conformal OOD
escalation, and saddle-node stability-wall margin across all four Periastra Labs
regimes using exact float64 verification.
"""
from __future__ import annotations

import json
import math
import random
from typing import Any

from .gates import SaddleNodeWallMonitor, SplitConformalOODGate
from .projectors import (
    DykstraAdmissibleProjector,
    MACCurl2D,
    NonlinearEnthalpyProjector,
    OrthogonalConservationProjector,
    YeeCurl3D,
    discrete_div_mac_2d,
    discrete_div_yee_3d,
)


def debye_cp_he(t_k: float) -> float:
    """Smooth monotone cryogenic helium-like c_p(T) = c0 + c1 * (T/30)^3 / (1 + (T/30)^3) [J/(kg K)]."""
    u = max(1.0, float(t_k)) / 30.0
    u3 = u * u * u
    return 1800.0 + 3400.0 * (u3 / (1.0 + u3))


def debye_enthalpy_he(t_k: float, t_ref: float = 18.0) -> float:
    """Exact Simpson integration of debye_cp_he from t_ref to t_k (strictly monotone)."""
    t = max(1.0, float(t_k))
    n = 64
    h = (t - t_ref) / n
    s = debye_cp_he(t_ref) + debye_cp_he(t)
    for i in range(1, n):
        s += (4.0 if i % 2 == 1 else 2.0) * debye_cp_he(t_ref + i * h)
    return s * h / 3.0


def run_lawbench(seed: int = 261108491) -> dict[str, Any]:
    """Execute all 4 LawBench mathematical verification regimes and return structured report."""
    rng = random.Random(seed)

    # 1. Cold-Plate Thermal Conservation + Second-Law Positivity (Dykstra)
    n_cells = 64
    t_in = 300.0
    q_w, m_dot, cp = 1800.0, 0.0533, 4182.0
    t_out_exact = t_in + q_w / (m_dot * cp)
    a_in = [1.0 / 8.0 if i < 8 else 0.0 for i in range(n_cells)]
    a_out = [1.0 / 8.0 if i >= n_cells - 8 else 0.0 for i in range(n_cells)]
    aff = OrthogonalConservationProjector([a_in, a_out], [t_in, t_out_exact])
    dyk = DykstraAdmissibleProjector(aff, y_min=t_in)
    t_raw = [t_in + (t_out_exact - t_in) * (i / (n_cells - 1)) + 2.4 + 1.1 * rng.gauss(0, 1) for i in range(n_cells)]
    t_raw[n_cells - 3] = t_in - 2.0  # Inject Second-Law violation
    t_safe = dyk(t_raw)
    raw_leak_pct = abs(aff.residual(t_raw)[1]) / (t_out_exact - t_in) * 100.0
    safe_leak_pct = abs(aff.residual(t_safe)[1]) / (t_out_exact - t_in) * 100.0

    # 2. 18-100 K Cryogenic Nonlinear Debye Enthalpy Projection
    out_w = [1.0 if i >= 48 else 0.0 for i in range(64)]
    cryo_proj = NonlinearEnthalpyProjector(out_w, debye_cp_he, debye_enthalpy_he, inlet_indices=list(range(8)))
    t_cryo_raw = [24.0 + 18.0 * (i / 63.0) + 1.8 * rng.gauss(0, 1) for i in range(64)]
    q_cryo, m_cryo, tin_cryo = 420.0, 0.0085, 24.0
    t_cryo_safe = cryo_proj(t_cryo_raw, q_cryo, m_cryo, tin_cryo)
    h_in_c = debye_enthalpy_he(tin_cryo)
    h_out_exact = h_in_c + q_cryo / m_cryo
    h_out_safe = sum(debye_enthalpy_he(t_cryo_safe[i]) for i in range(48, 64)) / 16.0
    cryo_rel_err = abs(h_out_safe - h_out_exact) / abs(h_out_exact - h_in_c)

    # 3. 2D MAC & 3D Yee Exact Solenoidality (Fusion MHD & Cryo Velocity)
    dx, dy = 0.0025, 0.0018
    nx, ny = 24, 16
    psi = [[math.sin(3.1 * i / nx) * math.cos(2.7 * j / ny) + 0.4 * (j / ny) for j in range(ny + 1)] for i in range(nx + 1)]
    curl2 = MACCurl2D(dx, dy)
    u, v = curl2(psi)
    div2 = discrete_div_mac_2d(u, v, dx, dy)
    psi_inf = max(abs(val) for row in psi for val in row)
    dimless_div2 = max(abs(val) for row in div2 for val in row) * dx * dy / psi_inf

    Nx, Ny, Nz = 5, 4, 4
    Ax = [[[rng.uniform(-1, 1) for _ in range(Nz + 1)] for _ in range(Ny + 1)] for _ in range(Nx)]
    Ay = [[[rng.uniform(-1, 1) for _ in range(Nz + 1)] for _ in range(Ny)] for _ in range(Nx + 1)]
    Az = [[[rng.uniform(-1, 1) for _ in range(Nz)] for _ in range(Ny + 1)] for _ in range(Nx + 1)]
    Bx, By, Bz = YeeCurl3D(0.11, 0.13, 0.17)(Ax, Ay, Az)
    div3 = discrete_div_yee_3d(Bx, By, Bz, 0.11, 0.13, 0.17)
    max_div3 = max(abs(val) for pl in div3 for row in pl for val in row)

    # 4. Split-Conformal OOD + Saddle-Node Wall Early Warning
    x_tr = [[rng.gauss(1.8, 0.35), rng.gauss(3.2, 0.55)] for _ in range(220)]
    x_cal = [[rng.gauss(1.8, 0.35), rng.gauss(3.2, 0.55)] for _ in range(150)]
    gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)
    id_pass = sum(not gate.evaluate([rng.gauss(1.8, 0.35), rng.gauss(3.2, 0.55)]).escalate for _ in range(300)) / 300.0
    ood_recall = sum(gate.evaluate([rng.uniform(2.85, 3.6), rng.uniform(0.9, 1.5)]).escalate for _ in range(150)) / 150.0

    q_true_crit = 2.60
    probes_q = [1.80, 2.00, 2.20, 2.35]
    probes_chi = [1.0 / (2.0 * math.sqrt(q_true_crit - q)) for q in probes_q]
    wall_rep = SaddleNodeWallMonitor(relative_warning_margin=0.15).estimate_from_probes(probes_q, probes_chi)

    return {
        "schema": "periastra.lawbench.v1",
        "thermal_dykstra": {
            "raw_energy_leak_pct": round(raw_leak_pct, 4),
            "guarded_energy_leak_pct": safe_leak_pct,
            "min_temp_margin_k": min(t_safe) - t_in,
        },
        "cryo_nonlinear_debye": {
            "enthalpy_rel_err": cryo_rel_err,
        },
        "mhd_solenoidality": {
            "mac_2d_dimless_div_max": dimless_div2,
            "yee_3d_div_max": max_div3,
        },
        "conformal_and_wall": {
            "empirical_id_pass_rate": round(id_pass, 4),
            "ood_escalation_recall": round(ood_recall, 4),
            "wall_q_crit_true": q_true_crit,
            "wall_q_crit_est": wall_rep.estimated_critical_control,
            "wall_warning": wall_rep.warning,
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_lawbench(), indent=2))

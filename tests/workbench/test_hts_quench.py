"""Independent reference tests for workbench/hts-quench.html (tool-hts-quench.js).

Checks:
1. Closed-form analytical MIITS integral I0^2 * [t_det + (tau/2)*(1 - exp(-2*(t_end - t_det)/tau))] / 1e6
   matches the numerical quadrature to < 1e-3 relative error.
2. Adiabatic enthalpy-Joule invariant: integral_{T_op}^{T_hot} (C_v(T)/rho_Cu(T)) dT == MIITS * 1e6 / A_Cu^2
   to < 1e-3 relative error across presets.
3. Regression check that tool-hts-quench.js evaluates iNext at t + dt (not lagged t).
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-hts-quench.js"


def rho_cu(T: float, rrr: float, bT: float) -> float:
    t = max(4.2, min(600.0, T))
    rho273 = 1.545e-8
    rho0 = rho273 / max(10.0, rrr)
    rho_ph = 1.171e-17 * (t**5) / (1.0 + 4.498e-7 * (t**3.87) + 1.85e-9 * (t**4))
    rho_zb = rho0 + rho_ph
    mr = 1.0 + 0.0032 * (max(0.0, bT) * (rho273 / max(1e-11, rho_zb))) ** 1.05
    return rho_zb * mr


def cv_vol(T: float) -> float:
    t = max(4.2, min(600.0, T))
    x3 = (t / 343.0) ** 3
    return 3.45e6 * (x3 / (0.045 + x3))


def simulate_quench(p: dict[str, float], dt: float = 0.005) -> dict[str, float]:
    a_cu = p["aCu"] * 1e-6
    t_det = p["tDet"] / 1000.0
    tau = p["lH"] / max(1e-4, p["rDump"])
    t_end = min(18.0, max(2.5, t_det + 4.2 * tau))

    I, T = p["i0"], p["tOp"]
    miits = 0.0

    def dtdt(tc: float, ic: float) -> float:
        j = ic / a_cu
        return (j * j * rho_cu(tc, p["rrr"], p["bT"])) / max(1e4, cv_vol(tc))

    n_steps = round(t_end / dt)
    for step in range(n_steps):
        t = step * dt
        t_next = t + dt
        i_mid = p["i0"] if (t + 0.5 * dt) < t_det else p["i0"] * math.exp(-(t + 0.5 * dt - t_det) / tau)
        i_next = p["i0"] if t_next < t_det else p["i0"] * math.exp(-(t_next - t_det) / tau)
        k1 = dtdt(T, I)
        k2 = dtdt(T + 0.5 * dt * k1, i_mid)
        k3 = dtdt(T + 0.5 * dt * k2, i_mid)
        k4 = dtdt(T + dt * k3, i_next)
        T = min(600.0, T + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4))
        miits += 0.5 * (I * I + i_next * i_next) * dt / 1e6
        I = i_next

    miits_exact = (p["i0"] ** 2) * (t_det + 0.5 * tau * (1.0 - math.exp(-2.0 * max(0.0, t_end - t_det) / tau))) / 1e6
    # Adiabatic Z(T) integral: integral_{T_op}^{T_hot} C_v(T)/rho_Cu(T) dT
    nq = 2000
    dT = (T - p["tOp"]) / nq
    z_int = sum(
        (cv_vol(p["tOp"] + (k + 0.5) * dT) / rho_cu(p["tOp"] + (k + 0.5) * dT, p["rrr"], p["bT"])) * dT
        for k in range(nq)
    )
    z_from_miits = (miits * 1e6) / (a_cu * a_cu)
    return {
        "peakT": T,
        "miits": miits,
        "miits_exact": miits_exact,
        "z_rel_err": abs(z_int - z_from_miits) / max(1.0, z_from_miits),
    }


class TestHtsQuench(unittest.TestCase):
    def test_miits_closed_form_and_adiabatic_z_integral_invariant(self) -> None:
        presets = [
            dict(i0=24000, aCu=260, rrr=100, bT=20, tOp=20, lH=0.28, rDump=0.12, tDet=100),
            dict(i0=24000, aCu=260, rrr=120, bT=18, tOp=20, lH=0.24, rDump=0.16, tDet=50),
            dict(i0=18000, aCu=220, rrr=150, bT=14, tOp=18, lH=0.25, rDump=0.12, tDet=80),
        ]
        for p in presets:
            res = simulate_quench(p)
            miits_err = abs(res["miits"] - res["miits_exact"]) / res["miits_exact"]
            self.assertLess(miits_err, 1e-3, f"MIITS quadrature error too high: {miits_err:.3e}")
            self.assertLess(res["z_rel_err"], 1e-3, f"Adiabatic Z(T) invariant error too high: {res['z_rel_err']:.3e}")

    def test_js_inext_uses_t_plus_dt(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertIn("var tNext = t + dt;", js)
        self.assertIn("var iNext = tNext < tDetS", js)


if __name__ == "__main__":
    unittest.main()

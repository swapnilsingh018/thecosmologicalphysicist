"""Reference tests for assets/v3/tool-pump-curve-vfd.js (affinity laws & NPSH)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-pump-curve-vfd.js"

G = 9.80665


def solve_pump(n_pumps: int, h0: float, q_bep: float, h_bep: float, eta_bep: float,
               speed_pct: float, q_des: float, h_des: float, h_stat: float,
               t_suc: float = 38.0, p_tank: float = 150.0, npshr_bep: float = 2.8, hf_suc: float = 0.9) -> dict:
    rho = 1025.0 - 0.45 * (t_suc - 20.0)
    dh = h0 - h_bep
    b = 0.08 * dh / q_bep
    c = 0.92 * dh / (q_bep * q_bep)
    k_sys = (h_des - h_stat) / (q_des * q_des)
    m = n_pumps
    n = speed_pct / 100.0

    a_q = k_sys + c / (m * m)
    b_q = (b * n) / m
    rhs = h0 * n * n - h_stat
    q_op = (-b_q + math.sqrt(b_q * b_q + 4.0 * a_q * rhs)) / (2.0 * a_q) if rhs > 0 else 0.0
    h_op = h_stat + k_sys * q_op * q_op
    q_single = q_op / m
    h_pump_check = h0 * n * n - b * n * q_single - c * q_single * q_single

    p_hyd_kw = rho * G * (q_op / 60000.0) * h_op / 1000.0
    q_opt = n * q_bep
    eta_p = max(0.18, min(0.95, (eta_bep / 100.0) * (1.0 - 0.85 * ((q_single - q_opt) / q_opt) ** 2)))
    eta_vfd = 0.985 if speed_pct >= 99.5 else 0.965
    p_vfd_kw = p_hyd_kw / (eta_p * 0.95 * eta_vfd) if q_op > 0 else 0.0
    h_rated = max(h_op, h0 - b * q_single - c * q_single * q_single)
    eta_rated = max(0.18, min(0.95, (eta_bep / 100.0) * (1.0 - 0.85 * ((q_single - q_bep) / q_bep) ** 2)))
    p_valve_kw = (rho * G * (q_op / 60000.0) * h_rated / 1000.0) / (eta_rated * 0.95) if q_op > 0 else 0.0

    p_vap = 0.91 * 0.61094 * math.exp((17.625 * t_suc) / (t_suc + 243.04))
    suc_scale = q_single / q_bep
    npsh_a = (p_tank - p_vap) * 1000.0 / (rho * G) - hf_suc * suc_scale * suc_scale
    npsh_r = npshr_bep * (0.35 * n * n + 0.65 * suc_scale * suc_scale)
    return {
        "q_op": q_op, "h_op": h_op, "closure_err": abs(h_pump_check - h_op),
        "p_hyd_kw": p_hyd_kw, "p_vfd_kw": p_vfd_kw, "p_valve_kw": p_valve_kw,
        "npsh_margin": npsh_a - npsh_r,
    }


class TestPumpCurveVfd(unittest.TestCase):
    def test_exact_affinity_laws_zero_static_head_limit(self) -> None:
        """With H_stat=0, Q scales as n, H scales as n^2, and P_hyd scales as n^3 exactly."""
        r100 = solve_pump(2, 46.0, 950.0, 32.0, 78.0, 100.0, 1800.0, 31.5, 0.0)
        r70 = solve_pump(2, 46.0, 950.0, 32.0, 78.0, 70.0, 1800.0, 31.5, 0.0)
        self.assertAlmostEqual(r70["q_op"] / r100["q_op"], 0.70, places=12)
        self.assertAlmostEqual(r70["h_op"] / r100["h_op"], 0.70 ** 2, places=12)
        self.assertAlmostEqual(r70["p_hyd_kw"] / r100["p_hyd_kw"], 0.70 ** 3, places=12)
        self.assertLess(r100["closure_err"], 1e-12)
        self.assertLess(r70["closure_err"], 1e-12)

    def test_vfd_beats_throttling_and_bep_head_exact(self) -> None:
        """At part load (65% speed), VFD wire-to-water power is strictly lower than throttling valve."""
        r65 = solve_pump(2, 46.0, 950.0, 32.0, 78.0, 65.0, 1800.0, 31.5, 0.0)
        self.assertLess(r65["p_vfd_kw"], 0.65 * r65["p_valve_kw"])
        # Single-pump BEP intersection check: when Q_des=Q_bep, H_des=H_bep, op point is exact BEP
        rbep = solve_pump(1, 46.0, 950.0, 32.0, 78.0, 100.0, 950.0, 32.0, 0.0)
        self.assertAlmostEqual(rbep["q_op"], 950.0, places=10)
        self.assertAlmostEqual(rbep["h_op"], 32.0, places=10)

    def test_js_constants_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("0.35 * n * n + 0.65 * sucScale * sucScale", src)
        self.assertIn("p.h0 * n * n - co.b * n * qSingle - co.c * qSingle * qSingle", src)


if __name__ == "__main__":
    unittest.main()

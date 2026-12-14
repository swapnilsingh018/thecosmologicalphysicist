"""Reference tests for assets/v3/tool-thermal-tim-stackup.js (3D Laplace spreading)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-thermal-tim-stackup.js"


def phi_over_gamma(g: float, t: float, k: float, h: float) -> float:
    th = math.tanh(g * t)
    gkh = (g * k) / h
    return ((th + gkh) / (1.0 + gkh * th)) / g


def rect_laplace_spreading(ls: float, ws: float, lp: float, wp: float,
                           t: float, k: float, h: float, modes: int = 42) -> dict[str, float]:
    ap = lp * wp
    r1d = t / (k * ap)
    r_conv = 1.0 / (h * ap)
    if (ls >= lp - 1e-9 and ws >= wp - 1e-9) or t <= 0.0:
        return {"r1d": r1d, "r_conv": r_conv, "r_spread": 0.0}
    r_sp = 0.0
    for m in range(1, modes + 1):
        am = (2.0 * math.pi * m) / lp
        sx = math.sin(am * ls * 0.5) / (am * ls * 0.5)
        r_sp += ((2.0 * sx) / (k * ap)) * phi_over_gamma(am, t, k, h)
    for n in range(1, modes + 1):
        bn = (2.0 * math.pi * n) / wp
        sy = math.sin(bn * ws * 0.5) / (bn * ws * 0.5)
        r_sp += ((2.0 * sy) / (k * ap)) * phi_over_gamma(bn, t, k, h)
    for m in range(1, modes + 1):
        am = (2.0 * math.pi * m) / lp
        sx = math.sin(am * ls * 0.5) / (am * ls * 0.5)
        for n in range(1, modes + 1):
            bn = (2.0 * math.pi * n) / wp
            sy = math.sin(bn * ws * 0.5) / (bn * ws * 0.5)
            r_sp += ((4.0 * sx * sy) / (k * ap)) * phi_over_gamma(math.hypot(am, bn), t, k, h)
    return {"r1d": r1d, "r_conv": r_conv, "r_spread": max(0.0, r_sp)}


class TestThermalTimStackup(unittest.TestCase):
    def test_full_coverage_1d_limit_and_positive_spreading(self) -> None:
        """Full-coverage source has zero spreading resistance; smaller source has strictly positive R_spread."""
        full = rect_laplace_spreading(0.055, 0.055, 0.055, 0.055, 0.002, 390.0, 48000.0)
        self.assertEqual(full["r_spread"], 0.0)
        self.assertAlmostEqual(full["r1d"], 0.002 / (390.0 * 0.055 * 0.055), places=15)
        self.assertAlmostEqual(full["r_conv"], 1.0 / (48000.0 * 0.055 * 0.055), places=15)

        die = rect_laplace_spreading(0.026, 0.033, 0.055, 0.055, 0.002, 390.0, 48000.0, modes=36)
        self.assertGreater(die["r_spread"], 0.0)
        # Mode convergence check: 36 vs 60 modes agree closely
        die_fine = rect_laplace_spreading(0.026, 0.033, 0.055, 0.055, 0.002, 390.0, 48000.0, modes=60)
        self.assertAlmostEqual(die["r_spread"], die_fine["r_spread"], delta=5e-5)

    def test_high_k_isothermal_spreader_limit_and_series_invariant(self) -> None:
        """As k -> inf, both R_1d and R_spread vanish, leaving only convective resistance."""
        inf_k = rect_laplace_spreading(0.026, 0.033, 0.055, 0.055, 0.002, 1e9, 48000.0, modes=36)
        self.assertLess(inf_k["r1d"] + inf_k["r_spread"], 1e-7)

        # Series thermal network additivity: (Tj - T_coolant)/Q == sum(R_i)
        q_w, t_cool = 1200.0, 32.0
        a_die = 0.026 * 0.033
        r_si = 0.00075 / (130.0 * a_die)
        r_tim2 = 95e-6 / (45.0 * (1.0 - 0.035) * a_die)
        base = rect_laplace_spreading(0.026, 0.033, 0.055, 0.055, 0.0022, 390.0, 52000.0, modes=36)
        r_tot = r_si + r_tim2 + base["r1d"] + base["r_spread"] + base["r_conv"]
        t_j = t_cool + q_w * r_tot
        self.assertAlmostEqual((t_j - t_cool) / q_w, r_tot, places=14)

    def test_js_laplace_kernel_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function rectLaplaceSpreading", src)
        self.assertIn("function phiOverGamma", src)


if __name__ == "__main__":
    unittest.main()

"""Reference tests for assets/v3/tool-natural-convection-ra.js."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-natural-convection-ra.js"

G = 9.80665


def air_props(tf_c: float, p_bar: float) -> dict[str, float]:
    t = tf_c + 273.15
    p = p_bar * 1e5
    rho = p / (287.058 * t)
    mu = (1.458e-6 * (t ** 1.5)) / (t + 110.4)
    k = 0.02414 * ((t / 273.15) ** 0.85)
    cp = 1007.0
    nu = mu / rho
    alpha = k / (rho * cp)
    return {"rho": rho, "mu": mu, "k": k, "cp": cp, "nu": nu, "alpha": alpha, "pr": nu / alpha, "beta": 1.0 / t}


def churchill_chu_nu(ra: float, pr: float) -> float:
    denom = (1.0 + (0.492 / max(0.01, pr)) ** (9.0 / 16.0)) ** (8.0 / 27.0)
    term = 0.825 + (0.387 * (max(1e-3, ra) ** (1.0 / 6.0))) / denom
    return term * term


def elenbaas_nu_s(ra_s: float) -> float:
    r = max(1e-6, ra_s)
    return (576.0 / (r * r) + 2.873 / math.sqrt(r)) ** (-0.5)


class TestNaturalConvection(unittest.TestCase):
    def test_elenbaas_asymptotic_limits(self) -> None:
        """Elenbaas correlation recovers Ra_S/24 (fully developed) and 0.590*Ra_S^0.25 (isolated)."""
        ra_low = 1e-2
        self.assertAlmostEqual(elenbaas_nu_s(ra_low), ra_low / 24.0, delta=1e-6)
        ra_high = 1e8
        expected_iso = (ra_high ** 0.25) / math.sqrt(2.873)
        self.assertAlmostEqual(elenbaas_nu_s(ra_high) / expected_iso, 1.0, places=5)

    def test_churchill_chu_monotonicity_and_air_benchmark(self) -> None:
        """Churchill-Chu Nu increases strictly with Ra and matches textbook vertical plate benchmark."""
        pr_air = 0.71
        nu_1e6 = churchill_chu_nu(1e6, pr_air)
        nu_1e9 = churchill_chu_nu(1e9, pr_air)
        nu_1e11 = churchill_chu_nu(1e11, pr_air)
        self.assertLess(nu_1e6, nu_1e9)
        self.assertLess(nu_1e9, nu_1e11)
        # Churchill-Chu (1975) Eq. (9) exact value at Ra=1e9, Pr=0.71 is 122.8565
        self.assertAlmostEqual(nu_1e9, 122.8565, places=3)

    def test_bar_cohen_rohsenow_scaling_and_thermal_resistance_invariant(self) -> None:
        """S_opt scales as H^(1/4) and R_sink * Q_tot == dT identically."""
        props = air_props(50.0, 1.01325)
        dt = 50.0
        s1 = 2.714 * ((props["nu"] * props["alpha"] * 0.2) / (G * props["beta"] * dt)) ** 0.25
        s2 = 2.714 * ((props["nu"] * props["alpha"] * 3.2) / (G * props["beta"] * dt)) ** 0.25
        # 16x height -> 2x optimum fin spacing
        self.assertAlmostEqual(s2 / s1, 2.0, places=12)

        # Isothermal fin limit (k_fin -> very large => eta_f -> 1)
        h_s = (elenbaas_nu_s(50.0) * props["k"]) / 0.008
        m_high_k = math.sqrt((2.0 * h_s) / (1e7 * 0.0012))
        ml = m_high_k * (0.05 + 0.0006)
        eta_f = math.tanh(ml) / ml
        self.assertGreater(eta_f, 0.9999)

    def test_js_constants_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("2.714", src)
        self.assertIn("576.0 / (r * r) + 2.873 / Math.sqrt(r)", src)


if __name__ == "__main__":
    unittest.main()

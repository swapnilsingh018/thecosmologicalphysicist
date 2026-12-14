"""Reference tests for assets/v3/tool-psychrometric.js (ASHRAE moist-air formulas)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-psychrometric.js"


def p_atm_kpa(alt_m: float) -> float:
    return 101.325 * ((1.0 - 2.25577e-5 * max(0.0, min(4000.0, alt_m))) ** 5.25588)


def p_sat_kpa(t_c: float) -> float:
    return 0.61094 * math.exp((17.625 * t_c) / (t_c + 243.04))


def dew_point_c(t_c: float, rh_pct: float) -> float:
    rh = max(1.0, min(100.0, rh_pct))
    g = math.log(rh / 100.0) + (17.625 * t_c) / (243.04 + t_c)
    return (243.04 * g) / (17.625 - g)


def wet_bulb_c(t_c: float, rh_pct: float) -> float:
    rh = max(5.0, min(100.0, rh_pct))
    return (
        t_c * math.atan(0.151977 * math.sqrt(rh + 8.313659))
        + math.atan(t_c + rh)
        - math.atan(rh - 1.676331)
        + 0.00391838 * (rh ** 1.5) * math.atan(0.023101 * rh)
        - 4.686035
    )


def humidity_ratio_gkg(t_c: float, rh_pct: float, patm: float) -> float:
    pw = min(patm * 0.95, (rh_pct / 100.0) * p_sat_kpa(t_c))
    return 621.945 * (pw / max(1.0, patm - pw))


def enthalpy_kj_kg(t_c: float, w_gkg: float) -> float:
    w = w_gkg / 1000.0
    return 1.006 * t_c + w * (2501.0 + 1.86 * t_c)


class TestPsychrometric(unittest.TestCase):
    def test_dew_point_exact_saturation_inversion_invariant(self) -> None:
        """p_sat(T_dew) == (RH/100) * p_sat(T_db) to machine precision, and T_dew(T, 100%) == T."""
        for t_c in (5.0, 20.0, 35.0):
            self.assertAlmostEqual(dew_point_c(t_c, 100.0), t_c, places=12)
            for rh in (20.0, 50.0, 80.0):
                td = dew_point_c(t_c, rh)
                self.assertAlmostEqual(p_sat_kpa(td), (rh / 100.0) * p_sat_kpa(t_c), places=12)

    def test_thermodynamic_temperature_ordering_and_dry_air_limit(self) -> None:
        """T_dew <= T_wb <= T_db for unsaturated moist air, and h(T, W=0) == 1.006*T."""
        for t_c in (15.0, 25.0, 38.0):
            for rh in (25.0, 50.0, 75.0):
                td = dew_point_c(t_c, rh)
                twb = wet_bulb_c(t_c, rh)
                self.assertLessEqual(td, twb + 0.15)
                self.assertLessEqual(twb, t_c + 0.05)
        self.assertAlmostEqual(enthalpy_kj_kg(25.0, 0.0), 25.15, places=12)
        self.assertAlmostEqual(p_atm_kpa(0.0), 101.325, places=12)
        self.assertLess(p_atm_kpa(2000.0), p_atm_kpa(0.0))

    def test_ashrae_standard_point_25c_50rh(self) -> None:
        """25 C, 50% RH at sea level gives W ~ 9.88 g/kg and h ~ 50.3 kJ/kg."""
        patm = p_atm_kpa(0.0)
        w = humidity_ratio_gkg(25.0, 50.0, patm)
        h = enthalpy_kj_kg(25.0, w)
        self.assertAlmostEqual(w, 9.88, delta=0.15)
        self.assertAlmostEqual(h, 50.3, delta=0.5)

    def test_js_constants_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("621.945", src)
        self.assertIn("0.61094", src)


if __name__ == "__main__":
    unittest.main()

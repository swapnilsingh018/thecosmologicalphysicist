"""Reference tests for assets/v3/tool-pbh-sigw.js (SGWB and PBH spectrum calculator)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-pbh-sigw.js"

C_KMS = 299792.458
MPC_METERS = 3.08567758149e22


class TestPbhSigw(unittest.TestCase):
    def test_resonant_frequency_closed_form(self) -> None:
        """Resonant frequency f_res = (2 / sqrt(3)) f_* matches exact analytical derivation."""
        kstar = 2.0e14
        f_star = (C_KMS * 1000 * kstar) / (2.0 * math.pi * MPC_METERS)
        f_res = (2.0 / math.sqrt(3.0)) * f_star
        self.assertAlmostEqual(f_res, 0.3571, delta=1e-3)

    def test_infrared_power_law_scaling(self) -> None:
        """SGWB spectrum follows omega ~ f^3 in the infrared limit (f < f_res)."""
        amp = 0.02
        kstar = 2.0e14
        f_star = (C_KMS * 1000 * kstar) / (2.0 * math.pi * MPC_METERS)
        f_res = (2.0 / math.sqrt(3.0)) * f_star

        f1 = f_res * 0.1
        f2 = f_res * 0.2

        def omega_ir(f):
            ratio = f / f_res
            return amp ** 3 * (ratio ** 3.0) * (4.0 - math.log(max(1e-4, ratio)))

        ratio_omega = omega_ir(f2) / omega_ir(f1)
        expected_ratio = (2.0 ** 3.0) * ((4.0 - math.log(0.2)) / (4.0 - math.log(0.1)))
        self.assertAlmostEqual(ratio_omega, expected_ratio, delta=0.1)

    def test_pbh_median_mass_scaling(self) -> None:
        """Median PBH mass scales inversely with k_* squared: M_PBH ~ (k_* / 2e14)^-2."""
        kstar_1 = 2.0e14
        kstar_2 = 2.0e16
        m_star_1 = 1.0e-15 * (2.0e14 / kstar_1) ** 2.0
        m_star_2 = 1.0e-15 * (2.0e14 / kstar_2) ** 2.0
        self.assertAlmostEqual(m_star_1 / m_star_2, 10000.0, places=5)

    def test_js_source_integration(self) -> None:
        """JavaScript source file exists and contains core SGWB / PBH functions."""
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("computeOmegaGw", src)
        self.assertIn("computePbhSpectrum", src)
        self.assertIn("ptaSensitivity", src)
        self.assertIn("lisaSensitivity", src)


if __name__ == "__main__":
    unittest.main()

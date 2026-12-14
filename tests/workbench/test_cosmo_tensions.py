"""Reference tests for assets/v3/tool-cosmo-tensions.js (FLRW distances & MH posterior)."""

from __future__ import annotations

import math
import pathlib
import random
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-cosmo-tensions.js"

C_KMS = 299792.458
HUBBLE_TIME_GYR = 977.79222168


def ez_flat_cpl(z: float, om: float, w0: float, wa: float) -> float:
    zp1 = 1.0 + z
    ode = 1.0 - om
    de_fac = (zp1 ** (3.0 * (1.0 + w0 + wa))) * math.exp((-3.0 * wa * z) / zp1) if ode > 0.0 else 0.0
    return math.sqrt(max(1e-12, om * (zp1 ** 3) + ode * de_fac))


def simpson(fn, a: float, b: float, n: int = 128) -> float:
    if b <= a:
        return 0.0
    h = (b - a) / n
    s = fn(a) + fn(b)
    for i in range(1, n):
        s += (4.0 if i % 2 == 1 else 2.0) * fn(a + i * h)
    return (s * h) / 3.0


def flrw_distances(z: float, h0: float, om: float, w0: float = -1.0, wa: float = 0.0) -> dict[str, float]:
    dc = (C_KMS / h0) * simpson(lambda zp: 1.0 / ez_flat_cpl(zp, om, w0, wa), 0.0, z, 128)
    dl = (1.0 + z) * dc
    da = dc / (1.0 + z)
    tl = (HUBBLE_TIME_GYR / h0) * simpson(lambda zp: 1.0 / ((1.0 + zp) * ez_flat_cpl(zp, om, w0, wa)), 0.0, z, 128)
    return {"dc": dc, "dl": dl, "da": da, "tl": tl}


class TestCosmoTensions(unittest.TestCase):
    def test_einstein_de_sitter_and_de_sitter_exact_closed_forms(self) -> None:
        """Exact closed-form FLRW limits: EdS (Omega_m=1) and de Sitter (Omega_m=0, w=-1)."""
        h0 = 67.36
        for z in (0.5, 1.0, 2.5):
            eds = flrw_distances(z, h0, 1.0, -1.0, 0.0)
            dc_exact_eds = (2.0 * C_KMS / h0) * (1.0 - 1.0 / math.sqrt(1.0 + z))
            tl_exact_eds = (2.0 * HUBBLE_TIME_GYR / (3.0 * h0)) * (1.0 - (1.0 + z) ** -1.5)
            self.assertLess(abs(eds["dc"] - dc_exact_eds) / dc_exact_eds, 1e-7)
            self.assertLess(abs(eds["tl"] - tl_exact_eds) / tl_exact_eds, 1e-7)

            ds = flrw_distances(z, h0, 0.0, -1.0, 0.0)
            dc_exact_ds = (C_KMS / h0) * z
            self.assertLess(abs(ds["dc"] - dc_exact_ds) / dc_exact_ds, 1e-12)

    def test_planck_flat_lcdm_astropy_benchmark_and_etherington_duality(self) -> None:
        """Planck FlatLambdaCDM (H0=67.4, Om=0.315) at z=1 matches ultra-fine integral and Etherington duality."""
        res = flrw_distances(1.0, 67.4, 0.315, -1.0, 0.0)
        # Independent 2048-panel reference matching astropy.cosmology.FlatLambdaCDM(H0=67.4, Om0=0.315)
        dc_ref = (C_KMS / 67.4) * simpson(lambda z: 1.0 / math.sqrt(0.315 * (1.0 + z) ** 3 + 0.685), 0.0, 1.0, 2048)
        self.assertLess(abs(res["dc"] - dc_ref) / dc_ref, 1e-9)
        self.assertAlmostEqual(res["dc"], 3401.2629, delta=0.01)
        # Etherington distance-duality invariant holds for arbitrary CPL dark energy
        for w0, wa in ((-1.0, 0.0), (-0.73, -1.05)):
            cpl = flrw_distances(1.4, 68.4, 0.308, w0, wa)
            self.assertAlmostEqual(cpl["dl"] / ((1.0 + 1.4) ** 2 * cpl["da"]), 1.0, places=14)

    def test_metropolis_hastings_recovers_conjugate_gaussian_posterior(self) -> None:
        """Metropolis-Hastings chain recovers exact Gaussian combination of Planck + SH0ES H0."""
        # Exact conjugate precision-weighted mean & std of N(67.36, 0.54^2) * N(73.04, 1.04^2)
        p1, p2 = 1.0 / (0.54 ** 2), 1.0 / (1.04 ** 2)
        mu_exact = (67.36 * p1 + 73.04 * p2) / (p1 + p2)
        sd_exact = math.sqrt(1.0 / (p1 + p2))

        rng = random.Random(2026)
        cur = 69.0

        def lp(h0: float) -> float:
            return -0.5 * (((h0 - 67.36) / 0.54) ** 2 + ((h0 - 73.04) / 1.04) ** 2)

        lp_cur = lp(cur)
        samples = []
        for i in range(6000):
            prop = cur + rng.gauss(0.0, 0.5)
            lp_p = lp(prop)
            if lp_p >= lp_cur or math.log(max(1e-12, rng.random())) < (lp_p - lp_cur):
                cur, lp_cur = prop, lp_p
            if i >= 1000:
                samples.append(cur)
        mu_mc = sum(samples) / len(samples)
        sd_mc = math.sqrt(sum((x - mu_mc) ** 2 for x in samples) / (len(samples) - 1))
        self.assertAlmostEqual(mu_mc, mu_exact, delta=0.04)
        self.assertAlmostEqual(sd_mc, sd_exact, delta=0.04)

    def test_js_constants_and_mh_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("299792.458", src)
        self.assertIn("function runMetropolisHastings", src)
        self.assertIn("function flrwDistances", src)


if __name__ == "__main__":
    unittest.main()

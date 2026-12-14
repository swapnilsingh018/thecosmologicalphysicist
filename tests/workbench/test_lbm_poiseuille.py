"""Reference tests for assets/v3/tool-lbm-poiseuille.js (D2Q9 BGK/TRT Poiseuille)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-lbm-poiseuille.js"

EX = [0, 1, 0, -1, 0, 1, -1, -1, 1]
EY = [0, 0, 1, 0, -1, 1, 1, -1, -1]
W9 = [4.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0,
      1.0 / 36.0, 1.0 / 36.0, 1.0 / 36.0, 1.0 / 36.0]
OPP = [0, 3, 4, 1, 2, 7, 8, 5, 6]
SPEC = [0, 1, 4, 3, 2, 8, 7, 6, 5]


def run_channel(ny: int, tau: float, fx_e5: float, slip_r: float, max_steps: int, use_trt: bool):
    fx = fx_e5 * 1e-5
    nu = (tau - 0.5) / 3.0
    omega_p = 1.0 / tau
    omega_m = 1.0 / (0.5 + (3.0 / 16.0) / (tau - 0.5)) if use_trt else omega_p

    f = [W9[q] for _ in range(ny) for q in range(9)]
    f_post = [0.0] * (ny * 9)
    u_prev = [0.0] * ny
    sample_every = max(50, max_steps // 30)

    for step in range(1, max_steps + 1):
        max_du = 0.0
        max_u = 1e-15
        for row in range(ny):
            base = row * 9
            rho = 0.0
            mom_x = 0.0
            mom_y = 0.0
            for q0 in range(9):
                fv = f[base + q0]
                rho += fv
                mom_x += fv * EX[q0]
                mom_y += fv * EY[q0]
            ux = (mom_x + 0.5 * fx) / rho
            uy = mom_y / rho
            if abs(ux) > max_u:
                max_u = abs(ux)
            if step % sample_every == 0:
                du = abs(ux - u_prev[row])
                if du > max_du:
                    max_du = du
                u_prev[row] = ux
            u2 = ux * ux + uy * uy
            feq = [0.0] * 9
            fq_arr = [0.0] * 9
            for q1 in range(9):
                eu = EX[q1] * ux + EY[q1] * uy
                feq[q1] = W9[q1] * rho * (1.0 + 3.0 * eu + 4.5 * eu * eu - 1.5 * u2)
                fq_arr[q1] = W9[q1] * (3.0 * (EX[q1] - ux) + 9.0 * eu * EX[q1]) * fx
            for q2 in range(9):
                qo = OPP[q2]
                f_p = 0.5 * (f[base + q2] + f[base + qo])
                f_m = 0.5 * (f[base + q2] - f[base + qo])
                feq_p = 0.5 * (feq[q2] + feq[qo])
                feq_m = 0.5 * (feq[q2] - feq[qo])
                s_p = (1.0 - 0.5 * omega_p) * 0.5 * (fq_arr[q2] + fq_arr[qo])
                s_m = (1.0 - 0.5 * omega_m) * 0.5 * (fq_arr[q2] - fq_arr[qo])
                f_post[base + q2] = f[base + q2] - omega_p * (f_p - feq_p) - omega_m * (f_m - feq_m) + s_p + s_m

        for y2 in range(ny):
            for q3 in range(9):
                yn = y2 - EY[q3]
                if yn < 0 or yn >= ny:
                    f[y2 * 9 + q3] = (1.0 - slip_r) * f_post[y2 * 9 + OPP[q3]] + slip_r * f_post[y2 * 9 + SPEC[q3]]
                else:
                    f[y2 * 9 + q3] = f_post[yn * 9 + q3]

        if step % sample_every == 0:
            rel_res = max_du / max(1e-12, max_u)
            if step > 400 and rel_res < 1e-12:
                break

    ux_prof = []
    rho_mean = 0.0
    for y3 in range(ny):
        b3 = y3 * 9
        rho3 = sum(f[b3 + q] for q in range(9))
        mx3 = sum(f[b3 + q] * EX[q] for q in range(9))
        ux_prof.append((mx3 + 0.5 * fx) / rho3)
        rho_mean += rho3
    rho_mean /= ny
    u_mean = sum(ux_prof) / ny
    h = float(ny)
    u_exact = [(fx / (2.0 * nu)) * (y + 0.5) * (h - (y + 0.5)) for y in range(ny)]
    num_sq = sum((a - b) ** 2 for a, b in zip(ux_prof, u_exact))
    den_sq = sum(b * b for b in u_exact)
    l2_rel = math.sqrt(num_sq / den_sq)
    re_dh = (u_mean * 2.0 * h) / nu
    cf_fanning = (0.5 * fx * h) / (0.5 * u_mean * u_mean)
    cf_re = cf_fanning * re_dh
    return {
        "l2_rel": l2_rel,
        "cf_re": cf_re,
        "f_darcy_re": 4.0 * cf_re,
        "mass_err": abs(rho_mean - 1.0),
        "u_max": max(ux_prof),
        "ux_prof": ux_prof,
    }


class TestLbmPoiseuille(unittest.TestCase):
    def test_trt_exact_poiseuille_and_mass_invariant(self) -> None:
        """TRT with Lambda=3/16 recovers exact Navier-Stokes Poiseuille and Cf*Re=24."""
        res = run_channel(ny=16, tau=1.10, fx_e5=1.0, slip_r=0.0, max_steps=6000, use_trt=True)
        self.assertLess(res["l2_rel"], 1e-9)
        self.assertLess(res["mass_err"], 1e-12)
        # Continuum analytical Fanning Cf*Re = 24, Darcy f*Re = 96 (midpoint quadrature O(1/Ny^2))
        self.assertAlmostEqual(res["cf_re"], 24.0, delta=0.25)
        self.assertAlmostEqual(res["f_darcy_re"], 96.0, delta=1.0)

    def test_trt_beats_bgk_at_high_tau(self) -> None:
        """At high tau=1.45, BGK exhibits wall-location slip error whereas TRT locks wall."""
        trt = run_channel(ny=16, tau=1.45, fx_e5=1.5, slip_r=0.0, max_steps=6000, use_trt=True)
        bgk = run_channel(ny=16, tau=1.45, fx_e5=1.5, slip_r=0.0, max_steps=6000, use_trt=False)
        self.assertLess(trt["l2_rel"], 1e-8)
        self.assertGreater(bgk["l2_rel"], 1e-3)
        self.assertLess(trt["l2_rel"] * 1e4, bgk["l2_rel"])

    def test_specular_slip_increases_throughput_and_preserves_mass(self) -> None:
        noslip = run_channel(ny=16, tau=0.90, fx_e5=0.8, slip_r=0.0, max_steps=6000, use_trt=True)
        slip = run_channel(ny=16, tau=0.90, fx_e5=0.8, slip_r=0.25, max_steps=6000, use_trt=True)
        self.assertGreater(slip["u_max"], noslip["u_max"])
        self.assertLess(slip["mass_err"], 1e-12)

    def test_js_magic_parameter_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("3.0 / 16.0", src)
        self.assertIn("SPEC = [0, 1, 4, 3, 2, 8, 7, 6, 5]", src)


if __name__ == "__main__":
    unittest.main()

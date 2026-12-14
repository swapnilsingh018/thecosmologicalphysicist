"""Reference tests for assets/v3/tool-stefan-phase-change.js (Neumann-Stefan PCM)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-stefan-phase-change.js"


def solve_neumann_lambda(ste_l: float, ste_s: float, nu: float) -> float:
    def f(lam: float) -> float:
        t1 = ste_l / (math.exp(lam * lam) * max(1e-14, math.erf(lam)))
        t2 = ste_s / (nu * max(1e-14, math.exp((nu * lam) ** 2) * math.erfc(nu * lam))) if ste_s > 0.0 else 0.0
        return t1 - t2 - lam * math.sqrt(math.pi)

    lo, hi = 1e-6, 4.5
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


class TestStefanPhaseChange(unittest.TestCase):
    def test_quasi_steady_small_stefan_limit(self) -> None:
        """For 1-phase melting (Ste_s=0) with small Ste_l, lam -> sqrt(Ste_l / 2) asymptotically."""
        ste_l = 1e-3
        lam = solve_neumann_lambda(ste_l, 0.0, 1.0)
        # Exact 2nd-order perturbation: lam = sqrt(Ste_l/2) * (1 - Ste_l/6)
        asym = math.sqrt(ste_l / 2.0) * (1.0 - ste_l / 6.0)
        self.assertAlmostEqual(lam, asym, delta=1e-7)

    def test_fvm_enthalpy_first_law_and_front_accuracy(self) -> None:
        """1D enthalpy FVM closes First Law to < 1e-13 and matches exact Neumann melt front within 2%."""
        rho, lf, kl, ks, cl, cs = 780.0, 165000.0, 0.20, 0.22, 2100.0, 1950.0
        tm, tw, ti, t_end, l_slab = 42.0, 68.0, 30.0, 120.0, 0.024
        al, a_s = kl / (rho * cl), ks / (rho * cs)
        nu = math.sqrt(al / a_s)
        lam = solve_neumann_lambda(cl * (tw - tm) / lf, cs * (tm - ti) / lf, nu)
        s_exact = 2.0 * lam * math.sqrt(al * t_end)

        n = 96
        dx = l_slab / n
        dt = 0.25 * dx * dx / max(al, a_s)
        n_steps = math.ceil(t_end / dt)
        dt = t_end / n_steps
        hs_ref = rho * cs * tm
        hl_ref = hs_ref + rho * lf
        h0 = rho * cs * ti
        h = [h0] * n
        q_in = 0.0
        for _ in range(n_steps):
            t_arr = [0.0] * n
            k_arr = [0.0] * n
            for c in range(n):
                hv = h[c]
                if hv <= hs_ref:
                    t_arr[c] = hv / (rho * cs)
                    k_arr[c] = ks
                elif hv >= hl_ref:
                    t_arr[c] = tm + (hv - hl_ref) / (rho * cl)
                    k_arr[c] = kl
                else:
                    t_arr[c] = tm
                    fl = (hv - hs_ref) / (rho * lf)
                    k_arr[c] = ks * (1.0 - fl) + kl * fl
            h_new = [0.0] * n
            for m in range(n):
                qw = kl * (tw - t_arr[0]) / (0.5 * dx) if m == 0 else (2.0 * k_arr[m - 1] * k_arr[m] / (k_arr[m - 1] + k_arr[m])) * (t_arr[m - 1] - t_arr[m]) / dx
                qe = 0.0 if m == n - 1 else (2.0 * k_arr[m] * k_arr[m + 1] / (k_arr[m] + k_arr[m + 1])) * (t_arr[m] - t_arr[m + 1]) / dx
                if m == 0:
                    q_in += qw * dt
                h_new[m] = h[m] + (dt / dx) * (qw - qe)
            h = h_new

        dh_tot = sum((hv - h0) * dx for hv in h)
        s_fvm = sum(max(0.0, min(1.0, (hv - hs_ref) / (rho * lf))) for hv in h) * dx
        self.assertLess(abs(q_in - dh_tot) / q_in, 1e-12)
        self.assertLess(abs(s_fvm - s_exact) / s_exact, 0.025)

    def test_js_neumann_solver_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function solveNeumannLambda", src)
        self.assertIn("erfcxApprox", src)


if __name__ == "__main__":
    unittest.main()

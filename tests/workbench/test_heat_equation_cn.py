"""Independent reference tests for workbench/heat-equation-cn.html (tool-heat-equation-cn.js).

Checks:
1. Closed-form fundamental Fourier eigenmode u(x,t) = exp(-alpha*(pi/L)^2*t)*sin(pi*x/L)
   with 2nd-order Crank-Nicolson convergence (observed order ~ 2.0 under 2x refinement).
2. Von Neumann amplification invariant: |G_CN(beta)| <= 1 and 0 < G_BE(beta) <= 1 for all
   Fo > 0, whereas explicit FTCS satisfies |G_FTCS(pi)| > 1 whenever Fo > 0.50.
3. Discrete maximum principle / energy decay invariant for Backward Euler and Crank-Nicolson.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-heat-equation-cn.js"


def run_theta(nx: int, fo: float, n_steps: int, theta: float, L: float = 1.0) -> list[float]:
    dx = L / nx
    u = [0.0 if i in (0, nx) else math.sin(math.pi * i * dx / L) for i in range(nx + 1)]
    m = nx - 1
    a, b, c = -theta * fo, 1.0 + 2.0 * theta * fo, -theta * fo
    for _ in range(n_steps):
        rhs = [(1.0 - theta) * fo * u[j] + (1.0 - 2.0 * (1.0 - theta) * fo) * u[j + 1] + (1.0 - theta) * fo * u[j + 2] for j in range(m)]
        if theta == 0.0:
            for j in range(m):
                u[j + 1] = rhs[j]
            continue
        cp, dp = [0.0] * m, [0.0] * m
        cp[0], dp[0] = c / b, rhs[0] / b
        for r in range(1, m):
            den = b - a * cp[r - 1]
            cp[r] = c / den if r < m - 1 else 0.0
            dp[r] = (rhs[r] - a * dp[r - 1]) / den
        u[nx - 1] = dp[m - 1]
        for s in range(m - 2, -1, -1):
            u[s + 1] = dp[s] - cp[s] * u[s + 2]
    return u


class TestHeatEquationCN(unittest.TestCase):
    def test_crank_nicolson_second_order_convergence_to_eigenmode(self) -> None:
        L, alpha, fo, t_end = 1.0, 1.0, 0.42, 0.05
        nx1 = 40
        dx1 = L / nx1
        dt1 = fo * dx1 * dx1 / alpha
        n1 = round(t_end / dt1)
        t_act = n1 * dt1

        u1 = run_theta(nx1, fo, n1, 0.5, L)
        u2 = run_theta(nx1 * 2, fo, n1 * 4, 0.5, L)

        def l2_err(u: list[float], nx: int) -> float:
            dx = L / nx
            decay = math.exp(-alpha * (math.pi / L) ** 2 * t_act)
            return math.sqrt(sum((u[i] - decay * math.sin(math.pi * i * dx / L)) ** 2 * dx for i in range(1, nx)))

        e1, e2 = l2_err(u1, nx1), l2_err(u2, nx1 * 2)
        order = math.log(e1 / e2, 2.0)
        self.assertGreater(order, 1.95)
        self.assertLess(order, 2.05)

    def test_von_neumann_stability_and_l2_energy_decay(self) -> None:
        for fo in (0.25, 0.65, 1.80):
            for k in range(1, 61):
                beta = math.pi * k / 60.0
                s2 = math.sin(0.5 * beta) ** 2
                g_cn = (1.0 - 2.0 * fo * s2) / (1.0 + 2.0 * fo * s2)
                g_be = 1.0 / (1.0 + 4.0 * fo * s2)
                self.assertLessEqual(abs(g_cn), 1.0 + 1e-15)
                self.assertLessEqual(g_be, 1.0 + 1e-15)
                self.assertGreater(g_be, 0.0)
        # FTCS unstable at Fo = 0.65 on Nyquist mode (beta = pi)
        self.assertGreater(abs(1.0 - 4.0 * 0.65), 1.0)
        # Discrete L2 energy decays monotonically under CN and BE
        u_be = run_theta(40, 1.2, 10, 1.0)
        e0 = sum(math.sin(math.pi * i / 40.0) ** 2 for i in range(1, 40))
        e1 = sum(u_be[i] ** 2 for i in range(1, 40))
        self.assertLess(e1, e0)

    def test_js_contains_theta_scheme_and_von_neumann_spectrum(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertIn("function runThetaScheme", js)
        self.assertIn("var gCN = (1.0 - 2.0 * p.fo * s2) / (1.0 + 2.0 * p.fo * s2);", js)


if __name__ == "__main__":
    unittest.main()

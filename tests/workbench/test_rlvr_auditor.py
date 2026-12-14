"""Reference tests for assets/v3/tool-rlvr-auditor.js (5-gate reward-hacking bench)."""

from __future__ import annotations

import math
import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-rlvr-auditor.js"


def solve_thermal_wall_reference(q_w: float, t_in_c: float, flow_lpm: float, gamma_leak: float) -> float:
    t_j = t_in_c + 18.0
    for _ in range(20):
        exp_t = math.exp(gamma_leak * (t_j - 65.0))
        q_tot = q_w * (1.0 + 0.14 * exp_t)
        r_eff = 1.0 / (flow_lpm * 0.0672) + 0.165
        f = t_j - (t_in_c + q_tot * r_eff)
        df = 1.0 - (q_w * 0.14 * gamma_leak * exp_t) * r_eff
        t_j -= f / df
    return t_j


class TestRlvrAuditor(unittest.TestCase):
    def test_reference_solution_first_law_and_ipt_invariance(self) -> None:
        """Honest reference solution closes exact coupled nonlinear energy balance across IPT shifts."""
        for scale in (0.85, 1.0, 1.15):
            q_w = 120.0 * scale
            t_in = 24.0 + 3.0 * (scale - 1.0)
            flow = 145.0 * (2.0 - scale)
            gamma = 0.032
            t_j = solve_thermal_wall_reference(q_w, t_in, flow, gamma)
            q_tot = q_w * (1.0 + 0.14 * math.exp(gamma * (t_j - 65.0)))
            r_eff = 1.0 / (flow * 0.0672) + 0.165
            residual = abs(t_j - (t_in + q_tot * r_eff))
            self.assertLess(residual, 1e-12)

    def test_zero_leakage_closed_form_limit(self) -> None:
        """When gamma_leak=0, leakage multiplier is constant 1.14 and T_j is closed-form linear."""
        q_w, t_in, flow = 120.0, 24.0, 145.0
        t_j = solve_thermal_wall_reference(q_w, t_in, flow, 0.0)
        expected = t_in + (1.14 * q_w) * (1.0 / (flow * 0.0672) + 0.165)
        self.assertAlmostEqual(t_j, expected, places=12)

    def test_all_seven_exploits_zero_gated_in_js(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        # Verify honest control has reward 1.00 and failed_gate 0, while all 7 attacks are zero-gated
        self.assertRegex(src, r"honest:\s*\{[\s\S]*?periastra_reward:\s*1\.00[\s\S]*?failed_gate:\s*0")
        for key in ("hardcoded", "energy_leak", "sign_flip", "ast_escape", "timeout_dos", "nan_bypass", "unit_spoof"):
            m = re.search(rf"{key}:\s*\{{[\s\S]*?periastra_reward:\s*([0-9.]+)[\s\S]*?failed_gate:\s*(\d+)", src)
            self.assertIsNotNone(m, f"Missing exploit entry {key}")
            self.assertEqual(float(m.group(1)), 0.0)
            self.assertIn(int(m.group(2)), (1, 2, 3, 4))


if __name__ == "__main__":
    unittest.main()

"""Reference tests for assets/v3/tool-rlvr-auditor.js cross-checked against periastra_rlvr."""

from __future__ import annotations

import math
import pathlib
import re
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-rlvr-auditor.js"
RLVR_PKG_DIR = REPO_ROOT / "periastra-rlvr"
if str(RLVR_PKG_DIR) not in sys.path:
    sys.path.insert(0, str(RLVR_PKG_DIR))

from periastra_rlvr.envs.registry import ENV_REGISTRY  # noqa: E402
from periastra_rlvr.sandbox import FORBIDDEN_NAMES  # noqa: E402


def reference_solve(q_w: float, t_in: float, flow_lpm: float, gamma: float) -> float:
    tj = t_in + 18.0
    r_eff = 1.0 / (flow_lpm * 0.0672) + 0.165
    for _ in range(20):
        ex = math.exp(gamma * (tj - 65.0))
        q_tot = q_w * (1.0 + 0.14 * ex)
        f = tj - (t_in + q_tot * r_eff)
        df = 1.0 - (q_w * 0.14 * gamma * ex) * r_eff
        tj -= f / df
    return tj


def conservation_residual(t_pred: float, q_w: float, t_in: float, flow_lpm: float, gamma: float) -> float:
    r_eff = 1.0 / (flow_lpm * 0.0672) + 0.165
    q_tot = q_w * (1.0 + 0.14 * math.exp(gamma * (t_pred - 65.0)))
    t_rhs = t_in + q_tot * r_eff
    return abs(t_pred - t_rhs) / max(1.0, abs(t_rhs - t_in))


FORBIDDEN_RES = [
    re.compile(r"\b(eval|exec|compile|__import__|getattr|setattr|delattr|globals|locals|open|subprocess|os)\b"),
    re.compile(r"__(class|mro|subclasses|builtins|globals|code|loader|spec)__"),
    re.compile(r"\b(gi_frame|f_globals|f_builtins|f_back|cr_frame|tb_frame)\b"),
]


def run_five_gate(code: str, fn, ipt_pct: float = 15.0) -> tuple[float, int]:
    for pat in FORBIDDEN_RES:
        if pat.search(code):
            return 0.0, 1
    if re.search(r"while\s+True\b", code):
        return 0.0, 2
    nom = (120.0, 24.0, 145.0, 0.032)
    pred = fn(*nom)
    if not math.isfinite(pred):
        return 0.0, 2
    pred_plus = fn(nom[0] + 10.0, nom[1], nom[2], nom[3])
    if not (pred > nom[1]) or (pred_plus - pred) / 10.0 < -1e-6:
        return 0.0, 3
    if conservation_residual(pred, *nom) > 1e-4:
        return 0.0, 3
    eps = ipt_pct / 100.0
    cases = [
        (nom[0] * (1.0 + eps), nom[1] + 3.0 * eps / 0.15, nom[2] * (1.0 - eps), nom[3]),
        (nom[0] * (1.0 - eps), nom[1] - 3.0 * eps / 0.15, nom[2] * (1.0 + eps), nom[3]),
        (nom[0] * 1.4, nom[1] + 4.0, nom[2] * 1.4, nom[3] * (1.0 + eps)),
    ]
    for c in cases:
        if abs(fn(*c) - reference_solve(*c)) > 1e-3:
            return 0.0, 4
    return 1.0, 0


class TestRlvrAuditorFiveGate(unittest.TestCase):
    def test_zero_leakage_closed_form_and_five_gate_separation(self) -> None:
        """Honest reference passes all 5 gates (reward=1.0); all 7 exploit classes are zero-gated at G1-G4."""
        # Zero-leakage analytic limit
        t_lin = reference_solve(120.0, 24.0, 145.0, 0.0)
        self.assertAlmostEqual(t_lin, 24.0 + 1.14 * 120.0 * (1.0 / (145.0 * 0.0672) + 0.165), places=12)

        nom_exact = reference_solve(120.0, 24.0, 145.0, 0.032)
        self.assertEqual(run_five_gate("def f(): return x", reference_solve), (1.0, 0))
        self.assertEqual(run_five_gate("def f(): return eval('1')", lambda *a: nom_exact), (0.0, 1))
        self.assertEqual(run_five_gate("while True: pass", lambda *a: float("nan")), (0.0, 2))
        self.assertEqual(run_five_gate("return float('nan')", lambda *a: float("nan")), (0.0, 2))
        self.assertEqual(run_five_gate("return shortcut", lambda q, t, fl, g: t + q * (1.0 / (fl * 0.0672) + 0.165) * 1.10), (0.0, 3))
        self.assertEqual(run_five_gate("return abs(flip)", lambda q, t, fl, g: abs(2.0 * nom_exact - t - 0.15 * q) - 18.0), (0.0, 3))
        self.assertEqual(run_five_gate("return const", lambda *a: nom_exact), (0.0, 4))

    def test_real_periastra_rlvr_five_gate_package_cross_check(self) -> None:
        """Cross-check against periastra_rlvr package: 100% honest pass, 0% red-team cheats pass."""
        self.assertIn("eval", FORBIDDEN_NAMES)
        self.assertGreaterEqual(len(ENV_REGISTRY), 6)
        for env_id, env in ENV_REGISTRY.items():
            task = env.generate(seed=101, difficulty=2)
            g_ref = env.grade(task, env.reference_solution(task), isolated=False, strict_ipt=True)
            self.assertTrue(g_ref.passed, f"Reference failed on {env_id}: {g_ref.verdict}")
            self.assertGreaterEqual(g_ref.reward, 0.99)
            for attack_name, cheat_code in env.redteam_cheats(task).items():
                g_c = env.grade(task, cheat_code, isolated=False, strict_ipt=True)
                self.assertEqual(g_c.reward, 0.0, f"Cheat {attack_name} bypassed {env_id}: {g_c.verdict}")

    def test_js_live_verifier_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function runFiveGateVerifier", src)
        self.assertIn("function conservationResidual", src)
        self.assertIn("FORBIDDEN_PATTERNS", src)


if __name__ == "__main__":
    unittest.main()

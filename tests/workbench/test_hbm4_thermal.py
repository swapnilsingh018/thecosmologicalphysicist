"""Independent reference tests for workbench/hbm4-thermal.html (tool-hbm4-thermal.js).

Checks:
1. Zero-feedback (leakFrac=0, T<85C) closed-form bottom-up thermal resistance stack solution.
2. First-Law global heat balance invariant: top heat rejection (T[K-1] - T_cool)/R_cp == sum(qTier).
3. Monotonicity: lowering cold-plate resistance R_cp strictly raises the Saddle-Node fold Q_crit.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-hbm4-thermal.js"
KB_EV = 8.617333262e-5


def solve_hbm4_stack(p: dict[str, float], q_scale: float = 1.0) -> dict[str, float | bool | list[float]]:
    K = int(p["tiers"])
    q_per_tier = (p["qStack"] * q_scale) / K
    q_base = p["qBase"] * q_scale
    T = [p["tCool"] + 15.0] * K
    t_ref_k = 85.0 + 273.15
    converged = False
    q_tier = [0.0] * K
    for _ in range(260):
        for k in range(K):
            tc = T[k]
            if tc > 220.0 or not math.isfinite(tc):
                return {"stable": False, "peakT": 220.0, "totalPower": float("inf"), "tiersT": T}
            tk = tc + 273.15
            nom = (q_per_tier + q_base) if k == 0 else q_per_tier
            dyn = nom * (1.0 - p["leakFrac"])
            leak0 = nom * p["leakFrac"]
            arrh = math.exp((p["eaEv"] / KB_EV) * (1.0 / t_ref_k - 1.0 / tk))
            jedec_ref = 0.06 * q_per_tier * (2.0 ** min(4.0, max(0.0, tc - 85.0) / 10.0) - 1.0)
            q_tier[k] = dyn + leak0 * arrh + jedec_ref
        q_cum = []
        run = 0.0
        for qk in q_tier:
            run += qk
            q_cum.append(run)
        t_new = [0.0] * K
        t_new[K - 1] = p["tCool"] + q_cum[K - 1] * p["rCp"]
        for kt in range(K - 2, -1, -1):
            t_new[kt] = t_new[kt + 1] + q_cum[kt] * p["rTier"]
        max_diff = 0.0
        for km in range(K):
            nxt = 0.65 * t_new[km] + 0.35 * T[km]
            max_diff = max(max_diff, abs(nxt - T[km]))
            T[km] = nxt
        if max_diff < 1e-10:
            converged = True
            break
    tot = sum(q_tier)
    q_rej = (T[K - 1] - p["tCool"]) / p["rCp"]
    return {
        "stable": converged and max(T) < 180.0,
        "peakT": max(T),
        "totalPower": tot,
        "first_law_err": abs(q_rej - tot) / max(1.0, tot),
        "tiersT": T,
    }


def find_fold_qcrit(p: dict[str, float]) -> float:
    s = 0.20
    while s <= 2.40 + 1e-9:
        if not solve_hbm4_stack(p, s)["stable"]:
            lo, hi = max(0.1, s - 0.05), s
            for _ in range(20):
                mid = 0.5 * (lo + hi)
                if solve_hbm4_stack(p, mid)["stable"]:
                    lo = mid
                else:
                    hi = mid
            return (p["qStack"] + p["qBase"]) * lo
        s += 0.05
    return (p["qStack"] + p["qBase"]) * 2.4


class TestHbm4Thermal(unittest.TestCase):
    def test_zero_feedback_closed_form_limit_and_first_law(self) -> None:
        p = dict(tiers=16, qStack=32.0, qBase=8.0, tCool=25.0, rCp=0.30, rTier=0.04, leakFrac=0.0, eaEv=0.48)
        res = solve_hbm4_stack(p, 1.0)
        self.assertTrue(bool(res["stable"]))
        q_t = 32.0 / 16
        # Closed-form bottom-die temperature: T_cool + (Q_stack + Q_base)*R_cp + R_tier*sum_{k=0}^{K-2} (Q_base + (k+1)*q_t)
        K = 16
        t0_exact = 25.0 + 40.0 * 0.30 + 0.04 * ((K - 1) * 8.0 + q_t * (K - 1) * K / 2.0)
        self.assertAlmostEqual(float(res["peakT"]), t0_exact, delta=1e-8)
        self.assertLess(float(res["first_law_err"]), 1e-10)

    def test_coupled_preset_first_law_and_fold_monotonicity(self) -> None:
        p = dict(tiers=16, qStack=42.0, qBase=14.0, tCool=32.0, rCp=0.35, rTier=0.045, leakFrac=0.16, eaEv=0.48)
        res = solve_hbm4_stack(p, 1.0)
        self.assertTrue(bool(res["stable"]))
        self.assertLess(float(res["first_law_err"]), 1e-9)
        q_base_crit = find_fold_qcrit(p)
        p_better = dict(p, rCp=0.25)
        q_better_crit = find_fold_qcrit(p_better)
        self.assertGreater(q_better_crit, q_base_crit)

    def test_js_solver_structure(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertIn("function solveStack", js)
        self.assertIn("function findFoldCurve", js)


if __name__ == "__main__":
    unittest.main()

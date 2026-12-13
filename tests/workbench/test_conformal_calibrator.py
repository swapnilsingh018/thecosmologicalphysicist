"""Reference verification suite for workbench/conformal-calibrator.html (tool-conformal-calibrator.js).

Independently derives finite-sample split-conformal order-statistic quantiles,
tie-safe two-sample Kolmogorov-Smirnov distances, coverage monotonicity in
alpha, exchangeable Monte Carlo coverage guarantees, and OOD shift detection
using Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import random
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-conformal-calibrator.js"


def conformal_quantile(scores: list[float], alpha: float) -> float:
    """Finite-sample Vovk/Lei split-conformal quantile s_{(ceil((n+1)(1-alpha)))}."""
    s = sorted(scores)
    n = len(s)
    k = math.ceil((n + 1) * (1.0 - alpha))
    if k >= n:
        return s[-1]
    if k < 1:
        return s[0]
    return s[k - 1]


def ks_statistic(a: list[float], b: list[float]) -> float:
    """Two-sample Kolmogorov-Smirnov supremum distance sup_x |F_a(x) - F_b(x)| with exact ties."""
    sa = sorted(a)
    sb = sorted(b)
    i = j = 0
    na, nb = len(sa), len(sb)
    max_d = 0.0
    while i < na and j < nb:
        v = min(sa[i], sb[j])
        while i < na and sa[i] <= v:
            i += 1
        while j < nb and sb[j] <= v:
            j += 1
        d = abs(i / na - j / nb)
        if d > max_d:
            max_d = d
    return max_d


def generate_preset(kind: str) -> tuple[list[float], list[float]]:
    """Deterministic Mulberry32 + Box-Muller preset generator matching JS seeds."""
    seed = 909 if kind == "ood_shift" else (505 if kind == "hetero" else 2026)

    def rng() -> float:
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((seed ^ (seed >> 15)) * (seed | 1)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def randn() -> float:
        u = max(1e-12, rng())
        v = rng()
        return math.sqrt(-2.0 * math.log(u)) * math.cos(2.0 * math.pi * v)

    cal_res: list[float] = []
    test_res: list[float] = []
    for i in range(240):
        split = "cal" if i < 120 else "test"
        x = (i % 120) / 120.0
        y_pred = 58.0 + 18.0 * math.sin(x * math.pi * 2.0) + 4.0 * x
        if kind == "coolops_mismatch":
            err = randn() * 0.42 + (randn() * 0.65 if rng() < 0.06 else 0.0)
        elif kind == "ood_shift":
            err = randn() * 0.45 if split == "cal" else (2.35 + randn() * 1.15)
        elif kind == "hetero":
            err = randn() * (0.25 + 1.1 * x)
        else:
            err = randn() * 0.50
        y_true = round(y_pred + err, 4)
        y_pred_r = round(y_pred, 4)
        res = abs(y_true - y_pred_r)
        if split == "cal":
            cal_res.append(res)
        else:
            test_res.append(res)
    return cal_res, test_res


class ConformalCalibratorReferenceTests(unittest.TestCase):
    def test_conformal_quantile_order_statistic_and_exchangeable_theorem(self) -> None:
        """Rank ceil((n+1)(1-alpha)) recovers exact order statistic and >= 1-alpha coverage."""
        scores = [float(i) for i in range(1, 100)]  # n = 99
        self.assertEqual(conformal_quantile(scores, 0.05), 95.0)  # ceil(100 * 0.95) = 95
        self.assertEqual(conformal_quantile(scores, 0.10), 90.0)
        self.assertEqual(conformal_quantile(scores, 0.001), 99.0)  # k >= n -> max score
        self.assertEqual(conformal_quantile(scores, 0.995), 1.0)   # k < 1 -> min score

        # Monte Carlo verification of Vovk/Lei finite-sample theorem:
        # 1 - alpha <= E[coverage] <= 1 - alpha + 1 / (n_cal + 1)
        rng = random.Random(42)
        n_cal, n_test, alpha, trials = 120, 120, 0.05, 300
        covs: list[float] = []
        for _ in range(trials):
            cal = [abs(rng.gauss(0.0, 0.5)) for _ in range(n_cal)]
            tst = [abs(rng.gauss(0.0, 0.5)) for _ in range(n_test)]
            q = conformal_quantile(cal, alpha)
            covs.append(sum(1 for r in tst if r <= q) / n_test)
        mean_cov = sum(covs) / len(covs)
        self.assertGreaterEqual(mean_cov, (1.0 - alpha) - 0.01)
        self.assertLessEqual(mean_cov, (1.0 - alpha) + 1.0 / (n_cal + 1.0) + 0.01)
        print(
            f"conformal-calibrator finite-sample MC (300 trials, n=120, target 95.0%): "
            f"mean_cov={mean_cov * 100:.2f}% (bound [95.00%, 95.83%])"
        )

    def test_ks_metric_axioms_reflexivity_symmetry_and_separation(self) -> None:
        """Two-sample KS distance satisfies D(A, A) == 0 with ties, symmetry, and D <= 1."""
        tied = [0.10, 0.10, 0.25, 0.50, 0.50, 0.50, 1.20]
        self.assertEqual(ks_statistic(tied, tied), 0.0)

        a = [0.1, 0.4, 0.4, 0.9, 1.3]
        b = [0.2, 0.4, 0.8, 1.5]
        dab = ks_statistic(a, b)
        dba = ks_statistic(b, a)
        self.assertAlmostEqual(dab, dba, places=15)
        self.assertGreater(dab, 0.0)
        self.assertLessEqual(dab, 1.0)
        self.assertEqual(ks_statistic([0.1, 0.2, 0.3], [1.0, 2.0, 3.0]), 1.0)

    def test_coverage_monotonicity_and_ood_shift_detection(self) -> None:
        """Quantile q and empirical coverage grow monotonically as alpha decreases; OOD shifts trigger."""
        cal_g, tst_g = generate_preset("gaussian")
        prev_q = 0.0
        prev_cov = 0.0
        for alpha in (0.25, 0.10, 0.05, 0.01):
            q = conformal_quantile(cal_g, alpha)
            cov = sum(1 for r in tst_g if r <= q + 1e-12) / len(tst_g)
            self.assertGreaterEqual(q, prev_q)
            self.assertGreaterEqual(cov, prev_cov)
            prev_q = q
            prev_cov = cov

        ks_g = ks_statistic(cal_g, tst_g)
        ks_crit = 1.36 * math.sqrt((120 + 120) / (120 * 120))
        self.assertLessEqual(ks_g, ks_crit * 1.15)

        cal_o, tst_o = generate_preset("ood_shift")
        q_o = conformal_quantile(cal_o, 0.05)
        cov_o = sum(1 for r in tst_o if r <= q_o + 1e-12) / len(tst_o)
        ks_o = ks_statistic(cal_o, tst_o)
        self.assertGreater(ks_o, ks_crit * 1.15)
        self.assertLess(cov_o, 0.90)
        print(
            f"conformal-calibrator presets: gaussian KS={ks_g:.3f} (crit={ks_crit:.3f}); "
            f"ood_shift KS={ks_o:.3f}, cov={cov_o * 100:.1f}%"
        )

    def test_js_matches_tie_safe_ks_conformal_formula_and_copy_helper(self) -> None:
        """Verify tool-conformal-calibrator.js fixes tied KS stepping and clipboard handler."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            '"periastra.conformal_calibration.v1"',
            "var k = Math.ceil((n + 1) * (1.0 - alpha));",
            "var v = Math.min(aSorted[i], bSorted[j]);",
            "while (i < na && aSorted[i] <= v) i++;",
            "while (j < nb && bSorted[j] <= v) j++;",
            "1.36 * Math.sqrt(",
            "window.PeriastraCopy.copyWithButtonFeedback",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

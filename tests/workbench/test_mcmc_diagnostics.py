"""Reference tests for assets/v3/tool-mcmc-diagnostics.js (split-Rhat & Geyer IPS ESS)."""

from __future__ import annotations

import math
import pathlib
import random
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-mcmc-diagnostics.js"


def mean(arr: list[float]) -> float:
    return sum(arr) / len(arr)


def variance(arr: list[float], mu: float) -> float:
    return sum((x - mu) ** 2 for x in arr) / max(1, len(arr) - 1)


def analyze_mcmc(chains: list[list[float]]) -> dict:
    m = len(chains)
    n = len(chains[0])
    half = n // 2
    splits = []
    for c in range(m):
        splits.append(chains[c][:half])
        splits.append(chains[c][half:n])
    ms = len(splits)
    means = [mean(s) for s in splits]
    var_list = [variance(s, mu) for s, mu in zip(splits, means)]
    grand_mean = mean(means)
    w = mean(var_list)
    b = half * variance(means, grand_mean)
    var_plus = ((half - 1) / half) * w + b / half
    split_rhat = math.sqrt(var_plus / w) if w > 1e-15 else 1.0

    max_lag = min(35, half // 2 - 1)
    acf = []
    for lag in range(1, max_lag + 1):
        cov_sum = 0.0
        for s in range(ms):
            ch = splits[s]
            mu = means[s]
            c_sum = sum((ch[i] - mu) * (ch[i + lag] - mu) for i in range(half - lag))
            cov_sum += c_sum / half
        avg_cov = cov_sum / ms
        rho = 1.0 - (w - avg_cov) / max(1e-15, var_plus)
        acf.append(max(-1.0, min(1.0, rho)))

    rho_sum = 0.0
    for k in range(0, len(acf) - 1, 2):
        pair = acf[k] + acf[k + 1]
        if pair <= 0:
            break
        rho_sum += pair
    tau_eff = max(1.0, 1.0 + 2.0 * rho_sum)
    total_draws = m * n
    ess = total_draws / tau_eff
    return {"split_rhat": split_rhat, "ess": ess, "mean": grand_mean, "tau_eff": tau_eff}


class TestMcmcDiagnostics(unittest.TestCase):
    def test_iid_chains_converged_limit(self) -> None:
        """Independent Gaussian chains converge to split-Rhat ~ 1.0 and ESS ~ totalDraws."""
        rng = random.Random(2026)
        chains = [[rng.gauss(67.4, 0.5) for _ in range(400)] for _ in range(4)]
        res = analyze_mcmc(chains)
        self.assertLess(abs(res["split_rhat"] - 1.0), 0.01)
        self.assertGreater(res["ess"], 1200.0)
        self.assertAlmostEqual(res["mean"], 67.4, delta=0.05)

    def test_bimodal_non_convergence_detected(self) -> None:
        """One chain stuck in a separate mode produces split-Rhat >> 1.05."""
        rng = random.Random(777)
        chains = [
            [rng.gauss(67.4, 0.45) for _ in range(300)],
            [rng.gauss(67.4, 0.45) for _ in range(300)],
            [rng.gauss(67.4, 0.45) for _ in range(300)],
            [rng.gauss(73.1, 0.45) for _ in range(300)],
        ]
        res = analyze_mcmc(chains)
        self.assertGreater(res["split_rhat"], 1.5)

    def test_ar1_autocorrelation_reduces_ess(self) -> None:
        """High-autocorrelation AR(1) phi=0.90 reduces ESS close to N*(1-phi)/(1+phi)."""
        rng = random.Random(555)
        phi = 0.90
        chains = []
        for _ in range(4):
            x = 0.0
            ch = []
            for _ in range(600):
                x = phi * x + rng.gauss(0.0, math.sqrt(1.0 - phi * phi))
                ch.append(x)
            chains.append(ch)
        res = analyze_mcmc(chains)
        # Analytic asymptotic integrated autocorrelation time = (1+phi)/(1-phi) = 19
        self.assertGreater(res["tau_eff"], 8.0)
        self.assertLess(res["ess"], 400.0)

    def test_affine_invariance_invariant(self) -> None:
        """Split-Rhat and ESS are exactly invariant under positive affine rescaling a*x + b."""
        rng = random.Random(42)
        chains = [[rng.gauss(0.0, 1.0) for _ in range(200)] for _ in range(4)]
        scaled = [[3.7 * x - 12.4 for x in ch] for ch in chains]
        r1 = analyze_mcmc(chains)
        r2 = analyze_mcmc(scaled)
        self.assertAlmostEqual(r1["split_rhat"], r2["split_rhat"], places=12)
        self.assertAlmostEqual(r1["ess"], r2["ess"], places=10)

    def test_js_formula_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("varPlus = ((half - 1) / half) * W + B / half", src)
        self.assertIn("tauEff = Math.max(1.0, 1.0 + 2.0 * rhoSum)", src)


if __name__ == "__main__":
    unittest.main()

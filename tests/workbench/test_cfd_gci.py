"""Reference verification suite for workbench/cfd-gci.html (tool-cfd-gci.js).

Independently derives the Roache (1998) and Celik et al. (2008) ASME V&V 20
three-grid Grid Convergence Index (GCI) fixed-point equation, Richardson
extrapolation, scaling invariance, and published Table 1 benchmark using Python stdlib.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-cfd-gci.js"


def solve_roache_gci(
    dim: int,
    n3: float,
    n2: float,
    n1: float,
    f3: float,
    f2: float,
    f1: float,
    fs: float = 1.25,
) -> dict[str, float | str | bool]:
    """Independent derivation of the Celik et al. (2008) 3-grid GCI equations."""
    if not (n1 > n2 > n3 > 0.0):
        raise ValueError("Grid cell counts must strictly satisfy N1 > N2 > N3 > 0.")

    r21 = math.pow(n1 / n2, 1.0 / dim)
    r32 = math.pow(n2 / n3, 1.0 / dim)
    e21 = f2 - f1
    e32 = f3 - f2
    if abs(e21) < 1e-14 or abs(e32) < 1e-14:
        raise ValueError("Solution differences cannot vanish.")

    conv_ratio = e21 / e32
    s = 1.0 if conv_ratio > 0.0 else -1.0

    # Fixed-point solve for f(p) = p - |ln|e32/e21| + ln((r21^p - s)/(r32^p - s))| / ln(r21) = 0
    p = max(0.25, min(4.0, abs(math.log(abs(e32 / e21))) / math.log(r21)))
    for _ in range(120):
        num = math.pow(r21, p) - s
        den = math.pow(r32, p) - s
        if num <= 1e-12 or den <= 1e-12:
            break
        q = math.log(num / den)
        p_next = (1.0 / math.log(r21)) * abs(math.log(abs(e32 / e21)) + q)
        if abs(p_next - p) < 1e-12:
            p = p_next
            break
        p = 0.5 * p + 0.5 * p_next

    r21p = math.pow(r21, p)
    r32p = math.pow(r32, p)
    fp_res = abs(
        p - (1.0 / math.log(r21)) * abs(math.log(abs(e32 / e21)) + math.log((r21p - s) / (r32p - s)))
    )

    f_ext21 = (r21p * f1 - f2) / (r21p - 1.0)
    ea21_pct = abs((f1 - f2) / max(1e-15, abs(f1))) * 100.0
    ea32_pct = abs((f2 - f3) / max(1e-15, abs(f2))) * 100.0
    gci_fine_pct = (fs * ea21_pct) / max(1e-12, r21p - 1.0)
    gci_med_pct = (fs * ea32_pct) / max(1e-12, r32p - 1.0)
    asymp_ratio = gci_med_pct / max(1e-12, r21p * gci_fine_pct)

    return {
        "r21": r21,
        "r32": r32,
        "p": p,
        "fp_residual": fp_res,
        "f_ext21": f_ext21,
        "gci_fine_pct": gci_fine_pct,
        "gci_med_pct": gci_med_pct,
        "asymp_ratio": asymp_ratio,
        "conv_ratio": conv_ratio,
    }


class CfdGciReferenceTests(unittest.TestCase):
    def test_uniform_refinement_closed_form_recovery(self) -> None:
        """Constant refinement ratio r=2 recovers closed-form order p and continuum limit."""
        f_exact = 42.5
        c_err = 1.75
        max_p_err = 0.0
        max_f_err = 0.0
        for p_true in (1.35, 2.0, 2.8):
            h1, h2, h3 = 1.0, 2.0, 4.0
            f1 = f_exact + c_err * (h1 ** p_true)
            f2 = f_exact + c_err * (h2 ** p_true)
            f3 = f_exact + c_err * (h3 ** p_true)
            res = solve_roache_gci(2, 1000.0, 4000.0, 16000.0, f3, f2, f1)
            max_p_err = max(max_p_err, abs(float(res["p"]) - p_true))
            max_f_err = max(max_f_err, abs(float(res["f_ext21"]) - f_exact))
            self.assertLess(abs(float(res["p"]) - p_true), 1e-11)
            self.assertLess(abs(float(res["f_ext21"]) - f_exact), 1e-11)
            expected_asymp = abs(f1 / f2)
            self.assertAlmostEqual(float(res["asymp_ratio"]), expected_asymp, places=11)
        print(f"cfd-gci uniform r=2 recovery: max |dp|={max_p_err:.3e}, max |df_ext|={max_f_err:.3e} (tol < 1e-11)")

    def test_nonuniform_refinement_fixed_point_and_residual(self) -> None:
        """General non-constant refinement (r21 != r32) closes fixed-point residual to < 1e-11."""
        dim, n3, n2, n1 = 3, 560.0, 1600.0, 3696.0
        r21 = (n1 / n2) ** (1.0 / dim)
        r32 = (n2 / n3) ** (1.0 / dim)
        f_exact = 67.20
        p_true = 2.40
        h1, h2, h3 = 1.0, r21, r21 * r32
        f1 = f_exact + 0.13 * (h1 ** p_true)
        f2 = f_exact + 0.13 * (h2 ** p_true)
        f3 = f_exact + 0.13 * (h3 ** p_true)

        res = solve_roache_gci(dim, n3, n2, n1, f3, f2, f1)
        self.assertLess(float(res["fp_residual"]), 1e-11)
        self.assertLess(abs(float(res["p"]) - p_true), 1e-10)
        self.assertLess(abs(float(res["f_ext21"]) - f_exact), 1e-10)
        print(
            f"cfd-gci nonuniform (r21={r21:.4f}, r32={r32:.4f}): "
            f"fp_res={float(res['fp_residual']):.3e}, |dp|={abs(float(res['p']) - p_true):.3e}"
        )

    def test_celik_2008_asme_vv20_table1_benchmark(self) -> None:
        """Published Celik et al. (2008) Table 1 backward-facing step reattachment benchmark."""
        res = solve_roache_gci(2, 4500.0, 8000.0, 18000.0, 5.863, 5.972, 6.063, fs=1.25)
        self.assertAlmostEqual(float(res["r21"]), 1.5, places=12)
        self.assertAlmostEqual(float(res["r32"]), 4.0 / 3.0, places=12)
        self.assertAlmostEqual(float(res["p"]), 1.533969, places=4)
        self.assertAlmostEqual(float(res["f_ext21"]), 6.168496, places=4)
        self.assertAlmostEqual(float(res["gci_fine_pct"]), 2.1750, places=2)
        self.assertLess(float(res["fp_residual"]), 1e-11)
        self.assertGreaterEqual(float(res["asymp_ratio"]), 0.95)
        self.assertLessEqual(float(res["asymp_ratio"]), 1.05)

    def test_positive_homogeneity_and_fs_scaling_invariance(self) -> None:
        """Dimensionless order p, GCI %, and asymptotic ratio are invariant under positive rescaling."""
        base = solve_roache_gci(3, 560.0, 1600.0, 3696.0, 68.12, 67.51, 67.3303, fs=1.25)
        scaled = solve_roache_gci(3, 560.0, 1600.0, 3696.0, 681.2, 675.1, 673.303, fs=1.25)
        self.assertAlmostEqual(float(base["p"]), float(scaled["p"]), places=10)
        self.assertAlmostEqual(float(base["gci_fine_pct"]), float(scaled["gci_fine_pct"]), places=10)
        self.assertAlmostEqual(float(base["asymp_ratio"]), float(scaled["asymp_ratio"]), places=10)
        self.assertAlmostEqual(float(scaled["f_ext21"]), 10.0 * float(base["f_ext21"]), places=9)

        fs3 = solve_roache_gci(3, 560.0, 1600.0, 3696.0, 68.12, 67.51, 67.3303, fs=3.0)
        self.assertAlmostEqual(float(fs3["gci_fine_pct"]) / float(base["gci_fine_pct"]), 3.0 / 1.25, places=12)

    def test_js_preset_and_equations_match_reference(self) -> None:
        """Verify tool-cfd-gci.js uses the exact Celik 2008 Table 1 data and fixed-point formula."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            "f3: 5.863, f2: 5.972, f1: 6.063",
            "Math.pow(n1 / n2, 1.0 / dim)",
            "Math.pow(n2 / n3, 1.0 / dim)",
            "(r21p * f1 - f2) / (r21p - 1.0)",
            "gciMedPct / Math.max(1e-12, r21p * gciFinePct)",
            "(fs * ea21Pct) / Math.max(1e-12, r21p - 1.0)",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

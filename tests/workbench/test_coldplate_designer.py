"""Reference verification suite for workbench/coldplate-designer.html (tool-coldplate-designer.js).

Independently derives rectangular-duct Shah-London Po(alpha)/Nu(alpha) limits,
1D adiabatic-tip fin efficiency limits, Gnielinski turbulent convection, First-Law
caloric and series thermal-resistance conservation, and the Tuckerman-Pease (1981)
benchmark using Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-coldplate-designer.js"


def coolant_props(name: str, tc: float) -> dict[str, float]:
    t = max(5.0, min(95.0, float(tc)))
    if name == "water":
        return {
            "rho": 1001.2 - 0.14 * t - 0.0032 * t * t,
            "cp": 4181.0 + 0.35 * (t - 25.0),
            "mu": 0.000890 * math.exp(-0.0218 * (t - 25.0)),
            "k": 0.607 + 0.0014 * (t - 25.0),
        }
    if name == "pg25":
        return {
            "rho": 1031.5 - 0.36 * t - 0.0022 * t * t,
            "cp": 3885.0 + 2.4 * (t - 25.0),
            "mu": 0.00215 * math.exp(-0.0285 * (t - 25.0)),
            "k": 0.455 + 0.0009 * (t - 25.0),
        }
    return {
        "rho": 1052.0 - 0.52 * t - 0.0018 * t * t,
        "cp": 3550.0 + 3.1 * (t - 25.0),
        "mu": 0.00545 * math.exp(-0.0360 * (t - 25.0)),
        "k": 0.362 + 0.0005 * (t - 25.0),
    }


METALS = {"cu110": 388.0, "cu101": 398.0, "si": 148.0, "al6061": 167.0}

PRESETS = {
    "gb200": dict(wch=350.0, tfin=280.0, hfin=3.2, tbase=2.0, L=110.0, W=90.0, Q=2400.0, lpm=3.6, tin=24.0, rtim=0.08, cool="pg25", mat="cu110"),
    "tuckerman": dict(wch=50.0, tfin=50.0, hfin=0.302, tbase=0.231, L=10.0, W=10.0, Q=790.0, lpm=0.516, tin=23.0, rtim=0.0, cool="water", mat="si"),
    "mi355x": dict(wch=260.0, tfin=220.0, hfin=4.0, tbase=1.8, L=120.0, W=95.0, Q=3200.0, lpm=4.8, tin=26.0, rtim=0.06, cool="pg25", mat="cu101"),
    "lowdp": dict(wch=650.0, tfin=400.0, hfin=4.5, tbase=2.5, L=140.0, W=110.0, Q=1800.0, lpm=3.2, tin=28.0, rtim=0.09, cool="pg25", mat="cu110"),
}


def shah_london_po(alpha: float) -> float:
    a = max(0.0, min(1.0, float(alpha)))
    return 96.0 * (1.0 - 1.3553 * a + 1.9467 * a**2 - 1.7012 * a**3 + 0.9564 * a**4 - 0.2537 * a**5)


def shah_london_nu3(alpha: float) -> float:
    a = max(0.0, min(1.0, float(alpha)))
    return 8.235 * (1.0 - 1.883 * a + 3.767 * a**2 - 5.814 * a**3 + 5.361 * a**4 - 2.0 * a**5)


def solve_coldplate(p: dict[str, float | str]) -> dict[str, float | int | str]:
    """First-principles rectangular-microchannel thermal & hydraulic solver."""
    w_ch = float(p["wch"]) * 1e-6
    t_fin = float(p["tfin"]) * 1e-6
    h_fin = float(p["hfin"]) * 1e-3
    t_base = float(p["tbase"]) * 1e-3
    length = float(p["L"]) * 1e-3
    width = float(p["W"]) * 1e-3
    q_w = float(p["Q"])
    v_tot = float(p["lpm"]) / 60000.0
    t_in = float(p["tin"])
    cool_name = str(p["cool"])
    k_solid = METALS[str(p["mat"])]

    pitch = w_ch + t_fin
    n_ch = max(1, int(math.floor(width / pitch)))
    dh = (2.0 * w_ch * h_fin) / (w_ch + h_fin)
    alpha = min(w_ch, h_fin) / max(w_ch, h_fin)
    area_flow = n_ch * w_ch * h_fin
    u_ch = v_tot / max(1e-12, area_flow)

    fp = coolant_props(cool_name, t_in + 4.0)
    m_dot = fp["rho"] * v_tot
    dt = q_w / max(1e-6, m_dot * fp["cp"])
    fp = coolant_props(cool_name, t_in + 0.5 * dt)
    m_dot = fp["rho"] * v_tot
    dt = q_w / max(1e-6, m_dot * fp["cp"])

    re = (fp["rho"] * u_ch * dh) / fp["mu"]
    pr = (fp["cp"] * fp["mu"]) / fp["k"]
    po = shah_london_po(alpha)

    if re < 2300.0:
        regime = "Laminar"
        f_darcy = po / max(1.0, re)
        nu = shah_london_nu3(alpha)
    else:
        regime = "Transitional" if re < 4000.0 else "Turbulent"
        f_darcy = math.pow(-1.8 * math.log10(6.9 / re), -2.0)
        f8 = f_darcy / 8.0
        nu_turb = (f8 * (re - 1000.0) * pr) / (1.0 + 12.7 * math.sqrt(f8) * (math.pow(pr, 2.0 / 3.0) - 1.0))
        if re < 4000.0:
            gamma = (re - 2300.0) / 1700.0
            nu3 = shah_london_nu3(alpha)
            nu = (1.0 - gamma) * nu3 + gamma * max(nu_turb, nu3)
        else:
            nu = max(4.0, nu_turb)

    h_conv = (nu * fp["k"]) / dh
    m_fin = math.sqrt((2.0 * h_conv) / (k_solid * t_fin))
    mh = m_fin * h_fin
    eta_fin = 1.0 if mh < 1e-4 else math.tanh(mh) / mh

    a_eff = n_ch * length * (w_ch + 2.0 * eta_fin * h_fin)
    a_base = length * width
    a_base_cm2 = a_base * 1e4

    r_conv = 1.0 / max(1e-9, h_conv * a_eff)
    r_cond = t_base / max(1e-9, k_solid * a_base)
    r_caloric = 1.0 / max(1e-9, m_dot * fp["cp"])
    r_tim = (float(p["rtim"]) * 1e-4) / max(1e-9, a_base)
    r_total = r_tim + r_cond + r_conv + r_caloric

    dp_fric = f_darcy * (length / dh) * 0.5 * fp["rho"] * u_ch * u_ch
    dp_minor = 1.35 * 0.5 * fp["rho"] * u_ch * u_ch
    dp_pa = dp_fric + dp_minor

    return {
        "n_ch": n_ch,
        "dh_um": dh * 1e6,
        "alpha": alpha,
        "re": re,
        "po": po,
        "nu": nu,
        "regime": regime,
        "eta_fin": eta_fin,
        "m_dot": m_dot,
        "cp": fp["cp"],
        "dt": dt,
        "t_out": t_in + dt,
        "r_conv": r_conv,
        "r_cond": r_cond,
        "r_caloric": r_caloric,
        "r_tim": r_tim,
        "r_total": r_total,
        "r_area_cm2": r_total * a_base_cm2,
        "t_jmax": t_in + q_w * r_total,
        "dp_fric": dp_fric,
        "dp_minor": dp_minor,
        "dp_pa": dp_pa,
        "dp_kpa": dp_pa / 1000.0,
        "p_pump_w": v_tot * dp_pa,
        "v_tot": v_tot,
    }


class ColdplateDesignerReferenceTests(unittest.TestCase):
    def test_shah_london_and_fin_efficiency_analytic_limits(self) -> None:
        """Shah-London reproduces parallel-plate and square-duct Po/Nu limits."""
        self.assertAlmostEqual(shah_london_po(0.0), 96.0, places=12)
        self.assertAlmostEqual(shah_london_nu3(0.0), 8.235, places=12)
        self.assertAlmostEqual(shah_london_po(1.0), 56.9184, places=3)
        self.assertAlmostEqual(shah_london_nu3(1.0), 3.549, places=2)

        # Short-fin limit: tanh(mH)/(mH) -> 1 - (mH)^2/3
        mh = 0.05
        self.assertAlmostEqual(math.tanh(mh) / mh, 1.0 - (mh * mh) / 3.0, places=5)
        # Tall-fin limit: tanh(mH)/(mH) -> 1/mH
        mh_tall = 20.0
        self.assertAlmostEqual(math.tanh(mh_tall) / mh_tall, 1.0 / mh_tall, places=12)

    def test_first_law_energy_and_thermal_network_invariants(self) -> None:
        """Caloric energy balance, series resistance identity, and pumping work close exactly."""
        max_caloric_rel = 0.0
        max_r_rel = 0.0
        for name, p in PRESETS.items():
            res = solve_coldplate(p)
            q_cal = float(res["m_dot"]) * float(res["cp"]) * float(res["dt"])
            cal_rel = abs(q_cal - float(p["Q"])) / float(p["Q"])
            max_caloric_rel = max(max_caloric_rel, cal_rel)
            self.assertLess(cal_rel, 1e-12, msg=name)

            r_sum = float(res["r_tim"]) + float(res["r_cond"]) + float(res["r_conv"]) + float(res["r_caloric"])
            self.assertAlmostEqual(r_sum, float(res["r_total"]), places=14)
            r_from_tj = (float(res["t_jmax"]) - float(p["tin"])) / float(p["Q"])
            r_rel = abs(r_from_tj - float(res["r_total"])) / float(res["r_total"])
            max_r_rel = max(max_r_rel, r_rel)
            self.assertLess(r_rel, 1e-13, msg=name)

            p_work = float(res["v_tot"]) * (float(res["dp_fric"]) + float(res["dp_minor"]))
            self.assertAlmostEqual(p_work, float(res["p_pump_w"]), places=12)
        print(
            f"coldplate-designer closure: max caloric rel={max_caloric_rel:.3e}, "
            f"max R_th rel={max_r_rel:.3e} (tol < 1e-12)"
        )

    def test_tuckerman_pease_1981_silicon_water_benchmark(self) -> None:
        """Tuckerman-Pease (1981) 1 cm^2 Si-water preset matches ~0.090 C*cm^2/W benchmark."""
        res = solve_coldplate(PRESETS["tuckerman"])
        self.assertEqual(res["n_ch"], 100)
        self.assertEqual(res["regime"], "Laminar")
        self.assertLess(float(res["re"]), 2300.0)
        # Published Tuckerman-Pease (1981) measured R_th = 0.090 C*cm^2/W
        rel_err = abs(float(res["r_area_cm2"]) - 0.090) / 0.090
        self.assertLess(rel_err, 0.05)
        print(
            f"coldplate-designer Tuckerman-Pease: R_area={float(res['r_area_cm2']):.4f} C*cm^2/W "
            f"(vs 0.090 measured, rel err={rel_err * 100:.2f}%)"
        )

    def test_turbulent_gnielinski_regime_and_length_scaling(self) -> None:
        """High-flow case enters turbulent Gnielinski correlation and dP_fric scales with L."""
        p_turb = dict(PRESETS["gb200"])
        p_turb.update({"cool": "water", "wch": 800.0, "tfin": 400.0, "W": 40.0, "lpm": 25.0})
        res1 = solve_coldplate(p_turb)
        self.assertEqual(res1["regime"], "Turbulent")
        self.assertGreater(float(res1["re"]), 4000.0)

        # Doubling channel length doubles Darcy friction drop identically (fixed fluid state)
        p_long = dict(p_turb)
        p_long["L"] = 2.0 * float(p_turb["L"])
        res2 = solve_coldplate(p_long)
        self.assertAlmostEqual(float(res2["dp_fric"]) / float(res1["dp_fric"]), 2.0, places=3)

    def test_js_matches_reference_constants_and_correlations(self) -> None:
        """Verify tool-coldplate-designer.js contains identical polynomials and constants."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            "1.3553 * a + 1.9467 * a * a",
            "8.235 * (1 - 1.883 * a + 3.767 * a * a",
            "Math.pow(-1.8 * Math.log10(6.9 / Re), -2)",
            "1 + 12.7 * Math.sqrt(f8) * (Math.pow(Pr, 2 / 3) - 1)",
            "Math.tanh(mH) / mH",
            "const dpMinor = 1.35 * 0.5 * fp.rho * uCh * uCh;",
            "tuckerman: { wch: 50, tfin: 50, hfin: 0.302, tbase: 0.231, L: 10, W: 10, Q: 790, lpm: 0.516",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

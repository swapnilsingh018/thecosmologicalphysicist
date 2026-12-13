"""Reference verification suite for workbench/cdu-hx-ntu.html (tool-cdu-hx-ntu.js).

Independently derives the counter-flow Kays-London effectiveness-NTU equations,
AISI 316L plate-wall thermal resistance network, LMTD identity, 1D counter-flow
axial boundary-value ODE profiles, and fouling monotonicity using Python stdlib.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-cdu-hx-ntu.js"

FLUIDS = {
    "pg25": {
        "rho": lambda t: 1025.0 - 0.45 * (t - 20.0),
        "cp": lambda t: 3920.0 + 2.4 * (t - 20.0),
    },
    "water": {
        "rho": lambda t: 1000.0 - 0.32 * (t - 20.0),
        "cp": lambda t: 4182.0 + 0.5 * (t - 20.0),
    },
    "pg35": {
        "rho": lambda t: 1034.0 - 0.52 * (t - 20.0),
        "cp": lambda t: 3760.0 + 2.9 * (t - 20.0),
    },
}

PRESETS = {
    "cdu_1350": {
        "fluid_h": "pg25", "fluid_c": "water", "th_in": 42.0, "tc_in": 25.0,
        "vh_lpm": 1800.0, "vc_lpm": 2100.0, "area": 48.0, "hh": 10500.0, "hc": 13500.0,
        "tp_mm": 0.40, "rf_e4": 0.50, "t_limit": 32.0,
    },
    "cdu_2000_clean": {
        "fluid_h": "pg25", "fluid_c": "water", "th_in": 45.0, "tc_in": 26.0,
        "vh_lpm": 2550.0, "vc_lpm": 3000.0, "area": 72.0, "hh": 11200.0, "hc": 14200.0,
        "tp_mm": 0.40, "rf_e4": 0.20, "t_limit": 33.0,
    },
    "cdu_biofouled": {
        "fluid_h": "pg25", "fluid_c": "water", "th_in": 43.0, "tc_in": 27.0,
        "vh_lpm": 1750.0, "vc_lpm": 2000.0, "area": 46.0, "hh": 10000.0, "hc": 12800.0,
        "tp_mm": 0.45, "rf_e4": 1.85, "t_limit": 32.0,
    },
    "cdu_water_tight": {
        "fluid_h": "water", "fluid_c": "water", "th_in": 40.0, "tc_in": 28.0,
        "vh_lpm": 1600.0, "vc_lpm": 1850.0, "area": 64.0, "hh": 14000.0, "hc": 14500.0,
        "tp_mm": 0.35, "rf_e4": 0.35, "t_limit": 31.5,
    },
}


def solve_counterflow_hx(p: dict[str, float | str], rf_override: float | None = None) -> dict[str, object]:
    """First-principles counter-flow heat exchanger solver via effectiveness-NTU and axial ODE."""
    fl_h = FLUIDS[str(p["fluid_h"])]
    fl_c = FLUIDS[str(p["fluid_c"])]
    th_in = float(p["th_in"])
    tc_in = float(p["tc_in"])
    t_mean_h = th_in - 0.25 * (th_in - tc_in)
    t_mean_c = tc_in + 0.25 * (th_in - tc_in)

    c_h = fl_h["rho"](t_mean_h) * (float(p["vh_lpm"]) / 60000.0) * fl_h["cp"](t_mean_h)
    c_c = fl_c["rho"](t_mean_c) * (float(p["vc_lpm"]) / 60000.0) * fl_c["cp"](t_mean_c)
    c_min = min(c_h, c_c)
    c_max = max(c_h, c_c)
    c_r = c_min / c_max

    k_wall = 16.2  # AISI 316L stainless steel [W/(m K)]
    r_clean = 1.0 / float(p["hh"]) + (float(p["tp_mm"]) * 1e-3) / k_wall + 1.0 / float(p["hc"])
    rf = rf_override if rf_override is not None else float(p["rf_e4"]) * 1e-4
    u_clean = 1.0 / r_clean
    u_foul = 1.0 / (r_clean + rf)

    area = float(p["area"])
    ntu = (u_foul * area) / c_min
    if abs(1.0 - c_r) < 1e-7:
        eps = ntu / (1.0 + ntu)
    else:
        ex = math.exp(-ntu * (1.0 - c_r))
        eps = (1.0 - ex) / (1.0 - c_r * ex)

    q_w = eps * c_min * (th_in - tc_in)
    th_out = th_in - q_w / c_h
    tc_out = tc_in + q_w / c_c

    dt1 = th_in - tc_out
    dt2 = th_out - tc_in
    lmtd = dt1 if abs(dt1 - dt2) < 1e-7 else (dt1 - dt2) / math.log(dt1 / dt2)
    q_lmtd = u_foul * area * lmtd
    lmtd_rel_err = abs(q_w - q_lmtd) / max(1e-9, q_w)

    # Solve 1D counter-flow BVP: dTh/dxi = -(UA/Ch)*(Th-Tc), dTc/dxi = -(UA/Cc)*(Th-Tc)
    a = u_foul * area * (1.0 / c_h - 1.0 / c_c)
    profile: list[tuple[float, float, float]] = []
    for i in range(41):
        xi = i / 40.0
        if abs(a) < 1e-7:
            th_x = th_in - (q_w / c_h) * xi
            tc_x = tc_out - (q_w / c_c) * xi
        else:
            dt_x = dt1 * math.exp(-a * xi)
            th_x = th_in - ((1.0 / c_h) / (1.0 / c_h - 1.0 / c_c)) * (dt1 - dt_x)
            tc_x = th_x - dt_x
        profile.append((xi, th_x, tc_x))

    return {
        "c_h": c_h,
        "c_c": c_c,
        "c_min": c_min,
        "c_r": c_r,
        "u_clean": u_clean,
        "u_foul": u_foul,
        "ntu": ntu,
        "eps": eps,
        "q_w": q_w,
        "q_kw": q_w / 1e3,
        "th_out": th_out,
        "tc_out": tc_out,
        "lmtd": lmtd,
        "lmtd_rel_err": lmtd_rel_err,
        "profile": profile,
    }


class CduHxNtuReferenceTests(unittest.TestCase):
    def test_balanced_and_boiler_analytic_limits(self) -> None:
        """Counter-flow eps matches Cr->1 linear limit and Cr->0 exponential limit."""
        # Balanced limit: Ch == Cc identically
        p_bal = {
            "fluid_h": "water", "fluid_c": "water", "th_in": 45.0, "tc_in": 25.0,
            "vh_lpm": 1800.0, "vc_lpm": 1800.0, "area": 50.0, "hh": 12000.0, "hc": 12000.0,
            "tp_mm": 0.40, "rf_e4": 0.0, "t_limit": 33.0,
        }
        # Adjust vc_lpm slightly so Ch == Cc despite mean-temperature fluid property offset
        fl = FLUIDS["water"]
        t_mh = 45.0 - 0.25 * 20.0
        t_mc = 25.0 + 0.25 * 20.0
        p_bal["vc_lpm"] = 1800.0 * (fl["rho"](t_mh) * fl["cp"](t_mh)) / (fl["rho"](t_mc) * fl["cp"](t_mc))
        res_bal = solve_counterflow_hx(p_bal)
        ntu = float(res_bal["ntu"])
        expected_eps_bal = ntu / (1.0 + ntu)
        bal_err = abs(float(res_bal["eps"]) - expected_eps_bal)
        self.assertLess(bal_err, 1e-13)

        # In balanced counter-flow, Th(xi) - Tc(xi) stays constant along plate length
        dts = [th - tc for _, th, tc in res_bal["profile"]]  # type: ignore[misc]
        self.assertLess(max(dts) - min(dts), 1e-11)

        # Cr -> 0 limit (high facility capacitance rate): eps -> 1 - exp(-NTU)
        p_zero = dict(PRESETS["cdu_1350"])
        p_zero["vc_lpm"] = 1.0e8
        res_zero = solve_counterflow_hx(p_zero)
        expected_eps_zero = 1.0 - math.exp(-float(res_zero["ntu"]))
        self.assertLess(abs(float(res_zero["eps"]) - expected_eps_zero), 1e-4)
        print(f"cdu-hx-ntu Cr=1 limit |eps - NTU/(1+NTU)| = {bal_err:.3e} (tol < 1e-13)")

    def test_first_law_lmtd_identity_closure(self) -> None:
        """Q_eps and Q_lmtd close identically and hot/cold stream enthalpies balance."""
        max_rel_err = 0.0
        for name, p in PRESETS.items():
            res = solve_counterflow_hx(p)
            rel_err = float(res["lmtd_rel_err"])
            max_rel_err = max(max_rel_err, rel_err)
            self.assertLess(rel_err, 1e-13, msg=f"{name}: LMTD closure err={rel_err}")

            q_hot = float(res["c_h"]) * (float(p["th_in"]) - float(res["th_out"]))
            q_cold = float(res["c_c"]) * (float(res["tc_out"]) - float(p["tc_in"]))
            self.assertLess(abs(q_hot - float(res["q_w"])) / float(res["q_w"]), 1e-13)
            self.assertLess(abs(q_cold - float(res["q_w"])) / float(res["q_w"]), 1e-13)
        print(f"cdu-hx-ntu max LMTD/First-Law closure rel err = {max_rel_err:.3e} (tol < 1e-13)")

    def test_axial_energy_invariant_and_boundary_values(self) -> None:
        """1D counter-flow enthalpy flux invariant Ch*Th(xi) - Cc*Tc(xi) holds at all stations."""
        max_inv_err = 0.0
        for name, p in PRESETS.items():
            res = solve_counterflow_hx(p)
            c_h = float(res["c_h"])
            c_c = float(res["c_c"])
            prof = res["profile"]  # type: ignore[assignment]
            self.assertAlmostEqual(prof[0][1], float(p["th_in"]), places=12, msg=name)
            self.assertAlmostEqual(prof[0][2], float(res["tc_out"]), places=12, msg=name)
            self.assertAlmostEqual(prof[-1][1], float(res["th_out"]), places=11, msg=name)
            self.assertAlmostEqual(prof[-1][2], float(p["tc_in"]), places=11, msg=name)

            flux0 = c_h * prof[0][1] - c_c * prof[0][2]
            for _, th_x, tc_x in prof:
                err = abs((c_h * th_x - c_c * tc_x) - flux0) / abs(float(res["q_w"]))
                max_inv_err = max(max_inv_err, err)
                self.assertLess(err, 1e-12, msg=name)
        print(f"cdu-hx-ntu axial enthalpy-flux invariant max rel err = {max_inv_err:.3e} (tol < 1e-12)")

    def test_fouling_monotonic_degradation_and_presets(self) -> None:
        """Increasing Rf strictly decreases duty Q and raises secondary supply Th,out."""
        p = PRESETS["cdu_1350"]
        prev_q = math.inf
        prev_th_out = -math.inf
        for rf_e4 in (0.0, 0.5, 1.0, 2.0, 3.0):
            res = solve_counterflow_hx(p, rf_override=rf_e4 * 1e-4)
            self.assertLess(float(res["q_kw"]), prev_q)
            self.assertGreater(float(res["th_out"]), prev_th_out)
            prev_q = float(res["q_kw"])
            prev_th_out = float(res["th_out"])

        # Healthy vs biofouled approach check against preset t_limit
        clean_ok = solve_counterflow_hx(PRESETS["cdu_1350"])
        fouled_bad = solve_counterflow_hx(PRESETS["cdu_biofouled"])
        self.assertLessEqual(float(clean_ok["th_out"]), float(PRESETS["cdu_1350"]["t_limit"]))
        self.assertGreater(float(fouled_bad["th_out"]), float(PRESETS["cdu_biofouled"]["t_limit"]))

    def test_js_matches_reference_constants_and_schema(self) -> None:
        """Verify tool-cdu-hx-ntu.js contains exact AISI 316L wall conductivity and formulas."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            '"periastra.workbench.cdu_hx_ntu.v1"',
            "var kWall = 16.2;",
            "(1.0 - ex) / (1.0 - Cr * ex)",
            "ntu / (1.0 + ntu)",
            "(dT1 - dT2) / Math.log(dT1 / dT2)",
            "1025.0 - 0.45 * (T - 20.0)",
            "4182.0 + 0.5 * (T - 20.0)",
            "window.crypto.subtle",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

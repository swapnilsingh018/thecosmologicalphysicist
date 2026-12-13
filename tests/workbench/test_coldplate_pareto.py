"""Reference verification suite for workbench/coldplate-pareto.html (tool-coldplate-pareto.js).

Independently derives coolant thermophysical correlations, Shah-London/Gnielinski
heat transfer, Sieder-Tate wall-viscosity pressure drop, 288-candidate feasibility
filtering, non-dominated Pareto extraction, and normalized knee selection using
Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-coldplate-pareto.js"


def coolant_props(fluid: str, tc: float) -> dict[str, float]:
    t = max(0.0, min(130.0, float(tc)))
    if fluid == "water":
        rho = 1000.5 - 0.062 * t - 0.0036 * t * t
        cp = 4182.0 + 0.15 * (t - 25.0)
        mu = 2.414e-5 * math.pow(10.0, 247.8 / (t + 273.15 - 140.0))
        k = 0.569 + 0.00188 * t - 7.4e-6 * t * t
        return {"rho": rho, "cp": cp, "mu": mu, "k": k, "pr": (mu * cp) / k}
    rho = 1031.5 - 0.36 * t - 0.0022 * t * t
    cp = 3885.0 + 2.4 * (t - 25.0)
    mu = 2.15e-3 * math.exp(-0.0295 * (t - 20.0))
    k = 0.455 + 0.00085 * t
    return {"rho": rho, "cp": cp, "mu": mu, "k": k, "pr": (mu * cp) / k}


def js_round(x: float) -> int:
    return int(math.floor(x + 0.5))


def eval_candidate(
    w_um: float,
    tw_um: float,
    h_mm: float,
    flow_lpm: float,
    cfg: dict[str, float | str],
) -> dict[str, float | int]:
    """First-principles coupled thermal-hydraulic microchannel candidate evaluator."""
    w = w_um * 1e-6
    tw = tw_um * 1e-6
    h = h_mm * 1e-3
    length = float(cfg["lenMm"]) * 1e-3
    width = float(cfg["widMm"]) * 1e-3
    t_base = 1.8e-3
    n = max(1, js_round(width / (w + tw)))
    area = width * length
    q_tot = float(cfg["qFlux"]) * 1e4 * area
    flow = flow_lpm / 60000.0
    area_ch = w * h
    dh = (4.0 * area_ch) / (2.0 * (w + h))
    alpha = min(w, h) / max(w, h)

    fluid = str(cfg["fluid"])
    t_in = float(cfg["tIn"])
    k_solid = float(cfg["kSolid"])

    pr_in = coolant_props(fluid, t_in)
    m_dot = pr_in["rho"] * flow
    t_out = t_in + q_tot / (m_dot * pr_in["cp"])
    t_bulk = 0.5 * (t_in + t_out)
    t_wall = t_bulk + 10.0

    re = nu = eta_f = r_th_cm2 = dp_kpa = p_pump_w = t_max = r_tot = dp_pa = 0.0
    pb: dict[str, float] = {}
    for _ in range(4):
        pb = coolant_props(fluid, t_bulk)
        pw = coolant_props(fluid, t_wall)
        m_dot = pb["rho"] * flow
        t_out = t_in + q_tot / (m_dot * pb["cp"])
        t_bulk = 0.5 * (t_in + t_out)
        u_ch = flow / (n * area_ch)
        re = (pb["rho"] * u_ch * dh) / pb["mu"]
        nu_fd4 = 8.235 * (
            1.0
            - 2.0421 * alpha
            + 3.0853 * alpha**2
            - 2.4765 * alpha**3
            + 1.0578 * alpha**4
            - 0.1861 * alpha**5
        )
        nu_lam = math.pow(
            math.pow(nu_fd4 * (0.75 + 0.15 * alpha), 3.0)
            + math.pow(1.45 * math.pow((dh / length) * re * pb["pr"], 1.0 / 3.0), 3.0),
            1.0 / 3.0,
        )
        if re <= 2300.0:
            nu = nu_lam
        else:
            f_d = math.pow(0.79 * math.log(max(re, 2301.0)) - 1.64, -2.0)
            nu_t = ((f_d / 8.0) * (re - 1000.0) * pb["pr"]) / (
                1.0 + 12.7 * math.sqrt(f_d / 8.0) * (math.pow(pb["pr"], 2.0 / 3.0) - 1.0)
            )
            nu = (
                (1.0 - (re - 2300.0) / 900.0) * nu_lam + ((re - 2300.0) / 900.0) * nu_t
                if re < 3200.0
                else nu_t
            )
        h_conv = (nu * pb["k"]) / dh
        mh = max(1e-6, math.sqrt((2.0 * h_conv) / (k_solid * tw)) * h)
        eta_f = math.tanh(mh) / mh
        r_conv = 1.0 / (h_conv * n * length * (w + 2.0 * eta_f * h))
        r_tot = t_base / (k_solid * area) + r_conv + 1.0 / (m_dot * pb["cp"])
        r_th_cm2 = r_tot * area * 1e4
        t_max = t_in + q_tot * r_tot
        t_wall = t_bulk + q_tot * r_conv

        f_re = 96.0 * (
            1.0
            - 1.3553 * alpha
            + 1.9467 * alpha**2
            - 1.7012 * alpha**3
            + 0.9564 * alpha**4
            - 0.2537 * alpha**5
        )
        if re <= 2300.0:
            f_app = (
                (f_re + (0.6796 + 1.2197 * alpha) / max(length / (dh * max(re, 1.0)), 1e-4))
                / max(re, 1.0)
            ) * math.pow(pw["mu"] / pb["mu"], 0.25)
        else:
            f_app = math.pow(0.79 * math.log(re) - 1.64, -2.0) * math.pow(pw["mu"] / pb["mu"], 0.14)
        dp_pa = (f_app * (length / dh) + 0.85) * 0.5 * pb["rho"] * u_ch * u_ch
        dp_kpa = dp_pa / 1000.0
        p_pump_w = dp_pa * flow

    return {
        "wUm": w_um,
        "twUm": tw_um,
        "hMm": h_mm,
        "flowLpm": flow_lpm,
        "nCh": n,
        "re": re,
        "nu": nu,
        "etaF": eta_f,
        "rTh": r_th_cm2,
        "rTot": r_tot,
        "dpPa": dp_pa,
        "dpKpa": dp_kpa,
        "pPump": p_pump_w,
        "tMax": t_max,
        "tOut": t_out,
        "mDot": m_dot,
        "cp": pb["cp"],
        "flow": flow,
        "qTot": q_tot,
        "area": area,
    }


def extract_pareto(feasible: list[dict[str, float | int]]) -> list[dict[str, float | int]]:
    front: list[dict[str, float | int]] = []
    for i, a in enumerate(feasible):
        dominated = False
        for j, b in enumerate(feasible):
            if i == j:
                continue
            if (
                float(b["rTh"]) <= float(a["rTh"])
                and float(b["pPump"]) <= float(a["pPump"])
                and (float(b["rTh"]) < float(a["rTh"]) or float(b["pPump"]) < float(a["pPump"]))
            ):
                dominated = True
                break
        if not dominated:
            front.append(a)
    front.sort(key=lambda pt: float(pt["pPump"]))
    return front


def pick_knee(front: list[dict[str, float | int]]) -> dict[str, float | int] | None:
    if not front:
        return None
    min_p = float(front[0]["pPump"])
    max_p = float(front[-1]["pPump"])
    min_r = float(front[-1]["rTh"])
    max_r = float(front[0]["rTh"])
    best = front[0]
    best_dist = math.inf
    for pt in front:
        np_val = (float(pt["pPump"]) - min_p) / max(1e-6, max_p - min_p)
        nr_val = (float(pt["rTh"]) - min_r) / max(1e-6, max_r - min_r)
        d = math.hypot(np_val, nr_val)
        if d < best_dist:
            best_dist = d
            best = pt
    return best


class ColdplateParetoReferenceTests(unittest.TestCase):
    def test_vtf_water_viscosity_and_shah_london_h1_limits(self) -> None:
        """Water viscosity at 20 C matches ~1.005 mPa*s and Nu_fd4 reproduces square-duct 3.608."""
        w20 = coolant_props("water", 20.0)
        w80 = coolant_props("water", 80.0)
        self.assertAlmostEqual(w20["mu"], 0.001005, places=4)
        self.assertGreater(w20["mu"], w80["mu"])

        nu_fd4_0 = 8.235
        nu_fd4_1 = 8.235 * (1.0 - 2.0421 + 3.0853 - 2.4765 + 1.0578 - 0.1861)
        self.assertAlmostEqual(nu_fd4_0, 8.235, places=12)
        self.assertLess(abs(nu_fd4_1 - 3.608) / 3.608, 1e-3)

    def test_288_sweep_conservation_and_pareto_invariants(self) -> None:
        """Across all 288 geometries energy/hydraulic work close and front is strictly non-dominated."""
        cfg = {"qFlux": 95.0, "tIn": 24.0, "dpMax": 120.0, "fluid": "pg25", "kSolid": 390.0, "lenMm": 55.0, "widMm": 55.0}
        widths = [110, 160, 220, 290, 380, 480]
        walls = [100, 160, 240, 340]
        heights = [1.0, 2.0, 3.2]
        flows = [1.2, 2.2, 3.6, 4.8]

        all_pts = [
            eval_candidate(w, tw, h, fl, cfg)
            for w in widths
            for tw in walls
            for h in heights
            for fl in flows
        ]
        self.assertEqual(len(all_pts), 288)

        max_cal_rel = 0.0
        max_pump_rel = 0.0
        for pt in all_pts:
            q_cal = float(pt["mDot"]) * float(pt["cp"]) * (float(pt["tOut"]) - 24.0)
            cal_rel = abs(q_cal - float(pt["qTot"])) / float(pt["qTot"])
            max_cal_rel = max(max_cal_rel, cal_rel)
            self.assertLess(cal_rel, 1e-12)

            p_work = float(pt["dpPa"]) * float(pt["flow"])
            pump_rel = abs(p_work - float(pt["pPump"])) / max(1e-12, float(pt["pPump"]))
            max_pump_rel = max(max_pump_rel, pump_rel)
            self.assertLess(pump_rel, 1e-13)

            t_check = 24.0 + float(pt["qTot"]) * float(pt["rTot"])
            self.assertAlmostEqual(t_check, float(pt["tMax"]), places=12)

        feasible = [pt for pt in all_pts if float(pt["dpKpa"]) <= 120.0 and float(pt["tMax"]) <= 85.0]
        self.assertGreater(len(feasible), 20)
        front = extract_pareto(feasible)
        self.assertGreater(len(front), 3)

        # Strictly non-dominated & monotonically decreasing R_th vs increasing P_pump
        front_ids = {id(pt) for pt in front}
        for i in range(len(front) - 1):
            self.assertLessEqual(float(front[i]["pPump"]), float(front[i + 1]["pPump"]))
            self.assertGreaterEqual(float(front[i]["rTh"]), float(front[i + 1]["rTh"]))

        for dom_cand in feasible:
            if id(dom_cand) in front_ids:
                continue
            has_dominator = any(
                float(f["rTh"]) <= float(dom_cand["rTh"])
                and float(f["pPump"]) <= float(dom_cand["pPump"])
                and (float(f["rTh"]) < float(dom_cand["rTh"]) or float(f["pPump"]) < float(dom_cand["pPump"]))
                for f in front
            )
            self.assertTrue(has_dominator)

        knee = pick_knee(front)
        self.assertIsNotNone(knee)
        assert knee is not None
        self.assertLessEqual(float(knee["dpKpa"]), 120.0)
        self.assertLessEqual(float(knee["tMax"]), 85.0)
        print(
            f"coldplate-pareto 288 sweep: feasible={len(feasible)}/288, front={len(front)}, "
            f"max caloric rel={max_cal_rel:.3e}, knee=(Rth={float(knee['rTh']):.4f}, P={float(knee['pPump']):.2f}W)"
        )

    def test_infeasible_thermal_constraint_yields_empty_front(self) -> None:
        """Raising inlet above T_max=85 C limit yields zero feasible designs cleanly."""
        cfg = {"qFlux": 95.0, "tIn": 86.0, "dpMax": 120.0, "fluid": "pg25", "kSolid": 390.0, "lenMm": 55.0, "widMm": 55.0}
        feasible = []
        for w in (110, 290, 480):
            for fl in (1.2, 4.8):
                pt = eval_candidate(w, 160, 2.0, fl, cfg)
                if float(pt["dpKpa"]) <= 120.0 and float(pt["tMax"]) <= 85.0:
                    feasible.append(pt)
        self.assertEqual(feasible, [])
        self.assertEqual(extract_pareto(feasible), [])
        self.assertIsNone(pick_knee([]))

    def test_js_matches_reference_correlations_and_empty_handler(self) -> None:
        """Verify tool-coldplate-pareto.js correlations, 288 grid, and null selection handler."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            "2.414e-5 * Math.pow(10.0, 247.8 / (t + 273.15 - 140.0))",
            "8.235 * (1 - 2.0421 * alpha + 3.0853 * alpha * alpha",
            "Math.pow(pw.mu / pb.mu, 0.25)",
            "Math.pow(pw.mu / pb.mu, 0.14)",
            "var widths = [110, 160, 220, 290, 380, 480];",
            "var walls = [100, 160, 240, 340];",
            "None (no feasible design under constraints)",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

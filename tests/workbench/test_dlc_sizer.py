"""Reference verification suite for workbench/dlc-sizer.html (tool-dlc-sizer.js).

Independently derives the First-Law CDU flow rate, N+1 redundancy capacity,
hydraulic pump power, Alduchov-Eskridge saturation floor, 180 s pump-trip
thermal transient, and annual 8640-hour pPUE/free-cooling integration using
Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-dlc-sizer.js"

PRESETS = {
    "gb200": dict(racks=32, kw=120.0, liq=87.0, tsup=25.0, dt=10.0, tariff=0.11, roomt=24.0, rh=55.0, cool="pg25", clim="ashburn"),
    "gb300": dict(racks=32, kw=140.0, liq=90.0, tsup=26.0, dt=11.0, tariff=0.11, roomt=24.0, rh=55.0, cool="pg25", clim="ashburn"),
    "mi355x": dict(racks=32, kw=125.0, liq=88.0, tsup=25.0, dt=10.0, tariff=0.11, roomt=24.0, rh=55.0, cool="pg25", clim="milan"),
    "h200": dict(racks=48, kw=70.0, liq=80.0, tsup=24.0, dt=9.0, tariff=0.10, roomt=23.0, rh=50.0, cool="water", clim="dublin"),
}

CLIMATES = {
    "ashburn": (14.8, 12.2),
    "dublin": (9.8, 6.4),
    "milan": (14.5, 11.5),
    "dallas": (20.6, 11.8),
}


def dew_point_c(tc: float, rh_pct: float) -> float:
    rh = max(5.0, min(100.0, float(rh_pct)))
    a, b = 17.625, 243.04
    g = math.log(rh / 100.0) + (a * tc) / (b + tc)
    return (b * g) / (a - g)


def solve_dlc(p: dict[str, float | int | str]) -> dict[str, float | int | bool]:
    cool = str(p["cool"])
    rho = 996.0 if cool == "water" else (1029.0 if cool == "pg30" else 1022.0)
    cp = 4182.0 if cool == "water" else (3810.0 if cool == "pg30" else 3885.0)
    mu_fac = 0.62 if cool == "water" else (1.18 if cool == "pg30" else 1.0)

    racks = int(p["racks"])
    kw = float(p["kw"])
    liq = float(p["liq"])
    tsup = float(p["tsup"])
    dt = float(p["dt"])
    tariff = float(p["tariff"])
    roomt = float(p["roomt"])
    rh = float(p["rh"])

    total_it_kw = racks * kw
    q_liq_rack_kw = kw * (liq / 100.0)
    total_liq_kw = q_liq_rack_kw * racks

    m_dot_rack = (q_liq_rack_kw * 1000.0) / (cp * dt)
    flow_rack_lpm = (m_dot_rack / rho) * 60000.0
    total_flow_lpm = flow_rack_lpm * racks

    cdu_n = max(1, math.ceil(total_liq_kw / 1350.0))
    cdu_total = cdu_n + 1

    dp_kpa = 128.0 * mu_fac * math.pow(flow_rack_lpm / 145.0, 1.75) + 18.0
    pump_kw = ((dp_kpa * 1000.0) * (total_flow_lpm / 60000.0)) / (1000.0 * 0.72)

    t_dew = dew_point_c(roomt, rh)
    t_dew_floor = t_dew + 2.0
    dew_safe = tsup >= t_dew_floor - 1e-6

    ua_clean = 7.4 * (kw / 120.0)
    t_j0 = tsup + 0.5 * dt + q_liq_rack_kw / ua_clean + q_liq_rack_kw * 0.165
    t_j = t_j0
    peak_tj = t_j0
    dt_s = 3.0
    for s in range(0, 181, 3):
        flow_frac = (
            max(0.25, 1.0 - 0.75 * (s / 45.0))
            if s < 45
            else min(0.85, 0.25 + 0.60 * ((s - 45.0) / 90.0))
        )
        t_bulk_dyn = tsup + 0.5 * (dt / max(0.28, flow_frac))
        ua_dyn = ua_clean * math.pow(flow_frac, 0.45)
        t_j_target = t_bulk_dyn + q_liq_rack_kw / ua_dyn + q_liq_rack_kw * 0.165
        t_j += ((t_j_target - t_j) / 42.0) * dt_s
        if t_j > peak_tj:
            peak_tj = t_j

    mean_t, amp_t = CLIMATES[str(p["clim"])]
    free_hrs = 0.0
    cool_kwh_yr = 0.0
    for m in range(12):
        for d in range(m * 30, (m + 1) * 30):
            for hr in range(0, 24, 3):
                t_amb = mean_t + amp_t * math.sin((2.0 * math.pi * (d - 110)) / 365.0) + 5.2 * math.sin((2.0 * math.pi * (hr - 9)) / 24.0)
                is_free = t_amb <= (tsup - 5.5)
                if is_free:
                    free_hrs += 3.0
                cop = 20.0 if is_free else max(3.2, 6.2 - 0.11 * max(0.0, t_amb - 22.0))
                p_air_kw = total_it_kw * (1.0 - liq / 100.0) / 3.8
                p_liq_chil_kw = total_liq_kw * 0.022 if is_free else total_liq_kw / cop
                cool_kwh_yr += (p_liq_chil_kw + p_air_kw + pump_kw) * 3.0

    free_pct = (free_hrs / 8640.0) * 100.0
    ppue = 1.0 + cool_kwh_yr / (total_it_kw * 8640.0)
    opex_usd = cool_kwh_yr * tariff
    return {
        "rho": rho,
        "cp": cp,
        "total_it_mw": total_it_kw / 1000.0,
        "total_liq_kw": total_liq_kw,
        "total_flow_lpm": total_flow_lpm,
        "cdu_n": cdu_n,
        "cdu_total_n1": cdu_total,
        "dp_kpa": dp_kpa,
        "pump_kw": pump_kw,
        "dew_floor_c": t_dew_floor,
        "dew_safe": dew_safe,
        "t_j0": t_j0,
        "peak_n1_tj_c": peak_tj,
        "n1_margin_c": 85.0 - peak_tj,
        "free_cool_pct": free_pct,
        "ppue": ppue,
        "cool_kwh_yr": cool_kwh_yr,
        "annual_opex_usd": opex_usd,
    }


class DlcSizerReferenceTests(unittest.TestCase):
    def test_first_law_cdu_flow_pump_power_and_n1_redundancy(self) -> None:
        """Total CDU enthalpy rate balances total liquid IT load and survives single-CDU loss."""
        max_fl_rel = 0.0
        for name, p in PRESETS.items():
            res = solve_dlc(p)
            m_dot_tot = float(res["rho"]) * (float(res["total_flow_lpm"]) / 60000.0)
            q_cal_kw = (m_dot_tot * float(res["cp"]) * float(p["dt"])) / 1000.0
            rel_err = abs(q_cal_kw - float(res["total_liq_kw"])) / float(res["total_liq_kw"])
            max_fl_rel = max(max_fl_rel, rel_err)
            self.assertLess(rel_err, 1e-13, msg=name)

            # Hydraulic work rate conservation (efficiency 0.72)
            p_hyd_kw = (float(res["dp_kpa"]) * 1000.0) * (float(res["total_flow_lpm"]) / 60000.0) / 1000.0
            self.assertAlmostEqual(float(res["pump_kw"]) * 0.72, p_hyd_kw, places=12)

            # N+1 survivability after losing 1 CDU unit
            survivable_cap_kw = (int(res["cdu_total_n1"]) - 1) * 1350.0
            self.assertGreaterEqual(survivable_cap_kw, float(res["total_liq_kw"]))
            self.assertGreater(float(res["ppue"]), 1.0)
            self.assertGreaterEqual(float(res["peak_n1_tj_c"]), float(res["t_j0"]))
        print(f"dlc-sizer First-Law max rel err = {max_fl_rel:.3e} (tol < 1e-13)")

    def test_dew_saturation_and_100pct_free_cooling_analytic_limits(self) -> None:
        """At 100% RH dew floor equals T_room + 2 C; high T_sup yields 100% free cooling."""
        self.assertAlmostEqual(dew_point_c(24.0, 100.0), 24.0, places=12)

        p_free = dict(PRESETS["gb200"])
        p_free["tsup"] = 45.0  # > max Dublin/Ashburn ambient + 5.5 C approach
        res = solve_dlc(p_free)
        self.assertAlmostEqual(float(res["free_cool_pct"]), 100.0, places=12)
        self.assertTrue(bool(res["dew_safe"]))

    def test_gb200_reference_values_and_opex_scaling(self) -> None:
        """Verify GB200 pod baseline sizing numbers and linear tariff OPEX invariant."""
        res1 = solve_dlc(PRESETS["gb200"])
        self.assertAlmostEqual(float(res1["total_it_mw"]), 3.84, places=12)
        self.assertEqual(res1["cdu_n"], 3)
        self.assertEqual(res1["cdu_total_n1"], 4)
        self.assertTrue(bool(res1["dew_safe"]))
        self.assertGreater(float(res1["n1_margin_c"]), 3.0)

        p2 = dict(PRESETS["gb200"])
        p2["tariff"] = 0.22
        res2 = solve_dlc(p2)
        self.assertAlmostEqual(float(res2["annual_opex_usd"]) / float(res1["annual_opex_usd"]), 2.0, places=12)
        print(
            f"dlc-sizer GB200 (3.84 MW): flow={float(res1['total_flow_lpm']):.1f} LPM, "
            f"CDUs={res1['cdu_n']}+1, pPUE={float(res1['ppue']):.3f}, free={float(res1['free_cool_pct']):.1f}%"
        )

    def test_js_matches_reference_constants_and_share_button(self) -> None:
        """Verify tool-dlc-sizer.js uses exact physical constants and copyWithButtonFeedback."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            '"periastra.coolops.dlc_sizing.v1"',
            "physical_facility_validated: false",
            "var a = 17.625, b = 243.04;",
            "128.0 * muFac * Math.pow(flowRackLpm / 145.0, 1.75) + 18.0",
            "tJ += ((tJTarget - tJ) / 42.0) * dtS;",
            "window.PeriastraCopy.copyWithButtonFeedback",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

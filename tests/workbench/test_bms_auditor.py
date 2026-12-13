"""Reference verification suite for workbench/bms-auditor.html (tool-bms-auditor.js).

Independently derives the PG25 thermophysical correlations, Alduchov-Eskridge
saturation dew-point relation, steady First-Law enthalpy conservation, quadratic
hydraulic biofouling inversion, Theil-Sen remaining-useful-life regression, and
Stage 1 unit/plausibility fault detectors using Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-bms-auditor.js"

REQ_COLS = [
    "timestamp",
    "t_sup_c",
    "t_out_c",
    "flow_lpm",
    "dp_kpa",
    "t_j_c",
    "t_hbm_c",
    "p_it_kw",
    "t_amb_c",
    "rh_pct",
]


def pg25_props(tc: float) -> tuple[float, float]:
    """PG25 coolant density (kg/m^3) and specific heat (J/(kg*K)) on [0, 120] C."""
    t = max(0.0, min(120.0, float(tc)))
    rho = 1031.5 - 0.36 * t - 0.0022 * t * t
    cp = 3885.0 + 2.4 * (t - 25.0)
    return rho, cp


def dew_point_c(t_amb: float, rh_pct: float) -> float:
    """Alduchov-Eskridge saturation vapor dew-point temperature in Celsius."""
    rh = max(1.0, min(100.0, float(rh_pct)))
    a = 17.625
    b = 243.04
    g = math.log(rh / 100.0) + (a * t_amb) / (b + t_amb)
    return (b * g) / (a - g)


def first_law_q_kw(t_sup_c: float, t_out_c: float, flow_lpm: float) -> float:
    """Coolant enthalpy heat rejection rate Q = rho * Vdot * cp * dT (kW)."""
    rho, cp = pg25_props(0.5 * (t_sup_c + t_out_c))
    return (rho * (flow_lpm / 60000.0) * cp * (t_out_c - t_sup_c)) / 1000.0


def build_preset_rows(kind: str) -> list[dict[str, float]]:
    """Python reference equivalent of buildPresetCSV in tool-bms-auditor.js."""
    nom_flow = 145.0
    nom_k = 122.0 / (nom_flow * nom_flow)
    rows: list[dict[str, float]] = []
    for i in range(48):
        ts = 1733961600 + i * 3600
        diur = math.sin((2.0 * math.pi * i) / 24.0)
        t_amb = 22.0 + 4.0 * diur
        rh = 52.0 - 8.0 * diur
        t_sup = 24.0 + 0.8 * math.sin(i / 6.0)
        p_it = 122.0 + 8.0 * diur
        flow = nom_flow * (1.0 + 0.02 * math.cos(i / 5.0))
        foul = 0.05

        if kind == "fouling":
            ts = 1733961600 + i * 8 * 3600
            foul = 0.06 + (0.28 * i) / 47.0
        elif kind == "flow_loss" and i >= 24:
            flow = nom_flow * 0.78

        rho, cp = pg25_props(t_sup + 6.0)
        m_dot_cp_kw = (rho * (flow / 60000.0) * cp) / 1000.0
        t_out = t_sup + p_it / m_dot_cp_kw
        dp = nom_k * flow * flow * (1.0 + 2.8 * foul)
        ua_eff = 7.4 * (1.0 - 0.65 * foul) * math.pow(flow / nom_flow, 0.45)
        t_bulk = 0.5 * (t_sup + t_out)
        t_j = t_bulk + p_it / ua_eff + p_it * 0.165
        t_hbm = t_bulk + p_it / ua_eff + p_it * 0.152

        if kind == "stuck_drift" and i >= 20:
            t_j = 68.42
            t_hbm = t_hbm + 5.2
        elif kind == "flow_loss" and i >= 38:
            t_sup, t_out = t_out, t_sup
        elif kind == "unit_error":
            t_sup = t_sup * 9.0 / 5.0 + 32.0
            dp = dp / 100.0

        rows.append(
            {
                "_row": i + 1,
                "timestamp": round(ts, 0),
                "t_sup_c": round(t_sup, 3),
                "t_out_c": round(t_out, 3),
                "flow_lpm": round(flow, 2),
                "dp_kpa": round(dp, 2),
                "t_j_c": round(t_j, 3),
                "t_hbm_c": round(t_hbm, 3),
                "p_it_kw": round(p_it, 2),
                "t_amb_c": round(t_amb, 2),
                "rh_pct": round(rh, 1),
            }
        )
    return rows


def evaluate_telemetry(rows: list[dict[str, float]]) -> dict[str, object]:
    """Python reference equivalent of auditTelemetry in tool-bms-auditor.js."""
    unit_errors: list[dict[str, object]] = []
    swapped_rtd_count = 0
    dew_breaches = 0
    min_dew_margin = 999.0
    valid: list[dict[str, float]] = []

    for r in rows:
        if any(not math.isfinite(r[c]) for c in REQ_COLS):
            continue

        if 58.0 < r["t_sup_c"] <= 185.0:
            unit_errors.append(
                {
                    "row": r["_row"],
                    "channel": "t_sup_c",
                    "value": r["t_sup_c"],
                    "code": "LIKELY_FAHRENHEIT_UNIT_ERROR",
                }
            )
        if 0.0 < r["dp_kpa"] < 5.0:
            unit_errors.append(
                {
                    "row": r["_row"],
                    "channel": "dp_kpa",
                    "value": r["dp_kpa"],
                    "code": "LIKELY_BAR_PRESSURE_UNIT_ERROR",
                }
            )
        if r["dp_kpa"] > 650.0:
            unit_errors.append(
                {
                    "row": r["_row"],
                    "channel": "dp_kpa",
                    "value": r["dp_kpa"],
                    "code": "LIKELY_PASCAL_PRESSURE_UNIT_ERROR",
                }
            )
        if r["t_j_c"] >= 125.0 or r["t_hbm_c"] >= 125.0:
            unit_errors.append(
                {
                    "row": r["_row"],
                    "channel": "t_j_c",
                    "value": max(r["t_j_c"], r["t_hbm_c"]),
                    "code": "IMPLAUSIBLE_TEMP_OR_FAHRENHEIT",
                }
            )
        if r["t_out_c"] <= r["t_sup_c"] - 0.5:
            swapped_rtd_count += 1

        q_cool = first_law_q_kw(r["t_sup_c"], r["t_out_c"], r["flow_lpm"])
        fl_err_pct = ((q_cool - r["p_it_kw"]) / max(r["p_it_kw"], 1.0)) * 100.0
        t_dew = dew_point_c(r["t_amb_c"], r["rh_pct"])
        dew_margin = r["t_sup_c"] - t_dew
        if dew_margin < min_dew_margin:
            min_dew_margin = dew_margin
        if dew_margin < 2.0:
            dew_breaches += 1

        nom_k = 122.0 / (145.0 * 145.0)
        k_meas = r["dp_kpa"] / max(1.0, r["flow_lpm"] * r["flow_lpm"])
        foul_est = max(0.0, min(0.60, (k_meas / nom_k - 1.0) / 2.8))

        valid.append(
            {
                "ts": r["timestamp"],
                "tSup": r["t_sup_c"],
                "tOut": r["t_out_c"],
                "flow": r["flow_lpm"],
                "dp": r["dp_kpa"],
                "tJ": r["t_j_c"],
                "tHbm": r["t_hbm_c"],
                "pIt": r["p_it_kw"],
                "qCool": q_cool,
                "flErrPct": fl_err_pct,
                "tDew": t_dew,
                "dewMargin": dew_margin,
                "foulEst": foul_est,
            }
        )

    faults: list[dict[str, str]] = []
    if unit_errors:
        seen_u: set[str] = set()
        for u in unit_errors:
            key = f"{u['channel']}:{u['code']}"
            if key not in seen_u:
                seen_u.add(key)
                faults.append(
                    {
                        "code": str(u["code"]),
                        "severity": "CRITICAL",
                        "channel": str(u["channel"]),
                    }
                )

    if swapped_rtd_count > 0:
        faults.append(
            {
                "code": "SWAPPED_SUPPLY_RETURN_RTD",
                "severity": "CRITICAL",
                "channel": "t_out_c / t_sup_c",
            }
        )

    if len(valid) >= 8:
        tail = valid[-8:]
        for key, label in (
            ("tJ", "t_j_c"),
            ("tHbm", "t_hbm_c"),
            ("tSup", "t_sup_c"),
            ("flow", "flow_lpm"),
        ):
            vals = [v[key] for v in tail]
            if max(vals) - min(vals) < 1e-4:
                faults.append(
                    {
                        "code": "STUCK_SENSOR",
                        "severity": "CRITICAL",
                        "channel": label,
                    }
                )

    avg_flow = sum(v["flow"] for v in valid) / len(valid) if valid else 0.0
    tail_flow = (
        sum(v["flow"] for v in valid[-6:]) / 6.0 if len(valid) >= 6 else avg_flow
    )
    flow_drop_pct = (1.0 - tail_flow / 145.0) * 100.0
    if not unit_errors and flow_drop_pct >= 10.0:
        faults.append(
            {
                "code": "COOLANT_FLOW_LOSS",
                "severity": "CRITICAL" if flow_drop_pct >= 18.0 else "WARNING",
                "channel": "flow_lpm",
            }
        )

    last_foul = valid[-1]["foulEst"] if valid else 0.0
    if not unit_errors and last_foul >= 0.22:
        faults.append(
            {
                "code": "HEAVY_FOULING_OR_BLOCKAGE",
                "severity": "CRITICAL" if last_foul >= 0.30 else "WARNING",
                "channel": "dp_kpa / flow_lpm",
            }
        )

    mean_abs_fl = (
        sum(abs(v["flErrPct"]) for v in valid) / len(valid) if valid else 0.0
    )
    if not unit_errors and mean_abs_fl > 12.0:
        faults.append(
            {
                "code": "ENERGY_BALANCE_MISMATCH",
                "severity": "WARNING",
                "channel": "p_it_kw / q_cool_kw",
            }
        )

    if not unit_errors and len(valid) >= 6:
        max_drift = 0.0
        for v in valid[-6:]:
            exp_hbm = (
                0.5 * (v["tSup"] + v["tOut"])
                + v["pIt"] / (7.4 * (1.0 - 0.65 * v["foulEst"]) * math.pow(v["flow"] / 145.0, 0.45))
                + v["pIt"] * 0.152
            )
            max_drift = max(max_drift, abs(v["tHbm"] - exp_hbm))
        if max_drift >= 3.5:
            faults.append(
                {
                    "code": "SENSOR_BIAS_OR_THERMAL_DRIFT",
                    "severity": "CRITICAL",
                    "channel": "t_hbm_c",
                }
            )

    if not unit_errors and dew_breaches > 0:
        faults.append(
            {
                "code": "DEW_POINT_CONDENSATION_RISK",
                "severity": "CRITICAL",
                "channel": "t_sup_c / rh_pct",
            }
        )

    rul_days: float | None = None
    foul_slope_per_day = 0.0
    if not unit_errors and len(valid) >= 10:
        slopes: list[float] = []
        for a in range(0, len(valid), 2):
            for b in range(a + 2, len(valid), 2):
                dt_days = (valid[b]["ts"] - valid[a]["ts"]) / 86400.0
                if dt_days > 0.05:
                    slopes.append((valid[b]["foulEst"] - valid[a]["foulEst"]) / dt_days)
        if slopes:
            slopes.sort()
            foul_slope_per_day = slopes[len(slopes) // 2]
            if foul_slope_per_day > 0.002:
                rem = max(0.0, 0.48 - last_foul)
                rul_days = rem / foul_slope_per_day

    status = (
        "FAULT_REFUSE_TO_BMS"
        if any(f["severity"] == "CRITICAL" for f in faults)
        else ("DEGRADED_INSPECT" if faults else "HEALTHY_ADVISORY_OK")
    )
    return {
        "status": status,
        "rows_valid": len(valid),
        "mean_first_law_err_pct": round(mean_abs_fl, 2),
        "min_dew_margin_c": round(min_dew_margin, 2) if min_dew_margin < 900.0 else None,
        "trailing_fouling_pct": round(last_foul * 100.0, 1),
        "fouling_slope_pct_per_day": round(foul_slope_per_day * 100.0, 2),
        "rul_days_to_thermal_wall": round(rul_days, 1) if rul_days is not None else None,
        "faults": faults,
    }


class BmsConservationReferenceTests(unittest.TestCase):
    def test_alduchov_eskridge_saturation_limit(self) -> None:
        """At 100% RH the Alduchov-Eskridge dew point must equal dry-bulb T exactly."""
        for t_amb in (0.0, 15.0, 25.0, 45.0):
            self.assertAlmostEqual(dew_point_c(t_amb, 100.0), t_amb, places=12)
        self.assertLess(dew_point_c(25.0, 40.0), dew_point_c(25.0, 75.0))
        self.assertLess(dew_point_c(25.0, 75.0), 25.0)

    def test_pg25_thermophysical_monotonicity_and_bounds(self) -> None:
        """PG25 density decreases with temperature while cp increases cleanly."""
        rho_cold, cp_cold = pg25_props(15.0)
        rho_warm, cp_warm = pg25_props(65.0)
        self.assertGreater(rho_cold, rho_warm)
        self.assertGreater(cp_warm, cp_cold)
        self.assertEqual(pg25_props(-10.0), pg25_props(0.0))
        self.assertEqual(pg25_props(150.0), pg25_props(120.0))

    def test_first_law_steady_enthalpy_conservation(self) -> None:
        """Exact fixed-point T_out must close First-Law energy balance to machine precision."""
        t_sup = 24.5
        flow_lpm = 145.0
        p_it_kw = 126.0
        t_out = t_sup + 12.0
        for _ in range(16):
            rho, cp = pg25_props(0.5 * (t_sup + t_out))
            t_out = t_sup + (p_it_kw * 1000.0) / (rho * (flow_lpm / 60000.0) * cp)
        q_cool = first_law_q_kw(t_sup, t_out, flow_lpm)
        self.assertAlmostEqual(q_cool, p_it_kw, places=12)

    def test_quadratic_fouling_inversion_and_theil_sen_slope(self) -> None:
        """Quadratic hydraulic inversion and Theil-Sen regression recover linear ramps."""
        nom_flow = 145.0
        nom_k = 122.0 / (nom_flow * nom_flow)
        true_slope = 0.0175  # per day
        foul_0 = 0.06
        rows: list[dict[str, float]] = []
        for i in range(48):
            dt_days = (i * 8.0) / 24.0
            foul = foul_0 + true_slope * dt_days
            flow = 145.0 * (1.0 + 0.02 * math.cos(i / 5.0))
            dp = nom_k * flow * flow * (1.0 + 2.8 * foul)
            rho, cp = pg25_props(30.0)
            t_sup = 24.0
            t_out = t_sup + 120.0 / ((rho * (flow / 60000.0) * cp) / 1000.0)
            ua_eff = 7.4 * (1.0 - 0.65 * foul) * math.pow(flow / nom_flow, 0.45)
            t_bulk = 0.5 * (t_sup + t_out)
            rows.append(
                {
                    "_row": i + 1,
                    "timestamp": 1733961600.0 + i * 8 * 3600.0,
                    "t_sup_c": t_sup,
                    "t_out_c": t_out,
                    "flow_lpm": flow,
                    "dp_kpa": dp,
                    "t_j_c": t_bulk + 120.0 / ua_eff + 120.0 * 0.165,
                    "t_hbm_c": t_bulk + 120.0 / ua_eff + 120.0 * 0.152,
                    "p_it_kw": 120.0,
                    "t_amb_c": 22.0,
                    "rh_pct": 45.0,
                }
            )
            inv_foul = (dp / (nom_k * flow * flow) - 1.0) / 2.8
            self.assertAlmostEqual(inv_foul, foul, places=13)

        report = evaluate_telemetry(rows)
        self.assertAlmostEqual(report["fouling_slope_pct_per_day"], round(true_slope * 100.0, 2), places=2)
        expected_last_foul = foul_0 + true_slope * ((47 * 8.0) / 24.0)
        expected_rul = (0.48 - expected_last_foul) / true_slope
        self.assertAlmostEqual(report["rul_days_to_thermal_wall"], round(expected_rul, 1), delta=0.15)

    def test_preset_fault_scenarios_and_zero_false_positives(self) -> None:
        """Healthy baseline stays clear; injected failure presets trigger expected codes."""
        healthy = evaluate_telemetry(build_preset_rows("healthy"))
        self.assertEqual(healthy["status"], "HEALTHY_ADVISORY_OK")
        self.assertEqual(healthy["faults"], [])
        self.assertLess(healthy["mean_first_law_err_pct"], 0.1)
        self.assertGreater(healthy["min_dew_margin_c"], 2.0)

        flow_loss = evaluate_telemetry(build_preset_rows("flow_loss"))
        self.assertEqual(flow_loss["status"], "FAULT_REFUSE_TO_BMS")
        codes_fl = {f["code"] for f in flow_loss["faults"]}
        self.assertIn("COOLANT_FLOW_LOSS", codes_fl)
        self.assertIn("SWAPPED_SUPPLY_RETURN_RTD", codes_fl)

        stuck = evaluate_telemetry(build_preset_rows("stuck_drift"))
        self.assertEqual(stuck["status"], "FAULT_REFUSE_TO_BMS")
        codes_st = {f["code"] for f in stuck["faults"]}
        self.assertIn("STUCK_SENSOR", codes_st)
        self.assertIn("SENSOR_BIAS_OR_THERMAL_DRIFT", codes_st)

        fouling = evaluate_telemetry(build_preset_rows("fouling"))
        self.assertEqual(fouling["status"], "FAULT_REFUSE_TO_BMS")
        codes_fo = {f["code"] for f in fouling["faults"]}
        self.assertIn("HEAVY_FOULING_OR_BLOCKAGE", codes_fo)
        self.assertIsNotNone(fouling["rul_days_to_thermal_wall"])
        self.assertGreater(fouling["rul_days_to_thermal_wall"], 0.0)

        unit_err = evaluate_telemetry(build_preset_rows("unit_error"))
        self.assertEqual(unit_err["status"], "FAULT_REFUSE_TO_BMS")
        codes_ue = {f["code"] for f in unit_err["faults"]}
        self.assertIn("LIKELY_FAHRENHEIT_UNIT_ERROR", codes_ue)
        self.assertIn("LIKELY_BAR_PRESSURE_UNIT_ERROR", codes_ue)

    def test_dew_margin_breach_and_js_consistency(self) -> None:
        """Dew-point violation triggers condensation lock; JS source matches invariants."""
        rows = build_preset_rows("healthy")
        rows[-1]["t_amb_c"] = 30.0
        rows[-1]["rh_pct"] = 85.0  # T_dew ~ 27.2 C > T_sup ~ 24.4 C
        breach = evaluate_telemetry(rows)
        self.assertLess(breach["min_dew_margin_c"], 0.0)
        self.assertIn("DEW_POINT_CONDENSATION_RISK", {f["code"] for f in breach["faults"]})

        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            "physical_facility_validated: false",
            '"READ_ONLY_ADVISORY"',
            "1031.5 - 0.36 * t - 0.0022 * t * t",
            "3885.0 + 2.4 * (t - 25.0)",
            "var a = 17.625, b = 243.04;",
            "122.0 / (145.0 * 145.0)",
            "window.crypto.subtle",
            "audit.min_dew_margin_c >= 0 ?",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

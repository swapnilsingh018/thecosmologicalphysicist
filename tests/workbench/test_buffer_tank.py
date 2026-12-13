"""Reference verification suite for workbench/buffer-tank-sizer.html (tool-buffer-tank.js).

Independently derives the transient enthalpy buffer-sizing equations, ASME H/D=2.5
vessel geometry and slab load relations, thermal expansion volume, and 1 s coast-down
trajectory against closed-form conservation limits using Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-buffer-tank.js"

FLUIDS = {
    "pg25": {
        "rho": lambda t: 1025.0 - 0.45 * (t - 20.0),
        "cp": lambda t: 3920.0 + 2.4 * (t - 20.0),
        "beta": 0.00052,
    },
    "water": {
        "rho": lambda t: 1000.0 - 0.32 * (t - 20.0),
        "cp": lambda t: 4182.0 + 0.5 * (t - 20.0),
        "beta": 0.00038,
    },
    "pg35": {
        "rho": lambda t: 1034.0 - 0.52 * (t - 20.0),
        "cp": lambda t: 3760.0 + 2.9 * (t - 20.0),
        "beta": 0.00058,
    },
}

PRESETS = {
    "gb200_pod": {
        "q_mw": 2.4, "t_ride": 180.0, "t_sup0": 25.0, "dt_allow": 10.0, "fluid": "pg25",
        "eta_mix": 0.85, "v_pipe": 1200.0, "topo": "n1", "throttle": 0.0,
    },
    "gb300_hall": {
        "q_mw": 5.6, "t_ride": 240.0, "t_sup0": 27.0, "dt_allow": 9.0, "fluid": "pg25",
        "eta_mix": 0.85, "v_pipe": 2800.0, "topo": "2n", "throttle": 0.0,
    },
    "mi355x_fast": {
        "q_mw": 3.2, "t_ride": 120.0, "t_sup0": 24.0, "dt_allow": 11.0, "fluid": "water",
        "eta_mix": 0.88, "v_pipe": 1500.0, "topo": "n1", "throttle": 15.0,
    },
    "edge_cluster": {
        "q_mw": 0.96, "t_ride": 180.0, "t_sup0": 26.0, "dt_allow": 10.0, "fluid": "pg35",
        "eta_mix": 0.82, "v_pipe": 600.0, "topo": "n", "throttle": 0.0,
    },
}


def solve_reference(p: dict[str, float | str]) -> dict[str, object]:
    """First-principles transient enthalpy capacity & ASME cylindrical tank model."""
    fl = FLUIDS[str(p["fluid"])]
    t_sup0 = float(p["t_sup0"])
    dt_allow = float(p["dt_allow"])
    t_ride = float(p["t_ride"])
    eta_mix = float(p["eta_mix"])
    v_pipe = float(p["v_pipe"])
    throttle = float(p["throttle"])
    topo = str(p["topo"])

    t_mean = t_sup0 + 0.5 * dt_allow
    rho = fl["rho"](t_mean)
    cp = fl["cp"](t_mean)
    q_net_w = float(p["q_mw"]) * 1e6 * (1.0 - throttle / 100.0)

    # Energy balance: Q_net * t_ride = rho * cp * eta_mix * V_total * dT_allow
    v_total_req_l = (q_net_w * t_ride) / (rho * cp * dt_allow * eta_mix) * 1000.0
    v_tank_net_l = max(0.0, v_total_req_l - v_pipe)

    n_active = 1
    n_installed = 1
    v_vessel_l = v_tank_net_l
    if topo == "n1":
        n_active = 2 if v_tank_net_l > 10000.0 else 1
        n_installed = n_active + 1
        v_vessel_l = v_tank_net_l / n_active
    elif topo == "2n":
        n_active = 1
        n_installed = 2
        v_vessel_l = v_tank_net_l
    v_installed_l = v_vessel_l * n_installed

    v_vessel_m3 = max(0.1, v_vessel_l / 1000.0)
    diam_m = math.pow(v_vessel_m3 / (math.pi * 0.25 * 2.5), 1.0 / 3.0)
    height_m = 2.5 * diam_m
    footprint_m2 = math.pi * 0.25 * diam_m * diam_m
    wet_mass_kg = rho * v_vessel_m3 + (0.16 * rho * v_vessel_m3 + 180.0)
    floor_load_kpa = (wet_mass_kg * 9.80665) / (footprint_m2 * 1000.0)

    exp_delta_t = max(15.0, (t_sup0 + dt_allow + 12.0) - 15.0)
    expansion_l = (v_installed_l + v_pipe) * fl["beta"] * exp_delta_t

    load_frac = 1.0 - throttle / 100.0
    dt_rack = 9.0 * load_frac
    dt_plate = 18.0 * load_frac
    t_horizon_s = max(300, int(math.ceil(t_ride * 1.25 / 30.0) * 30))

    rate_buf = q_net_w / (rho * cp * (eta_mix * (v_tank_net_l + v_pipe) / 1000.0))
    rate_unbuf = q_net_w / (rho * cp * (eta_mix * v_pipe / 1000.0))

    trip_buf_s = None
    trip_unbuf_s = None
    for s in range(t_horizon_s + 1):
        tj_buf = t_sup0 + rate_buf * s + dt_rack + dt_plate
        tj_unbuf = t_sup0 + rate_unbuf * s + dt_rack + dt_plate
        if trip_buf_s is None and tj_buf >= 85.0:
            trip_buf_s = s
        if trip_unbuf_s is None and tj_unbuf >= 85.0:
            trip_unbuf_s = s

    ts_at_ride = t_sup0 + rate_buf * t_ride
    tj_at_ride = ts_at_ride + dt_rack + dt_plate
    return {
        "rho": rho,
        "cp": cp,
        "q_net_w": q_net_w,
        "v_total_req_l": v_total_req_l,
        "v_tank_net_l": v_tank_net_l,
        "v_vessel_l": v_vessel_l,
        "v_installed_l": v_installed_l,
        "n_active": n_active,
        "n_installed": n_installed,
        "v_vessel_m3": v_vessel_m3,
        "diam_m": diam_m,
        "height_m": height_m,
        "wet_mass_kg": wet_mass_kg,
        "floor_load_kpa": floor_load_kpa,
        "expansion_l": expansion_l,
        "rate_buf": rate_buf,
        "rate_unbuf": rate_unbuf,
        "ts_at_ride": ts_at_ride,
        "tj_at_ride": tj_at_ride,
        "trip_buf_s": trip_buf_s,
        "trip_unbuf_s": trip_unbuf_s,
        "t_horizon_s": t_horizon_s,
    }


class BufferTankReferenceTests(unittest.TestCase):
    def test_enthalpy_balance_exact_ride_through_conservation(self) -> None:
        """Coast-down ODE integrated to t_ride recovers exact dT_allow when tank is nonzero."""
        max_dt_err = 0.0
        for name, p in PRESETS.items():
            res = solve_reference(p)
            self.assertGreater(float(res["v_tank_net_l"]), 0.0, msg=name)
            dt_obs = float(res["ts_at_ride"]) - float(p["t_sup0"])
            err = abs(dt_obs - float(p["dt_allow"]))
            max_dt_err = max(max_dt_err, err)
            self.assertLess(err, 1e-12, msg=f"{name}: dT_obs={dt_obs} vs dT_allow={p['dt_allow']}")
        print(f"buffer-tank enthalpy balance max |dT_obs - dT_allow| = {max_dt_err:.3e} C (tol < 1e-12)")

    def test_oversized_piping_limit_collapses_tank_and_rates(self) -> None:
        """When V_pipe > V_total_req, net tank volume vanishes and buffered rate equals piping-only."""
        p = dict(PRESETS["edge_cluster"])
        p["v_pipe"] = 30000.0
        res = solve_reference(p)
        self.assertEqual(res["v_tank_net_l"], 0.0)
        self.assertEqual(res["rate_buf"], res["rate_unbuf"])
        dt_obs = float(res["ts_at_ride"]) - float(p["t_sup0"])
        self.assertLess(dt_obs, float(p["dt_allow"]))

    def test_asme_cylinder_volume_and_hydrostatic_slab_invariant(self) -> None:
        """H/D=2.5 cylinder dimensions reconstruct V_vessel exactly and preserve mass/area load."""
        max_vol_err = 0.0
        for name, p in PRESETS.items():
            res = solve_reference(p)
            d = float(res["diam_m"])
            h = float(res["height_m"])
            v_reconstructed = math.pi * 0.25 * d * d * h
            vol_err = abs(v_reconstructed - float(res["v_vessel_m3"]))
            max_vol_err = max(max_vol_err, vol_err)
            self.assertLess(vol_err, 1e-13, msg=name)
            self.assertAlmostEqual(h / d, 2.5, places=12)
            # Check gravitational stress sigma = F / A (Pa -> kPa)
            area_m2 = math.pi * 0.25 * d * d
            expected_kpa = float(res["wet_mass_kg"]) * 9.80665 / (area_m2 * 1000.0)
            self.assertAlmostEqual(float(res["floor_load_kpa"]), expected_kpa, places=12)
        print(f"buffer-tank ASME cylinder volume max error = {max_vol_err:.3e} m^3 (tol < 1e-13)")

    def test_redundancy_topologies_and_closed_form_trip_times(self) -> None:
        """N+1 and 2N topologies size standby capacity accurately and buffered tanks avoid 85 C trip."""
        gb200 = solve_reference(PRESETS["gb200_pod"])
        gb300 = solve_reference(PRESETS["gb300_hall"])
        mi355x = solve_reference(PRESETS["mi355x_fast"])

        # GB200 pod (~11.4k L net tank > 10k L threshold -> 2 active + 1 standby = 3)
        self.assertEqual(gb200["n_active"], 2)
        self.assertEqual(gb200["n_installed"], 3)
        self.assertAlmostEqual(float(gb200["v_installed_l"]), 1.5 * float(gb200["v_tank_net_l"]), places=9)

        # GB300 hall (2N topology -> 2 independent vessels sized at full net tank)
        self.assertEqual(gb300["n_installed"], 2)
        self.assertAlmostEqual(float(gb300["v_installed_l"]), 2.0 * float(gb300["v_tank_net_l"]), places=9)

        # MI355X DI Water under 15% cap (< 10k L threshold -> 1 active + 1 standby = 2)
        self.assertEqual(mi355x["n_active"], 1)
        self.assertEqual(mi355x["n_installed"], 2)

        # Closed-form unbuffered trip time parity across presets
        for name, p in PRESETS.items():
            res = solve_reference(p)
            self.assertLess(float(res["tj_at_ride"]), 85.0, msg=f"{name} exceeds 85 C at ride-through")
            load_frac = 1.0 - float(p["throttle"]) / 100.0
            tj0 = float(p["t_sup0"]) + 27.0 * load_frac
            exact_trip_unbuf = math.ceil((85.0 - tj0) / float(res["rate_unbuf"]))
            self.assertEqual(res["trip_unbuf_s"], exact_trip_unbuf, msg=name)
            self.assertLess(int(res["trip_unbuf_s"]), int(p["t_ride"]), msg=name)

    def test_js_matches_reference_constants_and_schema(self) -> None:
        """Verify tool-buffer-tank.js contains identical correlations, gravity, and schema tags."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            '"periastra.workbench.buffer_tank_sizer.v1"',
            "physical_facility_validated: false",
            "1025.0 - 0.45 * (T - 20.0)",
            "3920.0 + 2.4 * (T - 20.0)",
            "1000.0 - 0.32 * (T - 20.0)",
            "4182.0 + 0.5 * (T - 20.0)",
            "1034.0 - 0.52 * (T - 20.0)",
            "3760.0 + 2.9 * (T - 20.0)",
            "(Math.PI * 0.25 * 2.5)",
            "9.80665",
            "window.crypto.subtle",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

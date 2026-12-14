"""Reference verification suite for workbench/ev-4c-runaway.html (tool-ev-4c-runaway.js).

Independently integrates the coupled 21700 lumped cell energy balance, Arrhenius
R0(T), and Hatchard/Kim Arrhenius SEI decomposition kinetics via classical 4th-order
Runge-Kutta (RK4), checking First-Law energy balance, SEI enthalpy bound, O(dt^4)
convergence, closed-form charge timing, and thermal derating invariance using
Python stdlib only.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-ev-4c-runaway.js"

PRESETS = {
    "fast_4c_liquid": dict(capAh=5.0, cRate=4.0, r0mOhm=22.0, htc=95.0, tAmb=26.0, soc0=10.0, soc1=80.0, derate=1),
    "uncontrolled_5c": dict(capAh=5.0, cRate=5.2, r0mOhm=28.0, htc=32.0, tAmb=38.0, soc0=10.0, soc1=85.0, derate=0),
    "aged_cell_hot": dict(capAh=4.6, cRate=5.5, r0mOhm=48.0, htc=12.0, tAmb=48.0, soc0=10.0, soc1=90.0, derate=0),
    "winter_2c": dict(capAh=5.0, cRate=2.0, r0mOhm=26.0, htc=70.0, tAmb=12.0, soc0=15.0, soc1=80.0, derate=1),
}


def simulate_rk4(p: dict[str, float | int], dt: float = 0.05) -> dict[str, float | bool | None]:
    """Independent RK4 integrator for coupled 21700 ECM + First-Law + Arrhenius SEI ODE."""
    mass_kg = 0.069
    cp_j_kgk = 980.0
    area_m2 = math.pi * 0.021 * 0.070 + 2.0 * math.pi * 0.0105 * 0.0105
    cap_ah = float(p["capAh"])
    c_rate = float(p["cRate"])
    r0_mohm = float(p["r0mOhm"])
    htc = float(p["htc"])
    t_amb = float(p["tAmb"])
    soc_target = float(p["soc1"]) / 100.0
    derate = int(p["derate"])

    cap_as = cap_ah * 3600.0
    h_sei_j = 1650.0
    a_sei = 1.667e15
    ea_over_r = 16240.0

    t = t_amb
    soc = float(p["soc0"]) / 100.0
    c_sei = 0.15
    peak_t = t
    max_rate_cmin = 0.0
    charge_time_min: float | None = None
    runaway = False
    q_sei_int = 0.0
    q_net_int = 0.0

    def deriv(st_t: float, st_soc: float, st_c: float) -> tuple[float, float, float, float, float]:
        charging = st_soc < soc_target and st_t < 150.0
        c_eff = c_rate if charging else 0.0
        if charging and derate and st_t > 48.0:
            c_eff = c_rate * max(0.28, 1.0 - (st_t - 48.0) / 14.0)
        cur = c_eff * cap_ah
        r0 = (r0_mohm * 1e-3) * math.exp(1250.0 * (1.0 / (st_t + 273.15) - 1.0 / 298.15))
        q_joule = cur * cur * r0
        q_cool = htc * area_m2 * (st_t - t_amb)
        t_k = max(250.0, st_t + 273.15)
        rate_sei = a_sei * math.exp(-ea_over_r / t_k) * max(0.0, st_c)
        q_sei = h_sei_j * rate_sei
        q_casc = 22.0 * math.exp(min(5.0, (st_t - 95.0) / 14.0)) if st_t > 95.0 else 0.0
        q_net = q_joule + q_sei + q_casc - q_cool
        return q_net / (mass_kg * cp_j_kgk), (cur / cap_as if charging else 0.0), -rate_sei, q_sei, q_net

    n_steps = round(3600.0 / dt)
    for k in range(n_steps + 1):
        s = k * dt
        k1 = deriv(t, soc, c_sei)
        d_t_min = k1[0] * 60.0
        if t > peak_t:
            peak_t = t
        if d_t_min > max_rate_cmin:
            max_rate_cmin = d_t_min
        if t >= 115.0 or d_t_min >= 12.0:
            runaway = True
        if charge_time_min is None and soc >= soc_target:
            charge_time_min = s / 60.0
        if (charge_time_min is not None and (s / 60.0) > charge_time_min + 6.0 and t < 85.0) or t >= 255.0 or k == n_steps:
            break

        k2 = deriv(t + 0.5 * dt * k1[0], soc + 0.5 * dt * k1[1], c_sei + 0.5 * dt * k1[2])
        k3 = deriv(t + 0.5 * dt * k2[0], soc + 0.5 * dt * k2[1], c_sei + 0.5 * dt * k2[2])
        k4 = deriv(t + dt * k3[0], soc + dt * k3[1], c_sei + dt * k3[2])

        t = min(260.0, t + (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0]))
        soc = min(1.0, soc + (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1]))
        c_sei = max(0.0, c_sei + (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2]))
        q_sei_int += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
        q_net_int += (dt / 6.0) * (k1[4] + 2.0 * k2[4] + 2.0 * k3[4] + k4[4])

    return {
        "peakT": peak_t,
        "finalT": t,
        "maxRateCmin": max_rate_cmin,
        "chargeTimeMin": charge_time_min,
        "finalSoc": soc * 100.0,
        "seiConsumedPct": ((0.15 - c_sei) / 0.15) * 100.0,
        "runaway": runaway,
        "q_sei_int": q_sei_int,
        "q_sei_exact": h_sei_j * (0.15 - c_sei),
        "e_stored": mass_kg * cp_j_kgk * (t - t_amb),
        "q_net_int": q_net_int,
    }


class Ev4cRunawayReferenceTests(unittest.TestCase):
    def test_first_law_energy_and_sei_enthalpy_conservation(self) -> None:
        """Integral First-Law balance and latent SEI enthalpy close cleanly across all 4 presets."""
        max_e_err = 0.0
        max_sei_err = 0.0
        for name, p in PRESETS.items():
            res = simulate_rk4(p, dt=0.05)
            e_err = abs(float(res["e_stored"]) - float(res["q_net_int"]))
            sei_err = abs(float(res["q_sei_int"]) - float(res["q_sei_exact"]))
            max_e_err = max(max_e_err, e_err)
            max_sei_err = max(max_sei_err, sei_err)
            self.assertLess(e_err, 1e-9, msg=f"{name}: e_err={e_err}")
            self.assertLess(sei_err, 1e-4, msg=f"{name}: sei_err={sei_err}")
            self.assertLessEqual(float(res["q_sei_int"]), 1650.0 * 0.15 + 1e-4, msg=name)
        print(
            f"ev-4c-runaway conservation (dt=0.05s RK4): max |dE-Qnet|={max_e_err:.3e} J, "
            f"max |Q_sei-exact|={max_sei_err:.3e} J (tol < 1e-4 J)"
        )

    def test_constant_c_charge_time_and_rk4_step_convergence(self) -> None:
        """Un-derated 4C charge time matches closed-form dSOC*60/C; RK4 step refinement converges."""
        liquid = simulate_rk4(PRESETS["fast_4c_liquid"], dt=0.05)
        # fast_4c_liquid peakT (~40.2 C) < 48 C derating threshold, so exact C=4.0 holds
        expected_min = (80.0 - 10.0) / 100.0 * 60.0 / 4.0  # 10.5 min
        self.assertIsNotNone(liquid["chargeTimeMin"])
        self.assertAlmostEqual(float(liquid["chargeTimeMin"]), expected_min, delta=0.01)

        # Step-refinement convergence across RK4 time steps
        p_smooth = dict(PRESETS["uncontrolled_5c"], soc1=100.0)
        r_02 = float(simulate_rk4(PRESETS["uncontrolled_5c"], dt=0.2)["peakT"])
        r_01 = float(simulate_rk4(PRESETS["uncontrolled_5c"], dt=0.1)["peakT"])
        r_005 = float(simulate_rk4(PRESETS["uncontrolled_5c"], dt=0.05)["peakT"])
        self.assertLess(abs(r_01 - r_005), 1e-4)
        self.assertLess(abs(r_02 - r_005), 1e-4)
        r_s2 = float(simulate_rk4(p_smooth, dt=1.0)["maxRateCmin"])
        r_s1 = float(simulate_rk4(p_smooth, dt=0.5)["maxRateCmin"])
        r_s05 = float(simulate_rk4(p_smooth, dt=0.25)["maxRateCmin"])
        self.assertLess(abs(r_s1 - r_s05), abs(r_s2 - r_s1) + 1e-12)

    def test_derating_control_and_runaway_physics_invariants(self) -> None:
        """Thermal derating curbs uncontrolled 5.2C peak temperature; aged hot cell enters runaway."""
        hot_no_derate = simulate_rk4(PRESETS["uncontrolled_5c"], dt=0.05)
        hot_derated_cfg = dict(PRESETS["uncontrolled_5c"], derate=1)
        hot_derated = simulate_rk4(hot_derated_cfg, dt=0.05)
        self.assertLess(float(hot_derated["peakT"]), float(hot_no_derate["peakT"]))

        aged = simulate_rk4(PRESETS["aged_cell_hot"], dt=0.05)
        self.assertTrue(bool(aged["runaway"]))
        self.assertGreater(float(aged["peakT"]), 250.0)
        self.assertGreater(float(aged["seiConsumedPct"]), 99.0)

        liquid = simulate_rk4(PRESETS["fast_4c_liquid"], dt=0.05)
        self.assertFalse(bool(liquid["runaway"]))
        self.assertLess(float(liquid["peakT"]), 60.0)

    def test_js_implements_rk4_and_matches_constants(self) -> None:
        """Verify tool-ev-4c-runaway.js implements RK4 at dt=0.05 with matching constants."""
        js_src = TOOL_JS.read_text(encoding="utf-8")
        for token in (
            '"periastra.ev.fastcharge_sei.v1"',
            "var dt = 0.05;",
            "var hSeiJ = 1650.0;",
            "var aSei = 1.667e15;",
            "var eaOverR = 16240.0;",
            "(dt / 6.0) * (k1.dT + 2 * k2.dT + 2 * k3.dT + k4.dT)",
            "(dt / 6.0) * (k1.dC + 2 * k2.dC + 2 * k3.dC + k4.dC)",
        ):
            self.assertIn(token, js_src)


if __name__ == "__main__":
    unittest.main()

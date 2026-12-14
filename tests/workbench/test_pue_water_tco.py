"""Reference tests for assets/v3/tool-pue-water-tco.js (PUE/WUE/Carbon 5-yr TCO)."""

from __future__ import annotations

import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-pue-water-tco.js"

HUBS = {
    "ashburn": {"tariff": 0.088, "grid_g_kwh": 295, "free_pct_air": 0.24, "free_pct_dlc": 0.78},
    "nordic": {"tariff": 0.048, "grid_g_kwh": 24, "free_pct_air": 0.62, "free_pct_dlc": 0.99},
    "singapore": {"tariff": 0.195, "grid_g_kwh": 408, "free_pct_air": 0.02, "free_pct_dlc": 0.28},
}


def compute_tco(hub_key: str, it_mw: float, util_pct: float, tariff: float,
                water_usd_m3: float, carbon_usd_ton: float) -> dict[str, float]:
    hub = HUBS[hub_key]
    it_kw = it_mw * 1000.0
    it_mwh_yr = it_mw * (util_pct / 100.0) * 8760.0

    pue_air = 1.44 - 0.14 * hub["free_pct_air"]
    tot_air_mwh = it_mwh_yr * pue_air
    wue_air = 1.85 * (1.0 - 0.65 * hub["free_pct_air"])
    water_air = it_mwh_yr * wue_air
    co2_air = (tot_air_mwh * 1000.0 * hub["grid_g_kwh"]) / 1e6
    opex_air = tot_air_mwh * 1000.0 * tariff + water_air * water_usd_m3 + co2_air * carbon_usd_ton
    capex_air = it_kw * 420.0
    tco_air_5 = capex_air + 5.0 * opex_air

    pue_dlc = 1.14 - 0.06 * hub["free_pct_dlc"]
    tot_dlc_mwh = it_mwh_yr * pue_dlc
    wue_dlc = 0.42 * (1.0 - 0.78 * hub["free_pct_dlc"])
    water_dlc = it_mwh_yr * wue_dlc
    co2_dlc = (tot_dlc_mwh * 1000.0 * hub["grid_g_kwh"]) / 1e6
    opex_dlc = tot_dlc_mwh * 1000.0 * tariff + water_dlc * water_usd_m3 + co2_dlc * carbon_usd_ton
    capex_dlc = it_kw * 560.0
    tco_dlc_5 = capex_dlc + 5.0 * opex_dlc

    ann_sav = opex_air - opex_dlc
    net_capex = capex_dlc - capex_air
    payback = net_capex / ann_sav if ann_sav > 0 else 99.9
    return {
        "pue_air": pue_air,
        "pue_dlc": pue_dlc,
        "tco_air_5": tco_air_5,
        "tco_dlc_5": tco_dlc_5,
        "net_sav_5": tco_air_5 - tco_dlc_5,
        "ann_sav": ann_sav,
        "net_capex": net_capex,
        "payback_yr": payback,
        "water_saved_5": 5.0 * (water_air - water_dlc),
        "co2_saved_5": 5.0 * (co2_air - co2_dlc),
    }


class TestPueWaterTco(unittest.TestCase):
    def test_linear_scaling_and_payback_identity_invariant(self) -> None:
        """All dollar/water/CO2 quantities scale linearly with IT MW while payback is scale-invariant."""
        r1 = compute_tco("ashburn", 20.0, 85.0, 0.088, 3.2, 65.0)
        r2 = compute_tco("ashburn", 40.0, 85.0, 0.088, 3.2, 65.0)
        self.assertAlmostEqual(r2["net_sav_5"] / r1["net_sav_5"], 2.0, places=12)
        self.assertAlmostEqual(r2["water_saved_5"] / r1["water_saved_5"], 2.0, places=12)
        self.assertAlmostEqual(r2["co2_saved_5"] / r1["co2_saved_5"], 2.0, places=12)
        self.assertAlmostEqual(r2["payback_yr"], r1["payback_yr"], places=12)
        # Accounting identity: 5*ann_sav - net_capex == net_sav_5
        self.assertAlmostEqual(5.0 * r1["ann_sav"] - r1["net_capex"], r1["net_sav_5"], delta=1e-6)
        self.assertAlmostEqual(r1["payback_yr"] * r1["ann_sav"], r1["net_capex"], delta=1e-6)

    def test_zero_utilization_reduces_to_capex_delta_limit(self) -> None:
        """At 0% utilization, annual OPEX vanishes and 5-yr TCO difference equals -net_capex."""
        r0 = compute_tco("singapore", 10.0, 0.0, 0.195, 3.2, 65.0)
        self.assertAlmostEqual(r0["ann_sav"], 0.0, places=12)
        self.assertAlmostEqual(r0["net_sav_5"], -10_000.0 * (560.0 - 420.0), delta=1e-6)

    def test_js_scope_and_constants_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("physical_facility_validated: false", src)
        self.assertIn("8760.0", src)


if __name__ == "__main__":
    unittest.main()

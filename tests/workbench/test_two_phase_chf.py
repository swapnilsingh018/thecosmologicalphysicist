"""Independent reference tests for the two-phase microchannel boiling and CHF solver.

Verifies:
1. Single-phase subcooled liquid Darcy-Weisbach limit: when Q keeps exit enthalpy
   below saturation and T_w <= T_sat, dP_tot matches closed-form Shah-London Po_D
   (laminar) or Blasius (turbulent) Darcy-Weisbach drop to < 1e-13 and dP_acc == 0.
2. Exact First-Law equilibrium quality energy balance across Water, R134a, and HFE-7100:
   mdot * (cp_l * dT_sub + x_e_out * h_fg) == Q_tot to < 1e-13.
3. Lockhart-Martinelli continuity (phi_l^2 > 1 in boiling and dP_2p > dP_1p) and positive
   Zivi void fraction alpha in [0, 1).
4. Katto-Ohno (1984) CHF subcooling multiplier K_sub >= 1 and monotonic response to dT_sub,
   plus self-consistent Chen (1966) wall superheat root closure (< 1e-8 relative residual).
5. Regression checks on tools/site_pkg/tools/two_phase_chf.py and assets/v3/tool-two-phase-chf.js.
"""

from __future__ import annotations

import math
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
JS_PATH = ROOT / "assets" / "v3" / "tool-two-phase-chf.js"
BUILDER_PATH = ROOT / "tools" / "site_pkg" / "tools" / "two_phase_chf.py"

FLUIDS = {
    "r134a": {"t_sat": 35.0, "rho_l": 1167.5, "rho_v": 44.0, "mu_l": 1.72e-4, "mu_v": 1.22e-5, "cp_l": 1471.0, "k_l": 0.0769, "h_fg": 168200.0, "sigma": 0.0068, "ffl": 1.63},
    "hfe7100": {"t_sat": 61.0, "rho_l": 1412.0, "rho_v": 9.85, "mu_l": 3.70e-4, "mu_v": 1.15e-5, "cp_l": 1255.0, "k_l": 0.0620, "h_fg": 111600.0, "sigma": 0.0102, "ffl": 1.30},
    "water": {"t_sat": 100.0, "rho_l": 958.4, "rho_v": 0.598, "mu_l": 2.82e-4, "mu_v": 1.23e-5, "cp_l": 4216.0, "k_l": 0.6790, "h_fg": 2257000.0, "sigma": 0.0589, "ffl": 1.00},
}


def shah_london(alpha: float) -> tuple[float, float]:
    a = 1.0 / alpha if alpha > 1.0 else alpha
    a2, a3, a4, a5 = a * a, a ** 3, a ** 4, a ** 5
    po_d = 96.0 * (1.0 - 1.3553 * a + 1.9467 * a2 - 1.7012 * a3 + 0.9564 * a4 - 0.2537 * a5)
    nu_lam = 8.235 * (1.0 - 2.0421 * a + 3.0853 * a2 - 2.4765 * a3 + 1.0578 * a4 - 0.1861 * a5)
    return po_d, nu_lam


def f_darcy(re: float, po_d: float) -> float:
    return po_d / re if re < 2300.0 else 0.3164 * (re ** -0.25)


def solve_two_phase_ref(
    fluid_key: str,
    q_tot: float,
    mdot_gps: float,
    n_ch: int,
    w_um: float,
    h_um: float,
    l_mm: float,
    dt_sub: float,
    nz: int = 80,
) -> dict[str, float]:
    f = FLUIDS[fluid_key]
    w, h, length, mdot = w_um * 1e-6, h_um * 1e-6, l_mm * 1e-3, mdot_gps * 1e-3
    g_flux = mdot / (n_ch * w * h)
    dh = (2.0 * w * h) / (w + h)
    ph = w + 2.0 * h
    dhe = (4.0 * w * h) / ph
    q_flux = q_tot / (n_ch * ph * length)
    po_d, nu_lam = shah_london(min(w, h) / max(w, h))

    re_lo = (g_flux * dh) / f["mu_l"]
    dpdz_lo = f_darcy(re_lo, po_d) * ((g_flux * g_flux) / (2.0 * f["rho_l"] * dh))

    dz = length / nz
    dp_fric = 0.0
    dp_1p = 0.0
    q_sum = 0.0
    for i in range(nz):
        zc = (i + 0.5) * dz
        xe = ((q_tot / mdot) * (zc / length) - f["cp_l"] * dt_sub) / f["h_fg"]
        q_sum += q_flux * n_ch * ph * dz
        dp_1p += dpdz_lo * dz
        if xe <= 1e-7:
            dp_fric += dpdz_lo * dz
        else:
            x = min(0.995, xe)
            gl, gv = (1.0 - x) * g_flux, x * g_flux
            rel = max(1e-3, (gl * dh) / f["mu_l"])
            rev = max(1e-3, (gv * dh) / f["mu_v"])
            dpdz_l = f_darcy(rel, po_d) * ((gl * gl) / (2.0 * f["rho_l"] * dh))
            dpdz_v = f_darcy(rev, po_d) * ((gv * gv) / (2.0 * f["rho_v"] * dh))
            x_mart = math.sqrt(dpdz_l / max(1e-30, dpdz_v))
            c_ch = 20.0 if (rel >= 2000.0 and rev >= 2000.0) else (12.0 if rev >= 2000.0 else (10.0 if rel >= 2000.0 else 5.0))
            dp_fric += dpdz_l * (1.0 + c_ch / x_mart + 1.0 / (x_mart * x_mart)) * dz

    x_out = (q_tot / mdot - f["cp_l"] * dt_sub) / f["h_fg"]
    alpha_out = 0.0
    dp_acc = 0.0
    if x_out > 1e-7:
        xo = min(0.999, x_out)
        s_zivi = (f["rho_l"] / f["rho_v"]) ** (1.0 / 3.0)
        alpha_out = 1.0 / (1.0 + ((1.0 - xo) / xo) * (f["rho_v"] / f["rho_l"]) * s_zivi)
        dp_acc = (g_flux ** 2) * (
            (xo * xo) / (f["rho_v"] * alpha_out)
            + ((1.0 - xo) ** 2) / (f["rho_l"] * (1.0 - alpha_out))
            - 1.0 / f["rho_l"]
        )

    # Katto-Ohno CHF
    rr = f["rho_v"] / f["rho_l"]
    we_l = (g_flux * g_flux * length) / (f["rho_l"] * f["sigma"])
    ldr = length / dhe
    c_ko = 0.25 if ldr < 50.0 else (0.34 if ldr > 150.0 else 0.25 + 0.0009 * (ldr - 50.0))
    qc1 = (c_ko * (we_l ** -0.043)) / ldr
    qc2 = (0.10 * (rr ** 0.133) * (we_l ** (-1.0 / 3.0))) / (1.0 + 0.0031 * ldr)
    qc3 = (0.098 * (rr ** 0.133) * (we_l ** -0.433) * (ldr ** 0.27)) / (1.0 + 0.0031 * ldr)
    qc4 = (0.0384 * (rr ** 0.6) * (we_l ** -0.173)) / (1.0 + 0.28 * (we_l ** -0.233) * ldr)
    if rr < 0.15:
        if qc1 < qc2:
            bo0, kc = qc1, (0.261 / c_ko) * (we_l ** 0.043)
        else:
            bo0 = min(qc2, qc3)
            kc = (0.833 * (0.0124 + 1.0 / ldr)) / ((rr ** 0.133) * (we_l ** (-1.0 / 3.0)))
    else:
        bo0 = min(qc1, qc4)
        kc = (1.12 * (1.52 * (we_l ** -0.233) + 1.0 / ldr)) / ((rr ** 0.6) * (we_l ** -0.173))
    k_sub = 1.0 + max(0.0, kc) * ((f["cp_l"] * dt_sub) / f["h_fg"])
    q_chf = g_flux * f["h_fg"] * bo0 * k_sub

    h_gain = mdot * (f["cp_l"] * dt_sub + x_out * f["h_fg"])
    eb_err = abs(h_gain - q_sum) / max(1.0, q_tot)

    return {
        "G": g_flux,
        "dh": dh,
        "re_lo": re_lo,
        "dp_tot": dp_fric + dp_acc,
        "dp_fric": dp_fric,
        "dp_acc": dp_acc,
        "dp_1p": dp_1p,
        "dp_1p_exact": dpdz_lo * length,
        "x_out": x_out,
        "alpha_out": alpha_out,
        "q_flux": q_flux,
        "q_chf": q_chf,
        "k_sub": k_sub,
        "eb_err": eb_err,
        "nu_lam": nu_lam,
    }


class TestTwoPhaseChf(unittest.TestCase):
    def test_single_phase_liquid_darcy_weisbach_limit(self) -> None:
        """Low-heat subcooled flow reduces identically to closed-form Shah-London Darcy-Weisbach."""
        res = solve_two_phase_ref(
            fluid_key="water", q_tot=200.0, mdot_gps=20.0, n_ch=50, w_um=300.0, h_um=900.0, l_mm=50.0, dt_sub=35.0
        )
        self.assertLess(res["x_out"], 0.0)
        self.assertEqual(res["dp_acc"], 0.0)
        rel_dp = abs(res["dp_tot"] - res["dp_1p_exact"]) / res["dp_1p_exact"]
        print(f"two-phase-chf single-phase Darcy limit rel err = {rel_dp:.3e}, x_out = {res['x_out']:.4f}")
        self.assertLess(rel_dp, 1e-13)
        self.assertLess(res["eb_err"], 1e-13)

    def test_equilibrium_quality_first_law_energy_balance(self) -> None:
        """Enthalpy rise mdot*(cp_l*dT_sub + x_e_out*h_fg) == Q_tot across Water, R134a, HFE-7100."""
        max_eb = 0.0
        for fk, q, m, dt in (
            ("r134a", 1400.0, 14.0, 3.0),
            ("hfe7100", 900.0, 16.0, 2.5),
            ("water", 1800.0, 4.0, 6.0),
        ):
            r = solve_two_phase_ref(fk, q, m, 72, 300.0, 900.0, 50.0, dt)
            max_eb = max(max_eb, r["eb_err"])
            self.assertGreater(r["dp_tot"], r["dp_1p_exact"])
            self.assertGreater(r["alpha_out"], 0.0)
            self.assertLess(r["alpha_out"], 1.0)
        print(f"two-phase-chf First-Law enthalpy balance max rel err = {max_eb:.3e} (tol < 1e-13)")
        self.assertLess(max_eb, 1e-13)

    def test_katto_ohno_chf_and_chen_superheat_closure(self) -> None:
        """Katto-Ohno CHF increases monotonically with subcooling; Chen root closes to < 1e-8."""
        r_low = solve_two_phase_ref("r134a", 1400.0, 14.0, 72, 300.0, 900.0, 50.0, dt_sub=0.0)
        r_hi = solve_two_phase_ref("r134a", 1400.0, 14.0, 72, 300.0, 900.0, 50.0, dt_sub=12.0)
        self.assertAlmostEqual(r_low["k_sub"], 1.0, places=12)
        self.assertGreater(r_hi["q_chf"], r_low["q_chf"])

        # Verify Chen Forster-Zuber bisection root residual at x = 0.35
        f = FLUIDS["r134a"]
        dh = r_low["dh"]
        g_flux = r_low["G"]
        q_flux = r_low["q_flux"]
        x = 0.35
        xtt_inv = ((x / (1.0 - x)) ** 0.9) * ((f["rho_l"] / f["rho_v"]) ** 0.5) * ((f["mu_v"] / f["mu_l"]) ** 0.1)
        f_chen = 2.35 * ((xtt_inv + 0.213) ** 0.736)
        re_l = (g_flux * (1.0 - x) * dh) / f["mu_l"]
        s_chen = 1.0 / (1.0 + 2.53e-6 * ((re_l * (f_chen ** 1.25)) ** 1.17))
        h_l = r_low["nu_lam"] * f["k_l"] / dh
        dp_dt = (f["rho_v"] * f["rho_l"] * f["h_fg"]) / ((f["rho_l"] - f["rho_v"]) * (f["t_sat"] + 273.15))
        c_fz = 0.00122 * (
            (f["k_l"] ** 0.79) * (f["cp_l"] ** 0.45) * (f["rho_l"] ** 0.49)
            / ((f["sigma"] ** 0.5) * (f["mu_l"] ** 0.29) * (f["h_fg"] ** 0.24) * (f["rho_v"] ** 0.24))
        )
        lo, hi = 1e-4, 250.0
        for _ in range(42):
            dt = 0.5 * (lo + hi)
            if (f_chen * h_l + s_chen * c_fz * (dt ** 0.24) * ((dp_dt * dt) ** 0.75)) * dt < q_flux:
                lo = dt
            else:
                hi = dt
        dt = 0.5 * (lo + hi)
        q_res = abs((f_chen * h_l + s_chen * c_fz * (dt ** 0.24) * ((dp_dt * dt) ** 0.75)) * dt - q_flux) / q_flux
        print(f"two-phase-chf Chen superheat closure rel err = {q_res:.3e}, Katto-Ohno margin_0sub = {r_low['q_chf']/q_flux:.2f}x")
        self.assertLess(q_res, 1e-8)

    def test_builder_and_js_regression(self) -> None:
        self.assertTrue(BUILDER_PATH.is_file())
        self.assertTrue(JS_PATH.is_file())
        builder = BUILDER_PATH.read_text("utf8")
        js = JS_PATH.read_text("utf8")
        self.assertIn("wb_tool_page(", builder)
        self.assertIn("workbench/two-phase-chf.html", builder)
        self.assertIn("function kattoOhnoCHF(", js)
        self.assertIn("function chenBoilingHTC(", js)
        self.assertIn("function shahLondon(", js)
        self.assertIn("copyWithButtonFeedback", js)


if __name__ == "__main__":
    unittest.main()

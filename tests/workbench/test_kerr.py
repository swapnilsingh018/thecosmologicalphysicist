"""Independent reference tests for the Kerr black hole null geodesic raytracer.

Verifies:
1. Equatorial Schwarzschild deflection at b = 50 M matches Delta_phi = pi + 4/b within 1%.
2. Second-order post-Newtonian deflection at b = 20 M matches pi + 4/b + 15*pi/(4*b^2).
3. Radial null-Hamiltonian residual |H_u| and polar Carter-constant residual |H_mu|
   stay below 1e-6 along an inclined Kerr ray (a = 0.90, theta_0 = 52 deg).
4. Bardeen-Press-Teukolsky ISCO limits (a=0 -> 6M; a=0.998 -> ~1.237M) and closed-form
   Novikov-Thorne radiative efficiency eta_NT = 1 - E_ISCO = 1 - sqrt(1 - 2/(3*r_ISCO)).
5. Independent quadrature of Page & Thorne (1974) Eq. (11b) disk flux vs closed-form
   Eq. (15n) across a in [0, 0.998], including the zero-torque condition F(r <= r_ISCO) = 0
   and Schwarzschild continuous limit as a -> 0.
6. Cunningham (1975) redshift factor g from Boyer-Lindquist 4-velocity normalization
   g_{mu nu} u^mu u^nu = -1 (< 1e-13 residual).
7. Regression check on tools/site_pkg/tools/kerr_raytracer.py and assets/v3/tool-kerr-raytracer.js.
"""

from __future__ import annotations

import math
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
JS_PATH = ROOT / "assets" / "v3" / "tool-kerr-raytracer.js"
BUILDER_PATH = ROOT / "tools" / "site_pkg" / "tools" / "kerr_raytracer.py"


def kerr_isco(a: float) -> float:
    one_ma2 = max(1e-12, 1.0 - a * a)
    z1 = 1.0 + math.cbrt(one_ma2) * (math.cbrt(1.0 + a) + math.cbrt(1.0 - a))
    z2 = math.sqrt(3.0 * a * a + z1 * z1)
    return 3.0 + z2 - math.sqrt(max(0.0, (3.0 - z1) * (3.0 + z1 + 2.0 * z2)))


def bpt_circular_invariants(r: float, a: float) -> tuple[float, float, float]:
    """Return specific energy E, specific angular momentum L, and Omega_K for circular orbits."""
    x = math.sqrt(r)
    den = x * math.sqrt(x * x - 3.0 + 2.0 * a / x)
    energy = (x * x - 2.0 + a / x) / den
    ang_mom = (x ** 4 - 2.0 * a * x + a * a) / (x * den)
    omega = 1.0 / (x ** 3 + a)
    return energy, ang_mom, omega


def page_thorne_quadrature(r: float, a: float, n_bins: int = 2400) -> float:
    """Direct midpoint quadrature of Page & Thorne (1974) Eq. (11b) with sqrt(-g) = r."""
    r0 = kerr_isco(a)
    if r <= r0:
        return 0.0

    def dL_dr(rr: float) -> float:
        eps = 1e-6 * rr
        _, l_plus, _ = bpt_circular_invariants(rr + eps, a)
        _, l_minus, _ = bpt_circular_invariants(rr - eps, a)
        return (l_plus - l_minus) / (2.0 * eps)

    dr = (r - r0) / n_bins
    integral = 0.0
    for i in range(n_bins):
        rp = r0 + (i + 0.5) * dr
        e_p, l_p, om_p = bpt_circular_invariants(rp, a)
        integral += (e_p - om_p * l_p) * dL_dr(rp) * dr

    e_r, l_r, om_r = bpt_circular_invariants(r, a)
    d_om_dr = -1.5 * math.sqrt(r) / ((r ** 1.5 + a) ** 2)
    return (-d_om_dr / (((e_r - om_r * l_r) ** 2) * r)) * integral


def page_thorne_closed_form(r: float, a: float) -> float:
    """Closed-form Page & Thorne (1974) Eq. (15n) including smooth a -> 0 limit."""
    r0 = kerr_isco(a)
    if r <= r0:
        return 0.0
    x = math.sqrt(r)
    x0 = math.sqrt(r0)
    if abs(a) < 1e-7:
        s3 = math.sqrt(3.0)
        br0 = (x - x0) - 0.5 * s3 * math.log(((x - s3) / (x + s3)) * ((x0 + s3) / (x0 - s3)))
        return (3.0 / (2.0 * (x ** 4) * (x ** 3 - 3.0 * x))) * br0
    alpha = math.acos(max(-1.0, min(1.0, a))) / 3.0
    x1 = 2.0 * math.cos(alpha - math.pi / 3.0)
    x2 = 2.0 * math.cos(alpha + math.pi / 3.0)
    x3 = -2.0 * math.cos(alpha)
    br = (
        (x - x0)
        - 1.5 * a * math.log(x / x0)
        - (3.0 * (x1 - a) ** 2 / (x1 * (x1 - x2) * (x1 - x3))) * math.log((x - x1) / (x0 - x1))
        - (3.0 * (x2 - a) ** 2 / (x2 * (x2 - x1) * (x2 - x3))) * math.log((x - x2) / (x0 - x2))
        - (3.0 * (x3 - a) ** 2 / (x3 * (x3 - x1) * (x3 - x2))) * math.log((x - x3) / (x0 - x3))
    )
    return (3.0 / (2.0 * (x ** 4) * (x ** 3 - 3.0 * x + 2.0 * a))) * br


def integrate_kerr_ray(
    a: float,
    inc_deg: float,
    alpha: float,
    beta: float,
    h_base: float = 0.005,
    max_steps: int = 4000,
) -> dict[str, float | bool]:
    """Integrate a Kerr null geodesic in Mino time using RK4 in (u=1/r, mu=cos theta, phi)."""
    th0 = math.radians(inc_deg)
    st, ct = math.sin(th0), math.cos(th0)
    a2 = a * a
    r_plus = 1.0 + math.sqrt(max(0.0, 1.0 - a2))
    u_hor = 1.0 / (r_plus * 1.002)

    lam = -alpha * st
    eta = beta * beta + ct * ct * (alpha * alpha - a2)
    c2u = a2 - lam * lam - eta
    c3u = 2.0 * ((lam - a) * (lam - a) + eta)
    c4u = -a2 * eta
    c2m = -(eta + lam * lam - a2)
    c4m = -a2

    u, du = 0.0, 1.0
    m, dm = ct, beta * st
    phi = 0.0

    max_hu = 0.0
    max_hm = 0.0
    escaped = False
    captured = False
    u_max = 0.0

    for step in range(max_steps):
        h = h_base / (1.0 + 3.2 * u * u)

        def f_u(uu: float, duu: float) -> tuple[float, float]:
            return duu, uu * (c2u + uu * (1.5 * c3u + 2.0 * c4u * uu))

        def f_m(mm: float, dmm: float) -> tuple[float, float]:
            return dmm, mm * (c2m + 2.0 * c4m * mm * mm)

        k1u, k1du = f_u(u, du)
        k1m, k1dm = f_m(m, dm)

        k2u, k2du = f_u(u + 0.5 * h * k1u, du + 0.5 * h * k1du)
        k2m, k2dm = f_m(m + 0.5 * h * k1m, dm + 0.5 * h * k1dm)

        k3u, k3du = f_u(u + 0.5 * h * k2u, du + 0.5 * h * k2du)
        k3m, k3dm = f_m(m + 0.5 * h * k2m, dm + 0.5 * h * k2dm)

        k4u, k4du = f_u(u + h * k3u, du + h * k3du)
        k4m, k4dm = f_m(m + h * k3m, dm + h * k3dm)

        u_prev, m_prev, phi_prev = u, m, phi
        u += (h / 6.0) * (k1u + 2.0 * k2u + 2.0 * k3u + k4u)
        du += (h / 6.0) * (k1du + 2.0 * k2du + 2.0 * k3du + k4du)
        m += (h / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
        dm += (h / 6.0) * (k1dm + 2.0 * k2dm + 2.0 * k3dm + k4dm)

        um = 0.5 * (u_prev + u)
        mm = 0.5 * (m_prev + m)
        sin2m = max(1e-8, 1.0 - mm * mm)
        del_u = max(1e-8, 1.0 - 2.0 * um + a2 * um * um)
        dphi = lam / sin2m + (a * (2.0 * um - a * lam * um * um)) / del_u
        phi += h * dphi

        if u > u_max:
            u_max = u

        if step > 0 and u > 0.0:
            hu = abs(du * du - (1.0 + u * u * (c2u + u * (c3u + u * c4u))))
            hm = abs(dm * dm - (eta + m * m * (c2m + c4m * m * m)))
            if hu > max_hu:
                max_hu = hu
            if hm > max_hm:
                max_hm = hm

        if u >= u_hor:
            captured = True
            break
        if step > 2 and u <= 0.0 and du < 0.0:
            frac = u_prev / max(1e-15, u_prev - u)
            phi = phi_prev + frac * (phi - phi_prev)
            escaped = True
            break

    return {
        "phi": phi,
        "u_max": u_max,
        "max_hu": max_hu,
        "max_hm": max_hm,
        "escaped": escaped,
        "captured": captured,
    }


class TestKerrRaytracer(unittest.TestCase):
    def test_schwarzschild_equatorial_deflection_b50(self) -> None:
        """Equatorial Schwarzschild ray with b = 50 M must sweep phi = pi + 4/b within 1%."""
        b = 50.0
        res = integrate_kerr_ray(a=0.0, inc_deg=90.0, alpha=-b, beta=0.0, h_base=0.002, max_steps=6000)
        self.assertTrue(res["escaped"], "Ray with b = 50 M should escape back to infinity")
        self.assertFalse(res["captured"])
        expected = math.pi + 4.0 / b
        rel_err = abs(float(res["phi"]) - expected) / expected
        self.assertLess(
            rel_err,
            0.01,
            f"Schwarzschild b=50M sweep phi={res['phi']:.6f} deviates from pi+4/b={expected:.6f} by {rel_err:.4%}",
        )
        defl = float(res["phi"]) - math.pi
        defl_2pn = 4.0 / b + 15.0 * math.pi / (4.0 * b * b)
        self.assertLess(abs(defl - defl_2pn) / defl_2pn, 0.005)
        self.assertLess(float(res["max_hu"]), 1e-6)

    def test_schwarzschild_equatorial_deflection_b20(self) -> None:
        """Equatorial Schwarzschild ray with b = 20 M checks 2PN deflection and turning point."""
        b = 20.0
        res = integrate_kerr_ray(a=0.0, inc_deg=90.0, alpha=-b, beta=0.0, h_base=0.002, max_steps=6000)
        self.assertTrue(res["escaped"])
        expected_2pn = math.pi + 4.0 / b + 15.0 * math.pi / (4.0 * b * b)
        rel_err = abs(float(res["phi"]) - expected_2pn) / expected_2pn
        self.assertLess(rel_err, 0.005)
        self.assertLess(float(res["max_hu"]), 1e-6)

    def test_inclined_kerr_carter_and_null_invariants(self) -> None:
        """Inclined Kerr ray (a = 0.90, theta_0 = 52 deg) preserves both H_u and Carter H_mu."""
        res = integrate_kerr_ray(a=0.90, inc_deg=52.0, alpha=6.5, beta=4.0, h_base=0.005, max_steps=4000)
        self.assertTrue(res["escaped"])
        self.assertLess(float(res["max_hu"]), 1e-6, f"Null Hamiltonian residual too large: {res['max_hu']}")
        self.assertLess(float(res["max_hm"]), 1e-6, f"Carter polar residual too large: {res['max_hm']}")

    def test_kerr_isco_and_efficiency_analytic_limits(self) -> None:
        self.assertAlmostEqual(kerr_isco(0.0), 6.0, places=10)
        self.assertAlmostEqual(kerr_isco(0.998), 1.23697, delta=1e-3)
        max_eta_err = 0.0
        for a in (0.0, 0.5, 0.90, 0.94, 0.998):
            r0 = kerr_isco(a)
            e0, _, _ = bpt_circular_invariants(r0, a)
            eta_metric = 1.0 - e0
            eta_closed = 1.0 - math.sqrt(1.0 - 2.0 / (3.0 * r0))
            err = abs(eta_metric - eta_closed)
            max_eta_err = max(max_eta_err, err)
        print(f"kerr-raytracer Novikov-Thorne efficiency identity max err = {max_eta_err:.3e} (tol < 1e-14)")
        self.assertLess(max_eta_err, 1e-14)

    def test_page_thorne_flux_against_quadrature_and_zero_torque(self) -> None:
        """Closed-form Page-Thorne Eq. (15n) matches Eq. (11b) quadrature and vanishes at r <= r_ISCO."""
        max_rel = 0.0
        for a in (0.0, 0.5, 0.90, 0.998):
            r0 = kerr_isco(a)
            self.assertEqual(page_thorne_closed_form(r0, a), 0.0)
            self.assertEqual(page_thorne_closed_form(0.95 * r0, a), 0.0)
            for mult in (1.05, 1.45, 4.0, 12.0):
                r = r0 * mult
                fc = page_thorne_closed_form(r, a)
                fq = page_thorne_quadrature(r, a)
                self.assertGreater(fc, 0.0)
                rel = abs(fc - fq) / fq
                max_rel = max(max_rel, rel)
        # Continuous limit a -> 0 at r = 9 M
        cont_err = abs(page_thorne_closed_form(9.0, 0.0) - page_thorne_closed_form(9.0, 1e-6)) / page_thorne_closed_form(9.0, 0.0)
        print(f"kerr-raytracer Page-Thorne Eq(15n) vs quadrature max rel err = {max_rel:.3e}, a->0 cont rel = {cont_err:.3e}")
        self.assertLess(max_rel, 1e-6)
        self.assertLess(cont_err, 1e-5)

    def test_cunningham_redshift_from_boyer_lindquist_metric(self) -> None:
        """Verify Cunningham g = sqrt(1 - 3/r + 2a/r^1.5) / [(1 + a/r^1.5)(1 - lam*Omega_K)] from metric u^t."""
        max_g_rel = 0.0
        for a, lam in ((0.0, -3.5), (0.5, 1.2), (0.90, -2.4), (0.998, 1.5)):
            r = 1.5 * kerr_isco(a)
            r15 = r ** 1.5
            om = 1.0 / (r15 + a)
            inv_ut2 = (1.0 - 2.0 / r) + (4.0 * a * om) / r - (r * r + a * a + (2.0 * a * a) / r) * om * om
            ut = 1.0 / math.sqrt(inv_ut2)
            g_metric = 1.0 / (ut * (1.0 - lam * om))
            g_cunn = math.sqrt(1.0 - 3.0 / r + (2.0 * a) / r15) / ((1.0 + a / r15) * (1.0 - lam * om))
            rel = abs(g_metric - g_cunn) / g_cunn
            max_g_rel = max(max_g_rel, rel)
        print(f"kerr-raytracer Cunningham redshift vs BL metric max rel err = {max_g_rel:.3e} (tol < 1e-13)")
        self.assertLess(max_g_rel, 1e-13)

    def test_js_and_modular_builder_regression(self) -> None:
        js = JS_PATH.read_text("utf8")
        self.assertTrue(BUILDER_PATH.is_file(), "Missing tools/site_pkg/tools/kerr_raytracer.py")
        builder = BUILDER_PATH.read_text("utf8")
        self.assertIn("wb_tool_page(", builder)
        self.assertIn("var dphi = lam / sin2m + (a * (2.0 * um - a * lam * um * um)) / delU;", js)
        self.assertIn("function pageThorneFlux(", js)
        self.assertIn("var utFactor = 1.0 + a / r15;", js)
        self.assertIn("rHit > rIsco && rHit <= rOut", js)
        self.assertIn("g0 * g0 * g0 * g0", js)
        self.assertNotIn("Illustrative emissivity profile", js)


if __name__ == "__main__":
    unittest.main()

"""Independent reference tests for the Kerr black hole null geodesic raytracer.

Verifies:
1. Equatorial Schwarzschild deflection at b = 50 M matches Delta_phi = pi + 4/b within 1%.
2. Second-order post-Newtonian deflection at b = 20 M matches pi + 4/b + 15*pi/(4*b^2).
3. Radial null-Hamiltonian residual |H_u| and polar Carter-constant residual |H_mu|
   stay below 1e-6 along an inclined Kerr ray (a = 0.90, theta_0 = 52 deg).
4. Bardeen-Press-Teukolsky ISCO limits (a=0 -> 6M; a=0.998 -> ~1.237M).
5. Regression check that assets/v3/tool-kerr-raytracer.js implements the exact Mino-time
   azimuth equation without the spurious u^2 factor and labels its disk emission honestly.
"""

from __future__ import annotations

import math
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
JS_PATH = ROOT / "assets" / "v3" / "tool-kerr-raytracer.js"


def kerr_isco(a: float) -> float:
    one_ma2 = max(1e-12, 1.0 - a * a)
    z1 = 1.0 + math.cbrt(one_ma2) * (math.cbrt(1.0 + a) + math.cbrt(1.0 - a))
    z2 = math.sqrt(3.0 * a * a + z1 * z1)
    return 3.0 + z2 - math.sqrt(max(0.0, (3.0 - z1) * (3.0 + z1 + 2.0 * z2)))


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

        # Mino-time azimuth rate: dphi/dtau = lam/(1-m^2) + a*(2*u - a*lam*u^2)/(1 - 2*u + a^2*u^2)
        um = 0.5 * (u_prev + u)
        mm = 0.5 * (m_prev + m)
        sin2m = max(1e-8, 1.0 - mm * mm)
        del_u = max(1e-8, 1.0 - 2.0 * um + a2 * um * um)
        dphi = lam / sin2m + (a * (2.0 * um - a * lam * um * um)) / del_u
        phi += h * dphi

        if u > u_max:
            u_max = u

        # Null Hamiltonian residual H_u = du^2 - U(u) and polar Carter residual H_mu = dm^2 - Theta(m)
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
            # Linearly interpolate phi to the exact u = 0 crossing (r -> infinity)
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
        # Stronger check: deflection angle delta = phi - pi matches Einstein 4/b + 15*pi/(4*b^2)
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

    def test_kerr_isco_analytic_limits(self) -> None:
        self.assertAlmostEqual(kerr_isco(0.0), 6.0, places=10)
        self.assertAlmostEqual(kerr_isco(0.998), 1.23697, delta=1e-3)

    def test_js_implementation_has_exact_mino_azimuth_and_honest_emissivity(self) -> None:
        js = JS_PATH.read_text("utf8")
        self.assertNotIn("um * um * (lam / sin2m", js, "Spurious u^2 factor must be removed from dphi/dtau")
        self.assertIn(
            "var dphi = lam / sin2m + (a * (2.0 * um - a * lam * um * um)) / delU;",
            js,
            "Exact Mino-time azimuth equation missing from tool-kerr-raytracer.js",
        )
        self.assertNotIn("Page-Thorne", js.replace("not exact Page-Thorne 1974", ""))
        self.assertNotIn("Page–Thorne", js)
        self.assertIn("Illustrative emissivity profile", js)


if __name__ == "__main__":
    unittest.main()

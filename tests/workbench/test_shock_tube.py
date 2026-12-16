"""Reference tests for assets/v3/tool-shock-tube.js (1D Euler Riemann & MUSCL-HLLC)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-shock-tube.js"


def exact_riemann_star(rho_l: float, u_l: float, p_l: float,
                       rho_r: float, u_r: float, p_r: float, gamma: float = 1.4) -> dict[str, float]:
    g1, g2 = gamma - 1.0, gamma + 1.0
    z = g1 / (2.0 * gamma)
    c_l = math.sqrt(gamma * p_l / rho_l)
    c_r = math.sqrt(gamma * p_r / rho_r)

    def f_df(ps: float, rho_k: float, p_k: float, c_k: float) -> tuple[float, float]:
        if ps <= p_k:
            pr = ps / p_k
            return (2.0 * c_k / g1) * (pr ** z - 1.0), (1.0 / (rho_k * c_k)) * (pr ** (-(gamma + 1.0) / (2.0 * gamma)))
        a_k = 2.0 / (g2 * rho_k)
        b_k = (g1 / g2) * p_k
        qrt = math.sqrt(a_k / (ps + b_k))
        return (ps - p_k) * qrt, qrt * (1.0 - 0.5 * (ps - p_k) / (ps + b_k))

    ps = ((c_l + c_r - 0.5 * g1 * (u_r - u_l)) / (c_l / (p_l ** z) + c_r / (p_r ** z))) ** (1.0 / z)
    for _ in range(45):
        fl, dfl = f_df(ps, rho_l, p_l, c_l)
        fr, dfr = f_df(ps, rho_r, p_r, c_r)
        res = fl + fr + (u_r - u_l)
        if abs(res) < 1e-13 * max(1.0, c_l + c_r):
            break
        ps = max(1e-10, ps - res / (dfl + dfr))
    fl, _ = f_df(ps, rho_l, p_l, c_l)
    fr, _ = f_df(ps, rho_r, p_r, c_r)
    u_star = 0.5 * (u_l + u_r) + 0.5 * (fr - fl)
    rho_star_l = rho_l * ((ps / p_l) ** (1.0 / gamma)) if ps <= p_l else rho_l * (((ps / p_l) + g1 / g2) / ((ps / p_l) * (g1 / g2) + 1.0))
    rho_star_r = rho_r * (((ps / p_r) + g1 / g2) / ((ps / p_r) * (g1 / g2) + 1.0)) if ps > p_r else rho_r * ((ps / p_r) ** (1.0 / gamma))
    return {"p_star": ps, "u_star": u_star, "rho_star_l": rho_star_l, "rho_star_r": rho_star_r}


def euler_flux(rho: float, m: float, ene: float, gamma: float) -> tuple[float, float, float]:
    u = m / rho
    pr = max(1e-12, (gamma - 1.0) * (ene - 0.5 * m * u))
    return m, m * u + pr, u * (ene + pr)


def hllc_flux(rl: float, ml: float, el: float, rr: float, mr: float, er: float, gamma: float) -> tuple[float, float, float]:
    ul, ur = ml / rl, mr / rr
    pl = max(1e-12, (gamma - 1.0) * (el - 0.5 * ml * ul))
    pr = max(1e-12, (gamma - 1.0) * (er - 0.5 * mr * ur))
    cl, cr = math.sqrt(gamma * pl / rl), math.sqrt(gamma * pr / rr)
    sl, sr = min(ul - cl, ur - cr), max(ul + cl, ur + cr)
    if sl >= 0.0:
        return euler_flux(rl, ml, el, gamma)
    if sr <= 0.0:
        return euler_flux(rr, mr, er, gamma)
    ss = (pr - pl + rl * ul * (sl - ul) - rr * ur * (sr - ur)) / (rl * (sl - ul) - rr * (sr - ur))
    if ss >= 0.0:
        f0, f1, f2 = euler_flux(rl, ml, el, gamma)
        fac = rl * (sl - ul) / (sl - ss)
        us2 = fac * (el / rl + (ss - ul) * (ss + pl / (rl * (sl - ul))))
        return f0 + sl * (fac - rl), f1 + sl * (fac * ss - ml), f2 + sl * (us2 - el)
    f0, f1, f2 = euler_flux(rr, mr, er, gamma)
    fac = rr * (sr - ur) / (sr - ss)
    vs2 = fac * (er / rr + (ss - ur) * (ss + pr / (rr * (sr - ur))))
    return f0 + sr * (fac - rr), f1 + sr * (fac * ss - mr), f2 + sr * (vs2 - er)


def van_leer(a: float, b: float) -> float:
    return 0.0 if a * b <= 0.0 else (2.0 * a * b) / (a + b)


def minmod(a: float, b: float) -> float:
    return 0.0 if a * b <= 0.0 else (a if abs(a) < abs(b) else b)


def mc(a: float, b: float) -> float:
    c = 0.5 * (a + b)
    m = min(abs(2.0 * a), abs(2.0 * b), abs(c))
    return 0.0 if a * b <= 0.0 else (1.0 if a + b > 0 else -1.0) * m


def run_muscl_hancock_hllc(limiter_fn, n: int = 120, t_end: float = 0.15, gamma: float = 1.4, cfl: float = 0.45) -> tuple[list[float], float]:
    g1 = gamma - 1.0
    dx = 1.0 / n
    rho = [1.0 if (i + 0.5) * dx < 0.5 else 0.125 for i in range(n)]
    mom = [0.0] * n
    ene = [1.0 / g1 if (i + 0.5) * dx < 0.5 else 0.1 / g1 for i in range(n)]
    m0 = (sum(rho) * dx, sum(mom) * dx, sum(ene) * dx)
    bf = [0.0, 0.0, 0.0]
    t = 0.0
    while t < t_end - 1e-12:
        wr = rho[:]
        wu = [mom[i] / rho[i] for i in range(n)]
        wp = [max(1e-12, g1 * (ene[i] - 0.5 * mom[i] * wu[i])) for i in range(n)]
        smax = max(abs(wu[i]) + math.sqrt(gamma * wp[i] / wr[i]) for i in range(n))
        dt = min(cfl * dx / smax, t_end - t)
        hdtdx = 0.5 * dt / dx
        dr = [0.0] * n
        du = [0.0] * n
        dp = [0.0] * n
        for k in range(1, n - 1):
            dr[k] = limiter_fn(wr[k] - wr[k - 1], wr[k + 1] - wr[k])
            du[k] = limiter_fn(wu[k] - wu[k - 1], wu[k + 1] - wu[k])
            dp[k] = limiter_fn(wp[k] - wp[k - 1], wp[k + 1] - wp[k])
        r_l, m_l, e_l = [0.0] * n, [0.0] * n, [0.0] * n
        r_r, m_r, e_r = [0.0] * n, [0.0] * n, [0.0] * n
        for j in range(n):
            rc, uc, pc = wr[j], wu[j], wp[j]
            sr = -(uc * dr[j] + rc * du[j]) * hdtdx
            su = -(uc * du[j] + dp[j] / rc) * hdtdx
            sp = -(uc * dp[j] + gamma * pc * du[j]) * hdtdx
            rlv = max(1e-9, rc - 0.5 * dr[j] + sr)
            ulv = uc - 0.5 * du[j] + su
            plv = max(1e-9, pc - 0.5 * dp[j] + sp)
            r_l[j], m_l[j], e_l[j] = rlv, rlv * ulv, plv / g1 + 0.5 * rlv * ulv * ulv
            rrv = max(1e-9, rc + 0.5 * dr[j] + sr)
            urv = uc + 0.5 * du[j] + su
            prv = max(1e-9, pc + 0.5 * dp[j] + sp)
            r_r[j], m_r[j], e_r[j] = rrv, rrv * urv, prv / g1 + 0.5 * rrv * urv * urv
        fluxes = [euler_flux(rho[0], mom[0], ene[0], gamma)]
        for i in range(n - 1):
            fluxes.append(hllc_flux(r_r[i], m_r[i], e_r[i], r_l[i + 1], m_l[i + 1], e_l[i + 1], gamma))
        fluxes.append(euler_flux(rho[-1], mom[-1], ene[-1], gamma))
        for c in range(3):
            bf[c] += dt * (fluxes[0][c] - fluxes[-1][c])
        lam = dt / dx
        for i in range(n):
            rho[i] -= lam * (fluxes[i + 1][0] - fluxes[i][0])
            mom[i] -= lam * (fluxes[i + 1][1] - fluxes[i][1])
            ene[i] -= lam * (fluxes[i + 1][2] - fluxes[i][2])
        t += dt
    m1 = (sum(rho) * dx, sum(mom) * dx, sum(ene) * dx)
    cons_err = max(abs(m1[c] - (m0[c] + bf[c])) / max(1.0, abs(m0[c])) for c in range(3))
    return rho, cons_err


class TestShockTube(unittest.TestCase):
    def test_sod_exact_riemann_toro_table_4_1(self) -> None:
        """Exact Sod shock-tube star state matches Toro (2009) Table 4.1 to 5 significant digits."""
        st = exact_riemann_star(1.0, 0.0, 1.0, 0.125, 0.0, 0.1, 1.4)
        self.assertAlmostEqual(st["p_star"], 0.30313, places=4)
        self.assertAlmostEqual(st["u_star"], 0.92745, places=4)
        self.assertAlmostEqual(st["rho_star_l"], 0.42632, places=4)
        self.assertAlmostEqual(st["rho_star_r"], 0.26557, places=4)

    def test_conservative_fvm_mass_momentum_energy_invariant(self) -> None:
        """1D HLLC FVM conserves mass, momentum, and total energy to < 1e-13."""
        n = 120
        g = 1.4
        g1 = g - 1.0
        dx = 1.0 / n
        rho = [1.0 if (i + 0.5) * dx < 0.5 else 0.125 for i in range(n)]
        mom = [0.0] * n
        ene = [1.0 / g1 if (i + 0.5) * dx < 0.5 else 0.1 / g1 for i in range(n)]
        m0 = (sum(rho) * dx, sum(mom) * dx, sum(ene) * dx)
        bf = [0.0, 0.0, 0.0]
        t = 0.0
        while t < 0.15 - 1e-12:
            smax = max(abs(mom[i] / rho[i]) + math.sqrt(g * g1 * (ene[i] - 0.5 * mom[i] ** 2 / rho[i]) / rho[i]) for i in range(n))
            dt = min(0.45 * dx / smax, 0.15 - t)
            fluxes = [euler_flux(rho[0], mom[0], ene[0], g)]
            for i in range(n - 1):
                fluxes.append(hllc_flux(rho[i], mom[i], ene[i], rho[i + 1], mom[i + 1], ene[i + 1], g))
            fluxes.append(euler_flux(rho[-1], mom[-1], ene[-1], g))
            for c in range(3):
                bf[c] += dt * (fluxes[0][c] - fluxes[-1][c])
            lam = dt / dx
            for i in range(n):
                rho[i] -= lam * (fluxes[i + 1][0] - fluxes[i][0])
                mom[i] -= lam * (fluxes[i + 1][1] - fluxes[i][1])
                ene[i] -= lam * (fluxes[i + 1][2] - fluxes[i][2])
            t += dt
        m1 = (sum(rho) * dx, sum(mom) * dx, sum(ene) * dx)
        for c in range(3):
            self.assertLess(abs(m1[c] - (m0[c] + bf[c])) / max(1.0, abs(m0[c])), 1e-13)

    def test_muscl_hancock_conservation_and_tvd_across_limiters(self) -> None:
        """2nd-order MUSCL-Hancock HLLC conserves invariants < 1e-13 across van Leer, minmod, and MC."""
        profiles = {}
        for name, fn in (("vanleer", van_leer), ("minmod", minmod), ("mc", mc)):
            rho, err = run_muscl_hancock_hllc(fn)
            self.assertLess(err, 1e-13, f"Conservation failed for {name}: {err}")
            self.assertGreater(min(rho), 0.10, f"Undershoot in {name}")
            self.assertLess(max(rho), 1.02, f"Overshoot in {name}")
            profiles[name] = rho
        # MC and minmod must produce distinct reconstructions around the contact/shock
        l1_diff = sum(abs(a - b) for a, b in zip(profiles["mc"], profiles["minmod"])) / len(profiles["mc"])
        self.assertGreater(l1_diff, 1e-3)

    def test_slope_limiters(self) -> None:
        """Test slope limiters against known values."""
        self.assertEqual(minmod(1.0, 2.0), 1.0)
        self.assertEqual(minmod(-1.0, -2.0), -1.0)
        self.assertEqual(minmod(1.0, -2.0), 0.0)
        self.assertEqual(mc(1.0, 2.0), 1.5)
        self.assertEqual(mc(-1.0, -2.0), -1.5)
        self.assertAlmostEqual(van_leer(1.0, 2.0), 4.0 / 3.0, places=12)
        self.assertEqual(van_leer(1.0, -2.0), 0.0)

    def test_js_solvers_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function exactRiemannStar", src)
        self.assertIn("function hllcFlux", src)
        self.assertIn("function minmod", src)
        self.assertIn("function mc", src)
        self.assertIn("function getLimiter", src)
        self.assertIn('var limMap = { minmod: "minmod", mc: "MC", vanleer: "van Leer" }', src)


if __name__ == "__main__":
    unittest.main()

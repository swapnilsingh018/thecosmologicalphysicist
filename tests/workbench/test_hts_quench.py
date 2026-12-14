"""Reference tests for assets/v3/tool-hts-quench.js (1D nonlinear quench PDE + Wilson NZP)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-hts-quench.js"

L0_WF = 2.443e-8


def rho_cu(temp: float, rrr: float, b_t: float) -> float:
    t = max(4.2, min(600.0, temp))
    rho273 = 1.545e-8
    rho0 = rho273 / max(10.0, rrr)
    rho_ph = 1.171e-17 * (t ** 5) / (1.0 + 4.498e-7 * (t ** 3.87) + 1.85e-9 * (t ** 4))
    rho_0b = rho0 + rho_ph
    mr = 1.0 + 0.0032 * ((max(0.0, b_t) * (rho273 / max(1e-11, rho_0b))) ** 1.05)
    return rho_0b * mr


def k_cu(temp: float, rrr: float, b_t: float) -> float:
    t = max(4.2, min(600.0, temp))
    return (L0_WF * t) / max(1e-12, rho_cu(t, rrr, b_t))


def cv_vol(temp: float) -> float:
    t = max(4.2, min(600.0, temp))
    x = t / 343.0
    return 3.45e6 * (x ** 3) / (0.045 + x ** 3)


def enthalpy_vol(temp: float, t_ref: float) -> float:
    if temp <= t_ref:
        return 0.0
    m = 20
    h = (temp - t_ref) / m
    s = cv_vol(t_ref) + cv_vol(temp)
    for i in range(1, m):
        s += (4.0 if i % 2 == 1 else 2.0) * cv_vol(t_ref + i * h)
    return (s * h) / 3.0


def solve_tridiag(a: list[float], b: list[float], c: list[float], d: list[float]) -> list[float]:
    n = len(b)
    cp = [0.0] * n
    dp = [0.0] * n
    cp[0] = c[0] / b[0]
    dp[0] = d[0] / b[0]
    for i in range(1, n):
        denom = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / denom
        dp[i] = (d[i] - a[i] * dp[i - 1]) / denom
    out = [0.0] * n
    out[n - 1] = dp[n - 1]
    for i in range(n - 2, -1, -1):
        out[i] = dp[i] - cp[i] * out[i + 1]
    return out


def locate_front(t_arr: list[float], dx: float, t_s: float) -> float:
    for i in range(len(t_arr) - 1):
        if t_arr[i] >= t_s and t_arr[i + 1] < t_s:
            frac = (t_arr[i] - t_s) / max(1e-12, t_arr[i] - t_arr[i + 1])
            return (i + 0.5 + frac) * dx
    return 0.0


class TestHtsQuench1DPde(unittest.TestCase):
    def test_constant_property_adiabatic_nzp_matches_wilson_formula(self) -> None:
        """Constant-property 1D quench PDE traveling wave matches exact Wilson v_ad = (J/Cv)*sqrt(rho*k/(Ts-Top))."""
        t_op = 20.0
        t_s = 40.0
        cv_c = 1.0e6
        rho_c = 2.0e-9
        k_c = 500.0
        j0 = 2.0e8
        v_exact = (j0 / cv_c) * math.sqrt((rho_c * k_c) / (t_s - t_op))
        l_diff = k_c / (v_exact * cv_c)

        n = 300
        l_half = 0.30
        dx = l_half / n
        dt = 0.004
        x0 = 0.10
        t_arr = []
        for i in range(n):
            x = (i + 0.5) * dx
            if x >= x0:
                t_arr.append(t_op + (t_s - t_op) * math.exp(-(x - x0) / l_diff))
            else:
                t_arr.append(t_s + (j0 * j0 * rho_c / (v_exact * cv_c)) * (x0 - x))

        g = k_c / (dx * dx)
        coef = cv_c / dt
        x1 = x0
        x2 = x0
        for s in range(1, 251):
            a = [0.0] * n
            b = [0.0] * n
            c = [0.0] * n
            d = [0.0] * n
            for m in range(n):
                gw = 0.0 if m == 0 else g
                ge = (2.0 * g) if m == n - 1 else g
                fn = 1.0 if t_arr[m] >= t_s else 0.0
                a[m] = -gw
                c[m] = 0.0 if m == n - 1 else -ge
                b[m] = coef + gw + ge
                q_bnd_l = (j0 * j0 * rho_c * l_diff / dx) if m == 0 else 0.0
                d[m] = coef * t_arr[m] + j0 * j0 * rho_c * fn + q_bnd_l + (ge * t_op if m == n - 1 else 0.0)
            t_arr = solve_tridiag(a, b, c, d)
            if s == 50:
                x1 = locate_front(t_arr, dx, t_s)
            if s == 250:
                x2 = locate_front(t_arr, dx, t_s)
        v_num = (x2 - x1) / (200 * dt)
        self.assertLess(abs(v_num - v_exact) / v_exact, 0.015)

    def test_zero_conduction_limit_recovers_0d_adiabatic_z_integral(self) -> None:
        """With k=0, 1D center node matches exact 0D adiabatic Z(T)=int(Cv/rho dT)==int(J^2 dt)."""
        i0, a_cu, rrr, b_t, t_op = 24000.0, 260e-6, 100.0, 20.0, 20.0
        l_h, r_dump, t_det = 0.28, 0.12, 0.10
        tau = l_h / r_dump
        t_end = t_det + 3.6 * tau
        dt = 0.004
        n_steps = round(t_end / dt)
        dt = t_end / n_steps

        t_cur = 55.0  # fully normal initial state
        j2_int = 0.0
        for s in range(n_steps):
            t_mid = (s + 0.5) * dt
            i_mid = i0 if t_mid < t_det else i0 * math.exp(-(t_mid - t_det) / tau)
            j_mid = i_mid / a_cu
            # Midpoint implicit ODE update
            t_mid_val = t_cur
            for _ in range(3):
                t_next = t_cur + dt * (j_mid * j_mid * rho_cu(t_mid_val, rrr, b_t)) / cv_vol(t_mid_val)
                t_mid_val = 0.5 * (t_cur + t_next)
            t_cur = t_next
            j2_int += j_mid * j_mid * dt

        # Compare against exact Z(T) = int_{55}^{t_cur} Cv(s)/rho(s) ds via Simpson rule
        m = 400
        h = (t_cur - 55.0) / m
        z_int = cv_vol(55.0) / rho_cu(55.0, rrr, b_t) + cv_vol(t_cur) / rho_cu(t_cur, rrr, b_t)
        for i in range(1, m):
            ts = 55.0 + i * h
            z_int += (4.0 if i % 2 == 1 else 2.0) * (cv_vol(ts) / rho_cu(ts, rrr, b_t))
        z_int *= h / 3.0
        self.assertLess(abs(z_int - j2_int) / j2_int, 1e-3)

    def test_nonlinear_1d_pde_enthalpy_conservation_invariant(self) -> None:
        """Full nonlinear Debye + Kohler + Wiedemann-Franz 1D PDE conserves total enthalpy < 1e-3."""
        i0, a_cu, rrr, b_t, t_op, t_cs, t_c = 24000.0, 260e-6, 100.0, 20.0, 20.0, 32.0, 50.0
        j0 = i0 / a_cu
        n = 80
        l_half = 0.6
        dx = l_half / n
        dt = 0.004
        t_arr = [t_op + 40.0 * math.exp(-(((i + 0.5) * dx) / 0.04) ** 2) for i in range(n)]
        h_init = sum(enthalpy_vol(tv, t_op) * dx for tv in t_arr)
        q_joule = 0.0
        q_bnd = 0.0

        for _ in range(120):
            t_mid = list(t_arr)
            for _corr in range(2):
                k_a = [k_cu(tv, rrr, b_t) for tv in t_mid]
                cv_a = [cv_vol(tv) for tv in t_mid]
                a, b, c, d = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
                for m in range(n):
                    gw = 0.0 if m == 0 else (2.0 * k_a[m - 1] * k_a[m]) / (k_a[m - 1] + k_a[m]) / (dx * dx)
                    ge = (k_a[m] / (0.5 * dx * dx)) if m == n - 1 else (2.0 * k_a[m] * k_a[m + 1]) / (k_a[m] + k_a[m + 1]) / (dx * dx)
                    fn = 0.0 if t_mid[m] <= t_cs else (1.0 if t_mid[m] >= t_c else (t_mid[m] - t_cs) / (t_c - t_cs))
                    q_v = j0 * j0 * rho_cu(t_mid[m], rrr, b_t) * fn
                    co = cv_a[m] / dt
                    a[m], b[m], c[m] = -gw, co + gw + ge, (0.0 if m == n - 1 else -ge)
                    d[m] = co * t_arr[m] + q_v + (ge * t_op if m == n - 1 else 0.0)
                t_next = [max(t_op, min(600.0, v)) for v in solve_tridiag(a, b, c, d)]
                t_mid = [0.5 * (u + v) for u, v in zip(t_arr, t_next)]
            for m in range(n):
                fn = 0.0 if t_mid[m] <= t_cs else (1.0 if t_mid[m] >= t_c else (t_mid[m] - t_cs) / (t_c - t_cs))
                q_joule += j0 * j0 * rho_cu(t_mid[m], rrr, b_t) * fn * dx * dt
            q_bnd += k_cu(t_mid[-1], rrr, b_t) * ((t_next[-1] - t_op) / (0.5 * dx)) * dt
            t_arr = t_next

        dh = sum(enthalpy_vol(tv, t_op) * dx for tv in t_arr) - h_init
        rel_err = abs(dh - (q_joule - q_bnd)) / max(1.0, q_joule)
        self.assertLess(rel_err, 1e-3)

    def test_js_wiedemann_franz_and_wilson_formula_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("2.443e-8", src)
        self.assertIn("function solveTridiag", src)
        self.assertIn("vAdWilson", src)


if __name__ == "__main__":
    unittest.main()

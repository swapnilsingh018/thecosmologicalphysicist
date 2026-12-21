"""Reference tests for assets/v3/tool-pinn-checker.js (Dykstra + MAC Helmholtz-Hodge)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-pinn-checker.js"


def make_preset(kind: str):
    n = 24
    dx = 0.004
    t_floor = 18.0 if kind == "cryo_underflow" else 24.0
    psi = [[0.015 * math.sin(math.pi * (i - 0.5) / n) * math.sin(math.pi * (j - 0.5) / n)
            for i in range(n + 2)] for j in range(n + 2)]
    t_mat, u_mat, v_mat = [], [], []
    target_sum = 0.0
    for j in range(n):
        rt, ru, rv = [], [], []
        yn = (j + 0.5) / n
        for i in range(n):
            xn = (i + 0.5) / n
            spot = math.exp(-((xn - 0.55) ** 2 + (yn - 0.48) ** 2) / 0.055)
            t_true = (20.0 + 14.0 * spot + 4.0 * xn) if kind == "cryo_underflow" else (28.0 + 44.0 * spot + 9.0 * xn)
            target_sum += t_true
            u_true = (psi[j + 1][i + 1] - psi[j][i + 1]) / dx
            v_true = -(psi[j + 1][i + 1] - psi[j + 1][i]) / dx
            tv, uv, vv = t_true, u_true, v_true
            if kind == "cryo_underflow":
                tv = t_true - 26.5 * math.exp(-((xn - 0.14) ** 2 + (yn - 0.18) ** 2) / 0.032) + 3.1 * spot
                uv = u_true + 0.06 * math.sin(2.0 * math.pi * xn)
            elif kind == "mhd_div":
                tv = t_true - 1.8 * math.sin(2.0 * math.pi * xn)
                uv = u_true + 0.48 * math.sin(3.0 * math.pi * xn) * math.sin(2.0 * math.pi * yn)
                vv = v_true + 0.42 * math.cos(2.0 * math.pi * xn) * math.sin(3.0 * math.pi * yn)
            rt.append(tv)
            ru.append(uv)
            rv.append(vv)
        t_mat.append(rt)
        u_mat.append(ru)
        v_mat.append(rv)
    return {"n": n, "dx": dx, "t_floor": t_floor, "target_sum": target_sum, "T": t_mat, "u": u_mat, "v": v_mat}


def mac_div_inf(u: list[list[float]], v: list[list[float]], dx: float) -> float:
    ny, nx = len(u), len(u[0])
    mx = 0.0
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            d = abs((u[j][i] - u[j][i - 1]) / dx + (v[j][i] - v[j - 1][i]) / dx)
            if d > mx:
                mx = d
    return mx


def run_projection(fld: dict) -> dict:
    ny, nx = len(fld["T"]), len(fld["T"][0])
    n_tot = ny * nx
    dx = fld["dx"]
    tp = [row[:] for row in fld["T"]]
    p1 = [[0.0] * nx for _ in range(ny)]
    p2 = [[0.0] * nx for _ in range(ny)]
    for _ in range(28):
        for j in range(ny):
            for i in range(nx):
                y = tp[j][i] + p1[j][i]
                proj = fld["t_floor"] if y < fld["t_floor"] else y
                p1[j][i] = y - proj
                tp[j][i] = proj
        cur_sum = 0.0
        for j in range(ny):
            for i in range(nx):
                tp[j][i] += p2[j][i]
                cur_sum += tp[j][i]
        shift = (fld["target_sum"] - cur_sum) / n_tot
        for j in range(ny):
            for i in range(nx):
                before = tp[j][i]
                after = before + shift
                p2[j][i] = before - after
                tp[j][i] = after

    res_sum = fld["target_sum"] - sum(sum(r) for r in tp)
    free_cnt = sum(1 for j in range(ny) for i in range(nx) if tp[j][i] > fld["t_floor"] + 1e-6)
    if free_cnt > 0:
        corr = res_sum / free_cnt
        for j in range(ny):
            for i in range(nx):
                if tp[j][i] > fld["t_floor"] + 1e-6:
                    tp[j][i] += corr

    up = [row[:] for row in fld["u"]]
    vp = [row[:] for row in fld["v"]]
    phi = [[0.0] * nx for _ in range(ny)]
    rhs = [[0.0] * nx for _ in range(ny)]
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            rhs[j][i] = (up[j][i] - up[j][i - 1]) / dx + (vp[j][i] - vp[j - 1][i]) / dx
    h2 = dx * dx
    omega = 1.72
    for _ in range(420):
        for j in range(1, ny - 1):
            for i in range(1, nx - 1):
                gs = 0.25 * (phi[j][i + 1] + phi[j][i - 1] + phi[j + 1][i] + phi[j - 1][i] - h2 * rhs[j][i])
                phi[j][i] = (1.0 - omega) * phi[j][i] + omega * gs
    for j in range(ny - 1):
        for i in range(nx - 1):
            up[j][i] -= (phi[j][i + 1] - phi[j][i]) / dx
            vp[j][i] -= (phi[j + 1][i] - phi[j][i]) / dx
    return {
        "sum_err": abs(sum(sum(r) for r in tp) - fld["target_sum"]),
        "min_t": min(min(r) for r in tp),
        "pre_div": mac_div_inf(fld["u"], fld["v"], dx),
        "post_div": mac_div_inf(up, vp, dx),
    }


def make_taylor_green(n: int = 24) -> dict:
    dx = 1.0 / n
    psi = [
        [(1.0 / math.pi) * math.sin(math.pi * (i - 0.5) / n) * math.sin(math.pi * (j - 0.5) / n) for i in range(n + 2)]
        for j in range(n + 2)
    ]
    l_int = max(dx, (n - 1) * dx)
    k2 = (2.0 * math.pi) / l_int
    amp = 0.08
    t_mat, u_mat, v_mat, phi_exact = [], [], [], []
    target_sum = 0.0
    for j in range(n):
        rt, ru, rv, rp = [], [], [], []
        yc = (j + 0.5) * dx
        yn = (j + 1.0) * dx
        syc = yc - 0.5 * dx
        syn = yn - 0.5 * dx
        for i in range(n):
            xc = (i + 0.5) * dx
            xe = (i + 1.0) * dx
            sxc = xc - 0.5 * dx
            sxe = xe - 0.5 * dx
            p_val = amp * math.sin(k2 * sxc) * math.sin(k2 * syc)
            t_true = 45.0 + 18.0 * math.cos(2.0 * math.pi * xc) * math.cos(2.0 * math.pi * yc)
            target_sum += t_true
            u_true = (psi[j + 1][i + 1] - psi[j][i + 1]) / dx
            v_true = -(psi[j + 1][i + 1] - psi[j + 1][i]) / dx
            du = amp * k2 * math.cos(k2 * sxe) * math.sin(k2 * syc)
            dv = amp * k2 * math.sin(k2 * sxc) * math.cos(k2 * syn)
            rt.append(t_true - 2.4 * math.sin(math.pi * xc) * math.sin(math.pi * yc))
            ru.append(u_true + du)
            rv.append(v_true + dv)
            rp.append(p_val)
        t_mat.append(rt)
        u_mat.append(ru)
        v_mat.append(rv)
        phi_exact.append(rp)
    return {
        "n": n,
        "dx": dx,
        "t_floor": 24.0,
        "target_sum": target_sum,
        "T": t_mat,
        "u": u_mat,
        "v": v_mat,
        "phi_exact": phi_exact,
    }


def run_projection_with_diagnostics(fld: dict) -> dict:
    ny, nx = len(fld["u"]), len(fld["u"][0])
    dx = fld["dx"]
    up = [row[:] for row in fld["u"]]
    vp = [row[:] for row in fld["v"]]
    phi = [[0.0] * nx for _ in range(ny)]
    rhs = [[0.0] * nx for _ in range(ny)]
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            rhs[j][i] = (up[j][i] - up[j][i - 1]) / dx + (vp[j][i] - vp[j - 1][i]) / dx
    h2 = dx * dx
    omega = 1.72
    max_iter = max(420, min(1800, ny * ny * 2))
    for k in range(1, max_iter + 1):
        for j in range(1, ny - 1):
            for i in range(1, nx - 1):
                gs = 0.25 * (phi[j][i + 1] + phi[j][i - 1] + phi[j + 1][i] + phi[j - 1][i] - h2 * rhs[j][i])
                phi[j][i] = (1.0 - omega) * phi[j][i] + omega * gs
        if k % 20 == 0:
            res_inf = max(
                abs((phi[j][i + 1] + phi[j][i - 1] + phi[j + 1][i] + phi[j - 1][i] - 4.0 * phi[j][i]) / h2 - rhs[j][i])
                for j in range(1, ny - 1)
                for i in range(1, nx - 1)
            )
            if res_inf < 1e-12 and k >= 60:
                break
    res_inf = max(
        abs((phi[j][i + 1] + phi[j][i - 1] + phi[j + 1][i] + phi[j - 1][i] - 4.0 * phi[j][i]) / h2 - rhs[j][i])
        for j in range(1, ny - 1)
        for i in range(1, nx - 1)
    )
    for j in range(ny - 1):
        for i in range(nx - 1):
            up[j][i] -= (phi[j][i + 1] - phi[j][i]) / dx
            vp[j][i] -= (phi[j + 1][i] - phi[j][i]) / dx
    phi_l2 = math.sqrt(
        sum((phi[j][i] - fld["phi_exact"][j][i]) ** 2 for j in range(1, ny - 1) for i in range(1, nx - 1))
        / max(1, (ny - 2) * (nx - 2))
    )
    return {"post_div": mac_div_inf(up, vp, dx), "poisson_res": res_inf, "phi_l2": phi_l2}


class TestPinnChecker(unittest.TestCase):
    def test_exact_streamfunction_is_divergence_free_limit(self) -> None:
        """Exact staggered MAC curl of streamfunction has zero discrete divergence."""
        fld = make_preset("clean_fvm")
        self.assertLess(mac_div_inf(fld["u"], fld["v"], fld["dx"]), 1e-12)

    def test_dykstra_and_helmholtz_hodge_invariants(self) -> None:
        """Projection restores First-Law sum, positivity T>=T_floor, and MAC div->0."""
        cryo = run_projection(make_preset("cryo_underflow"))
        self.assertLess(cryo["sum_err"], 1e-10)
        self.assertGreaterEqual(cryo["min_t"], 18.0 - 1e-9)

        mhd = run_projection(make_preset("mhd_div"))
        self.assertGreater(mhd["pre_div"], 1.0)
        self.assertLess(mhd["post_div"], 1e-10)
        self.assertLess(mhd["sum_err"], 1e-10)

    def test_taylor_green_helmholtz_hodge_and_second_order_convergence(self) -> None:
        """Taylor-Green vortex projection achieves MAC div < 1e-10, Poisson residual < 1e-10, and O(h^2) order."""
        rows = []
        for n in (12, 16, 24, 32):
            fld = make_taylor_green(n)
            diag = run_projection_with_diagnostics(fld)
            self.assertLess(diag["post_div"], 1e-10, f"MAC div too high at N={n}: {diag}")
            self.assertLess(diag["poisson_res"], 1e-10, f"Poisson residual too high at N={n}: {diag}")
            rows.append((1.0 / (n - 1), diag["phi_l2"]))
        order_p = math.log(rows[1][1] / rows[-1][1]) / math.log(rows[1][0] / rows[-1][0])
        self.assertGreater(order_p, 1.90, f"Expected O(h^2) convergence, got p={order_p:.3f}")
        self.assertLess(order_p, 2.15, f"Expected O(h^2) convergence, got p={order_p:.3f}")

    def test_js_projection_parameters_and_builder_module_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("omega = 1.72", src)
        self.assertIn("macDivInf", src)
        self.assertIn("makeTaylorGreenField", src)
        self.assertIn("runTaylorGreenConvergence", src)
        self.assertTrue((REPO_ROOT / "tools" / "site_pkg" / "tools" / "pinn_checker.py").exists())


if __name__ == "__main__":
    unittest.main()

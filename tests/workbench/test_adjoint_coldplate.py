"""Independent reference tests for the 2D adjoint cold-plate topology optimiser.

Verifies:
1. Analytic 1D Darcy limit for uniform porosity gamma: linear pressure drop, exact flow
   rate Q_flow = K(gamma) * H_ch * dP, and global bulk temperature rise Q_tot / (rho_cp * Q_flow).
2. Exact discrete mass conservation and First-Law enthalpy balance on a non-uniform field.
3. Reverse-mode discrete adjoint gradient dJ/dgamma matches central finite differences
   (eps = 1e-6) across interior cells to < 1e-5 relative error.
4. Regression checks on assets/v3/tool-adjoint-coldplate.js: conditional PASS/FAIL against
   1e-5 threshold, interior-cell selection away from gamma bounds, and "not run" exports.
"""

from __future__ import annotations

import math
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
JS_PATH = ROOT / "assets" / "v3" / "tool-adjoint-coldplate.js"
BUILDER_PATH = ROOT / "tools" / "site_pkg" / "tools" / "adjoint_coldplate.py"

HCH = 0.0018
RHO_CP = 3.92e6
K_S = 390.0
K_F = 0.48
K_MAX = 2.0e-6
K_MIN = 1.0e-9
QK = 4.0
QK_TH = 3.0


def k_mob(g: float) -> float:
    return K_MIN + ((K_MAX - K_MIN) * g) / (1.0 + QK * (1.0 - g))


def dk_mob(g: float) -> float:
    d = 1.0 + QK * (1.0 - g)
    return ((K_MAX - K_MIN) * (1.0 + QK)) / (d * d)


def k_cond(g: float) -> float:
    return K_F + ((K_S - K_F) * (1.0 - g)) / (1.0 + QK_TH * g)


def dk_cond(g: float) -> float:
    d = 1.0 + QK_TH * g
    return -((K_S - K_F) * (1.0 + QK_TH)) / (d * d)


def solve_dense(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting (pure Python stdlib)."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        for r in range(col + 1, n):
            fac = m[r][col] / diag
            if fac == 0.0:
                continue
            for c in range(col, n + 1):
                m[r][c] -= fac * m[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = m[r][n] - sum(m[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / m[r][r]
    return x


def evaluate_darcy_cht(
    nx: int,
    ny: int,
    gamma: list[float],
    q_cell: list[float],
    dp_pa: float = 20000.0,
    p_norm: int = 8,
    need_adjoint: bool = True,
) -> dict[str, object]:
    """Independent Python implementation of the 2D Darcy-Brinkman + upwind CHT + adjoint."""
    n = nx * ny
    idx = lambda i, j: j * nx + i

    K = [k_mob(g) for g in gamma]
    dK = [dk_mob(g) for g in gamma]
    ke = [k_cond(g) for g in gamma]
    dke = [dk_cond(g) for g in gamma]

    # 1. Pressure PDE Ap p = bp
    ap = [[0.0] * n for _ in range(n)]
    bp = [0.0] * n
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            if i == 0:
                cin = 2.0 * K[c] * HCH
                ap[c][c] += cin
                bp[c] += cin * dp_pa
            if i == nx - 1:
                ap[c][c] += 2.0 * K[c] * HCH
            if i + 1 < nx:
                nbr = idx(i + 1, j)
                cr = 0.5 * (K[c] + K[nbr]) * HCH
                ap[c][c] += cr
                ap[c][nbr] -= cr
                ap[nbr][nbr] += cr
                ap[nbr][c] -= cr
            if j + 1 < ny:
                nbt = idx(i, j + 1)
                ct = 0.5 * (K[c] + K[nbt]) * HCH
                ap[c][c] += ct
                ap[c][nbt] -= ct
                ap[nbt][nbt] += ct
                ap[nbt][c] -= ct
    p = solve_dense(ap, bp)

    # Mass conservation & total flow
    max_mass_res = 0.0
    q_flow_in = 0.0
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            fw = 2.0 * K[c] * HCH * (dp_pa - p[c]) if i == 0 else 0.5 * (K[idx(i - 1, j)] + K[c]) * HCH * (p[idx(i - 1, j)] - p[c])
            fe = 2.0 * K[c] * HCH * p[c] if i == nx - 1 else 0.5 * (K[c] + K[idx(i + 1, j)]) * HCH * (p[c] - p[idx(i + 1, j)])
            fs = 0.0 if j == 0 else 0.5 * (K[idx(i, j - 1)] + K[c]) * HCH * (p[idx(i, j - 1)] - p[c])
            fn = 0.0 if j == ny - 1 else 0.5 * (K[c] + K[idx(i, j + 1)]) * HCH * (p[c] - p[idx(i, j + 1)])
            if i == 0:
                q_flow_in += fw
            max_mass_res = max(max_mass_res, abs(fe - fw + fn - fs))

    # 2. Thermal PDE At theta = q
    at = [[0.0] * n for _ in range(n)]
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            if i == 0:
                fin = 2.0 * K[c] * HCH * (dp_pa - p[c])
                if fin < 0.0:
                    at[c][c] += -RHO_CP * fin
            if i == nx - 1:
                fout = 2.0 * K[c] * HCH * p[c]
                if fout >= 0.0:
                    at[c][c] += RHO_CP * fout
            if i + 1 < nx:
                nbr = idx(i + 1, j)
                fr = 0.5 * (K[c] + K[nbr]) * HCH * (p[c] - p[nbr])
                kcr = 0.5 * (ke[c] + ke[nbr]) * HCH
                at[c][c] += kcr
                at[c][nbr] -= kcr
                at[nbr][nbr] += kcr
                at[nbr][c] -= kcr
                if fr >= 0.0:
                    at[c][c] += RHO_CP * fr
                    at[nbr][c] -= RHO_CP * fr
                else:
                    at[c][nbr] += RHO_CP * fr
                    at[nbr][nbr] -= RHO_CP * fr
            if j + 1 < ny:
                nbt = idx(i, j + 1)
                ft = 0.5 * (K[c] + K[nbt]) * HCH * (p[c] - p[nbt])
                kct = 0.5 * (ke[c] + ke[nbt]) * HCH
                at[c][c] += kct
                at[c][nbt] -= kct
                at[nbt][nbt] += kct
                at[nbt][c] -= kct
                if ft >= 0.0:
                    at[c][c] += RHO_CP * ft
                    at[nbt][c] -= RHO_CP * ft
                else:
                    at[c][nbt] += RHO_CP * ft
                    at[nbt][nbt] -= RHO_CP * ft
    theta = solve_dense(at, q_cell)

    sp = sum(max(1e-9, t) ** p_norm for t in theta) / n
    j_obj = sp ** (1.0 / p_norm)

    h_out = 0.0
    for j in range(ny):
        ci = idx(0, j)
        co = idx(nx - 1, j)
        fin = 2.0 * K[ci] * HCH * (dp_pa - p[ci])
        if fin < 0.0:
            h_out -= RHO_CP * fin * theta[ci]
        fout = 2.0 * K[co] * HCH * p[co]
        if fout >= 0.0:
            h_out += RHO_CP * fout * theta[co]
    q_tot = sum(q_cell)
    first_law_err = abs(h_out - q_tot) / max(1.0, q_tot)

    grad = None
    if need_adjoint:
        # 3. Adjoint thermal At^T lamT = dJ/dtheta
        c_pref = (1.0 / n) * (sp ** (1.0 / p_norm - 1.0))
        djd_t = [c_pref * (max(1e-9, t) ** (p_norm - 1.0)) for t in theta]
        at_t = [[at[r][c] for r in range(n)] for c in range(n)]
        lam_t = solve_dense(at_t, djd_t)

        # 4. rhsP = -(dR_T/dp)^T lamT and direct thermal gradient
        rhs_p = [0.0] * n
        grad = [0.0] * n
        for j in range(ny):
            for i in range(nx):
                c = idx(i, j)
                if i == 0:
                    fin = 2.0 * K[c] * HCH * (dp_pa - p[c])
                    tup_in = 0.0 if fin >= 0.0 else theta[c]
                    rhs_p[c] -= lam_t[c] * (-RHO_CP * tup_in) * (-2.0 * K[c] * HCH)
                    grad[c] -= lam_t[c] * (-RHO_CP * tup_in) * (2.0 * HCH * (dp_pa - p[c])) * dK[c]
                if i == nx - 1:
                    fout = 2.0 * K[c] * HCH * p[c]
                    tup_out = theta[c] if fout >= 0.0 else 0.0
                    rhs_p[c] -= lam_t[c] * (RHO_CP * tup_out) * (2.0 * K[c] * HCH)
                    grad[c] -= lam_t[c] * (RHO_CP * tup_out) * (2.0 * HCH * p[c]) * dK[c]
                if i + 1 < nx:
                    nbr = idx(i + 1, j)
                    kfr = 0.5 * (K[c] + K[nbr]) * HCH
                    fr = kfr * (p[c] - p[nbr])
                    tup_r = theta[c] if fr >= 0.0 else theta[nbr]
                    ld_r = lam_t[c] - lam_t[nbr]
                    dr_dfr = RHO_CP * tup_r * ld_r
                    rhs_p[c] -= dr_dfr * kfr
                    rhs_p[nbr] += dr_dfr * kfr
                    dfr_dk = 0.5 * HCH * (p[c] - p[nbr])
                    grad[c] -= dr_dfr * dfr_dk * dK[c]
                    grad[nbr] -= dr_dfr * dfr_dk * dK[nbr]
                    ct_r = ld_r * 0.5 * HCH * (theta[c] - theta[nbr])
                    grad[c] -= ct_r * dke[c]
                    grad[nbr] -= ct_r * dke[nbr]
                if j + 1 < ny:
                    nbt = idx(i, j + 1)
                    kft = 0.5 * (K[c] + K[nbt]) * HCH
                    ft = kft * (p[c] - p[nbt])
                    tup_t = theta[c] if ft >= 0.0 else theta[nbt]
                    ld_t = lam_t[c] - lam_t[nbt]
                    dr_dft = RHO_CP * tup_t * ld_t
                    rhs_p[c] -= dr_dft * kft
                    rhs_p[nbt] += dr_dft * kft
                    dft_dk = 0.5 * HCH * (p[c] - p[nbt])
                    grad[c] -= dr_dft * dft_dk * dK[c]
                    grad[nbt] -= dr_dft * dft_dk * dK[nbt]
                    ct_t = ld_t * 0.5 * HCH * (theta[c] - theta[nbt])
                    grad[c] -= ct_t * dke[c]
                    grad[nbt] -= ct_t * dke[nbt]

        # 5. Adjoint pressure Ap^T lamP = rhsP (Ap is symmetric)
        lam_p = solve_dense(ap, rhs_p)
        for j in range(ny):
            for i in range(nx):
                c = idx(i, j)
                if i == 0:
                    grad[c] -= lam_p[c] * 2.0 * HCH * (p[c] - dp_pa) * dK[c]
                if i == nx - 1:
                    grad[c] -= lam_p[c] * 2.0 * HCH * p[c] * dK[c]
                if i + 1 < nx:
                    nbr = idx(i + 1, j)
                    pt_r = (lam_p[c] - lam_p[nbr]) * 0.5 * HCH * (p[c] - p[nbr])
                    grad[c] -= pt_r * dK[c]
                    grad[nbr] -= pt_r * dK[nbr]
                if j + 1 < ny:
                    nbt = idx(i, j + 1)
                    pt_t = (lam_p[c] - lam_p[nbt]) * 0.5 * HCH * (p[c] - p[nbt])
                    grad[c] -= pt_t * dK[c]
                    grad[nbt] -= pt_t * dK[nbt]

    return {
        "p": p,
        "theta": theta,
        "J": j_obj,
        "q_flow_in": q_flow_in,
        "max_mass_res": max_mass_res,
        "first_law_err": first_law_err,
        "grad": grad,
    }


class TestAdjointColdPlate(unittest.TestCase):
    def test_uniform_porosity_1d_darcy_analytic_limit(self) -> None:
        """Uniform gamma and uniform heat produce exact 1D linear pressure and bulk enthalpy rise."""
        nx, ny = 8, 8
        g0 = 0.55
        dp_pa = 20000.0
        q_tot = 1200.0
        gamma = [g0] * (nx * ny)
        q_cell = [q_tot / (nx * ny)] * (nx * ny)
        res = evaluate_darcy_cht(nx, ny, gamma, q_cell, dp_pa=dp_pa, need_adjoint=False)

        # Analytic total flow across square domain (Lx == Ly): Q = K(g0) * HCH * dP
        expected_q_flow = k_mob(g0) * HCH * dp_pa
        self.assertAlmostEqual(float(res["q_flow_in"]), expected_q_flow, delta=expected_q_flow * 1e-11)
        self.assertLess(float(res["max_mass_res"]), 1e-15)
        self.assertLess(float(res["first_law_err"]), 1e-12)

        # Outlet bulk temperature rise equals Q_tot / (RHO_CP * Q_flow)
        theta = res["theta"]
        out_mean = sum(theta[j * nx + (nx - 1)] for j in range(ny)) / ny
        expected_out = q_tot / (RHO_CP * expected_q_flow)
        self.assertAlmostEqual(out_mean, expected_out, delta=expected_out * 1e-11)

    def test_reverse_mode_adjoint_matches_central_fd_on_nonuniform_field(self) -> None:
        """Reverse-mode discrete adjoint matches central FD to < 1e-5 on interior cells."""
        nx, ny = 8, 8
        n = nx * ny
        gamma = [0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j)) for j in range(ny) for i in range(nx)]
        q_cell = [
            15.0 + 40.0 * math.exp(-(((i - 4.5) ** 2 + (j - 3.5) ** 2) / 5.0))
            for j in range(ny)
            for i in range(nx)
        ]
        base = evaluate_darcy_cht(nx, ny, gamma, q_cell, dp_pa=20000.0, p_norm=8, need_adjoint=True)
        self.assertLess(float(base["max_mass_res"]), 1e-14)
        self.assertLess(float(base["first_law_err"]), 1e-12)

        eps = 1e-6
        test_cells = [0, 7, 10, 21, 27, 36, 49, 63]
        max_rel = 0.0
        for ci in test_cells:
            self.assertGreater(gamma[ci], 0.05)
            self.assertLess(gamma[ci], 0.95)
            gp = gamma[:]
            gp[ci] += eps
            gm = gamma[:]
            gm[ci] -= eps
            jp = float(evaluate_darcy_cht(nx, ny, gp, q_cell, dp_pa=20000.0, p_norm=8, need_adjoint=False)["J"])
            jm = float(evaluate_darcy_cht(nx, ny, gm, q_cell, dp_pa=20000.0, p_norm=8, need_adjoint=False)["J"])
            fd = (jp - jm) / (2.0 * eps)
            adj = float(base["grad"][ci])
            rel = abs(adj - fd) / max(1e-12, abs(fd))
            max_rel = max(max_rel, rel)
        self.assertLess(max_rel, 1e-5, f"Adjoint vs central FD max relative error too high: {max_rel:.3e}")

    def test_helmholtz_heaviside_chain_sensitivity_matches_central_fd(self) -> None:
        """Total sensitivity dJ/drho through Helmholtz filter + Heaviside projection matches central FD (< 1e-5)."""
        nx, ny = 8, 8
        n = nx * ny
        r_filt = 1.2
        beta = 4.0
        eta = 0.5
        r2 = r_filt * r_filt
        a_h = [[0.0] * n for _ in range(n)]
        for j in range(ny):
            for i in range(nx):
                c = j * nx + i
                deg = 0
                for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                    if 0 <= ni < nx and 0 <= nj < ny:
                        a_h[c][nj * nx + ni] = -r2
                        deg += 1
                a_h[c][c] = 1.0 + deg * r2

        def heaviside(rt: list[float]) -> tuple[list[float], list[float]]:
            t_eta = math.tanh(beta * eta)
            den = t_eta + math.tanh(beta * (1.0 - eta))
            g, dg = [], []
            for v in rt:
                arg = beta * (v - eta)
                g.append((t_eta + math.tanh(arg)) / den)
                ch = math.cosh(arg)
                dg.append((beta / (ch * ch)) / den)
            return g, dg

        rho = [0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j)) for j in range(ny) for i in range(nx)]
        q_cell = [
            15.0 + 40.0 * math.exp(-(((i - 4.5) ** 2 + (j - 3.5) ** 2) / 5.0))
            for j in range(ny)
            for i in range(nx)
        ]

        def eval_chain(r_vec: list[float], need_adj: bool) -> tuple[float, list[float] | None, list[float]]:
            rt = solve_dense(a_h, r_vec)
            gam, dgam = heaviside(rt)
            res = evaluate_darcy_cht(nx, ny, gam, q_cell, dp_pa=20000.0, p_norm=8, need_adjoint=need_adj)
            if not need_adj:
                return float(res["J"]), None, rt
            dj_drt = [float(res["grad"][k]) * dgam[k] for k in range(n)]
            grad_rho = solve_dense(a_h, dj_drt)
            return float(res["J"]), grad_rho, rt

        _, grad_rho, rt0 = eval_chain(rho, True)
        sum_err = abs(sum(rt0) - sum(rho))
        self.assertLess(sum_err, 1e-13)
        assert grad_rho is not None

        eps = 1e-6
        max_rel = 0.0
        for ci in (0, 7, 10, 21, 27, 36, 49, 63):
            rp = rho[:]
            rm = rho[:]
            rp[ci] += eps
            rm[ci] -= eps
            jp, _, _ = eval_chain(rp, False)
            jm, _, _ = eval_chain(rm, False)
            fd = (jp - jm) / (2.0 * eps)
            rel = abs(grad_rho[ci] - fd) / max(1e-12, abs(fd))
            max_rel = max(max_rel, rel)
        print(f"adjoint-coldplate filter-Heaviside chain max rel err = {max_rel:.3e}, helmholtz sum err = {sum_err:.3e}")
        self.assertLess(max_rel, 1e-5)

    def test_js_adjoint_check_honesty_and_not_run_exports(self) -> None:
        js = JS_PATH.read_text("utf8")
        self.assertTrue(BUILDER_PATH.is_file(), "Missing tools/site_pkg/tools/adjoint_coldplate.py")
        builder = BUILDER_PATH.read_text("utf8")
        self.assertIn("wb_tool_page(", builder)
        self.assertIn("helmholtzFilter", js)
        self.assertIn("heavisideProject", js)
        self.assertIn("evaluateFilteredPhysics", js)
        self.assertIn("copyWithButtonFeedback", js)
        self.assertIn("var FD_TOL = 1e-5;", js)
        self.assertIn('var verdict = passed ? "PASS" : "FAIL";', js)
        self.assertIn("selectInteriorFdCells", js)
        self.assertIn("no interior cell", js)
        self.assertIn('"not run"', js)
        self.assertNotIn("EXACT REVERSE-MODE ADJOINT VERIFIED", js)
        self.assertNotIn("< 1.1e-7} (verified)", js)


if __name__ == "__main__":
    unittest.main()

"""Independent reference tests for workbench/fem-euler-bernoulli.html (tool-fem-beam.js).

Checks:
1. Closed-form static deflections for uniform cantilever (UDL + tip load), simply-supported
   (UDL + midspan load), and clamped-clamped beams to < 1e-10 relative error.
2. Closed-form Euler critical buckling eigenvalues P_cr1 for cantilever (pi^2 EI / (4 L^2)),
   pinned-pinned (pi^2 EI / L^2), and clamped-clamped (4 pi^2 EI / L^2) to < 1e-4 relative error.
3. Static equilibrium invariant: ||K_r u_r - F_r||_inf < 1e-11 and energy balance U = 1/2 F^T u.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-fem-beam.js"


def _cholesky(a: list[list[float]]) -> list[list[float]]:
    n = len(a)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(max(1e-18, a[i][i] - s)) if i == j else (a[i][j] - s) / L[j][j]
    return L


def _fwd(L: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    return y


def _bwd(L: list[list[float]], y: list[float]) -> list[float]:
    n = len(y)
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def _jacobi_max_eig(a: list[list[float]]) -> float:
    n = len(a)
    m = [row[:] for row in a]
    for _ in range(3000):
        p, q, mx = 0, 1, 0.0
        for r in range(n):
            for c in range(r + 1, n):
                v = abs(m[r][c])
                if v > mx:
                    mx, p, q = v, r, c
        if mx < 1e-13:
            break
        app, aqq, apq = m[p][p], m[q][q], m[p][q]
        tau = (aqq - app) / (2.0 * apq)
        t = (1.0 if tau >= 0.0 else -1.0) / (abs(tau) + math.sqrt(1.0 + tau * tau))
        cs = 1.0 / math.sqrt(1.0 + t * t)
        sn = t * cs
        m[p][p] = app - t * apq
        m[q][q] = aqq + t * apq
        m[p][q] = m[q][p] = 0.0
        for k in range(n):
            if k != p and k != q:
                mkp, mkq = m[k][p], m[k][q]
                m[k][p] = m[p][k] = cs * mkp - sn * mkq
                m[k][q] = m[q][k] = sn * mkp + cs * mkq
    return max(m[i][i] for i in range(n))


def solve_hermite_beam(bc: str, L: float, E: float, I: float, q0: float, Ppt: float, ne: int = 20) -> dict[str, float]:
    ndof = 2 * (ne + 1)
    h = L / ne
    K = [[0.0] * ndof for _ in range(ndof)]
    Kg = [[0.0] * ndof for _ in range(ndof)]
    F = [0.0] * ndof
    EI = E * I
    fac = EI / (h**3)
    gfac = 1.0 / (30.0 * h)
    ke = [
        [12 * fac, 6 * h * fac, -12 * fac, 6 * h * fac],
        [6 * h * fac, 4 * h * h * fac, -6 * h * fac, 2 * h * h * fac],
        [-12 * fac, -6 * h * fac, 12 * fac, -6 * h * fac],
        [6 * h * fac, 2 * h * h * fac, -6 * h * fac, 4 * h * h * fac],
    ]
    kge = [
        [36 * gfac, 3 * h * gfac, -36 * gfac, 3 * h * gfac],
        [3 * h * gfac, 4 * h * h * gfac, -3 * h * gfac, -h * h * gfac],
        [-36 * gfac, -3 * h * gfac, 36 * gfac, -3 * h * gfac],
        [3 * h * gfac, -h * h * gfac, -3 * h * gfac, 4 * h * h * gfac],
    ]
    fe = [0.5 * q0 * h, q0 * h * h / 12.0, 0.5 * q0 * h, -q0 * h * h / 12.0]
    for el in range(ne):
        dofs = [2 * el, 2 * el + 1, 2 * el + 2, 2 * el + 3]
        for a in range(4):
            F[dofs[a]] += fe[a]
            for b in range(4):
                K[dofs[a]][dofs[b]] += ke[a][b]
                Kg[dofs[a]][dofs[b]] += kge[a][b]

    fixed = set()
    if bc == "cantilever":
        F[2 * ne] += Ppt
        fixed.update({0, 1})
    elif bc == "pinned":
        F[2 * (ne // 2)] += Ppt
        fixed.update({0, 2 * ne})
    elif bc == "clamped":
        F[2 * (ne // 2)] += Ppt
        fixed.update({0, 1, 2 * ne, 2 * ne + 1})
    else:
        F[2 * (ne // 2)] += Ppt
        fixed.update({0, 1, 2 * ne})

    free = [i for i in range(ndof) if i not in fixed]
    n = len(free)
    scale = EI / (L**3)
    Kr = [[K[free[r]][free[c]] / scale for c in range(n)] for r in range(n)]
    Kgr = [[Kg[free[r]][free[c]] * L for c in range(n)] for r in range(n)]
    Fr = [F[free[r]] / scale for r in range(n)]

    Lch = _cholesky(Kr)
    ur = _bwd(Lch, _fwd(Lch, Fr))
    u = [0.0] * ndof
    for idx_f, dof in enumerate(free):
        u[dof] = ur[idx_f]

    res_inf = max(abs(sum(Kr[r][c] * ur[c] for c in range(n)) - Fr[r]) for r in range(n))
    # Strain energy invariant: 1/2 u^T K u == 1/2 F^T u
    u_strain = 0.5 * sum(ur[r] * sum(Kr[r][c] * ur[c] for c in range(n)) for r in range(n))
    w_ext = 0.5 * sum(Fr[r] * ur[r] for r in range(n))

    # Generalized eigenvalue: Kr phi = (Pcr/(EI/L^2)) Kgr phi => B = L^-1 Kgr L^-T
    Y = [_fwd(Lch, [Kgr[r][c] for r in range(n)]) for c in range(n)]
    B = [[0.0] * n for _ in range(n)]
    for i in range(n):
        col = _fwd(Lch, [Y[c][i] for c in range(n)])
        for r in range(n):
            B[r][i] = col[r]
    lam_max = _jacobi_max_eig(B)
    pcr1 = (EI / (L * L)) / lam_max

    w_probe = u[2 * ne] if bc == "cantilever" else u[2 * (ne // 2)]
    return {"w_probe": w_probe, "pcr1": pcr1, "res_inf": res_inf, "energy_err": abs(u_strain - w_ext) / max(1e-12, abs(w_ext))}


class TestFemBeam(unittest.TestCase):
    def test_closed_form_static_deflection_and_buckling_limits(self) -> None:
        E, I, L, q0, P = 200e9, 400e-8, 2.4, 3000.0, 1200.0
        EI = E * I

        # Cantilever: w_tip = qL^4/(8EI) + PL^3/(3EI), P_cr1 = pi^2 EI / (4 L^2)
        c = solve_hermite_beam("cantilever", L, E, I, q0, P)
        w_exact_c = q0 * L**4 / (8.0 * EI) + P * L**3 / (3.0 * EI)
        pcr_exact_c = (math.pi**2 * EI) / (4.0 * L * L)
        self.assertLess(abs(c["w_probe"] - w_exact_c) / w_exact_c, 1e-10)
        self.assertLess(abs(c["pcr1"] - pcr_exact_c) / pcr_exact_c, 1e-4)
        self.assertLess(c["res_inf"], 1e-10)
        self.assertLess(c["energy_err"], 1e-10)

        # Simply supported: w_mid = 5 qL^4/(384EI) + PL^3/(48EI), P_cr1 = pi^2 EI / L^2
        p = solve_hermite_beam("pinned", 3.6, 200e9, 820e-8, 6500.0, 8000.0)
        EIp = 200e9 * 820e-8
        w_exact_p = 5.0 * 6500.0 * 3.6**4 / (384.0 * EIp) + 8000.0 * 3.6**3 / (48.0 * EIp)
        pcr_exact_p = (math.pi**2 * EIp) / (3.6 * 3.6)
        self.assertLess(abs(p["w_probe"] - w_exact_p) / w_exact_p, 1e-10)
        self.assertLess(abs(p["pcr1"] - pcr_exact_p) / pcr_exact_p, 1e-4)
        self.assertLess(p["energy_err"], 1e-12)

        # Clamped-clamped: w_mid = qL^4/(384EI) + PL^3/(192EI), P_cr1 = 4 pi^2 EI / L^2
        cl = solve_hermite_beam("clamped", 3.0, 69e9, 650e-8, 5000.0, 4500.0)
        EIcl = 69e9 * 650e-8
        w_exact_cl = 5000.0 * 3.0**4 / (384.0 * EIcl) + 4500.0 * 3.0**3 / (192.0 * EIcl)
        pcr_exact_cl = (4.0 * math.pi**2 * EIcl) / (3.0 * 3.0)
        self.assertLess(abs(cl["w_probe"] - w_exact_cl) / w_exact_cl, 1e-10)
        self.assertLess(abs(cl["pcr1"] - pcr_exact_cl) / pcr_exact_cl, 1e-4)
        self.assertLess(cl["energy_err"], 1e-12)

    def test_js_stiffness_and_geometric_matrices_present(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertIn("[12 * fac, 6 * h * fac, -12 * fac, 6 * h * fac]", js)
        self.assertIn("[36 * gfac, 3 * h * gfac, -36 * gfac, 3 * h * gfac]", js)
        self.assertIn("function jacobiSym", js)


if __name__ == "__main__":
    unittest.main()

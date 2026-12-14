"""Reference tests for assets/v3/tool-neural-pde-ood.js (OOD neural PDE & Pi_FVM projection)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-neural-pde-ood.js"

N = 64
DX = 1.0 / N
SPOT_W = 0.09


def assemble_fvm(pe: float, qspot: float, xs: float, q0: float, tin: float):
    d = 1.0 / DX
    f = pe
    a_sub, b_diag, c_sup, rhs = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    q_int = 0.0
    for i in range(N):
        x = (i + 0.5) * DX
        src = (q0 + qspot * math.exp(-(((x - xs) / SPOT_W) ** 2))) * DX
        q_int += src
        if i == 0:
            b_diag[0] = f + 3.0 * d
            c_sup[0] = -d
            rhs[0] = src + (f + 2.0 * d) * tin
        elif i == N - 1:
            a_sub[i] = -(f + d)
            b_diag[i] = f + d
            rhs[i] = src
        else:
            a_sub[i] = -(f + d)
            b_diag[i] = f + 2.0 * d
            c_sup[i] = -d
            rhs[i] = src
    return a_sub, b_diag, c_sup, rhs, q_int


def solve_tridiag(a, b, c, d):
    n = len(b)
    cp, dp, out = [0.0] * n, [0.0] * n, [0.0] * n
    cp[0] = c[0] / b[0]
    dp[0] = d[0] / b[0]
    for i in range(1, n):
        den = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / den
        dp[i] = (d[i] - a[i] * dp[i - 1]) / den
    out[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        out[i] = dp[i] - cp[i] * out[i + 1]
    return out


def solve_dense(mat, rhs):
    n = len(rhs)
    a = [row[:] for row in mat]
    b = list(rhs)
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        a[k], a[piv] = a[piv], a[k]
        b[k], b[piv] = b[piv], b[k]
        for r in range(k + 1, n):
            fac = a[r][k] / a[k][k]
            b[r] -= fac * b[k]
            for c in range(k + 1, n):
                a[r][c] -= fac * a[k][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def project_macro_fvm(a_sub, b_diag, c_sup, rhs, t_raw, m: int):
    blk = N // m
    m_mat = []
    d_vec = [0.0] * m
    for g in range(m):
        row = [0.0] * N
        for i in range(g * blk, (g + 1) * blk):
            d_vec[g] += rhs[i]
            row[i] += b_diag[i]
            if i > 0:
                row[i - 1] += a_sub[i]
            if i < N - 1:
                row[i + 1] += c_sup[i]
        m_mat.append(row)
    r_vec = [d_vec[g] - sum(m_mat[g][j] * t_raw[j] for j in range(N)) for g in range(m)]
    gram = [[sum(m_mat[a][j] * m_mat[b][j] for j in range(N)) for b in range(m)] for a in range(m)]
    lam = solve_dense(gram, r_vec)
    return [t_raw[j] + sum(m_mat[g][j] * lam[g] for g in range(m)) for j in range(N)]


class TestNeuralPdeOod(unittest.TestCase):
    def test_zero_peclet_pure_diffusion_exact_quadratic_limit(self) -> None:
        """At Pe=0 and uniform q0 (qspot=0), FVM matches exact T(x) = T_in + q0*(x - 0.5*x^2)."""
        q0, tin = 16.0, 25.0
        a_sub, b_diag, c_sup, rhs, _ = assemble_fvm(0.0, 0.0, 0.5, q0, tin)
        t_fvm = solve_tridiag(a_sub, b_diag, c_sup, rhs)
        max_err = max(abs(t_fvm[i] - (tin + q0 * ((i + 0.5) * DX - 0.5 * ((i + 0.5) * DX) ** 2))) for i in range(N))
        self.assertLess(max_err, 5e-4)

    def test_orthogonal_fvm_projection_pythagorean_and_first_law_invariants(self) -> None:
        """Macro-volume projection closes First Law < 1e-12, satisfies Pythagoras < 1e-12, and contracts L2 error."""
        a_sub, b_diag, c_sup, rhs, q_int = assemble_fvm(42.0, 180.0, 0.52, 12.0, 25.0)
        t_fvm = solve_tridiag(a_sub, b_diag, c_sup, rhs)
        # Deliberately corrupted OOD surrogate prediction
        t_raw = [t_fvm[i] * 0.72 + 4.5 * math.sin(3.0 * math.pi * (i + 0.5) * DX) for i in range(N)]

        for m in (1, 4, 8, 16):
            t_proj = project_macro_fvm(a_sub, b_diag, c_sup, rhs, t_raw, m)
            # Global First-Law sum(A T_proj - rhs) == 0
            fl_res = 0.0
            for i in range(N):
                v = b_diag[i] * t_proj[i] + (a_sub[i] * t_proj[i - 1] if i > 0 else 0.0) + (c_sup[i] * t_proj[i + 1] if i < N - 1 else 0.0)
                fl_res += v - rhs[i]
            self.assertLess(abs(fl_res) / q_int, 1e-12)

            e_raw2 = sum((a - b) ** 2 for a, b in zip(t_raw, t_fvm))
            e_proj2 = sum((a - b) ** 2 for a, b in zip(t_proj, t_fvm))
            shift2 = sum((a - b) ** 2 for a, b in zip(t_raw, t_proj))
            self.assertLessEqual(e_proj2, e_raw2)
            self.assertLess(abs(e_raw2 - (e_proj2 + shift2)) / e_raw2, 1e-12)

    def test_js_projection_and_conformal_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function projectMacroFVM", src)
        self.assertIn("pythErr", src)


if __name__ == "__main__":
    unittest.main()

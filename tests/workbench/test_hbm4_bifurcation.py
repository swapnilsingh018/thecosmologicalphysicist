"""Independent reference tests for workbench/hbm4-bifurcation-lab.html (tool-hbm4-bifurcation.js).

Checks:
1. Keller bordered pseudo-arclength continuation finds the exact Saddle-Node fold Q_crit
   where det(J_T) = 0 with nullvector residual ||J_T w||_inf < 1e-9.
2. Implicit Function Theorem fold sensitivities dQ_crit/dR_tim, dQ_crit/dR_tsv, and
   dQ_crit/dT_cool match central finite differences to < 1e-4 relative error.
3. Zero-leakage/zero-refresh linear thermal network limit matches closed-form series conductance.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-hbm4-bifurcation.js"

EA_KB = 5200.0
T_JEDEC = 85.0
T_REF_K = 273.15 + 85.0
LN2_10 = math.log(2.0) / 10.0


def solve_dense(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(m[r][k]))
        m[k], m[piv] = m[piv], m[k]
        pk = m[k][k]
        for i in range(k + 1, n):
            fac = m[i][k] / pk
            if fac == 0.0:
                continue
            for j in range(k + 1, n + 1):
                m[i][j] -= fac * m[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def hbm_model(T: list[float], Q: float, p: dict[str, float]) -> tuple[list[float], list[list[float]], list[float]]:
    n = int(p["n_dies"])
    g_tim, g_tsv, g_top = 1.0 / p["r_tim"], 1.0 / p["r_tsv"], 1.0 / p["r_top"]
    inv_tref = 1.0 / T_REF_K
    F = [0.0] * n
    Fq = [0.0] * n
    J = [[0.0] * n for _ in range(n)]
    q_dyn = Q / (n - 1)
    for k in range(n):
        tk = T[k]
        if k == 0:
            qk, dqk = p["q_base"] + 0.08 * Q, 0.0
            Fq[k] = -0.08
        else:
            tK = max(220.0, tk + 273.15)
            leak = p["q_leak"] * math.exp(max(-30.0, min(30.0, EA_KB * (inv_tref - 1.0 / tK))))
            dleak = leak * (EA_KB / (tK * tK))
            ref = p["q_ref"] * math.exp(max(-20.0, min(20.0, (tk - T_JEDEC) * LN2_10)))
            dref = ref * LN2_10
            qk, dqk = q_dyn + leak + ref, dleak + dref
            Fq[k] = -1.0 / (n - 1)
        diag, flux = 0.0, 0.0
        if k == 0:
            diag += g_tim
            flux += g_tim * (tk - p["t_cool"])
        if k == n - 1:
            diag += g_top
            flux += g_top * (tk - p["t_cool"])
        if k > 0:
            diag += g_tsv
            flux += g_tsv * (tk - T[k - 1])
            J[k][k - 1] = -g_tsv
        if k < n - 1:
            diag += g_tsv
            flux += g_tsv * (tk - T[k + 1])
            J[k][k + 1] = -g_tsv
        F[k] = flux - qk
        J[k][k] = diag - dqk
    return F, J, Fq


def solve_bordered(J: list[list[float]], Fq: list[float], tauT: list[float], tauQ: float, rhsF: list[float], rhsS: float) -> tuple[list[float], float]:
    n = len(rhsF)
    A = [J[i][:] + [Fq[i]] for i in range(n)] + [tauT[:] + [tauQ]]
    sol = solve_dense(A, rhsF + [rhsS])
    return sol[:n], sol[n]


def find_fold(p: dict[str, float]) -> dict[str, float]:
    n = int(p["n_dies"])
    Q = 2.0
    T = [p["t_cool"] + 8.0] * n
    for _ in range(25):
        F, J, _ = hbm_model(T, Q, p)
        if max(abs(v) for v in F) < 1e-12:
            break
        dT = solve_dense(J, [-v for v in F])
        T = [T[i] + dT[i] for i in range(n)]

    _, J0, Fq0 = hbm_model(T, Q, p)
    y0 = solve_dense(J0, [-v for v in Fq0])
    nrm = math.sqrt(1.0 + sum(v * v for v in y0))
    tauT, tauQ = [v / nrm for v in y0], 1.0 / nrm
    ds = 5.5
    zeros = [0.0] * n

    for _ in range(90):
        Tp = [T[i] + ds * tauT[i] for i in range(n)]
        Qp = Q + ds * tauQ
        for _ in range(15):
            Fc, Jc, Fqc = hbm_model(Tp, Qp, p)
            sc = tauQ * (Qp - Q) + sum(tauT[i] * (Tp[i] - T[i]) for i in range(n)) - ds
            if max(abs(v) for v in Fc) < 1e-12 and abs(sc) < 1e-12:
                break
            dT, dQ = solve_bordered(Jc, Fqc, tauT, tauQ, [-v for v in Fc], -sc)
            Tp = [Tp[i] + dT[i] for i in range(n)]
            Qp += dQ
        _, Jt, Fqt = hbm_model(Tp, Qp, p)
        dt_t, dq_t = solve_bordered(Jt, Fqt, tauT, tauQ, zeros, 1.0)
        nn = math.sqrt(dq_t * dq_t + sum(v * v for v in dt_t))
        nT, nQ = [v / nn for v in dt_t], dq_t / nn

        if tauQ >= 0.0 and nQ < 0.0:
            sLo, sHi = 0.0, ds
            Tf, Qf, wf = Tp[:], Qp, nT[:]
            for _ in range(44):
                sm = 0.5 * (sLo + sHi)
                Tm = [T[i] + sm * tauT[i] for i in range(n)]
                Qm = Q + sm * tauQ
                for _ in range(14):
                    Fm, Jm, Fqm = hbm_model(Tm, Qm, p)
                    scm = tauQ * (Qm - Q) + sum(tauT[i] * (Tm[i] - T[i]) for i in range(n)) - sm
                    if max(abs(v) for v in Fm) < 1e-13 and abs(scm) < 1e-13:
                        break
                    dT, dQ = solve_bordered(Jm, Fqm, tauT, tauQ, [-v for v in Fm], -scm)
                    Tm = [Tm[i] + dT[i] for i in range(n)]
                    Qm += dQ
                _, Jm2, Fqm2 = hbm_model(Tm, Qm, p)
                dTm, dQm = solve_bordered(Jm2, Fqm2, tauT, tauQ, zeros, 1.0)
                Tf, Qf, wf = Tm, Qm, dTm
                if dQm > 0.0:
                    sLo = sm
                else:
                    sHi = sm
            Ff, Jf, Fqf = hbm_model(Tf, Qf, p)
            wn = math.sqrt(sum(v * v for v in wf))
            w = [v / wn for v in wf]
            null_res = max(abs(sum(Jf[r][c] * w[c] for c in range(n))) for r in range(n))
            f_res = max(abs(v) for v in Ff)
            denom = sum(w[i] * Fqf[i] for i in range(n))
            dQ_dRtim = -((w[0] * (-(Tf[0] - p["t_cool"]) / (p["r_tim"] ** 2))) / denom)
            sum_rtsv = sum((w[k + 1] - w[k]) * ((Tf[k] - Tf[k + 1]) / (p["r_tsv"] ** 2)) for k in range(n - 1))
            dQ_dRtsv = -(sum_rtsv / denom)
            dQ_dTcool = -((w[0] * (-1.0 / p["r_tim"]) + w[n - 1] * (-1.0 / p["r_top"])) / denom)
            return {
                "Q_crit": Qf,
                "null_res": null_res,
                "f_res": f_res,
                "dQ_dRtim": dQ_dRtim,
                "dQ_dRtsv": dQ_dRtsv,
                "dQ_dTcool": dQ_dTcool,
            }
        T, Q, tauT, tauQ = Tp, Qp, nT, nQ
    raise RuntimeError("Fold not reached")


class TestHbm4Bifurcation(unittest.TestCase):
    def test_fold_nullvector_and_ift_sensitivities_match_central_fd(self) -> None:
        p = dict(n_dies=16, r_tim=0.20, r_tsv=0.038, r_top=18.0, t_cool=30.0, q_base=12.0, q_leak=0.42, q_ref=0.20)
        base = find_fold(p)
        self.assertLess(base["null_res"], 1e-9, f"Fold nullvector residual too large: {base['null_res']}")
        self.assertLess(base["f_res"], 1e-11)

        for key, ift_key, eps in [("r_tim", "dQ_dRtim", 1e-4), ("r_tsv", "dQ_dRtsv", 1e-5), ("t_cool", "dQ_dTcool", 1e-3)]:
            pp, pm = dict(p), dict(p)
            pp[key] += eps
            pm[key] -= eps
            fd = (find_fold(pp)["Q_crit"] - find_fold(pm)["Q_crit"]) / (2.0 * eps)
            rel = abs(base[ift_key] - fd) / abs(fd)
            self.assertLess(rel, 1e-4, f"IFT sensitivity {ift_key} vs FD error {rel:.3e}")

    def test_zero_leakage_linear_network_analytic_limit(self) -> None:
        """With q_leak=0, q_ref=0, r_top->inf, exact top temperature follows closed-form triangular sum."""
        n = 8
        r_tim, r_tsv, t_cool, q_base, Q = 0.25, 0.05, 30.0, 10.0, 21.0
        p = dict(n_dies=n, r_tim=r_tim, r_tsv=r_tsv, r_top=1e12, t_cool=t_cool, q_base=q_base, q_leak=0.0, q_ref=0.0)
        F, J, _ = hbm_model([t_cool] * n, Q, p)
        T = [t_cool + d for d in solve_dense(J, [-v for v in F])]
        q_dyn = Q / (n - 1)
        q_tot = q_base + 0.08 * Q + Q
        t0_exact = t_cool + q_tot * r_tim
        # Top die rise above die 0: sum_{k=1}^{n-1} (n-k)*q_dyn*r_tsv = q_dyn*r_tsv*(n-1)*n/2
        t_top_exact = t0_exact + q_dyn * r_tsv * (n - 1) * n / 2.0
        self.assertAlmostEqual(T[0], t0_exact, delta=1e-7)
        self.assertAlmostEqual(T[-1], t_top_exact, delta=1e-7)

    def test_js_contains_bordered_continuation_and_ift(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertIn("function solveBordered", js)
        self.assertIn("dQ_dRtsv", js)


if __name__ == "__main__":
    unittest.main()

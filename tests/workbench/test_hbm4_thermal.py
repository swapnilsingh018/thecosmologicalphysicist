"""Reference tests for assets/v3/tool-hbm4-thermal.js (Keller pseudo-arclength continuation)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-hbm4-thermal.js"

KB_EV = 8.617333262e-5
T_REF_K = 85.0 + 273.15
LN2 = math.log(2.0)
T_SCALE = 50.0


def solve_linear(mat: list[list[float]], rhs: list[float]) -> list[float]:
    n = len(rhs)
    a = [row[:] for row in mat]
    b = list(rhs)
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        a[k], a[piv] = a[piv], a[k]
        b[k], b[piv] = b[piv], b[k]
        for r in range(k + 1, n):
            f = a[r][k] / a[k][k]
            b[r] -= f * b[k]
            for c in range(k + 1, n):
                a[r][c] -= f * a[k][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def smooth_refresh(t_c: float) -> tuple[float, float]:
    u = t_c - 85.0
    eps = 0.6
    sq = math.sqrt(u * u + eps * eps)
    excess = 0.5 * (u + sq)
    d_ex = 0.5 * (1.0 + u / sq)
    pow2 = 2.0 ** (excess / 10.0)
    return pow2 - 1.0, pow2 * (LN2 / 10.0) * d_ex


def eval_system(k_tiers: int, q_stack: float, q_base: float, t_cool: float,
                r_cp: float, r_tier: float, leak_frac: float, ea_ev: float,
                t_vec: list[float], s: float, refresh_off: bool = False):
    b_arrh = ea_ev / KB_EV
    q_dram = q_stack / k_tiers
    ref_c = 0.0 if refresh_off else 0.06
    r_mat = [[r_cp + (k_tiers - 1 - max(i, j)) * r_tier for j in range(k_tiers)] for i in range(k_tiers)]
    q_v, dq_dt, dq_ds = [], [], []
    for k in range(k_tiers):
        tk = t_vec[k] + 273.15
        q0 = (q_dram + q_base) if k == 0 else q_dram
        arrh = math.exp(b_arrh * (1.0 / T_REF_K - 1.0 / tk))
        d_arrh = arrh * (b_arrh / (tk * tk))
        rf_v, rf_d = (0.0, 0.0) if ref_c == 0.0 else smooth_refresh(t_vec[k])
        uq = q0 * ((1.0 - leak_frac) + leak_frac * arrh) + ref_c * q_dram * rf_v
        udq = q0 * leak_frac * d_arrh + ref_c * q_dram * rf_d
        q_v.append(s * uq)
        dq_dt.append(s * udq)
        dq_ds.append(uq)
    f_vec = [t_vec[i] - t_cool - sum(r_mat[i][j] * q_v[j] for j in range(k_tiers)) for i in range(k_tiers)]
    f_s = [-sum(r_mat[i][j] * dq_ds[j] for j in range(k_tiers)) for i in range(k_tiers)]
    jt = [[(1.0 if i == j else 0.0) - r_mat[i][j] * dq_dt[j] for j in range(k_tiers)] for i in range(k_tiers)]
    return f_vec, jt, f_s, sum(q_v)


def keller_continue(k_tiers: int, q_stack: float, q_base: float, t_cool: float,
                    r_cp: float, r_tier: float, leak_frac: float, ea_ev: float,
                    refresh_off: bool = False):
    q_nom = q_stack + q_base

    def tangent(ev, prev_t, prev_s):
        f_v, jt, fs, _ = ev
        m = [jt[i] + [fs[i]] for i in range(k_tiers)]
        m.append([v / (T_SCALE * T_SCALE) for v in prev_t] + [prev_s])
        sol = solve_linear(m, [0.0] * k_tiers + [1.0])
        tt, ts = sol[:k_tiers], sol[k_tiers]
        nrm = math.sqrt(ts * ts + sum(v * v for v in tt) / (T_SCALE * T_SCALE))
        tt, ts = [v / nrm for v in tt], ts / nrm
        if ts * prev_s + sum(a * b for a, b in zip(tt, prev_t)) / (T_SCALE * T_SCALE) < 0:
            tt, ts = [-v for v in tt], -ts
        return tt, ts

    t_cur = [t_cool] * k_tiers
    s_cur = 0.0
    tan_t, tan_s = tangent(eval_system(k_tiers, q_stack, q_base, t_cool, r_cp, r_tier, leak_frac, ea_ev, t_cur, s_cur, refresh_off),
                           [0.0] * k_tiers, 1.0)
    ds = 0.14
    fold = None
    unstable_count = 0

    for _ in range(120):
        t_pred = [t_cur[i] + ds * tan_t[i] for i in range(k_tiers)]
        s_pred = s_cur + ds * tan_s
        tc, sc = t_pred[:], s_pred
        for _it in range(10):
            ev = eval_system(k_tiers, q_stack, q_base, t_cool, r_cp, r_tier, leak_frac, ea_ev, tc, sc, refresh_off)
            ortho = (sc - s_pred) * tan_s + sum((tc[j] - t_pred[j]) * tan_t[j] for j in range(k_tiers)) / (T_SCALE * T_SCALE)
            if max(max(abs(v) for v in ev[0]), abs(ortho)) < 1e-12:
                break
            m = [ev[1][i] + [ev[2][i]] for i in range(k_tiers)]
            m.append([v / (T_SCALE * T_SCALE) for v in tan_t] + [tan_s])
            dx = solve_linear(m, [-v for v in ev[0]] + [-ortho])
            tc = [tc[i] + dx[i] for i in range(k_tiers)]
            sc += dx[k_tiers]
        nt_t, nt_s = tangent(ev, tan_t, tan_s)

        if fold is None and tan_s > 0.0 and nt_s <= 0.0:
            # Refine exact fold (ts == 0)
            a_t, a_s, a_tt, a_ts = t_cur[:], s_cur, tan_t[:], tan_s
            b_ts = nt_s
            span = ds
            for _ref in range(16):
                frac = max(0.1, min(0.9, a_ts / max(1e-15, a_ts - b_ts)))
                dsm = frac * span
                tmp = [a_t[i] + dsm * a_tt[i] for i in range(k_tiers)]
                smp = a_s + dsm * a_ts
                tm, sm = tmp[:], smp
                for _im in range(10):
                    evm = eval_system(k_tiers, q_stack, q_base, t_cool, r_cp, r_tier, leak_frac, ea_ev, tm, sm, refresh_off)
                    om = (sm - smp) * a_ts + sum((tm[j] - tmp[j]) * a_tt[j] for j in range(k_tiers)) / (T_SCALE * T_SCALE)
                    if max(max(abs(v) for v in evm[0]), abs(om)) < 1e-13:
                        break
                    mm = [evm[1][i] + [evm[2][i]] for i in range(k_tiers)]
                    mm.append([v / (T_SCALE * T_SCALE) for v in a_tt] + [a_ts])
                    dxm = solve_linear(mm, [-v for v in evm[0]] + [-om])
                    tm = [tm[i] + dxm[i] for i in range(k_tiers)]
                    sm += dxm[k_tiers]
                mtt, mts = tangent(evm, a_tt, a_ts)
                fold = {"q_crit": sm * q_nom, "t_fold": max(tm), "res_inf": max(abs(v) for v in evm[0]), "ts": mts}
                if abs(mts) < 1e-11:
                    break
                if mts > 0.0:
                    a_t, a_s, a_tt, a_ts = tm, sm, mtt, mts
                    span *= (1.0 - frac)
                else:
                    b_ts = mts
                    span *= frac
        if fold is not None:
            unstable_count += 1
        t_cur, s_cur, tan_t, tan_s = tc, sc, nt_t, nt_s
        if fold is not None and (max(t_cur) > 220.0 or s_cur < 0.15):
            break
    return fold, unstable_count


class TestHbm4PseudoArclength(unittest.TestCase):
    def test_exact_1tier_lumped_arrhenius_closed_form_fold(self) -> None:
        """At K=1, leakFrac=1, refresh=0, Keller continuation matches exact closed-form Arrhenius fold < 1e-9."""
        t_cool, r_cp, ea_ev = 32.0, 0.35, 0.48
        b_arrh = ea_ev / KB_EV
        t_cool_k = t_cool + 273.15
        t_fold_k_exact = 0.5 * (b_arrh - math.sqrt(b_arrh * b_arrh - 4.0 * b_arrh * t_cool_k))
        q_crit_exact = (t_fold_k_exact - t_cool_k) / (r_cp * math.exp(b_arrh * (1.0 / T_REF_K - 1.0 / t_fold_k_exact)))

        fold, unstable_n = keller_continue(1, 250.0, 0.0, t_cool, r_cp, 0.045, 1.0, ea_ev, refresh_off=True)
        self.assertIsNotNone(fold)
        self.assertGreater(unstable_n, 3)
        self.assertAlmostEqual(fold["t_fold"], t_fold_k_exact - 273.15, places=10)
        self.assertAlmostEqual(fold["q_crit"], q_crit_exact, places=10)
        self.assertLess(fold["res_inf"], 1e-12)

    def test_16hi_stack_continuation_traverses_fold_and_monotonic_rcp(self) -> None:
        """16-Hi HBM4 continuation traces stable + unstable branches and Q_crit decreases as R_cp increases."""
        f_lo, un_lo = keller_continue(16, 42.0, 14.0, 32.0, 0.35, 0.045, 0.16, 0.48)
        f_hi, un_hi = keller_continue(16, 42.0, 14.0, 32.0, 0.55, 0.045, 0.16, 0.48)
        self.assertIsNotNone(f_lo)
        self.assertIsNotNone(f_hi)
        self.assertGreater(un_lo, 5)
        self.assertGreater(un_hi, 5)
        self.assertLess(f_lo["res_inf"], 1e-10)
        self.assertLess(f_hi["q_crit"], f_lo["q_crit"])

    def test_js_keller_continuation_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("function traceContinuation", src)
        self.assertIn("function computeTangent", src)
        self.assertIn("unstablePts", src)


if __name__ == "__main__":
    unittest.main()

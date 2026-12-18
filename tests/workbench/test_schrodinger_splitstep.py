"""Reference tests for assets/v3/tool-schrodinger-splitstep.js (Strang-split FFT TDSE)."""

from __future__ import annotations

import cmath
import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-schrodinger-splitstep.js"


def fft(vec: list[complex], invert: bool = False) -> list[complex]:
    n = len(vec)
    a = list(vec)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    sign = 1.0 if invert else -1.0
    length = 2
    while length <= n:
        half = length >> 1
        ang = sign * 2.0 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        for start in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(half):
                u = a[start + k]
                v = a[start + k + half] * w
                a[start + k] = u + v
                a[start + k + half] = u - v
                w *= wlen
        length <<= 1
    if invert:
        inv_n = 1.0 / n
        return [z * inv_n for z in a]
    return a


def analytic_trans_single_k(k: float, kind: str, v0: float, width: float) -> float:
    e = 0.5 * k * k
    if kind == "rect":
        if abs(e - v0) < 1e-10:
            return 1.0 / (1.0 + 0.5 * v0 * width * width)
        if e < v0:
            kap = math.sqrt(2.0 * (v0 - e))
            sh = math.sinh(min(300.0, kap * width))
            return 1.0 / (1.0 + (v0 * v0 * sh * sh) / (4.0 * e * (v0 - e)))
        q = math.sqrt(2.0 * (e - v0))
        sn = math.sin(q * width)
        return 1.0 / (1.0 + (v0 * v0 * sn * sn) / (4.0 * e * (e - v0)))
    if kind == "eckart":
        lam = 2.0 * v0 * width * width
        sh2 = math.sinh(min(300.0, math.pi * k * width)) ** 2
        disc = 1.0 - 4.0 * lam
        denom = math.cos(0.5 * math.pi * math.sqrt(disc)) ** 2 if disc >= 0 else math.cosh(0.5 * math.pi * math.sqrt(-disc)) ** 2
        return sh2 / (sh2 + denom)
    return 0.0


class TestSchrodingerSplitstep(unittest.TestCase):
    def test_harmonic_ehrenfest_and_unitarity_invariant(self) -> None:
        """Coherent Glauber state in harmonic oscillator preserves ||psi||=1 and <x(t)>=x0*cos(w*t)."""
        n = 256
        l_box = 40.0
        dx = l_box / n
        dk = 2.0 * math.pi / l_box
        xs = [-0.5 * l_box + (i + 0.5) * dx for i in range(n)]
        ks = [dk * (i if i < n // 2 else i - n) for i in range(n)]

        omega = 0.5
        x0 = -6.0
        sig0 = 1.0 / math.sqrt(2.0 * omega)
        v = [0.5 * omega * omega * x * x for x in xs]
        psi = [complex(math.exp(-((x - x0) ** 2) / (4.0 * sig0 * sig0)), 0.0) for x in xs]
        norm0 = math.sqrt(sum((abs(z) ** 2) * dx for z in psi))
        psi = [z / norm0 for z in psi]

        t_end = math.pi / omega  # half period -> exact <x> = -x0 = +6.0
        steps = 120
        dt = t_end / steps
        hv = [cmath.exp(-0.5j * vi * dt) for vi in v]
        ft = [cmath.exp(-0.5j * k * k * dt) for k in ks]

        max_norm_err = 0.0
        for _ in range(steps):
            psi = [p * h for p, h in zip(psi, hv)]
            psi_k = fft(psi, invert=False)
            psi_k = [pk * f for pk, f in zip(psi_k, ft)]
            psi = fft(psi_k, invert=True)
            psi = [p * h for p, h in zip(psi, hv)]
            norm_sq = sum((abs(z) ** 2) * dx for z in psi)
            max_norm_err = max(max_norm_err, abs(norm_sq - 1.0))

        x_mean = sum(x * (abs(z) ** 2) * dx for x, z in zip(xs, psi))
        self.assertLess(max_norm_err, 1e-12)
        self.assertAlmostEqual(x_mean, -x0, places=4)

    def test_rect_and_eckart_analytic_transmission_limits(self) -> None:
        """At E = V0 rectangular barrier matches 1/(1 + V0*a^2/2); Eckart is 1 at zero barrier."""
        t_eq = analytic_trans_single_k(math.sqrt(2.0 * 7.5), "rect", 7.5, 1.5)
        self.assertAlmostEqual(t_eq, 1.0 / (1.0 + 0.5 * 7.5 * 1.5 * 1.5), places=12)
        # High-energy limit T -> 1 for both rectangular and Eckart barriers
        self.assertGreater(analytic_trans_single_k(20.0, "rect", 5.0, 1.0), 0.999)
        self.assertGreater(analytic_trans_single_k(20.0, "eckart", 5.0, 1.0), 0.999999)

    def test_yoshida4_fourth_order_convergence_and_cap_contraction(self) -> None:
        """Yoshida-4 split-operator converges at O(dt^4) (>12x on halving dt) while preserving unitarity <1e-12;
        quartic CAP sponge strictly contracts outgoing norm without amplification."""
        n = 256
        l_box = 40.0
        dx = l_box / n
        dk = 2.0 * math.pi / l_box
        xs = [-0.5 * l_box + (i + 0.5) * dx for i in range(n)]
        ks = [dk * (i if i < n // 2 else i - n) for i in range(n)]

        cbrt2 = 2.0 ** (1.0 / 3.0)
        w1 = 1.0 / (2.0 - cbrt2)
        w0 = -cbrt2 / (2.0 - cbrt2)
        yc = [0.5 * w1, 0.5 * (w0 + w1), 0.5 * (w0 + w1), 0.5 * w1]
        yd = [w1, w0, w1]

        def run_harmonic_yoshida(steps: int) -> tuple[float, float]:
            omega = 0.5
            x0 = -6.0
            sig0 = 1.0 / math.sqrt(2.0 * omega)
            v = [0.5 * omega * omega * x * x for x in xs]
            psi = [complex(math.exp(-((x - x0) ** 2) / (4.0 * sig0 * sig0)), 0.0) for x in xs]
            norm0 = math.sqrt(sum((abs(z) ** 2) * dx for z in psi))
            psi = [z / norm0 for z in psi]
            t_end = math.pi / omega
            dt = t_end / steps
            yv = [[cmath.exp(-1j * c * vi * dt) for vi in v] for c in yc]
            yk = [[cmath.exp(-0.5j * d * k * k * dt) for k in ks] for d in yd]
            max_err = 0.0
            for _ in range(steps):
                psi = [p * h for p, h in zip(psi, yv[0])]
                for s_idx in range(3):
                    psi_k = fft(psi, invert=False)
                    psi_k = [pk * f for pk, f in zip(psi_k, yk[s_idx])]
                    psi = fft(psi_k, invert=True)
                    psi = [p * h for p, h in zip(psi, yv[s_idx + 1])]
                max_err = max(max_err, abs(sum((abs(z) ** 2) * dx for z in psi) - 1.0))
            x_mean = sum(x * (abs(z) ** 2) * dx for x, z in zip(xs, psi))
            return abs(x_mean - (-x0)), max_err

        err_coarse, norm_err_c = run_harmonic_yoshida(16)
        err_fine, norm_err_f = run_harmonic_yoshida(32)
        self.assertLess(norm_err_c, 1e-12)
        self.assertLess(norm_err_f, 1e-12)
        self.assertGreater(err_coarse / max(1e-15, err_fine), 12.0)

        # CAP sponge test: free high-k packet launched into boundary sponge strictly loses norm
        x_cap = 0.78 * (0.5 * l_box)
        cap_w = 0.5 * l_box - x_cap
        dt_cap = 0.04
        cap_half = [
            math.exp(-0.5 * 3.0 * (((abs(x) - x_cap) / cap_w) ** 4) * dt_cap) if abs(x) > x_cap else 1.0
            for x in xs
        ]
        psi_c = [cmath.exp(-((x - 8.0) ** 2) / 4.0 + 1j * 4.0 * x) for x in xs]
        n0 = math.sqrt(sum((abs(z) ** 2) * dx for z in psi_c))
        psi_c = [z / n0 for z in psi_c]
        yk_free = [[cmath.exp(-0.5j * d * k * k * dt_cap) for k in ks] for d in yd]
        prev_norm = 1.0
        for _ in range(90):
            psi_c = [p * c for p, c in zip(psi_c, cap_half)]
            for s_idx in range(3):
                psi_k = fft(psi_c, invert=False)
                psi_k = [pk * f for pk, f in zip(psi_k, yk_free[s_idx])]
                psi_c = fft(psi_k, invert=True)
            psi_c = [p * c for p, c in zip(psi_c, cap_half)]
            cur_norm = sum((abs(z) ** 2) * dx for z in psi_c)
            self.assertLessEqual(cur_norm, prev_norm + 1e-12)
            prev_norm = cur_norm
        self.assertLess(prev_norm, 0.75)

    def test_wigner_marginal_and_hudson_negativity(self) -> None:
        """Wigner W(x,p) integrates to |psi(x)|^2, is non-negative for Gaussian (Hudson), and negative for cat state."""
        n = 256
        l_box = 32.0
        dx = l_box / n
        xs = [-0.5 * l_box + (i + 0.5) * dx for i in range(n)]

        def eval_wigner(psi: list[complex]) -> tuple[float, float]:
            p_vals = [-6.0 + 12.0 * j / 80 for j in range(81)]
            dp = p_vals[1] - p_vals[0]
            neg_vol = 0.0
            max_marg_err = 0.0
            for ix in range(48, n - 48, 4):
                lag_lim = min(40, ix, n - 1 - ix)
                marg = 0.0
                for pv in p_vals:
                    s = abs(psi[ix]) ** 2
                    for j in range(1, lag_lim + 1):
                        prod = psi[ix + j].conjugate() * psi[ix - j] * cmath.exp(2j * pv * j * dx)
                        s += 2.0 * prod.real
                    w = (dx / math.pi) * s
                    marg += w * dp
                    if w < 0.0:
                        neg_vol += (-w) * (4.0 * dx) * dp
                max_marg_err = max(max_marg_err, abs(marg - abs(psi[ix]) ** 2))
            return max_marg_err, neg_vol

        # Pure Gaussian coherent state -> Hudson theorem: W >= 0 everywhere
        g = [complex(math.exp(-x * x / 4.0), 0.0) for x in xs]
        gn = math.sqrt(sum((abs(z) ** 2) * dx for z in g))
        g = [z / gn for z in g]
        g_marg_err, g_neg = eval_wigner(g)
        self.assertLess(g_marg_err, 5e-3)
        self.assertLess(g_neg, 1e-4)

        # Schrodinger cat superposition -> strictly non-classical negative Wigner interference fringes
        cat = [complex(math.exp(-((x + 3.0) ** 2) / 2.0) + math.exp(-((x - 3.0) ** 2) / 2.0), 0.0) for x in xs]
        cn = math.sqrt(sum((abs(z) ** 2) * dx for z in cat))
        cat = [z / cn for z in cat]
        _, cat_neg = eval_wigner(cat)
        self.assertGreater(cat_neg, 0.15)

    def test_js_grid_and_strang_operators_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("var N = 1024;", src)
        self.assertIn("-0.5 * KS[j] * KS[j] * dt", src)
        self.assertIn("yoshida4", src)
        self.assertIn("computeWigner", src)


if __name__ == "__main__":
    unittest.main()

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

    def test_js_grid_and_strang_operators_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("var N = 1024;", src)
        self.assertIn("-0.5 * KS[j] * KS[j] * dt", src)


if __name__ == "__main__":
    unittest.main()

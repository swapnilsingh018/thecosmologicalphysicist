"""Independent reference tests for workbench/kepler-symplectic.html (tool-kepler-symplectic.js).

Checks:
1. Circular orbit limit (e = 0): exact unit radius r(t) = 1 and period T = 2*pi.
2. Symplectic Velocity Verlet & 4th-order Yoshida angular-momentum invariant |Delta L / L0| < 1e-12
   across eccentric orbits with bounded Hamiltonian energy oscillation.
3. Fourth-order Yoshida temporal convergence (halving dt reduces energy error by > 12x).
4. First post-Newtonian (1PN) General Relativity perihelion precession matches Einstein's closed-form
   formula 6*pi*GM / (c^2 a (1 - e^2)) within 2.5% while preserving angular momentum < 1e-12.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-kepler-symplectic.js"

CBRT2 = 2.0 ** (1.0 / 3.0)
Y_W1 = 1.0 / (2.0 - CBRT2)
Y_W0 = -CBRT2 / (2.0 - CBRT2)
Y_C = (0.5 * Y_W1, 0.5 * (Y_W0 + Y_W1), 0.5 * (Y_W0 + Y_W1), 0.5 * Y_W1)
Y_D = (Y_W1, Y_W0, Y_W1)


def propagate_kepler(
    ecc: float,
    orbits: int,
    steps_per_orbit: int,
    gr_alpha: float = 0.0,
    scheme: str = "verlet",
) -> dict[str, float]:
    dt = 2.0 * math.pi / steps_per_orbit
    total_steps = orbits * steps_per_orbit
    x0, y0 = 1.0 - ecc, 0.0
    vx0, vy0 = 0.0, math.sqrt((1.0 + ecc) / (1.0 - ecc))
    l0 = x0 * vy0 - y0 * vx0
    gr_coeff = gr_alpha * l0 * l0

    def energy(x: float, y: float, vx: float, vy: float) -> float:
        r = math.hypot(x, y)
        return 0.5 * (vx * vx + vy * vy) - 1.0 / r - gr_coeff / (r * r * r)

    def accel(x: float, y: float) -> tuple[float, float]:
        r2 = x * x + y * y
        r = math.sqrt(r2)
        r3 = r2 * r
        inv = -(1.0 / r3 + (3.0 * gr_coeff) / (r3 * r2))
        return x * inv, y * inv

    e0 = energy(x0, y0, vx0, vy0)
    sx, sy, svx, svy = x0, y0, vx0, vy0
    sax, say = accel(sx, sy)
    ex, ey, evx, evy = x0, y0, vx0, vy0

    sym_max_e, sym_max_l = 0.0, 0.0
    sym_first_half_e, sym_second_half_e = 0.0, 0.0
    eul_max_e = 0.0
    prev_r = math.hypot(sx, sy)
    prev_prev_r = prev_r
    prev_ang = 0.0
    prev_prev_ang = 0.0
    peri_angles = [0.0]

    for k in range(1, total_steps + 1):
        if scheme == "yoshida4":
            for j in range(3):
                sx += Y_C[j] * dt * svx
                sy += Y_C[j] * dt * svy
                ax, ay = accel(sx, sy)
                svx += Y_D[j] * dt * ax
                svy += Y_D[j] * dt * ay
            sx += Y_C[3] * dt * svx
            sy += Y_C[3] * dt * svy
        else:
            svx += 0.5 * dt * sax
            svy += 0.5 * dt * say
            sx += dt * svx
            sy += dt * svy
            sax, say = accel(sx, sy)
            svx += 0.5 * dt * sax
            svy += 0.5 * dt * say

        eax, eay = accel(ex, ey)
        ex += dt * evx
        ey += dt * evy
        evx += dt * eax
        evy += dt * eay

        cur_r = math.hypot(sx, sy)
        cur_ang = math.atan2(sy, sx)
        if k >= 2 and prev_r < prev_prev_r and prev_r <= cur_r and ecc > 0.02:
            denom = prev_prev_r - 2.0 * prev_r + cur_r
            delta = 0.5 * (prev_prev_r - cur_r) / denom if denom > 1e-18 else 0.0
            delta = max(-0.5, min(0.5, delta))
            d_minus = (prev_ang - prev_prev_ang + math.pi) % (2.0 * math.pi) - math.pi
            d_plus = (cur_ang - prev_ang + math.pi) % (2.0 * math.pi) - math.pi
            ang = prev_ang + (delta * d_plus if delta >= 0.0 else delta * d_minus)
            peri_angles.append(ang)
        prev_prev_r = prev_r
        prev_r = cur_r
        prev_prev_ang = prev_ang
        prev_ang = cur_ang

        se = abs((energy(sx, sy, svx, svy) - e0) / abs(e0))
        sl = abs(((sx * svy - sy * svx) - l0) / abs(l0))
        br = math.hypot(ex, ey)
        ee = abs((energy(ex, ey, evx, evy) - e0) / abs(e0)) if br > 1e-4 else 10.0

        sym_max_e = max(sym_max_e, se)
        sym_max_l = max(sym_max_l, sl)
        eul_max_e = max(eul_max_e, ee)
        if k <= total_steps // 2:
            sym_first_half_e = max(sym_first_half_e, se)
        else:
            sym_second_half_e = max(sym_second_half_e, se)

    precess_rad = 0.0
    if len(peri_angles) >= 2:
        diffs = []
        for idx in range(1, len(peri_angles)):
            d = peri_angles[idx] - peri_angles[idx - 1]
            while d > math.pi:
                d -= 2.0 * math.pi
            while d < -math.pi:
                d += 2.0 * math.pi
            diffs.append(d)
        precess_rad = sum(diffs) / len(diffs)

    return {
        "sym_max_e": sym_max_e,
        "sym_max_l": sym_max_l,
        "sym_first_half_e": sym_first_half_e,
        "sym_second_half_e": sym_second_half_e,
        "eul_max_e": eul_max_e,
        "r_final": math.hypot(sx, sy),
        "precess_rad": precess_rad,
    }


class TestKeplerSymplectic(unittest.TestCase):
    def test_circular_orbit_analytic_limit(self) -> None:
        res = propagate_kepler(ecc=0.0, orbits=5, steps_per_orbit=120)
        self.assertAlmostEqual(res["r_final"], 1.0, delta=1e-4)
        self.assertLess(res["sym_max_l"], 1e-13)
        self.assertLess(res["sym_max_e"], 1e-3)

    def test_eccentric_angular_momentum_and_bounded_energy(self) -> None:
        res = propagate_kepler(ecc=0.72, orbits=40, steps_per_orbit=180, scheme="verlet")
        self.assertLess(res["sym_max_l"], 1e-12, f"Angular momentum drift too large: {res['sym_max_l']}")
        self.assertLess(res["sym_second_half_e"], res["sym_first_half_e"] * 1.05 + 1e-9)
        self.assertGreater(res["eul_max_e"], res["sym_max_e"] * 10.0)

    def test_yoshida4_fourth_order_convergence_and_einstein_1pn_precession(self) -> None:
        c1 = propagate_kepler(ecc=0.5, orbits=6, steps_per_orbit=80, gr_alpha=0.0, scheme="yoshida4")
        c2 = propagate_kepler(ecc=0.5, orbits=6, steps_per_orbit=160, gr_alpha=0.0, scheme="yoshida4")
        self.assertLess(c2["sym_max_l"], 1e-12)
        self.assertGreater(c1["sym_max_e"] / max(1e-16, c2["sym_max_e"]), 12.0)

        # Einstein 1PN formula: 6 * pi * alpha_GR / (1 - e^2) (weak-field regime alpha=2e-4)
        gr_alpha = 2.0e-4
        ecc = 0.5
        rel = propagate_kepler(ecc=ecc, orbits=15, steps_per_orbit=360, gr_alpha=gr_alpha, scheme="yoshida4")
        expected = 6.0 * math.pi * gr_alpha / (1.0 - ecc * ecc)
        rel_err = abs(rel["precess_rad"] - expected) / expected
        self.assertLess(rel["sym_max_l"], 1e-12)
        self.assertLess(rel_err, 0.01, f"1PN precession err {rel_err:.4f} vs Einstein {expected:.5f}")

    def test_js_prints_measured_angular_momentum_error(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertNotIn("< 1e-14 (EXACT)", js)
        self.assertIn("res.symMaxL.toExponential(2)", js)
        self.assertIn("yoshida4", js)


if __name__ == "__main__":
    unittest.main()

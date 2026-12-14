"""Independent reference tests for workbench/kepler-symplectic.html (tool-kepler-symplectic.js).

Checks:
1. Circular orbit limit (e = 0): exact unit radius r(t) = 1 and period T = 2*pi.
2. Symplectic Velocity Verlet angular-momentum invariant |Delta L / L0| < 1e-12 across 40
   eccentric orbits (e = 0.72) with bounded Hamiltonian energy oscillation (no secular drift).
3. Non-symplectic Explicit Euler exhibits secular energy growth far exceeding Verlet.
"""

from __future__ import annotations

import math
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-kepler-symplectic.js"


def propagate_kepler(ecc: float, orbits: int, steps_per_orbit: int) -> dict[str, float]:
    dt = 2.0 * math.pi / steps_per_orbit
    total_steps = orbits * steps_per_orbit
    x0, y0 = 1.0 - ecc, 0.0
    vx0, vy0 = 0.0, math.sqrt((1.0 + ecc) / (1.0 - ecc))
    e0 = 0.5 * (vx0 * vx0 + vy0 * vy0) - 1.0 / math.hypot(x0, y0)
    l0 = x0 * vy0 - y0 * vx0

    def accel(x: float, y: float) -> tuple[float, float]:
        r2 = x * x + y * y
        inv = -1.0 / (r2 * math.sqrt(r2))
        return x * inv, y * inv

    sx, sy, svx, svy = x0, y0, vx0, vy0
    sax, say = accel(sx, sy)
    ex, ey, evx, evy = x0, y0, vx0, vy0

    sym_max_e, sym_max_l = 0.0, 0.0
    sym_first_half_e, sym_second_half_e = 0.0, 0.0
    eul_max_e = 0.0

    for k in range(1, total_steps + 1):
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

        se = abs((0.5 * (svx * svx + svy * svy) - 1.0 / math.hypot(sx, sy) - e0) / abs(e0))
        sl = abs(((sx * svy - sy * svx) - l0) / abs(l0))
        br = math.hypot(ex, ey)
        ee = abs((0.5 * (evx * evx + evy * evy) - 1.0 / br - e0) / abs(e0)) if br > 1e-4 else 10.0

        sym_max_e = max(sym_max_e, se)
        sym_max_l = max(sym_max_l, sl)
        eul_max_e = max(eul_max_e, ee)
        if k <= total_steps // 2:
            sym_first_half_e = max(sym_first_half_e, se)
        else:
            sym_second_half_e = max(sym_second_half_e, se)

    return {
        "sym_max_e": sym_max_e,
        "sym_max_l": sym_max_l,
        "sym_first_half_e": sym_first_half_e,
        "sym_second_half_e": sym_second_half_e,
        "eul_max_e": eul_max_e,
        "r_final": math.hypot(sx, sy),
    }


class TestKeplerSymplectic(unittest.TestCase):
    def test_circular_orbit_analytic_limit(self) -> None:
        res = propagate_kepler(ecc=0.0, orbits=5, steps_per_orbit=120)
        self.assertAlmostEqual(res["r_final"], 1.0, delta=1e-4)
        self.assertLess(res["sym_max_l"], 1e-13)
        self.assertLess(res["sym_max_e"], 1e-3)

    def test_eccentric_angular_momentum_and_bounded_energy(self) -> None:
        res = propagate_kepler(ecc=0.72, orbits=40, steps_per_orbit=180)
        self.assertLess(res["sym_max_l"], 1e-12, f"Angular momentum drift too large: {res['sym_max_l']}")
        # Bounded energy: second-half max error stays within 5% of first-half max (zero secular growth)
        self.assertLess(res["sym_second_half_e"], res["sym_first_half_e"] * 1.05 + 1e-9)
        self.assertGreater(res["eul_max_e"], res["sym_max_e"] * 10.0)

    def test_js_prints_measured_angular_momentum_error(self) -> None:
        js = TOOL_JS.read_text("utf8")
        self.assertNotIn("< 1e-14 (EXACT)", js)
        self.assertIn("res.symMaxL.toExponential(2)", js)


if __name__ == "__main__":
    unittest.main()

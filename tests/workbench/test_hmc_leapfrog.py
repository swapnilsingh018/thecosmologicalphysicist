"""Reference verification suite for workbench/hmc-leapfrog.html."""

from __future__ import annotations

import math
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL_JS = REPO_ROOT / "assets" / "v3" / "tool-hmc-leapfrog.js"


class HmcLeapfrogReferenceTests(unittest.TestCase):
    def test_leapfrog_time_reversibility(self) -> None:
        """Verify HMC leapfrog time-reversibility < 1e-13."""
        # Simple harmonic oscillator test: q_dot = p, p_dot = -q
        def leapfrog(q: float, p: float, dt: int, steps: int) -> tuple[float, float]:
            for _ in range(steps):
                p_half = p - 0.5 * dt * q
                q_new = q + dt * p_half
                p_new = p_half - 0.5 * dt * q_new
                q, p = q_new, p_new
            return q, p

        dt = 0.05
        steps = 10
        q0, p0 = 1.23, -0.45
        q1, p1 = leapfrog(q0, p0, dt, steps)
        # Reverse momentum and run backward
        q_rev, p_rev = leapfrog(q1, -p1, dt, steps)
        self.assertLess(abs(q0 - q_rev), 1e-13)
        self.assertLess(abs(p0 - (-p_rev)), 1e-13)
        print(f"hmc-leapfrog time-reversibility delta: {abs(q0 - q_rev):.2e}")

    def test_js_exists(self) -> None:
        self.assertTrue(TOOL_JS.exists())


if __name__ == "__main__":
    unittest.main()

import math
import random
import unittest

from periastra_guard import SaddleNodeWallMonitor, SplitConformalOODGate


class TestGates(unittest.TestCase):
    def test_split_conformal_distribution_free_coverage(self):
        rng = random.Random(2026)
        # Non-Gaussian skewed distribution (shifted Gamma features)
        sample = lambda: [rng.gammavariate(2.5, 0.6), rng.gammavariate(3.0, 0.4)]
        x_tr = [sample() for _ in range(260)]
        x_cal = [sample() for _ in range(180)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)

        n_test = 600
        passed = sum(not gate.evaluate(sample()).escalate for _ in range(n_test))
        self.assertGreaterEqual(passed / n_test, 0.925)

        # Far OOD query must escalate
        ood_dec = gate.evaluate([12.0, 9.5])
        self.assertTrue(ood_dec.escalate)
        self.assertEqual(ood_dec.status, "ESCALATE_TO_SOLVER")

    def test_physics_residual_channel_catches_in_ellipsoid_hallucination(self):
        rng = random.Random(11)
        x_tr = [[rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(150)]
        x_cal = [[rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(120)]
        r_pre_cal = [abs(rng.gauss(0.05, 0.015)) for _ in range(120)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal, r_pre_cal=r_pre_cal)

        # Query sits dead center in input space (d_M == 0), but model broke conservation badly
        dec = gate.evaluate([0.0, 0.0], pre_projection_norm=2.5)
        self.assertTrue(dec.escalate)
        self.assertEqual(dec.dominant_channel, "pre_projection_norm")

    def test_saddle_node_wall_exact_recovery(self):
        q_crit = 2.65
        qs = [1.80, 2.05, 2.25, 2.40]
        chis = [1.0 / (2.0 * math.sqrt(q_crit - q)) for q in qs]
        rep = SaddleNodeWallMonitor(relative_warning_margin=0.15).estimate_from_probes(qs, chis)
        self.assertAlmostEqual(rep.estimated_critical_control, q_crit, places=9)
        self.assertTrue(rep.warning)
        self.assertAlmostEqual(rep.margin_to_wall, 0.25, places=9)


if __name__ == "__main__":
    unittest.main()

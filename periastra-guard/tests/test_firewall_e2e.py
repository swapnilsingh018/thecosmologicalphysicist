import random
import unittest

from periastra_guard import (
    DykstraAdmissibleProjector,
    OrthogonalConservationProjector,
    PhysicsCertificate,
    PhysicsFirewall,
    SplitConformalOODGate,
)
from periastra_guard.lawbench import run_lawbench


class TestFirewallE2E(unittest.TestCase):
    def test_guarded_inference_escalation_and_tamper_detection(self):
        rng = random.Random(31415)
        N = 40
        t_in = 300.0
        a_in = [0.2 if i < 5 else 0.0 for i in range(N)]
        a_out = [0.2 if i >= N - 5 else 0.0 for i in range(N)]
        aff = OrthogonalConservationProjector([a_in, a_out])
        dyk = DykstraAdmissibleProjector(aff, y_min=t_in)

        x_tr = [[rng.gauss(1.8, 0.3), rng.gauss(3.2, 0.4)] for _ in range(160)]
        x_cal = [[rng.gauss(1.8, 0.3), rng.gauss(3.2, 0.4)] for _ in range(100)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)

        # 3-member synthetic surrogate ensemble with deliberate bias
        def make_member(bias):
            return lambda x: [t_in + bias + (x[0] * 4.5 / max(0.5, x[1])) * (i / (N - 1)) for i in range(N)]

        fallback_calls = {"count": 0}

        def fvm_fallback(x):
            fallback_calls["count"] += 1
            t_out = t_in + (x[0] * 1000.0) / (x[1] * 0.01667 * 4182.0)
            return [t_in if i < 5 else (t_out if i >= N - 5 else t_in + (t_out - t_in) * (i / N)) for i in range(N)]

        fw = PhysicsFirewall(
            model=[make_member(1.5), make_member(1.8), make_member(2.1)],
            projector=dyk,
            ood_gate=gate,
            fallback_solver=fvm_fallback,
            regime="cold_plate_cht",
        )

        # In-distribution query -> CERTIFIED without fallback
        x_id = [1.8, 3.2]
        t_out_id = t_in + (x_id[0] * 1000.0) / (x_id[1] * 0.01667 * 4182.0)
        res_id = fw.predict(x_id, constraint_b=[t_in, t_out_id])
        self.assertEqual(res_id.certificate.status, "CERTIFIED")
        self.assertFalse(res_id.used_fallback)
        self.assertEqual(fallback_calls["count"], 0)
        self.assertLess(res_id.certificate.conservation_residuals["post_projection_max_abs"], 1e-11)
        self.assertTrue(res_id.certificate.verify())

        # Out-of-distribution query -> escalates and runs FVM fallback
        x_ood = [3.5, 1.0]
        t_out_ood = t_in + (x_ood[0] * 1000.0) / (x_ood[1] * 0.01667 * 4182.0)
        res_ood = fw.predict(x_ood, constraint_b=[t_in, t_out_ood])
        self.assertEqual(res_ood.certificate.status, "FALLBACK_SOLVER_EXECUTED")
        self.assertTrue(res_ood.used_fallback)
        self.assertEqual(fallback_calls["count"], 1)
        self.assertTrue(res_ood.certificate.verify())

        # Round-trip JSON + tamper resistance
        raw_json = res_ood.certificate.to_json()
        parsed = PhysicsCertificate.from_json(raw_json)
        self.assertTrue(parsed.verify())
        parsed.status = "CERTIFIED"  # Tamper 1 field
        self.assertFalse(parsed.verify())

    def test_lawbench_full_suite(self):
        rep = run_lawbench()
        self.assertLess(rep["thermal_dykstra"]["guarded_energy_leak_pct"], 1e-10)
        self.assertGreaterEqual(rep["thermal_dykstra"]["min_temp_margin_k"], -1e-12)
        self.assertLess(rep["cryo_nonlinear_debye"]["enthalpy_rel_err"], 1e-12)
        self.assertLess(rep["mhd_solenoidality"]["mac_2d_dimless_div_max"], 1e-15)
        self.assertLess(rep["mhd_solenoidality"]["yee_3d_div_max"], 1e-13)
        self.assertGreaterEqual(rep["conformal_and_wall"]["ood_escalation_recall"], 0.99)
        self.assertAlmostEqual(rep["conformal_and_wall"]["wall_q_crit_est"], 2.60, places=9)


if __name__ == "__main__":
    unittest.main()

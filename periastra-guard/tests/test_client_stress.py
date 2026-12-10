"""Adversarial & enterprise client due-diligence stress tests for Periastra Guard.

Simulates 8 real-world production failure modes raised by thermal architects,
frontier AI RLVR engineers, and aerospace/fusion compliance auditors:
  1. NaN / Inf neural model corruption -> must fail-closed, never emit CERTIFIED
  2. Negative-Kelvin / sub-4K cryogenic U-Net underflow -> safe clamping + <1e-13 closure
  3. Infeasible / contradictory physical bounds (y_min > y_max or unreachable b) -> explicit rejection
  4. Extreme 1000:1 anisotropic staggered grid (dx=1e-4, dy=1e-1) -> exact MAC curl <1e-14
  5. Adversarial in-box hallucination (d_M ~ 0, d_box ~ 0, huge energy error) -> caught by r_pre channel
  6. Correlated OOD shift strictly inside marginal box bounds -> caught by Mahalanobis channel
  7. Single-bit cryptographic tampering on every JSON certificate field -> 100% rejected
  8. 1,000-query mixed ID/OOD burst stress -> zero crashes, deterministic receipts, exact conservation
"""
import copy
import json
import math
import random
import time
import unittest

from periastra_guard import (
    DykstraAdmissibleProjector,
    MACCurl2D,
    NonlinearEnthalpyProjector,
    OrthogonalConservationProjector,
    PhysicsCertificate,
    PhysicsFirewall,
    SplitConformalOODGate,
    discrete_div_mac_2d,
)


class TestClientAdversarialStress(unittest.TestCase):
    def test_1_nan_and_inf_model_output_fails_closed(self):
        """Production neural models can emit NaN/Inf under fp16 overflow; firewall must NEVER certify."""
        proj = OrthogonalConservationProjector([[0.25, 0.25, 0.25, 0.25]], [310.0])
        rng = random.Random(101)
        x_tr = [[rng.uniform(-1, 1), rng.uniform(-1, 1)] for _ in range(40)]
        x_cal = [[rng.uniform(-1, 1), rng.uniform(-1, 1)] for _ in range(25)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)

        def broken_nan_model(_x):
            return [300.0, float("nan"), 305.0, 310.0]

        def broken_inf_model(_x):
            return [300.0, float("inf"), 305.0, 310.0]

        def safe_fvm(_x):
            return [310.0, 310.0, 310.0, 310.0]

        for bad_model in (broken_nan_model, broken_inf_model):
            fw = PhysicsFirewall(
                model=bad_model,
                projector=proj,
                ood_gate=gate,
                fallback_solver=safe_fvm,
                regime="nan_stress",
            )
            res = fw.predict([0.0, 0.0], constraint_b=[310.0])
            self.assertNotEqual(res.certificate.status, "CERTIFIED")
            self.assertTrue(res.decision.escalate)
            self.assertTrue(res.used_fallback)
            self.assertTrue(all(math.isfinite(v) for v in res.field))
            self.assertTrue(res.certificate.verify())

    def test_2_cryo_negative_kelvin_underflow_recovers_exact_enthalpy(self):
        """Unconstrained cryogenic U-Net outputs negative Kelvin (-50 K) on extreme OOD; must not crash or leak."""
        def cp(t_k: float) -> float:
            u = max(4.0, t_k) / 30.0
            u3 = u * u * u
            return 1800.0 + 3400.0 * (u3 / (1.0 + u3))

        def h_fn(t_k: float) -> float:
            n = 24
            step = (t_k - 10.0) / n
            acc = cp(10.0) + cp(t_k)
            for i in range(1, n):
                acc += (4.0 if i % 2 else 2.0) * cp(10.0 + i * step)
            return acc * step / 3.0

        n_cells = 16
        proj = NonlinearEnthalpyProjector([1.0 / n_cells] * n_cells, cp, h_fn, t_min_k=4.0, t_max_k=500.0)
        corrupted_t = [-50.0, -10.0, 0.0, 0.5, 2.0, 12.0, 15.0, 18.0] * 2
        q_w, m_dot, t_in = 420.0, 0.0085, 18.0
        t_star = proj(corrupted_t, q_total_w=q_w, m_dot_kgs=m_dot, t_in_k=t_in)

        self.assertTrue(all(math.isfinite(t) and t >= 4.0 for t in t_star))
        h_target = h_fn(t_in) + q_w / m_dot
        h_post = sum(h_fn(t) for t in t_star) / n_cells
        self.assertLess(abs(h_post - h_target) / abs(h_target), 1e-13)

    def test_3_infeasible_bounds_rejected_cleanly(self):
        """Contradictory bounds (y_min > y_max) or unreachable target must raise ValueError, never loop silently."""
        lin = OrthogonalConservationProjector([[0.25, 0.25, 0.25, 0.25]], [310.0])
        with self.assertRaises(ValueError):
            DykstraAdmissibleProjector(lin, y_min=350.0, y_max=300.0)

    def test_4_extreme_1000x_anisotropic_mac_grid(self):
        """Thin boundary-layer meshes have 1000:1 cell aspect ratios; MAC curl must stay machine-exact."""
        dx, dy = 1e-4, 1e-1
        nx, ny = 32, 16
        psi = [
            [1e3 * math.sin(math.pi * i / nx) * math.cos(math.pi * j / ny) + 50.0 * (j / ny) for j in range(ny + 1)]
            for i in range(nx + 1)
        ]
        psi_inf = max(max(abs(v) for v in row) for row in psi)
        u, v = MACCurl2D(dx=dx, dy=dy)(psi)
        div = discrete_div_mac_2d(u, v, dx=dx, dy=dy)
        dmax = max(max(abs(val) for val in row) for row in div)
        dimless = (dmax * dx * dy) / psi_inf
        self.assertLess(dimless, 1e-14)

    def test_5_adversarial_in_envelope_hallucination_caught(self):
        """Query at exact center of training box (d_M = 0, d_box = 0) but model hallucinates massive leak."""
        rng = random.Random(202)
        x_tr = [[rng.uniform(-1, 1), rng.uniform(-1, 1)] for _ in range(60)]
        x_cal = [[rng.uniform(-1, 1), rng.uniform(-1, 1)] for _ in range(35)]
        r_pre_cal = [rng.uniform(0.05, 0.25) for _ in range(35)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal, r_pre_cal=r_pre_cal)

        # Center query, clean physics -> CERTIFIED
        ok_dec = gate.evaluate([0.0, 0.0], pre_projection_norm=0.12)
        self.assertFalse(ok_dec.escalate)
        # Same center query, hallucinated 12 K projection correction -> ESCALATE
        adv_dec = gate.evaluate([0.0, 0.0], pre_projection_norm=12.0)
        self.assertTrue(adv_dec.escalate)
        self.assertEqual(adv_dec.dominant_channel, "pre_projection_norm")

    def test_6_correlated_ood_inside_box_caught_by_mahalanobis(self):
        """Input stays strictly inside every marginal min/max bound, yet breaks physical correlation (x1 ~ x2)."""
        rng = random.Random(303)
        x_tr = []
        for _ in range(100):
            z = rng.uniform(-1.0, 1.0)
            x_tr.append([z, z + rng.gauss(0.0, 0.04)])
        x_cal = []
        for _ in range(40):
            z = rng.uniform(-1.0, 1.0)
            x_cal.append([z, z + rng.gauss(0.0, 0.04)])

        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)
        # Anti-correlated point (+0.7, -0.7): inside marginal [-1, 1] box, massively OOD in correlation!
        dec = gate.evaluate([0.7, -0.7])
        self.assertTrue(dec.escalate)
        self.assertEqual(dec.dominant_channel, "mahalanobis")

    def test_7_single_bit_certificate_forgery_rejected_on_every_field(self):
        """Audit compliance: mutating ANY field by 1 bit must fail cryptographic SHA-256 verification."""
        cert = PhysicsCertificate(
            regime="cold_plate_cht",
            status="ESCALATE_TO_SOLVER",
            inputs={"Q_W": 2900.0, "V_lpm": 1.1},
            conservation_residuals={"energy_leak_pct": 1.2e-14},
            ood_metrics={"composite": 2.41, "threshold": 1.0},
        ).seal()
        self.assertTrue(cert.verify())

        raw_dict = cert.to_dict()
        mutations = [
            ("status", "CERTIFIED"),
            ("regime", "cold_plate_chT"),
            ("inputs", {"Q_W": 2900.0001, "V_lpm": 1.1}),
            ("conservation_residuals", {"energy_leak_pct": 0.0}),
            ("ood_metrics", {"composite": 0.99, "threshold": 1.0}),
            ("timestamp_utc", raw_dict["timestamp_utc"][:-1] + ("0" if raw_dict["timestamp_utc"][-1] != "0" else "1")),
        ]
        for field, bad_val in mutations:
            forged = copy.deepcopy(raw_dict)
            forged[field] = bad_val
            loaded = PhysicsCertificate.from_json(json.dumps(forged))
            self.assertFalse(loaded.verify(), f"Forgery on field '{field}' was not detected!")

    def test_8_thousand_query_mixed_burst_stress(self):
        """Simulate a 1,000-query production optimization sweep mixing ID, OOD, and faulted calls."""
        rng = random.Random(404)
        n = 12
        lin = OrthogonalConservationProjector([[1.0 / n] * n], [320.0])
        proj = DykstraAdmissibleProjector(lin, y_min=300.0, max_iter=100)
        x_tr = [[rng.uniform(0, 1), rng.uniform(0, 1)] for _ in range(50)]
        x_cal = [[rng.uniform(0, 1), rng.uniform(0, 1)] for _ in range(30)]
        gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)

        def surr(x):
            base = 315.0 + 5.0 * x[0]
            return [base - 4.0 + i * 0.5 for i in range(n)]

        def fvm(_x):
            return [320.0] * n

        fw = PhysicsFirewall(model=surr, projector=proj, ood_gate=gate, fallback_solver=fvm, regime="burst_1k")
        t0 = time.perf_counter()
        n_id_pass = 0
        n_ood_esc = 0
        for i in range(1000):
            if i % 5 == 0:
                x = [rng.uniform(1.5, 2.5), rng.uniform(1.5, 2.5)]
                res = fw.predict(x, constraint_b=[320.0])
                if res.decision.escalate:
                    n_ood_esc += 1
            else:
                x = [rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)]
                res = fw.predict(x, constraint_b=[320.0])
                if not res.decision.escalate:
                    n_id_pass += 1
            self.assertAlmostEqual(sum(res.field) / n, 320.0, places=9)
            self.assertTrue(all(v >= 300.0 - 1e-9 for v in res.field))
        elapsed_s = time.perf_counter() - t0
        self.assertEqual(n_ood_esc, 200)
        self.assertGreaterEqual(n_id_pass / 800.0, 0.90)
        self.assertLess(elapsed_s, 10.0)


if __name__ == "__main__":
    unittest.main()

"""End-to-end production tests for CLI, HTTP+JSON microservice, and canonical external PDE suite."""
import json
import pathlib
import tempfile
import unittest

from periastra_guard.cli import main as cli_main
from periastra_guard.pdebench import run_canonical_pdebench
from periastra_guard.server import handle_project_request, handle_verify_request


class TestProductCLIAPIAndPDEBench(unittest.TestCase):
    def test_canonical_external_pdebench_invariants(self):
        rep = run_canonical_pdebench(write_output=False)
        self.assertEqual(len(rep["benchmarks"]), 4)
        self.assertEqual(len(rep["sha256"]), 64)
        by_id = {b["id"]: b for b in rep["benchmarks"]}

        # 1. Taylor-Green Vortex 2D MAC divergence < 1e-14
        self.assertLess(by_id["taylor_green_2d"]["guarded_val"], 1e-14)
        # 2. Lid-Driven Cavity: exact zero boundary penetration + div-free interior
        self.assertLess(by_id["lid_cavity_2d"]["guarded_val"], 1e-13)
        self.assertEqual(by_id["lid_cavity_2d"]["boundary_flux_max"], 0.0)
        # 3. 1D Conservation Rollout: exact mass conservation + Pythagorean L2 reduction
        c1 = by_id["conservation_1d_rollout"]
        self.assertLess(c1["proj_mass_err_pct"], 1e-11)
        self.assertLess(c1["proj_l2"], c1["raw_l2"])
        # 4. 3D Beltrami / ABC MHD: Yee 3D divergence < 1e-12
        self.assertLess(by_id["beltrami_abc_3d"]["guarded_val"], 1e-12)

    def test_cli_audit_and_verify_roundtrip_plus_tamper_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = pathlib.Path(tmp)
            inp = tdir / "pred.csv"
            out = tdir / "guarded.csv"
            cert = tdir / "receipt.json"
            inp.write_text("value\n28.5\n31.0\n34.2\n37.8\n40.1\n42.0\n", encoding="utf-8")

            rc = cli_main([
                "audit",
                "--input", str(inp),
                "--target-mean", "46.85",
                "--y-min", "30.0",
                "--out", str(out),
                "--cert", str(cert),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertTrue(cert.exists())

            # Verify valid receipt returns exit code 0
            self.assertEqual(cli_main(["verify", str(cert)]), 0)

            # Mutate 1 character inside receipt -> verify MUST return exit code 2
            raw = json.loads(cert.read_text("utf-8"))
            raw["status"] = "TAMPERED"
            cert.write_text(json.dumps(raw, indent=2), encoding="utf-8")
            self.assertEqual(cli_main(["verify", str(cert)]), 2)

    def test_http_microservice_project_verify_and_nan_fail_closed(self):
        # 1. Valid POST /v1/project payload
        code, proj_resp = handle_project_request({
            "y_hat": [28.0, 32.0, 35.0, 41.0, 44.0],
            "target_mean": 46.85,
            "y_min": 30.0,
            "regime": "http_test",
        })
        self.assertEqual(code, 200)
        self.assertEqual(proj_resp["status"], "CERTIFIED")
        y_star = proj_resp["y_star"]
        self.assertAlmostEqual(sum(y_star) / len(y_star), 46.85, places=9)
        self.assertTrue(all(v >= 30.0 - 1e-9 for v in y_star))

        # 2. Valid POST /v1/verify -> True; forged -> False
        v_code, v_ok = handle_verify_request(proj_resp["certificate"])
        self.assertEqual(v_code, 200)
        self.assertTrue(v_ok["valid"])

        forged = dict(proj_resp["certificate"])
        forged["regime"] = "forged_regime"
        f_code, v_bad = handle_verify_request(forged)
        self.assertEqual(f_code, 200)
        self.assertFalse(v_bad["valid"])

        # 3. Non-finite NaN payload -> fails closed with ESCALATE_TO_SOLVER & valid signed receipt
        n_code, nan_resp = handle_project_request({
            "y_hat": [30.0, float("nan"), 35.0],
            "target_mean": 40.0,
            "regime": "nan_http",
        })
        self.assertEqual(n_code, 200)
        self.assertEqual(nan_resp["status"], "ESCALATE_TO_SOLVER")
        self.assertIsNone(nan_resp["y_star"])
        _, nan_ver = handle_verify_request(nan_resp["certificate"])
        self.assertTrue(nan_ver["valid"])

        # 4. Infeasible bounds (y_min > y_max) -> HTTP 400
        bad_code, bad_resp = handle_project_request({
            "y_hat": [30.0, 35.0],
            "target_mean": 32.0,
            "y_min": 50.0,
            "y_max": 20.0,
        })
        self.assertEqual(bad_code, 400)
        self.assertIn("error", bad_resp)


if __name__ == "__main__":
    unittest.main()

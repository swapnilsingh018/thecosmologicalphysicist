import pathlib
import unittest

from periastra_guard.real_audit import run_real_audit


class TestRealMultiphysicsDatasets(unittest.TestCase):
    def test_real_646_case_empirical_audit(self):
        repo_root = pathlib.Path(__file__).resolve().parents[2]
        if not (repo_root / "thermal-twin/data/surrogate_bundle.json").exists():
            self.skipTest("Standalone package install without repository FVM corpora")

        report = run_real_audit(repo_root=repo_root, write_outputs=False)
        self.assertEqual(report["total_real_fvm_cases"], 646)
        self.assertEqual(len(report["audit_sha256"]), 64)

        # 1. Thermal-Twin: live trained 5-member PyTorch ensemble + Dykstra + Split-Conformal
        tt = report["thermal_twin"]
        self.assertLess(tt["max_guarded_leak_pct"], 1e-10)
        self.assertGreaterEqual(tt["live_id_pass_rate"], 0.85)
        self.assertGreaterEqual(tt["live_ood_escalation_recall"], 0.90)

        # 2. Cryo-TPMS 18 K: real 96x32 U-Net & PC-UFNO fields projected via NonlinearEnthalpyProjector
        cryo = report["cryo_tpms"]
        self.assertEqual(cryo["n_fvm_runs"], 156)
        for split_key in ("id0", "ood1"):
            fa = cryo["real_field_projection"][split_key]
            self.assertLess(fa["unet_guarded_enthalpy_rel_err"], 1e-12)
            self.assertLess(fa["ufno_guarded_enthalpy_rel_err"], 1e-12)

        # 3. 10 T Fusion MHD: real 108 FVM DoE runs + MAC non-periodic curl on real velocity field
        mhd = report["fusion_mhd"]
        self.assertEqual(mhd["n_fvm_runs"], 108)
        self.assertLess(mhd["live_mac_curl_dimless_div_max"], 1e-14)
        self.assertGreaterEqual(mhd["conformal_ood_recall"], 0.85)

        # 4. 32-Hi HBM thermal runaway scaling
        hbm = report["hbm_32hi"]
        self.assertEqual(hbm["n_fvm_runs"], 92)
        self.assertGreater(hbm["uniform_32hi_t_mem_c"], 200.0)
        self.assertLess(hbm["coupled_32hi_t_mem_c"], 85.0)


if __name__ == "__main__":
    unittest.main()

import pathlib
import unittest

from periastra_guard.cpu_bench import run_cpu_benchmark


class TestCPUBenchmark(unittest.TestCase):
    def test_cpu_benchmark_suite_invariants_and_timings(self):
        repo_root = pathlib.Path(__file__).resolve().parents[2]
        if not (repo_root / "thermal-twin/data/surrogate_bundle.json").exists():
            self.skipTest("Standalone package install without repository FVM corpora")

        report = run_cpu_benchmark(repo_root=repo_root, quick=True, write_output=False)
        self.assertEqual(len(report["kernels"]), 6)
        self.assertEqual(len(report["bench_sha256"]), 64)
        self.assertGreaterEqual(report["hardware"]["logical_cores"], 1)

        by_name = {k["kernel"]: k for k in report["kernels"]}
        self.assertLess(by_name["Dykstra 2D Admissible Projector"]["verified_residual"], 1e-10)
        self.assertLess(by_name["18 K Debye Nonlinear h(T) + Dykstra"]["verified_residual"], 1e-12)
        self.assertLess(by_name["2D MAC Staggered Curl (192×64)"]["verified_residual"], 1e-14)
        self.assertLess(by_name["3D Yee Vector-Potential Curl (16³)"]["verified_residual"], 1e-11)
        self.assertEqual(by_name["Split-Conformal Gate + SHA-256 Cert"]["verified_residual"], 0.0)
        for k in report["kernels"]:
            self.assertGreater(k["p50_ms"], 0.0)
            self.assertGreater(k["throughput_ops_s"], 0.0)


if __name__ == "__main__":
    unittest.main()

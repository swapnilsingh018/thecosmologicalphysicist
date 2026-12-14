"""Unit tests for the standalone periastra_adjoint_cht package."""

from __future__ import annotations

import contextlib
import io
import json
import math
import unittest

from periastra_adjoint_cht import (
    ColdPlateParams,
    build_heat_map,
    check_filtered_finite_difference,
    check_finite_difference,
    evaluate_darcy_cht,
    evaluate_filtered_darcy_cht,
    heaviside_project,
    helmholtz_filter,
    k_mob,
    optimize_topology,
)
from periastra_adjoint_cht.cli import main as cli_main


class TestPeriastraAdjointCht(unittest.TestCase):
    def test_uniform_1d_darcy_analytic_limit(self) -> None:
        params = ColdPlateParams(nx=8, ny=8, dp_pa=20000.0, q_total_w=1200.0, vol_frac=0.55)
        gamma = [0.55] * 64
        q_cell = build_heat_map(8, 8, 1200.0, preset="uniform")
        res = evaluate_darcy_cht(gamma, q_cell, params, need_adjoint=False)

        expected_flow = k_mob(0.55, params) * params.h_ch * params.dp_pa
        self.assertAlmostEqual(res.q_flow_in, expected_flow, delta=expected_flow * 1e-11)
        self.assertLess(res.max_mass_res, 1e-14)
        self.assertLess(res.first_law_err, 1e-12)
        out_mean = sum(res.theta[j * 8 + 7] for j in range(8)) / 8.0
        self.assertAlmostEqual(out_mean, 1200.0 / (params.rho_cp * expected_flow), delta=1e-9)

    def test_discrete_adjoint_matches_central_fd(self) -> None:
        params = ColdPlateParams(nx=8, ny=8, dp_pa=20000.0, q_total_w=1400.0)
        gamma = [0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j)) for j in range(8) for i in range(8)]
        q_cell = build_heat_map(8, 8, 1400.0, preset="hotspot")
        fd = check_finite_difference(gamma, q_cell, params, eps=1e-6, tol=1e-5, n_cells=8)
        self.assertTrue(fd.passed)
        self.assertLess(fd.max_rel_err, 1e-6)

    def test_helmholtz_heaviside_chain_adjoint_matches_central_fd(self) -> None:
        params = ColdPlateParams(nx=8, ny=8, dp_pa=20000.0, q_total_w=1400.0, helmholtz_radius=1.2, heaviside_beta=4.0)
        rho = [0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j)) for j in range(8) for i in range(8)]
        rt = helmholtz_filter(rho, 8, 8, params.helmholtz_radius)
        self.assertLess(abs(sum(rt) - sum(rho)), 1e-12)

        gam_lin, dgam_lin = heaviside_project(rt, beta=0.0, eta=0.5)
        self.assertLess(max(abs(a - b) for a, b in zip(gam_lin, rt)), 1e-15)
        self.assertTrue(all(abs(d - 1.0) < 1e-15 for d in dgam_lin))

        q_cell = build_heat_map(8, 8, 1400.0, preset="hotspot")
        fres = evaluate_filtered_darcy_cht(rho, q_cell, params, need_adjoint=True)
        self.assertLess(fres.first_law_err, 1e-12)

        fd_chain = check_filtered_finite_difference(rho, q_cell, params, eps=1e-6, tol=1e-5, n_cells=8)
        self.assertTrue(fd_chain.passed)
        self.assertLess(fd_chain.max_rel_err, 1e-6)

    def test_topology_optimization_reduces_objective_and_conserves_volume(self) -> None:
        params = ColdPlateParams(nx=8, ny=8, dp_pa=20000.0, q_total_w=1400.0, vol_frac=0.55, helmholtz_radius=1.2, heaviside_beta=4.0)
        opt = optimize_topology(params, n_iters=10, step_size=0.22, preset="hotspot")
        self.assertLess(opt.final.objective, opt.initial.objective)
        self.assertAlmostEqual(opt.mean_gamma, 0.55, places=8)
        self.assertLess(opt.final.max_mass_res, 1e-14)
        self.assertLess(opt.final.first_law_err, 1e-12)

    def test_cli_subcommands_return_valid_json(self) -> None:
        for argv in (
            ["solve", "--nx", "6", "--ny", "6"],
            ["check-fd", "--nx", "6", "--ny", "6", "--tol", "1e-5"],
            ["optimize", "--nx", "6", "--ny", "6", "--iters", "4"],
        ):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli_main(argv)
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertIsInstance(data, dict)


if __name__ == "__main__":
    unittest.main()

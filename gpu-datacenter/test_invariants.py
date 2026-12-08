"""Verification & gradient-exactness tests for gpu-datacenter/diff_dc_solver.py."""
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diff_dc_solver import (  # noqa: E402
    BrickConfig,
    forward_brick,
    make_power_maps,
    uniform_logits,
)


class TestDiffDatacenterPhysics(unittest.TestCase):
    def test_analytical_darcy_and_conservation(self) -> None:
        cfg = BrickConfig(nx=24, ny=24, q_total_w=1200.0)
        dev, dt = torch.device("cpu"), torch.float64
        eps_0, phi_0 = uniform_logits(cfg, eps_target=0.55, phi_target=0.14, device=dev, dtype=dt)
        q_logic, q_mem = make_power_maps(cfg, dev, dt)
        out = forward_brick(eps_0, phi_0, cfg, q_logic, q_mem, filter_design=False)

        # Analytical linear pressure profile p(x) = dp * (1 - (i + 0.5)/nx)
        dx = cfg.length_m / cfg.nx
        x_norm = (torch.arange(cfg.nx, dtype=dt) + 0.5) / cfg.nx
        p_exact = cfg.dp_drive_pa * (1.0 - x_norm).view(1, 1, 1, cfg.nx).expand_as(out["p"])
        p_err = (out["p"] - p_exact).abs().max().item() / cfg.dp_drive_pa

        self.assertLess(p_err, 1e-10, f"Darcy analytical pressure error {p_err}")
        self.assertLess(out["div_u_rms"].item(), 1e-10, "Darcy mass divergence nonzero")
        self.assertLess(out["energy_rel_err"].item(), 1e-7, f"First-law leak {out['energy_rel_err'].item()}")

    def test_ift_adjoint_matches_central_finite_difference(self) -> None:
        torch.manual_seed(7)
        cfg = BrickConfig(nx=16, ny=16, q_total_w=1350.0, n_tiers=12)
        dev, dt = torch.device("cpu"), torch.float64
        eps_0, phi_0 = uniform_logits(cfg, eps_target=0.52, phi_target=0.14, device=dev, dtype=dt)
        eps_p = (eps_0 + 0.25 * torch.randn_like(eps_0)).detach().requires_grad_(True)
        phi_p = (phi_0 + 0.20 * torch.randn_like(phi_0)).detach().requires_grad_(True)
        q_logic, q_mem = make_power_maps(cfg, dev, dt)

        def loss_fn(er, pr):
            out = forward_brick(er, pr, cfg, q_logic, q_mem, filter_design=True)
            # Smooth differentiable peak + pump objective
            t_soft = 5.0 * torch.logsumexp((out["T_mem"] - cfg.t_in_k) / 5.0, dim=(-2, -1)).sum()
            return t_soft + 0.4 * out["p_pump_w"]

        val = loss_fn(eps_p, phi_p)
        g_eps, g_phi = torch.autograd.grad(val, (eps_p, phi_p))

        # Check 4 deterministic probe coordinates against central finite difference
        h = 1e-6
        probes = [(4, 5), (7, 9), (10, 4), (12, 11)]
        max_rel_eps, max_rel_phi = 0.0, 0.0
        for iy, ix in probes:
            # eps finite diff
            e_plus = eps_p.detach().clone(); e_plus[0, 0, iy, ix] += h
            e_minus = eps_p.detach().clone(); e_minus[0, 0, iy, ix] -= h
            fd_e = (loss_fn(e_plus, phi_p.detach()).item() - loss_fn(e_minus, phi_p.detach()).item()) / (2 * h)
            ad_e = g_eps[0, 0, iy, ix].item()
            max_rel_eps = max(max_rel_eps, abs(ad_e - fd_e) / max(abs(fd_e), 1e-9))

            # phi finite diff
            p_plus = phi_p.detach().clone(); p_plus[0, 0, iy, ix] += h
            p_minus = phi_p.detach().clone(); p_minus[0, 0, iy, ix] -= h
            fd_p = (loss_fn(eps_p.detach(), p_plus).item() - loss_fn(eps_p.detach(), p_minus).item()) / (2 * h)
            ad_p = g_phi[0, 0, iy, ix].item()
            max_rel_phi = max(max_rel_phi, abs(ad_p - fd_p) / max(abs(fd_p), 1e-9))

        print(f"[GRAD CHECK] max rel err eps={max_rel_eps:.3e}, phi={max_rel_phi:.3e}")
        self.assertLess(max_rel_eps, 1e-3, f"Adjoint eps grad mismatch: {max_rel_eps}")
        self.assertLess(max_rel_phi, 1e-3, f"Adjoint phi grad mismatch: {max_rel_phi}")


if __name__ == "__main__":
    unittest.main()

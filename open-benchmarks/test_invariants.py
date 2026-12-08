"""Deterministic invariant checks for GaugeCurl2D, EnthalpyConservingProjection, and TrustGate."""
import sys
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from physics_operators import (  # noqa: E402
    EnthalpyConservingProjection,
    GaugeCurl2D,
    MahalanobisTrustGate,
    discrete_divergence_2d,
)


class TestConservationInvariants(unittest.TestCase):
    def test_gauge_curl_exact_divergence_zero(self) -> None:
        torch.manual_seed(42)
        op = GaugeCurl2D(dx=0.025, dy=0.05)
        psi = torch.randn(4, 1, 64, 96, dtype=torch.float64)
        u, v = op(psi)
        div = discrete_divergence_2d(u, v, dx=0.025, dy=0.05)
        self.assertLess(div.abs().max().item(), 1e-12)

    def test_solid_mask_preserves_zero_flux_and_zero_div(self) -> None:
        torch.manual_seed(7)
        op = GaugeCurl2D(dx=0.1, dy=0.1)
        psi = torch.randn(2, 1, 32, 32, dtype=torch.float64)
        wall_dist = torch.ones_like(psi)
        wall_dist[:, :, 10:20, 12:22] = 0.0
        u, v = op(psi, wall_dist=wall_dist)
        div = discrete_divergence_2d(u, v, dx=0.1, dy=0.1)
        self.assertLess(div.abs().max().item(), 1e-12)
        self.assertEqual(u[:, :, 12:18, 14:20].abs().max().item(), 0.0)
        self.assertEqual(v[:, :, 12:18, 14:20].abs().max().item(), 0.0)

    def test_enthalpy_projection_closes_first_law_under_adversarial_drift(self) -> None:
        torch.manual_seed(11)
        cp = 4182.0
        proj = EnthalpyConservingProjection(fluid_cp=cp)
        raw_t = 305.0 + 18.0 * torch.randn(6, 1, 24, 24, dtype=torch.float64)
        q = torch.tensor([1200, 1600, 2000, 2400, 2800, 2950], dtype=torch.float64).view(6, 1, 1, 1)
        m_dot = torch.tensor([0.04, 0.05, 0.045, 0.06, 0.055, 0.07], dtype=torch.float64).view(6, 1, 1, 1)
        t_in = torch.full((6, 1, 1, 1), 305.0, dtype=torch.float64)
        outlet = torch.zeros((1, 1, 24, 24), dtype=torch.float64)
        outlet[:, :, :, -1] = 1.0

        projected = proj(raw_t, q, m_dot, t_in, outlet)
        t_out = projected[:, :, :, -1:].mean(dim=(-2, -1), keepdim=True)
        q_rec = m_dot * cp * (t_out - t_in)
        rel_err = ((q_rec - q).abs() / q).max().item()
        self.assertLess(rel_err, 1e-13)

    def test_mahalanobis_gate_flags_ood_excursions(self) -> None:
        rng = np.random.default_rng(123)
        x_id = rng.normal(loc=0.0, scale=1.0, size=(400, 8))
        x_ood = rng.normal(loc=3.2, scale=1.1, size=(120, 8))
        gate = MahalanobisTrustGate().fit(x_id, quantile=0.95)
        id_flagged = gate.should_escalate(x_id).mean()
        ood_recall = gate.should_escalate(x_ood).mean()
        self.assertAlmostEqual(id_flagged, 0.05, delta=0.015)
        self.assertGreater(ood_recall, 0.99)


if __name__ == "__main__":
    unittest.main()

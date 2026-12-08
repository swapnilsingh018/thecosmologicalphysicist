"""Public reference implementations of conservation-exact SciML primitives."""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn


class GaugeCurl2D(nn.Module):
    """Maps scalar potential psi(x, y) -> divergence-free vector field (u, v) = (-dpsi/dy, dpsi/dx).

    Using centered finite differences on a periodic or zero-Dirichlet padded grid,
    the discrete divergence d_x(u) + d_y(v) is identically zero to floating-point
    precision because centered d_x and d_y commute algebraically.
    """

    def __init__(self, dx: float = 1.0, dy: float = 1.0) -> None:
        super().__init__()
        self.dx = float(dx)
        self.dy = float(dy)

    def forward(self, psi: torch.Tensor, wall_dist: torch.Tensor | None = None) -> tuple[torch.Tensor, torch.Tensor]:
        """Compute divergence-free (u, v) from potential psi [B, 1, H, W].

        If wall_dist is given (0 inside solid, >0 in fluid), damping psi <- (wall_dist^2) * psi
        preserves C1 zero velocity/flux inside obstacles while keeping div(u) == 0 everywhere.
        """
        if wall_dist is not None:
            psi = psi * (wall_dist * wall_dist)

        p = torch.nn.functional.pad(psi, (1, 1, 1, 1), mode="circular")
        dpsi_dx = (p[:, :, 1:-1, 2:] - p[:, :, 1:-1, :-2]) / (2.0 * self.dx)
        dpsi_dy = (p[:, :, 2:, 1:-1] - p[:, :, :-2, 1:-1]) / (2.0 * self.dy)
        u = -dpsi_dy
        v = dpsi_dx
        return u, v


def discrete_divergence_2d(
    u: torch.Tensor,
    v: torch.Tensor,
    dx: float = 1.0,
    dy: float = 1.0,
) -> torch.Tensor:
    """Centered finite-volume discrete divergence d_x(u) + d_y(v) matching GaugeCurl2D stencil."""
    up = torch.nn.functional.pad(u, (1, 1, 1, 1), mode="circular")
    vp = torch.nn.functional.pad(v, (1, 1, 1, 1), mode="circular")
    du_dx = (up[:, :, 1:-1, 2:] - up[:, :, 1:-1, :-2]) / (2.0 * dx)
    dv_dy = (vp[:, :, 2:, 1:-1] - vp[:, :, :-2, 1:-1]) / (2.0 * dy)
    return du_dx + dv_dy


class EnthalpyConservingProjection(nn.Module):
    """Hard physics projection enforcing exact global first-law enthalpy balance on 2D thermal fields."""

    def __init__(self, fluid_cp: float = 4182.0) -> None:
        super().__init__()
        self.cp = float(fluid_cp)

    def forward(
        self,
        t_pred: torch.Tensor,
        q_total_w: torch.Tensor,
        m_dot_kgs: torch.Tensor,
        t_in: torch.Tensor,
        outlet_mask: torch.Tensor,
    ) -> torch.Tensor:
        """Shift fluid/coupled outlet mean temperature to satisfy Q_total = m_dot * cp * (T_out - T_in).

        Args:
            t_pred: Predicted field [B, 1, H, W] (K or C)
            q_total_w: Input thermal power [B, 1, 1, 1] (W)
            m_dot_kgs: Total mass flow rate [B, 1, 1, 1] (kg/s)
            t_in: Coolant inlet temperature [B, 1, 1, 1]
            outlet_mask: Weight mask over outlet control surface [1, 1, H, W] (sums to 1)
        """
        w = outlet_mask / outlet_mask.sum(dim=(-2, -1), keepdim=True).clamp_min(1e-12)
        t_out_pred = (t_pred * w).sum(dim=(-2, -1), keepdim=True)
        t_out_exact = t_in + q_total_w / (m_dot_kgs * self.cp).clamp_min(1e-9)
        delta = t_out_exact - t_out_pred
        return t_pred + delta


class MahalanobisTrustGate:
    """Regularized feature-space Mahalanobis distance OOD escalation gate."""

    def __init__(self, reg: float = 1e-4) -> None:
        self.reg = float(reg)
        self.mean: np.ndarray | None = None
        self.prec: np.ndarray | None = None
        self.tau_95: float = 0.0

    def fit(self, x_id: np.ndarray, quantile: float = 0.95) -> "MahalanobisTrustGate":
        """Fit mean and Tikhonov-regularized precision matrix on in-distribution design points."""
        x = np.asarray(x_id, dtype=np.float64)
        self.mean = x.mean(axis=0)
        centered = x - self.mean
        cov = np.cov(centered, rowvar=False) + self.reg * np.eye(x.shape[1])
        self.prec = np.linalg.inv(cov)
        d_id = self.distance(x)
        self.tau_95 = float(np.quantile(d_id, quantile))
        return self

    def distance(self, x_query: np.ndarray) -> np.ndarray:
        """Return Mahalanobis distance d_M(x) for each row in x_query."""
        if self.mean is None or self.prec is None:
            raise RuntimeError("Gate must be fit before computing distances.")
        diff = np.asarray(x_query, dtype=np.float64) - self.mean
        return np.sqrt(np.einsum("bi,ij,bj->b", diff, self.prec, diff).clip(min=0.0))

    def should_escalate(self, x_query: np.ndarray) -> np.ndarray:
        """True where query falls outside certified ID envelope and should trigger compiled FVM."""
        return self.distance(x_query) > self.tau_95

"""Differentiable PyTorch GPU/CPU conservation layers executing internally in float64.

Preserves exact autograd gradients (dy*/dy_hat) for end-to-end physics-constrained
neural training and inference while disabling fp16/bf16 autocast inside the projection.
"""
from __future__ import annotations

from typing import Any, Sequence


def _require_torch():
    try:
        import torch  # type: ignore
        import torch.nn as nn  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "PyTorch adapter requires `torch>=2.1`. Install with: pip install 'periastra-guard[torch]'"
        ) from exc
    return torch, nn


class TorchOrthogonalConservationLayer:
    """Batched differentiable float64 weighted L2 projector onto A y = b.

    Usage:
        layer = TorchOrthogonalConservationLayer(A, weights=cell_vols).to(device)
        y_star = layer(y_hat, b_target)  # y_hat: (B, N), b_target: (B, M) or (M,)
    """

    def __new__(cls, *args: Any, **kwargs: Any):
        torch, nn = _require_torch()

        class _Impl(nn.Module):
            def __init__(self, A: Sequence[Sequence[float]], weights: Sequence[float] | None = None) -> None:
                super().__init__()
                A_t = torch.as_tensor(A, dtype=torch.float64)
                if A_t.ndim != 2:
                    raise ValueError("Constraint matrix A must be 2D (M, N).")
                m, n = A_t.shape
                if weights is None:
                    inv_w = torch.ones(n, dtype=torch.float64)
                else:
                    w = torch.as_tensor(weights, dtype=torch.float64)
                    if w.shape != (n,) or torch.any(w <= 0):
                        raise ValueError("weights must have shape (N,) and be strictly positive.")
                    inv_w = 1.0 / w
                winv_at = inv_w[:, None] * A_t.T  # (N, M)
                gram = A_t @ winv_at + 1e-14 * torch.eye(m, dtype=torch.float64)
                chol = torch.linalg.cholesky(gram)
                self.register_buffer("A", A_t)
                self.register_buffer("winv_at", winv_at)
                self.register_buffer("chol", chol)

            def forward(self, y_hat: Any, b: Any) -> Any:
                orig_dtype = y_hat.dtype
                with torch.amp.autocast(device_type=y_hat.device.type, enabled=False):
                    yh = y_hat.to(torch.float64)
                    bt = torch.as_tensor(b, dtype=torch.float64, device=yh.device)
                    squeezed = yh.ndim == 1
                    if squeezed:
                        yh = yh.unsqueeze(0)
                    if bt.ndim == 1:
                        bt = bt.unsqueeze(0).expand(yh.shape[0], -1)
                    rhs = bt - yh @ self.A.T  # (B, M)
                    lam = torch.cholesky_solve(rhs.unsqueeze(-1), self.chol).squeeze(-1)
                    y_star = yh + lam @ self.winv_at.T
                    if squeezed:
                        y_star = y_star.squeeze(0)
                return y_star.to(orig_dtype)

        return _Impl(*args, **kwargs)


class TorchDykstraAdmissibleLayer:
    """Differentiable batched Dykstra projection onto {A y = b} intersect {y_min <= y <= y_max}."""

    def __new__(cls, *args: Any, **kwargs: Any):
        torch, nn = _require_torch()

        class _Impl(nn.Module):
            def __init__(
                self,
                A: Sequence[Sequence[float]],
                y_min: float | None = None,
                y_max: float | None = None,
                weights: Sequence[float] | None = None,
                n_iter: int = 32,
            ) -> None:
                super().__init__()
                if y_min is not None and y_max is not None and float(y_min) > float(y_max):
                    raise ValueError("Infeasible bounds: y_min exceeds y_max.")
                self.affine = TorchOrthogonalConservationLayer(A, weights=weights)
                self.y_min = y_min
                self.y_max = y_max
                self.n_iter = int(n_iter)

            def forward(self, y_hat: Any, b: Any) -> Any:
                orig_dtype = y_hat.dtype
                with torch.amp.autocast(device_type=y_hat.device.type, enabled=False):
                    x = y_hat.to(torch.float64)
                    p_lin = torch.zeros_like(x)
                    p_box = torch.zeros_like(x)
                    for _ in range(self.n_iter):
                        y_in = x + p_lin
                        z = self.affine(y_in, b)
                        p_lin = y_in - z
                        w_in = z + p_box
                        x = torch.clamp(w_in, min=self.y_min, max=self.y_max)
                        p_box = w_in - x
                return x.to(orig_dtype)

        return _Impl(*args, **kwargs)


class TorchMACCurl2DLayer:
    """Batched differentiable 2D non-periodic staggered MAC curl: psi (B, Nx+1, Ny+1) -> (u, v)."""

    def __new__(cls, *args: Any, **kwargs: Any):
        torch, nn = _require_torch()

        class _Impl(nn.Module):
            def __init__(self, dx: float = 1.0, dy: float = 1.0) -> None:
                super().__init__()
                if dx <= 0.0 or dy <= 0.0:
                    raise ValueError("dx and dy must be strictly positive.")
                self.inv_dx = 1.0 / float(dx)
                self.inv_dy = 1.0 / float(dy)

            def forward(self, psi: Any, wall_mask: Any | None = None):
                orig_dtype = psi.dtype
                with torch.amp.autocast(device_type=psi.device.type, enabled=False):
                    p = psi.to(torch.float64)
                    if wall_mask is not None:
                        w = torch.as_tensor(wall_mask, dtype=torch.float64, device=p.device)
                        p = p * (w * w)
                    u = (p[..., :, 1:] - p[..., :, :-1]) * self.inv_dy
                    v = -(p[..., 1:, :] - p[..., :-1, :]) * self.inv_dx
                return u.to(orig_dtype), v.to(orig_dtype)

        return _Impl(*args, **kwargs)


class TorchYeeCurl3DLayer:
    """Batched differentiable 3D non-periodic Yee curl: (Ax, Ay, Az) -> (Bx, By, Bz)."""

    def __new__(cls, *args: Any, **kwargs: Any):
        torch, nn = _require_torch()

        class _Impl(nn.Module):
            def __init__(self, dx: float = 1.0, dy: float = 1.0, dz: float = 1.0) -> None:
                super().__init__()
                if dx <= 0.0 or dy <= 0.0 or dz <= 0.0:
                    raise ValueError("dx, dy, dz must be strictly positive.")
                self.inv_dx = 1.0 / float(dx)
                self.inv_dy = 1.0 / float(dy)
                self.inv_dz = 1.0 / float(dz)

            def forward(self, Ax: Any, Ay: Any, Az: Any):
                orig_dtype = Ax.dtype
                with torch.amp.autocast(device_type=Ax.device.type, enabled=False):
                    ax = Ax.to(torch.float64)
                    ay = Ay.to(torch.float64)
                    az = Az.to(torch.float64)
                    Bx = (az[..., :, 1:, :] - az[..., :, :-1, :]) * self.inv_dy - (
                        ay[..., :, :, 1:] - ay[..., :, :, :-1]
                    ) * self.inv_dz
                    By = (ax[..., :, :, 1:] - ax[..., :, :, :-1]) * self.inv_dz - (
                        az[..., 1:, :, :] - az[..., :-1, :, :]
                    ) * self.inv_dx
                    Bz = (ay[..., 1:, :, :] - ay[..., :-1, :, :]) * self.inv_dx - (
                        ax[..., :, 1:, :] - ax[..., :, :-1, :]
                    ) * self.inv_dy
                return Bx.to(orig_dtype), By.to(orig_dtype), Bz.to(orig_dtype)

        return _Impl(*args, **kwargs)

"""Vectorized BLAS/LAPACK float64 NumPy adapters for high-throughput CPU pipelines."""
from __future__ import annotations

from typing import Any, Sequence


def _require_numpy():
    try:
        import numpy as np  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "NumPy adapter requires `numpy>=1.24`. Install with: pip install 'periastra-guard[numpy]'"
        ) from exc
    return np


class NumpyOrthogonalProjector:
    """Vectorized float64 orthogonal projection onto A y = b for (N,) or (B, N) arrays."""

    def __init__(self, A: Sequence[Sequence[float]], weights: Sequence[float] | None = None) -> None:
        np = _require_numpy()
        self.np = np
        self.A = np.asarray(A, dtype=np.float64)
        m, n = self.A.shape
        inv_w = np.ones(n, dtype=np.float64) if weights is None else 1.0 / np.asarray(weights, dtype=np.float64)
        self.winv_at = inv_w[:, None] * self.A.T
        self.gram = self.A @ self.winv_at + 1e-14 * np.eye(m, dtype=np.float64)

    def __call__(self, y_hat: Any, b: Any) -> Any:
        np = self.np
        yh = np.asarray(y_hat, dtype=np.float64)
        bt = np.asarray(b, dtype=np.float64)
        squeezed = yh.ndim == 1
        if squeezed:
            yh = yh[None, :]
        if bt.ndim == 1:
            bt = np.broadcast_to(bt[None, :], (yh.shape[0], bt.shape[0]))
        rhs = bt - yh @ self.A.T
        lam = np.linalg.solve(self.gram, rhs.T).T
        out = yh + lam @ self.winv_at.T
        return out[0] if squeezed else out


class NumpyDykstraProjector:
    """Vectorized float64 Dykstra alternating projection onto {A y = b} intersect {y_min <= y <= y_max}."""

    def __init__(
        self,
        A: Sequence[Sequence[float]],
        y_min: float = -1e300,
        y_max: float = 1e300,
        weights: Sequence[float] | None = None,
        max_iter: int = 120,
        tol: float = 1e-12,
    ) -> None:
        if float(y_min) > float(y_max):
            raise ValueError("Infeasible bounds: y_min exceeds y_max.")
        self.affine = NumpyOrthogonalProjector(A, weights=weights)
        self.y_min = float(y_min)
        self.y_max = float(y_max)
        self.max_iter = int(max_iter)
        self.tol = float(tol)

    def __call__(self, y_hat: Any, b: Any) -> Any:
        np = self.affine.np
        x = np.asarray(y_hat, dtype=np.float64).copy()
        p_lin = np.zeros_like(x)
        p_box = np.zeros_like(x)
        for _ in range(self.max_iter):
            y_in = x + p_lin
            z = self.affine(y_in, b)
            p_lin = y_in - z
            w_in = z + p_box
            x_next = np.clip(w_in, self.y_min, self.y_max)
            p_box = w_in - x_next
            if float(np.max(np.abs(x_next - x))) <= self.tol:
                x = x_next
                break
            x = x_next
        return x


class NumpyMACCurl2D:
    """Vectorized 2D staggered non-periodic MAC curl on (..., Nx+1, Ny+1) float64 arrays."""

    def __init__(self, dx: float = 1.0, dy: float = 1.0) -> None:
        self.np = _require_numpy()
        self.inv_dx = 1.0 / float(dx)
        self.inv_dy = 1.0 / float(dy)

    def __call__(self, psi: Any, wall_mask: Any | None = None):
        np = self.np
        p = np.asarray(psi, dtype=np.float64)
        if wall_mask is not None:
            w = np.asarray(wall_mask, dtype=np.float64)
            p = p * (w * w)
        u = (p[..., :, 1:] - p[..., :, :-1]) * self.inv_dy
        v = -(p[..., 1:, :] - p[..., :-1, :]) * self.inv_dx
        return u, v


class NumpyYeeCurl3D:
    """Vectorized 3D staggered non-periodic Yee curl on float64 arrays."""

    def __init__(self, dx: float = 1.0, dy: float = 1.0, dz: float = 1.0) -> None:
        self.np = _require_numpy()
        self.inv_dx = 1.0 / float(dx)
        self.inv_dy = 1.0 / float(dy)
        self.inv_dz = 1.0 / float(dz)

    def __call__(self, Ax: Any, Ay: Any, Az: Any):
        np = self.np
        ax = np.asarray(Ax, dtype=np.float64)
        ay = np.asarray(Ay, dtype=np.float64)
        az = np.asarray(Az, dtype=np.float64)
        Bx = (az[..., :, 1:, :] - az[..., :, :-1, :]) * self.inv_dy - (ay[..., :, :, 1:] - ay[..., :, :, :-1]) * self.inv_dz
        By = (ax[..., :, :, 1:] - ax[..., :, :, :-1]) * self.inv_dz - (az[..., 1:, :, :] - az[..., :-1, :, :]) * self.inv_dx
        Bz = (ay[..., 1:, :, :] - ay[..., :-1, :, :]) * self.inv_dx - (ax[..., :, 1:, :] - ax[..., :, :-1, :]) * self.inv_dy
        return Bx, By, Bz

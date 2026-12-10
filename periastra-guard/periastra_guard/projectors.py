"""Machine-exact conservation-law projectors executing internally in float64.

Implements Theorems 1, 1B, 2, and 3 of the Periastra Guard specification:
  - MACCurl2D / YeeCurl3D: Non-periodic staggered-grid discrete curls with exact
    dimensionless divergence cancellation (< 1e-15 in float64).
  - OrthogonalConservationProjector: Closed-form weighted minimum-norm L2 projection
    onto A y = b with Pythagorean error-reduction guarantee.
  - NonlinearEnthalpyProjector: Exact First-Law enthalpy closure under nonlinear
    temperature-dependent heat capacity c_p(T) (e.g., Debye T^3 cryogenic helium)
    with safeguarded Newton inversion.
  - DykstraAdmissibleProjector: Strongly convergent alternating projection onto the
    convex intersection {A y = b} intersect {y_min <= y <= y_max}.
"""
from __future__ import annotations

import math
from typing import Callable, Sequence


def _to_float_list(vec: Sequence[float]) -> list[float]:
    if hasattr(vec, "detach"):
        vec = vec.detach().cpu().tolist()
    elif hasattr(vec, "tolist"):
        vec = vec.tolist()
    return [float(v) for v in vec]


def _solve_spd(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve small m x m symmetric positive-definite linear system via Cholesky + tiny jitter."""
    m = len(rhs)
    if m == 0:
        return []
    if m == 1:
        denom = mat[0][0]
        if abs(denom) < 1e-30:
            raise ValueError("Singular 1x1 constraint Gram matrix A W^-1 A^T.")
        return [rhs[0] / denom]

    # Cholesky factorization L L^T = mat
    L = [[0.0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = mat[i][i] - s
                if val <= 0.0:
                    val = max(val + 1e-14, 1e-18)
                L[i][j] = math.sqrt(val)
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]

    # Forward substitution L z = rhs
    z = [0.0] * m
    for i in range(m):
        z[i] = (rhs[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]

    # Backward substitution L^T x = z
    x = [0.0] * m
    for i in range(m - 1, -1, -1):
        x[i] = (z[i] - sum(L[k][i] * x[k] for k in range(i + 1, m))) / L[i][i]
    return x


class MACCurl2D:
    """Non-periodic 2D staggered-grid (MAC) discrete curl: psi(vertices) -> (u, v)(faces).

    Algebraic cancellation guarantees div_h(u, v) == 0 to float64 machine precision
    on every interior and boundary cell without periodic wrap-around artifacts.
    """

    def __init__(self, dx: float = 1.0, dy: float = 1.0) -> None:
        if dx <= 0.0 or dy <= 0.0:
            raise ValueError("Grid spacings dx and dy must be strictly positive.")
        self.dx = float(dx)
        self.dy = float(dy)

    def __call__(
        self,
        psi: Sequence[Sequence[float]],
        wall_mask: Sequence[Sequence[float]] | None = None,
    ) -> tuple[list[list[float]], list[list[float]]]:
        """Map vertex streamfunction psi[nx+1][ny+1] -> face fluxes u[nx+1][ny], v[nx][ny+1]."""
        p = [[float(v) for v in row] for row in psi]
        nx = len(p) - 1
        ny = len(p[0]) - 1
        if nx < 1 or ny < 1:
            raise ValueError("Vertex streamfunction psi must have shape at least (2, 2).")

        if wall_mask is not None:
            for i in range(nx + 1):
                for j in range(ny + 1):
                    w = float(wall_mask[i][j])
                    p[i][j] *= w * w

        inv_dy = 1.0 / self.dy
        inv_dx = 1.0 / self.dx
        u = [[(p[i][j + 1] - p[i][j]) * inv_dy for j in range(ny)] for i in range(nx + 1)]
        v = [[-(p[i + 1][j] - p[i][j]) * inv_dx for j in range(ny + 1)] for i in range(nx)]
        return u, v


def discrete_div_mac_2d(
    u: Sequence[Sequence[float]],
    v: Sequence[Sequence[float]],
    dx: float = 1.0,
    dy: float = 1.0,
) -> list[list[float]]:
    """Cell-centered finite-volume divergence matching MACCurl2D."""
    nx = len(u) - 1
    ny = len(u[0])
    inv_dx = 1.0 / float(dx)
    inv_dy = 1.0 / float(dy)
    return [
        [(float(u[i + 1][j]) - float(u[i][j])) * inv_dx + (float(v[i][j + 1]) - float(v[i][j])) * inv_dy for j in range(ny)]
        for i in range(nx)
    ]


class YeeCurl3D:
    """Non-periodic 3D Yee/MAC discrete vector-potential curl: A(edges) -> B(faces).

    Satisfies the discrete de Rham cochain identity div_h(curl_h(A)) == 0 identically
    in 3D across all cells to float64 precision.
    """

    def __init__(self, dx: float = 1.0, dy: float = 1.0, dz: float = 1.0) -> None:
        if dx <= 0.0 or dy <= 0.0 or dz <= 0.0:
            raise ValueError("Grid spacings dx, dy, dz must be strictly positive.")
        self.dx = float(dx)
        self.dy = float(dy)
        self.dz = float(dz)

    def __call__(
        self,
        Ax: Sequence[Sequence[Sequence[float]]],
        Ay: Sequence[Sequence[Sequence[float]]],
        Az: Sequence[Sequence[Sequence[float]]],
    ) -> tuple[list[list[list[float]]], list[list[list[float]]], list[list[list[float]]]]:
        """Map edge potentials Ax[Nx][Ny+1][Nz+1], Ay[Nx+1][Ny][Nz+1], Az[Nx+1][Ny+1][Nz] -> (Bx, By, Bz)."""
        Nx = len(Ax)
        Ny = len(Ay[0])
        Nz = len(Az[0][0])
        idx, idy, idz = 1.0 / self.dx, 1.0 / self.dy, 1.0 / self.dz
        Bx = [
            [
                [(float(Az[i][j + 1][k]) - float(Az[i][j][k])) * idy - (float(Ay[i][j][k + 1]) - float(Ay[i][j][k])) * idz for k in range(Nz)]
                for j in range(Ny)
            ]
            for i in range(Nx + 1)
        ]
        By = [
            [
                [(float(Ax[i][j][k + 1]) - float(Ax[i][j][k])) * idz - (float(Az[i + 1][j][k]) - float(Az[i][j][k])) * idx for k in range(Nz)]
                for j in range(Ny + 1)
            ]
            for i in range(Nx)
        ]
        Bz = [
            [
                [(float(Ay[i + 1][j][k]) - float(Ay[i][j][k])) * idx - (float(Ax[i][j + 1][k]) - float(Ax[i][j][k])) * idy for k in range(Nz + 1)]
                for j in range(Ny)
            ]
            for i in range(Nx)
        ]
        return Bx, By, Bz


def discrete_div_yee_3d(
    Bx: Sequence[Sequence[Sequence[float]]],
    By: Sequence[Sequence[Sequence[float]]],
    Bz: Sequence[Sequence[Sequence[float]]],
    dx: float = 1.0,
    dy: float = 1.0,
    dz: float = 1.0,
) -> list[list[list[float]]]:
    """Cell-centered 3D finite-volume divergence matching YeeCurl3D."""
    Nx = len(Bx) - 1
    Ny = len(Bx[0])
    Nz = len(Bx[0][0])
    idx, idy, idz = 1.0 / float(dx), 1.0 / float(dy), 1.0 / float(dz)
    return [
        [
            [
                (float(Bx[i + 1][j][k]) - float(Bx[i][j][k])) * idx
                + (float(By[i][j + 1][k]) - float(By[i][j][k])) * idy
                + (float(Bz[i][j][k + 1]) - float(Bz[i][j][k])) * idz
                for k in range(Nz)
            ]
            for j in range(Ny)
        ]
        for i in range(Nx)
    ]


class OrthogonalConservationProjector:
    """Weighted minimum-norm L2 orthogonal projection onto affine conservation laws A y = b.

    Closed form:
        y* = y_hat + W^-1 A^T (A W^-1 A^T)^-1 (b - A y_hat)

    Guarantees:
      1. Exact constraint closure: A y* == b to float64 precision.
      2. Pythagorean error reduction: ||y* - y_true||_W^2 = ||y_hat - y_true||_W^2 - ||y* - y_hat||_W^2.
    """

    def __init__(
        self,
        A: Sequence[Sequence[float]],
        b: Sequence[float] | None = None,
        weights: Sequence[float] | None = None,
    ) -> None:
        self.A = [[float(v) for v in row] for row in A]
        self.m = len(self.A)
        if self.m == 0:
            raise ValueError("Constraint matrix A must have at least one row.")
        self.n = len(self.A[0])
        if any(len(row) != self.n for row in self.A):
            raise ValueError("All rows of constraint matrix A must have equal length.")
        self.b_default = _to_float_list(b) if b is not None else None
        if self.b_default is not None and len(self.b_default) != self.m:
            raise ValueError("Constraint target vector b must match row count of A.")

        if weights is None:
            self.inv_w = [1.0] * self.n
            self.w = [1.0] * self.n
        else:
            w = _to_float_list(weights)
            if len(w) != self.n or any(v <= 0.0 for v in w):
                raise ValueError("Weights must have length N and be strictly positive.")
            self.w = w
            self.inv_w = [1.0 / v for v in w]

        # Precompute weighted Gram matrix G = A W^-1 A^T (m x m)
        self.gram = [
            [sum(self.A[r][k] * self.inv_w[k] * self.A[c][k] for k in range(self.n)) for c in range(self.m)]
            for r in range(self.m)
        ]

    def residual(self, y: Sequence[float], b: Sequence[float] | None = None) -> list[float]:
        yv = _to_float_list(y)
        bv = _to_float_list(b) if b is not None else self.b_default
        if bv is None:
            raise ValueError("Constraint vector b must be supplied at init or call time.")
        return [sum(self.A[r][k] * yv[k] for k in range(self.n)) - bv[r] for r in range(self.m)]

    def weighted_norm(self, diff: Sequence[float]) -> float:
        dv = _to_float_list(diff)
        return math.sqrt(sum(self.w[k] * dv[k] * dv[k] for k in range(self.n)))

    def __call__(self, y_hat: Sequence[float], b: Sequence[float] | None = None) -> list[float]:
        yh = _to_float_list(y_hat)
        if len(yh) != self.n:
            raise ValueError(f"Expected vector of length {self.n}, got {len(yh)}.")
        bv = _to_float_list(b) if b is not None else self.b_default
        if bv is None:
            raise ValueError("Constraint vector b must be supplied at init or call time.")

        # rhs = b - A y_hat
        rhs = [bv[r] - sum(self.A[r][k] * yh[k] for k in range(self.n)) for r in range(self.m)]
        lam = _solve_spd(self.gram, rhs)
        # y* = y_hat + W^-1 A^T lam
        return [
            yh[k] + self.inv_w[k] * sum(self.A[r][k] * lam[r] for r in range(self.m))
            for k in range(self.n)
        ]


class NonlinearEnthalpyProjector:
    """Exact First-Law projection under nonlinear temperature-dependent c_p(T) (e.g., Debye T^3).

    Projects in strictly monotone enthalpy space h(T) = int_{T_ref}^T c_p(tau) dtau,
    then inverts T* = h^-1(h*) via safeguarded Newton iteration to < 1e-13 K.
    """

    def __init__(
        self,
        outlet_weights: Sequence[float],
        cp_fn: Callable[[float], float],
        enthalpy_fn: Callable[[float], float],
        inlet_indices: Sequence[int] | None = None,
        t_min_k: float = 1.0,
        t_max_k: float = 5000.0,
    ) -> None:
        self.outlet_w = _to_float_list(outlet_weights)
        wsum = sum(self.outlet_w)
        if wsum <= 0.0:
            raise ValueError("outlet_weights must sum to a positive value.")
        self.outlet_w = [w / wsum for w in self.outlet_w]
        self.n = len(self.outlet_w)
        self.cp_fn = cp_fn
        self.enthalpy_fn = enthalpy_fn
        self.inlet_indices = list(inlet_indices or [])
        self.t_min_k = float(t_min_k)
        self.t_max_k = float(t_max_k)

        rows = [self.outlet_w]
        if self.inlet_indices:
            in_row = [0.0] * self.n
            inv_c = 1.0 / len(self.inlet_indices)
            for idx in self.inlet_indices:
                in_row[idx] = inv_c
            rows.append(in_row)
        self._lin_proj = OrthogonalConservationProjector(rows)
        self._h_min = float(self.enthalpy_fn(self.t_min_k))
        self._h_max = float(self.enthalpy_fn(self.t_max_k))
        self._dykstra = DykstraAdmissibleProjector(
            self._lin_proj,
            y_min=self._h_min,
            y_max=self._h_max,
            max_iter=200,
            tol=1e-12,
        )

    def _invert_enthalpy(self, h_target: float, t_guess: float) -> float:
        lo, hi = self.t_min_k, self.t_max_k
        t = max(lo, min(hi, float(t_guess)))
        tol_h = 1e-13 * max(1.0, abs(h_target))
        for _ in range(64):
            f = self.enthalpy_fn(t) - h_target
            if abs(f) <= tol_h:
                return t
            if f < 0.0:
                lo = max(lo, t)
            else:
                hi = min(hi, t)
            cp = max(self.cp_fn(t), 1e-9)
            t_new = t - f / cp
            if not (lo < t_new < hi):
                t_new = 0.5 * (lo + hi)
            if abs(t_new - t) <= 1e-14 * max(1.0, abs(t)):
                return t_new
            t = t_new
        return t

    def __call__(
        self,
        t_hat: Sequence[float],
        q_total_w: float,
        m_dot_kgs: float,
        t_in_k: float,
    ) -> list[float]:
        th = _to_float_list(t_hat)
        if m_dot_kgs <= 0.0:
            raise ValueError("Mass flow rate m_dot_kgs must be strictly positive.")
        h_in = self.enthalpy_fn(float(t_in_k))
        h_out_exact = h_in + float(q_total_w) / float(m_dot_kgs)
        h_hat = [self.enthalpy_fn(max(self.t_min_k, val)) for val in th]
        targets = [h_out_exact, h_in] if self.inlet_indices else [h_out_exact]
        h_star = self._dykstra(h_hat, targets)
        return [self._invert_enthalpy(hs, th[i]) for i, hs in enumerate(h_star)]


class DykstraAdmissibleProjector:
    """Dykstra alternating projection onto {A y = b} intersect {y_min <= y <= y_max}.

    Converges strongly to the unique W-closest physically admissible state satisfying
    BOTH exact linear conservation laws AND Second-Law / positivity bounds simultaneously.
    """

    def __init__(
        self,
        affine_projector: OrthogonalConservationProjector,
        y_min: float | Sequence[float] | None = None,
        y_max: float | Sequence[float] | None = None,
        max_iter: int = 200,
        tol: float = 1e-12,
    ) -> None:
        self.affine = affine_projector
        self.n = affine_projector.n
        self.y_min = self._expand_bound(y_min, -math.inf)
        self.y_max = self._expand_bound(y_max, math.inf)
        if any(lo > hi for lo, hi in zip(self.y_min, self.y_max)):
            raise ValueError("Infeasible box bounds: y_min exceeds y_max on at least one coordinate.")
        self.max_iter = int(max_iter)
        self.tol = float(tol)

    def _expand_bound(self, bound: float | Sequence[float] | None, default: float) -> list[float]:
        if bound is None:
            return [default] * self.n
        if isinstance(bound, (int, float)):
            return [float(bound)] * self.n
        arr = _to_float_list(bound)
        if len(arr) != self.n:
            raise ValueError(f"Bound vector must have length {self.n}.")
        return arr

    def __call__(self, y_hat: Sequence[float], b: Sequence[float] | None = None) -> list[float]:
        x = _to_float_list(y_hat)
        p_lin = [0.0] * self.n
        p_box = [0.0] * self.n
        for _ in range(self.max_iter):
            y_in = [x[i] + p_lin[i] for i in range(self.n)]
            z = self.affine(y_in, b)
            p_lin = [y_in[i] - z[i] for i in range(self.n)]

            w_in = [z[i] + p_box[i] for i in range(self.n)]
            x_next = [max(self.y_min[i], min(self.y_max[i], w_in[i])) for i in range(self.n)]
            p_box = [w_in[i] - x_next[i] for i in range(self.n)]

            step = max(abs(x_next[i] - x[i]) for i in range(self.n))
            x = x_next
            if step <= self.tol:
                res = max(abs(r) for r in self.affine.residual(x, b))
                if res <= self.tol * 10.0:
                    break
        return x

"""2D Darcy-Brinkman + upwind CHT forward solver, reverse-mode discrete adjoint, and optimiser."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class ColdPlateParams:
    nx: int = 10
    ny: int = 10
    dp_pa: float = 20000.0
    q_total_w: float = 1400.0
    h_ch: float = 0.0018
    rho_cp: float = 3.92e6
    k_s: float = 390.0
    k_f: float = 0.48
    k_max: float = 2.0e-6
    k_min: float = 1.0e-9
    q_k: float = 4.0
    q_kth: float = 3.0
    p_norm: int = 8
    vol_frac: float = 0.55
    filter_radius: float = 1.4
    helmholtz_radius: float = 1.2
    heaviside_beta: float = 4.0
    heaviside_eta: float = 0.5


@dataclass
class SolveResult:
    p: List[float]
    theta: List[float]
    objective: float
    max_temp_rise: float
    q_flow_in: float
    max_mass_res: float
    first_law_err: float
    grad: Optional[List[float]]
    sha256: str


@dataclass
class FilteredSolveResult:
    rho: List[float]
    rho_tilde: List[float]
    gamma_phys: List[float]
    p: List[float]
    theta: List[float]
    objective: float
    max_temp_rise: float
    q_flow_in: float
    max_mass_res: float
    first_law_err: float
    grad_gamma: Optional[List[float]]
    grad_rho: Optional[List[float]]
    sha256: str


@dataclass
class FDCheckResult:
    passed: bool
    tol: float
    eps: float
    max_rel_err: float
    cells_tested: List[int]
    rows: List[Dict[str, float]]


@dataclass
class OptimizationResult:
    gamma: List[float]
    initial: SolveResult
    final: SolveResult
    history: List[Dict[str, float]]
    mean_gamma: float


def k_mob(g: float, params: ColdPlateParams = ColdPlateParams()) -> float:
    return params.k_min + ((params.k_max - params.k_min) * g) / (1.0 + params.q_k * (1.0 - g))


def dk_mob(g: float, params: ColdPlateParams = ColdPlateParams()) -> float:
    d = 1.0 + params.q_k * (1.0 - g)
    return ((params.k_max - params.k_min) * (1.0 + params.q_k)) / (d * d)


def k_cond(g: float, params: ColdPlateParams = ColdPlateParams()) -> float:
    return params.k_f + ((params.k_s - params.k_f) * (1.0 - g)) / (1.0 + params.q_kth * g)


def dk_cond(g: float, params: ColdPlateParams = ColdPlateParams()) -> float:
    d = 1.0 + params.q_kth * g
    return -((params.k_s - params.k_f) * (1.0 + params.q_kth)) / (d * d)


def solve_dense(a: Sequence[Sequence[float]], b: Sequence[float]) -> List[float]:
    """Dense Gaussian elimination with partial pivoting (pure Python stdlib)."""
    n = len(b)
    m = [list(row) + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        if abs(diag) < 1e-30:
            raise ValueError(f"Singular linear system at column {col}")
        for r in range(col + 1, n):
            fac = m[r][col] / diag
            if fac == 0.0:
                continue
            for c in range(col, n + 1):
                m[r][c] -= fac * m[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = m[r][n] - sum(m[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / m[r][r]
    return x


def build_heat_map(nx: int, ny: int, q_total_w: float = 1400.0, preset: str = "hotspot") -> List[float]:
    """Generate a cell-wise heat-source map summing exactly to q_total_w."""
    raw: List[float] = []
    for j in range(ny):
        yn = (j + 0.5) / ny
        for i in range(nx):
            xn = (i + 0.5) / nx
            if preset == "uniform":
                w = 1.0
            elif preset == "dual_die":
                d1 = math.exp(-((xn - 0.55) ** 2 + (yn - 0.28) ** 2) / 0.03)
                d2 = math.exp(-((xn - 0.55) ** 2 + (yn - 0.72) ** 2) / 0.03)
                w = 0.25 + 1.8 * (d1 + d2)
            else:
                w = 0.2 + 2.2 * math.exp(-((xn - 0.58) ** 2 + (yn - 0.50) ** 2) / 0.045)
            raw.append(w)
    s = sum(raw)
    return [q_total_w * w / s for w in raw]


def evaluate_darcy_cht(
    gamma: Sequence[float],
    q_cell: Sequence[float],
    params: ColdPlateParams = ColdPlateParams(),
    need_adjoint: bool = True,
) -> SolveResult:
    """Solve coupled 2D Darcy-Brinkman flow, upwind CHT thermal field, and exact discrete adjoint."""
    nx, ny = params.nx, params.ny
    n = nx * ny
    if len(gamma) != n or len(q_cell) != n:
        raise ValueError(f"Expected length {n} for gamma and q_cell")
    idx = lambda i, j: j * nx + i

    hch = params.h_ch
    rho_cp = params.rho_cp
    dp_pa = params.dp_pa
    p_norm = params.p_norm

    k_arr = [k_mob(g, params) for g in gamma]
    dk_arr = [dk_mob(g, params) for g in gamma]
    ke = [k_cond(g, params) for g in gamma]
    dke = [dk_cond(g, params) for g in gamma]

    # 1. Symmetric Darcy pressure system Ap p = bp
    ap = [[0.0] * n for _ in range(n)]
    bp = [0.0] * n
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            if i == 0:
                cin = 2.0 * k_arr[c] * hch
                ap[c][c] += cin
                bp[c] += cin * dp_pa
            if i == nx - 1:
                ap[c][c] += 2.0 * k_arr[c] * hch
            if i + 1 < nx:
                nbr = idx(i + 1, j)
                cr = 0.5 * (k_arr[c] + k_arr[nbr]) * hch
                ap[c][c] += cr
                ap[c][nbr] -= cr
                ap[nbr][nbr] += cr
                ap[nbr][c] -= cr
            if j + 1 < ny:
                nbt = idx(i, j + 1)
                ct = 0.5 * (k_arr[c] + k_arr[nbt]) * hch
                ap[c][c] += ct
                ap[c][nbt] -= ct
                ap[nbt][nbt] += ct
                ap[nbt][c] -= ct
    p = solve_dense(ap, bp)

    # Discrete mass conservation residual & total inlet flow
    max_mass_res = 0.0
    q_flow_in = 0.0
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            fw = 2.0 * k_arr[c] * hch * (dp_pa - p[c]) if i == 0 else 0.5 * (k_arr[idx(i - 1, j)] + k_arr[c]) * hch * (p[idx(i - 1, j)] - p[c])
            fe = 2.0 * k_arr[c] * hch * p[c] if i == nx - 1 else 0.5 * (k_arr[c] + k_arr[idx(i + 1, j)]) * hch * (p[c] - p[idx(i + 1, j)])
            fs = 0.0 if j == 0 else 0.5 * (k_arr[idx(i, j - 1)] + k_arr[c]) * hch * (p[idx(i, j - 1)] - p[c])
            fn = 0.0 if j == ny - 1 else 0.5 * (k_arr[c] + k_arr[idx(i, j + 1)]) * hch * (p[c] - p[idx(i, j + 1)])
            if i == 0:
                q_flow_in += fw
            max_mass_res = max(max_mass_res, abs(fe - fw + fn - fs))

    # 2. Upwind advection-diffusion thermal system At theta = q
    at = [[0.0] * n for _ in range(n)]
    for j in range(ny):
        for i in range(nx):
            c = idx(i, j)
            if i == 0:
                fin = 2.0 * k_arr[c] * hch * (dp_pa - p[c])
                if fin < 0.0:
                    at[c][c] += -rho_cp * fin
            if i == nx - 1:
                fout = 2.0 * k_arr[c] * hch * p[c]
                if fout >= 0.0:
                    at[c][c] += rho_cp * fout
            if i + 1 < nx:
                nbr = idx(i + 1, j)
                fr = 0.5 * (k_arr[c] + k_arr[nbr]) * hch * (p[c] - p[nbr])
                kcr = 0.5 * (ke[c] + ke[nbr]) * hch
                at[c][c] += kcr
                at[c][nbr] -= kcr
                at[nbr][nbr] += kcr
                at[nbr][c] -= kcr
                if fr >= 0.0:
                    at[c][c] += rho_cp * fr
                    at[nbr][c] -= rho_cp * fr
                else:
                    at[c][nbr] += rho_cp * fr
                    at[nbr][nbr] -= rho_cp * fr
            if j + 1 < ny:
                nbt = idx(i, j + 1)
                ft = 0.5 * (k_arr[c] + k_arr[nbt]) * hch * (p[c] - p[nbt])
                kct = 0.5 * (ke[c] + ke[nbt]) * hch
                at[c][c] += kct
                at[c][nbt] -= kct
                at[nbt][nbt] += kct
                at[nbt][c] -= kct
                if ft >= 0.0:
                    at[c][c] += rho_cp * ft
                    at[nbt][c] -= rho_cp * ft
                else:
                    at[c][nbt] += rho_cp * ft
                    at[nbt][nbt] -= rho_cp * ft
    theta = solve_dense(at, q_cell)

    sp = sum(max(1e-9, t) ** p_norm for t in theta) / n
    j_obj = sp ** (1.0 / p_norm)

    # First-Law bulk enthalpy closure
    h_out = 0.0
    for j in range(ny):
        ci = idx(0, j)
        co = idx(nx - 1, j)
        fin = 2.0 * k_arr[ci] * hch * (dp_pa - p[ci])
        if fin < 0.0:
            h_out -= rho_cp * fin * theta[ci]
        fout = 2.0 * k_arr[co] * hch * p[co]
        if fout >= 0.0:
            h_out += rho_cp * fout * theta[co]
    q_tot = sum(q_cell)
    first_law_err = abs(h_out - q_tot) / max(1.0, q_tot)

    grad: Optional[List[float]] = None
    if need_adjoint:
        c_pref = (1.0 / n) * (sp ** (1.0 / p_norm - 1.0))
        djd_t = [c_pref * (max(1e-9, t) ** (p_norm - 1.0)) for t in theta]
        at_t = [[at[r][c] for r in range(n)] for c in range(n)]
        lam_t = solve_dense(at_t, djd_t)

        rhs_p = [0.0] * n
        grad = [0.0] * n
        for j in range(ny):
            for i in range(nx):
                c = idx(i, j)
                if i == 0:
                    fin = 2.0 * k_arr[c] * hch * (dp_pa - p[c])
                    tup_in = 0.0 if fin >= 0.0 else theta[c]
                    rhs_p[c] -= lam_t[c] * (-rho_cp * tup_in) * (-2.0 * k_arr[c] * hch)
                    grad[c] -= lam_t[c] * (-rho_cp * tup_in) * (2.0 * hch * (dp_pa - p[c])) * dk_arr[c]
                if i == nx - 1:
                    fout = 2.0 * k_arr[c] * hch * p[c]
                    tup_out = theta[c] if fout >= 0.0 else 0.0
                    rhs_p[c] -= lam_t[c] * (rho_cp * tup_out) * (2.0 * k_arr[c] * hch)
                    grad[c] -= lam_t[c] * (rho_cp * tup_out) * (2.0 * hch * p[c]) * dk_arr[c]
                if i + 1 < nx:
                    nbr = idx(i + 1, j)
                    kfr = 0.5 * (k_arr[c] + k_arr[nbr]) * hch
                    fr = kfr * (p[c] - p[nbr])
                    tup_r = theta[c] if fr >= 0.0 else theta[nbr]
                    ld_r = lam_t[c] - lam_t[nbr]
                    dr_dfr = rho_cp * tup_r * ld_r
                    rhs_p[c] -= dr_dfr * kfr
                    rhs_p[nbr] += dr_dfr * kfr
                    dfr_dk = 0.5 * hch * (p[c] - p[nbr])
                    grad[c] -= dr_dfr * dfr_dk * dk_arr[c]
                    grad[nbr] -= dr_dfr * dfr_dk * dk_arr[nbr]
                    ct_r = ld_r * 0.5 * hch * (theta[c] - theta[nbr])
                    grad[c] -= ct_r * dke[c]
                    grad[nbr] -= ct_r * dke[nbr]
                if j + 1 < ny:
                    nbt = idx(i, j + 1)
                    kft = 0.5 * (k_arr[c] + k_arr[nbt]) * hch
                    ft = kft * (p[c] - p[nbt])
                    tup_t = theta[c] if ft >= 0.0 else theta[nbt]
                    ld_t = lam_t[c] - lam_t[nbt]
                    dr_dft = rho_cp * tup_t * ld_t
                    rhs_p[c] -= dr_dft * kft
                    rhs_p[nbt] += dr_dft * kft
                    dft_dk = 0.5 * hch * (p[c] - p[nbt])
                    grad[c] -= dr_dft * dft_dk * dk_arr[c]
                    grad[nbt] -= dr_dft * dft_dk * dk_arr[nbt]
                    ct_t = ld_t * 0.5 * hch * (theta[c] - theta[nbt])
                    grad[c] -= ct_t * dke[c]
                    grad[nbt] -= ct_t * dke[nbt]

        lam_p = solve_dense(ap, rhs_p)
        for j in range(ny):
            for i in range(nx):
                c = idx(i, j)
                if i == 0:
                    grad[c] -= lam_p[c] * 2.0 * hch * (p[c] - dp_pa) * dk_arr[c]
                if i == nx - 1:
                    grad[c] -= lam_p[c] * 2.0 * hch * p[c] * dk_arr[c]
                if i + 1 < nx:
                    nbr = idx(i + 1, j)
                    pt_r = (lam_p[c] - lam_p[nbr]) * 0.5 * hch * (p[c] - p[nbr])
                    grad[c] -= pt_r * dk_arr[c]
                    grad[nbr] -= pt_r * dk_arr[nbr]
                if j + 1 < ny:
                    nbt = idx(i, j + 1)
                    pt_t = (lam_p[c] - lam_p[nbt]) * 0.5 * hch * (p[c] - p[nbt])
                    grad[c] -= pt_t * dk_arr[c]
                    grad[nbt] -= pt_t * dk_arr[nbt]

    digest_payload = json.dumps(
        {
            "nx": nx,
            "ny": ny,
            "dp_pa": dp_pa,
            "objective": round(j_obj, 9),
            "max_mass_res": f"{max_mass_res:.3e}",
            "first_law_err": f"{first_law_err:.3e}",
        },
        sort_keys=True,
    ).encode("utf-8")
    return SolveResult(
        p=p,
        theta=theta,
        objective=j_obj,
        max_temp_rise=max(theta),
        q_flow_in=q_flow_in,
        max_mass_res=max_mass_res,
        first_law_err=first_law_err,
        grad=grad,
        sha256=hashlib.sha256(digest_payload).hexdigest(),
    )


def check_finite_difference(
    gamma: Sequence[float],
    q_cell: Sequence[float],
    params: ColdPlateParams = ColdPlateParams(),
    eps: float = 1e-6,
    tol: float = 1e-5,
    n_cells: int = 8,
) -> FDCheckResult:
    """Verify reverse-mode discrete adjoint gradients against central finite differences."""
    base = evaluate_darcy_cht(gamma, q_cell, params, need_adjoint=True)
    assert base.grad is not None
    interior = [i for i, g in enumerate(gamma) if 0.02 + eps < g < 0.98 - eps]
    if not interior:
        return FDCheckResult(passed=False, tol=tol, eps=eps, max_rel_err=float("inf"), cells_tested=[], rows=[])
    stride = max(1, len(interior) // max(1, n_cells))
    chosen = interior[::stride][:n_cells]
    rows: List[Dict[str, float]] = []
    max_rel = 0.0
    for ci in chosen:
        gp = list(gamma)
        gm = list(gamma)
        gp[ci] += eps
        gm[ci] -= eps
        jp = evaluate_darcy_cht(gp, q_cell, params, need_adjoint=False).objective
        jm = evaluate_darcy_cht(gm, q_cell, params, need_adjoint=False).objective
        fd = (jp - jm) / (2.0 * eps)
        adj = base.grad[ci]
        rel = abs(adj - fd) / max(1e-12, abs(fd))
        max_rel = max(max_rel, rel)
        rows.append({"cell": float(ci), "adjoint": adj, "fd": fd, "rel_err": rel})
    return FDCheckResult(
        passed=max_rel < tol,
        tol=tol,
        eps=eps,
        max_rel_err=max_rel,
        cells_tested=chosen,
        rows=rows,
    )


def helmholtz_filter(vec: Sequence[float], nx: int, ny: int, radius: float) -> List[float]:
    """Solve self-adjoint Neumann Helmholtz PDE (I - R^2 * laplacian) out = vec."""
    if radius <= 1e-9:
        return list(vec)
    n = nx * ny
    if len(vec) != n:
        raise ValueError(f"Expected length {n} for Helmholtz input")
    r2 = radius * radius
    ah = [[0.0] * n for _ in range(n)]
    for j in range(ny):
        for i in range(nx):
            c = j * nx + i
            deg = 0
            for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                if 0 <= ni < nx and 0 <= nj < ny:
                    ah[c][nj * nx + ni] = -r2
                    deg += 1
            ah[c][c] = 1.0 + deg * r2
    return solve_dense(ah, vec)


def heaviside_project(
    rho_tilde: Sequence[float], beta: float, eta: float = 0.5
) -> Tuple[List[float], List[float]]:
    """Smooth tanh Heaviside projection and pointwise derivative dgamma/drho_tilde."""
    if beta <= 1e-9:
        gam = [max(0.0, min(1.0, v)) for v in rho_tilde]
        dgam = [1.0 if 0.0 <= v <= 1.0 else 0.0 for v in rho_tilde]
        return gam, dgam
    t_eta = math.tanh(beta * eta)
    denom = t_eta + math.tanh(beta * (1.0 - eta))
    gam = []
    dgam = []
    for v in rho_tilde:
        arg = beta * (v - eta)
        val = (t_eta + math.tanh(arg)) / denom
        gam.append(max(0.0, min(1.0, val)))
        ch = math.cosh(arg)
        dgam.append((beta / (ch * ch)) / denom)
    return gam, dgam


def inverse_heaviside_scalar(target_vf: float, beta: float, eta: float = 0.5) -> float:
    """Invert smooth Heaviside projection for a uniform scalar target volume fraction."""
    if beta <= 1e-9:
        return target_vf
    lo, hi = 0.0, 1.0
    t_eta = math.tanh(beta * eta)
    denom = t_eta + math.tanh(beta * (1.0 - eta))
    for _ in range(44):
        mid = 0.5 * (lo + hi)
        val = (t_eta + math.tanh(beta * (mid - eta))) / denom
        if val < target_vf:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def evaluate_filtered_darcy_cht(
    rho: Sequence[float],
    q_cell: Sequence[float],
    params: ColdPlateParams = ColdPlateParams(),
    need_adjoint: bool = True,
) -> FilteredSolveResult:
    """Evaluate Helmholtz filter -> smooth Heaviside -> Darcy-Brinkman CHT with chain-rule adjoint."""
    nx, ny = params.nx, params.ny
    rho_tilde = helmholtz_filter(rho, nx, ny, params.helmholtz_radius)
    gamma_phys, dgam = heaviside_project(rho_tilde, params.heaviside_beta, params.heaviside_eta)
    res = evaluate_darcy_cht(gamma_phys, q_cell, params, need_adjoint=need_adjoint)
    grad_rho: Optional[List[float]] = None
    if need_adjoint and res.grad is not None:
        dj_drt = [res.grad[k] * dgam[k] for k in range(nx * ny)]
        # Neumann Helmholtz operator is self-adjoint (A_H^T == A_H).
        grad_rho = helmholtz_filter(dj_drt, nx, ny, params.helmholtz_radius)
    return FilteredSolveResult(
        rho=list(rho),
        rho_tilde=rho_tilde,
        gamma_phys=gamma_phys,
        p=res.p,
        theta=res.theta,
        objective=res.objective,
        max_temp_rise=res.max_temp_rise,
        q_flow_in=res.q_flow_in,
        max_mass_res=res.max_mass_res,
        first_law_err=res.first_law_err,
        grad_gamma=res.grad,
        grad_rho=grad_rho,
        sha256=res.sha256,
    )


def check_filtered_finite_difference(
    rho: Sequence[float],
    q_cell: Sequence[float],
    params: ColdPlateParams = ColdPlateParams(),
    eps: float = 1e-6,
    tol: float = 1e-5,
    n_cells: int = 8,
) -> FDCheckResult:
    """Verify full chain-rule total sensitivities dJ/drho against central finite differences."""
    base = evaluate_filtered_darcy_cht(rho, q_cell, params, need_adjoint=True)
    assert base.grad_rho is not None
    interior = [i for i, r in enumerate(rho) if 0.02 + eps < r < 0.98 - eps]
    if not interior:
        return FDCheckResult(passed=False, tol=tol, eps=eps, max_rel_err=float("inf"), cells_tested=[], rows=[])
    stride = max(1, len(interior) // max(1, n_cells))
    chosen = interior[::stride][:n_cells]
    rows: List[Dict[str, float]] = []
    max_rel = 0.0
    for ci in chosen:
        rp = list(rho)
        rm = list(rho)
        rp[ci] += eps
        rm[ci] -= eps
        jp = evaluate_filtered_darcy_cht(rp, q_cell, params, need_adjoint=False).objective
        jm = evaluate_filtered_darcy_cht(rm, q_cell, params, need_adjoint=False).objective
        fd = (jp - jm) / (2.0 * eps)
        adj = base.grad_rho[ci]
        rel = abs(adj - fd) / max(1e-12, abs(fd))
        max_rel = max(max_rel, rel)
        rows.append({"cell": float(ci), "adjoint": adj, "fd": fd, "rel_err": rel})
    return FDCheckResult(
        passed=max_rel < tol,
        tol=tol,
        eps=eps,
        max_rel_err=max_rel,
        cells_tested=chosen,
        rows=rows,
    )


def _cone_filter(vec: Sequence[float], nx: int, ny: int, radius: float) -> List[float]:
    if radius <= 1.0:
        return list(vec)
    r_int = int(math.ceil(radius))
    out = [0.0] * (nx * ny)
    for j in range(ny):
        for i in range(nx):
            w_sum = 0.0
            v_sum = 0.0
            for dj in range(-r_int, r_int + 1):
                jj = j + dj
                if jj < 0 or jj >= ny:
                    continue
                for di in range(-r_int, r_int + 1):
                    ii = i + di
                    if ii < 0 or ii >= nx:
                        continue
                    dist = math.hypot(di, dj)
                    w = radius - dist
                    if w > 0.0:
                        w_sum += w
                        v_sum += w * vec[jj * nx + ii]
            out[j * nx + i] = v_sum / w_sum if w_sum > 0.0 else vec[j * nx + i]
    return out


def _project_volume_box(raw: Sequence[float], vol_frac: float, g_min: float = 0.02, g_max: float = 0.98) -> List[float]:
    lo, hi = -10.0, 10.0
    n = len(raw)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        mean_v = sum(max(g_min, min(g_max, v - mid)) for v in raw) / n
        if mean_v > vol_frac:
            lo = mid
        else:
            hi = mid
    lam = 0.5 * (lo + hi)
    return [max(g_min, min(g_max, v - lam)) for v in raw]


def _project_filtered_volume(
    cand_rho: Sequence[float], params: ColdPlateParams
) -> Tuple[List[float], List[float]]:
    """Bisect design shift mu so mean(H(A_H^-1(clip(cand_rho + mu)))) matches vol_frac."""
    nx, ny = params.nx, params.ny
    n = nx * ny
    lo, hi = -2.0, 2.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        trial = [max(0.0, min(1.0, v + mid)) for v in cand_rho]
        rt = helmholtz_filter(trial, nx, ny, params.helmholtz_radius)
        gam, _ = heaviside_project(rt, params.heaviside_beta, params.heaviside_eta)
        if sum(gam) / n < params.vol_frac:
            lo = mid
        else:
            hi = mid
    mu = 0.5 * (lo + hi)
    rho_proj = [max(0.0, min(1.0, v + mu)) for v in cand_rho]
    rt_fin = helmholtz_filter(rho_proj, nx, ny, params.helmholtz_radius)
    gam_fin, _ = heaviside_project(rt_fin, params.heaviside_beta, params.heaviside_eta)
    return rho_proj, gam_fin


def optimize_topology(
    params: ColdPlateParams = ColdPlateParams(),
    q_cell: Optional[Sequence[float]] = None,
    n_iters: int = 16,
    step_size: float = 0.20,
    preset: str = "hotspot",
) -> OptimizationResult:
    """Run volume-constrained projected gradient topology optimisation using exact adjoints."""
    nx, ny = params.nx, params.ny
    n = nx * ny
    q_vec = list(q_cell) if q_cell is not None else build_heat_map(nx, ny, params.q_total_w, preset=preset)
    use_chain = params.helmholtz_radius > 1e-9 or params.heaviside_beta > 1e-9

    if use_chain:
        rho0 = inverse_heaviside_scalar(params.vol_frac, params.heaviside_beta, params.heaviside_eta)
        rho = [rho0] * n
        fcur = evaluate_filtered_darcy_cht(rho, q_vec, params, need_adjoint=True)
        initial = evaluate_darcy_cht(fcur.gamma_phys, q_vec, params, need_adjoint=True)
        cur = initial
        gamma = list(fcur.gamma_phys)
        history: List[Dict[str, float]] = [
            {"iter": 0.0, "objective": cur.objective, "max_temp_rise": cur.max_temp_rise, "first_law_err": cur.first_law_err}
        ]
        for it in range(1, n_iters + 1):
            assert fcur.grad_rho is not None
            g_max_abs = max(1e-12, max(abs(v) for v in fcur.grad_rho))
            alpha = step_size
            accepted = False
            for _ls in range(6):
                cand_raw = [rho[k] - alpha * (fcur.grad_rho[k] / g_max_abs) for k in range(n)]
                cand_rho, cand_gam = _project_filtered_volume(cand_raw, params)
                trial = evaluate_darcy_cht(cand_gam, q_vec, params, need_adjoint=False)
                if trial.objective < cur.objective:
                    rho = cand_rho
                    gamma = cand_gam
                    fcur = evaluate_filtered_darcy_cht(rho, q_vec, params, need_adjoint=True)
                    cur = evaluate_darcy_cht(gamma, q_vec, params, need_adjoint=True)
                    accepted = True
                    break
                alpha *= 0.5
            history.append(
                {"iter": float(it), "objective": cur.objective, "max_temp_rise": cur.max_temp_rise, "first_law_err": cur.first_law_err}
            )
            if not accepted:
                break
        return OptimizationResult(
            gamma=gamma,
            initial=initial,
            final=cur,
            history=history,
            mean_gamma=sum(gamma) / n,
        )

    gamma = [params.vol_frac] * n
    initial = evaluate_darcy_cht(gamma, q_vec, params, need_adjoint=True)
    cur = initial
    history = [
        {"iter": 0.0, "objective": cur.objective, "max_temp_rise": cur.max_temp_rise, "first_law_err": cur.first_law_err}
    ]

    for it in range(1, n_iters + 1):
        assert cur.grad is not None
        filt_g = _cone_filter(cur.grad, nx, ny, params.filter_radius)
        g_max_abs = max(1e-12, max(abs(v) for v in filt_g))
        alpha = step_size
        accepted = False
        for _ls in range(6):
            cand_raw = [gamma[k] - alpha * (filt_g[k] / g_max_abs) for k in range(n)]
            cand = _project_volume_box(cand_raw, params.vol_frac)
            trial = evaluate_darcy_cht(cand, q_vec, params, need_adjoint=False)
            if trial.objective < cur.objective:
                gamma = cand
                cur = evaluate_darcy_cht(gamma, q_vec, params, need_adjoint=True)
                accepted = True
                break
            alpha *= 0.5
        history.append(
            {"iter": float(it), "objective": cur.objective, "max_temp_rise": cur.max_temp_rise, "first_law_err": cur.first_law_err}
        )
        if not accepted:
            break

    return OptimizationResult(
        gamma=gamma,
        initial=initial,
        final=cur,
        history=history,
        mean_gamma=sum(gamma) / n,
    )

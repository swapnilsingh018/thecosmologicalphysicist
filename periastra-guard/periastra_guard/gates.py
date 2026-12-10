"""Distribution-free Split-Conformal OOD Escalation Gate & Saddle-Node Stability-Wall Monitor.

Implements Theorems 4 and 5 of the Periastra Guard specification:
  - SplitConformalOODGate: 3-channel composite score combining standardized shrinkage
    Mahalanobis distance d_M, ensemble epistemic spread sigma_ens, and physics pre-projection
    distortion norm r_pre, calibrated via exact finite-sample split-conformal quantile.
  - SaddleNodeWallMonitor: Fits inverse susceptibility chi^-2(Q) = c * (Q_c - Q) to forecast
    imminent thermal runaway / moduli collapse before the stability wall is reached.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


def _invert_matrix(mat: list[list[float]]) -> list[list[float]]:
    """Invert symmetric positive-definite d x d matrix via Gauss-Jordan with partial pivoting."""
    d = len(mat)
    aug = [list(mat[i]) + [1.0 if i == j else 0.0 for j in range(d)] for i in range(d)]
    for col in range(d):
        piv = max(range(col, d), key=lambda r: abs(aug[r][col]))
        if abs(aug[piv][col]) < 1e-18:
            raise ValueError("Precision matrix inversion encountered near-singular covariance.")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        scale = aug[col][col]
        aug[col] = [v / scale for v in aug[col]]
        for r in range(d):
            if r != col:
                f = aug[r][col]
                aug[r] = [aug[r][c] - f * aug[col][c] for c in range(2 * d)]
    return [row[d:] for row in aug]


def _conformal_quantile(scores: Sequence[float], alpha: float) -> float:
    n = len(scores)
    if n == 0:
        raise ValueError("Calibration scores cannot be empty.")
    ordered = sorted(float(s) for s in scores)
    k = math.ceil((n + 1) * (1.0 - alpha))
    idx = min(max(k - 1, 0), n - 1)
    return ordered[idx]


@dataclass(frozen=True)
class GateDecision:
    status: str  # "CERTIFIED" or "ESCALATE_TO_SOLVER"
    escalate: bool
    composite_score: float
    threshold: float
    mahalanobis: float
    epistemic_sigma: float
    pre_projection_norm: float
    dominant_channel: str


class SplitConformalOODGate:
    """3-channel Split-Conformal OOD gate with finite-sample distribution-free coverage >= 1 - alpha."""

    def __init__(self, alpha: float = 0.05, shrinkage_reg: float = 1e-3, use_box_channel: bool = True) -> None:
        if not (0.0 < alpha < 0.5):
            raise ValueError("alpha must lie strictly in (0, 0.5).")
        self.alpha = float(alpha)
        self.reg = float(shrinkage_reg)
        self.use_box = bool(use_box_channel)
        self.mean: list[float] | None = None
        self.std: list[float] | None = None
        self.prec: list[list[float]] | None = None
        self.box_mid: list[float] | None = None
        self.box_half: list[float] | None = None
        self.q_m: float = 1.0
        self.q_box: float = 1.0
        self.q_sigma: float = 1.0
        self.q_rpre: float = 1.0
        self.use_sigma: bool = False
        self.use_rpre: bool = False
        self.q_hat: float = 1.0

    def _standardize(self, x: Sequence[float]) -> list[float]:
        assert self.mean is not None and self.std is not None
        return [(float(x[j]) - self.mean[j]) / self.std[j] for j in range(len(self.mean))]

    def box_deviation(self, x: Sequence[float]) -> float:
        if self.box_mid is None or self.box_half is None:
            return 0.0
        return max(abs(float(x[j]) - self.box_mid[j]) / self.box_half[j] for j in range(len(self.box_mid)))

    def mahalanobis(self, x: Sequence[float]) -> float:
        if self.prec is None or self.mean is None:
            raise RuntimeError("SplitConformalOODGate must be fit before evaluation.")
        z = self._standardize(x)
        d = len(z)
        qform = 0.0
        for i in range(d):
            row_dot = sum(self.prec[i][j] * z[j] for j in range(d))
            qform += z[i] * row_dot
        return math.sqrt(max(0.0, qform))

    def fit(
        self,
        x_train: Sequence[Sequence[float]],
        x_cal: Sequence[Sequence[float]],
        sigma_cal: Sequence[float] | None = None,
        r_pre_cal: Sequence[float] | None = None,
    ) -> "SplitConformalOODGate":
        """Fit standardized shrinkage Mahalanobis + Chebyshev envelope on x_train and calibrate conformal cutoff on x_cal."""
        n_tr = len(x_train)
        if n_tr < 2:
            raise ValueError("Need at least 2 training points to estimate covariance.")
        d = len(x_train[0])
        self.mean = [sum(float(row[j]) for row in x_train) / n_tr for j in range(d)]
        self.std = [
            max(1e-9, math.sqrt(sum((float(row[j]) - self.mean[j]) ** 2 for row in x_train) / max(1, n_tr - 1)))
            for j in range(d)
        ]
        self.box_mid = []
        self.box_half = []
        for j in range(d):
            col = [float(row[j]) for row in x_train]
            lo, hi = min(col), max(col)
            self.box_mid.append(0.5 * (lo + hi))
            self.box_half.append(max(1e-9, 0.5 * (hi - lo)))

        z_tr = [self._standardize(row) for row in x_train]
        cov = [[0.0] * d for _ in range(d)]
        for i in range(d):
            for j in range(d):
                s = sum(z[i] * z[j] for z in z_tr) / max(1, n_tr - 1)
                cov[i][j] = s + (self.reg if i == j else 0.0)
        self.prec = _invert_matrix(cov)

        n_cal = len(x_cal)
        if n_cal < 5:
            raise ValueError("Calibration set x_cal should have at least 5 samples.")
        dm_cal = [self.mahalanobis(row) for row in x_cal]
        box_cal = [self.box_deviation(row) for row in x_cal]
        sig_cal = [float(v) for v in sigma_cal] if sigma_cal is not None else [0.0] * n_cal
        rp_cal = [float(v) for v in r_pre_cal] if r_pre_cal is not None else [0.0] * n_cal

        self.use_sigma = sigma_cal is not None
        self.use_rpre = r_pre_cal is not None
        # Scale each calibrated channel by its 90th calibration quantile (robust, non-zero)
        self.q_m = max(1e-9, _conformal_quantile(dm_cal, 0.10))
        self.q_box = max(1e-9, _conformal_quantile(box_cal, 0.10)) if self.use_box else 1.0
        self.q_sigma = max(1e-9, _conformal_quantile(sig_cal, 0.10)) if (self.use_sigma and any(v > 0 for v in sig_cal)) else 1.0
        self.q_rpre = max(1e-9, _conformal_quantile(rp_cal, 0.10)) if (self.use_rpre and any(v > 0 for v in rp_cal)) else 1.0

        comp_cal = []
        for i in range(n_cal):
            s_i = max(
                dm_cal[i] / self.q_m,
                (box_cal[i] / self.q_box) if self.use_box else 0.0,
                (sig_cal[i] / self.q_sigma) if self.use_sigma else 0.0,
                (rp_cal[i] / self.q_rpre) if self.use_rpre else 0.0,
            )
            comp_cal.append(s_i)
        self.q_hat = _conformal_quantile(comp_cal, self.alpha)
        return self

    def evaluate(
        self,
        x: Sequence[float],
        epistemic_sigma: float = 0.0,
        pre_projection_norm: float = 0.0,
    ) -> GateDecision:
        if (
            not all(math.isfinite(float(v)) for v in x)
            or not math.isfinite(float(epistemic_sigma))
            or not math.isfinite(float(pre_projection_norm))
        ):
            return GateDecision(
                status="ESCALATE_TO_SOLVER",
                escalate=True,
                composite_score=1e9,
                threshold=self.q_hat,
                mahalanobis=1e9,
                epistemic_sigma=0.0,
                pre_projection_norm=0.0,
                dominant_channel="non_finite_input",
            )
        dm = self.mahalanobis(x)
        channels = {
            "mahalanobis": dm / self.q_m,
            "chebyshev_box": (self.box_deviation(x) / self.q_box) if self.use_box else 0.0,
            "epistemic_sigma": (float(epistemic_sigma) / self.q_sigma) if (self.use_sigma and epistemic_sigma > 0) else 0.0,
            "pre_projection_norm": (float(pre_projection_norm) / self.q_rpre) if (self.use_rpre and pre_projection_norm > 0) else 0.0,
        }
        dom_ch = max(channels, key=channels.get)
        comp = channels[dom_ch]
        escalate = comp > self.q_hat
        return GateDecision(
            status="ESCALATE_TO_SOLVER" if escalate else "CERTIFIED",
            escalate=escalate,
            composite_score=comp,
            threshold=self.q_hat,
            mahalanobis=dm,
            epistemic_sigma=float(epistemic_sigma),
            pre_projection_norm=float(pre_projection_norm),
            dominant_channel=dom_ch,
        )


@dataclass(frozen=True)
class WallMarginReport:
    warning: bool
    control_current: float
    estimated_critical_control: float
    margin_to_wall: float
    relative_margin: float
    susceptibility: float


class SaddleNodeWallMonitor:
    """Universal saddle-node bifurcation early-warning monitor (Theorem 5).

    Near a fold V(x; a) = x^3/3 - a*x, susceptibility chi = |dx*/dQ| diverges as
    (Q_c - Q)^(-1/2), so chi^(-2)(Q) = k * (Q_c - Q) is linear in Q and crosses zero
    at the exact critical collapse threshold Q_c.
    """

    def __init__(self, relative_warning_margin: float = 0.15) -> None:
        self.rel_warn = float(relative_warning_margin)

    def estimate_from_probes(
        self,
        controls: Sequence[float],
        susceptibilities: Sequence[float],
        current_control: float | None = None,
    ) -> WallMarginReport:
        """Estimate Q_c by linear regression of y = chi^-2 against control parameter Q."""
        if len(controls) < 2 or len(controls) != len(susceptibilities):
            raise ValueError("Provide at least 2 matching (control, susceptibility) probe pairs.")
        qs = [float(q) for q in controls]
        ys = [1.0 / max(1e-18, float(chi) ** 2) for chi in susceptibilities]
        n = len(qs)
        q_bar = sum(qs) / n
        y_bar = sum(ys) / n
        sxx = sum((q - q_bar) ** 2 for q in qs)
        if sxx < 1e-18:
            raise ValueError("Control probe values must span a non-zero interval.")
        slope = sum((qs[i] - q_bar) * (ys[i] - y_bar) for i in range(n)) / sxx
        intercept = y_bar - slope * q_bar
        q_cur = float(current_control) if current_control is not None else qs[-1]
        chi_cur = float(susceptibilities[-1])

        if slope >= -1e-15:
            # Susceptibility is not diverging toward an upper fold
            return WallMarginReport(
                warning=False,
                control_current=q_cur,
                estimated_critical_control=math.inf,
                margin_to_wall=math.inf,
                relative_margin=1.0,
                susceptibility=chi_cur,
            )

        q_crit = -intercept / slope
        margin = q_crit - q_cur
        rel = margin / max(abs(q_crit), 1e-12)
        return WallMarginReport(
            warning=(rel <= self.rel_warn),
            control_current=q_cur,
            estimated_critical_control=q_crit,
            margin_to_wall=margin,
            relative_margin=rel,
            susceptibility=chi_cur,
        )

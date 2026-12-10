"""Periastra PhysicsFirewall — wraps any neural surrogate with hard conservation & OOD escalation."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Sequence

from .certificate import PhysicsCertificate
from .gates import GateDecision, SplitConformalOODGate
from .projectors import DykstraAdmissibleProjector, OrthogonalConservationProjector


@dataclass
class FirewallResult:
    field: list[float]
    raw_field: list[float]
    decision: GateDecision
    certificate: PhysicsCertificate
    used_fallback: bool


class PhysicsFirewall:
    """Drop-in runtime safety & conservation wrapper for Physical AI surrogates."""

    def __init__(
        self,
        model: Callable[[Sequence[float]], Sequence[float]] | Sequence[Callable[[Sequence[float]], Sequence[float]]],
        projector: OrthogonalConservationProjector | DykstraAdmissibleProjector | None = None,
        ood_gate: SplitConformalOODGate | None = None,
        fallback_solver: Callable[[Sequence[float]], Sequence[float]] | None = None,
        regime: str = "generic_multiphysics",
    ) -> None:
        self.models = list(model) if isinstance(model, (list, tuple)) else [model]
        self.projector = projector
        self.ood_gate = ood_gate
        self.fallback_solver = fallback_solver
        self.regime = regime

    def _predict_ensemble(self, x: Sequence[float]) -> tuple[list[float], float]:
        preds = [[float(v) for v in m(x)] for m in self.models]
        M = len(preds)
        n = len(preds[0])
        mean_pred = [sum(preds[k][i] for k in range(M)) / M for i in range(n)]
        if M == 1:
            return mean_pred, 0.0
        var_sum = 0.0
        for k in range(M):
            var_sum += sum((preds[k][i] - mean_pred[i]) ** 2 for i in range(n))
        sigma_ens = math.sqrt(var_sum / ((M - 1) * n))
        return mean_pred, sigma_ens

    def predict(
        self,
        x: Sequence[float],
        constraint_b: Sequence[float] | None = None,
        input_labels: dict[str, Any] | None = None,
        wall_margin: dict[str, Any] | None = None,
    ) -> FirewallResult:
        raw_field, sigma_ens = self._predict_ensemble(x)
        affine = (
            self.projector.affine
            if isinstance(self.projector, DykstraAdmissibleProjector)
            else self.projector
        )
        x_finite = all(math.isfinite(float(v)) for v in x)
        raw_finite = all(math.isfinite(v) for v in raw_field) and math.isfinite(sigma_ens)

        if not (x_finite and raw_finite):
            proj_field = [0.0 if not math.isfinite(v) else v for v in raw_field]
            r_pre = 1e9
            pre_res = 1e9
            post_res = 1e9
            decision = GateDecision(
                status="ESCALATE_TO_SOLVER",
                escalate=True,
                composite_score=1e9,
                threshold=self.ood_gate.q_hat if self.ood_gate is not None else 1.0,
                mahalanobis=1e9,
                epistemic_sigma=0.0,
                pre_projection_norm=1e9,
                dominant_channel="non_finite_model_output" if not raw_finite else "non_finite_input",
            )
        else:
            if self.projector is not None:
                proj_field = self.projector(raw_field, constraint_b)
                diff = [proj_field[i] - raw_field[i] for i in range(len(raw_field))]
                r_pre = affine.weighted_norm(diff) if affine is not None else math.sqrt(sum(d * d for d in diff))
                pre_res = max(abs(v) for v in affine.residual(raw_field, constraint_b)) if affine is not None else 0.0
                post_res = max(abs(v) for v in affine.residual(proj_field, constraint_b)) if affine is not None else 0.0
            else:
                proj_field = list(raw_field)
                r_pre = 0.0
                pre_res = 0.0
                post_res = 0.0

            if self.ood_gate is not None:
                decision = self.ood_gate.evaluate(x, epistemic_sigma=sigma_ens, pre_projection_norm=r_pre)
            else:
                decision = GateDecision(
                    status="CERTIFIED",
                    escalate=False,
                    composite_score=0.0,
                    threshold=1.0,
                    mahalanobis=0.0,
                    epistemic_sigma=sigma_ens,
                    pre_projection_norm=r_pre,
                    dominant_channel="none",
                )

        used_fallback = False
        final_field = proj_field
        status = decision.status
        if decision.escalate and self.fallback_solver is not None:
            final_field = [float(v) for v in self.fallback_solver(x)]
            used_fallback = True
            status = "FALLBACK_SOLVER_EXECUTED"
            if affine is not None:
                post_res = max(abs(v) for v in affine.residual(final_field, constraint_b))

        safe_x = [round(float(v), 6) if math.isfinite(float(v)) else None for v in x]
        cert = PhysicsCertificate(
            regime=self.regime,
            status=status,
            inputs=input_labels if input_labels is not None else {"x": safe_x},
            conservation_residuals={
                "pre_projection_max_abs": pre_res,
                "post_projection_max_abs": post_res,
                "pre_projection_l2_shift": r_pre,
            },
            ood_metrics={
                "composite_score": decision.composite_score,
                "conformal_threshold": decision.threshold,
                "mahalanobis_distance": decision.mahalanobis,
                "epistemic_sigma": decision.epistemic_sigma,
                "dominant_channel": decision.dominant_channel,
                "escalated": decision.escalate,
                "fallback_executed": used_fallback,
            },
            wall_margin=wall_margin,
        ).seal()

        return FirewallResult(
            field=final_field,
            raw_field=raw_field,
            decision=decision,
            certificate=cert,
            used_fallback=used_fallback,
        )

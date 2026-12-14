"""Periastra 2D Darcy-Brinkman CHT discrete-adjoint topology optimisation package."""

from .solver import (
    ColdPlateParams,
    FDCheckResult,
    FilteredSolveResult,
    OptimizationResult,
    SolveResult,
    build_heat_map,
    check_filtered_finite_difference,
    check_finite_difference,
    dk_cond,
    dk_mob,
    evaluate_darcy_cht,
    evaluate_filtered_darcy_cht,
    heaviside_project,
    helmholtz_filter,
    inverse_heaviside_scalar,
    k_cond,
    k_mob,
    optimize_topology,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "ColdPlateParams",
    "FDCheckResult",
    "FilteredSolveResult",
    "OptimizationResult",
    "SolveResult",
    "build_heat_map",
    "check_filtered_finite_difference",
    "check_finite_difference",
    "dk_cond",
    "dk_mob",
    "evaluate_darcy_cht",
    "evaluate_filtered_darcy_cht",
    "heaviside_project",
    "helmholtz_filter",
    "inverse_heaviside_scalar",
    "k_cond",
    "k_mob",
    "optimize_topology",
]

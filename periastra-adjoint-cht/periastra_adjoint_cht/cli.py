"""Command-line interface for periastra-adjoint-cht."""

from __future__ import annotations

import argparse
import json
import math
from typing import List, Optional

from .solver import (
    ColdPlateParams,
    build_heat_map,
    check_filtered_finite_difference,
    check_finite_difference,
    evaluate_darcy_cht,
    optimize_topology,
)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="periastra-adjoint-cht", description="2D Darcy-Brinkman CHT adjoint solver")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ("solve", "check-fd", "optimize"):
        p = sub.add_parser(name)
        p.add_argument("--nx", type=int, default=8)
        p.add_argument("--ny", type=int, default=8)
        p.add_argument("--dp", type=float, default=20000.0)
        p.add_argument("--q", type=float, default=1400.0)
        p.add_argument("--preset", choices=("hotspot", "uniform", "dual_die"), default="hotspot")
        p.add_argument("--vol-frac", type=float, default=0.55)
        p.add_argument("--r-filt", type=float, default=1.2)
        p.add_argument("--beta", type=float, default=4.0)
        if name == "check-fd":
            p.add_argument("--eps", type=float, default=1e-6)
            p.add_argument("--tol", type=float, default=1e-5)
        if name == "optimize":
            p.add_argument("--iters", type=int, default=12)

    args = parser.parse_args(argv)
    params = ColdPlateParams(
        nx=args.nx,
        ny=args.ny,
        dp_pa=args.dp,
        q_total_w=args.q,
        vol_frac=args.vol_frac,
        helmholtz_radius=args.r_filt,
        heaviside_beta=args.beta,
    )
    q_cell = build_heat_map(params.nx, params.ny, params.q_total_w, preset=args.preset)

    if args.cmd == "solve":
        gamma = [params.vol_frac] * (params.nx * params.ny)
        res = evaluate_darcy_cht(gamma, q_cell, params, need_adjoint=True)
        print(
            json.dumps(
                {
                    "objective": res.objective,
                    "max_temp_rise_K": res.max_temp_rise,
                    "q_flow_m3_s": res.q_flow_in,
                    "max_mass_res": res.max_mass_res,
                    "first_law_err": res.first_law_err,
                    "sha256": res.sha256,
                },
                indent=2,
            )
        )
        return 0

    if args.cmd == "check-fd":
        gamma = [
            0.25 + 0.5 * (0.5 + 0.5 * math.sin(0.7 * i + 1.1 * j))
            for j in range(params.ny)
            for i in range(params.nx)
        ]
        fd = (
            check_filtered_finite_difference(gamma, q_cell, params, eps=args.eps, tol=args.tol)
            if (params.helmholtz_radius > 1e-9 or params.heaviside_beta > 1e-9)
            else check_finite_difference(gamma, q_cell, params, eps=args.eps, tol=args.tol)
        )
        print(
            json.dumps(
                {
                    "passed": fd.passed,
                    "tol": fd.tol,
                    "max_rel_err": fd.max_rel_err,
                    "cells_tested": fd.cells_tested,
                    "filtered_chain": params.helmholtz_radius > 1e-9 or params.heaviside_beta > 1e-9,
                },
                indent=2,
            )
        )
        return 0 if fd.passed else 1

    opt = optimize_topology(params, q_cell=q_cell, n_iters=args.iters, preset=args.preset)
    print(
        json.dumps(
            {
                "initial_objective": opt.initial.objective,
                "final_objective": opt.final.objective,
                "initial_max_temp_rise_K": opt.initial.max_temp_rise,
                "final_max_temp_rise_K": opt.final.max_temp_rise,
                "mean_gamma": opt.mean_gamma,
                "first_law_err": opt.final.first_law_err,
                "max_mass_res": opt.final.max_mass_res,
                "sha256": opt.final.sha256,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

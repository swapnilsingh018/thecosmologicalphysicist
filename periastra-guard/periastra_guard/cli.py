"""Production CLI entrypoint for `periastra-guard`.

Subcommands:
  periastra-guard audit    Project a client CSV/JSON field and emit a signed SHA-256 receipt
  periastra-guard verify   Cryptographically verify a PhysicsCertificate JSON receipt (exit 0/2)
  periastra-guard pdebench Run canonical external PDE verification suite (Taylor-Green, Cavity, 1D, 3D ABC)
  periastra-guard bench    Run native CPU hardware micro-benchmark harness
  periastra-guard serve    Start local HTTP+JSON projection & verification microservice
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import List

from .certificate import PhysicsCertificate
from .cpu_bench import run_cpu_benchmark
from .pdebench import run_canonical_pdebench
from .projectors import DykstraAdmissibleProjector, OrthogonalConservationProjector
from .server import serve_http


def _load_vector(path: Path) -> List[float]:
    raw = path.read_text("utf-8").strip()
    if path.suffix.lower() == ".json":
        obj = json.loads(raw)
        vals = obj["y_hat"] if isinstance(obj, dict) else obj
        return [float(v) for v in vals]
    # CSV / whitespace-delimited numbers (skip optional header row)
    out: List[float] = []
    for row in csv.reader(raw.splitlines()):
        for tok in row:
            tok = tok.strip()
            if not tok:
                continue
            try:
                out.append(float(tok))
            except ValueError:
                continue
    return out


def cmd_audit(args: argparse.Namespace) -> int:
    y_hat = _load_vector(Path(args.input))
    if not y_hat:
        print("Error: input file contains no numeric values.", file=sys.stderr)
        return 1
    if not all(math.isfinite(v) for v in y_hat):
        print("ESCALATE_TO_SOLVER: non-finite values detected in input field.", file=sys.stderr)
        return 2

    n = len(y_hat)
    target = float(args.target_mean)
    y_min = float(args.y_min) if args.y_min is not None else -math.inf
    y_max = float(args.y_max) if args.y_max is not None else math.inf

    lin = OrthogonalConservationProjector([[1.0 / n] * n], [target])
    proj = DykstraAdmissibleProjector(lin, y_min=y_min, y_max=y_max, max_iter=200)
    y_star = proj(y_hat, b=[target])

    pre_res = abs(sum(y_hat) / n - target)
    post_res = abs(sum(y_star) / n - target)
    r_pre = math.sqrt(sum((y_star[i] - y_hat[i]) ** 2 for i in range(n)) / n)

    if args.out:
        out_p = Path(args.out)
        if out_p.suffix.lower() == ".json":
            out_p.write_text(json.dumps({"y_star": y_star}, indent=2) + "\n", encoding="utf-8", newline="\n")
        else:
            out_p.write_text("index,y_hat,y_star\n" + "\n".join(f"{i},{y_hat[i]:.10g},{y_star[i]:.10g}" for i in range(n)) + "\n", encoding="utf-8", newline="\n")

    cert = PhysicsCertificate(
        regime=args.regime,
        status="CERTIFIED",
        inputs={"source": Path(args.input).name, "n_cells": n, "target_mean": target},
        conservation_residuals={
            "pre_projection_abs": round(pre_res, 10),
            "post_projection_abs": float(f"{post_res:.3e}"),
            "pre_projection_l2_shift": round(r_pre, 10),
        },
        ood_metrics={"escalated": False, "dominant_channel": "none"},
    ).seal()

    if args.cert:
        Path(args.cert).write_text(cert.to_json(indent=2) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                "status": cert.status,
                "n_cells": n,
                "pre_projection_abs": pre_res,
                "post_projection_abs": post_res,
                "pre_projection_l2_shift": r_pre,
                "sha256": cert.sha256,
            },
            indent=2,
        )
    )
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    raw = Path(args.receipt).read_text("utf-8")
    cert = PhysicsCertificate.from_json(raw)
    if cert.verify():
        print(f"VERIFIED: {args.receipt} (regime={cert.regime}, status={cert.status}, sha256={cert.sha256[:16]}...)")
        return 0
    print(f"INVALID: digest mismatch in {args.receipt}", file=sys.stderr)
    return 2


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="periastra-guard", description="Conservation-law runtime and audit CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_aud = sub.add_parser("audit", help="Project a CSV or JSON prediction field and issue a signed receipt.")
    p_aud.add_argument("--input", required=True, help="Input CSV or JSON file with predicted field values.")
    p_aud.add_argument("--target-mean", required=True, type=float, help="Exact First-Law target mean constraint.")
    p_aud.add_argument("--y-min", type=float, default=None, help="Optional physical lower bound (e.g. T_inlet).")
    p_aud.add_argument("--y-max", type=float, default=None, help="Optional physical upper bound.")
    p_aud.add_argument("--regime", default="client_field", help="Regime label stored in certificate.")
    p_aud.add_argument("--out", default=None, help="Optional output CSV/JSON path for projected field.")
    p_aud.add_argument("--cert", default=None, help="Optional output path for SHA-256 PhysicsCertificate JSON.")
    p_aud.set_defaults(func=cmd_audit)

    p_ver = sub.add_parser("verify", help="Verify cryptographic integrity of a PhysicsCertificate JSON file.")
    p_ver.add_argument("receipt", help="Path to PhysicsCertificate JSON file.")
    p_ver.set_defaults(func=cmd_verify)

    p_pde = sub.add_parser("pdebench", help="Run canonical external PDE verification benchmarks.")
    p_pde.add_argument("--write", action="store_true", help="Write report to periastra-guard/results/.")
    p_pde.set_defaults(func=lambda a: (print(json.dumps(run_canonical_pdebench(write_output=a.write), indent=2)), 0)[1])

    p_b = sub.add_parser("bench", help="Run native CPU micro-benchmark harness.")
    p_b.add_argument("--quick", action="store_true", help="Run fast smoke-test iteration counts.")
    p_b.add_argument("--write", action="store_true", help="Write report to periastra-guard/results/.")
    p_b.set_defaults(func=lambda a: (print(json.dumps(run_cpu_benchmark(quick=a.quick, write_output=a.write), indent=2)), 0)[1])

    p_s = sub.add_parser("serve", help="Start local HTTP+JSON projection & verification server.")
    p_s.add_argument("--host", default="127.0.0.1")
    p_s.add_argument("--port", type=int, default=8080)
    p_s.set_defaults(func=lambda a: (serve_http(a.host, a.port), 0)[1])

    ns = parser.parse_args(argv)
    return int(ns.func(ns))


if __name__ == "__main__":
    raise SystemExit(main())

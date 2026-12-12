"""CLI entrypoint for Periastra CoolOps v0.7.0."""

from __future__ import annotations

import argparse
import json
import sys

from .provenance import provenance_export
from .server import CoolOpsAPIServer
from .stress_suite import run_all_computational_gates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="periastra-coolops", description="Periastra CoolOps v0.7.0 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stage1-gate", help="Run consolidated computational Stage 1 & Stage 2 stress suite")
    sub.add_parser("provenance", help="Print hardware & physical constant provenance registry")
    p_srv = sub.add_parser("serve", help="Start hardened multi-threaded HTTP API server")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8091)
    p_srv.add_argument("--token", required=True, help="Bearer API token (>= 12 chars)")

    args = parser.parse_args(argv)
    if args.cmd == "stage1-gate":
        rep = run_all_computational_gates()
        print(json.dumps(rep, indent=2))
        return 0 if rep["all_computational_gates_passed"] else 1
    if args.cmd == "provenance":
        print(json.dumps({"version": "0.7.0", "physical_facility_validated": False, "constants": provenance_export()}, indent=2))
        return 0
    if args.cmd == "serve":
        srv = CoolOpsAPIServer((args.host, args.port), api_token=args.token)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            srv.server_close()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

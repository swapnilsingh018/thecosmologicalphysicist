"""Zero-dependency HTTP+JSON microservice for non-Python solvers (C++, OpenFOAM, ANSYS, MATLAB, Rust).

Endpoints:
  GET  /health       -> {"status": "ok", "version": "0.2.0"}
  POST /v1/project   -> Dykstra conservation + positivity projection + signed SHA-256 receipt
  POST /v1/verify    -> Cryptographic SHA-256 verification of any PhysicsCertificate JSON
"""
from __future__ import annotations

import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Tuple

from .certificate import PhysicsCertificate
from .projectors import DykstraAdmissibleProjector, OrthogonalConservationProjector


def handle_project_request(payload: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
    try:
        y_hat = [float(v) for v in payload["y_hat"]]
        if not y_hat:
            return 400, {"error": "y_hat must be a non-empty list of numbers."}
        if not all(math.isfinite(v) for v in y_hat):
            cert = PhysicsCertificate(
                regime=str(payload.get("regime", "http_api")),
                status="ESCALATE_TO_SOLVER",
                inputs={"n_cells": len(y_hat), "reason": "non_finite_y_hat"},
                conservation_residuals={"pre_projection_abs": 1e9, "post_projection_abs": 1e9},
                ood_metrics={"escalated": True, "dominant_channel": "non_finite_input"},
            ).seal()
            return 200, {"status": "ESCALATE_TO_SOLVER", "y_star": None, "certificate": cert.to_dict()}

        target_mean = float(payload["target_mean"])
        y_min = float(payload["y_min"]) if payload.get("y_min") is not None else -math.inf
        y_max = float(payload["y_max"]) if payload.get("y_max") is not None else math.inf
        n = len(y_hat)
        lin = OrthogonalConservationProjector([[1.0 / n] * n], [target_mean])
        proj = DykstraAdmissibleProjector(lin, y_min=y_min, y_max=y_max, max_iter=200)
        y_star = proj(y_hat, b=[target_mean])

        pre_res = abs(sum(y_hat) / n - target_mean)
        post_res = abs(sum(y_star) / n - target_mean)
        r_pre = math.sqrt(sum((y_star[i] - y_hat[i]) ** 2 for i in range(n)) / n)
        cert = PhysicsCertificate(
            regime=str(payload.get("regime", "http_api")),
            status="CERTIFIED",
            inputs={"n_cells": n, "target_mean": target_mean, "y_min": None if math.isinf(y_min) else y_min},
            conservation_residuals={
                "pre_projection_abs": round(pre_res, 10),
                "post_projection_abs": float(f"{post_res:.3e}"),
                "pre_projection_l2_shift": round(r_pre, 10),
            },
            ood_metrics={"escalated": False, "dominant_channel": "none"},
        ).seal()
        return 200, {"status": "CERTIFIED", "y_star": y_star, "certificate": cert.to_dict()}
    except (KeyError, TypeError, ValueError) as exc:
        return 400, {"error": str(exc)}


def handle_verify_request(payload: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
    try:
        cert = PhysicsCertificate.from_json(json.dumps(payload))
        ok = cert.verify()
        return 200, {"valid": ok, "sha256": cert.sha256, "status": cert.status, "regime": cert.regime}
    except Exception as exc:
        return 400, {"valid": False, "error": str(exc)}


def make_handler():
    class _Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, obj: Dict[str, Any]) -> None:
            raw = json.dumps(obj, separators=(",", ":")).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send(200, {"status": "ok", "service": "periastra-guard", "version": "0.2.0"})
            else:
                self._send(404, {"error": "Not found"})

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            try:
                data = json.loads(body)
            except json.JSONDecodeError as exc:
                self._send(400, {"error": f"Invalid JSON: {exc}"})
                return
            if self.path == "/v1/project":
                code, resp = handle_project_request(data)
                self._send(code, resp)
            elif self.path == "/v1/verify":
                code, resp = handle_verify_request(data)
                self._send(code, resp)
            else:
                self._send(404, {"error": "Not found"})

        def log_message(self, format: str, *args: Any) -> None:
            return

    return _Handler


def serve_http(host: str = "127.0.0.1", port: int = 8080) -> None:
    srv = HTTPServer((host, port), make_handler())
    print(f"Periastra Guard HTTP API listening on http://{host}:{port} (GET /health, POST /v1/project, POST /v1/verify)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()

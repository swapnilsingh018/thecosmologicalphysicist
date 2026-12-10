"""Cryptographically hashed, deterministic Physics Certificate (JSON + SHA-256)."""
from __future__ import annotations

import datetime
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PhysicsCertificate:
    """Tamper-evident audit receipt emitted by Periastra PhysicsFirewall."""

    regime: str
    status: str  # "CERTIFIED", "ESCALATE_TO_SOLVER", or "FALLBACK_SOLVER_EXECUTED"
    inputs: dict[str, Any]
    conservation_residuals: dict[str, float]
    ood_metrics: dict[str, Any]
    wall_margin: dict[str, Any] | None = None
    timestamp_utc: str = field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    )
    schema_version: str = "periastra.cert.v1"
    sha256: str = ""

    def payload_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "timestamp_utc": self.timestamp_utc,
            "regime": self.regime,
            "status": self.status,
            "inputs": self.inputs,
            "conservation_residuals": self.conservation_residuals,
            "ood_metrics": self.ood_metrics,
            "wall_margin": self.wall_margin,
        }

    def canonical_bytes(self) -> bytes:
        return json.dumps(self.payload_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")

    def seal(self) -> "PhysicsCertificate":
        self.sha256 = hashlib.sha256(self.canonical_bytes()).hexdigest()
        return self

    def verify(self) -> bool:
        if not self.sha256:
            return False
        return hashlib.sha256(self.canonical_bytes()).hexdigest() == self.sha256

    def to_dict(self) -> dict[str, Any]:
        if not self.sha256:
            self.seal()
        out = self.payload_dict()
        out["sha256"] = self.sha256
        return out

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)

    @classmethod
    def from_json(cls, raw: str) -> "PhysicsCertificate":
        data = json.loads(raw)
        return cls(
            regime=data["regime"],
            status=data["status"],
            inputs=data["inputs"],
            conservation_residuals=data["conservation_residuals"],
            ood_metrics=data["ood_metrics"],
            wall_margin=data.get("wall_margin"),
            timestamp_utc=data["timestamp_utc"],
            schema_version=data.get("schema_version", "periastra.cert.v1"),
            sha256=data.get("sha256", ""),
        )

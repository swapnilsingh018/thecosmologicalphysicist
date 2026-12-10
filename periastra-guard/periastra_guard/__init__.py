"""Periastra Guard — Conservation-Law Runtime Firewall & Verifiable Physics Harness."""
from .certificate import PhysicsCertificate
from .firewall import FirewallResult, PhysicsFirewall
from .gates import GateDecision, SaddleNodeWallMonitor, SplitConformalOODGate, WallMarginReport
from .projectors import (
    DykstraAdmissibleProjector,
    MACCurl2D,
    NonlinearEnthalpyProjector,
    OrthogonalConservationProjector,
    YeeCurl3D,
    discrete_div_mac_2d,
    discrete_div_yee_3d,
)

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "MACCurl2D",
    "YeeCurl3D",
    "discrete_div_mac_2d",
    "discrete_div_yee_3d",
    "OrthogonalConservationProjector",
    "NonlinearEnthalpyProjector",
    "DykstraAdmissibleProjector",
    "SplitConformalOODGate",
    "GateDecision",
    "SaddleNodeWallMonitor",
    "WallMarginReport",
    "PhysicsCertificate",
    "PhysicsFirewall",
    "FirewallResult",
]

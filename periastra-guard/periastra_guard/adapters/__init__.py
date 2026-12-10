"""Optional high-performance adapters (PyTorch GPU/CPU & NumPy BLAS/LAPACK).

Core `periastra_guard` has zero mandatory third-party dependencies. Import from
`periastra_guard.adapters` when integrating with PyTorch or NumPy pipelines.
"""
from .numpy_ops import NumpyDykstraProjector, NumpyMACCurl2D, NumpyOrthogonalProjector, NumpyYeeCurl3D
from .torch_layers import (
    TorchDykstraAdmissibleLayer,
    TorchMACCurl2DLayer,
    TorchOrthogonalConservationLayer,
    TorchYeeCurl3DLayer,
)

__all__ = [
    "NumpyOrthogonalProjector",
    "NumpyDykstraProjector",
    "NumpyMACCurl2D",
    "NumpyYeeCurl3D",
    "TorchOrthogonalConservationLayer",
    "TorchDykstraAdmissibleLayer",
    "TorchMACCurl2DLayer",
    "TorchYeeCurl3DLayer",
]

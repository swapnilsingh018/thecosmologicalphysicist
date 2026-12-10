# Periastra Guard (`periastra-guard` v0.2.0)

**Double-precision conservation-law projectors, distribution-free split-conformal escalation gates, saddle-node bifurcation monitors, CLI/HTTP runtime, and SHA-256 audit receipts for neural PDE surrogates and automated engineering solvers.**

- **Interactive Verification Workbench:** [https://www.swapnilsingh.co.in/lawbench.html](https://www.swapnilsingh.co.in/lawbench.html)
- **License:** Apache-2.0 (air-gapped on-premises deployment, zero external telemetry)
- **Core Dependencies:** Zero mandatory dependencies (pure Python `float64` stdlib core); optional `PyTorch` GPU/CPU differentiable `nn.Module` layers and vectorized `NumPy` BLAS/LAPACK adapters.

---

## Installation

```bash
# Editable local install (pure stdlib core + CLI + HTTP microservice)
pip install -e ./periastra-guard

# With differentiable PyTorch GPU/CPU projection layers
pip install -e "./periastra-guard[torch]"

# With vectorized NumPy BLAS/LAPACK projectors
pip install -e "./periastra-guard[numpy]"
```

---

## 1. Production CLI (`periastra-guard`)

```bash
# Project any predicted CSV/JSON field onto exact First-Law mean + positivity and emit a signed SHA-256 receipt
periastra-guard audit --input predictions.csv --target-mean 46.85 --y-min 30.0 --out guarded.csv --cert receipt.json

# Verify cryptographic integrity in CI/CD or ASME V&V audits (exit 0 = valid, exit 2 = tampered)
periastra-guard verify receipt.json

# Run canonical external PDE benchmarks (Taylor-Green Vortex, Lid-Driven Cavity, 1D Rollout, 3D ABC MHD)
periastra-guard pdebench

# Run native CPU hardware micro-benchmarks (P50/P95/P99 + tracemalloc peak KiB)
periastra-guard bench

# Start local HTTP+JSON microservice for C++, OpenFOAM, ANSYS, MATLAB, or Rust clients
periastra-guard serve --host 127.0.0.1 --port 8080
```

## 2. Differentiable PyTorch GPU/CPU Layers

```python
import torch
from periastra_guard.adapters import TorchDykstraAdmissibleLayer, TorchMACCurl2DLayer

# Exact float64 projection inside autograd (disables fp16/bf16 autocast internally)
proj = TorchDykstraAdmissibleLayer(A_flux, y_min=300.0).cuda()
y_star = proj(y_hat_gpu, b_enthalpy)

# Exact non-periodic 2D staggered MAC curl (div_h(u, v) == 0 to float64 precision)
curl2d = TorchMACCurl2DLayer(dx=0.0025, dy=0.0018).cuda()
u_face, v_face = curl2d(psi_vertex, wall_mask=solid_mask)
```

## 3. Local HTTP+JSON API (C++ / OpenFOAM / ANSYS / MATLAB)

```bash
curl -s -X POST http://127.0.0.1:8080/v1/project \
  -H "Content-Type: application/json" \
  -d '{"y_hat":[28.5,31.0,34.2,37.8],"target_mean":46.85,"y_min":30.0,"regime":"cold_plate"}'
```

## 4. Reproducible Verification Suite (23 Automated Tests)

```bash
PYTHONPATH=periastra-guard python3 -m unittest discover -s periastra-guard/tests -v
```

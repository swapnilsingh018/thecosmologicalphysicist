# Physics-Constrained SciML Reference Primitives

Self-contained PyTorch / NumPy reference implementations of the conservation laws, gauge-exact curl layers, and Mahalanobis out-of-distribution (OOD) trust gates documented on [swapnilsingh.co.in](https://www.swapnilsingh.co.in/).

## Modules
- `physics_operators.py`:
  1. `GaugeCurl2D`: Differentiable streamfunction-to-velocity / induced-current curl operator on collocated/staggered finite-volume grids with quadratic solid wall damping (`d_wall^2 * psi`) and machine-exact discrete divergence invariance.
  2. `EnthalpyConservingProjection`: Hard differentiable first-law projection enforcing global enthalpy closure (`Q_in == m_dot * c_p * (T_out - T_in)`) across surrogate thermal fields.
  3. `MahalanobisTrustGate`: Regularized inverse-covariance OOD detector calibrated to an empirical 95% in-distribution threshold (`tau_95`).
- `test_invariants.py`: Deterministic verification suite testing exact discrete divergence conservation, first-law enthalpy closure under perturbation, and OOD trust-gate escalation recall.

## Quick Verification
Run with standard library `unittest` (no extra test runner required) or `pytest`:

```bash
python3 -m unittest discover -s open-benchmarks -v
```

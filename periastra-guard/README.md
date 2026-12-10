# Periastra Guard (`periastra-guard`)

**Machine-exact conservation-law runtime firewall, distribution-free OOD escalation gate, and verifiable RLVR physics harness for Physical AI — built by Periastra Labs.**

Live interactive torture test & arena: **[swapnilsingh.co.in/lawbench.html](https://www.swapnilsingh.co.in/lawbench.html)**

---

## Why Periastra Guard?

Unconstrained neural PDEs and soft-penalty PINNs trade physical conservation against regression loss and hallucinate silently out-of-distribution (OOD). On verified liquid-cooled cold-plate benchmarks (`thermal-twin/data/surrogate_bundle.json`), a black-box MLP leaks **3.27% global enthalpy ID** and **7.58% OOD**, while even a conserved operator degrades from `1.34 °C` ID RMSE to `7.23 °C` OOD RMSE without fail-closed escalation.

`periastra-guard` eliminates all three failure modes at inference time with **zero mandatory dependencies** (pure `float64` stdlib core; automatic NumPy/PyTorch acceleration when installed):

1. **Non-Periodic MAC / Yee Discrete Curl (`MACCurl2D`, `YeeCurl3D`)** — enforces $\nabla_h \cdot \mathbf{u} \equiv 0$ and $\nabla_h \cdot \mathbf{B} \equiv 0$ to dimensionless IEEE-754 `float64` precision ($< 10^{-15}$) without periodic wrap-around.
2. **Weighted Orthogonal Conservation Projection (`OrthogonalConservationProjector`, `NonlinearEnthalpyProjector`)** — closed-form minimum-norm projection onto $A\mathbf{y}=\mathbf{b}$ (and nonlinear cryogenic Debye $h(T)=\int c_p(\tau)\,d\tau$) with a **Pythagorean error-reduction guarantee** $\|\mathbf{y}^\star - \mathbf{y}_{\text{true}}\|_W \le \|\hat{\mathbf{y}} - \mathbf{y}_{\text{true}}\|_W$.
3. **Joint Conservation + Second-Law Admissibility (`DykstraAdmissibleProjector`)** — Dykstra alternating projection onto $\{A\mathbf{y}=\mathbf{b}\} \cap \{\mathbf{y}_{\min} \le \mathbf{y} \le \mathbf{y}_{\max}\}$.
4. **3-Channel Split-Conformal OOD Escalation Gate (`SplitConformalOODGate`)** — fuses standardized shrinkage Mahalanobis distance $d_M$, ensemble epistemic spread $\sigma_{\text{ens}}$, and pre-projection distortion $r_{\text{pre}} = \|\mathbf{y}^\star - \hat{\mathbf{y}}\|_W$ with distribution-free finite-sample coverage $\mathbb{P}(\text{ID pass}) \ge 1 - \alpha$.
5. **Saddle-Node Stability-Wall Monitor (`SaddleNodeWallMonitor`)** — tracks inverse susceptibility $\chi^{-2}(\dot{Q}) \propto (\dot{Q}_c - \dot{Q})$ to warn before Arrhenius thermal runaway or moduli collapse.
6. **Tamper-Evident SHA-256 Physics Certificates (`PhysicsCertificate`)** — deterministic JSON audit receipt for every inference call.

---

## 3-Line Quickstart

```python
from periastra_guard import (
    PhysicsFirewall,
    OrthogonalConservationProjector,
    SplitConformalOODGate,
)

firewall = PhysicsFirewall(
    model=my_neural_surrogate,
    projector=OrthogonalConservationProjector(A, b),
    ood_gate=calibrated_gate,
    fallback_solver=compiled_fvm_solver,
)
field, cert = firewall.predict(query_inputs)
assert cert.verify()  # Cryptographic SHA-256 integrity check
```

## Run Verification & LawBench Tests

```bash
python3 -m unittest discover -s periastra-guard/tests -v
python3 -m periastra_guard.lawbench
```

## License

Apache-2.0 — Periastra Labs (Florence, Italy).

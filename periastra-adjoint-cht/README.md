# periastra-adjoint-cht

Pure-Python (zero external dependencies) 2D Darcy–Brinkman porous-medium flow and upwind conjugate heat transfer (CHT) solver with exact reverse-mode discrete adjoint sensitivities and volume-constrained topology optimisation for liquid-cooled cold plates.

Extracted from the browser float64 solver at [swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html](https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html).

## Equations

1. **Darcy–Brinkman pressure PDE:** $-\nabla \cdot (K(\gamma)\,\nabla p) = 0$ with RAMP fluid mobility interpolation $K(\gamma) = K_{\min} + \frac{(K_{\max} - K_{\min})\gamma}{1 + q_K(1-\gamma)}$, fixed inlet pressure $\Delta P$, fixed outlet pressure $0$, and adiabatic/impermeable top and bottom walls.
2. **Upwind conjugate thermal PDE:** $\rho c_p\,\nabla \cdot (\mathbf{u}\,\theta) - \nabla \cdot (k_{\mathrm{eff}}(\gamma)\,\nabla \theta) = q$ with RAMP solid–fluid thermal conductivity interpolation $k_{\mathrm{eff}}(\gamma)$.
3. **Helmholtz filter and smooth Heaviside projection:** $(I - R_{\mathrm{filt}}^2 \nabla^2)\tilde{\rho} = \rho$ (homogeneous Neumann boundaries) followed by $\gamma = \frac{\tanh(\beta\eta) + \tanh(\beta(\tilde{\rho} - \eta))}{\tanh(\beta\eta) + \tanh(\beta(1-\eta))}$.
4. **Reverse-mode discrete adjoint:** Solves $A_T^\top \lambda_T = \partial J/\partial \theta$, $A_p^\top \lambda_p = -(\partial R_T/\partial p)^\top \lambda_T$, and the self-adjoint filter chain $(I - R_{\mathrm{filt}}^2 \nabla^2)^\top (\mathrm{d}J/\mathrm{d}\rho) = H'_{\beta,\eta}(\tilde{\rho})\,\mathrm{d}J/\mathrm{d}\gamma$ to obtain total sensitivities $\mathrm{d}J/\mathrm{d}\rho$ for the $p$-norm objective $J = \left(\frac{1}{N}\sum \theta_i^p\right)^{1/p}$.

## Local installation

```bash
pip install -e ./periastra-adjoint-cht
```

## CLI usage

```bash
# Forward solve + conservation residuals
periastra-adjoint-cht solve --nx 10 --ny 10 --dp 20000 --q 1400 --preset hotspot

# Reverse-mode adjoint vs central finite-difference verification
periastra-adjoint-cht check-fd --nx 8 --ny 8 --tol 1e-5

# Volume-constrained topology optimisation
periastra-adjoint-cht optimize --nx 10 --ny 10 --iters 12 --vol-frac 0.55
```

## Tests

```bash
PYTHONPATH=periastra-adjoint-cht python -m unittest discover -s periastra-adjoint-cht/tests -v
```

## Scope and limits

Solves a 2D steady single-phase Darcy–Brinkman porous-medium model with constant fluid properties and uniform channel height. Excludes 3D out-of-plane conduction, turbulence, boiling, and manufacturing overhang constraints.

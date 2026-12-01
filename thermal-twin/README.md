# Conservation-Exact Thermal Digital Twin & Bayesian Diagnostics

Reproducible simulation, Scientific ML, and Bayesian inverse calibration suite for a **Split-Flow Manifold Microchannel Cold Plate** cooling a multi-die AI accelerator + HBM package (GB200-class thermal density).

## Architecture
1. **`solver/cht_solver.cpp`** — Compiled C++17 coupled 2.5D Conjugate Heat Transfer solver:
   - 2D copper spreader conduction (Finite Volume, Red-Black SOR)
   - Parallel-channel hydraulic network with pressure-balanced flow redistribution
   - Developing laminar/turbulent Nusselt & Darcy–Weisbach correlations + fin efficiency
   - Conservative upwind fluid enthalpy advection (discrete energy balance `< 1e-8`)
   - Fault modes: localized TIM delamination (`tim_fault`), microchannel particulate fouling (`foul_fault`), and manifold split maldistribution (`split_maldist`)
2. **`openfoam/`** — 3D multi-region OpenFOAM (`chtMultiRegionSimpleFoam`) unit-cell reference case.
3. **`scripts/verify_solver.py`** — Mesh-refinement study (`36x36` to `288x288`), GCI, and energy-balance checks.
4. **`scripts/train_surrogate.py`** — Latin Hypercube DoE (`720` train + `150` ID + `140` OOD), trains a **5-member Conservation-Exact Residual Ensemble** vs. a **Black-Box MLP**, calibrates the **OOD Trust Gate**, and exports compact browser weights (`data/surrogate_bundle.json`).
5. **`scripts/bayesian_inverse.py`** — Runs `emcee` MCMC fault diagnostics from 6 noisy embedded sensors + `dp_kpa` and validates empirical coverage via 60 synthetic fault injections.

## Reproduction
```sh
g++-16 -O3 -std=c++17 solver/cht_solver.cpp -o solver/cht_solver
python3 scripts/verify_solver.py
python3 scripts/train_surrogate.py
python3 scripts/bayesian_inverse.py
```

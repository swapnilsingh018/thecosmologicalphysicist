# GPU-Portable Differentiable 3D Electro-Thermal-Fluidic & Memory-Storage Co-Design (`gpu-datacenter`)

Public PyTorch differentiable Finite-Volume solver coupling variable-permeability Brinkman–Darcy cold-plate flow, 3-tier nonlinear electro-thermal conduction (CMOS leakage + JEDEC DRAM thermal refresh), Through-Silicon Via (`φ_TSV`) routing, and Arrhenius storage-retention lifetime (`E_a = 1.05 eV`).

## Quickstart & Reproducibility

```bash
# Run analytical Darcy validation, conservation (< 1e-10), and IFT adjoint vs central FD checks:
python3 -m unittest discover -s gpu-datacenter -v

# Run all 4 benchmark suites (Verification/GCI, 3-Way Co-Design, 8-Hi..32-Hi Scaling, DC-NO + OOD Gate):
python3 gpu-datacenter/run_benchmarks.py
```

## Key Architecture Highlights
- **Implicit O(1)-Memory Adjoints**: Custom `torch.autograd.Function` wrappers for variable-permeability conjugate-gradient pressure solves (`_ImplicitDarcyCG`) and Picard-damped coupled 3-tier thermal transport (`_ImplicitThermal` + matrix-free BiCGSTAB Jacobian-transpose solves), verified against central finite differences to `4.35e-6` (`eps`) and `5.39e-6` (`phi_tsv`).
- **2-Level Geometric Multigrid Warm-Start**: Sub-0.5% Roache Fine-Grid GCI (`0.41%` memory peak, `0.35%` pump power) across `32×32 → 64×64 → 128×128`.
- **Physics-Constrained Spectral Neural Operator (`PhysicsConstrainedDCNO`)**: Predicts 3D temperature residuals atop an analytical bulk-enthalpy baseline with hard first-law outlet closure (`< 1e-5%` enthalpy error vs `64.2%` baseline CNN).

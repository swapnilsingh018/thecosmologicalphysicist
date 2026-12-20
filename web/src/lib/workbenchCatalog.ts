export type SolverDomain = 'thermal' | 'cfd' | 'sciml' | 'astro' | 'quantum-mhd';

export interface SolverCatalogEntry {
  slug: string;
  title: string;
  domain: SolverDomain;
  domainLabel: string;
  equation: string;
  summary: string;
  nativeKernel?: 'coldplate-cht' | 'kerr-shadow' | 'hbm4-bifurcation' | 'shock-tube-sod' | 'cosmo-flrw' | 'rlvr-5gate';
  flagship?: boolean;
  href?: string;
}

/**
 * Canonical 44-Solver Registry (40 Workbench Solvers + 4 Flagship Studios).
 * Single source of truth used across Home, Lab, Workbench, and Command Palette.
 */
export const FLAGSHIP_SOLVERS: SolverCatalogEntry[] = [
  {
    slug: 'studio',
    title: 'Periastra Studio — Live 3D Multiphysics & CAD IDE',
    domain: 'thermal',
    domainLabel: 'Flagship 3D Studio',
    equation: '∇·(k∇T) + q‴ = ρc_p(u·∇T)',
    summary: 'Interactive 3D WebGL geometry, cold-plate manifolds, and real-time thermal telemetry.',
    flagship: true,
    href: '/studio',
  },
  {
    slug: 'coolops',
    title: 'Periastra CoolOps — Liquid-Cooling Digital Twin & STEP CAD',
    domain: 'thermal',
    domainLabel: 'Flagship AI-DC Twin',
    equation: 'Q = ṁ·c_p·ΔT · 0.02% First-Law Closure',
    summary: 'MGX V1.2 VR_NVL144 liquid-cooling simulator across 259 facilities with Modbus/Redfish SIL.',
    flagship: true,
    href: '/coolops',
  },
  {
    slug: 'lawbench',
    title: 'Periastra Guard & LawBench — Conservation Projector Suite',
    domain: 'sciml',
    domainLabel: 'Flagship SciML Guard',
    equation: '‖∇·u_proj‖∞ ≤ 5.55×10⁻¹⁷ (MAC Curl)',
    summary: 'Double-precision conservation projectors and split-conformal escalation gates across 646 FVM cases.',
    flagship: true,
    href: '/lawbench',
  },
  {
    slug: 'quantum-lab',
    title: 'Quantum Worlds Lab — Wave Mechanics to Spacetime',
    domain: 'quantum-mhd',
    domainLabel: 'Flagship Quantum Lab',
    equation: 'iℏ ∂ψ/∂t = [−(ℏ²/2m)∇² + V(x)]ψ',
    summary: 'Crank-Nicolson wavepackets, 1-loop RG flow, Kruskal horizons, and Page island thermodynamics.',
    flagship: true,
    href: '/quantum-lab',
  },
];

export const WORKBENCH_SOLVERS: SolverCatalogEntry[] = [
  { slug: 'adjoint-coldplate-topo', title: 'Adjoint topology optimisation of a cold plate', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'dJ/dγ = ∂J/∂γ − λᵀ(∂R/∂γ)', summary: 'Filtered Darcy-Brinkman adjoint sensitivities vs central finite differences (< 1e-8).' },
  { slug: 'bms-auditor', title: 'BMS liquid-cooling conservation and fouling diagnostics', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: '|Q_elec − ṁc_pΔT| / Q_elec', summary: 'First-law telemetry balance auditor and fouling drift detector for data-center CDUs.' },
  { slug: 'buffer-tank-sizer', title: 'Cooling-loop surge tank and buffer sizer', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'V_buf = Q·t_ride / (ρ·c_p·ΔT_allow)', summary: 'ASME cylindrical buffer sizing for pump-failover thermal ride-through.' },
  { slug: 'cdu-hx-ntu', title: 'Brazed-plate CDU heat exchanger ε-NTU solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'ε = [1 − exp(−NTU(1−C_r))] / [1 − C_r exp(−NTU(1−C_r))]', summary: 'Counterflow plate heat exchanger effectiveness, LMTD, and approach temperature.' },
  { slug: 'cfd-gci', title: 'Roache 3-grid CFD GCI calculator', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'GCI_21 = F_s·|ε_21| / (r_21^p − 1)', summary: 'Richardson extrapolation, observed order of accuracy, and ASME V&V 20 grid convergence.' },
  { slug: 'coldplate-designer', title: 'Microchannel cold-plate designer and 2D CAD', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'R_th = R_cond + R_conv + R_caloric', summary: 'Tuckerman-Pease microchannel thermal resistance, pressure drop, and fin efficiency.', nativeKernel: 'coldplate-cht' },
  { slug: 'coldplate-pareto', title: 'Cold-plate thermal-hydraulic Pareto optimiser', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'min [R_th(w,h,Q), P_pump(w,h,Q)]', summary: 'Multi-objective 288-point sweep extracting non-dominated cold-plate knee designs.' },
  { slug: 'conformal-calibrator', title: 'Split-conformal uncertainty and OOD calibrator', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'P(Y ∈ C_α(X)) ≥ 1 − α', summary: 'Distribution-free finite-sample coverage bounds with Kolmogorov-Smirnov OOD gating.' },
  { slug: 'cosmo-tensions', title: 'Cosmological tensions and FLRW distance explorer', domain: 'astro', domainLabel: 'Astro & Cosmology', equation: 'H²(z) = H_0²[Ω_m(1+z)³ + Ω_r(1+z)⁴ + Ω_Λ]', summary: 'Flat/curved ΛCDM & w0waCDM luminosity distances, sound horizon r_d, and H_0 tension.', nativeKernel: 'cosmo-flrw' },
  { slug: 'dlc-sizer', title: 'AI data-center liquid-cooling N+1 sizer', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'ṁ_tot = Q_IT / (c_p·ΔT_rack)', summary: 'GB200/NVL72 rack CDU sizing, N+1 redundancy, flow rate, and pPUE estimator.' },
  { slug: 'ev-4c-runaway', title: 'EV 21700 4C fast-charge thermal simulator', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'm·c_p·dT/dt = I²R_int + Q_SEI(T) − hA(T−T_∞)', summary: 'RK4 coupled Arrhenius SEI decomposition and 4C fast-charge thermal margin.' },
  { slug: 'fem-euler-bernoulli', title: '1D Hermite FEM Euler-Bernoulli beam solver', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'EI·d⁴w/dx⁴ = q(x)', summary: 'C¹ cubic Hermite finite-element stiffness assembly, deflection, and bending moment.' },
  { slug: 'fvm-upwind-peclet', title: '1D convection-diffusion FVM Peclet and TVD lab', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'Pe = u·Δx / Γ', summary: 'Compare upwind, central, QUICK, and van Leer TVD limiters across cell Peclet regimes.' },
  { slug: 'hartmann-mhd', title: '1D Hartmann MHD liquid-metal duct flow', domain: 'quantum-mhd', domainLabel: 'Quantum & MHD', equation: 'Ha = B·a·√(σ/μ)', summary: 'Exact Shercliff/Hartmann velocity profile and Lorentz pressure drop for fusion PbLi blankets.' },
  { slug: 'hbm4-bifurcation-lab', title: 'HBM4 saddle-node thermal bifurcation solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'Q_gen(T) = Q_0 + α·exp((T−T_0)/T_s) = (T−T_c)/R_th', summary: 'Critical fold-bifurcation margin for 16-Hi to 32-Hi HBM4 electro-thermal runaway.', nativeKernel: 'hbm4-bifurcation' },
  { slug: 'hbm4-thermal', title: 'HBM4 coupled electro-thermal runaway solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'P_leak(T) ∝ exp(−E_a / k_B T)', summary: 'Self-consistent CMOS leakage, JEDEC refresh doubling, and stacked-die thermal network.' },
  { slug: 'heat-equation-cn', title: 'Heat diffusion Crank-Nicolson and 2D ADI', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: '∂T/∂t = α∇²T', summary: 'Unconditionally stable O(Δt², Δx²) implicit tridiagonal diffusion solver.' },
  { slug: 'hmc-leapfrog', title: 'Hamiltonian Monte Carlo leapfrog sampler', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'H(q,p) = U(q) + ½pᵀM⁻¹p', summary: 'Symplectic volume-preserving Störmer-Verlet HMC sampling with energy conservation checks.' },
  { slug: 'hts-quench', title: '20 T REBCO HTS magnet quench simulator', domain: 'quantum-mhd', domainLabel: 'Quantum & MHD', equation: 'ρc_p∂T/∂t = ∂(k∂T/∂x)/∂x + J²ρ_n(T,B)', summary: 'Normal-zone propagation velocity and hot-spot temperature for compact fusion REBCO coils.' },
  { slug: 'kepler-symplectic', title: 'Kepler symplectic and 1PN orbit propagator', domain: 'astro', domainLabel: 'Astro & Cosmology', equation: 'r̈ = −(GM/r³)r + a_1PN(r,v)', summary: 'Yoshida 4th-order symplectic integrator showing Mercury/S2 relativistic perihelion precession.' },
  { slug: 'kerr-shadow-raytracer', title: 'Kerr black hole shadow raytracer', domain: 'astro', domainLabel: 'Astro & Cosmology', equation: 'ds² = −(1−2Mr/Σ)dt² − (4Mar sin²θ/Σ)dtdφ + …', summary: 'Exact Bardeen photon ring, spin-dependent D-shaped shadow, and Novikov-Thorne disk redshift.', nativeKernel: 'kerr-shadow' },
  { slug: 'lbm-poiseuille-d2q9', title: 'D2Q9 BGK/TRT Poiseuille and slip flow lab', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'f_i(x+c_i,t+1) = f_i − (f_i − f_i^eq)/τ', summary: 'Lattice Boltzmann microchannel velocity profile with Knudsen slip validation.' },
  { slug: 'mcmc-diagnostics', title: 'Bayesian MCMC split-Rhat and ESS diagnostics', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'R̂ = √(Var̂⁺/W) · ESS_bulk', summary: 'Vehtari rank-normalized split-Rhat and autocorrelation effective sample size auditor.' },
  { slug: 'natural-convection-ra', title: 'Natural convection cavity and fin-array solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'Ra = gβΔTL³ / (να)', summary: 'Churchill-Chu vertical plate and Elenbaas parallel-fin heat transfer correlations.' },
  { slug: 'navier-stokes-cavity', title: '2D lid-driven cavity Navier-Stokes solver', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: '∂u/∂t + (u·∇)u = −∇p + ν∇²u, ∇·u = 0', summary: 'MAC projection Navier-Stokes verified against Ghia (1982) Re=100/400 benchmarks.' },
  { slug: 'neural-pde-ood', title: 'Neural PDE OOD and FVM projection', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'u_proj = Π_FVM(u_NN), ∇·u_proj = 0', summary: 'Compare unconstrained neural PDE rollouts vs hard discrete FVM conservation projection.' },
  { slug: 'openfoam-generator', title: 'OpenFOAM chtMultiRegionFoam ZIP case generator', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'fvSchemes · fvSolution · blockMeshDict', summary: 'Generates production-ready multi-region CHT OpenFOAM cases directly in the browser.' },
  { slug: 'openfoam-log', title: 'OpenFOAM residual and convergence log analyzer', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: 'r_k = ‖b − Ax_k‖ / ‖b‖', summary: 'Parse solver logs offline to detect stall, oscillation, and continuity error divergence.' },
  { slug: 'pbh-sigw', title: 'Scalar-induced gravitational waves and PBHs', domain: 'astro', domainLabel: 'Astro & Cosmology', equation: 'Ω_GW(f) ∝ ∫∫ I²(u,v) P_ζ(ku) P_ζ(kv)', summary: 'PTA-band Ω_GW(f) spectrum and primordial black hole abundance with non-Gaussianity f_NL.' },
  { slug: 'pinn-checker', title: 'Neural PDE conservation and divergence inspector', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'R_1st = |∫(q_in − q_out)dA|', summary: 'Audit soft-PINN vs hard-projected surrogate fields for mass/energy conservation leaks.' },
  { slug: 'pipe-network-dp', title: 'Liquid-cooling manifold hydraulic balancing solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: '∑ ΔP_loop = 0 · ∑ Q_node = 0', summary: 'Hardy-Cross / Newton-Raphson parallel rack manifold distribution and maldistribution check.' },
  { slug: 'psychrometric-chart', title: 'ASHRAE psychrometric and free-cooling chart', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'h = c_pa·T + W·(h_fg0 + c_pv·T)', summary: 'ASHRAE TC 9.9 A1–W4 envelopes, wet-bulb economizer hours, and dew-point condensation margin.' },
  { slug: 'pue-water-tco', title: 'Data-center PUE, WUE, and TCO comparator', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'PUE = P_facility / P_IT', summary: 'Compare air cooling, warm-water DLC, and immersion across 10-year energy and water TCO.' },
  { slug: 'pump-curve-vfd', title: 'Centrifugal CDU pump curve and NPSH solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'H(Q) = H_0(N/N_0)² − kQ²', summary: 'VFD affinity laws, system curve operating point, cavitation NPSH_a vs NPSH_r margin.' },
  { slug: 'rlvr-auditor', title: 'RLVR reward-hacking test bench', domain: 'sciml', domainLabel: 'SciML & UQ', equation: 'R(y) = ∏_k 𝟙[Gate_k(y) ≤ ε_k]', summary: '5-gate Physical IPT verifier exposing reward hacks that fool naive point-check graders.', nativeKernel: 'rlvr-5gate' },
  { slug: 'schrodinger-splitstep', title: 'Schrödinger split-step and Wigner lab', domain: 'quantum-mhd', domainLabel: 'Quantum & MHD', equation: 'ψ(t+Δt) = e^{−iVΔt/2ℏ} ℱ⁻¹[e^{−iℏk²Δt/2m} ℱ[e^{−iVΔt/2ℏ}ψ]]', summary: 'Unitary Fourier split-step tunneling dynamics with phase-space Wigner quasiprobability.' },
  { slug: 'shock-tube-sod', title: 'Sod shock tube and Riemann solver', domain: 'cfd', domainLabel: 'CFD & Mechanics', equation: '∂U/∂t + ∂F(U)/∂x = 0 (Euler 1D)', summary: 'Exact Toro (2009) Riemann star-state solution vs MUSCL-Hancock HLLC conservation.', nativeKernel: 'shock-tube-sod' },
  { slug: 'stefan-phase-change', title: '1D Neumann-Stefan phase-change PCM solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 's(t) = 2λ√(α_l·t) · Ste = c_pΔT/L', summary: 'Enthalpy FVM melting front vs exact Neumann similarity solution for thermal buffers.' },
  { slug: 'thermal-tim-stackup', title: 'GPU thermal stack-up and Laplace spreading solver', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'R_j-c = R_1D + R_spread(ε, Bi)', summary: '2D analytical spreading resistance and TIM1/TIM2 bond-line junction temperature budget.' },
  { slug: 'two-phase-chf', title: 'Two-phase microchannel flow boiling and CHF', domain: 'thermal', domainLabel: 'Thermal & CHT', equation: 'q″_CHF (Katto-Ohno) · h_tp (Chen)', summary: 'Subcooled/saturated flow boiling pressure drop, Chen superheat, and dryout CHF margin.' },
];

export const ALL_SOLVERS: SolverCatalogEntry[] = [...FLAGSHIP_SOLVERS, ...WORKBENCH_SOLVERS];
export const TOTAL_SOLVER_COUNT = ALL_SOLVERS.length; // 44 canonical solvers

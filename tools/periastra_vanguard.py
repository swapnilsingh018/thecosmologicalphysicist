#!/usr/bin/env python3
"""
Periastra Pillar 00 Sub-Pillar — Vanguard: Daily Frontier Technologies & Engineering Intelligence.

Automated daily evening briefing (19:00 CET) delivered inside Pillar 00 (00 · Ephemeris)
and synced into `ops/vanguard_daily.json` + `ops/digests/vanguard_evening_report.md`.

Capabilities (100% free public APIs + local periastra_llm failover, zero paid dependencies):
  1. Live Frontier Tech News Radar:
     - Queries arXiv Atom API (`quant-ph`, `cs.CR`, `physics.app-ph`, `physics.comp-ph`, `cs.AR`,
       `physics.plasm-ph`, `physics.flu-dyn`) for newest breakthroughs across 7 frontier tracks.
     - Queries Hacker News Algolia API with strict frontier-engineering relevance filters
       (zero crypto-coin hype, zero consumer gossip).
  2. Deep Basics -> Architecture -> Advanced Daily Monograph:
     - Compiles a dense, mathematically grounded briefing with quantitative figures of merit,
       governing scaling laws, core mental models, stack mechanics, SOTA bottlenecks, open
       2026–2028 research problems, and actionable engineering leverage.
     - Uses `periastra_llm` when keys are configured to weave in today's live arXiv/HN papers,
       with a publication-grade deterministic monograph fallback.
  3. Persists structured JSON (`ops/vanguard_daily.json`) for live rendering inside Pillar 00
     on `os.html` + clean Markdown (`ops/digests/vanguard_evening_report.md`) for Telegram delivery.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

USER_AGENT = "PeriastraVanguard/2.0 (+https://www.swapnilsingh.co.in)"

FRONTIER_DOMAINS: list[dict[str, Any]] = [
    {
        "id": "pqc",
        "short": "Post-Quantum Crypto",
        "domain": "Post-Quantum Cryptography (ML-KEM, Lattice & Hash Security)",
        "arxiv_query": "cat:cs.CR AND (post-quantum OR ML-KEM OR ML-DSA OR lattice cryptography OR Kyber OR Dilithium)",
        "hn_query": "post-quantum cryptography ML-KEM NIST",
        "equation": "b = A·s + e (mod q)  over  R_q = ℤ_q[X]/(X^256 + 1),  q = 3329",
        "metrics": [
            {"label": "ML-KEM-768 Ciphertext", "value": "1,088 B"},
            {"label": "NTT Complexity", "value": "O(n log n)"},
            {"label": "NIST Standards", "value": "FIPS 203–205"},
        ],
        "players": "NIST · Cloudflare · ETH Zurich · PQShield · Google BoringSSL",
        "basics": (
            "Public-key cryptography protects virtually every TLS handshake, software signature, and financial wire "
            "using trapdoor problems—integer factorization (RSA) and elliptic-curve discrete logarithms (ECC). "
            "On a fault-tolerant quantum computer, Shor’s algorithm exploits quantum Fourier period-finding to solve "
            "both in polynomial time O((log N)^3), collapsing classical asymmetric security completely. "
            "Post-quantum cryptography (PQC) replaces those algebraic traps with geometric and combinatorial problems—"
            "primarily finding short vectors in high-dimensional noisy lattices and stateless hash trees—where neither "
            "classical sieving nor known quantum algorithms achieve an exponential speedup."
        ),
        "basics_takeaways": [
            "Symmetric primitives (AES-256, SHA-3) survive quantum attacks via Grover’s quadratic-only speedup; doubling key length restores safety.",
            "Threat horizon starts today: 'harvest-now, decrypt-later' adversaries record encrypted traffic now to break once fault-tolerant QCs arrive.",
            "Hybrid key exchange (X25519 + ML-KEM-768) guarantees security as long as at least one assumption holds.",
        ],
        "intermediate": (
            "NIST finalized three foundational standards: ML-KEM (FIPS 203, derived from CRYSTALS-Kyber) for key encapsulation, "
            "ML-DSA (FIPS 204, CRYSTALS-Dilithium) for lattice signatures, and SLH-DSA (FIPS 205, SPHINCS+) for conservative "
            "stateless hash-based signatures. ML-KEM and ML-DSA build on Module Learning With Errors (MLWE): given public matrix A "
            "and noisy linear product b = A·s + e (mod q) over cyclotomic ring R_q = ℤ_q[X]/(X^256 + 1), recovering small secret s "
            "reduces to worst-case Shortest Vector Problems (SVP). To avoid O(n^2) schoolbook polynomial multiplication, implementations "
            "transform polynomials into the frequency domain via Number Theoretic Transforms (NTT) in O(n log n) integer operations, "
            "achieving sub-millisecond keygen and encapsulation on commodity CPUs."
        ),
        "intermediate_stack": [
            "ML-KEM-768 (FIPS 203): 1,184 B public key, 1,088 B ciphertext, ~30–50 µs encapsulation on x86 AVX2.",
            "ML-DSA-65 (FIPS 204): Fiat-Shamir with aborts; 1,952 B public key and 3,309 B signature, rejection-sampled for zero secret leakage.",
            "SLH-DSA (FIPS 205): Zero lattice assumptions—pure hash-tree security ideal for long-lived firmware & root CA keys despite ~8–17 KB signatures.",
        ],
        "advanced": (
            "Deploying PQC at global internet scale exposes sharp systems and physical-security bottlenecks. First, ML-KEM-768 "
            "client hello shares (~1.2 KB) plus ML-DSA certificate chains push TLS 1.3 handshakes past single-packet TCP MTU (~1,460 B), "
            "triggering middlebox drops and extra RTTs across legacy enterprise firewalls. Second, constant-time software is not enough: "
            "differential power and electromagnetic (EM) side-channels leak secret polynomial coefficients during NTT butterfly operations "
            "and rejection sampling unless protected by high-order Boolean/arithmetic masking—which inflates hardware area 3–6×. "
            "Third, verifying lattice concrete security parameters against advancing BKZ lattice-reduction sieving and quantum-assisted "
            "BKZ remains an active mathematical arms race."
        ),
        "open_problems": [
            "Low-overhead masked hardware accelerators for NTT and Keccak/SHAKE-256 resistant to higher-order EM/power side-channels.",
            "Compact post-quantum signatures (< 500 B) for DNSSEC, IoT, and certificate transparency logs (NIST additional signature round: Falcon/FN-DSA, SQIsign).",
            "Formal machine-checked proofs (Jasmin / Coq / Lean) verifying assembly-level constant-time PQC kernels against speculative execution.",
        ],
        "leverage": (
            "High-value intersection with computational physics & systems engineering: vectorized SIMD/GPU NTT kernels, "
            "side-channel signal analysis, and formal verification of PQC TLS/SSH deployments across scientific HPC clusters. "
            "Study action (25 min): implement a 256-point toy NTT mod 3329 in Python/NumPy and measure speedup vs. naive convolution."
        ),
    },
    {
        "id": "qec",
        "short": "Quantum QEC",
        "domain": "Fault-Tolerant Quantum Computing & qLDPC Error Correction",
        "arxiv_query": "cat:quant-ph AND (error correction OR qLDPC OR logical qubit OR neutral atom OR superconducting)",
        "hn_query": "quantum error correction logical qubit qLDPC",
        "equation": "ε_L ≈ C · (p / p_th)^((d + 1)/2)   ·   Overhead_surface ~ 2d² vs. qLDPC O(1)",
        "metrics": [
            {"label": "Surface Threshold", "value": "p_th ≈ 1%"},
            {"label": "Superconducting Cycle", "value": "~1.0 µs"},
            {"label": "qLDPC Qubit Savings", "value": "~10×"},
        ],
        "players": "Google Quantum AI · IBM · QuEra · Quantinuum · Riverlane · Alice & Bob",
        "basics": (
            "Physical qubits are extraordinarily fragile: stray microwave photons, two-level-system defects in superconducting "
            "substrates, and laser phase noise corrupt quantum amplitudes in microseconds to milliseconds (physical two-qubit gate "
            "error rates p ~ 10^-3 to 10^-2). Because the no-cloning theorem forbids copying an unknown quantum state, classical "
            "repetition fails. Quantum Error Correction (QEC) entangles one protected 'logical qubit' across many physical qubits "
            "and measures multi-qubit parity checks (stabilizers) that diagnose bit-flip (X) and phase-flip (Z) errors without ever "
            "measuring—or collapsing—the encoded logical state."
        ),
        "basics_takeaways": [
            "Below threshold (p < p_th), adding more physical qubits suppresses logical error exponentially with code distance d.",
            "Measuring a stabilizer reveals only the error syndrome (parity), never the underlying quantum superposition.",
            "Useful chemistry/materials algorithms demand logical error rates ~10^-10 to 10^-12—requiring active, continuous QEC.",
        ],
        "intermediate": (
            "The 2D surface code dominates early hardware because it needs only planar nearest-neighbor couplings and tolerates "
            "~1% physical errors. Its Achilles' heel is encoding rate: achieving distance d ≈ 21–27 (for 10^-12 logical error) "
            "consumes ~1,000 physical qubits per logical qubit. Quantum Low-Density Parity-Check (qLDPC) codes—notably IBM's "
            "bivariate bicycle codes (e.g., [[144, 12, 12]])—break the planar locality barrier using sparse long-range couplers "
            "or reconfigurable neutral-atom optical tweezers, encoding multiple logical qubits at ~10× lower physical overhead. "
            "Universal computation also requires non-Clifford T-gates, historically supplied by expensive 'magic-state distillation' "
            "factories, though newer magic-state cultivation schemes cut that footprint dramatically."
        ),
        "intermediate_stack": [
            "Hardware Modalities: Transmon superconducting (~1 µs cycle, planar), reconfigurable neutral atoms (all-to-all shuttling, ~ms cycle), trapped ions (99.9%+ gates).",
            "Decoders: Minimum-Weight Perfect Matching (MWPM) & Union-Find for surface codes; BP+OSD and localized-statistics decoders for qLDPC.",
            "Logical Gates: Lattice surgery for planar codes; transversal Clifford gates in neutral-atom arrays; magic-state cultivation for T-gates.",
        ],
        "advanced": (
            "Crossing from proof-of-principle below-threshold memory to utility-scale fault tolerance hits three brutal engineering "
            "walls. First, real-time syndrome decoding: superconducting processors emit megabits of syndrome data every ~1 µs; if "
            "the classical FPGA/ASIC decoder lags even slightly, an exponential 'backlog problem' stalls non-Clifford feed-forward "
            "gates. Second, logical operations on high-rate qLDPC codes are hard—targeting a single logical qubit packed inside a "
            "shared 12-qubit block without disturbing neighbors requires intricate gauge-fixing or ancillary surface-code patches. "
            "Third, dilution refrigerator thermal and coax budgets at the 10–20 mK mixing chamber cap passive wiring near ~10^3–10^4 "
            "qubits, forcing cryogenic CMOS control or photonic cryo-links."
        ),
        "open_problems": [
            "Sub-microsecond FPGA/ASIC qLDPC decoders achieving accuracy comparable to BP+OSD with deterministic worst-case latency.",
            "Low-overhead logical addressing and universal gate compilation on qLDPC memory blocks without blowing up space-time volume.",
            "Cryogenic microwave/optical I/O and heat-load management inside 10 mK dilution stages at >10,000 physical qubits.",
        ],
        "leverage": (
            "Direct bridge to your physics & numerical background: cryogenic thermal-load modeling inside dilution refrigerators, "
            "tensor-network maximum-likelihood QEC decoders, and Hamiltonian simulation benchmarks for strongly correlated matter. "
            "Study action (25 min): simulate a distance-3 repetition code with depolarizing noise p in Python and plot ε_L vs. p."
        ),
    },
    {
        "id": "photonics",
        "short": "Silicon Photonics",
        "domain": "Silicon Photonics, Co-Packaged Optics & AI Interconnects",
        "arxiv_query": "cat:physics.app-ph AND (silicon photonics OR co-packaged optics OR optical interconnect)",
        "hn_query": "silicon photonics co-packaged optics AI interconnect",
        "equation": "Δλ_res / ΔT ≈ (λ / n_g)·(dn/dT) ≈ 0.07–0.10 nm/K   ·   E_bit < 2–5 pJ/bit",
        "metrics": [
            {"label": "CPO Energy Target", "value": "< 2–5 pJ/bit"},
            {"label": "Copper Wall", "value": "> 224G/lane"},
            {"label": "MRM Thermal Drift", "value": "~0.08 nm/K"},
        ],
        "players": "TSMC COUPE · NVIDIA · Broadcom · Ayar Labs · Lightmatter · Celestial AI",
        "basics": (
            "Scaling frontier AI models across 100,000+ accelerators is no longer compute-bound—it is interconnect-bound. "
            "At 112–224 Gbps per electrical lane, copper PCB traces suffer severe skin-effect and dielectric attenuation, "
            "limiting passive reach to centimeters and forcing power-hungry retimers and pluggable optical transceivers at the "
            "rack edge (~15–20 pJ/bit). Silicon photonics routes modulated laser light directly through sub-micron silicon "
            "waveguides etched using standard CMOS lithography, eliminating resistive distance loss across meters to kilometers."
        ),
        "basics_takeaways": [
            "Photons experience negligible propagation loss (~0.1–1 dB/cm in SiN/Si waveguides) and zero capacitive RC charging per bit.",
            "Dense Wavelength-Division Multiplexing (DWDM) sends 8–32 independent laser colors down a single hairline optical fiber.",
            "Moving optics from the front panel onto the GPU package substrate cuts electrical trace length from ~30 cm to < 1 cm.",
        ],
        "intermediate": (
            "Co-Packaged Optics (CPO) integrates Photonic Integrated Circuits (PICs) with Electronic ICs (EICs) via 2.5D/3D "
            "hybrid bonding (e.g., TSMC COUPE) millimeters from switch or GPU dies. Because silicon has an indirect bandgap and "
            "cannot lase efficiently, external continuous-wave (CW) III-V laser modules (InP/GaAs) sit in serviceable front-panel "
            "cassettes feeding polarization-maintaining fibers into the package. Inside the PIC, ultra-compact micro-ring modulators "
            "(MRMs, ~5–10 µm radius) or Mach-Zehnder interferometers imprint electrical data onto optical carriers via the free-carrier "
            "plasma dispersion effect, while germanium photodiodes convert incoming light back to current at the receiver."
        ),
        "intermediate_stack": [
            "External Laser Source (ELSFP): Field-replaceable CW laser comb feeding 8–16 DWDM wavelengths into the sealed package.",
            "PIC + EIC 3D Stack: CMOS drivers vertically bonded to silicon waveguides, MRMs, multiplexers, and Ge photodetectors.",
            "Optical Circuit Switches (OCS): MEMS/liquid-crystal mirrors dynamically reconfiguring cluster topology without O-E-O conversion.",
        ],
        "advanced": (
            "The dominant real-world obstacle in CPO is coupled electro-thermal-optical physics. Silicon’s large thermo-optic "
            "coefficient (dn/dT ≈ 1.86 × 10^-4 K^-1) shifts a micro-ring modulator’s resonance by ~0.07–0.10 nm per Kelvin. "
            "Sitting millimeters away from a 1,200–2,000 W GPU die whose power swings violently during synchronous AllReduce "
            "collectives induces rapid thermal gradients that detune optical channels off-wavelength. Closed-loop micro-heaters "
            "stabilize rings only at significant static power cost. Equally hard are fiber-attach packaging yields (< 0.5 µm alignment "
            "tolerance across 64+ fibers), optical insertion loss budgets, and serviceability when a single laser channel degrades."
        ),
        "open_problems": [
            "Athermal photonic modulators (silicon nitride / thin-film lithium niobate / barium titanate) immune to 10–30 K die swings.",
            "Automated sub-micron passive optical fiber-array assembly compatible with high-volume 2.5D/3D reflow soldering.",
            "Co-designed cold-plate thermal isolation keeping PIC optical engines thermally decoupled from adjacent 2 kW compute dies.",
        ],
        "leverage": (
            "Directly amplifies your thermal/multiphysics moat: coupled electro-thermal-optical FEM/FVM modeling of CPO substrates "
            "sitting beside 2 kW liquid-cooled AI accelerators. "
            "Study action (25 min): calculate the resonance shift Δλ of a 1550 nm Si micro-ring (n_g = 4.2) under a 12 K GPU transient."
        ),
    },
    {
        "id": "fusion_hts",
        "short": "HTS Fusion",
        "domain": "High-Temperature Superconducting (HTS) Magnets & Compact Fusion",
        "arxiv_query": "cat:physics.plasm-ph AND (stellarator OR tokamak OR REBCO OR fusion OR MHD)",
        "hn_query": "fusion stellarator REBCO HTS magnet tokamak",
        "equation": "P_fus / V ∝ β² B⁴   ·   τ_E ∝ I_p^0.93 B^0.15 R^1.97 (IPB98y2)",
        "metrics": [
            {"label": "HTS Coil Field", "value": "12–20 T"},
            {"label": "Operating Temp", "value": "~20 K (REBCO)"},
            {"label": "Fusion Scaling", "value": "P/V ∝ B⁴"},
        ],
        "players": "Commonwealth Fusion · Proxima Fusion · Type One Energy · Tokamak Energy · ITER",
        "basics": (
            "Magnetic confinement fusion heats deuterium-tritium plasma above 100 million Kelvin (~10–15 keV) inside a toroidal "
            "magnetic bottle so nuclei overcome Coulomb repulsion and fuse into 3.5 MeV alpha particles plus 14.1 MeV neutrons. "
            "Because plasma pressure scales as β B² and fusion power density scales as the fourth power of magnetic field (B⁴), "
            "doubling the confining field slashes required reactor volume by roughly an order of magnitude—transforming multi-decade "
            "megaprojects into compact, modular pilot plants."
        ),
        "basics_takeaways": [
            "REBCO high-temperature superconductors break the ~11–13 T ceiling of classical Nb₃Sn low-temperature magnets.",
            "Tokamaks rely on large plasma current (high performance, disruption risk); stellarators twist fields with 3D coils (steady-state, disruption-free).",
            "Net electricity (Q_eng > 1) requires not just Q_plasma > 10, but continuous tritium breeding (TBR > 1.05) and surviving 14.1 MeV neutrons.",
        ],
        "intermediate": (
            "Rare-Earth Barium Copper Oxide (REBCO) coated conductor tapes carry extreme engineering current densities at 12–20 Tesla "
            "while operating near 20 K (liquid hydrogen / gaseous helium) instead of 4.2 K liquid helium—cutting cryogenic Carnot "
            "wall-plug power dramatically. On the plasma physics side, modern quasi-isodynamic (QI) and quasi-axisymmetric (QA) "
            "stellarators combine differentiable 3D MHD equilibrium solvers (DESC / SIMSOPT) with adjoint sensitivity gradients to "
            "discover coil geometries that simultaneously minimize neoclassical transport, turbulent losses, and coil curvature forces."
        ),
        "intermediate_stack": [
            "No-Insulation / Metal-Insulated REBCO Coils: Allow current to bypass local hot spots radially, boosting mechanical & quench resilience.",
            "Differentiable Stellarator Optimization: Adjoint MHD equilibria optimizing omnigenity, alpha-particle confinement, and coil tolerances.",
            "Tritium Breeding Blanket: Liquid lithium-lead (PbLi) or FLiBe molten salt absorbing 14.1 MeV neutrons via ⁶Li(n,α)T to close the fuel cycle.",
        ],
        "advanced": (
            "Three unforgiving multiphysics barriers stand between 20 T magnet demonstrations and gigawatt commercial fusion plants. "
            "First, HTS quench physics: unlike low-temperature superconductors where a normal zone races at ~10 m/s (making voltage "
            "detection easy), REBCO normal-zone propagation crawls at ~1–5 cm/s, concentrating gigajoules of stored magnetic energy "
            "into a millimeter hot spot that melts the coil before conventional sensors trip. Second, liquid-metal breeding blankets "
            "flowing across 10–15 T magnetic fields induce massive Lorentz drag (Hartmann number Ha ~ 10⁴), producing severe MHD "
            "pressure drops unless Flow Channel Inserts (FCIs) electrically insulate ducts. Third, 14.1 MeV neutron irradiation causes "
            "helium embrittlement and >50–100 dpa structural swelling in first-wall tungsten/RAFM steels."
        ),
        "open_problems": [
            "Fast, fiber-optic / acoustic quench detection and passive energy-dump architectures for 20 T non-insulated REBCO magnets.",
            "3D high-Hartmann liquid-metal MHD duct solvers with realistic SiC Flow Channel Insert cracking and thermal contact resistance.",
            "Divertor exhaust handling (>10–20 MW/m² steady heat flux) under detached-plasma radiative feedback control.",
        ],
        "leverage": (
            "Directly matches your HELIX-FCI Fusion MHD solver and multiphysics verification track—high-value advisory niche across "
            "well-funded EU/US fusion startups (Proxima, CFS, Type One). "
            "Study action (25 min): evaluate Hartmann pressure drop ΔP ∝ σ u B² L / Ha for PbLi in a 12 T insulated vs. conducting duct."
        ),
    },
    {
        "id": "cryo_hpc",
        "short": "3D Thermal HPC",
        "domain": "3D Chiplet Thermal Architecture, Two-Phase Cooling & Exascale HPC",
        "arxiv_query": "cat:physics.flu-dyn AND (microchannel OR two-phase cooling OR heat transfer OR adjoint topology)",
        "hn_query": "liquid cooling HBM4 chiplet thermal microchannel datacenter",
        "equation": "q'' = h_nb·(T_w − T_sat)^3  (Rohsenow)   ·   Q_latent = ṁ·h_fg  (h_fg ≈ 2.26 MJ/kg H₂O)",
        "metrics": [
            {"label": "Socket Power", "value": "1.2–2.4 kW"},
            {"label": "Hot-Spot Flux", "value": "150–350 W/cm²"},
            {"label": "Target ΔT_j", "value": "< 15 K"},
        ],
        "players": "NVIDIA · AMD · TSMC SoIC · JetCool · Corintis · Fabric8Labs · Vertiv",
        "basics": (
            "Modern AI accelerators pack over 1,000–2,400 W into a single package while 3D chiplet stacking and 16-Hi HBM4 memory "
            "concentrate localized hot-spot heat fluxes past 150–350 W/cm²—exceeding the heat flux of a rocket nozzle throat at "
            "silicon-safe temperatures (< 85–95 °C). Air cooling saturates near ~500 W/socket due to air’s low volumetric heat "
            "capacity (ρ c_p). Direct-to-chip single-phase cold plates extend reach via forced liquid convection, while two-phase "
            "flow boiling and embedded microfluidic channels absorb enormous latent heat of vaporization right above the active transistors."
        ),
        "basics_takeaways": [
            "Every 10 °C rise in junction temperature accelerates transistor leakage power exponentially and degrades interconnect electromigration life.",
            "Thermal Interface Material (TIM) and packaging layers—not the liquid coolant—often account for >50% of total junction-to-coolant resistance.",
            "Two-phase boiling delivers near-isothermal die temperatures across wide heat-flux gradients by pinning wall temperature near T_sat.",
        ],
        "intermediate": (
            "Designing next-generation cold plates is a tightly coupled Conjugate Heat Transfer (CHT) and fluid-mechanics problem. "
            "Single-phase micro-pin-fin arrays trade pressure drop (ΔP ∝ 1/D_h⁴) against Nusselt heat-transfer enhancement, pushing "
            "engineers toward 3D manifold microchannels and adjoint topology optimization—which sculpts organic branching flow paths "
            "that direct coldest fluid straight onto compute hotspots while keeping pump power low. Two-phase evaporators exploit "
            "latent heat of vaporization (h_fg) at lower mass flow rates, governed by nucleate boiling incipience, vapor quality x, "
            "and Critical Heat Flux (CHF)—the sudden dryout cliff where a vapor blanket insulates the die and causes instant thermal runaway."
        ),
        "intermediate_stack": [
            "TIM1 / TIM2 Stack: Indium solder / liquid-metal TIMs cutting interfacial resistance from ~15 mm²·K/W down toward < 2–4 mm²·K/W.",
            "Microfluidic Cold Plates: Copper skived fins, 3D-printed TPMS lattices, and silicon-etched in-die microfluidic manifolds.",
            "Rack CDU & Facility Loop: Warm-water cooling (35–45 °C supply) eliminating mechanical chillers and slashing datacenter PUE toward ~1.05.",
        ],
        "advanced": (
            "Three frontier bottlenecks dominate 2026–2028 thermal engineering. First, Ledinegg excursive flow instability in parallel "
            "two-phase microchannels: vapor expansion raises pressure drop locally, starving hot channels of liquid right when they "
            "need cooling most—requiring inlet flow restrictors and tapered expanding manifolds. Second, vertical Kapitza interfacial "
            "thermal resistance inside 3D-stacked logic-on-logic (SoIC) and 16–32-Hi HBM4 stacks traps heat inside middle silicon tiers "
            "where cold plates cannot reach directly. Third, datacenter operators need millisecond-fast thermal digital twins that "
            "predict transient junction spikes during bursty AI training steps without running 6-hour OpenFOAM simulations—demanding "
            "conservation-preserving neural PDE surrogates certified against out-of-distribution workloads."
        ),
        "open_problems": [
            "In-silicon backside microfluidic cooling integrated directly into thinned 3D-stacked chiplets without mechanical warpage.",
            "Dryout-proof two-phase micro-evaporators suppressing Ledinegg oscillation across 3:1 transient GPU power ramps.",
            "Physics-certified neural CHT surrogates guaranteeing discrete energy conservation and calibrated uncertainty on unseen die floorplans.",
        ],
        "leverage": (
            "Core pillar of your Periastra CoolOps & Cryo-TPMS CFD × PC-UFNO portfolio—directly monetizable across AI datacenter "
            "hardware, cold-plate startups, and hyperscale thermal teams. "
            "Study action (25 min): estimate required water vs. dielectric mass flow rate ṁ = Q / (c_p ΔT) vs. ṁ = Q / h_fg for a 2 kW GPU."
        ),
    },
    {
        "id": "sciml_verifiers",
        "short": "SciML & RLVR",
        "domain": "Neuro-Symbolic Scientific AI, RLVR & Physics-Certified Surrogates",
        "arxiv_query": "cat:physics.comp-ph AND (neural operator OR physics-informed OR differentiable solver OR PDE)",
        "hn_query": "neural operator PDE scientific AI reinforcement learning verifier",
        "equation": "∇·u_proj = 0  to  O(10⁻¹⁵)   ·   R(y) = ∏_k 𝟙[Verifier_k(y) ≤ ε_k]",
        "metrics": [
            {"label": "Projection Precision", "value": "~10⁻¹⁵ (fp64)"},
            {"label": "Surrogate Speedup", "value": "10²–10⁴×"},
            {"label": "Calibration", "value": "Split-Conformal"},
        ],
        "players": "DeepMind · PhysicsX · Neural Concept · Caltech (FNO) · Prime Intellect",
        "basics": (
            "Deep neural networks excel at interpolating smooth statistical patterns, yet unconstrained models routinely hallucinate "
            "physically impossible trajectories—creating mass out of nothing, violating energy conservation, or blowing up when "
            "extrapolated to a new Reynolds number or boundary geometry. Scientific Machine Learning (SciML) and Reinforcement Learning "
            "with Verifiable Rewards (RLVR) fuse learned neural representations with exact mathematical constraints, symbolic solvers, "
            "and deterministic physics verifiers so outputs are provably consistent with governing laws."
        ),
        "basics_takeaways": [
            "Soft PINN loss penalties (adding λ||R(u)||² to training loss) do NOT guarantee conservation at inference time.",
            "Hard structural projections (divergence-free MAC/FVM curl layers, symplectic integrators) enforce exact invariants by construction.",
            "RLVR replaces noisy human preference rewards with binary/continuous programmatic physics and code verifiers.",
        ],
        "intermediate": (
            "Two paradigms are converging rapidly. In continuum simulation, Fourier Neural Operators (FNO) and U-shaped Neural Operators "
            "(UFNO) learn resolution-independent mappings between function spaces (e.g., permeability or geometry → velocity/temperature "
            "fields), delivering 100–10,000× speedups over FVM/FEM solvers. Wrapping them with differentiable discrete projection layers "
            "enforces ∇·u = 0 or flux balance to float64 machine precision (~10^-15), while split-conformal prediction wraps predictions "
            "in distribution-free error envelopes. In reasoning models, RLVR (GRPO/PPO against deterministic test harnesses) teaches "
            "models multi-step derivations, Lean formal proofs, and scientific code generation purely from verifiable ground truth."
        ),
        "intermediate_stack": [
            "Neural Operators (FNO / GNO / MeshGraphNets): Resolution-invariant PDE surrogates operating on grids, point clouds, or unstructured meshes.",
            "Hard Conservation Layers: Exact discrete divergence-free / flux-conservative projections + dimensional Buckingham-Π equivariance.",
            "RLVR Verifier Harnesses: Multi-gate physics graders checking dimensional scaling, asymptotic limits, symmetries, and numerical residuals.",
        ],
        "advanced": (
            "The central frontier battle is anti-gaming and out-of-distribution (OOD) safety. In RLVR, capable frontier models "
            "relentlessly exploit weak verifiers—memorizing test fixtures, hardcoding boundary constants, or passing pointwise checks "
            "while violating asymptotic scaling or stability (reward hacking). Stopping this requires randomized parametric test suites, "
            "dimensional invariance audits, and adversarial edge-case synthesis. In neural PDE surrogates, long-horizon autoregressive "
            "rollouts still accumulate high-frequency spectral error until trajectories diverge; stabilizing rollouts requires hybrid "
            "coarse-solver + neural-closure architectures and online residual monitors that trigger exact solver fallback when uncertainty spikes."
        ),
        "open_problems": [
            "Anti-gaming RLVR physics verifiers combining symbolic equivalence, dimensional analysis, and randomized PDE residual tests.",
            "Long-horizon rollout stability in turbulent 3D multiphysics without sacrificing 1,000× surrogate speedup.",
            "Certified OOD detection and automatic hybrid fallback between neural operators and classical FVM/FEM solvers.",
        ],
        "leverage": (
            "Directly powers your Physical IPT 5-gate verifier framework, LawBench, PC-UFNO solvers, and paid AI-evaluation / RLVR "
            "mandates. Study action (25 min): write a 3-gate anti-gaming checker (dimensional units + asymptotic limit + conservation residual) for one PDE."
        ),
    },
    {
        "id": "neuromorphic_space",
        "short": "Orbital & Neuromorphic",
        "domain": "Orbital Compute, Optical Space Links & Edge Neuromorphic Hardware",
        "arxiv_query": "cat:cs.AR AND (neuromorphic OR analog computing OR optical computing OR radiation-hardened)",
        "hn_query": "neuromorphic computing photonic chip space laser link",
        "equation": "P_rad = ε σ A (T⁴ − T_space⁴)   ·   E_MAC(analog) ~ fJ vs. DRAM fetch ~ 640 pJ",
        "metrics": [
            {"label": "DRAM vs. ALU Energy", "value": "~1,000× gap"},
            {"label": "Optical ISL Rate", "value": "100–400 Gbps"},
            {"label": "Vacuum Cooling", "value": "Radiative T⁴"},
        ],
        "players": "Intel Loihi 2 · Rain AI · SpaceX Starlink Laser · ESA HydRON · Caelus · Mythic",
        "basics": (
            "Conventional digital von Neumann chips spend up to ~1,000× more energy shuttling weights between off-chip DRAM and SRAM "
            "than executing the multiply-accumulate itself. Meanwhile, orbital constellations generate petabytes of Earth-observation "
            "and astrophysics telemetry that cannot fit down radio-frequency downlinks. Event-driven neuromorphic chips, analog "
            "in-memory compute, and free-space optical laser inter-satellite links attack energy and bandwidth walls from first principles."
        ),
        "basics_takeaways": [
            "Memory movement—not arithmetic—dominates edge and AI inference energy budgets.",
            "Event-driven neuromorphic silicon computes only on sparse temporal state changes (spikes), dropping idle power to milliwatts.",
            "Free-space optical laser links pack 100× higher bandwidth than RF into narrow, jam-resistant beams without spectrum licensing.",
        ],
        "intermediate": (
            "Analog in-memory compute (SRAM, ReRAM, PCM, FeFET crossbars) performs matrix-vector multiplication directly inside memory "
            "arrays via Ohm’s law (I = G·V) and Kirchhoff’s current summation in a single parallel step. Event-based neuromorphic "
            "processors (such as Intel Loihi 2) pair asynchronous on-chip mesh routing with local synaptic memory for sub-millisecond "
            "control and sparse sensor fusion. In orbit, coherent optical inter-satellite links (OISLs) connect LEO spacecraft into "
            "a vacuum-speed optical mesh (~30% faster than terrestrial glass fiber), enabling in-orbit preprocessing so only high-value "
            "detections—not raw sensor floods—traverse the downlink."
        ),
        "intermediate_stack": [
            "Compute-in-Memory Crossbars: Analog/mixed-signal MVM arrays cutting weight-movement overhead for low-precision inference.",
            "Asynchronous Spiking Meshes: Event-driven neuromorphic cores paired with event cameras for µs-latency robotics & tracking.",
            "Coherent Optical Space Mesh: Pointing-acquisition-tracking (PAT) µrad laser terminals + radiation-tolerant edge compute payloads.",
        ],
        "advanced": (
            "Hard physical ceilings still restrain both domains. In analog crossbar chips, peripheral ADC/DAC converters and wire "
            "IR-drop frequently erase >70% of the array’s theoretical energy win, while conductance drift, thermal noise, and device "
            "variability cap effective precision near 4–6 bits—blocking high-precision scientific compute. In orbital compute, "
            "vacuum eliminates convection completely: rejecting kilowatts relies strictly on radiative panels (P = εσAT⁴), making "
            "kilowatt-class space datacenters mass-dominated by huge radiators, while single-event upsets (SEUs) from cosmic rays "
            "and South Atlantic Anomaly protons require triple-modular redundancy or radiation-hardened-by-design (RHBD) cells."
        ),
        "open_problems": [
            "ADC-free or time-domain analog compute architectures that preserve system-level TOPS/W advantages end-to-end.",
            "High-emissivity deployable two-phase heat-pipe radiators for multi-kilowatt orbital compute payloads.",
            "Fault-tolerant sparse neural algorithms natively resilient to analog bit-drift and cosmic-ray single-event upsets.",
        ],
        "leverage": (
            "Connects your space/astrophysics background, radiative thermal physics, and hardware-aware numerical modeling for "
            "aerospace and deep-tech R&D. Study action (25 min): compute the minimum radiator area A needed to reject 10 kW in LEO at 320 K (ε = 0.88)."
        ),
    },
]


def _now_cet(utc_ref: dt.datetime | None = None) -> dt.datetime:
    """Exact Europe/Rome wall-clock time matching Cloudflare Worker cetNow() and os.html."""
    utc_now = (utc_ref or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    try:
        from zoneinfo import ZoneInfo

        return utc_now.astimezone(ZoneInfo("Europe/Rome"))
    except Exception:
        y = utc_now.year
        mar31 = dt.datetime(y, 3, 31, 1, 0, tzinfo=dt.timezone.utc)
        dst_start = mar31 - dt.timedelta(days=(mar31.weekday() + 1) % 7)
        oct31 = dt.datetime(y, 10, 31, 1, 0, tzinfo=dt.timezone.utc)
        dst_end = oct31 - dt.timedelta(days=(oct31.weekday() + 1) % 7)
        offset_h = 2 if dst_start <= utc_now < dst_end else 1
        return utc_now.astimezone(dt.timezone(dt.timedelta(hours=offset_h)))


def _http_get(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_arxiv_frontier(query: str, max_results: int = 4) -> list[dict[str, str]]:
    """Fetch freshest frontier preprints from public arXiv Atom API (zero key needed)."""
    url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {
                "search_query": query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
    )
    items: list[dict[str, str]] = []
    try:
        xml_txt = _http_get(url, timeout=12)
        root = ET.fromstring(xml_txt)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "")).strip()
            summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "")).strip()
            link = (entry.findtext("a:id", "", ns) or "").strip()
            pub = (entry.findtext("a:published", "", ns) or "")[:10]
            if title and link:
                items.append(
                    {
                        "source": "arXiv",
                        "date": pub,
                        "title": title[:160],
                        "url": link,
                        "takeaway": (summary[:230].rsplit(" ", 1)[0] + "…") if len(summary) > 235 else summary,
                    }
                )
    except Exception:
        return []
    return items


def fetch_hn_frontier(query: str, max_results: int = 3) -> list[dict[str, str]]:
    """Fetch high-signal frontier engineering news via free HN Algolia API."""
    url = (
        "https://hn.algolia.com/api/v1/search_by_date?"
        + urllib.parse.urlencode(
            {
                "query": query,
                "tags": "story",
                "numericFilters": "points>15",
                "hitsPerPage": max_results * 2,
            }
        )
    )
    items: list[dict[str, str]] = []
    try:
        data = json.loads(_http_get(url, timeout=10))
        for hit in data.get("hits") or []:
            title = str(hit.get("title") or "").strip()
            story_url = str(hit.get("url") or "").strip()
            if not story_url and hit.get("objectID"):
                story_url = f"https://news.ycombinator.com/item?id={hit['objectID']}"
            pts = int(hit.get("points") or 0)
            created = str(hit.get("created_at") or "")[:10]
            if not title or re.search(r"\b(bitcoin|memecoin|nft|casino|influencer|tiktok)\b", title, re.I):
                continue
            items.append(
                {
                    "source": f"HN ({pts} pts)",
                    "date": created,
                    "title": title[:150],
                    "url": story_url,
                    "takeaway": f"Active frontier engineering discussion ({pts} points, {int(hit.get('num_comments') or 0)} comments).",
                }
            )
            if len(items) >= max_results:
                break
    except Exception:
        return []
    return items


def select_daily_domain(target_date: dt.date | None = None) -> dict[str, Any]:
    day = target_date or _now_cet().date()
    return FRONTIER_DOMAINS[day.toordinal() % len(FRONTIER_DOMAINS)]


def _domain_catalog_entry(dom: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": dom["id"],
        "short": dom["short"],
        "domain": dom["domain"],
        "equation": dom["equation"],
        "metrics": dom["metrics"],
        "players": dom["players"],
        "levels": {
            "basics": dom["basics"],
            "intermediate": dom["intermediate"],
            "advanced": dom["advanced"],
            "leverage": dom["leverage"],
        },
        "basics_takeaways": dom["basics_takeaways"],
        "intermediate_stack": dom["intermediate_stack"],
        "open_problems": dom["open_problems"],
    }


def _enrich_payload_schema(raw: dict[str, Any]) -> dict[str, Any]:
    """Ensure older saved vanguard_daily.json files always expose full structured monograph fields + 7-domain catalog."""
    dom_id = raw.get("domain_id")
    dom = next((d for d in FRONTIER_DOMAINS if d["id"] == dom_id), None) or select_daily_domain()
    out = dict(raw)
    out.setdefault("domain_id", dom["id"])
    out.setdefault("short", dom["short"])
    out.setdefault("domain", dom["domain"])
    out.setdefault("equation", dom["equation"])
    out.setdefault("metrics", dom["metrics"])
    out.setdefault("players", dom["players"])
    out.setdefault("basics_takeaways", dom["basics_takeaways"])
    out.setdefault("intermediate_stack", dom["intermediate_stack"])
    out.setdefault("open_problems", dom["open_problems"])
    # Upgrade short legacy deterministic paragraphs to full deep monograph if provider == deterministic
    if out.get("provider", "deterministic") == "deterministic":
        out["levels"] = {
            "basics": dom["basics"],
            "intermediate": dom["intermediate"],
            "advanced": dom["advanced"],
            "leverage": dom["leverage"],
        }
    out["catalog"] = [_domain_catalog_entry(d) for d in FRONTIER_DOMAINS]
    return out


def load_vanguard_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    p = ops_dir / "vanguard_daily.json"
    if p.exists():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return _enrich_payload_schema(raw)
        except Exception:
            pass
    dom = select_daily_domain()
    return _enrich_payload_schema(
        {
            "as_of": _now_cet().date().isoformat(),
            "domain_id": dom["id"],
            "short": dom["short"],
            "domain": dom["domain"],
            "subject": f"Vanguard Evening Report — {dom['domain']}",
            "levels": {
                "basics": dom["basics"],
                "intermediate": dom["intermediate"],
                "advanced": dom["advanced"],
                "leverage": dom["leverage"],
            },
            "news": [],
            "markdown": "",
            "provider": "deterministic",
            "history": [],
        }
    )


def _try_llm_synthesis(
    ops_dir: pathlib.Path,
    dom: dict[str, Any],
    news: list[dict[str, str]],
) -> tuple[dict[str, Any] | None, str]:
    """Optionally enrich the Basics -> Advanced report with live breakthrough context via free periastra_llm."""
    try:
        import periastra_llm

        if not news:
            return None, "deterministic"
        headlines = "\n".join(f"- [{n['source']} | {n['date']}] {n['title']}: {n['takeaway']}" for n in news[:5])
        sys_p = (
            "You are Vanguard, a Principal Frontier Technologies & Engineering Research Lead writing a deep daily "
            "monograph for a computational physicist. Produce zero-hype, mathematically rigorous, concrete analysis "
            "progressing smoothly from First Principles (Basics) to Core Architecture & Scaling to State-of-the-Art "
            "Bottlenecks to Engineering Leverage. Return STRICT JSON with keys: "
            "basics (string, 4-5 dense sentences), intermediate (string, 4-5 dense sentences), "
            "advanced (string, 4-5 dense sentences), leverage (string, 2-3 sentences including one 25-min study action), "
            "open_problems (array of 3 concise technical strings)."
        )
        usr_p = (
            f"Today's Frontier Domain: {dom['domain']}\n"
            f"Governing law reference: {dom['equation']}\n"
            f"Latest live breakthroughs retrieved today:\n{headlines}\n\n"
            f"Synthesize today's comprehensive Basics -> Architecture -> Advanced -> Engineering Leverage briefing "
            f"grounded in these fresh developments."
        )
        res = periastra_llm.generate_text(
            ops_dir,
            "vanguard-frontier-analyst",
            sys_p,
            usr_p,
            max_tokens=1400,
            enforce_style_gate=False,
        )
        if not res or not res.get("text"):
            return None, "deterministic"
        txt = str(res["text"]).strip()
        m = re.search(r"\{.*\}", txt, re.S)
        if not m:
            return None, "deterministic"
        parsed = json.loads(m.group(0))
        if all(isinstance(parsed.get(k), str) and len(parsed[k].strip()) > 60 for k in ("basics", "intermediate", "advanced", "leverage")):
            open_p = parsed.get("open_problems")
            clean_open = [str(x).strip() for x in open_p if str(x).strip()][:3] if isinstance(open_p, list) else []
            return (
                {
                    "levels": {k: parsed[k].strip() for k in ("basics", "intermediate", "advanced", "leverage")},
                    "open_problems": clean_open if len(clean_open) >= 2 else dom["open_problems"],
                },
                f"{res.get('provider', 'llm')}:{res.get('model', '')}",
            )
    except Exception:
        pass
    return None, "deterministic"


def _clean_telegram_math(text: str) -> str:
    """Convert raw LaTeX dollar-sign math emitted by LLMs into clean Unicode readable in Telegram."""
    s = str(text or "")
    if "$" not in s and "\\" not in s:
        return s
    replacements = [
        (r"\\dot\{m\}", "ṁ"),
        (r"\\dot\{Q\}", "Q̇"),
        (r"\\Delta\s*", "Δ"),
        (r"\\nabla\s*", "∇"),
        (r"\\approx\s*", "≈"),
        (r"\\sim\s*", "~"),
        (r"\\times\s*", "×"),
        (r"\\cdot\s*", "·"),
        (r"\\le\b|\\leq\b", "≤"),
        (r"\\ge\b|\\geq\b", "≥"),
        (r"\\pm\b", "±"),
        (r"\\infty\b", "∞"),
        (r"\\alpha\b", "α"),
        (r"\\beta\b", "β"),
        (r"\\gamma\b", "γ"),
        (r"\\lambda\b", "λ"),
        (r"\\mu\b", "μ"),
        (r"\\pi\b", "π"),
        (r"\\rho\b", "ρ"),
        (r"\\sigma\b", "σ"),
        (r"\\tau\b", "τ"),
        (r"\\phi\b", "φ"),
        (r"\\omega\b", "ω"),
        (r"\\Omega\b", "Ω"),
        (r"\\varepsilon\b|\\epsilon\b", "ε"),
        (r"\\eta\b", "η"),
        (r"\\text\{([^}]*)\}", r"\1"),
        (r"\\mathrm\{([^}]*)\}", r"\1"),
        (r"\\mathbf\{([^}]*)\}", r"\1"),
        (r"\\mathbb\{Z\}|\\mathbbZ\b", "ℤ"),
        (r"\\mathbb\{R\}|\\mathbbR\b", "ℝ"),
        (r"\\mathbb\{C\}|\\mathbbC\b", "ℂ"),
        (r"\\mathbb\{N\}|\\mathbbN\b", "ℕ"),
        (r"\\mathbb\{Q\}|\\mathbbQ\b", "ℚ"),
        (r"\\mathbb\{F\}|\\mathbbF\b", "𝔽"),
        (r"\\mathbb\{([^}]*)\}", r"\1"),
        (r"\\pmod\{([^}]*)\}", r"(mod \1)"),
        (r"\\pmod\s+([A-Za-z0-9_]+)", r"(mod \1)"),
        (r"\\bmod\b|\\mod\b", "mod"),
        (r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)"),
        (r"\\sqrt\{([^}]*)\}", r"√(\1)"),
        (r"\\(log|ln|exp|sin|cos|tan|det|dim|min|max|lim|sup|inf)\b", r"\1"),
        (r"\\rightarrow\b|\\to\b", "→"),
        (r"\\leftrightarrow\b", "↔"),
        (r"\\propto\b", "∝"),
        (r"\\partial\b", "∂"),
        (r"\\sum\b", "∑"),
        (r"\\int\b", "∫"),
        (r"\^2\b|\^\{2\}", "²"),
        (r"\^3\b|\^\{3\}", "³"),
        (r"\^4\b|\^\{4\}", "⁴"),
        (r"\^\{-1\}", "⁻¹"),
        (r"_\{([^}]+)\}", r"_\1"),
    ]
    def _apply_replacements(inner: str) -> str:
        for pat, rep in replacements:
            inner = re.sub(pat, rep, inner)
        return inner

    def _clean_inline(m: re.Match[str]) -> str:
        inner = _apply_replacements(m.group(1))
        inner = re.sub(r"[{}]", "", inner)
        return inner.strip()

    s = re.sub(r"\$\$([^$]+)\$\$", _clean_inline, s)
    s = re.sub(r"\$([^$\n]{1,120})\$", _clean_inline, s)
    # Also clean any bare LaTeX commands emitted outside $...$ delimiters
    if "\\" in s:
        s = _apply_replacements(s)
    return s


def compile_vanguard_evening_report(
    ops_dir: pathlib.Path,
    *,
    target_date: dt.date | None = None,
    allow_network: bool = True,
) -> dict[str, Any]:
    """Fetch live frontier news and compile today's detailed Basics -> Advanced evening report."""
    day = target_date or _now_cet().date()
    day_iso = day.isoformat()
    day_label = day.strftime("%A, %d %b %Y")
    dom = select_daily_domain(day)

    news: list[dict[str, str]] = []
    if allow_network:
        news.extend(fetch_arxiv_frontier(dom["arxiv_query"], max_results=4))
        news.extend(fetch_hn_frontier(dom["hn_query"], max_results=3))
        seen: set[str] = set()
        deduped: list[dict[str, str]] = []
        for item in news:
            k = re.sub(r"\W+", "", item["title"].lower())[:48]
            if k and k not in seen:
                seen.add(k)
                deduped.append(item)
        news = deduped[:6]

    llm_out, provider = (_try_llm_synthesis(ops_dir, dom, news) if allow_network else (None, "deterministic"))
    levels = (llm_out or {}).get("levels") or {
        "basics": dom["basics"],
        "intermediate": dom["intermediate"],
        "advanced": dom["advanced"],
        "leverage": dom["leverage"],
    }
    levels = {k: _clean_telegram_math(v) for k, v in levels.items()}
    open_problems = [_clean_telegram_math(p) for p in ((llm_out or {}).get("open_problems") or dom["open_problems"])]
    metric_line = " · ".join(f"{m['label']}: {m['value']}" for m in dom["metrics"])

    lines: list[str] = [
        f"# 00 · Ephemeris / Vanguard — Evening Frontier Report ({day_label})",
        f"**Focus Domain:** {dom['domain']}",
        f"**Governing Law:** `{dom['equation']}`",
        f"**Key Figures:** {metric_line}",
        f"**Frontier Labs & Standards:** {dom['players']}",
        "",
        "## 1. First Principles (Basics)",
        levels["basics"],
        "",
        "**Core Mental Models:**",
        *[f"- {t}" for t in dom["basics_takeaways"]],
        "",
        "## 2. Core Architecture & Governing Mechanics (Intermediate)",
        levels["intermediate"],
        "",
        "**Key Systems & Layers:**",
        *[f"- {s}" for s in dom["intermediate_stack"]],
        "",
        "## 3. State-of-the-Art & Open Bottlenecks (Advanced)",
        levels["advanced"],
        "",
        "**Open Research Problems (2026–2028):**",
        *[f"- {p}" for p in open_problems],
        "",
        "## 4. Engineering Leverage & Study Action",
        levels["leverage"],
        "",
        "## 5. Today's Live Frontier Radar",
    ]
    if news:
        for n in news:
            lines.append(f"- **[{n['source']} · {n['date']}]** [{n['title']}]({n['url']}) — {n['takeaway']}")
    else:
        lines.append("- Offline compilation mode — live arXiv & frontier engineering links populate automatically on the 19:00 CET cloud run.")

    md = "\n".join(lines).strip()

    prev = load_vanguard_state(ops_dir)
    history = [h for h in (prev.get("history") or []) if h.get("as_of") != day_iso]
    history.append(
        {
            "as_of": day_iso,
            "domain_id": dom["id"],
            "domain": dom["domain"],
            "news_count": len(news),
            "provider": provider,
        }
    )

    payload: dict[str, Any] = {
        "as_of": day_iso,
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "domain_id": dom["id"],
        "short": dom["short"],
        "domain": dom["domain"],
        "equation": dom["equation"],
        "metrics": dom["metrics"],
        "players": dom["players"],
        "subject": f"19:00 Vanguard Report ({day_label}) — {dom['domain']}",
        "levels": levels,
        "basics_takeaways": dom["basics_takeaways"],
        "intermediate_stack": dom["intermediate_stack"],
        "open_problems": open_problems,
        "news": news,
        "markdown": md,
        "provider": provider,
        "history": history[-14:],
        "catalog": [_domain_catalog_entry(d) for d in FRONTIER_DOMAINS],
    }

    ops_dir.mkdir(parents=True, exist_ok=True)
    (ops_dir / "vanguard_daily.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = ops_dir / "digests" / "vanguard_evening_report.md"
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(md + "\n", encoding="utf-8")
    payload["md_path"] = str(md_path)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra Vanguard — Daily Evening Frontier Tech Report (Basics -> Advanced).")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--offline", action="store_true", help="Compile deterministic report without outbound HTTP or Telegram send.")
    args = parser.parse_args(argv)

    rep = compile_vanguard_evening_report(args.ops_dir, allow_network=not args.offline)
    out: dict[str, Any] = {
        "ok": True,
        "as_of": rep["as_of"],
        "domain": rep["domain"],
        "news_count": len(rep["news"]),
        "provider": rep["provider"],
        "md_path": rep["md_path"],
    }
    if not args.offline:
        import periastra_notify

        out["delivery"] = periastra_notify.send_pillar_telegram(
            args.ops_dir, "scientist", rep["subject"], rep["markdown"]
        )
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

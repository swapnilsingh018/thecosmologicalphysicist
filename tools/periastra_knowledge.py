#!/usr/bin/env python3
"""
Periastra Verified Knowledge Registry & 4-Track Domain Intelligence.

Single source of verified truth grounded in Swapnil Kumar Singh's real work:
  - 4 open-core engines (periastra-rlvr, periastra-guard/PNN, periastra-coolops, periastra-adjoint-cht)
  - 44 float64 browser workbenches + C++17/OpenFOAM solvers + 15+ physics/cosmology papers
  - Exact verified numbers (never cross-contaminated across domains, zero invented claims)
  - Strict Italy student permit guard (<= 20 hrs/week) & CoolOps honesty rule
    (`PHYSICAL_FACILITY_VALIDATED = False`, `READ_ONLY_ADVISORY`)
"""

from __future__ import annotations

import json
import pathlib
import re
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE_ORIGIN = "https://www.swapnilsingh.co.in"

# =====================================================================
# 1. VERIFIED 15-ENTRY PROOF CATALOG (Every URL verified against repo)
#    Tuple: (title, url, verified_receipt, track_id, engine_key, high_weight_kws, normal_kws)
# =====================================================================
VERIFIED_PROOF_CATALOG: list[dict[str, Any]] = [
    {
        "id": "rlvr",
        "title": "Periastra RLVR — Anti-gaming physics verifiers (PyPI)",
        "url": f"{SITE_ORIGIN}/rlvr.html",
        "rel_path": "rlvr.html",
        "track": "track_1_rlvr_ai",
        "engine": "rlvr",
        "receipt": (
            "periastra-rlvr (PyPI, Apache-2.0, 0 deps): 9 parametrically infinite L1-L5 physics environments "
            "for TRL GRPOTrainer & Prime Intellect verifiers.v1 with 5-gate Physical IPT; "
            "0/950 red-team cheats passed vs. 614/950 on naive graders at 442-1,236 verif/s."
        ),
        "strong_kws": (
            "rlvr", "grpo", "verifier", "verifiers", "rl environment", "rl environments",
            "post-training", "post training", "reward hacking", "prime intellect", "trl",
            "reasoning benchmark", "physics expert", "physics trainer", "ai trainer",
            "scientific ai", "model evaluation", "evals", "rubric", "micro1", "opentrain", "alignerr", "surge",
        ),
        "normal_kws": ("reinforcement learning", "benchmark", "evaluation", "stem", "llm", "reasoning", "training"),
    },
    {
        "id": "fusion-mhd",
        "title": "Helix-FCI Fusion Blanket MHD & GaugeCurl-FNO",
        "url": f"{SITE_ORIGIN}/fusion-mhd-ml.html",
        "rel_path": "fusion-mhd-ml.html",
        "track": "track_2_fusion_sciml_cryo",
        "engine": "guard",
        "receipt": (
            "Helix-FCI-3D 4-physics C++17 MHD + 14.1 MeV neutron DPA + thermo-elastic FVM solver & GaugeCurl-FNO: "
            "2,486x speedup (5.7 ms vs 14.1 s), exact discrete div(u)=0 and div(J)=0 (0.000 vs 16.33 U-Net), "
            "0.87% Roache fine-grid MHD pressure-drop GCI."
        ),
        "strong_kws": (
            "fusion", "stellarator", "tokamak", "plasma", "mhd", "magnetohydrodynamics",
            "pbli", "constellaration", "proxima", "cfs", "commonwealth fusion", "gaugecurl",
            "solenoidal", "div j", "blanket", "neutron dpa", "hartmann", "edge transport", "magnetics",
        ),
        "normal_kws": ("magnetic", "electromagnetic", "coil", "hts", "quench", "divertor"),
    },
    {
        "id": "cryo-cfd",
        "title": "Cryo-TPMS Superconducting Cavity CFD & PC-UFNO",
        "url": f"{SITE_ORIGIN}/quantum-cfd-ml.html",
        "rel_path": "quantum-cfd-ml.html",
        "track": "track_2_fusion_sciml_cryo",
        "engine": "guard",
        "receipt": (
            "Cryo-TPMS 18-100 K helium CHT FVM & physics-conserved PC-UFNO: 509x speedup (13.3 ms vs 6.8 s), "
            "3.41% enthalpy residual vs 42.8% baseline U-Net (12.5x tighter), 0.947 OOD Trust Gate AUROC, Kapitza/Debye physics."
        ),
        "strong_kws": (
            "cryogenic", "cryo", "cryostat", "superconducting", "helium", "kapitza",
            "bluefors", "dilution refrigerator", "quantum hardware", "qubit", "rigetti", "iqm", "pasqal", "alice & bob",
        ),
        "normal_kws": ("tpms", "gyroid", "superconductor", "quantum", "low temperature"),
    },
    {
        "id": "guard-lawbench",
        "title": "Periastra Guard & LawBench — Conservation-law runtime",
        "url": f"{SITE_ORIGIN}/lawbench.html",
        "rel_path": "lawbench.html",
        "track": "track_2_fusion_sciml_cryo",
        "engine": "guard",
        "receipt": (
            "periastra-guard (Apache-2.0, float64 + PyTorch GPU/CPU layers): verified across 646 FVM runs; "
            "2.7e-17 2D MAC curl divergence, Dykstra enthalpy projection, split-conformal OOD escalation gates "
            "(0/200 unsafe false clearances vs. 43/200 Soft-PINN), SHA-256 receipts."
        ),
        "strong_kws": (
            "neural operator", "fno", "pinn", "physics-informed", "physics ai", "physics-ai",
            "scientific ml", "sciml", "conservation law", "pde surrogate", "neural pde",
            "physicsx", "neural concept", "beyondmath", "luminary", "monolith", "navasto", "pasteur", "normal computing",
        ),
        "normal_kws": ("surrogate", "pde", "conformal", "ood", "projection", "operator learning", "simscale"),
    },
    {
        "id": "pnn",
        "title": "Periastra PNN — Flux-exact certified neural surrogates",
        "url": f"{SITE_ORIGIN}/pnn.html",
        "rel_path": "pnn.html",
        "track": "track_2_fusion_sciml_cryo",
        "engine": "guard",
        "receipt": (
            "Periastra PNN: differentiable hard conservation projection (Pi_FVM) with 7.60e-15 max 1st-law closure, "
            "split-conformal error certificates, automatic exact-FVM fallback, and 0/200 unsafe false clearances."
        ),
        "strong_kws": ("hybrid physics", "certified surrogate", "pnn", "active learning pde", "hts quench"),
        "normal_kws": ("conservation", "fallback", "neural surrogate"),
    },
    {
        "id": "coolops",
        "title": "Periastra CoolOps v0.9.0 — Liquid-cooling twin & fault diagnostics",
        "url": f"{SITE_ORIGIN}/coolops.html",
        "rel_path": "coolops.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "coolops",
        "receipt": (
            "periastra-coolops v0.9.0 (PyPI, PHYSICAL_FACILITY_VALIDATED=False, READ_ONLY_ADVISORY default): "
            "read-only Modbus-TCP/Redfish shadow daemon, 0/10 injected faults rated healthy, "
            "0 overheating hours across 259 simulated facilities, 0.02% energy balance, 34/34 tests (97.45% safety coverage)."
        ),
        "strong_kws": (
            "datacenter", "data center", "data centre", "direct liquid cooling", "dlc", "cdu",
            "modbus", "redfish", "immersion", "coolit", "submer", "liquidstack", "zutacore", "vertiv",
            "nebius", "crusoe", "coreweave", "cineca", "eurohpc", "pue", "rack cooling", "gb200", "nvl72",
        ),
        "normal_kws": ("liquid cooling", "cooling loop", "bms", "scada", "gpu cluster", "hpc cooling"),
    },
    {
        "id": "diffcool-hbm",
        "title": "DiffCool-3D — Differentiable 32-Hi HBM4 & GPU cooling co-design",
        "url": f"{SITE_ORIGIN}/gpu-datacenter-physics.html",
        "rel_path": "gpu-datacenter-physics.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "DiffCool-3D PyTorch differentiable 3D electro-thermal-fluidic solver: O(1)-memory IFT adjoints "
            "(4.35e-6 vs central FD), 5.4e-6% DC-NO enthalpy error, 8-Hi to 32-Hi HBM thermal arrest (-84.4 K at 2.15 kW)."
        ),
        "strong_kws": ("hbm", "hbm4", "3d ic", "3d-ic", "stacked memory", "tsv", "semiconductor thermal", "chip thermal", "multi-die", "wafer"),
        "normal_kws": ("silicon", "die", "leakage", "package thermal", "gpu thermal"),
    },
    {
        "id": "thermal-twin",
        "title": "Cold-plate conjugate heat transfer digital twin (C++17 & OpenFOAM)",
        "url": f"{SITE_ORIGIN}/projects/thermal-digital-twin.html",
        "rel_path": "projects/thermal-digital-twin.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "Coupled C++17 FVM + OpenFOAM chtMultiRegionSimpleFoam cold-plate twin (1-2.8 kW multi-die): "
            "0.057% mean energy-balance residual (57x tighter than black-box MLP), <0.65 C Tj vs OpenFOAM, "
            "94.7% ID trust-gate pass, 91.7% empirical 95% Bayesian fault coverage across 60 injections."
        ),
        "strong_kws": (
            "cold plate", "cold-plate", "conjugate heat transfer", "cht", "openfoam",
            "thermal digital twin", "thermal simulation", "heat sink", "heatsink", "electronics cooling",
            "thermal management", "cooling optimization", "cfd cooling",
        ),
        "normal_kws": ("thermal", "cfd", "heat transfer", "cooling", "fluent", "comsol", "enclosure", "microchannel"),
    },
    {
        "id": "two-phase-chf",
        "title": "Two-phase microchannel flow boiling & CHF solver",
        "url": f"{SITE_ORIGIN}/workbench/two-phase-chf.html",
        "rel_path": "workbench/two-phase-chf.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "80-CV two-phase flow boiling microchannel solver (Lockhart-Martinelli, Mishima-Hibiki, Chen-Kandlikar, Katto-Ohno CHF): "
            "1.26e-16 First-Law relative error, 1.83e-12 Chen superheat closure."
        ),
        "strong_kws": ("two-phase", "two phase", "boiling", "chf", "critical heat flux", "evaporator", "condenser", "refrigerant"),
        "normal_kws": ("phase change flow", "vapor", "multiphase"),
    },
    {
        "id": "adjoint-cht",
        "title": "periastra-adjoint-cht — Discrete adjoint cold-plate topology optimisation",
        "url": f"{SITE_ORIGIN}/workbench/adjoint-coldplate-topo.html",
        "rel_path": "workbench/adjoint-coldplate-topo.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "periastra-adjoint-cht (zero deps): 2D Darcy-Brinkman porous flow + upwind CHT reverse-mode discrete adjoint "
            "verified against central finite differences (<1e-5 relative error) with Helmholtz filter + Heaviside projection."
        ),
        "strong_kws": ("adjoint", "topology optimization", "topology optimisation", "darcy-brinkman", "shape optimization", "inverse design"),
        "normal_kws": ("porous", "gradient optimization", "differentiable simulation", "cae"),
    },
    {
        "id": "aeroacoustics",
        "title": "Bio-inspired aeroacoustics — RANS SST k-w & FW-H wind-tunnel study",
        "url": f"{SITE_ORIGIN}/projects/bio-inspired-aeroacoustics.html",
        "rel_path": "projects/bio-inspired-aeroacoustics.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "INR 2.0M VGST-funded bio-inspired airfoil aeroacoustics study: RANS SST k-w + Ffowcs Williams-Hawkings (FW-H) "
            "acoustics validated against wind-tunnel measurements at Re = 5e5 (-6 dB noise reduction)."
        ),
        "strong_kws": (
            "aeroacoustic", "aeroacoustics", "propulsor", "ducted", "airfoil", "aerodynamic", "aerodynamics",
            "greenjets", "wind tunnel", "fw-h", "sst k-w", "turbulence", "rotor", "propeller", "evtol", "uav", "propulsion",
        ),
        "normal_kws": ("acoustics", "noise", "wake", "les", "rans", "aerospace", "combustion"),
    },
    {
        "id": "battery-pcm",
        "title": "EV battery liquid & phase-change thermal management",
        "url": f"{SITE_ORIGIN}/projects/battery-thermal-management.html",
        "rel_path": "projects/battery-thermal-management.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "Honeycomb 3P4S liquid-channel + phase-change material (PCM) conjugate heat-transfer pack design "
            "holding 1 kW/cell high-power lithium-ion cells at 291.1 K steady state in 40 C ambient."
        ),
        "strong_kws": ("battery", "lithium-ion", "li-ion", "thermal runaway", "pcm", "phase-change", "ev pack", "bms", "cell cooling"),
        "normal_kws": ("electrochemical", "ev ", "energy storage"),
    },
    {
        "id": "structural-fea",
        "title": "Fatigue-resistant structural FEA & topology optimisation (Dassault Systemes)",
        "url": f"{SITE_ORIGIN}/projects/orthotic-systems.html",
        "rel_path": "projects/orthotic-systems.html",
        "track": "track_3_thermal_coolops_aero",
        "engine": "adjoint-cht",
        "receipt": (
            "Dassault Systemes Product Innovation Lab project (funded by La Fondation Dassault Systemes): "
            "ANSYS/SolidWorks stress, ASME S-N fatigue (>10^6 cycles), and topology optimisation cutting mass by 5.5%."
        ),
        "strong_kws": ("structural fea", "fatigue", "asme s-n", "stress analysis", "solidworks", "ansys apdl", "orthotic", "cad optimization"),
        "normal_kws": ("fea", "finite element", "structural", "ansys", "mechanical design"),
    },
    {
        "id": "research-notes",
        "title": "Daily verified research notes & engine telemetry",
        "url": f"{SITE_ORIGIN}/research-notes.html",
        "rel_path": "research-notes.html",
        "track": "track_1_rlvr_ai",
        "engine": "rlvr",
        "receipt": (
            "Daily arXiv cross-checks verified against local float64 periastra-rlvr, periastra-guard, "
            "periastra-coolops (pre-hardware), and periastra-adjoint-cht engines with SHA-256 receipts."
        ),
        "strong_kws": ("research note", "research notes", "literature review", "arxiv benchmark", "technical dispatch"),
        "normal_kws": ("arxiv", "verification", "telemetry"),
    },
    {
        "id": "cosmology-theory",
        "title": "Radiative dark energy, supergravity & cyclic/inflationary cosmology",
        "url": f"{SITE_ORIGIN}/projects/recollapse.html",
        "rel_path": "projects/recollapse.html",
        "track": "track_4_bayesian_cosmo_rd",
        "engine": "rlvr",
        "receipt": (
            "15+ peer-reviewed/submitted physics & cosmology papers (JHEAp, Ann. Phys., EPJC, Phys. Dark Univ., arXiv:2611.08491): "
            "no-scale supergravity dark energy vs DESI DR2/CMB/4 SNe samples calibrated with 20,000 mocks, bounce/cyclic cosmology & EFT."
        ),
        "strong_kws": (
            "cosmology", "cyclic", "stilling", "eversion", "singularity inc", "dark energy", "inflation",
            "supergravity", "string theory", "general relativity", "black hole", "bounce", "astrophysics", "co-author",
        ),
        "normal_kws": ("gravity", "spacetime", "theoretical physics", "quantum field", "qft", "desi", "cmb"),
    },
    {
        "id": "bayesian-mcmc",
        "title": "Full-covariance Bayesian MCMC tomography & uncertainty quantification",
        "url": f"{SITE_ORIGIN}/projects/running-hubble.html",
        "rel_path": "projects/running-hubble.html",
        "track": "track_4_bayesian_cosmo_rd",
        "engine": "rlvr",
        "receipt": (
            "NAOJ & ENEA-Sapienza full-covariance Bayesian MCMC across 3,714 SNe Ia (R-hat <= 1.002, 2,000 covariance mock calibrations) "
            "plus 0.984 out-of-field AUC LightGBM pipeline across 530,000 JWST sources."
        ),
        "strong_kws": ("bayesian", "mcmc", "emcee", "pymc", "cobaya", "uncertainty quantification", "covariance", "posterior", "jwst", "supernova"),
        "normal_kws": ("uq", "statistical inference", "model selection", "lightgbm", "likelihood"),
    },
]

TRACK_DEFINITIONS: dict[str, dict[str, Any]] = {
    "track_1_rlvr_ai": {
        "name": "Track 1: Scientific AI & Physics RLVR",
        "weight": 1.25,
        "pricing_anchor": "$60-$150/hr async physics evals; $150-$250/hr or EUR 10k-25k custom uncontaminated RLVR verifier suites",
        "default_engine": "rlvr",
        "wedge_pitch": "Custom uncontaminated multiphysics RLVR holdout environments or GRPO reward-hacking audit (<=18 hrs/wk or fixed 2-week PoV).",
    },
    "track_2_fusion_sciml_cryo": {
        "name": "Track 2: Fusion, SciML Surrogates & Cryogenics",
        "weight": 1.20,
        "pricing_anchor": "EUR 5k-12k 2-week Paid PoV Audit; EUR 15k-35k conservation-exact surrogate / projection sprint",
        "default_engine": "guard",
        "wedge_pitch": "2-week paid PoV verification sprint delivering hard conservation projection (MAC curl / Dykstra) + split-conformal OOD bounds.",
    },
    "track_3_thermal_coolops_aero": {
        "name": "Track 3: Liquid Cooling, CHT CFD & Aeroacoustics",
        "weight": 1.18,
        "pricing_anchor": "EUR 3.5k-8k 2-week CHT/CFD diagnostic & GCI audit; EUR 10k-25k OpenFOAM/surrogate twin or CoolOps Stage-3 shadow pilot",
        "default_engine": "adjoint-cht",
        "wedge_pitch": "2-week fixed-fee CHT/OpenFOAM diagnostic, discrete adjoint optimization, or read-only CoolOps shadow pilot (PHYSICAL_FACILITY_VALIDATED=False).",
    },
    "track_4_bayesian_cosmo_rd": {
        "name": "Track 4: Bayesian UQ & Scientific R&D",
        "weight": 1.00,
        "pricing_anchor": "$100-$180/hr or EUR 3k-8k scoped Bayesian inference / numerical modelling milestone",
        "default_engine": "rlvr",
        "wedge_pitch": "Scoped milestone-based Bayesian MCMC inference, covariance calibration, or theoretical/numerical physics R&D.",
    },
}

# Target commercial/deep-tech companies across Swapnil's 4 tracks (for ATS boards + commercial engineering triggers)
TARGET_COMPANY_ECOSYSTEM: dict[str, dict[str, str]] = {
    # Track 1 — Scientific AI & RLVR Post-Training
    "primeintellect": {"org": "Prime Intellect", "track": "track_1_rlvr_ai", "domain": "primeintellect.ai", "github_org": "PrimeIntellect-ai"},
    "baseten": {"org": "Baseten", "track": "track_1_rlvr_ai", "domain": "baseten.co", "github_org": "basetenlabs"},
    "anthropic": {"org": "Anthropic", "track": "track_1_rlvr_ai", "domain": "anthropic.com", "github_org": ""},
    "cohere": {"org": "Cohere", "track": "track_1_rlvr_ai", "domain": "cohere.com", "github_org": ""},
    "mistral": {"org": "Mistral AI", "track": "track_1_rlvr_ai", "domain": "mistral.ai", "github_org": ""},
    "scaleai": {"org": "Scale AI", "track": "track_1_rlvr_ai", "domain": "scale.com", "github_org": ""},
    "snorkelai": {"org": "Snorkel AI", "track": "track_1_rlvr_ai", "domain": "snorkel.ai", "github_org": ""},
    "surgehq": {"org": "Surge AI", "track": "track_1_rlvr_ai", "domain": "surgehq.ai", "github_org": ""},
    # Track 2 — Physics-AI, SciML, Fusion & Quantum Cryo
    "proxima-fusion": {"org": "Proxima Fusion", "track": "track_2_fusion_sciml_cryo", "domain": "proximafusion.com", "github_org": "proximafusion"},
    "cfs": {"org": "Commonwealth Fusion Systems", "track": "track_2_fusion_sciml_cryo", "domain": "cfs.energy", "github_org": ""},
    "physicsx": {"org": "PhysicsX", "track": "track_2_fusion_sciml_cryo", "domain": "physicsx.ai", "github_org": ""},
    "neuralconcept": {"org": "Neural Concept", "track": "track_2_fusion_sciml_cryo", "domain": "neuralconcept.com", "github_org": ""},
    "beyondmath": {"org": "BeyondMath", "track": "track_2_fusion_sciml_cryo", "domain": "beyondmath.com", "github_org": ""},
    "luminarycloud": {"org": "Luminary Cloud", "track": "track_2_fusion_sciml_cryo", "domain": "luminarycloud.com", "github_org": ""},
    "simscale": {"org": "SimScale", "track": "track_2_fusion_sciml_cryo", "domain": "simscale.com", "github_org": ""},
    "normalcomputing": {"org": "Normal Computing", "track": "track_2_fusion_sciml_cryo", "domain": "normalcomputing.com", "github_org": ""},
    "helionenergy": {"org": "Helion Energy", "track": "track_2_fusion_sciml_cryo", "domain": "helionenergy.com", "github_org": ""},
    "tokamakenergy": {"org": "Tokamak Energy", "track": "track_2_fusion_sciml_cryo", "domain": "tokamakenergy.com", "github_org": ""},
    "iqm": {"org": "IQM Quantum Computers", "track": "track_2_fusion_sciml_cryo", "domain": "meetiqm.com", "github_org": "iqm-finland"},
    "pasqal": {"org": "Pasqal", "track": "track_2_fusion_sciml_cryo", "domain": "pasqal.com", "github_org": "pasqal-io"},
    "riverlane": {"org": "Riverlane", "track": "track_2_fusion_sciml_cryo", "domain": "riverlane.com", "github_org": ""},
    "rigetti": {"org": "Rigetti Computing", "track": "track_2_fusion_sciml_cryo", "domain": "rigetti.com", "github_org": ""},
    # Track 3 — Liquid Cooling, Datacenter HPC, Thermal & Aero
    "nebius": {"org": "Nebius", "track": "track_3_thermal_coolops_aero", "domain": "nebius.com", "github_org": ""},
    "crusoe": {"org": "Crusoe", "track": "track_3_thermal_coolops_aero", "domain": "crusoe.ai", "github_org": ""},
    "coreweave": {"org": "CoreWeave", "track": "track_3_thermal_coolops_aero", "domain": "coreweave.com", "github_org": ""},
    "modal": {"org": "Modal", "track": "track_3_thermal_coolops_aero", "domain": "modal.com", "github_org": ""},
    "anyscale": {"org": "Anyscale", "track": "track_3_thermal_coolops_aero", "domain": "anyscale.com", "github_org": ""},
    "submer": {"org": "Submer", "track": "track_3_thermal_coolops_aero", "domain": "submer.com", "github_org": ""},
}


def verify_catalog_urls(root: pathlib.Path = ROOT) -> dict[str, Any]:
    """Verify every proof URL in VERIFIED_PROOF_CATALOG corresponds to a real file in the repo."""
    missing: list[str] = []
    for item in VERIFIED_PROOF_CATALOG:
        rel = item["rel_path"]
        if not (root / rel).exists():
            missing.append(rel)
    return {"ok": len(missing) == 0, "count": len(VERIFIED_PROOF_CATALOG), "missing": missing}


def _kw_in_blob(kw: str, blob: str) -> bool:
    """Use strict word boundaries for short acronyms/tokens so 'rans' never matches 'transforming' or 'les' matches 'roles'."""
    k = kw.strip().lower()
    if len(k) <= 5 and " " not in k:
        return bool(re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", blob))
    return k in blob


def match_verified_proof(title: str, summary: str, org: str = "", source: str = "") -> dict[str, Any]:
    """Deterministically match an opportunity to the single highest-precision verified proof & track."""
    blob = f" {org} {title} {summary} {source} ".lower()
    best_item = VERIFIED_PROOF_CATALOG[7]  # cold-plate CHT fallback only if zero keywords match
    best_score = -1

    for item in VERIFIED_PROOF_CATALOG:
        sc = 0
        for kw in item["strong_kws"]:
            if _kw_in_blob(kw, blob):
                sc += 6
        for kw in item["normal_kws"]:
            if _kw_in_blob(kw, blob):
                sc += 2
        if sc > best_score:
            best_score = sc
            best_item = item

    # If still zero keyword hits, check org ecosystem map
    if best_score <= 0:
        org_low = (org or "").lower()
        for slug, info in TARGET_COMPANY_ECOSYSTEM.items():
            if slug in org_low or info["org"].lower() in org_low:
                for item in VERIFIED_PROOF_CATALOG:
                    if item["track"] == info["track"]:
                        best_item = item
                        best_score = 3
                        break
                break

    track_id = best_item["track"]
    track_meta = TRACK_DEFINITIONS[track_id]

    src_low = (source or "").lower()
    title_low = (title or "").lower()
    if src_low.startswith("gmail:"):
        engagement_mode = "warm_reply"
    elif src_low.startswith(("freelancer:", "himalayas:contractor", "hn:freelancer", "upwork", "opentrain")) or any(
        k in f"{title_low} {summary.lower()}" for k in ("contractor", "freelance", "consultant", "part-time", "ai trainer", "bounty", "co-author")
    ):
        engagement_mode = "direct_contract"
    elif src_low.startswith("trigger:"):
        engagement_mode = "peer_trigger_wedge"
    else:
        engagement_mode = "pov_wedge_signal"

    return {
        "proof_id": best_item["id"],
        "proof_title": best_item["title"],
        "proof_url": best_item["url"],
        "verified_receipt": best_item["receipt"],
        "track_id": track_id,
        "track_name": track_meta["name"],
        "track_weight": track_meta["weight"],
        "pricing_anchor": track_meta["pricing_anchor"],
        "wedge_pitch": track_meta["wedge_pitch"],
        "engine": best_item["engine"],
        "engagement_mode": engagement_mode,
        "match_score": best_score,
    }


def get_strict_facts_block(track_id: str | None = None) -> str:
    """Return a compact, grounded facts block for LLM prompts so agents never invent or cross-contaminate numbers."""
    lines = [
        "GROUND-TRUTH VERIFIED FACTS FOR SWAPNIL KUMAR SINGH (NEVER INVENT OR MIX NUMBERS ACROSS DOMAINS):",
        "- Identity: Computational Physicist & Multiphysics Engineer (MS Physics & Astrophysics, Univ. of Florence; BE Mechanical Eng., BMSCE + Dassault Systemes Product Innovation Lab; 15+ physics/cosmology papers, 110+ citations).",
        "- Hard Constraints: Florence (CET); Italian student permit strictly <= 20 hrs/week (never pitch 40h/wk full-time employment — pitch scoped 2-week paid PoV sprints or <=18h/wk specialist contracts); zero Mercor; zero hype words; zero exclamation marks; zero raw LaTeX.",
        "- CoolOps Honesty Rule: ALWAYS state PHYSICAL_FACILITY_VALIDATED = False and READ_ONLY_ADVISORY default whenever mentioning periastra-coolops.",
    ]
    for item in VERIFIED_PROOF_CATALOG:
        if track_id and item["track"] != track_id:
            continue
        lines.append(f"- [{item['id']}] {item['url']} :: {item['receipt']}")
    return "\n".join(lines)


def load_live_site_summary(root: pathlib.Path = ROOT) -> dict[str, Any]:
    """Load concise live counts from content/*.json for sanity checks and agent grounding."""
    def _read(name: str) -> dict[str, Any]:
        p = root / "content" / name
        if not p.exists():
            return {}
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {}

    prof = _read("profile.json")
    lab = _read("periastra_lab.json")
    projs = _read("projects.json")
    pubs = _read("publications.json")
    return {
        "name": prof.get("name", "Swapnil Kumar Singh"),
        "location": "Florence, Italy (CET)",
        "portals_count": len(lab.get("portals") or []),
        "projects_count": len(projs.get("projects") or []),
        "articles_count": len(pubs.get("articles") or []),
        "preprints_count": len(pubs.get("preprints") or []),
        "workbenches_count": (len(list((root / "workbench").glob("*.html"))) + 4) if (root / "workbench").exists() else 44,
        "catalog_check": verify_catalog_urls(root),
    }

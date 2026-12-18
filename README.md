# Periastra Labs & `swapnilsingh.co.in`

**Computational Physics, Multiphysics Simulation & Certified Scientific ML** — the public portfolio, **44 interactive browser physics workbenches**, reproducible C++17 / OpenFOAM / PyTorch thermal digital twin, and open-core verification engines by **Swapnil Kumar Singh** (University of Florence, CET).

[![Check site](https://github.com/swapnilsingh018/thecosmologicalphysicist/actions/workflows/static.yml/badge.svg)](https://github.com/swapnilsingh018/thecosmologicalphysicist/actions/workflows/static.yml)
[![Live Site](https://img.shields.io/badge/Live%20Site-swapnilsingh.co.in-d49b54.svg)](https://www.swapnilsingh.co.in/)
[![Workbenches](https://img.shields.io/badge/Interactive%20Workbenches-44%20Solvers-181513.svg)](https://www.swapnilsingh.co.in/workbench.html)
[![Tests](https://img.shields.io/badge/Automated%20Physics%20Tests-162%20Passing-57bfa1.svg)](#verification--tests)
[![PyPI periastra-rlvr](https://img.shields.io/pypi/v/periastra-rlvr?label=periastra-rlvr&color=57bfa1)](https://pypi.org/project/periastra-rlvr/)
[![PyPI periastra-coolops](https://img.shields.io/pypi/v/periastra-coolops?label=periastra-coolops&color=57bfa1)](https://pypi.org/project/periastra-coolops/)

---

## Repository Architecture

| Directory | Contents & Verification Scope | Live Companion |
| :--- | :--- | :--- |
| **`workbench/`** | **44 interactive browser multiphysics & engineering solvers** (adjoint cold-plate topology, Hartmann MHD, HMC leapfrog, Navier-Stokes cavity, two-phase CHF, DLC rack sizer, EV 4C runaway, Stefan phase change, shock tube Riemann, Kerr raytracer, conformal UQ, CFD GCI, etc.) | [Workbench Index →](https://www.swapnilsingh.co.in/workbench.html) |
| **`thermal-twin/`** | Reproducible **C++17 FVM CHT solver**, PyTorch PINN/FNO conservation-projected surrogates (0.057% mean energy residual, `< 0.65 C` vs OpenFOAM), EKF/MCMC fault inversion, and MPC controller | [Thermal Digital Twin →](https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html) |
| **`periastra-rlvr/`** | Anti-reward-hacking physics & industrial RLVR verification engine (`0 / 950` red-team cheats passed vs `614 / 950` naive graders) | [RLVR Studio →](https://www.swapnilsingh.co.in/rlvr.html) |
| **`periastra-coolops/`** | Liquid-cooling digital twin, 10-fault diagnosis, read-only Modbus-TCP/Redfish adapters, and OpenFOAM `chtMultiRegionFoam` LHS generator (`PHYSICAL_FACILITY_VALIDATED = False`) | [CoolOps Twin →](https://www.swapnilsingh.co.in/coolops.html) |
| **`periastra-guard/`** | Double-precision conservation-law runtime (2D MAC curl `2.7e-17`, Dykstra enthalpy projection, split-conformal OOD gates, `646` verified runs) | [LawBench →](https://www.swapnilsingh.co.in/lawbench.html) |
| **`periastra-adjoint-cht/`** | 2D Darcy-Brinkman porous flow & upwind CHT discrete adjoint sensitivity engine (`< 1e-5` central FD verified) | [Adjoint Optimizer →](https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html) |
| **`fusion-mhd/` · `gpu-datacenter/` · `quantum-cfd/`** | Domain-specific multiphysics simulation benchmarks, fusion blanket MHD, and liquid-cooled GPU infrastructure studies | [Periastra Lab →](https://www.swapnilsingh.co.in/lab.html) |
| **`research/`** | Interactive research companions including `kahler-stability-wall/` (companion to arXiv:2611.08491) | [Publications →](https://www.swapnilsingh.co.in/publications.html) |
| **`tests/`** | **162 automated verification tests** checking conservation laws (`< 1e-13`), analytical benchmarks (Ghia 1982, Toro Table 4.1, Tuckerman-Pease, Churchill-Chu, Novikov-Thorne), and site/workflow integrity | [GitHub Actions CI →](https://github.com/swapnilsingh018/thecosmologicalphysicist/actions) |

---

## Verification & Tests

Run the full 210-test physics, workbench, and site verification suite locally:

```sh
python3 -m unittest discover -s tests -v
python3 tools/verify_site_py.py
```

Run the C++17 / PyTorch `thermal-twin` test suite:

```sh
python3 -m pytest thermal-twin/tests/
```

---

## Static Site Build & Publishing

GitHub Pages publishes `main` directly (`.nojekyll` serves built assets cleanly). Structured site data lives in `content/*.json` (`profile.json`, `consulting.json`, `publications.json`, `projects.json`, `periastra_lab.json`) and is built with zero-dependency Python:

```sh
python3 tools/build.py          # regenerates all HTML pages and sitemap.xml
python3 tools/verify_site_py.py # validates links, metadata, canonicals, ARIA, and style gates
```

The `Check site` GitHub Actions workflow validates that built HTML matches `content/` and that all 162 automated physics and regression tests pass on every commit.

---

## Contact & Technical Collaboration

- **Portfolio & Workbenches:** https://www.swapnilsingh.co.in
- **INSPIRE-HEP:** https://inspirehep.net/authors/2052015
- **Direct Technical Briefs:** https://www.swapnilsingh.co.in/contact.html

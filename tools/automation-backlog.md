# Website maintenance backlog

Aims:
1. A research website a physicist would trust. Every number is computed by the page or checked by a test, every model is named correctly, and every page states its assumptions and limits.
2. Clear routes for clients and collaborators: what Swapnil does, evidence it works, and how to get in touch.

Rules for the autopilot are in its prompt. This file is edited only by Swapnil. The autopilot may tick items and add one result line under each.

---

## Priority fixes (do these first, in order)

- [x] **P1 Style gate.** Create `tools/style_banned.txt` from section 5 of the autopilot prompt. Extend `tools/verify_site_py.py` to check visible text, alt, aria-label, title, meta description and JSON-LD strings against it, plus ALL-CAPS words, exclamation marks, emoji and headings over 10 words. Run it and save the full list of violations to `tools/autopilot-log.md`. Do not fix pages in this item.
  - Result (2026-12-13): Created `tools/style_banned.txt`, extended `tools/verify_site_py.py` (report mode until P4), and logged 854 violations across 96 HTML files to `tools/autopilot-log.md`.
- [x] **P2 Site-wide rewrite, core pages.** Fix every P1 violation in `index.html`, `about.html`, `research.html`, `publications.html`, `services.html`, `contact.html` and `404.html` (edit the generators in `tools/site_pkg/` and `content/*.json`). Also remove the "Inspect mode" footer label, and add `<noscript>` text so the homepage instrument shows real values instead of "—" without JavaScript.
  - Result (2026-12-13): Cleared all style violations across the 7 core pages (854 -> 624 site-wide), removed the Inspect mode footer button, and added precomputed nominal values and `<noscript>` text to the homepage thermal twin.
- [x] **P3 Site-wide rewrite, product pages.** Same for `lab.html`, `studio.html`, `workbench.html`, `coolops.html`, `pnn.html`, `rlvr.html`, `lawbench.html`, `diligence.html`, `impact.html`, `essays/` and `projects/`.
  - Result (2026-12-13): Cleared all style violations across all product, essay, project, and monograph pages (624 -> 316 site-wide; 0 remaining outside `workbench/`).
- [x] **P4 Site-wide rewrite, workbench.** Same for all `workbench/*.html` and their `assets/v3/tool-*.js` strings. Retitle every tool to a short sentence-case title of 8 words or fewer, and add an "Assumptions and limits" paragraph to each. After this item the P1 gate must pass with zero violations and be made blocking.
  - Result (2026-12-13): Retitled all 33 workbench pages to sentence-case titles of 8 words or fewer, added tool-specific "Assumptions and limits" sections, cleaned 17 `tool-*.js` UI strings, and enabled `STYLE_GATE_BLOCKING = True` with 0 violations across 96 HTML files.
- [x] **P5 Kerr raytracer azimuth bug.** In `assets/v3/tool-kerr-raytracer.js` (around line 214), dφ/dλ carries a spurious `um * um` factor. In Mino time it is λ/(1−μ²) + a(2r − aλ)/Δ. Fix it. Add `tests/workbench/test_kerr.py`, which checks that an equatorial Schwarzschild ray with b = 50M sweeps φ ≈ π + 4/b to within 1%, and that the Carter-constraint residual stays below a stated tolerance. Rename the "Page–Thorne" emissivity to "illustrative emissivity profile", or implement Page–Thorne properly.
  - Result (2026-12-13): Removed the spurious `um * um` factor from Mino-time `dphi/dtau` in `assets/v3/tool-kerr-raytracer.js`, renamed the disk emissivity comment to "illustrative emissivity profile", and added `tests/workbench/test_kerr.py` (5/5 tests pass, including b=50M deflection and Carter/null invariant checks < 1e-6).
- [x] **P6 Adjoint check honesty.** In `assets/v3/tool-adjoint-coldplate.js` (line ~556), print PASS only if `maxRel` is below a stated threshold (e.g. 1e-5) and FAIL otherwise. Pick FD test cells away from the γ bounds; if no valid cell exists, say so instead of reporting 0. In the LaTeX/JSON export, write "not run" when the check has not run. Add `tests/workbench/test_adjoint_coldplate.py`.
  - Result (2026-12-13): Updated `assets/v3/tool-adjoint-coldplate.js` to select interior cells away from `gamma` bounds, print PASS/FAIL against `FD_TOL = 1e-5`, report "no interior cell" if saturated, and emit "not run" in LaTeX/JSON exports before execution; added `tests/workbench/test_adjoint_coldplate.py` (3/3 tests pass).
- [x] **P7 Package claims.**
  - Remove `pip install periastra-pnn` from `pnn.html` (the package is not on PyPI), or replace it with the real install route.
  - Check every `pip install` on the site against PyPI.
  - The monorepo's `periastra-rlvr` is 0.1.0 while PyPI has 0.4.0: log this for Swapnil and do not change versions.
  - Make every CoolOps version string on the site come from `periastra_coolops.__version__` at build time. Replace the hard-coded `v0.6.1` requirement in `verify_site_py.py` with a check that the page shows the package's current version.
  - Result (2026-12-13): Verified all 4 packages on PyPI (`periastra-rlvr` 0.4.0 live, `periastra-coolops` 0.9.0 live, `periastra-pnn` 404, `periastra-guard` 404), replaced `pip install periastra-pnn` on `pnn.html` with GitHub install URL, logged `periastra-rlvr` 0.1.0 vs 0.4.0 discrepancy in `tools/autopilot-log.md`, and wired `COOLOPS_VERSION` dynamically from `periastra_coolops.__version__` across builders and `tools/verify_site_py.py`.
- [x] **P8 CI coverage.** This item may edit `.github/workflows/static.yml`, and only to add two steps: `python3 tools/verify_site_py.py` and `python3 -m unittest discover -s tests/workbench`.
  - Result (2026-12-13): Added `python3 tools/verify_site_py.py` and `python3 -m unittest discover -s tests/workbench -v` to `.github/workflows/static.yml`; all local Python gates pass.
- [x] **P9 Reference tests for existing tools.** One commit per tool: add `tests/workbench/test_<tool>.py` for each of the 32 existing workbench tools, checking one analytic limit and one invariant. Fix any tool that fails, in the same commit.
  - Result (2026-12-14): Completed independent reference tests for all 33 existing workbench tools (120/120 passing) in individual commits, fixing real bugs in FVM boundary flux closure, HTS RK4 current step alignment, Kepler angular momentum readout, OpenFOAM log 1e-4 threshold, and Z-type manifold header pressure drop.

## Queue (after all priority fixes are ticked; alternate: upgrade an existing tool, then add a new one)

- [x] **#54** HTS quench v2: 1D nonlinear quench equation with normal-zone propagation velocity. Reference: the adiabatic NZP formula.
  - Result (2026-12-14): Moved builder into `tools/site_pkg/tools/hts_quench.py`, upgraded `assets/v3/tool-hts-quench.js` to an implicit harmonic-conductivity FVM 1D nonlinear quench PDE with Wiedemann–Franz conductivity and Wilson adiabatic NZP comparison, and verified traveling-wave speed within 0.63% of exact Wilson `v_ad` and 1D enthalpy closure < 1e-3 in `tests/workbench/test_hts_quench.py`.
- [x] **#49** HBM4 stack thermal runaway: pseudo-arclength continuation of the fold. Reference: an analytic fold of a lumped model.
  - Result (2026-12-14): Moved builder into `tools/site_pkg/tools/hbm4_thermal.py`, upgraded `assets/v3/tool-hbm4-thermal.js` to Keller bordered `(K+1)x(K+1)` pseudo-arclength continuation tracing both stable and unstable branches around `det(J_T) = 0`, and verified exact 1-tier lumped Arrhenius closed-form fold (`< 1e-8` error) in `tests/workbench/test_hbm4_thermal.py`.
- [x] **#50** Neural PDE surrogates out of distribution, with and without a finite-volume conservation projection.
  - Result (2026-12-14): Added `workbench/neural-pde-ood.html` (`tools/site_pkg/tools/neural_pde_ood.py`, `assets/v3/tool-neural-pde-ood.js`) with live 18-sample RBF surrogate training, orthogonal macro-volume projection `Pi_FVM`, and split-conformal residual escalation; verified pure-diffusion quadratic limit, First-Law closure < 1e-12, and Hilbert Pythagorean contraction < 1e-12 in `tests/workbench/test_neural_pde_ood.py`.
- [x] **#51** Cosmological tensions (H₀, S₈, w₀–wₐ): FLRW distances and a Metropolis–Hastings posterior. Reference: ΛCDM distances against astropy-style closed forms.
  - Result (2026-12-14): Added `workbench/cosmo-tensions.html` (`tools/site_pkg/tools/cosmo_tensions.py`, `assets/v3/tool-cosmo-tensions.js`) computing flat CPL FLRW distances/lookback time and a 4D browser Metropolis-Hastings posterior with 68%/95% ellipses; verified EdS/de Sitter closed forms (< 1e-9 rel), Planck zero-radiation `D_C(1)=3401.26 Mpc`, Etherington duality < 1e-14, and MH Gaussian posterior recovery in `tests/workbench/test_cosmo_tensions.py`.
- [x] **#52** RLVR reward-hacking test bench against the five-gate verifier.
  - Result (2026-12-14): Moved builder into `tools/site_pkg/tools/rlvr_auditor.py`, upgraded `assets/v3/tool-rlvr-auditor.js` to execute live five-gate verification (AST token whitelist, bounded finiteness watchdog, coupled First/Second-Law zero-gate, multi-perturbation Physical IPT, and WebCrypto SHA-256 receipt), and cross-checked directly against `periastra_rlvr` `ENV_REGISTRY` (100% honest pass, 0% cheats pass) in `tests/workbench/test_rlvr_auditor.py`.
- [x] **#53** Extract the adjoint cold-plate solver into a standalone Python package. Do not publish to PyPI; Swapnil will do that.
  - Result (2026-12-14): Extracted pure-Python zero-dependency package `periastra-adjoint-cht/` (`pyproject.toml`, `README.md`, `LICENSE`, `periastra_adjoint_cht/{__init__.py,solver.py,cli.py}`, `tests/test_adjoint_cht.py`, 4/4 tests passing: 1D Darcy limit, central FD adjoint match < 1e-6, volume-constrained topology optimisation descent, and CLI JSON outputs); not published to PyPI.

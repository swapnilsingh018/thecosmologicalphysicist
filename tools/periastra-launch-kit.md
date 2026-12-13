# Periastra Labs — Stage 3 Design-Partner Outbound, Diligence Memo & Technical Launch Kit

> **Strict Honesty Policy (Non-Negotiable):** Every number below comes directly from executed, reproducible test suites in `periastra-coolops` (`v0.9.0`, `34/34` tests), `periastra-guard` (`23/23`), and `periastra-rlvr` (`6/6`). Always state `PHYSICAL_FACILITY_VALIDATED = False` and `READ_ONLY_ADVISORY` default when discussing `Periastra CoolOps`. Never claim live production data-center validation before Stage 3 finishes.

---

## 1. Stage 3 Design-Partner Outreach Emails (Ready to Send)

### Email A — Neocloud / Colocation VP Infrastructure (30-Day Zero-Write Shadow Mode)
**Subject:** Zero-write shadow thermal diagnostics for 120 kW+ DLC pods (read-only Modbus/Redfish)

Hi [Name],

I'm Swapnil Kumar Singh (computational physicist at the University of Florence and founder of Periastra Labs). I built **Periastra CoolOps (`v0.9.0`)**, a zero-dependency Python liquid-cooling digital twin and fail-closed safety filter for 100–140 kW DLC racks (GB200/GB300/MI355X).

To be upfront about where it stands: every computational Stage 1–2 gate is green (`0/10` injected faults rated healthy, `0` dew-point or slew violations across `8,760 h`, `99.04%` no-recovery 180 s pump-trip survival across `200` mismatched simulation plants, `10/10` SIL failover drills `<10 ms`), and **`physical_facility_validated` is still strictly `False`** until we run against real telemetry.

I'm looking for 2–3 Stage 3 design partners to run our **30-day strictly read-only shadow daemon** (`Modbus-TCP FC03/FC04` or `DMTF Redfish GET` only — write function codes are structurally rejected in code, zero OT writes, runs in an air-gapped Docker/systemd container):
- You get free 30-day First-Law closure auditing, biofouling Days-to-Thermal-Wall RUL forecasting, and sensor fault detection (swapped RTDs, stuck sensors, flow drift).
- You can inspect the interactive 60 FPS twin + live WebCrypto SHA-256 receipt verifier + generate a signed read-only Stage 3 onboarding pack in 2 minutes here:
  - Live Cockpit: https://www.swapnilsingh.co.in/coolops.html#physicsx-cockpit
  - 3-Min Diligence & Stage 3 Pack: https://www.swapnilsingh.co.in/diligence.html#stage3-pack

Would you or your thermal controls lead be open to a 15-minute technical walkthrough next week?

Best regards,
Swapnil Kumar Singh
Founder, Periastra Labs · Florence, Italy (CET)
https://www.swapnilsingh.co.in

---

### Email B — CDU / Cold-Plate OEM Engineering Lead (20-Point Rig Calibration)
**Subject:** Open microchannel CHT surrogate + free browser cold-plate & buffer-tank workbench

Hi [Name],

I saw [Company]'s recent work on [CDU / liquid-cooled manifold / cold plate]. We just published a suite of zero-upload, browser-native `float64` thermal-hydraulic tools (microchannel Shah–London designer + 2D CAD SVG, 288-geometry Pareto optimizer, U/Z manifold balancing solver, and 180 s surge buffer tank sizer) at:
https://www.swapnilsingh.co.in/workbench.html

Under the hood is **Periastra CoolOps (`v0.9.0`)**, our zero-dependency Python physics engine validated against Tuckerman–Pease (`6.41%` R_th, `0.63%` ΔP) and Qu–Mudawar (`29.83%` heated drag drop, `0.0` First-Law error). We are now entering **Stage 3 hardware validation** (`physical_facility_validated = False` until physical rig data is scored) and looking for a CDU or cold-plate lab willing to cross-check 20+ operating points (under mutual NDA, zero IP transfer required).

In exchange, we deliver a calibrated digital twin + custom OpenFOAM `chtMultiRegionSimpleFoam` automation bundle for your geometry. Happy to share a 3-minute diligence link first: https://www.swapnilsingh.co.in/diligence.html

Best,
Swapnil Kumar Singh
Periastra Labs · swapnil@swapnilsingh.co.in

---

### Email C — University / National Lab Thermal & Multiphysics PI (OpenFOAM Stage 2b / Test Rig)
**Subject:** Stage 2b 30-point OpenFOAM CHT benchmark & zero-upload ASME V&V 20 GCI workbench

Dear Prof. [Name],

I'm a computational physicist at the University of Florence working on conservation-enforced physics surrogates and fail-closed thermal digital twins (`Periastra CoolOps` / `Periastra Guard`).

We just released a free, browser-local ASME V&V 20 Roache 3-Grid GCI & OpenFOAM `chtMultiRegionFoam` ZIP generator alongside a frozen 30-point Latin-Hypercube OpenFOAM validation bundle (`periastra-coolops openfoam-export-batch`):
- Air-Gapped Workbench (23 tools): https://www.swapnilsingh.co.in/workbench.html
- Due-Diligence & Verification Ledger: https://www.swapnilsingh.co.in/diligence.html

If your group runs microchannel CHT experiments or OpenFOAM liquid-cooling benchmarks, I'd welcome collaborating on an open, reproducible 30-point validation study (full co-authorship and open benchmark credit).

Warm regards,
Swapnil Kumar Singh
University of Florence · Periastra Labs

---

## 2. One-Page Grant / Pre-Seed Honest Technical Diligence Memo

### Periastra Labs — Conservation-Enforced Physics Runtime & Fail-Closed AI-DC Cooling (`v0.9.0`)

**Executive Thesis**
AI clusters moving from 30 kW air-cooled racks to 120–140 kW direct-liquid-cooled (DLC) pods (`GB200`/`GB300`/`MI355X`) face an acute control and verification bottleneck: pure ML surrogates violate conservation laws out-of-distribution (`43/200` unsafe false clearances in Soft-PINN benchmarks), while legacy BMS PID loops waste pumping/chiller power or miss creeping microchannel biofouling. Periastra Labs builds **fail-closed, zero-dependency `float64` physics engines** that enforce discrete conservation laws (`Π_FVM`), calibrated conformal safety bounds, and cryptographic SHA-256 audit receipts across four open-core modules:

| Engine | Core Guarantee (Executed & Verified) | Current Verification Stage |
|---|---|---|
| **Periastra CoolOps (`v0.9.0`)** | `0/10` faults rated healthy; `0` dew/slew violations over `8,760 h`; `99.04%` 180 s pump-trip survival across `200` mismatched sim plants; `97.45%` line coverage across 5 safety modules; `10/10` SIL failover drills `<10 ms`; `34/34` unit tests | **Stages 1–2a & 6 SIL software complete (`PHYSICAL_FACILITY_VALIDATED = False`).** Seeking Stage 2b external 3D OpenFOAM compute + Stage 3 read-only shadow telemetry partners. |
| **Periastra PNN** | Differentiable First-Law projection (`Π_FVM`) + split-conformal escalation: `0/200` unsafe false clears vs. `43/200` Soft-PINN; `7.60×10⁻¹⁵` max residual | Production Python/PyTorch surrogate engine; available for 3–6 week enterprise sprints. |
| **Periastra RLVR** | 5-Gate Physical Isomorphic Perturbation Testing (IPT) across 9 continuous-physics environments: `0/190` red-team exploits bypassing vs. `114/190` naive scalar grader; `447.6/s` mean throughput; `6/6` tests | Live on PyPI (`pip install periastra-rlvr`); TRL `GRPOTrainer` & Prime Intellect `verifiers.v1` compatible. |
| **Periastra Guard** | Double-precision MAC/Yee curl projector + Debye enthalpy Dykstra projector + SHA-256 receipts (`646` FVM runs audited, `1.26×10⁻¹³%` max leak, `23/23` tests) | Production conservation runtime & CI sidecar. |

**Organic Distribution Moat**
23 free, zero-upload, browser-native `float64` engineering tools live at `https://www.swapnilsingh.co.in/workbench.html` (ASME V&V 20 Roache GCI, OpenFOAM residual analyzer & ZIP generator, BMS First-Law auditor, Cold-Plate CAD SVG designer, 180 s Buffer Tank Sizer, RLVR red-team simulator, PINN divergence checker, Bayesian MCMC split-R̂ auditor). Zero cloud lock-in, zero telemetry egress, high bookmarkability among thermal/CFD/SciML engineers.

**Immediate 90-Day Milestones (Use of Funds / Design-Partner Scope)**
1. Execute frozen 30-point `chtMultiRegionSimpleFoam` Stage 2b batch + 3-grid Roache GCI (`MAE <= 1.0 °C`, `max <= 2.5 °C`, `GCI_fine < 1%`) via `periastra-coolops openfoam-export-batch`.
2. Deploy `periastra-coolops shadow-deploy-kit` (strictly read-only Docker/systemd) onto 2–3 live DLC sites or thermal test rigs for 30-day continuous Stage 3 validation.
3. Convert shadow sites to Stage 5 switchback M&V contracts and fixed-scope PNN/RLVR engineering sprints (`€10k–€25k+`).

---

## 3. Technical Launch Posts (Organic Engineering Distribution)

### Post 1 — Show HN / r/CFD / r/datacenter
**Title:** Show HN: 23 zero-upload, pure-float64 engineering tools in the browser (OpenFOAM, Roache GCI, AI liquid cooling, PINN divergence)

I got tired of seeing engineers upload proprietary OpenFOAM logs, BMS rack CSVs, or CFD meshes to SaaS tools just to compute a Roache 3-Grid GCI table, size a 180 s liquid-cooling buffer tank, or check if a PINN violates `∇·u = 0`.

So I built 23 pure client-side `float64` engineering tools (zero external CDN, zero server upload, shareable URL state, LaTeX/CSV/SVG/ZIP/SHA-256 exports):
- **OpenFOAM Residual Analyzer + `chtMultiRegionFoam` ZIP Generator** (pure-JS CRC-32 PKZIP in browser)
- **ASME V&V 20 Roache 3-Grid GCI & LaTeX `booktabs` Generator** (exact Celik 2008 fixed-point solver for `r21 != r32`)
- **BMS Liquid-Cooling First-Law & Biofouling Auditor** (drops local CSV, checks PG25 closure, swapped RTDs, dew-point margin, Theil–Sen RUL)
- **Microchannel Cold-Plate Designer + 2D CAD SVG** & **180 s Surge Buffer Tank Sizer**
- **Neural PDE / PINN Conservation Inspector** (exact Dykstra + Helmholtz–Hodge MAC projection)

Everything runs locally in browser memory: https://www.swapnilsingh.co.in/workbench.html
Full verification ledger & honest status (`physical_facility_validated: false` on our CoolOps pre-hardware thermal twin until Stage 3 site telemetry passes): https://www.swapnilsingh.co.in/diligence.html

Would love technical critique on the equations, edge cases, or which air-gapped CFD/thermal tool to build next.

---

### Post 2 — LinkedIn (Thermal / AI Infrastructure Audience)
**Headline:** Most AI data-center cooling software hides its physics behind black-box dashboards. We opened the math — and kept `physical_facility_validated = False` until real hardware proves it.

When racks jump to 120–140 kW (`GB200`/`GB300`/`MI355X`), two failure modes matter far more than slick UI:
1. A chiller or CDU trips and you have <180 seconds before GPU junction temperature crosses 85 °C.
2. A silent sensor fault (swapped supply/return RTDs, frozen gauge, or creeping microchannel biofouling) tricks an unguarded optimizer into writing an unsafe setpoint.

Over the past weeks, I built **Periastra CoolOps v0.9.0** (zero-dependency Python, `READ_ONLY_ADVISORY` default, `97.45%` line coverage across all 5 safety modules, `0/10` injected faults rated healthy, `0` dew-point or slew breaches over `8,760 h`, `10/10` SIL failover drills `<10 ms`) — plus an interactive 60 FPS fluid-thermal cockpit and 23 free air-gapped browser calculators (including a **180 s Surge Tank & Buffer Vessel Sizer** and **BMS First-Law CSV Auditor**).

We are NOT claiming live physical facility validation yet — that stays `False` until Stage 3 hardware & 30-day zero-write shadow telemetry passes.

If you operate a liquid-cooled AI cluster or cold-plate test rig and want to try our zero-write read-only shadow kit (Modbus FC03/04 or Redfish GET only), inspect the live cockpit & generate a signed Stage 3 onboarding pack here:
- Live 60 FPS Cockpit: https://www.swapnilsingh.co.in/coolops.html#physicsx-cockpit
- Free Air-Gapped Workbench (23 tools): https://www.swapnilsingh.co.in/workbench.html
- 3-Min Technical Diligence Room: https://www.swapnilsingh.co.in/diligence.html

---

### Post 3 — X / Twitter Thread (SciML / RLVR / Deep-Tech Audience)
1/ Pure neural PDEs fail silently out-of-distribution (`43/200` unsafe false clearances in our Soft-PINN benchmark) and scalar RL graders get reward-hacked (`114/190` exploits fooling naive graders).

So we built 4 open-core, conservation-enforced `float64` engines + 23 free zero-upload browser tools at Periastra Labs. 🧵

2/ **Periastra Guard & PNN**: Differentiable Dykstra + MAC curl projection (`Π_FVM`) enforces discrete First-Law conservation (`7.60×10⁻¹⁵` max residual) and drops unsafe false clearances to `0/200`. Try the live 3-up diff inspector right in your browser (zero upload):
https://www.swapnilsingh.co.in/workbench/pinn-checker.html

3/ **Periastra RLVR (`pip install periastra-rlvr`)**: 5-gate Physical Isomorphic Perturbation Testing across 9 continuous-physics environments cuts red-team reward hacking from `114/190` to `0/190` at `447.6 verifications/s`. Stress-test 8 exploits live + export TRL `GRPOTrainer` code:
https://www.swapnilsingh.co.in/workbench/rlvr-auditor.html

4/ **Periastra CoolOps (`v0.9.0`, pre-hardware)**: Zero-dependency AI data-center liquid cooling twin + CBF safety filter (`0/10` faults rated healthy, `0` dew-point breaches over `8,760 h`, `physical_facility_validated: false` until Stage 3 shadow telemetry passes). Drag the split-curtain on the live 60 FPS cockpit:
https://www.swapnilsingh.co.in/coolops.html#physicsx-cockpit

5/ All 23 air-gapped `float64` engineering tools (Roache GCI, OpenFOAM ZIP gen, Cold-Plate CAD SVG, 180 s Buffer Tank Sizer, Split-Conformal UQ, MCMC Split-R̂) + a live WebCrypto SHA-256 receipt verifier are free, zero-login, and run 100% locally:
https://www.swapnilsingh.co.in/workbench.html

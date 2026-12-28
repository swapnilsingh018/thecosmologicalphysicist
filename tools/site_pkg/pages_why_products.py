"""Four dedicated, product-specific, vibrant interactive 'Why Buy?' decision pages:
  - why-coolops.html       (AI Data-Center Liquid Cooling — Live 24-Hr Heatwave Water & 6-Scenario FAT Proof)
  - why-traceproof.html    (Local-First PCB Pre-Compliance — Live EMI Spectrum Auto-Fix & 34 MB Board Proof)
  - why-phyx-verifier.html (9-World Anti-Reward-Hacking RLVR — Interactive 9-World Exploit Explorer)
  - why-gridproof.html     (Grid-to-Silicon 345 kV EMT & 800VDC — Live 300 MW Load-Step Waveform Proof)
"""
from __future__ import annotations

from .pages_periastra_suite import _suite_shell

VIBRANT_WHY_STYLE = """
  <style>
    .why-aura {
      background:
        radial-gradient(ellipse 68% 45% at 14% 0%, rgba(255, 122, 69, 0.16), transparent 62%),
        radial-gradient(ellipse 58% 42% at 88% 8%, rgba(52, 211, 153, 0.14), transparent 58%);
    }
    .why-stat-strip {
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-top: 22px;
    }
    @media (max-width: 900px) { .why-stat-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .why-stat {
      background: var(--bg-card); border: 1px solid var(--border-strong); border-radius: 11px; padding: 14px 16px;
      box-shadow: var(--shadow-card);
    }
    .why-stat small { display: block; font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); }
    .why-stat strong { display: block; font-family: var(--font-mono); font-size: 1.28rem; margin-top: 4px; color: var(--jade); }
    .why-stat span { display: block; font-size: 0.82rem; color: var(--text-secondary); margin-top: 2px; }
    .why-grid { display: grid; grid-template-columns: 0.94fr 1.16fr; gap: 22px; align-items: stretch; margin-top: 20px; }
    @media (max-width: 960px) { .why-grid { grid-template-columns: 1fr; } }
    .why-panel {
      background: var(--bg-card); border: 1px solid var(--border-strong); border-radius: 14px; padding: 18px;
      box-shadow: var(--shadow-card); display: flex; flex-direction: column; justify-content: space-between; gap: 14px;
    }
    .why-kpis { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
    .why-kpi { background: var(--bg-inset); border: 1px solid var(--border-subtle); border-radius: 8px; padding: 10px 12px; }
    .why-kpi small { display: block; font-family: var(--font-mono); font-size: 0.66rem; text-transform: uppercase; color: var(--text-muted); }
    .why-kpi strong { display: block; font-family: var(--font-mono); font-size: 1.04rem; margin-top: 3px; color: var(--text-primary); }
    .why-world-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .why-world-pills button {
      background: var(--bg-inset); color: var(--text-secondary); border: 1px solid var(--border-subtle);
      border-radius: 6px; padding: 5px 9px; font-family: var(--font-mono); font-size: 0.72rem; cursor: pointer;
    }
    .why-world-pills button.active {
      background: rgba(52, 211, 153, 0.16); color: var(--jade); border-color: var(--jade); font-weight: 700;
    }
    .why-proof-box {
      background: var(--bg-inset); border-left: 3px solid var(--jade); border-radius: 0 8px 8px 0;
      padding: 12px 14px; font-size: 0.88rem; color: var(--text-secondary); line-height: 1.55;
    }
    .why-proof-box strong { color: var(--text-primary); }
    .why-trust-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-top: 18px; }
    @media (max-width: 900px) { .why-trust-grid { grid-template-columns: 1fr; } }
    .why-trust-card {
      background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: 12px; padding: 18px;
    }
    .why-trust-card h3 { margin: 0 0 8px; font-size: 1.05rem; color: var(--text-primary); }
    .why-trust-card p { margin: 0; font-size: 0.9rem; color: var(--text-secondary); line-height: 1.58; }
  </style>
"""


def build_why_coolops() -> None:
    body = VIBRANT_WHY_STYLE + """
    <section class="hero-section why-aura">
      <div class="container">
        <span class="badge-pill">Why Periastra CoolOps v3.0? · 115 / 115 Tests &amp; 6 / 6 Live OT FAT Passed</span>
        <h1>Cool AI racks with physics instead of fear.</h1>
        <p class="hero-subtitle">Most 120–180 kW liquid-cooled halls overcool coolant to 18–20 °C because operators cannot see inside cold plates or trust black-box AI. CoolOps runs a deterministic 9-domain digital twin with hard Control Barrier Functions, Ashrae 135 BACnet/IP fail-safe relinquishment, and 35,040 hours of European ERA5 proof. Software and hardware-in-the-loop verification is complete; only physical CDU hookup remains.</p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="coolops/deployment.html#pilot-request">Scope 14-Day Read-Only Pilot</a>
          <a class="btn btn-secondary" href="#coolops-heatwave">Simulate Peak-Week Water &amp; TCO</a>
          <a class="btn btn-secondary" href="coolops.html">Open CoolOps Technical Suite</a>
        </div>
        <div class="why-stat-strip">
          <div class="why-stat"><small>Full 4-Stream Value (10 MW)</small><strong>€378k–€544k /yr</strong><span>€1.89M–€2.72M over 5 years</span></div>
          <div class="why-stat"><small>Hottest-Week Water Cut</small><strong>-32.5% to -41.2%</strong><span>702k–884k L saved in peak week</span></div>
          <div class="why-stat"><small>16-Case 3D OpenFOAM Proof</small><strong>-1.86 to -6.06 °C</strong><span>165k G4 · p=1.96–2.03 · 0.17% ΔP</span></div>
          <div class="why-stat"><small>Live Multi-Protocol OT FAT</small><strong>6 / 6 Pass · 0.10 ms</strong><span>Modbus-TCP + BACnet + Redfish</span></div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="coolops-heatwave">
      <div class="container">
        <span class="eyebrow">Live 24-Hour Peak Heatwave Water &amp; 4-Stream TCO Simulator</span>
        <h2>Towns live on the hottest week. Price that one.</h2>
        <p>Watch how CoolOps extends dry-cooling hours overnight and in the morning during a real 2025 European heatwave week, cutting peak-week municipal water draw by 32.5%–41.2% while explicitly reporting the thermodynamic peak afternoon evaporative ceiling.</p>

        <div class="why-grid">
          <div class="why-panel">
            <div>
              <div class="tp-stage-bar">
                <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper)">2025 ERA5 Facility Parameters</strong>
                <button type="button" id="wcModeBtn" class="theme-toggle">Mode: Pure PUE + Water</button>
              </div>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0 6px;color:var(--text-secondary)">Facility IT Load: <strong id="wcMwLbl" style="color:var(--copper)">10 MW IT</strong>
                <input id="wcMw" type="range" min="1" max="100" step="1" value="10" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:12px 0 6px;color:var(--text-secondary)">European Climate Hub (Real 8,760-Hr ERA5)
                <select id="wcHub" style="width:100%;margin-top:6px;padding:8px 10px;border-radius:6px;background:var(--bg-inset);color:var(--text-primary);border:1px solid var(--border-subtle);font-family:var(--font-mono)">
                  <option value="bologna">Bologna (Cineca), Italy — Peak 36.9 °C</option>
                  <option value="milan">Milan, Italy — Peak 35.9 °C</option>
                  <option value="florence">Florence, Italy — Peak 38.7 °C</option>
                  <option value="frankfurt">Frankfurt, Germany — Peak 38.3 °C</option>
                </select>
              </label>
            </div>
            <div class="why-kpis">
              <div class="why-kpi"><small>Total Annual Value</small><strong id="wcTotalOut" style="color:var(--jade)">€543,942 /yr</strong></div>
              <div class="why-kpi"><small>5-Year Cumulative Value</small><strong id="wcFiveYrOut">€2,719,711</strong></div>
              <div class="why-kpi"><small>Hottest-Week Water Cut</small><strong id="wcWaterOut">-845k L (36.9%)</strong></div>
              <div class="why-kpi"><small>EU EED Return Lift / COP</small><strong id="wcCopOut">+1.4 °C (+3.2% COP)</strong></div>
            </div>
            <div class="why-proof-box" id="wcBreakOut">Electricity €394,660 · Water €56,791 · EU ETS €37,887 · EED Heat-Pump €54,604</div>
            <a class="btn btn-primary" href="coolops/deployment.html#pilot-request" style="justify-content:center">Book 14-Day Read-Only Shadow Pilot -></a>
          </div>

          <div class="why-panel">
            <div class="tp-stage-bar">
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--text-primary)">Peak-Heatwave 24-Hour Evaporative Water Replay</strong>
              <span class="pill-pass">0 / 35,040 Thermal Breaches</span>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="wcHeatwaveCv" aria-label="Animated 24-hour heatwave evaporative water draw comparison between fixed BMS and CoolOps" style="width:100%;height:290px;display:block"></canvas>
            </div>
            <div class="why-proof-box">
              <strong>Why MEP engineers trust this curve:</strong> During cooler overnight and morning heatwave hours, floating coolant safely to 27–29 °C keeps dry coolers active and shaves 32%–41% off peak-week water volume. At the single hottest 38.7 °C afternoon hour, CoolOps reports the true ~19.5 m3/hr evaporative ceiling without hiding physics.
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <span class="eyebrow">Live Multi-Protocol Hardware-in-the-Loop FAT Evidence</span>
        <h2>Six real-packet commissioning gates verified before site arrival.</h2>
        <p>Every gate below executes live over real TCP Modbus-TCP, UDP Ashrae 135 BACnet/IP, and HTTP Redfish sockets and emits a SHA-256 signed Factory Acceptance Test certificate.</p>
        <div style="overflow-x:auto;margin-top:16px">
          <table class="data-tbl">
            <thead>
              <tr><th>FAT Gate</th><th>Real-Time Failure / Protocol Scenario</th><th>Verified Physical &amp; OT Outcome</th><th>Status</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>FAT-01</strong></td><td>Modbus-TCP FC04/FC16 + BACnet/IP Priority-8 + Redfish closed loop</td><td>0.00 °C readback delta across TCP/UDP/HTTP in 7.9 ms</td><td><span class="pill-pass">Pass</span></td></tr>
              <tr><td><strong>FAT-02</strong></td><td>180 s no-recovery N+1 pump trip at 100% 180 kW AI load</td><td>CBF blocked unsafe 26.5 °C (85.52 °C) and clamped to 25.5 °C (83.50 °C UCB95)</td><td><span class="pill-pass">Pass</span></td></tr>
              <tr><td><strong>FAT-03</strong></td><td>Adversarial frozen thermocouple spoof while GPU load spikes</td><td>First-law enthalpy check caught 45.9% mismatch; BACnet Priority-8 relinquished in 0.10 ms</td><td><span class="pill-pass">Pass</span></td></tr>
              <tr><td><strong>FAT-04</strong></td><td>PLC network partition and dead-man watchdog timeout</td><td>Ashrae 135 NULL relinquish sent in 0.24 ms; native BMS Priority-16 (22.0 °C) resumed</td><td><span class="pill-pass">Pass</span></td></tr>
              <tr><td><strong>FAT-05</strong></td><td>Flash 92% RH humid front (26.58 °C dew-point surge)</td><td>Unsafe 24.0 °C command blocked; 29.1 °C condensation-free floor enforced over BACnet</td><td><span class="pill-pass">Pass</span></td></tr>
              <tr><td><strong>FAT-06</strong></td><td>IEC 62443 replay attack, forged 42 °C HMAC &amp; WAL chain</td><td>Replay and forged writes blocked; SHA-256 SQLite WAL chain verified intact</td><td><span class="pill-pass">Pass</span></td></tr>
            </tbody>
          </table>
        </div>
        <div class="why-trust-grid">
          <div class="why-trust-card"><h3>Stanford 1981 &amp; Purdue 2002 Lab Parity</h3><p>Correlated zero-tuning against Tuckerman &amp; Pease (1981, IEEE EDL Case 3: <strong>8.19% R_th</strong>, <strong>6.16% ΔP</strong>) and Qu &amp; Mudawar (2002, Purdue 21-ch copper sink: <strong>0.0</strong> First-Law error), plus OpenFOAM 30-pt LHS (<strong>0.225 °C MAE</strong>).</p></div>
          <div class="why-trust-card"><h3>Adelaide 2001 Water Hammer &amp; Soak</h3><p>Matched Bergant, Simpson &amp; Vitkovsky (2001, Adelaide 37.23 m copper pipe) Joukowsky surge to <strong>0.03%</strong> (<code>733.5</code> vs <code>733.7 kPa</code>, CFL = 1.0), plus 5,000-cycle zero-leak soak and 0/2,000 unsafe CBF trials.</p></div>
          <div class="why-trust-card"><h3>Read-Only Day-1 Shadow Commissioning</h3><p>Deploys strictly read-only on an on-prem jumpbox first (zero writes to your CDU). Operators verify shadow savings and alarms for 14 days before enabling bounded supervision.</p></div>
        </div>
        <div class="why-panel" style="margin-top:20px">
          <div class="tp-stage-bar">
            <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper)">CoolOps v3.0 · Quantum-to-MW Phonon BTE, Kapitza &amp; Graded Cold-Plate Adjoint</strong>
            <span class="pill-pass">18.5 ms ROM · 3D OpenFOAM Verified</span>
          </div>
          <p style="font-size:0.86rem;color:var(--text-secondary);margin:0 0 12px">Unifies nanoscale Debye-Callaway silicon phonon Knudsen suppression (73.76 vs 123.4 W/mK, Kn=0.505), DMM Kapitza boundaries (47.65 nK·m2/W), and Polder-van Hove near-field TIM void boost (15.68x) with a 24-station spatially graded microchannel adjoint optimizer cutting peak GPU/HBM4 junction temperature by 5.83 °C in the 18.5 ms ROM and 4.23 °C in full 3D conjugate OpenFOAM v2406.</p>
          <img src="assets/periastra-suite/coolops_04_quantum_adjoint_v3.png?v=20261225r2" alt="Periastra CoolOps v3.0 Quantum-to-MW Phonon BTE and 24-station graded microchannel adjoint workstation capture" loading="lazy" style="width:100%;border-radius:8px;border:1px solid var(--border-subtle)"/>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="openfoam-3d-proof">
      <div class="container">
        <span class="eyebrow">ASME V&amp;V 20-2009 Independent 16-Case 3D CFD Verification · ESI-OpenCFD OpenFOAM v2406</span>
        <h2>Sixteen independent 3D OpenFOAM v2406 cold-plate simulations.</h2>
        <p>To settle every computational objection on a 55.0 × 55.0 mm, 98-channel OFHC copper cold plate (p = 0.56 mm, H_ch = 2.60 mm, t_base = 1.20 mm), we executed 16 independent 3D multi-region OpenFOAM v2406 simulations: 4-grid ASME V&amp;V 20 convergence up to 165,312 cells (4-rank MPI, exact 2nd-order p = 1.96–2.03, 0.80% ΔP GCI, 0.17% ROM graded ΔP parity), equal-ΔP and equal-pumping-power matched-cost controls, NIST nonlinear temperature-dependent liquid water, 2,400 W Rubin-Ultra warm-water overload, and real 3D transient <code>chtMultiRegionFoam</code> 50% N+1 CDU pump failure.</p>

        <div style="overflow-x:auto;margin-top:16px">
          <table class="data-tbl">
            <thead>
              <tr><th>3D OpenFOAM v2406 Physical Regime</th><th>Mesh Cells</th><th>Uniform Baseline</th><th>CoolOps v3 Graded</th><th>Verified Advantage</th><th>Conservation / Rigor</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Equal-Flow G4_ultra</strong> (1.6 kW, 3.8 LPM, 28 °C)</td><td><strong>165,312</strong></td><td>54.438 °C (4.97 kPa)</td><td><strong>50.193 °C</strong> (9.67 kPa)</td><td><strong>-4.245 °C</strong></td><td>p=1.96–2.03 · 0.17% ROM ΔP</td></tr>
              <tr><td><strong>Control #1: Equal-ΔP Narrow</strong> (w=0.2373 mm)</td><td>46,656</td><td>52.037 °C (9.66 kPa)</td><td><strong>50.176 °C</strong> (9.59 kPa)</td><td><strong>-1.861 °C</strong></td><td>0.67% lower ΔP · 0.002% 1st-Law</td></tr>
              <tr><td><strong>Control #2: Equal-Pump Boosted</strong> (+38.2% Flow)</td><td>46,656</td><td>52.798 °C (0.6082 W)</td><td><strong>50.176 °C</strong> (0.6077 W)</td><td><strong>-2.622 °C</strong></td><td>0.08% W_hyd match · 0.003% 1st-Law</td></tr>
              <tr><td><strong>NIST Temp-Dependent Water</strong> (1.6 kW, 28 °C)</td><td>46,656</td><td>54.192 °C (5.07 kPa)</td><td><strong>50.082 °C</strong> (9.73 kPa)</td><td><strong>-4.111 °C</strong></td><td>0.0013% 1st-Law · &lt;0.10% NIST fit</td></tr>
              <tr><td><strong>2,400 W Rubin-Ultra Overload</strong> (127 W/cm2, 32 °C)</td><td>46,656</td><td>71.012 °C (4.50 kPa)</td><td><strong>64.956 °C</strong> (8.57 kPa)</td><td><strong>-6.057 °C</strong></td><td>20.0 °C below 85 °C · 0.005% 1st-Law</td></tr>
              <tr><td><strong>3D Transient N+1 50% Pump Trip</strong> (t = 0 → 4.0 s)</td><td>15,552</td><td>59.429 °C (+5.01 °C)</td><td><strong>55.003 °C</strong> (+4.81 °C)</td><td><strong>-4.426 °C</strong></td><td><span class="pill-pass">30.0 °C below 85 °C</span></td></tr>
            </tbody>
          </table>
        </div>

        <div class="shot-grid" style="margin-top:20px">
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/openfoam-v3/fig1_3d_openfoam_axial_profiles.png?v=20261227r1" data-lightbox-title="Independent 3D OpenFOAM v2406 Axial T_j(x) &amp; Matched-Cost Controls" data-lightbox-cap="165,312-cell G4_ultra and 46,656-cell matched-cost control comparison across Uniform, Equal-Pump, Equal-dP, and CoolOps v3 Adjoint-Graded cold plates.">
            <img src="assets/coolops-v2/openfoam-v3/fig1_3d_openfoam_axial_profiles.png?v=20261227r1" alt="Independent 3D OpenFOAM v2406 axial silicon junction temperature profiles and equal-pressure-drop and equal-pumping-power matched-cost controls" loading="lazy"/>
            <div class="shot-meta">
              <h3>1. 3D Axial T_j(x) &amp; Equal-ΔP / Equal-Pump Controls</h3>
              <p>CoolOps v3 graded channels beat equal-pumping-power boosted flow by 2.62 °C (0.08% W_hyd match) and equal-ΔP narrow channels by 1.86 °C at 0.67% lower pressure drop. Click to inspect full figure.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/openfoam-v3/fig2_asme_vv20_gci_convergence.png?v=20261227r1" data-lightbox-title="4-Grid ASME V&amp;V 20-2009 Exact 2nd-Order Convergence &amp; Conservation" data-lightbox-cap="4-grid refinement (4,608 to 165,312 cells) yields exact 2nd-order p = 1.96-2.03, 0.80% dP GCI, 1.008 asymptotic ratio, 0.17% ROM graded dP parity, and <0.04% First-Law error across all 14 steady runs.">
            <img src="assets/coolops-v2/openfoam-v3/fig2_asme_vv20_gci_convergence.png?v=20261227r1" alt="ASME V&amp;V 20-2009 four-grid Roache GCI convergence and 14-run First-Law energy conservation scorecard in OpenFOAM v2406" loading="lazy"/>
            <div class="shot-meta">
              <h3>2. 4-Grid Exact 2nd-Order GCI (4.6k → 165.3k Cells)</h3>
              <p>Observed hydrodynamic order p = 1.96–2.03, asymptotic ratios 1.008–1.009, 0.80% ΔP GCI, 0.031% thermal GCI, and 0.17% ROM graded ΔP parity across 14 steady 3D runs.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/openfoam-v3/fig3_terminal_extreme_stress_and_transient.png?v=20261227r1" data-lightbox-title="NIST Variable-Property Water, 2,400 W Rubin-Ultra &amp; Real 3D Transient N+1 Trip" data-lightbox-cap="CoolOps v3 graded cold plate achieves -4.11 C with NIST variable-property water, -6.06 C under 2,400 W warm-water overload, and -4.43 C during a real 3D transient 50% N+1 pump failure.">
            <img src="assets/coolops-v2/openfoam-v3/fig3_terminal_extreme_stress_and_transient.png?v=20261227r1" alt="NIST variable-property liquid water, 2400 W Rubin-Ultra overload, and real 3D transient OpenFOAM N+1 pump-trip validation" loading="lazy"/>
            <div class="shot-meta">
              <h3>3. NIST VarProp, 2,400 W Overload &amp; 3D Transient N+1</h3>
              <p>Holds -6.06 °C under 2,400 W (126.9 W/cm2, 32 °C warm water) with 20.0 °C margin below 85 °C, and -4.43 °C during a live transient 3D 50% CDU pump failure.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/openfoam-v3/fig4_3d_openfoam_internal_field_slices.png?v=20261227r1" data-lightbox-title="True Cell-by-Cell 3D OpenFOAM 165,312-Cell Internal Field Slices" data-lightbox-cap="Extracted directly from OpenFOAM v2406 cell centers (Cx, Cy, Cz, T, U): X-Z conjugate copper+water temperature, X-Y mid-channel 2.42 m/s adjoint throat jet acceleration, and Y-Z hotspot cross-section isotherms.">
            <img src="assets/coolops-v2/openfoam-v3/fig4_3d_openfoam_internal_field_slices.png?v=20261227r1" alt="True cell-by-cell 3D OpenFOAM v2406 165312-cell internal temperature and velocity cross-section slices comparing Uniform and CoolOps Graded cold plates" loading="lazy"/>
            <div class="shot-meta">
              <h3>4. Cell-by-Cell 3D OpenFOAM Internal Field Slices</h3>
              <p>Directly plotted from 165,312 solved cell centers: X–Z copper+water temperature, X–Y laminar jet acceleration (1.33 → 2.42 m/s through the 0.1558 mm pinch), and Y–Z hotspot isotherms.</p>
            </div>
          </div>
        </div>

        <div class="why-proof-box" style="margin-top:18px">
          <strong>ROM vs. 3D CHT Disclosure &amp; Hardware Next Step:</strong> Full 3D axial copper conduction smooths sharp axial gradients relative to the 18.5 ms 1D-axial ROM (-4.25 °C in 165k-cell 3D OpenFOAM vs. -5.83 °C in ROM; 0.17% graded ΔP error at ~30,000x speedup). Physical bench validation on a machined 55 × 55 mm graded copper plate remains the sole remaining hardware step (<code>PHYSICAL_FACILITY_VALIDATED = False</code>). Every case script, Docker runner, and SHA-256 manifest is downloadable below.
        </div>

        <div class="hero-cta-row">
          <a class="btn btn-primary" href="assets/coolops-v2/openfoam-v3/Periastra_CoolOps_v3_3D_OpenFOAM_CHT_Validation_Pack.tar.gz" download>Download 16-Case OpenFOAM v2406 Pack (2.5 MB .tar.gz)</a>
          <a class="btn btn-secondary" href="assets/coolops-v2/openfoam-v3/openfoam_3d_cht_terminal_results.json" target="_blank" rel="noopener">Inspect Raw 16-Case JSON Manifest</a>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="real-hpc-proof">
      <div class="container">
        <span class="eyebrow">Direct Zero-Shot First-Principles Validation · 5 Real Public HPC &amp; Lab Archives (Zero ML / Zero Training)</span>
        <h2>Replayed directly on five real supercomputer and lab archives.</h2>
        <p>Beyond synthetic bursts and 3D OpenFOAM, Periastra CoolOps v3.0.0 (<code>d7b86ef</code>) runs directly from <strong>Row 1 with zero model training</strong> across five SHA-256 verified public datasets: <strong>Cineca Marconi100</strong> (Bologna · <code>10.5281/zenodo.7588815</code>), <strong>ORNL Exascale HPC</strong> (Oak Ridge · <code>10.6084/m9.figshare.24391240.v4</code>, full 2023 year), <strong>NREL / NLR ESIF</strong> (Golden, CO · <code>10.7799/3015212</code>, full 2024 year), <strong>MIT Supercloud</strong> (100 ms <code>nvidia-smi</code> AI training bursts · <code>399,373</code> rows), and <strong>RISE Sweden / ZutaCore HyperCool</strong> two-phase direct-to-chip lab (<code>10.5281/zenodo.23237930</code> · <code>2,036</code> bench rows). Every single run stayed locked in <code>READ_ONLY_ADVISORY</code> (<code>writes_issued = 0</code>) with <strong>0 thermal/dew/Ledinegg breaches</strong>.</p>

        <div class="why-panel" id="realHpcLivePlayer" data-stream-url="assets/coolops-v2/real-hpc-v3/real_hpc_replay_stream.json?v=20261228r3" style="margin-top:18px">
          <div class="tp-stage-bar" style="flex-wrap:wrap;gap:10px">
            <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper)">Live Real-Time Replay · CoolOps v3.0.0 Direct Zero-Shot Physics Stream (5 Archives)</strong>
            <span id="rhStatusPill" class="pill-pass">Safe Advisory · writes=0</span>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin:10px 0 12px">
            <div style="display:flex;flex-wrap:wrap;gap:6px">
              <button type="button" class="btn btn-secondary active" data-hpc-tab="marconi100" style="padding:6px 11px;font-size:0.78rem">1. Cineca Marconi100</button>
              <button type="button" class="btn btn-secondary" data-hpc-tab="frontier" style="padding:6px 11px;font-size:0.78rem">2. ORNL Exascale (2023)</button>
              <button type="button" class="btn btn-secondary" data-hpc-tab="nrel" style="padding:6px 11px;font-size:0.78rem">3. NREL ESIF (2024)</button>
              <button type="button" class="btn btn-secondary" data-hpc-tab="mit_supercloud" style="padding:6px 11px;font-size:0.78rem">4. MIT Supercloud 100 ms</button>
              <button type="button" class="btn btn-secondary" data-hpc-tab="rise_zutacore" style="padding:6px 11px;font-size:0.78rem">5. RISE Two-Phase Lab</button>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center">
              <button type="button" id="realHpcPlayBtn" class="btn btn-primary" style="padding:6px 12px;font-size:0.8rem">Pause Live Replay</button>
              <button type="button" id="realHpcSpeedBtn" class="btn btn-secondary" style="padding:6px 12px;font-size:0.8rem">1× Speed</button>
            </div>
          </div>
          <div id="rhHeadline" style="font-family:var(--font-mono);font-size:0.75rem;color:var(--text-secondary);margin-bottom:8px">Loading real supercomputer telemetry stream…</div>
          <div style="width:100%;border-radius:10px;overflow:hidden;border:1px solid rgba(255,138,61,0.38);background:#070B14;box-shadow:0 12px 32px rgba(0,0,0,0.45),0 0 24px rgba(34,211,238,0.08)">
            <canvas id="realHpcCanvas" aria-label="Real-time direct zero-shot CoolOps physics telemetry replay across Cineca Marconi100, ORNL Exascale HPC, NREL ESIF, MIT Supercloud 100 ms, and RISE ZutaCore Two-Phase Lab" style="width:100%;height:340px;display:block"></canvas>
          </div>
          <div style="display:flex;align-items:center;gap:12px;margin-top:10px">
            <input type="range" id="realHpcScrub" min="0" max="179" value="0" aria-label="Scrub real supercomputer timeline" style="flex:1;accent-color:#FF8A3D"/>
            <span id="rhTimeLbl" style="font-family:var(--font-mono);font-size:0.74rem;color:var(--text-muted);white-space:nowrap">Frame 1/180</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin-top:12px">
            <div style="padding:11px 13px;border-radius:8px;border:1px solid rgba(34,211,238,0.28);background:linear-gradient(145deg,rgba(15,23,42,0.92),rgba(7,11,20,0.95))">
              <div id="rhKpi1Lbl" style="font-size:0.72rem;color:#94A3B8;font-family:var(--font-mono)">Measured Rack Load</div>
              <div id="rhKpi1Val" style="font-size:1.12rem;font-weight:700;color:#22D3EE;margin-top:3px">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid rgba(167,139,250,0.28);background:linear-gradient(145deg,rgba(15,23,42,0.92),rgba(7,11,20,0.95))">
              <div id="rhKpi2Lbl" style="font-size:0.72rem;color:#94A3B8;font-family:var(--font-mono)">Measured Silicon / Water</div>
              <div id="rhKpi2Val" style="font-size:1.12rem;font-weight:700;color:#F8FAFC;margin-top:3px">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid rgba(255,138,61,0.35);background:linear-gradient(145deg,rgba(15,23,42,0.92),rgba(7,11,20,0.95))">
              <div id="rhKpi3Lbl" style="font-size:0.72rem;color:#94A3B8;font-family:var(--font-mono)">CoolOps Direct Physics</div>
              <div id="rhKpi3Val" style="font-size:1.12rem;font-weight:700;color:#FF8A3D;margin-top:3px">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid rgba(16,185,129,0.32);background:linear-gradient(145deg,rgba(15,23,42,0.92),rgba(7,11,20,0.95))">
              <div id="rhKpi4Lbl" style="font-size:0.72rem;color:#94A3B8;font-family:var(--font-mono)">Advisory / Pod PUE</div>
              <div id="rhKpi4Val" style="font-size:1.12rem;font-weight:700;color:#10B981;margin-top:3px">—</div>
            </div>
          </div>
        </div>

        <div style="overflow-x:auto;margin-top:18px">
          <table class="data-tbl">
            <thead>
              <tr><th>Public HPC / Lab Archive</th><th>Real Steps Run</th><th>Full Direct Zero-Shot Stats / Closure</th><th>CoolOps Optimization / Physics Result</th><th>Safety &amp; Runtime</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Cineca Marconi100</strong><br/><code>10.5281/zenodo.7588815</code></td><td><strong>357 / 357</strong><br/>(36 nodes, 144 V100s)</td><td>GPU: <strong>2.30 °C MAE</strong> · 2.58 RMSE · 3.78 p95 · R² 0.944<br/>HBM2: <strong>1.33 °C MAE</strong> · 1.86 RMSE · R² 0.967 · 1st-Law 8.99e-16</td><td>Zero training, zero flow meter · T_sup 20.9–30.5 °C</td><td><span class="pill-pass">357/357 Pass</span> · 8.94 ms</td></tr>
              <tr><td><strong>ORNL Exascale HPC (2023)</strong><br/><code>10.6084/m9.figshare.24391240</code></td><td><strong>8,268 / 8,268 hrs</strong><br/>(49,677 10-min rows)</td><td><strong>1.23%</strong> median PG35 First-Law closure across 49,677 real rows (0.76–27.7 MW)</td><td><strong>+2.25 °C</strong> lift · Hybrid-chiller replay: <strong>-44.6%</strong> net (Chiller -97.8% = +131.7%, Pump -23.6%, Fan -8.1%)*</td><td><span class="pill-pass">8,268/8,268 Pass</span> · 8.47 ms</td></tr>
              <tr><td><strong>NREL / NLR ESIF (2024)</strong><br/><code>10.7799/3015212</code></td><td><strong>8,490 / 8,490 hrs</strong><br/>(-22.5 to +36.7 °C)</td><td>Standalone measured: <strong>2,668 kW</strong> IT, <strong>41.2 kW</strong> pump, <strong>1.84%</strong> liq. overhead, PUE <strong>1.085</strong> (1.036 win. / 1.093 sum.)</td><td>Pod PUE <strong>1.0212</strong> · 0 dew / 0 thermal violations across full Colorado year</td><td><span class="pill-pass">8,490/8,490 Pass</span> · 8.79 ms</td></tr>
              <tr><td><strong>MIT Supercloud (100 ms AI)</strong><br/><code>dcc.mit.edu · AWS Open Data</code></td><td><strong>1,860 ODE steps</strong><br/>(399,373 100 ms rows)</td><td>V100 datasheet ODE (dt=0.1 s, 0 ML): <strong>R² 0.838</strong> · <strong>3.41 °C MAE</strong> · 1st-Law <strong>3.01e-12</strong></td><td>Solved 186 s burst (+159.3 W/s ramp) in <strong>11.02 ms</strong> (<strong>5.92 µs/step</strong>)</td><td><span class="pill-pass">62/62 Pass</span> · 8.71 ms</td></tr>
              <tr><td><strong>RISE / ZutaCore Two-Phase Lab</strong><br/><code>10.5281/zenodo.23237930</code></td><td><strong>728 2-Phase + 1,308 Air</strong><br/>(18 CPUs · 25/35/45 °C)</td><td>Real lab CPU drop: <strong>-21.7 °C</strong> (25°), <strong>-17.6 °C</strong> (35°), <strong>-24.4 °C</strong> (45 °C inlet)</td><td>Domain 1 Kandlikar CHF <strong>209 W/cm²</strong> · min DNBR <strong>18.92</strong> · <strong>0/728</strong> Ledinegg</td><td><span class="pill-pass">728/728 Pass</span> · 27.5 µs</td></tr>
            </tbody>
          </table>
        </div>

        <div class="shot-grid" style="margin-top:20px">
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/real-hpc-v3/fig1_marconi100_direct_zeroshot_silicon.png?v=20261228r3" data-lightbox-title="Cineca Marconi100 (Bologna) — Direct Zero-Shot Physics vs. Real V100 Silicon" data-lightbox-cap="357 real 5-min timesteps across 36 active Bologna GPU nodes (144 NVIDIA V100 GPUs): 2.30 C GPU MAE (R2=0.944, p95=3.78 C) and 1.33 C HBM2 MAE (R2=0.967) directly from Row 1 with zero training.">
            <img src="assets/coolops-v2/real-hpc-v3/fig1_marconi100_direct_zeroshot_silicon.png?v=20261228r3" alt="Cineca Marconi100 Bologna real V100 GPU and HBM2 temperatures compared against CoolOps v3.0 direct zero-shot first-principles physics" loading="lazy"/>
            <div class="shot-meta">
              <h3>1. Cineca Marconi100 — Zero-Shot Silicon Parity</h3>
              <p>Tracks real Bologna V100 bursts (32 → 78 °C) from Row 1: 2.30 °C GPU MAE (R²=0.944, p95=3.78 °C) and 1.33 °C HBM2 MAE (R²=0.967). Click to enlarge.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/real-hpc-v3/fig2_frontier_2023_full_year_replay.png?v=20261228r3" data-lightbox-title="ORNL Exascale HPC 2023 — 8,268 Active Hours &amp; Exact Pump-vs-Chiller Split" data-lightbox-cap="Full-year 2023 Oak Ridge exascale telemetry replay: +2.25 C safe warm-water lift, 1.23% PG35 First-Law closure across 49,677 rows, and exact 100% additive Pump-vs-Chiller-vs-Fan breakdown.">
            <img src="assets/coolops-v2/real-hpc-v3/fig2_frontier_2023_full_year_replay.png?v=20261228r3" alt="Oak Ridge exascale 2023 full-year coolant supply temperature optimization and 49,677-row First-Law waste-heat conservation proof" loading="lazy"/>
            <div class="shot-meta">
              <h3>2. ORNL Exascale 2023 — Full-Year &amp; Pump/Chiller Split</h3>
              <p>All 8,268 active hours safe (8.47 ms/hr), 1.23% PG35 First-Law closure on 49,677 rows, with exact 100% Chiller/Pump/Fan decomposition disclosed below.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/real-hpc-v3/fig3_nrel_esif_2024_climate_and_scorecard.png?v=20261228r3" data-lightbox-title="NREL / NLR ESIF Full 2024 Year &amp; Standalone Facility Benchmark" data-lightbox-cap="Full 2024 NREL ESIF replay (-22.5 to +36.7 C Colorado climate): standalone measured PUE 1.085 (winter 1.036 vs summer 1.093), 1.84% liquid+pump overhead, 0/8,490 dew violations.">
            <img src="assets/coolops-v2/real-hpc-v3/fig3_nrel_esif_2024_climate_and_scorecard.png?v=20261228r3" alt="NREL ESIF full 2024 outdoor climate replay and unified CoolOps v3.0 latency and safety scorecard" loading="lazy"/>
            <div class="shot-meta">
              <h3>3. NREL ESIF 2024 — Standalone Facility &amp; Climate</h3>
              <p>Zero condensation across 8,490 consecutive Colorado hours (-22.5 to +36.7 °C); standalone measured liquid+pump overhead 1.84%, PUE 1.0850.</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/real-hpc-v3/fig4_mit_supercloud_100ms_transient_ode.png?v=20261228r3" data-lightbox-title="MIT Supercloud 100 ms AI GPU Bursts — CoolOps Crank-Nicolson ODE" data-lightbox-cap="1,860 Crank-Nicolson ODE steps (dt=0.1 s) over a real +159.3 W/s AI training power burst solved in 11.02 ms (5.92 us/step), 3.01e-12 1st-Law error, R2=0.838 with zero ML fitting.">
            <img src="assets/coolops-v2/real-hpc-v3/fig4_mit_supercloud_100ms_transient_ode.png?v=20261228r3" alt="MIT Supercloud 100 ms real AI GPU power burst compared against CoolOps v3.0 Crank-Nicolson transient ODE" loading="lazy"/>
            <div class="shot-meta">
              <h3>4. MIT Supercloud 100 ms — Fast Transient ODE</h3>
              <p>Solves 1,860 100 ms steps across a +159.3 W/s real AI training burst in 11.02 ms (5.92 µs/step, 1st-Law 3.01e-12, R²=0.838, 0 ML).</p>
            </div>
          </div>
          <div class="shot-card" data-lightbox-src="assets/coolops-v2/real-hpc-v3/fig5_rise_zutacore_twophase_lab.png?v=20261228r3" data-lightbox-title="RISE Sweden / ZutaCore HyperCool Two-Phase Lab — Domain 1 Boiling Gate" data-lightbox-cap="2,036 real laboratory rows (18 server CPUs at 25/35/45 C inlet): -24.4 C CPU drop at 45 C inlet, CoolOps Domain 1 Kandlikar CHF 209 W/cm2, min DNBR 18.92, 0/728 Ledinegg instabilities in 27.5 us/step.">
            <img src="assets/coolops-v2/real-hpc-v3/fig5_rise_zutacore_twophase_lab.png?v=20261228r3" alt="RISE Sweden ZutaCore HyperCool two-phase direct-to-chip laboratory cooling drop and CoolOps Domain 1 Kandlikar DNBR verification" loading="lazy"/>
            <div class="shot-meta">
              <h3>5. RISE / ZutaCore Lab — Two-Phase Boiling Gate</h3>
              <p>Verified across 2,036 real lab rows (-24.4 °C CPU drop at 45 °C inlet): Kandlikar CHF 209 W/cm², min DNBR 18.92, 0/728 Ledinegg instabilities (27.5 µs/step).</p>
            </div>
          </div>
        </div>

        <div class="why-proof-box" style="margin-top:18px">
          <strong>*Pump-vs-Chiller &amp; Hardware Boundary Disclosure:</strong> In the ORNL 2023 hybrid-chiller rack replay (19,382 → 10,739 kWh/rack-yr, -44.59% net), <strong>100%+ of net savings came from mechanical chiller trim elimination (-97.81%, +131.67% share)</strong> via +2.25 °C supply elevation, partially offset by higher pump flow (-23.55% share) and dry-cooler fan (-8.12% share). Real ORNL Exascale uses chiller-free cooling towers, so mechanical chiller savings apply strictly to chilled-water / hybrid-chiller AI plants. All five archives are passive offline replays (<code>writes_issued = 0</code>; <code>PHYSICAL_FACILITY_VALIDATED = False</code>); live hardware sign-off remains gated on physical benchtop testing and Stage-3 read-only CDU shadow pilots.
        </div>

        <div class="hero-cta-row">
          <a class="btn btn-primary" href="assets/coolops-v2/real-hpc-v3/real_hpc_5dataset_diligence_proof.json" target="_blank" rel="noopener">Inspect SHA-256 5-Dataset Diligence Proof JSON (d23b7585…)</a>
          <a class="btn btn-secondary" href="coolops/validation.html#real-hpc-proof">Open Full Validation Dossier</a>
        </div>
      </div>
    </section>
    """
    _suite_shell(
        "why-coolops.html",
        "Why Periastra CoolOps? — Peak-Week Water, 6-Scenario OT FAT & EED TCO",
        "Why data-center operators and MEP engineers deploy Periastra CoolOps v3.0: live 24-hr heatwave water simulator, 6/6 Modbus/BACnet/Redfish HIL FAT proof, 5-archive real HPC and lab validation (Marconi100, ORNL Exascale, NREL ESIF, MIT Supercloud 100 ms, RISE ZutaCore Two-Phase), OpenFOAM v2406, and €378k-€544k/yr 4-stream value per 10 MW.",
        "Why CoolOps?",
        "115 / 115 Verified · 6 / 6 Live OT FAT",
        "why",
        "assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png",
        "logo-coolops.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/why-products-live.js?v=20261224r2"></script>\n  <script defer src="assets/coolops-v2/real-hpc-live.js?v=20261228r3"></script>',
        why_href="why-coolops.html",
        why_label="Why CoolOps",
    )


def build_why_traceproof() -> None:
    body = VIBRANT_WHY_STYLE + """
    <section class="hero-section why-aura">
      <div class="container">
        <span class="badge-pill">Why Periastra TraceProof v3.0? · 22 / 22 Tests · 34 MB 8L PCB in 677 ms</span>
        <h1>Stop paying €14,000 per failed EMC chamber spin.</h1>
        <p class="hero-subtitle">Legacy SI/PI suites cost €40k–€70k per year and take hours to mesh. Cloud tools violate client NDA rules. TraceProof compiles locally in C++20 and Apple Metal GPU, ingests real KiCad 8/9/10 and Altium IPC-2581 boards in under one second, cross-checks AC PDN against Berkeley ngspice-47, and outputs exact stitching-via patches and signed client PDF reports.</p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="contact.html?preset=traceproof-sprint#inquire">Book €1,000 72-Hr Pre-Compliance Review</a>
          <a class="btn btn-secondary" href="#tp-emi-live">Test Live EMI Auto-Fix Recovery</a>
          <a class="btn btn-secondary" href="traceproof.html">Open TraceProof OS Page</a>
        </div>
        <div class="why-stat-strip">
          <div class="why-stat"><small>34 MB 8-Layer Production PCB</small><strong>677 ms Solve</strong><span>Antmicro Jetson Orin · 12,461 tracks</span></div>
          <div class="why-stat"><small>Verified Auto-Fix Recovery</small><strong>+50.0 dB EMI</strong><span>-41.9 dB Fail to +8.1 dB Pass</span></div>
          <div class="why-stat"><small>Gen-3 Prager-Synge Speedup</small><strong>43.3x · C = 1.000</strong><span>div 2.2e-16 · 100% containment</span></div>
          <div class="why-stat"><small>Causal S-Param Passivity</small><strong>16 / 16 Sweeps</strong><span>max |S11|^2+|S21|^2 &lt;= 1.000</span></div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="tp-emi-live">
      <div class="container">
        <span class="eyebrow">Live Radiated EMI Recovery &amp; Hardware Team ROI Simulator</span>
        <h2>Catch split-plane radiation before copper goes to fab.</h2>
        <p>Toggle between a 6 mm ground-plane return-path split (-41.9 dB fail) and TraceProof's automated stitching-via and low-ESL decoupling patch (+8.1 dB pass), then model your team's annual EMC respin avoidance.</p>

        <div class="why-grid">
          <div class="why-panel">
            <div>
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper);display:block;margin-bottom:10px">Hardware Team Respin &amp; License Calculator</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Boards taped out / year: <strong id="wtBoardsLbl" style="color:var(--copper)">8 boards/yr</strong>
                <input id="wtBoards" type="range" min="2" max="40" step="1" value="8" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Cost per EMC respin (fab + lab): <strong id="wtCostLbl" style="color:var(--copper)">€14k / respin</strong>
                <input id="wtCost" type="range" min="5" max="45" step="1" value="14" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">First-spin EMC failure rate: <strong id="wtFailLbl" style="color:var(--copper)">45% spin-1 fail</strong>
                <input id="wtFail" type="range" min="15" max="75" step="5" value="45" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>
            <div class="why-kpis">
              <div class="why-kpi"><small>Avoided Respin Loss / Yr</small><strong id="wtSaveOut" style="color:var(--jade)">€39,312 /yr</strong></div>
              <div class="why-kpi"><small>Schedule Recovered</small><strong id="wtWeeksOut">13 eng weeks</strong></div>
              <div class="why-kpi"><small>vs. €55k Legacy Seat</small><strong id="wtSeatOut">€52,612 saved</strong></div>
              <div class="why-kpi"><small>Estimated Payback</small><strong id="wtPaybackOut">22 days</strong></div>
            </div>
            <a class="btn btn-primary" href="contact.html?preset=traceproof-sprint#inquire" style="justify-content:center">Request Free 24-Hr Old-Board Diagnostic -></a>
          </div>

          <div class="why-panel">
            <div class="tp-stage-bar">
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--text-primary)">30 MHz – 1 GHz Radiated EMI Envelope (3 m)</strong>
              <div class="tp-seg">
                <button type="button" id="wtBtnBefore" class="active">Baseline Split (-41.9 dB)</button>
                <button type="button" id="wtBtnAfter">TraceProof Auto-Fix (+8.1 dB)</button>
              </div>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="wtEmiCv" aria-label="Interactive radiated EMI spectrum comparing baseline split plane failure against TraceProof stitching-via auto-fix" style="width:100%;height:290px;display:block"></canvas>
            </div>
            <div class="why-proof-box">
              <strong>Zero-upload IP protection:</strong> Every `.kicad_pcb` and Altium IPC-2581 XML file is parsed and solved locally on your machine. Export a signed HTML/PDF Client Pre-Compliance Sign-Off Report and ready-to-paste KiCad S-expression patch in seconds.
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <span class="eyebrow">Real Production Board &amp; Concurrent Stress Verification</span>
        <h2>Proven on real European production layouts, not toys.</h2>
        <div style="overflow-x:auto;margin-top:16px">
          <table class="data-tbl">
            <thead>
              <tr><th>Verified Real PCB</th><th>Complexity</th><th>Solve Time</th><th>Physics &amp; Conservation Evidence</th><th>Status</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>Antmicro Jetson Orin Baseboard</strong></td><td>34 MB · 8L · 12,461 tracks · 1,345 vias</td><td><strong>677 ms</strong></td><td>Kirchhoff 1.45e-8 · Z_diff 96.4 Ohm · ngspice-47</td><td><span class="pill-pass">Verified</span></td></tr>
              <tr><td><strong>Olimex ESP32-PoE Rev M2</strong></td><td>2.7 MB · 4L · 2,528 tracks · 731 zones</td><td><strong>2.23 s</strong></td><td>RMII/PoE return scan · +3.3VLAN 45.8 MHz · Client PDF</td><td><span class="pill-pass">Verified</span></td></tr>
              <tr><td><strong>HackRF One RF SDR</strong></td><td>4.4 MB · 4L · 3,817 tracks · 36 MLCCs</td><td><strong>926 ms</strong></td><td>Gen-3 9.5x speedup · div 2.1e-16 · 100% containment</td><td><span class="pill-pass">Verified</span></td></tr>
              <tr><td><strong>Altium EV BMS (IPC-2581)</strong></td><td>4L · Solid reference plane</td><td><strong>1.04 s</strong></td><td>Gen-3 43.3x speedup · &le;0.92% error · +24.3 dB pass</td><td><span class="pill-pass">Verified</span></td></tr>
              <tr><td><strong>20-Thread Real-Time Studio Burst</strong></td><td>20 concurrent API + PDF + Gen-3 calls</td><td><strong>p95 &lt; 5 s</strong></td><td>16 extreme causal S-param sweeps passive (&lt;= 1.000) · Hostile fuzz rejected</td><td><span class="pill-pass">22 / 22 Pass</span></td></tr>
              <tr><td><strong>v3.0 Real-Board Yee FDTD + Quantum</strong></td><td>Real In1.Cu mask (14.25% slots) + 1-110 GHz</td><td><strong>30.3 ms</strong></td><td>Reverse-mode adjoint FD err 1.33e-10 (-15.07 dB cut) · 1.92% ngspice-47 .subckt (0.0% parity) · IEEE .s2p</td><td><span class="pill-pass">Verified</span></td></tr>
            </tbody>
          </table>
        </div>
        <div class="why-trust-grid">
          <div class="why-trust-card"><h3>Djordjevic &amp; Sarkar (2001) FR-4 VNA Parity</h3><p>Wideband causal FR-4 (`eps_r = 4.20`, `tan_d = 0.020`) yields <strong>0.161 dB/in @ 1 GHz</strong> and <strong>1.229 dB/in @ 10 GHz</strong> with passivity norm <strong>0.9931 &lt;= 1.000</strong>.</p></div>
          <div class="why-trust-card"><h3>Smith et al. (1999) PDN &amp; ngspice-47</h3><p>Multi-decade VRM + bulk + MLCC bank cross-checked against external Berkeley <code>ngspice-47</code> across 10 kHz–200 MHz: <strong>0.00000% max relative error</strong>.</p></div>
          <div class="why-trust-card"><h3>Hockanson &amp; Hubing (1996) Split-Plane EMI</h3><p>Captures the classic 100–300 MHz ground-split radiation spike (peak <strong>175.8 MHz</strong>) and verifies <strong>+50.01 dB</strong> stitching-via recovery.</p></div>
        </div>
        <div class="why-panel" style="margin-top:20px">
          <div class="tp-stage-bar">
            <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper)">TraceProof v3.0 · Quantum-to-Board Transport, Real-Board Yee FDTD Adjoint &amp; Passive ngspice</strong>
            <span class="pill-pass">Adjoint FD err 1.33e-10 · ngspice-47 0.0%</span>
          </div>
          <img src="assets/periastra-suite/traceproof_03_quantum_fdtd_v3.png?v=20261225r2" alt="Periastra TraceProof v3.0 Workbench 7 live capture showing Yee FDTD wavefront, reverse-mode adjoint map, anomalous skin, Korhonen stress, and cavity spectrum" loading="lazy" style="width:100%;border-radius:8px;border:1px solid var(--border-subtle)"/>
        </div>
      </div>
    </section>
    """
    _suite_shell(
        "why-traceproof.html",
        "Why Periastra TraceProof? — Sub-Second PCB EMI/PDN Proof & ROI",
        "Why hardware teams and PCB bureaus choose Periastra TraceProof v3.0: 34 MB 8L Antmicro board solved in 677 ms, real-board Yee FDTD exact reverse-mode adjoint, +50.0 dB EMI Auto-Fix, Berkeley ngspice-47 PDN parity, IEEE Touchstone .s2p, and signed client PDF reports.",
        "Why TraceProof?",
        "22 / 22 Verified · 34 MB 8L in 677 ms",
        "why",
        "assets/periastra-suite/traceproof_02_autofix_pass.png",
        "logo-traceproof.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/why-products-live.js?v=20261224r2"></script>',
        why_href="why-traceproof.html",
        why_label="Why TraceProof",
    )


def build_why_phyx_verifier() -> None:
    body = VIBRANT_WHY_STYLE + """
    <section class="hero-section why-aura">
      <div class="container">
        <span class="badge-pill">Why Periastra PhyX-Verifier v3.0? · 12-Vector Red-Team Verified · 4 Live Prime Hub Envs</span>
        <h1>Stop spending GPU clusters training reward-hacking policies.</h1>
        <p class="hero-subtitle">Single-solver RLVR graders get fooled 9 out of 9 times by policies that exploit coarse meshes, timestep drift, or non-causal loopholes. PhyX-Verifier v3.0 pairs nine dual-solver conservation worlds with our live v2.0.0 multi-turn verifiers.ToolEnv on Prime Intellect Hub (7 interactive PDE/ODE tools, independent Yee FDTD vs. 2D Complex Helmholtz PDE &amp; RK4 vs. Implicit Crank-Nicolson cross-verification, 4 hidden worst-case corners, and deterministic SHA-256 Proof-of-Physics Certificates).</p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-multiphysics-adjoint-rlvr" target="_blank" rel="noopener">Open v2.0 Dual-Solver ToolEnv on Prime Hub</a>
          <a class="btn btn-secondary" href="#phyx-explorer">Inspect All 9 Adversarial Exploits</a>
          <a class="btn btn-secondary" href="phyx-verifier.html">Open PhyX-Verifier OS Page</a>
        </div>
        <div class="why-stat-strip">
          <div class="why-stat"><small>Adversarial Catch Rate</small><strong>9 / 9 (100%)</strong><span>Zero reward assigned to every hack</span></div>
          <div class="why-stat"><small>Prime Hub v2.0 ToolEnv</small><strong>160 / 160 Pass</strong><span>7 live tools · 4 hidden corners</span></div>
          <div class="why-stat"><small>Dual-Solver Precision</small><strong>1.74e-10 / 0.1 mV</strong><span>FDTD adjoint &amp; RK4 vs. Implicit CN</span></div>
          <div class="why-stat"><small>Async GRPO Provenance</small><strong>0.0 Drift · SHA-256</strong><span>128 concurrent rollouts · 0 MB leak</span></div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="phyx-explorer">
      <div class="container">
        <span class="eyebrow">Interactive 9-World Adversarial Exploit &amp; GPU Compute ROI Explorer</span>
        <h2>Click any physics world to inspect the exploit.</h2>
        <p>Every world below pits a real reward-hacking policy against both a naive single-solver grader and PhyX-Verifier's dual-solver conservation gate.</p>

        <div class="why-grid">
          <div class="why-panel">
            <div>
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper);display:block;margin-bottom:10px">Post-Training GPU Compute-Waste Calculator</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">GRPO / RLVR training runs / yr: <strong id="wpRunsLbl" style="color:var(--copper)">12 runs/yr</strong>
                <input id="wpRuns" type="range" min="2" max="60" step="1" value="12" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">GPU cluster cost / run: <strong id="wpCostLbl" style="color:var(--copper)">$45k / run</strong>
                <input id="wpCost" type="range" min="10" max="250" step="5" value="45" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Runs corrupted by reward hacking: <strong id="wpHackLbl" style="color:var(--copper)">35% hacked</strong>
                <input id="wpHack" type="range" min="10" max="70" step="5" value="35" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>
            <div class="why-kpis">
              <div class="why-kpi"><small>Avoided GPU Spend / Yr</small><strong id="wpSaveOut" style="color:var(--jade)">$179,550 /yr</strong></div>
              <div class="why-kpi"><small>Compute Exposed to Hacks</small><strong id="wpWasteOut">$189,000 at risk</strong></div>
              <div class="why-kpi"><small>Richardson Mesh Proof</small><strong>O(h^2) Verified</strong></div>
              <div class="why-kpi"><small>Drop-In Framework API</small><strong>TRL / GRPO / Gym</strong></div>
            </div>
            <a class="btn btn-primary" href="contact.html?preset=rlvr#inquire" style="justify-content:center">Request 9-World Evaluation Bundle -></a>
          </div>

          <div class="why-panel">
            <div class="why-world-pills">
              <button type="button" class="active" data-wp-idx="0">1. Maxwell</button>
              <button type="button" data-wp-idx="1">2. 2-Phase NS</button>
              <button type="button" data-wp-idx="2">3. WBG SiC</button>
              <button type="button" data-wp-idx="3">4. Port-Ham</button>
              <button type="button" data-wp-idx="4">5. Tokamak</button>
              <button type="button" data-wp-idx="5">6. Lindblad</button>
              <button type="button" data-wp-idx="6">7. Aero</button>
              <button type="button" data-wp-idx="7">8. EV 4C</button>
              <button type="button" data-wp-idx="8">9. Contact</button>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="wpWorldsCv" aria-label="Bar chart comparing naive single-solver grader fooled scores against PhyX-Verifier zeroed scores across 9 physics worlds" style="width:100%;height:265px;display:block"></canvas>
            </div>
            <div class="why-proof-box">
              <strong id="wpWorldTitle">Maxwell Photonics — Adversarial Exploit vs. Dual-Solver Gate</strong><br>
              <span><strong>Exploit:</strong> <span id="wpHackDesc"></span></span><br>
              <span><strong>PhyX Gate:</strong> <span id="wpGateDesc"></span></span>
            </div>
          </div>
        </div>
        <div class="why-trust-grid">
          <div class="why-trust-card"><h3>Live Prime Hub v2.0 Dual-Solver ToolEnv</h3><p><strong>periastra-labs/periastra-multiphysics-adjoint-rlvr@2.0.0</strong> exposes 7 tools (Yee FDTD adjoint <strong>1.74e-10</strong> vs. 2D Helmholtz PDE, graded CHT <strong>3.03e-16</strong>, causal IFFT droop, RK4 vs. Implicit CN <strong>0.0001 V</strong>), 4 hidden corners, and <strong>SHA-256</strong> certificates.</p></div>
          <div class="why-trust-card"><h3>Motzoi (2009, PRL) &amp; Chen (2020) Lab Parity</h3><p>Transmon DRAG lifts fidelity from <strong>99.206%</strong> to <strong>99.988%</strong> (<strong>6.66e-16</strong> trace closure); LG M50 21700 cell catches 4.5C Li plating (<strong>-0.0413 V</strong>, <strong>1.02e-14</strong> mass closure).</p></div>
          <div class="why-trust-card"><h3>De Laval HLLC &amp; Richardson GCI Orders</h3><p>Mach <strong>2.504</strong> compressible nozzle (0.032% energy err, Δs &gt;= 0) and verified formal convergence orders <strong>2.00 / 2.00 / 4.11</strong> in <strong>0.41 ms</strong>.</p></div>
        </div>
      </div>
    </section>
    """
    _suite_shell(
        "why-phyx-verifier.html",
        "Why Periastra PhyX-Verifier v3.0? — Dual-Solver Multiphysics Adjoint & 9-World RLVR Proof",
        "Why AI post-training labs choose Periastra PhyX-Verifier v3.0: 9/9 adversarial physics reward hackers caught, live v2.0.0 dual-solver verifiers.ToolEnv on Prime Intellect Hub (FDTD vs. 2D Helmholtz, RK4 vs. Implicit CN, 4 hidden corners, SHA-256 certificates, 352/352 verified).",
        "Why PhyX-Verifier?",
        "12-Vector Red-Team Verified · 4 Live Prime Hub Envs",
        "why",
        "assets/periastra-suite/phyx_verifier_01_os.png",
        "logo-phyx.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/why-products-live.js?v=20261224r2"></script>',
        why_href="why-phyx-verifier.html",
        why_label="Why PhyX",
    )


def build_why_gridproof() -> None:
    body = VIBRANT_WHY_STYLE + """
    <section class="hero-section why-aura">
      <div class="container">
        <span class="badge-pill">Why Periastra GridProof? · 48 / 48 Tests · 343,000 Metal GPU Sweeps/s</span>
        <h1>Prevent 300 MW AI load-step trips before substation commissioning.</h1>
        <p class="hero-subtitle">Synchronized AI training steps trigger 23 Hz subsynchronous resonance and 800VDC busway ringing that legacy offline EMT tools take days to screen. GridProof solves 354-node 3-phase IEEE 118-Bus EMT in 164 ms, screens 100,000 contingencies in 291 ms on Apple Metal GPU, matches Berkeley ngspice-47 to 0.0027%, and reads/exports IEEE C37.111 Comtrade and IEC 61850 Goose.</p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="contact.html#inquire">Scope Substation EMT Pilot</a>
          <a class="btn btn-secondary" href="#gp-wave-live">Inspect 300 MW Transient Damping</a>
          <a class="btn btn-secondary" href="gridproof.html">Open GridProof OS Page</a>
        </div>
        <div class="why-stat-strip">
          <div class="why-stat"><small>Metal GPU Screening Rate</small><strong>343,000 /sec</strong><span>100k contingencies in 291 ms</span></div>
          <div class="why-stat"><small>Berkeley ngspice-47 Parity</small><strong>0.0027% Delta</strong><span>Nonlinear EMT verified exact</span></div>
          <div class="why-stat"><small>IEEE 118-Bus 3-Phase EMT</small><strong>164 ms Solve</strong><span>354 nodes + 120 m 800VDC FDTD</span></div>
          <div class="why-stat"><small>Substation OT &amp; Stress Suite</small><strong>48 / 48 Pass</strong><span>Comtrade + Goose + 20-thread burst</span></div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="gp-wave-live">
      <div class="container">
        <span class="eyebrow">Live 300 MW AI Load-Step &amp; 23 Hz Resonance Waveform Simulator</span>
        <h2>Eliminate 800VDC ringing and substation relay trips.</h2>
        <p>Switch between an unprotected 300 MW GPU cluster step (violating the 800VDC +/-5% ride-through band) and GridProof's active load-stagger damping, then calculate avoided outage exposure for your campus.</p>

        <div class="why-grid">
          <div class="why-panel">
            <div>
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--copper);display:block;margin-bottom:10px">AI Campus Outage-Risk Mitigation Model</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">AI Campus Power Scale: <strong id="wgMwLbl" style="color:var(--copper)">150 MW campus</strong>
                <input id="wgMw" type="range" min="20" max="500" step="10" value="150" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Unplanned trip cost / hour: <strong id="wgOutLbl" style="color:var(--copper)">$180k / trip hr</strong>
                <input id="wgOut" type="range" min="40" max="600" step="20" value="180" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>
            <div class="why-kpis">
              <div class="why-kpi"><small>Annual Exposure Mitigated</small><strong id="wgMitOut" style="color:var(--jade)">$756,000 /yr</strong></div>
              <div class="why-kpi"><small>Unmitigated Trip Risk</small><strong id="wgRiskOut">$945,000 exposure</strong></div>
              <div class="why-kpi"><small>Substation Forensics</small><strong>IEEE C37.111</strong></div>
              <div class="why-kpi"><small>OT Protocol Lab</small><strong>Modbus + Goose</strong></div>
            </div>
            <a class="btn btn-primary" href="contact.html#inquire" style="justify-content:center">Request Comtrade Forensic Sample -></a>
          </div>

          <div class="why-panel">
            <div class="tp-stage-bar">
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--text-primary)">800VDC Busway Transient Response (23 Hz SSR Mode)</strong>
              <div class="tp-seg">
                <button type="button" id="wgBtnUnp">Unprotected Step (706 V Trip)</button>
                <button type="button" id="wgBtnDmp" class="active">GridProof Damped (776–824 V)</button>
              </div>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="wgWaveCv" aria-label="Animated 800VDC busway transient waveform showing unprotected 23 Hz ringing versus GridProof damped stability" style="width:100%;height:290px;display:block"></canvas>
            </div>
            <div class="why-proof-box">
              <strong>Verified OT &amp; Solver Chain:</strong> Cross-checked to 0.0027% against Berkeley ngspice-47, verified on live read-only Modbus-TCP FC04 + C37.118.2 PMU + IEC 61850 Goose sockets, and stress-tested under 20-thread concurrent load (48/48 tests pass).
            </div>
          </div>
        </div>
        <div class="why-trust-grid">
          <div class="why-trust-card"><h3>NERC July 2024 Virginia 1,500 MW Replay</h3><p>Replayed the recorded <strong>68.3% voltage sag (60 ms)</strong> live in <strong>0.02 ms</strong>: GridProof ride-through holds pump flow at <strong>100.0%</strong> and HBM4 at <strong>73.00 °C</strong> with zero trip.</p></div>
          <div class="why-trust-card"><h3>Berkeley ngspice-47 External Parity</h3><p>Zero-inverse-crime transient comparison: <strong>0.00163%</strong> buck L2 error and <strong>0.2325%</strong> 800VDC fault L2 error while running <strong>244.1x faster</strong> than ngspice-47.</p></div>
          <div class="why-trust-card"><h3>IEEE 118-Bus &amp; Metal GPU Throughput</h3><p>354-node 3-phase IEEE 118-Bus EMT solved in <strong>15.36 ms</strong> (250 ms window) plus <strong>295,104 sweeps/sec</strong> parallel LVRT screening on Apple Metal GPU.</p></div>
        </div>
      </div>
    </section>
    """
    _suite_shell(
        "why-gridproof.html",
        "Why Periastra GridProof? — 345 kV EMT, 343k/s Metal GPU & ngspice Proof",
        "Why utilities and hyperscale AI campuses deploy Periastra GridProof: 354-node IEEE 118-Bus EMT in 164 ms, 343,000 Metal GPU sweeps/sec, 0.0027% ngspice-47 parity, Comtrade forensics, and 48/48 verified tests.",
        "Why GridProof?",
        "48 / 48 Verified · 0.0027% ngspice Parity",
        "why",
        "assets/periastra-suite/gridproof_01_os.png",
        "logo-gridproof.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/why-products-live.js?v=20261224r2"></script>',
        why_href="why-gridproof.html",
        why_label="Why GridProof",
    )


def build_all_why_product_pages() -> None:
    build_why_coolops()
    build_why_traceproof()
    build_why_phyx_verifier()
    build_why_gridproof()

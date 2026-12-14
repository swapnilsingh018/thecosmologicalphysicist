"""Builder for workbench/hts-quench.html (1D nonlinear HTS quench PDE + NZP velocity)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_hts_quench():
    short_title = "20 T REBCO HTS magnet quench simulator"
    assumptions = (
        "Solves a 1D adiabatic nonlinear heat equation along a copper-stabilized REBCO tape "
        "with Bloch-Gruneisen/Kohler copper resistivity, Wiedemann-Franz thermal conductivity, "
        "Debye heat capacity, and linear current sharing between T_cs and T_c during an L/R dump. "
        "Omits radial turn-to-turn thermal diffusion, helium cryogen boiling heat transfer, "
        "and inductive coupling between pancake coils."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/hts-quench.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 1D nonlinear HTS quench PDE solver computing normal-zone "
                    "propagation velocity against the Wilson adiabatic NZP formula, hot-spot "
                    "temperature, MIITS, and discrete enthalpy closure."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hts-quench.js?v={v("assets/v3/tool-hts-quench.js")}"></script>'
        + """
  <style>
    .hq-wrap { padding: 4.2rem 0 3.5rem; }
    .hq-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hq-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .hq-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .hq-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .hq-grid { display: grid; grid-template-columns: minmax(0, 355px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hq-grid { grid-template-columns: minmax(0, 1fr); } }
    .hq-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hq-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .hq-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .hq-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .hq-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .hq-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .hq-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .hq-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .hq-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .hq-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .hq-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="hq-wrap" data-hts-tool>
      <div class="wrap">
        <p class="hq-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · fusion magnetics · 1D nonlinear quench PDE</p>
        <h1 style="margin:0 0 .55rem">20 T REBCO HTS magnet quench simulator</h1>
        <p class="lede" style="max-width:74ch">Implicit finite-volume 1D nonlinear quench PDE solver coupling <strong>Bloch–Gr&uuml;neisen + Kohler resistivity <code>&rho;_Cu(T, RRR, B)</code></strong>, Wiedemann–Franz conductivity <code>k_Cu(T)</code>, Debye heat capacity <code>C_v(T)</code>, and linear current sharing across <code>[T_cs, T_c]</code>. Tracks the propagating normal zone <code>x_nz(t)</code> and compares numerical <code>v_NZP</code> against Wilson's adiabatic formula alongside the 0D MIITS limit.</p>

        <div class="hq-presets" role="group" aria-label="Load HTS fusion magnet quench design presets">
          <button type="button" class="is-active" data-hts-preset="compact_tf">20 T Compact Tokamak TF (24 kA)</button>
          <button type="button" data-hts-preset="fast_dump">Fast-Dump Protected (50 ms)</button>
          <button type="button" data-hts-preset="delayed_burnout">Delayed Detection Burnout (&gt; 300 K)</button>
          <button type="button" data-hts-preset="high_margin">14 T High-Margin Coil (18 kA)</button>
        </div>

        <div class="hq-grid">
          <div class="hq-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Coil, conductor, and dump parameters</h2>
            <div class="hq-fields">
              <label>Operating I_0 (A)<input id="hts-i0" type="number" step="500" min="1000" max="80000" value="24000"></label>
              <label>Cu Stabilizer A_Cu (mm²)<input id="hts-acu" type="number" step="5" min="20" max="800" value="260"></label>
              <label>Copper RRR<input id="hts-rrr" type="number" step="10" min="20" max="400" value="100"></label>
              <label>Peak Field B (T)<input id="hts-b" type="number" step="1" min="0" max="30" value="20"></label>
              <label>Bath Temp T_op (K)<input id="hts-top" type="number" step="1" min="4.2" max="50" value="20"></label>
              <label>Current-Sharing T_cs (K)<input id="hts-tcs" type="number" step="1" min="10" max="75" value="32"></label>
              <label>Critical Temp T_c (K)<input id="hts-tc" type="number" step="1" min="18" max="92" value="50"></label>
              <label>Inductance L (H)<input id="hts-l" type="number" step="0.02" min="0.02" max="5" value="0.28"></label>
              <label>Dump Resistor R_d (&Omega;)<input id="hts-rdump" type="number" step="0.005" min="0.005" max="0.5" value="0.12"></label>
              <label>Detection Delay t_det (ms)<input id="hts-tdet" type="number" step="10" min="5" max="600" value="100"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="hts-dl-csv">Export Waveform CSV</button>
              <button type="button" class="btn" id="hts-dl-json">Export Verification JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../fusion-mhd-ml.html">HELIX-FCI Fusion MHD →</a>
              <a class="btn" href="../pnn.html">Periastra PNN Quench Surrogate →</a>
            </div>
          </div>

          <div class="hq-card">
            <div id="hts-badge" class="of-pill is-ok">Safe magnet dump</div>
            <dl class="hq-kpis">
              <div><dt>Peak Hot-Spot T_hot (1D / 0D)</dt><dd id="hts-out-thot">—</dd></div>
              <div><dt>Measured NZP Speed v_NZP</dt><dd id="hts-out-vnzp">—</dd></div>
              <div><dt>Wilson Adiabatic v_ad</dt><dd id="hts-out-vad">—</dd></div>
              <div><dt>Normal Zone 2·x_nz / V_nz</dt><dd id="hts-out-nz">—</dd></div>
              <div><dt>Quench Load / Dump V</dt><dd id="hts-out-miits">—</dd></div>
              <div><dt>1D Enthalpy Residual</dt><dd id="hts-out-cons">—</dd></div>
            </dl>
            <div class="hq-cv-wrap">
              <canvas id="hts-cv" width="640" height="300" aria-label="1D HTS quench spatial temperature profiles T(x,t) and normal-zone propagation front trajectory x_nz(t)"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">PDE · C_v(T) ∂T/∂t = ∂/∂x(k_Cu(T) ∂T/∂x) + J(t)² ρ_Cu(T, RRR, B) f_n(T) solved via implicit harmonic-conductivity FVM (Thomas tridiagonal) with Wiedemann–Franz L_0 = 2.443×10⁻⁸ W·Ω/K².</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/hts-quench.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Free float64 1D nonlinear HTS quench PDE solver computing normal-zone propagation "
            "velocity against the Wilson adiabatic formula, hot-spot temperature, and MIITS."
        ),
        extra=extra,
    )

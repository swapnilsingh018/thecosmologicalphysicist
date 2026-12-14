"""Builder for workbench/adjoint-coldplate-topo.html (Adjoint CHT topology solver)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_adjoint_coldplate():
    short_title = "Adjoint topology optimisation of a cold plate"
    assumptions = (
        "Solves a 2D steady Darcy-Brinkman porous-medium flow coupled to an upwind "
        "advection-diffusion conjugate heat transfer equation on a 22 x 22 finite-volume "
        "grid with constant PG25 coolant and Cu-11000 properties. Applies a Neumann "
        "Helmholtz PDE density filter (I - R_filt^2 laplacian) and smooth tanh Heaviside "
        "projection (steepness beta, threshold eta = 0.5) with reverse-mode chain-rule "
        "sensitivities. Omits 3D out-of-plane conduction, turbulence, boiling, and "
        "manufacturing overhang constraints."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/adjoint-coldplate-topo.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 coupled 2D Darcy-Brinkman fluid-thermal FVM solver with "
                    "Helmholtz PDE density filtering, smooth Heaviside projection, and "
                    "reverse-mode discrete adjoint chain-rule sensitivities for cold plates."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-adjoint-coldplate.js?v={v("assets/v3/tool-adjoint-coldplate.js")}"></script>'
        + """
  <style>
    .adj-wrap { padding: 4.2rem 0 3.5rem; }
    .adj-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .adj-presets, .adj-view-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .adj-view-row { margin: 0 0 .7rem; }
    .adj-presets button, .adj-view-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .adj-presets button.is-active, .adj-view-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .adj-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .adj-grid { grid-template-columns: minmax(0, 1fr); } }
    .adj-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .adj-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .adj-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .adj-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .adj-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .adj-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .adj-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .adj-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .adj-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .adj-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .55rem; }
    .adj-cv-wrap canvas { width: 100%; display: block; cursor: crosshair; touch-action: none; }
    .adj-probe { background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .45rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); margin-bottom: .65rem; font-variant-numeric: tabular-nums; }
    .adj-fd { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .32); border-radius: 7px; padding: .46rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--px-ok); margin-bottom: .75rem; font-variant-numeric: tabular-nums; }
    .adj-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .adj-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="adj-wrap" data-adj-tool>
      <div class="wrap">
        <p class="adj-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; differentiable multiphysics &middot; reverse-mode adjoint CHT</p>
        <h1 style="margin:0 0 .55rem">Adjoint topology optimisation of a cold plate</h1>
        <p class="lede" style="max-width:78ch">Solves a coupled 2D Darcy&ndash;Brinkman fluid flow and upwind conjugate heat transfer FVM system (<code>22&times;22</code> banded-LU) through a Neumann <strong>Helmholtz density filter</strong> and smooth <strong>tanh Heaviside projection</strong>. Reverse-mode chain-rule adjoints propagate sensitivities across filter, projection, momentum, and energy operators to optimise cooling channels against straight parallel microchannels at fixed <code>&Delta;P</code> and fluid volume fraction.</p>

        <div class="adj-presets" role="group" aria-label="Load AI silicon hotspot distributions">
          <button type="button" class="is-active" data-adj-preset="blackwell_dual">Dual-Die GPU + HBM4 (1.4 kW)</button>
          <button type="button" data-adj-preset="single_hotspot">Concentrated Core Hotspot (1.0 kW)</button>
          <button type="button" data-adj-preset="hbm_perimeter">8-Stack HBM4 Perimeter (1.6 kW)</button>
          <button type="button" data-adj-preset="edge_asymmetric">Asymmetric Power Stage (1.2 kW)</button>
        </div>

        <div class="adj-grid">
          <div class="adj-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Boundary and filter parameters</h2>
            <div class="adj-fields">
              <label><span>Package Heat Q (W)</span><input id="adj-q_tot" type="number" step="50" min="300" max="3000" value="1400"></label>
              <label><span>Manifold &Delta;P (kPa)</span><input id="adj-dp_kpa" type="number" step="2" min="5" max="60" value="20"></label>
              <label><span>Inlet PG25 T<sub>in</sub> (&deg;C)</span><input id="adj-tin_c" type="number" step="1" min="15" max="50" value="30"></label>
              <label><span>Fluid Volume V<sub>f</sub></span><input id="adj-vf" type="number" step="0.02" min="0.30" max="0.75" value="0.50"></label>
              <label><span>Helmholtz R<sub>filt</sub> (cells)</span><input id="adj-rfilt" type="number" step="0.2" min="0.0" max="3.0" value="1.2"></label>
              <label><span>Heaviside &beta;</span><input id="adj-beta" type="number" step="1.0" min="0.0" max="16.0" value="4.0"></label>
              <label style="grid-column:1/-1"><span>Peak Aggregation p-Norm</span><input id="adj-p_norm" type="number" step="2" min="2" max="12" value="8"></label>
            </div>

            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="adj-restart">Restart Evolution</button>
              <button type="button" class="btn" id="adj-pause">Pause Evolution</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="adj-paint-toggle">Paint Custom Hotspot</button>
              <button type="button" class="btn" id="adj-verify-fd">Check Chain Adjoint vs FD</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="adj-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="coldplate-designer.html">Microchannel CAD &rarr;</a>
              <a class="btn" href="../coolops.html">CoolOps 3D Studio &rarr;</a>
            </div>
          </div>

          <div class="adj-card">
            <span id="adj-status-pill" class="of-pill is-ok">Initializing Helmholtz + Heaviside adjoint...</span>
            <dl class="adj-kpis">
              <div><dt>Adjoint Peak T<sub>j,max</sub></dt><dd id="adj-out-topt" style="color:var(--px-ok)">30.00 &deg;C</dd></div>
              <div><dt>Parallel Baseline T<sub>j,max</sub></dt><dd id="adj-out-tpar">30.00 &deg;C</dd></div>
              <div><dt>Peak Junction Reduction</dt><dd id="adj-out-gain" style="color:var(--px-ok)">0.00 &deg;C</dd></div>
              <div><dt>Flow Rate &amp; Pumping Power</dt><dd id="adj-out-flow">0.00 L/min</dd></div>
              <div><dt>First-Law Enthalpy Closure</dt><dd id="adj-out-law" style="color:var(--px-ok)">0.00e+00</dd></div>
              <div><dt>Continuity Max ||&nabla;&middot;u||<sub>&infin;</sub></dt><dd id="adj-out-mass" style="color:var(--px-ok)">0.00e+00</dd></div>
            </dl>

            <div class="adj-view-row" role="group" aria-label="Select cold-plate field visualization">
              <button type="button" class="is-active" data-adj-view="coupled">Thermal + Topology + Flow</button>
              <button type="button" data-adj-view="topology">Physical &gamma;(x,y) Mask</button>
              <button type="button" data-adj-view="adjoint">Chain Sensitivity dJ/d&rho;</button>
            </div>

            <div class="adj-cv-wrap">
              <canvas id="adj-cv" width="720" height="330" role="img" aria-label="Interactive cold-plate topology optimiser with split curtain comparing Helmholtz-filtered Heaviside cooling channels against straight parallel microchannels, plus peak temperature convergence plot"></canvas>
            </div>
            <div id="adj-probe" class="adj-probe">Hover over the cold plate to probe design &rho;, physical &gamma;, T<sub>opt</sub> vs. T<sub>par</sub>, pressure p, velocity |u|, and chain sensitivity dJ/d&rho;.</div>
            <div id="adj-fd-readout" class="adj-fd">Reverse-mode Helmholtz + Heaviside adjoint ready (click &ldquo;Check Chain Adjoint vs FD&rdquo; to compare dJ/d&rho; against central finite differences).</div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">LaTeX cold-plate comparison table</h2>
            <pre id="adj-latex" class="adj-pre">Computes in browser...</pre>
            <div id="adj-sha" class="adj-sha">WebCrypto SHA-256 checksum digest: awaiting calculation...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="adj-dl-svg">Download Vector SVG Mask</button>
              <button type="button" class="btn" id="adj-dl-csv">Export Field CSV</button>
              <button type="button" class="btn" id="adj-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="adj-dl-json">Export Summary JSON</button>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/adjoint-coldplate-topo.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 coupled Darcy-Brinkman fluid-thermal FVM solver with Helmholtz PDE "
            "density filter, smooth Heaviside projection, and reverse-mode chain-rule adjoints "
            "for AI cold-plate microchannel topology optimisation."
        ),
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

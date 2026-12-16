"""Builder for workbench/shock-tube-sod.html (1D Euler Riemann & MUSCL-Hancock shock tube solver)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_shock_tube():
    short_title = "1D Euler Compressible Gas Dynamics Riemann & Sod Shock-Tube Solver"
    assumptions = (
        "Evaluates 1D unsteady compressible ideal gas dynamics across x in [0, 1] with a diaphragm at "
        "x_d = 0.5 using three complementary solution engines: (1) an exact iterative Newton-Raphson "
        "Rankine-Hugoniot Riemann solver (Toro Chapter 4) determining exact contact state (p*, u*) and "
        "wave speeds to 1e-13 residual tolerance; (2) a second-order MUSCL-Hancock finite-volume scheme "
        "with characteristic slope reconstruction and minmod, MC, or van Leer TVD limiters combined with "
        "the HLLC approximate Riemann solver; and (3) a first-order Rusanov (Local Lax-Friedrichs) conservative "
        "FVM scheme. Enforces exact discrete mass, momentum, and total energy conservation checks "
        "(< 1e-13 residual vs flux integrals). Neglects multi-dimensional transverse instabilities, "
        "viscous shear stresses, and heat conduction."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/shock-tube-sod.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Client-side float64 exact Rankine-Hugoniot Riemann solver paired with second-order "
                    "MUSCL-Hancock HLLC (minmod, MC, van Leer TVD limiters) and Rusanov conservative "
                    "Euler finite-volume integrators resolving shock waves, contact discontinuities, and rarefaction fans."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-shock-tube.js?v={v("assets/v3/tool-shock-tube.js")}"></script>'
        + """
  <style>
    .sod-wrap { padding: 4.2rem 0 3.5rem; }
    .sod-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .sod-presets, .sod-var-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .sod-var-row { margin: 0 0 .75rem; }
    .sod-presets button, .sod-var-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .sod-presets button.is-active, .sod-var-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .sod-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .sod-grid { grid-template-columns: minmax(0, 1fr); } }
    .sod-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .sod-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .sod-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .sod-fields input, .sod-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .sod-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .sod-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .sod-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .sod-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .sod-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .sod-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .sod-cv-wrap canvas { width: 100%; display: block; }
    .sod-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .sod-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="sod-wrap" data-sod-tool>
      <div class="wrap">
        <p class="sod-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; compressible CFD &middot; euler riemann solver</p>
        <h1 style="margin:0 0 .55rem">1D Euler Compressible Gas Dynamics Riemann &amp; Sod Shock-Tube Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> Newton&ndash;Raphson Rankine&ndash;Hugoniot exact Riemann solver paired with second-order MUSCL&ndash;Hancock HLLC (with selectable minmod, Monotonic Centered, and van Leer TVD limiters) and first-order Rusanov conservative finite-volume Euler integrators resolving shocks, contacts, and rarefaction fans.</p>

        <div class="sod-presets" role="group" aria-label="Load Riemann shock-tube presets">
          <button type="button" class="is-active" data-sod-preset="sod">Sod Standard Tube (1978)</button>
          <button type="button" data-sod-preset="lax">Lax Strong Shock (1954)</button>
          <button type="button" data-sod-preset="toro_123">Toro Test 2 (Double Rarefaction)</button>
          <button type="button" data-sod-preset="blast_strong">Toro Blast (100 : 0.01 Ratio)</button>
        </div>

        <div class="sod-grid">
          <div class="sod-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Riemann Initial States (x<sub>d</sub> = 0.5)</h2>
            <div class="sod-fields">
              <label style="grid-column:1/-1"><span>Slope Limiter Function</span>
                <select id="sod-limiter">
                  <option value="vanleer" selected>van Leer TVD Limiter</option>
                  <option value="minmod">Minmod Limiter (TVD Stable)</option>
                  <option value="mc">Monotonic Centered (MC) Limiter</option>
                </select>
              </label>
              <label><span>Left Density &rho;<sub>L</sub></span><input id="sod-rho_l" type="number" step="0.05" min="0.05" max="10.0" value="1.0"></label>
              <label><span>Right Density &rho;<sub>R</sub></span><input id="sod-rho_r" type="number" step="0.05" min="0.05" max="10.0" value="0.125"></label>
              <label><span>Left Velocity u<sub>L</sub></span><input id="sod-u_l" type="number" step="0.2" min="-5.0" max="5.0" value="0.0"></label>
              <label><span>Right Velocity u<sub>R</sub></span><input id="sod-u_r" type="number" step="0.2" min="-5.0" max="5.0" value="0.0"></label>
              <label><span>Left Pressure p<sub>L</sub></span><input id="sod-p_l" type="number" step="0.1" min="0.005" max="200.0" value="1.0"></label>
              <label><span>Right Pressure p<sub>R</sub></span><input id="sod-p_r" type="number" step="0.05" min="0.005" max="200.0" value="0.1"></label>
              <label><span>Adiabatic Index &gamma;</span><input id="sod-gamma" type="number" step="0.05" min="1.1" max="1.67" value="1.4"></label>
              <label><span>Time Horizon t<sub>end</sub></span><input id="sod-t_end" type="number" step="0.01" min="0.01" max="0.45" value="0.20"></label>
              <label><span>FVM Grid Cells N<sub>x</sub></span><input id="sod-nx" type="number" step="20" min="100" max="480" value="280"></label>
              <label><span>Courant Number CFL</span><input id="sod-cfl" type="number" step="0.05" min="0.15" max="0.70" value="0.45"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="sod-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="fvm-upwind-peclet.html">FVM Peclet Lab &rarr;</a>
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI &rarr;</a>
            </div>
          </div>

          <div class="sod-card">
            <span id="sod-status-pill" class="of-pill is-ok">Conservative riemann shock-TUBE verified</span>
            <dl class="sod-kpis">
              <div><dt>Exact Star State (p*, u*)</dt><dd id="sod-out-star" style="color:var(--px-ok)">—</dd></div>
              <div><dt>MUSCL-HLLC Rel. L<sub>1</sub>(&rho;)</dt><dd id="sod-out-hllc" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Rusanov Rel. L<sub>1</sub>(&rho;)</dt><dd id="sod-out-rus">—</dd></div>
              <div><dt>Max Flux Conservation Residual</dt><dd id="sod-out-cons" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Outer Wave Speeds (S<sub>L</sub>, S<sub>R</sub>)</dt><dd id="sod-out-waves">—</dd></div>
              <div><dt>Contact Densities (&rho;*<sub>L</sub> / &rho;*<sub>R</sub>)</dt><dd id="sod-out-rho">—</dd></div>
            </dl>

            <div class="sod-var-row" role="group" aria-label="Select secondary field for right plot">
              <button type="button" class="is-active" data-sod-var="p">Right Plot: Pressure p(x)</button>
              <button type="button" data-sod-var="u">Right Plot: Velocity u(x)</button>
              <button type="button" data-sod-var="M">Right Plot: Mach M(x)</button>
            </div>

            <div class="sod-cv-wrap">
              <canvas id="sod-cv" width="680" height="290" role="img" aria-label="Dual compressible Euler shock-tube plot displaying density rho(x) comparing exact Riemann, MUSCL-HLLC, and Rusanov solutions on the left and pressure, velocity, or Mach number on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Benchmark Table (booktabs)</h2>
            <pre id="sod-latex" class="sod-pre"></pre>
            <div id="sod-sha" class="sod-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="sod-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="sod-dl-csv">Download Shock-Tube CSV</button>
              <button type="button" class="btn" id="sod-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section style="padding: 1.5rem 0 3rem; background: var(--px-card-2); border-top: 1px solid var(--px-line);">
      <div class="wrap" style="max-width: 84ch;">
        <h2 style="font-size: 1.1rem; margin: 0 0 0.6rem; color: var(--px-ink);">Assumptions and limits</h2>
        <p style="font-size: 0.88rem; line-height: 1.6; color: var(--ink-2); margin: 0;">
          {assumptions}
        </p>
      </div>
    </section>
    """

    wb_tool_page(
        "workbench/shock-tube-sod.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description="Client-side float64 exact Rankine-Hugoniot Riemann solver paired with MUSCL-HLLC (minmod, MC, van Leer TVD) and Rusanov conservative Euler integrators resolving shocks, contacts, and rarefaction waves.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

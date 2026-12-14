"""Builder for workbench/navier-stokes-cavity.html (2D lid-driven cavity Navier-Stokes)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_navier_stokes_cavity():
    short_title = "2D lid-driven cavity Navier–Stokes solver"
    assumptions = (
        "Solves the 2D unsteady incompressible Navier–Stokes equations on the unit square [0, 1]^2 "
        "using a staggered Marker-and-Cell (MAC) finite-volume grid (N in {24, 32, 48, 64}) with "
        "conservative donor-cell blended advection and direct 2D Type-II Discrete Cosine Transform "
        "(DCT-II) Neumann pressure projection enforcing discrete divergence ||div u||_inf < 1e-10. "
        "Assumes laminar Newtonian constant-property flow with no-slip stationary walls and uniform "
        "lid speed U_lid = 1. Omits the known printed Table II erratum at x = 0.9063, Re = 400 "
        "(-0.23827) from the v(x, 0.5) RMSE average, and excludes 3D end-wall effects, "
        "turbulence closure, and thermal buoyancy."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/navier-stokes-cavity.html",
                "version": "1.0.0",
                "category": "ScientificApplication",
                "description": (
                    "Browser float64 staggered-MAC projection solver for the 2D lid-driven cavity "
                    "incompressible Navier-Stokes equations (Re in [1, 1000]) with direct 2D DCT-II "
                    "pressure Poisson solve, streamfunction contours, and Ghia, Ghia & Shin (1982) "
                    "centerline benchmark overlays."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-navier-stokes-cavity.js?v={v("assets/v3/tool-navier-stokes-cavity.js")}"></script>'
        + """
  <style>
    .nsc-wrap { padding: 4.2rem 0 3.5rem; }
    .nsc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .nsc-presets, .nsc-views { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .nsc-views { margin: 0 0 .7rem; }
    .nsc-presets button, .nsc-views button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .nsc-presets button.is-active, .nsc-views button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .nsc-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .nsc-grid { grid-template-columns: minmax(0, 1fr); } }
    .nsc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .nsc-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .72rem; }
    .nsc-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .nsc-fields input, .nsc-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .nsc-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .8rem; }
    @media (max-width: 680px) { .nsc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .nsc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .nsc-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .nsc-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .nsc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .65rem; }
    .nsc-cv-wrap canvas { width: 100%; display: block; }
    .nsc-note { font-family: var(--font-mono); font-size: .68rem; color: var(--ink-3); margin: 0 0 .75rem; line-height: 1.5; font-variant-numeric: tabular-nums; }
  </style>"""
    )

    body = """
    <section class="nsc-wrap" data-nsc-tool>
      <div class="wrap">
        <p class="nsc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; incompressible CFD &middot; staggered MAC projection</p>
        <h1 style="margin:0 0 .55rem">2D lid-driven cavity Navier&ndash;Stokes solver</h1>
        <p class="lede" style="max-width:78ch">Solves the 2D incompressible Navier&ndash;Stokes equations on a staggered Marker-and-Cell (MAC) finite-volume grid with direct 2D DCT-II Neumann pressure projection. Enforces discrete divergence <code>||div u||_inf &lt; 1e-10</code> at every step and overlays centerline velocity profiles <code>u(0.5, y)</code> and <code>v(x, 0.5)</code> against Ghia, Ghia &amp; Shin (1982).</p>

        <div class="nsc-presets" role="group" aria-label="Select lid-driven cavity Reynolds number preset">
          <button type="button" class="is-active" data-nsc-preset="re100">Re = 100 (Ghia 1982)</button>
          <button type="button" data-nsc-preset="re400">Re = 400 (Ghia 1982)</button>
          <button type="button" data-nsc-preset="re1000">Re = 1000 (Ghia 1982)</button>
          <button type="button" data-nsc-preset="stokes">Stokes Limit (Re = 1)</button>
        </div>

        <div class="nsc-grid">
          <div class="nsc-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Flow and grid parameters</h2>
            <div class="nsc-fields">
              <label><span>Reynolds Number Re</span><input id="nsc-re" type="number" step="50" min="1" max="1000" value="100"></label>
              <label><span>Grid Resolution N &times; N</span>
                <select id="nsc-n">
                  <option value="24">24 &times; 24</option>
                  <option value="32" selected>32 &times; 32</option>
                  <option value="48">48 &times; 48</option>
                  <option value="64">64 &times; 64</option>
                </select>
              </label>
              <label><span>Integration Time T</span><input id="nsc-tend" type="number" step="2" min="2" max="50" value="14"></label>
              <label><span>Donor-Cell Blend &gamma;</span><input id="nsc-gamma" type="number" step="0.05" min="0" max="0.5" value="0.05"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="nsc-solve">Solve Steady State</button>
              <button type="button" class="btn" id="nsc-animate">Animate Spin-Up</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="nsc-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" id="nsc-dl-csv">Export Profiles CSV</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="nsc-dl-json">Export Summary JSON</button>
              <a class="btn" href="pinn-checker.html">2D MAC PINN Inspector &rarr;</a>
            </div>
          </div>

          <div class="nsc-card">
            <span id="nsc-badge" class="of-pill is-ok">Computing MAC DCT-II projection...</span>
            <dl class="nsc-kpis">
              <div><dt>Max ||&nabla;&middot;u||<sub>&infin;</sub></dt><dd id="nsc-out-div">0.00e+00</dd></div>
              <div><dt>Ghia u(0.5, y) RMSE</dt><dd id="nsc-out-urmse">0.0000</dd></div>
              <div><dt>Ghia v(x, 0.5) RMSE</dt><dd id="nsc-out-vrmse">0.0000</dd></div>
              <div><dt>Primary Vortex (x<sub>v</sub>, y<sub>v</sub>)</dt><dd id="nsc-out-vortex">(0.617, 0.734)</dd></div>
              <div><dt>Peak |&psi;|<sub>max</sub></dt><dd id="nsc-out-psi">0.1034</dd></div>
              <div><dt>Time t / Step ||&Delta;u||</dt><dd id="nsc-out-time">0.0 s</dd></div>
            </dl>

            <div class="nsc-views" role="group" aria-label="Select cavity field visualization">
              <button type="button" class="is-active" data-nsc-view="speed">Speed |u| + Streamlines</button>
              <button type="button" data-nsc-view="vorticity">Vorticity &omega; + Streamlines</button>
              <button type="button" data-nsc-view="pressure">Pressure p</button>
            </div>

            <div class="nsc-cv-wrap">
              <canvas id="nsc-cv" width="720" height="350" role="img" aria-label="Dual 2D lid-driven cavity chart showing velocity field with streamfunction contours on the left and centerline u(0.5,y) and v(x,0.5) profiles against Ghia, Ghia and Shin 1982 benchmarks on the right"></canvas>
            </div>
            <p id="nsc-note" class="nsc-note">Left: staggered MAC cavity field with exact discrete streamfunction contours. Right: u(0.5, y) (amber) and v(x, 0.5) (rose) compared with Ghia, Ghia &amp; Shin (1982) markers.</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/navier-stokes-cavity.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 staggered-MAC 2D lid-driven cavity incompressible Navier-Stokes solver "
            "with direct 2D DCT-II Neumann pressure projection, discrete divergence ||div u||_inf < 1e-10, "
            "streamfunction contours, and Ghia, Ghia & Shin (1982) benchmark overlays."
        ),
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

"""Builder for workbench/pinn-checker.html — 2D MAC PINN Conservation & Taylor-Green Convergence Lab."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_pinn_checker():
    short_title = "Neural PDE conservation and divergence inspector"
    assumptions = (
        "Uniform 2D Cartesian staggered MAC grid with Dirichlet pressure-potential boundary condition "
        "phi = 0 on the outer cell perimeter. Temperature conservation applies Dykstra alternating "
        "projection onto the discrete enthalpy hyperplane sum(T) = target and positivity floor T >= T_floor. "
        "Velocity projection solves the 5-point discrete Poisson equation L_h(phi) = div_MAC(u, v) via "
        "SOR relaxation (omega = 1.72) until ||L_h(phi) - div_MAC(u, v)||_inf < 1e-11, guaranteeing "
        "discrete MAC divergence ||div_MAC(u_proj, v_proj)||_inf < 1e-10 and second-order O(h^2) "
        "Helmholtz-Hodge recovery on the closed-form Taylor-Green vortex benchmark."
    )

    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/pinn-checker.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Client-side float64 2D MAC PINN conservation inspector computing discrete First-Law "
                    "enthalpy residuals, staggered MAC divergence ||div u||_inf, Dykstra + Helmholtz-Hodge "
                    "Poisson projection, Taylor-Green O(h^2) grid convergence diagnostics, and SHA-256 receipts."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pinn-checker.js?v={v("assets/v3/tool-pinn-checker.js")}"></script>'
        + """
  <style>
    .pn-wrap { padding: 4.2rem 0 3.5rem; }
    .pn-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .pn-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .pn-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .pn-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .pn-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .85rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .pn-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .5rem; margin-bottom: .9rem; }
    @media (max-width: 900px) { .pn-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pn-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .6rem; min-width: 0; }
    .pn-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .pn-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
    .pn-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .9rem; }
    .pn-cv-wrap canvas { width: 100%; display: block; }
    .pn-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .48rem .65rem; font-family: var(--font-mono); font-size: .67rem; color: var(--px-ok); word-break: break-all; margin-bottom: .9rem; }
  </style>"""
    )

    body = """
    <section class="pn-wrap" data-pinn-checker>
      <div class="wrap">
        <p class="pn-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; Periastra Guard &amp; PNN &middot; MAC &Pi;_FVM projection</p>
        <h1 style="margin:0 0 .55rem">Neural PDE conservation and divergence inspector</h1>
        <p class="lede" style="max-width:76ch">Evaluate 2D neural surrogate or PINN fields locally in browser <code>float64</code>: measures discrete First-Law enthalpy leak, staggered MAC velocity divergence <code>||&nabla;&middot;u||_&infin;</code>, and pressure-Poisson residual <code>||L_h&phi; &minus; &nabla;&middot;u||_&infin;</code>, applies Dykstra alternating conservation projection and Helmholtz&ndash;Hodge projection (<code>&Pi;_FVM</code>), verifies second-order Taylor&ndash;Green grid convergence, and signs a WebCrypto SHA-256 certificate.</p>

        <div class="pn-presets" role="group" aria-label="Select neural PDE or PINN conservation preset">
          <button type="button" class="is-active" data-pinn-preset="soft_pinn_leak">01 &middot; Soft-PINN Thermal Leak</button>
          <button type="button" data-pinn-preset="cryo_underflow">02 &middot; Cryo Negative-Kelvin Underflow</button>
          <button type="button" data-pinn-preset="mhd_div">03 &middot; MHD Divergence Pollution</button>
          <button type="button" data-pinn-preset="clean_fvm">04 &middot; Clean FVM Reference</button>
          <button type="button" data-pinn-preset="taylor_green">05 &middot; Taylor&ndash;Green Vortex Convergence</button>
        </div>

        <div class="pn-card">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.65rem;margin-bottom:.7rem">
            <span id="pinn-status-pill" class="of-pill is-warn" style="margin:0">Soft-PINN violation caught &rarr; projected by &Pi;_FVM</span>
            <label style="font-family:var(--font-mono);font-size:.71rem;color:var(--ink-2)">
              Upload 24&times;24 CSV/JSON: <input id="pinn-file" type="file" accept=".csv,.json,.txt" style="font-size:.7rem;color:var(--px-accent)">
            </label>
          </div>
          <p id="pinn-filename" style="font-family:var(--font-mono);font-size:.7rem;color:var(--px-ok);margin:0 0 .75rem">Preset: Soft-PINN Thermal Leak (24&times;24 Cold Plate)</p>

          <dl class="pn-kpis">
            <div><dt>Pre 1st-Law Leak</dt><dd id="pinn-out-pre-fl" style="color:var(--px-warn)">&mdash;</dd></div>
            <div><dt>Post &Pi;_FVM Leak</dt><dd id="pinn-out-post-fl" style="color:var(--px-ok)">&mdash;</dd></div>
            <div><dt>Pre MAC ||&nabla;&middot;u||&infin;</dt><dd id="pinn-out-pre-div" style="color:var(--px-warn)">&mdash;</dd></div>
            <div><dt>Post MAC ||&nabla;&middot;u||&infin;</dt><dd id="pinn-out-post-div" style="color:var(--px-ok)">&mdash;</dd></div>
            <div><dt>Min Temp (Positivity)</dt><dd id="pinn-out-min">&mdash;</dd></div>
            <div><dt>RMS Shift ||&Delta;||</dt><dd id="pinn-out-l2">&mdash;</dd></div>
            <div><dt>Poisson Residual</dt><dd id="pinn-out-pres" style="color:var(--px-ok)">&mdash;</dd></div>
            <div><dt>TG O(h&sup2;) Order p</dt><dd id="pinn-out-order" style="color:var(--px-ok)">&mdash;</dd></div>
          </dl>

          <div class="pn-cv-wrap">
            <canvas id="pinn-cv" width="680" height="248" role="img" aria-label="Three-panel heatmap comparing unprojected Soft-PINN field, hard-projected Pi_FVM field, and signed correction delta"></canvas>
          </div>

          <div class="pn-cv-wrap">
            <canvas id="pinn-conv-cv" width="680" height="210" role="img" aria-label="Two-panel diagnostic plot showing SOR pressure-Poisson residual history and Taylor-Green vortex second-order grid convergence"></canvas>
          </div>

          <div id="pinn-sha" class="pn-sha">WebCrypto SHA-256 certificate: computing...</div>

          <div class="actions">
            <button type="button" class="btn btn-primary" id="pinn-dl-json">Export Certified Field &amp; Receipt (.json)</button>
            <a class="btn" href="../diligence.html#receipt-verifier">Verify Receipt in Diligence Room &rarr;</a>
            <a class="btn" href="../lawbench.html">Open Periastra Guard &amp; LawBench &rarr;</a>
            <a class="btn" href="../contact.html?preset=guard#inquire">Scope Guard Integration &rarr;</a>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/pinn-checker.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Client-side float64 2D MAC PINN conservation inspector with Dykstra enthalpy projection, "
            "Helmholtz-Hodge Poisson residual diagnostics, Taylor-Green O(h^2) grid convergence, and SHA-256 receipts."
        ),
        og_image="assets/og-periastra.png",
        extra=extra,
    )

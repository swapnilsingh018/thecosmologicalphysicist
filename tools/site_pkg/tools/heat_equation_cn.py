"""Builder for workbench/heat-equation-cn.html — 1D Crank-Nicolson & 2D Anisotropic Peaceman-Rachford ADI Lab."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_heat_equation_cn():
    short_title = "Heat diffusion Crank-Nicolson and 2D ADI"
    assumptions = (
        "Linear constant-property parabolic heat conduction in 1D and 2D on [0, L] and [0, L]^2 with "
        "homogeneous Dirichlet boundary temperature T = 0, uniform Cartesian spacing, and no internal "
        "heat generation, radiation, or phase change. The 2D Peaceman-Rachford alternating direction "
        "implicit (ADI) factorization is unconditionally stable and second-order accurate O(dt^2 + h^2) "
        "across anisotropic diffusivity ratios alpha_y / alpha_x, while high Fourier numbers on "
        "discontinuous initial steps exhibit Crank-Nicolson Nyquist oscillation compared to L0-stable "
        "Backward Euler."
    )

    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/heat-equation-cn.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Client-side float64 1D Crank-Nicolson, Backward Euler, and explicit FTCS stability verifier "
                    "coupled with a 2D anisotropic Peaceman-Rachford ADI thermal conduction solver benchmarked "
                    "against exact analytical 2D Fourier eigenmodes."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-heat-equation-cn.js?v={v("assets/v3/tool-heat-equation-cn.js")}"></script>'
        + """
  <style>
    .cn-wrap { padding: 4.2rem 0 3.5rem; }
    .cn-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .cn-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .cn-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .cn-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .cn-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .cn-grid { grid-template-columns: minmax(0, 1fr); } }
    .cn-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .cn-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem; }
    .cn-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .cn-fields input, .cn-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .48rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .cn-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 780px) { .cn-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .cn-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .cn-kpis dt { font-family: var(--font-mono); font-size: .60rem; color: var(--ink-3); letter-spacing: .03em; }
    .cn-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .76rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .cn-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .75rem; }
    .cn-cv-wrap canvas { width: 100%; display: block; }
    .cn-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .cn-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = f"""
    <section class="cn-wrap" data-cn-tool>
      <div class="wrap">
        <p class="cn-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline workbench</a> &middot; numerical PDEs &middot; Von Neumann stability and 2D ADI</p>
        <h1 style="margin:0 0 .55rem">{short_title}</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> solver pairing 1D Crank&ndash;Nicolson, L<sub>0</sub>-stable Backward Euler, and explicit FTCS against exact Fourier series with a live <strong>2D anisotropic Peaceman&ndash;Rachford ADI</strong> solver for <code>&part;T/&part;t = &alpha;<sub>x</sub>&part;&sup2;T/&part;x&sup2; + &alpha;<sub>y</sub>&part;&sup2;T/&part;y&sup2;</code>.</p>

        <div class="cn-presets" role="group" aria-label="Load parabolic PDE stability presets">
          <button type="button" data-cn-preset="aniso_2d">2D anisotropic plume (&alpha;<sub>y</sub>/&alpha;<sub>x</sub> = 0.20)</button>
          <button type="button" data-cn-preset="stable_cn">Stable sub-critical (Fo = 0.42)</button>
          <button type="button" class="is-active" data-cn-preset="ftcs_blowup">FTCS Nyquist blow-up (Fo = 0.65)</button>
          <button type="button" data-cn-preset="step_ringing">Top-hat step ringing (Fo = 1.80)</button>
          <button type="button" data-cn-preset="gaussian_refine">Gaussian pulse and order check</button>
        </div>

        <div class="cn-grid">
          <div class="cn-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Discretization and anisotropy inputs</h2>
            <div class="cn-fields">
              <label style="grid-column:1/-1">Initial condition T(x, y, 0)
                <select id="cn-ic">
                  <option value="sine_nyq" selected>Fundamental sin(&pi;x/L) + 1e-12 Nyquist</option>
                  <option value="top_hat">Discontinuous top-hat step [0.3L, 0.7L]</option>
                  <option value="gaussian">Centered Gaussian hotspot</option>
                </select>
              </label>
              <label>Grid intervals N<sub>x</sub><input id="cn-nx" type="number" step="4" min="16" max="120" value="40"></label>
              <label>Fourier number Fo<sub>x</sub><input id="cn-fo" type="number" step="0.05" min="0.10" max="2.50" value="0.65"></label>
              <label>Diffusivity &alpha;<sub>x</sub> (m&sup2;/s)<input id="cn-alpha" type="number" step="0.1" min="0.05" max="5.0" value="1.0"></label>
              <label>Anisotropy &alpha;<sub>y</sub>/&alpha;<sub>x</sub><input id="cn-aniso" type="number" step="0.05" min="0.10" max="4.0" value="0.25"></label>
              <label>Horizon t<sub>end</sub> (s)<input id="cn-t_end" type="number" step="0.005" min="0.002" max="0.50" value="0.05"></label>
              <label>Domain length L (m)<input id="cn-length_m" type="number" step="0.2" min="0.2" max="5.0" value="1.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="cn-share-url">Copy shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="cfd-gci.html">Roache 3-grid GCI &rarr;</a>
              <a class="btn" href="pinn-checker.html">PINN conservation checker &rarr;</a>
            </div>
          </div>

          <div class="cn-card">
            <span id="cn-status-pill" class="of-pill is-warn">Explicit FTCS unstable</span>
            <dl class="cn-kpis">
              <div><dt>1D CN (L<sub>2</sub> / L<sub>&infin;</sub>)</dt><dd id="cn-out-cn" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>1D Backward Euler</dt><dd id="cn-out-be">&mdash;</dd></div>
              <div><dt>1D Explicit FTCS</dt><dd id="cn-out-ftcs">&mdash;</dd></div>
              <div><dt>CN 2-grid order</dt><dd id="cn-out-ord" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>2D ADI L<sub>2</sub> vs exact</dt><dd id="cn-out-adi" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>2D anisotropy &amp; peak</dt><dd id="cn-out-aniso">&mdash;</dd></div>
              <div><dt>Nyquist |G(&pi;)|</dt><dd id="cn-out-spec">&mdash;</dd></div>
              <div><dt>Time integration grid</dt><dd id="cn-out-grid">&mdash;</dd></div>
            </dl>

            <div class="cn-cv-wrap">
              <canvas id="cn-cv" width="680" height="285" role="img" aria-label="Dual numerical PDE verification plot comparing 1D spatial temperature profiles T(x, t_end) on the left and Von Neumann spectral amplification curves |G(kappa dx)| against the |G|=1 stability ceiling on the right"></canvas>
            </div>
            <div class="cn-cv-wrap">
              <canvas id="cn-adi-cv" width="680" height="250" role="img" aria-label="2D anisotropic Peaceman-Rachford ADI thermal field heatmap on the left and orthogonal horizontal versus vertical midline temperature profiles against exact 2D Fourier decay on the right"></canvas>
            </div>

            <details style="margin:0 0 .75rem">
              <summary style="font-family:var(--font-mono);font-size:.7rem;letter-spacing:.08em;color:var(--px-accent-soft);cursor:pointer;margin-bottom:.45rem">LaTeX convergence table (booktabs)</summary>
              <pre id="cn-latex" class="cn-pre"></pre>
            </details>
            <div id="cn-sha" class="cn-sha">WebCrypto SHA-256 certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="cn-copy-latex">Copy LaTeX table</button>
              <button type="button" class="btn" id="cn-dl-csv">Download profile CSV</button>
              <button type="button" class="btn" id="cn-dl-json">Export verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/heat-equation-cn.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Client-side float64 1D Crank-Nicolson stability verifier and 2D anisotropic Peaceman-Rachford "
            "ADI heat conduction solver benchmarked against exact 2D Fourier eigenmodes."
        ),
        og_image="assets/og-periastra.png",
        extra=extra,
    )

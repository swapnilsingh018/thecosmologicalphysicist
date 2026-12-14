"""Builder for workbench/neural-pde-ood.html (Neural PDE OOD + FVM conservation projection)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_neural_pde_ood():
    short_title = "Neural PDE OOD and FVM projection"
    assumptions = (
        "Trains an 18-sample regularized Gaussian-RBF surrogate in browser float64 on a 1D steady "
        "upwind finite-volume convection-diffusion channel (N = 64 cells, Pe in [2, 12], q_spot in "
        "[10, 60], x_s in [0.35, 0.65]). Orthogonal macro-volume projection enforces m discrete "
        "conservation laws (m = 1 global First Law up to m = 16 macro-volumes) and guarantees "
        "non-increasing L2 error relative to the exact FVM truth, but does not replace full fine-grid "
        "FVM solves when the conformal OOD gate triggers escalation."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/neural-pde-ood.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Interactive float64 comparison of an in-browser trained neural PDE surrogate "
                    "in-distribution and out-of-distribution, before and after orthogonal "
                    "finite-volume conservation projection."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-neural-pde-ood.js?v={v("assets/v3/tool-neural-pde-ood.js")}"></script>'
        + """
  <style>
    .np-wrap { padding: 4.2rem 0 3.5rem; }
    .np-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .np-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .np-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .np-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .np-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .np-grid { grid-template-columns: minmax(0, 1fr); } }
    .np-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .np-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .np-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .np-fields input, .np-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .np-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .np-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .np-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .np-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .np-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .np-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .np-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="np-wrap" data-npood-tool>
      <div class="wrap">
        <p class="np-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · scientific ML · OOD conservation projection</p>
        <h1 style="margin:0 0 .55rem">Neural PDE OOD and FVM projection</h1>
        <p class="lede" style="max-width:74ch">Trains an in-browser Gaussian-RBF neural surrogate on 18 in-distribution 1D convection–diffusion FVM solutions (<code>Pe ∈ [2, 12]</code>, <code>q_spot ∈ [10, 60]</code>, <code>x_s ∈ [0.35, 0.65]</code>), then tests it in-distribution and out-of-distribution with and without orthogonal finite-volume conservation projection <code>&Pi;_FVM</code> and split-conformal residual escalation.</p>

        <div class="np-presets" role="group" aria-label="Load in-distribution and OOD surrogate presets">
          <button type="button" class="is-active" data-np-preset="id_nominal">In-Distribution Nominal (Pe = 6)</button>
          <button type="button" data-np-preset="ood_peclet">OOD High Peclet (Pe = 42)</button>
          <button type="button" data-np-preset="ood_hotspot">OOD Extreme Hotspot (q = 180)</button>
          <button type="button" data-np-preset="ood_shifted">OOD Shifted Spot (x_s = 0.86)</button>
        </div>

        <div class="np-grid">
          <div class="np-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Query regime and projector controls</h2>
            <div class="np-fields">
              <label>Peclet Pe (ID: 2–12)<input id="np-pe" type="number" step="1" min="0.5" max="80" value="6"></label>
              <label>Hotspot q_spot (ID: 10–60)<input id="np-qspot" type="number" step="5" min="0" max="260" value="35"></label>
              <label>Spot center x_s (ID: 0.35–0.65)<input id="np-xs" type="number" step="0.02" min="0.10" max="0.92" value="0.50"></label>
              <label>Base load q_0 (W/m)<input id="np-q0" type="number" step="2" min="0" max="60" value="12"></label>
              <label>Inlet temp T_in (°C)<input id="np-tin" type="number" step="1" min="15" max="50" value="25"></label>
              <label>FVM Macro-Volumes m
                <select id="np-mvol">
                  <option value="1">m = 1 (Global First Law)</option>
                  <option value="4">m = 4 (4 Macro-Volumes)</option>
                  <option value="8" selected>m = 8 (8 Macro-Volumes)</option>
                  <option value="16">m = 16 (16 Macro-Volumes)</option>
                </select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="np-dl-csv">Export Profiles CSV</button>
              <button type="button" class="btn" id="np-dl-json">Export Summary JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../essays/why-neural-pdes-fail-ood.html">Read OOD Conservation Essay →</a>
              <a class="btn" href="pinn-checker.html">2D MAC PINN Inspector →</a>
            </div>
          </div>

          <div class="np-card">
            <div id="np-badge" class="of-pill is-ok">In-distribution · conformal gate pass</div>
            <dl class="np-kpis">
              <div><dt>Raw Surrogate Rel. L2</dt><dd id="np-out-l2raw">—</dd></div>
              <div><dt>Projected Π_FVM Rel. L2</dt><dd id="np-out-l2proj">—</dd></div>
              <div><dt>Raw First-Law Leak</dt><dd id="np-out-flraw">—</dd></div>
              <div><dt>Projected First-Law Leak</dt><dd id="np-out-flproj">—</dd></div>
              <div><dt>Conformal Residual / q_95</dt><dd id="np-out-conf">—</dd></div>
              <div><dt>Pythagorean Identity Err</dt><dd id="np-out-pyth">—</dd></div>
            </dl>
            <div class="np-cv-wrap">
              <canvas id="np-cv" width="640" height="300" aria-label="Comparison of exact FVM temperature profile against raw and conservation-projected neural PDE surrogate"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Projection · T_proj = T_raw + Mᵀ(M Mᵀ)⁻¹(C b − M T_raw), where M = C A aggregates m macro control-volume balances. By Hilbert orthogonality, ||T_proj − T_FVM||₂ ≤ ||T_raw − T_FVM||₂ for all queries.</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/neural-pde-ood.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 neural PDE surrogate evaluated in-distribution and out-of-distribution "
            "against exact 1D FVM ground truth, before and after orthogonal macro-volume conservation projection."
        ),
        extra=extra,
    )

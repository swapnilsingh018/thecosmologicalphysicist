"""Builder for workbench/hbm4-thermal.html (HBM4 Keller pseudo-arclength fold solver)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_hbm4_thermal():
    short_title = "HBM4 coupled electro-thermal runaway solver"
    assumptions = (
        "Solves a 1D vertical K-tier lumped thermal resistance network with Arrhenius leakage "
        "and C2-smoothed JEDEC refresh self-heating via Keller bordered pseudo-arclength "
        "continuation, tracing both stable and unstable equilibrium branches around the "
        "saddle-node fold det(J_T) = 0. Neglects lateral in-plane heat spreading, package "
        "warpage, and transient power-gating dynamics."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/hbm4-thermal.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 Keller bordered pseudo-arclength continuation solver for "
                    "K-tier HBM4 stacks tracing stable and unstable branches around the "
                    "saddle-node thermal runaway fold Q_crit."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hbm4-thermal.js?v={v("assets/v3/tool-hbm4-thermal.js")}"></script>'
        + """
  <style>
    .hm-wrap { padding: 4.2rem 0 3.5rem; }
    .hm-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hm-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .hm-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .hm-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .hm-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hm-grid { grid-template-columns: minmax(0, 1fr); } }
    .hm-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hm-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .hm-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .hm-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .hm-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .hm-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .hm-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .hm-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .hm-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .85rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .hm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .hm-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="hm-wrap" data-hbm4-tool>
      <div class="wrap">
        <p class="hm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · electro-thermal continuation · saddle-node fold</p>
        <h1 style="margin:0 0 .55rem">HBM4 coupled electro-thermal runaway solver</h1>
        <p class="lede" style="max-width:74ch">Applies <strong>Keller bordered pseudo-arclength continuation</strong> to the K-tier HBM4 vertical thermal resistance network with Arrhenius leakage and C²-smoothed JEDEC <code>2<sup>(&Delta;T/10)</sup></code> refresh heating. Traces both the stable lower branch and the unstable upper branch right around the turning point <code>det(J_T) = 0</code> and compares against the 1-tier lumped analytic fold.</p>

        <div class="hm-presets" role="group" aria-label="Select 3D HBM thermal stack preset">
          <button type="button" class="is-active" data-hbm-preset="hbm4_16hi">16-Hi HBM4 Nominal (56 W)</button>
          <button type="button" data-hbm-preset="hbm4_32hi">32-Hi HBM4 Stack (72 W)</button>
          <button type="button" data-hbm-preset="hbm3e_12hi">12-Hi HBM3E Production</button>
          <button type="button" data-hbm-preset="edge_runaway">24-Hi Past Fold Wall (Runaway)</button>
        </div>

        <div class="hm-grid">
          <div class="hm-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Stack and packaging parameters</h2>
            <div class="hm-fields">
              <label>DRAM Tiers (K-Hi)<input id="hbm-tiers" type="number" step="1" min="1" max="36" value="16"></label>
              <label>DRAM Stack Q (W)<input id="hbm-qstack" type="number" step="2" min="5" max="150" value="42"></label>
              <label>Base Logic Die Q (W)<input id="hbm-qbase" type="number" step="1" min="0" max="50" value="14"></label>
              <label>Cold-Plate T_cool (°C)<input id="hbm-tcool" type="number" step="1" min="15" max="55" value="32"></label>
              <label>Top Cold-Plate R_cp (K/W)<input id="hbm-rcp" type="number" step="0.02" min="0.1" max="1.2" value="0.35"></label>
              <label>Inter-Tier TSV R_tsv (K/W)<input id="hbm-rtier" type="number" step="0.005" min="0.005" max="0.25" value="0.045"></label>
              <label>Base Leakage Share (%)<input id="hbm-leak" type="number" step="1" min="2" max="100" value="16"></label>
              <label>Arrhenius E_a (eV)<input id="hbm-ea" type="number" step="0.02" min="0.2" max="0.85" value="0.48"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="hbm-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" id="hbm-export-json">Export JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../gpu-datacenter-physics.html">Open DiffCool-3D Solver →</a>
              <a class="btn" href="../essays/32-hi-hbm-thermal-runaway.html">Read 32-Hi Runaway Essay →</a>
            </div>
          </div>

          <div class="hm-card">
            <div id="hbm-badge" class="of-pill is-ok">Thermally stable</div>
            <dl class="hm-kpis">
              <div><dt>Peak Base-Die T_max</dt><dd id="hbm-out-peak">—</dd></div>
              <div><dt>Top Tier T_top</dt><dd id="hbm-out-top">—</dd></div>
              <div><dt>Coupled Power Q_eff</dt><dd id="hbm-out-qeff">—</dd></div>
              <div><dt>Exact Fold Q_crit / T_fold</dt><dd id="hbm-out-qcrit">—</dd></div>
              <div><dt>Power Margin to Fold</dt><dd id="hbm-out-mw">—</dd></div>
              <div><dt>Fold Residual ||F||_∞</dt><dd id="hbm-out-mc">—</dd></div>
            </dl>
            <div class="hm-cv-wrap">
              <canvas id="hbm-cv" width="640" height="285" aria-label="Dual chart showing Keller pseudo-arclength stable and unstable branches around the HBM4 saddle-node fold and vertical tier profile"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Continuation · Bordered (K+1)×(K+1) Keller Newton corrector traverses det(J_T) = 0 smoothly, tracing both the stable branch (green) and unstable saddle branch (dashed red).</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/hbm4-thermal.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Free float64 Keller bordered pseudo-arclength continuation solver for K-tier HBM4 "
            "stacks locating the exact saddle-node thermal runaway fold Q_crit and unstable upper branch."
        ),
        extra=extra,
    )

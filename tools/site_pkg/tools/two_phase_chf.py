"""Builder for workbench/two-phase-chf.html (Two-phase microchannel boiling and CHF)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_two_phase_chf():
    short_title = "Two-phase microchannel flow boiling and CHF"
    assumptions = (
        "Evaluates steady 1D uniform-flux microchannel flow boiling across 80 axial control volumes "
        "for saturated Water (101 kPa), R134a (887 kPa), and HFE-7100 (101 kPa) assuming uniform "
        "flow distribution across N_ch rectangular channels with 3-sided perimeter heating. Combines "
        "Lockhart–Martinelli / Mishima–Hibiki two-phase frictional multipliers, Zivi slip void "
        "fraction for accelerational pressure drop, Kandlikar (1990/2004) and Chen (1966) heat "
        "transfer correlations, and Katto–Ohno (1984) Weber-number CHF. Neglects Ledinegg two-phase "
        "flow instability, conjugate 3D fin base spreading, and post-dryout mist cooling."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/two-phase-chf.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 1D microchannel two-phase flow boiling and critical heat flux "
                    "solver combining Lockhart-Martinelli pressure drop, Chen (1966) and Kandlikar "
                    "(1990) heat transfer coefficients, and Katto-Ohno (1984) CHF."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-two-phase-chf.js?v={v("assets/v3/tool-two-phase-chf.js")}"></script>'
        + """
  <style>
    .tpc-wrap { padding: 4.2rem 0 3.5rem; }
    .tpc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .tpc-presets, .tpc-views { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .tpc-views { margin: 0 0 .7rem; }
    .tpc-presets button, .tpc-views button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .tpc-presets button.is-active, .tpc-views button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .tpc-grid { display: grid; grid-template-columns: minmax(0, 335px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .tpc-grid { grid-template-columns: minmax(0, 1fr); } }
    .tpc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .tpc-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .72rem; }
    .tpc-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .tpc-fields input, .tpc-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .tpc-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .8rem; }
    @media (max-width: 680px) { .tpc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .tpc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .tpc-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .tpc-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .tpc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .65rem; }
    .tpc-cv-wrap canvas { width: 100%; display: block; }
    .tpc-note { font-family: var(--font-mono); font-size: .68rem; color: var(--ink-3); margin: 0 0 .75rem; line-height: 1.5; font-variant-numeric: tabular-nums; }
    .tpc-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
  </style>"""
    )

    body = """
    <section class="tpc-wrap" data-tpc-tool>
      <div class="wrap">
        <p class="tpc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; two-phase cooling &middot; flow boiling and CHF</p>
        <h1 style="margin:0 0 .55rem">Two-phase microchannel flow boiling and CHF</h1>
        <p class="lede" style="max-width:78ch">Computes 1D axial equilibrium quality <code>x_e(z)</code>, Lockhart&ndash;Martinelli two-phase frictional and Zivi accelerational pressure drops, Kandlikar (1990) and Chen (1966) boiling heat transfer coefficients, and the Katto&ndash;Ohno (1984) critical heat flux (CHF) safety margin across parallel rectangular microchannels.</p>

        <div class="tpc-presets" role="group" aria-label="Select two-phase microchannel cold-plate preset">
          <button type="button" class="is-active" data-tpc-preset="r134a_dc">R134a Cold Plate (1.4 kW)</button>
          <button type="button" data-tpc-preset="hfe_nom">HFE-7100 Dielectric (900 W)</button>
          <button type="button" data-tpc-preset="water_hp">Water High-Flux (1.8 kW)</button>
          <button type="button" data-tpc-preset="chf_wall">R134a Near CHF Wall (2.2 kW)</button>
        </div>

        <div class="tpc-grid">
          <div class="tpc-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Fluid and channel parameters</h2>
            <div class="tpc-fields">
              <label style="grid-column:1/-1"><span>Working Fluid (Saturated)</span>
                <select id="tpc-fluid">
                  <option value="r134a" selected>R134a (887 kPa, T_sat = 35 °C)</option>
                  <option value="hfe7100">HFE-7100 (101 kPa, T_sat = 61 °C)</option>
                  <option value="water">Water (101 kPa, T_sat = 100 °C)</option>
                </select>
              </label>
              <label><span>Plate Heat Load Q (W)</span><input id="tpc-q_tot" type="number" step="50" min="10" max="6000" value="1400"></label>
              <label><span>Total Mass Flow m_dot (g/s)</span><input id="tpc-mdot_gps" type="number" step="1" min="1" max="80" value="14"></label>
              <label><span>Parallel Channels N_ch</span><input id="tpc-n_ch" type="number" step="2" min="4" max="200" value="72"></label>
              <label><span>Channel Width W (um)</span><input id="tpc-w_um" type="number" step="20" min="80" max="1500" value="300"></label>
              <label><span>Channel Height H (um)</span><input id="tpc-h_um" type="number" step="50" min="150" max="3000" value="900"></label>
              <label><span>Heated Length L (mm)</span><input id="tpc-l_mm" type="number" step="5" min="10" max="150" value="50"></label>
              <label><span>Inlet Subcooling dT_sub (K)</span><input id="tpc-dt_sub" type="number" step="0.5" min="0" max="40" value="3.0"></label>
              <label><span>Two-Phase C Correlation</span>
                <select id="tpc-c_mode">
                  <option value="chisholm" selected>Chisholm (1967) C = 5..20</option>
                  <option value="mishima">Mishima-Hibiki (1996) C(D_h)</option>
                </select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="tpc-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" id="tpc-dl-csv">Export Axial CSV</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="tpc-dl-json">Export Summary JSON</button>
              <a class="btn" href="coldplate-designer.html">Single-Phase CAD &rarr;</a>
            </div>
          </div>

          <div class="tpc-card">
            <span id="tpc-badge" class="of-pill is-ok">Computing two-phase microchannel balance...</span>
            <dl class="tpc-kpis">
              <div><dt>CHF Safety Margin (q_CHF/q)</dt><dd id="tpc-out-margin">1.44x</dd></div>
              <div><dt>Total Two-Phase dP_tot</dt><dd id="tpc-out-dp">0.00 kPa</dd></div>
              <div><dt>Exit Quality x_e,out</dt><dd id="tpc-out-xout">0.568</dd></div>
              <div><dt>Kandlikar Peak T_w</dt><dd id="tpc-out-twk">42.0 °C</dd></div>
              <div><dt>Chen Peak T_w</dt><dd id="tpc-out-twc">46.8 °C</dd></div>
              <div><dt>Enthalpy Closure Err</dt><dd id="tpc-out-eb">0.00e+00</dd></div>
            </dl>

            <div class="tpc-views" role="group" aria-label="Select right plot curve">
              <button type="button" class="is-active" data-tpc-view="htc">Right Plot: HTC h(z) Comparison</button>
              <button type="button" data-tpc-view="dp">Right Plot: Axial dP(z) vs 1-Phase</button>
              <button type="button" data-tpc-view="chf">Right Plot: Katto-Ohno CHF vs G</button>
            </div>

            <div class="tpc-cv-wrap">
              <canvas id="tpc-cv" width="720" height="350" role="img" aria-label="Dual two-phase microchannel flow boiling chart showing axial wall temperature and equilibrium quality on the left and heat transfer coefficient, pressure drop, or Katto-Ohno CHF curve on the right"></canvas>
            </div>
            <p id="tpc-note" class="tpc-note">Hydraulic diameter D_h, mass flux G, boiling onset z_sat, and Katto–Ohno Weber CHF computed across 80 axial volumes.</p>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">LaTeX two-phase operating summary</h2>
            <pre id="tpc-latex" class="tpc-pre">Computes in browser...</pre>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/two-phase-chf.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 1D microchannel flow boiling solver computing Lockhart-Martinelli "
            "pressure drop, Kandlikar and Chen two-phase heat transfer coefficients, equilibrium "
            "quality, and Katto-Ohno (1984) critical heat flux margin."
        ),
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

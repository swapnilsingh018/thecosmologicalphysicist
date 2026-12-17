"""Builder for workbench/pbh-sigw.html (Scalar-induced gravitational wave background and PBH spectrum)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_pbh_sigw():
    short_title = "Scalar-induced gravitational waves and PBHs"
    assumptions = (
        "Computes scalar-induced gravitational wave (SIGW) energy density parameter Omega_GW(f) "
        "and primordial black hole (PBH) mass spectrum f(M) produced during radiation domination "
        "from enhanced primordial curvature perturbations P_zeta(k). Uses the Kohri–Terada "
        "(2018) radiation-era transfer kernel T(k, v, u) with exact analytical UV cutoffs, monochromatic "
        "or log-normal primordial power spectrum peak at wave number k_* (or mass M_PBH), and evaluates "
        "the resulting SGWB today via standard redshifting. Overlays PTA (EPTA/NANOGrav 15yr) and "
        "LISA power-law sensitivity curves. Assumes standard radiation equation of state w = 1/3 "
        "during SGWB production, Gaussian curvature perturbation statistics for Press–Schechter / "
        "Peak-Theory PBH abundance f_PBH, and neglects non-linear general relativistic corrections "
        "at second order beyond the standard Newtonian approximation."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/pbh-sigw.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 scalar-induced gravitational wave background and primordial "
                    "black hole mass spectrum calculator using Kohri-Terada radiation-era transfer "
                    "kernel, PTA and LISA sensitivity curves, and monochromatic/log-normal peaks."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pbh-sigw.js?v={v("assets/v3/tool-pbh-sigw.js")}"></script>'
        + """
  <style>
    .psg-wrap { padding: 4.2rem 0 3.5rem; }
    .psg-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .psg-tabs, .psg-views { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .psg-views { margin: 0 0 .7rem; }
    .psg-tabs button, .psg-views button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .psg-tabs button.is-active, .psg-views button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .psg-grid { display: grid; grid-template-columns: minmax(0, 350px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .psg-grid { grid-template-columns: minmax(0, 1fr); } }
    .psg-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .psg-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .72rem; }
    .psg-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .psg-fields input, .psg-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .psg-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: 1.1rem; }
    @media (max-width: 780px) { .psg-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .psg-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .55rem .65rem; }
    .psg-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .psg-kpis dd { margin: .2rem 0 0; font-family: var(--font-mono); font-size: .88rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .psg-canvas-wrap { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 10px; padding: .75rem; position: relative; }
    .psg-canvas { display: block; width: 100%; height: 410px; background: var(--px-card-2); border-radius: 6px; }
  </style>"""
    )

    body = """
    <section class="psg-wrap" data-pbh-sigw-tool>
      <div class="wrap">
        <p class="psg-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; Kohri–Terada (2018) Radiation Kernel &middot; PTA &amp; LISA Sensitivity</p>
        <h1 style="margin:0 0 .55rem">Scalar-Induced Gravitational Waves &amp; PBH Spectrum Calculator</h1>
        <p class="lede" style="max-width:74ch">Compute the present-day scalar-induced gravitational wave background (SGWB) <code>&Omega;<sub>GW</sub>(f)</code> and primordial black hole (PBH) mass spectrum <code>f(M)</code> generated from amplified primordial curvature perturbations <code>P<sub>zeta</sub>(k)</code> during radiation domination. Features the resonant peak at <code>f<sub>res</sub> = (2/&radic;3) f<sub>*</sub></code>, infrared power-law scaling, Press–Schechter abundance, and EPTA/NANOGrav plus LISA sensitivity curves.</p>

        <div class="psg-tabs" role="tablist" aria-label="PBH / SGWB Presets">
          <button type="button" class="is-active" data-psg-preset="pta">PTA Resonance (f<sub>*</sub> ~ 10<sup>-9</sup> Hz)</button>
          <button type="button" data-psg-preset="lisa">LISA Peak (f<sub>*</sub> ~ 10<sup>-2</sup> Hz)</button>
          <button type="button" data-psg-preset="asteroid">Asteroid PBH Window (M ~ 10<sup>-18</sup> M<sub>&odot;</sub>)</button>
          <button type="button" data-psg-preset="broad">Broad Log-Normal Spectrum</button>
        </div>

        <div class="psg-grid">
          <div class="psg-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Curvature Power Spectrum &amp; PBH Parameters</h2>
            <div class="psg-fields">
              <label>Spectrum Model
                <select id="psg-model">
                  <option value="monochromatic">Monochromatic Peak</option>
                  <option value="lognormal" selected>Log-Normal Peak</option>
                </select>
              </label>
              <label>Peak Amplitude A_s
                <input id="psg-amp" type="number" step="0.001" min="0.001" max="0.1" value="0.020">
              </label>
              <label>Peak Scale k_* (Mpc<sup>-1</sup>)
                <input id="psg-kstar" type="number" step="1e10" min="1e8" max="1e24" value="2e14">
              </label>
              <label>Log-Normal Width &sigma;
                <input id="psg-sigma" type="number" step="0.01" min="0.05" max="1.0" value="0.25">
              </label>
              <label>Critical Threshold &delta;<sub>c</sub>
                <input id="psg-deltac" type="number" step="0.005" min="0.35" max="0.65" value="0.450">
              </label>
              <label>Effective d.o.f. g_*
                <input id="psg-gstar" type="number" step="1" min="10" max="106.75" value="106.75">
              </label>
            </div>

            <div style="margin-top:1.1rem;display:flex;gap:.6rem;">
              <button type="button" id="psg-calc" class="btn btn-primary" style="flex:1;">Compute SGWB &amp; PBHs</button>
              <button type="button" id="psg-json" class="btn" style="flex:1;">Export JSON</button>
            </div>
          </div>

          <div class="psg-card">
            <div class="psg-kpis">
              <div>
                <dt>Resonant Frequency</dt>
                <dd id="psg-kpi-fres">-- Hz</dd>
              </div>
              <div>
                <dt>Peak SGWB &Omega;<sub>GW</sub></dt>
                <dd id="psg-kpi-omega">--</dd>
              </div>
              <div>
                <dt>Median PBH Mass</dt>
                <dd id="psg-kpi-mass">-- M<sub>&odot;</sub></dd>
              </div>
              <div>
                <dt>Total Abundance f<sub>PBH</sub></dt>
                <dd id="psg-kpi-fpbh">--</dd>
              </div>
            </div>

            <div class="psg-views" role="tablist" aria-label="Plot Views">
              <button type="button" class="is-active" data-psg-view="omega">SGWB &Omega;<sub>GW</sub>(f) vs PTA / LISA</button>
              <button type="button" data-psg-view="pbh">PBH Mass Spectrum f(M)</button>
              <button type="button" data-psg-view="power">Curvature P<sub>&zeta;</sub>(k)</button>
            </div>

            <div class="psg-canvas-wrap">
              <canvas id="psg-canvas" class="psg-canvas" aria-label="Scalar induced gravitational wave and PBH spectrum plot" role="img"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>
    """

    return wb_tool_page(
        path="workbench/pbh-sigw.html",
        body=body,
        short_title=short_title,
        assumptions=assumptions,
        description="Browser-side float64 scalar-induced gravitational wave background and primordial black hole spectrum calculator with Kohri-Terada radiation kernel and PTA/LISA sensitivity curves.",
        extra=extra,
    )

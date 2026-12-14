"""Builder for workbench/kerr-shadow-raytracer.html (Kerr geodesic raytracer)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_kerr_raytracer():
    short_title = "Kerr black hole shadow raytracer"
    assumptions = (
        "Integrates vacuum Boyer–Lindquist null geodesics in Mino time using fixed-step RK4 on a "
        "156 x 156 browser grid (24,336 rays, G = c = M = 1) with an optically thin equatorial "
        "Keplerian disk outside the Bardeen–Press–Teukolsky ISCO radius r_ISCO(a). Uses the "
        "closed-form Page–Thorne (1974) radiative flux F_PT(r) with zero torque at r_ISCO, "
        "Cunningham (1975) gravitational and Doppler redshift g = 1 / [u^t (1 - lambda Omega_K)], "
        "and bolometric Liouville beaming I_obs proportional to g^4 F_PT(r). Omits emission from "
        "the plunging region r < r_ISCO, non-thermal electrons, optical-depth self-absorption, "
        "magnetic turbulence, and synchrotron polarization."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/kerr-shadow-raytracer.html",
                "version": "2.0.0",
                "category": "ScientificApplication",
                "description": (
                    "Browser float64 Boyer-Lindquist Kerr null geodesic RK4 raytracer implementing "
                    "Page-Thorne (1974) thin-disk flux with zero-torque ISCO boundary condition, "
                    "Cunningham (1975) relativistic redshift g, Bardeen (1973) shadow curves, "
                    "isolated n >= 1 photon subrings, and 230 GHz EHT interferometric visibilities."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-kerr-raytracer.js?v={v("assets/v3/tool-kerr-raytracer.js")}"></script>'
        + """
  <style>
    .kerr-wrap { padding: 4.2rem 0 3.5rem; }
    .kerr-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .kerr-presets, .kerr-view-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .kerr-view-row { margin: 0 0 .7rem; }
    .kerr-presets button, .kerr-view-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .kerr-presets button.is-active, .kerr-view-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .kerr-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .kerr-grid { grid-template-columns: minmax(0, 1fr); } }
    .kerr-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .kerr-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .kerr-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .kerr-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .kerr-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .7rem; }
    @media (max-width: 680px) { .kerr-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .kerr-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .kerr-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .kerr-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .kerr-pt-bar { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .62rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); margin-bottom: .7rem; font-variant-numeric: tabular-nums; }
    .kerr-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .55rem; }
    .kerr-cv-wrap canvas { width: 100%; display: block; cursor: crosshair; }
    .kerr-probe { background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .45rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); margin-bottom: .75rem; font-variant-numeric: tabular-nums; }
    .kerr-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .kerr-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="kerr-wrap" data-kerr-tool>
      <div class="wrap">
        <p class="kerr-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; general relativity &middot; Kerr geodesic raytracer</p>
        <h1 style="margin:0 0 .55rem">Kerr black hole shadow raytracer</h1>
        <p class="lede" style="max-width:78ch">Integrates <code>24,336</code> Boyer&ndash;Lindquist null geodesics in Mino time using browser <code>float64</code> RK4 (<code>G = c = M = 1</code>). Shades equatorial Keplerian emission using the closed-form Page&ndash;Thorne (1974) thin-disk flux vanishing at <code>r_ISCO(a)</code>, Cunningham (1975) gravitational and Doppler redshift <code>g</code>, isolated <code>n &ge; 1</code> photon subrings, Bardeen (1973) critical shadow curves, and 230 GHz EHT visibility fringes.</p>

        <div class="kerr-presets" role="group" aria-label="Load astrophysical black hole presets">
          <button type="button" class="is-active" data-kerr-preset="m87">M87* (a = 0.90, &theta;&#8320; = 17&deg;)</button>
          <button type="button" data-kerr-preset="sgra">Sagittarius A* (a = 0.94, &theta;&#8320; = 52&deg;)</button>
          <button type="button" data-kerr-preset="thorne_edge">Thorne spin bound (a = 0.998, 85&deg;)</button>
          <button type="button" data-kerr-preset="schwarzschild">Schwarzschild limit (a = 0, 78&deg;)</button>
        </div>

        <div class="kerr-grid">
          <div class="kerr-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Spacetime and observer parameters</h2>
            <div class="kerr-fields">
              <label><span>Dimensionless Spin a/M</span><input id="kerr-spin" type="number" step="0.02" min="0.0" max="0.998" value="0.90"></label>
              <label><span>Inclination &theta;&#8320; (deg)</span><input id="kerr-inc_deg" type="number" step="2" min="4" max="89" value="17"></label>
              <label><span>Disk Outer Radius r<sub>out</sub> (M)</span><input id="kerr-r_out" type="number" step="1" min="8" max="22" value="14"></label>
              <label><span>Angular Scale &theta;<sub>g</sub> (&mu;as)</span><input id="kerr-theta_g" type="number" step="0.1" min="1.0" max="12.0" value="3.83"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="kerr-bardeen-toggle">Bardeen Curve: on</button>
              <button type="button" class="btn" id="kerr-right-toggle">Right Plot: EHT |V(b)|</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="kerr-pause">Pause Plasma Orbit</button>
              <button type="button" class="btn" id="kerr-share-url">Copy Shareable URL</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../quantum-worlds.html">Quantum Worlds Monograph &rarr;</a>
              <a class="btn" href="kepler-symplectic.html">Symplectic Orbit Lab &rarr;</a>
            </div>
          </div>

          <div class="kerr-card">
            <span id="kerr-status-pill" class="of-pill is-ok">Computing RK4 null geodesics...</span>
            <dl class="kerr-kpis">
              <div><dt>Horizon r<sub>+</sub> / Prograde r<sub>ISCO</sub></dt><dd id="kerr-out-horiz">1.4359 M / 2.3209 M</dd></div>
              <div><dt>Bardeen Shadow [&alpha;<sub>min</sub>, &alpha;<sub>max</sub>]</dt><dd id="kerr-out-shadow">[-6.663, +3.720] M</dd></div>
              <div><dt>EHT Shadow Diameter &amp; Shift</dt><dd id="kerr-out-uas">39.77 &mu;as</dd></div>
              <div><dt>Redshift g<sub>max</sub> / g<sub>min</sub></dt><dd id="kerr-out-doppler">0.946 / 0.654</dd></div>
              <div><dt>Photon Subring (n &ge; 1) Flux</dt><dd id="kerr-out-ring">0.0% flux</dd></div>
              <div><dt>Max Null Invariant |H<sub>u</sub>|</dt><dd id="kerr-out-inv">0.00e+00</dd></div>
            </dl>
            <div id="kerr-pt-bar" class="kerr-pt-bar">Page&ndash;Thorne (1974): F_PT(r_ISCO) = 0.0000 &middot; &eta;_NT = 15.58% &middot; r_peak = 3.441 M</div>

            <div class="kerr-view-row" role="group" aria-label="Select relativistic raytrace decomposition">
              <button type="button" class="is-active" data-kerr-view="full">Full GR Image (n=0+1+2)</button>
              <button type="button" data-kerr-view="n0">Direct Disk Only (n=0)</button>
              <button type="button" data-kerr-view="subring">Isolate Photon Ring (n &ge; 1)</button>
              <button type="button" data-kerr-view="gfactor">Redshift g-Factor Map</button>
            </div>

            <div class="kerr-cv-wrap">
              <canvas id="kerr-cv" width="720" height="335" role="img" aria-label="Dual relativistic black hole figure showing RK4 Kerr null geodesic raytraced Page-Thorne accretion disk with Bardeen critical curve on the left and 230 GHz EHT visibility or radial Page-Thorne flux on the right"></canvas>
            </div>
            <div id="kerr-probe" class="kerr-probe">Hover over the black hole image to inspect screen coordinates (&alpha;, &beta;), Carter constants (&lambda;, &eta;), equatorial crossings n, hit radius r/M, redshift factor g, Page&ndash;Thorne flux F_PT, and null invariant |H_u|.</div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">LaTeX relativistic observables summary</h2>
            <pre id="kerr-latex" class="kerr-pre">Computes in browser...</pre>
            <div id="kerr-sha" class="kerr-sha">WebCrypto SHA-256 checksum digest: awaiting calculation...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="kerr-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="kerr-dl-csv">Download Visibility CSV</button>
              <button type="button" class="btn" id="kerr-dl-json">Export Summary JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Check Digest Receipt &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/kerr-shadow-raytracer.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Client-side float64 Boyer-Lindquist Kerr null geodesic RK4 raytracer implementing "
            "Page-Thorne (1974) thin-disk emission, Cunningham redshift g, n >= 1 photon subrings, "
            "Bardeen critical curves, and 230 GHz EHT visibility spectra."
        ),
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

"""Builder for workbench/kepler-symplectic.html (4th-order Yoshida symplectic & 1PN GR Kepler propagator)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_kepler_symplectic():
    short_title = "Kepler symplectic and 1PN orbit propagator"
    assumptions = (
        "Propagates planar bound orbits in normalized units (GM = 1, semi-major axis a = 1, Newtonian period T = 2*pi) "
        "comparing fourth-order Yoshida (1990) and second-order Störmer-Verlet symplectic integrators against "
        "non-symplectic explicit Euler and classic RK4 baselines. Optional first post-Newtonian (1PN) general-relativistic "
        "precession uses the exact Schwarzschild radial effective potential V_1PN(r) = -1/r - alpha_GR * L^2 / r^3 "
        "(alpha_GR = GM / (c^2 a)), which preserves the symplectic structure and angular momentum exactly while matching "
        "Einstein's perihelion advance 6*pi*GM / (c^2 a (1 - e^2)) in the weak-field limit (alpha_GR << 1 - e). "
        "Neglects gravitational-wave radiation reaction (2.5PN), frame dragging (Lense-Thirring), and third-body perturbations."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/kepler-symplectic.html",
                "version": "2.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Client-side float64 orbital mechanics propagator comparing fourth-order Yoshida and Velocity Verlet "
                    "symplectic integrators against Euler and RK4, including 1PN General Relativity Schwarzschild "
                    "perihelion precession verified against Einstein's closed-form formula."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-kepler-symplectic.js?v={v("assets/v3/tool-kepler-symplectic.js")}"></script>'
        + """
  <style>
    .kp-wrap { padding: 4.2rem 0 3.5rem; }
    .kp-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .kp-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .kp-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .kp-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .kp-grid { display: grid; grid-template-columns: minmax(0, 335px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .kp-grid { grid-template-columns: minmax(0, 1fr); } }
    .kp-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .kp-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .kp-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .kp-fields input, .kp-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .kp-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 780px) { .kp-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .kp-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .kp-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); letter-spacing: .03em; }
    .kp-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .82rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .kp-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .kp-cv-wrap canvas { width: 100%; display: block; }
  </style>"""
    )

    body = f"""
    <section class="kp-wrap" data-kepler-tool>
      <div class="wrap">
        <p class="kp-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; Hamiltonian astrodynamics &amp; 1PN relativity</p>
        <h1 style="margin:0 0 .55rem">{short_title}</h1>
        <p class="lede" style="max-width:76ch">Compares fourth-order <strong>Yoshida symplectic</strong> and second-order <strong>St&ouml;rmer&ndash;Verlet</strong> integrators against explicit Euler and classic RK4 in browser <code>float64</code>, with optional 1PN Schwarzschild General Relativity perihelion precession benchmarked against Einstein&apos;s formula <code>6&pi;GM / (c&sup2;a(1&minus;e&sup2;))</code>.</p>

        <div class="kp-presets" role="group" aria-label="Load Keplerian and relativistic orbital presets">
          <button type="button" class="is-active" data-kep-preset="rel_rosette">1PN Relativistic Rosette (e = 0.60)</button>
          <button type="button" data-kep-preset="gto">Transfer Orbit (e = 0.72 &middot; vs Euler)</button>
          <button type="button" data-kep-preset="molniya">Molniya Orbit (e = 0.74 &middot; 80 Orbits vs RK4)</button>
          <button type="button" data-kep-preset="leo_long">Low-Eccentricity Endurance (150 Orbits)</button>
          <button type="button" data-kep-preset="comet_extreme">High-Eccentricity Comet (e = 0.82)</button>
        </div>

        <div class="kp-grid">
          <div class="kp-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Orbital and integrator parameters</h2>
            <div class="kp-fields">
              <label>Eccentricity e<input id="kep-ecc" type="number" step="0.02" min="0" max="0.86" value="0.60"></label>
              <label>Orbit count<input id="kep-orbits" type="number" step="5" min="5" max="250" value="25"></label>
              <label>Steps per orbit<input id="kep-steps" type="number" step="20" min="40" max="500" value="180"></label>
              <label>1PN parameter &alpha; = GM/(c&sup2;a)<input id="kep-gr" type="number" step="0.0005" min="0" max="0.006" value="0.0025"></label>
              <label>Symplectic scheme
                <select id="kep-sym"><option value="yoshida4" selected>Yoshida 4th-order</option><option value="verlet">Velocity Verlet 2nd</option></select>
              </label>
              <label>Baseline scheme
                <select id="kep-cmp"><option value="rk4" selected>Classic RK4</option><option value="euler">Explicit Euler</option></select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="kep-dl-json">Export verification JSON</button>
              <a class="btn" href="kerr-shadow-raytracer.html">Kerr geodesic raytracer &rarr;</a>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../projects/satellite-servicing.html">Satellite servicing study &rarr;</a>
            </div>
          </div>

          <div class="kp-card">
            <dl class="kp-kpis">
              <div><dt>Symplectic max |&Delta;E/E&#8320;|</dt><dd id="kep-out-syme" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>Symplectic max |&Delta;L/L&#8320;|</dt><dd id="kep-out-syml" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>Baseline max |&Delta;E/E&#8320;|</dt><dd id="kep-out-basee" style="color:var(--px-warn)">&mdash;</dd></div>
              <div><dt>Baseline max |&Delta;L/L&#8320;|</dt><dd id="kep-out-basel" style="color:var(--px-warn)">&mdash;</dd></div>
              <div><dt>Measured 1PN &Delta;&phi;/orbit</dt><dd id="kep-out-precess-num">&mdash;</dd></div>
              <div><dt>Einstein 1PN formula</dt><dd id="kep-out-precess-th">&mdash;</dd></div>
              <div><dt>Drift advantage</dt><dd id="kep-out-ratio">&mdash;</dd></div>
              <div><dt>Executed steps</dt><dd id="kep-out-steps">&mdash;</dd></div>
            </dl>
            <div class="kp-cv-wrap">
              <canvas id="kep-cv" width="640" height="280" aria-label="Dual orbital mechanics chart comparing symplectic and non-symplectic 2D Kepler and 1PN trajectories with log10 Hamiltonian energy drift"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Geometric mechanics &middot; Yoshida fourth-order composition preserves the symplectic 2-form dp &wedge; dq and angular momentum L = r &times; p while resolving 1PN Schwarzschild rosette precession.</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/kepler-symplectic.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Client-side float64 orbital mechanics propagator comparing fourth-order Yoshida and Velocity Verlet "
            "symplectic integrators against Euler and RK4, with 1PN General Relativity perihelion precession."
        ),
        og_image="assets/og-periastra.png",
        extra=extra,
    )

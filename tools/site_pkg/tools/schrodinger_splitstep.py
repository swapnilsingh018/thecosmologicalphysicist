"""Builder for workbench/schrodinger-splitstep.html — 1D TDSE Yoshida-4/Strang Split-Operator & Wigner Lab."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_schrodinger_splitstep():
    short_title = "Schrödinger split-step and Wigner lab"
    assumptions = (
        "Single-particle 1D non-relativistic time-dependent Schrödinger equation in atomic units "
        "(ħ = m = 1) on a periodic Fourier box of length L = 128 with N = 1024 grid points (Δx = 0.125). "
        "Fourth-order Yoshida composition and second-order Strang splitting are strictly unitary to "
        "machine precision when the absorbing boundary is off; enabling the quartic complex absorbing "
        "potential sponge near |x| > 0.78(L/2) intentionally damps outgoing tails to suppress periodic "
        "wrap-around. Wigner phase-space quasi-probability W(x, p) is evaluated on a truncated local "
        "window around the scattering region."
    )

    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/schrodinger-splitstep.html",
                "version": "2.0.0",
                "category": "ScientificApplication",
                "description": (
                    "Client-side float64 fourth-order Yoshida and Strang split-operator FFT quantum propagator "
                    "with optional quartic complex absorbing potential and live Wigner phase-space quasi-probability map."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-schrodinger-splitstep.js?v={v("assets/v3/tool-schrodinger-splitstep.js")}"></script>'
        + """
  <style>
    .qm-wrap { padding: 4.2rem 0 3.5rem; }
    .qm-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .qm-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .qm-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .qm-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .qm-grid { display: grid; grid-template-columns: minmax(0, 336px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .qm-grid { grid-template-columns: minmax(0, 1fr); } }
    .qm-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .qm-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .qm-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .qm-fields input, .qm-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .qm-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 780px) { .qm-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .qm-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .qm-kpis dt { font-family: var(--font-mono); font-size: .60rem; color: var(--ink-3); letter-spacing: .03em; }
    .qm-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .76rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .qm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .65rem; }
    .qm-cv-wrap canvas { width: 100%; display: block; }
    .qm-scrub-bar { display: flex; align-items: center; gap: .75rem; margin-bottom: .85rem; flex-wrap: wrap; }
    .qm-scrub-bar input[type="range"] { flex: 1; min-width: 140px; accent-color: var(--px-accent); }
    .qm-scrub-bar span { font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); font-variant-numeric: tabular-nums; }
    .qm-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .qm-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = f"""
    <section class="qm-wrap" data-qm-tool>
      <div class="wrap">
        <p class="qm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline workbench</a> &middot; quantum dynamics &middot; split-operator Fourier propagator</p>
        <h1 style="margin:0 0 .55rem">{short_title}</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> fourth-order Yoshida and Strang split-operator FFT quantum propagator (<code>&#8463; = m = 1</code>) resolving barrier tunneling, Fabry&ndash;P&eacute;rot resonance, Eckart scattering, coherent harmonic dynamics, optional absorbing boundaries, and live Wigner phase-space quasi-probability <code>W(x, p)</code>.</p>

        <div class="qm-presets" role="group" aria-label="Load quantum wavepacket scattering presets">
          <button type="button" class="is-active" data-qm-preset="rect_tunnel">Rectangular tunneling barrier</button>
          <button type="button" data-qm-preset="double_res">Resonant double barrier</button>
          <button type="button" data-qm-preset="eckart_sech">Smooth Eckart sech&sup2; barrier</button>
          <button type="button" data-qm-preset="harmonic_glauber">Harmonic coherent state</button>
        </div>

        <div class="qm-grid">
          <div class="qm-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Hamiltonian and propagator inputs</h2>
            <div class="qm-fields">
              <label style="grid-column:1/-1">Potential profile V(x)
                <select id="qm-kind">
                  <option value="rect" selected>Rectangular barrier V&#8320;</option>
                  <option value="double">Symmetric double barrier</option>
                  <option value="eckart">Smooth Eckart V&#8320; sech&sup2;(x/w)</option>
                  <option value="harmonic">Harmonic well &frac12;&omega;&sup2;x&sup2;</option>
                </select>
              </label>
              <label>Split integrator
                <select id="qm-scheme">
                  <option value="yoshida4" selected>Yoshida 4th-order</option>
                  <option value="strang2">Strang 2nd-order</option>
                </select>
              </label>
              <label>Absorbing boundary
                <select id="qm-cap">
                  <option value="off" selected>Off (unitary)</option>
                  <option value="on">On (quartic sponge)</option>
                </select>
              </label>
              <label id="qm-wrap-v0">Barrier height V&#8320; (Ha)<input id="qm-v0" type="number" step="0.5" min="0.5" max="25.0" value="7.5"></label>
              <label id="qm-wrap-width">Barrier width a / w<input id="qm-width" type="number" step="0.1" min="0.3" max="6.0" value="1.5"></label>
              <label id="qm-wrap-gap" style="display:none">Inner well gap d<input id="qm-gap" type="number" step="0.1" min="0.5" max="6.0" value="1.8"></label>
              <label id="qm-wrap-omega" style="display:none">Oscillator &omega;<input id="qm-omega" type="number" step="0.05" min="0.15" max="1.5" value="0.5"></label>
              <label>Initial momentum k&#8320;<input id="qm-k0" type="number" step="0.15" min="0.0" max="7.0" value="3.5"></label>
              <label>Packet width &sigma;&#8320;<input id="qm-sig0" type="number" step="0.1" min="0.6" max="5.0" value="2.4"></label>
              <label>Initial center x&#8320;<input id="qm-x0" type="number" step="1.0" min="-35.0" max="-4.0" value="-16.0"></label>
              <label>Evolution duration t<sub>end</sub><input id="qm-t_end" type="number" step="0.5" min="2.0" max="20.0" value="9.0"></label>
              <label style="grid-column:1/-1">Time step &Delta;t<input id="qm-dt" type="number" step="0.001" min="0.002" max="0.04" value="0.008"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="qm-play">Play time evolution</button>
              <button type="button" class="btn" id="qm-share-url">Copy shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../quantum-worlds.html">Quantum worlds monograph &rarr;</a>
              <a class="btn" href="heat-equation-cn.html">Spectral stability lab &rarr;</a>
            </div>
          </div>

          <div class="qm-card">
            <span id="qm-status-pill" class="of-pill is-ok">Unitary split-operator verified</span>
            <dl class="qm-kpis">
              <div><dt>Max unitarity |&#8214;&psi;&#8214;&sup2;&minus;1|</dt><dd id="qm-out-norm" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>Transmission vs analytic</dt><dd id="qm-out-trans" style="color:var(--px-ok)">&mdash;</dd></div>
              <div><dt>Reflected / trapped</dt><dd id="qm-out-refl">&mdash;</dd></div>
              <div><dt>Energy &#x27E8;H&#x27E9; and drift</dt><dd id="qm-out-energy">&mdash;</dd></div>
              <div><dt>Active frame &#x27E8;x&#x27E9;</dt><dd id="qm-out-pos">&mdash;</dd></div>
              <div><dt>Wigner negativity N<sub>W</sub></dt><dd id="qm-out-wigner">&mdash;</dd></div>
              <div><dt>Norm retained</dt><dd id="qm-out-retained">&mdash;</dd></div>
              <div><dt>Spectral FFT grid</dt><dd id="qm-out-grid">&mdash;</dd></div>
            </dl>

            <div class="qm-cv-wrap">
              <canvas id="qm-cv" width="680" height="285" role="img" aria-label="Dual quantum split-operator plot showing probability density |psi(x,t)|^2 with potential barrier V(x) on the left and analytical transmission spectrum T(E) or Ehrenfest trajectory on the right"></canvas>
            </div>
            <div class="qm-scrub-bar">
              <label for="qm-scrub" style="font-family:var(--font-mono);font-size:.68rem;color:var(--ink-2)">Time scrub</label>
              <input id="qm-scrub" type="range" min="0" max="100" step="1" value="100">
              <span id="qm-scrub-read">t = 0.00</span>
            </div>
            <div class="qm-cv-wrap">
              <canvas id="qm-wigner-cv" width="680" height="215" role="img" aria-label="Live Wigner phase-space quasi-probability distribution W(x,p) highlighting positive classical density in teal and non-classical quantum interference negativity in crimson"></canvas>
            </div>

            <details style="margin:0 0 .75rem">
              <summary style="font-family:var(--font-mono);font-size:.7rem;letter-spacing:.08em;color:var(--px-accent-soft);cursor:pointer;margin-bottom:.45rem">LaTeX observable table (booktabs)</summary>
              <pre id="qm-latex" class="qm-pre"></pre>
            </details>
            <div id="qm-sha" class="qm-sha">WebCrypto SHA-256 certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="qm-copy-latex">Copy LaTeX table</button>
              <button type="button" class="btn" id="qm-dl-csv">Download wavefunction CSV</button>
              <button type="button" class="btn" id="qm-dl-json">Export verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/schrodinger-splitstep.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Client-side float64 fourth-order Yoshida and Strang split-operator FFT quantum propagator "
            "with complex absorbing boundaries and live Wigner phase-space quasi-probability diagnostics."
        ),
        og_image="assets/og-periastra.png",
        extra=extra,
    )

"""Builder for workbench/cosmo-tensions.html (FLRW distances & H0/S8/w0-wa MCMC posterior)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_cosmo_tensions():
    short_title = "Cosmological tensions and FLRW distance explorer"
    assumptions = (
        "Computes spatially flat (Omega_k = 0) late-time FLRW distances and lookback time "
        "with CPL dark energy w(a) = w_0 + w_a(1 - a), omitting radiation density (Omega_r = 0, "
        "accurate for z <= 3). The browser Metropolis-Hastings sampler evaluates compressed "
        "Gaussian summary likelihoods for Planck, SH0ES, DESI BAO + SN, and weak-lensing probes "
        "for interactive exploration; full cosmological inference requires raw Boltzmann and "
        "nuisance-parameter likelihoods (e.g. Cobaya or MontePython)."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/cosmo-tensions.html",
                "version": "1.0.0",
                "category": "ScienceApplication",
                "description": (
                    "Browser float64 flat w0-wa FLRW distance calculator and 4D Metropolis-Hastings "
                    "MCMC posterior explorer for H0, S8, and w0-wa cosmological tensions."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-cosmo-tensions.js?v={v("assets/v3/tool-cosmo-tensions.js")}"></script>'
        + """
  <style>
    .ct-wrap { padding: 4.2rem 0 3.5rem; }
    .ct-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .ct-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .ct-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .ct-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .ct-grid { display: grid; grid-template-columns: minmax(0, 355px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .ct-grid { grid-template-columns: minmax(0, 1fr); } }
    .ct-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .ct-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .ct-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .ct-fields input, .ct-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .ct-checks { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .45rem; margin-top: .85rem; }
    .ct-checks label { display: flex; align-items: center; gap: .45rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); cursor: pointer; }
    .ct-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .ct-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .ct-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .ct-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .ct-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .ct-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .ct-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="ct-wrap" data-cosmo-tool>
      <div class="wrap">
        <p class="ct-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · cosmology · FLRW distances &amp; MCMC</p>
        <h1 style="margin:0 0 .55rem">Cosmological tensions and FLRW distance explorer</h1>
        <p class="lede" style="max-width:74ch">Computes flat FLRW distances <code>D_C(z)</code>, <code>D_L(z)</code>, <code>D_A(z)</code>, distance modulus <code>&mu;(z)</code>, and lookback time <code>t_L(z)</code> for CPL dark energy <code>w(a) = w_0 + w_a(1 &minus; a)</code> via 64-panel Simpson quadrature, paired with a live 4D browser Metropolis–Hastings sampler over <code>(H_0, S_8, w_0, w_a)</code>.</p>

        <div class="ct-presets" role="group" aria-label="Load cosmological model presets">
          <button type="button" class="is-active" data-ct-preset="planck">Planck 2018 Flat ΛCDM</button>
          <button type="button" data-ct-preset="desi_cpl">DESI + SN CPL (w_0, w_a)</button>
          <button type="button" data-ct-preset="shoes_late">SH0ES + Weak-Lensing Shift</button>
          <button type="button" data-ct-preset="eds_ref">Einstein–de Sitter (Ω_m = 1)</button>
        </div>

        <div class="ct-grid">
          <div class="ct-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Background parameters and probes</h2>
            <div class="ct-fields">
              <label>H_0 (km/s/Mpc)<input id="ct-h0" type="number" step="0.2" min="50" max="85" value="67.36"></label>
              <label>Matter Ω_m<input id="ct-om" type="number" step="0.01" min="0.0" max="1.0" value="0.315"></label>
              <label>Dark Energy w_0<input id="ct-w0" type="number" step="0.05" min="-1.8" max="-0.3" value="-1.00"></label>
              <label>Evolution w_a<input id="ct-wa" type="number" step="0.1" min="-2.5" max="1.5" value="0.00"></label>
              <label>Probe Redshift z<input id="ct-z" type="number" step="0.05" min="0.02" max="5.0" value="1.00"></label>
              <label>Posterior Plane
                <select id="ct-plane">
                  <option value="h0_s8" selected>(H_0, S_8) Tension Plane</option>
                  <option value="w0_wa">(w_0, w_a) CPL Plane</option>
                </select>
              </label>
            </div>
            <div class="ct-checks" aria-label="Select compressed likelihood probes for MCMC">
              <label><input id="ct-use-planck" type="checkbox" checked> Planck 2018 CMB</label>
              <label><input id="ct-use-shoes" type="checkbox" checked> SH0ES Distance Ladder</label>
              <label><input id="ct-use-desi" type="checkbox" checked> DESI BAO + SN</label>
              <label><input id="ct-use-wl" type="checkbox" checked> Weak Lensing (S_8)</label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="ct-dl-csv">Export Distance Table CSV</button>
              <button type="button" class="btn" id="ct-dl-json">Export Posterior JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="mcmc-diagnostics.html">MCMC Split-Rhat Diagnostics →</a>
              <a class="btn" href="../projects/running-hubble.html">Running Hubble Study →</a>
            </div>
          </div>

          <div class="ct-card">
            <div id="ct-badge" class="of-pill is-ok">Flat FLRW &amp; 4D MH posterior ready</div>
            <dl class="ct-kpis">
              <div><dt>D_C(z) / D_L(z)</dt><dd id="ct-out-dc">—</dd></div>
              <div><dt>D_A(z) / μ(z)</dt><dd id="ct-out-da">—</dd></div>
              <div><dt>Lookback t_L(z)</dt><dd id="ct-out-tl">—</dd></div>
              <div><dt>Posterior H_0 (mean ± σ)</dt><dd id="ct-out-h0">—</dd></div>
              <div><dt>Posterior S_8 / w_0</dt><dd id="ct-out-s8">—</dd></div>
              <div><dt>MH Accept / Duality Err</dt><dd id="ct-out-acc">—</dd></div>
            </dl>
            <div class="ct-cv-wrap">
              <canvas id="ct-cv" width="640" height="305" aria-label="Dual plot of flat FLRW luminosity and angular-diameter distances alongside 2D Metropolis-Hastings posterior contours"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Cosmology · Flat CPL E(z) integrated with 64-panel Simpson quadrature (c = 299792.458 km/s) and 4,000-step Metropolis–Hastings chain with 68% and 95% covariance contours.</p>
          </div>
        </div>
      </div>
    </section>"""

    wb_tool_page(
        "workbench/cosmo-tensions.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 flat w0-wa FLRW cosmological distance calculator and 4D "
            "Metropolis-Hastings posterior explorer for H0, S8, and w0-wa tensions."
        ),
        extra=extra,
    )

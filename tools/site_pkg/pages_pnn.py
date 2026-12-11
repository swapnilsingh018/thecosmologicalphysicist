"""Builder for Periastra PNN Workbench (pnn.html) — Certified Flux-Exact Hybrid Physics Neural Network."""

from .common import *
from .common import _quantum_portal_bar


def build_pnn():
    bm = json.loads((ROOT / "assets/v3/pnn-bench-data.json").read_text("utf8"))
    s = bm["summary"]
    gh_repo = "https://github.com/swapnilsingh018/periastra-pnn"

    rows_html = []
    for d in bm["per_domain"]:
        m = d["mixed_sweep_comparison"]
        al = d["active_learning"]
        for label, key, cls in (
            ("Data MLP", "data_mlp", ""),
            ("Vanilla Soft-PINN", "vanilla_soft_pinn", ""),
            ("Periastra Hybrid PNN", "periastra_hybrid_pnn", "rlvr-gold"),
        ):
            r = m[key]
            cons_str = f"{r['max_conservation_err']:.2e}" if key == "periastra_hybrid_pnn" else f"{r['max_conservation_err']*100:.1f}%"
            miss_cls = "rlvr-good" if r["unsafe_false_clearances"] == 0 else "rlvr-bad"
            err_cls = "rlvr-good" if key == "periastra_hybrid_pnn" else ""
            dom_cell = f"<td><strong>{e(d['domain_id'])}</strong><br><span style='color:var(--ink-3);font-size:.76rem'>{e(d['industry'])}</span></td>" if key == "data_mlp" else "<td style='color:var(--ink-3)'>↳</td>"
            rows_html.append(
                f"<tr>{dom_cell}"
                f"<td class='{cls}'><strong>{label}</strong></td>"
                f"<td class='num {err_cls}'>{r['mean_linf_err']:.3f} {e(d['unit'])}</td>"
                f"<td class='num'>{r['max_linf_err']:.2f} {e(d['unit'])}</td>"
                f"<td class='num {err_cls}'>{cons_str}</td>"
                f"<td class='num {miss_cls}'>{r['unsafe_false_clearances']} / {r['unsafe_true_count']}</td>"
                f"<td class='num'>{r['conformal_coverage']*100:.1f}%</td></tr>"
            )

    sdk_code = """import random
from periastra_pnn import CertifiedHybridPNN, verify_certificate

# 1. Train & split-conformal calibrate on a 12x12 AI Server Liquid Cold Plate
engine = CertifiedHybridPNN("coldplate_2d_cht", alpha=0.05, tolerance=2.5)
engine.fit_and_calibrate(n_train=90, n_cal=60, epochs=35)

# 2. Evaluate an unseen OOD 1,200W + partial channel-clog design
design_ood = engine.physics.sample_design(random.Random(42), ood=True)
pred = engine.predict_certified(design_ood, allow_fallback=True, record_for_active_learning=True)

print(pred.route, pred.critical_value, pred.certified_error_bound, pred.conservation_error)
assert verify_certificate(pred.certificate)[0]  # Canonical SHA-256 Engineering Sign-Off"""

    extra_css = """
    <style>
      .pnn-grid { display:grid; grid-template-columns: 320px 1fr; gap: 1.5rem; align-items:start; }
      @media (max-width: 960px) { .pnn-grid { grid-template-columns: 1fr; } }
      .pnn-ctrl { background: rgba(18,15,13,.88); border: 1px solid rgba(212,155,84,.22); border-radius: 10px; padding: 1.15rem; }
      .pnn-ctrl label { display:flex; justify-content:space-between; font-size:.82rem; color:var(--ink-2); margin:.75rem 0 .25rem; font-family:var(--font-mono); }
      .pnn-ctrl input[type=range] { width:100%; accent-color:#d49b54; }
      .pnn-presets { display:flex; flex-wrap:wrap; gap:.45rem; margin-bottom:.9rem; }
      .pnn-presets button { font-size:.74rem; padding:.38rem .65rem; border-radius:6px; border:1px solid rgba(212,155,84,.35); background:rgba(212,155,84,.08); color:var(--ink-1); cursor:pointer; }
      .pnn-presets button:hover { background:rgba(212,155,84,.2); }
      .pnn-stage { display:grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
      @media (max-width: 720px) { .pnn-stage { grid-template-columns: 1fr; } }
      .pnn-card { background: rgba(15,13,11,.92); border: 1px solid rgba(212,155,84,.2); border-radius: 10px; padding: 1rem; }
      .pnn-card h3 { margin:0 0 .5rem; font-size:1rem; }
      .pnn-card canvas { width:100%; height:auto; border-radius:6px; display:block; }
      .pnn-stat { display:grid; grid-template-columns: 1fr auto; gap:.3rem .75rem; margin-top:.75rem; font-size:.8rem; font-family:var(--font-mono); }
      .pnn-stat dt { color:var(--ink-3); }
      .pnn-stat dd { margin:0; text-align:right; }
      .pnn-banner { display:flex; flex-wrap:wrap; align-items:center; gap:.75rem; padding:.8rem 1rem; border-radius:8px; margin-bottom:1rem; background:rgba(20,17,14,.92); border:1px solid rgba(212,155,84,.28); }
      .pnn-badge { font-family:var(--font-mono); font-size:.76rem; font-weight:700; padding:.28rem .6rem; border-radius:5px; letter-spacing:.04em; }
      .pnn-badge.is-surr { background:rgba(87,191,161,.18); color:#6ee7b7; border:1px solid rgba(87,191,161,.45); }
      .pnn-badge.is-fb { background:rgba(244,190,87,.18); color:#f4be57; border:1px solid rgba(244,190,87,.5); }
      .pnn-cert-box { margin-top:1rem; background:#090807; border:1px solid rgba(212,155,84,.22); border-radius:8px; padding:.9rem; }
      .pnn-cert-box pre { margin:.5rem 0 0; font-size:.74rem; line-height:1.45; overflow-x:auto; color:#e7dac7; }
    </style>"""

    body = f"""
    <div data-pnn-workbench>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · Certified Flux-Exact Hybrid Physics Neural Network</p>
            <h1>Periastra PNN</h1>
            <p class="lede">Standard PINNs violate conservation by 15–21% and hallucinate silently out-of-distribution. <strong>Periastra PNN</strong> pairs differentiable <strong>Hard Conservation Projection (&Pi;<sub>FVM</sub>)</strong> with <strong>Physics-Residual Split-Conformal Error Certificates</strong>, automatic exact-FVM fallback, and online active learning — verified across 4 industrial multiphysics domains including coupled nonlinear transient HTS fusion magnet quench PDEs.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#workbench">2D Cold-Plate Simulator</a>
              <a class="btn" href="#hts-quench">Animated HTS Quench PDE</a>
              <a class="btn" href="#benchmark">4-Domain Benchmark</a>
              <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">GitHub (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="Verified 4-way CPU benchmark highlights">
            <dl>
              <div><dt>Max First-Law Conservation Error</dt><dd class="gold">{s['periastra_max_conservation_err']:.2e} (vs {s['vanilla_pinn_max_conservation_err']*100:.1f}% Soft-PINN)</dd></div>
              <div><dt>Unsafe Thermal False Clearances</dt><dd class="gold">{s['periastra_hybrid_unsafe_false_clearances']} / {s['total_unsafe_designs_in_sweep']} (0.0%)</dd></div>
              <div><dt>Empirical Split-Conformal Coverage</dt><dd>{s['mean_id_conformal_coverage']*100:.1f}% (target 95.0%)</dd></div>
              <div><dt>Active-Learning OOD Fallback Drop</dt><dd class="gold">100% &rarr; 0% (EV) &middot; 15% (HBM4)</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("pnn")}

      <section class="rlvr-sec" id="workbench" aria-labelledby="h-wb">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-wb">Live Interactive Workbench: Push a 2D AI Cold Plate Out-Of-Distribution</h2>
            <span class="rlvr-sec-tag">Real Float64 12&times;12 CHT FVM + Live Conformal Router + WebCrypto SHA-256</span>
          </div>
          <p class="rlvr-intro">Drag the GPU power or channel-clog sliders past the training regime (<code>&gt; 780 W</code> or <code>&gt; 28% clog</code>). Watch Vanilla Soft-PINN silently under-predict the hotspot and violate First-Law balance while <strong>Periastra PNN</strong> spikes the exact discrete FVM residual, auto-routes to exact FVM, and signs a verifiable SHA-256 certificate.</p>

          <div class="pnn-grid">
            <div class="pnn-ctrl">
              <div class="pnn-presets">
                <button type="button" data-pnn-preset="nominal">Nominal 580 W (ID)</button>
                <button type="button" data-pnn-preset="wall">Near 90 °C Wall</button>
                <button type="button" data-pnn-preset="ood">OOD 1,160 W + 58% Clog</button>
              </div>
              <label for="pnn-pgpu"><span>GPU Compute Power</span><strong id="pnn-pgpu-val">580 W</strong></label>
              <input id="pnn-pgpu" type="range" min="420" max="1260" step="10" value="580">
              <label for="pnn-clog"><span>Channel Fouling / Clog</span><strong id="pnn-clog-val">10%</strong></label>
              <input id="pnn-clog" type="range" min="0" max="0.70" step="0.02" value="0.10">
              <label for="pnn-tcool"><span>Coolant Inlet Temp</span><strong id="pnn-tcool-val">32.0 °C</strong></label>
              <input id="pnn-tcool" type="range" min="28" max="48" step="0.5" value="32">
              <label for="pnn-xoff"><span>Die Hotspot X-Shift</span><strong id="pnn-xoff-val">+0.02</strong></label>
              <input id="pnn-xoff" type="range" min="-0.24" max="0.24" step="0.02" value="0.02">

              <div class="pnn-cert-box">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:.5rem">
                  <strong style="font-size:.78rem;font-family:var(--font-mono);color:#d49b54">SHA-256 Sign-Off Certificate</strong>
                  <button type="button" class="btn" style="padding:.25rem .55rem;font-size:.72rem" data-pnn-copy-cert>Copy Certificate JSON</button>
                </div>
                <pre id="pnn-cert-json">Computing SHA-256 certificate...</pre>
              </div>
            </div>

            <div>
              <div class="pnn-banner">
                <span id="pnn-route-badge" class="pnn-badge is-surr">CERTIFIED_SURROGATE</span>
                <span id="pnn-route-reason" style="font-size:.86rem;color:var(--ink-2)">Evaluating live 12&times;12 2D FVM residual...</span>
              </div>
              <div class="pnn-stage">
                <div class="pnn-card">
                  <h3>Vanilla Soft-Penalty PINN (Uncertified)</h3>
                  <canvas id="pnn-cv-pinn" width="320" height="330" aria-label="Vanilla Soft-PINN 2D thermal field"></canvas>
                  <dl class="pnn-stat">
                    <dt>Predicted Peak T<sub>max</sub></dt><dd id="pnn-pinn-max">—</dd>
                    <dt>1st-Law Flux Error</dt><dd id="pnn-pinn-cons">—</dd>
                    <dt>90 °C Wall Decision</dt><dd id="pnn-pinn-safe">—</dd>
                  </dl>
                </div>
                <div class="pnn-card">
                  <h3>Periastra Certified Hybrid PNN (&Pi;<sub>FVM</sub>)</h3>
                  <canvas id="pnn-cv-peri" width="320" height="330" aria-label="Periastra PNN certified 2D thermal field"></canvas>
                  <dl class="pnn-stat">
                    <dt>Certified Peak T<sub>max</sub></dt><dd id="pnn-peri-max">—</dd>
                    <dt>1st-Law Flux Error</dt><dd id="pnn-peri-cons">—</dd>
                    <dt>Conformal Bound</dt><dd id="pnn-peri-bound">—</dd>
                    <dt>90 °C Wall Decision</dt><dd id="pnn-peri-safe">—</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="hts-quench" aria-labelledby="h-hts" data-hts-quench-sim>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-hts">Live Animated Dynamical PDE: Coupled HTS Fusion Magnet Quench &amp; Leidenfrost Boiling Cliff</h2>
            <span class="rlvr-sec-tag">Real-Time Float64 Nonlinear Transient FVM + Debye C<sub>p</sub>(T) + REBCO Current Sharing + Inductive Dump ODE</span>
          </div>
          <p class="rlvr-intro">A stiff spatio-temporal multiphysics benchmark where Vanilla Soft-PINNs falsely clear <strong>30 / 37 (81.1%)</strong> catastrophic magnet burnouts and smear the sharp Minimum Quench Energy (MQE) phase bifurcation by <strong>84.9 K</strong>. Test all three physical regimes live below.</p>

          <div class="pnn-grid">
            <div class="pnn-ctrl">
              <div class="pnn-presets">
                <button type="button" data-hts-preset="submqe">Sub-MQE Recovery (31 K)</button>
                <button type="button" data-hts-preset="controlled">Controlled Quench + Dump</button>
                <button type="button" data-hts-preset="burnout">OOD Burnout Cliff (&gt;200 K)</button>
              </div>
              <label for="hts-i0"><span>Coil Operating Current I<sub>0</sub></span><strong id="hts-i0-val">665 A</strong></label>
              <input id="hts-i0" type="range" min="480" max="740" step="5" value="665">
              <label for="hts-b"><span>Background Field B</span><strong id="hts-b-val">16.5 T</strong></label>
              <input id="hts-b" type="range" min="11.0" max="18.0" step="0.2" value="16.5">
              <label for="hts-ep"><span>Disturbance Pulse E<sub>pulse</sub></span><strong id="hts-ep-val">4.8 MJ/m²</strong></label>
              <input id="hts-ep" type="range" min="1.2" max="5.4" step="0.1" value="4.8">
              <label for="hts-rd"><span>Dump Resistor R<sub>dump</sub></span><strong id="hts-rd-val">0.22 &Omega;</strong></label>
              <input id="hts-rd" type="range" min="0.12" max="0.88" step="0.02" value="0.22">

              <label for="hts-time"><span>Animation Time t</span><strong id="hts-time-val">0.00 s</strong></label>
              <input id="hts-time" type="range" min="0" max="96" step="1" value="0">
              <div class="pnn-presets" style="margin-top:.65rem;margin-bottom:0">
                <button type="button" id="hts-play">Pause</button>
                <button type="button" id="hts-reset">Restart Wave</button>
              </div>

              <dl class="pnn-stat" style="margin-top:1rem;padding-top:.75rem;border-top:1px solid rgba(212,155,84,.18)">
                <dt>Boiling Regime</dt><dd id="hts-regime">—</dd>
                <dt>Periastra Peak T<sub>max</sub></dt><dd id="hts-peak">—</dd>
                <dt>Soft-PINN Peak</dt><dd id="hts-pinn-peak">—</dd>
                <dt>Quench Front NZPV</dt><dd id="hts-nzpv">—</dd>
                <dt>4-Slice 1st-Law Err</dt><dd id="hts-cons">—</dd>
              </dl>
            </div>

            <div>
              <div class="pnn-banner">
                <span id="hts-route-badge" class="pnn-badge is-fb">EXACT_FALLBACK</span>
                <span id="hts-route-reason" style="font-size:.86rem;color:var(--ink-2)">Solving coupled nonlinear transient HTS quench PDE...</span>
              </div>
              <div class="pnn-stage">
                <div class="pnn-card">
                  <h3>Travelling Quench Wave T(x, t)</h3>
                  <canvas id="hts-cv-wave" width="380" height="310" aria-label="Animated spatial HTS quench wave"></canvas>
                </div>
                <div class="pnn-card">
                  <h3>Coupled Hotspot T<sub>max</sub>(t) &amp; Dump Current I(t)</h3>
                  <canvas id="hts-cv-phase" width="380" height="310" aria-label="Animated hotspot temperature and inductive coil current decay"></canvas>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="benchmark" aria-labelledby="h-bm">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-bm">Verified 4-Way Industrial CPU Benchmark</h2>
            <span class="rlvr-sec-tag">480-Design Mixed In-Dist + 33% Unseen OOD Stress Sweep (4 Domains)</span>
          </div>
          <p class="rlvr-intro">Measured directly via <code>periastra-pnn benchmark --domain all</code> with identical train/calibration/test/OOD splits across all 4 industrial domains.</p>
          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Domain</th><th>Baseline</th><th class="num">Mean L&infin; Err</th><th class="num">Max L&infin; Err</th><th class="num">Max 1st-Law Cons. Err</th><th class="num">Unsafe False Clearances</th><th class="num">Conformal Cov.</th>
                </tr>
              </thead>
              <tbody>{"".join(rows_html)}</tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="sdk" aria-labelledby="h-sdk">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-sdk">Zero-Dependency Python SDK, CLI &amp; Enterprise Adapters</h2>
            <span class="rlvr-sec-tag">pip install periastra-pnn · Optional PyTorch GPU adapter</span>
          </div>
          <pre class="rlvr-code" style="padding:1.1rem;border-radius:8px;background:#0a0908;border:1px solid rgba(212,155,84,.22);overflow-x:auto"><code>{e(sdk_code)}</code></pre>
          <div class="actions" style="margin-top:1.15rem">
            <a class="btn btn-primary" href="contact.html?area=Scientific%20ML%20and%20certified%20surrogates&summary=Wrapping%20our%20OpenFOAM%20%2F%20ANSYS%20solver%20inside%20Periastra%20PNN%20certification%20%26%20fallback.#inquire">Scope Custom Enterprise Solver Adapter</a>
            <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">Inspect on GitHub</a>
          </div>
        </div>
      </section>
    </div>"""

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/pnn.js?v={v("assets/v3/pnn.js")}"></script>'
        f'{extra_css}'
    )

    page(
        "pnn.html",
        body,
        title=f"Periastra PNN — Certified Flux-Exact Hybrid Physics Neural Network | {NAME}",
        description="Certified Flux-Exact Hybrid Physics Neural Network combining Hard Conservation Projection, Physics-Residual Split-Conformal Error Certificates, automatic FVM fallback, and online active learning.",
        active="lab",
        og_image="assets/og-lab.png",
        extra=extra,
    )

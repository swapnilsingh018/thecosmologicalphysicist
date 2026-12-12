"""Builder for Periastra PNN Workbench (pnn.html) — Certified Flux-Exact Hybrid Physics Neural Network."""

from .common import *
from .common import _quantum_portal_bar
from .how_it_works import render_how_it_works


def build_pnn():
    bm = json.loads((ROOT / "assets/v3/pnn-bench-data.json").read_text("utf8"))
    s = bm["summary"]
    gh_repo = "https://github.com/swapnilsingh018/periastra-pnn"

    rows_html = []
    for d in bm["per_domain"]:
        m = d["mixed_sweep_comparison"]
        for label, key, cls in (
            ("Data MLP", "data_mlp", ""),
            ("Vanilla Soft-PINN", "vanilla_soft_pinn", ""),
            ("Periastra Hybrid PNN", "periastra_hybrid_pnn", "rlvr-gold"),
        ):
            r = m[key]
            cons_str = f"{r['max_conservation_err']:.2e}" if key == "periastra_hybrid_pnn" else f"{r['max_conservation_err']*100:.1f}%"
            miss_cls = "rlvr-good" if r["unsafe_false_clearances"] == 0 else "rlvr-bad"
            err_cls = "rlvr-good" if key == "periastra_hybrid_pnn" else ""
            dom_cell = f"<td><strong>{e(d['domain_id'])}</strong><br><span style='color:var(--ink-3);font-size:.76rem'>{e(d['industry'])}</span></td>" if key == "data_mlp" else "<td style='color:var(--ink-3)'>&rarr;</td>"
            rows_html.append(
                f"<tr>{dom_cell}"
                f"<td class='{cls}'><strong>{label}</strong></td>"
                f"<td class='num {err_cls}'>{r['mean_linf_err']:.3f} {e(d['unit'])}</td>"
                f"<td class='num'>{r['max_linf_err']:.2f} {e(d['unit'])}</td>"
                f"<td class='num {err_cls}'>{cons_str}</td>"
                f"<td class='num {miss_cls}'>{r['unsafe_false_clearances']} / {r['unsafe_true_count']}</td>"
                f"<td class='num'>{r['conformal_coverage']*100:.1f}%</td></tr>"
            )

    extra_css = """
    <style>
      .pnn-grid { display:grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 1.5rem; align-items:start; }
      .pnn-grid > *, .pnn-ctrl, .pnn-stage > *, .pnn-card, .pnn-cert-box { min-width:0; max-width:100%; }
      @media (max-width: 960px) { .pnn-grid { grid-template-columns: minmax(0, 1fr); } }
      .pnn-ctrl { background: rgba(18,15,13,.88); border: 1px solid rgba(212,155,84,.22); border-radius: 10px; padding: 1.15rem; }
      .pnn-ctrl label { display:flex; justify-content:space-between; font-size:.82rem; color:var(--ink-2); margin:.75rem 0 .25rem; font-family:var(--font-mono); }
      .pnn-ctrl input[type=range] { width:100%; accent-color:#d49b54; }
      .pnn-presets, .pnn-tabs { display:flex; flex-wrap:wrap; gap:.45rem; margin-bottom:.9rem; }
      .pnn-presets button, .pnn-tabs button { font-size:.75rem; font-family:var(--font-mono); padding:.42rem .75rem; border-radius:6px; border:1px solid rgba(212,155,84,.30); background:rgba(212,155,84,.06); color:var(--ink-2); cursor:pointer; transition:background .15s, border-color .15s, color .15s; }
      .pnn-presets button:hover, .pnn-tabs button:hover { background:rgba(212,155,84,.18); color:var(--ink-1); }
      .pnn-tabs button.is-active { background:rgba(212,155,84,.24); border-color:#f4be57; color:#fff5dc; }
      .pnn-stage { display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
      @media (max-width: 720px) { .pnn-stage { grid-template-columns: minmax(0, 1fr); } }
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

      /* Live Signal-Flow Pipeline */
      .pnn-pipe-shell { background:rgba(13,11,9,.94); border:1px solid rgba(212,155,84,.24); border-radius:12px; padding:1.15rem; }
      .pnn-pipe-top { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:.75rem; margin-bottom:.75rem; }
      .pnn-pipe-status { font-family:var(--font-mono); font-size:.78rem; color:#e7dac7; }
      .pnn-inspector { margin-top:.9rem; padding:.95rem 1.1rem; border-radius:9px; background:rgba(22,18,14,.92); border:1px solid rgba(212,155,84,.26); min-width:0; }
      .pnn-inspector h3 { margin:0 0 .35rem; font-size:.98rem; color:#f4be57; }
      .pnn-inspector code { display:block; font-size:.78rem; color:#6ee7b7; background:#090807; padding:.5rem .7rem; border-radius:6px; border:1px solid rgba(87,191,161,.25); margin:.45rem 0; overflow-x:auto; }
      .pnn-inspector p { margin:0; font-size:.86rem; color:var(--ink-2); }

      /* Interactive 10-Pillar Eval Explorer */
      .pnn-eval-grid { display:grid; grid-template-columns: 1.55fr 1fr; gap:1.25rem; align-items:stretch; }
      @media (max-width: 900px) { .pnn-eval-grid { grid-template-columns: 1fr; } }
      #pnn-eval-cv { width:100%; height:300px; display:block; border-radius:8px; border:1px solid rgba(212,155,84,.2); }
      .pnn-eval-side { background:rgba(16,14,11,.92); border:1px solid rgba(212,155,84,.22); border-radius:10px; padding:1.1rem; display:flex; flex-direction:column; justify-content:space-between; }
      .pnn-eval-side h3 { margin:0 0 .45rem; font-size:1rem; color:#f4be57; }
      .pnn-eval-side p { margin:0 0 .9rem; font-size:.85rem; line-height:1.55; color:var(--ink-2); }
      .pnn-eval-kpis { display:grid; grid-template-columns:1fr 1fr; gap:.65rem; margin:0; }
      .pnn-eval-kpis div { background:#0a0908; border:1px solid rgba(212,155,84,.18); border-radius:7px; padding:.55rem .7rem; }
      .pnn-eval-kpis dt { font-size:.7rem; color:var(--ink-3); font-family:var(--font-mono); }
      .pnn-eval-kpis dd { margin:.2rem 0 0; font-size:.86rem; font-weight:700; color:#fff5dc; font-family:var(--font-mono); }

      /* Production Workflow Switcher */
      .pnn-wf-rail { display:flex; flex-wrap:wrap; align-items:center; gap:.45rem; margin:0 0 1rem; padding:.7rem .9rem; border-radius:8px; background:rgba(19,16,13,.9); border:1px solid rgba(212,155,84,.2); }
      .pnn-wf-step { display:inline-flex; align-items:center; gap:.45rem; font-family:var(--font-mono); font-size:.76rem; color:#f4be57; }
      .pnn-wf-step i { font-style:normal; color:var(--ink-3); }
      .pnn-wf-split { display:grid; grid-template-columns: 1.25fr 1fr; gap:1rem; }
      @media (max-width: 900px) { .pnn-wf-split { grid-template-columns: 1fr; } }
      .pnn-wf-pane { background:#090807; border:1px solid rgba(212,155,84,.22); border-radius:9px; overflow:hidden; display:flex; flex-direction:column; }
      .pnn-wf-bar { display:flex; justify-content:space-between; align-items:center; padding:.5rem .85rem; background:rgba(212,155,84,.08); border-bottom:1px solid rgba(212,155,84,.18); font-family:var(--font-mono); font-size:.73rem; color:#d49b54; }
      .pnn-wf-pane pre { margin:0; padding:.95rem; font-size:.76rem; line-height:1.5; overflow-x:auto; color:#efe4d4; flex:1; }
      .pnn-wf-pane.is-out pre { color:#6ee7b7; }
    </style>"""

    body = f"""
    <div data-pnn-workbench>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · Certified Flux-Exact Hybrid Physics Neural Network</p>
            <h1>Periastra PNN</h1>
            <p class="lede">Standard PINNs violate conservation by 15–21% and silently clear lethal out-of-distribution designs. <strong>Periastra PNN</strong> pairs differentiable <strong>Hard Conservation Projection (&Pi;<sub>FVM</sub>)</strong> with <strong>Physics-Residual Split-Conformal Error Certificates</strong>, automatic exact-FVM fallback, and continuous active learning — engineered as drop-in certified infrastructure for AI cooling, 3D-HBM4, EV batteries, and HTS fusion magnets.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#how-it-works">How Does It Work?</a>
              <a class="btn" href="#architecture">Live Runtime Pipeline</a>
              <a class="btn" href="#hts-quench">Animated HTS Quench PDE</a>
              <a class="btn" href="#workflows">Production Workflows</a>
              <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">GitHub (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="Verified 4-domain CPU benchmark highlights">
            <dl>
              <div><dt>Max First-Law Conservation Error</dt><dd class="gold">{s['periastra_max_conservation_err']:.2e} (vs {s['vanilla_pinn_max_conservation_err']*100:.1f}% Soft-PINN)</dd></div>
              <div><dt>Unsafe Thermal False Clearances</dt><dd class="gold">{s['periastra_hybrid_unsafe_false_clearances']} / {s['total_unsafe_designs_in_sweep']} (0.0% vs 21.5% PINN)</dd></div>
              <div><dt>Empirical Split-Conformal Coverage</dt><dd>{s['mean_id_conformal_coverage']*100:.1f}% (target 95.0%)</dd></div>
              <div><dt>10-Pillar Stress-Test Suite</dt><dd class="gold">1,200 Designs &middot; 0 / 572 Misses</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("pnn", '<li><a href="#how-it-works">How It Works</a></li><li><a href="#architecture">Pipeline</a></li><li><a href="#hts-quench">HTS Quench</a></li><li><a href="#workbench">2D Workbench</a></li><li><a href="#evals">10-Pillar Evals</a></li><li><a href="#workflows">Workflows</a></li>')}

      {render_how_it_works("pnn")}

      <section class="rlvr-sec" id="architecture" aria-labelledby="h-arch" data-pnn-pipeline>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-arch">Live Runtime Architecture: How Every Inference Is Physically Certified</h2>
            <span class="rlvr-sec-tag">Interactive Signal-Flow Graph · Click Any Stage to Inspect Math &amp; Latency</span>
          </div>
          <p class="rlvr-intro">Watch real-time design packets traverse the 5-stage Periastra PNN engine. In-distribution packets clear the split-conformal safety gate onto the <strong>&lt;0.5 ms Certified Fast Path (05A)</strong>; out-of-distribution or wall-straddling packets spike the discrete PDE oracle, auto-route to <strong>Exact FVM/ODE Fallback (05B)</strong>, and emit an <strong>Active-Learning Feedback Pulse</strong> that recalibrates the surrogate online.</p>

          <div class="pnn-pipe-shell">
            <div class="pnn-pipe-top">
              <div class="pnn-tabs" style="margin-bottom:0">
                <button type="button" class="is-active" data-pipe-mode="auto">Auto Mixed Traffic</button>
                <button type="button" data-pipe-mode="id">Inject Nominal ID Packet</button>
                <button type="button" data-pipe-mode="ood">Inject OOD Burnout / MQE Cliff</button>
              </div>
              <span id="pnn-pipe-status" class="pnn-pipe-status">Live Mixed Traffic &rarr; Automatically routing ID packets to 05A and OOD/Cliff packets to 05B + Active Learning</span>
            </div>

            <canvas id="pnn-pipe-cv" aria-label="Animated 5-stage Periastra PNN runtime signal-flow pipeline"></canvas>

            <div class="pnn-tabs" style="margin:.85rem 0 0">
              <button type="button" data-stage-btn="0">01 · Pi-Lift</button>
              <button type="button" class="is-active" data-stage-btn="1">02 · Hard Pi_FVM</button>
              <button type="button" data-stage-btn="2">03 · PDE Oracle</button>
              <button type="button" data-stage-btn="3">04 · Conformal Gate</button>
              <button type="button" data-stage-btn="4">05A · Certified Fast Path</button>
              <button type="button" data-stage-btn="5">05B · Exact Fallback &amp; AL</button>
            </div>

            <div class="pnn-inspector">
              <h3 id="pnn-stage-title">Stage 02 · Fourier-ResPNN + Differentiable Hard Conservation Projection (Pi_FVM)</h3>
              <code id="pnn-stage-math">u* = u_raw - A^T (A A^T)^(-1) (A u_raw - b),   ||A J_Pi(g)||_inf &lt;= 1.0e-13</code>
              <p id="pnn-stage-meta">Projects every neural proposal orthogonally onto exact single- or 4-slice First-Law conservation hyperplanes plus Second-Law cryogenic bounds (~0.25 ms).</p>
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

      <section class="rlvr-sec" id="workbench" aria-labelledby="h-wb">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-wb">Live Interactive Workbench: 2D AI Liquid Cold Plate + SHA-256 Sign-Off Receipts</h2>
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

      <section class="rlvr-sec" id="evals" aria-labelledby="h-evals" data-pnn-evals>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-evals">10-Pillar Adversarial &amp; Dynamical Stress-Test Evaluations</h2>
            <span class="rlvr-sec-tag">Real Host-Verified Telemetry · 1,200 Multi-Seed Designs · 32-Thread Concurrency</span>
          </div>
          <p class="rlvr-intro">Inspect the exact failure anatomy of standard Soft-PINNs versus Periastra Hybrid PNN under continuous distribution shift, discontinuous phase bifurcations, confidence-level sweeps, and multi-wave active learning.</p>

          <div class="pnn-tabs">
            <button type="button" class="is-active" data-eval-tab="shift">OOD Shift Severity (&sigma; = 0&rarr;1.5)</button>
            <button type="button" data-eval-tab="mqe">MQE Phase-Bifurcation Cliff</button>
            <button type="button" data-eval-tab="conformal">Conformal Calibration (&alpha; Sweep)</button>
            <button type="button" data-eval-tab="al">Multi-Wave Active Learning</button>
          </div>

          <div class="pnn-eval-grid">
            <div class="pnn-card" style="padding:.85rem">
              <canvas id="pnn-eval-cv" aria-label="Interactive 10-pillar stress-test evaluation chart"></canvas>
            </div>
            <div class="pnn-eval-side">
              <div>
                <h3 id="pnn-eval-title">Pillar 3 · Continuous OOD Distribution-Shift Severity</h3>
                <p id="pnn-eval-summary">Loading verified stress-test telemetry...</p>
              </div>
              <dl id="pnn-eval-stats" class="pnn-eval-kpis"></dl>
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

      <section class="rlvr-sec" id="workflows" aria-labelledby="h-wf" data-pnn-workflows>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-wf">Production Engineering Workflows: From Python SDK to Air-Gapped HPC</h2>
            <span class="rlvr-sec-tag">pip install periastra-pnn · Zero Dependencies · Optional PyTorch GPU Adapter</span>
          </div>
          <p class="rlvr-intro">Choose how Periastra PNN plugs into your simulation stack — interactive Python design sweeps, localhost air-gapped REST microservices, continuous active-learning loops, or custom OpenFOAM / ANSYS / PyTorch adapters.</p>

          <div class="pnn-tabs">
            <button type="button" class="is-active" data-wf-tab="sdk">01 · Python SDK Sweep</button>
            <button type="button" data-wf-tab="rest">02 · On-Prem REST Worker</button>
            <button type="button" data-wf-tab="active">03 · Active-Learning Loop</button>
            <button type="button" data-wf-tab="enterprise">04 · OpenFOAM / PyTorch Adapter</button>
          </div>

          <div id="pnn-wf-steps" class="pnn-wf-rail" aria-label="Workflow execution steps"></div>

          <div class="pnn-wf-split">
            <div class="pnn-wf-pane">
              <div class="pnn-wf-bar">
                <span>Runnable Workflow</span>
                <button type="button" class="btn" style="padding:.2rem .55rem;font-size:.7rem" data-wf-copy aria-label="Copy PNN workflow code snippet to clipboard">Copy Snippet</button>
              </div>
              <pre><code id="pnn-wf-code" data-wf-code></code></pre>
            </div>
            <div class="pnn-wf-pane is-out">
              <div class="pnn-wf-bar">
                <span>Verified Telemetry Output</span>
                <span>float64 &middot; SHA-256</span>
              </div>
              <pre><code id="pnn-wf-out" data-wf-out></code></pre>
            </div>
          </div>

          <div class="actions" style="margin-top:1.25rem">
            <a class="btn btn-primary" href="contact.html?area=Scientific%20ML%20and%20certified%20surrogates&summary=Wrapping%20our%20OpenFOAM%20%2F%20ANSYS%20solver%20inside%20Periastra%20PNN%20certification%20%26%20fallback.#inquire">Scope Custom Enterprise Solver Adapter</a>
            <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">Inspect on GitHub</a>
          </div>
        </div>
      </section>
    </div>"""

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/periastra-flow.js?v={v("assets/v3/periastra-flow.js")}"></script>'
        f'\n  <script defer src="assets/v3/pnn.js?v={v("assets/v3/pnn.js")}"></script>'
        f'\n  <script defer src="assets/v3/pnn-workflows.js?v={v("assets/v3/pnn-workflows.js")}"></script>'
        f'{extra_css}'
        + ld_graph(
            software=[{
                "name": "Periastra PNN",
                "path": "pnn.html",
                "version": "0.1.0",
                "description": "Certified Flux-Exact Hybrid Physics Neural Network combining differentiable Hard Conservation Projection (Pi_FVM) with split-conformal error certificates and automatic exact-FVM fallback.",
                "languages": ["Python", "PyTorch"],
                "sameAs": [gh_repo],
                "downloadUrl": gh_repo,
            }]
        )
    )

    page(
        "pnn.html",
        body,
        title=f"Periastra PNN — Certified Flux-Exact Hybrid Physics Neural Network | {NAME}",
        description="Certified Flux-Exact Hybrid Physics Neural Network with live runtime certification pipeline, animated HTS fusion magnet quench PDE simulator, 10-pillar stress-test evals, and production workflows.",
        active="lab",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

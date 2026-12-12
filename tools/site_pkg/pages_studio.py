"""Builders for Periastra Studio (studio.html), Engineering Workbench Hub (workbench.html),
and Air-Gapped Browser Engineering Tools (workbench/cfd-gci.html).
"""

from .common import *
from .common import _quantum_portal_bar


def build_studio():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Periastra Studio — Live Float64 Multiphysics Engineering IDE",
                "path": "studio.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload, client-side float64 multiphysics engineering IDE solving coupled CHT, HBM4 hard-projected surrogates, HTS magnet quench, and EV 4C battery thermal safety in real time with WebCrypto SHA-256 receipts.",
                "languages": ["JavaScript", "Python"],
            }],
        )
        + f'\n  <script defer src="assets/v3/periastra-studio.js?v={v("assets/v3/periastra-studio.js")}"></script>'
        + """
  <style>
    .st-hero { padding: 4.5rem 0 2.2rem; position: relative; }
    .st-kicker { font-family: var(--font-mono); font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; color: #f4be57; margin: 0 0 .65rem; }
    .st-hero h1 { font-size: clamp(2.35rem, 5vw, 3.85rem); line-height: 1.03; letter-spacing: -.025em; margin: 0 0 .9rem; }
    .st-hero h1 em { font-style: normal; color: #f4be57; }
    .st-lede { max-width: 72ch; font-size: 1.04rem; line-height: 1.58; color: var(--ink-2); margin: 0 0 1.25rem; }
    .st-aura {
      position: relative;
      padding: 1.15rem;
      border-radius: 18px;
      background:
        radial-gradient(ellipse 68% 48% at 18% 12%, rgba(52, 114, 214, .34), transparent 68%),
        radial-gradient(ellipse 64% 52% at 84% 22%, rgba(232, 140, 58, .30), transparent 68%),
        radial-gradient(ellipse 58% 46% at 50% 92%, rgba(87, 191, 161, .16), transparent 72%),
        linear-gradient(180deg, rgba(16, 14, 12, .92), rgba(9, 8, 7, .98));
      border: 1px solid rgba(212, 155, 84, .34);
      box-shadow: 0 28px 72px rgba(0, 0, 0, .62);
    }
    .st-ide {
      background: #090807;
      border: 1px solid rgba(212, 155, 84, .28);
      border-radius: 13px;
      overflow: hidden;
    }
    .st-topbar {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .6rem 1rem;
      padding: .68rem 1rem;
      background: #100e0b;
      border-bottom: 1px solid rgba(212, 155, 84, .18);
      font-family: var(--font-mono); font-size: .72rem;
    }
    .st-topbar-left { display: flex; flex-wrap: wrap; align-items: center; gap: .6rem; }
    .st-file { color: #fbf5eb; font-weight: 700; }
    .st-engine { color: var(--ink-3); }
    .st-pill {
      display: inline-flex; align-items: center; padding: .2rem .58rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .67rem; font-weight: 700; letter-spacing: .04em;
    }
    .st-pill.is-ok { background: rgba(87, 191, 161, .15); color: #6ee7b7; border: 1px solid rgba(87, 191, 161, .45); }
    .st-pill.is-warn { background: rgba(248, 113, 113, .15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, .45); }
    .st-grid {
      display: grid;
      grid-template-columns: minmax(0, 250px) minmax(0, 1fr) minmax(0, 290px);
      min-height: 560px;
    }
    @media (max-width: 1120px) { .st-grid { grid-template-columns: minmax(0, 240px) minmax(0, 1fr); } .st-pane-right { grid-column: 1 / -1; border-left: 0 !important; border-top: 1px solid rgba(212, 155, 84, .16); } }
    @media (max-width: 760px) { .st-grid { grid-template-columns: minmax(0, 1fr); } .st-pane-left { border-right: 0 !important; border-bottom: 1px solid rgba(212, 155, 84, .16); } }
    .st-pane { padding: .9rem; min-width: 0; }
    .st-pane-left { background: #0c0a08; border-right: 1px solid rgba(212, 155, 84, .16); }
    .st-pane-center { background: #080706; display: flex; flex-direction: column; gap: .8rem; }
    .st-pane-right { background: #0c0a08; border-left: 1px solid rgba(212, 155, 84, .16); display: flex; flex-direction: column; justify-content: space-between; gap: .75rem; }
    .st-pane-h { font-family: var(--font-mono); font-size: .68rem; text-transform: uppercase; letter-spacing: .12em; color: #d49b54; margin: 0 0 .55rem; }
    .st-tree { display: flex; flex-direction: column; gap: .38rem; margin-bottom: .95rem; }
    .st-tree button {
      text-align: left; background: #110e0b; border: 1px solid rgba(212, 155, 84, .18); border-radius: 7px;
      padding: .5rem .62rem; color: var(--ink-2); cursor: pointer; font-family: var(--font-mono); font-size: .72rem;
      transition: border-color .15s, background .15s, color .15s;
    }
    .st-tree button small { display: block; color: var(--ink-3); font-size: .64rem; margin-top: .16rem; }
    .st-tree button.is-active { background: rgba(212, 155, 84, .18); border-color: #f4be57; color: #fff5dc; }
    .st-tree button:hover:not(.is-active) { border-color: rgba(244, 190, 87, .48); color: #fff5dc; }
    .st-ctrl label { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); margin: .55rem 0 .18rem; }
    .st-ctrl input[type=range] { width: 100%; accent-color: #d49b54; }
    .st-faults { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .35rem; margin-top: .65rem; }
    .st-faults button {
      background: #120f0c; border: 1px solid rgba(212, 155, 84, .2); border-radius: 6px; padding: .38rem .42rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .66rem; cursor: pointer;
    }
    .st-faults button.is-active { background: rgba(244, 190, 87, .2); border-color: #f4be57; color: #fff5dc; }
    .st-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .45rem; }
    @media (max-width: 640px) { .st-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .st-kpis div { background: #100e0b; border: 1px solid rgba(212, 155, 84, .16); border-radius: 7px; padding: .48rem .58rem; }
    .st-kpis dt { font-family: var(--font-mono); font-size: .62rem; text-transform: uppercase; color: var(--ink-3); }
    .st-kpis dd { margin: .15rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: #fbf5eb; font-variant-numeric: tabular-nums; }
    .st-box { background: #0e0c0a; border: 1px solid rgba(212, 155, 84, .18); border-radius: 9px; padding: .62rem .72rem; }
    .st-box canvas { width: 100%; display: block; border-radius: 5px; }
    .st-diff-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; }
    @media (max-width: 680px) { .st-diff-grid { grid-template-columns: minmax(0, 1fr); } }
    .st-diff-card { background: #0c0a08; border: 1px solid rgba(212, 155, 84, .18); border-radius: 7px; padding: .45rem .5rem; }
    .st-diff-card h4 { font-family: var(--font-mono); font-size: .66rem; color: var(--ink-2); margin: 0 0 .35rem; text-transform: uppercase; letter-spacing: .04em; }
    .st-log { display: flex; flex-direction: column; gap: .45rem; max-height: 365px; overflow-y: auto; padding-right: .15rem; }
    .st-log-item { background: #120f0c; border: 1px solid rgba(212, 155, 84, .16); border-left: 3px solid #d49b54; border-radius: 6px; padding: .45rem .55rem; font-size: .72rem; line-height: 1.42; color: var(--ink-2); }
    .st-log-item.is-ok { border-left-color: #57bfa1; }
    .st-log-item.is-warn { border-left-color: #f87171; }
    .st-log-meta { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: .62rem; color: #f4be57; margin-bottom: .18rem; }
    .st-log-item.is-ok .st-log-meta { color: #6ee7b7; }
    .st-log-item.is-warn .st-log-meta { color: #fca5a5; }
    .st-agent-btns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .4rem; }
    .st-agent-btns button {
      background: #14110d; border: 1px solid rgba(212, 155, 84, .32); border-radius: 7px; padding: .46rem .5rem;
      color: #fbf5eb; font-family: var(--font-mono); font-size: .68rem; font-weight: 600; cursor: pointer;
    }
    .st-agent-btns button:hover { background: rgba(212, 155, 84, .2); border-color: #f4be57; }
    .st-sha { font-family: var(--font-mono); font-size: .65rem; color: #6ee7b7; background: #090807; border: 1px solid rgba(87, 191, 161, .26); border-radius: 6px; padding: .38rem .5rem; word-break: break-all; }
    .st-stack-sec { padding: 3.2rem 0; border-top: 1px solid rgba(212, 155, 84, .14); }
    .st-stack-tabs { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.1rem 0 1rem; }
    .st-stack-tabs button {
      background: #0e0c09; border: 1px solid rgba(212, 155, 84, .24); border-radius: 7px; padding: .5rem .85rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .74rem; font-weight: 600; cursor: pointer;
    }
    .st-stack-tabs button.is-active { background: rgba(212, 155, 84, .2); border-color: #f4be57; color: #fff5dc; }
    .st-stack-card {
      background: #0d0b09; border: 1px solid rgba(212, 155, 84, .26); border-radius: 12px; padding: 1.35rem 1.45rem;
      display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); gap: 1.25rem;
    }
    @media (max-width: 820px) { .st-stack-card { grid-template-columns: minmax(0, 1fr); } }
    .st-vert-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin-top: 1.2rem; }
    @media (max-width: 920px) { .st-vert-grid { grid-template-columns: minmax(0, 1fr); } }
    .st-vert { background: #0d0b09; border: 1px solid rgba(212, 155, 84, .22); border-radius: 11px; padding: 1.1rem 1.15rem; }
    .st-vert h3 { margin: .35rem 0 .45rem; font-size: 1.05rem; color: #fbf5eb; }
    .st-vert p { font-size: .85rem; line-height: 1.52; color: var(--ink-2); margin: 0 0 .7rem; }
    .st-vert .st-tag { font-family: var(--font-mono); font-size: .66rem; color: #f4be57; text-transform: uppercase; letter-spacing: .1em; }
    .qc-anchor-links { list-style: none; display: flex; flex-wrap: wrap; gap: .65rem; margin: 0; padding: 0; }
    .qc-anchor-links li { margin: 0; padding: 0; }
    .qc-anchor-links a { font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); text-decoration: none; }
    .qc-anchor-links a:hover { color: #f4be57; }
  </style>"""
    )

    body = f"""
    <div data-periastra-studio>
      <section class="st-hero">
        <div class="wrap">
          <p class="st-kicker">PERIASTRA STUDIO · ZERO-UPLOAD LIVE FLOAT64 ENGINEERING IDE</p>
          <h1>Physics. <em>Certified in Real Time.</em></h1>
          <p class="st-lede">Every pane below solves coupled <code>float64</code> conservation equations directly in your browser — comparing certified Periastra solvers against unconstrained neural/HVAC baselines with live 3-up field diffs, fail-closed safety interlocks, and WebCrypto SHA-256 receipts. No video mockups. No cloud upload.</p>
          <div class="actions" style="margin-bottom:1.65rem">
            <a class="btn btn-primary" href="workbench.html">Open Air-Gapped Tools Hub</a>
            <a class="btn" href="workbench/cfd-gci.html">Roache 3-Grid CFD GCI Tool</a>
            <a class="btn" href="coolops.html">CoolOps v0.6.1 Control Room</a>
            <a class="btn" href="contact.html?preset=coolops#inquire">Scope Sovereign Deployment</a>
          </div>

          <div class="st-aura">
            <div class="st-ide">
              <div class="st-topbar">
                <div class="st-topbar-left">
                  <span id="st-active-file" class="st-file">GB200-ColdPlate.step</span>
                  <span id="st-active-engine" class="st-engine">Periastra CoolOps v0.6.1 · 120 kW PG25 Skived-Fin CHT</span>
                </div>
                <span id="st-interlock-badge" class="st-pill is-ok">ALL_14_QUALIFICATION_GATES_CLEAR</span>
              </div>

              <div class="st-grid">
                <!-- LEFT PANE: PROBLEM TREE, CONSTRAINTS & FAULT INJECTION -->
                <div class="st-pane st-pane-left">
                  <h2 class="st-pane-h">01 · Problem Vault</h2>
                  <div class="st-tree" role="group" aria-label="Select engineering problem">
                    <button type="button" class="is-active" data-st-prob="gb200" aria-pressed="true">GB200-ColdPlate.step<small>CoolOps · 120 kW PG25 CHT + N+1</small></button>
                    <button type="button" data-st-prob="hbm4" aria-pressed="false">HBM4-16Hi-Stack.fvm<small>PNN · Π_FVM vs Soft-PINN</small></button>
                    <button type="button" data-st-prob="hts" aria-pressed="false">HTS-REBCO-Quench.pde<small>Fusion · 20 T Quench PDE</small></button>
                    <button type="button" data-st-prob="ev4c" aria-pressed="false">EV-21700-4C-SEI.ode<small>RLVR · 4C Battery Runaway</small></button>
                  </div>

                  <h2 class="st-pane-h">02 · Live Parameters</h2>
                  <div class="st-ctrl">
                    <label for="st-p1"><span id="st-p1-lbl">Supply T_sup</span><strong id="st-p1-val">24.5°C</strong></label>
                    <input id="st-p1" type="range" min="18" max="36" step="0.5" value="24.5">
                    <label for="st-p2"><span id="st-p2-lbl">Coolant Flow</span><strong id="st-p2-val">1.06×</strong></label>
                    <input id="st-p2" type="range" min="0.65" max="1.30" step="0.02" value="1.06">
                    <label for="st-p3"><span id="st-p3-lbl">Biofouling</span><strong id="st-p3-val">0.14</strong></label>
                    <input id="st-p3" type="range" min="0" max="0.45" step="0.02" value="0.14">
                  </div>

                  <h2 class="st-pane-h" style="margin-top:.95rem">03 · Adversarial Disturbance</h2>
                  <div class="st-faults">
                    <button type="button" class="is-active" data-st-fault="none">Nominal</button>
                    <button type="button" data-st-fault="trip">Pump Trip / Shock</button>
                    <button type="button" data-st-fault="ood">OOD Extrapolation</button>
                    <button type="button" data-st-fault="drift">+4.8°C Sensor Drift</button>
                  </div>
                </div>

                <!-- CENTER PANE: CONVERGENCE PLOT + 3-UP FIELD DIFF -->
                <div class="st-pane st-pane-center">
                  <dl class="st-kpis">
                    <div><dt>Certified Peak</dt><dd id="st-kpi-peak">—</dd></div>
                    <div><dt>Margin to Wall</dt><dd id="st-kpi-margin">—</dd></div>
                    <div><dt>1st-Law Closure</dt><dd id="st-kpi-closure" style="color:#6ee7b7">1.4e-16</dd></div>
                    <div><dt>Browser Solve</dt><dd id="st-kpi-latency" style="color:#f4be57">—</dd></div>
                  </dl>

                  <div class="st-box">
                    <h2 class="st-pane-h" style="margin-bottom:.35rem">Live Float64 Convergence &amp; Safety-Wall Trajectory</h2>
                    <canvas id="st-conv-cv" width="600" height="186" aria-label="Live float64 convergence trajectory comparing Periastra certified solver against unconstrained baseline"></canvas>
                  </div>

                  <div class="st-box">
                    <h2 class="st-pane-h" style="margin-bottom:.45rem">3-Up Live Field Diff — Certified vs. Baseline vs. Signed Delta</h2>
                    <div class="st-diff-grid">
                      <div class="st-diff-card">
                        <h4>Periastra Certified</h4>
                        <canvas id="st-cv-cert" width="220" height="152" aria-label="Periastra conservation-certified 2D spatial temperature field"></canvas>
                      </div>
                      <div class="st-diff-card">
                        <h4 id="st-diff-base-title">Uncoupled Baseline</h4>
                        <canvas id="st-cv-base" width="220" height="152" aria-label="Unconstrained baseline or soft-PINN 2D spatial temperature field"></canvas>
                      </div>
                      <div class="st-diff-card">
                        <h4>Signed Delta (&Delta;)</h4>
                        <canvas id="st-cv-delta" width="220" height="152" aria-label="Signed spatial temperature discrepancy between unconstrained baseline and Periastra certified field"></canvas>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- RIGHT PANE: GOVERNED AGENT & LIVE SHA-256 LEDGER -->
                <div class="st-pane st-pane-right">
                  <div>
                    <h2 class="st-pane-h">04 · Governed Agent &amp; Audit Trace</h2>
                    <div id="st-agent-log" class="st-log" aria-live="polite"></div>
                  </div>
                  <div style="display:flex;flex-direction:column;gap:.5rem">
                    <div id="st-sha-out" class="st-sha">SHA-256: computing...</div>
                    <div class="st-agent-btns">
                      <button type="button" id="st-act-opt">Optimize Setpoint</button>
                      <button type="button" id="st-act-rollback">Inject &amp; Rollback</button>
                      <button type="button" id="st-act-verify">Verify SHA-256</button>
                      <button type="button" id="st-act-export">Export JSON</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {_quantum_portal_bar("studio", '<li><a href="#sovereign-stack">5-Layer Stack</a></li><li><a href="#verticals">Industries</a></li><li><a href="workbench.html">All Air-Gapped Tools</a></li>')}

      <section class="st-stack-sec" id="sovereign-stack" aria-labelledby="h-stack">
        <div class="wrap">
          <p class="st-kicker">SOVEREIGN PLATFORM ARCHITECTURE</p>
          <h2 id="h-stack">Five Layers from Exact Physics to Air-Gapped Deployment</h2>
          <div class="st-stack-tabs" role="tablist" aria-label="Periastra 5-layer engineering stack">
            <button type="button" role="tab" class="is-active" data-stack-tab="s1" aria-selected="true">01 · Exact Physics &amp; CAD</button>
            <button type="button" role="tab" data-stack-tab="s2" aria-selected="false">02 · Certified Surrogates (PNN)</button>
            <button type="button" role="tab" data-stack-tab="s3" aria-selected="false">03 · Anti-Hacking RLVR</button>
            <button type="button" role="tab" data-stack-tab="s4" aria-selected="false">04 · Fail-Closed OT Control</button>
            <button type="button" role="tab" data-stack-tab="s5" aria-selected="false">05 · Air-Gapped Deployment</button>
          </div>

          <div class="st-stack-card" data-stack-panel="s1" role="tabpanel">
            <div>
              <h3 style="margin:0 0 .5rem;color:#fbf5eb">First-Principles Conservation &amp; Watertight STEP AP214 CAD</h3>
              <p style="color:var(--ink-2);line-height:1.58">Coupled <code>float64</code> finite-volume CHT, MAC-grid Navier–Stokes (<code>||&nabla;&middot;u|| = 3.6&times;10⁻¹⁴</code>), exact 18-tray hydraulic networks, and standards-compliant ISO 10303-21 STEP B-Rep geometry + OpenFOAM case generation. No black-box extrapolation without physical ground truth.</p>
            </div>
            <div class="st-box">
              <div class="st-pane-h">Verified Guarantees</div>
              <p style="font-family:var(--font-mono);font-size:.76rem;color:#6ee7b7;margin:0;line-height:1.7">• First-Law Closure: &le; 1.0&times;10⁻¹⁴<br>• Roache 3-Grid GCI: 0.037% (3D CHT)<br>• Experimental Tuckerman–Pease: 8.67% R_th<br>• OpenFOAM &amp; STEP AP214 native exports</p>
            </div>
          </div>

          <div class="st-stack-card" data-stack-panel="s2" role="tabpanel" hidden>
            <div>
              <h3 style="margin:0 0 .5rem;color:#fbf5eb">Hard Conservation Projection (&Pi;<sub>FVM</sub>) + Split-Conformal Escalation</h3>
              <p style="color:var(--ink-2);line-height:1.58">Neural surrogates accelerate design sweeps 500–20,000&times;, but unconstrained PINNs fail silently out-of-distribution. Periastra PNN enforces discrete conservation via differentiable projection and automatically escalates uncertain OOD regimes back to exact FVM.</p>
            </div>
            <div class="st-box">
              <div class="st-pane-h">Verified Guarantees</div>
              <p style="font-family:var(--font-mono);font-size:.76rem;color:#6ee7b7;margin:0;line-height:1.7">• Unsafe False Clears: 0 / 200 (0.0%)<br>• Soft-PINN Baseline: 43 / 200 (21.5%)<br>• Max First-Law Residual: 7.60&times;10⁻¹⁵<br>• Standalone PyPI: periastra-pnn</p>
            </div>
          </div>

          <div class="st-stack-card" data-stack-panel="s3" role="tabpanel" hidden>
            <div>
              <h3 style="margin:0 0 .5rem;color:#fbf5eb">Physical Isomorphic Perturbation Testing (IPT) for AI Post-Training</h3>
              <p style="color:var(--ink-2);line-height:1.58">Stops LLM and agentic reward hacking during TRL GRPO and Prime Intellect post-training across 9 parametrically infinite continuous-physics environments with AST sandboxing, conservation zero-gating, and canonical SHA-256 receipts.</p>
            </div>
            <div class="st-box">
              <div class="st-pane-h">Verified Guarantees</div>
              <p style="font-family:var(--font-mono);font-size:.76rem;color:#6ee7b7;margin:0;line-height:1.7">• Red-Team Exploits Bypassing: 0 / 190<br>• Naive Grader Fooled: 114 / 190 (60%)<br>• Throughput: 447–1,261 verifications/s<br>• Standalone PyPI: periastra-rlvr</p>
            </div>
          </div>

          <div class="st-stack-card" data-stack-panel="s4" role="tabpanel" hidden>
            <div>
              <h3 style="margin:0 0 .5rem;color:#fbf5eb">Fail-Closed Real-Time OT Control &amp; Authoritative PLC Interlocks</h3>
              <p style="color:var(--ink-2);line-height:1.58">Periastra CoolOps <code>v0.6.1</code> defaults strictly to <code>READ_ONLY_ADVISORY</code>, enforces 4-tier uncertainty abstention (<code>0.0%</code> false confidence across 10,000 adversarial cases), runs at <code>3.36 ms</code> P99 against a <code>250 ms</code> physical cycle deadline, and keeps hardware PLC limits strictly authoritative.</p>
            </div>
            <div class="st-box">
              <div class="st-pane-h">Verified Guarantees</div>
              <p style="font-family:var(--font-mono);font-size:.76rem;color:#6ee7b7;margin:0;line-height:1.7">• Qualification Gates: 14 / 14 PASS<br>• 10,000-Case Unsafe Writes: 0 / 10,000<br>• Real-Time P99 Latency: 3.36 ms<br>• Standalone PyPI: periastra-coolops</p>
            </div>
          </div>

          <div class="st-stack-card" data-stack-panel="s5" role="tabpanel" hidden>
            <div>
              <h3 style="margin:0 0 .5rem;color:#fbf5eb">Zero External Dependencies · Air-Gapped · Zero Data Egress</h3>
              <p style="color:var(--ink-2);line-height:1.58">Runs in pure Python <code>stdlib float64</code> or client-side browser JS with zero cloud telemetry, disk-backed SQLite WAL hash-chained audit ledgers, revocable HMAC-SHA256 RBAC, and native Modbus-TCP / DMTF Redfish connectors.</p>
            </div>
            <div class="st-box">
              <div class="st-pane-h">Deployment Modes</div>
              <p style="font-family:var(--font-mono);font-size:.76rem;color:#6ee7b7;margin:0;line-height:1.7">• Air-gapped OT Linux/Windows appliance<br>• Private VPC / on-prem HPC cluster<br>• Zero-upload browser engineering tools<br>• Apache-2.0 open core + enterprise SLA</p>
            </div>
          </div>
        </div>
      </section>

      <section class="st-stack-sec" id="verticals" aria-labelledby="h-vert">
        <div class="wrap">
          <p class="st-kicker">INDUSTRIAL VERTICALS</p>
          <h2 id="h-vert">Built for Safety-Critical Physical Infrastructure</h2>
          <div class="st-vert-grid">
            <article class="st-vert">
              <span class="st-tag">01 · AI Data Centers &amp; Silicon</span>
              <h3>120–180 kW Liquid-Cooled Clusters</h3>
              <p>GB200/GB300 NVL72 &amp; MI355X skived cold-plate CHT, HBM4 refresh coupling, 180 s N+1 pump failover certification, and IPMVP switchback M&amp;V.</p>
              <a href="coolops.html">Open CoolOps v0.6.1 →</a>
            </article>
            <article class="st-vert">
              <span class="st-tag">02 · Fusion, Cryogenics &amp; EV Energy</span>
              <h3>HTS Magnet Quench &amp; 4C Battery Safety</h3>
              <p>Hard-projected neural PDEs for 18–20 K cryogenic TPMS heat exchangers, REBCO quench propagation, and EV fast-charge Arrhenius runaway envelopes.</p>
              <a href="pnn.html">Open Periastra PNN →</a>
            </article>
            <article class="st-vert">
              <span class="st-tag">03 · Frontier AI Post-Training</span>
              <h3>Anti-Gaming Scientific RLVR</h3>
              <p>Parametrically infinite float64 verification environments for TRL GRPO &amp; Prime Intellect eliminating scalar reward hacking across physics &amp; engineering.</p>
              <a href="rlvr.html">Open Periastra RLVR →</a>
            </article>
          </div>
        </div>
      </section>
    </div>"""

    page(
        "studio.html",
        body,
        title="Periastra Studio — Live Float64 Multiphysics IDE | Swapnil Kumar Singh",
        description="Interactive zero-upload float64 multiphysics engineering IDE solving coupled CHT, hard-projected neural PDEs, HTS magnet quench, and EV 4C thermal safety live in browser.",
        active="studio",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_workbench():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Periastra Air-Gapped Engineering Workbench",
                "path": "workbench.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free, zero-upload, browser-native float64 engineering tools for CFD mesh convergence (Roache GCI), OpenFOAM diagnostics, AI liquid-cooling sizing, and neural PDE conservation auditing.",
                "languages": ["JavaScript", "Python"],
            }],
        )
        + """
  <style>
    .wb-hero { padding: 4.5rem 0 2.2rem; }
    .wb-kicker { font-family: var(--font-mono); font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; color: #f4be57; margin: 0 0 .6rem; }
    .wb-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.1rem; margin: 1.5rem 0 2.8rem; }
    @media (max-width: 820px) { .wb-grid { grid-template-columns: minmax(0, 1fr); } }
    .wb-card {
      background: #0d0b09; border: 1px solid rgba(212, 155, 84, .24); border-radius: 12px; padding: 1.25rem 1.35rem;
      display: flex; flex-direction: column; justify-content: space-between; gap: .75rem;
      transition: border-color .18s, transform .18s;
    }
    .wb-card.is-live:hover { border-color: #f4be57; transform: translateY(-2px); }
    .wb-card-top { display: flex; justify-content: space-between; align-items: center; gap: .5rem; }
    .wb-cat { font-family: var(--font-mono); font-size: .68rem; color: #d49b54; text-transform: uppercase; letter-spacing: .1em; }
    .wb-badge { font-family: var(--font-mono); font-size: .65rem; font-weight: 700; padding: .18rem .52rem; border-radius: 999px; }
    .wb-badge.live { background: rgba(87, 191, 161, .16); color: #6ee7b7; border: 1px solid rgba(87, 191, 161, .45); }
    .wb-badge.queue { background: rgba(212, 155, 84, .12); color: #f4be57; border: 1px solid rgba(212, 155, 84, .32); }
    .wb-card h2 { margin: 0; font-size: 1.18rem; color: #fbf5eb; }
    .wb-card p { margin: 0; font-size: .88rem; line-height: 1.54; color: var(--ink-2); }
    .wb-specs { font-family: var(--font-mono); font-size: .72rem; color: var(--ink-3); }
    .wb-trust { background: #100e0b; border: 1px solid rgba(87, 191, 161, .32); border-radius: 10px; padding: .9rem 1.1rem; font-family: var(--font-mono); font-size: .76rem; color: #6ee7b7; margin-top: 1.1rem; }
    .qc-anchor-links { list-style: none; display: flex; flex-wrap: wrap; gap: .65rem; margin: 0; padding: 0; }
    .qc-anchor-links li { margin: 0; padding: 0; }
    .qc-anchor-links a { font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); text-decoration: none; }
    .qc-anchor-links a:hover { color: #f4be57; }
  </style>"""
    )

    live_tools = [
        ("LIVE IDE", "Periastra Studio — 3-Pane Live Multiphysics IDE", "studio.html",
         "Interactive 3-pane float64 IDE with live 3-up field diffs (Certified vs. Baseline vs. Delta), fault injection, and WebCrypto SHA-256 receipts across GB200 CHT, 16-Hi HBM4, HTS Quench, and EV 4C.",
         "Pure JS float64 · WebCrypto SHA-256 · JSON export"),
        ("CFD / ASME V&V 20", "Roache 3-Grid CFD GCI & LaTeX Table Generator", "workbench/cfd-gci.html",
         "Exact Celik (2008) / Roache (1998) nonlinear fixed-point solver for general refinement ratios (r21 ≠ r32): computes p, Richardson continuum limit f_ext, GCI_fine %, asymptotic ratio, plot, and 1-click LaTeX table.",
         "ASME V&V 20 exact · Shareable URL · LaTeX export"),
        ("AI DATA CENTERS", "CoolOps v0.6.1 3D WebGL CAD & 5-Lab OT Studio", "coolops.html",
         "Interactive 149-solid WebGL PBR cold plate, 10,000-case adversarial qualification explorer (Tests A–J), live Modbus-TCP/SQLite WAL fault lab, 1,000-trial Monte Carlo, and 5×5 OLS switchback IPMVP M&V.",
         "WebGL PBR · 14/14 Qualification Gates · 3.36 ms P99"),
        ("CERTIFIED SCIML", "Periastra PNN — Hard-Projected Neural PDE Workbench", "pnn.html",
         "Live browser comparison of unprojected Soft-PINN vs. Hard Conservation Projection (Π_FVM) with split-conformal escalation across cold plates, 3D-HBM4, EV 4C, and HTS fusion quench.",
         "0/200 false clears · 7.6e-15 closure · PyTorch/CLI"),
    ]

    queued_tools = [
        ("OPENFOAM · AIR-GAPPED", "OpenFOAM Residual & Convergence Log Analyzer",
         "Drag-and-drop any raw log.simpleFoam / log.chtMultiRegionFoam locally in browser — instant Ux/Uy/Uz/p/h residual chart, oscillation detector, and fvSolution tuning guidance."),
        ("OPENFOAM · GENERATOR", "Browser-Side OpenFOAM chtMultiRegionFoam ZIP Case Generator",
         "Enter cold-plate dimensions, channel count, coolant, and heat flux — builds and downloads a complete runnable OpenFOAM case ZIP right in the browser."),
        ("DATA CENTERS · AIR-GAPPED", "BMS / Liquid-Cooling Telemetry First-Law & Fouling Auditor",
         "Drop a local rack CSV to run First-Law closure, detect swapped RTDs, frozen sensors, leaks/blockages, and estimate Days-to-Thermal-Wall with a signed PDF/JSON report."),
        ("THERMAL HARDWARE", "Microchannel Cold-Plate Designer + Parametric 2D CAD SVG",
         "Live Reynolds, Shah–London/Gnielinski Nu, Cu-11000 fin efficiency η_f, junction R_th, ΔP, and live parametric cross-section SVG export."),
        ("AI POST-TRAINING", "RLVR Reward-Hacking Stress-Tester & GRPO Verifier Builder",
         "Test scalar reward functions against 8 red-team exploits vs. Physical IPT and export drop-in Python GRPOTrainer / Prime Intellect verifiers."),
        ("SCIML · CONSERVATION", "Neural PDE / PINN Conservation & Divergence Inspector",
         "Drop any 2D field CSV/JSON to measure exact discrete enthalpy residual, MAC divergence ||∇·u||_∞, and OOD safety coverage."),
    ]

    live_cards = "".join(
        f"""<article class="wb-card is-live">
          <div>
            <div class="wb-card-top"><span class="wb-cat">{e(cat)}</span><span class="wb-badge live">LIVE NOW</span></div>
            <h2 style="margin-top:.5rem"><a href="{href}" style="color:inherit;text-decoration:none">{e(title)}</a></h2>
            <p style="margin-top:.45rem">{e(desc)}</p>
          </div>
          <div>
            <p class="wb-specs">{e(spec)}</p>
            <div class="actions" style="margin-top:.65rem"><a class="btn btn-primary" href="{href}">Launch Tool →</a></div>
          </div>
        </article>"""
        for cat, title, href, desc, spec in live_tools
    )

    q_cards = "".join(
        f"""<article class="wb-card">
          <div>
            <div class="wb-card-top"><span class="wb-cat">{e(cat)}</span><span class="wb-badge queue">AUTOPILOT QUEUE</span></div>
            <h2 style="margin-top:.5rem">{e(title)}</h2>
            <p style="margin-top:.45rem">{e(desc)}</p>
          </div>
          <p class="wb-specs">100% browser-local float64 · Analytical verification gate before publish</p>
        </article>"""
        for cat, title, desc in queued_tools
    )

    body = f"""
    <section class="wb-hero">
      <div class="wrap">
        <p class="wb-kicker">PERIASTRA ENGINEERING WORKBENCH · ZERO-UPLOAD CLIENT-SIDE TOOLS</p>
        <h1>Air-Gapped Engineering Tools</h1>
        <p class="lede" style="max-width:70ch">Free, zero-login, pure-<code>float64</code> calculators, analyzers, and live multiphysics studios built for CFD, thermal, hardware, and SciML engineers. Every computation runs locally in browser memory — your files and parameters never leave your machine.</p>
        <div class="wb-trust">AIR-GAPPED GUARANTEE · ZERO SERVER UPLOAD · ZERO EXTERNAL CDN · SHAREABLE URL STATE &amp; LATEX/JSON EXPORTS</div>
      </div>
    </section>

    {_quantum_portal_bar("workbench", '<li><a href="#live-tools">Live Tools</a></li><li><a href="#autopilot-queue">Next Releases</a></li><li><a href="studio.html">Periastra Studio</a></li>')}

    <section id="live-tools" style="padding:2.4rem 0 1rem">
      <div class="wrap">
        <h2 style="margin:0 0 .35rem">Live Production Tools &amp; Studios</h2>
        <p style="color:var(--ink-2);margin:0">Ready to run right now in any desktop or mobile browser.</p>
        <div class="wb-grid">{live_cards}</div>
      </div>
    </section>

    <section id="autopilot-queue" style="padding:1rem 0 3.5rem">
      <div class="wrap">
        <h2 style="margin:0 0 .35rem">Upcoming Autonomous Releases (Autopilot Queue)</h2>
        <p style="color:var(--ink-2);margin:0">Continuously built, analytically verified against published benchmarks, and published by <code>Periastra Website Autopilot</code>.</p>
        <div class="wb-grid">{q_cards}</div>
        <div class="actions">
          <a class="btn btn-primary" href="contact.html?preset=audit#inquire">Request a Custom Engineering Tool or Audit</a>
          <a class="btn" href="studio.html">Open Periastra Studio</a>
        </div>
      </div>
    </section>"""

    page(
        "workbench.html",
        body,
        title="Air-Gapped Engineering Tools Workbench | Periastra Labs",
        description="Free zero-upload float64 browser engineering tools: Periastra Studio IDE, Roache 3-Grid CFD GCI & LaTeX generator, OpenFOAM diagnostics, and AI liquid-cooling calculators.",
        active="studio",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_cfd_gci():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Roache 3-Grid CFD GCI & ASME V&V 20 Calculator",
                "path": "workbench/cfd-gci.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Exact pure-float64 Roache (1998) and Celik et al. (2008) ASME V&V 20 3-grid CFD mesh independence calculator with Richardson extrapolation, convergence plot, and publication-ready LaTeX table generator.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-cfd-gci.js?v={v("assets/v3/tool-cfd-gci.js")}"></script>'
        + """
  <style>
    .gci-wrap { padding: 4.2rem 0 3.5rem; }
    .gci-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: #f4be57; margin: 0 0 .5rem; }
    .gci-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.1rem 0 1.25rem; }
    .gci-presets button {
      background: #100e0b; border: 1px solid rgba(212, 155, 84, .26); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .gci-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: #f4be57; color: #fff5dc; }
    .gci-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.25rem; align-items: start; }
    @media (max-width: 900px) { .gci-grid { grid-template-columns: minmax(0, 1fr); } }
    .gci-card { background: #0d0b09; border: 1px solid rgba(212, 155, 84, .26); border-radius: 12px; padding: 1.1rem 1.2rem; }
    .gci-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem .75rem; }
    .gci-fields label { display: flex; flex-direction: column; gap: .25rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .gci-fields input, .gci-fields select {
      background: #080706; border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .44rem .55rem;
      color: #fbf5eb; font-family: var(--font-mono); font-size: .82rem; width: 100%;
    }
    .gci-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .6rem; margin-bottom: .9rem; }
    @media (max-width: 640px) { .gci-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .gci-kpis div { background: #090807; border: 1px solid rgba(212, 155, 84, .18); border-radius: 8px; padding: .55rem .68rem; }
    .gci-kpis dt { font-family: var(--font-mono); font-size: .64rem; color: var(--ink-3); text-transform: uppercase; }
    .gci-kpis dd { margin: .2rem 0 0; font-family: var(--font-mono); font-size: .92rem; font-weight: 700; color: #f4be57; font-variant-numeric: tabular-nums; }
    .gci-cv-wrap { background: #080706; border: 1px solid rgba(212, 155, 84, .22); border-radius: 9px; padding: .45rem; margin-bottom: .95rem; }
    .gci-cv-wrap canvas { width: 100%; display: block; }
    .gci-pre { background: #080706; border: 1px solid rgba(87, 191, 161, .3); border-radius: 8px; padding: .8rem .9rem; font-family: var(--font-mono); font-size: .73rem; line-height: 1.5; color: #d8f5eb; overflow-x: auto; margin: 0; }
    .gci-err { background: rgba(248, 113, 113, .14); border: 1px solid rgba(248, 113, 113, .45); color: #fca5a5; border-radius: 8px; padding: .6rem .8rem; font-family: var(--font-mono); font-size: .76rem; margin-bottom: .8rem; }
  </style>"""
    )

    body = """
    <section class="gci-wrap" data-gci-tool>
      <div class="wrap">
        <p class="gci-kicker"><a href="../workbench.html" style="color:#f4be57;text-decoration:none">← AIR-GAPPED WORKBENCH</a> · ASME V&amp;V 20 · ROACHE (1998)</p>
        <h1 style="margin:0 0 .55rem">Roache 3-Grid CFD GCI &amp; LaTeX Generator</h1>
        <p class="lede" style="max-width:74ch">Solves the exact <strong>Celik et al. (2008) / Roache (1998)</strong> nonlinear fixed-point equation for general non-constant grid refinement ratios (<code>r21 &ne; r32</code>) in browser <code>float64</code>. Outputs observed order <code>p</code>, Richardson continuum limit <code>f_ext</code>, fine/medium GCI %, asymptotic range check, convergence plot, and a 1-click publication-ready LaTeX table.</p>

        <div class="gci-presets" role="group" aria-label="Load verified CFD mesh independence presets">
          <button type="button" class="is-active" data-gci-preset="gb200_cht">Periastra GB200 3D CHT</button>
          <button type="button" data-gci-preset="asme_celik">ASME V&amp;V 20 / Celik (2008) Table 1</button>
          <button type="button" data-gci-preset="ns_microchannel">MAC Navier–Stokes Cold Plate</button>
          <button type="button" data-gci-preset="airfoil_cd">NACA 0012 RANS C_D</button>
        </div>

        <div id="gci-error" class="gci-err" hidden></div>

        <div class="gci-grid">
          <div class="gci-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:#fbf5eb">Mesh &amp; Solution Inputs</h2>
            <div class="gci-fields">
              <label>Dimension (D)
                <select id="gci-dim"><option value="3" selected>3D Mesh (N^(1/3))</option><option value="2">2D Mesh (N^(1/2))</option><option value="1">1D Mesh (N)</option></select>
              </label>
              <label>Safety Factor F_s
                <input id="gci-fs" type="number" step="0.05" value="1.25">
              </label>
              <label>Coarse Cells (N3)
                <input id="gci-n3" type="number" step="1" value="560">
              </label>
              <label>Coarse Solution (f3)
                <input id="gci-f3" type="number" step="any" value="68.12">
              </label>
              <label>Medium Cells (N2)
                <input id="gci-n2" type="number" step="1" value="1600">
              </label>
              <label>Medium Solution (f2)
                <input id="gci-f2" type="number" step="any" value="67.51">
              </label>
              <label>Fine Cells (N1)
                <input id="gci-n1" type="number" step="1" value="3696">
              </label>
              <label>Fine Solution (f1)
                <input id="gci-f1" type="number" step="any" value="67.3303">
              </label>
              <label style="grid-column:1 / -1">Quantity Label (for LaTeX caption)
                <input id="gci-qty" type="text" value="Peak Junction Temperature T_j,max">
              </label>
              <label style="grid-column:1 / -1">Unit (optional)
                <input id="gci-unit" type="text" value=" °C">
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="gci-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="gci-share-url">Copy Shareable URL</button>
            </div>
          </div>

          <div class="gci-card">
            <dl class="gci-kpis">
              <div><dt>Refinement r21 / r32</dt><dd id="gci-out-r">—</dd></div>
              <div><dt>Observed Order p</dt><dd id="gci-out-p" style="color:#6ee7b7">—</dd></div>
              <div><dt>Richardson f_ext (h→0)</dt><dd id="gci-out-ext">—</dd></div>
              <div><dt>Fine-Grid GCI_fine</dt><dd id="gci-out-fine" style="color:#6ee7b7">—</dd></div>
              <div><dt>Medium-Grid GCI_med</dt><dd id="gci-out-med">—</dd></div>
              <div><dt>Asymptotic Ratio (≈1)</dt><dd id="gci-out-asymp">—</dd></div>
            </dl>
            <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-2);margin:0 0 .65rem">Convergence Classification: <strong id="gci-out-type" style="color:#fbf5eb">—</strong></p>

            <div class="gci-cv-wrap">
              <canvas id="gci-cv" width="600" height="240" aria-label="Roache 3-grid CFD convergence plot with Richardson continuum extrapolation"></canvas>
            </div>

            <h3 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:#d49b54;margin:0 0 .45rem">Publication-Ready LaTeX Table (booktabs)</h3>
            <pre id="gci-latex" class="gci-pre"></pre>
          </div>
        </div>
      </div>
    </section>"""

    page(
        "workbench/cfd-gci.html",
        body,
        title="Roache 3-Grid CFD GCI & LaTeX Calculator | Periastra Workbench",
        description="Free browser-native float64 ASME V&V 20 / Roache (1998) 3-grid CFD mesh independence calculator with Richardson extrapolation, convergence plot, and LaTeX table generator.",
        active="studio",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

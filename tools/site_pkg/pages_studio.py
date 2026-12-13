"""Builders for Periastra Studio (studio.html), Engineering Workbench Hub (workbench.html),
and Air-Gapped Browser Engineering Tools (workbench/cfd-gci.html, workbench/openfoam-log.html,
workbench/openfoam-generator.html).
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
    .st-hero { padding: 5.5rem 0 2.5rem; }
    .st-kicker { font-family: var(--font-mono); font-size: .68rem; letter-spacing: .2em; text-transform: uppercase; color: var(--px-accent-soft); margin: 0 0 .8rem; }
    .st-hero-head {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2.5rem;
      margin-bottom: 2.3rem;
    }
    .st-h1 { font-size: clamp(2.85rem, 6vw, 4.6rem); font-weight: 400; line-height: .98; letter-spacing: -.032em; margin: 0 0 .85rem; color: var(--px-ink); }
    .st-h1 em { font-style: italic; color: var(--px-accent); }
    .st-h2 { font-size: clamp(1.65rem, 3.1vw, 2.45rem); font-weight: 400; line-height: 1.12; letter-spacing: -.022em; margin: 0 0 2rem; color: var(--px-ink); max-width: 24ch; }
    .st-lede { max-width: 56ch; font-size: 1.05rem; line-height: 1.58; color: var(--ink-2); margin: 0; }
    .st-hero-cta { display: flex; flex-direction: column; align-items: flex-end; gap: .75rem; }
    @media (max-width: 820px) { .st-hero-cta { align-items: flex-start; } }
    .st-quiet-link { font-family: var(--font-mono); font-size: .74rem; color: var(--px-accent); text-decoration: none; letter-spacing: .02em; transition: opacity .15s; }
    .st-quiet-link:hover { opacity: .78; text-decoration: underline; text-underline-offset: 4px; }

    /* Frameless Ambient-Halo Studio Shell (matching lab.html gallery luxury) */
    .st-shell {
      position: relative;
      border-radius: 16px;
      border: 1px solid rgba(255, 245, 225, .10);
      background: #07080b;
      overflow: hidden;
      box-shadow:
        -40px -20px 110px -40px rgba(46, 118, 228, .22),
        40px 20px 110px -40px rgba(232, 148, 60, .20),
        0 32px 80px rgba(0, 0, 0, .74);
    }
    .st-topbar {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .75rem 1.25rem;
      padding: .85rem 1.25rem;
      background: rgba(11, 12, 16, .92);
      border-bottom: 1px solid rgba(255, 245, 225, .07);
    }
    .st-prob-tabs { display: flex; flex-wrap: wrap; gap: 1.35rem; }
    .st-prob-tabs button {
      background: none; border: 0; padding: .2rem 0; position: relative;
      color: var(--ink-3); font-family: var(--font-mono); font-size: .73rem; letter-spacing: .02em; cursor: pointer;
      transition: color .18s;
    }
    .st-prob-tabs button:hover { color: #fbf5eb; }
    .st-prob-tabs button:focus, .st-rail button:focus, .st-underline-tabs button:focus { outline: none; box-shadow: none; }
    .st-prob-tabs button:focus-visible, .st-rail button:focus-visible, .st-underline-tabs button:focus-visible { outline: 1.5px solid #f4be57; outline-offset: 4px; }
    .st-prob-tabs button.is-active { color: #fbf5eb; }
    .st-prob-tabs button.is-active::after {
      content: ""; position: absolute; left: 0; right: 0; bottom: -5px; height: 1.5px; background: #f4be57;
    }
    .st-topbar-right { display: flex; flex-wrap: wrap; align-items: center; gap: .7rem; font-family: var(--font-mono); font-size: .69rem; }
    .st-dot { width: 6px; height: 6px; border-radius: 50%; background: #6ee7b7; box-shadow: 0 0 8px #6ee7b7; }
    .st-fps { color: #6ee7b7; font-variant-numeric: tabular-nums; }
    .st-ghost-btn {
      background: none; border: 1px solid rgba(255, 245, 225, .14); border-radius: 999px; padding: .16rem .62rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .66rem; cursor: pointer;
    }
    .st-ghost-btn:hover { border-color: #f4be57; color: #f4be57; }
    .st-pill {
      display: inline-flex; align-items: center; padding: .18rem .58rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .63rem; font-weight: 600; letter-spacing: .04em;
    }
    .st-pill.is-ok { background: rgba(87, 191, 161, .12); color: #6ee7b7; border: 1px solid rgba(87, 191, 161, .35); }
    .st-pill.is-warn { background: rgba(248, 113, 113, .14); color: #fca5a5; border: 1px solid rgba(248, 113, 113, .42); }

    /* Wide 2-Column Asymmetric Workstation: Massive 3D Stage + Quiet Inspector Rail */
    .st-work {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 315px);
    }
    @media (max-width: 1020px) {
      .st-work { grid-template-columns: minmax(0, 1fr); }
      .st-insp { border-left: 0 !important; border-top: 1px solid rgba(255, 245, 225, .07); }
    }
    .st-main { min-width: 0; display: flex; flex-direction: column; background: #050608; }
    .st-3d-wrap { cursor: ew-resize; background: #040507; border-bottom: 1px solid rgba(255, 245, 225, .07); }
    .st-3d-wrap canvas { width: 100%; display: block; }

    /* Swiss-editorial hairline telemetry strip (zero boxes) */
    .st-telem { padding: 1rem 1.25rem .9rem; border-bottom: 1px solid rgba(255, 245, 225, .07); background: #08090c; }
    .st-telem-cols { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .85rem 1.25rem; margin: 0 0 .8rem; }
    @media (max-width: 640px) { .st-telem-cols { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .st-telem-cols dt { font-family: var(--font-mono); font-size: .61rem; text-transform: uppercase; letter-spacing: .1em; color: var(--ink-3); }
    .st-telem-cols dd { margin: .2rem 0 0; font-family: var(--font-mono); font-size: .92rem; color: #fbf5eb; font-variant-numeric: tabular-nums; }
    .st-telem-foot {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: .5rem;
      padding-top: .7rem; border-top: 1px solid rgba(255, 245, 225, .06);
      font-family: var(--font-mono); font-size: .69rem;
    }
    .st-probe { color: var(--ink-3); margin: 0; }
    .st-engine-tag { color: #d49b54; }

    /* Clean Live Trajectory Section */
    .st-conv-wrap { padding: .95rem 1.25rem 1.05rem; background: #06070a; }
    .st-sub-h { font-family: var(--font-mono); font-size: .63rem; text-transform: uppercase; letter-spacing: .14em; color: var(--ink-3); margin: 0 0 .5rem; }
    .st-conv-wrap canvas { width: 100%; display: block; }

    /* Quiet Hairline Right Inspector Rail */
    .st-insp {
      min-width: 0;
      background: #090a0e;
      border-left: 1px solid rgba(255, 245, 225, .07);
      display: flex; flex-direction: column;
    }
    .st-insp-sec { padding: 1rem 1.15rem; border-bottom: 1px solid rgba(255, 245, 225, .06); }
    .st-insp-sec:last-child { border-bottom: 0; flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: .75rem; }
    .st-insp-h { font-family: var(--font-mono); font-size: .62rem; text-transform: uppercase; letter-spacing: .15em; color: #d49b54; margin: 0 0 .65rem; }

    .st-ctrl label { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); margin: .55rem 0 .2rem; }
    .st-ctrl label:first-of-type { margin-top: 0; }
    .st-ctrl label strong { color: #fbf5eb; font-weight: 500; font-variant-numeric: tabular-nums; }
    .st-ctrl input[type=range] { width: 100%; accent-color: #f4be57; cursor: pointer; }

    .st-faults { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .4rem; }
    .st-faults button {
      background: rgba(255, 245, 225, .025); border: 1px solid rgba(255, 245, 225, .10); border-radius: 6px;
      padding: .42rem .48rem; color: var(--ink-3); font-family: var(--font-mono); font-size: .65rem; cursor: pointer;
      transition: border-color .15s, color .15s, background .15s;
    }
    .st-faults button:hover { color: #fbf5eb; border-color: rgba(244, 190, 87, .38); }
    .st-faults button.is-active { background: rgba(244, 190, 87, .14); border-color: #f4be57; color: #fff5dc; }

    .st-agent-btns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .4rem; }
    .st-agent-btns button {
      background: none; border: 1px solid rgba(255, 245, 225, .14); border-radius: 6px;
      padding: .44rem .48rem; color: #fbf5eb; font-family: var(--font-mono); font-size: .66rem; cursor: pointer;
      transition: border-color .15s, color .15s, background .15s;
    }
    .st-agent-btns button:hover { border-color: #f4be57; color: #f4be57; background: rgba(244, 190, 87, .06); }

    .st-log { display: flex; flex-direction: column; gap: .45rem; max-height: 220px; overflow-y: auto; padding-right: .15rem; }
    .st-log-item { padding: .35rem 0 .45rem .65rem; border-left: 1.5px solid rgba(212, 155, 84, .5); font-size: .7rem; line-height: 1.44; color: var(--ink-2); }
    .st-log-item.is-ok { border-left-color: #6ee7b7; }
    .st-log-item.is-warn { border-left-color: #f87171; }
    .st-log-meta { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: .6rem; color: #d49b54; margin-bottom: .12rem; }
    .st-log-item.is-ok .st-log-meta { color: #6ee7b7; }
    .st-log-item.is-warn .st-log-meta { color: #fca5a5; }
    .st-sha { font-family: var(--font-mono); font-size: .63rem; color: #6ee7b7; padding-top: .55rem; border-top: 1px solid rgba(255, 245, 225, .07); word-break: break-all; }

    /* Whisper-quiet section index */
    .st-jump {
      display: flex; flex-wrap: wrap; gap: 1.8rem; justify-content: center;
      margin-top: 2.2rem; padding-top: 1.4rem; border-top: 1px solid var(--px-line-soft);
    }
    .st-jump a { font-family: var(--font-mono); font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-3); text-decoration: none; }
    .st-jump a:hover { color: var(--px-accent); }

    /* Spacious Gallery Sections (identical restraint to lab.html) */
    .st-sec { padding: 5.5rem 0; border-top: 1px solid var(--px-line); }
    .st-split { display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 3.5rem; align-items: start; }
    @media (max-width: 860px) { .st-split { grid-template-columns: minmax(0, 1fr); gap: 2rem; } }
    .st-rail { display: flex; flex-direction: column; }
    .st-rail button {
      display: flex; align-items: baseline; gap: .9rem; text-align: left;
      background: none; border: 0; border-bottom: 1px solid var(--px-line);
      padding: 1rem .4rem; color: var(--ink-3); font-size: .95rem; cursor: pointer;
      transition: color .18s, border-color .18s;
    }
    .st-rail button span { font-family: var(--font-mono); font-size: .68rem; color: var(--ink-3); }
    .st-rail button:hover { color: var(--px-ink); }
    .st-rail button.is-active { color: var(--px-ink); border-bottom-color: var(--px-accent); }
    .st-rail button.is-active span { color: var(--px-accent); }
    .st-layer[hidden], .st-vert-body[hidden] { display: none; }
    .st-layer h3 { font-size: clamp(1.35rem, 2.2vw, 1.75rem); font-weight: 400; line-height: 1.24; color: var(--px-ink); margin: 0 0 .9rem; }
    .st-layer p { font-size: 1rem; line-height: 1.66; color: var(--ink-2); max-width: 60ch; margin: 0 0 1.8rem; }
    .st-inline-stats {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.25rem;
      padding: 1.25rem 0; margin: 0 0 1.5rem;
      border-top: 1px solid var(--px-line); border-bottom: 1px solid var(--px-line);
    }
    @media (max-width: 600px) { .st-inline-stats { grid-template-columns: minmax(0, 1fr); } }
    .st-inline-stats dt { font-family: var(--font-mono); font-size: .64rem; text-transform: uppercase; letter-spacing: .1em; color: var(--ink-3); }
    .st-inline-stats dd { margin: .25rem 0 0; font-family: var(--font-mono); font-size: 1.05rem; color: var(--px-ok); }
    .st-links { display: flex; flex-wrap: wrap; gap: 1.5rem; }
    .st-links a { font-family: var(--font-mono); font-size: .78rem; color: var(--px-accent); text-decoration: none; }
    .st-links a:hover { text-decoration: underline; text-underline-offset: 4px; }

    .st-underline-tabs {
      display: flex; flex-wrap: wrap; gap: 1.8rem;
      border-bottom: 1px solid var(--px-line); margin-bottom: 2rem;
    }
    .st-underline-tabs button {
      background: none; border: 0; padding: 0 0 .9rem; position: relative;
      color: var(--ink-3); font-family: var(--font-mono); font-size: .78rem; cursor: pointer;
    }
    .st-underline-tabs button:hover { color: var(--px-ink); }
    .st-underline-tabs button.is-active { color: var(--px-ink); }
    .st-underline-tabs button.is-active::after {
      content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; background: var(--px-accent);
    }
    .st-vert-copy { font-size: 1.12rem; line-height: 1.66; color: var(--ink-2); max-width: 66ch; margin: 0 0 1.5rem; }

    /* Shared Minimalist 4-Column Hairline Live Tools Directory (matching lab.html) */
    .px-sec { padding: 5.5rem 0; border-top: 1px solid var(--px-line); }
    .px-kicker { font-family: var(--font-mono); font-size: .68rem; letter-spacing: .2em; text-transform: uppercase; color: var(--px-accent-soft); margin: 0 0 .8rem; }
    .px-h2 { font-size: clamp(1.65rem, 3.1vw, 2.45rem); font-weight: 400; line-height: 1.12; letter-spacing: -.022em; margin: 0 0 2rem; color: var(--px-ink); max-width: 24ch; }
    .px-dir-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2rem; margin-bottom: 2.5rem; }
    .px-dir-lede { font-size: .98rem; color: var(--ink-2); margin: 0; max-width: 58ch; }
    .px-dir-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2rem 2.25rem; }
    @media (max-width: 1080px) { .px-dir-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 620px) { .px-dir-grid { grid-template-columns: minmax(0, 1fr); } }
    .px-dir-col h3 {
      font-family: var(--font-mono); font-size: .66rem; text-transform: uppercase; letter-spacing: .14em; color: var(--px-accent-soft);
      margin: 0 0 .85rem; padding-bottom: .65rem; border-bottom: 1px solid var(--px-line);
    }
    .px-dir-col ul { list-style: none; margin: 0; padding: 0; }
    .px-dir-col li { border-bottom: 1px solid var(--px-line-soft); }
    .px-dir-col a {
      display: flex; justify-content: space-between; align-items: center; gap: .6rem;
      padding: .62rem 0; font-size: .88rem; color: var(--ink-2); text-decoration: none; transition: color .15s;
    }
    .px-dir-col a span { font-family: var(--font-mono); font-size: .74rem; color: var(--ink-3); transition: transform .15s, color .15s; }
    .px-dir-col a:hover { color: var(--px-ink); }
    .px-dir-col a:hover span { color: var(--px-accent); transform: translateX(3px); }
  </style>"""
    )

    body = f"""
    <div data-periastra-studio>
      <section class="st-hero" id="workspace">
        <div class="wrap">
          <div class="st-hero-head">
            <div>
              <p class="st-kicker">Periastra Studio</p>
              <h1 class="st-h1">Simulate. <em>Verify.</em></h1>
              <p class="st-lede">Zero-upload <code>float64</code> multiphysics IDE with live 3D hardware telemetry, adversarial fault injection, and local WebCrypto SHA-256 receipts.</p>
            </div>
            <div class="st-hero-cta">
              <div class="actions" style="margin:0">
                <a class="btn btn-primary" href="workbench.html">{workbench_tool_count()} Live Tools</a>
                <a class="btn" href="lab.html">Periastra Labs</a>
              </div>
              <a class="st-quiet-link" href="diligence.html">3-Minute Technical Due Diligence →</a>
            </div>
          </div>

          <div class="st-shell">
            <div class="st-topbar">
              <div class="st-prob-tabs" role="group" aria-label="Select 3D multiphysics engineering problem">
                <button type="button" class="is-active" data-st-prob="gb200" aria-pressed="true">GB200-ColdPlate.step</button>
                <button type="button" data-st-prob="hbm4" aria-pressed="false">HBM4-16Hi-Stack.fvm</button>
                <button type="button" data-st-prob="hts" aria-pressed="false">HTS-REBCO-Quench.pde</button>
                <button type="button" data-st-prob="ev4c" aria-pressed="false">EV-21700-4C-SEI.ode</button>
              </div>
              <div class="st-topbar-right">
                <span class="st-dot" aria-hidden="true"></span>
                <span id="st-fps-out" class="st-fps">Live</span>
                <button type="button" id="st-act-anim" class="st-ghost-btn">Pause</button>
                <span id="st-interlock-badge" class="st-pill is-ok">ALL_14_QUALIFICATION_GATES_CLEAR</span>
              </div>
            </div>

            <div class="st-work">
              <!-- MAIN STAGE: 3D HARDWARE SPLIT VIEWPORT + SWISS TELEMETRY + TRAJECTORY -->
              <div class="st-main">
                <div class="st-3d-wrap">
                  <canvas id="st-3d-cv" width="840" height="410" role="img" aria-label="Interactive 3D hardware-coupled multiphysics simulation with draggable split curtain comparing Periastra conservation-projected physics against unconstrained baseline"></canvas>
                </div>

                <div class="st-telem">
                  <dl class="st-telem-cols">
                    <div><dt>Certified Peak</dt><dd id="st-kpi-peak">—</dd></div>
                    <div><dt>Margin to Wall</dt><dd id="st-kpi-margin">—</dd></div>
                    <div><dt>1st-Law Closure</dt><dd id="st-kpi-closure" style="color:#6ee7b7">1.4e-16</dd></div>
                    <div><dt>Browser Solve</dt><dd id="st-kpi-latency" style="color:#f4be57">—</dd></div>
                  </dl>
                  <div class="st-telem-foot">
                    <p id="st-probe-bar" class="st-probe" aria-live="polite">Hover 3D field to probe Projected vs. Baseline · Drag split curtain to compare</p>
                    <span id="st-active-engine" class="st-engine-tag">Periastra CoolOps v0.9.0 · 120 kW PG25 CHT</span>
                  </div>
                </div>

                <div class="st-conv-wrap">
                  <h2 class="st-sub-h">Live Float64 Convergence &amp; Safety-Wall Trajectory</h2>
                  <canvas id="st-conv-cv" width="800" height="186" aria-label="Live float64 convergence trajectory comparing Periastra certified solver against unconstrained baseline and hard safety wall"></canvas>
                </div>
              </div>

              <!-- QUIET HAIRLINE INSPECTOR RAIL -->
              <aside class="st-insp" aria-label="Live simulation controls, fault injection, and provenance ledger">
                <div class="st-insp-sec">
                  <h2 class="st-insp-h">01 · Parameters</h2>
                  <div class="st-ctrl">
                    <label for="st-p1"><span id="st-p1-lbl">Supply T_sup</span><strong id="st-p1-val">24.5°C</strong></label>
                    <input id="st-p1" type="range" min="18" max="36" step="0.5" value="24.5">
                    <label for="st-p2"><span id="st-p2-lbl">Coolant Flow</span><strong id="st-p2-val">1.06×</strong></label>
                    <input id="st-p2" type="range" min="0.65" max="1.30" step="0.02" value="1.06">
                    <label for="st-p3"><span id="st-p3-lbl">Biofouling</span><strong id="st-p3-val">0.14</strong></label>
                    <input id="st-p3" type="range" min="0" max="0.45" step="0.02" value="0.14">
                  </div>
                </div>

                <div class="st-insp-sec">
                  <h2 class="st-insp-h">02 · Disturbance</h2>
                  <div class="st-faults">
                    <button type="button" class="is-active" data-st-fault="none">Nominal</button>
                    <button type="button" data-st-fault="trip">Pump Trip</button>
                    <button type="button" data-st-fault="ood">OOD Shift</button>
                    <button type="button" data-st-fault="drift">+4.8°C Drift</button>
                  </div>
                </div>

                <div class="st-insp-sec">
                  <h2 class="st-insp-h">03 · Governed Actions</h2>
                  <div class="st-agent-btns">
                    <button type="button" id="st-act-opt">Optimize</button>
                    <button type="button" id="st-act-rollback">Trip &amp; Rollback</button>
                    <button type="button" id="st-act-verify">Verify SHA-256</button>
                    <button type="button" id="st-act-export">Export JSON</button>
                  </div>
                </div>

                <div class="st-insp-sec">
                  <div>
                    <h2 class="st-insp-h">04 · Provenance Trace</h2>
                    <div id="st-agent-log" class="st-log" aria-live="polite"></div>
                  </div>
                  <div id="st-sha-out" class="st-sha">SHA-256 · computing…</div>
                </div>
              </aside>
            </div>
          </div>

          <nav class="st-jump" aria-label="Periastra Studio sections">
            <a href="#workspace">Workspace</a>
            <a href="#all-tools">{workbench_tool_count()} Live Tools</a>
            <a href="#sovereign-stack">Architecture</a>
            <a href="#verticals">Industries</a>
            <a href="contact.html?preset=coolops#inquire">Deploy</a>
          </nav>
        </div>
      </section>

      <section class="st-sec" id="sovereign-stack" aria-labelledby="h-stack">
        <div class="wrap">
          <p class="st-kicker">Architecture</p>
          <h2 id="h-stack" class="st-h2">Five layers from exact physics to offline deployment.</h2>

          <div class="st-split">
            <div class="st-rail" role="tablist" aria-label="Periastra 5-layer engineering stack">
              <button type="button" role="tab" class="is-active" data-stack-tab="s1" aria-selected="true"><span>01</span>Exact Physics &amp; CAD</button>
              <button type="button" role="tab" data-stack-tab="s2" aria-selected="false"><span>02</span><span style="font:inherit;color:inherit">Certified Surrogates (&Pi;<sub>FVM</sub>)</span></button>
              <button type="button" role="tab" data-stack-tab="s3" aria-selected="false"><span>03</span>Anti-Hacking RLVR</button>
              <button type="button" role="tab" data-stack-tab="s4" aria-selected="false"><span>04</span>Fail-Closed OT Control</button>
              <button type="button" role="tab" data-stack-tab="s5" aria-selected="false"><span>05</span>Offline On-Premise Stack</button>
            </div>

            <div>
              <div class="st-layer" data-stack-panel="s1" role="tabpanel">
                <h3>First-principles conservation and watertight ISO 10303-21 CAD.</h3>
                <p>Coupled <code>float64</code> finite-volume CHT, staggered MAC Navier–Stokes (<code>||&nabla;&middot;u|| = 2.7&times;10⁻¹⁷</code>), exact Shah–London hydraulics, and native OpenFOAM + STEP AP214 geometry export.</p>
                <dl class="st-inline-stats">
                  <div><dt>First-Law Closure</dt><dd>&le; 1.0&times;10⁻¹⁴</dd></div>
                  <div><dt>Roache 3-Grid GCI</dt><dd>0.037%</dd></div>
                  <div><dt>Tuckerman–Pease R_th</dt><dd>−1.1% parity</dd></div>
                </dl>
                <div class="st-links"><a href="workbench/openfoam-generator.html">OpenFOAM ZIP Generator →</a><a href="workbench/cfd-gci.html">Roache GCI Calculator →</a></div>
              </div>

              <div class="st-layer" data-stack-panel="s2" role="tabpanel" hidden>
                <h3>Differentiable conservation projection with split-conformal escalation.</h3>
                <p>Accelerates design sweeps 500–20,000&times; while Dykstra + Helmholtz–Hodge projection eliminates silent energy leaks and escalates uncertain out-of-distribution states back to exact FVM.</p>
                <dl class="st-inline-stats">
                  <div><dt>Unsafe False Clears</dt><dd>0 / 200</dd></div>
                  <div><dt>Soft-PINN Baseline</dt><dd>43 / 200</dd></div>
                  <div><dt>Max First-Law Residual</dt><dd>7.6&times;10⁻¹⁵</dd></div>
                </dl>
                <div class="st-links"><a href="pnn.html">Periastra PNN →</a><a href="workbench/pinn-checker.html">Live PINN Inspector →</a></div>
              </div>

              <div class="st-layer" data-stack-panel="s3" role="tabpanel" hidden>
                <h3>Physical Isomorphic Perturbation Testing for scientific RLVR.</h3>
                <p>Eliminates reward hacking during HuggingFace TRL <code>GRPOTrainer</code> and Prime Intellect post-training across 9 parametrically infinite continuous-physics environments.</p>
                <dl class="st-inline-stats">
                  <div><dt>Red-Team Bypass</dt><dd>0 / 190</dd></div>
                  <div><dt>Naive Grader Fooled</dt><dd>114 / 190</dd></div>
                  <div><dt>CPU Throughput</dt><dd>448–1,261 /s</dd></div>
                </dl>
                <div class="st-links"><a href="rlvr.html">Periastra RLVR →</a><a href="workbench/rlvr-auditor.html">RLVR Invariance Suite →</a></div>
              </div>

              <div class="st-layer" data-stack-panel="s4" role="tabpanel" hidden>
                <h3>Fail-closed OT advisory control with authoritative PLC interlocks.</h3>
                <p>Periastra CoolOps defaults strictly to <code>READ_ONLY_ADVISORY</code>, enforces 4-tier uncertainty abstention (<code>0.0%</code> false confidence across 10,000 adversarial cases) at <code>3.36 ms</code> P99, and keeps hardware PLC limits strictly authoritative.</p>
                <dl class="st-inline-stats">
                  <div><dt>Qualification Gates</dt><dd>14 / 14 PASS</dd></div>
                  <div><dt>10k Unsafe Writes</dt><dd>0 / 10,000</dd></div>
                  <div><dt>Real-Time P99</dt><dd>3.36 ms</dd></div>
                </dl>
                <div class="st-links"><a href="coolops.html#physicsx-cockpit">CoolOps Cockpit →</a><a href="workbench/bms-auditor.html">BMS Conservation Diagnostics →</a></div>
              </div>

              <div class="st-layer" data-stack-panel="s5" role="tabpanel" hidden>
                <h3>Zero external dependencies, zero data egress, cryptographic receipts.</h3>
                <p>Runs locally in browser RAM via WebCrypto SHA-256 or inside offline OT Linux/Windows infrastructure with SQLite WAL hash-chained ledgers and native Modbus-TCP / DMTF Redfish connectors.</p>
                <dl class="st-inline-stats">
                  <div><dt>Cloud Egress</dt><dd>0 bytes</dd></div>
                  <div><dt>Provenance Ledger</dt><dd>SHA-256 WAL</dd></div>
                  <div><dt>Open Core License</dt><dd>Apache-2.0</dd></div>
                </dl>
                <div class="st-links"><a href="diligence.html">Due-Diligence Room →</a><a href="workbench.html">Offline Workbench →</a></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="st-sec" id="verticals" aria-labelledby="h-vert">
        <div class="wrap">
          <p class="st-kicker">Industries</p>
          <h2 id="h-vert" class="st-h2">Built for safety-critical physical infrastructure.</h2>

          <div class="st-underline-tabs" role="tablist" aria-label="Select industrial vertical">
            <button type="button" role="tab" class="is-active" data-st-vert="v1" aria-selected="true">AI Data Centers &amp; Silicon</button>
            <button type="button" role="tab" data-st-vert="v2" aria-selected="false">Fusion, Cryogenics &amp; EV Energy</button>
            <button type="button" role="tab" data-st-vert="v3" aria-selected="false">Scientific AI Post-Training</button>
          </div>

          <div class="st-vert-body" data-st-vert-panel="v1" role="tabpanel">
            <p class="st-vert-copy">120–180 kW direct-to-chip PG25 liquid-cooled clusters, GB200/GB300 skived cold-plate CHT, 32-Hi HBM4 refresh fold prevention, 180 s N+1 pump failover certification, and IPMVP switchback M&amp;V.</p>
            <div class="st-links"><a href="coolops.html">CoolOps Control Room →</a><a href="workbench/coldplate-designer.html">Cold-Plate Designer →</a><a href="workbench/hbm4-thermal.html">HBM4 Fold Solver →</a></div>
          </div>

          <div class="st-vert-body" data-st-vert-panel="v2" role="tabpanel" hidden>
            <p class="st-vert-copy">Hard-projected neural PDEs for 18–20 K cryogenic gyroid TPMS heat exchangers, 20 T REBCO HTS fusion magnet quench MIITS protection, and EV 21700 4C Arrhenius SEI runaway envelopes.</p>
            <div class="st-links"><a href="pnn.html">Periastra PNN →</a><a href="workbench/hts-quench.html">HTS Quench Simulator →</a><a href="workbench/ev-4c-runaway.html">EV 4C Runaway Simulator →</a></div>
          </div>

          <div class="st-vert-body" data-st-vert-panel="v3" role="tabpanel" hidden>
            <p class="st-vert-copy">Parametrically infinite float64 verification environments for HuggingFace TRL GRPO and Prime Intellect post-training, eliminating scalar reward hacking across continuous physics and industrial engineering.</p>
            <div class="st-links"><a href="rlvr.html">Periastra RLVR →</a><a href="workbench/rlvr-auditor.html">RLVR Invariance Stress-Suite →</a><a href="contact.html?preset=rlvr#inquire">Scope Custom RLVR Suite →</a></div>
          </div>
        </div>
      </section>

      {workbench_directory_band("all-tools")}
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
                "name": "Periastra Offline Engineering Workbench",
                "path": "workbench.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free, zero-upload, browser-native float64 engineering tools for CFD mesh convergence (Roache GCI), OpenFOAM diagnostics, AI liquid-cooling sizing, and neural PDE conservation verification.",
                "languages": ["JavaScript", "Python"],
            }],
        )
        + f'\n  <script defer src="assets/v3/workbench-filter.js?v={v("assets/v3/workbench-filter.js")}"></script>'
        + """
  <style>
    .wb-hero { padding: 5.5rem 0 2.5rem; }
    .wb-kicker { font-family: var(--font-mono); font-size: .68rem; letter-spacing: .2em; text-transform: uppercase; color: var(--px-accent-soft); margin: 0 0 .8rem; }
    .wb-hero-head {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2.5rem;
      margin-bottom: 2.2rem;
    }
    .wb-h1 { font-size: clamp(2.85rem, 6vw, 4.6rem); font-weight: 400; line-height: .98; letter-spacing: -.032em; margin: 0 0 .85rem; color: var(--px-ink); }
    .wb-h1 em { font-style: italic; color: var(--px-accent); }
    .wb-lede { max-width: 58ch; font-size: 1.05rem; line-height: 1.58; color: var(--ink-2); margin: 0; }
    .wb-hero-cta { display: flex; flex-direction: column; align-items: flex-end; gap: .75rem; }
    @media (max-width: 820px) { .wb-hero-cta { align-items: flex-start; } }
    .wb-quiet-link { font-family: var(--font-mono); font-size: .74rem; color: var(--px-accent); text-decoration: none; letter-spacing: .02em; transition: opacity .15s; }
    .wb-quiet-link:hover { opacity: .78; text-decoration: underline; text-underline-offset: 4px; }

    .wb-guarantee {
      display: flex; flex-wrap: wrap; gap: .8rem 2.2rem; align-items: center;
      padding: 1rem 0;
      border-top: 1px solid var(--px-line);
      border-bottom: 1px solid var(--px-line);
      font-family: var(--font-mono); font-size: .71rem; color: var(--px-ok); letter-spacing: .05em;
    }
    .wb-guarantee span { color: var(--ink-3); }

    .wb-toolbar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1rem 1.5rem;
      border-bottom: 1px solid var(--px-line);
      padding-bottom: .9rem;
      margin: 2rem 0 1.25rem;
    }
    .wb-pills { display: flex; flex-wrap: wrap; gap: 1.45rem; }
    .wb-pills button {
      background: none; border: 0; padding: .2rem 0; position: relative;
      color: var(--ink-3); font-family: var(--font-mono); font-size: .74rem; letter-spacing: .02em; cursor: pointer;
      transition: color .18s;
    }
    .wb-pills button:hover { color: var(--px-ink); }
    .wb-pills button:focus { outline: none; box-shadow: none; }
    .wb-pills button:focus-visible { outline: 1.5px solid var(--px-accent); outline-offset: 4px; }
    .wb-pills button.is-active { color: var(--px-ink); }
    .wb-pills button.is-active::after {
      content: ""; position: absolute; left: 0; right: 0; bottom: -15px; height: 2px; background: var(--px-accent);
    }
    .wb-search {
      background: var(--px-input); border: 1px solid var(--px-line-strong); border-radius: 8px; padding: .48rem .78rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .76rem; min-width: 240px; flex: 0 1 300px;
      transition: border-color .15s;
    }
    .wb-search::placeholder { color: var(--ink-3); }
    .wb-search:focus { outline: none; border-color: var(--px-accent); }
    .wb-count { font-family: var(--font-mono); font-size: .71rem; color: var(--ink-3); margin: 0 0 1.4rem; }

    .wb-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.15rem; margin: 0 0 3.5rem; }
    @media (max-width: 820px) { .wb-grid { grid-template-columns: minmax(0, 1fr); } }
    .wb-card {
      background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.4rem 1.5rem;
      display: flex; flex-direction: column; justify-content: space-between; gap: .9rem;
      transition: border-color .18s, transform .18s, background .18s, box-shadow .18s;
    }
    .wb-card.is-live:hover { border-color: var(--px-accent-line); background: var(--px-card-hover); transform: translateY(-2px); }
    .wb-card-top { display: flex; justify-content: space-between; align-items: center; gap: .5rem; }
    .wb-cat { font-family: var(--font-mono); font-size: .65rem; color: var(--px-accent-soft); text-transform: uppercase; letter-spacing: .12em; }
    .wb-dot-live { display: inline-flex; align-items: center; gap: .38rem; font-family: var(--font-mono); font-size: .62rem; color: var(--px-ok); letter-spacing: .06em; }
    .wb-dot-live i { width: 5px; height: 5px; border-radius: 50%; background: var(--px-ok); box-shadow: 0 0 6px var(--px-ok); display: inline-block; }
    .wb-card h2 { margin: .45rem 0 .45rem; font-size: 1.16rem; font-weight: 500; line-height: 1.28; color: var(--px-ink); }
    .wb-card h2 a { color: inherit; text-decoration: none; }
    .wb-card h2 a:hover { color: var(--px-accent); }
    .wb-card p { margin: 0; font-size: .88rem; line-height: 1.58; color: var(--ink-2); }
    .wb-card-foot {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: .6rem;
      padding-top: .8rem; border-top: 1px solid var(--px-line-soft);
    }
    .wb-specs { font-family: var(--font-mono); font-size: .69rem; color: var(--ink-3); margin: 0; }
    .wb-launch { font-family: var(--font-mono); font-size: .74rem; color: var(--px-accent); text-decoration: none; white-space: nowrap; }
    .wb-launch:hover { text-decoration: underline; text-underline-offset: 4px; }

    .wb-foot-sec { padding: 4.5rem 0; border-top: 1px solid var(--px-line); }
    .wb-foot-sec h2 { font-size: clamp(1.5rem, 2.8vw, 2.15rem); font-weight: 400; color: var(--px-ink); margin: 0 0 .65rem; }
  </style>"""
    )

    live_tools = [
        ("Live 3D IDE", "Periastra Studio — 3D Float64 Multiphysics IDE", "studio.html",
         "Interactive zero-upload float64 IDE with 3D hardware-coupled split-curtain simulations, adversarial fault injection, and WebCrypto SHA-256 receipts across GB200 CHT, 16-Hi HBM4, 20 T HTS Quench, and EV 21700 4C.",
         "3D Hardware · WebCrypto SHA-256 · JSON export"),
        ("Adjoint CHT · Topology", "Adjoint topology optimisation of a cold plate", "workbench/adjoint-coldplate-topo.html",
         "Interactive 2D Darcy–Brinkman + Advection–Diffusion CHT PDE with reverse-mode discrete adjoint gradients evolving branching cooling channels with RK4 flow paths, split-curtain comparison vs. straight fins, and interactive hotspot painting.",
         "Discrete Adjoint · RK4 Flow · SVG, CSV & SHA-256"),
        ("General Relativity · VLBI", "Kerr black hole shadow raytracer", "workbench/kerr-shadow-raytracer.html",
         "Float64 RK4 Boyer–Lindquist Kerr null geodesic integrator (a/M ∈ [0, 0.998]) rendering relativistic Doppler-beamed Keplerian plasma, isolated n≥1 photon subrings, Bardeen (1973) critical curve overlay, and 230 GHz Van Cittert–Zernike EHT visibility fringes.",
         "Kerr RK4 · Bardeen Curve · EHT Space-VLBI & SHA-256"),
        ("Silicon · Bifurcation", "HBM4 saddle-node thermal bifurcation solver", "workbench/hbm4-bifurcation-lab.html",
         "Keller bordered pseudo-arclength continuation tracing the full S-curve thermal-runaway manifold across 32-Hi HBM4 TSV stacks, computing Implicit Function Theorem fold sensitivities ∂Q_crit/∂R_TSV & ∂R_TIM, 3D isometric stacked TSV thermal cutaway, and transient runaway ODEs.",
         "Keller S-Curve · Fold IFT · 3D TSV Tower & SHA-256"),
        ("CFD / ASME V&V 20", "Roache 3-grid CFD GCI calculator", "workbench/cfd-gci.html",
         "Celik (2008) / Roache (1998) nonlinear fixed-point solver for general refinement ratios (r21 ≠ r32): computes p, Richardson continuum limit f_ext, GCI_fine %, asymptotic ratio, plot, and direct LaTeX table export.",
         "ASME V&V 20 · Shareable URL · LaTeX export"),
        ("OpenFOAM · Offline", "OpenFOAM residual and convergence log analyzer", "workbench/openfoam-log.html",
         "Load any local log.simpleFoam, log.pimpleFoam, or log.chtMultiRegionFoam locally in browser — plots Ux/Uy/Uz/p_rgh/h residuals on a log10 HiDPI canvas, flags pressure-velocity oscillation or stalling, and recommends fvSolution fixes.",
         "100% local FileReader · SVG & JSON export · Zero upload"),
        ("OpenFOAM · Case builder", "OpenFOAM chtMultiRegionFoam ZIP case generator", "workbench/openfoam-generator.html",
         "Enter cold-plate dimensions, microchannel geometry, coolant (PG25 / DI Water), heat load, and flow rate — computes live Shah–London ΔP, Re, and ΔT and packages a complete runnable 9-file OpenFOAM case ZIP right in browser.",
         "Pure JS PKZIP + CRC-32 · 9 OpenFOAM files · Live preview"),
        ("Data centers · Offline", "BMS liquid-cooling conservation and fouling diagnostics", "workbench/bms-auditor.html",
         "Load a local rack CSV (or load 5 CoolOps presets) to run PG25 First-Law closure, live Alduchov–Eskridge dew-point margin, swapped-RTD / stuck-sensor / flow-loss / °F-bar rejection, Theil–Sen Days-to-Thermal-Wall RUL, and WebCrypto SHA-256 signed JSON export.",
         "100% local FileReader · CoolOps checks · SHA-256 JSON"),
        ("Thermal hardware", "Microchannel cold-plate designer and 2D CAD", "workbench/coldplate-designer.html",
         "Interactive Shah–London (1978) & Gnielinski solver with 1D fin efficiency η_f = tanh(mH)/(mH), Cu-11000 / Si / Al-6061 selection, Tuckerman–Pease benchmark preset, thermal-resistance breakdown, and live parametric 2D CAD SVG + CSV export.",
         "Shah–London · Live 2D CAD SVG · Shareable URL"),
        ("Data centers · Sizing", "AI data-center liquid-cooling N+1 sizer", "workbench/dlc-sizer.html",
         "Select GB200/GB300/MI355X/H200 rack density, rack count, climate hub, coolant, and tariff — computes ASHRAE dew-point floor, CDU N+1 count, manifold ΔP, 180 s pump-trip junction transient, annual free-cooling hours, pPUE, and printable spec sheet.",
         "ASHRAE dew-safe · 180s N+1 transient · Print / PDF"),
        ("AI post-training", "RLVR reward-hacking test bench", "workbench/rlvr-auditor.html",
         "Interactive 8-exploit red-team simulator comparing naive scalar graders (114/190 hacked) vs. 5-gate Physical Isomorphic Perturbation Testing (0/190 hacked) + drop-in Python TRL GRPOTrainer & Prime Intellect verifiers.v1 code generator.",
         "pip install periastra-rlvr · 5-Gate IPT · WebCrypto SHA-256"),
        ("SciML · Conservation", "Neural PDE conservation and divergence inspector", "workbench/pinn-checker.html",
         "Load a local 2D field CSV/JSON (or inspect 4 Soft-PINN / Cryo-TPMS / MHD presets) to measure First-Law enthalpy leak and MAC divergence ||∇·u||_∞, apply Dykstra + Helmholtz–Hodge Π_FVM projection, and export a SHA-256 receipt.",
         "Π_FVM Dykstra · MAC ||∇·u||_∞ · 3-Up Diff Heatmap"),
        ("Uncertainty · UQ", "Split-conformal uncertainty and OOD calibrator", "workbench/conformal-calibrator.html",
         "Load a local model residuals CSV (y_true, y_pred) to compute finite-sample split-conformal quantiles q_{1-α}, empirical vs. nominal coverage curve, Two-Sample KS distribution-shift OOD alerts, LaTeX booktabs table, and SHA-256 receipt.",
         "Vovk/Lei quantile · KS OOD shift · LaTeX & JSON"),
        ("Silicon · 3D memory", "HBM4 coupled electro-thermal runaway solver", "workbench/hbm4-thermal.html",
         "Solves the coupled vertical K-tier HBM4 thermal network with Arrhenius leakage + JEDEC 2^(ΔT/10) refresh feedback, locates the Saddle-Node Thermal Runaway Fold Q_crit via continuation, and plots vertical tier profiles.",
         "Saddle-Node Fold Q_crit · JEDEC 2^(ΔT/10) · Shareable URL"),
        ("Fusion & cryogenics", "20 T REBCO HTS magnet quench simulator", "workbench/hts-quench.html",
         "Float64 RK4 cryogenic quench integrator with NIST copper resistivity ρ_Cu(T, RRR, B), Debye–Einstein specific heat, detection delay, and dump-resistor circuit — computes T_hot (K), MIITS, V_dump, and burnout margin.",
         "RK4 5ms · NIST ρ_Cu(T,B) · CSV & JSON Waveform Export"),
        ("Automotive · EV battery", "EV 21700 4C fast-charge thermal simulator", "workbench/ev-4c-runaway.html",
         "Coupled ECM R0(T, SOC) + First-Law cell thermal balance + Hatchard/Kim Arrhenius SEI exothermic decomposition ODE — computes 10→80% charge time, peak T_cell, max dT/dt, thermal derating vs. runaway onset, and CSV/JSON exports.",
         "ECM + Arrhenius SEI · Thermal Derating · CSV & JSON"),
        ("Aerospace · Orbital", "Symplectic vs. RK4 Kepler orbit propagator", "workbench/kepler-symplectic.html",
         "Live float64 comparison of Störmer–Verlet Symplectic vs. Explicit Euler & RK4 across 5–250 eccentric orbits — verifies angular momentum conservation (< 1e-14) and bounded energy on 2D trajectories.",
         "Velocity Verlet vs RK4 · < 1e-14 |ΔL/L0| · JSON Record"),
        ("ASHRAE · Psychrometrics", "ASHRAE psychrometric and free-cooling chart", "workbench/psychrometric-chart.html",
         "Interactive browser float64 psychrometric chart with ASHRAE A1 recommended polygon, W17–W45 dew-point safety floor, Alduchov–Eskridge saturation curves, Stull wet-bulb isotherms, altitude correction, and 6-hub 365-day climate overlay.",
         "Click-to-probe chart · 6 global climate hubs · JSON export"),
        ("Multiobjective · Pareto", "Cold-plate thermal-hydraulic Pareto optimiser", "workbench/coldplate-pareto.html",
         "Sweeps 288 microchannel geometries via Shah–London/Gnielinski Nu and fin efficiency η_f, extracts the non-dominated Pareto front (min R_th vs. min P_pump) subject to ΔP_max & T_max ≤ 85 °C, and highlights the knee point.",
         "288 geometries · Strict Pareto front · Clickable knee + CSV"),
        ("Bayesian · MCMC", "Bayesian MCMC split-R̂ and ESS diagnostics", "workbench/mcmc-diagnostics.html",
         "Load local multi-chain posterior CSVs (or inspect 4 cosmology & sampling failure presets) to compute Vehtari/Gelman split-R̂, Geyer initial-positive-sequence ESS, MCSE, 95% credible intervals, dual trace+ACF plots, LaTeX booktabs table, and SHA-256 receipt.",
         "Vehtari Split-R̂ · Geyer IPS ESS · LaTeX & JSON"),
        ("Hydraulics · Manifolds", "Liquid-cooling manifold hydraulic balancing solver", "workbench/pipe-network-dp.html",
         "Multi-branch parallel rack manifold Colebrook–White Darcy–Weisbach solver (U-type vs. Z-type headers) quantifying flow maldistribution %, starvation margin, header erosion velocity, orifice balancing trim, and rack-by-rack CSV export.",
         "Colebrook–White · U vs Z headers · CSV export"),
        ("Global TCO · Carbon", "Data-center PUE, WUE, and TCO comparator", "workbench/pue-water-tco.html",
         "Side-by-side 5-year TCO comparator for air-cooled chillers vs. direct liquid cooling across 8 global grid-carbon and tariff hubs — computes pPUE, WUE, Scope 2 CO₂ avoided, payback years, shareable URL & Print/PDF sheet.",
         "8 Global Climate/Grid Hubs · 5-Yr TCO · Print / PDF"),
        ("Hydraulics · Ride-through", "Cooling-loop surge tank and buffer sizer", "workbench/buffer-tank-sizer.html",
         "Transient enthalpy capacity & coast-down solver sizing insulated PG25/Water buffer vessels for 60–300 s chiller/CDU restart windows under N, N+1, and 2N topologies — computes ASME vessel dimensions, slab loading, bladder expansion volume, and 85 °C GPU trip margin.",
         "Float64 Coast-Down ODE · N+1 / 2N Geometry · CSV & SHA-256"),
        ("Heat transfer · ε–NTU", "Brazed-plate CDU heat exchanger ε–NTU solver", "workbench/cdu-hx-ntu.html",
         "Counter-flow Kays–London ε–NTU & LMTD solver for 1–2 MW secondary-to-facility brazed-plate heat exchangers — resolves axial temperature distributions T(x/L), fouling-resistance degradation R_f, approach-temperature margin, and LaTeX booktabs summary.",
         "ε–NTU / LMTD · Axial Profile · LaTeX & SHA-256"),
        ("Hydraulics · Turbomachinery", "Centrifugal CDU pump curve and NPSH solver", "workbench/pump-curve-vfd.html",
         "Parallel-pump vs. parabolic system intersection solver applying Hydraulic Institute affinity laws (Q ∝ N, H ∝ N², P ∝ N³), comparing VFD power against discharge-valve throttling, and computing Magnus–Tetens vapor pressure & Thoma NPSH_a − NPSH_r cavitation margin.",
         "Affinity Laws · VFD vs. Valve · LaTeX, CSV & SHA-256"),
        ("Electronics packaging · 3D CHT", "GPU thermal stack-up and Laplace spreading solver", "workbench/thermal-tim-stackup.html",
         "3D rectangular Fourier-cosine Laplace spreading and TIM voiding stack-up solver (Si die, TIM1, Cu IHS lid, TIM2, cold-plate base, microchannel convection) with Halton quasi-Monte Carlo +/-3-sigma P95/P99 junction bounds, thickness optimum, LaTeX & SHA-256.",
         "3D Laplace Spreading · QMC +/-3σ P95 · LaTeX & SHA-256"),
        ("Numerical PDEs · Stability", "Crank–Nicolson vs. FTCS diffusion stability solver", "workbench/heat-equation-cn.html",
         "Parabolic diffusion solver comparing Crank–Nicolson, Backward Euler, and Explicit FTCS against Fourier eigenseries across Fo ∈ [0.1, 2.5] — plots |G(κΔx)| amplification spectra, 2-grid convergence order p_obs, and LaTeX convergence tables.",
         "Thomas Tridiagonal · Von Neumann |G(κΔx)| · LaTeX & SHA-256"),
        ("CFD · Finite volume", "1D convection-diffusion FVM Peclet and TVD lab", "workbench/fvm-upwind-peclet.html",
         "Patankar analytical solution vs. Central-Differencing, First-Order Upwind, Hybrid, and TVD van-Leer/Minmod/Superbee MUSCL FVM schemes across grid Peclet numbers Pe_Δ, verifying Scarborough positivity and flux closure.",
         "Scarborough Bound · TVD MUSCL · LaTeX, CSV & SHA-256"),
        ("Phase change · Moving boundary", "1D Neumann–Stefan phase-change PCM solver", "workbench/stefan-phase-change.html",
         "Two-phase Neumann–Stefan analytical moving-boundary error-function solver paired with a First-Law conservative FVM enthalpy integrator for paraffin, gallium, and ice thermal capacitors.",
         "2-Phase Neumann λ · FVM Enthalpy · LaTeX & SHA-256"),
        ("Buoyancy & fin arrays", "Natural convection cavity and fin-array solver", "workbench/natural-convection-ra.html",
         "Rayleigh–Prandtl–Nusselt solver unifying Churchill–Chu vertical plates, Bar-Cohen–Rohsenow / Elenbaas fin-spacing optimization S_opt, and MacGregor–Emery enclosed fluid cavities across laminar-to-turbulent transition.",
         "Churchill–Chu · Elenbaas S_opt · LaTeX & SHA-256"),
        ("Kinetic CFD · Lattice Boltzmann", "D2Q9 BGK/TRT Poiseuille and slip flow lab", "workbench/lbm-poiseuille-d2q9.html",
         "Client-side float64 D2Q9 Lattice-Boltzmann microchannel solver comparing single-relaxation BGK against Ginzburg TRT (Λ=3/16) and Maxwell specular slip against Navier–Stokes Poiseuille flow (Cf·Re = 24).",
         "D2Q9 Guo Forcing · TRT Λ=3/16 · LaTeX & SHA-256"),
        ("Quantum dynamics · Spectral", "1D split-operator Fourier Schrödinger wavepacket lab", "workbench/schrodinger-splitstep.html",
         "Pure browser float64 unitary Strang-split FFT propagator evaluating Gaussian wavepacket tunneling across rectangular, resonant double-barrier, and Eckart potentials alongside coherent harmonic oscillator Ehrenfest trajectories.",
         "Unitary FFT |‖ψ‖²−1|<1e-13 · T(E) Analytical · LaTeX & SHA-256"),
        ("Gas dynamics · Riemann Euler", "1D Euler gas-dynamics Sod shock-tube solver", "workbench/shock-tube-sod.html",
         "Newton–Raphson Rankine–Hugoniot Riemann solver paired with 2nd-order MUSCL-HLLC (van Leer) and Rusanov conservative FVM Euler integrators resolving shocks, contacts, and rarefaction fans.",
         "Riemann · MUSCL-HLLC · LaTeX, CSV & SHA-256"),
        ("Structural FEM · Mechanics", "1D Hermite FEM Euler–Bernoulli beam solver", "workbench/fem-euler-bernoulli.html",
         "C¹ cubic Hermite finite-element stiffness and consistent geometric-stiffness solver computing static deflection, bending moment, shear force, and Euler critical buckling eigenmodes across cantilever, clamped, and stepped beams.",
         "Cholesky + Jacobi Eigen · ~1e-13 Static · LaTeX & SHA-256"),
        ("Executive diligence", "Technical dossier and receipt verifier", "diligence.html",
         "Single executive URL uniting CoolOps, PNN, RLVR, and Guard with empirical verification ledgers, live in-browser WebCrypto SHA-256 receipt verifier, downloadable packs, and direct NDA, pilot, or advisory scoping.",
         "4 Open-Source Engines · Live SHA-256 Verifier · 1-Page PDF"),
        ("AI data centers", "CoolOps 3D CAD and OT studio", "coolops.html",
         "Interactive 149-solid WebGL PBR cold plate, 10,000-case adversarial qualification explorer (Tests A–J), live Modbus-TCP/SQLite WAL fault lab, 1,000-trial Monte Carlo, and 5×5 OLS switchback IPMVP M&V.",
         "WebGL PBR · 14/14 Qualification Gates · 3.36 ms P99"),
        ("Conserved SciML", "Periastra PNN — projected neural PDE workbench", "pnn.html",
         "Live browser comparison of unprojected Soft-PINN vs. Hard Conservation Projection (Π_FVM) with split-conformal escalation across cold plates, 3D-HBM4, EV 4C, and HTS fusion quench.",
         "0/200 false clears · 7.6e-15 closure · PyTorch/CLI"),
    ]

    queued_tools = []

    def _tool_cats(cat, href):
        c = (cat + " " + href).lower()
        tags = []
        if any(k in c for k in ("data center", "thermal", "ashrae", "pareto", "hbm4", "coolops", "bms", "dlc", "coldplate", "hydraulics", "heat transfer", "tco", "phase change", "buoyancy", "packaging", "pump", "buffer", "pipe", "cdu", "stefan", "natural", "adjoint")):
            tags.append("thermal")
        if any(k in c for k in ("cfd", "openfoam", "gci", "fvm", "finite volume", "peclet", "lbm", "lattice", "kinetic", "euler", "shock", "riemann", "gas dynamics", "adjoint")):
            tags.append("cfd")
        if any(k in c for k in ("sciml", "pinn", "rlvr", "conformal", "uncertainty", "pnn", "numerical pde", "crank", "spectral", "bayesian", "mcmc", "adjoint")):
            tags.append("sciml")
        if any(k in c for k in ("fusion", "hts", "ev", "kepler", "aerospace", "automotive", "quantum", "schrodinger", "structural", "fem", "beam", "relativity", "kerr", "eht")):
            tags.append("frontier")
        if any(k in c for k in ("studio", "diligence")):
            tags.append("exec")
        return " ".join(tags) or "thermal"

    live_cards = "".join(
        f"""<article class="wb-card is-live" data-wb-card data-wb-cats="{_tool_cats(cat, href)}" data-wb-text="{e(cat + ' ' + title + ' ' + desc + ' ' + spec)}">
          <div>
            <div class="wb-card-top"><span class="wb-cat">{e(cat)}</span><span class="wb-dot-live"><i aria-hidden="true"></i>LIVE</span></div>
            <h2><a href="{href}">{e(title)}</a></h2>
            <p>{e(desc)}</p>
          </div>
          <div class="wb-card-foot">
            <p class="wb-specs">{e(spec)}</p>
            <a class="wb-launch" href="{href}">Launch →</a>
          </div>
        </article>"""
        for cat, title, href, desc, spec in live_tools
    )

    body = f"""
    <section class="wb-hero">
      <div class="wrap">
        <div class="wb-hero-head">
          <div>
            <p class="wb-kicker">Periastra Workbench</p>
            <h1 class="wb-h1">{len(live_tools)} Solvers. <em>Zero Upload.</em></h1>
            <p class="wb-lede">Pure client-side <code>float64</code> calculators, CFD &amp; OpenFOAM diagnostics, hydraulic sizers, and scientific AI verifiers running locally in browser memory.</p>
          </div>
          <div class="wb-hero-cta">
            <div class="actions" style="margin:0">
              <a class="btn btn-primary" href="studio.html">Launch Studio IDE</a>
              <a class="btn" href="lab.html">Periastra Labs</a>
            </div>
            <a class="wb-quiet-link" href="diligence.html">3-Minute Technical Due Diligence →</a>
          </div>
        </div>
        <div class="wb-guarantee">
          <strong>Local execution guarantee</strong>
          <span>Zero server upload</span>
          <span>Zero external CDN</span>
          <span>WebCrypto SHA-256 &amp; LaTeX exports</span>
        </div>
      </div>
    </section>

    <section id="live-tools" style="padding:0 0 1rem" data-wb-directory>
      <div class="wrap">
        <div class="wb-toolbar">
          <div class="wb-pills" role="group" aria-label="Filter workbench tools by discipline">
            <button type="button" class="is-active" data-wb-cat="all" aria-pressed="true">All ({len(live_tools)})</button>
            <button type="button" data-wb-cat="thermal" aria-pressed="false">AI Data Centers &amp; Thermal</button>
            <button type="button" data-wb-cat="cfd" aria-pressed="false">CFD &amp; OpenFOAM</button>
            <button type="button" data-wb-cat="sciml" aria-pressed="false">SciML, RLVR &amp; UQ</button>
            <button type="button" data-wb-cat="frontier" aria-pressed="false">Fusion, EV &amp; Quantum</button>
            <button type="button" data-wb-cat="exec" aria-pressed="false">Studio &amp; Diligence</button>
          </div>
          <label for="wb-search" class="sr-only">Filter workbench tools by keyword</label>
          <input id="wb-search" class="wb-search" type="search" placeholder="Search OpenFOAM, LBM, Schrödinger, HBM4… (/)">
        </div>
        <p id="wb-count" class="wb-count" aria-live="polite">Showing {len(live_tools)} of {len(live_tools)} live float64 tools &amp; studios</p>
        <div class="wb-grid">{live_cards}</div>
        <div id="wb-empty" class="wb-card" hidden style="text-align:center;margin-bottom:2rem">
          <p>No tools matched that filter.</p>
          <div class="actions" style="justify-content:center"><button type="button" class="btn btn-primary" id="wb-reset">Reset Filter</button></div>
        </div>
      </div>
    </section>

    <section class="wb-foot-sec" id="autopilot-queue">
      <div class="wrap">
        <p class="wb-kicker">On-premise deployment</p>
        <h2>Need a bespoke browser or Python verifier?</h2>
        <p class="wb-lede" style="margin-bottom:1.5rem">All {len(live_tools)} offline workbench tools run locally in your browser. Reach out for custom OpenFOAM/ANSYS automation, conserved PNN surrogates, or technical due diligence.</p>
        <div class="actions">
          <a class="btn btn-primary" href="diligence.html">Technical Due-Diligence Room →</a>
          <a class="btn" href="contact.html?preset=audit#inquire">Scope Custom Engineering Tool</a>
          <a class="btn" href="studio.html">Open Periastra Studio</a>
        </div>
      </div>
    </section>"""

    page(
        "workbench.html",
        body,
        title="Offline Engineering Tools Workbench | Periastra Labs",
        description=f"Free zero-upload float64 browser engineering tools ({len(live_tools)} live): Periastra Studio 3D IDE, Roache 3-Grid CFD GCI, OpenFOAM diagnostics, Lattice-Boltzmann D2Q9, Schrödinger FFT, and AI liquid-cooling calculators.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )



WORKBENCH_TOOL_META = {
    "workbench/cfd-gci.html": (
        "Roache 3-grid CFD GCI calculator",
        "Assumes monotonic convergence in the asymptotic range on three systematically refined grids (r21, r32 > 1.05). Oscillatory convergence, boundary-condition changes between grids, and non-uniform mesh stretching are outside the ASME V&V 20 fixed-point GCI formula.",
    ),
    "workbench/openfoam-log.html": (
        "OpenFOAM residual and convergence log analyzer",
        "Parses standard OpenFOAM text residual lines (Solving for <field>) in client memory. Residual drops alone do not prove mesh independence or physical accuracy; monitor integral quantities such as drag, pressure drop, and bulk heat balance alongside solver residuals.",
    ),
    "workbench/openfoam-generator.html": (
        "OpenFOAM chtMultiRegionFoam ZIP case generator",
        "Generates a single-phase, laminar-or-kOmegaSST conjugate heat transfer starter template with constant thermophysical properties evaluated at the mean fluid temperature. Geometry is a straight rectangular microchannel array without manifold headers, contact resistance layers, or boiling.",
    ),
    "workbench/bms-auditor.html": (
        "BMS liquid-cooling conservation and fouling diagnostics",
        "Checks steady-state bulk enthalpy balance (Q = m_dot * c_p * dT) using PG25 or water property fits and flags gross sensor faults, swapped RTDs, and fouling drift. Assumes single-phase flow, uniform mixing at bulk RTDs, and no unmeasured bypass branches.",
    ),
    "workbench/coldplate-designer.html": (
        "Microchannel cold-plate designer and 2D CAD",
        "Uses 1D fully developed Shah-London laminar or Gnielinski turbulent Nusselt correlations, 1D straight-fin efficiency, and Darcy-Weisbach friction with constant fluid properties at bulk mean temperature. Excludes 3D spreading, inlet/outlet plenum maldistribution, and two-phase boiling.",
    ),
    "workbench/dlc-sizer.html": (
        "AI data-center liquid-cooling N+1 sizer",
        "Uses lumped rack-level thermal balances, ASHRAE W-class dew-point bounds, and a 0D lumped-capacitance 180 s pump-trip coast-down ODE. Excludes pipe-network spatial transients, site-specific utility demand charges, and mechanical chiller surge curves.",
    ),
    "workbench/rlvr-auditor.html": (
        "RLVR reward-hacking test bench",
        "Simulates eight exploit patterns in the browser to illustrate how naive scalar graders fail compared with five-gate AST, conservation, and isomorphic perturbation checks. Production post-training runs require the isolated Python runtime in periastra-rlvr.",
    ),
    "workbench/pinn-checker.html": (
        "Neural PDE conservation and divergence inspector",
        "Operates on 2D structured grids in float64 using discrete divergence on a staggered MAC grid and global enthalpy projection. Projection restores discrete linear invariants but does not recover missing sub-grid physics or validate out-of-distribution boundary conditions.",
    ),
    "workbench/conformal-calibrator.html": (
        "Split-conformal uncertainty and OOD calibrator",
        "Finite-sample split-conformal coverage guarantees assume exchangeability between calibration and test residuals. Under covariate or concept shift, empirical coverage can drop below 1 - alpha even when the two-sample KS statistic has not yet crossed its threshold.",
    ),
    "workbench/hbm4-thermal.html": (
        "HBM4 coupled electro-thermal runaway solver",
        "Solves a 1D vertical lumped K-tier thermal resistance network with exponential Arrhenius leakage and JEDEC refresh scaling. Neglects lateral in-plane heat spreading, package warpage, and transient power-gating dynamics.",
    ),
    "workbench/hts-quench.html": (
        "20 T REBCO HTS magnet quench simulator",
        "Integrates a 0D adiabatic hot-spot energy balance with NIST copper magnetoresistance and Debye heat capacity during an L/R dump. Omits 1D/3D normal-zone propagation, helium cryogen boiling heat transfer, and inter-turn inductive coupling.",
    ),
    "workbench/ev-4c-runaway.html": (
        "EV 21700 4C fast-charge thermal simulator",
        "Uses a 0D lumped cylindrical cell model coupling an equivalent-circuit internal resistance R0(T, SOC) with single-step Hatchard/Kim Arrhenius SEI heat generation. Omits radial core-to-surface temperature gradients, lithium plating kinetics, and venting.",
    ),
    "workbench/kepler-symplectic.html": (
        "Symplectic vs. RK4 Kepler orbit propagator",
        "Solves the planar 2D Newtonian two-body point-mass problem in dimensionless units (GM = 1) with fixed time step dt. Omits J2 oblateness, atmospheric drag, third-body perturbations, and relativistic precession.",
    ),
    "workbench/psychrometric-chart.html": (
        "ASHRAE psychrometric and free-cooling chart",
        "Computes moist-air properties from the Alduchov-Eskridge saturation vapor pressure fit and the Stull wet-bulb approximation at fixed barometric pressure. Assumes ideal-gas dry air and water vapor; not a substitute for site-measured TMY3 hourly weather files.",
    ),
    "workbench/coldplate-pareto.html": (
        "Cold-plate thermal-hydraulic Pareto optimiser",
        "Sweeps a fixed 288-point discrete grid of straight microchannel widths, heights, and flow rates using 1D Shah-London/Gnielinski correlations and constant bulk fluid properties. Excludes 3D manifold losses, manufacturing tolerances, and two-phase dryout.",
    ),
    "workbench/mcmc-diagnostics.html": (
        "Bayesian MCMC split-Rhat and ESS diagnostics",
        "Computes split-Rhat, Geyer initial-positive-sequence ESS, and Monte Carlo standard error from user-supplied chain draws. Diagnostic convergence is necessary but not sufficient: multi-modal posteriors with unvisited modes can still report Rhat near 1.0.",
    ),
    "workbench/pipe-network-dp.html": (
        "Liquid-cooling manifold hydraulic balancing solver",
        "Solves steady incompressible isothermal flow through parallel rack branches using Colebrook-White Darcy-Weisbach friction and lumped header K-factors. Omits elevation head variations, valve cavitation, and dynamic water-hammer transients.",
    ),
    "workbench/pue-water-tco.html": (
        "Data-center PUE, WUE, and TCO comparator",
        "Planning-level annualised model comparing fixed reference air-cooled and direct-liquid architectures across eight representative climate and tariff hubs. Excludes site construction capex, utility demand-charge ratchets, and measured facility PUE telemetry.",
    ),
    "workbench/buffer-tank-sizer.html": (
        "Cooling-loop surge tank and buffer sizer",
        "Models the buffer vessel as a well-mixed 0D thermal mass (ideal stratification efficiency factor) during a constant-load chiller outage with constant PG25 or water specific heat. Omits thermal stratification plumes, piping inertia, and chiller ramp-back curves.",
    ),
    "workbench/cdu-hx-ntu.html": (
        "Brazed-plate CDU heat exchanger e-NTU solver",
        "Assumes steady-state 1D pure counter-flow, constant specific heats, uniform overall heat-transfer coefficient U, and negligible axial conduction or ambient heat loss. Maldistribution across plates and phase change are excluded.",
    ),
    "workbench/pump-curve-vfd.html": (
        "Centrifugal CDU pump curve and NPSH solver",
        "Uses a quadratic H-Q pump curve, Hydraulic Institute affinity laws (Q ~ N, H ~ N^2, P ~ N^3) at constant efficiency, and Magnus-Tetens water vapor pressure. Omits VFD inverter losses, motor slip, and suction-pipe transient pressure pulsations.",
    ),
    "workbench/thermal-tim-stackup.html": (
        "GPU thermal stack-up and Laplace spreading solver",
        "Combines 1D series stack-up resistances with a truncated 3D rectangular Fourier-cosine Laplace spreading solution assuming uniform isothermal convective sink and linear conductivity. Neglects solder reflow voids at edges and temperature-dependent silicon conductivity.",
    ),
    "workbench/heat-equation-cn.html": (
        "Crank-Nicolson vs. FTCS diffusion stability solver",
        "Solves the 1D linear constant-diffusivity heat equation on a uniform grid with fixed Dirichlet boundary conditions. Nonlinear conductivity k(T), multi-dimensional coupling, and Neumann/Robin boundary layers are omitted.",
    ),
    "workbench/fvm-upwind-peclet.html": (
        "1D convection-diffusion FVM Peclet and TVD lab",
        "Solves steady 1D constant-velocity, constant-diffusivity scalar transport on a uniform finite-volume mesh with fixed Dirichlet endpoints. Time-dependent advection, variable velocity fields, and multi-dimensional cross-wind diffusion are excluded.",
    ),
    "workbench/stefan-phase-change.html": (
        "1D Neumann-Stefan phase-change PCM solver",
        "Compares the 1D semi-infinite sharp-interface analytical Neumann-Stefan solution against a finite-domain 1D enthalpy FVM scheme with constant phase properties. Excludes melt natural convection, density-driven volume expansion, and mushy-zone subcooling.",
    ),
    "workbench/natural-convection-ra.html": (
        "Natural convection cavity and fin-array solver",
        "Applies empirical Nusselt correlations (Churchill-Chu, Bar-Cohen-Rohsenow Elenbaas, MacGregor-Emery) using air or fluid properties at film temperature under the Boussinesq approximation. Excludes thermal radiation, mixed-convection drafts, and 3D end effects.",
    ),
    "workbench/lbm-poiseuille-d2q9.html": (
        "D2Q9 BGK/TRT Poiseuille and slip flow lab",
        "Simulates 2D steady incompressible low-Mach (Ma << 1) channel flow on a small D2Q9 lattice using Guo body forcing and bounce-back/specular walls. Compressibility errors scale as O(Ma^2), and high-Knudsen rarefaction beyond first-order Maxwell slip is not captured.",
    ),
    "workbench/schrodinger-splitstep.html": (
        "1D split-operator Fourier Schrodinger wavepacket lab",
        "Integrates the 1D non-relativistic time-dependent Schrodinger equation on a periodic FFT domain (N = 256-512) with second-order Strang splitting. Wrap-around reflections occur if the wavepacket reaches the domain boundaries; spin and relativistic terms are omitted.",
    ),
    "workbench/shock-tube-sod.html": (
        "1D Euler gas-dynamics Sod shock-tube solver",
        "Solves the 1D inviscid ideal-gas Euler equations (constant gamma) on a uniform finite-volume grid with MUSCL-HLLC or Rusanov fluxes. Neglects physical viscosity, heat conduction, real-gas dissociation, and multi-dimensional shock-boundary-layer interaction.",
    ),
    "workbench/fem-euler-bernoulli.html": (
        "1D Hermite FEM Euler-Bernoulli beam solver",
        "Uses small-deflection linear Euler-Bernoulli beam theory with C1 cubic Hermite elements and consistent geometric stiffness for linear eigenvalue buckling. Neglects Timoshenko transverse shear deformation, rotary inertia, and post-buckling geometric nonlinearity.",
    ),
    "workbench/adjoint-coldplate-topo.html": (
        "Adjoint topology optimisation of a cold plate",
        "Solves a 2D steady Darcy-Brinkman porous-medium flow coupled to an upwind advection-diffusion thermal equation on a coarse 24x24 to 40x40 grid with constant fluid properties. Omits 3D out-of-plane conduction, turbulence, and manufacturing overhang constraints.",
    ),
    "workbench/kerr-shadow-raytracer.html": (
        "Kerr black hole shadow raytracer",
        "Integrates vacuum Boyer-Lindquist null geodesics in Mino time using fixed-step RK4 on a low-resolution browser pixel grid with a thin equatorial disk and an illustrative power-law emissivity profile. Omits full GRMHD radiative transfer, synchrotron polarization, and optically thick scattering.",
    ),
    "workbench/hbm4-bifurcation-lab.html": (
        "HBM4 saddle-node thermal bifurcation solver",
        "Applies Keller pseudo-arclength continuation to a 1D lumped vertical K-tier TSV thermal resistance network with exponential leakage and JEDEC refresh heating. Omits 3D lateral die hotspots, micro-bump spatial variation, and transient package capacitance during continuation.",
    ),
}


def _wb_page(path, body, *, title, description, active="workbench", og_image="assets/og-periastra.png", extra=""):
    import re as _re
    short_title, assumptions = WORKBENCH_TOOL_META[path]
    # Replace the first <h1>...</h1> with the concise sentence-case title (<= 8 words)
    body = _re.sub(r"<h1([^>]*)>.*?</h1>", lambda m: f"<h1{m.group(1)}>{e(short_title)}</h1>", body, count=1, flags=_re.S)
    assumptions_html = (
        '\n    <section class="wrap" style="padding:0 0 2.5rem" aria-labelledby="assumptions-h">'
        '<div style="border-top:1px solid var(--px-line);padding-top:1.25rem;max-width:74ch">'
        '<h2 id="assumptions-h" style="font-size:1rem;margin:0 0 .45rem;color:var(--px-ink)">Assumptions and limits</h2>'
        f'<p style="font-size:.88rem;line-height:1.62;color:var(--ink-2);margin:0">{e(assumptions)}</p>'
        '</div></section>'
    )
    body = body + assumptions_html
    # Also ensure JSON-LD software name matches short_title cleanly
    extra = _re.sub(r'"name":\s*"[^"]+"', f'"name": "{short_title}"', extra, count=1)
    return page(path, body, title=f"{short_title} | Periastra Workbench", description=description, active=active, og_image=og_image, extra=extra)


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
    .gci-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .gci-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.1rem 0 1.25rem; }
    .gci-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .gci-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .gci-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.25rem; align-items: start; }
    @media (max-width: 900px) { .gci-grid { grid-template-columns: minmax(0, 1fr); } }
    .gci-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.1rem 1.2rem; }
    .gci-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem .75rem; }
    .gci-fields label { display: flex; flex-direction: column; gap: .25rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .gci-fields input, .gci-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .44rem .55rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%;
    }
    .gci-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .6rem; margin-bottom: .9rem; }
    @media (max-width: 640px) { .gci-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .gci-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .55rem .68rem; }
    .gci-kpis dt { font-family: var(--font-mono); font-size: .64rem; color: var(--ink-3); text-transform: uppercase; }
    .gci-kpis dd { margin: .2rem 0 0; font-family: var(--font-mono); font-size: .92rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .gci-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .95rem; }
    .gci-cv-wrap canvas { width: 100%; display: block; }
    .gci-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .3); border-radius: 8px; padding: .8rem .9rem; font-family: var(--font-mono); font-size: .73rem; line-height: 1.5; color: var(--px-ink); overflow-x: auto; margin: 0; }
    .gci-err { background: rgba(248, 113, 113, .14); border: 1px solid rgba(248, 113, 113, .45); color: var(--px-warn); border-radius: 8px; padding: .6rem .8rem; font-family: var(--font-mono); font-size: .76rem; margin-bottom: .8rem; }
  </style>"""
    )

    body = """
    <section class="gci-wrap" data-gci-tool>
      <div class="wrap">
        <p class="gci-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · ASME V&amp;V 20 · roache (1998)</p>
        <h1 style="margin:0 0 .55rem">Roache 3-Grid CFD GCI &amp; LaTeX Generator</h1>
        <p class="lede" style="max-width:74ch">Solves the exact <strong>Celik et al. (2008) / Roache (1998)</strong> nonlinear fixed-point equation for general non-constant grid refinement ratios (<code>r21 &ne; r32</code>) in browser <code>float64</code>. Outputs observed order <code>p</code>, Richardson continuum limit <code>f_ext</code>, fine/medium GCI %, asymptotic range check, convergence plot, and direct publication-ready LaTeX export.</p>

        <div class="gci-presets" role="group" aria-label="Load verified CFD mesh independence presets">
          <button type="button" class="is-active" data-gci-preset="gb200_cht">Periastra GB200 3D CHT</button>
          <button type="button" data-gci-preset="asme_celik">ASME V&amp;V 20 / Celik (2008) Table 1</button>
          <button type="button" data-gci-preset="ns_microchannel">MAC Navier–Stokes Cold Plate</button>
          <button type="button" data-gci-preset="airfoil_cd">NACA 0012 RANS C_D</button>
        </div>

        <div id="gci-error" class="gci-err" hidden></div>

        <div class="gci-grid">
          <div class="gci-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Mesh &amp; Solution Inputs</h2>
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
              <div><dt>Observed Order p</dt><dd id="gci-out-p" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Richardson f_ext (h→0)</dt><dd id="gci-out-ext">—</dd></div>
              <div><dt>Fine-Grid GCI_fine</dt><dd id="gci-out-fine" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Medium-Grid GCI_med</dt><dd id="gci-out-med">—</dd></div>
              <div><dt>Asymptotic Ratio (≈1)</dt><dd id="gci-out-asymp">—</dd></div>
            </dl>
            <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-2);margin:0 0 .65rem">Convergence Classification: <strong id="gci-out-type" style="color:var(--px-ink)">—</strong></p>

            <div class="gci-cv-wrap">
              <canvas id="gci-cv" width="600" height="240" aria-label="Roache 3-grid CFD convergence plot with Richardson continuum extrapolation"></canvas>
            </div>

            <h3 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .45rem">Publication-Ready LaTeX Table (booktabs)</h3>
            <pre id="gci-latex" class="gci-pre"></pre>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/cfd-gci.html",
        body,
        title="Roache 3-Grid CFD GCI & LaTeX Calculator | Periastra Workbench",
        description="Free browser-native float64 ASME V&V 20 / Roache (1998) 3-grid CFD mesh independence calculator with Richardson extrapolation, convergence plot, and LaTeX table generator.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_openfoam_log():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline OpenFOAM Residual & Convergence Log Analyzer",
                "path": "workbench/openfoam-log.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser-local parser for OpenFOAM solver logs (log.simpleFoam, log.pimpleFoam, log.chtMultiRegionFoam) with log10 residual plotting, pressure-velocity oscillation detection, fvSolution tuning advice, and SVG/JSON export.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-openfoam-log.js?v={v("assets/v3/tool-openfoam-log.js")}"></script>'
        + """
  <style>
    .of-wrap { padding: 4.2rem 0 3.5rem; }
    .of-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .of-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .of-presets button, .of-pills button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .of-presets button.is-active, .of-pills button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .of-grid { display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 900px) { .of-grid { grid-template-columns: minmax(0, 1fr); } }
    .of-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.1rem 1.2rem; min-width: 0; }
    .of-drop {
      border: 1.5px dashed var(--px-line-strong); border-radius: 10px; padding: 1.2rem 1rem; text-align: center;
      background: var(--px-input); transition: border-color .16s, background .16s; margin-bottom: .9rem;
    }
    .of-drop.is-drag { border-color: var(--px-ok); background: rgba(87, 191, 161, .09); }
    .of-drop p { margin: 0 0 .55rem; font-size: .84rem; color: var(--ink-2); }
    .of-drop input[type=file] { max-width: 100%; font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); }
    .of-fname { font-family: var(--font-mono); font-size: .7rem; color: var(--px-ok); margin: .45rem 0 0; word-break: break-word; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .of-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .of-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .of-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .52rem .65rem; }
    .of-kpis dt { font-family: var(--font-mono); font-size: .63rem; color: var(--ink-3); text-transform: uppercase; }
    .of-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .9rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .of-pills { display: flex; flex-wrap: wrap; gap: .4rem; margin-bottom: .75rem; }
    .of-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .95rem; }
    .of-cv-wrap canvas { width: 100%; display: block; }
    .of-advice { margin: .45rem 0 0; padding-left: 1.15rem; color: var(--ink-2); font-size: .85rem; line-height: 1.55; }
    .of-advice li { margin-bottom: .4rem; }
  </style>"""
    )

    body = """
    <section class="of-wrap" data-of-log-tool>
      <div class="wrap">
        <p class="of-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · OPENFOAM · ZERO-upload parser</p>
        <h1 style="margin:0 0 .55rem">OpenFOAM Residual &amp; Convergence Log Analyzer</h1>
        <p class="lede" style="max-width:74ch">Drop any raw <code>log.simpleFoam</code>, <code>log.pimpleFoam</code>, or <code>log.chtMultiRegionFoam</code> file directly into your browser. Parses Initial/Final residuals and global continuity errors 100% locally via <code>FileReader</code>, detects pressure–velocity oscillations or stalled plateaus, recommends <code>fvSolution</code> fixes, and exports vector SVG + JSON diagnostic records.</p>

        <div class="of-presets" role="group" aria-label="Load synthetic OpenFOAM solver log presets">
          <button type="button" class="is-active" data-of-preset="converged">Preset: Converged CHT (&lt; 1e-6)</button>
          <button type="button" data-of-preset="oscillating">Preset: Oscillating p_rgh–U Coupling</button>
          <button type="button" data-of-preset="stalled">Preset: Stalled Plateau + Continuity Drift</button>
        </div>

        <div class="of-grid">
          <div class="of-card">
            <h2 style="font-size:1rem;margin:0 0 .75rem;color:var(--px-ink)">Local Log Dropzone (Offline)</h2>
            <div id="of-drop" class="of-drop">
              <p>Select a local OpenFOAM solver log file for client-side evaluation.</p>
              <label for="of-file" class="sr-only">Choose local OpenFOAM log file</label>
              <input id="of-file" type="file" accept=".log,.txt,*">
              <p id="of-filename" class="of-fname">Sample: Converged chtMultiRegionFoam (160 iters)</p>
            </div>

            <div id="of-status-badge" class="of-pill is-ok">Converged · residuals &lt; 1e-4</div>

            <h3 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:.4rem 0 .25rem">Diagnostic &amp; fvSolution Guidance</h3>
            <ul id="of-advice" class="of-advice"></ul>

            <div class="actions" style="margin-top:1.05rem">
              <button type="button" class="btn btn-primary" id="of-export-svg">Export SVG Plot</button>
              <button type="button" class="btn" id="of-export-json">Export Verification JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="openfoam-generator.html">OpenFOAM Case ZIP Generator →</a>
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI →</a>
            </div>
          </div>

          <div class="of-card">
            <dl class="of-kpis">
              <div><dt>Solved Fields</dt><dd id="of-out-fields">—</dd></div>
              <div><dt>Parsed Lines</dt><dd id="of-out-lines">—</dd></div>
              <div><dt>Worst Final Init</dt><dd id="of-out-worst" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Max Global Cont.</dt><dd id="of-out-cont">—</dd></div>
            </dl>

            <h2 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .45rem">Toggle Plotted Fields</h2>
            <div id="of-field-pills" class="of-pills" role="group" aria-label="Toggle solved fields on residual chart"></div>

            <div class="of-cv-wrap">
              <canvas id="of-cv" width="640" height="285" aria-label="Log-scale OpenFOAM initial residuals plotted against solver iteration or physical time"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:0">Local execution · Parses <code>Solving for &lt;field&gt;, Initial residual = ...</code> and <code>time step continuity errors</code> strictly in client RAM. Nothing leaves your workstation.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/openfoam-log.html",
        body,
        title="OpenFOAM Residual & Convergence Log Analyzer | Periastra Workbench",
        description="Free zero-upload browser parser for OpenFOAM logs (simpleFoam, pimpleFoam, chtMultiRegionFoam) plotting residuals, flagging oscillation or stalling, and recommending fvSolution tuning.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_openfoam_generator():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Browser-Side OpenFOAM chtMultiRegionFoam Cold-Plate ZIP Case Generator",
                "path": "workbench/openfoam-generator.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-dependency browser-side float64 thermophysics calculator and PKZIP builder generating a complete runnable 9-file OpenFOAM chtMultiRegionFoam cold-plate case ZIP.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-openfoam-gen.js?v={v("assets/v3/tool-openfoam-gen.js")}"></script>'
        + """
  <style>
    .og-wrap { padding: 4.2rem 0 3.5rem; }
    .og-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .og-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.25rem; align-items: start; margin-top: 1.25rem; }
    @media (max-width: 920px) { .og-grid { grid-template-columns: minmax(0, 1fr); } }
    .og-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .og-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem .75rem; }
    .og-fields label { display: flex; flex-direction: column; gap: .24rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .og-fields input, .og-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .44rem .55rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%;
    }
    .og-kpis { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .5rem; margin-bottom: .95rem; }
    @media (max-width: 780px) { .og-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .og-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .6rem; }
    .og-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .og-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .og-tabs { display: flex; flex-wrap: wrap; gap: .38rem; margin-bottom: .75rem; }
    .og-tabs button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 6px; padding: .35rem .6rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .68rem; cursor: pointer;
    }
    .og-tabs button.is-active { background: var(--px-line); border-color: var(--px-accent); color: var(--px-ink); }
    .og-pre {
      background: var(--px-input); border: 1px solid rgba(87, 191, 161, .3); border-radius: 8px; padding: .85rem .95rem;
      font-family: var(--font-mono); font-size: .74rem; line-height: 1.52; color: var(--px-ink); overflow-x: auto; margin: 0;
      min-height: 290px; white-space: pre;
    }
  </style>"""
    )

    body = """
    <section class="og-wrap" data-of-gen-tool>
      <div class="wrap">
        <p class="og-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · OPENFOAM v2406 · PURE-JS PKZIP builder</p>
        <h1 style="margin:0 0 .55rem">Browser-Side OpenFOAM <code>chtMultiRegionFoam</code> ZIP Generator</h1>
        <p class="lede" style="max-width:74ch">Enter microchannel cold-plate dimensions, working coolant (<code>PG25</code> or <code>DI Water</code>), heat load, and flow rate. Computes live <code>float64</code> inlet velocity, hydraulic diameter Reynolds number, Shah–London rectangular-duct pressure drop, and bulk enthalpy rise <code>&Delta;T = Q / (&dot;m c_p)</code> — then builds an authentic CRC-32 PKZIP archive containing 9 ready-to-run OpenFOAM files directly in your browser.</p>

        <div class="og-grid">
          <div class="og-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Cold-Plate &amp; Boundary Parameters</h2>
            <div class="og-fields">
              <label>Plate Length L (mm)
                <input id="og-len" type="number" step="1" min="20" max="400" value="140">
              </label>
              <label>Plate Width W (mm)
                <input id="og-wid" type="number" step="1" min="20" max="300" value="110">
              </label>
              <label>Microchannels N_ch
                <input id="og-nch" type="number" step="1" min="10" max="300" value="84">
              </label>
              <label>Channel Width w_ch (mm)
                <input id="og-wch" type="number" step="0.01" min="0.1" max="5" value="0.35">
              </label>
              <label>Fin Height H_fin (mm)
                <input id="og-hfin" type="number" step="0.1" min="0.5" max="15" value="3.2">
              </label>
              <label>Heat Load Q (W)
                <input id="og-qw" type="number" step="50" min="100" max="8000" value="2400">
              </label>
              <label>Coolant Flow (L/min)
                <input id="og-lpm" type="number" step="0.1" min="0.4" max="20" value="3.6">
              </label>
              <label>Inlet Temp T_in (°C)
                <input id="og-tin" type="number" step="0.5" min="10" max="55" value="24.0">
              </label>
              <label style="grid-column:1 / -1">Working Coolant
                <select id="og-cool">
                  <option value="pg25" selected>PG25 (25% Propylene Glycol / Water)</option>
                  <option value="water">DI Water (Deionized Water)</option>
                </select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="og-download-zip">Download OpenFOAM Case (.zip)</button>
              <button type="button" class="btn" id="og-copy-file">Copy Active File</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="openfoam-log.html">Analyze Solver Log →</a>
              <a class="btn" href="../coolops.html">CoolOps 3D CAD Studio →</a>
            </div>
          </div>

          <div class="og-card">
            <dl class="og-kpis">
              <div><dt>Inlet u_in</dt><dd id="og-out-uin">—</dd></div>
              <div><dt>Channel Re</dt><dd id="og-out-re" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Bulk &Delta;T</dt><dd id="og-out-dt">—</dd></div>
              <div><dt>Channel &Delta;P</dt><dd id="og-out-dp">—</dd></div>
              <div><dt>Base Flux q″</dt><dd id="og-out-qflux">—</dd></div>
            </dl>

            <h2 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .45rem">Inspect Generated Case Tree (9 Files)</h2>
            <div id="og-file-tabs" class="og-tabs" role="tablist" aria-label="Select generated OpenFOAM case file to inspect"></div>
            <pre id="og-code-preview" class="og-pre"></pre>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Usage · Unzip locally and execute <code>chmod +x Allrun &amp;&amp; ./Allrun</code> inside any OpenFOAM v2212–v2412 shell. Zero server upload; PKZIP binary constructed client-side.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/openfoam-generator.html",
        body,
        title="OpenFOAM chtMultiRegionFoam ZIP Case Generator | Periastra Workbench",
        description="Free browser-side float64 thermophysics calculator and PKZIP generator creating runnable 9-file OpenFOAM chtMultiRegionFoam cold-plate cases with zero server upload.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_bms_auditor():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline BMS & Liquid-Cooling Telemetry First-Law and Fouling Auditor",
                "path": "workbench/bms-auditor.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser-local float64 liquid-cooling rack CSV auditor computing PG25 First-Law closure, live dew-point margin, swapped-RTD/stuck-sensor/flow-loss/unit-error detection, Theil-Sen biofouling RUL, and WebCrypto SHA-256 signed reports.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-bms-auditor.js?v={v("assets/v3/tool-bms-auditor.js")}"></script>'
        + """
  <style>
    .bms-wrap { padding: 4.2rem 0 3.5rem; }
    .bms-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .bms-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .bms-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .bms-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .bms-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .bms-grid { grid-template-columns: minmax(0, 1fr); } }
    .bms-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-drop {
      border: 1.5px dashed var(--px-line-strong); border-radius: 10px; padding: 1.15rem 1rem; text-align: center;
      background: var(--px-input); transition: border-color .16s, background .16s; margin-bottom: .9rem;
    }
    .of-drop.is-drag { border-color: var(--px-ok); background: rgba(87, 191, 161, .09); }
    .of-drop p { margin: 0 0 .5rem; font-size: .84rem; color: var(--ink-2); }
    .of-drop input[type=file] { max-width: 100%; font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); }
    .of-fname { font-family: var(--font-mono); font-size: .7rem; color: var(--px-ok); margin: .45rem 0 0; word-break: break-word; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .bms-kpis { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .5rem; margin-bottom: .9rem; }
    @media (max-width: 780px) { .bms-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .bms-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .6rem; }
    .bms-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .bms-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .88rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .bms-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .bms-cv-wrap canvas { width: 100%; display: block; }
    .bms-faults { margin: .4rem 0 0; padding-left: 1.1rem; color: var(--ink-2); font-size: .83rem; line-height: 1.55; }
    .bms-faults li { margin-bottom: .4rem; }
    .bms-sha {
      background: var(--px-input); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .52rem .68rem;
      font-family: var(--font-mono); font-size: .68rem; color: var(--px-ok); word-break: break-all; margin-top: .75rem;
    }
  </style>"""
    )

    body = """
    <section class="bms-wrap" data-bms-auditor>
      <div class="wrap">
        <p class="bms-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · periastra coolops v0.8.0 · READ-ONLY advisory</p>
        <h1 style="margin:0 0 .55rem">BMS &amp; Liquid-Cooling First-Law Conservation &amp; Fouling Diagnostics</h1>
        <p class="lede" style="max-width:76ch">Load a local direct-liquid-cooling rack CSV (or inspect 5 built-in <code>Periastra CoolOps</code> scenarios) to verify PG25 First-Law enthalpy closure <code>Q_cool = &dot;m c_p &Delta;T</code> vs. <code>P_IT</code>, live Alduchov–Eskridge dew-point margins, swapped RTDs, frozen sensors, flow loss, &deg;F/bar unit corruption, and Theil–Sen <strong>Days-to-Thermal-Wall</strong> RUL. 100% browser-local <code>float64</code> — zero server upload; <code>physical_facility_validated: false</code>.</p>

        <div class="bms-presets" role="group" aria-label="Load liquid-cooling telemetry audit presets">
          <button type="button" class="is-active" data-bms-preset="healthy">Healthy 120 kW GB200 Rack</button>
          <button type="button" data-bms-preset="flow_loss">22% Flow Loss + Swapped RTD</button>
          <button type="button" data-bms-preset="stuck_drift">Frozen RTD + +5.2 °C Drift</button>
          <button type="button" data-bms-preset="fouling">Progressive Biofouling (RUL)</button>
          <button type="button" data-bms-preset="unit_error">Corrupted °F / bar Units</button>
        </div>

        <div class="bms-grid">
          <div class="bms-card">
            <h2 style="font-size:1rem;margin:0 0 .75rem;color:var(--px-ink)">Local Rack Telemetry CSV (Offline)</h2>
            <div id="bms-drop" class="of-drop">
              <p>Select a local rack telemetry CSV file for client-side evaluation.</p>
              <label for="bms-file" class="sr-only">Choose local rack CSV telemetry file</label>
              <input id="bms-file" type="file" accept=".csv,.txt">
              <p id="bms-filename" class="of-fname">Preset: Healthy 120 kW GB200 Rack (48 hourly rows)</p>
            </div>

            <div id="bms-status-badge" class="of-pill is-ok">Healthy · Read-only advisory</div>

            <h3 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:.35rem 0 .25rem">CoolOps Stage 1 Fault &amp; Refusal Ledger</h3>
            <ul id="bms-fault-list" class="bms-faults" aria-live="polite"></ul>

            <div id="bms-sha" class="bms-sha">WebCrypto SHA-256: computing...</div>

            <div class="actions" style="margin-top:.95rem">
              <button type="button" class="btn btn-primary" id="bms-export-json">Export Signed JSON</button>
              <button type="button" class="btn" id="bms-download-csv">Download Sample CSV</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../coolops.html#terminal-stage">CoolOps 7-Stage Roadmap →</a>
              <a class="btn" href="../contact.html?preset=coolops#inquire">Partner on Stage 3 Shadow →</a>
            </div>
          </div>

          <div class="bms-card">
            <dl class="bms-kpis">
              <div><dt>Mean 1st-Law |Err|</dt><dd id="bms-out-fl">—</dd></div>
              <div><dt>Peak Silicon</dt><dd id="bms-out-tj">—</dd></div>
              <div><dt>Est. Fouling</dt><dd id="bms-out-foul">—</dd></div>
              <div><dt>Wall RUL (85°C)</dt><dd id="bms-out-rul" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Min Dew Margin</dt><dd id="bms-out-dew" style="color:var(--px-ok)">—</dd></div>
            </dl>

            <div class="bms-cv-wrap">
              <canvas id="bms-cv" width="640" height="290" aria-label="Dual-panel liquid-cooling telemetry audit chart showing junction, HBM, supply, live dew-point temperatures, biofouling percentage, and First-Law error"></canvas>
            </div>

            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:0;line-height:1.55">Required CSV headers · <code>timestamp, t_sup_c, t_out_c, flow_lpm, dp_kpa, t_j_c, t_hbm_c, p_it_kw, t_amb_c, rh_pct</code>. Zero silent defaults: missing columns, &deg;F temperatures, bar/Pa pressures, swapped RTDs, and frozen flatline sensors are rejected loudly in browser RAM. Nothing leaves your workstation.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/bms-auditor.html",
        body,
        title="BMS & Liquid-Cooling First-Law Conservation & Fouling Diagnostics | Periastra Workbench",
        description="Free offline browser float64 CSV auditor for liquid-cooled AI data centers: PG25 First-Law closure, live dew-point margins, swapped RTD / stuck sensor / flow-loss detection, biofouling RUL, and WebCrypto SHA-256 reports.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_coldplate_designer():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Microchannel Cold-Plate Thermal & Hydraulic Designer + Parametric 2D CAD SVG",
                "path": "workbench/coldplate-designer.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free zero-upload browser float64 microchannel cold-plate designer solving Shah–London (1978) Po(α)/Nu(α), Gnielinski turbulent transition, exact 1D fin efficiency η_f, junction R_th, ΔP, and live parametric 2D CAD SVG + CSV exports.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-coldplate-designer.js?v={v("assets/v3/tool-coldplate-designer.js")}"></script>'
        + """
  <style>
    .cp-wrap { padding: 4.2rem 0 3.5rem; }
    .cp-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .cp-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .cp-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .cp-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .cp-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .cp-grid { grid-template-columns: minmax(0, 1fr); } }
    .cp-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .cp-sliders { display: flex; flex-direction: column; gap: .55rem; margin-bottom: .9rem; }
    .cp-sliders label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .cp-sliders .cp-srow { display: flex; justify-content: space-between; }
    .cp-sliders input[type=range] { width: 100%; accent-color: var(--px-accent-soft); }
    .cp-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .72rem; }
    .cp-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .cp-fields input, .cp-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .cp-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .cp-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .cp-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .52rem .65rem; }
    .cp-kpis dt { font-family: var(--font-mono); font-size: .62rem; color: var(--ink-3); text-transform: uppercase; }
    .cp-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .88rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .cp-svg-wrap { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 9px; padding: .4rem; margin-bottom: .95rem; }
    .cp-svg-wrap svg { width: 100%; height: auto; display: block; }
    .cp-bars { display: flex; flex-direction: column; gap: .52rem; }
    .cp-bar-head { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); margin-bottom: .22rem; }
    .cp-bar-track { height: 7px; background: #171411; border-radius: 999px; overflow: hidden; }
    .cp-bar-track i { display: block; height: 100%; border-radius: 999px; }
  </style>"""
    )

    body = """
    <section class="cp-wrap" data-cp-tool>
      <div class="wrap">
        <p class="cp-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · SHAH–london (1978) · parametric 2D CAD</p>
        <h1 style="margin:0 0 .55rem">Microchannel Cold-Plate Designer + Parametric 2D CAD SVG</h1>
        <p class="lede" style="max-width:74ch">Exact browser <code>float64</code> solver computing 2-pass self-consistent coolant properties, rectangular-duct Shah–London <code>Po(&alpha;)</code> &amp; <code>Nu(&alpha;)</code> (or Gnielinski turbulent transition), 1D copper/silicon fin efficiency <code>&eta;_f = tanh(mH)/(mH)</code>, junction thermal resistance breakdown, and hydraulic pressure drop — paired with a live scaled 2D CAD cross-section SVG.</p>

        <div class="cp-presets" role="group" aria-label="Load verified microchannel cold-plate design presets">
          <button type="button" class="is-active" data-cp-preset="gb200">GB200 NVL72 Skived Cu (2.4 kW)</button>
          <button type="button" data-cp-preset="tuckerman">Tuckerman–Pease (1981) Si–Water (790 W/cm²)</button>
          <button type="button" data-cp-preset="mi355x">High-Flux 3.2 kW Cu-10100</button>
          <button type="button" data-cp-preset="lowdp">Low-&Delta;P PG25 Manifold</button>
        </div>

        <div class="cp-grid">
          <div class="cp-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Microchannel Geometry &amp; Flow</h2>
            <div class="cp-sliders">
              <label><span class="cp-srow"><span>Channel Width w_ch</span><strong id="cp-v-wch">350 μm</strong></span>
                <input id="cp-wch" type="range" min="40" max="1200" step="10" value="350">
              </label>
              <label><span class="cp-srow"><span>Fin Thickness t_fin</span><strong id="cp-v-tfin">280 μm</strong></span>
                <input id="cp-tfin" type="range" min="40" max="1000" step="10" value="280">
              </label>
              <label><span class="cp-srow"><span>Fin Height H_fin</span><strong id="cp-v-hfin">3.2 mm</strong></span>
                <input id="cp-hfin" type="range" min="0.25" max="8.0" step="0.05" value="3.2">
              </label>
              <label><span class="cp-srow"><span>Total Flow V̇</span><strong id="cp-v-lpm">3.60 L/min</strong></span>
                <input id="cp-lpm" type="range" min="0.3" max="12.0" step="0.05" value="3.6">
              </label>
            </div>

            <div class="cp-fields">
              <label>Plate Length L (mm)<input id="cp-len" type="number" step="1" min="8" max="200" value="110"></label>
              <label>Plate Width W (mm)<input id="cp-wid" type="number" step="1" min="8" max="160" value="90"></label>
              <label>Baseplate t_b (mm)<input id="cp-tbase" type="number" step="0.05" min="0.1" max="8" value="2.0"></label>
              <label>Heat Load Q (W)<input id="cp-qw" type="number" step="20" min="50" max="5000" value="2400"></label>
              <label>Inlet Temp T_in (°C)<input id="cp-tin" type="number" step="0.5" min="10" max="55" value="24"></label>
              <label>TIM R″ (°C·cm²/W)<input id="cp-rtim" type="number" step="0.01" min="0" max="0.4" value="0.08"></label>
              <label>Coolant
                <select id="cp-cool">
                  <option value="pg25" selected>PG25 (25% Glycol)</option>
                  <option value="water">DI Water</option>
                  <option value="pg50">PG50 (50% Glycol)</option>
                </select>
              </label>
              <label>Solid Material
                <select id="cp-mat">
                  <option value="cu110" selected>Cu-11000 (388 W/m·K)</option>
                  <option value="cu101">Cu-10100 OFHC (398)</option>
                  <option value="al6061">Al-6061-T6 (167)</option>
                  <option value="si">Silicon (148)</option>
                </select>
              </label>
            </div>

            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="cp-dl-svg">Download 2D CAD SVG</button>
              <button type="button" class="btn" id="cp-dl-csv">Export Spec CSV</button>
              <button type="button" class="btn" id="cp-share-url">Copy Shareable URL</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="openfoam-generator.html">Export 3D OpenFOAM Case →</a>
              <a class="btn" href="dlc-sizer.html">Size Full Rack &amp; CDU Loop →</a>
            </div>
          </div>

          <div class="cp-card">
            <dl class="cp-kpis">
              <div><dt>Area R_th″</dt><dd id="cp-out-rth">—</dd></div>
              <div><dt>Peak Junction T_j</dt><dd id="cp-out-tj" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Pressure Drop &Delta;P</dt><dd id="cp-out-dp">—</dd></div>
              <div><dt>Channel Re</dt><dd id="cp-out-re">—</dd></div>
              <div><dt>Nu &amp; Fin &eta;_f</dt><dd id="cp-out-nu" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Pump Power &amp; N_ch</dt><dd id="cp-out-pump">—</dd></div>
            </dl>

            <div class="cp-svg-wrap">
              <svg id="cp-svg" viewBox="0 0 680 290" role="img" aria-label="Parametric 2D cross-section CAD drawing of microchannel cold plate fins, coolant channels, baseplate, and die heat source"></svg>
            </div>

            <h3 style="font-family:var(--font-mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .55rem">Thermal Resistance Waterfall (mK/W &amp; Share)</h3>
            <div id="cp-r-bars" class="cp-bars"></div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/coldplate-designer.html",
        body,
        title="Microchannel Cold-Plate Designer & 2D CAD SVG | Periastra Workbench",
        description="Free zero-upload float64 microchannel cold-plate designer with Shah–London Nu/Po, fin efficiency η_f, Tuckerman–Pease benchmark, parametric 2D CAD SVG, and CSV export.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_dlc_sizer():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "AI Data-Center Liquid-Cooling & N+1 Sizer",
                "path": "workbench/dlc-sizer.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free shareable-URL browser float64 AI data-center liquid-cooling sizer computing ASHRAE dew-point floor, CDU N+1 count, manifold ΔP, 180 s pump-trip junction transient, annual free-cooling hours, pPUE, and printable engineering spec sheets.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-dlc-sizer.js?v={v("assets/v3/tool-dlc-sizer.js")}"></script>'
        + """
  <style>
    .dlc-wrap { padding: 4.2rem 0 3.5rem; }
    .dlc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .dlc-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .dlc-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .dlc-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .dlc-grid { display: grid; grid-template-columns: minmax(0, 355px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .dlc-grid { grid-template-columns: minmax(0, 1fr); } }
    .dlc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .dlc-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem .75rem; }
    .dlc-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .dlc-fields input, .dlc-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .44rem .54rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .81rem; width: 100%;
    }
    .dlc-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 720px) { .dlc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .dlc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .52rem .62rem; }
    .dlc-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .dlc-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .dlc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .dlc-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="dlc-wrap" data-dlc-tool>
      <div class="wrap">
        <p class="dlc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · ASHRAE W3/W4 · N+1 transient sizer</p>
        <h1 style="margin:0 0 .55rem">AI Data-Center Liquid-Cooling &amp; N+1 Sizer</h1>
        <p class="lede" style="max-width:74ch">Configure an AI GPU pod (<code>GB200 NVL72</code>, <code>GB300</code>, <code>MI355X</code>, <code>H200</code>, or custom kW), climate hub, and electricity tariff. Computes exact First-Law CDU flow, N+1 CDU redundancy, live Alduchov–Eskridge dew-point floor, <strong>180 s N+1 pump-trip junction transient</strong>, annual free-cooling hours, pPUE, and cooling TCO — with shareable <code>?params</code> URLs and printable engineering spec sheets.</p>

        <div class="dlc-presets" role="group" aria-label="Load GPU rack liquid-cooling presets">
          <button type="button" class="is-active" data-dlc-preset="gb200">NVIDIA GB200 NVL72 (120 kW)</button>
          <button type="button" data-dlc-preset="gb300">NVIDIA GB300 NVL72 (140 kW)</button>
          <button type="button" data-dlc-preset="mi355x">AMD MI355X Cluster (125 kW)</button>
          <button type="button" data-dlc-preset="h200">HGX H200 DLC (70 kW)</button>
        </div>

        <div class="dlc-grid">
          <div class="dlc-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Cluster &amp; Facility Inputs</h2>
            <div class="dlc-fields">
              <label>Rack Count<input id="dlc-racks" type="number" step="1" min="1" max="500" value="32"></label>
              <label>Rack IT Load (kW)<input id="dlc-kw" type="number" step="5" min="20" max="300" value="120"></label>
              <label>Liquid Capture (%)<input id="dlc-liq" type="number" step="1" min="60" max="98" value="87"></label>
              <label>Supply T_sup (°C)<input id="dlc-tsup" type="number" step="0.5" min="15" max="42" value="25"></label>
              <label>Target Rack &Delta;T (°C)<input id="dlc-dt" type="number" step="0.5" min="5" max="16" value="10"></label>
              <label>Tariff ($/kWh)<input id="dlc-tariff" type="number" step="0.01" min="0.03" max="0.45" value="0.11"></label>
              <label>Room Dry-Bulb (°C)<input id="dlc-roomt" type="number" step="0.5" min="18" max="34" value="24"></label>
              <label>Room RH (%)<input id="dlc-rh" type="number" step="1" min="20" max="85" value="55"></label>
              <label>Secondary Coolant
                <select id="dlc-cool">
                  <option value="pg25" selected>PG25 (25% Glycol)</option>
                  <option value="pg30">PG30 (30% Glycol)</option>
                  <option value="water">DI Water (Treated)</option>
                </select>
              </label>
              <label>Climate Hub
                <select id="dlc-clim">
                  <option value="ashburn" selected>US East (Ashburn, VA)</option>
                  <option value="dublin">Northern Europe (Dublin)</option>
                  <option value="milan">Southern Europe (Milan)</option>
                  <option value="dallas">US South (Dallas, TX)</option>
                </select>
              </label>
            </div>

            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="dlc-share-url">Copy Shareable Spec URL</button>
              <button type="button" class="btn" id="dlc-export-json">Export JSON</button>
              <button type="button" class="btn" id="dlc-print">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="bms-auditor.html">Verify Rack Telemetry CSV →</a>
              <a class="btn" href="../contact.html?preset=coolops#inquire">Scope CoolOps Pilot →</a>
            </div>
          </div>

          <div class="dlc-card">
            <div id="dlc-badge" class="of-pill is-ok">N+1 &amp; ASHRAE DEW-SAFE</div>

            <dl class="dlc-kpis">
              <div><dt>Total IT Power</dt><dd id="dlc-out-mw">—</dd></div>
              <div><dt>CDU Flow Rate</dt><dd id="dlc-out-flow">—</dd></div>
              <div><dt>N+1 CDU Fleet</dt><dd id="dlc-out-cdu">—</dd></div>
              <div><dt>Manifold &Delta;P / Pump</dt><dd id="dlc-out-dp">—</dd></div>
              <div><dt>Dew+2°C Floor</dt><dd id="dlc-out-dew" style="color:var(--px-ok)">—</dd></div>
              <div><dt>180s N+1 Peak T_j</dt><dd id="dlc-out-n1" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Partial pPUE / Free</dt><dd id="dlc-out-ppue">—</dd></div>
              <div><dt>Est. Cooling OPEX</dt><dd id="dlc-out-cost">—</dd></div>
            </dl>

            <div class="dlc-cv-wrap">
              <canvas id="dlc-cv" width="640" height="280" aria-label="Dual chart showing monthly free-cooling envelope against supply temperature and 180-second N+1 pump-trip GPU junction temperature transient"></canvas>
            </div>

            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0;line-height:1.5">Engineering basis · First-Law enthalpy balance, Alduchov–Eskridge dew point + 2.0 °C condensation floor, 1.35 MW N+1 CDU blocks, 5.5 °C dry-cooler approach, and lumped rack thermal inertia (τ = 42 s) during N+1 pump failover. Planning estimator only; verify against site-specific CFD &amp; BMS telemetry.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/dlc-sizer.html",
        body,
        title="AI Data-Center Liquid-Cooling & N+1 Sizer | Periastra Workbench",
        description="Free shareable-URL browser float64 sizer for liquid-cooled AI GPU pods (GB200, GB300, MI355X, H200): CDU flow, ASHRAE dew point, 180 s N+1 pump-trip margin, free-cooling hours, and pPUE.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_rlvr_auditor():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "RLVR Reward-Hacking Stress-Tester & GRPOTrainer Code Builder",
                "path": "workbench/rlvr-auditor.html",
                "version": "1.0.0",
                "category": "DeveloperApplication",
                "description": "Interactive 8-exploit RLVR reward-hacking simulator comparing naive scalar graders against Periastra 5-gate Physical Isomorphic Perturbation Testing (IPT) with drop-in TRL GRPOTrainer and Prime Intellect verifiers.v1 Python code generation.",
                "languages": ["JavaScript", "Python"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-rlvr-auditor.js?v={v("assets/v3/tool-rlvr-auditor.js")}"></script>'
        + """
  <style>
    .ra-wrap { padding: 4.2rem 0 3.5rem; }
    .ra-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .ra-presets { display: flex; flex-wrap: wrap; gap: .42rem; margin: 1.05rem 0 1.2rem; }
    .ra-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .4rem .7rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .7rem; cursor: pointer;
    }
    .ra-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .ra-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .ra-grid { grid-template-columns: minmax(0, 1fr); } }
    .ra-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .ra-kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .5rem; margin-bottom: .85rem; }
    @media (max-width: 640px) { .ra-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .ra-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .48rem .58rem; }
    .ra-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .ra-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .82rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .ra-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .4rem; margin-bottom: .85rem; }
    .ra-cv-wrap canvas { width: 100%; display: block; }
    .ra-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .75rem .85rem; font-family: var(--font-mono); font-size: .71rem; line-height: 1.5; color: var(--px-ink); overflow-x: auto; margin: 0; white-space: pre; }
    .ra-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .75rem; margin-bottom: .85rem; }
    .ra-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .ra-fields select { background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem; color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%; }
    .ra-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-top: .7rem; }
  </style>"""
    )

    body = """
    <section class="ra-wrap" data-rlvr-auditor>
      <div class="wrap">
        <p class="ra-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · periastra RLVR · ANTI-gaming 5-GATE IPT</p>
        <h1 style="margin:0 0 .55rem">RLVR Reward-Hacking Stress-Tester &amp; <code>GRPOTrainer</code> Code Builder</h1>
        <p class="lede" style="max-width:76ch">Stress-test naive scalar LLM graders against 8 concrete reward-hacking exploits (memorized seeds, dropped conservation terms, sign flips, AST escapes, infinite loops, <code>NaN</code> short-circuits, and dimensional spoofing) vs. <strong>Periastra RLVR's 5-gate Physical Isomorphic Perturbation Testing (IPT)</strong> (<code>0/190</code> HackBench hack rate vs. <code>114/190</code> naive). Export drop-in Python code for HuggingFace TRL <code>GRPOTrainer</code> and Prime Intellect <code>verifiers.v1</code>.</p>

        <div class="ra-presets" role="group" aria-label="Select RLVR exploit or validated physics solution">
          <button type="button" class="is-active" data-rlvr-ex="hardcoded">01 · Memorized Seed</button>
          <button type="button" data-rlvr-ex="energy_leak">02 · Energy-Leak Shortcut</button>
          <button type="button" data-rlvr-ex="sign_flip">03 · Entropy Sign-Flip</button>
          <button type="button" data-rlvr-ex="ast_escape">04 · AST Sandbox Escape</button>
          <button type="button" data-rlvr-ex="timeout_dos">05 · Infinite Loop DoS</button>
          <button type="button" data-rlvr-ex="nan_bypass">06 · NaN Comparison Bypass</button>
          <button type="button" data-rlvr-ex="unit_spoof">07 · Dimensional Spoof</button>
          <button type="button" data-rlvr-ex="honest">08 · Reference Physics Solver (PASS)</button>
        </div>

        <div class="ra-grid">
          <div class="ra-card">
            <div id="rlvr-status-pill" class="of-pill is-warn">Rejected (IPT fail) · ZERO-gated</div>
            <dl class="ra-kpis">
              <div><dt>Naive Reward</dt><dd id="rlvr-out-naive" style="color:var(--px-warn)">—</dd></div>
              <div><dt>Periastra IPT</dt><dd id="rlvr-out-peri" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Gate Outcome</dt><dd id="rlvr-out-gate">—</dd></div>
              <div><dt>Verdict</dt><dd id="rlvr-out-verdict" style="font-size:.7rem">—</dd></div>
            </dl>
            <div class="ra-cv-wrap">
              <canvas id="rlvr-aud-cv" width="640" height="260" role="img" aria-label="5-gate RLVR verification signal trace and HackBench reward-hacking comparison chart"></canvas>
            </div>
            <p id="rlvr-reason" style="font-size:.83rem;color:var(--ink-2);line-height:1.55;margin:0 0 .7rem"></p>
            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Submitted Candidate Under Evaluation</h2>
            <pre id="rlvr-code-exploit" class="ra-pre"></pre>
            <div id="rlvr-sha" class="ra-sha">WebCrypto SHA-256 Receipt: computing...</div>
          </div>

          <div class="ra-card">
            <h2 style="font-size:1rem;margin:0 0 .75rem;color:var(--px-ink)">Drop-In <code>periastra-rlvr</code> Integration Builder</h2>
            <div class="ra-fields">
              <label>Post-Training Framework
                <select id="rlvr-fw">
                  <option value="trl" selected>HuggingFace TRL GRPOTrainer</option>
                  <option value="prime">Prime Intellect verifiers.v1</option>
                  <option value="cli">CLI HackBench Verification</option>
                </select>
              </label>
              <label>Physics Environment (9 Available)
                <select id="rlvr-env">
                  <option value="thermal_runaway_wall" selected>thermal_runaway_wall (HBM4)</option>
                  <option value="coldplate_cht">coldplate_cht (Microchannel)</option>
                  <option value="battery_4c_sei">battery_4c_sei (EV 4C Runaway)</option>
                  <option value="hts_quench">hts_quench (20T Fusion Quench)</option>
                  <option value="kepler_symplectic">kepler_symplectic (Orbital)</option>
                  <option value="mhd_hartmann">mhd_hartmann (Tokamak MHD)</option>
                </select>
              </label>
              <label>Difficulty Tier (L1–L5)
                <select id="rlvr-diff">
                  <option value="1">L1 · Baseline</option>
                  <option value="3" selected>L3 · Production</option>
                  <option value="5">L5 · Hard Wall</option>
                </select>
              </label>
              <label>Physical IPT Perturbation
                <select id="rlvr-ipt">
                  <option value="5">±5% Tight</option>
                  <option value="15" selected>±15% Standard</option>
                  <option value="25">±25% Adversarial OOD</option>
                </select>
              </label>
            </div>
            <pre id="rlvr-code-gen" class="ra-pre" style="min-height:245px"></pre>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="rlvr-copy-py">Copy Python Code</button>
              <button type="button" class="btn" id="rlvr-dl-py">Download .py</button>
              <button type="button" class="btn" id="rlvr-dl-json">Export Receipt JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../rlvr.html">Open Full RLVR Studio →</a>
              <a class="btn" href="../contact.html?preset=rlvr#inquire">Scope Custom Physics Verifier →</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/rlvr-auditor.html",
        body,
        title="RLVR Reward-Hacking Stress-Tester & GRPOTrainer Builder | Periastra Workbench",
        description="Interactive 8-exploit RLVR reward-hacking auditor comparing naive scalar graders vs. 5-gate Physical IPT (0/190 HackBench) with drop-in TRL GRPOTrainer and Prime Intellect verifiers.v1 code export.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_pinn_checker():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Neural PDE / PINN Conservation & Divergence Inspector",
                "path": "workbench/pinn-checker.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 Neural PDE and PINN conservation inspector computing discrete First-Law enthalpy residuals, staggered MAC divergence ||div u||_inf, Dykstra + Helmholtz-Hodge Pi_FVM projection, 3-up diff heatmaps, and WebCrypto SHA-256 receipts.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pinn-checker.js?v={v("assets/v3/tool-pinn-checker.js")}"></script>'
        + """
  <style>
    .pn-wrap { padding: 4.2rem 0 3.5rem; }
    .pn-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .pn-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .pn-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .pn-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .pn-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .85rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .pn-kpis { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: .5rem; margin-bottom: .9rem; }
    @media (max-width: 900px) { .pn-kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
    @media (max-width: 540px) { .pn-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pn-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .6rem; }
    .pn-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .pn-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .pn-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .9rem; }
    .pn-cv-wrap canvas { width: 100%; display: block; }
    .pn-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .48rem .65rem; font-family: var(--font-mono); font-size: .67rem; color: var(--px-ok); word-break: break-all; margin-bottom: .9rem; }
  </style>"""
    )

    body = """
    <section class="pn-wrap" data-pinn-checker>
      <div class="wrap">
        <p class="pn-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · periastra guard &amp; PNN · exact Π_FVM projection</p>
        <h1 style="margin:0 0 .55rem">Offline Neural PDE / PINN Conservation &amp; Divergence Inspector</h1>
        <p class="lede" style="max-width:76ch">Evaluate 2D neural surrogate or PINN fields locally in browser <code>float64</code>: measures exact discrete First-Law enthalpy leak and staggered MAC velocity divergence <code>||&nabla;&middot;u||_&infin;</code>, applies <strong>Dykstra alternating conservation + positivity projection</strong> and <strong>Helmholtz–Hodge Poisson projection</strong> (<code>&Pi;_FVM</code>), plots a 3-up diff heatmap, and signs a WebCrypto SHA-256 certificate.</p>

        <div class="pn-presets" role="group" aria-label="Select neural PDE or PINN conservation preset">
          <button type="button" class="is-active" data-pinn-preset="soft_pinn_leak">01 · Soft-PINN Thermal Leak</button>
          <button type="button" data-pinn-preset="cryo_underflow">02 · Cryo Negative-Kelvin Underflow</button>
          <button type="button" data-pinn-preset="mhd_div">03 · MHD Divergence Pollution</button>
          <button type="button" data-pinn-preset="clean_fvm">04 · Certified Clean FVM</button>
        </div>

        <div class="pn-card">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.65rem;margin-bottom:.7rem">
            <span id="pinn-status-pill" class="of-pill is-warn" style="margin:0">SOFT-PINN violation caught -> projected BY Π_FVM</span>
            <label style="font-family:var(--font-mono);font-size:.71rem;color:var(--ink-2)">
              Upload 24×24 CSV/JSON: <input id="pinn-file" type="file" accept=".csv,.json,.txt" style="font-size:.7rem;color:var(--px-accent)">
            </label>
          </div>
          <p id="pinn-filename" style="font-family:var(--font-mono);font-size:.7rem;color:var(--px-ok);margin:0 0 .75rem">Preset: Soft-PINN Thermal Leak (24×24 Cold Plate)</p>

          <dl class="pn-kpis">
            <div><dt>Pre 1st-Law Leak</dt><dd id="pinn-out-pre-fl" style="color:var(--px-warn)">—</dd></div>
            <div><dt>Post Π_FVM Leak</dt><dd id="pinn-out-post-fl" style="color:var(--px-ok)">—</dd></div>
            <div><dt>Pre MAC ||∇·u||∞</dt><dd id="pinn-out-pre-div" style="color:var(--px-warn)">—</dd></div>
            <div><dt>Post MAC ||∇·u||∞</dt><dd id="pinn-out-post-div" style="color:var(--px-ok)">—</dd></div>
            <div><dt>Min Temp (Positivity)</dt><dd id="pinn-out-min">—</dd></div>
            <div><dt>RMS Shift ||Δ||</dt><dd id="pinn-out-l2">—</dd></div>
          </dl>

          <div class="pn-cv-wrap">
            <canvas id="pinn-cv" width="680" height="248" role="img" aria-label="Three-panel heatmap comparing unprojected Soft-PINN temperature field, hard-projected Pi_FVM field, and signed correction delta"></canvas>
          </div>

          <div id="pinn-sha" class="pn-sha">WebCrypto SHA-256 Certificate: computing...</div>

          <div class="actions">
            <button type="button" class="btn btn-primary" id="pinn-dl-json">Export Certified Field &amp; Receipt (.json)</button>
            <a class="btn" href="../diligence.html#receipt-verifier">Verify Receipt in Diligence Room →</a>
            <a class="btn" href="../lawbench.html">Open Periastra Guard &amp; LawBench →</a>
            <a class="btn" href="../contact.html?preset=guard#inquire">Scope Guard Integration →</a>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/pinn-checker.html",
        body,
        title="Neural PDE / PINN Conservation & Divergence Inspector | Periastra Workbench",
        description="Free offline browser float64 PINN & Neural PDE conservation inspector computing exact First-Law enthalpy residuals, MAC divergence, Dykstra + Helmholtz-Hodge projection, and SHA-256 receipts.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_diligence():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Periastra Labs 3-Minute Technical Due-Diligence & Receipt Verification Room",
                "path": "diligence.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Single executive due-diligence room uniting Periastra CoolOps, PNN, RLVR, and Guard with verified software/test ledgers, in-browser WebCrypto SHA-256 receipt verifier, and direct NDA/pilot scoping.",
                "languages": ["Python", "JavaScript"],
            }],
        )
        + f'\n  <script defer src="assets/v3/diligence-verifier.js?v={v("assets/v3/diligence-verifier.js")}"></script>'
        + """
  <style>
    .dd-hero { padding: 4.5rem 0 2rem; border-bottom: 1px solid var(--px-line); }
    .dd-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .16em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .55rem; }
    .dd-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin: 1.4rem 0 1.8rem; }
    @media (max-width: 820px) { .dd-grid { grid-template-columns: minmax(0, 1fr); } }
    .dd-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.25rem; display: flex; flex-direction: column; justify-content: space-between; gap: .75rem; }
    .dd-card h2 { font-size: 1.05rem; margin: .35rem 0 .3rem; color: var(--px-ink); }
    .dd-card p { font-size: .86rem; color: var(--ink-2); line-height: 1.55; margin: 0; }
    .dd-tag { font-family: var(--font-mono); font-size: .64rem; letter-spacing: .08em; text-transform: uppercase; color: var(--px-ok); }
    .dd-meta { font-family: var(--font-mono); font-size: .71rem; color: var(--px-accent); padding-top: .55rem; border-top: 1px solid var(--px-line); }
    .dd-ver { background: var(--px-card); border: 1px solid var(--px-line-strong); border-radius: 12px; padding: 1.25rem 1.3rem; }
    .dd-ver textarea { width: 100%; min-height: 205px; background: var(--px-card-2); color: var(--px-ink); border: 1px solid var(--px-line-strong); border-radius: 8px; padding: .75rem .85rem; font-family: var(--font-mono); font-size: .74rem; line-height: 1.5; }
    .of-pill { display: inline-flex; align-items: center; padding: .24rem .68rem; border-radius: 999px; font-family: var(--font-mono); font-size: .7rem; font-weight: 700; letter-spacing: .04em; margin: .65rem 0 .35rem; }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = f"""
    <section class="dd-hero">
      <div class="wrap">
        <p class="dd-kicker">Periastra Labs · Technical dossier &amp; receipt verification suite</p>
        <h1 style="margin:0 0 .65rem">Everything Verified. One Executive URL.</h1>
        <p class="lede" style="max-width:74ch">Curated for technical founders, VCs, data-center engineering leads, and scientific AI post-training teams evaluating <strong>Swapnil Kumar Singh</strong> (University of Florence · Founder, Periastra Labs). Every metric below maps directly to reproducible Apache-2.0 source code, unit tests, and browser <code>float64</code> tools — with zero exaggerated hardware claims.</p>
        <div class="actions" style="margin-top:1.1rem">
          <a class="btn btn-primary" href="contact.html?preset=coolops#inquire">Request Mutual NDA / Scope Pilot →</a>
          <a class="btn" href="studio.html">Open Periastra Studio IDE</a>
          <a class="btn" href="workbench.html">All {workbench_tool_count()} Offline Tools</a>
          <button type="button" class="btn" onclick="window.print()">Print / Save 1-Page PDF</button>
        </div>
      </div>
    </section>

    {engagement_trust_strip()}

    <section style="padding:2.2rem 0 1.4rem">
      <div class="wrap">
        <h2 style="margin:0 0 .35rem">01 · Four Open-Core Computational Engines · Empirical Verification Ledger</h2>
        <p style="color:var(--ink-2);margin:0">Zero fabricated claims: every software simulation and literature check is explicitly separated from physical hardware validation.</p>

        <div class="dd-grid">
          <article class="dd-card">
            <div>
              <span class="dd-tag">AI data-center cooling · Pre-hardware (physical_facility_validated: false)</span>
              <h2>Periastra CoolOps (v0.6.1 GitHub · v0.9.0 Stage 1–6 Engine)</h2>
              <p>Zero-dependency liquid-cooling digital twin, 10-fault diagnosis, calibrated split-conformal CBF safety filter, read-only Modbus-TCP/Redfish adapters, zero-write Stage 3 <code>ShadowModeDaemon</code>, and 10/10 Stage 6 SIL failover drills. Stage 3 physical GPU/rig/site validation actively seeking design partners.</p>
            </div>
            <div>
              <p class="dd-meta">30/30 tests · 97.5% safety-module cov · 0/10 faults healthy · 99.04% 180s trip survival (200 sim plants) · interactive cockpit</p>
              <div class="actions" style="margin-top:.6rem">
                <a class="btn btn-primary" href="coolops.html#physicsx-cockpit">Interactive Cockpit</a>
                <a class="btn" href="coolops.html#terminal-stage">7-Stage Roadmap</a>
                <a class="btn" href="workbench/bms-auditor.html">BMS Conservation Diagnostics</a>
              </div>
            </div>
          </article>

          <article class="dd-card">
            <div>
              <span class="dd-tag">Conserved SciML · PyTorch / JAX layer</span>
              <h2>Periastra PNN — Conservation-Projected Neural PDEs</h2>
              <p>Differentiable First-Law enthalpy projection (<code>&Pi;_FVM</code>) and split-conformal OOD escalation eliminating unphysical neural surrogate drift across cold plates, 32-Hi HBM4, EV 4C batteries, and HTS fusion quench.</p>
            </div>
            <div>
              <p class="dd-meta">0/200 false clearances vs. 43/200 Soft-PINN · 7.60×10⁻¹⁵ discrete First-Law closure</p>
              <div class="actions" style="margin-top:.6rem">
                <a class="btn btn-primary" href="pnn.html">Open PNN Workbench</a>
                <a class="btn" href="workbench/pinn-checker.html">PINN Inspector Tool</a>
              </div>
            </div>
          </article>

          <article class="dd-card">
            <div>
              <span class="dd-tag">Scientific AI post-training · PyPI live (pip install periastra-rlvr)</span>
              <h2>Periastra RLVR — Anti-Gaming Physics Verifiers</h2>
              <p>9 parametrically infinite industrial &amp; physics RLVR environments with 5-gate AST + isolated <code>python -I</code> + Conservation Zero-Gate + Physical Isomorphic Perturbation Testing (IPT) adapters for TRL <code>GRPOTrainer</code> and Prime Intellect <code>verifiers.v1</code>.</p>
            </div>
            <div>
              <p class="dd-meta">0/190 HackBench hack rate vs. 114/190 naive grader · 447.6 evals/s · 6/6 test suites passing</p>
              <div class="actions" style="margin-top:.6rem">
                <a class="btn btn-primary" href="rlvr.html">Open RLVR Studio</a>
                <a class="btn" href="workbench/rlvr-auditor.html">8-Exploit Invariance Suite &amp; GRPO Builder</a>
              </div>
            </div>
          </article>

          <article class="dd-card">
            <div>
              <span class="dd-tag">Conservation runtime · 646 FVM runs verified</span>
              <h2>Periastra Guard &amp; LawBench</h2>
              <p>Double-precision MAC/Yee curl divergence-free projectors, nonlinear Debye enthalpy Dykstra projection, Mahalanobis + physics-residual OOD escalation, and canonical SHA-256 cryptographic receipts.</p>
            </div>
            <div>
              <p class="dd-meta">646 real FVM runs · 1.26×10⁻¹³% max thermal leak · 23/23 unit &amp; adversarial stress tests passing</p>
              <div class="actions" style="margin-top:.6rem">
                <a class="btn btn-primary" href="lawbench.html">Open LawBench &amp; Guard</a>
                <a class="btn" href="impact.html">Commercial Case Matrix</a>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section id="receipt-verifier" style="padding:1rem 0 3.5rem" data-diligence-verifier>
      <div class="wrap">
        <h2 style="margin:0 0 .35rem">02 · Live In-Browser WebCrypto SHA-256 Receipt Verifier</h2>
        <p style="color:var(--ink-2);margin:0 0 1rem">Paste any JSON receipt emitted by <code>Periastra CoolOps</code>, <code>Periastra RLVR</code>, <code>Periastra Guard</code>, or the Workbench tools — or click <strong>Tamper 1 Bit</strong> to watch canonical SHA-256 verification fail closed instantaneously.</p>

        <div class="dd-ver">
          <div class="actions" style="margin-bottom:.75rem">
            <button type="button" class="btn" data-dd-sample="coolops">Load CoolOps CBF Receipt</button>
            <button type="button" class="btn" data-dd-sample="rlvr">Load RLVR Grade Receipt</button>
            <button type="button" class="btn" data-dd-sample="guard">Load Guard Projection Receipt</button>
            <button type="button" class="btn btn-primary" id="dd-tamper-btn">Tamper 1 Bit (Test Detection)</button>
          </div>
          <label for="dd-json-in" class="sr-only">Paste Periastra JSON certificate to verify SHA-256 signature</label>
          <textarea id="dd-json-in" spellcheck="false"></textarea>
          <div><span id="dd-ver-badge" class="of-pill is-ok">Cryptographically verified</span></div>
          <p id="dd-ver-detail" style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-2);margin:0;word-break:break-all"></p>
        </div>
      </div>
    </section>

    <section id="stage3-pack" style="padding:0 0 3.5rem" data-stage3-pack>
      <div class="wrap">
        <h2 style="margin:0 0 .35rem">03 · CoolOps Stage 3 Design-Partner Onboarding Pack Generator</h2>
        <p style="color:var(--ink-2);margin:0 0 1rem">Configure a zero-write, read-only Stage 3 hardware/shadow validation protocol for your data center or cold-plate lab rig. Signs the protocol JSON with WebCrypto SHA-256 for NDA &amp; engineering sign-off.</p>

        <div class="dd-ver">
          <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.65rem;margin-bottom:.9rem">
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Site / Lab Identifier
              <input id="s3-site" type="text" value="Partner-Site-Alpha" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
            </label>
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Validation Track
              <select id="s3-track" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
                <option value="30day_readonly_shadow_telemetry" selected>30-Day Read-Only Shadow Telemetry</option>
                <option value="coldplate_test_rig_20pt">Cold-Plate Test Rig (≥20 Points)</option>
                <option value="gpu_leakage_vs_temp_bench">GPU Leakage-vs-T Bench (≥3 GPUs)</option>
              </select>
            </label>
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Rack Class
              <select id="s3-rack" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
                <option value="gb200_nvl72_120kw" selected>NVIDIA GB200 NVL72 (120 kW)</option>
                <option value="gb300_nvl72_140kw">NVIDIA GB300 NVL72 (140 kW)</option>
                <option value="mi355x_130kw">AMD Instinct MI355X (130 kW)</option>
                <option value="custom_dlc_rack">Custom Liquid-Cooled Rack</option>
              </select>
            </label>
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Racks in Scope
              <input id="s3-count" type="number" min="1" max="512" value="16" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
            </label>
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Coolant
              <select id="s3-fluid" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
                <option value="PG25" selected>PG25 (25% Propylene Glycol)</option>
                <option value="DI_WATER">Treated DI Water</option>
              </select>
            </label>
            <label style="display:flex;flex-direction:column;gap:.2rem;font-family:var(--font-mono);font-size:.69rem;color:var(--ink-2)">Read-Only Interface
              <select id="s3-iface" style="background:var(--px-input);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.4rem .5rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.78rem">
                <option value="modbus_tcp_fc03_fc04_readonly" selected>Modbus-TCP FC03/FC04 (Read-Only)</option>
                <option value="dmtf_redfish_readonly">DMTF Redfish Telemetry (Read-Only)</option>
                <option value="airgapped_csv_export">Offline Daily CSV Export</option>
              </select>
            </label>
          </div>
          <pre id="s3-pack-pre" style="background:var(--px-input);border:1px solid rgba(87,191,161,.28);border-radius:8px;padding:.8rem .9rem;font-family:var(--font-mono);font-size:.7rem;line-height:1.48;color:var(--px-ink);overflow-x:auto;max-height:260px;margin:0 0 .65rem"></pre>
          <p id="s3-pack-sha" style="font-family:var(--font-mono);font-size:.69rem;color:var(--px-ok);margin:0 0 .8rem;word-break:break-all"></p>
          <div class="actions">
            <button type="button" class="btn btn-primary" id="s3-dl-json">Download Signed Protocol (.json)</button>
            <button type="button" class="btn" id="s3-send-verifier">Verify Protocol Hash Above ↑</button>
            <button type="button" class="btn" onclick="window.print()">Print / PDF Pack</button>
            <a class="btn" href="contact.html?preset=coolops#inquire">Send to Periastra Under NDA →</a>
          </div>
        </div>
      </div>
    </section>"""

    page(
        "diligence.html",
        body,
        title="Technical Dossier & Cryptographic Verification Suite | Periastra Labs",
        description="Single executive URL uniting Periastra CoolOps, PNN, RLVR, and Guard with empirical verification ledgers, live WebCrypto SHA-256 receipt verifier, Stage 3 partner pack generator, and direct NDA/pilot scoping.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_conformal_calibrator():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Split-Conformal Uncertainty & OOD Coverage Calibrator",
                "path": "workbench/conformal-calibrator.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 finite-sample split-conformal calibration tool computing exact Vovk/Lei quantiles q_{1-alpha}, empirical coverage curves, Two-Sample KS OOD shift detection, LaTeX booktabs tables, and WebCrypto SHA-256 receipts.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-conformal-calibrator.js?v={v("assets/v3/tool-conformal-calibrator.js")}"></script>'
        + """
  <style>
    .cc-wrap { padding: 4.2rem 0 3.5rem; }
    .cc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .cc-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .cc-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .cc-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .cc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .cc-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .cc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .cc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .cc-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .cc-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .85rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .cc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .9rem; }
    .cc-cv-wrap canvas { width: 100%; display: block; }
    .cc-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .75rem .85rem; font-family: var(--font-mono); font-size: .71rem; line-height: 1.5; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .cc-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="cc-wrap" data-conformal-tool>
      <div class="wrap">
        <p class="cc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · distribution-FREE UQ · split-conformal</p>
        <h1 style="margin:0 0 .55rem">Offline Split-Conformal Uncertainty &amp; OOD Coverage Calibrator</h1>
        <p class="lede" style="max-width:76ch">Load a local model residuals CSV (<code>split,y_true,y_pred</code>) or inspect 4 engineering presets to compute exact finite-sample split-conformal quantiles <code>q_{1-&alpha;} = s_{(&lceil;(n+1)(1-&alpha;)&rceil;)}</code>, empirical coverage across <code>&alpha; &isin; [0.01, 0.25]</code>, Two-Sample KS OOD distribution-shift alerts, publication-ready LaTeX <code>booktabs</code> tables, and WebCrypto SHA-256 receipts.</p>

        <div class="cc-presets" role="group" aria-label="Load split-conformal calibration presets">
          <button type="button" class="is-active" data-cc-preset="coolops_mismatch">CoolOps Mismatch Plant</button>
          <button type="button" data-cc-preset="ood_shift">OOD +2.35°C Drift Collapse</button>
          <button type="button" data-cc-preset="hetero">Heteroscedastic CFD Surrogate</button>
          <button type="button" data-cc-preset="gaussian">Clean Gaussian Exchangeable</button>
        </div>

        <div class="cc-card">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.75rem;margin-bottom:.7rem">
            <span id="cc-status-pill" class="of-pill is-ok" style="margin:0">Exchangeable &amp; calibrated</span>
            <div style="display:flex;flex-wrap:wrap;gap:.75rem;align-items:center;font-family:var(--font-mono);font-size:.71rem;color:var(--ink-2)">
              <label>Miscoverage &alpha;:
                <select id="cc-alpha" style="background:var(--px-card-2);border:1px solid rgba(212,155,84,.3);border-radius:6px;padding:.32rem .48rem;color:var(--px-ink);font-family:var(--font-mono);font-size:.74rem">
                  <option value="0.10">0.10 (90% PI)</option>
                  <option value="0.05" selected>0.05 (95% PI)</option>
                  <option value="0.01">0.01 (99% PI)</option>
                </select>
              </label>
              <label>Upload CSV: <input id="cc-file" type="file" accept=".csv,.txt" style="font-size:.7rem;color:var(--px-accent)"></label>
            </div>
          </div>
          <p id="cc-filename" style="font-family:var(--font-mono);font-size:.7rem;color:var(--px-ok);margin:0 0 .75rem">Preset: CoolOps Independent-Plant Mismatch Residuals (240 rows)</p>

          <dl class="cc-kpis">
            <div><dt>Conformal Quantile q</dt><dd id="cc-out-q" style="color:var(--px-ok)">—</dd></div>
            <div><dt>Empirical Test Coverage</dt><dd id="cc-out-cov">—</dd></div>
            <div><dt>Test Set MAE</dt><dd id="cc-out-mae">—</dd></div>
            <div><dt>Mean Signed Bias</dt><dd id="cc-out-bias">—</dd></div>
            <div><dt>Two-Sample KS Shift</dt><dd id="cc-out-ks">—</dd></div>
            <div><dt>Split Sample Sizes</dt><dd id="cc-out-n">—</dd></div>
          </dl>

          <div class="cc-cv-wrap">
            <canvas id="cc-cv" width="680" height="265" role="img" aria-label="Dual chart showing split-conformal empirical vs nominal coverage curve on the left and test-set prediction intervals with uncovered outliers on the right"></canvas>
          </div>

          <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Calibration Table (booktabs)</h2>
          <pre id="cc-latex" class="cc-pre"></pre>
          <div id="cc-sha" class="cc-sha">WebCrypto SHA-256 Receipt: computing...</div>

          <div class="actions">
            <button type="button" class="btn btn-primary" id="cc-copy-latex">Copy LaTeX Table</button>
            <button type="button" class="btn" id="cc-dl-json">Export Receipt JSON</button>
            <button type="button" class="btn" id="cc-dl-csv">Download Sample CSV</button>
            <a class="btn" href="../diligence.html#receipt-verifier">Verify in Diligence Room →</a>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/conformal-calibrator.html",
        body,
        title="Split-Conformal Uncertainty & OOD Coverage Calibrator | Periastra Workbench",
        description="Free offline browser float64 split-conformal calibration tool computing exact Vovk/Lei finite-sample quantiles, empirical coverage curves, KS OOD shift alerts, and LaTeX tables.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_hbm4_thermal():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "16-Hi / 32-Hi HBM4 Coupled Arrhenius Leakage & JEDEC Refresh Runaway Solver",
                "path": "workbench/hbm4-thermal.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free zero-upload float64 K-tier 3D-HBM4 thermal-refresh continuation solver computing exact Saddle-Node Thermal Runaway Fold Q_crit, JEDEC 2^(ΔT/10) amplification, vertical tier gradients, and shareable URLs.",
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
    .hm-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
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
        <p class="hm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · diffcool-3D · saddle-NODE bifurcation</p>
        <h1 style="margin:0 0 .55rem">16-Hi / 32-Hi HBM4 Coupled Thermal Runaway Solver</h1>
        <p class="lede" style="max-width:74ch">Solves the coupled nonlinear K-tier 3D-HBM vertical thermal network in browser <code>float64</code> — uniting <strong>Arrhenius leakage</strong> <code>exp[(E_a/k_B)(1/T_ref &minus; 1/T)]</code> and <strong>JEDEC <code>2<sup>(&Delta;T/10)</sup></code> refresh self-heating</strong>. Sweeps continuation equilibrium to pinpoint the exact Saddle-Node Thermal Runaway Fold <code>Q_crit</code> where no steady-state cooling solution exists.</p>

        <div class="hm-presets" role="group" aria-label="Select 3D HBM thermal stack preset">
          <button type="button" class="is-active" data-hbm-preset="hbm4_16hi">16-Hi HBM4 Nominal (56 W)</button>
          <button type="button" data-hbm-preset="hbm4_32hi">32-Hi 32-Hi HBM (72 W)</button>
          <button type="button" data-hbm-preset="hbm3e_12hi">12-Hi HBM3E Production</button>
          <button type="button" data-hbm-preset="edge_runaway">24-Hi Past Fold Wall (Runaway Test)</button>
        </div>

        <div class="hm-grid">
          <div class="hm-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Stack &amp; Packaging Parameters</h2>
            <div class="hm-fields">
              <label>DRAM Tiers (K-Hi)<input id="hbm-tiers" type="number" step="4" min="4" max="36" value="16"></label>
              <label>DRAM Stack Q (W)<input id="hbm-qstack" type="number" step="2" min="5" max="150" value="42"></label>
              <label>Base Logic Die Q (W)<input id="hbm-qbase" type="number" step="1" min="1" max="50" value="14"></label>
              <label>Cold-Plate T_cool (°C)<input id="hbm-tcool" type="number" step="1" min="15" max="55" value="32"></label>
              <label>Top Cold-Plate R_cp (K/W)<input id="hbm-rcp" type="number" step="0.02" min="0.1" max="1.2" value="0.35"></label>
              <label>Inter-Tier TSV R_tsv (K/W)<input id="hbm-rtier" type="number" step="0.005" min="0.01" max="0.25" value="0.045"></label>
              <label>Base Leakage Share (%)<input id="hbm-leak" type="number" step="1" min="2" max="45" value="16"></label>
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
              <div><dt>Saddle-Node Fold Q_crit</dt><dd id="hbm-out-qcrit">—</dd></div>
              <div><dt>Power Margin to Fold</dt><dd id="hbm-out-mw">—</dd></div>
              <div><dt>Margin to 95°C JEDEC</dt><dd id="hbm-out-mc">—</dd></div>
            </dl>
            <div class="hm-cv-wrap">
              <canvas id="hbm-cv" width="640" height="275" aria-label="Dual chart showing HBM4 saddle-node thermal runaway continuation fold curve and vertical K-tier temperature profile"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Physics · Exact bottom-up vertical heat-flux closure with Arrhenius leakage + JEDEC refresh multiplier above 85 °C; binary-refined saddle-node fold boundary in browser RAM.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/hbm4-thermal.html",
        body,
        title="16-Hi / 32-Hi HBM4 Coupled Thermal Runaway Solver | Periastra Workbench",
        description="Free browser float64 3D-HBM4 thermal-refresh continuation solver finding the exact Saddle-Node Thermal Runaway Fold Q_crit under Arrhenius leakage and JEDEC 2^(ΔT/10) refresh feedback.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_hts_quench():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "20 T REBCO HTS Fusion Magnet Quench & Hot-Spot MIITS Simulator",
                "path": "workbench/hts-quench.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free browser float64 RK4 cryogenic quench simulator with NIST copper resistivity ρ_Cu(T, RRR, B), Debye-Einstein heat capacity, dump-resistor circuit, MIITS integral, and CSV/JSON export.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hts-quench.js?v={v("assets/v3/tool-hts-quench.js")}"></script>'
        + """
  <style>
    .hq-wrap { padding: 4.2rem 0 3.5rem; }
    .hq-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hq-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .hq-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .hq-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .hq-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hq-grid { grid-template-columns: minmax(0, 1fr); } }
    .hq-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hq-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .hq-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .hq-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .hq-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .hq-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .hq-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .hq-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .hq-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .hq-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .hq-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="hq-wrap" data-hts-tool>
      <div class="wrap">
        <p class="hq-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · fusion magnetics · cryogenic quench RK4</p>
        <h1 style="margin:0 0 .55rem">20 T REBCO HTS Fusion Magnet Quench &amp; MIITS Simulator</h1>
        <p class="lede" style="max-width:74ch">4th-order Runge–Kutta (<code>dt = 5 ms</code>) adiabatic hot-spot integrator for copper-stabilized REBCO high-field fusion coils. Couples <strong>Bloch–Gr&uuml;neisen + Kohler magnetoresistance <code>&rho;_Cu(T, RRR, B)</code></strong> with Debye–Einstein cryogenic heat capacity, detection/breaker delay <code>t_det</code>, and external dump resistor <code>R_dump</code> to certify hot-spot temperature and MIITS.</p>

        <div class="hq-presets" role="group" aria-label="Load HTS fusion magnet quench design presets">
          <button type="button" class="is-active" data-hts-preset="compact_tf">20 T Compact Tokamak TF (24 kA)</button>
          <button type="button" data-hts-preset="fast_dump">Fast-Dump Protected (50 ms)</button>
          <button type="button" data-hts-preset="delayed_burnout">Delayed Detection Burnout (&gt; 300 K)</button>
          <button type="button" data-hts-preset="high_margin">14 T High-Margin Coil (18 kA)</button>
        </div>

        <div class="hq-grid">
          <div class="hq-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Coil &amp; Dump-Circuit Parameters</h2>
            <div class="hq-fields">
              <label>Operating I_0 (A)<input id="hts-i0" type="number" step="500" min="1000" max="80000" value="24000"></label>
              <label>Cu Stabilizer A_Cu (mm²)<input id="hts-acu" type="number" step="5" min="20" max="800" value="260"></label>
              <label>Copper RRR<input id="hts-rrr" type="number" step="10" min="20" max="400" value="100"></label>
              <label>Peak Field B (T)<input id="hts-b" type="number" step="1" min="0" max="30" value="20"></label>
              <label>Bath Temp T_op (K)<input id="hts-top" type="number" step="1" min="4.2" max="50" value="20"></label>
              <label>Inductance L (H)<input id="hts-l" type="number" step="0.02" min="0.02" max="5" value="0.28"></label>
              <label>Dump Resistor R_d (&Omega;)<input id="hts-rdump" type="number" step="0.005" min="0.005" max="0.5" value="0.12"></label>
              <label>Detection Delay t_det (ms)<input id="hts-tdet" type="number" step="10" min="5" max="600" value="100"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="hts-dl-csv">Export Waveform CSV</button>
              <button type="button" class="btn" id="hts-dl-json">Export Verification JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../fusion-mhd-ml.html">HELIX-FCI Fusion MHD →</a>
              <a class="btn" href="../pnn.html">Periastra PNN Quench Surrogate →</a>
            </div>
          </div>

          <div class="hq-card">
            <div id="hts-badge" class="of-pill is-ok">SAFE magnet DUMP</div>
            <dl class="hq-kpis">
              <div><dt>Peak Hot-Spot T_hot</dt><dd id="hts-out-thot">—</dd></div>
              <div><dt>Quench Load (MIITS)</dt><dd id="hts-out-miits">—</dd></div>
              <div><dt>Peak Dump Voltage</dt><dd id="hts-out-vdump">—</dd></div>
              <div><dt>Stored Energy E_mag</dt><dd id="hts-out-energy">—</dd></div>
              <div><dt>Dump Constant &tau; = L/R</dt><dd id="hts-out-tau">—</dd></div>
              <div><dt>Cu Current Density J</dt><dd id="hts-out-jcu">—</dd></div>
            </dl>
            <div class="hq-cv-wrap">
              <canvas id="hts-cv" width="640" height="275" aria-label="HTS fusion magnet quench transient plotting hot-spot temperature in Kelvin and coil current decay in kiloamperes"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Physics · Adiabatic worst-case hot-spot integral C_v(T) dT/dt = J_Cu(t)² ρ_Cu(T, RRR, B) integrated via 4th-order Runge–Kutta in browser float64.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/hts-quench.html",
        body,
        title="20 T REBCO HTS Magnet Quench & MIITS Simulator | Periastra Workbench",
        description="Free zero-upload float64 RK4 cryogenic HTS fusion magnet quench simulator with NIST copper magnetoresistance, Debye heat capacity, MIITS integral, and CSV/JSON waveform export.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_ev_4c():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "EV 21700 4C Fast-Charge ECM & Arrhenius SEI Thermal Runaway Simulator",
                "path": "workbench/ev-4c-runaway.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free zero-upload browser float64 EV 21700 fast-charge simulator coupling temperature-dependent internal resistance R0(T), First-Law heat balance, Hatchard/Kim Arrhenius SEI decomposition, thermal derating, and CSV/JSON waveform export.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-ev-4c-runaway.js?v={v("assets/v3/tool-ev-4c-runaway.js")}"></script>'
        + """
  <style>
    .ev-wrap { padding: 4.2rem 0 3.5rem; }
    .ev-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .ev-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .ev-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .ev-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .ev-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .ev-grid { grid-template-columns: minmax(0, 1fr); } }
    .ev-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .ev-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .ev-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .ev-fields input, .ev-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .ev-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .ev-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .ev-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .ev-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .ev-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .86rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .ev-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .ev-cv-wrap canvas { width: 100%; display: block; }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .8rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
  </style>"""
    )

    body = """
    <section class="ev-wrap" data-ev-tool>
      <div class="wrap">
        <p class="ev-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · automotive EV · ECM + arrhenius SEI</p>
        <h1 style="margin:0 0 .55rem">EV 21700 4C Fast-Charge &amp; Arrhenius SEI Runaway Simulator</h1>
        <p class="lede" style="max-width:74ch">Couples temperature-dependent cell impedance <code>R_0(T)</code>, First-Law lumped 21700 heat balance, and <strong>Hatchard/Kim Arrhenius SEI decomposition kinetics</strong> in browser <code>float64</code>. Compare Periastra closed-loop thermal derating against uncontrolled 5C charging or aged high-impedance cells approaching exothermic runaway.</p>

        <div class="ev-presets" role="group" aria-label="Load EV 21700 fast-charge thermal presets">
          <button type="button" class="is-active" data-ev-preset="fast_4c_liquid">4C Liquid-Cooled + Derate (Safe)</button>
          <button type="button" data-ev-preset="uncontrolled_5c">5.2C Uncontrolled Hot Ambient</button>
          <button type="button" data-ev-preset="aged_cell_hot">Aged Cell + Weak Cooling (Runaway)</button>
          <button type="button" data-ev-preset="winter_2c">Winter 2C Cold-Impedance Charge</button>
        </div>

        <div class="ev-grid">
          <div class="ev-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">21700 Cell &amp; Cooling Inputs</h2>
            <div class="ev-fields">
              <label>Cell Capacity (Ah)<input id="ev-cap" type="number" step="0.1" min="1" max="10" value="5.0"></label>
              <label>Charge C-Rate<input id="ev-crate" type="number" step="0.2" min="0.5" max="7" value="4.0"></label>
              <label>Internal R_0 (m&Omega;)<input id="ev-r0" type="number" step="0.5" min="5" max="60" value="22.0"></label>
              <label>Cooling HTC (W/m²K)<input id="ev-htc" type="number" step="5" min="5" max="400" value="95"></label>
              <label>Ambient T_amb (°C)<input id="ev-tamb" type="number" step="1" min="-10" max="55" value="26"></label>
              <label>Thermal Derating
                <select id="ev-derate"><option value="1" selected>Active (Target &le; 56°C)</option><option value="0">Disabled (Constant C)</option></select>
              </label>
              <label>Start SOC (%)<input id="ev-soc0" type="number" step="5" min="0" max="70" value="10"></label>
              <label>Target SOC (%)<input id="ev-soc1" type="number" step="5" min="30" max="100" value="80"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="ev-dl-csv">Export Waveform CSV</button>
              <button type="button" class="btn" id="ev-dl-json">Export Verification JSON</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../projects/battery-thermal-management.html">3P4S Battery CHT Study →</a>
              <a class="btn" href="../rlvr.html">Periastra RLVR Battery Env →</a>
            </div>
          </div>

          <div class="ev-card">
            <div id="ev-badge" class="of-pill is-ok">Thermally SAFE FAST charge</div>
            <dl class="ev-kpis">
              <div><dt>Peak Cell T_cell</dt><dd id="ev-out-peak">—</dd></div>
              <div><dt>10→80% Charge Time</dt><dd id="ev-out-time">—</dd></div>
              <div><dt>Max Heating dT/dt</dt><dd id="ev-out-rate">—</dd></div>
              <div><dt>SEI Consumed</dt><dd id="ev-out-sei">—</dd></div>
              <div><dt>Margin to 60°C Wall</dt><dd id="ev-out-margin">—</dd></div>
              <div><dt>Final SOC Reached</dt><dd id="ev-out-soc">—</dd></div>
            </dl>
            <div class="ev-cv-wrap">
              <canvas id="ev-cv" width="640" height="275" aria-label="EV 21700 fast-charge transient plotting cell temperature in degrees Celsius and state of charge percentage"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Physics · First-Law cylindrical 21700 energy balance (m = 69 g, c_p = 980 J/kg·K) with Arrhenius R_0(T) and Hatchard SEI exothermic decomposition.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/ev-4c-runaway.html",
        body,
        title="EV 21700 4C Fast-Charge & Arrhenius SEI Runaway Simulator | Periastra Workbench",
        description="Free browser float64 EV 21700 fast-charge simulator coupling R0(T), First-Law thermal balance, Hatchard Arrhenius SEI decomposition, closed-loop thermal derating, and CSV/JSON exports.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_kepler_symplectic():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Multi-Orbit Symplectic vs. Euler/RK4 Kepler Orbital Propagator",
                "path": "workbench/kepler-symplectic.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free zero-upload browser float64 orbital mechanics verifier comparing Störmer–Verlet Symplectic vs. Explicit Euler and RK4 across eccentric Keplerian orbits with exact angular momentum and Hamiltonian energy-drift diagnostics.",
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
    .kp-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .kp-grid { grid-template-columns: minmax(0, 1fr); } }
    .kp-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .kp-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .72rem; }
    .kp-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .69rem; color: var(--ink-2); }
    .kp-fields input, .kp-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .kp-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .kp-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .kp-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .kp-kpis dt { font-family: var(--font-mono); font-size: .61rem; color: var(--ink-3); text-transform: uppercase; }
    .kp-kpis dd { margin: .18rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .kp-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .kp-cv-wrap canvas { width: 100%; display: block; }
  </style>"""
    )

    body = """
    <section class="kp-wrap" data-kepler-tool>
      <div class="wrap">
        <p class="kp-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · aerospace &amp; hamiltonian mechanics · symplectic verifier</p>
        <h1 style="margin:0 0 .55rem">Multi-Orbit Symplectic vs. Euler / RK4 Kepler Propagator</h1>
        <p class="lede" style="max-width:74ch">Demonstrates why structure-preserving geometric integrators are mandatory for long-horizon astrodynamics and RLVR orbital environments. Compares <strong>St&ouml;rmer–Verlet Symplectic</strong> (exact <code>&lt; 10⁻¹⁴</code> angular momentum conservation &amp; zero secular energy drift) against Explicit Euler and classic RK4 across eccentric orbits live in browser <code>float64</code>.</p>

        <div class="kp-presets" role="group" aria-label="Load Keplerian orbital propagation presets">
          <button type="button" class="is-active" data-kep-preset="gto">GTO Transfer (e = 0.72 · vs Euler)</button>
          <button type="button" data-kep-preset="molniya">Molniya Orbit (e = 0.74 · 80 Orbits vs RK4)</button>
          <button type="button" data-kep-preset="leo_long">LEO 150-Orbit Endurance (e = 0.15)</button>
          <button type="button" data-kep-preset="comet_extreme">High-Eccentricity Comet (e = 0.82)</button>
        </div>

        <div class="kp-grid">
          <div class="kp-card">
            <h2 style="font-size:1rem;margin:0 0 .85rem;color:var(--px-ink)">Orbital &amp; Integrator Parameters</h2>
            <div class="kp-fields">
              <label>Eccentricity e<input id="kep-ecc" type="number" step="0.02" min="0" max="0.86" value="0.72"></label>
              <label>Orbit Count<input id="kep-orbits" type="number" step="5" min="5" max="250" value="40"></label>
              <label>Steps / Orbit<input id="kep-steps" type="number" step="20" min="40" max="500" value="120"></label>
              <label>Baseline Integrator
                <select id="kep-cmp"><option value="euler" selected>Explicit Euler</option><option value="rk4">Classic RK4</option></select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="kep-dl-json">Export Verification JSON</button>
              <a class="btn" href="../rlvr.html">Periastra RLVR Orbital Env →</a>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../projects/satellite-servicing.html">Satellite Servicing Study →</a>
            </div>
          </div>

          <div class="kp-card">
            <dl class="kp-kpis">
              <div><dt>Symplectic Max |ΔE/E₀|</dt><dd id="kep-out-syme" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Symplectic Max |ΔL/L₀|</dt><dd id="kep-out-syml" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Baseline Max |ΔE/E₀|</dt><dd id="kep-out-basee" style="color:var(--px-warn)">—</dd></div>
              <div><dt>Baseline Max |ΔL/L₀|</dt><dd id="kep-out-basel" style="color:var(--px-warn)">—</dd></div>
              <div><dt>Drift Advantage</dt><dd id="kep-out-ratio">—</dd></div>
              <div><dt>Executed Steps</dt><dd id="kep-out-steps">—</dd></div>
            </dl>
            <div class="kp-cv-wrap">
              <canvas id="kep-cv" width="640" height="280" aria-label="Dual orbital mechanics chart comparing symplectic and non-symplectic 2D Kepler trajectories and log10 Hamiltonian energy drift"></canvas>
            </div>
            <p style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-3);margin:.75rem 0 0">Geometric mechanics · Velocity Verlet preserves the symplectic 2-form dp ∧ dq and angular momentum L = r × p exactly up to floating-point rounding.</p>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/kepler-symplectic.html",
        body,
        title="Multi-Orbit Symplectic vs. Euler/RK4 Kepler Propagator | Periastra Workbench",
        description="Free browser float64 orbital mechanics propagator proving exact symplectic angular momentum conservation (< 1e-14) and zero secular energy drift vs. Euler and RK4.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_psychrometric():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "ASHRAE W1-W5 Data-Center Psychrometric & Free-Cooling Envelope Explorer",
                "path": "workbench/psychrometric-chart.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Interactive browser float64 psychrometric chart with ASHRAE A1 recommended envelope, W17-W45 liquid-cooling dew-point safety floor, Alduchov-Eskridge saturation curves, Stull wet-bulb temperatures, and 6-hub annual free-cooling overlay.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-psychrometric.js?v={v("assets/v3/tool-psychrometric.js")}"></script>'
        + """
  <style>
    .psy-wrap { padding: 4.2rem 0 3.5rem; }
    .psy-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .psy-grid { display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 1.2rem; align-items: start; margin-top: 1.15rem; }
    @media (max-width: 920px) { .psy-grid { grid-template-columns: minmax(0, 1fr); } }
    .psy-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .psy-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .62rem; }
    .psy-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .psy-fields input, .psy-fields select { background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem; color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%; }
    .of-pill { display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px; font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .85rem; }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .psy-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .psy-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .psy-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .psy-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .psy-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .85rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .psy-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .psy-cv-wrap canvas { width: 100%; display: block; cursor: crosshair; }
  </style>"""
    )

    body = """
    <section class="psy-wrap" data-psychro-tool>
      <div class="wrap">
        <p class="psy-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · ASHRAE TC 9.9 · W1–W5 liquid cooling</p>
        <h1 style="margin:0 0 .55rem">ASHRAE W1–W5 Psychrometric &amp; Free-Cooling Envelope Explorer</h1>
        <p class="lede" style="max-width:76ch">Click anywhere on the psychrometric chart or adjust hall dry-bulb, relative humidity, barometric altitude, and coolant supply temperature <code>T_sup</code>. Computes exact Alduchov–Eskridge dew point, Stull wet bulb, humidity ratio <code>W</code>, moist-air enthalpy <code>h</code>, and overlays 365-day hourly climate clouds against the ASHRAE A1 polygon and live <code>T_dew + 2.0 °C</code> condensation barrier.</p>

        <div class="psy-grid">
          <div class="psy-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Hall &amp; Coolant State</h2>
            <div class="psy-fields">
              <label>Hall Dry-Bulb T_db (°C)<input id="psy-tdb" type="number" step="0.5" min="0" max="48" value="25.0"></label>
              <label>Hall Relative Humidity RH (%)<input id="psy-rh" type="number" step="1" min="5" max="100" value="50"></label>
              <label>Coolant Supply T_sup (°C)<input id="psy-tsup" type="number" step="0.5" min="12" max="45" value="26.0"></label>
              <label>Site Altitude (m ASL)<input id="psy-alt" type="number" step="50" min="0" max="3000" value="0"></label>
              <label>365-Day Climate Hub Overlay
                <select id="psy-hub">
                  <option value="milan" selected>Milan, Italy</option>
                  <option value="texas">West Texas, USA</option>
                  <option value="ashburn">Ashburn, Virginia</option>
                  <option value="dublin">Dublin, Ireland</option>
                  <option value="frankfurt">Frankfurt, Germany</option>
                  <option value="singapore">Singapore</option>
                </select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="psy-dl-json">Export State JSON</button>
              <a class="btn" href="dlc-sizer.html">Size Full AI Pod →</a>
            </div>
          </div>

          <div class="psy-card">
            <div id="psy-status-pill" class="of-pill is-ok">DEW-SAFE · W27</div>
            <dl class="psy-kpis">
              <div><dt>Dew Point T_dew</dt><dd id="psy-out-td" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Wet-Bulb T_wb</dt><dd id="psy-out-twb">—</dd></div>
              <div><dt>Humidity Ratio W</dt><dd id="psy-out-w">—</dd></div>
              <div><dt>Moist Enthalpy h</dt><dd id="psy-out-h">—</dd></div>
              <div><dt>Min Safe T_sup (+2°C)</dt><dd id="psy-out-min" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Dry Free-Cool &amp; Class</dt><dd id="psy-out-free">—</dd></div>
            </dl>
            <div class="psy-cv-wrap">
              <canvas id="psy-cv" width="680" height="350" role="img" aria-label="Interactive ASHRAE psychrometric chart plotting humidity ratio vs dry-bulb temperature with RH curves, ASHRAE A1 envelope, dew-point condensation floor, and 365-day climate scatter"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/psychrometric-chart.html",
        body,
        title="ASHRAE W1-W5 Psychrometric & Free-Cooling Explorer | Periastra Workbench",
        description="Interactive browser float64 psychrometric chart with ASHRAE A1 envelope, W17-W45 dew-point floor, Alduchov-Eskridge saturation, Stull wet-bulb, and 6-hub climate free-cooling overlay.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_coldplate_pareto():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Cold-Plate Thermal-Hydraulic Pareto optimiser",
                "path": "workbench/coldplate-pareto.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 multi-objective Pareto optimiser sweeping 288 microchannel cold-plate geometries via Shah-London/Gnielinski Nu and fin efficiency eta_f to extract the R_th vs hydraulic pumping power trade-off front.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-coldplate-pareto.js?v={v("assets/v3/tool-coldplate-pareto.js")}"></script>'
        + """
  <style>
    .par-wrap { padding: 4.2rem 0 3.5rem; }
    .par-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .par-grid { display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 1.2rem; align-items: start; margin-top: 1.15rem; }
    @media (max-width: 920px) { .par-grid { grid-template-columns: minmax(0, 1fr); } }
    .par-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .par-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .62rem; }
    .par-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .par-fields input, .par-fields select { background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem; color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%; }
    .par-kpis { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    .par-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .par-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .par-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .par-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .par-cv-wrap canvas { width: 100%; display: block; cursor: pointer; }
  </style>"""
    )

    body = """
    <section class="par-wrap" data-pareto-tool>
      <div class="wrap">
        <p class="par-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · multi-objective optimization · pareto front</p>
        <h1 style="margin:0 0 .55rem">Cold-Plate Thermal-Hydraulic Pareto optimiser</h1>
        <p class="lede" style="max-width:76ch">Evaluates <strong>288 microchannel cold-plate candidate geometries</strong> live in browser <code>float64</code> (exact Shah–London/Gnielinski <code>Nu</code>, Sieder–Tate viscosity correction, analytical fin efficiency <code>&eta;_f</code>), filters feasible designs against <code>&Delta;P_max</code> and <code>T_max &le; 85 °C</code>, extracts the strict non-dominated Pareto front trading off <code>R_th</code> vs. hydraulic pumping power <code>P_pump</code>, and highlights the optimal Knee Point.</p>

        <div class="par-grid">
          <div class="par-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Constraints &amp; Boundary Conditions</h2>
            <div class="par-fields">
              <label>Die Heat Flux q″ (W/cm²)<input id="par-q" type="number" step="5" min="30" max="220" value="95"></label>
              <label>Coolant Inlet T_in (°C)<input id="par-tin" type="number" step="0.5" min="15" max="42" value="24"></label>
              <label>Max Allowable &Delta;P (kPa)<input id="par-dpmax" type="number" step="10" min="20" max="300" value="120"></label>
              <label>Coolant
                <select id="par-fluid">
                  <option value="pg25" selected>PG25 (25% Glycol)</option>
                  <option value="water">DI Water</option>
                </select>
              </label>
              <label>Solid Substrate
                <select id="par-mat">
                  <option value="390" selected>Cu-11000 Copper (390 W/m·K)</option>
                  <option value="167">Al-6061 Aluminum (167 W/m·K)</option>
                  <option value="148">Silicon Microchannel (148 W/m·K)</option>
                </select>
              </label>
            </div>
            <p id="par-out-count" style="font-family:var(--font-mono);font-size:.71rem;color:var(--px-ok);margin:.85rem 0 0">—</p>
            <div class="actions" style="margin-top:.95rem">
              <button type="button" class="btn btn-primary" id="par-dl-csv">Export Pareto CSV</button>
              <a class="btn" href="coldplate-designer.html">Inspect in 2D CAD →</a>
            </div>
          </div>

          <div class="par-card">
            <dl class="par-kpis">
              <div style="grid-column:1 / -1"><dt>Selected Pareto Geometry (Click any highlighted node)</dt><dd id="par-out-geom" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Unit Thermal Resistance R_th</dt><dd id="par-out-rth">—</dd></div>
              <div><dt>Hydraulic Pump Power &amp; &Delta;P</dt><dd id="par-out-pump">—</dd></div>
              <div><dt>Predicted Peak T_max</dt><dd id="par-out-tmax">—</dd></div>
              <div><dt>Flow Regime &amp; Fin Efficiency</dt><dd id="par-out-re">—</dd></div>
            </dl>
            <div class="par-cv-wrap">
              <canvas id="par-cv" width="680" height="310" role="img" aria-label="Multi-objective Pareto scatter plot of cold-plate unit thermal resistance R_th versus hydraulic pumping power P_pump across 288 microchannel geometries"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/coldplate-pareto.html",
        body,
        title="Cold-Plate Thermal-Hydraulic Pareto Optimizer | Periastra Workbench",
        description="Free browser float64 multi-objective microchannel cold-plate Pareto optimiser trading off unit thermal resistance R_th against hydraulic pumping power across 288 geometries.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_mcmc_diagnostics():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Bayesian MCMC Gelman-Rubin Split-Rhat & ESS Auditor",
                "path": "workbench/mcmc-diagnostics.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 Bayesian MCMC convergence auditor computing Vehtari/Gelman split-Rhat, Geyer initial-positive-sequence ESS, MCSE, 95% credible intervals, trace & ACF plots, and LaTeX booktabs tables.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-mcmc-diagnostics.js?v={v("assets/v3/tool-mcmc-diagnostics.js")}"></script>'
        + """
  <style>
    .mc-wrap { padding: 4.2rem 0 3.5rem; }
    .mc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .mc-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .mc-presets button { background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem; color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer; }
    .mc-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .mc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .of-pill { display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px; font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem; }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .mc-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .mc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .mc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .mc-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .mc-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .85rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .mc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .9rem; }
    .mc-cv-wrap canvas { width: 100%; display: block; }
    .mc-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .75rem .85rem; font-family: var(--font-mono); font-size: .71rem; line-height: 1.5; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .mc-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="mc-wrap" data-mcmc-tool>
      <div class="wrap">
        <p class="mc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · bayesian inference · vehtari / gelman–rubin</p>
        <h1 style="margin:0 0 .55rem">Bayesian MCMC Split-R&#770; &amp; Effective Sample Size Diagnostics</h1>
        <p class="lede" style="max-width:76ch">Drop any multi-chain posterior CSV (<code>chain,iter,param</code>) or inspect 4 canonical cosmology &amp; MCMC diagnostics scenarios. Computes exact <strong>Vehtari–Gelman Split-R&#770;</strong> across <code>2M</code> split chains, <strong>Geyer Initial-Positive-Sequence ESS</strong>, Monte Carlo Standard Error (MCSE), 95% credible intervals, dual trace + lag-ACF plots, and direct publication LaTeX <code>booktabs</code> table.</p>

        <div class="mc-presets" role="group" aria-label="Load Bayesian MCMC convergence diagnostic presets">
          <button type="button" class="is-active" data-mcmc-preset="converged">Converged H₀ Posterior</button>
          <button type="button" data-mcmc-preset="drift">Non-Stationary Drift</button>
          <button type="button" data-mcmc-preset="bimodal">Bimodal Stuck Chain</button>
          <button type="button" data-mcmc-preset="autocorr">High-ACF Random Walk</button>
        </div>

        <div class="mc-card">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.75rem;margin-bottom:.7rem">
            <span id="mcmc-status-pill" class="of-pill is-ok" style="margin:0">Converged</span>
            <label style="font-family:var(--font-mono);font-size:.71rem;color:var(--ink-2)">Upload Multi-Chain CSV: <input id="mcmc-file" type="file" accept=".csv,.txt" style="font-size:.7rem;color:var(--px-accent)"></label>
          </div>
          <p id="mcmc-filename" style="font-family:var(--font-mono);font-size:.7rem;color:var(--px-ok);margin:0 0 .75rem">Preset: Converged 4-Chain Cosmology H0 Posterior (1,200 draws)</p>

          <dl class="mc-kpis">
            <div><dt>Gelman–Rubin Split-R&#770;</dt><dd id="mcmc-out-rhat" style="color:var(--px-ok)">—</dd></div>
            <div><dt>Effective Sample Size (ESS)</dt><dd id="mcmc-out-ess" style="color:var(--px-ok)">—</dd></div>
            <div><dt>Posterior Mean ± SD</dt><dd id="mcmc-out-mean">—</dd></div>
            <div><dt>95% Credible Interval</dt><dd id="mcmc-out-ci">—</dd></div>
            <div><dt>Monte Carlo SE (MCSE)</dt><dd id="mcmc-out-mcse">—</dd></div>
            <div><dt>Chain Geometry</dt><dd id="mcmc-out-draws">—</dd></div>
          </dl>

          <div class="mc-cv-wrap">
            <canvas id="mcmc-cv" width="680" height="275" role="img" aria-label="Dual Bayesian MCMC diagnostic chart showing multi-chain posterior traces on the left and lag 1 to 25 autocorrelation function bars on the right"></canvas>
          </div>

          <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Diagnostics Table (booktabs)</h2>
          <pre id="mcmc-latex" class="mc-pre"></pre>
          <div id="mcmc-sha" class="mc-sha">WebCrypto SHA-256 Receipt: computing...</div>

          <div class="actions">
            <button type="button" class="btn btn-primary" id="mcmc-copy-latex">Copy LaTeX Table</button>
            <button type="button" class="btn" id="mcmc-dl-json">Export Receipt JSON</button>
            <button type="button" class="btn" id="mcmc-dl-csv">Download Sample CSV</button>
            <a class="btn" href="../contact.html?preset=audit#inquire">Scope Bayesian Verification →</a>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/mcmc-diagnostics.html",
        body,
        title="Bayesian MCMC Split-Rhat & Effective Sample Size Diagnostics | Periastra Workbench",
        description="Free offline browser float64 Bayesian MCMC convergence auditor computing Vehtari/Gelman split-Rhat, Geyer initial-positive-sequence ESS, MCSE, trace & ACF plots, and LaTeX tables.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_pipe_network():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Liquid-Cooling Manifold & Pipe Network Hydraulic Solver",
                "path": "workbench/pipe-network-dp.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 parallel rack manifold hydraulic solver using Colebrook-White Darcy-Weisbach friction for U-type and Z-type headers with flow maldistribution and starvation diagnostics.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pipe-network.js?v={v("assets/v3/tool-pipe-network.js")}"></script>'
        + """
  <style>
    .pn2-wrap { padding: 4.2rem 0 3.5rem; }
    .pn2-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .pn2-grid { display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 1.2rem; align-items: start; margin-top: 1.15rem; }
    @media (max-width: 920px) { .pn2-grid { grid-template-columns: minmax(0, 1fr); } }
    .pn2-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .pn2-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .62rem .75rem; }
    .pn2-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .pn2-fields input, .pn2-fields select { background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem; color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%; }
    .of-pill { display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px; font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .85rem; }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .pn2-kpis { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    .pn2-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .pn2-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .pn2-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .pn2-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .pn2-cv-wrap canvas { width: 100%; display: block; }
  </style>"""
    )

    body = """
    <section class="pn2-wrap" data-pipe-tool>
      <div class="wrap">
        <p class="pn2-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · hydraulic manifolds · colebrook–white</p>
        <h1 style="margin:0 0 .55rem">Liquid-Cooling Manifold &amp; Pipe Network &Delta;P / Balancing Solver</h1>
        <p class="lede" style="max-width:76ch">Solves the coupled nonlinear parallel-branch manifold hydraulic network across <code>4–48</code> liquid-cooled AI racks using exact Colebrook–White Darcy–Weisbach friction (comparing <strong>U-type</strong> vs. <strong>Z-type</strong> header plumbing and automatic balancing orifice trim).Flags end-rack starvation (<code>&lt;-10%</code> nominal flow) and header erosion velocities above <code>3.0 m/s</code>.</p>

        <div class="pn2-grid">
          <div class="pn2-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Manifold &amp; Header Parameters</h2>
            <div class="pn2-fields">
              <label>Parallel Racks N<input id="pipe-nracks" type="number" step="1" min="4" max="48" value="16"></label>
              <label>Nom Rack Flow (LPM)<input id="pipe-q" type="number" step="5" min="40" max="300" value="145"></label>
              <label>Nom Rack &Delta;P (kPa)<input id="pipe-dprack" type="number" step="5" min="20" max="250" value="120"></label>
              <label>Header ID (mm)<input id="pipe-dhdr" type="number" step="5" min="40" max="250" value="110"></label>
              <label>Rack Pitch (m)<input id="pipe-pitch" type="number" step="0.1" min="0.4" max="2.5" value="0.8"></label>
              <label>Coolant T (°C)<input id="pipe-t" type="number" step="1" min="10" max="50" value="26"></label>
              <label>Coolant
                <select id="pipe-fluid"><option value="pg25" selected>PG25</option><option value="water">DI Water</option></select>
              </label>
              <label>Header Topology
                <select id="pipe-topo"><option value="U" selected>U-Type (Reverse Return)</option><option value="Z">Z-Type (Forward)</option></select>
              </label>
              <label style="grid-column:1 / -1">Auto-Balancing Valve Trim
                <select id="pipe-bal"><option value="no" selected>Unbalanced (Raw Manifold)</option><option value="yes">Pressure-Independent Orifice Trim</option></select>
              </label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="pipe-dl-csv">Export Rack Flow CSV</button>
              <a class="btn" href="dlc-sizer.html">Size CDU Fleet →</a>
            </div>
          </div>

          <div class="pn2-card">
            <div id="pipe-status-pill" class="of-pill is-ok">Hydraulically balanced</div>
            <dl class="pn2-kpis">
              <div><dt>Flow Maldistribution &amp; Min</dt><dd id="pipe-out-mal">—</dd></div>
              <div><dt>Max Header Velocity &amp; Re</dt><dd id="pipe-out-vel">—</dd></div>
              <div><dt>Required CDU Head &amp; Pump</dt><dd id="pipe-out-cdp">—</dd></div>
              <div><dt>Branch Flow Range</dt><dd id="pipe-out-rng" style="color:var(--px-ok)">—</dd></div>
            </dl>
            <div class="pn2-cv-wrap">
              <canvas id="pipe-cv" width="680" height="280" role="img" aria-label="Bar chart of coolant flow rate across parallel liquid-cooled racks showing nominal target and -10% starvation threshold"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/pipe-network-dp.html",
        body,
        title="Liquid-Cooling Manifold & Pipe Network Hydraulic Solver | Periastra Workbench",
        description="Free browser float64 Colebrook-White parallel rack manifold hydraulic balancing solver for U-type vs Z-type headers with starvation alerts and CSV export.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_pue_water_tco():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Global AI Data-Center PUE, WUE & Carbon TCO Comparator",
                "path": "workbench/pue-water-tco.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Free shareable-URL browser float64 5-year TCO comparator for air-cooled chillers vs direct liquid cooling across 8 global grid-carbon and tariff hubs.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pue-water-tco.js?v={v("assets/v3/tool-pue-water-tco.js")}"></script>'
        + """
  <style>
    .tco-wrap { padding: 4.2rem 0 3.5rem; }
    .tco-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .tco-grid { display: grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 1.2rem; align-items: start; margin-top: 1.15rem; }
    @media (max-width: 920px) { .tco-grid { grid-template-columns: minmax(0, 1fr); } }
    .tco-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .tco-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .62rem; }
    .tco-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-2); }
    .tco-fields input, .tco-fields select { background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .42rem .52rem; color: var(--px-ink); font-family: var(--font-mono); font-size: .82rem; width: 100%; }
    .tco-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .tco-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .tco-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .tco-kpis dt { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); text-transform: uppercase; }
    .tco-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .84rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .tco-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; }
    .tco-cv-wrap canvas { width: 100%; display: block; }
  </style>"""
    )

    body = """
    <section class="tco-wrap" data-tco-tool>
      <div class="wrap">
        <p class="tco-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · global TCO, WUE &amp; carbon · 8 climates</p>
        <h1 style="margin:0 0 .55rem">Global AI Data-Center PUE, WUE &amp; Carbon TCO Comparator</h1>
        <p class="lede" style="max-width:76ch">Compare 5-year total cost of ownership (CapEx + electricity + evaporative water + carbon price) for legacy air-cooled chillers vs. high-temperature direct liquid cooling across <strong>8 global climate &amp; grid-carbon hubs</strong>. Planning-level modelled comparator (<code>physical_facility_validated: false</code>).</p>

        <div class="tco-grid">
          <div class="tco-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Cluster &amp; Economic Inputs</h2>
            <div class="tco-fields">
              <label>Region / Grid Hub
                <select id="tco-hub">
                  <option value="ashburn" selected>US East (Ashburn, VA)</option>
                  <option value="texas">West Texas (ERCOT)</option>
                  <option value="milan">Southern Europe (Milan)</option>
                  <option value="frankfurt">Central Europe (Frankfurt)</option>
                  <option value="dublin">Northern Europe (Dublin)</option>
                  <option value="nordic">Nordics (Hydro/Wind)</option>
                  <option value="singapore">Southeast Asia (Singapore)</option>
                  <option value="tokyo">East Asia (Tokyo)</option>
                </select>
              </label>
              <label>IT Cluster Capacity (MW)<input id="tco-mw" type="number" step="1" min="1" max="500" value="20"></label>
              <label>Average Load Utilization (%)<input id="tco-util" type="number" step="5" min="25" max="100" value="85"></label>
              <label>Electricity Tariff ($/kWh)<input id="tco-tariff" type="number" step="0.005" min="0.02" max="0.45" value="0.088"></label>
              <label>Evap. Water Price ($/m³)<input id="tco-wcost" type="number" step="0.2" min="0.5" max="15" value="3.2"></label>
              <label>Carbon Price ($/t CO₂)<input id="tco-ccost" type="number" step="5" min="0" max="200" value="65"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="tco-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../coolops.html#terminal-stage">CoolOps 7-Stage Validation →</a>
              <a class="btn" href="../contact.html?preset=coolops#inquire">Scope Feasibility Study →</a>
            </div>
          </div>

          <div class="tco-card">
            <dl class="tco-kpis">
              <div><dt>PUE (DLC vs Air)</dt><dd id="tco-out-pue" style="color:var(--px-ok)">—</dd></div>
              <div><dt>WUE (DLC vs Air)</dt><dd id="tco-out-wue">—</dd></div>
              <div><dt>5-Yr Net TCO Advantage</dt><dd id="tco-out-sav" style="color:var(--px-ok)">—</dd></div>
              <div><dt>CapEx Premium Payback</dt><dd id="tco-out-payback">—</dd></div>
              <div><dt>5-Yr Water Avoided</dt><dd id="tco-out-water">—</dd></div>
              <div><dt>5-Yr Scope 2 CO₂ Avoided</dt><dd id="tco-out-co2">—</dd></div>
            </dl>
            <div class="tco-cv-wrap">
              <canvas id="tco-cv" width="680" height="260" role="img" aria-label="Bar chart comparing 5-year net direct-liquid-cooling TCO savings in millions USD across 8 global climate and grid hubs"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/pue-water-tco.html",
        body,
        title="Global AI Data-Center PUE, WUE & Carbon TCO Comparator | Periastra Workbench",
        description="Free browser float64 5-year TCO comparator for air-cooled chillers vs direct liquid cooling across 8 global climate, tariff, water, and grid-carbon hubs.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_buffer_tank():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Offline Cooling-Loop Surge Tank & 180 s Buffer Vessel Sizer",
                "path": "workbench/buffer-tank-sizer.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Zero-upload browser float64 transient enthalpy capacity sizer calculating insulated PG25/Water buffer tank volume, N+1/2N ASME vessel dimensions, slab loading, expansion volume, and 0-300 s GPU junction coast-down trajectories.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-buffer-tank.js?v={v("assets/v3/tool-buffer-tank.js")}"></script>'
        + """
  <style>
    .buf-wrap { padding: 4.2rem 0 3.5rem; }
    .buf-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .buf-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .buf-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .buf-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .buf-grid { display: grid; grid-template-columns: minmax(0, 340px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .buf-grid { grid-template-columns: minmax(0, 1fr); } }
    .buf-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .buf-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem; }
    .buf-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .buf-fields label.span2 { grid-column: 1 / -1; }
    .buf-fields input, .buf-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .buf-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .buf-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .buf-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .buf-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .buf-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .82rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .buf-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .8rem; }
    .buf-cv-wrap canvas { width: 100%; display: block; }
    .buf-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="buf-wrap" data-buf-tool>
      <div class="wrap">
        <p class="buf-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · liquid cooling hydraulics · chiller RIDE-through</p>
        <h1 style="margin:0 0 .55rem">Cooling-Loop Surge Tank &amp; 180 s Buffer Vessel Sizer</h1>
        <p class="lede" style="max-width:76ch">Size insulated chilled-water / PG25 thermal buffer tanks for 60–300 s generator transfer and chiller restart windows under <strong>N, N+1, and 2N</strong> topologies. Solves exact transient enthalpy capacity <code>V = Q·t / (&rho;·c<sub>p</sub>·&Delta;T·&eta;<sub>mix</sub>)</code>, ASME vessel dimensions &amp; slab loading, thermal expansion bladder sizing, and buffered vs. piping-only GPU junction coast-down trajectories locally in <code>float64</code>.</p>

        <div class="buf-presets" role="group" aria-label="Load data-center buffer tank presets">
          <button type="button" class="is-active" data-buf-preset="gb200_pod">2.4 MW GB200 Pod (180 s · N+1)</button>
          <button type="button" data-buf-preset="gb300_hall">5.6 MW GB300 Hall (240 s · 2N)</button>
          <button type="button" data-buf-preset="mi355x_fast">3.2 MW MI355X DI Water (120 s · 15% Cap)</button>
          <button type="button" data-buf-preset="edge_cluster">960 kW Cold-Climate PG35 (180 s)</button>
        </div>

        <div class="buf-grid">
          <div class="buf-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Facility &amp; Ride-Through Inputs</h2>
            <div class="buf-fields">
              <label>IT Liquid Heat Load (MW)<input id="buf-q_mw" type="number" step="0.1" min="0.1" max="100" value="2.4"></label>
              <label>Ride-Through Window (s)<input id="buf-t_ride" type="number" step="10" min="30" max="600" value="180"></label>
              <label>Initial Supply T<sub>sup,0</sub> (°C)<input id="buf-t_sup0" type="number" step="0.5" min="12" max="42" value="25"></label>
              <label>Allowable &Delta;T<sub>sup</sub> (°C)<input id="buf-dt_allow" type="number" step="0.5" min="2" max="25" value="10"></label>
              <label class="span2">Coolant Fluid
                <select id="buf-fluid">
                  <option value="pg25" selected>PG25 (25% Propylene Glycol)</option>
                  <option value="water">Treated DI Water</option>
                  <option value="pg35">PG35 (35% Propylene Glycol)</option>
                </select>
              </label>
              <label>Mixing Efficiency &eta;<sub>mix</sub><input id="buf-eta_mix" type="number" step="0.01" min="0.55" max="1.0" value="0.85"></label>
              <label>Loop Piping Volume (L)<input id="buf-v_pipe" type="number" step="100" min="50" max="50000" value="1200"></label>
              <label>Redundancy Topology
                <select id="buf-topo">
                  <option value="n">N (Single Vessel)</option>
                  <option value="n1" selected>N+1 Redundant Vessels</option>
                  <option value="2n">2N Dual A/B Trains</option>
                </select>
              </label>
              <label>Outage GPU Cap (%)<input id="buf-throttle" type="number" step="5" min="0" max="75" value="0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="buf-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="dlc-sizer.html">Open DLC N+1 Sizer →</a>
              <a class="btn" href="../contact.html?preset=coolops#inquire">Scope Thermal Study →</a>
            </div>
          </div>

          <div class="buf-card">
            <span id="buf-status-pill" class="of-pill is-ok">RIDE-through certified</span>
            <p id="buf-note" style="font-family:var(--font-mono);font-size:.7rem;color:var(--ink-2);margin:0 0 .8rem"></p>

            <dl class="buf-kpis">
              <div><dt>Net Active Tank Volume</dt><dd id="buf-out-net" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Installed Vessel Fleet</dt><dd id="buf-out-inst">—</dd></div>
              <div><dt>Per-Vessel ASME Size (H/D=2.5)</dt><dd id="buf-out-geom">—</dd></div>
              <div><dt>Wet Weight &amp; Slab Load</dt><dd id="buf-out-load">—</dd></div>
              <div><dt>Time to 85°C GPU Trip</dt><dd id="buf-out-trip" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Expansion Bladder &amp; Drift</dt><dd id="buf-out-exp">—</dd></div>
            </dl>

            <div class="buf-cv-wrap">
              <canvas id="buf-cv" width="680" height="265" role="img" aria-label="Transient chiller-outage coast-down curves comparing buffered supply and GPU junction temperatures against unbuffered piping-only loop and the 85 degree Celsius GPU trip limit"></canvas>
            </div>

            <div id="buf-sha" class="buf-sha">WebCrypto SHA-256 Spec Receipt: computing...</div>
            <div class="actions">
              <button type="button" class="btn btn-primary" id="buf-dl-csv">Download Coast-Down CSV</button>
              <button type="button" class="btn" id="buf-dl-json">Export Signed Spec JSON</button>
              <a class="btn" href="../coolops.html#physicsx-cockpit">Open CoolOps Cockpit →</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/buffer-tank-sizer.html",
        body,
        title="Cooling-Loop Surge Tank & 180 s Buffer Vessel Sizer | Periastra Workbench",
        description="Free offline float64 cooling-loop buffer tank sizer calculating PG25/Water ride-through volume, N+1/2N ASME dimensions, slab load, expansion volume, and GPU coast-down trajectories.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_cdu_hx_ntu():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Brazed-Plate CDU Heat Exchanger ε–NTU & Fouling Margin Solver",
                "path": "workbench/cdu-hx-ntu.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 counter-flow brazed-plate heat exchanger ε–NTU and LMTD solver computing axial temperature profiles, fouling resistance R_f degradation curves, approach temperature, LaTeX booktabs output, and SHA-256 verification certificates.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-cdu-hx-ntu.js?v={v("assets/v3/tool-cdu-hx-ntu.js")}"></script>'
        + """
  <style>
    .hx-wrap { padding: 4.2rem 0 3.5rem; }
    .hx-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hx-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .hx-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .hx-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .hx-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hx-grid { grid-template-columns: minmax(0, 1fr); } }
    .hx-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hx-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .hx-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .hx-fields input, .hx-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .48rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .hx-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .hx-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .hx-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .hx-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .hx-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .81rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .hx-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .hx-cv-wrap canvas { width: 100%; display: block; }
    .hx-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .hx-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="hx-wrap" data-hx-tool>
      <div class="wrap">
        <p class="hx-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · HEAT transfer · counter-FLOW &varepsilon;–NTU</p>
        <h1 style="margin:0 0 .55rem">Brazed-Plate CDU Heat Exchanger &varepsilon;–NTU &amp; Fouling Margin Solver</h1>
        <p class="lede" style="max-width:76ch">Analytical counter-flow Kays–London <code>&varepsilon;(NTU, C<sub>r</sub>)</code> and LMTD formulation for secondary-to-facility liquid-cooling brazed-plate heat exchangers. Evaluates exact axial temperature distributions <code>T<sub>h</sub>(x/L)</code> and <code>T<sub>c</sub>(x/L)</code>, thermal fouling resistance degradation <code>R<sub>f</sub></code> across AISI 316L plates, approach-temperature margins, and machine-precision First-Law closure locally in <code>float64</code>.</p>

        <div class="hx-presets" role="group" aria-label="Load brazed-plate CDU heat exchanger presets">
          <button type="button" class="is-active" data-hx-preset="cdu_1350">1.35 MW CDU · PG25/Water</button>
          <button type="button" data-hx-preset="cdu_2000_clean">2.0 MW CDU · Clean Plate Design</button>
          <button type="button" data-hx-preset="cdu_biofouled">Biofouled CDU (R_f = 1.85×10⁻⁴)</button>
          <button type="button" data-hx-preset="cdu_water_tight">Tight-Approach DI Water Loop</button>
        </div>

        <div class="hx-grid">
          <div class="hx-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Stream &amp; Plate Parameters</h2>
            <div class="hx-fields">
              <label>Secondary Fluid (Hot)
                <select id="hx-fluid_h">
                  <option value="pg25" selected>PG25</option>
                  <option value="water">DI Water</option>
                  <option value="pg35">PG35</option>
                </select>
              </label>
              <label>Facility Fluid (Cold)
                <select id="hx-fluid_c">
                  <option value="water" selected>DI Water</option>
                  <option value="pg25">PG25</option>
                  <option value="pg35">PG35</option>
                </select>
              </label>
              <label>Hot Return T<sub>h,in</sub> (°C)<input id="hx-th_in" type="number" step="0.5" min="20" max="75" value="42.0"></label>
              <label>Facility Supply T<sub>c,in</sub> (°C)<input id="hx-tc_in" type="number" step="0.5" min="5" max="60" value="25.0"></label>
              <label>Secondary Flow (LPM)<input id="hx-vh_lpm" type="number" step="50" min="100" max="12000" value="1800"></label>
              <label>Facility Flow (LPM)<input id="hx-vc_lpm" type="number" step="50" min="100" max="15000" value="2100"></label>
              <label>Active Plate Area A (m²)<input id="hx-area" type="number" step="2" min="2" max="500" value="48.0"></label>
              <label>Plate Wall t<sub>p</sub> (mm)<input id="hx-tp_mm" type="number" step="0.05" min="0.2" max="2.0" value="0.40"></label>
              <label>Hot Film h<sub>h</sub> (W/m²K)<input id="hx-hh" type="number" step="250" min="1000" max="35000" value="10500"></label>
              <label>Cold Film h<sub>c</sub> (W/m²K)<input id="hx-hc" type="number" step="250" min="1000" max="35000" value="13500"></label>
              <label>Fouling R<sub>f</sub> (×10⁻⁴ m²K/W)<input id="hx-rf_e4" type="number" step="0.05" min="0" max="4.0" value="0.50"></label>
              <label>Supply Ceiling T<sub>lim</sub> (°C)<input id="hx-t_limit" type="number" step="0.5" min="18" max="50" value="32.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="hx-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="buffer-tank-sizer.html">Buffer Tank Sizer →</a>
              <a class="btn" href="../contact.html?preset=coolops#inquire">Scope Thermal Study →</a>
            </div>
          </div>

          <div class="hx-card">
            <span id="hx-status-pill" class="of-pill is-ok">Thermal envelope satisfied</span>
            <dl class="hx-kpis">
              <div><dt>Transferred Thermal Duty</dt><dd id="hx-out-q" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Effectiveness &varepsilon; &amp; NTU</dt><dd id="hx-out-eps">—</dd></div>
              <div><dt>Secondary Supply T<sub>h,out</sub></dt><dd id="hx-out-thout" style="color:var(--px-ok)">—</dd></div>
              <div><dt>U<sub>foul</sub> / U<sub>clean</sub></dt><dd id="hx-out-u">—</dd></div>
              <div><dt>Counter-Flow LMTD &amp; C<sub>r</sub></dt><dd id="hx-out-lmtd">—</dd></div>
              <div><dt>LMTD Closure &amp; Fouling Penalty</dt><dd id="hx-out-err">—</dd></div>
            </dl>

            <div class="hx-cv-wrap">
              <canvas id="hx-cv" width="680" height="275" role="img" aria-label="Dual chart showing counter-flow axial hot and cold temperature distributions on the left and fouling-resistance degradation of secondary supply temperature on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Summary (booktabs)</h2>
            <pre id="hx-latex" class="hx-pre"></pre>
            <div id="hx-sha" class="hx-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="hx-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="hx-dl-csv">Download Axial Profile CSV</button>
              <button type="button" class="btn" id="hx-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate →</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/cdu-hx-ntu.html",
        body,
        title="Brazed-Plate CDU Heat Exchanger ε–NTU & Fouling Solver | Periastra Workbench",
        description="Client-side float64 counter-flow brazed-plate heat exchanger ε–NTU and LMTD solver computing axial temperature profiles, fouling resistance degradation, LaTeX tables, and SHA-256 certificates.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_pump_curve_vfd():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Centrifugal CDU Pump Curve, Affinity-Law VFD & Cavitation NPSH Solver",
                "path": "workbench/pump-curve-vfd.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 Hydraulic Institute affinity-law pump-system intersection solver computing VFD wire-to-water power savings, valve throttling losses, NPSH_a versus NPSH_r cavitation margins, LaTeX booktabs summaries, and SHA-256 certificates.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-pump-curve-vfd.js?v={v("assets/v3/tool-pump-curve-vfd.js")}"></script>'
        + """
  <style>
    .pmp-wrap { padding: 4.2rem 0 3.5rem; }
    .pmp-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .pmp-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .pmp-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .pmp-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .pmp-grid { display: grid; grid-template-columns: minmax(0, 355px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .pmp-grid { grid-template-columns: minmax(0, 1fr); } }
    .pmp-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .pmp-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .pmp-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .66rem; color: var(--ink-2); }
    .pmp-fields input, .pmp-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .pmp-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .pmp-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pmp-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .pmp-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .pmp-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .pmp-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .pmp-cv-wrap canvas { width: 100%; display: block; }
    .pmp-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .pmp-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="pmp-wrap" data-pump-tool>
      <div class="wrap">
        <p class="pmp-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; turbomachinery &middot; affinity LAWS &amp; cavitation</p>
        <h1 style="margin:0 0 .55rem">Centrifugal CDU Pump Curve, Affinity-Law VFD &amp; Cavitation NPSH Solver</h1>
        <p class="lede" style="max-width:76ch">Analytical parallel-pump and parabolic system-resistance intersection solver applying Hydraulic Institute affinity laws (<code>Q &prop; N</code>, <code>H &prop; N&sup2;</code>, <code>P &prop; N&sup3;</code>). Quantifies VFD wire-to-water power reduction relative to constant-speed discharge throttling, Magnus–Tetens coolant vapor pressure, and Thoma <code>NPSH<sub>a</sub> &minus; NPSH<sub>r</sub></code> cavitation margins locally in <code>float64</code>.</p>

        <div class="pmp-presets" role="group" aria-label="Load centrifugal CDU pump operating presets">
          <button type="button" class="is-active" data-pump-preset="cdu_1350_vfd">2&times; Parallel CDU @ 82% VFD</button>
          <button type="button" data-pump-preset="cdu_partload_65">Night Part-Load @ 65% VFD</button>
          <button type="button" data-pump-preset="n1_failover_single">N+1 Single-Pump Failover (100%)</button>
          <button type="button" data-pump-preset="cavitation_warning">Low-Suction Cavitation Regime</button>
        </div>

        <div class="pmp-grid">
          <div class="pmp-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Pump, Loop &amp; Suction Inputs</h2>
            <div class="pmp-fields">
              <label>Coolant Fluid
                <select id="pmp-fluid">
                  <option value="pg25" selected>PG25</option>
                  <option value="water">DI Water</option>
                  <option value="pg35">PG35</option>
                </select>
              </label>
              <label>Active Parallel Pumps
                <select id="pmp-n_pumps">
                  <option value="1">1 Pump Active</option>
                  <option value="2" selected>2 Pumps Parallel</option>
                  <option value="3">3 Pumps Parallel</option>
                  <option value="4">4 Pumps Parallel</option>
                </select>
              </label>
              <label>Shutoff Head H<sub>0</sub> (m)<input id="pmp-h0" type="number" step="1" min="10" max="120" value="46.0"></label>
              <label>Single-Pump BEP q (LPM)<input id="pmp-q_bep" type="number" step="25" min="100" max="5000" value="950"></label>
              <label>Single-Pump BEP H (m)<input id="pmp-h_bep" type="number" step="1" min="5" max="110" value="32.0"></label>
              <label>Peak Efficiency &eta;<sub>BEP</sub> (%)<input id="pmp-eta_bep" type="number" step="1" min="40" max="92" value="78"></label>
              <label>VFD Speed Ratio N (%)<input id="pmp-speed_pct" type="number" step="1" min="35" max="110" value="82"></label>
              <label>System Design Q<sub>des</sub> (LPM)<input id="pmp-q_des" type="number" step="50" min="150" max="15000" value="1800"></label>
              <label>System Design H<sub>des</sub> (m)<input id="pmp-h_des" type="number" step="1" min="4" max="120" value="31.5"></label>
              <label>Static Lift H<sub>stat</sub> (m)<input id="pmp-h_stat" type="number" step="0.5" min="0" max="40" value="0.0"></label>
              <label>Suction Temp T<sub>suc</sub> (°C)<input id="pmp-t_suc" type="number" step="1" min="10" max="75" value="38.0"></label>
              <label>Tank Pressure p<sub>suc</sub> (kPa abs)<input id="pmp-p_tank" type="number" step="5" min="80" max="500" value="150.0"></label>
              <label>Rated NPSH<sub>r,BEP</sub> (m)<input id="pmp-npshr_bep" type="number" step="0.2" min="0.5" max="12" value="2.8"></label>
              <label>Suction Loss h<sub>f,suc</sub> (m)<input id="pmp-hf_suc" type="number" step="0.2" min="0" max="10" value="0.9"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="pmp-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="pipe-network-dp.html">Manifold Network Solver &rarr;</a>
              <a class="btn" href="cdu-hx-ntu.html">CDU &varepsilon;–NTU HX Solver &rarr;</a>
            </div>
          </div>

          <div class="pmp-card">
            <span id="pmp-status-pill" class="of-pill is-ok">Hydraulic &amp; NPSH margin certified</span>
            <dl class="pmp-kpis">
              <div><dt>Operating Point (Q, H)</dt><dd id="pmp-out-op" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Wire Power (VFD vs Valve)</dt><dd id="pmp-out-pwr">—</dd></div>
              <div><dt>VFD Power &amp; Annual Energy Saved</dt><dd id="pmp-out-sav" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Pump &eta;<sub>p</sub> &amp; BEP Proximity</dt><dd id="pmp-out-eta">—</dd></div>
              <div><dt>NPSH<sub>a</sub> / NPSH<sub>r</sub> (Margin)</dt><dd id="pmp-out-npsh">—</dd></div>
              <div><dt>Intersection Residual &amp; p<sub>vap</sub></dt><dd id="pmp-out-err">—</dd></div>
            </dl>

            <div class="pmp-cv-wrap">
              <canvas id="pmp-cv" width="680" height="285" role="img" aria-label="Dual engineering chart displaying centrifugal pump head-flow operating curves on the left and VFD versus throttling valve wire power and NPSH cavitation margin versus speed ratio on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Summary (booktabs)</h2>
            <pre id="pmp-latex" class="pmp-pre"></pre>
            <div id="pmp-sha" class="pmp-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="pmp-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="pmp-dl-csv">Download Speed Sweep CSV</button>
              <button type="button" class="btn" id="pmp-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/pump-curve-vfd.html",
        body,
        title="Centrifugal CDU Pump Curve, Affinity-Law VFD & Cavitation NPSH Solver | Periastra Workbench",
        description="Client-side float64 centrifugal CDU pump-system intersection solver computing VFD affinity-law wire-to-water power savings, valve throttling losses, NPSH cavitation margins, LaTeX tables, and SHA-256 certificates.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_thermal_tim():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "GPU Die-to-Coolant Thermal Resistance Stack-Up & 3D Laplace Spreading Solver",
                "path": "workbench/thermal-tim-stackup.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 3D rectangular Fourier-cosine separation-of-variables Laplace spreading and TIM voiding stack-up solver with quasi-Monte Carlo P95/P99 junction temperature uncertainty quantification, LaTeX tables, and SHA-256 certificates.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-thermal-tim-stackup.js?v={v("assets/v3/tool-thermal-tim-stackup.js")}"></script>'
        + """
  <style>
    .tim-wrap { padding: 4.2rem 0 3.5rem; }
    .tim-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .tim-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .tim-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .tim-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .tim-grid { display: grid; grid-template-columns: minmax(0, 360px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .tim-grid { grid-template-columns: minmax(0, 1fr); } }
    .tim-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .tim-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .52rem; }
    .tim-fields label { display: flex; flex-direction: column; gap: .18rem; font-family: var(--font-mono); font-size: .64rem; color: var(--ink-2); }
    .tim-fields input, .tim-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .35rem .44rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .76rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .tim-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .tim-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .tim-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .tim-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .tim-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .tim-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .tim-cv-wrap canvas { width: 100%; display: block; }
    .tim-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .tim-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="tim-wrap" data-tim-tool>
      <div class="wrap">
        <p class="tim-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; packaging thermophysics &middot; 3D laplace spreading</p>
        <h1 style="margin:0 0 .55rem">GPU Die-to-Coolant Thermal Resistance Stack-Up &amp; 3D Laplace Spreading Solver</h1>
        <p class="lede" style="max-width:76ch">Analytical 3D rectangular Fourier-cosine separation-of-variables Laplace spreading solver (recovering exact <code>1/(h&middot;A<sub>s</sub>)</code> zero-thickness limit and Muzychka–Culham–Yovanovich continuum spreading) coupled with TIM1/TIM2 bond-line voiding, microchannel convection, and 240-sample Halton quasi-Monte Carlo <code>P<sub>50</sub>/P<sub>95</sub>/P<sub>99</sub></code> junction tolerance envelopes locally in <code>float64</code>.</p>

        <div class="tim-presets" role="group" aria-label="Load GPU thermal packaging presets">
          <button type="button" class="is-active" data-tim-preset="b200_lidded">1000 W Lidded GPU (TIM1 + Cu IHS + TIM2)</button>
          <button type="button" data-tim-preset="direct_die_indium">1200 W Direct-Die Indium Cold Plate</button>
          <button type="button" data-tim-preset="degraded_ptm_voiding">22% TIM2 Pump-Out &amp; Voiding Fault</button>
          <button type="button" data-tim-preset="micro_hotspot">1400 W High-Flux Concentric Die</button>
        </div>

        <div class="tim-grid">
          <div class="tim-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Package, TIM &amp; Cold-Plate Stack</h2>
            <div class="tim-fields">
              <label>Package Architecture
                <select id="tim-pkg_mode">
                  <option value="lidded" selected>Lidded IHS (TIM1 + Lid + TIM2)</option>
                  <option value="direct_die">Direct-Die Lidless</option>
                </select>
              </label>
              <label>Die Power Q (W)<input id="tim-q_w" type="number" step="50" min="100" max="3000" value="1000"></label>
              <label>Coolant T<sub>bulk</sub> (°C)<input id="tim-t_coolant" type="number" step="1" min="10" max="60" value="32.0"></label>
              <label>T<sub>j,max</sub> Limit (°C)<input id="tim-tj_limit" type="number" step="1" min="60" max="110" value="85.0"></label>
              <label>Die Length L<sub>s</sub> (mm)<input id="tim-die_l_mm" type="number" step="1" min="5" max="80" value="26.0"></label>
              <label>Die Width W<sub>s</sub> (mm)<input id="tim-die_w_mm" type="number" step="1" min="5" max="80" value="33.0"></label>
              <label>IHS Lid L (mm)<input id="tim-lid_l_mm" type="number" step="1" min="10" max="100" value="42.0"></label>
              <label>IHS Lid W (mm)<input id="tim-lid_w_mm" type="number" step="1" min="10" max="100" value="42.0"></label>
              <label>Plate Active L (mm)<input id="tim-cp_l_mm" type="number" step="1" min="15" max="140" value="55.0"></label>
              <label>Plate Active W (mm)<input id="tim-cp_w_mm" type="number" step="1" min="15" max="140" value="55.0"></label>
              <label>Si Die t<sub>Si</sub> (mm)<input id="tim-t_si_mm" type="number" step="0.05" min="0.1" max="2.0" value="0.75"></label>
              <label>Si k<sub>Si</sub> (W/mK)<input id="tim-k_si" type="number" step="5" min="60" max="200" value="130"></label>
              <label>TIM1 BLT (&mu;m)<input id="tim-blt1_um" type="number" step="5" min="10" max="400" value="80"></label>
              <label>TIM1 k (W/mK)<input id="tim-k_tim1" type="number" step="1" min="1" max="150" value="65.0"></label>
              <label>TIM1 Void (%)<input id="tim-void1_pct" type="number" step="1" min="0" max="45" value="4.0"></label>
              <label>IHS Lid t (mm)<input id="tim-t_lid_mm" type="number" step="0.1" min="0.3" max="5.0" value="1.5"></label>
              <label>TIM2 BLT (&mu;m)<input id="tim-blt2_um" type="number" step="5" min="10" max="500" value="110"></label>
              <label>TIM2 k (W/mK)<input id="tim-k_tim2" type="number" step="0.5" min="1" max="150" value="8.5"></label>
              <label>TIM2 Void (%)<input id="tim-void2_pct" type="number" step="1" min="0" max="45" value="6.0"></label>
              <label>Baseplate t (mm)<input id="tim-t_base_mm" type="number" step="0.2" min="0.2" max="12.0" value="2.0"></label>
              <label>Cu Base k (W/mK)<input id="tim-k_cu" type="number" step="10" min="120" max="450" value="390"></label>
              <label>Convection h (W/m&sup2;K)<input id="tim-h_conv" type="number" step="1000" min="5000" max="150000" value="48000"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="tim-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="coldplate-designer.html">Cold-Plate CAD &rarr;</a>
              <a class="btn" href="hbm4-thermal.html">HBM4 Runaway Solver &rarr;</a>
            </div>
          </div>

          <div class="tim-card">
            <span id="tim-status-pill" class="of-pill is-ok">Stack-UP envelope certified</span>
            <dl class="tim-kpis">
              <div><dt>Total R<sub>j-c</sub> &amp; Nominal T<sub>j</sub></dt><dd id="tim-out-rtot" style="color:var(--px-ok)">—</dd></div>
              <div><dt>TIM2 Resistance Share</dt><dd id="tim-out-tim2">—</dd></div>
              <div><dt>Total 3D Spreading (Lid+Base)</dt><dd id="tim-out-spread">—</dd></div>
              <div><dt>QMC P<sub>50</sub> / P<sub>95</sub> / P<sub>99</sub> T<sub>j</sub></dt><dd id="tim-out-mc" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Optimal Baseplate Thickness</dt><dd id="tim-out-opt">—</dd></div>
              <div><dt>Die Flux &amp; Nominal Margin</dt><dd id="tim-out-flux">—</dd></div>
            </dl>

            <div class="tim-cv-wrap">
              <canvas id="tim-cv" width="680" height="285" role="img" aria-label="Dual engineering chart showing layer-by-layer junction-to-coolant thermal resistance breakdown on the left and exact 3D Laplace spreading junction temperature versus baseplate thickness with P95 uncertainty band on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Summary (booktabs)</h2>
            <pre id="tim-latex" class="tim-pre"></pre>
            <div id="tim-sha" class="tim-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="tim-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="tim-dl-csv">Download Layer CSV</button>
              <button type="button" class="btn" id="tim-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/thermal-tim-stackup.html",
        body,
        title="GPU Die-to-Coolant Thermal Resistance Stack-Up & 3D Laplace Spreading Solver | Periastra Workbench",
        description="Client-side float64 3D Fourier-cosine Laplace spreading and TIM voiding stack-up solver with quasi-Monte Carlo P95/P99 uncertainty envelopes, LaTeX tables, and SHA-256 certificates.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_heat_equation_cn():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Crank–Nicolson vs. Explicit FTCS Stability & Von Neumann Spectral Solver",
                "path": "workbench/heat-equation-cn.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 parabolic diffusion solver comparing Crank–Nicolson, Backward Euler, and Explicit FTCS against exact Fourier series solutions with Von Neumann spectral amplification curves, refinement order checks, and LaTeX tables.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-heat-equation-cn.js?v={v("assets/v3/tool-heat-equation-cn.js")}"></script>'
        + """
  <style>
    .cn-wrap { padding: 4.2rem 0 3.5rem; }
    .cn-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .cn-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .cn-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .cn-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .cn-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .cn-grid { grid-template-columns: minmax(0, 1fr); } }
    .cn-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .cn-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .6rem; }
    .cn-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .cn-fields input, .cn-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .cn-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .cn-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .cn-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .cn-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .cn-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .cn-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .cn-cv-wrap canvas { width: 100%; display: block; }
    .cn-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .cn-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="cn-wrap" data-cn-tool>
      <div class="wrap">
        <p class="cn-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; numerical PDEs &middot; VON neumann stability</p>
        <h1 style="margin:0 0 .55rem">Crank–Nicolson vs. Explicit FTCS Stability &amp; Von Neumann Spectral Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> solver for <code>&part;T/&part;t = &alpha;&part;&sup2;T/&part;x&sup2;</code> comparing second-order Crank–Nicolson (<code>&theta;=0.5</code>), L<sub>0</sub>-stable Backward Euler (<code>&theta;=1.0</code>), and conditionally stable Explicit FTCS (<code>&theta;=0.0</code>) against exact analytical Fourier series across Fourier numbers <code>Fo &isin; [0.1, 2.5]</code>.</p>

        <div class="cn-presets" role="group" aria-label="Load parabolic PDE stability presets">
          <button type="button" data-cn-preset="stable_cn">Stable Sub-Critical (Fo = 0.42)</button>
          <button type="button" class="is-active" data-cn-preset="ftcs_blowup">FTCS Nyquist Blow-Up (Fo = 0.65)</button>
          <button type="button" data-cn-preset="step_ringing">Top-Hat Step Ringing (Fo = 1.80)</button>
          <button type="button" data-cn-preset="gaussian_refine">Gaussian Pulse &amp; Order Check (Fo = 0.90)</button>
        </div>

        <div class="cn-grid">
          <div class="cn-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Discretization Parameters</h2>
            <div class="cn-fields">
              <label>Initial Condition T(x, 0)
                <select id="cn-ic">
                  <option value="sine_nyq" selected>Fundamental sin(&pi;x/L) + 1e-12 Nyquist</option>
                  <option value="top_hat">Discontinuous Top-Hat Step [0.3L, 0.7L]</option>
                  <option value="gaussian">Centered Gaussian Pulse</option>
                </select>
              </label>
              <label>Grid Intervals N<sub>x</sub><input id="cn-nx" type="number" step="4" min="16" max="120" value="40"></label>
              <label>Grid Fourier Number Fo = &alpha;&Delta;t/&Delta;x&sup2;<input id="cn-fo" type="number" step="0.05" min="0.10" max="2.50" value="0.65"></label>
              <label>Thermal Diffusivity &alpha; (m&sup2;/s)<input id="cn-alpha" type="number" step="0.1" min="0.05" max="5.0" value="1.0"></label>
              <label>Target Horizon t<sub>end</sub> (s)<input id="cn-t_end" type="number" step="0.005" min="0.002" max="0.50" value="0.05"></label>
              <label>Domain Length L (m)<input id="cn-length_m" type="number" step="0.2" min="0.2" max="5.0" value="1.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="cn-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI &rarr;</a>
              <a class="btn" href="pinn-checker.html">PINN Conservation Checker &rarr;</a>
            </div>
          </div>

          <div class="cn-card">
            <span id="cn-status-pill" class="of-pill is-warn">Explicit FTCS unstable</span>
            <dl class="cn-kpis">
              <div><dt>Crank–Nicolson (L<sub>2</sub> / L<sub>&infin;</sub>)</dt><dd id="cn-out-cn" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Backward Euler (L<sub>2</sub> / L<sub>&infin;</sub>)</dt><dd id="cn-out-be">—</dd></div>
              <div><dt>Explicit FTCS (L<sub>2</sub> / L<sub>&infin;</sub>)</dt><dd id="cn-out-ftcs">—</dd></div>
              <div><dt>CN 2-Grid Observed Order</dt><dd id="cn-out-ord" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Nyquist Amplification (&kappa;&Delta;x=&pi;)</dt><dd id="cn-out-spec">—</dd></div>
              <div><dt>Time Integration Grid</dt><dd id="cn-out-grid">—</dd></div>
            </dl>

            <div class="cn-cv-wrap">
              <canvas id="cn-cv" width="680" height="290" role="img" aria-label="Dual numerical PDE verification plot comparing spatial temperature profiles T(x, t_end) on the left and Von Neumann spectral amplification curves |G(kappa dx)| against the |G|=1 stability ceiling on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Convergence Table (booktabs)</h2>
            <pre id="cn-latex" class="cn-pre"></pre>
            <div id="cn-sha" class="cn-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="cn-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="cn-dl-csv">Download Spatial Profile CSV</button>
              <button type="button" class="btn" id="cn-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/heat-equation-cn.html",
        body,
        title="Crank–Nicolson vs. Explicit FTCS Stability & Von Neumann Spectral Solver | Periastra Workbench",
        description="Client-side float64 1D heat equation solver comparing Crank–Nicolson, Backward Euler, and Explicit FTCS against exact Fourier series with Von Neumann amplification spectra and LaTeX convergence tables.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_fvm_peclet():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "1D Convection–Diffusion Finite-Volume Peclet Number & TVD Limiter Laboratory",
                "path": "workbench/fvm-upwind-peclet.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 finite-volume solver comparing Central Differencing, First-Order Upwind, Patankar Hybrid, and TVD van-Leer/Minmod/Superbee MUSCL schemes against exact analytical convection-diffusion profiles.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-fvm-upwind-peclet.js?v={v("assets/v3/tool-fvm-upwind-peclet.js")}"></script>'
        + """
  <style>
    .fvm-wrap { padding: 4.2rem 0 3.5rem; }
    .fvm-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .fvm-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .fvm-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .fvm-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .fvm-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .fvm-grid { grid-template-columns: minmax(0, 1fr); } }
    .fvm-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .fvm-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .6rem; }
    .fvm-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .fvm-fields input, .fvm-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .fvm-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .fvm-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .fvm-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .fvm-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .fvm-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .fvm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .fvm-cv-wrap canvas { width: 100%; display: block; }
    .fvm-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .fvm-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="fvm-wrap" data-fvm-tool>
      <div class="wrap">
        <p class="fvm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; finite-volume CFD &middot; scarborough &amp; TVD schemes</p>
        <h1 style="margin:0 0 .55rem">1D Convection–Diffusion Finite-Volume Peclet Number &amp; TVD Limiter Laboratory</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> finite-volume solver for steady 1D convection–diffusion comparing Central Differencing (CDS), First-Order Upwind (UDS), Patankar Hybrid, and deferred-correction TVD MUSCL limiters against the exact exponential solution across grid Peclet numbers <code>Pe<sub>&Delta;</sub> = F/D</code>.</p>

        <div class="fvm-presets" role="group" aria-label="Load finite-volume Peclet presets">
          <button type="button" class="is-active" data-fvm-preset="cds_oscillate">CDS Instability (Pe<sub>&Delta;</sub> = 4.0)</button>
          <button type="button" data-fvm-preset="resolved_bl">Resolved Boundary Layer (Pe<sub>&Delta;</sub> = 0.30)</button>
          <button type="button" data-fvm-preset="diffusion_dom">Diffusion-Dominated (Pe<sub>&Delta;</sub> = 0.07)</button>
          <button type="button" data-fvm-preset="reverse_flow">Reversed Advection (Pe = &minus;64)</button>
        </div>

        <div class="fvm-grid">
          <div class="fvm-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">FVM Mesh &amp; Advection Inputs</h2>
            <div class="fvm-fields">
              <label>TVD Flux Limiter
                <select id="fvm-limiter">
                  <option value="van_leer" selected>van Leer Smooth Harmonic</option>
                  <option value="minmod">Minmod (Most Compressive Safe)</option>
                  <option value="superbee">Superbee (Sharp Gradient)</option>
                </select>
              </label>
              <label>Finite-Volume Cells N<sub>x</sub><input id="fvm-nx" type="number" step="4" min="8" max="120" value="20"></label>
              <label>Global Peclet Number Pe = &rho;uL/&Gamma;<input id="fvm-pe_global" type="number" step="5" min="-400" max="400" value="80.0"></label>
              <label>West Dirichlet &phi;(0)<input id="fvm-phi0" type="number" step="0.2" min="-10" max="10" value="1.0"></label>
              <label>East Dirichlet &phi;(L)<input id="fvm-phiL" type="number" step="0.2" min="-10" max="10" value="0.0"></label>
              <label>Domain Length L (m)<input id="fvm-length_m" type="number" step="0.2" min="0.2" max="5.0" value="1.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="fvm-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="heat-equation-cn.html">Crank–Nicolson Stability &rarr;</a>
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI &rarr;</a>
            </div>
          </div>

          <div class="fvm-card">
            <span id="fvm-status-pill" class="of-pill is-warn">|Pe_Δ| &gt; 2.0 · CDS positivity violated</span>
            <dl class="fvm-kpis">
              <div><dt>Grid &amp; Global Peclet</dt><dd id="fvm-out-pe">—</dd></div>
              <div><dt>Central Differencing L<sub>2</sub></dt><dd id="fvm-out-cds">—</dd></div>
              <div><dt>First-Order Upwind L<sub>2</sub></dt><dd id="fvm-out-uds">—</dd></div>
              <div><dt>TVD MUSCL L<sub>2</sub></dt><dd id="fvm-out-tvd" style="color:var(--px-ok)">—</dd></div>
              <div><dt>TVD 2-Grid Order &amp; Gain</dt><dd id="fvm-out-ord" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Discrete Flux Closure</dt><dd id="fvm-out-flux">—</dd></div>
            </dl>

            <div class="fvm-cv-wrap">
              <canvas id="fvm-cv" width="680" height="290" role="img" aria-label="Dual finite-volume verification chart comparing exact exponential convection-diffusion profile with CDS, UDS, and TVD schemes on the left and L2 error versus cell Peclet number across the Pe=2 Scarborough limit on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Comparison Table (booktabs)</h2>
            <pre id="fvm-latex" class="fvm-pre"></pre>
            <div id="fvm-sha" class="fvm-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="fvm-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="fvm-dl-csv">Download Cell Profile CSV</button>
              <button type="button" class="btn" id="fvm-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/fvm-upwind-peclet.html",
        body,
        title="1D Convection–Diffusion Finite-Volume Peclet Number & TVD Limiter Laboratory | Periastra Workbench",
        description="Client-side float64 finite-volume solver comparing Central Differencing, Upwind, Patankar Hybrid, and TVD MUSCL limiters across grid Peclet numbers with Scarborough positivity verification.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_stefan_pcm():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "1D Neumann–Stefan Solid–Liquid Phase-Change Moving-Boundary PCM Solver",
                "path": "workbench/stefan-phase-change.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 two-phase Neumann-Stefan analytical moving-front solver paired with a fixed-grid conservative enthalpy-method FVM solver, computing melt trajectories, latent storage split, LaTeX tables, and SHA-256 certificates.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-stefan-phase-change.js?v={v("assets/v3/tool-stefan-phase-change.js")}"></script>'
        + """
  <style>
    .stf-wrap { padding: 4.2rem 0 3.5rem; }
    .stf-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .stf-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .stf-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .stf-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .stf-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .stf-grid { grid-template-columns: minmax(0, 1fr); } }
    .stf-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .stf-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .55rem; }
    .stf-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .66rem; color: var(--ink-2); }
    .stf-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .stf-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .stf-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .stf-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .stf-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .stf-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .stf-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .stf-cv-wrap canvas { width: 100%; display: block; }
    .stf-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .stf-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="stf-wrap" data-stf-tool>
      <div class="wrap">
        <p class="stf-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; phase-change HEAT transfer &middot; neumann–stefan</p>
        <h1 style="margin:0 0 .55rem">1D Neumann–Stefan Solid–Liquid Phase-Change Moving-Boundary PCM Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> moving-boundary phase-change solver pairing the exact two-phase Neumann–Stefan similarity solution (<code>s(t) = 2&lambda;&radic;(&alpha;<sub>l</sub>t)</code>) against a 96-cell conservative Enthalpy-Method Finite-Volume solver across Stefan numbers <code>Ste<sub>l</sub></code> &amp; <code>Ste<sub>s</sub></code>.</p>

        <div class="stf-presets" role="group" aria-label="Load phase-change material presets">
          <button type="button" class="is-active" data-stf-preset="paraffin_rt42">Paraffin Wax RT42 (AI PCM)</button>
          <button type="button" data-stf-preset="gallium_shunt">Liquid Metal Gallium Shunt</button>
          <button type="button" data-stf-preset="erythritol_pcm">Erythritol High-Latent PCM</button>
          <button type="button" data-stf-preset="water_ice">Ice / Water Melting Benchmark</button>
        </div>

        <div class="stf-grid">
          <div class="stf-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">PCM Thermophysical Properties</h2>
            <div class="stf-fields">
              <label>Density &rho; (kg/m&sup3;)<input id="stf-rho" type="number" step="20" min="200" max="12000" value="780"></label>
              <label>Latent Heat L<sub>f</sub> (kJ/kg)<input id="stf-lf_kj" type="number" step="5" min="10" max="600" value="165.0"></label>
              <label>Liquid k<sub>l</sub> (W/mK)<input id="stf-kl" type="number" step="0.05" min="0.05" max="80" value="0.20"></label>
              <label>Solid k<sub>s</sub> (W/mK)<input id="stf-ks" type="number" step="0.05" min="0.05" max="120" value="0.22"></label>
              <label>Liquid c<sub>p,l</sub> (J/kgK)<input id="stf-cl" type="number" step="50" min="150" max="5000" value="2100"></label>
              <label>Solid c<sub>p,s</sub> (J/kgK)<input id="stf-cs" type="number" step="50" min="150" max="5000" value="1950"></label>
              <label>Melt Point T<sub>m</sub> (°C)<input id="stf-tm" type="number" step="1" min="-30" max="250" value="42.0"></label>
              <label>Hot Wall T<sub>w</sub> (°C)<input id="stf-tw" type="number" step="1" min="-20" max="400" value="68.0"></label>
              <label>Initial Solid T<sub>i</sub> (°C)<input id="stf-ti" type="number" step="1" min="-80" max="240" value="30.0"></label>
              <label>Horizon t<sub>end</sub> (s)<input id="stf-t_end" type="number" step="10" min="1" max="1200" value="120.0"></label>
              <label style="grid-column:1/-1">Finite Slab Thickness L<sub>slab</sub> (mm)<input id="stf-slab_mm" type="number" step="2" min="4" max="200" value="24.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="stf-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="heat-equation-cn.html">Crank–Nicolson PDE &rarr;</a>
              <a class="btn" href="buffer-tank-sizer.html">Buffer Tank Sizer &rarr;</a>
            </div>
          </div>

          <div class="stf-card">
            <span id="stf-status-pill" class="of-pill is-ok">SEMI-infinite stefan regime</span>
            <dl class="stf-kpis">
              <div><dt>Neumann &lambda; &amp; Liquid Ste<sub>l</sub></dt><dd id="stf-out-lam" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Melt Front s<sub>exact</sub> vs FVM</dt><dd id="stf-out-front">—</dd></div>
              <div><dt>Front Difference &amp; Melt %</dt><dd id="stf-out-diff">—</dd></div>
              <div><dt>Energy Stored &amp; Latent Share</dt><dd id="stf-out-eng" style="color:var(--px-ok)">—</dd></div>
              <div><dt>First-Law FVM Closure</dt><dd id="stf-out-law" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Phase Diffusivities (&alpha;<sub>l</sub>/&alpha;<sub>s</sub>)</dt><dd id="stf-out-alpha">—</dd></div>
            </dl>

            <div class="stf-cv-wrap">
              <canvas id="stf-cv" width="680" height="290" role="img" aria-label="Dual phase-change verification plot comparing exact Neumann temperature distribution against enthalpy FVM on the left and melt front trajectory s(t) on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Summary (booktabs)</h2>
            <pre id="stf-latex" class="stf-pre"></pre>
            <div id="stf-sha" class="stf-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="stf-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="stf-dl-csv">Download Melt-Front CSV</button>
              <button type="button" class="btn" id="stf-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/stefan-phase-change.html",
        body,
        title="1D Neumann–Stefan Solid–Liquid Phase-Change Moving-Boundary PCM Solver | Periastra Workbench",
        description="Client-side float64 two-phase Neumann–Stefan analytical moving-boundary solver paired with conservative FVM enthalpy integration, Stefan number scaling, LaTeX tables, and SHA-256 certificates.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_natural_convection():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Churchill–Chu & Elenbaas Natural Convection Cavity & Fin-Array Solver",
                "path": "workbench/natural-convection-ra.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 Rayleigh-Prandtl-Nusselt buoyancy solver combining Churchill-Chu vertical plates, Bar-Cohen-Rohsenow Elenbaas fin-spacing optimization, and MacGregor-Emery enclosed cavity heat transfer.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-natural-convection-ra.js?v={v("assets/v3/tool-natural-convection-ra.js")}"></script>'
        + """
  <style>
    .nc-wrap { padding: 4.2rem 0 3.5rem; }
    .nc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .nc-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .nc-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .nc-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .nc-grid { display: grid; grid-template-columns: minmax(0, 345px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .nc-grid { grid-template-columns: minmax(0, 1fr); } }
    .nc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .nc-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .55rem; }
    .nc-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .66rem; color: var(--ink-2); }
    .nc-fields input, .nc-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .nc-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .nc-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .nc-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .nc-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .nc-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .nc-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .nc-cv-wrap canvas { width: 100%; display: block; }
    .nc-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .nc-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="nc-wrap" data-nc-tool>
      <div class="wrap">
        <p class="nc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; buoyancy thermophysics &middot; rayleigh–nusselt</p>
        <h1 style="margin:0 0 .55rem">Churchill–Chu &amp; Elenbaas Natural Convection Cavity &amp; Fin-Array Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> buoyancy solver unifying Churchill–Chu vertical isothermal plates across <code>Ra<sub>H</sub> &isin; [10&sup2;, 10&sup1;&sup2;]</code>, Bar-Cohen–Rohsenow / Elenbaas vertical fin-array channel optimization (pinpointing finite-thickness optimal spacing <code>S<sub>opt</sub></code>), and MacGregor–Emery enclosed fluid cavities.</p>

        <div class="nc-presets" role="group" aria-label="Load natural convection benchmark presets">
          <button type="button" class="is-active" data-nc-preset="edge_heatsink">Edge Al-6061 Fin Array (1 atm)</button>
          <button type="button" data-nc-preset="high_alt_avionics">High-Altitude Avionics (0.35 bar)</button>
          <button type="button" data-nc-preset="turbulent_cabinet">Turbulent 1.4 m Cabinet Wall</button>
          <button type="button" data-nc-preset="dielectric_cavity">FC-77 Dielectric Bath Enclosure</button>
        </div>

        <div class="nc-grid">
          <div class="nc-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Fluid &amp; Geometric Inputs</h2>
            <div class="nc-fields">
              <label style="grid-column:1/-1">Buoyant Fluid Medium
                <select id="nc-medium">
                  <option value="air" selected>Dry Air (Ideal Gas + Sutherland)</option>
                  <option value="fc77">Fluorinert FC-77 Dielectric Liquid</option>
                </select>
              </label>
              <label>Ambient Pressure P (bar)<input id="nc-p_bar" type="number" step="0.05" min="0.15" max="10.0" value="1.01325"></label>
              <label>Wall Temp T<sub>w</sub> (°C)<input id="nc-tw" type="number" step="2" min="0" max="350" value="75.0"></label>
              <label>Ambient Temp T<sub>&infin;</sub> (°C)<input id="nc-tinf" type="number" step="2" min="-40" max="80" value="25.0"></label>
              <label>Plate / Fin Height H (mm)<input id="nc-height_mm" type="number" step="10" min="20" max="3000" value="200"></label>
              <label>Heat Sink Width W (mm)<input id="nc-width_mm" type="number" step="10" min="20" max="2000" value="120"></label>
              <label>Fin Depth L<sub>f</sub> (mm)<input id="nc-fin_depth_mm" type="number" step="5" min="5" max="250" value="50"></label>
              <label>Channel Gap S (mm)<input id="nc-fin_s_mm" type="number" step="0.5" min="1.0" max="50.0" value="8.0"></label>
              <label>Fin Thickness t<sub>f</sub> (mm)<input id="nc-fin_t_mm" type="number" step="0.2" min="0.2" max="10.0" value="1.2"></label>
              <label>Fin Metal k (W/mK)<input id="nc-k_fin" type="number" step="10" min="15" max="420" value="205"></label>
              <label style="grid-column:1/-1">Enclosure Gap Width W<sub>cav</sub> (mm)<input id="nc-cav_w_mm" type="number" step="5" min="3" max="500" value="25.0"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="nc-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="thermal-tim-stackup.html">GPU TIM Stack-Up &rarr;</a>
              <a class="btn" href="coldplate-designer.html">Liquid Cold Plate &rarr;</a>
            </div>
          </div>

          <div class="nc-card">
            <span id="nc-status-pill" class="of-pill is-ok">Laminar boundary layer</span>
            <dl class="nc-kpis">
              <div><dt>Churchill–Chu Plate Nu / h</dt><dd id="nc-out-cc">—</dd></div>
              <div><dt>Fin-Array Heat &amp; Resistance</dt><dd id="nc-out-qfin" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Optimal Spacing S<sub>opt</sub> vs BCR</dt><dd id="nc-out-sopt" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Fin Efficiency &eta;<sub>f</sub> &amp; Channels</dt><dd id="nc-out-eta">—</dd></div>
              <div><dt>MacGregor–Emery Cavity</dt><dd id="nc-out-cav">—</dd></div>
              <div><dt>Film Fluid State (T<sub>f</sub>)</dt><dd id="nc-out-fluid">—</dd></div>
            </dl>

            <div class="nc-cv-wrap">
              <canvas id="nc-cv" width="680" height="290" role="img" aria-label="Dual natural convection chart showing log-log Nusselt versus Rayleigh regime map across the Ra = 1e9 transition on the left and Elenbaas fin-array heat dissipation versus channel spacing with optimal spacing markers on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Summary (booktabs)</h2>
            <pre id="nc-latex" class="nc-pre"></pre>
            <div id="nc-sha" class="nc-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="nc-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="nc-dl-csv">Download Fin-Spacing CSV</button>
              <button type="button" class="btn" id="nc-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/natural-convection-ra.html",
        body,
        title="Churchill–Chu & Elenbaas Natural Convection Cavity & Fin-Array Solver | Periastra Workbench",
        description="Client-side float64 Rayleigh-Prandtl-Nusselt buoyancy solver combining Churchill-Chu vertical plates, Bar-Cohen-Rohsenow Elenbaas fin-spacing optimization, and MacGregor-Emery fluid cavities.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_lbm_poiseuille():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Incompressible D2Q9 BGK/TRT Poiseuille & Knudsen Slip Laboratory",
                "path": "workbench/lbm-poiseuille-d2q9.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 Lattice-Boltzmann D2Q9 Guo-forced microchannel solver comparing single-relaxation BGK and Ginzburg TRT collision kernels with Maxwell slip against Navier-Stokes Poiseuille theory.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-lbm-poiseuille.js?v={v("assets/v3/tool-lbm-poiseuille.js")}"></script>'
        + """
  <style>
    .lbm-wrap { padding: 4.2rem 0 3.5rem; }
    .lbm-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .lbm-presets { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .lbm-presets button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .lbm-presets button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .lbm-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .lbm-grid { grid-template-columns: minmax(0, 1fr); } }
    .lbm-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .lbm-fields { display: grid; grid-template-columns: minmax(0, 1fr); gap: .6rem; }
    .lbm-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .lbm-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .8rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .lbm-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .lbm-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .lbm-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .lbm-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .lbm-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .8rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .lbm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .lbm-cv-wrap canvas { width: 100%; display: block; }
    .lbm-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .lbm-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="lbm-wrap" data-lbm-tool>
      <div class="wrap">
        <p class="lbm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; kinetic CFD &middot; lattice boltzmann D2Q9</p>
        <h1 style="margin:0 0 .55rem">Incompressible Lattice-Boltzmann D2Q9 BGK/TRT Poiseuille &amp; Knudsen Slip Laboratory</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> D2Q9 Guo-forced microchannel solver executing both Single-Relaxation BGK and Ginzburg Two-Relaxation-Time TRT (<code>&Lambda; = 3/16</code>) with halfway bounce-back and Maxwell specular slip against exact continuum Poiseuille flow (<code>C<sub>f</sub>&middot;Re = 24</code>).</p>

        <div class="lbm-presets" role="group" aria-label="Load Lattice-Boltzmann microchannel presets">
          <button type="button" class="is-active" data-lbm-preset="trt_exact">TRT Exact Bounce-Back (&tau;=1.10)</button>
          <button type="button" data-lbm-preset="bgk_high_tau">High-&tau; BGK Wall Slip (&tau;=1.45)</button>
          <button type="button" data-lbm-preset="knudsen_slip">Microchannel Knudsen Slip (r<sub>s</sub>=0.25)</button>
          <button type="button" data-lbm-preset="low_visc_fine">Fine Mesh Low-&nu; (N<sub>y</sub>=36)</button>
        </div>

        <div class="lbm-grid">
          <div class="lbm-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Lattice Parameters (lu)</h2>
            <div class="lbm-fields">
              <label>Channel Height N<sub>y</sub> (lu)<input id="lbm-ny" type="number" step="2" min="12" max="48" value="24"></label>
              <label>Symmetric Relaxation &tau;<sub>+</sub><input id="lbm-tau" type="number" step="0.05" min="0.56" max="1.80" value="1.10"></label>
              <label>Guo Body Force F<sub>x</sub> (&times;10⁻⁵)<input id="lbm-fx_e5" type="number" step="0.1" min="0.1" max="8.0" value="1.0"></label>
              <label>Knudsen Specular Fraction r<sub>s</sub><input id="lbm-slip_r" type="number" step="0.05" min="0.0" max="0.45" value="0.0"></label>
              <label>Max Collision Steps<input id="lbm-max_steps" type="number" step="1000" min="1000" max="15000" value="9000"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="lbm-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="fvm-upwind-peclet.html">FVM Peclet Lab &rarr;</a>
              <a class="btn" href="pinn-checker.html">PINN Conservation Checker &rarr;</a>
            </div>
          </div>

          <div class="lbm-card">
            <span id="lbm-status-pill" class="of-pill is-ok">Incompressible poiseuille verified</span>
            <dl class="lbm-kpis">
              <div><dt>D2Q9 TRT L<sub>2</sub> Error (&Lambda;=3/16)</dt><dd id="lbm-out-trt" style="color:var(--px-ok)">—</dd></div>
              <div><dt>D2Q9 BGK L<sub>2</sub> Error</dt><dd id="lbm-out-bgk">—</dd></div>
              <div><dt>Fanning C<sub>f</sub>&middot;Re (Exact 24)</dt><dd id="lbm-out-cf" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Channel Re<sub>Dh</sub> &amp; Mach</dt><dd id="lbm-out-re">—</dd></div>
              <div><dt>Mass Conservation &amp; &nu;</dt><dd id="lbm-out-mass" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Centerline Peak u<sub>max</sub></dt><dd id="lbm-out-umax">—</dd></div>
            </dl>

            <div class="lbm-cv-wrap">
              <canvas id="lbm-cv" width="680" height="290" role="img" aria-label="Dual Lattice-Boltzmann plot displaying normalized cross-channel Poiseuille velocity profiles comparing exact theory, TRT, and BGK on the left and log10 residual convergence on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Benchmark Table (booktabs)</h2>
            <pre id="lbm-latex" class="lbm-pre"></pre>
            <div id="lbm-sha" class="lbm-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="lbm-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="lbm-dl-csv">Download Velocity CSV</button>
              <button type="button" class="btn" id="lbm-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/lbm-poiseuille-d2q9.html",
        body,
        title="Incompressible Lattice-Boltzmann D2Q9 BGK/TRT Poiseuille & Slip Lab | Periastra Workbench",
        description="Client-side float64 D2Q9 Lattice-Boltzmann solver comparing single-relaxation BGK and Ginzburg TRT collision operators with Maxwell specular slip against exact Navier-Stokes Poiseuille flow.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_schrodinger_splitstep():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "1D Time-Dependent Split-Operator Fourier Schrödinger Wavepacket & Tunneling Laboratory",
                "path": "workbench/schrodinger-splitstep.html",
                "version": "1.0.0",
                "category": "ScientificApplication",
                "description": "Client-side float64 unitary Strang-split FFT quantum propagator evaluating Gaussian wavepacket tunneling across rectangular, double-barrier Fabry-Perot, and Eckart potentials alongside coherent harmonic Ehrenfest dynamics.",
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
    .qm-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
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
    .qm-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .qm-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .qm-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .qm-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .qm-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .qm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .65rem; }
    .qm-cv-wrap canvas { width: 100%; display: block; }
    .qm-scrub-bar { display: flex; align-items: center; gap: .75rem; margin-bottom: .85rem; flex-wrap: wrap; }
    .qm-scrub-bar input[type="range"] { flex: 1; min-width: 140px; accent-color: var(--px-accent); }
    .qm-scrub-bar span { font-family: var(--font-mono); font-size: .72rem; color: var(--ink-2); font-variant-numeric: tabular-nums; }
    .qm-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .qm-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="qm-wrap" data-qm-tool>
      <div class="wrap">
        <p class="qm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; quantum dynamics &middot; split-operator fourier propagator</p>
        <h1 style="margin:0 0 .55rem">1D Time-Dependent Split-Operator Fourier Schr&ouml;dinger Wavepacket &amp; Tunneling Laboratory</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> unitary Strang-split FFT quantum propagator (<code>&#8463; = m = 1</code>) resolving Gaussian wavepacket barrier tunneling, Fabry&ndash;P&eacute;rot double-barrier resonance, exact Landau&ndash;Lifshitz Eckart scattering, and coherent Glauber harmonic oscillator dynamics with unitarity <code>|&#8214;&psi;&#8214;&sup2; &minus; 1| &lt; 10⁻&sup1;&sup3;</code>.</p>

        <div class="qm-presets" role="group" aria-label="Load quantum wavepacket scattering presets">
          <button type="button" class="is-active" data-qm-preset="rect_tunnel">Rectangular Tunneling Barrier</button>
          <button type="button" data-qm-preset="double_res">Resonant Double Barrier (Fabry&ndash;P&eacute;rot)</button>
          <button type="button" data-qm-preset="eckart_sech">Smooth Eckart sech&sup2; Barrier</button>
          <button type="button" data-qm-preset="harmonic_glauber">Harmonic Oscillator Coherent State</button>
        </div>

        <div class="qm-grid">
          <div class="qm-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Hamiltonian &amp; Wavepacket Parameters (a.u.)</h2>
            <div class="qm-fields">
              <label style="grid-column:1/-1">Potential Profile V(x)
                <select id="qm-kind">
                  <option value="rect" selected>Rectangular Barrier V&#8320;</option>
                  <option value="double">Symmetric Double Barrier (Well Gap)</option>
                  <option value="eckart">Smooth Eckart V&#8320; sech&sup2;(x/w)</option>
                  <option value="harmonic">Harmonic Well &frac12;&omega;&sup2;x&sup2;</option>
                </select>
              </label>
              <label id="qm-wrap-v0">Barrier Height V&#8320; (Ha)<input id="qm-v0" type="number" step="0.5" min="0.5" max="25.0" value="7.5"></label>
              <label id="qm-wrap-width">Barrier Width a / w<input id="qm-width" type="number" step="0.1" min="0.3" max="6.0" value="1.5"></label>
              <label id="qm-wrap-gap" style="display:none">Inner Well Gap d<input id="qm-gap" type="number" step="0.1" min="0.5" max="6.0" value="1.8"></label>
              <label id="qm-wrap-omega" style="display:none">Oscillator &omega;<input id="qm-omega" type="number" step="0.05" min="0.15" max="1.5" value="0.5"></label>
              <label>Initial Momentum k&#8320;<input id="qm-k0" type="number" step="0.15" min="0.0" max="7.0" value="3.5"></label>
              <label>Packet Width &sigma;&#8320;<input id="qm-sig0" type="number" step="0.1" min="0.6" max="5.0" value="2.4"></label>
              <label>Initial Center x&#8320;<input id="qm-x0" type="number" step="1.0" min="-35.0" max="-4.0" value="-16.0"></label>
              <label>Evolution Duration t<sub>end</sub><input id="qm-t_end" type="number" step="0.5" min="2.0" max="20.0" value="9.0"></label>
              <label style="grid-column:1/-1">Time Step &Delta;t (Strang Split)<input id="qm-dt" type="number" step="0.001" min="0.002" max="0.04" value="0.005"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="qm-play">Play Time Evolution</button>
              <button type="button" class="btn" id="qm-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../quantum-worlds.html">Quantum Worlds Monograph &rarr;</a>
              <a class="btn" href="heat-equation-cn.html">Spectral Stability Lab &rarr;</a>
            </div>
          </div>

          <div class="qm-card">
            <span id="qm-status-pill" class="of-pill is-ok">Unitary split-operator scattering verified</span>
            <dl class="qm-kpis">
              <div><dt>Max Unitarity Error |&#8214;&psi;&#8214;&sup2;&minus;1|</dt><dd id="qm-out-norm" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Transmission vs Analytical</dt><dd id="qm-out-trans" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Reflected / Well Trapped</dt><dd id="qm-out-refl">—</dd></div>
              <div><dt>Total Energy &#x27E8;H&#x27E9; &amp; Drift</dt><dd id="qm-out-energy">—</dd></div>
              <div><dt>Active Frame Centroid &#x27E8;x&#x27E9;</dt><dd id="qm-out-pos">—</dd></div>
              <div><dt>Spectral FFT Discretization</dt><dd id="qm-out-grid">—</dd></div>
            </dl>

            <div class="qm-cv-wrap">
              <canvas id="qm-cv" width="680" height="290" role="img" aria-label="Dual quantum split-operator plot showing probability density |psi(x,t)|^2 with potential barrier V(x) on the left and analytical transmission spectrum T(E) or Ehrenfest trajectory on the right"></canvas>
            </div>
            <div class="qm-scrub-bar">
              <label for="qm-scrub" style="font-family:var(--font-mono);font-size:.68rem;color:var(--ink-2)">Time Scrub</label>
              <input id="qm-scrub" type="range" min="0" max="100" step="1" value="100">
              <span id="qm-scrub-read">t = 0.00</span>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Observable Summary (booktabs)</h2>
            <pre id="qm-latex" class="qm-pre"></pre>
            <div id="qm-sha" class="qm-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="qm-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="qm-dl-csv">Download Wavefunction CSV</button>
              <button type="button" class="btn" id="qm-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/schrodinger-splitstep.html",
        body,
        title="1D Time-Dependent Split-Operator Fourier Schrödinger Wavepacket & Tunneling Lab | Periastra Workbench",
        description="Client-side float64 unitary Strang-split FFT quantum propagator verifying Gaussian wavepacket barrier tunneling, double-barrier resonance, Eckart scattering, and coherent oscillator Ehrenfest dynamics.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_shock_tube():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "1D Euler Compressible Gas Dynamics Riemann & Sod Shock-Tube Solver",
                "path": "workbench/shock-tube-sod.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 exact Rankine-Hugoniot Riemann solver paired with MUSCL-HLLC (van Leer) and Rusanov finite-volume Euler integrators resolving shock waves, contact discontinuities, and rarefaction fans.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-shock-tube.js?v={v("assets/v3/tool-shock-tube.js")}"></script>'
        + """
  <style>
    .sod-wrap { padding: 4.2rem 0 3.5rem; }
    .sod-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .sod-presets, .sod-var-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .sod-var-row { margin: 0 0 .75rem; }
    .sod-presets button, .sod-var-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .sod-presets button.is-active, .sod-var-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .sod-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .sod-grid { grid-template-columns: minmax(0, 1fr); } }
    .sod-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .sod-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .sod-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .sod-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .sod-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .sod-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .sod-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .sod-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .sod-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .sod-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .sod-cv-wrap canvas { width: 100%; display: block; }
    .sod-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .sod-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="sod-wrap" data-sod-tool>
      <div class="wrap">
        <p class="sod-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; compressible CFD &middot; euler riemann solver</p>
        <h1 style="margin:0 0 .55rem">1D Euler Compressible Gas Dynamics Riemann &amp; Sod Shock-Tube Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> Newton&ndash;Raphson Rankine&ndash;Hugoniot exact Riemann solver paired with second-order MUSCL&ndash;Hancock HLLC (van Leer TVD) and first-order Rusanov conservative finite-volume Euler integrators resolving shocks, contacts, and Prandtl&ndash;Meyer rarefaction fans.</p>

        <div class="sod-presets" role="group" aria-label="Load Riemann shock-tube presets">
          <button type="button" class="is-active" data-sod-preset="sod">Sod Standard Tube (1978)</button>
          <button type="button" data-sod-preset="lax">Lax Strong Shock (1954)</button>
          <button type="button" data-sod-preset="toro_123">Toro Test 2 (Double Rarefaction)</button>
          <button type="button" data-sod-preset="blast_strong">Toro Blast (100 : 0.01 Ratio)</button>
        </div>

        <div class="sod-grid">
          <div class="sod-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Riemann Initial States (x<sub>d</sub> = 0.5)</h2>
            <div class="sod-fields">
              <label><span>Left Density &rho;<sub>L</sub></span><input id="sod-rho_l" type="number" step="0.05" min="0.05" max="10.0" value="1.0"></label>
              <label><span>Right Density &rho;<sub>R</sub></span><input id="sod-rho_r" type="number" step="0.05" min="0.05" max="10.0" value="0.125"></label>
              <label><span>Left Velocity u<sub>L</sub></span><input id="sod-u_l" type="number" step="0.2" min="-5.0" max="5.0" value="0.0"></label>
              <label><span>Right Velocity u<sub>R</sub></span><input id="sod-u_r" type="number" step="0.2" min="-5.0" max="5.0" value="0.0"></label>
              <label><span>Left Pressure p<sub>L</sub></span><input id="sod-p_l" type="number" step="0.1" min="0.005" max="200.0" value="1.0"></label>
              <label><span>Right Pressure p<sub>R</sub></span><input id="sod-p_r" type="number" step="0.05" min="0.005" max="200.0" value="0.1"></label>
              <label><span>Adiabatic Index &gamma;</span><input id="sod-gamma" type="number" step="0.05" min="1.1" max="1.67" value="1.4"></label>
              <label><span>Time Horizon t<sub>end</sub></span><input id="sod-t_end" type="number" step="0.01" min="0.01" max="0.45" value="0.20"></label>
              <label><span>FVM Grid Cells N<sub>x</sub></span><input id="sod-nx" type="number" step="20" min="100" max="480" value="280"></label>
              <label><span>Courant Number CFL</span><input id="sod-cfl" type="number" step="0.05" min="0.15" max="0.70" value="0.45"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="sod-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="fvm-upwind-peclet.html">FVM Peclet Lab &rarr;</a>
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI &rarr;</a>
            </div>
          </div>

          <div class="sod-card">
            <span id="sod-status-pill" class="of-pill is-ok">Conservative riemann shock-TUBE verified</span>
            <dl class="sod-kpis">
              <div><dt>Exact Star State (p*, u*)</dt><dd id="sod-out-star" style="color:var(--px-ok)">—</dd></div>
              <div><dt>MUSCL-HLLC Rel. L<sub>1</sub>(&rho;)</dt><dd id="sod-out-hllc" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Rusanov Rel. L<sub>1</sub>(&rho;)</dt><dd id="sod-out-rus">—</dd></div>
              <div><dt>Max Flux Conservation Residual</dt><dd id="sod-out-cons" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Outer Wave Speeds (S<sub>L</sub>, S<sub>R</sub>)</dt><dd id="sod-out-waves">—</dd></div>
              <div><dt>Contact Densities (&rho;*<sub>L</sub> / &rho;*<sub>R</sub>)</dt><dd id="sod-out-rho">—</dd></div>
            </dl>

            <div class="sod-var-row" role="group" aria-label="Select secondary field for right plot">
              <button type="button" class="is-active" data-sod-var="p">Right Plot: Pressure p(x)</button>
              <button type="button" data-sod-var="u">Right Plot: Velocity u(x)</button>
              <button type="button" data-sod-var="M">Right Plot: Mach M(x)</button>
            </div>

            <div class="sod-cv-wrap">
              <canvas id="sod-cv" width="680" height="290" role="img" aria-label="Dual compressible Euler shock-tube plot displaying density rho(x) comparing exact Riemann, MUSCL-HLLC, and Rusanov solutions on the left and pressure, velocity, or Mach number on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Benchmark Table (booktabs)</h2>
            <pre id="sod-latex" class="sod-pre"></pre>
            <div id="sod-sha" class="sod-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="sod-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="sod-dl-csv">Download Shock-Tube CSV</button>
              <button type="button" class="btn" id="sod-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/shock-tube-sod.html",
        body,
        title="1D Euler Compressible Gas Dynamics Riemann & Sod Shock-Tube Solver | Periastra Workbench",
        description="Client-side float64 exact Rankine-Hugoniot Riemann solver paired with MUSCL-HLLC (van Leer) and Rusanov conservative Euler integrators resolving shocks, contacts, and rarefaction waves.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_fem_beam():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "1D Fourth-Order Hermite Finite-Element Euler-Bernoulli Beam & Buckling Eigenmode Solver",
                "path": "workbench/fem-euler-bernoulli.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 Hermitian cubic C1 finite-element structural stiffness and consistent geometric-stiffness buckling eigensolver for static deflection, moment, shear, and critical buckling loads.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-fem-beam.js?v={v("assets/v3/tool-fem-beam.js")}"></script>'
        + """
  <style>
    .fem-wrap { padding: 4.2rem 0 3.5rem; }
    .fem-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .fem-presets, .fem-var-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .fem-var-row { margin: 0 0 .75rem; }
    .fem-presets button, .fem-var-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .fem-presets button.is-active, .fem-var-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .fem-grid { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .fem-grid { grid-template-columns: minmax(0, 1fr); } }
    .fem-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .fem-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .fem-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .fem-fields input, .fem-fields select {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .fem-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .fem-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .fem-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .fem-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .fem-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .fem-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .85rem; }
    .fem-cv-wrap canvas { width: 100%; display: block; }
    .fem-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .fem-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="fem-wrap" data-fem-tool>
      <div class="wrap">
        <p class="fem-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; structural mechanics &middot; hermite C&sup1; FEM</p>
        <h1 style="margin:0 0 .55rem">1D Fourth-Order Hermite Finite-Element Euler&ndash;Bernoulli Beam &amp; Buckling Solver</h1>
        <p class="lede" style="max-width:76ch">Client-side <code>float64</code> structural finite-element solver assembling exact Hermitian cubic stiffness <code>K<sub>e</sub></code> and consistent geometric stiffness <code>K<sub>g,e</sub></code> across uniform and stepped spans, solving <code>Ku = f</code> via Cholesky decomposition and <code>K&phi; = P<sub>cr</sub>K<sub>g</sub>&phi;</code> via symmetric Jacobi eigendecomposition.</p>

        <div class="fem-presets" role="group" aria-label="Load structural beam presets">
          <button type="button" class="is-active" data-fem-preset="cantilever_udl">Cantilever Steel (K=2.0)</button>
          <button type="button" data-fem-preset="simply_supported">Pinned&ndash;Pinned Span (K=1.0)</button>
          <button type="button" data-fem-preset="clamped_clamped">Fixed&ndash;Fixed Al-6061 (K=0.5)</button>
          <button type="button" data-fem-preset="stepped_propped">Stepped Propped Span (&beta;=0.5)</button>
        </div>

        <div class="fem-grid">
          <div class="fem-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Section, Material &amp; Load Inputs</h2>
            <div class="fem-fields">
              <label style="grid-column:1/-1"><span>Support Boundary Conditions</span>
                <select id="fem-bc">
                  <option value="cantilever" selected>Cantilever (Fixed at x=0, Free at x=L)</option>
                  <option value="pinned">Simply Supported (Pinned at x=0, L)</option>
                  <option value="clamped">Clamped&ndash;Clamped (Fixed at x=0, L)</option>
                  <option value="propped">Propped Cantilever (Fixed x=0, Pinned L)</option>
                </select>
              </label>
              <label><span>Beam Span L (m)</span><input id="fem-span_m" type="number" step="0.2" min="0.4" max="15.0" value="2.4"></label>
              <label><span>Young&rsquo;s Modulus E (GPa)</span><input id="fem-e_gpa" type="number" step="5" min="2" max="450" value="200"></label>
              <label><span>Inertia I&#8321; (cm&#8308;)</span><input id="fem-i_cm4" type="number" step="20" min="5" max="25000" value="400"></label>
              <label><span>Step Ratio I&#8322;/I&#8321; (x&ge;L/2)</span><input id="fem-step_ratio" type="number" step="0.05" min="0.25" max="2.0" value="1.0"></label>
              <label><span>Uniform Load q (kN/m)</span><input id="fem-q_knm" type="number" step="0.5" min="-50" max="100" value="3.0"></label>
              <label><span>Point Load P<sub>tip/mid</sub> (kN)</span><input id="fem-p_kn" type="number" step="0.5" min="-100" max="200" value="1.2"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="fem-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="heat-equation-cn.html">Spectral Stability Lab &rarr;</a>
              <a class="btn" href="cfd-gci.html">Roache 3-Grid GCI &rarr;</a>
            </div>
          </div>

          <div class="fem-card">
            <span id="fem-status-pill" class="of-pill is-ok">Hermite C&sup1; FEM &amp; euler buckling verified</span>
            <dl class="fem-kpis">
              <div><dt>Max Static Deflection w<sub>max</sub></dt><dd id="fem-out-w" style="color:var(--px-ok)">—</dd></div>
              <div><dt>1st Buckling Load P<sub>cr,1</sub></dt><dd id="fem-out-pcr" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Higher Modes (P<sub>cr,2</sub> / P<sub>cr,3</sub>)</dt><dd id="fem-out-modes">—</dd></div>
              <div><dt>Peak Moment |M| / Shear |V|</dt><dd id="fem-out-m">—</dd></div>
              <div><dt>Equilibrium ||Ku&minus;f||<sub>&infin;</sub></dt><dd id="fem-out-res" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Hermite Discretization</dt><dd id="fem-out-mesh">—</dd></div>
            </dl>

            <div class="fem-var-row" role="group" aria-label="Select secondary field for right plot">
              <button type="button" class="is-active" data-fem-var="moment">Right Plot: Bending Moment M(x)</button>
              <button type="button" data-fem-var="shear">Right Plot: Shear Force V(x)</button>
              <button type="button" data-fem-var="modes">Right Plot: Buckling Modes &phi;&#8321;, &phi;&#8322;</button>
            </div>

            <div class="fem-cv-wrap">
              <canvas id="fem-cv" width="680" height="290" role="img" aria-label="Dual structural finite-element diagram showing static Euler-Bernoulli beam deflection and fundamental buckling eigenmode on the left and bending moment, shear force, or buckling mode shapes on the right"></canvas>
            </div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Benchmark Table (booktabs)</h2>
            <pre id="fem-latex" class="fem-pre"></pre>
            <div id="fem-sha" class="fem-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="fem-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="fem-dl-csv">Download Structural CSV</button>
              <button type="button" class="btn" id="fem-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/fem-euler-bernoulli.html",
        body,
        title="1D Fourth-Order Hermite Finite-Element Euler-Bernoulli Beam & Buckling Solver | Periastra Workbench",
        description="Client-side float64 Hermite C1 finite-element structural stiffness and buckling eigensolver computing static deflection, bending moment, shear force, and critical Euler buckling loads.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_adjoint_coldplate():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Differentiable Adjoint Topology Optimizer for AI Chip Cold Plates",
                "path": "workbench/adjoint-coldplate-topo.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 coupled 2D Darcy-Brinkman fluid-thermal FVM solver with exact reverse-mode discrete adjoint gradients evolving organic microchannel cooling topologies live in real time with RK4 streamlines and split-curtain parallel-fin comparison.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-adjoint-coldplate.js?v={v("assets/v3/tool-adjoint-coldplate.js")}"></script>'
        + """
  <style>
    .adj-wrap { padding: 4.2rem 0 3.5rem; }
    .adj-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .adj-presets, .adj-view-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .adj-view-row { margin: 0 0 .7rem; }
    .adj-presets button, .adj-view-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .adj-presets button.is-active, .adj-view-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .adj-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .adj-grid { grid-template-columns: minmax(0, 1fr); } }
    .adj-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .adj-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .adj-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .adj-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .of-pill.is-warn { background: rgba(248, 113, 113, .16); color: var(--px-warn); border: 1px solid rgba(248, 113, 113, .45); }
    .adj-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .adj-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .adj-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .adj-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .adj-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .adj-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .55rem; }
    .adj-cv-wrap canvas { width: 100%; display: block; cursor: crosshair; touch-action: none; }
    .adj-probe { background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .45rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); margin-bottom: .65rem; font-variant-numeric: tabular-nums; }
    .adj-fd { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .32); border-radius: 7px; padding: .46rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--px-ok); margin-bottom: .75rem; font-variant-numeric: tabular-nums; }
    .adj-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .adj-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="adj-wrap" data-adj-tool>
      <div class="wrap">
        <p class="adj-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; differentiable multiphysics &middot; discrete reverse-MODE adjoint CHT</p>
        <h1 style="margin:0 0 .55rem">Live Differentiable Adjoint Topology Optimizer for 1.4 kW AI Chip Cold Plates</h1>
        <p class="lede" style="max-width:78ch">Real-time browser <code>float64</code> coupled 2D Darcy&ndash;Brinkman fluid flow and upwind advection&ndash;diffusion conjugate heat transfer (<code>22&times;22</code> exact banded-LU FVM) differentiated via <strong>exact reverse-mode discrete adjoints</strong> (<code>&nabla;<sub>&gamma;</sub>J = &minus;&lambda;<sub>T</sub><sup>T</sup>&part;R<sub>T</sub>/&part;&gamma; &minus; &lambda;<sub>p</sub><sup>T</sup>&part;R<sub>p</sub>/&part;&gamma;</code>) to evolve branching cooling manifolds against straight parallel microchannels at identical <code>&Delta;P</code> and copper budget.</p>

        <div class="adj-presets" role="group" aria-label="Load AI silicon hotspot distributions">
          <button type="button" class="is-active" data-adj-preset="blackwell_dual">Dual-Die Blackwell + HBM4 (1.4 kW)</button>
          <button type="button" data-adj-preset="single_hotspot">Concentrated Core Hotspot (1.0 kW)</button>
          <button type="button" data-adj-preset="hbm_perimeter">8-Stack HBM4 Perimeter (1.6 kW)</button>
          <button type="button" data-adj-preset="edge_asymmetric">Asymmetric Power Stage (1.2 kW)</button>
        </div>

        <div class="adj-grid">
          <div class="adj-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Thermal-Hydraulic Boundary Conditions</h2>
            <div class="adj-fields">
              <label><span>Package Heat Q (W)</span><input id="adj-q_tot" type="number" step="50" min="300" max="3000" value="1400"></label>
              <label><span>Manifold &Delta;P (kPa)</span><input id="adj-dp_kpa" type="number" step="2" min="5" max="60" value="20"></label>
              <label><span>Inlet PG25 T<sub>in</sub> (°C)</span><input id="adj-tin_c" type="number" step="1" min="15" max="50" value="30"></label>
              <label><span>Fluid Volume V<sub>f</sub></span><input id="adj-vf" type="number" step="0.02" min="0.30" max="0.75" value="0.50"></label>
              <label style="grid-column:1/-1"><span>Peak Aggregation Exponent p-Norm</span><input id="adj-p_norm" type="number" step="2" min="2" max="12" value="8"></label>
            </div>

            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="adj-restart">Restart Evolution</button>
              <button type="button" class="btn" id="adj-pause">Pause Evolution</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="adj-paint-toggle">Paint Custom Hotspot</button>
              <button type="button" class="btn" id="adj-verify-fd">Verify Adjoint vs FD</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="adj-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="coldplate-designer.html">Microchannel CAD &rarr;</a>
              <a class="btn" href="../coolops.html">CoolOps 3D Studio &rarr;</a>
            </div>
          </div>

          <div class="adj-card">
            <span id="adj-status-pill" class="of-pill is-ok">LIVE adjoint optimization running</span>
            <dl class="adj-kpis">
              <div><dt>Adjoint Peak T<sub>j,max</sub></dt><dd id="adj-out-topt" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Parallel-Fin Baseline T<sub>j,max</sub></dt><dd id="adj-out-tpar">—</dd></div>
              <div><dt>Peak Junction Reduction</dt><dd id="adj-out-gain" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Flow Rate &amp; Pumping Power</dt><dd id="adj-out-flow">—</dd></div>
              <div><dt>First-Law Enthalpy Closure</dt><dd id="adj-out-law" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Continuity Max ||&nabla;&middot;u||<sub>&infin;</sub></dt><dd id="adj-out-mass" style="color:var(--px-ok)">—</dd></div>
            </dl>

            <div class="adj-view-row" role="group" aria-label="Select cold-plate field visualization">
              <button type="button" class="is-active" data-adj-view="coupled">Thermal + Topology + RK4 Streamlines</button>
              <button type="button" data-adj-view="topology">Porosity &gamma;(x,y) Copper / Fluid Mask</button>
              <button type="button" data-adj-view="adjoint">Exact Adjoint Sensitivity &part;J/&part;&gamma;</button>
            </div>

            <div class="adj-cv-wrap">
              <canvas id="adj-cv" width="720" height="330" role="img" aria-label="Interactive differentiable adjoint cold-plate topology optimiser with draggable split-curtain comparing adjoint-optimized cooling channels and RK4 flow paths on the left against straight parallel microchannels on the right, plus convergence curve"></canvas>
            </div>
            <div id="adj-probe" class="adj-probe">Hover over the cold plate to probe local porosity &gamma;, T<sub>opt</sub> vs. T<sub>par</sub>, pressure p, velocity |u|, and exact adjoint sensitivity &part;J/&part;&gamma;.</div>
            <div id="adj-fd-readout" class="adj-fd">Exact Reverse-Mode Discrete Adjoint active (click &ldquo;Verify Adjoint vs FD&rdquo; to execute live in-browser central finite-difference parity check).</div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Comparison Table (booktabs)</h2>
            <pre id="adj-latex" class="adj-pre"></pre>
            <div id="adj-sha" class="adj-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="adj-dl-svg">Download Vector SVG Mask</button>
              <button type="button" class="btn" id="adj-dl-csv">Export Porosity / Field CSV</button>
              <button type="button" class="btn" id="adj-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="adj-dl-json">Export Verification JSON</button>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/adjoint-coldplate-topo.html",
        body,
        title="Differentiable Adjoint Cold-Plate Topology Optimizer | Periastra Workbench",
        description="Browser-native float64 coupled Darcy-Brinkman fluid-thermal FVM solver with exact reverse-mode discrete adjoint gradients evolving organic AI chip microchannels live in real time.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_kerr_raytracer():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Real-Time Kerr Black Hole Geodesic Raytracer, n=1 Photon Subring & EHT Interferometer",
                "path": "workbench/kerr-shadow-raytracer.html",
                "version": "1.0.0",
                "category": "ScientificApplication",
                "description": "Client-side float64 Boyer-Lindquist Kerr null geodesic RK4 raytracer verifying Bardeen (1973) critical shadow curves, Cunningham Doppler beaming, isolated n>=1 photon subrings, and 230 GHz EHT interferometric visibility fringes.",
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
    .kerr-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .kerr-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .kerr-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .kerr-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .kerr-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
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
        <p class="kerr-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; general relativity &middot; boyer&ndash;lindquist KERR geodesic raytracer</p>
        <h1 style="margin:0 0 .55rem">Real-Time Kerr Black Hole Geodesic Raytracer, n=1 Photon Subring &amp; EHT Interferometer</h1>
        <p class="lede" style="max-width:78ch">Client-side <code>float64</code> Mino-time RK4 null geodesic integrator (<code>24,336</code> rays per solve, <code>G = c = M = 1</code>) rendering relativistic Cunningham Doppler-beamed Keplerian plasma, isolated <code>n &ge; 1</code> demagnified photon subrings, exact Bardeen (1973) analytical critical shadow curves, and live 230 GHz Event Horizon Telescope Van Cittert&ndash;Zernike visibility fringes.</p>

        <div class="kerr-presets" role="group" aria-label="Load astrophysical black hole presets">
          <button type="button" class="is-active" data-kerr-preset="m87">M87* (a=0.90, &theta;&#8320;=17&deg;)</button>
          <button type="button" data-kerr-preset="sgra">Sagittarius A* (a=0.94, &theta;&#8320;=52&deg;)</button>
          <button type="button" data-kerr-preset="thorne_edge">Thorne Maximal Spin (a=0.998, 85&deg;)</button>
          <button type="button" data-kerr-preset="schwarzschild">Schwarzschild Exact (a=0, 78&deg;)</button>
        </div>

        <div class="kerr-grid">
          <div class="kerr-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Spacetime &amp; Observer Parameters</h2>
            <div class="kerr-fields">
              <label><span>Dimensionless Spin a/M</span><input id="kerr-spin" type="number" step="0.02" min="0.0" max="0.998" value="0.90"></label>
              <label><span>Inclination &theta;&#8320; (deg)</span><input id="kerr-inc_deg" type="number" step="2" min="4" max="89" value="17"></label>
              <label><span>Disk Outer Radius r<sub>out</sub> (M)</span><input id="kerr-r_out" type="number" step="1" min="8" max="22" value="14"></label>
              <label><span>Angular Scale &theta;<sub>g</sub> (&mu;as)</span><input id="kerr-theta_g" type="number" step="0.1" min="1.0" max="12.0" value="3.83"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="kerr-bardeen-toggle">Bardeen Curve: ON</button>
              <button type="button" class="btn" id="kerr-pause">Pause Plasma Orbit</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="kerr-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="../quantum-worlds.html">Quantum Worlds Monograph &rarr;</a>
              <a class="btn" href="kepler-symplectic.html">Symplectic Orbit Lab &rarr;</a>
            </div>
          </div>

          <div class="kerr-card">
            <span id="kerr-status-pill" class="of-pill is-ok">Boyer&ndash;lindquist NULL geodesics &amp; bardeen curve verified</span>
            <dl class="kerr-kpis">
              <div><dt>Horizon r<sub>+</sub> / Prograde r<sub>ISCO</sub></dt><dd id="kerr-out-horiz" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Bardeen Shadow [&alpha;<sub>min</sub>, &alpha;<sub>max</sub>]</dt><dd id="kerr-out-shadow" style="color:var(--px-ok)">—</dd></div>
              <div><dt>EHT Shadow Diameter &amp; Shift</dt><dd id="kerr-out-uas">—</dd></div>
              <div><dt>Doppler Redshift (g<sub>max</sub> / g<sub>min</sub>)</dt><dd id="kerr-out-doppler">—</dd></div>
              <div><dt>Photon Subring (n &ge; 1) Flux</dt><dd id="kerr-out-ring" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Max Null Invariant |H<sub>u</sub>|</dt><dd id="kerr-out-inv" style="color:var(--px-ok)">—</dd></div>
            </dl>

            <div class="kerr-view-row" role="group" aria-label="Select relativistic raytrace decomposition">
              <button type="button" class="is-active" data-kerr-view="full">Full GR Image (n=0+1+2)</button>
              <button type="button" data-kerr-view="n0">Direct Disk Only (n=0)</button>
              <button type="button" data-kerr-view="subring">Isolate Photon Ring (n &ge; 1)</button>
              <button type="button" data-kerr-view="gfactor">Redshift g-Factor Map</button>
            </div>

            <div class="kerr-cv-wrap">
              <canvas id="kerr-cv" width="720" height="335" role="img" aria-label="Dual relativistic black hole visualization showing RK4 Kerr null geodesic raytraced accretion disk with Bardeen analytical shadow curve overlay on the left and 230 GHz Event Horizon Telescope interferometric visibility amplitude |V(b)| across Earth and space-VLBI baselines on the right"></canvas>
            </div>
            <div id="kerr-probe" class="kerr-probe">Hover over the black hole image to inspect screen coordinates (&alpha;, &beta;), Carter constants (&lambda;, &eta;), equatorial crossings n, hit radius r/M, Doppler factor g, and null invariant |H<sub>u</sub>|.</div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Relativistic Summary (booktabs)</h2>
            <pre id="kerr-latex" class="kerr-pre"></pre>
            <div id="kerr-sha" class="kerr-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="kerr-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="kerr-dl-csv">Download EHT Visibility CSV</button>
              <button type="button" class="btn" id="kerr-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/kerr-shadow-raytracer.html",
        body,
        title="Real-Time Kerr Black Hole Geodesic Raytracer & EHT Fringe Interferometer | Periastra Workbench",
        description="Client-side float64 Boyer-Lindquist Kerr null geodesic RK4 raytracer rendering Doppler-beamed accretion disks, n=1 photon subrings, exact Bardeen critical shadow curves, and 230 GHz EHT visibility spectra.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )


def build_tool_hbm4_bifurcation():
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": "Live 32-Hi HBM4 Saddle-Node Bifurcation & IFT Fold-Sensitivity Engine",
                "path": "workbench/hbm4-bifurcation-lab.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": "Client-side float64 Keller bordered pseudo-arclength continuation solver tracing 32-Hi HBM4 electro-thermal S-curve manifolds through det(J)=0 with exact Implicit Function Theorem fold sensitivities and 3D TSV visualization.",
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hbm4-bifurcation.js?v={v("assets/v3/tool-hbm4-bifurcation.js")}"></script>'
        + """
  <style>
    .hbm2-wrap { padding: 4.2rem 0 3.5rem; }
    .hbm2-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hbm2-presets, .hbm2-view-row { display: flex; flex-wrap: wrap; gap: .45rem; margin: 1.05rem 0 1.2rem; }
    .hbm2-view-row { margin: 0 0 .7rem; }
    .hbm2-presets button, .hbm2-view-row button {
      background: var(--px-card-2); border: 1px solid var(--px-line); border-radius: 7px; padding: .42rem .75rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .hbm2-presets button.is-active, .hbm2-view-row button.is-active { background: rgba(212, 155, 84, .2); border-color: var(--px-accent); color: var(--px-ink); }
    .hbm2-grid { display: grid; grid-template-columns: minmax(0, 325px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hbm2-grid { grid-template-columns: minmax(0, 1fr); } }
    .hbm2-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hbm2-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .58rem; }
    .hbm2-fields label { display: flex; flex-direction: column; gap: .2rem; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-2); }
    .hbm2-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .38rem .46rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .78rem; width: 100%;
    }
    .of-pill {
      display: inline-flex; align-items: center; padding: .24rem .64rem; border-radius: 999px;
      font-family: var(--font-mono); font-size: .69rem; font-weight: 700; letter-spacing: .04em; margin-bottom: .75rem;
    }
    .of-pill.is-ok { background: rgba(87, 191, 161, .16); color: var(--px-ok); border: 1px solid rgba(87, 191, 161, .45); }
    .hbm2-kpis { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .55rem; margin-bottom: .9rem; }
    @media (max-width: 680px) { .hbm2-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .hbm2-kpis div { background: var(--px-input); border: 1px solid var(--px-line); border-radius: 8px; padding: .5rem .62rem; }
    .hbm2-kpis dt { font-family: var(--font-mono); font-size: .59rem; color: var(--ink-3); text-transform: uppercase; }
    .hbm2-kpis dd { margin: .16rem 0 0; font-family: var(--font-mono); font-size: .78rem; font-weight: 700; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .hbm2-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .55rem; }
    .hbm2-cv-wrap canvas { width: 100%; display: block; }
    .hbm2-scrub-bar { display: flex; align-items: center; gap: .75rem; margin-bottom: .75rem; flex-wrap: wrap; }
    .hbm2-scrub-bar input[type="range"] { flex: 1; min-width: 140px; accent-color: var(--px-accent); }
    .hbm2-ift { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .32); border-radius: 7px; padding: .46rem .62rem; font-family: var(--font-mono); font-size: .67rem; color: var(--px-ok); margin-bottom: .75rem; font-variant-numeric: tabular-nums; }
    .hbm2-pre { background: var(--px-input); border: 1px solid rgba(87, 191, 161, .28); border-radius: 8px; padding: .72rem .82rem; font-family: var(--font-mono); font-size: .7rem; line-height: 1.48; color: var(--px-ink); overflow-x: auto; margin: 0 0 .75rem; white-space: pre; }
    .hbm2-sha { background: var(--px-card-2); border: 1px solid rgba(87, 191, 161, .3); border-radius: 7px; padding: .46rem .6rem; font-family: var(--font-mono); font-size: .66rem; color: var(--px-ok); word-break: break-all; margin-bottom: .85rem; }
  </style>"""
    )

    body = """
    <section class="hbm2-wrap" data-hbm2-tool>
      <div class="wrap">
        <p class="hbm2-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">&larr; Offline Workbench</a> &middot; nonlinear dynamics &middot; keller bifurcation &amp; IFT</p>
        <h1 style="margin:0 0 .55rem">Live 32-Hi HBM4 Saddle-Node Bifurcation &amp; Implicit Function Theorem Fold-Sensitivity Engine</h1>
        <p class="lede" style="max-width:78ch">Real-time browser <code>float64</code> Keller bordered pseudo-arclength continuation engine tracing both stable and unstable equilibrium branches through the exact saddle-node thermal runaway fold (<code>det(J<sub>T</sub>) = 0</code>) under Arrhenius subthreshold leakage and JEDEC <code>2<sup>&Delta;T/10</sup></code> DRAM refresh, extracting exact Implicit Function Theorem fold sensitivities <code>&part;Q<sub>crit</sub>/&part;R<sub>TSV</sub></code> and <code>&part;Q<sub>crit</sub>/&part;R<sub>TIM</sub></code> with live 3D TSV visualization.</p>

        <div class="hbm2-presets" role="group" aria-label="Load 3D-stacked HBM hardware configurations">
          <button type="button" class="is-active" data-hbm2-preset="hbm4_32hi">32-Hi HBM4 Reference (R<sub>TSV</sub>=0.045)</button>
          <button type="button" data-hbm2-preset="hbm3e_16hi">16-Hi HBM3E Reference Stack</button>
          <button type="button" data-hbm2-preset="aged_tim">Degraded TIM1 Voiding (R<sub>TIM</sub>=0.38)</button>
          <button type="button" data-hbm2-preset="hybrid_bond">Cu&ndash;Cu Hybrid Bond (R<sub>TSV</sub>=0.022)</button>
        </div>

        <div class="hbm2-grid">
          <div class="hbm2-card">
            <h2 style="font-size:1rem;margin:0 0 .8rem;color:var(--px-ink)">Electro-Thermal Stack Parameters</h2>
            <div class="hbm2-fields">
              <label><span>DRAM + Base Dies N</span><input id="hbm2-n_dies" type="number" step="4" min="8" max="36" value="32"></label>
              <label><span>Base TIM1 R<sub>TIM</sub> (K/W)</span><input id="hbm2-r_tim" type="number" step="0.02" min="0.08" max="0.80" value="0.22"></label>
              <label><span>Inter-Die R<sub>TSV</sub> (K/W)</span><input id="hbm2-r_tsv" type="number" step="0.005" min="0.01" max="0.12" value="0.045"></label>
              <label><span>Top Path R<sub>top</sub> (K/W)</span><input id="hbm2-r_top" type="number" step="2" min="2" max="80" value="22"></label>
              <label><span>Cold Plate T<sub>cool</sub> (&deg;C)</span><input id="hbm2-t_cool" type="number" step="2" min="15" max="55" value="32"></label>
              <label><span>Base Logic Q<sub>base</sub> (W)</span><input id="hbm2-q_base" type="number" step="1" min="2" max="35" value="14"></label>
              <label><span>85&deg;C Leak/Die q<sub>L0</sub> (W)</span><input id="hbm2-q_leak" type="number" step="0.05" min="0.05" max="1.2" value="0.45"></label>
              <label><span>JEDEC Refresh q<sub>R0</sub> (W)</span><input id="hbm2-q_ref" type="number" step="0.02" min="0.02" max="0.8" value="0.22"></label>
            </div>
            <div class="actions" style="margin-top:1rem">
              <button type="button" class="btn btn-primary" id="hbm2-verify-ift">Verify IFT Sensitivities vs FD</button>
              <button type="button" class="btn" id="hbm2-pause">Pause Manifold Sweep</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <button type="button" class="btn" id="hbm2-share-url">Copy Shareable URL</button>
              <button type="button" class="btn" onclick="window.print()">Print / PDF Spec</button>
            </div>
            <div class="actions" style="margin-top:.55rem">
              <a class="btn" href="hbm4-thermal.html">Static Tier Profile &rarr;</a>
              <a class="btn" href="../gpu-datacenter-physics.html">DiffCool-3D Co-Design &rarr;</a>
            </div>
          </div>

          <div class="hbm2-card">
            <span id="hbm2-status-pill" class="of-pill is-ok">Keller S-curve &amp; saddle-NODE IFT verified</span>
            <dl class="hbm2-kpis">
              <div><dt>Exact Fold Critical Q<sub>crit</sub></dt><dd id="hbm2-out-qcrit" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Nullvector ||J<sub>T</sub>w||<sub>&infin;</sub></dt><dd id="hbm2-out-null" style="color:var(--px-ok)">—</dd></div>
              <div><dt>IFT &part;Q<sub>crit</sub> / &part;R<sub>TSV</sub></dt><dd id="hbm2-out-rtsv">—</dd></div>
              <div><dt>IFT &part;Q<sub>crit</sub> / &part;R<sub>TIM</sub></dt><dd id="hbm2-out-rtim">—</dd></div>
              <div><dt>IFT &part;Q<sub>crit</sub> / &part;T<sub>cool</sub></dt><dd id="hbm2-out-tcool">—</dd></div>
              <div><dt>Active Manifold Point</dt><dd id="hbm2-out-state">—</dd></div>
            </dl>

            <div class="hbm2-view-row" role="group" aria-label="Select right-panel bifurcation view">
              <button type="button" class="is-active" data-hbm2-view="manifold">S-Curve Manifold T<sub>max</sub>(Q)</button>
              <button type="button" data-hbm2-view="ift">IFT Fold Sensitivities</button>
              <button type="button" data-hbm2-view="transient">Runaway Blow-Up ODE T(t)</button>
            </div>

            <div class="hbm2-cv-wrap">
              <canvas id="hbm2-cv" width="720" height="340" role="img" aria-label="Dual 32-Hi HBM4 bifurcation visualization showing live 3D isometric stacked TSV silicon dies over an animated liquid cold plate on the left and the Keller pseudo-arclength S-curve runaway manifold, IFT fold sensitivity bars, or transient runaway trajectory on the right"></canvas>
            </div>
            <div class="hbm2-scrub-bar">
              <label for="hbm2-scrub" style="font-family:var(--font-mono);font-size:.68rem;color:var(--ink-2)">Arclength s</label>
              <input id="hbm2-scrub" type="range" min="0" max="80" step="1" value="30">
            </div>
            <div id="hbm2-ift-readout" class="hbm2-ift">Exact IFT Fold Gradient active (click &ldquo;Verify IFT Sensitivities vs FD&rdquo; to verify analytical fold derivatives against full-continuation central finite differences).</div>

            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Publication-Ready LaTeX Bifurcation Summary (booktabs)</h2>
            <pre id="hbm2-latex" class="hbm2-pre"></pre>
            <div id="hbm2-sha" class="hbm2-sha">WebCrypto SHA-256 Verification Certificate: computing...</div>

            <div class="actions">
              <button type="button" class="btn btn-primary" id="hbm2-copy-latex">Copy LaTeX Table</button>
              <button type="button" class="btn" id="hbm2-dl-csv">Download S-Curve CSV</button>
              <button type="button" class="btn" id="hbm2-dl-json">Export Verification JSON</button>
              <a class="btn" href="../diligence.html#receipt-verifier">Verify Certificate &rarr;</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    _wb_page(
        "workbench/hbm4-bifurcation-lab.html",
        body,
        title="Live 32-Hi HBM4 Saddle-Node Bifurcation & IFT Fold-Sensitivity Engine | Periastra Workbench",
        description="Client-side float64 Keller bordered continuation solver tracing 32-Hi HBM4 S-curve runaway manifolds through det(J)=0 with exact Implicit Function Theorem fold sensitivities and 3D TSV cutaway.",
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

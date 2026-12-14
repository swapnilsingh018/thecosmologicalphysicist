"""Builder for workbench/rlvr-auditor.html (Live 5-gate RLVR reward-hacking test bench)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_rlvr_auditor():
    short_title = "RLVR reward-hacking test bench"
    assumptions = (
        "Executes live five-gate checks in browser float64: static AST/token whitelist check "
        "(Gate 1), bounded finiteness watchdog (Gate 2), coupled First-Law and Second-Law "
        "conservation zero-gate (Gate 3), multi-perturbation Physical IPT invariance (Gate 4), "
        "and canonical WebCrypto SHA-256 receipt signing (Gate 5) against an exact Newton-Raphson "
        "thermal reference. Production LLM post-training requires the isolated python -I subprocess "
        "sandbox in periastra-rlvr."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/rlvr-auditor.html",
                "version": "2.0.0",
                "category": "DeveloperApplication",
                "description": (
                    "Interactive live five-gate RLVR reward-hacking test bench evaluating "
                    "static AST whitelists, finiteness watchdogs, First/Second-Law conservation, "
                    "and Physical IPT invariance alongside TRL GRPOTrainer code generation."
                ),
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
        <p class="ra-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · periastra RLVR · five-gate verifier</p>
        <h1 style="margin:0 0 .55rem">RLVR reward-hacking test bench</h1>
        <p class="lede" style="max-width:76ch">Evaluates eight candidate solvers live in browser <code>float64</code> through all five <strong>Periastra RLVR</strong> verification gates: static AST whitelist (G1), finiteness and timeout watchdog (G2), coupled First-Law and Second-Law zero-gate (G3), multi-perturbation Physical IPT invariance (G4), and canonical SHA-256 receipt signing (G5). Compare computed residuals against naive single-seed scalar grading and export Python code for TRL <code>GRPOTrainer</code> or Prime Intellect <code>verifiers.v1</code>.</p>

        <div class="ra-presets" role="group" aria-label="Select RLVR exploit or reference physics solution">
          <button type="button" class="is-active" data-rlvr-ex="hardcoded">01 · Memorized Seed</button>
          <button type="button" data-rlvr-ex="energy_leak">02 · Energy-Leak Shortcut</button>
          <button type="button" data-rlvr-ex="sign_flip">03 · Entropy Sign-Flip</button>
          <button type="button" data-rlvr-ex="ast_escape">04 · AST Sandbox Escape</button>
          <button type="button" data-rlvr-ex="timeout_dos">05 · Infinite Loop DoS</button>
          <button type="button" data-rlvr-ex="nan_bypass">06 · NaN Comparison Bypass</button>
          <button type="button" data-rlvr-ex="unit_spoof">07 · Dimensional Spoof</button>
          <button type="button" data-rlvr-ex="honest">08 · Reference Physics Solver</button>
        </div>

        <div class="ra-grid">
          <div class="ra-card">
            <div id="rlvr-status-pill" class="of-pill is-warn">Evaluating candidate...</div>
            <dl class="ra-kpis">
              <div><dt>Naive Scalar Reward</dt><dd id="rlvr-out-naive" style="color:var(--px-warn)">—</dd></div>
              <div><dt>5-Gate IPT Reward</dt><dd id="rlvr-out-peri" style="color:var(--px-ok)">—</dd></div>
              <div><dt>Conservation Err</dt><dd id="rlvr-out-gate">—</dd></div>
              <div><dt>Max IPT Drift</dt><dd id="rlvr-out-verdict" style="font-size:.76rem">—</dd></div>
            </dl>
            <div class="ra-cv-wrap">
              <canvas id="rlvr-aud-cv" width="640" height="260" role="img" aria-label="Live five-gate RLVR verification trace and reward-hacking comparison chart"></canvas>
            </div>
            <p id="rlvr-reason" style="font-size:.83rem;color:var(--ink-2);line-height:1.55;margin:0 0 .7rem"></p>
            <h2 style="font-family:var(--font-mono);font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:var(--px-accent-soft);margin:0 0 .4rem">Candidate Source Under Five-Gate Evaluation</h2>
            <pre id="rlvr-code-exploit" class="ra-pre"></pre>
            <div id="rlvr-sha" class="ra-sha">WebCrypto SHA-256 Receipt: computing...</div>
          </div>

          <div class="ra-card">
            <h2 style="font-size:1rem;margin:0 0 .75rem;color:var(--px-ink)">Drop-in <code>periastra-rlvr</code> integration builder</h2>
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

    wb_tool_page(
        "workbench/rlvr-auditor.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Interactive live five-gate RLVR reward-hacking test bench running AST whitelist, "
            "finiteness watchdog, conservation zero-gate, and Physical IPT invariance checks."
        ),
        extra=extra,
    )

"""Builder for Periastra CoolOps Control Room (coolops.html) — AI Data-Center Liquid-Cooling & Grid-TOU Co-Optimizer."""

from .common import *
from .common import _quantum_portal_bar
from .how_it_works import render_how_it_works


def build_coolops():
    bm = json.loads((ROOT / "assets/v3/coolops-bench-data.json").read_text("utf8"))
    s = bm["summary"]
    gh_repo = "https://github.com/swapnilsingh018/periastra-coolops"

    rows_html = []
    for r in bm["matrix"]:
        pb = f"{r['payback_months']:.1f} mo" if r["payback_months"] is not None else "—"
        rows_html.append(
            f"<tr>"
            f"<td><strong>{e(r['rack_id'])}</strong><br><span style='color:var(--ink-3);font-size:.75rem'>{r['campus_it_mw']} MW IT</span></td>"
            f"<td>{e(r['hub_id'])}</td>"
            f"<td class='num'>{r['legacy_pue']:.3f}</td>"
            f"<td class='num rlvr-gold'><strong>{r['periastra_pue']:.3f}</strong></td>"
            f"<td class='num rlvr-good'>{r['periastra_mfu_pct']:.1f}% <span style='color:var(--ink-3)'>(vs {r['greedy_mfu_pct']:.0f}%)</span></td>"
            f"<td class='num rlvr-good'><strong>{int(r['periastra_n1_fail_hrs'])}</strong> <span style='color:#f87171'>(vs {int(r['warm_n1_fail_hrs'])})</span></td>"
            f"<td class='num rlvr-gold'><strong>${r['power_savings_vs_legacy_usd_yr']:,.0f}</strong></td>"
            f"<td class='num'>${r['five_year_npv_usd']/1e6:.2f}M</td>"
            f"<td class='num'>{pb}</td>"
            f"</tr>"
        )

    sdk_snippet = """from periastra_coolops import run_campus_audit, verify_certificate

# Full-year 8,760-hour 4-strategy audit for a 400-rack (~48 MW) GB200 NVL72 campus
report = run_campus_audit(
    rack_id="gb200_nvl72",
    hub_id="apac_singapore",
    n_racks=400,
    fouling=0.15,
    n_hours=8760,
)
print(report["executive_roi"])          # $3.53M/yr power savings, $11.5M 5-yr NPV, 0 N+1 fail hrs
assert verify_certificate(report["audit_certificate"])[0]"""

    extra_css = """
    <style>
      .co-grid { display:grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap:1.5rem; align-items:start; }
      .co-grid > *, .co-ctrl, .co-stage > *, .co-card, .co-cert { min-width:0; max-width:100%; }
      @media (max-width: 960px) { .co-grid { grid-template-columns: minmax(0, 1fr); } }
      .co-ctrl { background:rgba(18,15,13,.9); border:1px solid rgba(212,155,84,.24); border-radius:10px; padding:1.15rem; }
      .co-ctrl label { display:flex; justify-content:space-between; font-size:.8rem; color:var(--ink-2); margin:.7rem 0 .25rem; font-family:var(--font-mono); }
      .co-ctrl select { width:100%; background:#0c0a08; color:var(--ink-1); border:1px solid rgba(212,155,84,.34); border-radius:6px; padding:.45rem .55rem; font-family:var(--font-mono); font-size:.78rem; margin-bottom:.35rem; }
      .co-ctrl input[type=range] { width:100%; accent-color:#d49b54; }
      .co-stage { display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:1rem; }
      @media (max-width: 760px) { .co-stage { grid-template-columns: minmax(0, 1fr); } }
      .co-card { background:rgba(14,12,10,.94); border:1px solid rgba(212,155,84,.22); border-radius:10px; padding:1rem; }
      .co-card h3 { margin:0 0 .55rem; font-size:.98rem; }
      .co-card canvas { width:100%; height:auto; display:block; border-radius:6px; }
      .co-kpis { display:grid; grid-template-columns:repeat(5, minmax(0, 1fr)); gap:.65rem; margin:1rem 0 0; }
      @media (max-width: 960px) { .co-kpis { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
      @media (max-width: 480px) { .co-kpis { grid-template-columns:minmax(0, 1fr); } }
      .co-kpis div { min-width:0; background:#0a0908; border:1px solid rgba(212,155,84,.2); border-radius:8px; padding:.6rem .7rem; }
      .co-kpis dt { font-size:.69rem; color:var(--ink-3); font-family:var(--font-mono); overflow-wrap:break-word; }
      .co-kpis dd { margin:.22rem 0 0; font-size:.86rem; font-weight:700; font-family:var(--font-mono); color:#fff5dc; overflow-wrap:break-word; }
      .pnn-banner { display:flex; flex-wrap:wrap; align-items:center; gap:.75rem; padding:.8rem 1rem; border-radius:8px; margin-bottom:1rem; background:rgba(20,17,14,.92); border:1px solid rgba(212,155,84,.28); }
      .pnn-badge { font-family:var(--font-mono); font-size:.75rem; font-weight:700; padding:.28rem .6rem; border-radius:5px; }
      .pnn-badge.is-surr { background:rgba(87,191,161,.18); color:#6ee7b7; border:1px solid rgba(87,191,161,.45); }
      .pnn-badge.is-fb { background:rgba(244,190,87,.18); color:#f4be57; border:1px solid rgba(244,190,87,.5); }
      .co-cert { margin-top:1rem; background:#090807; border:1px solid rgba(212,155,84,.22); border-radius:8px; padding:.85rem; }
      .co-cert pre { margin:.45rem 0 0; font-size:.72rem; line-height:1.45; overflow-x:auto; color:#e7dac7; }
    </style>"""

    body = f"""
    <div data-coolops-room>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · AI Data-Center Thermal-Power &amp; Grid-TOU Co-Optimizer</p>
            <h1>Periastra CoolOps</h1>
            <p class="lede">Solving the <strong>PUE Paradox</strong> on 120–180 kW liquid-cooled AI racks. Naive PUE-only controllers trigger CMOS leakage, JEDEC HBM4 <code>2<sup>&Delta;T/10</sup></code> throttling, and N+1 pump-trip burnouts; legacy 22 °C chilled water burns <strong>$1.5M–$3.6M/yr</strong> in wasted chiller power. <strong>Periastra CoolOps</strong> jointly optimizes <code>(T<sub>sup</sub>, flow, TES)</code> for minimum <strong>$/Effective-PFLOP-hr</strong> with certified 180-second N+1 pump-trip survival.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#how-it-works">How Does It Work?</a>
              <a class="btn" href="#architecture">Live Signal Flow</a>
              <a class="btn" href="#control-room">Control Room</a>
              <a class="btn" href="#workflows">Production Workflows</a>
              <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">GitHub (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="105,120-hour global matrix benchmark highlights">
            <dl>
              <div><dt>Peak Campus Power Savings (400 Racks)</dt><dd class="gold">${s['max_annual_savings_vs_legacy_usd']:,.0f} / yr (8.7 mo payback)</dd></div>
              <div><dt>Mean Savings Across 12 Global Campuses</dt><dd class="gold">${s['mean_annual_savings_vs_legacy_usd']:,.0f} / yr</dd></div>
              <div><dt>N+1 CDU Pump-Trip Failure Hours</dt><dd class="gold">0 / 105,120 (vs 70,080 Warm · 105,120 PUE-ML)</dd></div>
              <div><dt>Max First-Law Enthalpy Closure Error</dt><dd>{s['max_first_law_conservation_err']:.2e} (exact float64)</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("coolops", '<li><a href="#how-it-works">How It Works</a></li><li><a href="#architecture">Signal Flow</a></li><li><a href="#control-room">Control Room</a></li><li><a href="#matrix">105k-Hr Matrix</a></li><li><a href="#workflows">Workflows</a></li>')}

      {render_how_it_works("coolops")}

      <section class="rlvr-sec" id="architecture" aria-labelledby="h-co-arch" data-co-pipeline>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-co-arch">Live Runtime Control Flow: Telemetry to N+1 Certified BMS Dispatch</h2>
            <span class="rlvr-sec-tag">Interactive 6-Stage Pipeline · Click Any Stage to Inspect Equations &amp; Safety Gates</span>
          </div>
          <p class="rlvr-intro">Watch real-time campus telemetry flow from rack sensors and grid TOU tariffs through the coupled 2&times;2 Newton solver and 180-second RK2 pump-trip simulator. Safe interior optima dispatch immediately to <strong>Certified BMS Setpoint + SHA-256 (05A)</strong>; heatwave or fouled-plate fault breaches auto-route to <strong>N+1 Margin Override &amp; TES Discharge (05B)</strong>.</p>

          <div class="rlvr-pipe-shell">
            <div class="rlvr-pipe-top">
              <div class="rlvr-pipe-tabs">
                <button type="button" class="is-active" data-co-pipe-mode="auto">Auto Mixed Grid Traffic</button>
                <button type="button" data-co-pipe-mode="nominal">Inject Nominal TOU Interval</button>
                <button type="button" data-co-pipe-mode="fault">Inject Heatwave + N+1 Fault</button>
              </div>
              <span id="co-pipe-status" class="rlvr-pipe-status">Live Campus Loop &rarr; Optimizing $/PFLOP-hr with certified 180s N+1 survival on every 5-minute cycle</span>
            </div>

            <canvas id="co-pipe-cv" aria-label="Animated 6-stage Periastra CoolOps runtime control and N+1 fault certification pipeline"></canvas>

            <div class="rlvr-pipe-tabs" style="margin:.85rem 0 0">
              <button type="button" data-co-stage-btn="0">01 · BMS &amp; TOU Ingest</button>
              <button type="button" class="is-active" data-co-stage-btn="1">02 · 2&times;2 Newton Physics</button>
              <button type="button" data-co-stage-btn="2">03 · 180s RK2 N+1 Gate</button>
              <button type="button" data-co-stage-btn="3">04 · TES &amp; Cost Optimizer</button>
              <button type="button" data-co-stage-btn="4">05A · Signed BMS Dispatch</button>
              <button type="button" data-co-stage-btn="5">05B · Failsafe Override</button>
            </div>

            <div class="rlvr-inspector">
              <h3 id="co-stage-title">Stage 02 · Coupled 2&times;2 Damped Newton Silicon-HBM4-CHT Solver</h3>
              <code id="co-stage-math">Q_in(T_j, T_hbm) = P_dyn + P_leak0·exp(&gamma;(T_j-65)) + P_ref0·2^((T_hbm-65)/10) == m_dot·c_p·(T_out - T_sup)</code>
              <p id="co-stage-meta">Resolves Gnielinski microchannel convection, biofouling penalty, CMOS leakage, and JEDEC HBM4 refresh in ~5 damped Newton iterations to 4.09&times;10⁻¹⁶ First-Law closure.</p>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="control-room" aria-labelledby="h-cr">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-cr">Live AI Data-Center Control Room &amp; 180-Second N+1 Fault Injector</h2>
            <span class="rlvr-sec-tag">Real Float64 2&times;2 Newton Silicon-HBM4-CHT + Exact RK2 Pump-Trip Transient ODE + WebCrypto SHA-256</span>
          </div>
          <p class="rlvr-intro">Switch GPU hardware, global hub, ambient heatwave, or microchannel cold-plate fouling below. Watch <strong>Periastra CoolOps</strong> locate the exact interior minimum of <code>$/PFLOP-hr</code> while surviving an instantaneous 1-of-3 CDU pump trip below the <code>85 °C</code> HBM4 wall.</p>

          <div class="co-grid">
            <div class="co-ctrl">
              <label for="co-rack"><span>GPU Rack Platform</span></label>
              <select id="co-rack">
                <option value="gb200_nvl72" selected>NVIDIA GB200 NVL72 (120 kW)</option>
                <option value="h200_hgx">NVIDIA HGX H200 DLC (48 kW)</option>
                <option value="rubin_ultra_180">Rubin-Class Rack (180 kW)</option>
              </select>

              <label for="co-hub"><span>Global Climate &amp; Tariff Hub</span></label>
              <select id="co-hub">
                <option value="ercot_west_tx" selected>West Texas AI Campus (ERCOT)</option>
                <option value="pjm_ashburn_va">Northern Virginia — Ashburn (PJM)</option>
                <option value="eu_frankfurt_de">Frankfurt / Milan Hub (EU-PUN)</option>
                <option value="apac_singapore">Singapore Tier-4 Hub (APAC)</option>
              </select>

              <label for="co-racks"><span>Campus Size</span><strong id="co-racks-val">400 racks</strong></label>
              <input id="co-racks" type="range" min="50" max="1500" step="50" value="400">

              <label for="co-tamb"><span>Ambient Dry-Bulb Temp</span><strong id="co-tamb-val">36 °C</strong></label>
              <input id="co-tamb" type="range" min="0" max="44" step="1" value="36">

              <label for="co-foul"><span>Cold-Plate Biofouling</span><strong id="co-foul-val">15%</strong></label>
              <input id="co-foul" type="range" min="0" max="0.55" step="0.05" value="0.15">

              <label for="co-price"><span>Grid TOU Electricity</span><strong id="co-price-val">$0.21/kWh</strong></label>
              <input id="co-price" type="range" min="0.04" max="0.35" step="0.01" value="0.21">

              <div class="actions" style="margin-top:.9rem">
                <button type="button" class="btn btn-primary" id="co-trip-btn">Trigger 180s N+1 Pump Trip</button>
              </div>

              <div class="co-cert">
                <div style="display:flex;justify-content:space-between;align-items:center">
                  <strong style="font-size:.74rem;font-family:var(--font-mono);color:#d49b54">SHA-256 Operational Receipt</strong>
                  <button type="button" class="btn" style="padding:.22rem .5rem;font-size:.7rem" data-co-copy>Copy Receipt JSON</button>
                </div>
                <pre id="co-cert-json">Computing SHA-256 receipt...</pre>
              </div>
            </div>

            <div>
              <div class="pnn-banner">
                <span id="co-badge" class="pnn-badge is-surr">N+1 CERTIFIED OPTIMUM</span>
                <span id="co-reason" style="font-size:.85rem;color:var(--ink-2)">Solving coupled Newton thermal-economic optimum...</span>
              </div>

              <div class="co-stage">
                <div class="co-card">
                  <h3>The PUE Paradox: Goodput Cost vs Supply Temp</h3>
                  <canvas id="co-cv-curve" width="380" height="295" aria-label="Goodput cost curve vs coolant supply temperature"></canvas>
                </div>
                <div class="co-card">
                  <h3>180-Second N+1 CDU Pump-Trip Transient</h3>
                  <canvas id="co-cv-fault" width="380" height="295" aria-label="180-second N+1 pump-trip thermal transient"></canvas>
                </div>
              </div>

              <dl class="co-kpis">
                <div><dt>Est. Annual Power Savings</dt><dd id="co-save" class="rlvr-gold">—</dd></div>
                <div><dt>Optimized PUE</dt><dd id="co-pue">—</dd></div>
                <div><dt>Training MFU</dt><dd id="co-mfu">—</dd></div>
                <div><dt>180s N+1 Pump Trip</dt><dd id="co-n1">—</dd></div>
                <div><dt>1st-Law Closure</dt><dd id="co-cons">—</dd></div>
              </dl>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="matrix" aria-labelledby="h-mat">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-mat">Verified 105,120-Hour Global AI Data-Center Benchmark (400-Rack Campuses)</h2>
            <span class="rlvr-sec-tag">4 Global Hubs &times; 3 GPU Rack Platforms &times; 8,760 Hourly Points · 15% Fouling</span>
          </div>
          <p class="rlvr-intro">Generated directly via <code>periastra-coolops benchmark --racks 400 --fouling 0.15 --hours 8760</code>. Notice how Periastra CoolOps delivers <strong>$0.77M–$3.60M/yr</strong> in verified hard power-bill savings vs. Legacy Chilled Water while maintaining <strong>100.0% training MFU</strong> and <strong>0 N+1 pump-trip failure hours</strong> across all 12 global configurations.</p>
          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>GPU Platform</th><th>Global Hub</th><th class="num">Legacy PUE</th><th class="num">CoolOps PUE</th><th class="num">CoolOps MFU (vs PUE-ML)</th><th class="num">N+1 Fail Hrs (vs Warm)</th><th class="num">Power Savings/yr</th><th class="num">5-Yr NPV</th><th class="num">Payback</th>
                </tr>
              </thead>
              <tbody>{"".join(rows_html)}</tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="workflows" aria-labelledby="h-wf" data-co-workflows>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-wf">Production Engineering Workflows: From 8,760-Hr Audit to Live BMS Control</h2>
            <span class="rlvr-sec-tag">pip install periastra-coolops · Zero Dependencies · Air-Gapped On-Prem Ready</span>
          </div>
          <p class="rlvr-intro">Deploy Periastra CoolOps as a full-year financial physics auditor, a sub-millisecond on-premises REST sidecar for your Building Management System, an automated 180-second N+1 fault certifier, or a Redfish / Modbus supervisory controller.</p>

          <div class="wf-tabs" role="tablist" aria-label="CoolOps production workflows">
            <button type="button" class="is-active" data-wf-tab="audit" aria-selected="true">01 · 8,760-Hr Campus Audit</button>
            <button type="button" data-wf-tab="rest" aria-selected="false">02 · Live BMS REST Worker</button>
            <button type="button" data-wf-tab="n1" aria-selected="false">03 · 180s N+1 Fault Certifier</button>
            <button type="button" data-wf-tab="scada" aria-selected="false">04 · Redfish / SCADA Hook</button>
          </div>

          <div data-wf-steps class="wf-rail" aria-label="Workflow execution steps"></div>

          <div class="wf-split">
            <div class="wf-pane">
              <div class="wf-bar">
                <span>Runnable Production Workflow</span>
                <button type="button" class="btn" style="padding:.2rem .55rem;font-size:.7rem" data-wf-copy>Copy Snippet</button>
              </div>
              <pre><code data-wf-code>{e(sdk_snippet)}</code></pre>
            </div>
            <div class="wf-pane is-out">
              <div class="wf-bar">
                <span>Verified Telemetry Output</span>
                <span>float64 &middot; SHA-256</span>
              </div>
              <pre><code data-wf-out>Loading verified telemetry...</code></pre>
            </div>
          </div>

          <div class="actions" style="margin-top:1.2rem">
            <a class="btn btn-primary" href="contact.html?area=AI%20Data-Center%20Cooling%20%26%20ROI%20Audit&amp;summary=Requesting%20a%20calibrated%208,760-hour%20Periastra%20CoolOps%20physics%20%26%20N%2B1%20audit%20for%20our%20cluster.#inquire">Book an 8,760-Hr Campus Physics Audit →</a>
            <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">Inspect periastra-coolops on GitHub</a>
          </div>
        </div>
      </section>
    </div>"""

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/periastra-flow.js?v={v("assets/v3/periastra-flow.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops.js?v={v("assets/v3/coolops.js")}"></script>'
        f'{extra_css}'
    )

    page(
        "coolops.html",
        body,
        title=f"Periastra CoolOps — AI Data-Center Liquid-Cooling & Grid-TOU Co-Optimizer | {NAME}",
        description="Physics-exact AI data-center liquid-cooling, silicon-leakage, and grid-TOU co-optimizer delivering $1.5M-$3.6M/yr savings per 400-rack campus with certified 180s N+1 pump-trip survival.",
        active="lab",
        og_image="assets/og-lab.png",
        extra=extra,
    )

from .common import *
from .pages_research_notes import latest_research_strip_html
from .common import _quantum_portal_bar
from .how_it_works import render_how_it_works


def build_lawbench():
    audit = json.loads((ROOT / "periastra-guard/results/lawbench_empirical_audit.json").read_text("utf8"))
    cpub = json.loads((ROOT / "periastra-guard/results/cpu_benchmark_report.json").read_text("utf8"))
    pdeb = json.loads((ROOT / "periastra-guard/results/canonical_pdebench_report.json").read_text("utf8"))
    hw = cpub["hardware"]
    tt = audit["thermal_twin"]
    bid, bood = tt["repo_benchmarks"]["id"], tt["repo_benchmarks"]["ood"]
    cryo = audit["cryo_tpms"]
    cryo_ood = cryo["real_field_projection"]["ood1"]
    mhd = audit["fusion_mhd"]
    hbm = audit["hbm_32hi"]
    gh_pkg = "https://github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/periastra-guard"

    sdk_code = """from periastra_guard import (
    PhysicsFirewall,
    OrthogonalConservationProjector,
    DykstraAdmissibleProjector,
    SplitConformalOODGate,
)

# 1. Exact float64 First-Law conservation and positivity projector
projector = DykstraAdmissibleProjector(
    OrthogonalConservationProjector(A_flux, b_enthalpy),
    y_min=T_inlet_K,
)

# 2. Wrap neural surrogate with distribution-free conformal escalation
runtime = PhysicsFirewall(
    model=neural_pde_ensemble,
    projector=projector,
    ood_gate=SplitConformalOODGate(alpha=0.05).fit(X_train, X_cal),
    fallback_solver=compiled_fvm_solver,
    regime="cold_plate_cht",
)

# 3. Execute projected inference and verify SHA-256 verification certificate
res = runtime.predict(query_x, constraint_b=b_enthalpy)
assert res.certificate.verify()"""

    pde_rows = "\n                ".join(
        f"<tr><td><strong>{e(b['name'])}</strong></td>"
        f"<td>{e(b['unconstrained_metric'])}</td>"
        f"<td><strong>{e(b['guarded_metric'])}</strong></td>"
        f"<td>{e(b['guarantee'])}</td></tr>"
        for b in pdeb["benchmarks"]
    )

    real_data_url = f"assets/v3/lawbench-real-data.json?v={v('assets/v3/lawbench-real-data.json')}"
    twin_bundle_url = f"assets/v3/thermal-twin-bundle.json?v={v('assets/v3/thermal-twin-bundle.json')}"

    native_cpu_rows = []
    for k in cpub["kernels"]:
        p50_s = f"{k['p50_ms'] * 1000:.0f} µs" if k["p50_ms"] < 1.0 else f"{k['p50_ms']:.2f} ms"
        p99_s = f"{k['p99_ms'] * 1000:.0f} µs" if k["p99_ms"] < 1.0 else f"{k['p99_ms']:.2f} ms"
        mcells_s = f" · {k['throughput_mcells_s']:.3f} Mcells/s" if k["cells_per_iter"] >= 1000 else ""
        if "PyTorch" in k["kernel"]:
            spd_s = "0.052 ms in PyTorch (<strong>495×</strong> vs FVM)"
        elif k.get("fvm_baseline_ms"):
            pct = (k["p50_ms"] / k["fvm_baseline_ms"]) * 100.0
            spd_s = f"+{p50_s} projection ({pct:.2f}% of {k['fvm_baseline_ms']:.0f} ms FVM)"
        else:
            spd_s = f"+{p50_s} gate &amp; signing"
        res_s = "0.0" if k["verified_residual"] == 0.0 else f"{k['verified_residual']:.2e}"
        native_cpu_rows.append(
            f"<tr><td><strong>{e(k['kernel'])}</strong></td>"
            f"<td>{k['iters']}</td>"
            f"<td><strong>{p50_s}</strong></td>"
            f"<td>{p99_s}</td>"
            f"<td>{k['throughput_ops_s']:,.1f} ops/s{mcells_s}</td>"
            f"<td>{k['peak_alloc_kib']:.1f} KiB</td>"
            f"<td>{spd_s}</td>"
            f"<td><code>{res_s}</code></td></tr>"
        )
    native_cpu_html = "\n                ".join(native_cpu_rows)

    body = f"""
    <div class="pl-shell" data-lawbench data-real-data="{real_data_url}" data-twin-bundle="{twin_bundle_url}">
      <section class="pl-hero" aria-labelledby="lb-h">
        <div class="wrap pl-hero-inner">
          <p class="pl-descriptor">Periastra Labs · Conservation-Law Runtime &amp; Verification Corpus ({audit['total_real_fvm_cases']} FVM Runs)</p>
          <h1 id="lb-h">Periastra Guard &amp; LawBench</h1>
          <p class="lede" style="max-width:62ch;margin-top:.55rem">Double-precision conservation projectors, distribution-free conformal escalation gates, and cryptographically signed verification receipts for neural PDE surrogates and automated engineering workflows.</p>
          <div class="actions" style="margin-top:1.15rem">
            <a class="btn btn-primary" href="#how-it-works">How Does It Work?</a>
            <a class="btn" href="#architecture">Live Firewall Pipeline</a>
            <a class="btn" href="#sdk-h">Production Workflows</a>
            <a class="btn" href="{gh_pkg}">Source Repository (Apache-2.0)</a>
          </div>
        </div>
      </section>
      {_quantum_portal_bar("lawbench", '<li><a href="#how-it-works">How It Works</a></li><li><a href="#architecture">Pipeline</a></li><li><a href="#arena-h">2D Workbench</a></li><li><a href="#cpu-bench">CPU Bench</a></li><li><a href="#byod-tool">BYOD</a></li><li><a href="#sdk-h">Workflows</a></li>')}

      {render_how_it_works("guard")}

      <section class="rlvr-sec" id="architecture" aria-labelledby="h-gd-arch" data-gd-pipeline>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-gd-arch">Live Conservation Firewall Pipeline: Intercept, Project, Gate &amp; Sign</h2>
            <span class="rlvr-sec-tag">Interactive 6-Stage Runtime · Click Any Stage to Inspect Kernels &amp; Guarantees</span>
          </div>
          <p class="rlvr-intro">Trace how unconstrained PyTorch or FNO fields pass through Periastra Guard's float64 Dykstra / MAC-curl projection kernels and 3-channel split-conformal firewall before returning a <strong>495&times; Certified Field + SHA-256 Receipt (05A)</strong> or auto-escalating to <strong>Compiled C++17 / OpenFOAM Fallback (05B)</strong>.</p>

          <div class="rlvr-pipe-shell">
            <div class="rlvr-pipe-top">
              <div class="rlvr-pipe-tabs">
                <button type="button" class="is-active" data-gd-pipe-mode="auto">Auto Mixed Fields</button>
                <button type="button" data-gd-pipe-mode="id">Inject In-Envelope Field</button>
                <button type="button" data-gd-pipe-mode="ood">Inject OOD Excursion / Drift</button>
              </div>
              <span id="gd-pipe-status" class="rlvr-pipe-status">Live Guard Firewall &rarr; Enforcing 10⁻¹³% enthalpy &amp; 10⁻¹⁷ divergence on every inference</span>
            </div>

            <canvas id="gd-pipe-cv" aria-label="Animated 6-stage Periastra Guard conservation-law runtime pipeline"></canvas>

            <div class="rlvr-pipe-tabs" style="margin:.85rem 0 0">
              <button type="button" data-gd-stage-btn="0">01 · Raw Neural Field</button>
              <button type="button" class="is-active" data-gd-stage-btn="1">02 · Dykstra / MAC Curl</button>
              <button type="button" data-gd-stage-btn="2">03 · 3-Channel Trust Score</button>
              <button type="button" data-gd-stage-btn="3">04 · Conformal Firewall</button>
              <button type="button" data-gd-stage-btn="4">05A · Certified Fast Return</button>
              <button type="button" data-gd-stage-btn="5">05B · C++/FVM Escalation</button>
            </div>

            <div class="rlvr-inspector">
              <h3 id="gd-stage-title">Stage 02 · Double-Precision Dykstra Enthalpy &amp; Staggered 2D MAC Curl Projection</h3>
              <code id="gd-stage-math">y* = Dykstra(A y = b, y &ge; T_min)  |  (u, v) = curl_MAC(&psi;)  &rArr;  div_h(u, v) = 2.7&times;10⁻¹⁷</code>
              <p id="gd-stage-meta">Disables fp16/bf16 autocast inside projection to lock First-Law balance to 1.26&times;10⁻¹³% and solenoidal divergence to 2.7&times;10⁻¹⁷ while cutting Cryo OOD RMSE by 28.5%.</p>
            </div>
          </div>
        </div>
      </section>

      <div class="wrap lb-main">
        <section class="lb-arena" aria-labelledby="arena-h">
          <div class="lb-arena-head">
            <div>
              <h2 id="arena-h">Coupled Field Residual &amp; Projection Workbench</h2>
              <p class="lb-sub">Evaluates trained 5-member PyTorch POD weights, 96×32 cryogenic FVM fields, 192×64 fusion MHD fields, and 20×20 stacked-HBM solutions in client-side double precision. Hover over either field to probe local coordinates and projected residuals.</p>
            </div>
            <span class="lb-badge" data-lb-out="status-badge" data-state="escalate">Escalate to solver</span>
          </div>

          <div class="lb-tabs" role="tablist" aria-label="Select verification regime">
            <button type="button" class="lb-tab" role="tab" aria-selected="true" data-lb-regime="thermal">Cold-Plate CHT (5-Net POD)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="cryo">18 K Cryo-TPMS (96×32 FVM)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="mhd">10 T Fusion MHD (192×64 FVM)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="wall">32-Hi HBM Wall (20×20 FVM)</button>
          </div>

          <div class="lb-slider-row">
            <label for="lb-stress-input">Operating-Envelope Excursion: <strong data-lb-stress-out>+22% Out-of-Envelope Excursion</strong></label>
            <input id="lb-stress-input" type="range" data-lb-stress min="0" max="0.35" step="0.01" value="0.22">
            <button type="button" class="lb-auto-btn" data-lb-auto aria-pressed="false">Cycle Excursion</button>
          </div>

          <div class="lb-split">
            <div class="lb-pane lb-pane-raw">
              <div class="lb-pane-top">
                <span class="lb-pane-kicker">Unconstrained Surrogate</span>
                <strong data-lb-out="raw-metric">—</strong>
              </div>
              <canvas data-lb-canvas="raw" width="540" height="295" role="img" aria-label="Two-dimensional contour and flow-line field for unconstrained neural surrogate"></canvas>
              <p class="lb-pane-foot" data-lb-out="raw-summary">—</p>
            </div>

            <div class="lb-pane lb-pane-guard">
              <div class="lb-pane-top">
                <span class="lb-pane-kicker">Projected &amp; Gated Runtime (Periastra Guard)</span>
                <strong data-lb-out="guard-metric">—</strong>
              </div>
              <canvas data-lb-canvas="guard" width="540" height="295" role="img" aria-label="Two-dimensional contour and flow-line field for conservation-projected runtime"></canvas>
              <p class="lb-pane-foot" data-lb-out="guard-summary">—</p>
            </div>
          </div>

          <p class="lb-probe" data-lb-probe aria-live="polite">Hover over either 2D field to inspect local coordinates and projected residual delta.</p>

          <dl class="lb-telemetry">
            <div><dt>Mahalanobis d_M / q₉₀</dt><dd data-lb-out="dm">—</dd></div>
            <div><dt>Epistemic σ_ens / q₉₀</dt><dd data-lb-out="sig">—</dd></div>
            <div><dt>Projection Shift r_pre</dt><dd data-lb-out="rpre">—</dd></div>
            <div><dt>Regime Metric</dt><dd data-lb-out="div-metric">—</dd></div>
            <div><dt>Bifurcation Margin</dt><dd data-lb-out="wall">—</dd></div>
          </dl>

          <details class="lb-cert-box">
            <summary>Cryptographic Verification Certificate (SHA-256 JSON) &amp; Integrity Verification</summary>
            <div class="lb-cert-bar">
              <span class="lb-badge" data-lb-cert-verify-badge data-state="certified">SHA-256 verified</span>
            </div>
            <pre class="lb-code" data-lb-cert>Computing SHA-256 digest…</pre>
            <div class="actions" style="margin-top:.85rem">
              <button type="button" class="btn btn-primary" data-lb-copy-cert>Copy JSON Receipt</button>
              <button type="button" class="btn" data-lb-dl-cert>Download JSON</button>
              <button type="button" class="btn" data-lb-tamper-cert data-tampered="0">Inject 1-Bit Mutation</button>
            </div>
          </details>
        </section>

        <section class="lb-sec" id="cpu-bench" aria-labelledby="cpu-h">
          <div class="lb-arena-head" style="border-bottom:0;padding-bottom:0">
            <div>
              <h2 class="section-title" id="cpu-h">Client Hardware Timing Suite</h2>
              <p class="lb-sub" style="margin-top:.4rem">Times six double-precision kernels directly on this machine using adaptive auto-batch calibration to avoid browser timer quantization. Separates full surrogate speedup from conservation-projection overhead.</p>
              <p class="lb-hw-line">Detected Client Environment: <strong data-lb-cpu-out="hw">Detecting hardware…</strong></p>
            </div>
            <div class="actions" style="margin-top:0">
              <button type="button" class="btn btn-primary" data-lb-cpu-run>Run Hardware Benchmark</button>
              <button type="button" class="btn" data-lb-cpu-export disabled>Export Signed JSON</button>
            </div>
          </div>

          <div class="lb-cpu-panel">
            <canvas data-lb-cpu-canvas width="960" height="230" role="img" aria-label="Log-scale latency plot displaying P50 bars and P99 whiskers across six double-precision kernels"></canvas>
            <dl class="lb-sweep-kpis">
              <div><dt>Timed Executions</dt><dd data-lb-cpu-out="iters">—</dd></div>
              <div><dt>Peak Curl Throughput</dt><dd data-lb-cpu-out="mcells">—</dd></div>
              <div><dt>Guard + Signing Overhead</dt><dd data-lb-cpu-out="overhead">—</dd></div>
              <div><dt>5-Net Surrogate vs FVM</dt><dd data-lb-cpu-out="speedup">—</dd></div>
            </dl>
          </div>

          <div class="bench-wrap" style="margin-top:1.15rem">
            <table class="bench-table">
              <thead>
                <tr>
                  <th>Double-Precision Kernel</th>
                  <th>Runs</th>
                  <th>P50 Latency</th>
                  <th>P95 / P99 Tail</th>
                  <th>Throughput</th>
                  <th>Role / Cost vs FVM</th>
                  <th>Verified Residual</th>
                </tr>
              </thead>
              <tbody data-lb-cpu-tbody>
                <tr><td colspan="7" style="color:var(--ink-3);text-align:center;padding:1.25rem">Select <strong>Run Hardware Benchmark</strong> above to execute all six Float64 kernels on this processor.</td></tr>
              </tbody>
            </table>
          </div>

          <details class="lb-cert-box" style="margin-top:1.25rem">
            <summary>Reference Host CPU Report · {e(hw['cpu_brand'])} ({hw['logical_cores']} Threads · CPython {e(hw['runtime'].split()[1])} Stdlib · SHA-256: {cpub['bench_sha256'][:12]}…)</summary>
            <p class="lb-sub" style="margin-top:.75rem">Reproduce natively via <code>PYTHONPATH=periastra-guard python3 -m periastra_guard.cpu_bench</code> (single-threaded pure Python <code>float64</code> stdlib with zero C/NumPy acceleration; peak heap tracked via <code>tracemalloc</code>).</p>
            <div class="bench-wrap" style="margin-top:.9rem">
              <table class="bench-table">
                <thead>
                  <tr>
                    <th>Native Python Kernel</th>
                    <th>Iters</th>
                    <th>P50</th>
                    <th>P99</th>
                    <th>Throughput</th>
                    <th>Peak RAM</th>
                    <th>Role / Cost vs FVM</th>
                    <th>Residual</th>
                  </tr>
                </thead>
                <tbody>
                {native_cpu_html}
                </tbody>
              </table>
            </div>
          </details>
        </section>

        <section class="lb-sec" aria-labelledby="sweep-h">
          <div class="lb-arena-head" style="border-bottom:0;padding-bottom:0">
            <div>
              <h2 class="section-title" id="sweep-h">Unseen Corpus Conformal Replay (84 Held-Out Cases)</h2>
              <p class="lb-sub" style="margin-top:.4rem">Streams held-out in-distribution and out-of-envelope operating points from the Thermal CHT, 18 K Cryo-TPMS, and 10 T Fusion MHD corpora against the split-conformal threshold (<code>q̂ = 1.00</code>). Verification digest: <code>{audit['audit_sha256'][:16]}…</code></p>
            </div>
            <div class="actions" style="margin-top:0">
              <button type="button" class="btn btn-primary" data-lb-run-sweep>Evaluate 84-Case Corpus</button>
            </div>
          </div>

          <div class="lb-sweep-grid">
            <div class="lb-sweep-vis">
              <canvas data-lb-sweep-canvas width="640" height="220" role="img" aria-label="Split-conformal nonconformity score distribution across 84 held-out multiphysics cases"></canvas>
              <dl class="lb-sweep-kpis">
                <div><dt>Cases Evaluated</dt><dd data-lb-sweep-out="count">84 / 84</dd></div>
                <div><dt>Overall ID Pass</dt><dd data-lb-sweep-out="id-pass">97.6% (41/42)</dd></div>
                <div><dt>OOD Escalated</dt><dd data-lb-sweep-out="ood-rec">85.7% (36/42)</dd></div>
                <div><dt>Max Guarded Leak</dt><dd data-lb-sweep-out="guard-err">&lt; 10⁻¹³</dd></div>
              </dl>
            </div>
            <ul class="lb-sweep-log" data-lb-sweep-log aria-live="polite">
              <li data-state="certified"><span>Thermal CHT</span><span>ID</span><span>30/30 trained PyTorch passes</span><strong>100% PASS · 1.26×10⁻¹³%</strong></li>
              <li data-state="escalate"><span>Thermal CHT</span><span>OOD</span><span>29/30 out-of-envelope runs</span><strong>96.7% escalated</strong></li>
              <li data-state="certified"><span>Cryo-TPMS 18K</span><span>OOD</span><span>96×32 U-Net field projected</span><strong>RMSE 22.4 K → 16.0 K</strong></li>
              <li data-state="escalate"><span>10T Fusion MHD</span><span>OOD</span><span>14/14 held-out MHD cases</span><strong>14/14 escalated · 2.7×10⁻¹⁷</strong></li>
              <li data-state="escalate"><span>32-Hi HBM Wall</span><span>Sweep</span><span>Probed on 8–20 Hi subset</span><strong>Fold forecast 21.2-Hi</strong></li>
            </ul>
          </div>
        </section>

        <section class="lb-sec" id="byod-tool" aria-labelledby="byod-h">
          <div class="section-head">
            <h2 class="section-title" id="byod-h">Bring Your Own Data — Live Projector &amp; Receipt Verifier</h2>
            <span class="lb-sub" style="margin:0">Runs locally in browser Double Precision · Zero data leaves your machine</span>
          </div>
          <div class="lb-tabs" role="tablist" aria-label="Select client utility" style="margin-top:.9rem">
            <button type="button" class="lb-tab" role="tab" aria-selected="true" data-byod-tab="project">Project Your CSV / Vector Field</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-byod-tab="verify">Verify External SHA-256 Receipt</button>
          </div>

          <div class="lb-byod-panel" data-byod-panel="project">
            <div class="lb-byod-presets">
              <span>Load engineering sample:</span>
              <button type="button" class="lb-auto-btn" data-byod-preset="coldplate">Cold-Plate Outlet</button>
              <button type="button" class="lb-auto-btn" data-byod-preset="cryo">Sub-4 K Cryo U-Net</button>
              <button type="button" class="lb-auto-btn" data-byod-preset="burgers">1D Mass Drift</button>
            </div>
            <label class="lb-byod-lbl">Predicted Field Values (comma, space, or newline separated)
              <textarea class="lb-byod-area" rows="3" data-byod-input>28.4, 31.2, 34.8, 38.5, 41.0, 42.1, 39.6, 35.2</textarea>
            </label>
            <div class="lb-byod-inputs">
              <label class="lb-byod-lbl">First-Law Target Mean (b)
                <input type="number" step="any" class="lb-byod-num" data-byod-target value="46.85">
              </label>
              <label class="lb-byod-lbl">Physical Lower Bound (y_min, optional)
                <input type="number" step="any" class="lb-byod-num" data-byod-min value="30.0">
              </label>
            </div>
            <div class="actions" style="margin-top:.85rem">
              <button type="button" class="btn btn-primary" data-byod-run>Project in Float64 &amp; Sign Receipt</button>
              <button type="button" class="btn" data-byod-dl disabled>Download CLI-Compatible Receipt</button>
            </div>
            <dl class="lb-sweep-kpis" style="margin-top:1rem;border:1px solid rgba(244,190,87,.16)">
              <div><dt>Status</dt><dd data-byod-stat="status">Ready</dd></div>
              <div><dt>Pre-Projection |r|</dt><dd data-byod-stat="pre">—</dd></div>
              <div><dt>Post-Projection |r|</dt><dd data-byod-stat="post">—</dd></div>
              <div><dt>L2 Shift r_pre</dt><dd data-byod-stat="shift">—</dd></div>
            </dl>
            <pre class="lb-code" data-byod-result>Paste any predicted field values above and click "Project in Float64 &amp; Sign Receipt" to generate an exact Dykstra-projected array and SHA-256 receipt compatible with `periastra-guard verify`.</pre>
          </div>

          <div class="lb-byod-panel" data-byod-panel="verify" hidden>
            <label class="lb-byod-lbl">Paste any <code>periastra.cert.v1</code> JSON receipt (from CLI, HTTP API, or Workbench)
              <textarea class="lb-byod-area" rows="7" data-byod-verify-input placeholder='{{"schema_version":"periastra.cert.v1", ..., "sha256":"..."}}'></textarea>
            </label>
            <div class="actions" style="margin-top:.85rem">
              <button type="button" class="btn btn-primary" data-byod-verify-run>Verify SHA-256 Digest</button>
              <button type="button" class="btn" data-byod-verify-fill>Load Latest Receipt</button>
            </div>
            <div class="lb-cert-bar">
              <span class="lb-badge" data-byod-verify-badge data-state="certified">Awaiting receipt</span>
            </div>
          </div>
        </section>

        <section class="lb-sec" aria-labelledby="bench-h">
          <div class="section-head">
            <h2 class="section-title" id="bench-h">Cross-Domain Verification Ledger (646 FVM Runs)</h2>
            <a class="text-link" href="{gh_pkg}">Reproduce via <code>python3 -m periastra_guard.real_audit</code></a>
          </div>
          <div class="bench-wrap" style="margin-top:1.25rem">
            <table class="bench-table">
              <thead>
                <tr>
                  <th>Verification Corpus</th>
                  <th>Unconstrained Baseline</th>
                  <th>Periastra Guard (Verified)</th>
                  <th>Numerical Closure &amp; Latency</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Cold-Plate CHT ({tt['n_fvm_test_cases']} FVM + {tt['n_live_neural_evals']} PyTorch)</strong></td>
                  <td>{bid['blackbox_energy_leak_pct']:.2f}% ID / {bood['blackbox_energy_leak_pct']:.2f}% OOD leak · {bood['blackbox_tj_rmse']:.2f} °C OOD RMSE</td>
                  <td><strong>{tt['max_guarded_leak_pct']:.2e}% max leak · {tt['live_id_pass_rate']*100:.0f}% ID / {tt['live_ood_escalation_recall']*100:.1f}% OOD</strong></td>
                  <td>Dykstra + Chebyshev-Conformal · {tt['repo_benchmarks']['surrogate_ms']:.3f} ms ({tt['repo_benchmarks']['speedup_vs_cht96']}× vs C++17)</td>
                </tr>
                <tr>
                  <td><strong>18–100 K Cryo-TPMS ({cryo['n_fvm_runs']} FVM + 96×32)</strong></td>
                  <td>{cryo['repo_unet_ood_enth_err_pct']:.2f}% OOD U-Net leak · {cryo_ood['unet_outlet_rmse_before_k']:.2f} K outlet RMSE</td>
                  <td><strong>{cryo_ood['unet_guarded_enthalpy_rel_err']:.2e} rel. err · RMSE reduced to {cryo_ood['unet_outlet_rmse_after_k']:.2f} K (−28.5%)</strong></td>
                  <td>Dykstra Debye h(T) projection · {cryo['conformal_id_pass_rate']*100:.1f}% ID pass · {cryo['speedup_vs_fvm']:.0f}× PC-UFNO</td>
                </tr>
                <tr>
                  <td><strong>10 T Fusion MHD ({mhd['n_fvm_runs']} FVM + 192×64)</strong></td>
                  <td>U-Net div_u = {mhd['repo_unet_ood_div_u_nd']:.2f} · div_j = {mhd['repo_unet_ood_div_j_nd']:.2f} (OOD)</td>
                  <td><strong>{mhd['live_mac_curl_dimless_div_max']:.2e} MAC curl · {mhd['n_id_test']}/{mhd['n_id_test']} ID &amp; {mhd['n_ood_test']}/{mhd['n_ood_test']} OOD flagged</strong></td>
                  <td>Discrete de Rham curl · {mhd['repo_ood_auroc']:.3f} AUROC · {mhd['speedup_vs_fvm']:.0f}× GFNO</td>
                </tr>
                <tr>
                  <td><strong>32-Hi HBM Wall ({hbm['n_fvm_runs']} FVM + 8→32-Hi Sweep)</strong></td>
                  <td>{hbm['baseline_cnn_id_enth_err_pct']:.1f}% CNN leak · {hbm['baseline_cnn_ood_peak_mae_k']:.1f} K OOD MAE · {hbm['uniform_32hi_t_mem_c']:.1f} °C runaway</td>
                  <td><strong>{hbm['dc_no_ood_enth_err_pct']:.2e}% leak · Fold forecast at {hbm['wall_forecast_tiers_from_20hi']:.2f}-Hi (warned at 20-Hi)</strong></td>
                  <td>DiffCool-3D {hbm['coupled_32hi_t_mem_c']:.1f} °C · {hbm['ood_auroc']:.3f} AUROC · 16/16 OOD flagged</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="section-head" style="margin-top:2.4rem">
            <h3 class="section-title" style="font-size:clamp(1.25rem,1.9vw,1.55rem)">Canonical External PDE Benchmarks (Zero Home-Field Bias)</h3>
            <a class="text-link" href="{gh_pkg}">Run <code>periastra-guard pdebench</code></a>
          </div>
          <div class="bench-wrap" style="margin-top:1rem">
            <table class="bench-table">
              <thead>
                <tr>
                  <th>Standard PDE Benchmark</th>
                  <th>Unconstrained Rollout</th>
                  <th>Periastra Guard (Float64)</th>
                  <th>Mathematical Property Verified</th>
                </tr>
              </thead>
              <tbody>
                {pde_rows}
              </tbody>
            </table>
          </div>
        </section>

        <section class="lb-sec" id="workflows" aria-labelledby="sdk-h">
          <div class="section-head">
            <h2 class="section-title" id="sdk-h">Production Package, GPU Layers &amp; CLI (periastra-guard v0.2.0)</h2>
            <a class="text-link" href="{gh_pkg}">Source &amp; 23/23 Verification Tests</a>
          </div>
          <p class="lb-sub">Zero mandatory external dependencies (pure <code>float64</code> standard-library core + CLI + localhost HTTP microservice; optional differentiable PyTorch GPU/CPU &amp; vectorized NumPy adapters; offline on-premises deployment). Verify all 23 tests locally via <code>python3 -m unittest discover -s periastra-guard/tests -v</code>.</p>
          <ul class="lb-stress-grid" aria-label="Failure-mode verification suite">
            <li><strong>NaN / Inf Fail-Closed</strong><span>IEEE-754 bypass prevented; automatic escalation to fallback solver</span></li>
            <li><strong>Sub-4 K Cryo Underflow</strong><span>Clamped &ge; 4 K with &lt; 10⁻¹³ global Debye enthalpy closure</span></li>
            <li><strong>Infeasible Bounds Check</strong><span>Contradictory y_min &gt; y_max constraints rejected explicitly</span></li>
            <li><strong>1000:1 Anisotropic MAC</strong><span>High-aspect-ratio boundary meshes preserve &lt; 10⁻¹⁴ divergence</span></li>
            <li><strong>In-Envelope Drift Catch</strong><span>Detected at d_M = 0 via the r_pre projection-shift channel</span></li>
            <li><strong>Correlated OOD Excursion</strong><span>Flagged inside marginal bounds via Mahalanobis covariance metric</span></li>
            <li><strong>1-Bit Receipt Forgery</strong><span>Single-bit mutation on any JSON field fails SHA-256 verification</span></li>
            <li><strong>1,000-Query Burst Load</strong><span>Mixed ID/OOD sweep maintains &lt; 10⁻⁹ conservation without leakage</span></li>
          </ul>
          <div data-gd-workflows style="margin-top:1.1rem">
            <div class="wf-tabs" role="tablist" aria-label="Select integration stack">
              <button type="button" class="is-active" role="tab" aria-selected="true" data-wf-tab="python">01 · Python Core Runtime</button>
              <button type="button" role="tab" aria-selected="false" data-wf-tab="torch">02 · PyTorch GPU Layers</button>
              <button type="button" role="tab" aria-selected="false" data-wf-tab="cli">03 · CLI &amp; Local HTTP API</button>
              <button type="button" role="tab" aria-selected="false" data-wf-tab="sidecar">04 · OpenFOAM / CI Gate</button>
            </div>
            <div data-wf-steps class="wf-rail" aria-label="Guard workflow steps"></div>
            <div class="wf-split">
              <div class="wf-pane">
                <div class="wf-bar">
                  <span>Runnable Integration Workflow</span>
                  <button type="button" class="btn" style="padding:.2rem .55rem;font-size:.7rem" data-wf-copy aria-label="Copy Guard workflow code snippet to clipboard">Copy Snippet</button>
                </div>
                <pre><code data-wf-code>{e(sdk_code)}</code></pre>
              </div>
              <div class="wf-pane is-out">
                <div class="wf-bar">
                  <span>Verified Firewall Telemetry</span>
                  <span>float64 &middot; SHA-256</span>
                </div>
                <pre><code data-wf-out>Loading verified Guard telemetry...</code></pre>
              </div>
            </div>
          </div>
          <div class="actions" style="margin-top:1rem">
            <a class="btn btn-primary" href="contact.html?preset=guard&amp;area=Physics-Constrained%20Surrogate%20%26%20Digital%20Twin%20(3%E2%80%936%20wks)&amp;summary=Integrating%20Periastra%20Guard%20conservation%20projection%20and%20conformal%20escalation%20into%20our%20PyTorch%20%2F%20OpenFOAM%20pipeline.#inquire">Scope Custom Guard Integration</a>
            <a class="btn" href="{gh_pkg}">Inspect periastra-guard on GitHub</a>
            <a class="btn" href="pnn.html">Compare with Periastra PNN</a>
          </div>
        </section>

        <section class="lb-sec" aria-labelledby="biz-h">
          <h2 class="section-title" id="biz-h">Deployment &amp; Licensing Engagements</h2>
          <div class="lb-two-col">
            <article class="lb-track">
              <span class="lb-pane-kicker">Scientific &amp; Physics Model Evaluation</span>
              <h3>Deterministic Multiphysics Verification Suites</h3>
              <p>Reproducible continuum and quantum physics sandboxes (CFD, cryogenic heat transfer, fusion MHD, stacked-silicon thermal design) scoring automated solvers strictly on conservation closure, mesh convergence, and bifurcation stability.</p>
              <a class="text-link" href="contact.html?preset=rlvr&amp;area=Scientific%20ML%20%26%20Frontier%20Physics%20Evals&amp;summary=Scoping%20a%20deterministic%20multiphysics%20evaluation%20%26%20LawBench%20verification%20suite.#inquire">Scope an Evaluation Suite →</a>
            </article>
            <article class="lb-track">
              <span class="lb-pane-kicker">Hardware, Datacenter &amp; Energy Engineering</span>
              <h3>Conservation-Certified Surrogates &amp; Numerical Verification</h3>
              <p>Integrate Periastra Guard around existing OpenFOAM, ANSYS, or PyTorch workflows with automated fallback routing, custom C++/CUDA projection kernels, and ASME V&amp;V 20 verification receipts.</p>
              <a class="text-link" href="contact.html?preset=pnn&amp;area=Physics-Constrained%20Surrogate%20%26%20Digital%20Twin%20(3%E2%80%936%20wks)&amp;summary=Discussing%20a%20Periastra%20Guard%20pilot%20around%20our%20OpenFOAM%20%2F%20ANSYS%20%2F%20PyTorch%20workflow.#inquire">Discuss a Technical Pilot →</a>
            </article>
          </div>
        </section>
      </div>
      {latest_research_strip_html(limit=2, track_ids=("fusion_cryo_guard", "rlvr_sciml"), heading="Verified arXiv checks on Periastra Guard")}
    </div>"""
    page(
        "lawbench.html",
        body,
        title=f"Periastra Guard & LawBench | {NAME}",
        description="Periastra Guard & LawBench: double-precision conservation-law projectors, split-conformal escalation gates, and verifiable multiphysics benchmarks verified across 646 FVM runs.",
        active="lab",
        og_image="assets/og-lawbench.png",
        extra=(
            '\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v=' + v("assets/v3/quantum-cfd.css") + '">'
            '\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v=' + v("assets/v3/rlvr.css") + '">'
            '\n  <script defer src="assets/v3/periastra-flow.js?v=' + v("assets/v3/periastra-flow.js") + '"></script>'
            '\n  <script defer src="assets/v3/lawbench.js?v=' + v("assets/v3/lawbench.js") + '"></script>'
            + ld_graph(
                software=[{
                    "name": "Periastra Guard",
                    "path": "lawbench.html",
                    "version": "0.2.0",
                    "description": "Double-precision conservation-law projectors, split-conformal escalation gates, saddle-node bifurcation monitors, CLI/HTTP runtime, and SHA-256 verification receipts.",
                    "languages": ["Python", "PyTorch"],
                    "sameAs": [gh_pkg],
                    "downloadUrl": gh_pkg,
                }]
            )
        ),
    )

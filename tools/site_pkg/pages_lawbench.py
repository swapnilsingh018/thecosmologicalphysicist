from .common import *


def build_lawbench():
    audit = json.loads((ROOT / "periastra-guard/results/lawbench_empirical_audit.json").read_text("utf8"))
    cpub = json.loads((ROOT / "periastra-guard/results/cpu_benchmark_report.json").read_text("utf8"))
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

# 1. Exact float64 First-Law + Second-Law convex projector
projector = DykstraAdmissibleProjector(
    OrthogonalConservationProjector(A_flux, b_enthalpy),
    y_min=T_inlet_K,
)

# 2. Wrap any neural PDE / surrogate with distribution-free OOD escalation
firewall = PhysicsFirewall(
    model=my_neural_pde_ensemble,
    projector=projector,
    ood_gate=SplitConformalOODGate(alpha=0.05).fit(X_train, X_cal),
    fallback_solver=compiled_fvm_solver,
    regime="cold_plate_cht",
)

# 3. Run certified inference & verify tamper-evident SHA-256 Physics Certificate
res = firewall.predict(query_x, constraint_b=b_enthalpy)
assert res.certificate.verify()"""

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
            spd_s = f"+{p50_s} guard ({pct:.2f}% of {k['fvm_baseline_ms']:.0f} ms FVM)"
        else:
            spd_s = f"+{p50_s} Firewall + Signing"
        res_s = "0.0 (Exact)" if k["verified_residual"] == 0.0 else f"{k['verified_residual']:.2e}"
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
          <p class="pl-descriptor">Periastra Labs · Audited on {audit['total_real_fvm_cases']} Real C++ FVM &amp; PyTorch Cases</p>
          <h1 id="lb-h">Periastra Guard &amp; LawBench</h1>
          <p class="lede" style="max-width:62ch;margin-top:.6rem">Machine-exact conservation-law projectors, Chebyshev + Mahalanobis Split-Conformal OOD escalation, and SHA-256 Physics Certificates — running live in browser <code>Float64</code> on trained neural weights and real multiphysics FVM fields.</p>
          <div class="actions" style="margin-top:1.15rem">
            <a class="btn btn-primary" href="{gh_pkg}">GitHub Package (Apache-2.0) →</a>
            <a class="btn" href="lab.html">← Periastra Labs</a>
            <a class="btn" href="contact.html#inquire">Enterprise &amp; RLVR Licensing</a>
          </div>
        </div>
      </section>

      <div class="wrap lb-main">
        <section class="lb-arena" aria-labelledby="arena-h">
          <div class="lb-arena-head">
            <div>
              <h2 id="arena-h">Live 60 FPS Real-Data Dynamical Multiphysics Arena</h2>
              <p class="lb-sub">Executes the actual 5-member PyTorch POD weights, real <code>96×32</code> Cryo-TPMS &amp; <code>192×64</code> 10 T Fusion MHD FVM fields, and real <code>20×20</code> 32-Hi HBM runaway data live in <code>Float64</code>.</p>
            </div>
            <span class="lb-badge" data-lb-out="status-badge" data-state="escalate">ESCALATE_TO_SOLVER</span>
          </div>

          <div class="lb-tabs" role="tablist" aria-label="Select LawBench physics regime">
            <button type="button" class="lb-tab" role="tab" aria-selected="true" data-lb-regime="thermal">Thermal Runaway (5-Net PyTorch)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="cryo">18 K Cryo-TPMS (Real 96×32)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="mhd">10 T Fusion MHD (Real 192×64)</button>
            <button type="button" class="lb-tab" role="tab" aria-selected="false" data-lb-regime="wall">32-Hi HBM Wall (Real 20×20)</button>
          </div>

          <div class="lb-slider-row">
            <label for="lb-stress-input">OOD Extrapolation Stress: <strong data-lb-stress-out>+22% OOD Extrapolation</strong></label>
            <input id="lb-stress-input" type="range" data-lb-stress min="0" max="0.35" step="0.01" value="0.22">
            <button type="button" class="lb-auto-btn" data-lb-auto aria-pressed="false">Auto-Sweep</button>
          </div>

          <div class="lb-split">
            <div class="lb-pane lb-pane-raw">
              <div class="lb-pane-top">
                <span class="lb-pane-kicker">Unconstrained Neural PDE / Baseline U-Net</span>
                <strong data-lb-out="raw-metric">—</strong>
              </div>
              <canvas data-lb-canvas="raw" width="540" height="280" role="img" aria-label="Live 2D dynamical simulation of unconstrained neural PDE violating physical conservation"></canvas>
              <p class="lb-pane-foot" data-lb-out="raw-summary">—</p>
            </div>

            <div class="lb-pane lb-pane-guard">
              <div class="lb-pane-top">
                <span class="lb-pane-kicker">Periastra Guard (Float64 Projection + OOD Gate)</span>
                <strong data-lb-out="guard-metric">—</strong>
              </div>
              <canvas data-lb-canvas="guard" width="540" height="280" role="img" aria-label="Live 2D dynamical simulation of Periastra Guard enforcing exact conservation and OOD escalation"></canvas>
              <p class="lb-pane-foot" data-lb-out="guard-summary">—</p>
            </div>
          </div>

          <dl class="lb-telemetry">
            <div><dt>Mahalanobis d_M / q₉₀</dt><dd data-lb-out="dm">—</dd></div>
            <div><dt>Epistemic σ_ens / q₉₀</dt><dd data-lb-out="sig">—</dd></div>
            <div><dt>Pre-Projection Shift r_pre</dt><dd data-lb-out="rpre">—</dd></div>
            <div><dt>Regime Closure / Ha / χ</dt><dd data-lb-out="div-metric">—</dd></div>
            <div><dt>Saddle-Node Wall Margin</dt><dd data-lb-out="wall">—</dd></div>
          </dl>

          <details class="lb-cert-box">
            <summary>Live Cryptographic SHA-256 Physics Certificate (JSON) &amp; Tamper Verifier</summary>
            <div class="lb-cert-bar">
              <span class="lb-badge" data-lb-cert-verify-badge data-state="certified">SHA-256 VERIFIED ✓</span>
            </div>
            <pre class="lb-code" data-lb-cert>Computing SHA-256 digest…</pre>
            <div class="actions" style="margin-top:.85rem">
              <button type="button" class="btn btn-primary" data-lb-copy-cert>Copy JSON Certificate</button>
              <button type="button" class="btn" data-lb-dl-cert>Download .json</button>
              <button type="button" class="btn" data-lb-tamper-cert data-tampered="0">Simulate 1-Bit Tamper Attack</button>
            </div>
          </details>
        </section>

        <section class="lb-sec" id="cpu-bench" aria-labelledby="cpu-h">
          <div class="lb-arena-head" style="border-bottom:0;padding-bottom:0">
            <div>
              <h2 class="section-title" id="cpu-h">True CPU Benchmark Suite (Run Live on Your Processor)</h2>
              <p class="lb-sub" style="margin-top:.4rem">Executes 6 real warm-up + multi-iteration <code>Float64Array</code> kernels directly on your own CPU using high-resolution <code>performance.now()</code> hardware timers — measuring real P50 / P95 / P99 latency, <code>Mcells/s</code> throughput, and exact conservation closure.</p>
              <p class="lb-hw-line">Detected Client CPU: <strong data-lb-cpu-out="hw">Detecting hardware…</strong></p>
            </div>
            <div class="actions" style="margin-top:0">
              <button type="button" class="btn btn-primary" data-lb-cpu-run>Run Live CPU Benchmark →</button>
              <button type="button" class="btn" data-lb-cpu-export disabled>Export Signed JSON</button>
            </div>
          </div>

          <div class="lb-cpu-panel">
            <canvas data-lb-cpu-canvas width="960" height="230" role="img" aria-label="Live log-scale CPU latency oscilloscope plotting P50 bars and P99 whiskers across six Float64 physics kernels"></canvas>
            <dl class="lb-sweep-kpis">
              <div><dt>Timed Executions</dt><dd data-lb-cpu-out="iters">—</dd></div>
              <div><dt>Peak Curl Throughput</dt><dd data-lb-cpu-out="mcells">—</dd></div>
              <div><dt>Guard + SHA-256 Overhead</dt><dd data-lb-cpu-out="overhead">—</dd></div>
              <div><dt>5-Net Surrogate vs FVM</dt><dd data-lb-cpu-out="speedup">—</dd></div>
            </dl>
          </div>

          <div class="bench-wrap" style="margin-top:1.15rem">
            <table class="bench-table">
              <thead>
                <tr>
                  <th>Live Float64 Kernel (Your CPU)</th>
                  <th>Runs</th>
                  <th>P50 Latency</th>
                  <th>P95 / P99 Tail</th>
                  <th>Throughput</th>
                  <th>Role / Cost vs FVM</th>
                  <th>Verified Residual</th>
                </tr>
              </thead>
              <tbody data-lb-cpu-tbody>
                <tr><td colspan="7" style="color:var(--ink-3);text-align:center;padding:1.25rem">Click <strong>Run Live CPU Benchmark →</strong> above to benchmark all 6 real Float64 physics kernels directly on your CPU.</td></tr>
              </tbody>
            </table>
          </div>

          <details class="lb-cert-box" style="margin-top:1.25rem">
            <summary>Reference Native Host CPU Report · {e(hw['cpu_brand'])} ({hw['logical_cores']} Threads · Pure CPython {e(hw['runtime'].split()[1])} Stdlib · SHA-256: {cpub['bench_sha256'][:12]}…)</summary>
            <p class="lb-sub" style="margin-top:.75rem">Reproduce natively on any CPU via <code>PYTHONPATH=periastra-guard python3 -m periastra_guard.cpu_bench</code> (single-threaded pure Python <code>float64</code> stdlib with zero C/NumPy acceleration; <code>tracemalloc</code> peak heap tracked).</p>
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
              <h2 class="section-title" id="sweep-h">Live Real-Dataset Stress Replay (84 Unseen FVM &amp; Neural Cases)</h2>
              <p class="lb-sub" style="margin-top:.4rem">Stream real unseen ID &amp; OOD operating points from Thermal CHT, 18 K Cryo-TPMS, and 10 T Fusion MHD through the Split-Conformal OOD cutoff (<code>q̂ = 1.00</code>). Audit SHA-256: <code>{audit['audit_sha256'][:16]}…</code></p>
            </div>
            <div class="actions" style="margin-top:0">
              <button type="button" class="btn btn-primary" data-lb-run-sweep>Run Live 84-Case Stress Sweep →</button>
            </div>
          </div>

          <div class="lb-sweep-grid">
            <div class="lb-sweep-vis">
              <canvas data-lb-sweep-canvas width="640" height="220" role="img" aria-label="Live conformal nonconformity score bars across 84 real unseen multiphysics ID and OOD cases"></canvas>
              <dl class="lb-sweep-kpis">
                <div><dt>Streamed Cases</dt><dd data-lb-sweep-out="count">84 / 84</dd></div>
                <div><dt>Overall ID Pass</dt><dd data-lb-sweep-out="id-pass">97.6% (41/42)</dd></div>
                <div><dt>OOD Escalated</dt><dd data-lb-sweep-out="ood-rec">85.7% (36/42)</dd></div>
                <div><dt>Max Guarded Leak</dt><dd data-lb-sweep-out="guard-err">&lt; 10⁻¹³ (Exact)</dd></div>
              </dl>
            </div>
            <ul class="lb-sweep-log" data-lb-sweep-log aria-live="polite">
              <li data-state="certified"><span>Thermal CHT</span><span>ID</span><span>30/30 real 5-net PyTorch passes</span><strong>100% PASS · 1.26×10⁻¹³%</strong></li>
              <li data-state="escalate"><span>Thermal CHT</span><span>OOD</span><span>29/30 real OOD runaway cases</span><strong>96.7% CAUGHT</strong></li>
              <li data-state="certified"><span>Cryo-TPMS 18K</span><span>OOD</span><span>Real 96×32 U-Net field projected</span><strong>RMSE 22.4K → 16.0K</strong></li>
              <li data-state="escalate"><span>10T Fusion MHD</span><span>OOD</span><span>14/14 real C++ FVM OOD cases</span><strong>100% CAUGHT · 2.7×10⁻¹⁷</strong></li>
              <li data-state="escalate"><span>32-Hi HBM Wall</span><span>SWEEP</span><span>Probed at 8–20 Hi tiers only</span><strong>WALL FORECAST 21.2-Hi</strong></li>
            </ul>
          </div>
        </section>

        <section class="lb-sec" aria-labelledby="bench-h">
          <div class="section-head">
            <h2 class="section-title" id="bench-h">Verified 646-Case Empirical Audit Ledger (Reproducible Locally)</h2>
            <a class="text-link" href="{gh_pkg}">Run <code>python3 -m periastra_guard.real_audit</code> →</a>
          </div>
          <div class="bench-wrap" style="margin-top:1.25rem">
            <table class="bench-table">
              <thead>
                <tr>
                  <th>Real FVM Corpus</th>
                  <th>Unconstrained Neural Baseline</th>
                  <th>Periastra Guard (Live Audited)</th>
                  <th>Empirical Proof &amp; Speedup</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Cold-Plate CHT ({tt['n_fvm_test_cases']} FVM + {tt['n_live_neural_evals']} Live PyTorch)</strong></td>
                  <td>{bid['blackbox_energy_leak_pct']:.2f}% ID / {bood['blackbox_energy_leak_pct']:.2f}% OOD leak · {bood['blackbox_tj_rmse']:.2f} °C OOD RMSE</td>
                  <td><strong>{tt['max_guarded_leak_pct']:.2e}% max leak · {tt['live_id_pass_rate']*100:.0f}% ID / {tt['live_ood_escalation_recall']*100:.1f}% OOD recall</strong></td>
                  <td>Dykstra + Chebyshev-Conformal · {tt['repo_benchmarks']['surrogate_ms']:.3f} ms ({tt['repo_benchmarks']['speedup_vs_cht96']}× vs C++17)</td>
                </tr>
                <tr>
                  <td><strong>18–100 K Cryo-TPMS ({cryo['n_fvm_runs']} C++ FVM + 96×32)</strong></td>
                  <td>{cryo['repo_unet_ood_enth_err_pct']:.2f}% OOD U-Net leak · {cryo_ood['unet_outlet_rmse_before_k']:.2f} K outlet RMSE</td>
                  <td><strong>{cryo_ood['unet_guarded_enthalpy_rel_err']:.2e} rel. err · RMSE cut to {cryo_ood['unet_outlet_rmse_after_k']:.2f} K (−28.5%)</strong></td>
                  <td>Dykstra Debye h(T) projection · {cryo['conformal_id_pass_rate']*100:.1f}% ID pass · {cryo['speedup_vs_fvm']:.0f}× PC-UFNO</td>
                </tr>
                <tr>
                  <td><strong>10 T Fusion MHD ({mhd['n_fvm_runs']} C++ FVM + 192×64)</strong></td>
                  <td>U-Net div_u = {mhd['repo_unet_ood_div_u_nd']:.2f} · div_j = {mhd['repo_unet_ood_div_j_nd']:.2f} (OOD)</td>
                  <td><strong>{mhd['live_mac_curl_dimless_div_max']:.2e} MAC curl · {mhd['n_id_test']}/{mhd['n_id_test']} ID &amp; {mhd['n_ood_test']}/{mhd['n_ood_test']} OOD flagged</strong></td>
                  <td>Exact discrete de Rham curl · {mhd['repo_ood_auroc']:.3f} AUROC · {mhd['speedup_vs_fvm']:.0f}× GFNO</td>
                </tr>
                <tr>
                  <td><strong>32-Hi HBM Wall ({hbm['n_fvm_runs']} FVM + 8→32-Hi Sweep)</strong></td>
                  <td>{hbm['baseline_cnn_id_enth_err_pct']:.1f}% CNN leak · {hbm['baseline_cnn_ood_peak_mae_k']:.1f} K OOD MAE · {hbm['uniform_32hi_t_mem_c']:.1f} °C runaway</td>
                  <td><strong>{hbm['dc_no_ood_enth_err_pct']:.2e}% leak · Wall forecast at {hbm['wall_forecast_tiers_from_20hi']:.2f}-Hi (warned at 20-Hi)</strong></td>
                  <td>DiffCool-3D {hbm['coupled_32hi_t_mem_c']:.1f} °C · {hbm['ood_auroc']:.3f} AUROC · 16/16 OOD flagged</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="lb-sec" aria-labelledby="sdk-h">
          <div class="section-head">
            <h2 class="section-title" id="sdk-h">Drop-In Open-Source Python Runtime (<code>periastra-guard</code>)</h2>
            <a class="text-link" href="{gh_pkg}">Browse Source &amp; 20/20 Passing Tests →</a>
          </div>
          <p class="lb-sub">Zero mandatory external dependencies (pure <code>float64</code> core, air-gapped on-prem ready, zero telemetry). Verify all theorems, the 646-case real audit, native CPU benchmark, and 8 adversarial enterprise failure-mode tests locally via <code>python3 -m unittest discover -s periastra-guard/tests -v</code>.</p>
          <ul class="lb-stress-grid" aria-label="Enterprise adversarial stress-test checks">
            <li><strong>NaN / Inf Fail-Closed</strong><span>IEEE-754 bypass blocked; auto-escalates to fallback solver</span></li>
            <li><strong>−50 K Cryo Underflow</strong><span>Clamped &ge; 4 K with &lt; 10⁻¹³ Debye enthalpy closure</span></li>
            <li><strong>Infeasible Bounds Guard</strong><span>Contradictory y_min &gt; y_max rejected explicitly</span></li>
            <li><strong>1000:1 Anisotropic MAC</strong><span>Thin boundary-layer meshes hold &lt; 10⁻¹⁴ div</span></li>
            <li><strong>In-Box Hallucination</strong><span>Caught at d_M = 0 via r_pre physics residual channel</span></li>
            <li><strong>Correlated OOD Drift</strong><span>Caught inside marginal box via Mahalanobis metric</span></li>
            <li><strong>1-Bit Receipt Forgery</strong><span>Every JSON field tamper rejected by SHA-256 verify</span></li>
            <li><strong>1,000-Query Burst</strong><span>Mixed ID/OOD sweep closes to &lt; 10⁻⁹ with 0 leaks</span></li>
          </ul>
          <pre class="lb-code" data-lb-sdk>{e(sdk_code)}</pre>
          <div class="actions" style="margin-top:1rem">
            <button type="button" class="btn btn-primary" data-lb-copy-sdk>Copy 3-Line SDK</button>
            <a class="btn" href="{gh_pkg}">View on GitHub →</a>
          </div>
        </section>

        <section class="lb-sec" aria-labelledby="biz-h">
          <h2 class="section-title" id="biz-h">Commercial &amp; Research Deployment Tracks</h2>
          <div class="lb-two-col">
            <article class="lb-track">
              <span class="lb-pane-kicker">For Frontier AI &amp; Robotics Labs</span>
              <h3>Verifiable Multiphysics RLVR Environments</h3>
              <p>Deterministic, uncheatable physics sandboxes (CFD, cryogenics, fusion MHD, stacked silicon thermal) scoring autonomous AI agents strictly on conservation closure, GCI convergence, and bifurcation stability.</p>
              <a class="text-link" href="contact.html#inquire">Scope an RLVR Evaluation Suite →</a>
            </article>
            <article class="lb-track">
              <span class="lb-pane-kicker">For Hardware, Datacenter &amp; Energy R&amp;D</span>
              <h3>Conservation-Certified Digital Twins &amp; Audits</h3>
              <p>Wrap Periastra Guard around existing OpenFOAM, ANSYS, or PyTorch surrogates with automated solver escalation, CUDA-ready projection layers, and ASME V&amp;V 20 audit receipts.</p>
              <a class="text-link" href="contact.html#inquire">Book a 3–6 Week Pilot Sprint →</a>
            </article>
          </div>
        </section>
      </div>
    </div>"""
    page(
        "lawbench.html",
        body,
        title=f"Periastra Guard & LawBench | {NAME}",
        description="Periastra Guard & LawBench: open-source conservation-law runtime firewall audited on 646 real C++ FVM and PyTorch cases with live 60 FPS dynamical multiphysics benchmarks.",
        active="lab",
        og_image="assets/og-lawbench.png",
        extra='\n  <script defer src="assets/v3/lawbench.js?v=' + v("assets/v3/lawbench.js") + '"></script>',
    )

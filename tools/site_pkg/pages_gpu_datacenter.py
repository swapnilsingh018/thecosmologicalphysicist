from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar


def build_gpu_datacenter_physics():
    dc_dir = ROOT / "gpu-datacenter/data"
    ver = json.loads((dc_dir / "verification.json").read_text("utf8"))
    par = json.loads((dc_dir / "codesign_pareto.json").read_text("utf8"))
    sto = json.loads((dc_dir / "storage_scaling.json").read_text("utf8"))
    sci = json.loads((dc_dir / "sciml_benchmark.json").read_text("utf8"))

    u0, fl, co = par["uniform"], par["flow_only"], par["coupled_codesign"]
    adj = ver["adjoint_check"]
    gci_m, gci_p = ver["roache_gci"]["t_max_mem_c"], ver["roache_gci"]["p_pump_w"]
    cnn, dcno = sci["baseline_cnn"], sci["dc_no"]
    og = sci["ood_trust_gate"]

    scaling_rows = "".join(
        f"<tr class='{'qc-row-winner' if r['coupled_jedec_ok'] and not r['uniform_jedec_ok'] else ''}'>"
        f"<td><strong>{r['n_tiers']}-Hi Stack</strong></td>"
        f"<td class='num'>{r['raw_capacity_gb']:.0f} GB</td>"
        f"<td class='num'>{r['uniform_t_mem_c']:.1f} °C {'(Pass)' if r['uniform_jedec_ok'] else '(Fail)'}</td>"
        f"<td class='num'><strong>{r['coupled_t_mem_c']:.1f} °C {'(Pass)' if r['coupled_jedec_ok'] else '(Fail)'}</strong></td>"
        f"<td class='num'>{r['uniform_leak_ref_w']:.1f} W</td>"
        f"<td class='num'><strong>{r['coupled_leak_ref_w']:.1f} W</strong></td>"
        f"<td class='num'>{r['uniform_retention_min_x']:.3f}×</td>"
        f"<td class='num'><strong>{r['coupled_retention_min_x']:.2f}×</strong></td></tr>"
        for r in sto["sweep"]
    )

    grid_rows = "".join(
        f"<tr class='{'hi' if g['n'] == 64 else ''}'>"
        f"<td>{g['n']} × {g['n']} (3-Tier)</td>"
        f"<td class='num'>{g['dofs_3tier']:,}</td>"
        f"<td class='num'>{g['t_max_mem_c']:.2f} °C</td>"
        f"<td class='num'>{g['t_max_logic_c']:.2f} °C</td>"
        f"<td class='num'>{g['t_out_c']:.2f} °C</td>"
        f"<td class='num'>{g['p_pump_w']:.5f} W</td>"
        f"<td class='num'>{g['div_u_rms']:.2e}</td>"
        f"<td class='num'>{g['energy_err']:.2e}</td></tr>"
        for g in ver["roache_grids"]
    )

    probes_rows = "".join(
        f"<tr><td>Cell ({p['cell'][0]}, {p['cell'][1]})</td>"
        f"<td class='num'>{p['ad_eps']:.4f}</td><td class='num'>{p['fd_eps']:.4f}</td>"
        f"<td class='num'><strong>{p['rel_err_eps']:.2e}</strong></td>"
        f"<td class='num'>{p['ad_phi']:.4f}</td><td class='num'>{p['fd_phi']:.4f}</td>"
        f"<td class='num'><strong>{p['rel_err_phi']:.2e}</strong></td></tr>"
        for p in adj["probes"]
    )

    anchors = (
        '<li><a href="#thesis">Physics</a></li>'
        '<li><a href="#codesign">Co-Design</a></li>'
        '<li><a href="#storage">32-Hi Scaling</a></li>'
        '<li><a href="#verification">Adjoint &amp; GCI</a></li>'
        '<li><a href="#sciml">DC-NO Surrogate</a></li>'
        '<li><a href="#code">Public Code</a></li>'
    )

    gh_base = "https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/gpu-datacenter"

    body = f"""
    <header class="qc-hero">
      <div class="wrap qc-hero-grid">
        <div>
          <p class="qc-kicker">Track IV · Differentiable 3D Electro-Thermal-Fluidic &amp; Storage Co-Design</p>
          <h1>DiffCool-3D: Differentiable Datacenter Cooling &amp; High-Density Storage</h1>
          <p class="lede">GPU-portable vectorized PyTorch Finite-Volume solver coupling variable-permeability porous cold plates, exponential CMOS static leakage, JEDEC DRAM thermal refresh overhead, and Arrhenius charge-trap retention across stacked logic + 3D HBM/NAND tiers—solving O(1)-memory Implicit Adjoints to <code>{adj['max_rel_err_eps']:.2e}</code> finite-difference agreement and unlocking <strong>{sto['max_uniform_tiers']}-Hi → {sto['max_coupled_tiers']}-Hi (+{sto['capacity_gain_pct']:.0f}% capacity)</strong> below the 85 °C ceiling.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#codesign">Inspect Co-Design Proof</a>
            <a class="btn" href="#storage">32-Hi Storage Scaling</a>
            <a class="btn" href="{gh_base}/diff_dc_solver.py">Source Code</a>
          </div>
        </div>
        <aside class="qc-hero-card" aria-label="Verified computational results">
          <dl>
            <div><dt>20-Hi Runaway Arrest (2.15 kW)</dt><dd>{u0['t_max_mem_c']:.1f} °C → {co['t_max_mem_c']:.1f} °C</dd></div>
            <div><dt>Leak + Refresh Saved / Socket</dt><dd>{u0['p_leak_refresh_w'] - co['p_leak_refresh_w']:.1f} W (-{(1 - co['p_leak_refresh_w']/u0['p_leak_refresh_w'])*100:.0f}%)</dd></div>
            <div><dt>Stackable Tiers (≤ 85 °C Loop)</dt><dd>{sto['max_uniform_tiers']}-Hi → {sto['max_coupled_tiers']}-Hi (+{sto['capacity_gain_pct']:.0f}%)</dd></div>
            <div><dt>Implicit Adjoint Gradient Err</dt><dd>{adj['max_rel_err_eps']:.2e} vs FD</dd></div>
          </dl>
        </aside>
      </div>
    </header>
    {_quantum_portal_bar("datacenter", anchors)}

    <section class="qc-sec" id="thesis" aria-labelledby="h-dcthesis">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcthesis"><span class="num">I.</span> Why Next-Gen AI Memory &amp; Storage Hit a Coupled Electro-Thermal Wall</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">First Principles · Electro-Thermal-Storage</span>
            <span class="qc-badge">ASHRAE W30 (30 °C) · 18.5 kPa Fixed Loop</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Stacking denser 3D HBM4/5 DRAM and monolithic 3D-NAND / compute-in-memory tiers vertically on a single 40×40 mm socket triggers a self-reinforcing nonlinear loop: vertical TSV oxide resistance traps heat inside the upper memory stack, doubling DRAM refresh rate every +10 °C above nominal reference and driving CMOS static leakage exponentially until the module enters catastrophic thermal runaway.</p>
        <div class="qc-method-grid" style="grid-template-columns:repeat(auto-fit,minmax(270px,1fr))">
          <article class="qc-method-card">
            <span class="qc-method-step">01 · Variable-Permeability Cold Plate</span>
            <h3>Darcy Flow &amp; Harmonic Flux Continuity</h3>
            <p>Solves incompressible 2D porous flow <code>-∇·(K(ε)/μ ∇p) = 0</code> with Carman–Kozeny permeability <code>K(ε) ∝ d_p² ε³/(1-ε)²</code> and conservative face fluxes (<code>div(u) ≈ 0</code>), feeding a 2D conjugate coolant advection-conduction layer.</p>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">02 · Nonlinear Leakage &amp; JEDEC Refresh</span>
            <h3>3-Tier Thermal-Electrical Fixed Point</h3>
            <p>Couples cold-plate exchange to CMOS base logic (<code>exp(α ΔT)</code> static leakage) and vertically stacked memory tiers through spatial copper TSV conductance <code>g_tsv(φ_TSV)</code> with JEDEC <code>tREFI</code> refresh doubling every 10 K.</p>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">03 · Arrhenius Retention &amp; IFT Adjoints</span>
            <h3>Storage Density Without Chiller Waste</h3>
            <p>Maximizes 3D tier feasibility &amp; charge-trap retention lifetime <code>τ_ret ∝ exp(E_a / k_B T)</code> (<code>E_a = 1.05 eV</code>) using Implicit Function Theorem (IFT) O(1)-memory CG + matrix-free BiCGSTAB adjoints across <code>(ε(x,y), φ_TSV(x,y))</code>.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="codesign" aria-labelledby="h-dccodesign">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dccodesign"><span class="num">II.</span> 3-Way Coupled Differentiable Topology &amp; TSV Co-Design (20-Hi · 2.15 kW)</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Implicit Adjoint Optimization</span>
            <span class="qc-badge">T_mem {u0['t_max_mem_c']:.1f} °C → {co['t_max_mem_c']:.1f} °C · -{u0['p_leak_refresh_w'] - co['p_leak_refresh_w']:.0f} W</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Under a realistic warm-water facility loop (<code>30.0 °C</code> inlet, <code>18.5 kPa</code> manifold head) driving a <code>2.15 kW</code> 20-Hi logic + 3D-memory module, uniform cold plates starve core cooling flow and enter exponential thermal runaway at <strong>{u0['t_max_mem_c']:.1f} °C</strong> (wasting {u0['p_leak_refresh_w']:.1f} W on parasitic leakage and DRAM refresh). Backpropagating through the coupled PDE carves spatial flow arteries alongside dense hotspot micro-lattices and vertical copper TSV bridges—arresting runaway cleanly below 72 °C.</p>
        <figure class="bench-fig" style="margin-top:1.75rem">
          <img src="assets/figures/dc-codesign-pareto.png?v={v('assets/figures/dc-codesign-pareto.png')}" width="2288" height="902" loading="lazy" alt="Implicit adjoint optimization trajectory lowering peak 3D memory temperature from 156.2 C to 71.8 C alongside 2D spatial temperature and graded porosity contours">
          <figcaption>Measured trajectory from <code>gpu-datacenter/data/codesign_pareto.json</code>: exact IFT adjoints cut memory tier temperature by {u0['t_max_mem_c'] - co['t_max_mem_c']:.1f} K and slash leakage + refresh power from {u0['p_leak_refresh_w']:.1f} W to {co['p_leak_refresh_w']:.1f} W (-83.9%).</figcaption>
        </figure>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Design Architecture</th><th class="num">Peak T<sub>mem</sub></th><th class="num">Peak T<sub>logic</sub></th><th class="num">Coolant T<sub>out</sub></th><th class="num">Flow (L/min)</th><th class="num">Pump Power</th><th class="num">Leak + Refresh</th><th class="num">Min Retention</th></tr></thead>
            <tbody>
              <tr><td>Uniform Porosity &amp; TSV (Baseline)</td><td class="num">{u0['t_max_mem_c']:.2f} °C</td><td class="num">{u0['t_max_logic_c']:.2f} °C</td><td class="num">{u0['t_out_c']:.2f} °C</td><td class="num">{u0['m_dot_lpm']:.3f}</td><td class="num">{u0['p_pump_w']:.3f} W</td><td class="num">{u0['p_leak_refresh_w']:.1f} W</td><td class="num">{u0['retention_min_x']:.4f}×</td></tr>
              <tr><td>Flow-Only Adjoint (ε Optimized)</td><td class="num">{fl['t_max_mem_c']:.2f} °C</td><td class="num">{fl['t_max_logic_c']:.2f} °C</td><td class="num">{fl['t_out_c']:.2f} °C</td><td class="num">{fl['m_dot_lpm']:.3f}</td><td class="num">{fl['p_pump_w']:.3f} W</td><td class="num">{fl['p_leak_refresh_w']:.1f} W</td><td class="num">{fl['retention_min_x']:.2f}×</td></tr>
              <tr class="qc-row-winner"><td><strong>DiffCool-3D Coupled (ε + φ<sub>TSV</sub>)</strong></td><td class="num"><strong>{co['t_max_mem_c']:.2f} °C</strong></td><td class="num"><strong>{co['t_max_logic_c']:.2f} °C</strong></td><td class="num">{co['t_out_c']:.2f} °C</td><td class="num">{co['m_dot_lpm']:.3f}</td><td class="num">{co['p_pump_w']:.3f} W</td><td class="num"><strong>{co['p_leak_refresh_w']:.1f} W</strong></td><td class="num"><strong>{co['retention_min_x']:.2f}×</strong></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="storage" aria-labelledby="h-dcstorage">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcstorage"><span class="num">III.</span> Breaking the Vertical Storage Ceiling: 8-Hi → 32-Hi Stacking Scaling</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Storage Density × Physics</span>
            <span class="qc-badge">+{sto['capacity_gain_pct']:.0f}% Capacity Under 85 °C JEDEC Limit</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">At a fixed 18.5 kPa warm-water facility loop (requiring no chillers), stacking additional vertical DRAM/3D-NAND layers causes uniform cooling to blow past the 85 °C reliability wall across every tested configuration ≥ 12-Hi. The differentiable co-designed topology holds peak die temperature between 71.8 °C and 77.9 °C all the way to <strong>32-Hi (1,024 GB per module)</strong>—expanding usable vertical storage density 4× while maintaining ≥ 1.98× nominal 85 °C charge-trap retention.</p>
        <figure class="bench-fig" style="margin-top:1.75rem">
          <img src="assets/figures/dc-storage-scaling.png?v={v('assets/figures/dc-storage-scaling.png')}" width="2288" height="902" loading="lazy" alt="Peak memory tier temperature and Arrhenius retention multiplier across 8-Hi to 32-Hi vertical stacking">
          <figcaption>Measured scaling sweep from <code>gpu-datacenter/data/storage_scaling.json</code>: DiffCool-3D clears 32-Hi at 77.9 °C (1.98× retention margin) while uniform baselines reach 222.4 °C thermal runaway at identical manifold ΔP.</figcaption>
        </figure>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Vertical Stack</th><th class="num">Brick Capacity</th><th class="num">Uniform T<sub>mem</sub></th><th class="num">DiffCool-3D T<sub>mem</sub></th><th class="num">Uniform Leak+Ref</th><th class="num">DiffCool Leak+Ref</th><th class="num">Uniform τ<sub>ret</sub></th><th class="num">DiffCool τ<sub>ret</sub></th></tr></thead>
            <tbody>{scaling_rows}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="verification" aria-labelledby="h-dcverif">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcverif"><span class="num">IV.</span> Rigorous Verification: Analytical Darcy Check, Exact Adjoints &amp; 3-Grid Roache GCI</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">V&amp;V · Sub-0.5% GCI</span>
            <span class="qc-badge">T_mem GCI = {gci_m['gci_fine_pct']:.2f}% · Pump GCI = {gci_p['gci_fine_pct']:.2f}%</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Every differential operator is audited against analytical and finite-difference references prior to design optimization: uniform Darcy pressure recovers exact <code>0.00</code> relative error (energy conservation residual <code>{ver['analytical_energy_rel_err']:.2e}</code>), 3-grid Richardson extrapolation confirms monotonic convergence with <strong>{gci_m['gci_fine_pct']:.2f}% fine GCI</strong>, and O(1)-memory Implicit Function Theorem (IFT) adjoints match central finite differences to <strong>{adj['max_rel_err_eps']:.2e}</strong> across porosity and <strong>{adj['max_rel_err_phi']:.2e}</strong> across 3D TSV density—computed in <strong>{adj['single_backward_ms']:.1f} ms</strong> vs an estimated <strong>{adj['full_fd_estimated_s']:.1f} s</strong> for naive finite differencing.</p>
        <div class="qc-dual-tables">
          <div class="qc-table-wrap">
            <table class="qc-table">
              <thead><tr><th>Grid Resolution</th><th class="num">3-Tier DOFs</th><th class="num">Peak T<sub>mem</sub></th><th class="num">Peak T<sub>logic</sub></th><th class="num">Coolant T<sub>out</sub></th><th class="num">Pump W</th><th class="num">div(u) RMS</th><th class="num">Energy Err</th></tr></thead>
              <tbody>
                {grid_rows}
                <tr class="qc-row-winner"><td><strong>Richardson Limit</strong></td><td class="num">∞ (p={gci_m['p_obs']:.2f})</td><td class="num"><strong>{gci_m['f_extrap']:.2f} °C (±{gci_m['gci_fine_pct']:.2f}%)</strong></td><td class="num">—</td><td class="num">{ver['roache_gci']['t_out_c']['f_extrap']:.2f} °C (±{ver['roache_gci']['t_out_c']['gci_fine_pct']:.2f}%)</td><td class="num"><strong>{gci_p['f_extrap']:.5f} W (±{gci_p['gci_fine_pct']:.2f}%)</strong></td><td class="num">—</td><td class="num">—</td></tr>
              </tbody>
            </table>
          </div>
          <div class="qc-table-wrap">
            <table class="qc-table">
              <thead><tr><th>Random Probe</th><th class="num">∂J/∂ε (AD)</th><th class="num">∂J/∂ε (FD)</th><th class="num">Rel Err (ε)</th><th class="num">∂J/∂φ (AD)</th><th class="num">∂J/∂φ (FD)</th><th class="num">Rel Err (φ)</th></tr></thead>
              <tbody>{probes_rows}</tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="sciml" aria-labelledby="h-dcsciml">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcsciml"><span class="num">V.</span> Real-Time Physics-Constrained Spectral Operator (DC-NO) &amp; Mahalanobis Gate</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">SciML Surrogate</span>
            <span class="qc-badge">1.50 K ID T_mem MAE · {og['auroc']:.3f} AUROC Gate</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Trained on 60 coupled 32×32 FVM fields (tested across 16 unseen ID and 16 high-power starved-pump OOD regimes), our <code>PhysicsConstrainedDCNO</code> enforces global First-Law exit enthalpy balance to <strong>{dcno['id']['enthalpy_rel_err_pct']:.2e}%</strong> (over 10⁶× tighter than an unconstrained baseline CNN violating energy balance by {cnn['id']['enthalpy_rel_err_pct']:.1f}%) while accelerating inference {sci['speedup_vs_fvm']:.0f}× on single-node CPU tensors—with a fail-closed 5D Mahalanobis Trust Gate flagging 100.0% of severe thermal-runaway OOD inputs.</p>
        <figure class="bench-fig" style="margin-top:1.75rem">
          <img src="assets/figures/dc-sciml-verification.png?v={v('assets/figures/dc-sciml-verification.png')}" width="2288" height="902" loading="lazy" alt="Three-grid Roache mesh convergence and log-scale first-law enthalpy conservation error comparing PhysicsConstrainedDCNO vs Black-Box CNN">
          <figcaption>Measured audit from <code>gpu-datacenter/data/verification.json</code> &amp; <code>sciml_benchmark.json</code>: sub-0.5% continuum discretization error alongside hard exit-enthalpy invariance (<code>5.4e-6%</code> ID, <code>7.4e-6%</code> OOD).</figcaption>
        </figure>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Model &amp; Split</th><th class="num">Params</th><th class="num">T<sub>logic</sub> MAE</th><th class="num">T<sub>mem</sub> MAE</th><th class="num">Peak T<sub>mem</sub> MAE</th><th class="num">Exit Enthalpy Leak</th><th class="num">Latency</th></tr></thead>
            <tbody>
              <tr><td>Baseline Black-Box CNN (ID · 16)</td><td class="num">{cnn['params']:,}</td><td class="num">{cnn['id']['t_logic_mae_k']:.2f} K</td><td class="num">{cnn['id']['t_mem_mae_k']:.2f} K</td><td class="num">{cnn['id']['peak_mem_mae_k']:.2f} K</td><td class="num">{cnn['id']['enthalpy_rel_err_pct']:.2f}%</td><td class="num">{cnn['id']['infer_ms']:.2f} ms</td></tr>
              <tr class="qc-row-winner"><td><strong>Physics-Constrained DC-NO (ID · 16)</strong></td><td class="num">{dcno['params']:,}</td><td class="num"><strong>{dcno['id']['t_logic_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['id']['t_mem_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['id']['peak_mem_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['id']['enthalpy_rel_err_pct']:.2e}%</strong></td><td class="num"><strong>{dcno['id']['infer_ms']:.2f} ms ({sci['speedup_vs_fvm']:.0f}×)</strong></td></tr>
              <tr><td>Baseline Black-Box CNN (Severe OOD · 16)</td><td class="num">{cnn['params']:,}</td><td class="num">{cnn['ood']['t_logic_mae_k']:.2f} K</td><td class="num">{cnn['ood']['t_mem_mae_k']:.2f} K</td><td class="num">{cnn['ood']['peak_mem_mae_k']:.2f} K</td><td class="num">{cnn['ood']['enthalpy_rel_err_pct']:.2f}%</td><td class="num">{cnn['ood']['infer_ms']:.2f} ms</td></tr>
              <tr class="hi"><td><strong>Physics-Constrained DC-NO (Severe OOD · 16)</strong></td><td class="num">{dcno['params']:,}</td><td class="num"><strong>{dcno['ood']['t_logic_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['ood']['t_mem_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['ood']['peak_mem_mae_k']:.2f} K</strong></td><td class="num"><strong>{dcno['ood']['enthalpy_rel_err_pct']:.2e}%</strong></td><td class="num"><strong>{dcno['ood']['infer_ms']:.2f} ms (100% Gated)</strong></td></tr>
            </tbody>
          </table>
        </div>
        <div class="audit-grid">
          <article class="audit-card">
            <span class="audit-k">Compute Hardware &amp; Timing</span>
            <h3>PyTorch Vectorized Tensor FVM (CPU / CUDA-Portable)</h3>
            <p>All 4 benchmark suites and unit tests executed directly in <code>PyTorch 2.15</code> without external C/CUDA lock-in: single IFT adjoint backward pass takes {adj['single_backward_ms']:.1f} ms; FVM mean 32² step takes {sci['fvm_mean_runtime_ms']:.1f} ms vs {dcno['id']['infer_ms']:.2f} ms DC-NO inference.</p>
          </article>
          <article class="audit-card audit-limit">
            <span class="audit-k">Documented Surrogate Boundary</span>
            <h3>{dcno['ood']['t_mem_mae_k']:.1f} K OOD MAE Near Runaway Regimes</h3>
            <p>While DC-NO enforces exact exit enthalpy globally ({dcno['ood']['enthalpy_rel_err_pct']:.2e}% leak) and cuts point error 2.2× vs CNN under severe 2.75 kW / 10.5 kPa starvation, local nonlinear runaway spikes require FVM fallback.</p>
          </article>
          <article class="audit-card">
            <span class="audit-k">OOD Trust Gate &amp; Open Code</span>
            <h3>{og['auroc']:.3f} AUROC · 100.0% OOD Recall</h3>
            <p>Above calibrated distance τ₉₅ = {og['tau_95']:.2f} ({og['id_certified_pct']:.1f}% ID certified), queries fail closed cleanly back to the exact differentiable FVM solver.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="code" aria-labelledby="h-dccode">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dccode"><span class="num">VI.</span> Full Open-Source PyTorch Benchmarks &amp; Unit Tests</h2>
          <div class="qc-sec-meta"><span class="qc-lvl l1">MIT Open Codebase</span><span class="qc-badge">Zero Hidden Archives</span></div>
        </div>
        <p class="lede" style="max-width:56rem">Inspect or reproduce every equation, implicit conjugate-gradient/BiCGSTAB adjoint test, co-design sweep, and neural operator evaluation locally with <code>python3 -m unittest discover -s gpu-datacenter -v</code> and <code>python3 gpu-datacenter/run_benchmarks.py</code>.</p>
        <div class="source-strip" aria-label="Public gpu-datacenter repository source files">
          <a href="{gh_base}/diff_dc_solver.py">gpu-datacenter/diff_dc_solver.py</a>
          <a href="{gh_base}/run_benchmarks.py">gpu-datacenter/run_benchmarks.py</a>
          <a href="{gh_base}/test_invariants.py">gpu-datacenter/test_invariants.py</a>
          <a href="{gh_base}/README.md">gpu-datacenter/README.md</a>
        </div>
        <div class="actions">
          <a class="btn btn-primary" href="projects/thermal-digital-twin.html">Inspect Cold-Plate Digital Twin</a>
          <a class="btn" href="quantum-cfd-ml.html">Explore Track II · Cryo-TPMS CFD × ML</a>
          <a class="btn" href="fusion-mhd-ml.html">Explore Track III · Fusion MHD</a>
        </div>
      </div>
    </section>"""

    extra_head = f"""
  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v('assets/v3/quantum-cfd.css')}">"""
    page(
        "gpu-datacenter-physics.html",
        body,
        title=f"DiffCool-3D: Differentiable Datacenter Physics & Storage Co-Design — {NAME}",
        description=f"GPU-portable differentiable 3D FVM solver & Physics-Constrained Spectral Operator arresting 20-Hi thermal runaway (156 C -> 71.8 C) and expanding stackable memory density +300% below 85 C.",
        active="gpu-datacenter-physics",
        transparent=False,
        extra=extra_head + ld_graph(website=True, service=True),
    )

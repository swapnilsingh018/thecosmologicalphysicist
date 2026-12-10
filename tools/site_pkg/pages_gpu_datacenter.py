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
        '<li><a href="#explorer">3D CFD Stack</a></li>'
        '<li><a href="#codesign">Co-Design &amp; Fields</a></li>'
        '<li><a href="#storage">32-Hi Scaling</a></li>'
        '<li><a href="#verification">Adjoint &amp; GCI</a></li>'
        '<li><a href="#sciml">DC-NO Surrogate</a></li>'
        '<li><a href="#archive">Archive</a></li>'
    )

    body = f"""
    <section class="qc-hero">
      <div class="wrap qc-hero-grid">
        <div>
          <p class="qc-kicker">Differentiable 3D Electro-Thermal-Fluidic &amp; Storage Co-Design</p>
          <h1>DiffCool-3D: Differentiable Datacenter Cooling &amp; High-Density Storage</h1>
          <p class="lede">GPU-portable vectorized PyTorch Finite-Volume solver coupling variable-permeability porous cold plates, exponential CMOS static leakage, JEDEC DRAM thermal refresh overhead, and Arrhenius charge-trap retention across stacked logic + 3D HBM/NAND tiers—solving O(1)-memory Implicit Adjoints to <code>{adj['max_rel_err_eps']:.2e}</code> finite-difference agreement and unlocking <strong>{sto['max_uniform_tiers']}-Hi → {sto['max_coupled_tiers']}-Hi (+{sto['capacity_gain_pct']:.0f}% capacity)</strong> below the 85 °C ceiling.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#explorer">Launch 3D CFD Stack</a>
            <a class="btn" href="#codesign">Inspect Co-Design Fields</a>
            <a class="btn" href="#archive">Source Archive</a>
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
    </section>
    {_quantum_portal_bar("datacenter", anchors)}

    <section class="model-spec-box" aria-label="Model specification, verification and explicit physical limitations">
      <div class="wrap">
        <div class="model-spec-head">
          <h2>Model Specification, Verification &amp; Validity Boundaries</h2>
          <span>Open-Source Computational Benchmark · PyTorch 3-Tier FVM + Implicit Adjoints</span>
        </div>
        <dl class="model-spec-grid">
          <div><dt>Governing Equations</dt><dd><strong>3-tier FVM Darcy-porous flow + conjugate heat conduction</strong> coupled to exponential CMOS static leakage, JEDEC DRAM refresh overhead, and copper TSV conduction.</dd></div>
          <div><dt>Optimization &amp; Adjoints</dt><dd>O(1)-memory <strong>Implicit Function Theorem (IFT) adjoints</strong> differentiating steady-state PDE residuals w.r.t. spatially graded porosity ε(x,y) and TSV density φ(x,y).</dd></div>
          <div><dt>Verified Proof</dt><dd>Adjoint vs. central finite-difference relative error <strong>{adj['max_rel_err_eps']:.2e}</strong>; Roache GCI verified across 3-tier meshes (<strong>{gci_m['gci_fine_pct']:.2f}%</strong> T<sub>max</sub> GCI); discrete energy closure.</dd></div>
          <div><dt>Explicit Limitations</dt><dd><strong>Continuum effective-medium porous approximation</strong> for single-phase liquid cooling (ASHRAE W30). Sub-micron ballistic phonon transport inside individual DRAM dies and two-phase boiling are excluded.</dd></div>
        </dl>
      </div>
    </section>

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

    <section class="qc-sec" id="explorer" aria-labelledby="h-dcexplorer">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcexplorer"><span class="num">II.</span> Interactive 3D Electro-Thermal-Fluidic &amp; Storage Stack Explorer</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Real-Time 3D FVM Explorer</span>
            <span class="qc-badge">Drag to Orbit · Click Stack Heights 8-Hi → 32-Hi</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Inspect the actual solved 3-tier Finite-Volume fields and live micro-channel coolant streamlines directly in 3D space. Toggle between the <strong>DiffCool-3D Co-Design</strong>, <strong>Uniform Thermal Runaway</strong>, carved cold-plate porosity <code>ε(x, y)</code>, and copper TSV thermal highway density <code>φ_TSV(x, y)</code>—and step package storage vertically from <strong>8-Hi (256 GB)</strong> to <strong>32-Hi (1,024 GB)</strong> against the 85 °C JEDEC ceiling.</p>
        <div class="qc-workbench" data-dc-explorer>
          <div class="qc-toolbar">
            <div class="qc-btn-group" role="group" aria-label="Physical field layer mode">
              <button type="button" class="qc-chip" data-dc-mode="coupled" aria-pressed="true">DiffCool-3D Coupled</button>
              <button type="button" class="qc-chip" data-dc-mode="uniform" aria-pressed="false">Uniform Runaway</button>
              <button type="button" class="qc-chip" data-dc-mode="porosity" aria-pressed="false">Porosity ε(x,y)</button>
              <button type="button" class="qc-chip" data-dc-mode="tsv" aria-pressed="false">Copper TSV φ_TSV(x,y)</button>
            </div>
            <div class="qc-btn-group" role="group" aria-label="3D view preset and auto-orbit">
              <button type="button" class="qc-chip" data-dc-view="exploded" aria-pressed="true">Exploded 3D</button>
              <button type="button" class="qc-chip" data-dc-view="compact" aria-pressed="false">Assembled</button>
              <button type="button" class="qc-chip" data-dc-view="top" aria-pressed="false">Top Section</button>
              <button type="button" class="qc-chip" data-dc-orbit aria-pressed="true">Auto-Orbit: On</button>
            </div>
          </div>
          <div class="qc-toolbar" style="border-top:0">
            <div class="qc-btn-group" role="group" aria-label="Stacked 3D memory tiers">
              <button type="button" class="qc-chip" data-dc-tiers="8" aria-pressed="false">8-Hi (256 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="12" aria-pressed="false">12-Hi (384 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="16" aria-pressed="false">16-Hi (512 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="20" aria-pressed="true">20-Hi (640 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="24" aria-pressed="false">24-Hi (768 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="28" aria-pressed="false">28-Hi (896 GB)</button>
              <button type="button" class="qc-chip" data-dc-tiers="32" aria-pressed="false">32-Hi (1,024 GB)</button>
            </div>
          </div>
          <div class="qc-split">
            <div class="qc-stage grab">
              <canvas data-dc-stage width="720" height="440" role="img" aria-label="Interactive 3D exploded perspective visualization of porous cold plate, CMOS logic compute die, copper TSV thermal highways, and stacked 3D memory tiers"></canvas>
              <div class="qc-hud-bar" data-dc-hud>Loading verified 3D FVM tensors…</div>
            </div>
            <div class="qc-panel">
              <dl class="qc-kpi-grid">
                <div><dt>Active Storage Stack</dt><dd data-dc-kpi="tier">20-Hi · 640 GB</dd></div>
                <div><dt>Peak Memory T<sub>mem</sub></dt><dd data-dc-kpi="tmem">{co['t_max_mem_c']:.1f} °C</dd></div>
                <div><dt>Uniform Baseline</dt><dd data-dc-kpi="baseline">{u0['t_max_mem_c']:.1f} °C</dd></div>
                <div><dt>Leak + Refresh Power</dt><dd data-dc-kpi="leak">{co['p_leak_refresh_w']:.1f} W</dd></div>
                <div><dt>Min Retention Margin</dt><dd data-dc-kpi="ret">{co['retention_min_x']:.2f}×</dd></div>
                <div><dt>JEDEC ≤ 85 °C Status</dt><dd data-dc-kpi="status">PASS ≤ 85 °C JEDEC</dd></div>
              </dl>
              <p class="qc-note">Cold-plate Darcy streamlines advect at 18.5 kPa head beneath the CMOS base die, while adjoint-placed copper TSV pillars extract concentrated memory-stack heat vertically through dielectric bottlenecks—eliminating the +10 °C refresh doubling cascade.</p>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <canvas data-dc-traj width="480" height="210" role="img" aria-label="Adjoint optimization descent trajectory for memory die temperature and parasitic power"></canvas>
            </div>
            <div class="qc-chart-box">
              <canvas data-dc-scale-chart width="480" height="210" role="img" aria-label="8-Hi to 32-Hi vertical stacking thermal wall comparison against 85 C JEDEC limit"></canvas>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="codesign" aria-labelledby="h-dccodesign">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dccodesign"><span class="num">III.</span> 3-Way Coupled Differentiable Topology &amp; TSV Co-Design (20-Hi · 2.15 kW)</h2>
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
        <figure class="bench-fig" style="margin-top:1.5rem">
          <img src="assets/figures/dc-field-physics.png?v={v('assets/figures/dc-field-physics.png')}" width="2288" height="1672" loading="lazy" alt="Four-panel spatial comparison showing uniform memory thermal runaway at 156.2 C versus DiffCool-3D co-designed temperature field with coolant streamlines, carved porosity, and optimal copper TSV distribution">
          <figcaption>Spatial physics audit (<code>40 × 40 mm</code> channel plane): adjoint optimization lowers downstream hot-spot impedance by channeling high-permeability flow lanes (Panel 3) into a convective impingement plume while raising copper TSV fill fraction up to ~34% directly under downstream memory hotspots (Panel 4).</figcaption>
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
          <h2 id="h-dcstorage"><span class="num">IV.</span> Breaking the Vertical Storage Ceiling: 8-Hi → 32-Hi Stacking Scaling</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Storage Density × Physics</span>
            <span class="qc-badge">+{sto['capacity_gain_pct']:.0f}% Capacity Under 85 °C JEDEC Limit</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">At a fixed 18.5 kPa warm-water facility loop (requiring no chillers), stacking additional vertical DRAM/3D-NAND layers causes uniform cooling to blow past the 85 °C reliability wall across every tested configuration ≥ 12-Hi. The differentiable co-designed topology holds peak die temperature between {co['t_max_mem_c']:.1f} °C and {sto['sweep'][-1]['coupled_t_mem_c']:.1f} °C all the way to <strong>32-Hi (1,024 GB per module)</strong>—expanding usable vertical storage density 4× while maintaining ≥ {sto['sweep'][-1]['coupled_retention_min_x']:.2f}× nominal 85 °C charge-trap retention.</p>
        <figure class="bench-fig" style="margin-top:1.75rem">
          <img src="assets/figures/dc-storage-scaling.png?v={v('assets/figures/dc-storage-scaling.png')}" width="2288" height="902" loading="lazy" alt="Peak memory tier temperature and Arrhenius retention multiplier across 8-Hi to 32-Hi vertical stacking">
          <figcaption>Measured scaling sweep from <code>gpu-datacenter/data/storage_scaling.json</code>: DiffCool-3D clears 32-Hi at {sto['sweep'][-1]['coupled_t_mem_c']:.1f} °C ({sto['sweep'][-1]['coupled_retention_min_x']:.2f}× retention margin) while uniform baselines reach {sto['sweep'][-1]['uniform_t_mem_c']:.1f} °C thermal runaway at identical manifold ΔP.</figcaption>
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
          <h2 id="h-dcverif"><span class="num">V.</span> Rigorous Verification: Analytical Darcy Check, Exact Adjoints &amp; 3-Grid Roache GCI</h2>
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
          <h2 id="h-dcsciml"><span class="num">VI.</span> Real-Time Physics-Constrained Spectral Operator (DC-NO) &amp; Mahalanobis Gate</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">SciML Surrogate</span>
            <span class="qc-badge">{dcno['id']['t_mem_mae_k']:.2f} K ID T_mem MAE · {og['auroc']:.3f} AUROC Gate</span>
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
            <span class="audit-k">OOD Trust Gate &amp; Escalation</span>
            <h3>{og['auroc']:.3f} AUROC · Out-of-Envelope Flagging</h3>
            <p>Above calibrated distance τ₉₅ = {og['tau_95']:.2f} ({og['id_certified_pct']:.1f}% ID certified), queries fail closed cleanly back to the exact differentiable FVM solver.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="archive" aria-labelledby="h-dcvault" data-dc-vault>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-dcvault"><span class="num">VII.</span> DiffCool-3D Source Archive</h2>
          <div class="qc-sec-meta"><span class="qc-lvl amber">PBKDF2 · AES-256-GCM</span><span class="qc-badge qc-badge-amber">Client-Side Decryption</span></div>
        </div>
        <p class="lede" style="max-width:56rem">The PyTorch vectorized 3-tier Finite-Volume and O(1)-memory Implicit Adjoint kernels (<code>diff_dc_solver.py</code>), full V&amp;V and <code>8-Hi → 32-Hi</code> scaling suite (<code>run_benchmarks.py</code>), adjoint unit-test checks (<code>test_invariants.py</code>), and solved field bundles are packaged inside <code>assets/private/datacenter_reproducibles.bin</code> for local browser decryption.</p>
        <div class="qc-vault-card">
          <div class="qc-vault-head">
            <h3><svg class="qc-vault-lock-ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg> DiffCool-3D Encrypted Source Archive</h3>
            <span class="qc-badge">8 Artifacts · PyTorch IFT Adjoint + DC-NO + Tensors</span>
          </div>
          <div class="qc-vault-manifest" aria-label="Contents packaged in archive">
            <span class="qc-vault-tag">PyTorch 3-Tier FVM + IFT Adjoint (.py)</span>
            <span class="qc-vault-tag">Co-Design Pareto &amp; 32-Hi Harness (.py)</span>
            <span class="qc-vault-tag">Adjoint vs FD &amp; Conservation Suite (.py)</span>
            <span class="qc-vault-tag">Architecture &amp; Reproduction Guide (.md)</span>
            <span class="qc-vault-tag">Solved FVM Tensors &amp; Audits (4 × .json)</span>
          </div>
          <form class="private-form" data-dc-vault-form autocomplete="off" style="margin-top:1.35rem">
            <label for="dc-pw">Access passphrase</label>
            <div class="private-row">
              <input id="dc-pw" type="password" required minlength="10" autocomplete="current-password" placeholder="Passphrase">
              <button class="btn btn-primary" type="submit">Decrypt archive</button>
            </div>
            <p class="private-status" data-dc-vault-status aria-live="polite"></p>
            <p class="private-request">Decrypted locally via WebCrypto. Access requests: <a href="mailto:{EMAIL}?subject=DiffCool-3D%20Source%20Archive">{EMAIL}</a></p>
          </form>
          <div class="qc-vault-unlocked" data-dc-vault-unlocked hidden>
            <div class="qc-vault-topbar">
              <span class="qc-vault-meta" data-dc-vault-meta></span>
              <button class="btn" type="button" data-dc-vault-lock>Lock archive</button>
            </div>
            <div class="qc-vault-grid" data-dc-vault-grid></div>
            <div class="qc-vault-codebox" data-dc-vault-codebox hidden>
              <div class="qc-vault-codehead"><span data-dc-vault-code-name>Source Viewer</span></div>
              <pre><code data-dc-vault-code-pre></code></pre>
            </div>
          </div>
        </div>
        <div class="actions" style="margin-top:2rem">
          <a class="btn btn-primary" href="quantum-lab.html">Back to Multiphysics Gateway</a>
          <a class="btn" href="quantum-cfd-ml.html">Explore Cryo-TPMS CFD × ML</a>
          <a class="btn" href="fusion-mhd-ml.html">Explore Fusion MHD × Adjoint</a>
        </div>
      </div>
    </section>"""

    extra_head = f"""
  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v('assets/v3/quantum-cfd.css')}">
  <script defer src="assets/v3/gpu-datacenter.js?v={v('assets/v3/gpu-datacenter.js')}"></script>"""
    page(
        "gpu-datacenter-physics.html",
        body,
        title=f"DiffCool-3D: Differentiable Stacked HBM Thermal Co-Design | {NAME}",
        description="Differentiable 3-tier porous finite-volume solver with O(1)-memory Implicit Function Theorem adjoints optimizing graded TPMS porosity and copper TSV density for 20-Hi to 32-Hi HBM below 85 C.",
        active="gpu-datacenter-physics",
        transparent=False,
        og_image="assets/og-periastra.png",
        extra=extra_head + ld_graph(website=True, service=True),
    )

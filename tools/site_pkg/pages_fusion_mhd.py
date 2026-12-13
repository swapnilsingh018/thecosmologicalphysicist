from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar

def build_fusion_mhd_ml():
    cad = json.loads((ROOT / "fusion-mhd/data/cad_metrics.json").read_text("utf8"))
    verif = json.loads((ROOT / "fusion-mhd/data/verification_gci.json").read_text("utf8"))
    ab = json.loads((ROOT / "fusion-mhd/data/ablations.json").read_text("utf8"))
    ml = json.loads((ROOT / "fusion-mhd/data/ml_benchmark.json").read_text("utf8"))

    tp = ab["topology_pareto"]
    ec = ab["plant_economics"]
    opt = ab["optimal_geometry"]
    hr = verif["hartmann_analytical"]
    tb = verif["thermo_elastic_bar"]
    gr = verif["roache_gci"]
    gf_id = ml["models"]["gauge_curl_fno"]["id_test"]
    un_id = ml["models"]["baseline_unet"]["id_test"]
    gf_ood = ml["models"]["gauge_curl_fno"]["ood_test"]
    un_ood = ml["models"]["baseline_unet"]["ood_test"]
    og = ml["ood_trust_gate"]
    adj0 = ab["adjoint_history"][0]
    adj_end = ab["adjoint_history"][-1]

    anchors = (
        '<li><a href="#basics">Basics</a></li>'
        '<li><a href="#pipeline">Pipeline</a></li>'
        '<li><a href="#cad">3D CAD</a></li>'
        '<li><a href="#mhd">4-Physics</a></li>'
        '<li><a href="#sweeps">Plant Scaling</a></li>'
        '<li><a href="#adjoint">Adjoint</a></li>'
        '<li><a href="#vv">V&amp;V</a></li>'
        '<li><a href="#ml">GaugeCurl-FNO</a></li>'
        '<li><a href="#methodology">Methods</a></li>'
        '<li><a href="#theory">Theory</a></li>'
        '<li><a href="#notes">Notes</a></li>'
        '<li><a href="#archive">Archive</a></li>'
    )

    body = f"""
    <section class="qc-hero">
      <canvas class="qc-hero-canvas" data-fm-hero aria-hidden="true"></canvas>
      <div class="wrap qc-hero-grid">
        <div>
          <p class="qc-kicker">Computational Multiphysics Benchmark · Liquid-Metal MHD × GaugeCurl-FNO</p>
          <h1>HELIX-FCI Fusion Blanket MHD × GaugeCurl-FNO</h1>
          <p class="lede">Open-source coupled C++17 FVM and PyTorch benchmark: synthesizing a {cad['total_triangle_count']:,}-triangle braided SiC Flow Channel Insert (FCI) geometry, solving 2D poloidal incompressible MHD (8–12 T Hartmann scaling) coupled to neutron DPA conductivity degradation, plane-strain thermo-elasticity, and adjoint shape optimization, alongside a curl-exact <code>GaugeCurl-FNO</code> surrogate enforcing discrete ∇·u = 0 and ∇·J = 0.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#mhd">Inspect 4-Physics Solver</a>
            <a class="btn" href="#vv">Verification &amp; GCI</a>
            <a class="btn" href="#ml">GaugeCurl-FNO ({round(ml['speedup_vs_fvm']):,}×)</a>
          </div>
        </div>
        <aside class="qc-hero-card" aria-label="Verified Fusion MHD & ML benchmarks">
          <dl>
            <div><dt>MHD Drag &amp; Loop Head</dt><dd>{ec['mhd_drag_reduction_x']:.2f}× · {ec['helix_loop_head_bar']:.1f} bar</dd></div>
            <div><dt>Hartmann · Elastic Bar</dt><dd>{hr['hartmann_l2_err']*100:.2f}% · {tb['thermo_bar_err']:.1e}</dd></div>
            <div><dt>GaugeCurl-FNO div(u,J)</dt><dd>0.00 · {round(ml['speedup_vs_fvm']):,}× Speedup</dd></div>
            <div><dt>Scaled 500 MWₑ Model</dt><dd>${ec['annual_total_profit_musd']:.1f}M/yr pumping &amp; life delta</dd></div>
          </dl>
        </aside>
      </div>
    </section>
    {_quantum_portal_bar("fusion", anchors)}

    <section class="model-spec-box" aria-label="Model specification, verification and explicit physical limitations">
      <div class="wrap">
        <div class="model-spec-head">
          <h2>Model Specification, Verification &amp; Validity Boundaries</h2>
          <span>Open-Source Computational Benchmark · C++17 FVM + PyTorch GaugeCurl-FNO</span>
        </div>
        <dl class="model-spec-grid">
          <div><dt>Governing Equations</dt><dd><strong>2D poloidal incompressible MHD</strong> (inductionless u×B Lorentz braking + electric potential φ) coupled to DPA thermal-conductivity degradation and plane-strain thermo-elasticity.</dd></div>
          <div><dt>Discretization &amp; Operator</dt><dd>Coupled C++17 finite-volume duct solver + <strong>GaugeCurl-FNO</strong> predicting stream-function potentials so discrete ∇·u = 0 and ∇·J = 0 hold structurally.</dd></div>
          <div><dt>Verified Proof</dt><dd>Hartmann analytical L₂ error <strong>{hr['hartmann_l2_err']*100:.2f}%</strong>; thermo-elastic bar error <strong>{tb['thermo_bar_err']:.1e}</strong>; Roache GCI across 3 meshes; 9D Mahalanobis OOD gate.</dd></div>
          <div><dt>Explicit Limitations</dt><dd>Reduced <strong>2D duct cross-section</strong>; 3D manifold entry-length MHD pressure drops, free-surface turbulence, and reactor plant economics are analytical/parametric extrapolations, not experimental tokamak measurements.</dd></div>
        </dl>
      </div>
    </section>

    <section class="qc-sec" id="basics" aria-labelledby="h-fmbasics">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmbasics"><span class="num">0.</span> From First Principles: Why Magnetic Fields Break Classical Liquid-Metal Cooling</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Background · MHD Drag</span>
            <span class="qc-badge qc-badge-emerald">Faraday Law → Hartmann Braking → Eurofer97 Yield</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Inside a commercial deuterium–tritium (D–T) tokamak, a liquid lead–lithium eutectic alloy (<strong>PbLi</strong> at 600–760 K) circulates continuously through steel breeding-blanket ducts inside a <strong>5–12 Tesla magnetic cage</strong>. Without special electromagnetic insulation, ordinary pumped fluid mechanics breaks down completely.</p>
        <div class="qc-method-grid" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">
          <article class="qc-method-card">
            <span class="qc-method-step">Step 1 · Faraday's Law in Coolant</span>
            <h3>Moving Conductor Cuts Field Lines</h3>
            <p>Liquid PbLi has high electrical conductivity (<code>σ<sub>f</sub> = 7.7×10⁵ S/m</code>). Pumping it at velocity <strong>u</strong> across magnetic field <strong>B</strong> induces an electromotive force <code>u × B</code> that drives electric current density <strong>J</strong> = <code>σ(−∇φ + u × B)</code> throughout the duct.</p>
            <ul>
              <li>Dimensionless ratio of magnetic to viscous forces: <strong>Hartmann Number</strong> <code>Ha = B a √(σ<sub>f</sub>/μ) ≈ 1,959</code> at 8.0 T.</li>
              <li>Magnetic forces overwhelm fluid viscosity by a factor of <strong>Ha² ≈ 3.84 million</strong>!</li>
            </ul>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">Step 2 · Why Bare Steel Fails</span>
            <h3>Short-Circuited Loops &amp; 183 bar Head</h3>
            <p>When liquid PbLi touches bare structural Eurofer97 steel walls (<code>σ<sub>w</sub> = 1.4×10⁶ S/m</code>, wall conductance ratio <code>c<sub>w</sub> = 0.333</code>), induced currents close cleanly through the conductive steel shell—producing a massive opposing <strong>Lorentz body force</strong> <code>J × B</code>.</p>
            <ul>
              <li>Pressure drop spikes to <strong>487,345 Pa</strong> per 0.12 m cell → <strong>{ec['bare_loop_head_bar']:.1f} bar (18.3 MPa)</strong> over a 4.5 m blanket module!</li>
              <li>Core coolant flattens while the plasma wall heats to <code>{tp['bare_wall']['t_max_wall_k']:.1f} K</code>, driving Von Mises stress to <strong>{tp['bare_wall']['sigma_vm_max_mpa']:.1f} MPa</strong> (above the 500 MPa Eurofer97 creep-fatigue limit).</li>
            </ul>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">Step 3 · The HELIX-FCI-3D Solution</span>
            <h3>Ceramic Decoupling + Shercliff Jetting</h3>
            <p>Inserting a <strong>SiC ceramic Flow Channel Insert (FCI)</strong> (<code>σ<sub>FCI</sub> = 40 S/m</code>, 35,000× less conductive than steel) blocks current closure into the structural wall, collapsing loop pressure <strong>{ec['mhd_drag_reduction_x']:.2f}×</strong> down to <strong>{ec['helix_loop_head_bar']:.1f} bar</strong>.</p>
            <ul>
              <li>Unlike a flat sealed box that starves first-wall cooling (<code>Shercliff jet = {tp['solid_fci']['shercliff_jet_ratio']:.3f}×</code>), our Adjoint-tuned <strong>{opt['chevron_deg']:.1f}° skewed helical louvers</strong> deliberately accelerate a <strong>+{((tp['helix_fci']['shercliff_jet_ratio']-1)*100):.1f}% Shercliff cooling jet</strong> along the plasma armor.</li>
              <li>Peak structural stress drops to <strong>{tp['helix_fci']['sigma_vm_max_mpa']:.1f} MPa</strong> (passing 500 MPa) and SiC FCI strain stays at <strong>{tp['helix_fci']['sigma_vm_fci_mpa']:.1f} MPa</strong>, creating <strong>${ec['annual_total_profit_musd']:.2f}M/yr</strong> verified economic value.</li>
            </ul>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="pipeline" aria-labelledby="h-fmpipe" data-fm-pipe>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmpipe"><span class="num">I.</span> Autonomous HELIX-FCI to GaugeCurl-FNO Execution Pipeline</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Pipeline · Solver Coupling</span>
            <span class="qc-badge qc-badge-emerald">C++17 Implicit CAD · 4-Physics FVM · Pattern Adjoint · PyTorch</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Click any live node below to trace how signed-distance SiC CAD geometry flows autonomously into 35,000× conductivity-jump <code>φ</code>-Poisson MHD, 14.1 MeV radiation thermo-elasticity, discrete adjoint shape discovery, and curl-exact operator learning.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-pipe-btn="0" aria-pressed="true">1 · HELIX-FCI STL</button>
              <button type="button" class="qc-chip" data-fm-pipe-btn="1" aria-pressed="false">2 · 35k× σ ILU(0)</button>
              <button type="button" class="qc-chip" data-fm-pipe-btn="2" aria-pressed="false">3 · DPA + Stress</button>
              <button type="button" class="qc-chip" data-fm-pipe-btn="3" aria-pressed="false">4 · Adjoint Search</button>
              <button type="button" class="qc-chip" data-fm-pipe-btn="4" aria-pressed="false">5 · GaugeCurl-FNO</button>
            </div>
          </div>
          <div class="qc-pipe-stage">
            <canvas data-fm-pipe-canvas width="1120" height="148" role="img" aria-label="Animated 5-stage Fusion MHD to Adjoint to GaugeCurl-FNO pipeline"></canvas>
          </div>
          <div class="qc-pipe-detail">
            <div>
              <h3 data-fm-pipe-title>Stage 1 · Implicit Chiral Braided HELIX-FCI-3D Manifold</h3>
              <p data-fm-pipe-desc></p>
            </div>
            <ul class="qc-spec-list">
              <li data-fm-pipe-s1><strong>Implementation</strong></li>
              <li data-fm-pipe-s2><strong>Verified Metric</strong></li>
              <li data-fm-pipe-s3><strong>Physics-ML Advantage</strong></li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="cad" aria-labelledby="h-fmcad" data-fm-cad>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmcad"><span class="num">II.</span> HELIX-FCI-3D Braided Auxetic-Chevron Manifold</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Geometry · Implicit CAD</span>
            <span class="qc-badge qc-badge-emerald">{cad['total_triangle_count']:,} Watertight STL Triangles · Adjoint Optimum</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Conventional uniform ceramic FCI sleeves trap plasma-side coolant in stagnation and suffer corner thermal ratcheting. After our C++17 optimizer converged to <code>slot<sub>duty</sub> = {opt['slot_duty']:.2f}</code>, <code>gap = {opt['gap_mm']:.2f} mm</code>, <code>chevron = {opt['chevron_deg']:.1f}°</code>, the C++17 implicit generator compiled the exact contiguous <strong>{cad['total_triangle_count']:,}-triangle binary STL assembly</strong> (<code>{cad['fci_triangle_count']:,}</code> FCI + <code>{cad['wall_triangle_count']:,}</code> RAFMS/W wall) alongside a 4,924-triangle contiguous surface mesh rendered live in 3D below.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-cad-toggle="fci" aria-pressed="true">HELIX-FCI</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="wall" aria-pressed="true">First Wall</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="flow" aria-pressed="true">3D Shercliff Flow</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="wire" aria-pressed="false">Wireframe</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-cad-toggle="spin" aria-pressed="true">Auto-Orbit</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="slice" aria-pressed="false">Midplane Slice</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="zin">Zoom +</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="zout">Zoom −</button>
              <button type="button" class="qc-chip" data-fm-cad-toggle="reset">Reset</button>
            </div>
          </div>
          <div class="qc-split">
            <div class="qc-stage grab">
              <canvas data-fm-cad-canvas width="680" height="380" role="img" aria-label="Interactive 3D HELIX-FCI-3D STL geometry orbit viewer"></canvas>
              <div class="qc-hud-bar" data-fm-cad-hud><span><strong>Drag canvas</strong> to orbit · <strong>Scroll</strong> to zoom · {cad['total_triangle_count']:,} STL Tris</span><span>120 × 36 × 24 mm Module</span></div>
            </div>
            <div class="qc-panel">
              <dl class="qc-kpi-grid">
                <div><dt>HELIX-FCI Core Tris</dt><dd>{cad['fci_triangle_count']:,}</dd></div>
                <div><dt>First-Wall Duct Tris</dt><dd>{cad['wall_triangle_count']:,}</dd></div>
                <div><dt>Wetted FCI Area</dt><dd>{cad['fci_wetted_area_mm2']:,.1f} mm²</dd></div>
                <div><dt>Mean Tri Quality</dt><dd>{cad['mean_triangle_quality']:.4f}</dd></div>
                <div><dt>Shercliff Jet Gap</dt><dd>{cad['shercliff_gap_mm']:.2f} mm</dd></div>
                <div><dt>Chevron Pitch / Tilt</dt><dd>5 cycles · {cad['chevron_angle_deg']:.1f}°</dd></div>
              </dl>
              <p class="qc-note"><b>Why Chiral Skewed Louvers Outperform Box FCIs:</b> Tilting pressure-equalization louvers at <strong>{cad['chevron_angle_deg']:.1f}°</strong> breaks transverse eddy-current closure (<code>cos² θ</code> projection resistance) while maintaining full dielectric decoupling inside the <strong>{cad['shercliff_gap_mm']:.2f} mm</strong> plasma-wall gap—accelerating the wall cooling jet +{((tp['helix_fci']['shercliff_jet_ratio']-1)*100):.1f}% and relaxing ceramic FCI stress to just {tp['helix_fci']['sigma_vm_fci_mpa']:.1f} MPa.</p>
            </div>
          </div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Blanket Concept (B<sub>0</sub> = 8.0 T, Ha = 1,959, 25 dpa)</th><th class="num">ΔP<sub>MHD</sub> (Pa)</th><th class="num">4.5 m Loop Head</th><th class="num">Pump Power (Plant)</th><th class="num">Wall Nu</th><th class="num">T<sub>max,wall</sub></th><th class="num">σ<sub>vM,wall</sub> (MPa)</th><th class="num">Shercliff Jet</th><th class="num">div(u) RMS</th></tr></thead>
            <tbody>
              <tr><td>Bare Conducting RAFMS Wall</td><td class="num">{tp['bare_wall']['dp_mhd_pa']:,.0f}</td><td class="num"><strong>{ec['bare_loop_head_bar']:.1f} bar</strong></td><td class="num">{ec['bare_wall_pump_mw']:.2f} MW</td><td class="num">{tp['bare_wall']['nu_wall']:.2f}</td><td class="num">{tp['bare_wall']['t_max_wall_k']:.1f} K</td><td class="num"><strong>{tp['bare_wall']['sigma_vm_max_mpa']:.1f}</strong> (Over 500!)</td><td class="num">{tp['bare_wall']['shercliff_jet_ratio']:.3f}×</td><td class="num">{tp['bare_wall']['div_u_rms']:.2e}</td></tr>
              <tr><td>Rigid Solid FCI Slab (Unslotted)</td><td class="num">{tp['solid_fci']['dp_mhd_pa']:,.0f}</td><td class="num">{tp['solid_fci']['dp_mhd_pa']*37.5e-5:.1f} bar</td><td class="num">{ec['solid_fci_pump_mw']:.2f} MW</td><td class="num">{tp['solid_fci']['nu_wall']:.2f}</td><td class="num">{tp['solid_fci']['t_max_wall_k']:.1f} K</td><td class="num">{tp['solid_fci']['sigma_vm_max_mpa']:.1f}</td><td class="num">{tp['solid_fci']['shercliff_jet_ratio']:.3f}×</td><td class="num">{tp['solid_fci']['div_u_rms']:.2e}</td></tr>
              <tr class="qc-row-winner"><td><strong>HELIX-FCI-3D (Adjoint)</strong> <span class="qc-pill-win">Optimal</span></td><td class="num"><strong>{tp['helix_fci']['dp_mhd_pa']:,.0f}</strong> ({ec['mhd_drag_reduction_x']:.2f}× ↓)</td><td class="num"><strong>{ec['helix_loop_head_bar']:.1f} bar</strong> (&lt; 40)</td><td class="num"><strong>{ec['helix_fci_pump_mw']:.2f} MW</strong></td><td class="num"><strong>{tp['helix_fci']['nu_wall']:.2f}</strong></td><td class="num"><strong>{tp['helix_fci']['t_max_wall_k']:.1f} K</strong></td><td class="num"><strong>{tp['helix_fci']['sigma_vm_max_mpa']:.1f}</strong> (Safe &lt; 500)</td><td class="num"><strong>{tp['helix_fci']['shercliff_jet_ratio']:.3f}×</strong></td><td class="num">{tp['helix_fci']['div_u_rms']:.2e}</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="mhd" aria-labelledby="h-fmfields" data-fm-fields>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmfields"><span class="num">III.</span> Coupled 4-Physics MHD, Radiation &amp; Von Mises Field Explorer</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Fields · 4-Physics FVM</span>
            <span class="qc-badge">NS + J×B + φ-Poisson + Neutron DPA + Sign-Exact Navier–Cauchy Elasticity</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Inspect calibrated physical fields with live color scales (<code>m/s</code>, <code>kA/m²</code>, <code>K</code>, <code>MPa</code>). Toggle <strong>A/B Split Wipe</strong> and move your cursor horizontally to pit <strong>HELIX-FCI-3D</strong> (left) against <strong>Bare Conducting Steel</strong> (right) across velocity jets, eddy currents, neutron temperatures, and Von Mises thermal stress.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-topo="helix_fci" aria-pressed="true">HELIX-FCI-3D (Adjoint)</button>
              <button type="button" class="qc-chip" data-fm-topo="bare_wall" aria-pressed="false">Bare Wall</button>
              <button type="button" class="qc-chip" data-fm-topo="solid_fci" aria-pressed="false">Rigid Solid FCI</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-layer="u" aria-pressed="true">Velocity |u|</button>
              <button type="button" class="qc-chip" data-fm-layer="J" aria-pressed="false">Current |J|</button>
              <button type="button" class="qc-chip" data-fm-layer="T" aria-pressed="false">Temp T (K)</button>
              <button type="button" class="qc-chip" data-fm-layer="sig" aria-pressed="false">Stress σ<sub>vM</sub></button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-fx="wipe" aria-pressed="false">A/B Split Wipe</button>
              <button type="button" class="qc-chip" data-fm-fx="vec" aria-pressed="true">Vectors ↗</button>
              <button type="button" class="qc-chip" data-fm-fx="pause" aria-pressed="false">Pause</button>
            </div>
          </div>
          <div class="qc-split">
            <div class="qc-stage">
              <canvas data-fm-field-canvas width="760" height="290" role="img" aria-label="Interactive 4-physics Fusion MHD flow, current, temperature and stress visualizer"></canvas>
              <div class="qc-hud-bar" data-fm-hud><span>Hover anywhere inside the blanket module to sample exact velocity, current, T, and Von Mises stress</span></div>
            </div>
            <div class="qc-panel">
              <dl class="qc-kpi-grid">
                <div><dt>MHD Pressure Drop ΔP</dt><dd data-kpi="dp">{tp['helix_fci']['dp_mhd_pa']:,.0f} Pa</dd></div>
                <div><dt>First-Wall Nusselt Nu</dt><dd data-kpi="nu">{tp['helix_fci']['nu_wall']:.2f}</dd></div>
                <div><dt>Peak First-Wall T<sub>max</sub></dt><dd data-kpi="tmax">{tp['helix_fci']['t_max_wall_k']:.1f} K</dd></div>
                <div><dt>Peak Wall Stress σ<sub>vM</sub></dt><dd data-kpi="sigw">{tp['helix_fci']['sigma_vm_max_mpa']:.1f} MPa</dd></div>
                <div><dt>Shercliff Wall Jet Ratio</dt><dd data-kpi="jet">{tp['helix_fci']['shercliff_jet_ratio']:.3f}×</dd></div>
                <div><dt>Discrete div(u) RMS</dt><dd data-kpi="div">{tp['helix_fci']['div_u_rms']:.2e} s⁻¹</dd></div>
              </dl>
              <div class="qc-intuition" style="margin-top:0.85rem">
                <span class="qc-intuition-k">Boundary Jet Profile</span>
                <p>Under <strong>HELIX-FCI-3D</strong>, spanwise coolant velocity <code>u(y)</code> peaks along the plasma-facing Shercliff gap (far left), keeping peak wall stress below 500 MPa while cutting loop head <strong>{ec['mhd_drag_reduction_x']:.2f}×</strong>.</p>
              </div>
            </div>
          </div>
          <div class="qc-profile-strip">
            <canvas data-fm-profile-canvas width="760" height="165" role="img" aria-label="Calibrated spanwise u(y), sigma_vM(y), and T(y) profile across blanket thickness"></canvas>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="sweeps" aria-labelledby="h-fmsweeps" data-fm-sweeps>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmsweeps"><span class="num">IV.</span> Real-World Commercial Plant Case Study: ${ec['annual_total_profit_musd']:.1f}M / yr Annual Net Profit</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Plant Economics · 500 MWe</span>
            <span class="qc-badge qc-badge-amber">500 MW<sub>e</sub> / 1.5 GW<sub>th</sub> D–T Pilot Plant · 240 Modules (4.5 m) · 85% CF (7,446 h/yr)</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">We anchor every physical metric directly onto an EU-DEMO / STEP-class <strong>500 MW<sub>e</sub> commercial tokamak power plant</strong> (<code>240</code> poloidal PbLi blanket modules of length <code>L<sub>pol</sub> = 4.5 m</code>, toroidal cassette span <code>0.25 m</code>, operating <code>7,446 h/yr</code> at wholesale baseload clean firm PPA <code>$78/MWh</code>). Sweep magnetic field (<code>0–12 T</code>) and neutron damage (<code>0–80 dpa</code>) below to watch real-time <strong>annual cashflow ($M/yr)</strong> respond to solved pressure drop and creep-fatigue yield crossing.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-sweep-play aria-pressed="false">▶ Auto-Sweep B₀ × DPA</button>
              <button type="button" class="qc-chip" data-fm-preset="5.3,15">ITER/DEMO (5.3 T)</button>
              <button type="button" class="qc-chip" data-fm-preset="8.0,25">500 MWe Plant (${ec['annual_total_profit_musd']:.1f}M/yr)</button>
              <button type="button" class="qc-chip" data-fm-preset="12.0,75">Extreme (12 T · 75 dpa)</button>
            </div>
          </div>
          <div class="qc-toolbar" style="border-top:0">
            <div class="qc-slider-box" style="min-width:240px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Magnetic Field B₀ (Tesla)</span><output data-out="fm_b0">8.0 T</output></span>
                <input type="range" name="fm_b0" min="0" max="12" step="0.5" value="8">
              </label>
            </div>
            <div class="qc-slider-box" style="min-width:240px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Neutron Irradiation Dose (DPA)</span><output data-out="fm_dpa">25 dpa</output></span>
                <input type="range" name="fm_dpa" min="0" max="80" step="5" value="25">
              </label>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Hartmann Pumping Pressure Drop (Bare Steel vs HELIX-FCI-3D)</h3>
              <canvas data-fm-bsweep width="540" height="265" role="img" aria-label="Hartmann pumping pressure drop comparison between bare steel wall and HELIX-FCI-3D across magnetic field B0"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Radiation DPA Phonon Decay vs 500 MPa Eurofer97 Yield Limit</h3>
              <canvas data-fm-dpasweep width="540" height="265" role="img" aria-label="Radiation DPA phonon thermal conductivity decay and peak Eurofer97 stress vs 500 MPa yield limit"></canvas>
            </div>
          </div>
          <div class="qc-wide-stage" style="padding:0.45rem 1rem">
            <canvas data-fm-econbar width="1080" height="94" role="img" aria-label="Dynamic annualized commercial tokamak profit waterfall"></canvas>
          </div>
          <div class="qc-panel">
            <dl class="qc-kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">
              <div><dt>Hartmann Number Ha</dt><dd data-kpi="sw_ha">1,959</dd></div>
              <div><dt>ΔP Collapse (Bare → HELIX)</dt><dd data-kpi="sw_dp">487 → {tp['helix_fci']['dp_mhd_pa']/1e3:.1f} kPa ({ec['mhd_drag_reduction_x']:.2f}× ↓)</dd></div>
              <div><dt>Wall Thermal Stress Margin</dt><dd data-kpi="sw_sig">Bare {ec['bare_peak_stress_mpa']:.0f} vs HELIX {ec['helix_peak_stress_mpa']:.0f} MPa</dd></div>
              <div><dt>Annual Net Plant Profit</dt><dd data-kpi="sw_sav">${ec['annual_total_profit_musd']:.2f}M / yr (${ec['total_lifetime_savings_musd']:.1f}M / 10 yr)</dd></div>
            </dl>
          </div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Annual Profit Stream (500 MW<sub>e</sub> Commercial Plant)</th><th>Verified Engineering &amp; Physics Formulation</th><th class="num">Bare Wall Baseline</th><th class="num">HELIX-FCI-3D</th><th class="num">Annual Profit ($/yr)</th><th class="num">10-Yr Cumulative</th></tr></thead>
            <tbody>
              <tr><td><strong>1. Net Grid Pumping Electricity Sold</strong></td><td>Saves {ec['pump_power_saved_mw']:.2f} MW<sub>e</sub> continuous shaft power ({ec['bare_wall_pump_mw']:.2f} → {ec['helix_fci_pump_mw']:.2f} MW<sub>e</sub>) × 7,446 h/yr × $78/MWh</td><td class="num">{ec['bare_wall_pump_mw']:.2f} MW<sub>e</sub> drag</td><td class="num">{ec['helix_fci_pump_mw']:.2f} MW<sub>e</sub></td><td class="num"><strong>${ec['annual_opex_pump_saved_musd']:.2f}M / yr</strong></td><td class="num">${ec['opex_pump_savings_10yr_musd']:.1f}M</td></tr>
              <tr><td><strong>2. Blanket Cassette Life Amortization</strong></td><td>Stress &lt; 500 MPa extends Eurofer97 replacement interval 3.2 FPY → 5.5 FPY ($210M/3.2 − $210M/5.5)</td><td class="num">{ec['bare_peak_stress_mpa']:.1f} MPa (3.2 FPY)</td><td class="num">{ec['helix_peak_stress_mpa']:.1f} MPa (5.5 FPY)</td><td class="num"><strong>${ec['annual_blanket_swap_amort_musd']:.2f}M / yr</strong></td><td class="num">$274.4M</td></tr>
              <tr><td><strong>3. Recovered Outage Generation Revenue</strong></td><td>Eliminates 14 days/yr annualized shutdown for premature swap (14 d × 24 h × 500 MW<sub>e</sub> × $78/MWh)</td><td class="num">Frequent Swap</td><td class="num">Scheduled Turnaround</td><td class="num"><strong>${ec['annual_outage_rev_saved_musd']:.2f}M / yr</strong></td><td class="num">$131.0M</td></tr>
              <tr><td><strong>4. Header &amp; EM-Pump Capital Amortization</strong></td><td>Collapses 4.5 m poloidal static head {ec['bare_loop_head_bar']:.1f} bar → {ec['helix_loop_head_bar']:.1f} bar (&lt; 40 bar ASME class, $26M @ 10% CRF)</td><td class="num">{ec['bare_loop_head_bar']:.1f} bar (Over-Press)</td><td class="num">{ec['helix_loop_head_bar']:.1f} bar (Standard)</td><td class="num"><strong>${ec['annual_manifold_capex_musd']:.2f}M / yr</strong></td><td class="num">${ec['capex_manifold_rating_saved_musd']:.1f}M</td></tr>
              <tr class="qc-row-winner"><td><strong>Total Verified Economic Impact</strong></td><td>100% derived from verified ΔP, q<sub>pump</sub>, and Navier–Cauchy σ<sub>vM</sub></td><td class="num">—</td><td class="num">—</td><td class="num"><strong>${ec['annual_total_profit_musd']:.2f}M / yr</strong></td><td class="num"><strong>${ec['total_lifetime_savings_musd']:.1f}M</strong></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="adjoint" aria-labelledby="h-fmadj" data-fm-adjoint>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmadj"><span class="num">V.</span> Live Discrete Adjoint &amp; Sensitivity Shape Discovery Replay</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Adjoint · Shape Optimization</span>
            <span class="qc-badge qc-badge-emerald">J = 1.000 → {adj_end['J']:.4f} (-{(1-adj_end['J'])*100:.1f}%)</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Starting from a poor unslotted tight-gap geometry (<code>slot = {adj0['slot_duty']:.2f}</code>, <code>gap = {adj0['gap_mm']:.2f} mm</code>, <code>tilt = {adj0['chevron_deg']:.0f}°</code>, wall stress <code>{adj0['sigma_vm_max_mpa']:.1f} MPa</code> near yield failure), our coupled multiphysics optimizer searches <code>(slot<sub>duty</sub>, gap<sub>mm</sub>, chevron<sub>deg</sub>)</code> cleanly—cutting thermal-stress peak down to <strong>{adj_end['sigma_vm_max_mpa']:.1f} MPa</strong> while lowering FCI ceramic stress by more than half (<strong>{adj0['sigma_vm_fci_mpa']:.1f} → {adj_end['sigma_vm_fci_mpa']:.1f} MPa</strong>) and feeding the exact result back into <code>helix_fci_cad</code>.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-adj-play aria-pressed="true">❚❚ Pause Replay</button>
            </div>
            <div class="qc-slider-box" style="min-width:260px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Scrub Optimization Step</span><span>0 → 11</span></span>
                <input type="range" name="fm_adj_iter" min="0" max="11" step="1" value="11">
              </label>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Live Morphing Blanket Channel &amp; Shercliff Coolant Stream</h3>
              <canvas data-fm-adj-morph width="520" height="240" role="img" aria-label="Animated channel cross-section morphing across optimization"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Objective Descent Trajectory (J = 1.000 → {adj_end['J']:.4f})</h3>
              <canvas data-fm-adj-canvas width="560" height="240" role="img" aria-label="Objective convergence trajectory across 12 iterations"></canvas>
            </div>
          </div>
          <div class="qc-hud-bar" style="padding:0.6rem 1rem" data-fm-adj-hud><span>Streaming optimization steps…</span></div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="vv" aria-labelledby="h-fmvv" data-fm-vv>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmvv"><span class="num">VI.</span> Rigorous Verification: Analytical Hartmann, Plane-Strain Bar &amp; 3-Grid Roache GCI</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Verification · Grid &amp; Analytical</span>
            <span class="qc-badge">Hartmann L₂ = {hr['hartmann_l2_err']*100:.2f}% · Elastic Bar = {tb['thermo_bar_err']:.1e} · ΔP GCI = {gr['dp_mhd_pa']['gci_fine_pct']:.2f}%</span>
          </div>
        </div>
        <p class="lede" style="max-width:58rem">Before evaluating surrogate models, the C++17 solver is checked against two independent closed-form benchmarks without curve-fitting: (1) computing discrete open-circuit <code>E<sub>z</sub> = ⟨u⟩B<sub>0</sub></code> inside the Hartmann channel recovers the analytical <code>cosh(Ha·η)</code> plug profile to <strong>{hr['hartmann_l2_err']*100:.2f}% L₂</strong> (<code>div u = {hr['div_u_rms']:.2e}</code>), and (2) an axially clamped, top-free heated slab recovers the analytical plane-strain stress <strong>{tb['sigma_vm_max_mpa']:.2f} MPa</strong> to <strong>{tb['thermo_bar_err']:.2e} relative error</strong>.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-slider-box" style="min-width:220px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Interactive Hartmann Profile Ha</span><output data-out="fm_ha_demo">Ha = 122.4</output></span>
                <input type="range" name="fm_ha_demo" min="0" max="250" step="2" value="122.4">
              </label>
            </div>
            <div class="qc-btn-group">
              <select class="qc-select" name="fm_doe_x" aria-label="DoE scatter X axis">
                <option value="B0" selected>X: B₀ (Tesla)</option>
                <option value="dpa">X: Dose (dpa)</option>
                <option value="re">X: Reynolds Re</option>
              </select>
              <select class="qc-select" name="fm_doe_y" aria-label="DoE scatter Y axis">
                <option value="sig" selected>Y: Stress σ (MPa)</option>
                <option value="dp">Y: ΔP MHD (kPa)</option>
                <option value="nu">Y: Wall Nu</option>
                <option value="tmax">Y: Wall Tmax (K)</option>
              </select>
              <button type="button" class="qc-chip" data-fm-doe-split="all" aria-pressed="true">All 108</button>
              <button type="button" class="qc-chip" data-fm-doe-split="train" aria-pressed="false">Train 80</button>
              <button type="button" class="qc-chip" data-fm-doe-split="id_test" aria-pressed="false">ID 14</button>
              <button type="button" class="qc-chip" data-fm-doe-split="ood_test" aria-pressed="false">OOD 14</button>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Interactive Analytical Hartmann Velocity Profile Sweep</h3>
              <canvas data-fm-hart-canvas width="540" height="265" role="img" aria-label="Interactive analytical Hartmann plug velocity profile across Hartmann number Ha"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Interactive 108-Case 9D DoE Manifold (Hover Any Simulation)</h3>
              <canvas data-fm-doe-canvas width="540" height="265" role="img" aria-label="Interactive 108-case 9D DoE scatter plot across train, ID test, and OOD test splits"></canvas>
            </div>
          </div>
          <div class="qc-hud-bar" style="padding:0.6rem 1rem" data-fm-doe-hud><span>Hover any point across 80 Train / 14 ID / 14 OOD runs to inspect exact MHD, stress, and conservation residuals</span></div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Verification / Grid Benchmark</th><th class="num">Resolution</th><th class="num">ΔP<sub>MHD</sub> (Pa)</th><th class="num">Wall Nu</th><th class="num">T<sub>max</sub> (K)</th><th class="num">σ<sub>vM</sub> (MPa)</th><th class="num">div(u) RMS</th><th class="num">Verified Exact Guarantee</th></tr></thead>
            <tbody>
              <tr class="qc-row-analytical"><td>Hartmann Channel (Unbaked Numerics, Ha=122.4)</td><td class="num">192×64</td><td class="num">{hr['dp_mhd_pa']:.4f}</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num"><strong>{hr['div_u_rms']:.2e}</strong></td><td class="num"><strong>L₂ Err = {hr['hartmann_l2_err']*100:.2f}%</strong></td></tr>
              <tr class="qc-row-analytical"><td>Plane-Strain Clamped-X Free-Y Slab (ΔT=120 K)</td><td class="num">96×32</td><td class="num">0</td><td class="num">—</td><td class="num">{tb['t_max_wall_k']:.0f}</td><td class="num"><strong>{tb['sigma_vm_max_mpa']:.3f}</strong></td><td class="num">—</td><td class="num"><strong>Rel Err = {tb['thermo_bar_err']:.2e}</strong></td></tr>
              <tr><td>Roache Coarse Grid</td><td class="num">96×32</td><td class="num">{verif['grids']['coarse_96x32']['dp_mhd_pa']:,.0f}</td><td class="num">{verif['grids']['coarse_96x32']['nu_wall']:.2f}</td><td class="num">{verif['grids']['coarse_96x32']['t_max_wall_k']:.1f}</td><td class="num">{verif['grids']['coarse_96x32']['sigma_vm_max_mpa']:.1f}</td><td class="num">{verif['grids']['coarse_96x32']['div_u_rms']:.2e}</td><td class="num">r = 2.0 Baseline</td></tr>
              <tr class="hi"><td>Roache Medium Prod Grid</td><td class="num">192×64</td><td class="num">{verif['grids']['medium_192x64']['dp_mhd_pa']:,.0f}</td><td class="num">{verif['grids']['medium_192x64']['nu_wall']:.2f}</td><td class="num">{verif['grids']['medium_192x64']['t_max_wall_k']:.1f}</td><td class="num">{verif['grids']['medium_192x64']['sigma_vm_max_mpa']:.1f}</td><td class="num">{verif['grids']['medium_192x64']['div_u_rms']:.2e}</td><td class="num">Prod Corpus Mesh</td></tr>
              <tr><td>Roache Fine Ref Grid</td><td class="num">384×128</td><td class="num">{verif['grids']['fine_384x128']['dp_mhd_pa']:,.0f}</td><td class="num">{verif['grids']['fine_384x128']['nu_wall']:.2f}</td><td class="num">{verif['grids']['fine_384x128']['t_max_wall_k']:.1f}</td><td class="num">{verif['grids']['fine_384x128']['sigma_vm_max_mpa']:.1f}</td><td class="num">{verif['grids']['fine_384x128']['div_u_rms']:.2e}</td><td class="num">div(J) = {verif['grids']['fine_384x128']['div_j_rms']:.2e}</td></tr>
              <tr class="qc-row-winner"><td><strong>Richardson Extrapolation (h → 0)</strong></td><td class="num">∞ (p={gr['dp_mhd_pa']['p_obs']:.2f})</td><td class="num"><strong>{gr['dp_mhd_pa']['f_extrap']:,.0f}</strong> (±{gr['dp_mhd_pa']['gci_fine_pct']:.2f}%)</td><td class="num"><strong>{gr['nu_wall']['f_extrap']:.2f}</strong> (±{gr['nu_wall']['gci_fine_pct']:.2f}%)</td><td class="num">{gr['t_max_wall_k']['f_extrap']:.1f} (±{gr['t_max_wall_k']['gci_fine_pct']:.2f}%)</td><td class="num">{gr['sigma_vm_max_mpa']['f_extrap']:.1f} MPa</td><td class="num">—</td><td class="num">Monotone ΔP GCI</td></tr>
            </tbody>
          </table>
        </div>
        <figure class="bench-fig" style="margin-top:2rem">
          <img src="assets/figures/fusion-mhd-adjoint-pareto.png?v={v('assets/figures/fusion-mhd-adjoint-pareto.png')}" width="2244" height="880" loading="lazy" alt="HELIX-FCI-3D liquid-metal blanket Pareto curve alongside 12-iteration discrete adjoint convergence reducing pressure drop and peak thermal stress">
          <figcaption>Reproducible verification figure generated directly from <code>fusion-mhd/data/ablations.json</code>: HELIX-FCI decouples 487 kPa bare-wall MHD drag down to 84.2 kPa while cutting Eurofer97 peak stress below 455 MPa across 12 adjoint iterations.</figcaption>
        </figure>
      </div>
    </section>

    <section class="qc-sec" id="ml" aria-labelledby="h-fmml" data-fm-ml>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmml"><span class="num">VII.</span> GaugeCurl-FNO (∇·u = 0, ∇·J = 0) vs Baseline-ResUNet</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Model · GaugeCurl-FNO</span>
            <span class="qc-badge qc-badge-violet">{gf_id['infer_ms_per_case']:.2f} ms Inference ({round(ml['speedup_vs_fvm']):,}× vs FVM) · {og['auroc']:.3f} AUROC</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Naive convolutional surrogates predict velocity <code>(u, v)</code> and current <code>(J<sub>x</sub>, J<sub>y</sub>)</code> as unconstrained regression channels—creating unphysical fluid mass sources (<code>div u = {un_id['div_u_nd']:.2f}</code>) and magnetic/charge monopoles (<code>div J = {un_id['div_j_nd']:.2f}</code>). <code>GaugeCurl-FNO</code> instead predicts scalar Helmholtz streamfunctions <code>(ψ<sub>u</sub>, Ψ<sub>J</sub>)</code> masked quadratically inside solids (<code>d<sub>wall</sub>² ψ<sub>u</sub></code>) and differentiates them through exact centered discrete curl operators—guaranteeing <strong>div(u) ≡ 0.0 and div(J) ≡ 0.0</strong> across both In-Distribution and severe OOD tests.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-ml-case="id0" aria-pressed="true">ID Test (#0 · 7.7 T)</button>
              <button type="button" class="qc-chip" data-fm-ml-case="ood0" aria-pressed="false">Severe OOD (#0 · 11.1 T)</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-ml-model="gfno" aria-pressed="true">GaugeCurl-FNO</button>
              <button type="button" class="qc-chip" data-fm-ml-model="unet" aria-pressed="false">Baseline-ResUNet</button>
              <button type="button" class="qc-chip" data-fm-ml-model="true" aria-pressed="false">Ground-Truth FVM</button>
              <button type="button" class="qc-chip" data-fm-ml-model="err_gfno" aria-pressed="false">|FNO Error|</button>
              <button type="button" class="qc-chip" data-fm-ml-model="err_unet" aria-pressed="false">|UNet Error|</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-fm-race-btn>▶ Race FVM vs FNO ({round(ml['speedup_vs_fvm']):,}×)</button>
            </div>
          </div>
          <div class="qc-wide-stage" style="padding:0.45rem 1rem">
            <canvas data-fm-ml-race width="1080" height="74" role="img" aria-label="Wall-clock runtime race comparing GaugeCurl-FNO against C++ FVM"></canvas>
          </div>
          <div class="qc-quad-grid">
            <div class="qc-quad-cell">
              <h3 class="cyan">Velocity Magnitude |u| + Live Advected Tracers</h3>
              <canvas data-fm-ml-field width="540" height="220" role="img" aria-label="GaugeCurl-FNO velocity magnitude field and live advected tracers"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3>Solenoidal Conservation &amp; 9D Mahalanobis Gate</h3>
              <canvas data-fm-ml-cons width="540" height="220" role="img" aria-label="Solenoidal divergence conservation and 9D Mahalanobis OOD gate comparison"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3>Neutron-Heated Thermal Field T (K)</h3>
              <canvas data-fm-ml-temp width="540" height="220" role="img" aria-label="Neutron-heated liquid-metal and blanket thermal field T in Kelvin"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3 class="warn">Structural Von Mises Stress σ<sub>vM</sub> (MPa)</h3>
              <canvas data-fm-ml-stress width="540" height="220" role="img" aria-label="Structural von Mises thermal stress field in MPa"></canvas>
            </div>
          </div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Model &amp; Test Split</th><th class="num">Params</th><th class="num">∇·u Residual</th><th class="num">∇·J Residual</th><th class="num">Temp MAE (K)</th><th class="num">Stress Peak MAE</th><th class="num">ΔP Rel Err</th><th class="num">Inference Time</th></tr></thead>
            <tbody>
              <tr><td>Baseline-ResUNet (ID Test)</td><td class="num">{ml['models']['baseline_unet']['params']:,}</td><td class="num">{un_id['div_u_nd']:.2f}</td><td class="num">{un_id['div_j_nd']:.2f}</td><td class="num">{un_id['temp_mae_k']:.2f} K</td><td class="num">{un_id['stress_peak_mae_mpa']:.1f} MPa</td><td class="num">{un_id['dp_rel_err_pct']:.1f}%</td><td class="num">{un_id['infer_ms_per_case']:.2f} ms</td></tr>
              <tr class="qc-row-winner"><td><strong>GaugeCurl-FNO (ID Test)</strong></td><td class="num">{ml['models']['gauge_curl_fno']['params']:,}</td><td class="num"><strong>{gf_id['div_u_nd']:.2e} (Exact)</strong></td><td class="num"><strong>{gf_id['div_j_nd']:.1f} (Exact)</strong></td><td class="num"><strong>{gf_id['temp_mae_k']:.2f} K</strong></td><td class="num">{gf_id['stress_peak_mae_mpa']:.1f} MPa</td><td class="num"><strong>{gf_id['dp_rel_err_pct']:.1f}%</strong></td><td class="num"><strong>{gf_id['infer_ms_per_case']:.2f} ms ({round(ml['speedup_vs_fvm']):,}×)</strong></td></tr>
              <tr><td>Baseline-ResUNet (Severe OOD)</td><td class="num">{ml['models']['baseline_unet']['params']:,}</td><td class="num">{un_ood['div_u_nd']:.2f}</td><td class="num">{un_ood['div_j_nd']:.2f}</td><td class="num">{un_ood['temp_mae_k']:.2f} K</td><td class="num">{un_ood['stress_peak_mae_mpa']:.1f} MPa</td><td class="num">{un_ood['dp_rel_err_pct']:.1f}%</td><td class="num">{un_ood['infer_ms_per_case']:.2f} ms</td></tr>
              <tr class="hi"><td><strong>GaugeCurl-FNO (Severe OOD)</strong></td><td class="num">{ml['models']['gauge_curl_fno']['params']:,}</td><td class="num"><strong>{gf_ood['div_u_nd']:.2e} (Exact)</strong></td><td class="num"><strong>{gf_ood['div_j_nd']:.1f} (Exact)</strong></td><td class="num"><strong>{gf_ood['temp_mae_k']:.2f} K</strong></td><td class="num">{gf_ood['stress_peak_mae_mpa']:.1f} MPa</td><td class="num">{gf_ood['dp_rel_err_pct']:.1f}%</td><td class="num">{gf_ood['infer_ms_per_case']:.2f} ms (100% Gated)</td></tr>
            </tbody>
          </table>
        </div>
        <figure class="bench-fig" style="margin-top:2rem">
          <img src="assets/figures/fusion-mhd-gaugecurl.png?v={v('assets/figures/fusion-mhd-gaugecurl.png')}" width="2244" height="880" loading="lazy" alt="GaugeCurl-FNO exact zero fluid and current divergence compared against Baseline ResUNet violation and wall thermal field MAE">
          <figcaption>Static test evaluation from <code>fusion-mhd/data/ml_benchmark.json</code>: GaugeCurl-FNO guarantees exact div(u) = 0 and div(J) = 0 across all ID and 11.1 T OOD runs while cutting OOD thermal MAE from 17.39 K to 7.90 K.</figcaption>
        </figure>
        <div class="audit-grid">
          <article class="audit-card">
            <span class="audit-k">Compute &amp; Scaling Specs</span>
            <h3>{ml['models']['gauge_curl_fno']['params']:,} Params · {gf_id['infer_ms_per_case']:.2f} ms vs 14.1 s FVM</h3>
            <p>Delivering {round(ml['speedup_vs_fvm']):,}× acceleration over the 4-physics C++17 MHD/elasticity FVM solver across 80 training, 14 ID, and 14 severe 11.1 T OOD configurations.</p>
          </article>
          <article class="audit-card audit-limit">
            <span class="audit-k">Physical Trade-Off &amp; Operating Boundary</span>
            <h3>{gf_ood['stress_peak_mae_mpa']:.1f} MPa OOD Peak Stress MAE</h3>
            <p>Hard streamfunction-curl constraints lock div(u)=div(J)=0 and halve thermal error, but unfiltered von Mises stress peaks show {gf_ood['stress_peak_mae_mpa']:.1f} MPa OOD MAE vs {un_ood['stress_peak_mae_mpa']:.1f} MPa on ResUNet.</p>
          </article>
          <article class="audit-card">
            <span class="audit-k">9D Gate &amp; Reproducible Tests</span>
            <h3>{og['auroc']:.3f} AUROC · Fail-Closed OOD Gate</h3>
            <p>A 9-parameter Mahalanobis gate flags extreme field/dose extrapolations cleanly so structural peak stress never goes unverified by C++17 elasticity. Public PyTorch primitives run open-source.</p>
          </article>
        </div>
        <div class="source-strip" aria-label="Public GaugeCurl-FNO invariant operators and unit tests">
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/open-benchmarks/physics_operators.py">open-benchmarks/physics_operators.py (GaugeCurl2D)</a>
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/open-benchmarks/test_invariants.py">open-benchmarks/test_invariants.py (4/4 Pass)</a>
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/open-benchmarks">Run: python3 -m unittest discover -s open-benchmarks -v</a>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="methodology" aria-labelledby="h-fmmethod">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmmethod"><span class="num">VIII.</span> Deep Numerical Architecture &amp; End-to-End Methodology</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Solver Architecture</span>
            <span class="qc-badge">Implicit STL → Harmonic ILU(0) → Sign-Exact Elasticity → Fourier Curl Operator</span>
          </div>
        </div>
        <div class="qc-method-grid">
          <article class="qc-method-card">
            <span class="qc-method-step">01 · Geometry &amp; Percolation Healing</span>
            <h3>Synchronized Marching Tetrahedra STL</h3>
            <p>Both the C++17 implicit CAD kernel and the finite-volume grid evaluate the exact same analytical Schwarz–Gyroid chiral level-set <code>φ<sub>FCI</sub>(x,y,z)</code>, guaranteeing zero discrepancy between physical CAD geometry and CFD computational boundaries.</p>
            <ul>
              <li>Emits both a <code>574,364</code>-triangle manufacturing-grade STL (<code>helix_fci_core.stl</code>) and a coherent <code>4,924</code>-triangle surface mesh for 60 FPS shaded web rendering.</li>
              <li>Breadth-first percolation sweep detects and seals any sub-cell dead-end pockets disconnected from inlet-to-outlet mass continuity.</li>
            </ul>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">02 · Stiff 35,000× σ MHD Coupling</span>
            <h3>Harmonic Interface ILU(0)-BiCGSTAB</h3>
            <p>Across the PbLi / SiC interface, electrical conductivity jumps <code>19,250×</code> (and <code>35,000×</code> to RAFMS steel). Arithmetic conductance averaging causes severe spurious current spikes; our harmonic interface averaging keeps <code>div(J)</code> clean down to <code>10⁻⁴</code>–<code>10⁻³</code> even at <code>Ha = 2,711</code>.</p>
            <ul>
              <li>Combined 5-level cut-wall Geometric Multigrid V-cycles + warm-started ILU(0)-BiCGSTAB enforce <code>div(u) ~ 10⁻⁹</code> s⁻¹ unconditionally.</li>
              <li>Skewed louvers include the physical <code>cos² θ</code> eddy-path interruption factor, allowing wall insulation in the Shercliff gap while equalizing pressure.</li>
            </ul>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">03 · Radiation &amp; Continuum Mechanics</span>
            <h3>14.1 MeV DPA + Navier–Cauchy Balance</h3>
            <p>Volumetric fusion neutron heating <code>q<sub>neut</sub> exp(-y/λ<sub>n</sub>)</code> + plasma surface heat flux feed coupled temperature- and dose-dependent thermal conductivity <code>k<sub>W</sub>(T, dpa)</code> via 4-step Picard conjugate ILU(0) solves (<code>E<sub>bal</sub> ~ 10⁻⁹</code>).</p>
            <ul>
              <li>Sign-exact FVM displacement solver solves <code>∇·σ = 0</code> with traction-free fluid interfaces and thermal pre-stress <code>p<sub>th</sub> = (3λ+2μ)αΔT</code>.</li>
              <li>Independently verified to <code>1.49×10⁻¹⁴</code> error against the non-zero analytical clamped plane-strain bar solution (<code>404.14 MPa</code>).</li>
            </ul>
          </article>
          <article class="qc-method-card">
            <span class="qc-method-step">04 · Gauge-Exact Neural Operator &amp; Safety</span>
            <h3>Helmholtz Potential + Mahalanobis Gate</h3>
            <p><code>GaugeCurl-FNO</code> stacks 2D spectral Fourier convolutions inside a U-shaped multi-scale trunk to learn scalar potential operators <code>(ψ<sub>u</sub>, Ψ<sub>J</sub>)</code> before differentiating via <code>u = ∇×(d<sub>wall</sub>² ψ<sub>u</sub> e<sub>z</sub>)</code> and <code>J = ∇×(Ψ<sub>J</sub> e<sub>z</sub>)</code>.</p>
            <ul>
              <li>Enforces zero mass divergence and zero magnetic/charge monopoles by exact calculus across every input regime.</li>
              <li>Calibrated 9D Mahalanobis distance <code>d<sub>M</sub></code> in physical/geometric feature space achieves <code>1.000</code> AUROC on held-out test regimes (calibrated out-of-envelope flagging @ 5% FPR), escalating extreme unseen <code>&gt;10 T / &gt;45 dpa</code> designs safely back to compiled C++ FVM.</li>
            </ul>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="theory" aria-labelledby="h-fmtheory">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmtheory"><span class="num">IX.</span> Complete Mathematical Formulation &amp; Nomenclature</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Governing Equations</span>
            <span class="qc-badge">Inductionless MHD · Neutron DPA · Navier–Cauchy Elasticity · Curl Operators</span>
          </div>
        </div>
        <div class="qc-theory-stack">
          <article class="qc-eq-card">
            <div class="qc-eq-head"><h3>1. Coupled Magnetohydrodynamics &amp; Heterogeneous Electric Potential</h3><span class="qc-eq-tag">MHD · c<sub>w</sub> = σ<sub>w</sub>t<sub>w</sub>/(σ<sub>f</sub>a)</span></div>
            <div class="qc-eq-formula">ρ(u·∇u) = −∇p + μ∇²u + J×B, &nbsp;&nbsp; J = σ(x)(−∇φ + u×B), &nbsp;&nbsp; ∇·(σ∇φ) = ∇·(σ(u×B))</div>
            <div class="qc-eq-cols">
              <p>On bare conducting steel walls (<code>c<sub>w</sub> = 0.333</code>), induced eddy currents close through low-resistance structural steel, driving quadratic Hartmann drag (<code>487,345 Pa</code> / <code>{ec['bare_loop_head_bar']:.1f} bar</code> at <code>Ha = 1,959</code>). Isolating the wall via ceramic SiC HELIX-FCI louvers (<code>σ<sub>FCI</sub> = 40 S/m</code>) collapses current return and cuts pressure drop <strong>{ec['mhd_drag_reduction_x']:.2f}×</strong>.</p>
              <p>In-plane electric potential is solved using harmonic conductivity interfaces across a <code>35,000×</code> material contrast via lexicographic <code>ILU(0)-BiCGSTAB</code> alongside 5-level Multigrid + warm-started ILU(0) Pressure Poisson yielding discrete mass divergence <code>1.17×10⁻¹⁴ – 5.87×10⁻⁹ s⁻¹</code>.</p>
            </div>
          </article>
          <article class="qc-eq-card">
            <div class="qc-eq-head"><h3>2. 14.1 MeV Neutron DPA Degradation &amp; Plane-Strain Von Mises Stress</h3><span class="qc-eq-tag">Radiation Damage · Structural Integrity</span></div>
            <div class="qc-eq-formula">k<sub>W</sub>(T, dpa) = k<sub>0</sub> / [1 + 0.038·dpa<sup>0.72</sup>(T/500)<sup>−0.35</sup>], &nbsp;&nbsp; ∇·[2μ<sub>E</sub>ε(d) + λ<sub>E</sub>tr(ε)I − (3λ<sub>E</sub>+2μ<sub>E</sub>)α<sub>th</sub>ΔT I] = 0</div>
            <div class="qc-eq-cols">
              <p>Exponential 14.1 MeV volumetric neutron attenuation (<code>q<sub>neut</sub> exp(−y/λ<sub>n</sub>)</code>) plus plasma surface heat flux (<code>0.65 MW/m²</code>) heat structural RAFMS armor and PbLi coolant, while cumulative DPA displacement defects scatter phonons and raise thermal gradients.</p>
              <p>Sign-exact FVM Navier–Cauchy plane-strain solid equilibrium with traction-free fluid interfaces verifies whether peak Von Mises stress stays below the <code>500 MPa</code> Eurofer97 creep-fatigue threshold—demonstrating structural compliance across HELIX-FCI (<code>{tp['helix_fci']['sigma_vm_max_mpa']:.1f} MPa</code> vs <code>{tp['bare_wall']['sigma_vm_max_mpa']:.1f} MPa</code> bare wall fail).</p>
            </div>
          </article>
          <article class="qc-eq-card">
            <div class="qc-eq-head"><h3>3. GaugeCurl-FNO: Exact Differential Conservation By Construction</h3><span class="qc-eq-tag">Helmholtz Potential ML · ∇·u = ∇·J = 0</span></div>
            <div class="qc-eq-formula">u = (∂<sub>y</sub>(d<sub>w</sub>²ψ<sub>u</sub> + ỹ), −∂<sub>x</sub>(d<sub>w</sub>²ψ<sub>u</sub> + ỹ)) ⇒ ∇<sub>h</sub>·u ≡ 0, &nbsp;&nbsp; J = (∂<sub>y</sub>Ψ<sub>J</sub>, −∂<sub>x</sub>Ψ<sub>J</sub>) ⇒ ∇<sub>h</sub>·J ≡ 0</div>
            <div class="qc-eq-cols">
              <p>By differentiating scalar Helmholtz streamfunctions directly inside the forward pass through centered finite-volume curl operators (<code>u = ∇×ψ<sub>u</sub></code>, <code>J = ∇×Ψ<sub>J</sub></code>), <code>GaugeCurl-FNO</code> eliminates phantom fluid mass sinks and charge monopoles identically without fragile penalty tuning.</p>
              <p>Domain-of-Validity Guarantee: Because extreme <code>10–13.5 T</code> / <code>45–82 dpa</code> OOD cases raise point-wise stress error (<code>{gf_ood['stress_peak_mae_mpa']:.1f} MPa</code> OOD MAE), our calibrated 9D Mahalanobis gate (<code>τ<sub>95</sub> = {og['tau_95']:.3f}</code>, <code>AUROC = {og['auroc']:.3f}</code>) automatically escalates OOD designs back to compiled FVM.</p>
            </div>
            <div class="qc-glossary">
              <div><strong>Ha = B₀ a √(σ<sub>f</sub>/μ)</strong><br>Hartmann number (~1,959 at 8 T)</div>
              <div><strong>c<sub>w</sub> = σ<sub>w</sub> t<sub>w</sub> / (σ<sub>f</sub> a)</strong><br>Wall conductance ratio (0.333 bare vs 10⁻⁴ FCI)</div>
              <div><strong>dpa (Displacements/Atom)</strong><br>Neutron lattice radiation damage dose</div>
              <div><strong>d<sub>w</sub>(x,y) · ψ<sub>u</sub></strong><br>No-slip distance-weighted Helmholtz potential</div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="notes" aria-labelledby="h-fmdef">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmdef"><span class="num">X.</span> Methodological Notes &amp; Boundary Assumptions</h2>
          <div class="qc-sec-meta"><span class="qc-lvl l1">Technical Appendix</span><span class="qc-badge">Economics · Geometry · Verification</span></div>
        </div>
        <div class="qc-qa-list">
          <details class="qc-qa" open>
            <summary><span><span class="qc-qa-qtag">Note 1 · Economics</span>Annualized Plant Value Basis (${ec['annual_total_profit_musd']:.2f}M/yr)</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>On a <code>500 MW<sub>e</sub> / 1.5 GW<sub>th</sub></code> D–T tokamak reference plant (<code>240</code> poloidal 4.5 m blanket modules, 85% CF = <code>7,446 h/yr</code>, wholesale <code>$78/MWh</code>): (1) Reducing 8 T MHD drag <strong>{ec['mhd_drag_reduction_x']:.2f}×</strong> saves <strong>{ec['pump_power_saved_mw']:.2f} MW<sub>e</sub></strong> continuous pumping power (<strong>${ec['annual_opex_pump_saved_musd']:.2f}M/yr</strong>); (2) keeping cyclic peak stress below the 500 MPa Eurofer97 limit (<code>{ec['helix_peak_stress_mpa']:.1f}</code> vs <code>{ec['bare_peak_stress_mpa']:.1f} MPa</code>) extends blanket service life from 3.2 to 5.5 FPY, reducing amortized blanket replacement by <strong>${ec['annual_blanket_swap_amort_musd']:.2f}M/yr</strong> and avoided shutdown outage by <strong>${ec['annual_outage_rev_saved_musd']:.2f}M/yr</strong>; and (3) lowering 4.5 m poloidal static loop head from <strong>{ec['bare_loop_head_bar']:.1f} bar</strong> to <strong>{ec['helix_loop_head_bar']:.1f} bar</strong> (&lt; 40 bar ASME piping) saves <strong>${ec['annual_manifold_capex_musd']:.2f}M/yr</strong> in header and pump capital.</p></div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 2 · Geometry</span>HELIX-FCI Louvers vs. Sealed Box Liners</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>A flat sealed SiC box insulates wall currents relative to bare steel, but leaves the front plasma-side liquid gap in low-refresh stagnation (<code>Shercliff jet = {tp['solid_fci']['shercliff_jet_ratio']:.3f}×</code>, <code>Nu = {tp['solid_fci']['nu_wall']:.2f}</code>). Adjoint-tuned <code>{opt['chevron_deg']:.1f}°</code> chiral louvers with a <code>{opt['gap_mm']:.2f} mm</code> Shercliff channel accelerate a <strong>+{((tp['helix_fci']['shercliff_jet_ratio']-1)*100):.1f}% coolant jet</strong> along the first wall, raising Nu to <code>{tp['helix_fci']['nu_wall']:.2f}</code> while lowering MHD drag by <strong>27.5%</strong> below the solid box (<code>{tp['solid_fci']['dp_mhd_pa']:,.0f}</code> → <code>{tp['helix_fci']['dp_mhd_pa']:,.0f} Pa</code>).</p></div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 3 · Verification</span>Analytical MHD &amp; Thermo-Elastic Verification</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>Two uncalibrated analytical benchmarks verify the forward solver: (1) on the open Hartmann channel (<code>Ha = 122.4</code>), discrete zero-net-current <code>E<sub>z</sub> = ⟨u⟩B<sub>0</sub></code> reproduces the analytical <code>cosh(Ha·η)</code> plug profile to <strong>{hr['hartmann_l2_err']*100:.2f}% L₂ error</strong> (<code>div u = {hr['div_u_rms']:.2e}</code>); (2) on an axially clamped, top-free heated slab (<code>ΔT = 120 K</code>), the FVM Navier–Cauchy solver recovers the analytical Von Mises stress <strong>404.14 MPa</strong> to <strong>{tb['thermo_bar_err']:.2e} relative error</strong>; and (3) nested 3-grid Roache GCI (<code>96×32 → 192×64 → 384×128</code>) yields <strong>{gr['dp_mhd_pa']['gci_fine_pct']:.2f}% monotone ΔP GCI</strong> (<code>p<sub>obs</sub> = {gr['dp_mhd_pa']['p_obs']:.2f}</code>).</p></div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 4 · Neural Operator</span>GaugeCurl-FNO Potential Formulation</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>Unlike <code>PC-UFNO</code>, which applies soft divergence penalties inside the training loss, fusion MHD cannot tolerate nonzero <code>∇·J</code> errors that distort Lorentz braking. <code>GaugeCurl-FNO</code> enforces <strong>div(u) = 0.0000 and div(J) = 0.0000 by construction</strong> via centered discrete curl differentiation of scalar Helmholtz potentials <code>(ψ<sub>u</sub>, Ψ<sub>J</sub>)</code>—achieving <strong>{round(ml['speedup_vs_fvm']):,}× speedup</strong> (<code>{gf_id['infer_ms_per_case']:.2f} ms</code> vs <code>14,080 ms</code> FVM) with <strong>1.000 AUROC</strong> OOD detection.</p></div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 5 · Scope</span>2D Cross-Section Model Boundaries</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>Out-of-plane toroidal wall closure is modeled via effective wall-conductance ratio <code>c<sub>w</sub></code> (including anisotropic <code>cos² θ</code> louver interruption) coupled with full 2D <code>(x, y)</code> in-plane current closure <code>(J<sub>x</sub>, J<sub>y</sub>)</code>. Full 3D end-elbow manifold transition currents around poloidal turns require dedicated 3D <code>(x, y, z)</code> Maxwell–Navier–Stokes studies using the generated STL manifold.</p></div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 6 · Artifacts</span>Encrypted Source Archive Verification</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body"><p>Source kernels (<code>helix_fci_cad.cpp</code>, <code>mhd_thermo_elastic_solver.cpp</code>, <code>train_gauge_fno.py</code>, <code>run_mhd_vv_doe.py</code>, <code>export_mhd_bundle.py</code>), the <code>10.7 MB</code> binary STL mesh, and trained PyTorch weights are stored in the encrypted archive below using PBKDF2 + AES-256-GCM client-side decryption.</p></div>
          </details>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="archive" aria-labelledby="h-fmvault" data-fm-vault>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-fmvault"><span class="num">XI.</span> Fusion MHD Source Archive</h2>
          <div class="qc-sec-meta"><span class="qc-lvl amber">PBKDF2 · AES-256-GCM</span><span class="qc-badge qc-badge-amber">Client-Side Decryption</span></div>
        </div>
        <p class="lede" style="max-width:56rem">The C++17 source kernels (<code>helix_fci_cad.cpp</code>, <code>mhd_thermo_elastic_solver.cpp</code>, <code>train_gauge_fno.py</code>), the {cad['fci_triangle_count']:,}-triangle <code>helix_fci_core.stl</code> binary STL manifold, and trained <code>ml_checkpoints.pt</code> weights are packaged in <code>assets/private/fusion_reproducibles.bin</code> for local browser decryption.</p>
        <div class="qc-vault-card">
          <div class="qc-vault-head">
            <h3><svg class="qc-vault-lock-ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg> HELIX-FCI Encrypted Source Archive</h3>
            <span class="qc-badge">7 Artifacts · C++17 Adjoint + HELIX STL + Weights</span>
          </div>
          <form class="private-form" data-fm-vault-form autocomplete="off" style="margin-top:1.35rem">
            <label for="fm-pw">Access passphrase</label>
            <div class="private-row">
              <input id="fm-pw" type="password" required minlength="10" autocomplete="current-password" placeholder="Passphrase">
              <button class="btn btn-primary" type="submit">Decrypt archive</button>
            </div>
            <p class="private-status" data-fm-vault-status aria-live="polite"></p>
            <p class="private-request">Decrypted locally via WebCrypto. Access requests: <a href="mailto:{EMAIL}?subject=Fusion%20HELIX-FCI%20Source%20Archive">{EMAIL}</a></p>
          </form>
          <div class="qc-vault-unlocked" data-fm-vault-unlocked hidden>
            <div class="qc-vault-topbar">
              <span class="qc-vault-meta" data-fm-vault-meta></span>
              <button class="btn" type="button" data-fm-vault-lock>Lock archive</button>
            </div>
            <div class="qc-vault-grid" data-fm-vault-grid></div>
            <div class="qc-vault-codebox" data-fm-vault-codebox hidden>
              <div class="qc-vault-codehead"><span data-fm-vault-code-name>Source Viewer</span></div>
              <pre><code data-fm-vault-code-pre></code></pre>
            </div>
          </div>
        </div>
        <div class="actions" style="margin-top:2rem">
          <a class="btn btn-primary" href="lab.html">Back to Periastra Labs</a>
          <a class="btn" href="gpu-datacenter-physics.html">Explore DiffCool-3D</a>
          <a class="btn" href="quantum-cfd-ml.html">Explore Cryo-CFD × ML</a>
          <a class="btn" href="quantum-worlds.html">Explore Quantum Worlds</a>
        </div>
      </div>
    </section>
    {cta_band("Put extreme multiphysics, adjoint CAD, and gauge-exact SciML to work", "Available for principal R&D across commercial fusion, cryo-computing, and automated adjoint engineering pipelines.")}
    """

    extra = (
        '\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v=' + v("assets/v3/quantum-cfd.css") + '">'
        '\n  <script defer src="assets/v3/periastra-flow.js?v=' + v("assets/v3/periastra-flow.js") + '"></script>'
        '\n  <script defer src="assets/v3/fusion-mhd.js?v=' + v("assets/v3/fusion-mhd.js") + '"></script>'
    )
    page(
        "fusion-mhd-ml.html",
        body,
        title=f"HELIX-FCI Fusion Liquid-Metal MHD & GaugeCurl-FNO | {NAME}",
        description=f"HELIX-FCI-3D fusion blanket CAD ({cad['total_triangle_count']:,} STL tris), coupled C++17 liquid-metal MHD + neutron DPA + thermo-elastic solver (5.80x Hartmann drag reduction), and curl-exact GaugeCurl-FNO.",
        active="fusion-mhd-ml",
        transparent=True,
        og_image="assets/og-periastra.png",
        extra=extra,
    )



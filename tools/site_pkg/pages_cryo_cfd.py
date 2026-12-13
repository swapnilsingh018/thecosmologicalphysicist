from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar

def build_quantum_cfd_ml():
    cad = json.loads((ROOT / "quantum-cfd/data/cad_metrics.json").read_text("utf8"))
    gci = json.loads((ROOT / "quantum-cfd/data/verification_gci.json").read_text("utf8"))
    ab = json.loads((ROOT / "quantum-cfd/data/ablations.json").read_text("utf8"))
    ml = json.loads((ROOT / "quantum-cfd/data/ml_benchmark.json").read_text("utf8"))

    tp = ab["topology_pareto"]
    gr = gci["roache_gci"]
    po = gci["poiseuille_check"]
    fine = gci["grids"]["fine_384x128"]
    fno_id = ml["models"]["pc_ufno"]["id_test"]
    unet_id = ml["models"]["baseline_unet"]["id_test"]
    fno_ood = ml["models"]["pc_ufno"]["ood_test"]
    unet_ood = ml["models"]["baseline_unet"]["ood_test"]
    og = ml["ood_trust_gate"]

    tsweep_rows = "".join(
        f"<tr><td>{r['t_in_k']:.0f} K</td>"
        f"<td class='num'>{r['quantum_on']['t_max_solid_k']:.2f} K</td>"
        f"<td class='num'>{r['quantum_off']['t_max_solid_k']:.2f} K</td>"
        f"<td class='num'><strong>{r['quantum_on']['dt_kapitza_max_k']:.2f} K</strong></td>"
        f"<td class='num'>{r['quantum_on']['mean_ks_eff']:.1f} / {r['quantum_off']['mean_ks_eff']:.1f}</td>"
        f"<td class='num'>{r['quantum_on']['debye_cv_ratio_in']*100:.2f}%</td>"
        f"<td class='num'><strong>{r['quantum_off']['tau90_classical_s']/max(r['quantum_on']['tau90_debye_s'],1e-4):.2f}×</strong></td></tr>"
        for r in ab["cryo_quantum_vs_classical_sweep"]
    )
    rsweep_rows = "".join(
        f"<tr><td>Re {r['re_target']:.0f}</td>"
        f"<td class='num'>{r['u_in_mean_ms']*1e3:.2f} mm/s</td>"
        f"<td class='num'>{r['dp_pa']:.4f} Pa</td>"
        f"<td class='num'>{r['nu_bulk']:.1f}</td>"
        f"<td class='num'>{r['pec']:.2f}</td>"
        f"<td class='num'><strong>{r['strouhal_peak']:.4f}</strong></td>"
        f"<td class='num'>{r['vel_osc_amp']*100:.2f}%</td></tr>"
        for r in ab["reynolds_sweep"]
    )

    anchors = (
        '<li><a href="#pipeline">Pipeline</a></li>'
        '<li><a href="#cad">3D CAD</a></li>'
        '<li><a href="#cfd">NS + Kapitza</a></li>'
        '<li><a href="#quantum-bridge">18K &amp; Wakes</a></li>'
        '<li><a href="#validation">GCI</a></li>'
        '<li><a href="#sciml">PC-UFNO</a></li>'
        '<li><a href="#methodology">Methodology</a></li>'
        '<li><a href="#theory">Theory</a></li>'
        '<li><a href="#notes">Notes</a></li>'
        '<li><a href="#archive">Archive</a></li>'
    )

    body = f"""
    <section class="qc-hero">
      <canvas class="qc-hero-canvas" data-qcfd-hero aria-hidden="true"></canvas>
      <div class="wrap qc-hero-grid">
        <div>
          <p class="qc-kicker">18 K Cryogenic Phonon Transport · Automated CAD · PC-UFNO</p>
          <h1>Cryo-TPMS CFD × Neural Operators</h1>
          <p class="lede">End-to-end C++17 automated geometry pipeline synthesizing a 160,804-triangle Helical Gyroid–Tesla cold plate, solving conservative 5-level Multigrid Navier–Stokes + Debye–Casimir–Kapitza conjugate transport across 156 verified simulations, and training a conservation-enforced PyTorch PC-UFNO 509× faster than FVM.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#cfd">Inspect Flow &amp; Kapitza</a>
            <a class="btn" href="#theory">Read Theory</a>
            <a class="btn" href="quantum-worlds.html">Open Quantum Worlds</a>
          </div>
        </div>
        <aside class="qc-hero-card" aria-label="Verified computational benchmarks">
          <dl>
            <div><dt>Fine-Grid div RMS (384×128)</dt><dd>{fine['div_rms']:.2e} s⁻¹</dd></div>
            <div><dt>Roache ΔP GCI (p={gr['dp_pa']['p_obs']:.2f})</dt><dd>{gr['dp_pa']['gci_fine_pct']:.2f}%</dd></div>
            <div><dt>PC-UFNO Enth Error (ID)</dt><dd>{fno_id['enth_err_pct']:.2f}% vs {unet_id['enth_err_pct']:.1f}%</dd></div>
            <div><dt>PC-UFNO Inference &amp; Gate</dt><dd>{fno_id['infer_ms_per_case']:.1f} ms · {og['auroc']:.3f} AUROC</dd></div>
          </dl>
        </aside>
      </div>
    </section>
    {_quantum_portal_bar("cfd", anchors)}

    <section class="model-spec-box" aria-label="Model specification, verification and explicit physical limitations">
      <div class="wrap">
        <div class="model-spec-head">
          <h2>Model Specification, Verification &amp; Validity Boundaries</h2>
          <span>Open-Source Computational Benchmark · C++17 FVM + PyTorch PC-UFNO</span>
        </div>
        <dl class="model-spec-grid">
          <div><dt>Governing Equations</dt><dd><strong>2D incompressible Navier–Stokes</strong> on STL-sliced gyroid mid-plane coupled to solid–fluid heat transport with Debye C<sub>v</sub>(T) ∝ (T/Θ<sub>D</sub>)³ and Kapitza jump q″ = ΔT / R<sub>K</sub>(T).</dd></div>
          <div><dt>Discretization &amp; Grid</dt><dd>5-level geometric multigrid FVM up to <strong>384 × 128</strong> cells; STL geometry extracted from 160,804-triangle implicit CAD surface; 156 verified DoE runs.</dd></div>
          <div><dt>Verified Proof</dt><dd>Fine-grid div RMS <strong>{fine['div_rms']:.2e} s⁻¹</strong>; Poiseuille energy residual <strong>{po['energy_bal_err']:.2e}</strong>; Roache ΔP GCI <strong>{gr['dp_pa']['gci_fine_pct']:.2f}%</strong>; PC-UFNO enthalpy residual {fno_id['enth_err_pct']:.2f}%.</dd></div>
          <div><dt>Explicit Limitations</dt><dd>Single-phase laminar gaseous He (<strong>18–100 K, Re ≤ 600</strong>); 2D mid-plane channel slice. Two-phase boiling, radiative transfer, and physical cryostat testing are outside model scope.</dd></div>
        </dl>
      </div>
    </section>

    <section class="qc-sec" id="pipeline" aria-labelledby="h-pipe" data-pipe-explorer>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-pipe"><span class="num">I.</span> Automated CAD-to-ML Execution Pipeline</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Workflow · Overview</span>
            <span class="qc-badge qc-badge-emerald">C++17 Implicit Geometry &amp; PyTorch</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Conventional industrial CFD stalls between CAD boolean repairs, brittle hexahedral meshing, and classical continuity assumptions that break below 40 K. Click any stage below to trace how geometry flows autonomously into verified Navier–Stokes + Quantum Kapitza tensors and conservation-constrained neural operators.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-pipe-btn="0" aria-pressed="true">1 · Implicit CAD STL</button>
              <button type="button" class="qc-chip" data-pipe-btn="1" aria-pressed="false">2 · SDF &amp; BFS Healing</button>
              <button type="button" class="qc-chip" data-pipe-btn="2" aria-pressed="false">3 · Multigrid NS</button>
              <button type="button" class="qc-chip" data-pipe-btn="3" aria-pressed="false">4 · Quantum Energy</button>
              <button type="button" class="qc-chip" data-pipe-btn="4" aria-pressed="false">5 · PC-UFNO &amp; Gate</button>
            </div>
          </div>
          <div class="qc-pipe-stage">
            <canvas data-pipe-canvas width="1120" height="148" role="img" aria-label="Animated 5-stage CAD to CFD to Quantum ML workflow diagram"></canvas>
          </div>
          <div class="qc-pipe-detail">
            <div>
              <h3 data-pipe-title>Stage 1 · Implicit CAD &amp; Watertight STL Triangulation</h3>
              <p data-pipe-desc></p>
            </div>
            <ul class="qc-spec-list">
              <li data-pipe-s1><strong>Implementation</strong></li>
              <li data-pipe-s2><strong>Verified Metric</strong></li>
              <li data-pipe-s3><strong>Physics-ML Advantage</strong></li>
            </ul>
          </div>
        </div>
        <div class="qc-intuition">
          <span class="qc-intuition-k">Method Summary</span>
          <p>Parametric signed-distance manifolds compile directly into watertight triangulations, finite-volume conservation equations, and physics-gated neural operators without manual mesh repair or low-temperature Fourier simplifications.</p>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="cad" aria-labelledby="h-cad" data-cad-viewer>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-cad"><span class="num">II.</span> Parametric 3D Helical Gyroid–Tesla CAD Pipeline</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Geometry · Implicit CAD</span>
            <span class="qc-badge">Marching Tetrahedra · {cad['triangle_count']:,} Watertight STL Triangles</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Our C++17 generator evaluates an axially graded Gyroid–Schwarz-D–Tesla implicit manifold directly into binary STL meshes and CFD distance fields. Compared against Uniform Gyroid at Re = 600, axial chiral grading cuts ΔP by 8.27× (1.778 → 0.215 Pa) while lifting Nusselt +42.3% over Straight Pins and Pareto PEC +25.6% over Uniform Gyroid.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-cad-topo="graded_gyroid_tesla" aria-pressed="true">Graded Gyroid–Tesla (Ours)</button>
              <button type="button" class="qc-chip" data-cad-topo="uniform_gyroid" aria-pressed="false">Uniform Gyroid</button>
              <button type="button" class="qc-chip" data-cad-topo="straight_pins" aria-pressed="false">Straight Pins Baseline</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-cad-toggle="spin" aria-pressed="true">Auto-Orbit</button>
              <button type="button" class="qc-chip" data-cad-toggle="slice" aria-pressed="true">Z-Slice Plane</button>
              <button type="button" class="qc-chip" data-cad-toggle="color" aria-pressed="true">Hotspot Grade Tint</button>
            </div>
          </div>
          <div class="qc-split">
            <div class="qc-stage grab">
              <canvas data-cad-canvas width="680" height="380" role="img" aria-label="Interactive 3D STL CAD geometry orbit viewer"></canvas>
              <div class="qc-hud-bar"><span><strong>Drag canvas</strong> to orbit real sampled STL facets</span><span>3D Manifold: 36 × 12 × 4 mm</span></div>
            </div>
            <div class="qc-panel">
              <dl class="qc-kpi-grid">
                <div><dt>STL Triangles</dt><dd data-kpi="tris">{cad['triangle_count']:,}</dd></div>
                <div><dt>2D / 3D Porosity</dt><dd data-kpi="poro">{tp['graded_gyroid_tesla']['porosity']:.4f}</dd></div>
                <div><dt>Surface-to-Volume S/V</dt><dd data-kpi="sv">{cad['surface_area_to_volume_m_inv']:.1f} m⁻¹</dd></div>
                <div><dt>Hydraulic Diameter D<sub>h</sub></dt><dd data-kpi="dh">{cad['hydraulic_diameter_mm']:.3f} mm</dd></div>
                <div><dt>Pressure Drop ΔP</dt><dd data-kpi="dp">{tp['graded_gyroid_tesla']['dp_pa']:.3f} Pa</dd></div>
                <div><dt>Nusselt &amp; PEC</dt><dd data-kpi="nu">{tp['graded_gyroid_tesla']['nu_bulk']:.2f} (PEC {tp['graded_gyroid_tesla']['pec']:.1f})</dd></div>
              </dl>
              <p class="qc-note"><b>Topological Verification:</b> Marching Tetrahedra yields mean triangle aspect quality {cad['mean_triangle_quality']:.4f} (min {cad['min_triangle_quality']:.4f}) with wetted surface {cad['wetted_surface_area_mm2']:.1f} mm² and automatic inlet-to-outlet BFS percolation healing.</p>
            </div>
          </div>
          <div class="qc-profile-strip">
            <canvas data-cad-poro-chart width="680" height="118" role="img" aria-label="Streamwise open porosity profile across Straight Pins, Uniform Gyroid, and Graded Gyroid-Tesla"></canvas>
          </div>
        </div>
        <div class="qc-intuition">
          <span class="qc-intuition-k">Grading Trade-Off</span>
          <p><strong>Why grade porosity along the channel?</strong> Uniform Gyroids maximize wetted area (Nu = 149.6) at the cost of high pumping pressure (1.778 Pa), whereas Straight Pins minimize drag (0.017 Pa) while leaving thick thermal boundary layers over the heated wall (Nu = 68.7). Higher upstream porosity with progressive downstream Schwarz-D shear ribs concentrates mixing over the hotspot.</p>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Topology Variant (Re = 600, T<sub>in</sub> = 22 K)</th><th class="num">2D Porosity φ</th><th class="num">ΔP (Pa)</th><th class="num">Nu<sub>bulk</sub></th><th class="num">PEC = Nu/f<sup>1/3</sup></th><th class="num">T<sub>max,solid</sub></th><th class="num">ΔT<sub>K,max</sub></th><th class="num">div RMS</th></tr></thead>
            <tbody>
              <tr><td>Straight Pins Baseline</td><td class="num">{tp['straight_pins']['porosity']:.4f}</td><td class="num">{tp['straight_pins']['dp_pa']:.4f}</td><td class="num">{tp['straight_pins']['nu_bulk']:.2f}</td><td class="num">{tp['straight_pins']['pec']:.2f}</td><td class="num">{tp['straight_pins']['t_max_solid_k']:.2f} K</td><td class="num">{tp['straight_pins']['dt_kapitza_max_k']:.2f} K</td><td class="num">{tp['straight_pins']['div_rms']:.2e}</td></tr>
              <tr><td>Uniform Gyroid</td><td class="num">{tp['uniform_gyroid']['porosity']:.4f}</td><td class="num">{tp['uniform_gyroid']['dp_pa']:.4f}</td><td class="num">{tp['uniform_gyroid']['nu_bulk']:.2f}</td><td class="num">{tp['uniform_gyroid']['pec']:.2f}</td><td class="num">{tp['uniform_gyroid']['t_max_solid_k']:.2f} K</td><td class="num">{tp['uniform_gyroid']['dt_kapitza_max_k']:.2f} K</td><td class="num">{tp['uniform_gyroid']['div_rms']:.2e}</td></tr>
              <tr class="qc-row-winner"><td><strong>Graded Gyroid–Tesla</strong> <span class="qc-pill-win">Optimal</span></td><td class="num"><strong>{tp['graded_gyroid_tesla']['porosity']:.4f}</strong></td><td class="num"><strong>{tp['graded_gyroid_tesla']['dp_pa']:.4f}</strong> (8.27× ↓)</td><td class="num"><strong>{tp['graded_gyroid_tesla']['nu_bulk']:.2f}</strong> (+42.3% ↑)</td><td class="num"><strong>{tp['graded_gyroid_tesla']['pec']:.2f}</strong> (+25.6% ↑)</td><td class="num"><strong>{tp['graded_gyroid_tesla']['t_max_solid_k']:.2f} K</strong></td><td class="num"><strong>{tp['graded_gyroid_tesla']['dt_kapitza_max_k']:.2f} K</strong></td><td class="num">{tp['graded_gyroid_tesla']['div_rms']:.2e}</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="cfd" aria-labelledby="h-cfd" data-cfd-explorer>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-cfd"><span class="num">III.</span> Coupled Multigrid Navier–Stokes &amp; Quantum Kapitza Field Explorer</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Solvers · Conjugate FVM</span>
            <span class="qc-badge">Pressurized Helium 1 MPa · 5-Level Multigrid + ILU(0)-BiCGSTAB</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Hover any coordinate to probe exact FVM fields solved with TVD Van-Leer advection, variable helium properties μ(T), k<sub>f</sub>(T), Casimir phonon conductivity suppression, and discontinuous DMM Kapitza interfacial boundary resistance.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-cfd-case="graded_tesla" aria-pressed="true">Graded Gyroid–Tesla (Quantum ON)</button>
              <button type="button" class="qc-chip" data-cfd-case="classical_off" aria-pressed="false">Quantum OFF (Classical Fourier)</button>
              <button type="button" class="qc-chip" data-cfd-case="uniform_gyroid" aria-pressed="false">Uniform Gyroid</button>
              <button type="button" class="qc-chip" data-cfd-case="straight_pins" aria-pressed="false">Straight Pins</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-cfd-layer="T" aria-pressed="true">Temperature T (K)</button>
              <button type="button" class="qc-chip" data-cfd-layer="speed" aria-pressed="false">Speed |u|</button>
              <button type="button" class="qc-chip" data-cfd-layer="vort" aria-pressed="false">Vorticity ω<sub>z</sub></button>
              <button type="button" class="qc-chip" data-cfd-layer="p" aria-pressed="false">Pressure p</button>
              <button type="button" class="qc-chip" data-cfd-stream aria-pressed="true">Live Tracers</button>
            </div>
          </div>
          <div class="qc-split">
            <div class="qc-stage">
              <canvas data-cfd-canvas width="760" height="290" role="img" aria-label="Interactive Navier-Stokes flow and temperature field visualizer"></canvas>
              <div class="qc-hud-bar" data-cfd-hud><span>Move pointer across flow field to sample exact physics values</span></div>
            </div>
            <div class="qc-panel">
              <dl class="qc-kpi-grid">
                <div><dt>Peak Solid T<sub>max</sub></dt><dd data-kpi="tmax">{tp['graded_gyroid_tesla']['t_max_solid_k']:.2f} K</dd></div>
                <div><dt>Max Kapitza Jump ΔT<sub>K</sub></dt><dd data-kpi="dtk">{tp['graded_gyroid_tesla']['dt_kapitza_max_k']:.2f} K</dd></div>
                <div><dt>Pressure Drop ΔP</dt><dd data-kpi="dp">{tp['graded_gyroid_tesla']['dp_pa']:.4f} Pa</dd></div>
                <div><dt>Nusselt &amp; PEC</dt><dd data-kpi="nu">{tp['graded_gyroid_tesla']['nu_bulk']:.2f}</dd></div>
                <div><dt>Discrete div RMS</dt><dd data-kpi="div">{tp['graded_gyroid_tesla']['div_rms']:.2e}</dd></div>
                <div><dt>First-Law Error</dt><dd data-kpi="ebal">{tp['graded_gyroid_tesla']['energy_bal_err']:.2e}</dd></div>
              </dl>
              <p class="qc-note"><b>Pareto Finding:</b> Classical Fourier CFD (R<sub>K</sub> = 0, no Casimir scattering) under-predicts solid T<sub>max</sub> at 22 K ({tp['graded_gyroid_tesla_classical']['t_max_solid_k']:.2f} K vs {tp['graded_gyroid_tesla']['t_max_solid_k']:.2f} K) and misses the +{tp['graded_gyroid_tesla']['dt_kapitza_max_k']:.2f} K solid–fluid Kapitza boundary jump.</p>
            </div>
          </div>
          <div class="qc-profile-strip">
            <canvas data-cfd-profile width="760" height="128" role="img" aria-label="Live spanwise temperature and velocity cross-section showing Kapitza boundary steps"></canvas>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="quantum-bridge" aria-labelledby="h-qre" data-qre-charts>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-qre"><span class="num">IV.</span> Cryogenic Non-Fourier Transition &amp; Unsteady Strouhal Wakes</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Cryogenics · Kapitza Jump</span>
            <span class="qc-badge qc-badge-amber">Debye T³ Regime (18–100 K) · Karman Vortex Shedding (Re 150–1250)</span>
          </div>
        </div>
        <div class="qc-workbench">
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Quantum Debye τ₉₀ Speedup (6.28×) &amp; Kapitza Jump (18–100 K)</h3>
              <canvas data-q-sweep-chart width="560" height="260" role="img" aria-label="Chart of Quantum Debye tau-90 speedup and Kapitza temperature jump from 18 to 100 K"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Reynolds–Nusselt Performance &amp; Wake Oscillation (St ≈ 0.85–0.92)</h3>
              <canvas data-re-sweep-chart width="560" height="260" role="img" aria-label="Chart of Reynolds versus Nusselt heat-transfer performance and Strouhal wake oscillation"></canvas>
            </div>
          </div>
        </div>

        <div class="qc-workbench" data-wake-lab style="margin-top:1.35rem">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-wake-re="150" aria-pressed="false">Re 150</button>
              <button type="button" class="qc-chip" data-wake-re="300" aria-pressed="false">Re 300</button>
              <button type="button" class="qc-chip" data-wake-re="500" aria-pressed="false">Re 500</button>
              <button type="button" class="qc-chip" data-wake-re="750" aria-pressed="true">Re 750 (Shedding)</button>
              <button type="button" class="qc-chip" data-wake-re="1000" aria-pressed="false">Re 1000</button>
              <button type="button" class="qc-chip" data-wake-re="1250" aria-pressed="false">Re 1250</button>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Live Chiral Trailing Vortex Street Simulation</h3>
              <canvas data-wake-street width="640" height="235" role="img" aria-label="Live chiral trailing vortex street flow simulation behind slotted cylinder"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Downstream Probe Waveform &amp; Strouhal DFT Spectrum</h3>
              <canvas data-wake-fft width="560" height="235" role="img" aria-label="Downstream probe time waveform and Strouhal discrete Fourier transform spectrum"></canvas>
            </div>
          </div>
          <div class="qc-hud-bar" style="padding:0.55rem 1rem" data-wake-hud><span>Select Reynolds number to animate transient vortex shedding and Strouhal spectral power</span></div>
        </div>

        <div class="qc-workbench" data-q-bridge style="margin-top:1.35rem">
          <div class="qc-toolbar">
            <div class="qc-slider-box" style="min-width:290px;max-width:480px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Interactive Cryo Inlet Temperature T<sub>in</sub></span><output data-out="t_in">22.0 K</output></span>
                <input type="range" name="t_in" min="18" max="100" step="1" value="22">
              </label>
            </div>
            <dl class="qc-kpi-grid" style="grid-template-columns:repeat(4,minmax(120px,1fr));gap:0.5rem">
              <div><dt>Kapitza ΔT<sub>K</sub></dt><dd data-kpi="kap">2.04 K</dd></div>
              <div><dt>Debye C<sub>v</sub>/C<sub>DP</sub></dt><dd data-kpi="cv">2.06%</dd></div>
              <div><dt>τ₉₀ Speedup</dt><dd data-kpi="tau">5.91× faster</dd></div>
              <div><dt>Casimir k<sub>s</sub></dt><dd data-kpi="ks">138.5 vs 148.1</dd></div>
            </dl>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Live Phonon Reflection &amp; Discontinuous Kapitza Barrier</h3>
              <canvas data-bridge-jump width="540" height="240" role="img" aria-label="Live phonon reflection and discontinuous Kapitza thermal boundary jump simulation"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Live Debye Quantum vs Classical Step Transient</h3>
              <canvas data-bridge-debye width="540" height="240" role="img" aria-label="Live Debye quantum versus classical Dulong-Petit step cooling transient"></canvas>
            </div>
          </div>
        </div>

        <div class="qc-dual-tables">
          <div class="qc-table-wrap">
            <table class="qc-table">
              <thead><tr><th>T<sub>in</sub></th><th class="num">T<sub>max</sub> Q-ON</th><th class="num">Class-OFF</th><th class="num">ΔT<sub>K,max</sub></th><th class="num">k<sub>s</sub> (Q/Cl)</th><th class="num">C<sub>v</sub>/C<sub>DP</sub></th><th class="num">τ₉₀ Ratio</th></tr></thead>
              <tbody>{tsweep_rows}</tbody>
            </table>
          </div>
          <div class="qc-table-wrap">
            <table class="qc-table">
              <thead><tr><th>Flow Re</th><th class="num">U<sub>in</sub></th><th class="num">ΔP</th><th class="num">Nu<sub>bulk</sub></th><th class="num">PEC</th><th class="num">Strouhal</th><th class="num">Wake Osc</th></tr></thead>
              <tbody>{rsweep_rows}</tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="validation" aria-labelledby="h-val" data-gci-doe>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-val"><span class="num">V.</span> 3-Grid Roache GCI &amp; 156-Case Conservation Ledger</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Verification · Grid &amp; Analytical</span>
            <span class="qc-badge">Analytical Poiseuille div = {po['div_rms']:.2e} · Max DoE Enthalpy Err = 6.88e-7</span>
          </div>
        </div>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-gci-key="dp_pa" aria-pressed="true">ΔP (GCI 7.05%)</button>
              <button type="button" class="qc-chip" data-gci-key="nu_bulk" aria-pressed="false">Nu (GCI 17.47%)</button>
              <button type="button" class="qc-chip" data-gci-key="t_max_solid_k" aria-pressed="false">T<sub>max</sub> (GCI 19.43%)</button>
              <button type="button" class="qc-chip" data-gci-key="dt_kapitza_max_k" aria-pressed="false">ΔT<sub>K</sub> (GCI 21.76%)</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-doe-axis="re_nu" aria-pressed="true">Re vs Nu</button>
              <button type="button" class="qc-chip" data-doe-axis="poro_dp" aria-pressed="false">Porosity vs log₁₀ ΔP</button>
              <button type="button" class="qc-chip" data-doe-axis="tin_dtk" aria-pressed="false">T<sub>in</sub> vs Kapitza ΔT<sub>K</sub></button>
              <button type="button" class="qc-chip" data-doe-axis="re_ebal" aria-pressed="false">First-Law Conservation</button>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Monotonic 3-Grid Convergence (96×32 → 192×64 → 384×128)</h3>
              <canvas data-gci-chart width="560" height="260" role="img" aria-label="Monotonic three-grid Richardson convergence index chart across 96x32, 192x64, and 384x128 meshes"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Interactive 156-Run DoE Explorer (Hover Any Run)</h3>
              <canvas data-doe-chart width="560" height="260" role="img" aria-label="Interactive 156-run design-of-experiments scatter plot across Reynolds number, slot geometry, and Nusselt number"></canvas>
            </div>
          </div>
          <div class="qc-hud-bar" style="padding:0.55rem 1rem" data-doe-hud><span>Hover any of the 156 C++17 simulation runs to inspect geometry, thermal, and conservation residuals</span></div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Grid / Verification Benchmark</th><th class="num">Cells</th><th class="num">ΔP (Pa)</th><th class="num">Nu<sub>bulk</sub></th><th class="num">T<sub>max</sub> (K)</th><th class="num">ΔT<sub>K,max</sub> (K)</th><th class="num">div RMS</th><th class="num">Energy Err</th></tr></thead>
            <tbody>
              <tr class="qc-row-analytical"><td>Analytical Poiseuille (Re={po['re_target']:.0f}, T<sub>in</sub>={po['t_in_k']:.0f} K)</td><td class="num">12,288</td><td class="num">{po['dp_pa']:.4f}</td><td class="num">{po['nu_bulk']:.2f}</td><td class="num">{po['t_max_solid_k']:.2f}</td><td class="num">{po['dt_kapitza_max_k']:.2f}</td><td class="num"><strong>{po['div_rms']:.2e}</strong></td><td class="num"><strong>{po['energy_bal_err']:.2e}</strong></td></tr>
              <tr><td>Coarse (96×32)</td><td class="num">3,072</td><td class="num">{gci['grids']['coarse_96x32']['dp_pa']:.4f}</td><td class="num">{gci['grids']['coarse_96x32']['nu_bulk']:.2f}</td><td class="num">{gci['grids']['coarse_96x32']['t_max_solid_k']:.2f}</td><td class="num">{gci['grids']['coarse_96x32']['dt_kapitza_max_k']:.2f}</td><td class="num">{gci['grids']['coarse_96x32']['div_rms']:.2e}</td><td class="num">{gci['grids']['coarse_96x32']['energy_bal_err']:.2e}</td></tr>
              <tr class="hi"><td>Medium Prod (192×64)</td><td class="num">12,288</td><td class="num">{gci['grids']['medium_192x64']['dp_pa']:.4f}</td><td class="num">{gci['grids']['medium_192x64']['nu_bulk']:.2f}</td><td class="num">{gci['grids']['medium_192x64']['t_max_solid_k']:.2f}</td><td class="num">{gci['grids']['medium_192x64']['dt_kapitza_max_k']:.2f}</td><td class="num">{gci['grids']['medium_192x64']['div_rms']:.2e}</td><td class="num">{gci['grids']['medium_192x64']['energy_bal_err']:.2e}</td></tr>
              <tr><td>Fine Ref (384×128)</td><td class="num">49,152</td><td class="num">{fine['dp_pa']:.4f}</td><td class="num">{fine['nu_bulk']:.2f}</td><td class="num">{fine['t_max_solid_k']:.2f}</td><td class="num">{fine['dt_kapitza_max_k']:.2f}</td><td class="num">{fine['div_rms']:.2e}</td><td class="num">{fine['energy_bal_err']:.2e}</td></tr>
              <tr class="qc-row-winner"><td><strong>Richardson Continuum (h → 0)</strong></td><td class="num">∞ (p<sub>obs</sub>={gr['dp_pa']['p_obs']:.2f})</td><td class="num"><strong>{gr['dp_pa']['f_extrap']:.4f}</strong> (±{gr['dp_pa']['gci_fine_pct']:.2f}%)</td><td class="num">{gr['nu_bulk']['f_extrap']:.2f}</td><td class="num">{gr['t_max_solid_k']['f_extrap']:.2f}</td><td class="num">{gr['dt_kapitza_max_k']['f_extrap']:.2f}</td><td class="num">—</td><td class="num">—</td></tr>
            </tbody>
          </table>
        </div>
        <figure class="bench-fig" style="margin-top:2rem">
          <img src="assets/figures/cryo-cfd-pareto-gci.png?v={v('assets/figures/cryo-cfd-pareto-gci.png')}" width="2244" height="880" loading="lazy" alt="Cryo-TPMS topology Pareto trade-off between pressure drop and peak solid temperature alongside 18K to 100K Debye-Kapitza cooldown speedup">
          <figcaption>Reproducible verification figure generated directly from <code>quantum-cfd/data/ablations.json</code> &amp; <code>verification_gci.json</code>: Graded Gyroid–Tesla Pareto dominance (Nu=98 vs 69) and 6.28× faster 18 K phonon-Kapitza relaxation.</figcaption>
        </figure>
      </div>
    </section>

    <section class="qc-sec" id="sciml" aria-labelledby="h-sciml" data-sciml-comp>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-sciml"><span class="num">VI.</span> PyTorch PC-UFNO vs Baseline-UNet &amp; OOD Trust Gate</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">SciML · PC-UFNO</span>
            <span class="qc-badge qc-badge-violet">13.3 ms Inference ({round(ml['speedup_vs_fvm'])}× vs FVM) · {og['auroc']:.4f} OOD AUROC</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Trained apples-to-apples on 110 C++17 fields with identical Darcy–Forchheimer scaling. Data-only UNet violates First-Law enthalpy by 42.8%; adding hard CAD no-slip masking, spectral transport, divergence, and Kapitza interface constraints drops enthalpy error 12.5× to 3.41%—while an validated 0.947 AUROC gate escalates unseen topologies (87.5% recall @ 5% FPR) where point-wise velocity/pressure errors remain elevated.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-ml-case="id0" aria-pressed="true">In-Distribution Test (#0)</button>
              <button type="button" class="qc-chip" data-ml-case="ood1" aria-pressed="false">Severe Unseen Cryo OOD (#1)</button>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="qc-chip" data-ml-model="ufno" aria-pressed="true">PC-UFNO (Physics)</button>
              <button type="button" class="qc-chip" data-ml-model="unet" aria-pressed="false">Baseline-UNet (MSE)</button>
              <button type="button" class="qc-chip" data-ml-model="true" aria-pressed="false">Ground-Truth FVM</button>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Predicted vs Reference Thermal Field T(x, y)</h3>
              <canvas data-sciml-field width="560" height="215" role="img" aria-label="Predicted versus reference two-dimensional thermal field T(x, y) heatmap"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Spatial Absolute Error |T<sub>pred</sub> − T<sub>FVM</sub>|</h3>
              <canvas data-sciml-err width="560" height="215" role="img" aria-label="Spatial absolute error heatmap between surrogate prediction and FVM reference"></canvas>
            </div>
          </div>
          <div class="qc-panel">
            <dl class="qc-kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(175px,1fr))">
              <div><dt>First-Law Enthalpy Err</dt><dd data-kpi="ml_enth">PC-UFNO {fno_id['enth_err_pct']:.2f}% vs {unet_id['enth_err_pct']:.2f}%</dd></div>
              <div><dt>Discrete div<sub>nd</sub></dt><dd data-kpi="ml_div">PC-UFNO {fno_id['div_nd_cell']:.3f} vs {unet_id['div_nd_cell']:.3f}</dd></div>
              <div><dt>Kapitza Jump MAE</dt><dd data-kpi="ml_jump">{fno_id['iface_jump_mae_k']:.2f} K</dd></div>
              <div><dt>Runtime &amp; Speedup</dt><dd data-kpi="ml_speed">{fno_id['infer_ms_per_case']:.1f} ms ({round(ml['speedup_vs_fvm'])}×)</dd></div>
              <div><dt>OOD Gate AUROC</dt><dd data-kpi="ml_auroc">{og['auroc']:.4f}</dd></div>
              <div><dt>OOD Recall @ 5% FPR</dt><dd data-kpi="ml_rec">{og['ood_recall_at_5pct_fpr']*100:.1f}%</dd></div>
            </dl>
          </div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Model &amp; Split</th><th class="num">Enthalpy Err</th><th class="num">div<sub>nd</sub></th><th class="num">Kapitza Jump MAE</th><th class="num">T rel-L2</th><th class="num">u rel-L2</th><th class="num">T<sub>max</sub> MAE</th></tr></thead>
            <tbody>
              <tr><td>Baseline-UNet · ID Test (22)</td><td class="num">{unet_id['enth_err_pct']:.2f}%</td><td class="num">{unet_id['div_nd_cell']:.3f}</td><td class="num">{unet_id['iface_jump_mae_k']:.2f} K</td><td class="num">{unet_id['rel_l2']['T']:.3f}</td><td class="num">{unet_id['rel_l2']['u']:.3f}</td><td class="num">{unet_id['tmax_mae_k']:.2f} K</td></tr>
              <tr class="hi"><td>PC-UFNO (Physics) · ID Test (22)</td><td class="num">{fno_id['enth_err_pct']:.2f}%</td><td class="num">{fno_id['div_nd_cell']:.3f}</td><td class="num">{fno_id['iface_jump_mae_k']:.2f} K</td><td class="num">{fno_id['rel_l2']['T']:.3f}</td><td class="num">{fno_id['rel_l2']['u']:.3f}</td><td class="num">{fno_id['tmax_mae_k']:.2f} K</td></tr>
              <tr><td>Baseline-UNet · OOD Test (24)</td><td class="num">{unet_ood['enth_err_pct']:.2f}%</td><td class="num">{unet_ood['div_nd_cell']:.3f}</td><td class="num">{unet_ood['iface_jump_mae_k']:.2f} K</td><td class="num">{unet_ood['rel_l2']['T']:.3f}</td><td class="num">{unet_ood['rel_l2']['u']:.3f}</td><td class="num">{unet_ood['tmax_mae_k']:.2f} K</td></tr>
              <tr class="hi"><td>PC-UFNO (Physics) · OOD Test (24)</td><td class="num">{fno_ood['enth_err_pct']:.2f}%</td><td class="num">{fno_ood['div_nd_cell']:.3f}</td><td class="num">{fno_ood['iface_jump_mae_k']:.2f} K</td><td class="num">{fno_ood['rel_l2']['T']:.3f}</td><td class="num">{fno_ood['rel_l2']['u']:.3f}</td><td class="num">{fno_ood['tmax_mae_k']:.2f} K</td></tr>
            </tbody>
          </table>
        </div>
        <div class="qc-workbench" style="margin-top:1.35rem">
          <div class="qc-quad-grid">
            <div class="qc-quad-cell">
              <h3>Panel 1 · Ground-Truth C++17 Multigrid FVM</h3>
              <canvas data-quad-true width="520" height="185" role="img" aria-label="Ground-truth C++17 multigrid FVM steady thermal field panel"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3 class="cyan">Panel 2 · Physics-Constrained PC-UFNO</h3>
              <canvas data-quad-ufno width="520" height="185" role="img" aria-label="Physics-constrained PC-UFNO surrogate thermal field panel"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3 class="warn">Panel 3 · Data-Only Baseline-UNet</h3>
              <canvas data-quad-unet width="520" height="185" role="img" aria-label="Data-only baseline U-Net surrogate thermal field panel"></canvas>
            </div>
            <div class="qc-quad-cell">
              <h3>Panel 4 · Error Advantage (|e_UNet| − |e_PC-UFNO|)</h3>
              <canvas data-quad-diff width="520" height="185" role="img" aria-label="Spatial error advantage map comparing U-Net error minus PC-UFNO error"></canvas>
            </div>
          </div>
          <div class="qc-profile-strip">
            <canvas data-sciml-profile width="1100" height="155" role="img" aria-label="Dynamic axial temperature slice comparing FVM, PC-UFNO, and UNet across solid walls"></canvas>
          </div>
        </div>

        <div class="qc-workbench" style="margin-top:1.35rem">
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Epoch Training Trajectory: First-Law Enthalpy Conservation</h3>
              <canvas data-ml-train-chart width="560" height="235" role="img" aria-label="Epoch training trajectory showing first-law enthalpy conservation convergence"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Mahalanobis + Conservation OOD Escalation Gate (τ₉₅ = {og['tau_95']:.2f})</h3>
              <canvas data-ml-gate-chart width="560" height="235" role="img" aria-label="Mahalanobis distance and conservation residual out-of-distribution escalation gate chart"></canvas>
            </div>
          </div>
          <div class="qc-wide-stage">
            <canvas data-fno-modes width="560" height="175" role="img" aria-label="Animated Fourier bottleneck SpectralConv2d frequency mode lattice"></canvas>
          </div>
        </div>
        <figure class="bench-fig" style="margin-top:2rem">
          <img src="assets/figures/cryo-cfd-pcufno.png?v={v('assets/figures/cryo-cfd-pcufno.png')}" width="2244" height="880" loading="lazy" alt="PC-UFNO vs Baseline U-Net comparison of global first-law enthalpy error and normalized cell divergence across 22 ID and 24 OOD runs">
          <figcaption>Static test evaluation from <code>quantum-cfd/data/ml_benchmark.json</code>: PC-UFNO reduces global enthalpy balance error 12.5× (42.81% → 3.41% ID; 41.78% → 3.46% OOD) at 509× FVM speedup.</figcaption>
        </figure>
        <div class="audit-grid">
          <article class="audit-card">
            <span class="audit-k">Compute &amp; Scaling Specs</span>
            <h3>{ml['models']['pc_ufno']['params']:,} Params · {fno_id['infer_ms_per_case']:.1f} ms vs 6,778 ms FVM</h3>
            <p>Trained in {ml['models']['pc_ufno']['train_s']:.1f} s on 110 C++17 192×64 fields; achieves {round(ml['speedup_vs_fvm'])}× median wall-clock inference speedup over the conservative FVM solver.</p>
          </article>
          <article class="audit-card audit-limit">
            <span class="audit-k">Where PC-UFNO Degrades</span>
            <h3>{fno_ood['tmax_mae_k']:.2f} K Worst-Case OOD Wake Error</h3>
            <p>Global enthalpy closes to {fno_ood['enth_err_pct']:.2f}% OOD, but unseen Re/porosity wake hotspots show {fno_ood['tmax_mae_k']:.2f} K peak T<sub>max</sub> MAE—making hard OOD detection mandatory before deployment.</p>
          </article>
          <article class="audit-card">
            <span class="audit-k">Escalation Boundary &amp; Open Tests</span>
            <h3>{og['auroc']:.4f} AUROC · {og['ood_recall_at_5pct_fpr']*100:.1f}% OOD Recall</h3>
            <p>Above calibrated threshold τ₉₅ = {og['tau_95']:.3f} (5% ID FPR), queries escalate to full C++17 Multigrid NS + Kapitza. Public operator tests pass via <code>unittest</code>.</p>
          </article>
        </div>
        <div class="source-strip" aria-label="Public PyTorch invariant operators and unit tests">
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/open-benchmarks/physics_operators.py">open-benchmarks/physics_operators.py (MIT)</a>
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/open-benchmarks/test_invariants.py">open-benchmarks/test_invariants.py (4/4 Pass)</a>
          <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/open-benchmarks">Run: python3 -m unittest discover -s open-benchmarks -v</a>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="methodology" aria-labelledby="h-method">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-method"><span class="num">VII.</span> Computational Methodology &amp; Engineering Architecture</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Solver Architecture</span>
            <span class="qc-badge">CAD → Mesh → Multigrid FVM → Quantum Conjugate → Spectral Operator</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Every component is implemented in self-contained compiled C++17 (zero third-party commercial meshing black boxes) and PyTorch 2.15, verified strictly against conservation theorems and out-of-distribution generalization failures before deployment.</p>
        <div class="qc-method-grid">
          <article class="qc-method-card">
            <span class="qc-method-step">Step 01 · Generative CAD</span>
            <h3>Implicit TPMS–Tesla Blending &amp; Marching Tetrahedra</h3>
            <p>Rather than exporting static STEP files by hand, cold plates are parameterized analytically as zero-isosurfaces Φ(x, y, z; θ) = 0 combining a helical Gyroid TPMS skeleton with a rotated Schwarz-D chiral shear louver and smooth diffuser/recovery plenums.</p>
            <ul>
              <li>6-tetrahedra per voxel decomposition (<code>cad/tpms_cad_gen.cpp</code>) eliminates ambiguous Marching Cubes face cases, guaranteeing watertight manifold <code>.stl</code> extraction.</li>
              <li>Axial grading densifies downstream ligaments over the thermal die footprint (<code>x ∈ [0.16L, 0.78L]</code>) to balance local heat transfer against core pressure loss.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Step 02 · Automated Volume Mesh</span>
            <h3>BFS Percolation Healing &amp; Ligament Eikonal Sizing</h3>
            <p>Each CAD midplane Φ(x, y, 0.5H) projects directly onto square finite-volume cells (<code>Δx = Δy = 0.1875 mm</code> at <code>192×64</code>). Disconnected interior pockets inside complex chiral struts can poison sparse pressure solvers if left fluid-tagged.</p>
            <ul>
              <li>An automatic dual-pass inlet ↔ outlet Breadth-First Search seals unreachable fluid pockets cleanly into solid state while preserving <code>98.9%–100%</code> continuous open percolation paths.</li>
              <li>Multi-source breadth-first wall-distance sweep assigns exact local solid thickness <code>L_wall(x, y)</code> per solid CV for ballistic Casimir–Callaway conductivity scaling.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Step 03 · Cut-Wall Multigrid CFD</span>
            <h3>Chorin Fractional-Step Projection on Staggered MAC Grids</h3>
            <p>Variable-viscosity Navier–Stokes momentum is integrated with 2nd-order TVD Van-Leer flux limiting on staggered control volumes, coupled to an irregular-domain variable-mobility Pressure Poisson solver (<code>solver/quantum_ns_solver.cpp</code>).</p>
            <ul>
              <li>Solid-touching face mobilities <code>β_f = 0</code> enforce exact zero normal velocity at irregular CAD boundaries without pressure leakage across thin walls.</li>
              <li>5-level Geometric Multigrid V-cycles use conservative finite-volume restriction (<code>0.25 · Σ res</code> rather than <code>1/w_cnt</code> active-count averaging) to eliminate boundary amplification across coarse levels.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Step 04 · Stiff Conjugate Quantum Solver</span>
            <h3>Lexicographic ILU(0)-BiCGSTAB with Non-Fourier Jump</h3>
            <p>Across cryo-helium (<code>k<sub>f</sub> ≈ 0.023–0.075 W/mK</code>) and copper/SiC ligaments (<code>k<sub>s</sub> ≈ 134–148 W/mK</code>), thermal conductivity jumps by ~6,000×—causing point RB-SOR to stall on advective-diffusive modes.</p>
            <ul>
              <li>Exact 5-point incomplete LU factorization (<code>ILU(0)</code>) preconditions restarted BiCGSTAB over 4 nonlinear Picard updates of <code>k<sub>s</sub>(T)</code>, <code>k<sub>f</sub>(T)</code>, and <code>R<sub>K</sub>(T)</code>, driving linear residuals to <code>~10⁻¹¹</code> and discrete First-Law enthalpy balance median error to <code>8.47×10⁻¹⁰</code>.</li>
              <li>Outflow boundary condition cleanly guards wake recirculation faces so global M-matrix positivity (<code>T ≥ T<sub>in</sub></code>) holds strictly everywhere.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Step 05 · Parallel DoE &amp; Out-of-Distribution Protocol</span>
            <h3>10D Latin Hypercube Split Across 9 CPU Workers</h3>
            <p>To prevent data leakage and overly optimistic validation, the 156 verified simulations partition strictly into disjoint parameter/topology distributions (110 Train / 22 In-Distribution Test / 24 Severe OOD Test) generated concurrently via <code>scripts/run_validation_and_doe.py</code> in 117.2 s.</p>
            <ul>
              <li>Train &amp; ID span <code>N<sub>x</sub> ∈ [4.0, 6.5]</code>, <code>Re ∈ [180, 880]</code>, <code>T<sub>in</sub> ∈ [25, 105] K</code>, <code>w<sub>Tesla</sub> ∈ [0, 0.55]</code>.</li>
              <li>OOD isolates unseen regimes: extreme chiral topologies (<code>33°–46°</code>), deep cryogenic jumps (<code>16–22.5 K</code>, elevated <code>R<sub>K0</sub></code>), and high-Re shedding (<code>Re ∈ [920, 1280]</code>).</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Step 06 · Physics-Constrained SciML</span>
            <h3>Darcy–Forchheimer Normalized Hybrid U-FNO &amp; Escalation Gate</h3>
            <p>Scaling raw Euler pressure fails across a 50× viscosity/Re spread, while unconstrained global Fourier layers (<code>3.22M</code> params) memorize static phase coordinates. Our <code>392,704</code>-param <code>PC-UFNO</code> (<code>scripts/train_neural_operator.py</code>) solves both cleanly:</p>
            <ul>
              <li>All 9 input channels inject explicit geometry &amp; scaling physics: <code>[tanh(2Φ), χ<sub>s</sub>, EDT/10, x̃, ỹ, log₁₀Re−2.6, T̃<sub>in</sub>, q̃<sub>hot</sub>, R<sub>K0</sub>/T<sub>in</sub>³·10³]</code> under open span <code>W<sub>open</sub> = 10.5 mm</code> and exact analytical Darcy–Forchheimer <code>p<sub>scale</sub></code>.</li>
              <li>Bottleneck spectral blocks capture long-range thermal convection while U-Net skips anchor sharp Kapitza wall jumps; a 10D Mahalanobis + Conservation Trust Gate escalates OOD inputs (<code>0.9470 AUROC</code>) back to compiled FVM.</li>
            </ul>
          </article>
        </div>

        <div class="qc-workbench" data-mg-ilu-lab style="margin-top:1.75rem">
          <div class="qc-toolbar">
            <div class="qc-slider-box" style="min-width:260px;max-width:420px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Inlet Cryo Temperature T<sub>in</sub> (Drives k<sub>s</sub> / k<sub>f</sub> Contrast)</span><output data-out="stiff_t">22 K</output></span>
                <input type="range" name="stiff_t" min="18" max="100" step="1" value="22">
              </label>
            </div>
            <div class="qc-btn-group">
              <span class="qc-lvl l3">Numerical Stiffness Analysis</span>
            </div>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h4>Cut-Wall Multigrid Poisson: 0.25·Σr Contraction vs Naive 1/w<sub>cnt</sub></h4>
              <canvas data-mg-canvas width="540" height="250" role="img" aria-label="Cut-wall multigrid Poisson solver residual contraction chart"></canvas>
            </div>
            <div class="qc-chart-box">
              <h4>Conjugate Stiffness: Streamwise ILU(0)-BiCGSTAB vs Point RB-SOR</h4>
              <canvas data-ilu-canvas width="540" height="250" role="img" aria-label="Conjugate heat-transfer convergence comparison of streamwise ILU(0)-BiCGSTAB versus point RB-SOR"></canvas>
            </div>
          </div>
          <div class="qc-panel">
            <dl class="qc-kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(175px,1fr))">
              <div><dt>Conductivity Jump k<sub>s</sub> / k<sub>f</sub></dt><dd data-kpi="stiff_ratio">5,021 : 1</dd></div>
              <div><dt>Point RB-SOR Residual</dt><dd data-kpi="stiff_sor">76.2% stalled</dd></div>
              <div><dt>ILU(0)-BiCGSTAB Final</dt><dd data-kpi="stiff_ilu">10^(-11.4)</dd></div>
              <div><dt>Poiseuille Baseline div</dt><dd>5.59 × 10⁻¹² s⁻¹</dd></div>
            </dl>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="theory" aria-labelledby="h-theory">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-theory"><span class="num">VIII.</span> First-Principles Physical &amp; Mathematical Formulation</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Governing Equations</span>
            <span class="qc-badge">Continuum Navier–Stokes · Quantum Phonon Transport · Spectral Operator Theory</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Explicit governing equations implemented verbatim inside our C++17 CAD/CFD kernels and PyTorch residual loss functions.</p>

        <div class="qc-theory-stack">
          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>1. Helical Gyroid–Tesla Level-Set Manifold &amp; Triangulation</h3>
              <span class="qc-eq-tag">CAD Synthesis · Implicit Topology</span>
            </div>
            <div class="qc-eq-formula">Φ(u,v,w) = [ (1 − β<sub>T</sub>) Φ<sub>Gyr</sub>(u,v,w) + β<sub>T</sub> Φ<sub>Diam</sub>(R<sub>γ</sub>(u,v), w) − (b<sub>0</sub> − α<sub>g</sub> S(u<sub>c</sub>)) ] · M<sub>core</sub>(u) &nbsp;&nbsp;(Φ ≥ 0 ⇒ Solid)</div>
            <div class="qc-eq-cols">
              <p>Here <code>Φ_Gyr = sin(k_x u)cos(k_y v) + 0.38 sin(k_y v)cos(k_z w) + 0.38 sin(k_z w)cos(k_x u)</code> produces interconnected helical struts bridging floor to roof in 3D, while 2D solver cross-sections slice at midplane <code>w = H/2</code> (<code>cos(k_z H/2)=0</code>, <code>sin(k_z H/2)=1</code>) giving <code>Φ_Gyr,2D = sin(k_x u)cos(k_y v) + 0.38 sin(k_y v)</code>.</p>
              <p>Chiral Schwarz-D shear ribs mix via <code>Φ_Diam = sin(q_x)cos(q_y) + 0.32 cos(q_x − k_z w)sin(q_y + k_z w)</code> rotated by <code>γ = 22°</code>, while downstream smoothstep grading <code>α_g S(u_c)</code> focuses wetted area over the hotspot—cutting pumping ΔP by <strong>8.27×</strong> vs Uniform Gyroid and lifting Nusselt <strong>+42.3%</strong> over Straight Pins.</p>
            </div>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>2. Variable-Property Immersed Navier–Stokes &amp; Cut-Wall Projection</h3>
              <span class="qc-eq-tag">Continuum Hydrodynamics · Re ∈ [150, 1280]</span>
            </div>
            <div class="qc-eq-formula">∂<sub>t</sub>u + ∇·(uu) = −(1/ρ<sub>0</sub>)∇p + (1/ρ<sub>0</sub>)∇·[μ<sub>f</sub>(T)(∇u + ∇u<sup>T</sup>)], &nbsp;&nbsp; −∇·(β<sub>f</sub> ∇p) = −(ρ<sub>0</sub>/Δt) ∇·u*</div>
            <div class="qc-eq-cols">
              <p>Pressurized helium at <code>P₀ = 1.0 MPa</code> uses fixed per-run virial compressibility <code>ρ₀ = P₀ / [R<sub>He</sub> T<sub>in</sub> (1 + 0.028·(25/T<sub>in</sub>)(P₀/1 MPa))]</code> with <code>Z ∈ [1.006, 1.044]</code>, <code>R<sub>He</sub> = 2077.1 J/(kg·K)</code>, TVD <code>vanLeer(r) = max(0, 2r/(1+r))</code> advection, and spatially varying <code>μ<sub>f</sub>(T) ∝ T<sup>0.67</sup></code>, <code>k<sub>f</sub>(T) ∝ T<sup>0.71</sup></code>.</p>
              <p>Every solid-adjacent control-volume face carries zero Poisson mobility (<code>β<sub>f</sub> = 0</code>), acting as an exact Neumann impermeability wall. Across the <code>384×128</code> reference mesh, discrete mass divergence converges to <code>1.61×10⁻⁷ s⁻¹</code> (<code>5.59×10⁻¹² s⁻¹</code> on analytical Poiseuille) while unsteady wakes shed around <code>St = f D<sub>h</sub> / U₀ ≈ 0.85–0.92</code>.</p>
            </div>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>3. Quantum Bloch–Debye Specific Heat &amp; Casimir Phonon Scattering</h3>
              <span class="qc-eq-tag">Solid-State Quantum Statistics · 18 K – 100 K</span>
            </div>
            <div class="qc-eq-formula">C<sub>v,s</sub>(T)/C<sub>DP</sub> = (3/z<sub>D</sub>³) ∫<sub>0</sub><sup>z<sub>D</sub></sup> [ x⁴ e<sup>x</sup> / (e<sup>x</sup> − 1)² ] dx, &nbsp;&nbsp; k<sub>s</sub>(T, L<sub>wall</sub>) = k<sub>bulk</sub>(T) / [ 1 + ((1−p)/(1+p)) (Λ<sub>ph</sub>(T)/L<sub>wall</sub>) ]</div>
            <div class="qc-eq-cols">
              <p>Below the Debye temperature (<code>Θ<sub>D</sub> = 343 K</code>), classical equipartition fails severely: integrated via 16-point Gauss–Legendre quadrature, phonon heat capacity freezes out as <code>C<sub>v</sub> ∝ T³</code>, reaching <strong>1.13% of Dulong–Petit</strong> at <code>18 K</code> and making lumped transient thermal equilibration <code>τ₉₀ = ln(10)·C<sub>eff</sub>·R<sub>th</sub></code> fall from <code>236.5 s → 37.7 s</code> (<strong>6.28× faster</strong>).</p>
              <p>Operating in the phonon-dominated boundary-scattering limit (electronic channel omitted below <code>Θ<sub>D</sub></code>), mean free paths <code>Λ<sub>ph</sub>(T) ∝ T⁻¹·³⁵</code> rival slender TPMS ligament thickness <code>L<sub>wall</sub></code>. Matthiessen–Casimir scattering (<code>p<sub>spec</sub> = 0.25</code>) reduces effective solid conductivity from <code>144.7</code> to <code>134.8 W/(m·K)</code> at <code>18 K</code>.</p>
            </div>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>4. Diffuse-Mismatch Kapitza Interfacial Thermal Jump</h3>
              <span class="qc-eq-tag">Non-Fourier Interface · Discontinuous T(Γ)</span>
            </div>
            <div class="qc-eq-formula">−k<sub>s</sub> ∂<sub>n</sub>T<sub>s</sub>|<sub>Γ</sub> = −k<sub>f</sub> ∂<sub>n</sub>T<sub>f</sub>|<sub>Γ</sub> = (T<sub>s</sub> − T<sub>f</sub>) / R<sub>K</sub>(T<sub>Γ</sub>), &nbsp;&nbsp; R<sub>K</sub>(T<sub>Γ</sub>) = R<sub>K0</sub> / T<sub>Γ</sub>³, &nbsp;&nbsp; q<sub>A→B</sub> = (T<sub>A</sub> − T<sub>B</sub>) / [ Δ/(2k<sub>A</sub>) + R<sub>K</sub> + Δ/(2k<sub>B</sub>) ]</div>
            <div class="qc-eq-cols">
              <p>Acoustic phonon frequency mismatch across solid SiC/Cu and cryogenic helium creates a true boundary temperature discontinuity <code>ΔT<sub>K</sub> = q·R<sub>K</sub></code> absent from standard continuum OpenFOAM/ANSYS solvers. Coupling <code>R<sub>K</sub></code> directly inside each interface FVM harmonic conductance preserves global enthalpy balance to <code>&lt; 10⁻⁸</code>.</p>
              <p>Because <code>R<sub>K</sub> ∝ T⁻³</code>, local Kapitza jumps surge to <strong>2.72 K</strong> across cold upstream <code>18 K</code> ligaments and fall <strong>23× to 0.12 K</strong> by <code>100 K</code>—exposing self-limiting nonlinear interfacial resistance invisible to classical Fourier CFD.</p>
            </div>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>5. Physics-Constrained Spectral Operator &amp; Roache GCI Verification</h3>
              <span class="qc-eq-tag">SciML Loss + Grid Convergence · AUROC 0.947</span>
            </div>
            <div class="qc-eq-formula">ℒ = ℒ<sub>data</sub> + 2.5‖(∇<sub>h</sub>·u)M<sub>f</sub>‖² + 0.45(θ̄<sub>out</sub> − 1)² + 0.30‖θ<sub>in</sub>‖² + 2.2‖∇<sub>Γ</sub>(T − T<sub>FVM</sub>)‖², &nbsp;&nbsp; GCI<sub>12</sub> = 1.25|ε<sub>21</sub>| / (r<sup>p</sup> − 1)</div>
            <div class="qc-eq-cols">
              <p>Built on the exact square FVM lattice (<code>Δx = Δy = 0.1875 mm</code>) justifying centered isotropic divergence <code>∇<sub>h</sub>·u</code>, each spectral bottleneck layer <code>(𝒦v)(x) = ℱ⁻¹(R<sub>θ</sub> · ℱv)(x)</code> mixes convective modes across all 192 streamwise stations while hard fluid masking enforces zero slip and cuts enthalpy error <strong>12.5×</strong> (<code>3.41%</code> vs <code>42.81%</code>).</p>
              <p>Monotonic three-grid Richardson extrapolation (<code>r = 2.0</code> across <code>96×32 → 192×64 → 384×128</code>) anchors ΔP spatial accuracy at <code>p<sub>obs</sub> = 2.08</code> (<code>GCI = 7.05%</code>), while the hybrid Mahalanobis + Enthalpy residual gate catches <code>87.5%</code> of unseen geometries/cryo-regimes for automatic FVM fallback.</p>
            </div>
            <dl class="qc-glossary">
              <div><strong>θ = (T − T<sub>in</sub>) / ΔT<sub>enth</sub></strong> dimensionless excess temperature normalized so First-Law exit energy equals unity.</div>
              <div><strong>p<sub>scale</sub></strong> Darcy–Forchheimer normalization collapsing 50× viscosity/Re spread cleanly into O(1).</div>
              <div><strong>PEC = Nu / f<sup>1/3</sup></strong> thermal-hydraulic Performance Evaluation Criterion balancing heat transfer against pumping power.</div>
            </dl>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>6. Conservative Multigrid Restriction &amp; ILU(0)-BiCGSTAB Stiffness Preconditioning</h3>
              <span class="qc-eq-tag">Numerical Analysis · Irregular Cut-Wall Matrices</span>
            </div>
            <div class="qc-eq-formula">r<sub>c</sub> = ¼ ∑<sub>di,dj∈{0,1}</sub> χ<sub>f</sub> r<sub>2i+di, 2j+dj</sub>, &nbsp;&nbsp; d<sub>k</sub> = a<sub>P,k</sub> − (a<sub>W,k</sub> a<sub>E,k−1</sub>)/d<sub>k−1</sub> − (a<sub>S,k</sub> a<sub>N,k−nx</sub>)/d<sub>k−nx</sub></div>
            <div class="qc-eq-cols">
              <p>On cut-cell Multigrid Poisson, normalizing coarse residuals by active fine-cell count (<code>w<sub>cnt</sub> ∈ {1,2,3}</code>) instead of full coarse-cell volume <code>4 Δx²</code> injects artificial source amplification across solid walls—triggering exponential V-cycle blow-up on <code>384×128</code>. Switching to conservative <code>0.25 · Σ r<sub>f</sub></code> guarantees monotone contraction to <code>1.61×10⁻⁷ s⁻¹</code>.</p>
              <p>Because cryo-helium (<code>0.023–0.075 W/mK</code>) beside solid Cu/SiC (<code>134–148 W/mK</code>) yields condition numbers above <code>10⁷</code> under advection, lexicographic 5-point <code>ILU(0)</code> aligns its triangular forward sweep downstream with bulk flow <code>u &gt; 0</code>—solving 49k-cell conjugate energy across 4 Picard loops to <code>~10⁻¹¹</code> with median First-Law balance error <code>8.47×10⁻¹⁰</code>.</p>
            </div>
          </article>

          <article class="qc-eq-card">
            <div class="qc-eq-head">
              <h3>7. 10D Parameter Manifold, Limitations &amp; Epistemic OOD Governance</h3>
              <span class="qc-eq-tag">Verification Methodology · Validated Surrogate Bounds</span>
            </div>
            <div class="qc-eq-formula">D<sub>Maha</sub>(z) = √[(z − μ)<sup>T</sup> Σ⁻¹ (z − μ)], &nbsp;&nbsp; S<sub>trust</sub>(z, û) = D<sub>Maha</sub>(z)/D̄<sub>train</sub> + 0.5 |θ̄<sub>out</sub>(û) − 1| / ē<sub>ID</sub> &gt; τ<sub>95</sub></div>
            <div class="qc-eq-cols">
              <p>Across <code>110</code> phase-shifted training geometries in the 10D design vector <code>z = [N<sub>x</sub>, grad, tesla, θ<sub>chiral</sub>, φ, Re, T<sub>in</sub>, q<sub>hot</sub>, R<sub>K0</sub>, seed]</code>, <code>PC-UFNO</code> drops global First-Law enthalpy error <strong>12.5×</strong> (<code>42.81% → 3.41%</code>) and fluid mass divergence <strong>2.8×</strong>, yet point-wise throat velocity (<code>u rel-L2 ~ 0.78</code>) and extreme OOD peak solid error (<code>17.9 K</code>) remain transparent limits.</p>
              <p>Rather than deploying an overconfident surrogate blindly, pairing 10D Mahalanobis distance with real-time conservation residuals (<code>S<sub>trust</sub> &gt; τ₉₅ = 1.92</code>) escalates <code>87.5%</code> of unseen chiral topologies and sub-23 K cryo-Kapitza cases back to compiled C++17 FVM at <code>0.9470 AUROC</code>.</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="notes" aria-labelledby="h-def">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-def"><span class="num">IX.</span> Technical Notes &amp; Modeling Assumptions</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Technical Appendix</span>
            <span class="qc-badge">Design Rationale · Cryogenic Regimes · Solver Stability</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Key modeling decisions and numerical verification constraints distinguishing non-Fourier cryogenic solvers and conserved operators from equilibrium CFD and unconstrained surrogates.</p>
        <div class="qc-qa-list">
          <details class="qc-qa" open>
            <summary><span><span class="qc-qa-qtag">Note 1 · Design</span>Axial Gyroid Grading &amp; Schwarz-D Shear Louvers</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body">
              <p><strong>Trade-off:</strong> Uniform TPMS lattices maximize internal surface area (Nu = 149.6) at high pressure penalty (ΔP = 1.778 Pa), whereas straight pin arrays have low resistance (0.017 Pa) while permitting thermal boundary layers to thicken along the die (Nu = 68.7).</p>
              <p><strong>Result:</strong> Maintaining higher intake porosity and grading struts into 22° Schwarz-D ribs over the heat source (<code>x ∈ [0.16L, 0.78L]</code>) reduces ΔP by <strong>8.27×</strong> to <code>0.2150 Pa</code> while lifting Nusselt <strong>+42.3%</strong> over straight pins (<code>97.67</code>) and Pareto PEC by <strong>+25.6%</strong> over uniform Gyroid (<code>25.21 vs 20.07</code>).</p>
            </div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 2 · Cryo Physics</span>Deviations from Room-Temperature Equilibrium CFD Below 35 K</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body">
              <p><strong>Mechanism:</strong> Below 35 K, Debye phonon freeze-out scales heat capacity as <code>C<sub>v</sub> ∝ T³</code> (falling to 1.13% of classical Dulong–Petit at 18 K) and acoustic impedance mismatch introduces interfacial thermal resistance.</p>
              <p><strong>Result:</strong> The coupled solver captures a <code>+2.72 K</code> Kapitza temperature step (<code>R<sub>K</sub> = R<sub>K0</sub> / T³</code>) absent in Dirichlet continuity models and a <strong>6.28×</strong> faster lumped thermal time constant (<code>τ₉₀: 236.5 s → 37.7 s</code> at 18 K).</p>
            </div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 3 · Numerics</span>Multigrid Flux Restriction &amp; 6,000 : 1 Conjugate Conditioning</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body">
              <p><strong>Resolution:</strong> On cut-cell STL grids, normalizing coarse Multigrid residuals by active fluid count (<code>1/w<sub>cnt</sub></code>) amplifies wall sources across coarse levels. Conservative flux restriction (<code>0.25·Σr</code>) with strict face blocking (<code>β<sub>f</sub> = 0</code>) restores monotonic V-cycle convergence down to <code>5.59×10⁻¹² s⁻¹</code> (Poiseuille) and <code>1.61×10⁻⁷ s⁻¹</code> (384×128 TPMS).</p>
              <p>For conjugate energy across <code>k<sub>s</sub>/k<sub>f</sub> ≈ 6,000</code>, lexicographic streamwise <code>ILU(0)-BiCGSTAB</code> replaces stalled Red-Black SOR, converging 4 Picard iterations per case to median enthalpy balance error <code>8.47×10⁻¹⁰</code> across all 156 runs.</p>
            </div>
          </details>
          <details class="qc-qa">
            <summary><span><span class="qc-qa-qtag">Note 4 · SciML</span>Conservation Accuracy vs. OOD Gating Boundaries</span><span class="qc-qa-chevron">▾</span></summary>
            <div class="qc-qa-body">
              <p><strong>Benchmark:</strong> Evaluated under identical Darcy–Forchheimer scaling on 110 training fields, a pure MSE Baseline-UNet yields 42.81% global enthalpy error. Enforcing hard no-slip masks, spectral transport, divergence, and Kapitza constraints in <code>PC-UFNO</code> cuts enthalpy error <strong>12.5×</strong> to <code>3.41%</code> in <code>13.3 ms</code> (509× speedup).</p>
              <p>Because out-of-distribution phase shifts in 2D throat wakes still increase local velocity error (up to <code>17.9 K</code> worst-case OOD solid error), a calibrated 10D Mahalanobis + First-Law residual gate flags <code>87.5%</code> of unseen topologies (<code>0.9470 AUROC</code>) back to compiled FVM.</p>
            </div>
          </details>
        </div>

        <div class="actions" style="margin-top:2rem">
          <a class="btn btn-primary" href="lab.html">Back to Periastra Labs</a>
          <a class="btn" href="quantum-worlds.html">Explore Quantum Worlds</a>
          <a class="btn" href="gpu-datacenter-physics.html">Explore DiffCool-3D</a>
          <a class="btn" href="impact.html#live-twin">2.8 kW Cold-Plate Digital Twin</a>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="archive" aria-labelledby="h-vault" data-repro-vault>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-vault"><span class="num">X.</span> Source Archive &amp; Verification Artifacts</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl amber">PBKDF2 · AES-256-GCM</span>
            <span class="qc-badge qc-badge-amber">Client-Side Decryption · Local Browser Memory</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">The compiled C++17 CAD and CFD kernels, validation scripts, 160,804-triangle <code>.stl</code> geometry, PyTorch checkpoints, and supporting presentation slides are packaged in an encrypted bundle for client-side inspection.</p>

        <div class="qc-vault-card">
          <div class="qc-vault-head">
            <h3>
              <svg class="qc-vault-lock-ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>
              Cryo-TPMS Encrypted Source Archive
            </h3>
            <span class="qc-badge">8 Artifacts · <code>assets/private/reproducibles.bin</code></span>
          </div>
          <div class="qc-vault-manifest" aria-label="Contents packaged in archive">
            <span class="qc-vault-tag">C++17 CAD Kernel (.cpp)</span>
            <span class="qc-vault-tag">C++17 Multigrid NS + Kapitza Solver (.cpp)</span>
            <span class="qc-vault-tag">Python V&amp;V + 156-Case DoE (.py)</span>
            <span class="qc-vault-tag">PyTorch PC-UFNO Trainer (.py)</span>
            <span class="qc-vault-tag">160,804-Tri Watertight CAD (.stl)</span>
            <span class="qc-vault-tag">PC-UFNO &amp; UNet Checkpoints (.pt)</span>
            <span class="qc-vault-tag">24-Slide Technical Deck (.pdf)</span>
          </div>

          <form class="private-form" data-vault-form autocomplete="off" style="margin-top:1.35rem">
            <label for="repro-pw">Access passphrase</label>
            <div class="private-row">
              <input id="repro-pw" type="password" required minlength="10" autocomplete="current-password" placeholder="Passphrase">
              <button class="btn btn-primary" type="submit">Decrypt archive</button>
            </div>
            <p class="private-status" data-vault-status aria-live="polite"></p>
            <p class="private-request">Decrypted locally via WebCrypto. Access requests: <a href="mailto:{EMAIL}?subject=Cryo-TPMS%20Source%20Archive%20Access">{EMAIL}</a></p>
          </form>

          <div class="qc-vault-unlocked" data-vault-unlocked hidden>
            <div class="qc-vault-topbar">
              <span class="qc-vault-meta" data-vault-meta></span>
              <button class="btn" type="button" data-vault-lock>Lock archive</button>
            </div>
            <div class="qc-vault-grid" data-vault-grid></div>
            <div class="qc-vault-codebox" data-vault-codebox hidden>
              <div class="qc-vault-codehead">
                <span data-vault-code-name>Source Viewer</span>
              </div>
              <pre><code data-vault-code-pre></code></pre>
            </div>
          </div>
        </div>
      </div>
    </section>
    {cta_band("Need CFD-to-ML pipelines or physics-constrained neural operators?", "Available for foundational physics data engines, automated CAD-to-mesh workflows, and scientific machine learning architectures.")}
    """
    extra = (
        '\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v=' + v("assets/v3/quantum-cfd.css") + '">'
        '\n  <script defer src="assets/v3/periastra-flow.js?v=' + v("assets/v3/periastra-flow.js") + '"></script>'
        '\n  <script defer src="assets/v3/quantum-cfd.js?v=' + v("assets/v3/quantum-cfd.js") + '"></script>'
    )
    page(
        "quantum-cfd-ml.html",
        body,
        title=f"Cryo-TPMS Multiphysics CFD & Neural Operators | {NAME}",
        description="Automated 3D Helical Gyroid-Tesla CAD (.stl) to C++17 Multigrid Navier-Stokes CFD with Quantum Debye-Casimir-Kapitza boundary physics and Physics-Constrained Spectral U-FNO benchmarks.",
        active="quantum-cfd-ml",
        transparent=True,
        og_image="assets/og-periastra.png",
        extra=extra,
    )



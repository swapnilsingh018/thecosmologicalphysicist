from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar

def build_solutions():
    def sol_slider(name, label, lo, hi, step, val, default_txt):
        return (
            f'<label class="sol-slider"><span class="sol-slider-top"><span>{label}</span>'
            f'<output data-out="{name}">{default_txt}</output></span>'
            f'<input type="range" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
        )

    sol_assets = (
        '\n  <link rel="stylesheet" href="assets/v3/solutions.css?v=' + v("assets/v3/solutions.css") + '">'
        '\n  <script defer src="assets/v3/periastra-flow.js?v=' + v("assets/v3/periastra-flow.js") + '"></script>'
        '\n  <script defer src="assets/v3/solutions.js?v=' + v("assets/v3/solutions.js") + '"></script>'
    )

    # ---- 1. RESEARCH-TO-PROFIT IMPACT & WORKFLOW ARCHITECTURE ----
    tracks = [
        ("Simulation Assurance", "Full verification report", "OpenFOAM &amp; FEA Convergence Assurance",
         "For thermal, structural, and hardware teams losing weeks to diverging meshes, suspect turbulence wall functions, or unphysical heat leakage.",
         ["Full mesh-independence & Grid Convergence Index (GCI) proof", "Discrete energy & mass residual certification (< 10⁻⁶ / < 10⁻⁸)", "y+ boundary-layer & coupled CHT solver verification (RANS SST k-ω)", "Reproducible solver patches + automated regression suite"],
         "Impact: Prevents €50k–€250k+ hardware respins and removes weeks of pre-prototype solver debug.",
         "contact.html?area=Simulation%20study%20(CFD%2C%20thermal%2C%20structural)&timeline=Within%202%20weeks&summary=Interested%20in%20OpenFOAM%20%2F%20FEA%20Verification%20and%20Convergence%20Assurance.#inquire"),
        ("Surrogate Systems", "Full codebase delivery", "Cold Plate & Battery Thermal Digital Twin + POD Surrogate",
         "Replace multi-hour 3D CFD queues with a conservation-exact PyTorch/JAX surrogate running in sub-millisecond inference across unseen power maps.",
         ["Coupled CHT simulation matrix (OpenFOAM + C++17 FVM reference)", "5-member POD-conserved neural residual ensemble (0.057% mean balance residual)", "Epistemic Ensemble + Mahalanobis Trust Gate (94.7% ID certification; flags OOD extrapolation)", "Open-source deployment + interactive parameter explorer"],
         "Throughput gain: >10⁵× evaluation speedup (0.05 ms) + 57× lower energy leakage than unconstrained neural nets.",
         "contact.html?area=Scientific%20machine%20learning&timeline=2%E2%80%934%20weeks&summary=Interested%20in%20a%20Cold%20Plate%20or%20Battery%20Thermal%20Digital%20Twin%20%2B%20POD%20Surrogate.#inquire"),
        ("Diagnostics &amp; UQ", "Calibrated risk bounds", "Bayesian Sensor Inversion &amp; Preventive Fault Detection",
         "Turn noisy test-rig or field sensor CSV telemetry into calibrated physical parameters, error bars, and early degradation alerts.",
         ["Hierarchical PyMC / emcee / Cobaya MCMC posterior pipeline", "Cross-chain convergence proof (R-hat ≤ 1.01) + posterior predictive checks", "Blind injection-recovery calibration (95% credible coverage tested)", "Automated diagnostic pipeline flagging TIM delamination & fouling"],
         "Uptime protection: Recovers hidden degradation within 95% credible bounds across >90% of blind fault scenarios.",
         "contact.html?area=Bayesian%20modelling%20or%20data%20analysis&timeline=Within%202%20weeks&summary=Interested%20in%20Bayesian%20Calibration%20and%20Sensor%20Fault%20Inversion.#inquire"),
        ("AI Labs &amp; Frontier R&amp;D", "Deterministic graders", "Custom Scientific AI &amp; Frontier Physics Benchmark Suites",
         "Designed for reasoning-model post-training teams and deep-tech R&amp;D requiring verifiable derivations, symbolic verification, and executable C++/Python graders.",
         ["Graduate PDE, QFT, GR, and cosmology verification tasks", "Arbitrary-precision symbolic cross-checks & CI-ready unit tests", "Nonlinear dispersive, acoustic, and coupled soliton benchmarks", "Adversarial rubric design catching silent gauge & sign drift"],
         "Verification guarantee: Every analytical derivation and numerical residual is verified to machine precision.",
         "contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&timeline=Within%202%20weeks&summary=Interested%20in%20Custom%20Physics%20SciML%20or%20Frontier%20Physics%20Benchmark%20work.#inquire"),
    ]
    pkg_html = ""
    for i, (tag, scope, title, desc, items, roi, href) in enumerate(tracks):
        lis = "".join(f"<li>{e(x)}</li>" for x in items)
        cls = "sol-pkg featured" if i == 1 else "sol-pkg"
        pkg_html += f"""
          <li class="{cls}">
            <div>
              <div class="sol-pkg-top"><span class="sol-badge">{tag}</span><span class="sol-turnaround">{scope}</span></div>
              <h3>{title}</h3>
              <p class="sol-pkg-desc">{desc}</p>
              <ul class="sol-pkg-list" style="margin-top:.95rem">{lis}</ul>
            </div>
            <div>
              <div class="sol-roi-pill">{roi}</div>
              <div class="actions" style="margin-top:1rem"><a class="btn btn-primary" href="{e(href)}">Scope technical brief</a></div>
            </div>
          </li>"""

    bridges = [
        ("arXiv:2509.06799 · arXiv:2611.08491", "Stability Walls &amp; High-Precision RG Flows → Pre-Prototype Respin Prevention",
         "Three-loop renormalization group beta functions, Padé resummation, and multi-parameter stability boundaries verified to 50+ decimal digits.",
         "Catches physical, structural, and numerical regime collapse before tooling or silicon tape-out—preventing €50k–€250k+ prototype respins."),
        ("C++17 FVM · POD-Conserved Ensembles", "Exact Flux Conservation → >10⁵× Faster Design Loops Without License Bloat",
         "Coupled conjugate heat transfer finite-volume solvers paired with global energy-conserving POD residual neural surrogates (0.057% balance error).",
         "Compresses 2–6 hr 3D CFD queues to 0.05 ms while displacing €25k–€85k/yr in recurring commercial CAE seats across product variants."),
        ("JWST Out-of-Field ML · Multi-Chain MCMC", "Blind Distribution-Shift Generalization → Field Uptime &amp; Sensor Margin",
         "Tested non-Gaussian anomaly classification (0.984 AUC across held-out fields) and hierarchical MCMC inversion verified to R-hat &le; 1.002.",
         "Detects early TIM delamination, microchannel fouling, and manufacturing drift within 95% credible intervals (91.7% recovery) before throttling."),
        ("Annals of Physics 495 &amp; 496", "Covariant Phase-Space &amp; Symbolic PDE Pipelines → Verifiable Frontier AI",
         "Closed-form relativistic dispersion relations, gauge-invariant perturbation operators, and automated SymPy-to-numerical cross-verification.",
         "Equips reasoning-model post-training and defense/deep-tech teams with deterministic physics evaluation suites free of subtle hallucinated signs."),
    ]
    bridge_html = ""
    for meta, title, r_core, p_mech in bridges:
        bridge_html += f"""
          <article class="sol-bridge-card">
            <span class="sol-sec-tag">{meta}</span>
            <h3>{title}</h3>
            <div class="sol-bridge-split">
              <div class="sol-bridge-col">
                <h4>Published Research Core</h4>
                <p>{r_core}</p>
              </div>
              <div class="sol-bridge-col">
                <h4>Engineering &amp; Cost Impact</h4>
                <p>{p_mech}</p>
              </div>
            </div>
          </article>"""

    impact_body = f"""
    <section class="sol-hero">
      <canvas class="sol-hero-canvas" data-sol-hero aria-hidden="true"></canvas>
      <div class="wrap sol-hero-grid">
        <div>
          <p class="sol-kicker">Research translation · Physics-grounded engineering performance</p>
          <h1>Physics That Prevents Respins, License Overhead &amp; Black-Box Drift</h1>
          <p class="lede">Slow commercial CFD queues, unconstrained neural surrogates, and uncalibrated sensor noise slow down hardware and AI engineering teams. Exact conservation solvers, stability bounds, and Bayesian inversion turn directly into verified yield and throughput.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#buyer-lens">Select your bottleneck</a>
            <a class="btn" href="#stress-test">Run failure stress-test</a>
            <a class="btn" href="#roi">Model 12-month margin impact</a>
          </div>
        </div>
        <aside class="sol-hero-proof" aria-label="Verified performance gains">
          <dl>
            <div><dt>Surrogate speedup</dt><dd>&gt;10⁵× vs. CFD</dd></div>
            <div><dt>Energy leakage gap</dt><dd>57× tighter vs. MLP</dd></div>
            <div><dt>JWST out-of-field ML</dt><dd>0.984 AUC</dd></div>
            <div><dt>Blind fault coverage</dt><dd>91.7% (95% CI)</dd></div>
          </dl>
        </aside>
      </div>
    </section>

    <section class="sol-kpi-band" aria-label="Measurable client gains">
      <div class="wrap">
        <dl class="sol-kpi-row">
          <div><dt>Annual CAE seat licenses displaced</dt><dd>€25k–€85k</dd></div>
          <div><dt>Verified POD inference latency</dt><dd>0.05 ms</dd></div>
          <div><dt>In-distribution error reduction</dt><dd>2.3× tighter</dd></div>
          <div><dt>OOD extrapolation trust recall</dt><dd>100.0%</dd></div>
        </dl>
      </div>
    </section>

    <nav class="sol-subnav" aria-label="Impact page simulations and workflows">
      <div class="wrap sol-subnav-links">
        <a href="#buyer-lens">Bottleneck Diagnosis</a>
        <a href="#live-twin">Live 2.5D CFD Wake</a>
        <a href="#stress-test">Conservation Stress-Test</a>
        <a href="#live-uq">Live Bayesian MCMC</a>
        <a href="#flow-pipeline">End-to-End Signal Flow</a>
        <a href="#bridges">Research → P&amp;L</a>
        <a href="#case-matrix">Periastra Case Matrix</a>
        <a href="#roi">12-Month Margin Model</a>
        <a href="#tracks">Engagement Tracks</a>
        <a href="#frontier-evals">Frontier AI Evals</a>
        <a href="#specimens">Verification Artifacts</a>
      </div>
    </nav>

    <div class="wrap">
      <section class="sol-section" id="buyer-lens" aria-labelledby="h-lens">
        <div class="sol-sec-head">
          <h2 id="h-lens">Engineering Bottlenecks &amp; Physical Failure Modes</h2>
          <span class="sol-sec-tag">Select a problem to inspect failure mode and method</span>
        </div>
        <p class="sol-intro">Engineering delays and hardware respins trace back to specific numerical and physical failure modes. Select a bottleneck below to inspect what fails in standard workflows, how exact conservation resolves it, and what ships in the repository.</p>
        <div data-sol-lens>
          <div class="sol-lens-tabs" role="tablist" aria-label="Engineering challenges">
            <button class="sol-lens-btn" type="button" role="tab" aria-selected="true" data-lens="cooling">AI Cooling &amp; Silicon Hotspots</button>
            <button class="sol-lens-btn" type="button" role="tab" aria-selected="false" data-lens="licenses">License Overhead &amp; CFD Queues</button>
            <button class="sol-lens-btn" type="button" role="tab" aria-selected="false" data-lens="sciml">Unverified Neural Surrogates</button>
            <button class="sol-lens-btn" type="button" role="tab" aria-selected="false" data-lens="telemetry">Noisy Rig &amp; Field Degradation</button>
            <button class="sol-lens-btn" type="button" role="tab" aria-selected="false" data-lens="benchmarks">Frontier AI Reasoning Evals</button>
          </div>
          <div class="sol-lens-card" role="tabpanel">
            <div class="sol-lens-grid">
              <div class="sol-lens-pane">
                <span class="sol-lens-tag">Bottleneck &amp; failure mode</span>
                <h3 data-lens-bleed-title>Sub-millisecond throttling &amp; unnoticed hotspot skew above 1.5 kW</h3>
                <p data-lens-bleed-desc>Air cooling hits a physical wall around ~1 kW per chip. Generic steady CFD takes hours per CAD tweak, while unconstrained neural surrogates leak 3.27%–8%+ energy balance under sudden power surges.</p>
                <ul class="sol-lens-list" data-lens-bleed-list>
                  <li>Microchannel flow maldistribution hides die hot spots until prototype burn-in</li>
                  <li>Standard MLPs silently under-predict junction temperature spikes out-of-distribution</li>
                  <li>Physical respin cycles cost €50k–€250k+ and weeks of lost compute deployment</li>
                </ul>
              </div>
              <div class="sol-lens-pane cure">
                <span class="sol-lens-tag">Conserved formulation</span>
                <h3 data-lens-cure-title>Flux-Locked POD Digital Twin + Coupled C++17 / OpenFOAM CHT</h3>
                <p data-lens-cure-desc>Derived from exact discrete finite-volume energy conservation (&lt;10⁻⁸ residual) paired with a 5-member POD residual neural ensemble and epistemic OOD gating.</p>
                <ul class="sol-lens-list" data-lens-cure-list>
                  <li>0.05 ms surrogate evaluation (&gt;10⁵× faster than 3D commercial CFD sweeps)</li>
                  <li>0.057% energy conservation error (57× tighter than unconstrained MLPs)</li>
                  <li>100% Out-of-Distribution Trust Gate recall flags unsafe loads automatically</li>
                </ul>
              </div>
            </div>
            <div class="sol-lens-foot">
              <div class="sol-lens-meta">
                <strong data-lens-delta>P&amp;L impact: Protects €50k–€250k+ hardware respins &amp; compresses parametric sweeps from days to milliseconds</strong>
                <span data-lens-artifact>First 14-day artifact: Verified GCI mesh report + zero-seat PyTorch/JAX POD thermal twin</span>
              </div>
              <a class="btn btn-primary" data-lens-cta href="contact.html?area=Simulation%20study%20(CFD%2C%20thermal%2C%20structural)&timeline=Within%202%20weeks&summary=We%20want%20to%20eliminate%20thermal%20throttling%20%2F%20prototype%20respin%20risk%20using%20coupled%20CHT%20verification%20and%20a%20conserved%200.05%20ms%20POD%20thermal%20twin.#inquire">Take this challenge to brief</a>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="live-twin" aria-labelledby="h-fluid">
        <div class="sol-sec-head">
          <h2 id="h-fluid">Live Coupled 2.5D Micro-Pin Flow &amp; Conjugate Thermal Twin</h2>
          <span class="sol-sec-tag">Real-time Lagrangian advection + thermal wake field</span>
        </div>
        <p class="sol-intro">Observe coupled velocity streamlines, staggered copper pin-fin wakes, and downstream junction heating running simultaneously in your browser. Adjust heat flux, coolant velocity, and partial channel fouling below to watch thermal hotspots form and trigger the OOD Trust Gate cleanly.</p>
        <div class="sol-workbench" data-sol-fluid>
          <div class="sol-wb-bar">
            <span class="sol-wb-title">Staggered Pin-Fin Coolant Flow &amp; FVM Thermal Wake (Live)</span>
            <a class="text-link" href="projects/thermal-digital-twin.html">Inspect 3D/2D CHT Solver &amp; Verification</a>
          </div>
          <div class="sol-wb-grid">
            <div class="sol-canvas-card">
              <canvas width="680" height="365" role="img" aria-label="Live animated micro-pin fluid wake and conjugate heat transfer thermal field"></canvas>
              <div class="sol-canvas-cap"><span><strong>Live coupled FVM/POD representation:</strong> Lagrangian coolant tracers deflect around staggered pin-fins and track thermal wake growth toward 85 °C safety ceiling.</span></div>
            </div>
            <div class="sol-controls">
              <div>
                <div class="sol-stress-modes" role="group" aria-label="Operating scenario presets">
                  <button class="sol-mode-btn" type="button" data-fl-preset="chip" aria-pressed="true">AI Chip Pin-Fin (Nominal)</button>
                  <button class="sol-mode-btn" type="button" data-fl-preset="surge" aria-pressed="false">Power Surge (OOD)</button>
                  <button class="sol-mode-btn" type="button" data-fl-preset="fault" aria-pressed="false">Fouled Channel Fault</button>
                </div>
                <div class="sol-sliders" style="margin-top:.75rem">
                  {sol_slider("flux", "Surface heat flux", 60, 185, 5, 115, "115 W/cm²")}
                  {sol_slider("vel", "Inlet flow velocity", 0.6, 3.2, 0.1, 1.8, "1.8 m/s")}
                  {sol_slider("block", "Channel blockage / fouling", 0, 35, 1, 6, "6%")}
                </div>
              </div>
              <dl class="sol-out-grid">
                <div><dt>Peak silicon temperature</dt><dd class="hot" data-kpi="fl_tj">73.8 °C</dd></div>
                <div><dt>POD conservation residual</dt><dd data-kpi="fl_err">0.056% (&lt;0.1%)</dd></div>
                <div><dt>Surrogate evaluation</dt><dd data-kpi="fl_lat">0.05 ms POD</dd></div>
                <div><dt>Trust Gate status</dt><dd class="hot" data-kpi="fl_mode">In-Envelope Certified</dd></div>
              </dl>
              <div class="actions" style="margin-top:.25rem">
                <a class="btn btn-primary" href="#roi">Model 12-month margin impact</a>
                <a class="btn" href="projects/thermal-digital-twin.html">Inspect FVM study</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="stress-test" aria-labelledby="h-stress">
        <div class="sol-sec-head">
          <h2 id="h-stress">Live Proof: What Fails When Solvers Skip Conservation Laws</h2>
          <span class="sol-sec-tag">Interactive extrapolation stress-test</span>
        </div>
        <p class="sol-intro">Black-box ML looks accurate on textbook benchmarks until power load, flow rate, or geometry stretches past training samples. Switch operating regimes below to see why unconstrained approximations hide fatal hardware errors while POD projection plus our Trust Gate holds.</p>
        <div class="sol-workbench" data-sol-stress>
          <div class="sol-wb-bar">
            <span class="sol-wb-title">Conservation Leakage Under Operating Load Stretch</span>
            <a class="text-link" href="#frontier-evals">Frontier SciML &amp; AI eval standards</a>
          </div>
          <div class="sol-wb-grid">
            <div class="sol-canvas-card">
              <canvas width="640" height="335" role="img" aria-label="Comparison of energy conservation error between unconstrained black-box MLP and conserved POD digital twin under extrapolation stress"></canvas>
              <div class="sol-canvas-cap"><span><strong>Verified benchmark behaviour:</strong> beyond 1.25× load stretch, standard ML drifts silently upward while the Trust Gate flags the excursion and holds conservation within 0.06%.</span></div>
            </div>
            <div class="sol-controls">
              <div>
                <div class="sol-stress-modes" role="group" aria-label="Stress preset modes">
                  <button class="sol-mode-btn" type="button" data-surge="1.0" aria-pressed="false">1.00× Nominal Spec</button>
                  <button class="sol-mode-btn" type="button" data-surge="1.5" aria-pressed="true">1.50× Thermal Surge</button>
                  <button class="sol-mode-btn" type="button" data-surge="1.95" aria-pressed="false">1.95× Severe OOD</button>
                </div>
                {sol_slider("surge", "Operating load stretch", 0.95, 2.15, 0.05, 1.5, "1.50× Nominal")}
              </div>
              <dl class="sol-out-grid">
                <div><dt>Unconstrained ML blind error</dt><dd class="hot" data-kpi="mlptemp">+5.3 °C unpredicted</dd></div>
                <div><dt>Conserved POD residual</dt><dd data-kpi="poderr2">0.050% residual</dd></div>
                <div><dt>Trust Gate assurance</dt><dd class="hot" data-kpi="gate2">OOD Flagged → FVM</dd></div>
                <div><dt>Business exposure</dt><dd data-kpi="exposure">Early drift caught</dd></div>
              </dl>
              <div class="actions" style="margin-top:.25rem">
                <a class="btn btn-primary" href="#roi">Model annual financial impact</a>
                <a class="btn" href="#specimens">Inspect verification code</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="live-uq" aria-labelledby="h-uq">
        <div class="sol-sec-head">
          <h2 id="h-uq">Live Bayesian MCMC Posterior &amp; Sensor Fault Inversion</h2>
          <span class="sol-sec-tag">Real-time multi-chain walker convergence (R-hat &le; 1.002)</span>
        </div>
        <p class="sol-intro">Deterministic curve fits collapse when sensors drift or heat pathways degrade unequally. Watch four coupled Markov chains explore the correlated posterior parameter space (TIM delamination vs. microchannel fouling), building calibrated 95% credible intervals instead of brittle point guesses.</p>
        <div class="sol-workbench" data-sol-mcmc>
          <div class="sol-wb-bar">
            <span class="sol-wb-title">4-Chain Posterior Walker Swarm &amp; Marginal Fault Density</span>
            <a class="text-link" href="services.html#inference">Bayesian inference service details</a>
          </div>
          <div class="sol-wb-grid">
            <div class="sol-canvas-card">
              <canvas width="680" height="365" role="img" aria-label="Animated 4-chain Bayesian MCMC walkers converging on correlated defect posterior contours"></canvas>
              <div class="sol-canvas-cap"><span><strong>Calibrated UQ proof:</strong> left plots 4 live Markov chains converging inside the 95% credible contour; right shows marginal posterior fault density.</span></div>
            </div>
            <div class="sol-controls">
              <div class="sol-sliders">
                {sol_slider("noise", "Field sensor noise σ", 1.0, 12.0, 0.5, 4.0, "±4.0%")}
                {sol_slider("defect", "Hidden TIM defect severity", 4, 28, 1, 16, "16% void")}
              </div>
              <dl class="sol-out-grid">
                <div><dt>Convergence diagnostic</dt><dd class="hot" data-kpi="rhat">1.001 (&le;1.01)</dd></div>
                <div><dt>Blind fault recovery</dt><dd data-kpi="cov">91.7% (95% CI)</dd></div>
                <div><dt>Inferred defect interval</dt><dd data-kpi="void">16.0% ± 1.6%</dd></div>
                <div><dt>Diagnostic decision</dt><dd class="hot" data-kpi="mcalert">TIM Fault Diagnosed</dd></div>
              </dl>
              <div class="actions" style="margin-top:.25rem">
                <button class="btn btn-primary" type="button" data-mcmc-inject>Inject New Synthetic Fault</button>
                <a class="btn" href="contact.html?area=Bayesian%20modelling%20or%20data%20analysis&timeline=Within%202%20weeks&summary=Looking%20for%20Bayesian%20MCMC%20sensor%20calibration%20and%20fault%20inversion.#inquire">Scope UQ Pipeline</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="flow-pipeline" aria-labelledby="h-flow">
        <div class="sol-sec-head">
          <h2 id="h-flow">End-to-End Physics-to-Profit Signal Flow</h2>
          <span class="sol-sec-tag">Interactive closed-loop verification architecture</span>
        </div>
        <p class="sol-intro">Follow how physical geometry or field telemetry moves through deterministic open-source solvers, conservation-projected surrogates, and our self-checking out-of-distribution feedback loop into permanent internal engineering margin. Click any stage to inspect its gate criteria.</p>
        <div class="sol-workbench" data-sol-flow>
          <div class="sol-wb-bar">
            <span class="sol-wb-title">Closed-Loop Numerical &amp; Surrogate Control Architecture</span>
            <div class="sol-stress-modes" role="group" aria-label="Pipeline stage selector" style="margin:0">
              <button class="sol-mode-btn" type="button" data-flow-stage="0" aria-pressed="false">CAD &amp; Field</button>
              <button class="sol-mode-btn" type="button" data-flow-stage="1" aria-pressed="false">FVM / OpenFOAM</button>
              <button class="sol-mode-btn" type="button" data-flow-stage="2" aria-pressed="true">POD Surrogate</button>
              <button class="sol-mode-btn" type="button" data-flow-stage="3" aria-pressed="false">OOD + MCMC Gate</button>
              <button class="sol-mode-btn" type="button" data-flow-stage="4" aria-pressed="false">Margin Retained</button>
            </div>
          </div>
          <div class="sol-flow-canvas-wrap">
            <canvas width="960" height="440" role="img" aria-label="Interactive 5-stage engineering simulation and conservation feedback pipeline"></canvas>
          </div>
          <div class="sol-flow-detail">
            <div>
              <span class="sol-sec-tag">Selected Pipeline Node</span>
              <h3 data-flow-title>Flux-Locked POD Residual Digital Twin</h3>
              <p data-flow-desc>Trains 5-member ensemble projecting directly onto energy-conserving spatial modes.</p>
            </div>
            <div class="sol-flow-col">
              <strong>Verification Gate</strong>
              <p data-flow-gate>0.057% global energy conservation error (57× tighter than black-box MLP).</p>
            </div>
            <div class="sol-flow-col">
              <strong>Corporate Margin Lever</strong>
              <p data-flow-pnl>Compresses 2–6 hr 3D CFD queues to 0.05 ms sweeps (&gt;10⁵× speedup).</p>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="bridges" aria-labelledby="h-bridges">
        <div class="sol-sec-head">
          <h2 id="h-bridges">Translating Published Physics Into Corporate P&amp;L Value</h2>
          <span class="sol-sec-tag">Direct mapping from peer-reviewed methods to business outcomes</span>
        </div>
        <p class="sol-intro">Companies rarely fail from a lack of software dashboards; they lose margin when approximations break outside training envelopes or meshes silently drift from physical conservation laws. Each pillar below turns exact theoretical tools into operational savings.</p>
        <div class="sol-bridge-grid">{bridge_html}</div>
      </section>

      <section class="sol-section" id="case-matrix" aria-labelledby="h-matrix">
        <div class="sol-sec-head">
          <h2 id="h-matrix">Commercial Outcomes &amp; Quantified Client Case Matrix</h2>
          <span class="sol-sec-tag">Periastra PNN · Periastra RLVR · Periastra Guard</span>
        </div>
        <p class="sol-intro">Measured failure elimination across hardware engineering, thermal-fluid simulation, and frontier AI post-training. Every figure below is verified in-repository against baseline MLPs, Soft-PINNs, and naive graders with reproducible test suites.</p>
        <ul class="sol-matrix-grid">
          <li class="sol-matrix-card">
            <div>
              <span class="sol-sec-tag">Certified Hybrid PNN · Apache-2.0</span>
              <h3>Periastra PNN</h3>
              <p class="sol-matrix-domain">AI Cold Plates · 16-Hi 3D-HBM4 · EV 4C Batteries · HTS Fusion Magnets</p>
              <dl class="sol-matrix-kpis">
                <div><dt>Periastra False Clears</dt><dd class="is-gold">0 / 200 (0.0%)</dd></div>
                <div><dt>Soft-PINN / MLP Clears</dt><dd class="is-risk">43 / 200 (21.5%)</dd></div>
                <div><dt>1st-Law Closure</dt><dd class="is-gold">7.60&times;10<sup>&minus;15</sup></dd></div>
                <div><dt>Conformal Coverage</dt><dd>96.3% (95% target)</dd></div>
              </dl>
              <p class="sol-matrix-outcome">Eliminates silent out-of-distribution thermal and quench sign-offs that cause €50k–€250k+ prototype respins, routing wall-straddling queries automatically to exact FVM.</p>
            </div>
            <div class="actions" style="margin-top:.25rem">
              <a class="btn btn-primary" href="contact.html?area=Scientific%20machine%20learning&amp;timeline=Within%202%20weeks&amp;summary=Scoping%20a%20Periastra%20PNN%20certified%20surrogate%20sprint%20(0%2F200%20false%20clearances).#inquire">Scope PNN Sprint</a>
              <a class="btn" href="pnn.html">PNN Workbench</a>
            </div>
          </li>
          <li class="sol-matrix-card">
            <div>
              <span class="sol-sec-tag">PyPI Live · pip install periastra-rlvr</span>
              <h3>Periastra RLVR</h3>
              <p class="sol-matrix-domain">Frontier AI Post-Training · TRL GRPO · Prime Intellect Verifiers</p>
              <dl class="sol-matrix-kpis">
                <div><dt>RLVR Hack Bypass</dt><dd class="is-gold">0 / 190 (0.0%)</dd></div>
                <div><dt>Naive Grader Fooled</dt><dd class="is-risk">114 / 190 (60.0%)</dd></div>
                <div><dt>Reference Solver Pass</dt><dd class="is-gold">90 / 90 (100%)</dd></div>
                <div><dt>CPU Throughput</dt><dd>447.6 /s mean (1,236.6 /s peak)</dd></div>
              </dl>
              <p class="sol-matrix-outcome">Stops Goodhart reward-hacking collapse across 9 procedurally infinite physics &amp; engineering environments, protecting multi-node GPU post-training budgets with SHA-256 receipts.</p>
            </div>
            <div class="actions" style="margin-top:.25rem">
              <a class="btn btn-primary" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&amp;timeline=Within%202%20weeks&amp;summary=Commissioning%20a%20Periastra%20RLVR%20anti-gaming%20physics%20verifier%20suite%20for%20GRPO.#inquire">Scope RLVR Suite</a>
              <a class="btn" href="rlvr.html">RLVR Studio</a>
            </div>
          </li>
          <li class="sol-matrix-card">
            <div>
              <span class="sol-sec-tag">Conservation Runtime · 646 FVM Runs</span>
              <h3>Periastra Guard</h3>
              <p class="sol-matrix-domain">Production PyTorch · OpenFOAM · Cryo-CFD · Fusion MHD · 32-Hi HBM</p>
              <dl class="sol-matrix-kpis">
                <div><dt>Max Thermal Leak</dt><dd class="is-gold">1.26&times;10<sup>&minus;13</sup>%</dd></div>
                <div><dt>Raw Surrogate Leak</dt><dd class="is-risk">22.9% (41.8% Cryo)</dd></div>
                <div><dt>2D MAC Divergence</dt><dd class="is-gold">2.7&times;10<sup>&minus;17</sup></dd></div>
                <div><dt>OOD Escalation Recall</dt><dd>100.0% (94.7% ID cert)</dd></div>
              </dl>
              <p class="sol-matrix-outcome">Drop-in double-precision conservation projector and Mahalanobis/conformal firewall that wraps existing neural surrogates and emits cryptographic SHA-256 verification certificates.</p>
            </div>
            <div class="actions" style="margin-top:.25rem">
              <a class="btn btn-primary" href="contact.html?area=Scientific%20machine%20learning&amp;timeline=Within%202%20weeks&amp;summary=Integrating%20Periastra%20Guard%20conservation%20runtime%20into%20our%20production%20ML%20pipeline.#inquire">Scope Guard Runtime</a>
              <a class="btn" href="lawbench.html">Open LawBench</a>
            </div>
          </li>
        </ul>
      </section>

      <section class="sol-section" id="roi" aria-labelledby="h-roi">
        <div class="sol-sec-head">
          <h2 id="h-roi">12-Month Profit &amp; Engineering Capacity Simulator</h2>
          <span class="sol-sec-tag">Operational drag reduction vs. legacy commercial workflows</span>
        </div>
        <p class="sol-intro">Estimate annual operating margin retained and senior engineering hours reclaimed when OpenFOAM automation, conserved POD surrogates, and calibrated uncertainty quantification replace manual commercial solver queues.</p>
        <div class="sol-workbench" data-sol-roi>
          <div class="sol-wb-bar">
            <span class="sol-wb-title">Cumulative Workflow Drag &amp; Retained Operating Margin (Month 0 – Month 12)</span>
            <a class="text-link" href="projects/thermal-digital-twin.html">Inspect underlying benchmark</a>
          </div>
          <div class="sol-wb-grid">
            <div class="sol-canvas-card">
              <canvas width="640" height="360" role="img" aria-label="12-month cumulative workflow cost and retained operating margin chart"></canvas>
              <div class="sol-canvas-cap"><span><strong>Conservative model:</strong> compares legacy license spend + manual queuing drag + respin exposure against automated OpenFOAM and conserved-surrogate pipelines.</span></div>
            </div>
            <div class="sol-controls">
              <div class="sol-sliders">
                {sol_slider("lic", "Commercial CAE spend", 0, 90, 2, 32, "€32k/yr")}
                {sol_slider("iters", "Design sweeps / qtr", 20, 400, 10, 120, "120/qtr")}
                {sol_slider("hrs", "Legacy hours / run", 1, 36, 1, 8, "8 hrs")}
                {sol_slider("risk", "Respin / thermal risk / qtr", 5, 200, 5, 45, "€45k/qtr")}
              </div>
              <dl class="sol-out-grid">
                <div><dt>Est. Year-1 margin retained</dt><dd class="hot" data-kpi="gain">€54,000</dd></div>
                <div><dt>Throughput acceleration</dt><dd class="hot" data-kpi="mult">18× faster</dd></div>
                <div><dt>Legacy workflow cost cut</dt><dd data-kpi="payback">78% reduction</dd></div>
                <div><dt>Engineering hours reclaimed</dt><dd data-kpi="hours">500 hrs/yr</dd></div>
              </dl>
              <div class="actions" style="margin-top:.25rem">
                <a class="btn btn-primary" data-sol-brief-link href="contact.html#inquire">Send this impact profile as brief</a>
                <a class="btn" href="#live-twin">Back to Cold-Plate Twin</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="sol-section" id="tracks" aria-labelledby="h-pkg">
        <div class="sol-sec-head">
          <h2 id="h-pkg">High-Relevance Engineering Engagement Tracks</h2>
          <span class="sol-sec-tag">Custom scoped to technical bottleneck &amp; risk profile</span>
        </div>
        <p class="sol-intro">Every engagement ships with signed verification evidence (grid independence, discrete conservation residuals, or posterior coverage checks) and documented open-source code—giving internal R&amp;D teams full long-term ownership.</p>
        <ul class="sol-packages">{pkg_html}</ul>
      </section>

      <section class="section" aria-labelledby="h-pil">
        <div class="sol-sec-head">
          <h2 id="h-pil">Verified Physics vs. Unconstrained Surrogates</h2>
          <span class="sol-sec-tag">Verified residuals, GCI bounds, and credible intervals</span>
        </div>
        <ul class="sol-pillars">
          <li><div class="big-num">0.057%</div> <h3>Energy-Conserved AI</h3> <p>Global flux projection eliminates the 3.27%+ energy violation seen in standard black-box PyTorch/PINN surrogates on unseen extreme loads.</p></li>
          <li><div class="big-num">0.49%</div><h3>Verified Grid Convergence</h3><p>Every CFD &amp; FEA deliverable ships with multi-grid Richardson GCI bounds and strict residual budgets before any design decision relies on it.</p></li>
          <li><div class="big-num">91.7%</div><h3>Calibrated Uncertainty</h3><p>Bayesian MCMC inversion quantifies TIM delamination and microchannel fouling within calibrated 95% credible intervals instead of deterministic guesses.</p></li>
        </ul>
      </section>

      <section class="sol-section" aria-labelledby="h-comp">
        <div class="sol-sec-head">
          <h2 id="h-comp">Why Conserved FVM + POD Outperforms Standard Approaches</h2>
          <span class="sol-sec-tag">Tested across 150 ID + 140 severe OOD cases</span>
        </div>
        <div class="sol-table-wrap">
          <table class="sol-table">
            <thead>
              <tr><th>Approach</th><th>Eval Latency</th><th>Energy Balance Error</th><th>Out-of-Distribution Behavior</th><th>License &amp; Overhead</th></tr>
            </thead>
            <tbody>
              <tr><td>Manual 3D Commercial CFD</td><td>2–6 hours / run</td><td>&lt; 0.1% (solver converged)</td><td>Accurate if re-meshed &amp; run manually</td><td>€25k–€85k/yr recurring license overhead</td></tr>
              <tr><td>Unconstrained Black-Box MLP</td><td>0.03 ms</td><td>3.27% ID → 7.58% OOD</td><td>Silent unphysical drift on extreme power/flow skew</td><td>Hidden respin &amp; throttling risk</td></tr>
              <tr><td><strong>Conserved FVM + POD Digital Twin</strong></td><td><strong>0.05 ms (&gt;10⁵×)</strong></td><td><strong>0.057% ID / 0.062% OOD</strong></td><td><strong>94.7% ID cert + out-of-envelope OOD flagging + Bayesian UQ</strong></td><td><strong>Full code ownership · Open solver stack</strong></td></tr>
            </tbody>
          </table>
        </div>
        <details class="verify-drawer">
          <summary>Benchmark Methodology &amp; Verification Spec <span>C++17 FVM · 150 ID + 140 OOD · 60 Blind MCMC Injections</span></summary>
          <div class="verify-drawer-body">
            <div><strong>Discretization &amp; GCI</strong>Four-grid Richardson convergence (36² → 72² → 144² → 288²) certifying 0.49% fine GCI and &lt; 10⁻⁸ discrete enthalpy closure.</div>
            <div><strong>OOD Evaluation Split</strong>140 severe extrapolation tests spanning 2.95 kW power, starved &lt; 1.4 L/min coolant, die skew, and composite TIM + fouling faults.</div>
            <div><strong>Bayesian Calibration</strong>60 blind synthetic fault injections with realistic σ_T = 0.45 °C and σ_p = 0.15 kPa noise achieving 91.7% empirical 95% CI coverage.</div>
            <div><strong>Reproducibility</strong>All public C++17, OpenFOAM, PyTorch, and invariant unit tests are open for inspection in the GitHub repository.</div>
          </div>
        </details>
      </section>

      <section class="sol-section" id="frontier-evals" aria-labelledby="h-evals">
        <div class="sol-sec-head">
          <h2 id="h-evals">Frontier AI Labs: Verifiable Physics Benchmark Standard</h2>
          <span class="sol-sec-tag">For reasoning-model post-training, evals &amp; scientific coding tracks</span>
        </div>
        <p class="sol-intro">Modern reasoning models stall on problems that demand simultaneous symbolic field-theory manipulation, gauge/regularization discipline, and executable numerical convergence tests — or exploit naive scalar graders via shortcuts. Powered by <a href="rlvr.html">Periastra RLVR</a> (<code>0 / 190</code> red-team bypasses vs. <code>114 / 190</code> fooling naive graders), every benchmark task ships with 5-gate Physical IPT and deterministic ground-truth checks.</p>
        <ul class="sol-pillars">
          <li><div class="big-num">0 / 190</div><h3>Anti-Gaming 5-Gate RLVR</h3><p>AST sandboxing, isolated <code>python -I</code> subprocesses, conservation zero-gates, and Buckingham-Π Physical IPT reduce reward-hacking bypasses from 60.0% to 0.0% at 448/s CPU throughput.</p></li>
          <li><div class="big-num">Exact</div><h3>Symbolic-to-Numerical Verification</h3><p>Analytical closed forms cross-checked numerically to arbitrary precision alongside finite-difference / RK4 / FVM unit tests so graders run deterministically in CI.</p></li>
          <li><div class="big-num">R-hat &le; 1.01</div><h3>Reproducible Verification Discipline</h3><p>Full-stack execution across theoretical derivations, automated benchmark harnesses, and statistical convergence diagnostics aligned with peer-review standards.</p></li>
        </ul>
        <div class="actions" style="margin-top:1.35rem">
          <a class="btn btn-primary" href="rlvr.html">Open Periastra RLVR Studio</a>
          <a class="btn" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&amp;timeline=Within%202%20weeks&amp;summary=Commissioning%20a%20Periastra%20RLVR%20verifier%20suite%20or%20private%20physics%20holdout%20eval.#inquire">Scope RLVR / Eval Suite</a>
        </div>
      </section>

      <section class="sol-section" id="specimens" aria-labelledby="h-spec">
        <div class="sol-sec-head">
          <h2 id="h-spec">Verification &amp; Deliverable Artifacts</h2>
          <span class="sol-sec-tag">What actually lands in your repository &amp; CI pipeline</span>
        </div>
        <p class="sol-intro">Every engagement delivers runnable source code, mathematical conservation gates, and reproducible verification suites your engineering team can inspect and run directly.</p>
        <div class="sol-spec-box" data-sol-specimens>
          <div class="sol-spec-head" role="tablist" aria-label="Deliverable verification specimens">
            <button class="sol-spec-tab" type="button" role="tab" aria-selected="true" data-spec-tab="gci">OpenFOAM GCI Gate</button>
            <button class="sol-spec-tab" type="button" role="tab" aria-selected="false" data-spec-tab="pod">Conserved POD Layer</button>
            <button class="sol-spec-tab" type="button" role="tab" aria-selected="false" data-spec-tab="mcmc">Bayesian Fault Identification</button>
            <button class="sol-spec-tab" type="button" role="tab" aria-selected="false" data-spec-tab="grader">Symbolic AI Grader</button>
          </div>
          <div class="sol-spec-body" role="tabpanel">
            <div class="sol-spec-meta">
              <h3 data-spec-title>Signed OpenFOAM / FVM Mesh Independence &amp; Conservation Study</h3>
              <p data-spec-desc>Every CFD/CHT delivery includes multi-grid Richardson GCI bounds and discrete conservation certification so teams never rely on under-resolved meshes.</p>
              <ul class="sol-spec-checks" data-spec-checks>
                <li>Three-grid refinement (48x48 -&gt; 96x96 -&gt; 192x192) with GCI &lt; 0.5%</li>
                <li>Discrete steady-state mass &amp; enthalpy residual &lt; 1e-8 across die &amp; channel</li>
                <li>Reproducible Allrun + pyFoam/fvSolution diff packaged in client Git repo</li>
              </ul>
            </div>
            <pre class="sol-spec-code" data-spec-code># OpenFOAM / C++17 CHT Verification Spec
[GCI_fine]  Richardson 3-grid convergence &lt;= 0.49%   [GATE]
[RESIDUAL]  |Q_in - Q_out| / Q_in &lt; 1e-08            [GATE]
[WALL_Y+]   Boundary-layer wall functions y+ &lt;= 1.5  [GATE]
[HANDOFF]   Reproducible Allrun + fvSolution Git patch</pre>
          </div>
        </div>
        <div class="sol-assurance" aria-label="Engagement assurance">
          <div><strong>Full Code Ownership</strong><span>Open-source Git, Docker &amp; PyTorch/OpenFOAM handoff with zero recurring runtime fees.</span></div>
          <div><strong>NDA &amp; IP Ready</strong><span>Standard confidentiality workflows suited for pre-tape-out hardware and frontier R&amp;D.</span></div>
          <div><strong>Mathematical Proof First</strong><span>Every claim backed by discrete residual bounds, credible intervals, or analytical verification checks.</span></div>
          <div><strong>Direct CET Execution</strong><span>Direct collaboration from Florence across EU &amp; US engineering overlap hours.</span></div>
        </div>
        {engagement_trust_strip()}
      </section>
    </div>
    {cta_band("Want to measure where verified physics saves margin in your stack?", "Share your solver bottleneck, geometry, or noisy field dataset for a tailored technical assessment within one working day.")}"""

    page("impact.html", impact_body,
         title=f"Commercial Impact & Research Translation | {NAME}",
         description="How published research in exact conservation laws, perturbation stability walls, and Bayesian inversion translates into faster R&D throughput, seat independence, and hardware margin.",
         active=None, transparent=True, og_image="assets/og-thermal-twin.png", extra=sol_assets + ld_graph(service=True, org=True))





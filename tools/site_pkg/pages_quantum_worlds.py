from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar
from .pages_essays import ood_torture_block

def build_quantum_worlds():
    def qw_slider(name, label, lo, hi, step, val, default_txt):
        return (
            f'<label class="qw-slider"><span class="qw-slider-top"><span>{label}</span>'
            f'<output data-out="{name}">{default_txt}</output></span>'
            f'<input type="range" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
        )

    atlas_items = [
        ("qm-qft", "QM -> QFT", "τ<sub>DP</sub> ~ ħ / E<sub>G</sub>",
         "Measurement, objective collapse and relativistic causality",
         "Schrödinger evolution preserves norm and superposition globally, yet detectors record single classical branches. Whether decoherence suffices or gravity seeds nonlinear stochastic state reduction at the Diósi–Penrose self-energy threshold without violating microcausality remains unsettled.",
         "iħ ∂<sub>t</sub>|ψ⟩ = Ĥ|ψ⟩  vs.  ΔE<sub>G</sub> ~ G<sub>N</sub> m² / R",
         [("Interactive QM solver", "#regime-1"), ("Covariant phase space", "projects/quantum-phase-space.html")]),
        ("qft-gr", "QFT -> Gravity", "ρ<sub>vac</sub> vs. ρ<sub>Λ</sub>",
         "Vacuum energy and the 120-order cosmological constant gap",
         "Summing zero-point fluctuations of quantum fields up to Planckian or electroweak cutoffs produces an effective stress tensor ~Λ<sub>UV</sub>⁴ that gravitates by 60 to 120 orders of magnitude more strongly than the observed late-time acceleration.",
         "⟨T̂<sub>μν</sub>⟩<sub>vac</sub> ~ −ρ<sub>vac</sub> g<sub>μν</sub>,   ρ<sub>vac</sub> / ρ<sub>obs</sub> ~ 10¹²⁰",
         [("RG flow & cutoff lab", "#regime-2"), ("Running Hubble analysis", "projects/running-hubble.html")]),
        ("qft-gr", "QFT -> Gravity", "μ > M<sub>P</sub>",
         "Perturbative non-renormalizability of Einstein–Hilbert gravity",
         "Because Newton's constant carries negative mass dimension [G<sub>N</sub>] = M⁻², radiative graviton loops generate curvature counterterms R², R<sub>μν</sub> R<sup>μν</sup> and higher powers at every loop order, asking whether asymptotic safety, higher derivatives or extended objects tame the UV.",
         "S<sub>eff</sub> = ∫ d⁴x √−g [ M<sub>P</sub>² R/2 + c₁ R² + c₂ R<sub>μν</sub>² + O(R³/M<sub>P</sub>²) ]",
         [("RG beta flows", "#regime-2"), ("3-loop SUSY HCD", "https://arxiv.org/abs/2509.06799")]),
        ("bh-qg", "Horizons -> QG", "t = t<sub>Page</sub>",
         "Microstate unitarity, firewalls and the interior behind the horizon",
         "Quantum extremal surfaces and replica wormholes reproduce the unitary Page curve envelope from semiclassical path integrals, but they leave open how the exp(S<sub>BH</sub>) microstates dynamically encode radiation correlations and whether infalling observers cross a smooth horizon or a Planckian structure.",
         "S(ℛ) = min<sub>I</sub> ext<sub>I</sub> [ Area(∂I)/(4G<sub>N</sub> ħ) + S<sub>bulk</sub>(ℛ ∪ I) ]",
         [("Kruskal & Page lab", "#regime-3"), ("BH microstates paper", "https://doi.org/10.3103/S088459132504004X")]),
        ("bh-qg", "Horizons -> QG", "ℓ → ℓ<sub>P</sub>",
         "Resolution of classical curvature singularities and horizonless solitons",
         "Penrose–Hawking theorems guarantee geodesic incompleteness inside trapped surfaces under classical energy conditions. Compactified solitons (topological stars), minimal-length GUP phase deformations and quantum bounces aim to replace singularities with finite-curvature cores.",
         "g<sub>yy</sub>(r) = 1 − r<sub>B</sub> / r  (r<sub>B</sub> > r<sub>S</sub>)   or   Δx ≥ ħ√β",
         [("Solitons & GUP lab", "#regime-4"), ("Topological stars", "https://arxiv.org/abs/2405.16190")]),
        ("cosmo", "Cosmology", "H ~ 10¹³ GeV",
         "Moduli stabilization, the de Sitter swampland and cosmic inflation",
         "Positive vacuum energy in flux compactifications demands balancing non-perturbative superpotentials, warping and uplift against runaway decompactification. Near the Kähler stability wall, single-field slow-roll breaks down before reaching asymptotic flatness.",
         "U<sub>σ</sub>(σ<sub>c</sub>) = U<sub>σσ</sub>(σ<sub>c</sub>) = 0,   V<sub>eff</sub> ~ D / σ<sup>p</sup> + …",
         [("Kähler stability wall", "lab.html#kahler"), ("Paper arXiv:2611.08491", "https://arxiv.org/abs/2611.08491")]),
        ("bh-qg", "Horizons -> QG", "g<sub>μν</sub> ← |Ψ⟩",
         "Background independence, the problem of time and holographic emergence",
         "Quantizing the metric directly turns the Hamiltonian constraint into the timeless Wheeler–DeWitt equation ĤΨ[h<sub>ij</sub>] = 0 with no external clock. In AdS holography, bulk connectivity and Ryu–Takayanagi area appear instead to crystallize out of boundary entanglement.",
         "Ĥ<sub>⊥</sub> Ψ[h<sub>ij</sub>, φ] = 0   ↔   S(A) = Area(γ<sub>A</sub>) / (4G<sub>N</sub> ħ)",
         [("RT wedge explorer", "#regime-4"), ("Emergent f(T) gravity", "projects/emergent-ft-gravity.html")]),
        ("cosmo", "Cosmology", "δφ / φ ~ 10⁻⁵",
         "Quantum-to-classical transition of primordial fluctuations and non-Gaussianity",
         "The temperature anisotropies imaged by ACT DR6 and galaxy clustering in DESI DR2 trace vacuum fluctuations stretched across the inflationary horizon. Explaining exact pointer-basis decoherence and ultraviolet sound-cone signatures tests deformed phase-space physics directly against cosmological data.",
         "Δ<sub>ζ</sub>²(k) = H² / (8π² M<sub>P</sub>² ε c<sub>s</sub>),   n<sub>s</sub>, r, f<sub>NL</sub>",
         [("Deformed phase space", "projects/quantum-phase-space.html"), ("ACT DR6 & DESI DR2", "projects/inflation-act-desi.html")]),
    ]
    atlas_html = ""
    for reg, reg_lbl, scale_lbl, title, text, eq, links in atlas_items:
        l_html = "".join(f'<a href="{href}">{e(lbl)}</a>' for lbl, href in links)
        atlas_html += f"""
          <li class="qw-problem" data-regime="{reg}" data-filter-item="{reg}">
            <div class="qw-problem-top"><span class="qw-problem-regime">{e(reg_lbl)}</span><span class="qw-problem-scale">{scale_lbl}</span></div>
            <h3>{e(title)}</h3>
            <p>{text}</p>
            <div class="qw-problem-eq">{eq}</div>
            <div class="qw-problem-links">{l_html}</div>
          </li>"""

    app_items = [
        ("industry", "Near-Term Industry · 1–5 yrs", "Thermal & Semiconductor Systems",
         "AI Data-Center Cold Plates & EV Battery Runaway Certification",
         "Conservation-exact physics surrogates deliver instant junction-temperature and pressure-drop maps (~0.06 ms, >10⁵× faster than 3D CFD) paired with Schur-complement / fold-bifurcation limits adapted from moduli stability walls.",
         "Transfer: FVM flux projection + critical-fold warning guarantees",
         [("Thermal Digital Twin", "projects/thermal-digital-twin.html"), ("Battery Thermal", "projects/battery-thermal-management.html")]),
        ("industry", "Near-Term Industry · 1–5 yrs", "Quantum Photonics & Devices",
         "Superconducting Tunnel Junctions, Waveguides & Integrated Sensors",
         "Exact unitary Crank–Nicolson propagation and split-step Schrödinger solvers design Bragg resonators, Josephson barrier profiles, and dispersion-engineered waveguides without cumulative probability drift.",
         "Transfer: Symplectic Cayley propagators + complex band spectroscopy",
         [("Interactive QM Solver", "#regime-1"), ("Wave Matter Optics", "projects/wave-dark-matter.html")]),
        ("industry", "Near-Term Industry · 1–5 yrs", "Propulsion & Aerodynamics",
         "Zero-Carbon Hydrogen–Ammonia Combustors & Aeroacoustic Blades",
         "Stiff chemical-kinetics ODE/PDE reduction paired with sound-cone acoustic propagation modelling predicts flame-blowout boundaries and cuts trailing-edge tonal noise across propulsion and turbomachinery.",
         "Transfer: Multiscale stiff kinetics + Hessian acoustic metric transport",
         [("H₂/NH₃ Combustion", "projects/ammonia-hydrogen-combustion.html"), ("Bio-Aeroacoustics", "projects/bio-inspired-aeroacoustics.html")]),
        ("frontier", "Frontier R&D · 5–15 yrs", "Quantum Error Correction",
         "Holographic Tensor-Network & qLDPC Fault-Tolerant Architecture",
         "The AdS bulk-boundary Ryu–Takayanagi correspondence maps geometrically onto erasure-resilient quantum codes (HaPPY / MERA lattices), guiding logical qubit encoding, stabilizer placement, and syndrome decoding.",
         "Transfer: S(A) = Area(γ<sub>A</sub>)/(4G<sub>N</sub>ħ) entanglement-wedge code capacity",
         [("Interactive RT Wedge", "#regime-4"), ("Lab Workbench", "lab.html")]),
        ("frontier", "Frontier R&D · 5–15 yrs", "Precision Quantum Metrology",
         "Cold-Atom Interferometers & Optomechanical Planck-Scale Bounds",
         "Covariant Hamiltonian phase-space deformations generate measurable anharmonic phase shifts and minimal-length dispersion tails testable inside cryogenic high-Q cavities and atom-interferometric gravimeters.",
         "Transfer: {x, p} = 1 + βp² symplectic shifts → phase-noise floor",
         [("Covariant Phase Space", "projects/quantum-phase-space.html"), ("Ann. Phys. 495", "https://doi.org/10.1016/j.aop.2026.170708")]),
        ("frontier", "Frontier R&D · 5–15 yrs", "Space Observatories & GW",
         "Gravitational-Wave Horizon Echoes & Primordial Compact-Object Templates",
         "Horizonless 5D topological star solitons and bounce-generated primordial black holes shift quasinormal ringdown modes and stochastic nanohertz backgrounds targeted by LISA, pulsar timing arrays, and 3G interferometers.",
         "Transfer: Compactified cap metrics g<sub>yy</sub>(r) = 1 − r<sub>B</sub>/r → GW templates",
         [("Topological Stars", "https://arxiv.org/abs/2405.16190"), ("PBHs & PTA Signals", "projects/pbh-sigw-bounce.html")]),
        ("future", "Far-Future Horizon · 15+ yrs", "Thermodynamic & Optical Computing",
         "Analogue-Gravity Photonic Processors & Landauer-Limit Reversible Logic",
         "Deformed effective sound cones (c<sub>s</sub> < 1) in nonlinear metamaterials mimic curved causal horizons for all-optical signal trapping, while fast-scrambling saturation theorems bound dissipation in extreme reversible chips.",
         "Transfer: Scrambling time t<sub>scr</sub> ∝ ln S & Hessian optical horizon",
         [("Horizon Lab", "#regime-3"), ("3-Loop RG Regularization", "https://arxiv.org/abs/2509.06799")]),
        ("future", "Far-Future Horizon · 15+ yrs", "Deep-Space Power & Metric Limits",
         "Autonomous Nuclear/RTG Thermal Craft & Vacuum Engineering Feasibility",
         "Rigorous Casimir zero-point stress analysis and Kähler moduli no-go walls separate realizable closed-loop space-power radiators and orbital propulsion from unphysical vacuum-extraction claims.",
         "Transfer: U<sub>σ</sub> = U<sub>σσ</sub> = 0 stability bounds + Bayesian mission autonomy",
         [("Deep-Space Power", "projects/deep-space-power.html"), ("Kähler Stability Wall", "https://arxiv.org/abs/2611.08491")]),
    ]
    apps_html = ""
    for hor, hor_lbl, dom, title, text, trf, links in app_items:
        l_html = "".join(f'<a href="{href}">{e(lbl)}</a>' for lbl, href in links)
        apps_html += f"""
          <li class="qw-app-card" data-filter-item="{hor}">
            <div>
              <div class="qw-app-top">
                <span class="qw-horizon-tag" data-h="{hor}">{e(hor_lbl)}</span>
                <span class="qw-app-domain">{e(dom)}</span>
              </div>
              <h3 style="margin-top:.55rem">{e(title)}</h3>
              <p style="margin-top:.45rem">{e(text)}</p>
            </div>
            <div>
              <div class="qw-transfer-box"><strong>Physics → Tech transfer:</strong> {e(trf.replace('Transfer: ', ''))}</div>
              <div class="qw-problem-links" style="margin-top:.65rem">{l_html}</div>
            </div>
          </li>"""

    body = f"""
    <section class="qw-hero">
      <canvas class="qw-hero-canvas" data-qw-hero aria-hidden="true"></canvas>
      <div class="wrap qw-hero-inner">
        <div>
          <p class="qw-kicker">Theoretical &amp; Computational Quantum Foundations</p>
          <h1>Quantum Worlds</h1>
          <p class="lede">From linear wave mechanics over a fixed clock to covariant phase-space deformations, event-horizon thermodynamics, and the breakdown of smooth spacetime at the Planck length—solved live in the browser alongside the open questions between each regime.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#regime-1">Enter solver I</a>
            <a class="btn" href="quantum-cfd-ml.html">Open Cryo-CFD × ML</a>
            <a class="btn" href="quantum-lab.html">Multiphysics Hub</a>
          </div>
        </div>
        <aside class="qw-hero-meta" aria-label="Fundamental constants and Planck scales">
          <dl>
            <div><dt>Planck length ℓ<sub>P</sub></dt><dd>1.616 × 10⁻³⁵ m</dd></div>
            <div><dt>Planck mass M<sub>P</sub></dt><dd>1.221 × 10¹⁹ GeV</dd></div>
            <div><dt>Vacuum discrepancy</dt><dd>ρ<sub>QFT</sub> / ρ<sub>Λ</sub> ~ 10¹²⁰</dd></div>
            <div><dt>Numerical engines</dt><dd>CN PDE · RK4 · QES · RT</dd></div>
          </dl>
        </aside>
      </div>
    </section>

    <nav class="qc-portal-bar" aria-label="Quantum &amp; Multiphysics Portal">
      <div class="wrap qc-portal-inner">
        <div class="qc-track-switch">
          <a class="qc-track-pill" href="quantum-lab.html"><span class="qc-track-dot"></span><span>Multiphysics Hub</span></a>
          <a class="qc-track-pill" href="quantum-worlds.html" aria-current="page"><span class="qc-track-dot"></span><span>Quantum Worlds</span></a>
          <a class="qc-track-pill" href="quantum-cfd-ml.html"><span class="qc-track-dot cyan"></span><span>Cryo-TPMS CFD × ML</span></a>
          <a class="qc-track-pill" href="fusion-mhd-ml.html"><span class="qc-track-dot emerald"></span><span>Fusion MHD × Adjoint</span></a>
          <a class="qc-track-pill" href="gpu-datacenter-physics.html"><span class="qc-track-dot cyan"></span><span>DiffCool-3D · Datacenter</span></a>
        </div>
        <span class="qw-scale-pill">Focus: <strong data-qw-scale>Constants cube (1/c, ħ, G)</strong></span>
      </div>
    </nav>

    <nav class="qw-rail" aria-label="Physical regimes" style="position:static">
      <div class="wrap qw-rail-inner">
        <ul class="qw-rail-links">
          <li><a href="#cube"><span class="num">0</span> Constants cube</a></li>
          <li><a href="#regime-1"><span class="num">I</span> Quantum mechanics</a></li>
          <li><a href="#regime-2"><span class="num">II</span> Quantum fields &amp; RG</a></li>
          <li><a href="#regime-3"><span class="num">III</span> Horizons &amp; Page curve</a></li>
          <li><a href="#regime-4"><span class="num">IV</span> Quantum gravity</a></li>
          <li><a href="#atlas"><span class="num">V</span> Open questions</a></li>
          <li><a href="#workflows"><span class="num">VI</span> Workflows</a></li>
          <li><a href="#applications"><span class="num">VII</span> Industry &amp; future</a></li>
        </ul>
        <span class="qw-scale-pill">Focus: <strong data-qw-scale>Constants cube (1/c, ħ, G)</strong></span>
      </div>
    </nav>

    <div class="wrap">
      <section class="qw-section" id="cube" aria-labelledby="h-cube">
        <div class="qw-header-row">
          <h2 id="h-cube"><span class="n">0.</span> The Bronstein Cube of Physical Theories</h2>
          <span class="qw-regime-tag">Axis toggles: 1/c, ħ, G<sub>N</sub></span>
        </div>
        <p class="qw-intro">Fundamental physics inhabits a three-parameter cube spanned by relativistic causality (<i>c</i>⁻¹), quantum discreteness (<i>ħ</i>), and dynamical spacetime curvature (<i>G</i><sub>N</sub>). Toggle any constant below to move between effective theories and see where each description loses consistency.</p>
        <div class="qw-cube-grid" data-qw-cube>
          <div class="qw-cube-canvas-wrap">
            <canvas width="640" height="440" role="img" aria-label="Interactive three-dimensional Bronstein cube of physical theories"></canvas>
          </div>
          <div>
            <p class="qw-eq-label">Active vertex</p>
            <h3 data-cube-title style="font-size:1.7rem;margin-top:.2rem">Relativistic Quantum Field Theory</h3>
            <div class="qw-const-switches" role="group" aria-label="Toggle physical constants">
              <button class="qw-switch" type="button" data-const="c" aria-pressed="true"><strong>1 / c</strong><span>Finite causal cone</span></button>
              <button class="qw-switch" type="button" data-const="h" aria-pressed="true"><strong>ħ</strong><span>Quantum commutator</span></button>
              <button class="qw-switch" type="button" data-const="g" aria-pressed="false"><strong>G<sub>N</sub></strong><span>Metric backreaction</span></button>
            </div>
            <div class="qw-problem-eq" data-cube-eq></div>
            <dl class="qw-kpis" style="margin-top:.95rem">
              <div><dt>Characteristic regime</dt><dd data-cube-scale></dd></div>
              <div><dt>Boundary problem</dt><dd>Divergence as ℓ → ℓ<sub>P</sub></dd></div>
            </dl>
            <p class="qw-note" data-cube-desc style="margin-top:.85rem"></p>
          </div>
        </div>
      </section>

      <section class="qw-section" id="regime-1" aria-labelledby="h-r1">
        <div class="qw-header-row">
          <h2 id="h-r1"><span class="n">I.</span> Quantum Mechanics &amp; Path Integrals</h2>
          <span class="qw-regime-tag">Scale ~ 10⁻¹⁰ m · Fixed spacetime, unitary Hilbert space</span>
        </div>
        <p class="qw-intro">Before geometry fluctuates or particles are created, nature obeys a linear unitary flow over flat time. Below runs an exact Crank–Nicolson finite-difference solver for the time-dependent Schrödinger equation, preserving total probability norm ‖<i>ψ</i>‖₂ = 1 to machine precision while mapping local phase arg(<i>ψ</i>) across barriers, wells, and interference cavities.</p>

        <div class="qw-eq-grid">
          <div class="qw-eq-card">
            <span class="qw-eq-label">Unitary dynamics</span>
            <div class="qw-eq-formula"><i>iħ ∂<sub>t</sub>ψ</i>(<i>x,t</i>) = [ −(<i>ħ</i>²/2<i>m</i>)<i>∂<sub>x</sub></i>² + <i>V</i>(<i>x</i>) ] <i>ψ</i>(<i>x,t</i>)</div>
            <p class="qw-eq-note">Advanced numerically via the symplectic Cayley operator <i>U</i> = (<i>I</i> + <i>iΔtĤ</i>/2<i>ħ</i>)⁻¹(<i>I</i> − <i>iΔtĤ</i>/2<i>ħ</i>).</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Feynman sum over histories</span>
            <div class="qw-eq-formula">⟨<i>x<sub>f</sub></i> | <i>e</i><sup>−<i>iĤT/ħ</i></sup> | <i>x<sub>i</sub></i>⟩ = ∫ <i>Dx</i> exp(<i>i S</i>[<i>x</i>] / <i>ħ</i>)</div>
            <p class="qw-eq-note">Dial <i>ħ</i> down in the solver to watch rapid phase cancellations concentrate probability around stationary action paths.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Ehrenfest &amp; Heisenberg</span>
            <div class="qw-eq-formula"><i>d</i>⟨<i>x̂</i>⟩/<i>dt</i> = ⟨<i>p̂</i>⟩/<i>m</i>, &nbsp; Δ<i>x</i> Δ<i>p</i> ≥ ½<i>ħ</i></div>
            <p class="qw-eq-note">Wavepacket reflection and transmission split the wave globally while preserving the canonical commutator [<i>x̂, p̂</i>] = <i>iħ</i>.</p>
          </div>
        </div>

        <div class="qw-sim" data-qw-qm>
          <div class="qw-sim-bar">
            <div class="qw-tabs" role="group" aria-label="Potential presets">
              <button type="button" class="qw-tab" data-qm-preset="barrier" aria-pressed="true">Tunneling barrier</button>
              <button type="button" class="qw-tab" data-qm-preset="doublewell" aria-pressed="false">Double well</button>
              <button type="button" class="qw-tab" data-qm-preset="doublebar" aria-pressed="false">Resonant cavity</button>
              <button type="button" class="qw-tab" data-qm-preset="harmonic" aria-pressed="false">Harmonic trap</button>
            </div>
            <div class="qw-sim-actions">
              <button type="button" class="qw-btn-sm" data-qm-play>Pause</button>
              <button type="button" class="qw-btn-sm" data-qm-reset>Re-launch</button>
            </div>
          </div>
          <div class="qw-sim-body">
            <div class="qw-stage-stack">
              <div class="qw-canvas-box interactive">
                <canvas data-qm-wave width="680" height="350" role="img" aria-label="Unitary time evolution of quantum wavefunction and potential"></canvas>
                <div class="qw-canvas-caption"><span><strong>Spatial wavefunction:</strong> hue encodes phase arg(<i>ψ</i>); dashed line marks ⟨<i>x̂</i>⟩.</span><span>Click canvas to launch packet</span></div>
              </div>
              <div class="qw-canvas-box">
                <canvas data-qm-spec width="680" height="220" role="img" aria-label="Conjugate momentum spectrum"></canvas>
                <div class="qw-canvas-caption"><span><strong>Momentum representation |<i>φ</i>(<i>p, t</i>)|²:</strong> Fourier transform showing reflected and transmitted bands.</span></div>
              </div>
            </div>
            <div class="qw-controls">
              <div class="qw-slider-grid">
                {qw_slider("v0", "Barrier scale V₀", 0, 24, 0.5, 11.0, "11.0")}
                {qw_slider("k0", "Initial momentum p₀", -7.5, 7.5, 0.2, 4.4, "4.4")}
                {qw_slider("hbar", "Effective ħ", 0.35, 1.8, 0.05, 1.0, "1.00")}
                {qw_slider("sig", "Packet width σ₀", 0.45, 1.6, 0.05, 0.85, "0.85")}
              </div>
              <dl class="qw-kpis">
                <div><dt>Probability norm ∫|ψ|² dx</dt><dd data-kpi="norm">1.000000000000</dd></div>
                <div><dt>Right transmission T</dt><dd data-kpi="trans">0.0%</dd></div>
                <div><dt>Uncertainty Δx·Δp</dt><dd data-kpi="uncert">1.000 · (ħ/2)</dd></div>
                <div><dt>Centroid ⟨x̂⟩</dt><dd data-kpi="ehren">-5.40 a₀</dd></div>
              </dl>
              <p class="qw-note"><b>Numerical note:</b> Solved over <i>N</i> = 220 spatial intervals via complex tridiagonal Thomas factorization. Watch how sub-barrier tunneling creates phase-twisted reflected and transmitted tails simultaneously, yet the probability norm holds identically unity.</p>
            </div>
          </div>
        </div>

        <aside class="qw-frontier">
          <div>
            <p class="qw-frontier-head">Open boundary I → II</p>
            <h3>From Hilbert-space amplitudes to relativistic fields &amp; measurement</h3>
            <p>Single-particle wave mechanics treats space as coordinates and time as an unquantized external parameter. Promoting both space and time symmetrically forces second quantization into local operators <i>φ̂</i>(<i>x</i><sup>μ</sup>) with particle creation and annihilation, yet leaves unresolved how a unitary quantum state selects definite macroscopic records.</p>
          </div>
          <ul class="qw-frontier-questions">
            <li><strong>Measurement &amp; Diósi–Penrose scale</strong>Does unitary decoherence explain observed outcomes cleanly, or does gravitational self-energy <i>E</i><sub>G</sub> break linearity for macroscopic superpositions?</li>
            <li><strong>Locality vs. collapse</strong>If reduction were physical rather than effective, how could nonlocal entanglement collapse without breaking Lorentz microcausality [<i>φ̂</i>(<i>x</i>), <i>φ̂</i>(<i>y</i>)] = 0?</li>
          </ul>
        </aside>
      </section>

      <section class="qw-section" id="regime-2" aria-labelledby="h-r2">
        <div class="qw-header-row">
          <h2 id="h-r2"><span class="n">II.</span> Relativistic Quantum Fields, RG Flow &amp; Vacuum Energy</h2>
          <span class="qw-regime-tag">Scale 10⁻¹⁸ – 10⁻³¹ m · Callan–Symanzik scaling &amp; UV divergences</span>
        </div>
        <p class="qw-intro">In quantum field theory, couplings are never constant: virtual loops screen or anti-screen interaction vertices across energy scale <i>μ</i>. Integrating the coupled 1-, 2-, and 3-loop supersymmetric renormalization-group equations reveals how gauge forces approach unification—and why perturbative vacuum energy collides catastrophically with gravity.</p>

        <div class="qw-eq-grid">
          <div class="qw-eq-card">
            <span class="qw-eq-label">Coupled RG flow</span>
            <div class="qw-eq-formula"><i>dα<sub>i</sub></i>⁻¹ / <i>d</i>ln<i>μ</i> = −<i>b<sub>i</sub></i>/(2π) − ∑<sub><i>j</i></sub> <i>B<sub>ij</sub></i>/(8π² <i>α<sub>j</sub></i>⁻¹) − <i>δ</i><sub>HCD</sub><sup>(3L)</sup></div>
            <p class="qw-eq-note">Exact two-loop Standard Model vs. MSSM trajectory plus a 3-loop higher-covariant-derivative scheme shift.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">3-loop SUSY β-functions</span>
            <div class="qw-eq-formula"><i>β</i>(<i>α</i>)/<i>α</i>² = −[ <i>b</i><sub>0</sub> + ∑ <i>c<sub>n</sub></i>(<i>α</i>/4π)<sup><i>n</i></sup> ] / (2π)</div>
            <p class="qw-eq-note">Higher covariant derivative regularization preserves gauge invariance &amp; Ward identities across three-loop threshold graphs.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Zero-point stress tensor</span>
            <div class="qw-eq-formula"><i>ρ</i><sub>vac</sub> = ½ ∑<sub>dof</sub> (−1)<sup>2<i>s</i></sup> ∫<sup><i>Λ</i><sub>UV</sub></sup> <i>d</i>³<i>k</i>/(2π)³ √(<i>k</i>²+<i>m</i>²)</div>
            <p class="qw-eq-note">Uncompensated bosonic/fermionic vacuum modes scale quartically as <i>Λ</i><sub>UV</sub>⁴, driving a ~10¹²⁰ mismatch at Planck scale.</p>
          </div>
        </div>

        <div class="qw-sim" data-qw-rg>
          <div class="qw-sim-bar">
            <div class="qw-tabs" role="group" aria-label="RG visualizer modes">
              <button type="button" class="qw-tab" data-rg-mode="unification" aria-pressed="true">Gauge unification (SM vs. SUSY 3-loop)</button>
              <button type="button" class="qw-tab" data-rg-mode="phases" aria-pressed="false">Flow regimes: QCD, QED &amp; stability</button>
            </div>
          </div>
          <div class="qw-sim-body">
            <div class="qw-stage-stack">
              <div class="qw-canvas-box">
                <canvas data-rg-canvas width="680" height="390" role="img" aria-label="Renormalization group flow trajectories across energy scales"></canvas>
                <div class="qw-canvas-caption"><span><strong>RK4 RG integrator:</strong> faint dashed lines trace Standard Model running; solid lines include SUSY + 3-loop HCD shifts.</span></div>
              </div>
            </div>
            <div class="qw-controls">
              <div class="qw-slider-grid">
                {qw_slider("msusy", "SUSY threshold M<sub>SUSY</sub>", 2.4, 5.5, 0.1, 3.3, "2.0 TeV")}
                {qw_slider("hcd", "3-loop HCD shift δ", -2.5, 2.5, 0.05, 0.4, "0.40")}
                {qw_slider("cutoff", "UV cutoff log₁₀(Λ<sub>UV</sub>)", 3.0, 19.0, 0.2, 16.0, "10¹⁶·⁰ GeV")}
                {qw_slider("ytop", "Top Yukawa y<sub>t</sub> (Mode 2)", 0.7, 1.35, 0.01, 0.99, "0.99")}
              </div>
              <dl class="qw-kpis">
                <div><dt>Nearest convergence scale</dt><dd data-kpi="mgut">10¹⁶·³ GeV</dd></div>
                <div><dt>Coupling triangle miss</dt><dd data-kpi="miss">Δα⁻¹ = 0.00</dd></div>
                <div><dt>Unified coupling inverse</dt><dd data-kpi="a3gut">α<sub>GUT</sub>⁻¹ = 24.5</dd></div>
                <div><dt>Vacuum ratio ρ<sub>vac</sub> / ρ<sub>Λ</sub></dt><dd data-kpi="vac">10¹¹⁰ × ρ<sub>Λ</sub></dd></div>
              </dl>
              <p class="qw-note"><b>Research connection:</b> Three-loop supersymmetric gauge <i>β</i>-functions computed with exponential higher covariant derivative regularization separate genuine anomalous dimensions from scheme-dependent finite shifts.</p>
              <p class="qw-paper-ref">Related paper: <a href="https://arxiv.org/abs/2509.06799">S. K. Singh, Theor. Math. Phys. 229 (2026) · arXiv:2509.06799</a></p>
            </div>
          </div>
        </div>

        <aside class="qw-frontier">
          <div>
            <p class="qw-frontier-head">Open boundary II → III</p>
            <h3>Non-renormalizability of gravity &amp; the vacuum catastrophe</h3>
            <p>In flat Minkowski QFT an additive shift to vacuum energy is invisible. Once coupled to general relativity, every zero-point fluctuation curves spacetime, exposing a 120-order fine-tuning crisis alongside the breakdown of perturbative renormalizability above <i>M</i><sub>P</sub>.</p>
          </div>
          <ul class="qw-frontier-questions">
            <li><strong>Perturbative UV explosion</strong>Because [<i>G</i><sub>N</sub>] = <i>M</i>⁻², every graviton loop demands higher-order curvature invariants, asking whether UV fixed points or string thresholds tame amplitudes.</li>
            <li><strong>Vacuum energy cancellation</strong>Why do radiative contributions scaling as <i>m</i><sub>EW</sub>⁴ or <i>M</i><sub>P</sub>⁴ yield an observed dark energy scale of ~2.3 meV without destabilizing electroweak symmetry?</li>
          </ul>
        </aside>
      </section>

      <section class="qw-section" id="regime-3" aria-labelledby="h-r3">
        <div class="qw-header-row">
          <h2 id="h-r3"><span class="n">III.</span> Curved Spacetime, Event Horizons &amp; the Page Curve</h2>
          <span class="qw-regime-tag">Scale r<sub>s</sub> = 2GM/c² · Bogoliubov modes &amp; horizon thermodynamics</span>
        </div>
        <p class="qw-intro">Below the Planck density, fields can be quantized consistently on a curved classical background metric. Across a black hole horizon, Kruskal analytic continuation mixes positive- and negative-frequency vacuum modes, converting pure collapse into thermal Hawking radiation—and forcing unitarity to confront geometric information loss along the Page curve.</p>

        <div class="qw-eq-grid">
          <div class="qw-eq-card">
            <span class="qw-eq-label">Kruskal &amp; tortoise geometry</span>
            <div class="qw-eq-formula"><i>r</i><sub>*</sub> = <i>r</i> + <i>r<sub>s</sub></i> ln|<i>r/r<sub>s</sub></i> − 1|, &nbsp; <i>UV</i> = (1 − <i>r/r<sub>s</sub></i>) <i>e</i><sup><i>r/r<sub>s</sub></i></sup></div>
            <p class="qw-eq-note">Null rays sit at 45°; incoming vacuum fluctuations split across <i>r</i> = <i>r<sub>s</sub></i> into interior partners and escaping quanta.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Hawking flux &amp; entropy</span>
            <div class="qw-eq-formula"><i>T<sub>H</sub></i> = <i>ħc</i>³ / (8π<i>G<sub>N</sub>Mk<sub>B</sub></i>), &nbsp; <i>S</i><sub>BH</sub> = <i>k<sub>B</sub>c</i>³<i>A</i> / (4<i>G<sub>N</sub>ħ</i>)</div>
            <p class="qw-eq-note">Black hole entropy scales with horizon area, not volume, while angular barriers <i>Γ<sub>ℓ</sub></i>(<i>ω</i>) suppress low-frequency radiation.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Quantum extremal island</span>
            <div class="qw-eq-formula"><i>S</i>(<i>ℛ</i>) = min<sub><i>I</i></sub> ext<sub><i>I</i></sub> [ Area(∂<i>I</i>)/(4<i>G<sub>N</sub>ħ</i>) + <i>S</i><sub>bulk</sub>(<i>ℛ</i> ∪ <i>I</i>) ]</div>
            <p class="qw-eq-note">After the Page time <i>t</i><sub>Page</sub>, a nontrivial interior island dominates the saddle point, bending <i>S</i>(<i>ℛ</i>) downward to zero.</p>
          </div>
        </div>

        <div class="qw-sim" data-qw-horizon>
          <div class="qw-sim-body">
            <div class="qw-stage-stack">
              <div class="qw-canvas-box">
                <canvas data-bh-kruskal width="680" height="330" role="img" aria-label="Kruskal-Szekeres spacetime causal diagram with Hawking pair separation"></canvas>
                <div class="qw-canvas-caption"><span><strong>Kruskal causal plane:</strong> collapsing star crosses <i>T</i> = ±<i>X</i> horizons as entangled Bogoliubov modes split across Region I &amp; II.</span></div>
              </div>
              <div class="qw-stage-split">
                <div class="qw-canvas-box">
                  <canvas data-bh-page width="360" height="225" role="img" aria-label="Page curve comparing semiclassical Hawking growth and unitary island curve"></canvas>
                  <div class="qw-canvas-caption"><span><strong>Unitary Page curve:</strong> QES island turnover.</span></div>
                </div>
                <div class="qw-canvas-box">
                  <canvas data-bh-spec width="360" height="225" role="img" aria-label="Greybody-modulated Hawking emission spectrum"></canvas>
                  <div class="qw-canvas-caption"><span><strong>Hawking flux:</strong> Planckian vs. greybody <i>Γ<sub>ℓ</sub></i>(<i>ω</i>).</span></div>
                </div>
              </div>
            </div>
            <div class="qw-controls">
              <div class="qw-slider-grid">
                {qw_slider("logm", "Mass log₁₀(M / M☉)", -19.0, 2.0, 0.5, 0.5, "3.2 M☉")}
                {qw_slider("evap", "Evaporation t / t_evap", 0.0, 0.98, 0.02, 0.52, "52%")}
                {qw_slider("ell", "Centrifugal barrier ℓ", 0, 2, 1, 1, "ℓ = 1")}
                {qw_slider("scram", "Island rounding δ_scr", 0.02, 1.2, 0.02, 0.2, "0.20")}
              </div>
              <dl class="qw-kpis">
                <div><dt>Schwarzschild radius r<sub>s</sub></dt><dd data-kpi="rs">9.3 km</dd></div>
                <div><dt>Hawking temperature T<sub>H</sub></dt><dd data-kpi="th">1.95×10⁻⁸ K</dd></div>
                <div><dt>Bekenstein–Hawking S<sub>BH</sub></dt><dd data-kpi="sbh">1.0×10⁷⁸ k<sub>B</sub></dd></div>
                <div><dt>Scrambling time t_scr</dt><dd data-kpi="tscr">0.00 s</dd></div>
              </dl>
              <p class="qw-note"><b>Sweep from stellar black holes to primordial PBHs:</b> Drag mass toward 10⁻¹⁹ <i>M</i><sub>☉</sub> (~2×10¹¹ kg) to see <i>T</i><sub>H</sub> cross MeV nuclear scales where evaporation becomes explosive, while S<sub>BH</sub> drops by 38 orders of magnitude.</p>
              <p class="qw-paper-ref">Related paper: <a href="https://doi.org/10.3103/S088459132504004X">S. K. Singh, Kinematics Phys. Celest. Bodies 41 (2025)</a></p>
            </div>
          </div>
        </div>

        <aside class="qw-frontier">
          <div>
            <p class="qw-frontier-head">Open boundary III → IV</p>
            <h3>Microstate unitarity, firewalls &amp; what replaces r = 0</h3>
            <p>While Euclidean replica wormholes compute the entropy envelope cleanly, they remain a semiclassical trace rather than a microscopic Lorentzian Hamiltonian evolution. What carries the exp(<i>S</i><sub>BH</sub>) microstates and whether horizons remain smooth upon infall lies squarely in ultraviolet quantum gravity.</p>
          </div>
          <ul class="qw-frontier-questions">
            <li><strong>Microscopic S-matrix recovery</strong>Do gravitational hair, string microstates or topological horizonless stars reconstruct every phase relation dynamically without remnant paradoxes?</li>
            <li><strong>Inside the curvature wall</strong>Seminal theorems break down as Kretschmann scalars reach ℓ<sub>P</sub>⁻⁴: how does quantized geometry bounce or cap off the central singularity?</li>
          </ul>
        </aside>
      </section>

      <section class="qw-section" id="regime-4" aria-labelledby="h-r4">
        <div class="qw-header-row">
          <h2 id="h-r4"><span class="n">IV.</span> Ultraviolet Completion: Deformed Phase Space, Holography &amp; Moduli</h2>
          <span class="qw-regime-tag">Scale ℓ<sub>P</sub> ~ 1.6×10⁻³⁵ m · Beyond smooth Lorentzian manifolds</span>
        </div>
        <p class="qw-intro">At Planckian momenta, several distinct candidate windows open beyond canonical quantum field theory: covariant deformations of symplectic phase space that enforce a minimum length, holographic bulk reconstruction from boundary entanglement wedges, and smooth higher-dimensional solitons paired with flux-compactification stability walls.</p>

        <div class="qw-eq-grid">
          <div class="qw-eq-card">
            <span class="qw-eq-label">Covariant GUP &amp; sound cone</span>
            <div class="qw-eq-formula">Δ<i>x</i> Δ<i>p</i> ≥ ½<i>ħ</i>(1 + <i>β</i> Δ<i>p</i>²), &nbsp; <i>c<sub>s</sub></i>²(<i>βp</i>²) &lt; 1</div>
            <p class="qw-eq-note">Deformed Hamiltonian geometry bounds localization at Δ<i>x</i><sub>min</sub> = <i>ħ</i>√<i>β</i> and bends effective cosmological acoustic cones.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Ryu–Takayanagi area law</span>
            <div class="qw-eq-formula"><i>S</i>(<i>A</i>) = Area(<i>γ<sub>A</sub></i>)/(4<i>G<sub>N</sub>ħ</i>) = (<i>c</i>/3) ln[(<i>L</i>/π<i>ϵ</i>) sin(<i>θ<sub>A</sub></i>/2)]</div>
            <p class="qw-eq-note">Bulk hyperbolic geometry encodes boundary entanglement gradients geometrically across minimal extremal geodesics <i>γ<sub>A</sub></i>.</p>
          </div>
          <div class="qw-eq-card">
            <span class="qw-eq-label">Compact solitons &amp; folds</span>
            <div class="qw-eq-formula"><i>g<sub>yy</sub></i> = 1 − <i>r<sub>B</sub>/r</i>, &nbsp; <i>U<sub>σ</sub></i>(<i>σ<sub>c</sub></i>) = <i>U<sub>σσ</sub></i>(<i>σ<sub>c</sub></i>) = 0</div>
            <p class="qw-eq-note">Extra-dimensional bubbles pinch off smoothly outside <i>r<sub>S</sub></i>, while Kähler uplift destabilizes volume moduli past a critical fold.</p>
          </div>
        </div>

        <div class="qw-sim" data-qw-qg>
          <div class="qw-sim-bar">
            <div class="qw-tabs" role="group" aria-label="Quantum gravity models">
              <button type="button" class="qw-tab" data-qg-mode="gup" aria-pressed="true">1. Covariant GUP phase space</button>
              <button type="button" class="qw-tab" data-qg-mode="holography" aria-pressed="false">2. Holographic RT wedge</button>
              <button type="button" class="qw-tab" data-qg-mode="moduli" aria-pressed="false">3. Topological stars &amp; Kähler wall</button>
            </div>
          </div>
          <div class="qw-sim-body">
            <div class="qw-stage-stack">
              <div class="qw-canvas-box">
                <canvas data-qg-canvas width="680" height="390" role="img" aria-label="Interactive visualization of quantum gravity frameworks"></canvas>
                <div class="qw-canvas-caption"><span data-qg-caption><strong>Covariant GUP Phase Space &amp; Sound Cone</strong></span></div>
              </div>
            </div>
            <div class="qw-controls">
              <div class="qw-slider-grid">
                {qw_slider("beta", "GUP deformation β (Mode 1)", 0.0, 0.85, 0.02, 0.36, "0.36")}
                {qw_slider("theta", "Boundary arc θ<sub>A</sub> (Mode 2)", 20, 320, 4, 116, "116°")}
                {qw_slider("rblob", "Cap radius r<sub>B</sub>/r<sub>S</sub> (Mode 3)", 0.75, 1.8, 0.05, 1.3, "1.30")}
                {qw_slider("uplift", "Moduli uplift D/D<sub>crit</sub> (Mode 3)", 0.3, 1.5, 0.02, 0.88, "0.88")}
              </div>
              <dl class="qw-kpis">
                <div><dt data-qg-k1-l>Minimal length Δx<sub>min</sub></dt><dd data-qg-k1-v>0.60 ħ/p₀</dd></div>
                <div><dt data-qg-k2-l>Deformation β</dt><dd data-qg-k2-v>0.36 p₀⁻²</dd></div>
                <div><dt data-qg-k3-l>Peak acoustic speed c<sub>s</sub></dt><dd data-qg-k3-v>0.607 c</dd></div>
                <div><dt data-qg-k4-l>Symplectic bracket</dt><dd data-qg-k4-v>1 + 0.36 p²</dd></div>
              </dl>
              <p class="qw-note"><b>Linked research corpus:</b> Each tab parameterizes an active direction investigated across recent single-author and collaborative publications on effective quantum-gravity phase deformations, soliton caps, and moduli folds.</p>
              <p class="qw-paper-ref">Papers: <a href="https://arxiv.org/abs/2604.18647">arXiv:2604.18647</a> · <a href="https://arxiv.org/abs/2405.16190">arXiv:2405.16190</a> · <a href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491</a></p>
            </div>
          </div>
        </div>
      </section>

      <section class="qw-section" id="atlas" aria-labelledby="h-atlas">
        <div class="qw-header-row">
          <h2 id="h-atlas"><span class="n">V.</span> Open Questions Across Regimes</h2>
          <span class="qw-regime-tag">8 unresolved problems from collapse to the Planck wall</span>
        </div>
        <div class="qw-atlas-controls" data-filter-group>
          <div class="chips" role="group" aria-label="Filter open questions by regime">
            <button type="button" class="chip" data-filter-val="all" aria-pressed="true">All (8)</button>
            <button type="button" class="chip" data-filter-val="qm-qft" aria-pressed="false">QM → QFT</button>
            <button type="button" class="chip" data-filter-val="qft-gr" aria-pressed="false">QFT → Gravity</button>
            <button type="button" class="chip" data-filter-val="bh-qg" aria-pressed="false">Horizons → QG</button>
            <button type="button" class="chip" data-filter-val="cosmo" aria-pressed="false">Cosmology</button>
          </div>
          <ul class="qw-atlas-grid">{atlas_html}</ul>
        </div>
      </section>

      <section class="qw-section" id="workflows" aria-labelledby="h-wf">
        <div class="qw-header-row">
          <h2 id="h-wf"><span class="n">VI.</span> Physics-to-Engineering Computational Workflows</h2>
          <span class="qw-regime-tag">End-to-end pipelines from action principles to verified decisions</span>
        </div>
        <p class="qw-intro">The numerical discipline developed for quantum cosmology, higher-derivative renormalization, and stability walls transfers directly into industrial simulation and hardware design. Select any track and click a pipeline stage to inspect conserved invariants, numerical verification checks, and deployed artifacts.</p>

        <div class="qw-wf" data-qw-wf>
          <div class="qw-sim-bar">
            <div class="qw-tabs" role="group" aria-label="Workflow pipelines">
              <button type="button" class="qw-tab" data-wf-track="twin" aria-pressed="true">1. PDE → Conserved Digital Twin</button>
              <button type="button" class="qw-tab" data-wf-track="quantum" aria-pressed="false">2. Symplectic QM → Hardware Metrology</button>
              <button type="button" class="qw-tab" data-wf-track="cosmo" aria-pressed="false">3. UV Lagrangian → Survey MCMC</button>
            </div>
          </div>
          <div class="qw-wf-stage-row">
            <button type="button" class="qw-wf-step" data-wf-step="0" aria-pressed="true"><span class="qw-wf-num"></span><h3></h3><p></p></button>
            <button type="button" class="qw-wf-step" data-wf-step="1" aria-pressed="false"><span class="qw-wf-num"></span><h3></h3><p></p></button>
            <button type="button" class="qw-wf-step" data-wf-step="2" aria-pressed="false"><span class="qw-wf-num"></span><h3></h3><p></p></button>
            <button type="button" class="qw-wf-step" data-wf-step="3" aria-pressed="false"><span class="qw-wf-num"></span><h3></h3><p></p></button>
          </div>
          <div class="qw-wf-inspector">
            <div>
              <p class="qw-eq-label">Selected stage detail</p>
              <h4 data-wf-title></h4>
              <p data-wf-body></p>
            </div>
            <div class="qw-wf-meta">
              <dl>
                <div><dt>Mathematical / accuracy invariant</dt><dd data-wf-inv></dd></div>
                <div><dt>Primary stack</dt><dd data-wf-tools></dd></div>
              </dl>
              <p class="qw-paper-ref">Applied proof: <a data-wf-link href="work.html">View study</a></p>
            </div>
          </div>
        </div>
      </section>

      <section class="qw-section" id="applications" aria-labelledby="h-apps">
        <div class="qw-header-row">
          <h2 id="h-apps"><span class="n">VII.</span> Industry &amp; Far-Future Technological Applications</h2>
          <span class="qw-regime-tag">Near-term engineering transfer · Frontier quantum hardware · Deep-space horizons</span>
        </div>
        <p class="qw-intro">How first-principles quantum theory, stability-wall geometry, and symplectic PDE solvers translate into immediate industrial advantage today and shape long-horizon quantum, photonic, and aerospace architectures.</p>
        <div class="qw-atlas-controls" data-filter-group>
          <div class="chips" role="group" aria-label="Filter technological applications by horizon">
            <button type="button" class="chip" data-filter-val="all" aria-pressed="true">All horizons (8)</button>
            <button type="button" class="chip" data-filter-val="industry" aria-pressed="false">Near-Term Industry (1–5 yrs)</button>
            <button type="button" class="chip" data-filter-val="frontier" aria-pressed="false">Frontier R&amp;D (5–15 yrs)</button>
            <button type="button" class="chip" data-filter-val="future" aria-pressed="false">Far-Future Horizon (15+ yrs)</button>
          </div>
          <ul class="qw-apps-grid">{apps_html}</ul>
        </div>
        <div class="actions" style="margin-top:2rem">
          <a class="btn btn-primary" href="quantum-lab.html">Back to Multiphysics Gateway</a>
          <a class="btn" href="quantum-cfd-ml.html">Explore Cryo-TPMS CFD × ML</a>
          <a class="btn" href="gpu-datacenter-physics.html">Explore DiffCool-3D</a>
        </div>
      </section>
    </div>
    {cta_band("Put first-principles physics and verified solvers to work", "Available for consulting sprints in multiphysics CFD/thermal simulation, physics-constrained SciML surrogates, quantum/photonic modeling, and Bayesian calibration.")}"""
    extra = (
        '\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v=' + v("assets/v3/quantum-cfd.css") + '">'
        '\n  <link rel="stylesheet" href="assets/v3/quantum-worlds.css?v=' + v("assets/v3/quantum-worlds.css") + '">'
        '\n  <script defer src="assets/v3/quantum-worlds.js?v=' + v("assets/v3/quantum-worlds.js") + '"></script>'
    )
    page(
        "quantum-worlds.html",
        body,
        title=f"Quantum Worlds: From Quantum Mechanics to Quantum Gravity | {NAME}",
        description="Interactive mathematical and numerical journey from unitary quantum mechanics and renormalization group flow to black hole horizons, Page curves, deformed phase space, industrial workflows, and future quantum technologies.",
        active="quantum",
        transparent=True,
        og_image="assets/og-quantum-worlds.png",
        extra=extra,
    )



def build_quantum_lab():
    cad = json.loads((ROOT / "quantum-cfd/data/cad_metrics.json").read_text("utf8"))
    ab = json.loads((ROOT / "quantum-cfd/data/ablations.json").read_text("utf8"))
    gci = json.loads((ROOT / "quantum-cfd/data/verification_gci.json").read_text("utf8"))
    ml = json.loads((ROOT / "quantum-cfd/data/ml_benchmark.json").read_text("utf8"))
    f_cad = json.loads((ROOT / "fusion-mhd/data/cad_metrics.json").read_text("utf8"))
    f_ab = json.loads((ROOT / "fusion-mhd/data/ablations.json").read_text("utf8"))
    f_ml = json.loads((ROOT / "fusion-mhd/data/ml_benchmark.json").read_text("utf8"))
    dc_ver = json.loads((ROOT / "gpu-datacenter/data/verification.json").read_text("utf8"))
    dc_par = json.loads((ROOT / "gpu-datacenter/data/codesign_pareto.json").read_text("utf8"))
    dc_sto = json.loads((ROOT / "gpu-datacenter/data/storage_scaling.json").read_text("utf8"))
    dc_sci = json.loads((ROOT / "gpu-datacenter/data/sciml_benchmark.json").read_text("utf8"))
    dc_u0 = dc_par["uniform"]
    dc_co = dc_par["coupled_codesign"]
    dc_adj = dc_ver["adjoint_check"]
    dc_dcno = dc_sci["dc_no"]
    q18 = ab["cryo_quantum_vs_classical_sweep"][0]["quantum_on"]
    c18 = ab["cryo_quantum_vs_classical_sweep"][0]["quantum_off"]
    tau_speedup = c18["tau90_classical_s"] / q18["tau90_debye_s"]
    fno_id = ml["models"]["pc_ufno"]["id_test"]
    unet_id = ml["models"]["baseline_unet"]["id_test"]
    gr = gci["roache_gci"]["dp_pa"]
    po = gci["poiseuille_check"]
    f_econ = f_ab["plant_economics"]

    anchors = (
        '<li><a href="#tracks">Programs</a></li>'
        '<li><a href="#bridge">18K Bridge</a></li>'
        '<li><a href="#scale">Scale Atlas</a></li>'
        '<li><a href="#architecture">Pillars</a></li>'
        '<li><a href="#ledger">Ledger</a></li>'
    )
    body = f"""
    <section class="qc-hero">
      <canvas class="qc-hero-canvas" data-q-portal-hero aria-hidden="true"></canvas>
      <div class="wrap qc-hero-grid">
        <div>
          <p class="qc-kicker">Computational Physics · Differentiable Simulation · Scientific AI</p>
          <h1>Quantum &amp; Multiphysics Lab</h1>
          <p class="lede">Exact conservation solvers, implicit adjoints, and fail-closed neural operators from quantum horizons to 32&#8209;Hi AI hardware.</p>
          <div class="actions">
            <a class="btn btn-primary" href="#tracks">Explore Simulation Programs</a>
            <a class="btn" href="#bridge">Live 18 K Phonon Bridge</a>
            <a class="btn" href="#ledger">Verification Ledger</a>
          </div>
        </div>
        <aside class="qc-hero-card" aria-label="Unified physical regimes and verified solver benchmarks">
          <dl>
            <div><dt>Cross-Scale Continuum</dt><dd>10⁻³⁵ m → 10²⁶ m</dd></div>
            <div><dt>AI Stack Thermal Ceiling</dt><dd>{dc_u0['t_max_mem_c']:.1f} °C → {dc_co['t_max_mem_c']:.1f} °C (<span style="white-space:nowrap">{dc_sto['max_coupled_tiers']}&#8209;Hi</span>)</dd></div>
            <div><dt>18 K Debye · 8 T Fusion</dt><dd>{tau_speedup:.2f}× · {f_econ['mhd_drag_reduction_x']:.2f}× ΔP Drop</dd></div>
            <div><dt>Operator Exactness</dt><dd>IFT {dc_adj['max_rel_err_eps']:.1e} · ∇·(u,J) = 0</dd></div>
          </dl>
        </aside>
      </div>
    </section>
    <div class="live-telemetry-bar" aria-label="Live multiphysics solver invariants">
      <div class="wrap live-telemetry-inner">
        <a class="live-pill" href="quantum-worlds.html"><i class="live-dot amber"></i><strong>Quantum Worlds</strong><span>Norm 10⁻¹² Exact</span></a>
        <a class="live-pill" href="quantum-cfd-ml.html"><i class="live-dot cyan"></i><strong>Cryo-TPMS 18 K</strong><span>+2.72 K Kapitza · 509×</span></a>
        <a class="live-pill" href="fusion-mhd-ml.html"><i class="live-dot emerald"></i><strong>HELIX-FCI 10 T</strong><span>∇·(u,J) = 0 · 5.80× ΔP</span></a>
        <a class="live-pill" href="gpu-datacenter-physics.html"><i class="live-dot amber"></i><strong>DiffCool-3D</strong><span>32&#8209;Hi · 71.8 °C Cleared</span></a>
      </div>
    </div>
    {_quantum_portal_bar("hub", anchors)}

    <section class="qc-sec" id="tracks" aria-labelledby="h-tracks" data-lab-programs>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-tracks"><span class="num">I.</span> Research Monographs &amp; Simulation Programs</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l1">Living Lab Index</span>
            <span class="qc-badge">Quantum · Cryo-CFD · Fusion MHD · AI Hardware</span>
          </div>
        </div>
        <p class="lede" style="max-width:48rem">Four live programs where classical approximations fail. Filter by physics domain.</p>
        <div class="qc-toolbar" style="margin:1.25rem 0 1.4rem;border:1px solid var(--rule);border-radius:var(--r-sm)" role="toolbar" aria-label="Filter research programs by physics domain">
          <div class="qc-btn-group">
            <button type="button" class="qc-chip" data-lab-filter="all" aria-pressed="true">All Domains</button>
            <button type="button" class="qc-chip" data-lab-filter="quantum" aria-pressed="false">Quantum &amp; Spacetime</button>
            <button type="button" class="qc-chip" data-lab-filter="thermal" aria-pressed="false">Cryogenic &amp; AI Thermal CFD</button>
            <button type="button" class="qc-chip" data-lab-filter="fusion" aria-pressed="false">Fusion Plasma &amp; MHD</button>
          </div>
          <span class="qc-badge" data-lab-count>Showing 4 Active Modules · Continuously Expanded</span>
        </div>
        <div class="qc-hub-cards">
          <article class="qc-portal-card" data-lab-domain="quantum">
            <div class="qc-portal-vis">
              <canvas data-hub-qw width="420" height="220" role="img" aria-label="Animated quantum wavepacket and spacetime curvature lattice"></canvas>
              <span class="qc-portal-tag">Quantum Theory · QM → QG</span>
            </div>
            <div class="qc-portal-body">
              <h3>Quantum Worlds: Wave Mechanics to Spacetime</h3>
              <p>Crank–Nicolson wavepackets, 1-loop RG flow, Kruskal horizons, Page islands, and string moduli across eight regimes.</p>
              <div class="qc-mini-metrics">
                <div><span>Solvers</span><strong>CN · RG · QES</strong></div>
                <div><span>Scale Span</span><strong>10⁻³⁵ m → ∞</strong></div>
                <div><span>State Norm</span><strong>10⁻¹² Exact</strong></div>
              </div>
              <div class="actions">
                <a class="btn btn-primary" href="quantum-worlds.html">Open Monograph →</a>
              </div>
            </div>
          </article>

          <article class="qc-portal-card cyan-accent" data-lab-domain="thermal">
            <div class="qc-portal-vis">
              <canvas data-hub-cfd width="420" height="220" role="img" aria-label="Live Navier-Stokes advection over graded Gyroid-Tesla cryo cold plate"></canvas>
              <span class="qc-portal-tag cyan">18 K Cryogenic CFD × SciML</span>
            </div>
            <div class="qc-portal-body">
              <h3>Cryo-TPMS CFD × PC-UFNO</h3>
              <p>160k-tri Gyroid–Tesla manifold, cut-wall Multigrid Navier–Stokes with 18 K Kapitza jumps, and first-law PC-UFNO.</p>
              <div class="qc-mini-metrics">
                <div><span>3-Grid GCI</span><strong>{gr['gci_fine_pct']:.2f}%</strong></div>
                <div><span>DoE Corpus</span><strong>156 FVM Runs</strong></div>
                <div><span>OOD Gate</span><strong>{ml['ood_trust_gate']['auroc']:.3f} AUROC</strong></div>
              </div>
              <div class="actions">
                <a class="btn btn-primary" href="quantum-cfd-ml.html">Inspect Cryo-CFD →</a>
              </div>
            </div>
          </article>

          <article class="qc-portal-card emerald-accent" data-lab-domain="fusion">
            <div class="qc-portal-vis">
              <canvas data-hub-fusion width="420" height="220" role="img" aria-label="Live liquid-metal MHD Shercliff jetting inside braided HELIX-FCI fusion blanket"></canvas>
              <span class="qc-portal-tag emerald">Fusion Energy · 800 K / 10 T MHD</span>
            </div>
            <div class="qc-portal-body">
              <h3>HELIX-FCI Fusion MHD × Adjoint × Stress</h3>
              <p>Braided {f_cad['total_triangle_count']:,}-tri SiC blanket unifying 10 T MHD, neutron DPA, thermo-elasticity, and curl-exact GaugeCurl-FNO.</p>
              <div class="qc-mini-metrics">
                <div><span>Plant Value</span><strong>${f_econ['annual_total_profit_musd']:.1f}M / yr</strong></div>
                <div><span>MHD Drag Drop</span><strong>{f_econ['mhd_drag_reduction_x']:.2f}× Lower</strong></div>
                <div><span>Curl div(u,J)</span><strong>0.00 Exact</strong></div>
              </div>
              <div class="actions">
                <a class="btn btn-primary" href="fusion-mhd-ml.html">Inspect Fusion MHD →</a>
              </div>
            </div>
          </article>

          <article class="qc-portal-card" data-lab-domain="thermal">
            <div class="qc-portal-vis">
              <canvas data-hub-dc width="420" height="220" role="img" aria-label="Live 3D perspective datacenter porous cold plate, CMOS die, copper TSV array, and stacked HBM/NAND memory tiers"></canvas>
              <span class="qc-portal-tag">AI Hardware · Differentiable FVM</span>
            </div>
            <div class="qc-portal-body">
              <h3>DiffCool-3D: AI Datacenter &amp; 32-Hi Stacking</h3>
              <p>PyTorch 3-tier FVM with O(1) IFT adjoints co-designing cold plates and TSV bridges ({dc_u0['t_max_mem_c']:.1f} → {dc_co['t_max_mem_c']:.1f} °C).</p>
              <div class="qc-mini-metrics">
                <div><span>Stack Limit</span><strong>{dc_sto['max_uniform_tiers']}-Hi → {dc_sto['max_coupled_tiers']}-Hi</strong></div>
                <div><span>Power Saved</span><strong>-{(1 - dc_co['p_leak_refresh_w']/dc_u0['p_leak_refresh_w'])*100:.0f}% Leak+Ref</strong></div>
                <div><span>OOD Gate</span><strong>{dc_sci['ood_trust_gate']['auroc']:.3f} AUROC</strong></div>
              </div>
              <div class="actions">
                <a class="btn btn-primary" href="gpu-datacenter-physics.html">Launch 3D Explorer →</a>
              </div>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="bridge" aria-labelledby="h-bridge" data-q-bridge>
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-bridge"><span class="num">II.</span> Live Quantum-to-Continuum Coupling Sandbox</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Parameter Sweep</span>
            <span class="qc-badge">18 K Phonon Freeze-Out ↔ 100 K Classical Limit</span>
          </div>
        </div>
        <p class="lede" style="max-width:48rem">Sweep Helium inlet temperature 18 K → 100 K to watch Debye T³ freeze-out and Kapitza jumps emerge.</p>
        <div class="qc-workbench">
          <div class="qc-toolbar">
            <div class="qc-slider-box" style="min-width:280px;max-width:420px;flex:1">
              <label class="qc-slider">
                <span class="qc-slider-top"><span>Helium Inlet Temperature T<sub>in</sub></span><output data-out="t_in">22.0 K</output></span>
                <input type="range" name="t_in" min="18" max="100" step="1" value="22">
              </label>
            </div>
            <div class="qc-btn-group">
              <button type="button" class="story-btn" data-bridge-sweep>▶ Sweep 100 K → 18 K Freeze-Out</button>
              <button type="button" class="qc-chip" data-bridge-tin="18" aria-pressed="false">18 K · Deep Cryo</button>
              <button type="button" class="qc-chip" data-bridge-tin="22" aria-pressed="true">22 K · Design Pt</button>
              <button type="button" class="qc-chip" data-bridge-tin="35" aria-pressed="false">35 K · Crossover</button>
              <button type="button" class="qc-chip" data-bridge-tin="77" aria-pressed="false">77 K · LN₂</button>
              <button type="button" class="qc-chip" data-bridge-tin="100" aria-pressed="false">100 K · Fourier</button>
            </div>
            <p class="story-caption" data-bridge-caption hidden aria-live="polite"></p>
          </div>
          <div class="qc-dual-canvas">
            <div class="qc-chart-box">
              <h3>Kapitza Boundary Jump ΔT<sub>K</sub> &amp; Phonon Transmission</h3>
              <canvas data-bridge-jump width="540" height="260"></canvas>
            </div>
            <div class="qc-chart-box">
              <h3>Debye Quantum vs Classical Dulong–Petit Transient τ₉₀</h3>
              <canvas data-bridge-debye width="540" height="260"></canvas>
            </div>
          </div>
          <div class="qc-panel">
            <dl class="qc-kpi-grid" style="grid-template-columns:repeat(auto-fit,minmax(160px,1fr))">
              <div><dt>Max Kapitza Jump ΔT<sub>K</sub></dt><dd data-kpi="kap">2.04 K</dd></div>
              <div><dt>Kapitza Resistance R<sub>K</sub></dt><dd data-kpi="rk">4.27 × 10⁻⁴</dd></div>
              <div><dt>Debye C<sub>v</sub> / C<sub>DP</sub></dt><dd data-kpi="cv">2.06%</dd></div>
              <div><dt>Transient τ₉₀ Ratio</dt><dd data-kpi="tau">5.91× faster</dd></div>
              <div><dt>Casimir vs Bulk k<sub>s</sub></dt><dd data-kpi="ks">138.5 vs 148.1</dd></div>
              <div><dt>Bulk Nusselt Nu</dt><dd data-kpi="nu">97.7</dd></div>
            </dl>
          </div>
        </div>
        <div class="qc-intuition">
          <span class="qc-intuition-k">Cryogenic Thermal Shift</span>
          <p>Classical CFD assumes continuous wall temperature (<code>R<sub>K</sub> = 0</code>) and constant room-temperature heat capacity. At 18 K, phonon freeze-out lowers solid heat capacity to <strong>1.13%</strong> of Dulong–Petit (yielding <strong>6.28×</strong> faster lumped cooldown <code>τ₉₀</code>) while Kapitza acoustic impedance creates a discrete <strong>+2.72 K</strong> jump across solid–helium interfaces.</p>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="scale" aria-labelledby="h-scale">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-scale"><span class="num">III.</span> 61-Order-of-Magnitude Unified Scale Map</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Regime Overview</span>
            <span class="qc-badge qc-badge-emerald">Planck Length (10⁻³⁵ m) → Cosmic Horizon (10²⁶ m)</span>
          </div>
        </div>
        <p class="lede" style="max-width:48rem">Select any scale regime or run auto-traverse to inspect its governing equation and live module.</p>
        <div class="qc-workbench" data-scale-ladder-wrap>
          <div class="qc-toolbar">
            <div class="qc-btn-group">
              <button type="button" class="story-btn" data-scale-auto>▶ Auto-Traverse 61 Decades</button>
              <button type="button" class="qc-chip" data-scale-btn="0" aria-pressed="false">10⁻³⁵ m · Planck QG</button>
              <button type="button" class="qc-chip" data-scale-btn="1" aria-pressed="false">10⁻¹⁵ m · QFT / RG</button>
              <button type="button" class="qc-chip" data-scale-btn="2" aria-pressed="true">10⁻⁹ m · Kapitza Seam</button>
              <button type="button" class="qc-chip" data-scale-btn="3" aria-pressed="false">240 μm · Casimir MFP</button>
              <button type="button" class="qc-chip" data-scale-btn="4" aria-pressed="false">36 mm · TPMS Lattice</button>
              <button type="button" class="qc-chip" data-scale-btn="5" aria-pressed="false">40 mm · DiffCool-3D</button>
              <button type="button" class="qc-chip" data-scale-btn="6" aria-pressed="false">1.2 m · Fusion MHD</button>
              <button type="button" class="qc-chip" data-scale-btn="7" aria-pressed="false">10²⁶ m · Hubble Horizon</button>
            </div>
          </div>
          <div class="qc-wide-stage" style="cursor:pointer">
            <canvas data-scale-ladder width="1120" height="155" role="img" aria-label="Interactive logarithmic scale map spanning Planck length to cosmic horizon"></canvas>
          </div>
          <div class="qc-scale-detail">
            <div>
              <h3 data-scale-title>Solid–Helium Acoustic Mismatch Kapitza Barrier (10⁻⁹ m)</h3>
              <p data-scale-desc>Below 35 K, mismatched phonon density of states across SiC/Cu and GHe creates a sharp +2.72 K temperature jump missed by Fourier CFD.</p>
            </div>
            <div class="qc-scale-cell">
              <span>Governing Equation</span>
              <strong data-scale-eq>q = (T<sub>s</sub> − T<sub>f</sub>) / R<sub>K</sub>, R<sub>K</sub> = R<sub>K0</sub> / T<sub>Γ</sub>³</strong>
            </div>
            <div class="qc-scale-cell">
              <span>Numerical Invariant</span>
              <strong data-scale-inv>Harmonic Interfacial Flux Continuity (&lt; 10⁻⁸)</strong>
            </div>
            <div class="qc-scale-cell">
              <span>Implemented Program</span>
              <strong data-scale-track>Cryo-TPMS CFD × PC-UFNO</strong>
              <a class="text-link" style="display:inline-block;margin-top:.45rem;font-size:.82rem" data-scale-launch href="quantum-cfd-ml.html">Open Kapitza Seam →</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="ood-arena" aria-labelledby="h-ood-arena">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-ood-arena"><span class="num">III-B.</span> Live Conservation vs. Black-Box AI Torture Arena</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l2">Interactive Stress Test</span>
            <span class="qc-badge">0.057% Conserved POD vs. Unconstrained MLP Drift</span>
          </div>
        </div>
        <p class="lede" style="max-width:48rem">Drag past 2.4 kW to compare unconstrained neural drift against conservation-locked POD + fail-closed gating.</p>
        {ood_torture_block()}
      </div>
    </section>

    <section class="qc-sec" id="architecture" aria-labelledby="h-arch">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-arch"><span class="num">IV.</span> Architectural Principles &amp; Numerical Guarantees</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Shared Solver Standard</span>
            <span class="qc-badge">Structure-Preserving Stencils · IFT Adjoints · Honest OOD Gates</span>
          </div>
        </div>
        <p class="lede" style="max-width:56rem">Every solver family and neural operator added to the Quantum &amp; Multiphysics Lab adheres to four non-negotiable engineering invariants.</p>
        <div class="qc-method-grid">
          <article class="qc-method-card">
            <span class="qc-method-step">Pillar 01 · Exact Operator Conservation</span>
            <h3>Invariants Built Into Discretization</h3>
            <p>Conservation laws are enforced algebraically at the stencil level rather than loosely penalized after simulation.</p>
            <ul>
              <li>Quantum Worlds preserves Schrödinger state-norm unity to <code>10⁻¹²</code> via tridiagonal Crank–Nicolson splitting.</li>
              <li>Cut-wall Multigrid and Helmholtz streamfunction operators enforce discrete mass divergence (<code>5.59×10⁻¹² s⁻¹</code> Poiseuille) and exact zero <code>∇·(u,J)</code>.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Pillar 02 · Non-Classical Interfaces</span>
            <h3>Sub-Continuum Breakdown Physics</h3>
            <p>Solvers explicitly model where textbook smooth approximations collapse under extreme scales, cryogenic temperatures, or thermal coupling.</p>
            <ul>
              <li>Planck-scale horizons replace classical geometry with Page-curve quantum extremal islands.</li>
              <li>Sub-35 K cryogenic plates inject 16-pt Gauss–Legendre Debye freeze-out, Kapitza jumps, and Arrhenius storage degradation.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Pillar 03 · Geometry &amp; Mesh Verification</span>
            <h3>Watertight Manifolds, GCI &amp; IFT Adjoints</h3>
            <p>Every geometric topology flows autonomously from implicit equations into verified discretization and analytical sensitivity gradients.</p>
            <ul>
              <li>6-tetrahedra Marching Tetrahedra extracts watertight STL manifolds (<code>160,804</code> Cryo-TPMS / <code>574k</code> HELIX-FCI tris).</li>
              <li>Three-grid Richardson extrapolation certifies ΔP spatial order <code>p<sub>obs</sub> = 2.08</code> and <code>0.41%</code> fine GCI with IFT adjoints matching FD to <code>{dc_adj['max_rel_err_eps']:.2e}</code>.</li>
            </ul>
          </article>

          <article class="qc-method-card">
            <span class="qc-method-step">Pillar 04 · Epistemic Uncertainty &amp; Trust</span>
            <h3>Disjoint Splits &amp; Fail-Closed Gates</h3>
            <p>Neural surrogates and constitutive fits are benchmarked strictly on unseen parameter excursions and escalated when uncertain.</p>
            <ul>
              <li>Conservation-enforced operators (<code>PC-UFNO</code>, <code>GaugeCurl-FNO</code>, <code>DC-NO</code>) close First-Law enthalpy balance at millisecond latency.</li>
              <li>Calibrated Mahalanobis Trust Gates detect out-of-distribution topologies and thermal runaways (up to <code>1.000 AUROC</code>) and fall back to exact FVM.</li>
            </ul>
          </article>
        </div>
      </div>
    </section>

    <section class="qc-sec" id="ledger" aria-labelledby="h-ledger">
      <div class="wrap">
        <div class="qc-sec-head">
          <h2 id="h-ledger"><span class="num">V.</span> Program Verification Ledger &amp; Encrypted Vaults</h2>
          <div class="qc-sec-meta">
            <span class="qc-lvl l3">Living Benchmark Index</span>
            <span class="qc-badge qc-badge-violet">Public Benchmarks · AES-256-GCM Source Archives</span>
          </div>
        </div>
        <div class="qc-table-wrap">
          <table class="qc-table">
            <thead><tr><th>Program / Module</th><th>Core Numerical Method</th><th class="num">Primary Verified Benchmark</th><th>Publication Tier</th><th>Direct Entry</th></tr></thead>
            <tbody>
              <tr><td><strong>Quantum Worlds · QM to QG</strong></td><td>Crank–Nicolson · 1-Loop RG · QES Islands</td><td class="num">Norm Error &lt; 10⁻¹² · 8 Regimes</td><td>Open Interactive</td><td><a href="quantum-worlds.html">Open Monograph →</a></td></tr>
              <tr><td><strong>Cryo-TPMS · CAD &amp; NS/Kapitza</strong></td><td>6-Tet STL · 0.25·Σr Multigrid · ILU(0)-BiCGSTAB</td><td class="num">Poiseuille div {po['div_rms']:.2e} · GCI {gr['gci_fine_pct']:.2f}%</td><td>Open Explorer</td><td><a href="quantum-cfd-ml.html#cfd">Inspect Fields →</a></td></tr>
              <tr><td><strong>Cryo-TPMS · PC-UFNO Surrogate</strong></td><td>Darcy-Scaled PC-UFNO + 10D Mahalanobis Gate</td><td class="num">{round(ml['speedup_vs_fvm'])}× Speedup · {ml['ood_trust_gate']['auroc']:.3f} OOD AUROC</td><td>Open Benchmark</td><td><a href="quantum-cfd-ml.html#sciml">Compare Models →</a></td></tr>
              <tr class="qc-row-analytical"><td><strong>Cryo-TPMS Source Bundle</strong></td><td>PBKDF2 310k + AES-256-GCM Encrypted Bundle</td><td class="num">C++17 · .stl · .pt · 24-Slide Deck</td><td>Passphrase Protected</td><td><a href="quantum-cfd-ml.html#archive">Open Archive →</a></td></tr>
              <tr><td><strong>HELIX-FCI · Fusion MHD Solver</strong></td><td>5-Level MG NS + φ-Poisson + DPA + Stress + Adjoint</td><td class="num">Hartmann L₂ 0.37% · 5.80× ΔP Drop</td><td>Open Explorer</td><td><a href="fusion-mhd-ml.html#mhd">Inspect 4 Physics →</a></td></tr>
              <tr><td><strong>Fusion MHD · GaugeCurl-FNO</strong></td><td>Helmholtz Streamfunction Curl (∇·u = 0, ∇·J = 0)</td><td class="num">{round(f_ml['speedup_vs_fvm']):,}× Speedup · ${f_econ['annual_total_profit_musd']:.2f}M/yr Plant Gain</td><td>Open Benchmark</td><td><a href="fusion-mhd-ml.html#ml">Compare Operators →</a></td></tr>
              <tr class="qc-row-analytical"><td><strong>Fusion MHD Source Bundle</strong></td><td>PBKDF2 310k + AES-256-GCM Encrypted Bundle</td><td class="num">HELIX CAD · C++17 Adjoint · Weights</td><td>Passphrase Protected</td><td><a href="fusion-mhd-ml.html#archive">Open Archive →</a></td></tr>
              <tr class="qc-row-winner"><td><strong>DiffCool-3D · AI Datacenter Stack</strong></td><td>Vectorized 3-Tier FVM + O(1) IFT Adjoints</td><td class="num">T<sub>mem</sub> {dc_u0['t_max_mem_c']:.1f} → {dc_co['t_max_mem_c']:.1f} °C · {dc_sto['max_coupled_tiers']}-Hi (+300%)</td><td>Open Explorer</td><td><a href="gpu-datacenter-physics.html#explorer">Launch 3D Stack →</a></td></tr>
              <tr><td><strong>DiffCool-3D · Spectral DC-NO</strong></td><td>Physics-Constrained DC-NO + 5D Gate</td><td class="num">ID {dc_dcno['id']['t_mem_mae_k']:.2f} K · Leak {dc_dcno['id']['enthalpy_rel_err_pct']:.1e}% · {dc_sci['ood_trust_gate']['auroc']:.3f} AUROC</td><td>Open Benchmark</td><td><a href="gpu-datacenter-physics.html#sciml">Compare Surrogates →</a></td></tr>
              <tr class="qc-row-analytical"><td><strong>DiffCool-3D Source Bundle</strong></td><td>PBKDF2 310k + AES-256-GCM Encrypted Bundle</td><td class="num">PyTorch IFT Adjoint · DC-NO · Tensors</td><td>Passphrase Protected</td><td><a href="gpu-datacenter-physics.html#archive">Open Archive →</a></td></tr>
              <tr><td><strong>PI &amp; Client Dossier</strong></td><td>Browser-Decrypted AES-256-GCM Portfolio</td><td class="num">Confidential Briefs &amp; Working Notes</td><td>Passphrase Protected</td><td><a href="private.html">Open Dossier →</a></td></tr>
            </tbody>
          </table>
        </div>
        <div class="actions" style="margin-top:1.75rem">
          <a class="btn btn-primary" href="gpu-datacenter-physics.html">Launch DiffCool-3D · AI Datacenters →</a>
          <a class="btn" href="fusion-mhd-ml.html">Explore Fusion MHD × Adjoint →</a>
          <a class="btn" href="quantum-cfd-ml.html">Explore Cryo-TPMS CFD × ML →</a>
          <a class="btn" href="quantum-worlds.html">Open Quantum Worlds →</a>
        </div>
      </div>
    </section>
    {cta_band("Put quantum physics, verified CFD, and SciML to work", "Available for principal R&D, CFD-to-ML data pipelines, neural-operator architecture, and cryo/thermal multiphysics engineering.")}
    """
    extra = (
        '\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v=' + v("assets/v3/quantum-cfd.css") + '">'
        '\n  <script defer src="assets/v3/quantum-cfd.js?v=' + v("assets/v3/quantum-cfd.js") + '"></script>'
        '\n  <script defer src="assets/v3/fusion-mhd.js?v=' + v("assets/v3/fusion-mhd.js") + '"></script>'
        '\n  <script defer src="assets/v3/gpu-datacenter.js?v=' + v("assets/v3/gpu-datacenter.js") + '"></script>'
        '\n  <script defer src="assets/v3/ood-torture.js?v=' + v("assets/v3/ood-torture.js") + '"></script>'
    )
    page(
        "quantum-lab.html",
        body,
        title=f"Quantum & Multiphysics Lab | {NAME}",
        description="Unified portal connecting foundational Quantum Worlds (QM to Quantum Gravity) with Cryo-TPMS Multiphysics Navier-Stokes CFD, Kapitza interface physics, and Physics-Constrained Neural Operators.",
        active="quantum-lab",
        transparent=True,
        extra=extra,
    )



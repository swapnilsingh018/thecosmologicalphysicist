from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar, _bibtex_for, _plain_takeaway
from .pages_essays import ESSAYS, ood_torture_block

def build_home():
    # Bespoke architectural SVG cross-section of the microchannel cold-plate (Section 10 visual craft)
    coldplate_svg = """<svg class="schematic-svg" viewBox="0 0 420 218" role="img" aria-label="Microchannel cold-plate conjugate heat transfer cross-section schematic showing silicon dies, TIM interface, copper microchannels, and split-flow coolant stream">
      <defs>
        <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#1E3A8A"/>
        </marker>
        <marker id="arr-terra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#B45309"/>
        </marker>
      </defs>
      <rect x="46" y="24" width="136" height="24" fill="#FAF9F6" stroke="#0F172A" stroke-width="1.3"/>
      <text x="114" y="40" text-anchor="middle" font-family="var(--mono)" font-size="10" font-weight="600" fill="#0F172A">DIE 1 · Q₁</text>
      <rect x="238" y="24" width="136" height="24" fill="#FAF9F6" stroke="#0F172A" stroke-width="1.3"/>
      <text x="306" y="40" text-anchor="middle" font-family="var(--mono)" font-size="10" font-weight="600" fill="#0F172A">DIE 2 · Q₂</text>
      <line x1="84" y1="8" x2="84" y2="22" stroke="#B45309" stroke-width="1.4" marker-end="url(#arr-terra)"/>
      <line x1="144" y1="8" x2="144" y2="22" stroke="#B45309" stroke-width="1.4" marker-end="url(#arr-terra)"/>
      <line x1="276" y1="8" x2="276" y2="22" stroke="#B45309" stroke-width="1.4" marker-end="url(#arr-terra)"/>
      <line x1="336" y1="8" x2="336" y2="22" stroke="#B45309" stroke-width="1.4" marker-end="url(#arr-terra)"/>
      <text x="210" y="15" text-anchor="middle" font-family="var(--mono)" font-size="9.5" fill="#B45309">q″ = 1.0–2.5 kW</text>
      <rect x="34" y="48" width="352" height="11" fill="#FEF3C7" stroke="#B45309" stroke-width="1" stroke-dasharray="3 2"/>
      <text x="210" y="56.5" text-anchor="middle" font-family="var(--mono)" font-size="8.5" fill="#92400E">TIM INTERFACE (δ_TIM MONITORED)</text>
      <rect x="34" y="59" width="352" height="18" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.2"/>
      <text x="210" y="71.5" text-anchor="middle" font-family="var(--mono)" font-size="9" fill="#0F172A">Cu SPREADER · k = 398 W/(m·K)</text>
      <rect x="34" y="77" width="352" height="62" fill="#EFF6FF" stroke="#1E3A8A" stroke-width="1.2"/>
      <g fill="#CBD5E1" stroke="#475569" stroke-width="0.9">
        <rect x="52" y="77" width="12" height="44"/><rect x="80" y="77" width="12" height="44"/>
        <rect x="108" y="77" width="12" height="44"/><rect x="136" y="77" width="12" height="44"/>
        <rect x="164" y="77" width="12" height="44"/><rect x="244" y="77" width="12" height="44"/>
        <rect x="272" y="77" width="12" height="44"/><rect x="300" y="77" width="12" height="44"/>
        <rect x="328" y="77" width="12" height="44"/><rect x="356" y="77" width="12" height="44"/>
      </g>
      <line x1="210" y1="139" x2="210" y2="96" stroke="#1E3A8A" stroke-width="1.8" marker-end="url(#arr-blue)"/>
      <path d="M 206 102 L 154 102" stroke="#1E3A8A" stroke-width="1.5" fill="none" marker-end="url(#arr-blue)"/>
      <path d="M 214 102 L 266 102" stroke="#1E3A8A" stroke-width="1.5" fill="none" marker-end="url(#arr-blue)"/>
      <path d="M 102 128 L 44 128" stroke="#1E3A8A" stroke-width="1.4" fill="none" marker-end="url(#arr-blue)"/>
      <path d="M 318 128 L 376 128" stroke="#1E3A8A" stroke-width="1.4" fill="none" marker-end="url(#arr-blue)"/>
      <rect x="34" y="139" width="352" height="22" fill="#FAF9F6" stroke="#0F172A" stroke-width="1.2"/>
      <text x="210" y="153.5" text-anchor="middle" font-family="var(--mono)" font-size="9.5" font-weight="600" fill="#1E3A8A">SPLIT-FLOW INLET · V̇ = 1.5–4.5 L/min · T_in = 25–45 °C</text>
      <line x1="34" y1="180" x2="386" y2="180" stroke="#475569" stroke-width="0.9"/>
      <line x1="34" y1="175" x2="34" y2="185" stroke="#475569" stroke-width="0.9"/>
      <line x1="386" y1="175" x2="386" y2="185" stroke="#475569" stroke-width="0.9"/>
      <text x="210" y="196" text-anchor="middle" font-family="var(--mono)" font-size="9" fill="#475569">L = 70 mm · p₀ = 0.25–0.55 mm · 6 Sparse Thermistors (S1–S6)</text>
      <text x="210" y="211" text-anchor="middle" font-family="var(--mono)" font-size="8.5" fill="#1E3A8A">Ground Truth: 1.8M-Cell OpenFOAM chtMultiRegionSimpleFoam + C++17 FVM</text>
    </svg>"""

    honours_top = [
        ("01", "Global Outstanding Youth Fellowship (TEEP)", "National Tsing Hua University / Taiwan Ministry of Education", "2025"),
        ("02", "Award for Highest Research Distinction", "BMS College of Engineering, Bengaluru", "2025"),
        ("03", "Fellow of the Royal Society of Arts (FRSA)", "Royal Society of Arts, London", "2023"),
        ("04", "D. S. Kothari Summer Research Fellowship", "Miranda House, University of Delhi", "2023"),
    ]
    honour_rows = "".join(
        f'<li><span class="hl-num">{num}</span><div><span class="hl-title">{e(title)}</span><span class="hl-org">{e(org)}</span></div><span class="hl-year">{yr}</span></li>'
        for num, title, org, yr in honours_top
    )

    body = f"""
    <section class="mono-hero" aria-labelledby="hero-h">
      <div class="wrap mono-hero-grid">
        <div class="mono-hero-thesis">
          <p class="mono-eyebrow">Computational Physicist &amp; Multiphysics Engineer</p>
          <h1 id="hero-h">Validated Multiphysics Simulation, Conserved Surrogates &amp; Bayesian UQ.</h1>
          <p class="mono-hero-sub">I help hardware teams, scientific organizations, and AI labs build verified CFD/thermal models, millisecond neural surrogates with strict conservation laws, and uncertainty-quantified diagnostic pipelines.</p>
          <div class="actions">
            <a class="btn btn-primary" href="contact.html">Scope a Technical Project</a>
            <a class="btn" href="#cold-plate-twin">Inspect Live Cold-Plate Twin ↓</a>
          </div>
          <p class="mono-hero-status"><span class="status-dot" aria-hidden="true"></span><span>Florence, Italy (CET) · Available for Q1/Q2 Engineering Sprints</span></p>
        </div>
        <aside class="mono-hero-proof" aria-label="Physical conservation benchmark schematic">
          <div class="schematic-head"><span><strong>FIG. 1</strong> · CONJUGATE CHT SCHEMATIC</span><span>OPENFOAM + C++17 FVM</span></div>
          {coldplate_svg}
          <div class="schematic-eq">∮<sub>∂Ω</sub> (ρ c<sub>p</sub> T u − k ∇T)·n dS = Q<sub>die</sub></div>
          <dl class="schematic-meta">
            <div><dt>Energy Residual</dt><dd>0.057% (&lt; 0.65 °C)</dd></div>
            <div><dt>OOD Trust Gate</dt><dd>94.7% ID · Fail-Closed</dd></div>
          </dl>
        </aside>
      </div>
    </section>

    <section class="proof-band" aria-label="Verified research and engineering credentials">
      <div class="wrap">
        {metrics_band()}
        <ul class="proof-affils" aria-label="Institutional affiliations">
          <li class="affil-lbl">Affiliations</li>
          <li>NAOJ</li>
          <li>Sapienza University of Rome</li>
          <li>ENEA</li>
          <li>NTHU Taiwan</li>
          <li>Dassault Systèmes</li>
          <li>University of Florence</li>
        </ul>
      </div>
    </section>

    <section class="mono-sec" id="capabilities" aria-labelledby="cap-h">
      <div class="wrap">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Section 01 · Capabilities &amp; Engagement Tracks</span>
            <h2 id="cap-h">Three Structured Engineering Tracks</h2>
            <p class="mono-sec-sub">Fixed-scope verification audits, physics-constrained neural surrogates, and research-grade scientific evaluation harnesses—delivered with reproducible code and explicit error bounds.</p>
          </div>
          <a class="text-link" href="contact.html">Request scoping call →</a>
        </div>
        <ol class="tracks-grid">
          <li>
            <span class="track-code">Track 01 · 1–2 Weeks</span>
            <h3>Solver, Mesh &amp; Multiphysics Verification Audit</h3>
            <p class="track-meta"><strong>Best for:</strong> Hardware and R&amp;D teams facing solver divergence, unvalidated turbulence setups, or coupled conjugate heat transfer bottlenecks.</p>
            <p class="track-meta"><strong>Deliverables:</strong> Independent mesh-convergence proof, boundary-condition and turbulence-model audit (OpenFOAM, ANSYS Fluent/Mechanical, COMSOL), analytical benchmark verification, and an actionable engineering risk report prior to hardware fabrication.</p>
          </li>
          <li>
            <span class="track-code">Track 02 · 3–6 Weeks</span>
            <h3>Physics-Constrained Surrogates &amp; Bayesian Digital Twins</h3>
            <p class="track-meta"><strong>Best for:</strong> Engineering teams requiring real-time parametric sweeps or sensor-driven fault diagnostics where full 3D FVM/FEM simulation is computationally prohibitive.</p>
            <p class="track-meta"><strong>Deliverables:</strong> Automated Design-of-Experiments (DoE) data pipelines, conservation-enforced PyTorch/JAX neural surrogates, out-of-distribution (OOD) epistemic trust gates, and containerized MCMC sensor-calibration packages ready for deployment.</p>
          </li>
          <li>
            <span class="track-code">Track 03 · Milestone / Retainer</span>
            <h3>Scientific Machine Learning &amp; Frontier Physics Evals</h3>
            <p class="track-meta"><strong>Best for:</strong> Frontier AI laboratories and deep-tech research groups developing scientific reasoning benchmarks or domain-specific physical models.</p>
            <p class="track-meta"><strong>Deliverables:</strong> Graduate- and research-grade theoretical and computational physics problem suites (general relativity, fluid mechanics, statistical physics, quantum systems), automated symbolic/numerical verification harnesses, and adversarial failure analysis.</p>
          </li>
        </ol>
      </div>
    </section>

    <section class="mono-sec" id="cold-plate-twin" aria-labelledby="twin-h">
      <div class="wrap">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Section 02 · Flagship Interactive Sandbox</span>
            <h2 id="twin-h">Cold-Plate Conjugate Heat Transfer Digital Twin</h2>
            <p class="mono-sec-sub">0.057% mean energy-balance residual (&lt; 0.65 °C max T<sub>j</sub> deviation vs. 1.8M-cell OpenFOAM FVM across 1.0–2.5 kW single-phase liquid cooling). Switch tabs below to run forward sweeps, live Bayesian fault MCMC, or inspect exact validation bounds.</p>
          </div>
          <a class="text-link" href="projects/thermal-digital-twin.html">Full technical dossier →</a>
        </div>
        {figure_block("thermal_twin")}
      </div>
    </section>

    <section class="mono-sec" id="selected-work" aria-labelledby="idx-h">
      <div class="wrap">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Section 03 · Selected Work &amp; Research Index</span>
            <h2 id="idx-h">Engineering Case Studies &amp; Physics Modules</h2>
          </div>
          <a class="text-link" href="work.html">Browse all 25 studies →</a>
        </div>
        <div class="index-split">
          <div>
            <div class="index-col-head"><h3>Engineering Case Studies</h3><a class="text-link" href="work.html">Open /work →</a></div>
            <ul class="ruled-index">
              <li><a href="work.html#dossier-cold-plate"><span><span class="ri-title">Cold-Plate Conjugate Digital Twin</span><span class="ri-desc">C++17 FVM + 1.8M-cell OpenFOAM reference paired with 5-member POD-conserved neural ensemble and MCMC fault inversion.</span></span><span class="ri-metric">0.057% residual</span></a></li>
              <li><a href="work.html#dossier-cryo-cfd"><span><span class="ri-title">Quantum Cryo-CFD &amp; PC-UFNO</span><span class="ri-desc">18–77 K cryogenic helium conjugate heat transfer across graded TPMS lattices with Kapitza interface jump physics.</span></span><span class="ri-metric">509× speedup</span></a></li>
              <li><a href="work.html#dossier-aeroacoustics"><span><span class="ri-title">Bio-Inspired Airfoil Aeroacoustics</span><span class="ri-desc">Trailing-edge serration CFD and wind-tunnel acoustic validation funded by VGST Government of Karnataka.</span></span><span class="ri-metric">−6 dB noise</span></a></li>
              <li><a href="work.html#dossier-jwst"><span><span class="ri-title">JWST Morphological Classifier</span><span class="ri-desc">Out-of-field validated LightGBM selection &amp; injection-recovery completeness on 530,000 ASTRODEEP-JWST sources.</span></span><span class="ri-metric">455 LRDs · 0.984 AUC</span></a></li>
            </ul>
          </div>
          <div>
            <div class="index-col-head"><h3>Physics Research Modules</h3><a class="text-link" href="lab.html">Open /lab →</a></div>
            <ul class="ruled-index">
              <li><a href="lab.html#recollapse"><span><span class="ri-title">No-Scale Supergravity Dark Energy Solver</span><span class="ri-desc">Zero-free-shape-parameter radiative dark energy fitted to DESI DR2, CMB, and 3,714 Type Ia supernovae.</span></span><span class="ri-metric">2.1–3.7σ vs ΛCDM</span></a></li>
              <li><a href="lab.html#lrd"><span><span class="ri-title">JWST Little Red Dots Abundance Model</span><span class="ri-desc">Completeness-corrected redshift evolution across 7 deep fields rejecting constant density above z = 5.</span></span><span class="ri-metric">4.5σ decline</span></a></li>
              <li><a href="lab.html#wavedm"><span><span class="ri-title">Ultralight Wave Dark Matter Forecast</span><span class="ri-desc">Halo-based UV luminosity function marginalization across z = 11–16 blank and lensing cluster surveys.</span></span><span class="ri-metric">1.7 × 10⁻²² eV</span></a></li>
              <li><a href="lab.html#kahler"><span><span class="ri-title">Kähler Stability Wall Explorer</span><span class="ri-desc">Exact saddle-node catastrophe U_σ = U_σσ = 0 governing anti-D3 uplift and 6,400 flux compactification checks.</span></span><span class="ri-metric">arXiv:2611.08491</span></a></li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="mono-sec" id="recognition" aria-labelledby="rec-h">
      <div class="wrap">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Section 04 · Recognition &amp; Fellowships</span>
            <h2 id="rec-h">Academic Honours &amp; Competitive Grants</h2>
          </div>
          <a class="text-link" href="about.html">Full biography &amp; CV →</a>
        </div>
        <ol class="honour-ledger">{honour_rows}</ol>
      </div>
    </section>
    {cta_band("Start a technical engagement", "Scoped verification audits, physics-constrained neural surrogates, Bayesian UQ pipelines, and research collaborations.")}"""
    extra = (
        '\n  <script defer src="assets/v3/twin.js?v=' + v("assets/v3/twin.js") + '"></script>'
        + ld_graph(website=True, service=True, articles=[x for x in pubs["articles"] if x.get("selected")] + [ALL_PUBS["kahler-wall"]])
    )
    page("index.html", body, title=f"{NAME} | {profile['title']}", description=profile["lede"], transparent=False, extra=extra)


def build_services():
    blocks = ""
    for s in consulting["services"]:
        probs = "".join(f"<li>{e(x)}</li>" for x in s["problems"])
        dels = "".join(f"<li>{e(x)}</li>" for x in s["deliverables"])
        proof = "".join(f'<li><a href="{project_href(slug)}">{e(t)}</a></li>' for slug, t in s["proof"])
        blocks += f"""
      <section class="service-block" id="{s['id']}" aria-labelledby="h-{s['id']}">
        <div class="service-intro">
          <h2 id="h-{s['id']}">{e(s['title'])}</h2>
          <p>{e(s['text'])}</p>
          <dl class="facts"><div><dt>Methods and tools</dt><dd>{e(s['tools'])}</dd></div></dl>
        </div>
        <div class="service-detail">
          <div><h3>Questions it answers</h3><ul class="ticks">{probs}</ul></div>
          <div><h3>What you receive</h3><ul class="ticks">{dels}</ul></div>
          <div><h3>Related work</h3><ul class="links">{proof}</ul></div>
        </div>
      </section>"""
    aud = "".join(f"<li><h3>{e(a['title'])}</h3><p>{e(a['text'])}</p></li>" for a in consulting["audiences"])
    eng = "".join(f"<li><h3>{e(a['title'])}</h3><p>{e(a['text'])}</p></li>" for a in consulting["engagements"])
    steps = "".join(f'<li><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>' for x in consulting["process"])
    cases = "".join(f"""<li class="case-study"><h3><a href="{project_href(c['slug'])}">{e(c['title'])}</a></h3>
          <dl><div><dt>Problem</dt><dd>{e(c['problem'])}</dd></div><div><dt>Numerical method</dt><dd>{e(c['method'])}</dd></div><div><dt>Validated outcome</dt><dd>{e(c['outcome'])}</dd></div></dl></li>""" for c in consulting["cases"])
    toc = "".join(f'<li><a href="#{s["id"]}">{e(s["title"])}</a></li>' for s in consulting["services"])
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>{e(consulting["title"])}</h1>
      <p class="lede">{e(consulting["lede"])}</p>
      <div class="actions">
        <a class="btn btn-primary" href="impact.html">Research to profit impact</a>
        <a class="btn" href="#roi-calc">Simulation ROI calculator</a>
        <button class="btn" type="button" onclick="window.print()">Print 2-page Capabilities Brief (PDF)</button>
      </div>
      <ul class="toc">{toc}</ul>
    </div></section>
    <div class="wrap">
      <section class="section" id="roi-calc" aria-labelledby="h-roi">
        <div class="section-head"><h2 class="section-title" id="h-roi">Simulation ROI Estimator</h2><a class="text-link" href="impact.html#roi">12-month model</a></div>
        <div class="roi-shell" data-roi-calc>
          <div class="roi-grid">
            <div class="roi-inputs">
              <label class="fig-slider" style="margin-top:0"><span>Physics Domain</span>
                <select class="filter-input" style="max-width:none;margin-top:.35rem" data-roi-domain>
                  <option value="thermal">GPU / Datacenter Thermal &amp; Cold Plates</option>
                  <option value="fusion">Fusion Blanket MHD &amp; High-Heat-Flux Hardware</option>
                  <option value="cryo">Cryogenic / Quantum Hardware (18–77 K)</option>
                  <option value="battery">EV Battery Pack &amp; Phase-Change Cooling</option>
                  <option value="aero">Aerodynamics, Aeroacoustics &amp; Turbomachinery</option>
                </select>
              </label>
              <label class="fig-slider" style="margin-top:0"><span>Current solver run time: <output data-roi-val="hrs">4.0 hrs / run</output></span>
                <input type="range" data-roi-hrs min="0.5" max="24" step="0.5" value="4">
              </label>
              <label class="fig-slider" style="margin-top:0"><span>Annual design evaluations / sweeps: <output data-roi-val="runs">250 runs / yr</output></span>
                <input type="range" data-roi-runs min="50" max="2000" step="25" value="250">
              </label>
              <label class="fig-slider" style="margin-top:0"><span>Blended HPC + engineer rate: <output data-roi-val="rate">€110 / hr</output></span>
                <input type="range" data-roi-rate min="60" max="250" step="10" value="110">
              </label>
              <label class="fig-slider" style="margin-top:0"><span>Annual commercial CAE license spend: <output data-roi-val="lic">€45k / yr</output></span>
                <input type="range" data-roi-lic min="0" max="150000" step="5000" value="45000">
              </label>
            </div>
            <div class="roi-outputs">
              <dl class="roi-kpis">
                <div><dt>Est. annual compute &amp; license savings</dt><dd data-roi-out="save">€107,500 / yr</dd></div>
                <div><dt>Sweep wall-clock compression</dt><dd data-roi-out="time">25.0 wks → 4 s</dd></div>
                <div><dt>Surrogate speedup vs. FVM</dt><dd data-roi-out="speed">~2,400× faster</dd></div>
                <div><dt>Verified training runs needed</dt><dd data-roi-out="train">110 FVM runs</dd></div>
              </dl>
              <div class="roi-arch">
                <strong data-roi-arch-title>Coupled C++17 / OpenFOAM CHT + Conserved FVM-POD Surrogate</strong>
                <span data-roi-arch-note>Enforces exact global enthalpy balance (&lt; 0.06% error) with sub-millisecond evaluation and 100% OOD fallback.</span>
              </div>
              <div class="actions" style="margin-top:0">
                <a class="btn btn-primary" data-roi-brief href="contact.html#inquire">Send scoping profile to Swapnil →</a>
              </div>
            </div>
          </div>
        </div>
      </section>
      <section class="section" aria-labelledby="h-who">
        <h2 class="section-title" id="h-who">Who I work with</h2>
        <ul class="three-col">{aud}</ul>
      </section>
      {blocks}
      <section class="section" id="cases" aria-labelledby="h-cases">
        <h2 class="section-title" id="h-cases">Case studies</h2>
        <ol class="cases">{cases}</ol>
      </section>
      <section class="section" id="skills" aria-labelledby="h-skills">
        <h2 class="section-title" id="h-skills">Technical skill set</h2>
        {toolkit_block(heading=False)}
      </section>
      <section class="section" id="engagements" aria-labelledby="h-ways">
        <h2 class="section-title" id="h-ways">Engagement models</h2>
        <ul class="three-col">{eng}</ul>
        <p class="engagement-note">{e(consulting["engagement_note"])}</p>
      </section>
      <section class="section" aria-labelledby="h-process">
        <h2 class="section-title" id="h-process">How a project runs</h2>
        <ol class="process">{steps}</ol>
      </section>
    </div>
    {cta_band()}"""
    page("services.html", body, title=f"Services: simulation, inference and physics expertise | {NAME}",
         description="High-fidelity simulation, thermal and flow engineering, FEA and design optimisation, Bayesian data analysis, scientific machine learning and physics expertise.",
         active="services", extra='\n  <script defer src="assets/v3/roi-calc.js?v=' + v("assets/v3/roi-calc.js") + '"></script>' + ld_graph(service=True))


def build_work():
    dossiers = [
        {
            "id": "dossier-cold-plate",
            "kicker": "Dossier 01 · Conjugate Heat Transfer & Bayesian UQ",
            "title": "Cold-Plate Conjugate Heat Transfer Digital Twin",
            "href": "projects/thermal-digital-twin.html",
            "cta": "Open full solver benchmarks & live twin →",
            "p1": "Multi-die 1.0–2.5 kW AI accelerators cooled by split-flow microchannel cold plates require full 3D conjugate heat-transfer (CHT) solves that take hours per geometry/fault sweep, while unconstrained black-box neural surrogates silently violate first-law energy balance (3.27%–7.58% leak) when extrapolating to unseen high-flux or starved-flow regimes.",
            "p2": "Steady-state single-phase incompressible Navier–Stokes coupled to solid copper conduction and interfacial TIM resistance, discretized via a compiled C++17 FVM CHT solver (96²/288² meshes, 0.49% fine-grid GCI, < 10⁻⁸ discrete energy residual) anchored against a 1.8M-cell hexahedral OpenFOAM chtMultiRegionSimpleFoam unit-cell reference.",
            "eq": "∮_∂Ω (ρ c_p T u − k ∇T)·n dS = Q_die ,   Δp = f(Re, p₀, β_foul) · ½ ρ U² (L / D_h)",
            "p3": "5-member PyTorch residual ensemble predicting 28 POD spatial modes (100.0% variance) strictly on top of an analytical bulk-enthalpy conservation baseline, paired with a regularized Mahalanobis + epistemic variance Trust Gate and a 950-step Metropolis–Hastings MCMC fault inverter on 6 sparse noisy sensors.",
            "p4": "0.057% mean energy-balance residual (< 0.65 °C max Tj deviation vs. 1.8M-cell OpenFOAM across 1.0–2.5 kW single-phase liquid cooling), 1.34 °C ID RMSE (2.3× tighter than matched MLP), 94.7% in-distribution certification rate with fail-closed OOD escalation, and 91.7% empirical 95% credible coverage across 60 blind fault injections.",
            "p5": "C++17 FVM solver, OpenFOAM chtMultiRegionSimpleFoam case, PyTorch training pipeline, emcee MCMC verification harness, and browser-executed surrogate weights (thermal-twin/ repository).",
        },
        {
            "id": "dossier-cryo-cfd",
            "kicker": "Dossier 02 · Cryogenic Multiphysics & Neural Operators",
            "title": "Quantum Cryo-CFD & Physics-Conserved PC-UFNO",
            "href": "quantum-cfd-ml.html",
            "cta": "Open Cryo-TPMS interactive solver & benchmarks →",
            "p1": "Cryogenic gaseous-helium heat exchangers (18–77 K) for superconducting cavities and quantum hardware experience nonlinear property swings, Debye T³ specific-heat freeze-out, and interfacial Kapitza acoustic mismatch jumps that break classical constant-property CFD and vanilla U-Net surrogates.",
            "p2": "Coupled cryogenic Navier–Stokes and conjugate solid-wall energy transport across graded Triply Periodic Minimal Surface (Gyroid–Tesla–Schwarz-D) microchannels, incorporating temperature-dependent helium transport, Debye phonon heat capacity, and solid-fluid Kapitza thermal boundary resistance R_K ∝ T⁻³.",
            "eq": "q″_int = (T_s − T_f) / R_K(T) ,   C_v(T) ∝ (T / Θ_D)³ ,   sin(x)cos(y) + sin(y)cos(z) + sin(z)cos(x) = t_iso",
            "p3": "Physics-Conserved U-Net Fourier Neural Operator (PC-UFNO) trained on coupled 192×64 and 384×128 FVM fields with explicit enthalpy-flux projection layers and an ensemble OOD Trust Gate flagging unseen cryogenic operating regimes.",
            "p4": "509× forward speedup over coupled C++17 Cryo-CHT FVM (13.3 ms vs ~6.8 s), 3.41% enthalpy residual vs 42.8% baseline U-Net (12.5× tighter), 0.947 OOD Trust Gate AUROC, and 8.27× pressure-drop reduction via streamwise porosity grading (PEC +25.6% over uniform Gyroid).",
            "p5": "C++17 multigrid Cryo-CHT solver, PyTorch PC-UFNO weights and ablation ledger, TPMS CAD geometry generator, and interactive browser verification dashboard (quantum-cfd-ml.html).",
        },
        {
            "id": "dossier-aeroacoustics",
            "kicker": "Dossier 03 · Fluid Mechanics & Experimental Validation",
            "title": "Bio-Inspired Airfoil Trailing-Edge Aeroacoustics",
            "href": "projects/bio-inspired-aeroacoustics.html",
            "cta": "Open airfoil aeroacoustics study →",
            "p1": "Trailing-edge turbulent boundary-layer scattering dominates broadband self-noise in low-Reynolds-number UAV rotors and axial fans; naive trailing-edge modifications reduce acoustic emission at the cost of unacceptable lift-to-drag degradation.",
            "p2": "Unsteady Reynolds-Averaged Navier–Stokes (URANS) and Large-Eddy Simulation (LES) coupled to Ffowcs Williams–Hawkings (FW–H) acoustic analogy over owl-inspired serrated and wavy NACA airfoil trailing edges, cross-checked directly against wind-tunnel aerodynamic and acoustic measurements.",
            "eq": "(1/c₀² ∂²/∂t² − ∇²) p′ = ∂²T_ij / (∂x_i ∂x_j) − ∂/∂x_i [ P_ij n_j δ(f) ]",
            "p3": "Parametric geometry optimization sweeping serration amplitude, wavelength, and spanwise phase to break spanwise vortex coherence across the trailing-edge shear layer without triggering early boundary-layer separation.",
            "p4": "−6 dB broadband trailing-edge noise reduction confirmed across CFD and wind-tunnel tests while holding aerodynamic lift penalty strictly below 3%. Competitive research funding awarded by VGST, Government of Karnataka.",
            "p5": "ANSYS Fluent URANS/FW–H meshes, parametric SolidWorks CAD models, wind-tunnel acoustic spectra post-processing scripts, and peer-reviewed thesis documentation.",
        },
        {
            "id": "dossier-jwst",
            "kicker": "Dossier 04 · Astrophysical ML & Completeness Calibration",
            "title": "JWST Morphological Classifier & Little Red Dots Census",
            "href": "projects/little-red-dots.html",
            "cta": "Open JWST study & live abundance model →",
            "p1": "Measuring the true cosmic abundance of compact high-redshift JWST 'Little Red Dots' (z = 4–10) from 530,000 multi-band photometric sources fails without an unbiased out-of-field selection function and forward-modeled redshift-migration correction.",
            "p2": "Multi-band photometric color-morphology feature extraction across seven deep ASTRODEEP-JWST extragalactic fields (PRIMER-UDS, PRIMER-COSMOS, CEERS, JADES-GS, JADES-GN, A2744, NGDEEP) paired with Bayesian hierarchical luminosity-function inversion.",
            "eq": "Φ_obs(L, z) = ∫ Φ_true(L′, z′) · C_sel(L′, z′) · P(z | z′) dz′",
            "p3": "Gradient-boosted decision tree classifier (LightGBM) trained and evaluated strictly via leave-one-field-out cross-validation, calibrated by injecting spectral energy distributions of 109 spectroscopically confirmed objects into real survey noise maps.",
            "p4": "455 Little Red Dots cleanly selected across 7 ASTRODEEP-JWST fields with 0.984 out-of-field ROC-AUC, establishing a 4.5σ rejection of constant comoving number density above z = 5 and identifying a new X-ray-weak broad-line AGN at z = 6.0.",
            "p5": "Reproducible Python LightGBM training/OOF-validation pipeline, synthetic SED injection-recovery suite, Bayesian model-comparison scripts, and public interactive abundance explorer on /lab.",
        },
    ]

    toc_items = "".join(f'<li><a href="#{d["id"]}">{e(d["title"])}</a></li>' for d in dossiers) + '<li><a href="#archive">Full 25-Study Archive</a></li>'
    dossier_html = "".join(f"""
        <article class="dossier-article" id="{d['id']}">
          <p class="dossier-kicker">{e(d['kicker'])}</p>
          <h2>{e(d['title'])}</h2>
          <div class="dossier-parts">
            <div class="dossier-part"><h3>01 · Physical Problem &amp; Bottleneck</h3><p>{e(d['p1'])}</p></div>
            <div class="dossier-part"><h3>02 · Governing Equations &amp; Solver Setup</h3><p>{e(d['p2'])}</p><div class="dossier-eq">{e(d['eq'])}</div></div>
            <div class="dossier-part"><h3>03 · Surrogate / ML Architecture</h3><p>{e(d['p3'])}</p></div>
            <div class="dossier-part"><h3>04 · Ground-Truth Validation &amp; Error Bounds</h3><p>{e(d['p4'])}</p></div>
            <div class="dossier-part"><h3>05 · Reproducible Stack &amp; Deliverables</h3><p>{e(d['p5'])}</p></div>
          </div>
          <a class="text-link" href="{d['href']}">{e(d['cta'])}</a>
        </article>""" for d in dossiers)

    groups = ""
    for kind in ["engineering", "data", "theory"]:
        ps = [p for p in PROJECTS if p.get("kind") == kind]
        ps.sort(key=lambda p: (0 if p.get("featured") else 1, p.get("featured") or 99))
        cards = "".join(work_card(p) for p in ps)
        groups += f"""
      <section class="section" id="{kind}" data-filter-section="{kind}" aria-labelledby="h-{kind}">
        <h3 class="section-title" id="h-{kind}">{FIELD_LABEL[kind]}</h3>
        <ul class="work-grid">{cards}</ul>
      </section>"""

    chips = '<button type="button" class="chip" data-filter-kind="all" aria-pressed="true">All (' + str(len(PROJECTS)) + ')</button>' + "".join(
        f'<button type="button" class="chip" data-filter-kind="{k}" aria-pressed="false">{FIELD_LABEL[k]}</button>'
        for k in ["engineering", "data", "theory"]
    )
    body = f"""
    <section class="page-head"><div class="wrap">
      <p class="mono-eyebrow">Engineering &amp; Research Case Studies</p>
      <h1>Technical Dossiers &amp; Verified Work</h1>
      <p class="lede">Four flagship long-form engineering dossiers structured strictly by physical problem, governing equations, surrogate architecture, ground-truth validation bounds, and reproducible deliverables—followed by the complete 25-study index.</p>
    </div></section>
    <div class="wrap mono-sec" style="padding-top:3rem">
      <div class="dossier-shell">
        <nav class="dossier-toc" aria-label="Technical dossiers table of contents">
          <h2>Contents</h2>
          <ol>{toc_items}</ol>
        </nav>
        <div>{dossier_html}</div>
      </div>

      <section class="mono-sec" id="archive" aria-labelledby="arch-h">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Complete Project Ledger</span>
            <h2 id="arch-h">All 25 Verified Engineering &amp; Physics Studies</h2>
          </div>
        </div>
        <div class="filter-bar" data-filter-work>
          <div class="chips" role="group" aria-label="Filter case studies by field">{chips}</div>
          <input class="filter-input" type="search" data-filter-q placeholder="Filter by topic, solver, metric, or institution…" aria-label="Search case studies">
          <p class="filter-count" data-filter-count aria-live="polite"></p>
        </div>
        {groups}
      </section>
    </div>
    {cta_band("Need a validated model or surrogate audit?", "Fixed-scope verification sprints, conservation-enforced neural surrogates, and Bayesian UQ pipelines.")}"""
    page("work.html", body, title=f"Work & Case Studies | {NAME}", description="Long-form engineering dossiers and 25 verified case studies in CFD, thermal digital twins, Bayesian inference, and physics.", active="work")


def thermal_twin_benchmarks():
    ver = json.loads((ROOT / "thermal-twin/data/verification.json").read_text("utf8"))
    bun = json.loads((ROOT / "thermal-twin/data/surrogate_bundle.json").read_text("utf8"))["benchmarks"]
    cal = json.loads((ROOT / "thermal-twin/data/bayesian_calibration.json").read_text("utf8"))
    bid, bood, cov = bun["id"], bun["ood"], cal["coverage"]
    grid_rows = "".join(
        f"<tr><td>{g['n']} × {g['n']}</td><td>{g['T_j_max']:.3f} °C</td><td>{g['T_s_max']:.3f} °C</td><td>{g['dp_kpa']:.4f} kPa</td><td>{g['energy_err']:.2e}</td><td>{g['solve_ms']:.1f} ms</td></tr>"
        for g in ver["grids"]
    )
    gh_base = "https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/thermal-twin"
    ob_base = "https://github.com/swapnilsingh018/thecosmologicalphysicist/blob/main/open-benchmarks"
    return f"""
          <h2 class="subhead">Public Solver, Invariant Tests &amp; Verification Codebase</h2>
          <p>Inspect or execute the complete C++17 coupled FVM CHT solver, 3D OpenFOAM <code>chtMultiRegionSimpleFoam</code> unit-cell case, 5-member PyTorch POD surrogate, Bayesian inverse scripts, and deterministic unit tests directly from the repository (<code>python3 -m unittest discover -s open-benchmarks -v</code>):</p>
          <div class="source-strip" aria-label="Direct source code and invariant test files">
            <a href="{gh_base}/solver/cht_solver.cpp">solver/cht_solver.cpp</a>
            <a href="{gh_base}/scripts/train_surrogate.py">scripts/train_surrogate.py</a>
            <a href="{gh_base}/scripts/bayesian_inverse.py">scripts/bayesian_inverse.py</a>
            <a href="{gh_base}/openfoam/Allrun">openfoam/Allrun</a>
            <a href="{ob_base}/physics_operators.py">open-benchmarks/physics_operators.py</a>
            <a href="{ob_base}/test_invariants.py">open-benchmarks/test_invariants.py</a>
          </div>

          <h2 class="subhead">Compute Specs, Known Limits &amp; OOD Escalation</h2>
          <div class="audit-grid">
            <article class="audit-card">
              <span class="audit-k">Compute &amp; Latency Profile</span>
              <h3>{bun['surrogate_ms']:.3f} ms vs 26.0 ms (96²) / 121.4 ms (288²)</h3>
              <p>5-member PyTorch POD ensemble (28 spatial modes, 100.0% variance) runs in {bun['surrogate_ms']:.3f} ms per forward query—{bun['speedup_vs_cht96']}× faster than the C++17 96×96 FVM baseline.</p>
            </article>
            <article class="audit-card audit-limit">
              <span class="audit-k">Documented Surrogate Limit</span>
              <h3>{bood['conserved_tj_rmse']:.2f} °C OOD RMSE Without Escalation</h3>
              <p>Outside the verified design envelope (e.g., starved flow &lt; 1.4 L/min or severe asymmetric hotspots), point accuracy degrades toward {bood['conserved_tj_rmse']:.2f} °C RMSE even though enthalpy conservation holds to {bood['conserved_energy_leak_pct']:.3f}%.</p>
            </article>
            <article class="audit-card">
              <span class="audit-k">Escalation Boundary</span>
              <h3>100.0% OOD Recall · {bun['trust_id_certified_pct']}% ID Pass</h3>
              <p>Any query exceeding regularized Mahalanobis distance <code>MD &gt; 3.94</code> or ensemble spread <code>σ_ens &gt; 1.38 °C</code> automatically fails closed and routes back to the ground-truth FVM solver.</p>
            </article>
          </div>

          <h2 class="subhead">Surrogate vs. Black-Box MLP Benchmark</h2>
          <p>Evaluated across 150 unseen in-distribution cases and 140 out-of-distribution (OOD) extrapolation regimes (extreme power up to 2.95 kW, starved flow &lt; 1.4 L/min, severe asymmetric skew and faults). All models use identical training budgets; the conserved ensemble takes {bun['surrogate_ms']:.3f} ms ({bun['speedup_vs_cht96']}× faster than the 96×96 C++ FVM solver and &gt; 10⁵× faster than 3D OpenFOAM).</p>
          <figure class="bench-fig">
            <img src="../assets/figures/thermal-twin-conservation.png?v={v('assets/figures/thermal-twin-conservation.png')}" width="2244" height="880" loading="lazy" alt="Comparison of Peak Tj,max RMSE and global first-law energy balance violation between POD-conserved ensemble and unconstrained black-box MLP across 150 ID and 140 OOD test cases">
            <figcaption>Measured test performance from <code>surrogate_bundle.json</code>: global enthalpy projection cuts ID energy leak by 57× and holds OOD error at 0.062% with 100.0% OOD Trust Gate recall.</figcaption>
          </figure>
          <div class="bench-wrap"><table class="bench-table">
            <thead><tr><th>Metric</th><th>Conserved Ensemble (ID)</th><th>Black-Box MLP (ID)</th><th>Conserved Ensemble (OOD)</th><th>Black-Box MLP (OOD)</th></tr></thead>
            <tbody>
              <tr><td>Peak T<sub>j,max</sub> RMSE</td><td><strong>{bid['conserved_tj_rmse']:.2f} °C</strong></td><td>{bid['blackbox_tj_rmse']:.2f} °C</td><td><strong>{bood['conserved_tj_rmse']:.2f} °C</strong></td><td>{bood['blackbox_tj_rmse']:.2f} °C</td></tr>
              <tr><td>Full 24×24 Field RMSE</td><td><strong>{bid['conserved_field_rmse']:.3f} °C</strong></td><td>{bid['blackbox_field_rmse']:.3f} °C</td><td><strong>{bood['conserved_field_rmse']:.3f} °C</strong></td><td>{bood['blackbox_field_rmse']:.3f} °C</td></tr>
              <tr><td>Pressure Drop Δp RMSE</td><td><strong>{bid['conserved_dp_rmse']:.3f} kPa</strong></td><td>{bid['blackbox_dp_rmse']:.3f} kPa</td><td><strong>{bood['conserved_dp_rmse']:.3f} kPa</strong></td><td>{bood['blackbox_dp_rmse']:.3f} kPa</td></tr>
              <tr><td>Global Energy-Balance Leak</td><td><strong>{bid['conserved_energy_leak_pct']:.3f}%</strong></td><td>{bid['blackbox_energy_leak_pct']:.2f}%</td><td><strong>{bood['conserved_energy_leak_pct']:.3f}%</strong></td><td>{bood['blackbox_energy_leak_pct']:.2f}%</td></tr>
            </tbody>
          </table></div>
          <p><strong>Certified OOD Trust Gate:</strong> {bun['trust_id_certified_pct']}% of in-distribution designs pass certification, while <strong>{bun['trust_ood_recall_pct']}%</strong> of OOD extrapolation cases are flagged for automatic solver escalation.</p>

          <h2 class="subhead">Solver Grid Convergence &amp; Conservation Verification</h2>
          <p>Nominal 1.8 kW / 3.2 L min⁻¹ case checked across four successively doubled FVM meshes (fine-grid GCI = {ver['gci_fine_pct']:.2f}%, 72×72 vs. 288×288 discretization delta = {ver['err_72_vs_288_C']:.3f} °C). Discrete enthalpy balance closes to machine/solver tolerance (&lt; 10⁻⁸).</p>
          <figure class="bench-fig">
            <img src="../assets/figures/thermal-twin-gci.png?v={v('assets/figures/thermal-twin-gci.png')}" width="2244" height="880" loading="lazy" alt="Four-grid FVM mesh convergence from 36x36 to 288x288 showing monotone approach to Richardson limit and sub-1e-8 discrete energy conservation">
            <figcaption>Generated directly from <code>thermal-twin/data/verification.json</code>: monotone Richardson convergence down to 0.49% fine-grid GCI alongside 4.4–8.0 × 10⁻⁹ discrete conservation residual across all grids.</figcaption>
          </figure>
          <div class="bench-wrap"><table class="bench-table">
            <thead><tr><th>Grid</th><th>T<sub>j,max</sub></th><th>T<sub>s,max</sub></th><th>Δp</th><th>Energy Residual</th><th>Wall Time</th></tr></thead>
            <tbody>{grid_rows}</tbody>
          </table></div>

          <h2 class="subhead">Bayesian Injection–Recovery Calibration</h2>
          <p>Validated across {cal['n_injections']} synthetic fault injections solved by the C++ CHT ground-truth solver with σ<sub>T</sub> = {cal['sig_T_C']} °C and σ<sub>p</sub> = {cal['sig_dp_kpa']} kPa sensor noise using <code>emcee</code> MCMC:</p>
          <figure class="bench-fig">
            <img src="../assets/figures/thermal-twin-bayesian.png?v={v('assets/figures/thermal-twin-bayesian.png')}" width="2244" height="902" loading="lazy" alt="Bayesian MCMC posterior parity plot and 95 percent credible intervals for blind Tj,max and hidden TIM voiding faults">
            <figcaption>Blind recovery trajectories logged in <code>bayesian_calibration.json</code> across sparse noisy thermistors and manifold pressure drop (91.7% overall 95% CI coverage on peak T<sub>j,max</sub> across 60 injections).</figcaption>
          </figure>
          <div class="bench-wrap"><table class="bench-table">
            <thead><tr><th>Target Quantity</th><th>Empirical 68% Coverage</th><th>Empirical 95% Coverage</th></tr></thead>
            <tbody>
              <tr><td>Unobserved Peak T<sub>j,max</sub></td><td><strong>{cov['Tj_max_68_pct']}%</strong></td><td><strong>{cov['Tj_max_95_pct']}%</strong></td></tr>
              <tr><td>Hidden TIM Voiding δ<sub>TIM</sub></td><td>{cov['tim_68_pct']}%</td><td>{cov['tim_95_pct']}%</td></tr>
              <tr><td>Microchannel Fouling β<sub>foul</sub></td><td>{cov['foul_68_pct']}%</td><td>{cov['foul_95_pct']}%</td></tr>
            </tbody>
          </table></div>
          <p><strong>Full archive:</strong> Browse the entire open-source workspace at <a href="https://github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/thermal-twin">github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/thermal-twin</a>.</p>"""


def build_projects():
    order = [p for p in PROJECTS if not p.get("href")]
    for i, p in enumerate(order):
        kind = p.get("kind")
        facts = ""
        for label, key in [("Role", "role"), ("Period", "period"), ("Institution", "institution"), ("Location", "location"), ("Supervised by", "supervisor")]:
            if p.get(key):
                facts += f"<div><dt>{label}</dt><dd>{e(p[key])}</dd></div>"
        steps = "".join(f"<li>{e(s)}</li>" for s in p.get("approach", []))
        papers = [ALL_PUBS[x] for x in p.get("papers", []) if x in ALL_PUBS]
        talks = [t for t in pubs["talks"] if t.get("project") == p["slug"]]
        outputs = ""
        if papers:
            outputs += f'<h2 class="subhead">Publications</h2><ol class="refs">{"".join(ref(x, "../") for x in papers)}</ol>'
        if talks:
            items = "".join(
                f'<li class="ref"><div><span class="t">{e(t["title"])}</span><span class="v"><span>{e(t["kind"])}, {e(t["event"])}, {e(t["year"])}</span>' +
                (f'<span><a href="{e(t["url"])}">Record</a></span>' if t.get("url") else "") + "</span></div></li>" for t in talks)
            outputs += f'<h2 class="subhead">Talks and posters</h2><ol class="refs">{items}</ol>'
        if p.get("output"):
            outputs += f'<h2 class="subhead">Output</h2><p>{e(p["output"])}</p>'
        if p.get("slug") == "thermal-digital-twin":
            outputs += thermal_twin_benchmarks()
        nxt = order[(i + 1) % len(order)]
        tools = f'<div><dt>Methods and tools</dt><dd>{e(p["tools"])}</dd></div>' if p.get("tools") else ""
        repo_link = f'<div><dt>Source code</dt><dd><a href="{e(p["repo"])}">GitHub repository</a></dd></div>' if p.get("repo") else ""
        body = f"""
    <section class="page-head case-head"><div class="wrap">
      <p class="crumb"><a href="../work.html">Work</a> / <a href="../work.html#{kind}">{e(FIELD_LABEL.get(kind, ''))}</a></p>
      <h1>{e(p['title'])}</h1>
      <p class="lede"><em>{e(p['question'])}</em></p>
      {results_list(p, "results results-head")}
    </div></section>
    {f'<div class="wrap case-figure">{figure_block(p["figure"], "../")}</div>' if p.get("figure") else ""}
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2 class="subhead">Overview</h2>
          <p class="big">{e(p['summary'])}</p>
          {f'<h2 class="subhead">Approach</h2><ol class="steps">{steps}</ol>' if steps else ''}
          {outputs}
          <nav class="project-nav" aria-label="Next case study"><span></span><a class="next" href="{nxt['slug']}.html"><span>Next case study</span><strong>{e(nxt['title'])}</strong></a></nav>
        </div>
        <aside class="margin"><dl class="facts">{facts}{tools}{repo_link}</dl></aside>
      </div>
    </div>
    {cta_band("Need a similar model or analysis?", "Fixed-scope simulation sprints, physics-constrained surrogates and Bayesian inference pipelines.", "../")}
"""
        if p.get("figure") == "thermal_twin":
            extra = '\n  <script defer src="../assets/v3/twin.js?v=' + v("assets/v3/twin.js") + '"></script>'
        elif p.get("figure") in ("battery", "aero", "orthotic"):
            extra = '\n  <script defer src="../assets/v3/eng-figures.js?v=' + v("assets/v3/eng-figures.js") + '"></script>'
        elif p.get("figure"):
            extra = '\n  <script defer src="../assets/v3/figures.js?v=' + v("assets/v3/figures.js") + '"></script>'
        else:
            extra = ""
        graph_items = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Work", "item": SITE + "work.html"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": SITE + f"projects/{p['slug']}.html"}]}]
        if p.get("repo"):
            graph_items.append({"@type": "SoftwareSourceCode", "name": p["title"], "description": p["question"],
                                "codeRepository": p["repo"], "programmingLanguage": ["C++", "Python", "JavaScript"],
                                "author": {"@id": SITE + "#person"}})
        crumbs = "".join('\n  <script type="application/ld+json">' + json.dumps(g, ensure_ascii=False) + "</script>" for g in graph_items)
        og_img = "assets/og-thermal-twin.png" if p["slug"] == "thermal-digital-twin" else None
        page(f"projects/{p['slug']}.html", body, title=f"{p['title']} | {NAME}", description=p["question"], active="work", og_image=og_img, extra=extra + crumbs)


def _pub_domain(item):
    t = (item.get("title", "") + " " + item.get("venue", "") + " " + item.get("event", "")).lower()
    doms = []
    if any(k in t for k in ("jwst", "little red", "frb", "fast radio", "gamma-ray", "pbh", "pta", "ai ", "space", "solar", "flame", "classifier", "wave dark matter", "tomography", "black hole")):
        doms.append("astroml")
    if any(k in t for k in ("inflation", "supergravity", "kähler", "kahler", "brane", "phase-space", "beta function", "supersym", "bounce", "primordial", "quadratic gravity", "quintessence")):
        doms.append("supergravity")
    if any(k in t for k in ("dark energy", "recollapse", "hubble", "supernov", "desi", "emergent", "f(t)", "cosmolog", "dark matter", "act dr6")) or not doms:
        doms.append("cosmology")
    return " ".join(doms)


def _research_ref_item(p, is_talk=False):
    dom = _pub_domain(p)
    yr = str(p.get("year", "2026"))
    if is_talk:
        rec = f' <span><a href="{e(p["url"])}">Record</a></span>' if p.get("url") else ""
        place = f', {e(p["place"])}' if p.get("place") else ""
        return (
            f'<li class="ref" data-solo="1" data-domain="{dom}" data-year="{e(yr)}">'
            f'<div><span class="t">{e(p["title"])}</span>'
            f'<span class="v"><span>{e(p["kind"])}, {e(p["event"])}{place} ({e(yr)})</span>{rec}</span></div></li>'
        )
    a = authors(p.get("authors"))
    solo = "1" if p.get("authors") == ["me"] else "0"
    title = e(p["title"])
    href = (f"https://arxiv.org/abs/{p['arxiv']}" if p.get("arxiv") else f"https://doi.org/{p['doi']}" if p.get("doi") else p.get("url"))
    if href:
        title = f'<a href="{e(href)}">{title}</a>'
    venue = []
    if p.get("venue"):
        vn = f'<i>{e(p["venue"])}</i>'
        if p.get("volume"): vn += f' {e(p["volume"])}'
        if p.get("pages"): vn += f', {e(p["pages"])}'
        vn += f' ({e(yr)})'
        venue.append(vn)
    else:
        venue.append(f'arXiv preprint ({e(yr)})')
    venue += ref_links(p)
    if p.get("arxiv"):
        venue.append(f'<a href="https://ui.adsabs.harvard.edu/abs/arXiv:{p["arxiv"]}">ADS</a>')
    venue.append(f'<button type="button" class="pub-bib-btn" data-copy-bib="{e(_bibtex_for(p))}">Copy BibTeX</button>')
    keys = " ".join(x for x in [p.get("arxiv", ""), p.get("doi", "").lower()] if x)
    cites = f'<span class="cites" data-cites="{e(keys)}" hidden></span>' if keys else ""
    a_html = f'<span class="a">{a}</span>' if a else ""
    plain = f'<p class="pub-plain" data-pub-plain hidden>{e(_plain_takeaway(p))}</p>'
    return (
        f'<li class="ref" data-solo="{solo}" data-domain="{dom}" data-year="{e(yr)}">'
        f'<div><span class="t">{title}</span>{a_html}'
        f'<span class="v">{" ".join(f"<span>{x}</span>" for x in venue)}{cites}</span>{plain}</div></li>'
    )


def build_research():
    arts, pre, talks = pubs["articles"], pubs["preprints"], pubs["talks"]
    years = sorted({str(x.get("year", "")) for x in arts + pre + talks if x.get("year")}, reverse=True)
    year_opts = '<option value="all">All years</option>' + "".join(f'<option value="{e(y)}">{e(y)}</option>' for y in years)

    themes = [
        ("Cosmology & Dark Energy", fig_hubble(),
         "Joint DESI DR2, ACT DR6, and 3,714-supernova covariance-aware inference testing dynamical dark energy, recollapse trajectories, and redshift tomography.",
         [("recollapse", "Will the Universe recollapse?"), ("running-hubble", "Redshift tomography with 3,714 supernovae"), ("emergent-ft-gravity", "Emergent f(T) cosmology")]),
        ("Supergravity, Inflation & String Stability", fig_fold(),
         "Analytical saddle-node stability walls in brane–antibrane compactifications, α-attractor hybrid inflation under ACT/DESI, and higher-loop supersymmetric gauge beta functions.",
         [("kahler-stability-wall", "The Kähler stability wall"), ("inflation-act-desi", "Inflation under ACT and DESI"), ("quantum-phase-space", "Deformed phase space")]),
        ("Astrophysical Machine Learning & JWST", fig_inflation(),
         "Out-of-field validated LightGBM morphological selection on 530,000 JWST sources, completeness calibration via 109 spectroscopic SEDs, and wave dark-matter forecasts.",
         [("little-red-dots", "455 JWST Little Red Dots"), ("wave-dark-matter", "Wave dark matter at cosmic dawn"), ("frb-lensing", "Compact-binary FRB lensing")]),
    ]
    theme_html = "".join(
        f'<article class="theme"><figure class="figure">{svg}</figure><h3>{e(title)}</h3><p>{e(text)}</p>'
        f'<ul class="related">{"".join(f"<li><a href={json.dumps(project_href(s))}>{e(t)}</a></li>" for s, t in rel)}</ul></article>'
        for title, svg, text, rel in themes
    )

    body = f"""
    <section class="page-head"><div class="wrap">
      <p class="mono-eyebrow">Academic Research &amp; Publication Ledger</p>
      <h1>Research &amp; Publications</h1>
      <p class="lede">15+ peer-reviewed publications &amp; preprints (110+ citations across Google Scholar &amp; INSPIRE-HEP), spanning observational cosmology, supergravity inflation, string compactifications, and astrophysical machine learning.</p>
      <div class="actions">
        <a class="btn btn-primary" href="#articles">Publication Ledger ({len(arts) + len(pre)})</a>
        <a class="btn" href="lab.html">Open Interactive Simulators (/lab)</a>
      </div>
    </div></section>

    <div class="wrap">
      <section class="mono-sec" id="theory" aria-labelledby="h-themes">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Research Themes Overview</span>
            <h2 id="h-themes">Three Connected Theoretical &amp; Observational Pillars</h2>
          </div>
        </div>
        <div class="themes">{theme_html}</div>
      </section>

      <section class="mono-sec" id="ledger" aria-labelledby="h-ledger">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Structured Publication Ledger</span>
            <h2 id="h-ledger">Peer-Reviewed Articles, arXiv Preprints &amp; Conference Talks</h2>
          </div>
          <span class="mono-val" style="font-family:var(--mono);font-size:.86rem;color:var(--science)">110+ Citations · Google Scholar &amp; INSPIRE-HEP</span>
        </div>

        <div class="filter-bar" data-research-filter>
          <div class="chips" role="group" aria-label="Filter by publication category">
            <button type="button" class="chip" data-pub-section-filter="all" aria-pressed="true">All ({len(arts) + len(pre) + len(talks)})</button>
            <button type="button" class="chip" data-pub-section-filter="articles" aria-pressed="false">Journal Articles ({len(arts)})</button>
            <button type="button" class="chip" data-pub-section-filter="preprints" aria-pressed="false">arXiv Preprints ({len(pre)})</button>
            <button type="button" class="chip" data-pub-section-filter="talks" aria-pressed="false">Invited &amp; Conference Talks ({len(talks)})</button>
            <button type="button" class="chip" data-pub-section-filter="solo" aria-pressed="false">Single-Author</button>
          </div>
          <div class="chips" role="group" aria-label="Filter by scientific domain">
            <button type="button" class="chip" data-pub-domain-filter="all" aria-pressed="true">All Domains</button>
            <button type="button" class="chip" data-pub-domain-filter="cosmology" aria-pressed="false">Cosmology &amp; Dark Energy</button>
            <button type="button" class="chip" data-pub-domain-filter="supergravity" aria-pressed="false">Supergravity &amp; Inflation</button>
            <button type="button" class="chip" data-pub-domain-filter="astroml" aria-pressed="false">Astrophysical ML</button>
            <button type="button" class="chip" data-toggle-plain aria-pressed="false">Plain-English Takeaways</button>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:.75rem;align-items:center">
            <select class="filter-input" style="max-width:11rem" data-pub-year-filter aria-label="Filter publications by year">{year_opts}</select>
            <input class="filter-input" type="search" data-pub-search placeholder="Search title, venue, arXiv ID, DOI, or co-author…" aria-label="Search publications">
          </div>
          <p class="filter-count" data-pub-count aria-live="polite"></p>
        </div>

        <section class="section" id="articles" data-pub-section="articles" aria-labelledby="h-articles">
          <h3 class="section-title" id="h-articles">Peer-Reviewed Journal Articles ({len(arts)})</h3>
          <div class="narrow"><ol class="refs">{"".join(_research_ref_item(p) for p in arts)}</ol></div>
        </section>

        <section class="section" id="preprints" data-pub-section="preprints" aria-labelledby="h-preprints">
          <h3 class="section-title" id="h-preprints">arXiv Preprints ({len(pre)})</h3>
          <div class="narrow"><ol class="refs">{"".join(_research_ref_item(p) for p in pre)}</ol></div>
        </section>

        <section class="section" id="talks" data-pub-section="talks" aria-labelledby="h-talks">
          <h3 class="section-title" id="h-talks">Invited &amp; Conference Talks ({len(talks)})</h3>
          <div class="narrow"><ol class="refs">{"".join(_research_ref_item(t, is_talk=True) for t in talks)}</ol></div>
        </section>
      </section>
    </div>"""
    page("research.html", body, title=f"Research & Publications | {NAME}",
         description="15+ peer-reviewed publications and arXiv preprints (110+ citations) in cosmology, supergravity inflation, string compactifications, and astrophysical ML.",
         active="research",
         extra='\n  <script defer src="assets/v3/pub-tools.js?v=' + v("assets/v3/pub-tools.js") + '"></script>' + ld_graph(articles=arts + pre))


def build_about():
    bio = "".join(f"<p>{e(p)}</p>" for p in profile["bio"])
    now_items = profile["currently"] + [
        {"label": "Location & Timezone", "text": "Florence, Italy (CET)", "href": ""},
        {"label": "Direct Email", "text": EMAIL, "href": f"mailto:{EMAIL}"},
    ]
    now = ""
    for c in now_items:
        t = f'<a href="{e(c["href"])}">{e(c["text"])}</a>' if c.get("href") else e(c["text"])
        now += f"<div><dt>{e(c['label'])}</dt><dd>{t}</dd></div>"

    research_roles = "".join(
        f'<li><a href="{project_href(a["project"])}"><strong>{e(a["org"])}</strong><span>{e(a["role"])} · {e(a["place"])}, {e(a["dates"])}</span></a></li>'
        for a in profile["appointments"]
    )
    eng_roles = "".join(
        f'<li><a href="{project_href(a["project"])}"><strong>{e(a["org"])}</strong><span>{e(a["role"])} · {e(a["place"])}, {e(a["dates"])}</span></a></li>'
        for a in profile["engineering"]
    )
    honours = "".join(
        f'<li><span class="hl-num">{idx:02d}</span><div><span class="hl-title">{e(h["title"])}</span><span class="hl-org">{e(h["org"])}</span></div><span class="hl-year">{e(h["year"])}</span></li>'
        for idx, h in enumerate(profile["honours"], 1)
    )
    grants_eur = [
        ("₹2,000,000", "~€22,000", "Vision Group on Science and Technology (VGST), Government of Karnataka", "Bio-inspired aeroacoustics thesis"),
        ("₹210,000", "~€2,300", "BMSCE R&D Cell", "Two papers at IAC 2024, Milan"),
        ("₹150,000", "~€1,700", "La Fondation Dassault Systèmes", "Fatigue-resistant orthotics project"),
    ]
    grant_rows = "".join(
        f"<tr><td><strong>{eur}</strong></td><td>{inr}</td><td>{e(src)}</td><td>{e(purpose)}</td></tr>"
        for inr, eur, src, purpose in grants_eur
    )
    stack = "".join(f"<div><dt>{e(s['area'])}</dt><dd>{e(s['items'])}</dd></div>" for s in profile["toolkit"] + [x for x in profile["stack"] if x["area"] in ("Physics codes", "Data")])
    edu = "".join(f'<li><strong>{e(x["degree"])}</strong><span>{e(x["place"])}, {e(x["dates"])} · {e(x["detail"])}</span></li>' for x in profile["education"])

    body = f"""
    <section class="page-head"><div class="wrap">
      <p class="mono-eyebrow">Biography &amp; Institutional Dossier</p>
      <h1>About {e(NAME)}</h1>
      <p class="lede">Computational Physicist &amp; Multiphysics Engineer in Florence—uniting continuum fluid/thermal transport with perturbative field theory and Bayesian inference into verified numerical software and peer-reviewed research.</p>
      <div class="actions">
        <button class="btn btn-primary" type="button" onclick="window.print()">Download Executive CV (PDF)</button>
        <a class="btn" href="contact.html">Start a Technical Project</a>
      </div>
    </div></section>

    <section class="proof-band" aria-label="Verified credentials"><div class="wrap">{metrics_band()}</div></section>

    <div class="wrap">
      <section class="mono-sec" aria-label="Unified narrative profile">
        <div class="about-grid">
          <figure class="portrait"><img src="assets/portrait-about.webp" width="1122" height="1402" alt="Portrait of {e(NAME)}"></figure>
          <div class="text">
            {bio}
            <p>Mechanical engineering and theoretical physics reinforce each other directly in scientific computing: exact conservation laws, dimensional scaling, and perturbation theory prevent silent unphysical drift in neural surrogates, while hands-on CFD, FEA, and experimental wind-tunnel testing anchor numerical software to real hardware tolerances.</p>
          </div>
          <dl class="now">{now}</dl>
        </div>
      </section>

      <section class="mono-sec" id="honours" aria-labelledby="h-honours">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Academic Recognition</span>
            <h2 id="h-honours">Fellowships, Honours &amp; Design Patent</h2>
          </div>
        </div>
        <ol class="honour-ledger">{honours}</ol>
      </section>

      <section class="mono-sec" id="grants" aria-labelledby="h-funding">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Competitive Grants (EUR &amp; INR)</span>
            <h2 id="h-funding">~€26k (₹2,360,000) Across Three Competitive Awards</h2>
          </div>
        </div>
        <div class="bench-wrap">
          <table class="bench-table">
            <thead><tr><th>EUR Equivalent</th><th>INR Award</th><th>Funding Body</th><th>Research Scope</th></tr></thead>
            <tbody>{grant_rows}</tbody>
          </table>
        </div>
      </section>

      <section class="mono-sec" id="timeline" aria-labelledby="h-where">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Chronological Institutional Timeline</span>
            <h2 id="h-where">Research Appointments &amp; Applied Engineering</h2>
          </div>
        </div>
        <p class="about-sub">International Research Appointments</p>
        <ul class="where">{research_roles}</ul>
        <p class="about-sub">Applied Engineering, CFD &amp; Hardware Development</p>
        <ul class="where">{eng_roles}</ul>
      </section>

      <section class="mono-sec" aria-labelledby="h-edu">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Education &amp; Stack</span>
            <h2 id="h-edu">Academic Training &amp; Technical Toolkit</h2>
          </div>
        </div>
        <ul class="honours">{edu}</ul>
        <dl class="skills" style="margin-top:2rem">{stack}</dl>
        <p class="margin-note" id="certifications" style="margin-top:2rem;border-top:1px solid var(--rule);padding-top:1rem"><strong>Platform technical assessments note:</strong> Completed 8 verified technical domains via micro1 live engineering &amp; physics evaluations (Applied Aerodynamics, CLI Aerodynamics Tooling, Coding, General Relativity, Cosmology &amp; Inflation, Holography/String QFT, Quantum Information Holography, and Technical LaTeX).</p>
      </section>

      <section class="mono-sec" aria-label="Institutional collaborations">{orgs_block("Institutional collaborations")}</section>
    </div>
    {cta_band()}"""
    page("about.html", body, title=f"About & CV | {NAME}", description=f"{NAME}, Computational Physicist & Multiphysics Engineer in Florence: unified biography, institutional timeline, fellowships, EUR/INR grants, and executive CV.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    body = f"""
    <section class="page-head"><div class="wrap">
      <p class="mono-eyebrow">Split Scoping Desk</p>
      <h1>Start a Technical Project</h1>
      <p class="lede">Scoped multiphysics verification audits, physics-constrained neural surrogates, Bayesian UQ pipelines, and research collaborations—delivered with reproducible code and explicit error bounds.</p>
    </div></section>
    <div class="wrap mono-sec" style="padding-top:3rem">
      <div class="scoping-desk">
        <div>
          <div class="mono-sec-head" style="margin-bottom:1.5rem">
            <div>
              <span class="mono-sec-num">Direct Channels &amp; Terms</span>
              <h2 style="font-size:1.45rem">Engagement FAQ</h2>
            </div>
          </div>
          <p style="margin-top:0">Direct email: <a class="text-link" href="mailto:{EMAIL}?subject=Technical%20Project%20Scoping">{EMAIL}</a></p>
          <div class="actions" style="margin-bottom:2rem">
            <button class="btn" type="button" data-copy="{EMAIL}">Copy email</button>
            <button class="btn" type="button" data-prefill-call>Request 15-min scoping call</button>
          </div>
          <dl class="faq-list">
            <div>
              <dt>Typical Sprint Durations</dt>
              <dd>Track 01 Verification Audits run 1–2 weeks; Track 02 Conserved Surrogates &amp; Digital Twins run 3–6 weeks; Track 03 SciML &amp; Frontier Physics Evals run on milestone or monthly retainer.</dd>
            </div>
            <div>
              <dt>Mutual NDA Readiness</dt>
              <dd>Standard mutual NDAs are reviewed and signed prior to receiving proprietary CAD geometry, solver input decks, or hardware telemetry datasets.</dd>
            </div>
            <div>
              <dt>Code &amp; IP Ownership</dt>
              <dd>100% of custom client deliverables—solver decks, DoE pipelines, PyTorch/JAX surrogate code, and verification harnesses—transfer cleanly to your team with zero ongoing license lock-in.</dd>
            </div>
            <div>
              <dt>CET Timezone Overlap</dt>
              <dd>Based in Florence, Italy (CET/CEST), providing full working-day overlap across Europe and morning/afternoon windows with US East/West Coast and East Asia teams. Response within one working day.</dd>
            </div>
          </dl>
          <div style="margin-top:2rem;padding-top:1.25rem;border-top:1px solid var(--rule)">
            <p class="mono-eyebrow" style="margin-bottom:.65rem">Academic &amp; Code Profiles</p>
            <ul class="links">{links}</ul>
          </div>
        </div>

        <div class="intake-card">
          <form class="brief" id="inquire" data-brief data-to="{EMAIL}" data-endpoint="" aria-labelledby="brief-h" novalidate>
            <h2 id="brief-h" style="margin:0 0 .5rem">Structured Technical Intake</h2>
            <p class="brief-note" style="margin-top:0">Validates your scoping parameters client-side, displays an immediate structured summary, and dispatches cleanly without third-party popups.</p>
            <div class="brief-grid">
              <label>Name / Organization<input name="name" type="text" autocomplete="organization" required placeholder="Dr. Elena Rossi · Acme Thermal Systems"></label>
              <label>Work Email<input name="email" type="email" autocomplete="email" required placeholder="name@organization.com"></label>
              <label>Engagement Track / Domain<select name="type" required>
                <option value="">Select domain</option>
                <option>Track 01 · Solver, Mesh &amp; Multiphysics Audit (1–2 Wks)</option>
                <option>Track 02 · Conserved Surrogate &amp; Bayesian Twin (3–6 Wks)</option>
                <option>Track 03 · SciML &amp; Frontier Physics Evals</option>
                <option>Academic Research Collaboration</option>
              </select></label>
              <label>Current Solver / Tool Stack<input name="stack" type="text" placeholder="OpenFOAM, ANSYS Fluent, PyTorch, JAX, C++…"></label>
              <label>Target Timeline<select name="timeline">
                <option value="">Select timeline</option>
                <option>Immediate (1–2 weeks)</option>
                <option>Sprint (3–6 weeks)</option>
                <option>Quarter (1–3 months)</option>
                <option>Ongoing Retainer / Research</option>
              </select></label>
              <label>Budget / Scope Tier<select name="budget">
                <option value="">Select qualification tier</option>
                <option>Audit Sprint (€3k – €7k)</option>
                <option>Surrogate / Twin Build (€8k – €20k)</option>
                <option>Multi-Month R&amp;D / Retainer (€20k+)</option>
                <option>Academic Grant / Co-Authorship</option>
              </select></label>
              <label>NDA Required?<select name="nda">
                <option value="">Select</option>
                <option>Yes — Mutual NDA before file transfer</option>
                <option>No — Public / open scope</option>
                <option>To discuss on scoping call</option>
              </select></label>
              <label class="wide">Technical Problem, Data &amp; Deliverables<textarea name="summary" rows="5" required placeholder="State the governing physics or bottleneck, existing CAD/solver/data assets, and the engineering decision depending on the verified output."></textarea></label>
            </div>
            <div class="actions">
              <button class="btn btn-primary" type="submit" data-via="gmail">Assemble &amp; Open Gmail</button>
              <button class="btn" type="submit" data-via="outlook">Open Outlook</button>
              <button class="btn" type="submit" data-via="mail">Default Mail App</button>
              <button class="btn" type="submit" data-via="copy">Copy Brief</button>
            </div>
            <p class="brief-status" data-brief-status aria-live="polite"></p>
            <div class="intake-confirm" data-intake-confirm hidden aria-live="polite"></div>
          </form>
        </div>
      </div>
    </div>"""
    contact_ld = '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ContactPage", "name": f"Contact | {NAME}", "url": SITE + "contact.html", "mainEntity": {"@id": SITE + "#person"}}, ensure_ascii=False) + "</script>"
    page("contact.html", body, title=f"Start a Project | {NAME}", description="Structured technical project intake, engagement FAQ, NDA/IP ownership terms, and direct CET contact for Swapnil Kumar Singh.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>' + ld_graph() + contact_ld)


def build_lab():
    def slider(name, label, lo, hi, step, val):
        return f'<label class="fig-slider">{label} <output data-val="{name}"></output><input type="range" aria-label="{e(label)}" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'

    fig_js = f'assets/v3/figures.js?v={v("assets/v3/figures.js")}'
    fold_js = f'assets/v3/fold.js?v={v("assets/v3/fold.js")}'
    lab_js = f'assets/v3/lab.js?v={v("assets/v3/lab.js")}'

    body = f"""
    <section class="page-head"><div class="wrap">
      <p class="mono-eyebrow">Focused Laboratory Workspace</p>
      <h1>Interactive Physics &amp; Numerical Lab</h1>
      <p class="lede">Four cosmology and astrophysics simulators migrated off the homepage plus classical PDE convergence and Bayesian MCMC benchmarks. Each simulator module lazy-loads on selection to keep initial load instantaneous.</p>
    </div></section>
    <div class="wrap mono-sec" style="padding-top:2.5rem">
      <div class="lab-workspace" data-lab-workspace>
        <nav class="lab-sidebar" role="tablist" aria-label="Select interactive simulator" aria-orientation="vertical">
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="true" tabindex="0" data-lab-select="recollapse">
            <strong>01 · No-Scale Dark Energy Solver</strong>
            <span>DESI DR2 + 3,714 SNe · Turnaround &amp; Recollapse</span>
          </button>
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="false" tabindex="-1" data-lab-select="lrd">
            <strong>02 · JWST Little Red Dots Classifier</strong>
            <span>455 LRDs · 7 ASTRODEEP Fields · 0.984 AUC</span>
          </button>
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="false" tabindex="-1" data-lab-select="wavedm">
            <strong>03 · Ultralight Wave Dark Matter</strong>
            <span>z = 11–16 JWST Halo Marginalization Forecast</span>
          </button>
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="false" tabindex="-1" data-lab-select="kahler">
            <strong>04 · Kähler Stability Wall Explorer</strong>
            <span>arXiv:2611.08491 · 3D Atlas &amp; Fold Normal Form</span>
          </button>
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="false" tabindex="-1" data-lab-select="heat">
            <strong>05 · Heat-Equation Convergence</strong>
            <span>FTCS Stability (r ≤ ½) &amp; 2nd-Order Error</span>
          </button>
          <button type="button" class="lab-nav-btn" role="tab" aria-selected="false" tabindex="-1" data-lab-select="bayes">
            <strong>06 · Bayesian MCMC Calibration</strong>
            <span>20,000-Step Metropolis vs. Analytic Posterior</span>
          </button>
        </nav>

        <div class="lab-stage">
          <section id="recollapse" role="tabpanel" data-lab-panel="recollapse" data-lazy-scripts="{fig_js}">
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Simulator 01 · Lazy-Loaded</span><h2>No-Scale Supergravity Dark Energy Solver</h2></div>
              <a class="text-link" href="projects/recollapse.html">Read full study →</a>
            </div>
            <p class="lab-lede" style="margin-top:0">Compare radiative thawing dark-energy solutions across four supernova compilations paired with DESI DR2 BAO and compressed CMB priors.</p>
            {figure_block("recollapse")}
          </section>

          <section id="lrd" role="tabpanel" data-lab-panel="lrd" data-lazy-scripts="{fig_js}" hidden>
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Simulator 02 · Lazy-Loaded</span><h2>JWST Little Red Dots Abundance &amp; Field Census</h2></div>
              <a class="text-link" href="projects/little-red-dots.html">Read full study →</a>
            </div>
            <p class="lab-lede" style="margin-top:0">Inspect completeness-corrected comoving densities across 455 selected Little Red Dots in seven ASTRODEEP-JWST fields.</p>
            {figure_block("lrd")}
          </section>

          <section id="wavedm" role="tabpanel" data-lab-panel="wavedm" data-lazy-scripts="{fig_js}" hidden>
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Simulator 03 · Lazy-Loaded</span><h2>Ultralight Wave Dark Matter Survey Forecast</h2></div>
              <a class="text-link" href="projects/wave-dark-matter.html">Read full study →</a>
            </div>
            <p class="lab-lede" style="margin-top:0">Sweep ultralight boson mass and JWST survey area/depth to inspect halo-suppression exclusion limits with marginalized galaxy physics.</p>
            {figure_block("wavedm")}
          </section>

          <section id="kahler" role="tabpanel" data-lab-panel="kahler" data-lazy-scripts="{fold_js}" hidden>
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Simulator 04 · Lazy-Loaded</span><h2>The Kähler Stability Wall Explorer</h2></div>
              <a class="text-link" href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491 →</a>
            </div>
            <p class="lab-lede" style="margin-top:0">Vary anti-D3 brane uplift to watch the Kähler volume minimum and decompactification barrier coalesce at the exact saddle-node fold.</p>
            {figure_block("fold")}
            <div class="lab-frame" style="margin-top:1.5rem">
              <iframe title="The Kähler stability wall: interactive 3D atlas" data-src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
              <div class="lab-frame-bar"><span>3D string compactification potential &amp; 6,400-flux scan.</span><a href="research/kahler-stability-wall/">Open in full tab</a></div>
            </div>
          </section>

          <section id="heat" role="tabpanel" data-lab-panel="heat" data-lazy-scripts="{lab_js}" data-lab="heat" hidden>
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Benchmark 05 · Lazy-Loaded</span><h2>Heat Conduction &amp; Convergence Verification</h2></div>
            </div>
            <p class="lab-lede" style="margin-top:0">Explicit FTCS solver for u<sub>t</sub> = u<sub>xx</sub> compared against exact e<sup>−π²t</sup> sin πx. Refine N for 2nd-order convergence or push r &gt; 0.5 to trigger CFL instability.</p>
            <div class="fig-panel">
              <div class="fig-plot">
                <svg data-plot="profile" viewBox="0 0 600 340" role="img" aria-label="Numerical and exact temperature profiles at t = 0.1"></svg>
                <svg data-plot="conv" viewBox="0 0 600 240" role="img" aria-label="Maximum error against grid spacing on logarithmic axes" class="lab-second"></svg>
              </div>
              <div class="fig-read">
                {slider("n", "Grid intervals N", 6, 80, 1, 20)}
                {slider("r", "Fourier number r = Δt / Δx²", 0.1, 0.6, 0.01, 0.4)}
                <dl>
                  <div><dt>Maximum error at t = 0.1</dt><dd data-out="err">—</dd></div>
                  <div><dt>Observed order of convergence</dt><dd data-out="order">—</dd></div>
                  <div><dt>Time steps</dt><dd data-out="steps">—</dd></div>
                </dl>
                <p class="fig-tip" data-out="state" aria-live="polite"></p>
              </div>
            </div>
          </section>

          <section id="bayes" role="tabpanel" data-lab-panel="bayes" data-lazy-scripts="{lab_js}" data-lab="bayes" hidden>
            <div class="mono-sec-head" style="border-top:0;padding-top:0;margin-bottom:1.25rem">
              <div><span class="mono-sec-num">Benchmark 06 · Lazy-Loaded</span><h2>Bayesian Inference with Metropolis MCMC</h2></div>
            </div>
            <p class="lab-lede" style="margin-top:0">20,000-step Metropolis sampler run directly in your browser and checked against the exact closed-form Gaussian linear-regression posterior.</p>
            <div class="fig-panel">
              <div class="fig-plot">
                <svg data-plot="fit" viewBox="0 0 600 340" role="img" aria-label="Data, true line and lines drawn from the posterior"></svg>
                <svg data-plot="post" viewBox="0 0 600 210" role="img" aria-label="Posterior of the slope: MCMC histogram and analytic curve" class="lab-second"></svg>
              </div>
              <div class="fig-read">
                {slider("npts", "Data points", 5, 100, 1, 20)}
                {slider("sigma", "Noise σ", 0.2, 4, 0.1, 1.5)}
                <div class="actions"><button class="btn" type="button" data-redraw>Draw new data</button></div>
                <dl>
                  <div><dt>Slope from MCMC</dt><dd data-out="mcmc">—</dd></div>
                  <div><dt>Slope, analytic posterior</dt><dd data-out="exact">—</dd></div>
                  <div><dt>Distance from true slope 1.2</dt><dd data-out="pull">—</dd></div>
                  <div><dt>Acceptance rate</dt><dd data-out="acc">—</dd></div>
                </dl>
              </div>
            </div>
          </section>
        </div>
      </div>

      <section class="mono-sec" aria-labelledby="spec-labs-h">
        <div class="mono-sec-head">
          <div>
            <span class="mono-sec-num">Standalone Multiphysics Suites</span>
            <h2 id="spec-labs-h">Additional Interactive Solvers</h2>
          </div>
        </div>
        <ul class="ruled-index">
          <li><a href="index.html#cold-plate-twin"><span><span class="ri-title">Cold-Plate Conjugate Heat Transfer Digital Twin</span><span class="ri-desc">Homepage flagship 3-tab browser POD surrogate, Bayesian MCMC fault diagnostics &amp; validation bounds.</span></span><span class="ri-metric">0.057% residual</span></a></li>
          <li><a href="gpu-datacenter-physics.html"><span><span class="ri-title">DiffCool-3D · Datacenter &amp; 32-Hi Memory Co-Design</span><span class="ri-desc">Differentiable 3D electro-thermal-fluidic FVM solver with O(1) implicit adjoints.</span></span><span class="ri-metric">−84.4 K arrest</span></a></li>
          <li><a href="quantum-cfd-ml.html"><span><span class="ri-title">Cryo-TPMS CFD × PC-UFNO</span><span class="ri-desc">18–77 K cryogenic helium microchannels with Kapitza jump and Debye freeze-out.</span></span><span class="ri-metric">509× speedup</span></a></li>
          <li><a href="fusion-mhd-ml.html"><span><span class="ri-title">HELIX-FCI Fusion Blanket MHD × GaugeCurl-FNO</span><span class="ri-desc">10 T tokamak liquid-metal blanket solver preserving exact discrete ∇·(u, J) = 0.</span></span><span class="ri-metric">2,486× speedup</span></a></li>
          <li><a href="quantum-worlds.html"><span><span class="ri-title">Quantum Worlds: QM to Quantum Gravity</span><span class="ri-desc">Crank–Nicolson Schrödinger, 1-loop RG flow, horizons, and Page-curve islands.</span></span><span class="ri-metric">Monograph</span></a></li>
        </ul>
      </section>
    </div>"""
    page("lab.html", body, title=f"Interactive Lab | {NAME}",
         description="Lazy-loaded browser simulators: No-Scale Supergravity Dark Energy, JWST Little Red Dots, Wave Dark Matter, Kähler Stability Wall, FTCS heat convergence, and Metropolis MCMC.",
         active="lab", og_image="research/kahler-stability-wall/og-cover.png",
         extra='\n  <script defer src="assets/v3/lab-workspace.js?v=' + v("assets/v3/lab-workspace.js") + '"></script>')



def build_private():
    body = f"""
    <section class="page-head private-head"><div class="wrap">
      <h1 data-wb-title>PI &amp; client dossier</h1>
      <p class="lede" data-wb-note>Confidential workflows, reproduction scripts and work in progress. Looking for public case studies? See <a href="work.html">Work</a>.</p>
      <form class="private-form" data-private-form autocomplete="off">
        <label for="pw">Access code</label>
        <div class="private-row"><input id="pw" type="password" required minlength="10" autocomplete="current-password"><button class="btn btn-primary" type="submit">Open dossier</button></div>
        <p class="private-status" data-private-status aria-live="polite"></p>
      <p class="private-request">Need an access key? <a href="contact.html?area=Technical%20review&amp;timeline=Within%202%20weeks&amp;summary=Requesting%20an%20access%20passphrase%20for%20the%20encrypted%20PI%20%26%20Client%20Dossier.%0A%0AOrganisation%20%2F%20purpose%3A%20#inquire">Request access key →</a> or write to <a href="mailto:{EMAIL}?subject=Portfolio%20access">{EMAIL}</a>.</p>
      </form>
      <div class="dossier-preview" aria-label="What is inside the encrypted dossier">
        <article class="dossier-card"><h3>01 · Solver Workflows</h3><p>Interactive flow graphs, convergence gates, and C++/OpenFOAM/PyTorch recipes.</p></article>
        <article class="dossier-card"><h3>02 · Reproduction Scripts</h3><p>Exact CLI commands, stacks, and harnesses for technical due diligence.</p></article>
        <article class="dossier-card"><h3>03 · Active Manuscripts</h3><p>Pre-submission derivations, progress trackers, and open mathematical directions.</p></article>
        <article class="dossier-card"><h3>04 · Local AES-256-GCM</h3><p>Zero-knowledge browser decryption; your key never touches any server.</p></article>
      </div>
      <div class="wb-meta" data-wb-meta hidden><span data-wb-updated></span><button class="btn" type="button" data-wb-print>Print or save as PDF</button><button class="btn" type="button" data-wb-lock>Close portfolio</button></div>
    </div></section>
    <div data-workbench hidden>
      <nav class="pf-subnav" aria-label="Portfolio sections"><div class="wrap"><ol data-wb-toc></ol></div></nav>
      <div class="wrap pf-body" data-wb-panels></div>
    </div>"""
    page("private.html", body, title=f"Research portfolio | {NAME}", description="Research portfolio of Swapnil Kumar Singh. Access is by invitation.", noindex=True,
         active="portfolio", extra='\n  <script defer src="assets/v3/private.js?v=' + v("assets/v3/private.js") + '"></script>')


def build_privacy():
    body = """
    <section class="page-head"><div class="wrap"><h1>Privacy</h1>
      <p class="lede">No accounts, advertising, analytics or cookies.</p></div></section>
    <div class="wrap"><div class="article" style="padding-top:3.5rem"><div class="main prose">
      <h2>Who is responsible</h2>
      <p>This is the personal research website of Swapnil Kumar Singh, Florence, Italy. Write to <a href="mailto:swapnilsingh.ph@gmail.com">swapnilsingh.ph@gmail.com</a> with any privacy question.</p>
      <h2>Analytics</h2>
      <p>None. The site uses no analytics or tracking scripts.</p>
      <h2>Project brief form</h2>
      <p>The project brief on the contact page is never sent to a server. It only assembles your text into an email draft or copies it to your clipboard; nothing is stored.</p>
      <h2>Hosting and other services</h2>
      <p>The site is hosted on GitHub Pages, which processes connection data such as IP addresses to deliver pages (<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>). All typefaces are served from this site; nothing is loaded from Google. Pages that list publications ask the public INSPIRE-HEP database for current citation counts; that request contains no personal data beyond what any web request carries. The private area is encrypted: its contents are decrypted in your browser with the password, which is never sent anywhere. Links to arXiv, INSPIRE-HEP, journals, GitHub and LinkedIn lead to sites with their own policies.</p>
      <h2>Email</h2>
      <p>If you write to me, I use your message and address only to reply, and keep them no longer than the conversation needs.</p>
      <h2>Your rights</h2>
      <p>You can ask for access to, correction or deletion of personal data I hold about you, and you can complain to the Garante per la protezione dei dati personali.</p>
      <p class="margin-note">Last updated 29 November 2026.</p>
    </div><aside class="margin"></aside></div></div>"""
    page("privacy.html", body, title=f"Privacy | {NAME}", description="Privacy information for the personal research website of Swapnil Kumar Singh.", noindex=True)


def build_404():
    body = """
    <div class="wrap lost">
      <p class="code" aria-hidden="true">404</p>
      <h1>There is nothing at this address.</h1>
      <p>The page may have moved when the site was reorganised. These are the main sections:</p>
      <div class="actions"><a class="btn btn-primary" href="/">Home</a><a class="btn" href="/work.html">Work</a><a class="btn" href="/research.html">Research</a><a class="btn" href="/lab.html">Lab</a><a class="btn" href="/contact.html">Contact</a></div>
    </div>"""
    # 404 is served at arbitrary depths, so it uses root-absolute asset paths.
    out = head(title=f"Page not found | {NAME}", description="This page does not exist.", path="404.html", prefix="/", noindex=True)
    out += header(None, "/") + '\n  <main id="main">' + body + "\n  </main>" + footer("/")
    (ROOT / "404.html").write_text(out, "utf8")


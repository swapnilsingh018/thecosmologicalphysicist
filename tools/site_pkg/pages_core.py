from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar
from .pages_essays import ESSAYS, ood_torture_block

def build_home():
    # 05 · Selected Work & Research Index (Zero duplication: Cold-Plate Twin is Section 04 above)
    eng_items = [
        ("quantum-cfd-ml.html", "Quantum Cryo-CFD & PC-UFNO",
         "18 K Debye–Casimir–Kapitza multigrid Navier–Stokes and neural operator for gyroid heat exchangers.",
         "3.1× Nu · 18 K"),
        ("gpu-datacenter-physics.html", "DiffCool-3D · 32-Hi HBM Stack Co-Design",
         "Differentiable porous TPMS and copper TSV topology optimization arresting stacked-memory runaway.",
         "222.7 → 71.8 °C"),
        ("projects/bio-inspired-aeroacoustics.html", "Bio-Inspired Airfoil Aeroacoustics",
         "RANS SST k–ω + Ffowcs Williams–Hawkings aeroacoustic simulation validated in wind-tunnel tests.",
         "−6 dB · < 3% lift"),
        ("fusion-mhd-ml.html", "HELIX-FCI Fusion Blanket MHD × GaugeCurl-FNO",
         "Divergence-free curl neural operators for 10 T liquid-metal tokamak breeding blankets.",
         "5.80× drag drop"),
    ]
    res_items = [
        ("lab.html#recollapse", "No-Scale Supergravity & Dark Energy Recollapse",
         "Joint DESI DR2, ACT DR6, and 3,714-supernova covariance-aware Bayesian MCMC constraints.",
         "3,714 SNe · DESI DR2"),
        ("lab.html#lrd", "JWST Little Red Dots Classifier",
         "Out-of-field validated LightGBM selection across seven ASTRODEEP-JWST fields with completeness curve.",
         "455 LRDs · 0.984 AUC"),
        ("lab.html#wavedm", "Ultralight Wave Dark Matter Forecast",
         "Halo mass-function suppression and next-generation deep-survey reach across m₂₂.",
         "z = 6–12 · m₂₂"),
        ("lab.html#kahler", "The Kähler Stability Wall (arXiv:2611.08491)",
         "Exact saddle-node catastrophe U_σ = U_σσ = 0 governing anti-D3 brane uplift and 6,400 flux filters.",
         "arXiv:2611.08491"),
    ]
    eng_rows = "".join(
        f'<li><a href="{href}"><span><span class="ri-title">{e(t)}</span><span class="ri-sub">{e(s)}</span></span> <span class="ri-kpi">{e(k)}</span></a></li>'
        for href, t, s, k in eng_items
    )
    res_rows = "".join(
        f'<li><a href="{href}"><span><span class="ri-title">{e(t)}</span><span class="ri-sub">{e(s)}</span></span> <span class="ri-kpi">{e(k)}</span></a></li>'
        for href, t, s, k in res_items
    )

    # 06 · Recognition ordered strictly by academic hierarchy (PDF Section 5)
    top_honours = profile["honours"][:4]
    recog_rows = "".join(
        f'<li><span class="recog-rank">0{i}</span><div><strong>{e(h["title"])}</strong><span>{e(h["org"])} ({e(h["year"])})</span></div></li>'
        for i, h in enumerate(top_honours, 1)
    )
    affil_list = " · ".join(["NAOJ", "Sapienza", "ENEA", "NTHU", "University of Warsaw", "Dassault Systèmes", "University of Florence"])

    body = f"""
    <section class="cinema-hero" aria-labelledby="hero-h">
      <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
      <canvas class="photon-layer" data-photon-canvas aria-hidden="true"></canvas>
      <div class="wrap">
        <div class="cinema-hero-copy">
          <p class="cinema-eyebrow">Computational Physicist &amp; Multiphysics Engineer</p>
          <h1 class="hero-thesis" id="hero-h">Validated Multiphysics Simulation, Conserved Surrogates &amp; Bayesian UQ.</h1>
          <p class="lede">{e(profile["lede"])}</p>
          <div class="actions">
            <a class="btn btn-primary" href="contact.html#inquire">Scope a Technical Project</a>
            <a class="btn" href="#cold-plate-twin">Inspect Live Cold-Plate Twin ↓</a>
          </div>
          <p class="cinema-hero-status"><strong>{e(NAME)}</strong> · {e(profile["availability"])}</p>
        </div>
      </div>
      <a class="cinema-scroll-cue" href="#capabilities">↓ 01 · Capabilities &amp; Engagement Tracks</a>
      <div class="cinema-hero-hud" data-photon-hud aria-live="polite">
        <span><strong>PHOTON SPHERE</strong> · r = 1.5 r_s</span>
        <span>CLICK ANYWHERE TO FIRE PHOTON</span>
      </div>
    </section>

    <section class="band" aria-label="Verified proof and institutional affiliations">
      <div class="wrap">
        {metrics_band()}
        <div class="proof-affil"><strong>Affiliations</strong><span>{e(affil_list)}</span></div>
      </div>
    </section>

    <section class="tracks-sec" id="capabilities" aria-labelledby="cap-h">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title" id="cap-h">Capabilities &amp; Engagement Tracks</h2>
          <a class="text-link" href="services.html#roi-calc">ROI Estimator &amp; Full Stack →</a>
        </div>
        <ol class="tracks-grid">
          <li class="track-col">
            <span class="track-num">Track 01 · 1–2 Weeks</span>
            <h3>Solver, Mesh &amp; Multiphysics Verification Audit</h3>
            <p class="track-best"><strong>Best for:</strong> Hardware and R&amp;D teams facing solver divergence, unvalidated turbulence setups, or coupled conjugate heat transfer bottlenecks.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Independent mesh-convergence proof, boundary-condition and turbulence-model audit (OpenFOAM, ANSYS Fluent/Mechanical, COMSOL), analytical benchmark verification, and an actionable engineering risk report prior to hardware fabrication.</p>
          </li>
          <li class="track-col">
            <span class="track-num">Track 02 · 3–6 Weeks</span>
            <h3>Physics-Constrained Surrogates &amp; Bayesian Digital Twins</h3>
            <p class="track-best"><strong>Best for:</strong> Engineering teams requiring real-time parametric sweeps or sensor-driven fault diagnostics where full 3D FVM/FEM simulation is computationally prohibitive.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Automated Design-of-Experiments (DoE) data pipelines, conservation-enforced PyTorch/JAX neural surrogates, out-of-distribution (OOD) epistemic trust gates, and containerized MCMC sensor-calibration packages ready for deployment.</p>
          </li>
          <li class="track-col">
            <span class="track-num">Track 03 · Milestone / Retainer</span>
            <h3>Scientific Machine Learning &amp; Frontier Physics Evals</h3>
            <p class="track-best"><strong>Best for:</strong> Frontier AI laboratories and deep-tech research groups developing scientific reasoning benchmarks or domain-specific physical models.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Graduate- and research-grade theoretical and computational physics problem suites (general relativity, fluid mechanics, statistical physics, quantum systems), automated symbolic/numerical verification harnesses, and adversarial failure analysis.</p>
          </li>
        </ol>
      </div>
    </section>

    <section class="sandbox-sec" id="cold-plate-twin" aria-labelledby="twin-h">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title" id="twin-h">Flagship Interactive Sandbox · Cold-Plate Digital Twin</h2>
          <a class="text-link" href="projects/thermal-digital-twin.html">Full Verification Dossier &amp; Source →</a>
        </div>
        <p class="lab-lede" style="margin-top:0;margin-bottom:1.5rem">Browser-executed 5-member PyTorch POD-conserved surrogate paired with Metropolis–Hastings fault inversion: 0.057% mean energy-balance residual (&lt; 0.65 °C max T<sub>j</sub> deviation vs. 1.8M-cell OpenFOAM FVM across 1.0–2.5 kW single-phase liquid cooling).</p>
        {figure_block("thermal_twin")}
      </div>
    </section>

    <section class="dual-index-sec" id="work-index" aria-labelledby="work-h">
      <div class="wrap">
        <h2 class="sr-only" id="work-h">Selected Work and Physics Research Modules</h2>
        <div class="dual-index-grid">
          <div>
            <div class="section-head"><h2 class="section-title">Engineering Case Studies</h2><a class="text-link" href="work.html">All Case Studies →</a></div>
            <ul class="ruled-index">{eng_rows}</ul>
          </div>
          <div>
            <div class="section-head"><h2 class="section-title">Physics Research Modules</h2><a class="text-link" href="lab.html">Interactive Lab →</a></div>
            <ul class="ruled-index">{res_rows}</ul>
          </div>
        </div>
      </div>
    </section>

    <section class="recog-sec" id="recognition" aria-labelledby="recog-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="recog-h">Recognition &amp; Fellowships</h2><a class="text-link" href="about.html">Full CV &amp; Institutional Record →</a></div>
        <ol class="recog-list">{recog_rows}</ol>
      </div>
    </section>

    {cta_band("Ready to scope a verified solver, conserved surrogate, or physics eval?", "Direct technical scoping from Florence (CET) with clear deliverables, mutual NDA readiness, and full client code ownership.")}"""
    extra = (
        '\n  <script defer src="assets/blackhole-gateway-v3.js?v=16"></script>'
        '\n  <script defer src="assets/v3/photon-hero.js?v=' + v("assets/v3/photon-hero.js") + '"></script>'
        '\n  <script defer src="assets/v3/twin.js?v=' + v("assets/v3/twin.js") + '"></script>'
        + ld_graph(website=True, service=True, articles=[x for x in pubs["articles"] if x.get("selected")] + [ALL_PUBS["kahler-wall"]])
    )
    page("index.html", body, title=f"{NAME} | {profile['title']}", description=profile["lede"], transparent=True, extra=extra)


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
                <span data-roi-arch-note>Enforces global enthalpy balance (0.057% mean residual) with sub-millisecond evaluation and 94.7% ID trust-gate certification.</span>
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
    groups = ""
    for kind in ["engineering", "data", "theory"]:
        ps = [p for p in PROJECTS if p.get("kind") == kind]
        ps.sort(key=lambda p: (0 if p.get("featured") else 1, p.get("featured") or 99))
        cards = "".join(work_card(p) for p in ps)
        groups += f"""
      <section class="section" id="{kind}" data-filter-section="{kind}" aria-labelledby="h-{kind}">
        <h2 class="section-title" id="h-{kind}">{FIELD_LABEL[kind]}</h2>
        <ul class="work-grid">{cards}</ul>
      </section>"""
    toc = "".join(f'<li><a href="#{k}">{FIELD_LABEL[k]}</a></li>' for k in ["engineering", "data", "theory"])
    chips = '<button type="button" class="chip" data-filter-kind="all" aria-pressed="true">All (' + str(len(PROJECTS)) + ')</button>' + "".join(
        f'<button type="button" class="chip" data-filter-kind="{k}" aria-pressed="false">{FIELD_LABEL[k]}</button>'
        for k in ["engineering", "data", "theory"]
    )
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Work</h1>
      <p class="lede">Case studies from engineering labs, observatories and theory groups. Each one sets out the problem, the method and what came out of it, in numbers where possible.</p>
      <ul class="toc">{toc}</ul>
      <div class="filter-bar" data-filter-work>
        <div class="chips" role="group" aria-label="Filter case studies by field">{chips}</div>
        <div class="chips" role="group" aria-label="Switch layout view">
          <button type="button" class="chip" data-view-toggle="list" aria-pressed="true">List view</button>
          <button type="button" class="chip" data-view-toggle="graph" aria-pressed="false">Knowledge constellation</button>
        </div>
        <input class="filter-input" type="search" data-filter-q placeholder="Filter by topic, tool, or institution…" aria-label="Search case studies">
        <p class="filter-count" data-filter-count aria-live="polite"></p>
      </div>
    </div></section>
    <div class="wrap">{constellation_block()}{groups}
    </div>
    {cta_band()}
"""
    page("work.html", body, title=f"Work: case studies | {NAME}", description="Case studies in simulation, engineering analysis, Bayesian inference and theoretical physics.", active="work",
         extra='\n  <script defer src="assets/v3/constellation.js?v=' + v("assets/v3/constellation.js") + '"></script>')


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
              <h3>{bun['trust_id_certified_pct']}% ID Pass · Out-of-Envelope Flagged</h3>
              <p>Epistemic Ensemble + Mahalanobis Trust Gate: any query exceeding regularized Mahalanobis distance <code>MD &gt; 3.94</code> or ensemble spread <code>σ_ens &gt; 1.38 °C</code> flags out-of-envelope extrapolation before inference and routes back to the ground-truth FVM solver.</p>
            </article>
          </div>

          <h2 class="subhead">Surrogate vs. Black-Box MLP Benchmark</h2>
          <p>Evaluated across 150 unseen in-distribution cases and 140 out-of-distribution (OOD) extrapolation regimes (extreme power up to 2.95 kW, starved flow &lt; 1.4 L/min, severe asymmetric skew and faults). All models use identical training budgets; the conserved ensemble takes {bun['surrogate_ms']:.3f} ms ({bun['speedup_vs_cht96']}× faster than the 96×96 C++ FVM solver and &gt; 10⁵× faster than 3D OpenFOAM).</p>
          <figure class="bench-fig">
            <img src="../assets/figures/thermal-twin-conservation.png?v={v('assets/figures/thermal-twin-conservation.png')}" width="2244" height="880" loading="lazy" alt="Comparison of Peak Tj,max RMSE and global first-law energy balance violation between POD-conserved ensemble and unconstrained black-box MLP across 150 ID and 140 OOD test cases">
            <figcaption>Measured test performance from <code>surrogate_bundle.json</code>: global enthalpy projection cuts ID energy leak by 57× (0.057% mean residual) and flags out-of-envelope extrapolation before inference.</figcaption>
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
          <h2 class="subhead" id="problem">01 · Physical Problem &amp; Overview</h2>
          <p class="big">{e(p['summary'])}</p>
          {f'<h2 class="subhead" id="approach">02 · Governing Equations &amp; Solver Approach</h2><ol class="steps">{steps}</ol>' if steps else ''}
          <div id="outputs">{outputs}</div>
          <nav class="project-nav" aria-label="Next case study"><span></span><a class="next" href="{nxt['slug']}.html"><span>Next case study</span><strong>{e(nxt['title'])}</strong></a></nav>
        </div>
        <aside class="margin">
          <ul class="case-toc" aria-label="Case study sections">
            <li><a href="#problem">01 · Physical Problem</a></li>
            {'<li><a href="#approach">02 · Equations &amp; Approach</a></li>' if steps else ''}
            {'<li><a href="#outputs">03 · Validation &amp; Outputs</a></li>' if outputs else ''}
          </ul>
          <dl class="facts">{facts}{tools}{repo_link}</dl>
        </aside>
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


def build_research():
    arts, pre, rev, talks = pubs["articles"], pubs["preprints"], pubs["in_review"], pubs["talks"]
    n1 = len(arts)
    rev_html = "".join(f'<li class="ref" data-solo="1"><div><span class="t">{e(p["title"])}</span><span class="a"><b>S. K. Singh</b></span><span class="v">' + (f'<span class="status">{e(p["status"])}</span>' if p.get("status") else f'<span>{e(p.get("year", ""))}</span>') + '</span></div></li>' for p in rev)
    talk_html = "".join(
        f'<li class="ref" data-solo="1"><div><span class="t">{e(t["title"])}</span><span class="v"><span>{e(t["kind"])}, {e(t["event"])}' + (f', {e(t["place"])}' if t.get("place") else "") + f' ({e(t["year"])})</span>' +
        (f'<span><a href="{e(t["url"])}">Record</a></span>' if t.get("url") else "") + "</span></div></li>" for t in talks)
    themes = [
        ("Inflation and the early universe", fig_inflation(),
         "Which inflationary models survive ACT DR6 and DESI DR2, how α-attractors arise in supergravity, and how primordial black holes and induced gravitational waves form in a bouncing universe.",
         [("inflation-act-desi", "Inflation under ACT and DESI"), ("pbh-sigw-bounce", "Black holes in a bounce")], ""),
        ("String compactification and quantum gravity", fig_fold(),
         "When a string vacuum can support inflation at all: moduli stabilisation and its limits in brane–antibrane inflation, deformed phase-space geometry, and higher-loop structure in supersymmetric gauge theory.",
         [("kahler-stability-wall", "The Kähler stability wall"), ("quantum-phase-space", "Deformed phase space")], ""),
        ("Late-time cosmology and data", fig_hubble(),
         "Whether cosmological parameters drift with redshift in supernova data, emergent cosmologies in dissipative f(T) gravity, and lensed fast radio bursts as distance probes.",
         [("running-hubble", "Redshift tomography with 3,714 supernovae"), ("emergent-ft-gravity", "Emergent f(T) cosmology"), ("frb-lensing", "FRB lensing")],
         "Schematic, not data."),
    ]
    theme_html = ""
    for title, svg, text, rel, note in themes:
        links = "".join(f'<li><a href="{project_href(s)}">{e(t)}</a></li>' for s, t in rel)
        cap = f"<figcaption>{e(note)}</figcaption>" if note else ""
        theme_html += f"""
          <article class="theme">
            <figure class="figure">{svg}{cap}</figure>
            <h3>{e(title)}</h3>
            <p>{e(text)}</p>
            <ul class="related">{links}</ul>
          </article>"""
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Research &amp; Publication Ledger</h1>
      <p class="lede">15+ peer-reviewed journal articles and arXiv preprints ({M["citations_display"]} citations across Google Scholar &amp; INSPIRE-HEP), alongside observational cosmology, supergravity inflation, and astrophysical machine learning.</p>
      <div class="actions"><a class="btn btn-primary" href="#ledger">Publication Ledger ↓</a><a class="btn" href="lab.html">Interactive Physics Lab</a><a class="btn" href="quantum-worlds.html">Quantum Worlds Monograph</a></div>
    </div></section>
    <div class="wrap">
      <section class="section" id="ledger" aria-labelledby="h-ledger">
        <div class="section-head"><h2 class="section-title" id="h-ledger">Structured Publication Ledger</h2><a class="text-link" href="publications.html">Standalone Ledger View →</a></div>
        <div class="filter-bar" data-filter-pubs>
          <div class="chips" role="group" aria-label="Filter by publication category">
            <button type="button" class="chip" data-pub-filter="all" aria-pressed="true">All</button>
            <button type="button" class="chip" data-pub-filter="articles" aria-pressed="false">Peer-Reviewed ({len(arts)})</button>
            <button type="button" class="chip" data-pub-filter="preprints" aria-pressed="false">arXiv Preprints ({len(pre)})</button>
            <button type="button" class="chip" data-pub-filter="in-review" aria-pressed="false">Submitted ({len(rev)})</button>
            <button type="button" class="chip" data-pub-filter="talks" aria-pressed="false">Invited &amp; Conference Talks ({len(talks)})</button>
            <button type="button" class="chip" data-pub-filter="solo" aria-pressed="false">Single-Author</button>
          </div>
          <div class="chips" role="group" aria-label="Filter by research domain or year">
            <button type="button" class="chip" data-pub-topic="inflation" aria-pressed="false">Supergravity &amp; Inflation</button>
            <button type="button" class="chip" data-pub-topic="cosmolog" aria-pressed="false">Cosmology &amp; Dark Energy</button>
            <button type="button" class="chip" data-pub-topic="2026" aria-pressed="false">2026</button>
            <button type="button" class="chip" data-pub-topic="2025" aria-pressed="false">2025</button>
            <button type="button" class="chip" data-toggle-plain aria-pressed="false">Plain-English Takeaways</button>
          </div>
          <input class="filter-input" type="search" data-filter-q placeholder="Filter by title, domain, year, venue, arXiv ID, or co-author…" aria-label="Search publications">
          <p class="filter-count" data-filter-count aria-live="polite"></p>
        </div>
        <div class="section" style="padding-top:2rem" id="articles" data-pub-section="articles">
          <h3 class="subhead">Peer-Reviewed Journal Articles</h3>
          <div class="narrow"><ol class="refs">{''.join(ref(p, show_tools=True) for p in arts)}</ol></div>
        </div>
        <div class="section" style="padding-top:2rem" id="preprints" data-pub-section="preprints">
          <h3 class="subhead">arXiv Preprints</h3>
          <div class="narrow"><ol class="refs" style="--start:{n1}">{''.join(ref(p, show_tools=True) for p in pre)}</ol></div>
        </div>
        <div class="section" style="padding-top:2rem" id="in-review" data-pub-section="in-review">
          <h3 class="subhead">Submitted &amp; In-Review Manuscripts</h3>
          <div class="narrow"><ol class="refs" style="--start:{n1 + len(pre)}">{rev_html}</ol></div>
        </div>
        <div class="section" style="padding-top:2rem" id="talks" data-pub-section="talks">
          <h3 class="subhead">Conference Talks &amp; Posters</h3>
          <div class="narrow"><ol class="refs">{talk_html}</ol></div>
        </div>
      </section>
      <section class="section" id="theory" aria-labelledby="h-themes">
        <h2 class="section-title" id="h-themes">Research Themes Overview</h2>
        <div class="themes">{theme_html}</div>
      </section>
    </div>"""
    page("research.html", body, title=f"Research & Publications | {NAME}", description="Peer-reviewed journal articles, arXiv preprints, conference talks, and research themes in cosmology, supergravity inflation, and scientific ML.", active="research",
         extra='\n  <script defer src="assets/v3/pub-tools.js?v='+v("assets/v3/pub-tools.js")+'"></script>' + ld_graph(articles=pubs["articles"] + pubs["preprints"]))


def build_publications():
    arts, pre, rev, talks = pubs["articles"], pubs["preprints"], pubs["in_review"], pubs["talks"]
    n1 = len(arts)
    rev_html = "".join(f'<li class="ref" data-solo="1"><div><span class="t">{e(p["title"])}</span><span class="a"><b>S. K. Singh</b></span><span class="v">' + (f'<span class="status">{e(p["status"])}</span>' if p.get("status") else f'<span>{e(p.get("year", ""))}</span>') + '</span></div></li>' for p in rev)
    talk_html = "".join(
        f'<li class="ref" data-solo="1"><div><span class="t">{e(t["title"])}</span><span class="v"><span>{e(t["kind"])}, {e(t["event"])}' + (f', {e(t["place"])}' if t.get("place") else "") + f' ({e(t["year"])})</span>' +
        (f'<span><a href="{e(t["url"])}">Record</a></span>' if t.get("url") else "") + "</span></div></li>" for t in talks)
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Publications</h1>
      <p class="lede">15+ peer-reviewed journal articles and arXiv preprints ({M["citations_display"]} citations across Google Scholar &amp; INSPIRE-HEP): {len(arts)} peer-reviewed articles, {len(pre)} preprints, {len(rev)} submitted manuscripts, and {len(talks)} conference talks.</p>
      <div class="filter-bar" data-filter-pubs>
        <div class="chips" role="group" aria-label="Filter publications">
          <button type="button" class="chip" data-pub-filter="all" aria-pressed="true">All</button>
          <button type="button" class="chip" data-pub-filter="articles" aria-pressed="false">Journal articles ({len(arts)})</button>
          <button type="button" class="chip" data-pub-filter="preprints" aria-pressed="false">Preprints ({len(pre)})</button>
          <button type="button" class="chip" data-pub-filter="in-review" aria-pressed="false">Submitted ({len(rev)})</button>
          <button type="button" class="chip" data-pub-filter="talks" aria-pressed="false">Conference talks ({len(talks)})</button>
          <button type="button" class="chip" data-pub-filter="solo" aria-pressed="false">Single-author</button>
        </div>
        <div class="chips" role="group" aria-label="Reading and graph options">
          <button type="button" class="chip" data-toggle-plain aria-pressed="false">Plain-English takeaways</button>
          <button type="button" class="chip" data-view-toggle="list" aria-pressed="true">List view</button>
          <button type="button" class="chip" data-view-toggle="graph" aria-pressed="false">Constellation</button>
        </div>
        <input class="filter-input" type="search" data-filter-q placeholder="Filter by title, venue, arXiv ID, or co-author…" aria-label="Search publications">
        <p class="filter-count" data-filter-count aria-live="polite"></p>
      </div>
    </div></section>
    <div class="wrap">
      {constellation_block()}
      <section class="section" id="articles" data-pub-section="articles" aria-labelledby="h-articles">
        <h2 class="section-title" id="h-articles">Journal articles</h2>
        <div class="narrow"><ol class="refs">{''.join(ref(p, show_tools=True) for p in arts)}</ol></div>
      </section>
      <section class="section" id="preprints" data-pub-section="preprints" aria-labelledby="h-preprints">
        <h2 class="section-title" id="h-preprints">Preprints</h2>
        <div class="narrow"><ol class="refs" style="--start:{n1}">{''.join(ref(p, show_tools=True) for p in pre)}</ol></div>
      </section>
      <section class="section" id="in-review" data-pub-section="in-review" aria-labelledby="h-review">
        <h2 class="section-title" id="h-review">Recent and submitted work</h2>
        <div class="narrow"><ol class="refs" style="--start:{n1 + len(pre)}">{rev_html}</ol></div>
      </section>
      <section class="section" id="talks" data-pub-section="talks" aria-labelledby="h-talks">
        <h2 class="section-title" id="h-talks">Talks and posters</h2>
        <div class="narrow"><ol class="refs">{talk_html}</ol></div>
      </section>
    </div>"""
    page("publications.html", body, title=f"Publications | {NAME}", description="15+ peer-reviewed journal articles and arXiv preprints by Swapnil Kumar Singh in cosmology, gravitation, and high-energy theory.", active="research",
         extra='\n  <script defer src="assets/v3/pub-tools.js?v=' + v("assets/v3/pub-tools.js") + '"></script>\n  <script defer src="assets/v3/constellation.js?v=' + v("assets/v3/constellation.js") + '"></script>' + ld_graph(articles=pubs["articles"] + pubs["preprints"]))


def build_about():
    bio = "".join(f"<p>{e(p)}</p>" for p in profile["bio"])
    now_items = profile["currently"] + [
        {"label": "Phone / Direct", "text": "+39 379 366 2325", "href": "tel:+393793662325"},
        {"label": "Email", "text": EMAIL, "href": f"mailto:{EMAIL}"},
    ]
    now = ""
    for c in now_items:
        t = f'<a href="{e(c["href"])}">{e(c["text"])}</a>' if c.get("href") else e(c["text"])
        now += f"<div><dt>{e(c['label'])}</dt> <dd>{t}</dd></div>"

    research_roles = "".join(
        f'<li><a href="{project_href(a["project"])}"><strong>{e(a["org"])}</strong><span>{e(a["role"])} · {e(a["place"])}, {e(a["dates"])}</span></a></li>'
        for a in profile["appointments"]
    )
    eng_roles = "".join(
        f'<li><a href="{project_href(a["project"])}"><strong>{e(a["org"])}</strong><span>{e(a["role"])} · {e(a["place"])}, {e(a["dates"])}</span></a></li>'
        for a in profile["engineering"]
    )
    honours = "".join(f'<li><strong>{e(h["title"])}</strong><span>{e(h["org"])}, {e(h["year"])}</span></li>' for h in profile["honours"])
    funding_eur_map = {"₹2,000,000": "~€22,000", "₹210,000": "~€2,300", "₹150,000": "~€1,700"}
    funding = "".join(f'<li><strong>{funding_eur_map.get(f["amount"], "")} ({e(f["amount"])})</strong><span>{e(f["source"])}. {e(f["for"])}.</span></li>' for f in profile["funding"])
    stack = "".join(f"<div><dt>{e(s['area'])}</dt> <dd>{e(s['items'])}</dd></div>" for s in profile["toolkit"] + [x for x in profile["stack"] if x["area"] in ("Physics codes", "Data")])
    edu = "".join(f'<li><strong>{e(x["degree"])}</strong><span>{e(x["place"])}, {e(x["dates"])} · {e(x["detail"])}</span></li>' for x in profile["education"])
    training = "".join(f'<li>{e(t)}</li>' for t in profile["training"])
    activities = "".join(f'<li><strong>{e(a["title"])}</strong><span>{e(a["text"])}</span></li>' for a in profile["activities"])

    certified_skills = [
        "Applied Aerodynamics", "CLI-Based Aerodynamics Tools", "Scientific Coding",
        "General Relativity & Gravitational Theory", "Cosmology & Inflationary Theory",
        "Holography & String/QFT Foundations", "Holographic Codes", "Technical Scientific Writing & LaTeX",
    ]
    cert_note = " · ".join(certified_skills)

    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>About &amp; Executive CV</h1>
      <p class="lede">Computational Physicist &amp; Multiphysics Engineer in Florence — explaining how continuum mechanical engineering (thermal/fluid transport) and theoretical physics (cosmology, field theory) reinforce each other in verifiable scientific computing.</p>
      <div class="actions">
        <button class="btn btn-primary" type="button" onclick="window.print()">Download Executive CV (PDF)</button>
        <a class="btn" href="contact.html#inquire">Start a Project</a>
        <a class="btn" href="private.html">Encrypted PI &amp; Client Dossier</a>
      </div>
    </div></section>

    <section class="band" aria-label="Verified record in numbers"><div class="wrap">{metrics_band()}</div></section>

    <div class="wrap">
      <section class="section" aria-label="Narrative profile">
        <div class="about-grid">
          <figure class="portrait"><img src="assets/portrait-about.webp" width="1122" height="1402" alt="Portrait of {e(NAME)}"></figure>
          <div class="text">{bio}
            <p>Rather than treating industrial simulation and theoretical physics as separate careers, I bring formal derivation rigor straight into production numerical software: coupled C++17 and OpenFOAM solvers verified to &lt; 10⁻⁸ discrete residuals, 0.05 ms POD-conserved surrogates that hold physical balance across operating envelopes, and multi-chain MCMC pipelines with calibrated 95% credible intervals.</p>
            <div class="actions">
              <a class="btn btn-primary" href="work.html">Case Studies</a>
              <a class="btn" href="research.html">Publication Ledger</a>
              <a class="btn" href="contact.html#inquire">Start a Project</a>
            </div>
          </div>
          <dl class="now">{now}</dl>
        </div>
      </section>

      <section class="section" aria-labelledby="h-honours">
        <h2 class="section-title" id="h-honours">Honours, Fellowships &amp; Design Patent</h2>
        <ul class="honours">{honours}</ul>
      </section>

      <section class="section" aria-labelledby="h-where">
        <h2 class="section-title" id="h-where">Chronological Institutional Timeline</h2>
        <p class="about-sub">International Research Appointments</p>
        <ul class="where">{research_roles}</ul>
        <p class="about-sub">Applied Engineering, CFD &amp; Hardware Development</p>
        <ul class="where">{eng_roles}</ul>
      </section>

      <section class="section" aria-labelledby="h-funding">
        <h2 class="section-title" id="h-funding">Competitive Research Fellowships &amp; Grants</h2>
        <p class="funding-total"><strong>~€26,000</strong> (₹{sum(int(''.join(c for c in f["amount"] if c.isdigit())) for f in profile["funding"]):,} across {len(profile["funding"])} competitive grants)</p>
        <ul class="honours funding">{funding}</ul>
      </section>

      <section class="section" aria-labelledby="h-edge">
        <h2 class="section-title" id="h-edge">The Dual-Discipline Advantage</h2>
        <ul class="three-col">
          <li><h3>Exact Conservation Laws</h3><p>Theoretical field-theory precision prevents silent unphysical drift common in unconstrained black-box neural networks — achieving 0.057% mean energy-balance residual across 1.0–2.5 kW liquid cooling.</p></li>
          <li><h3>Production Engineering CFD &amp; FEA</h3><p>Hands-on mastery of OpenFOAM, ANSYS, COMSOL, wind-tunnel aeroacoustics validation, and Dassault Systèmes fatigue optimisation grounded in real hardware constraints.</p></li>
          <li><h3>Auditable Statistical Rigor</h3><p>Every inference study ships with cross-chain convergence diagnostics (R-hat &le; 1.002), arbitrary-precision analytical spot checks, or blind injection-recovery calibration.</p></li>
        </ul>
      </section>

      <section class="section" aria-labelledby="h-stack">
        <h2 class="section-title" id="h-stack">Technical Stack &amp; Datasets</h2>
        <dl class="skills">{stack}</dl>
      </section>

      <section class="section" aria-labelledby="h-edu">
        <h2 class="section-title" id="h-edu">Education &amp; Specialized Schools</h2>
        <ul class="honours">{edu}</ul>
        <p class="about-sub">Specialized Schools &amp; Research Networks</p>
        <ul class="training-grid">{training}</ul>
        <p class="about-sub">Scientific Community &amp; Citizen Science</p>
        <ul class="honours">{activities}</ul>
      </section>

      <section class="section" id="certifications" aria-labelledby="h-cert">
        <h2 class="section-title" id="h-cert">Verified Technical Assessments (Skills Note)</h2>
        <div class="skills-note-box">
          <p><strong>Independent platform evaluations (December 2026):</strong> Passed live technical and coding assessments via the micro1 Talent Portal across 8 domains — {e(cert_note)}.</p>
        </div>
      </section>
    </div>
    {cta_band("Working on complex thermal hardware, CFD verification, or frontier physics AI?", "Reach out from Florence (CET) with your simulation challenge, noisy dataset, or collaboration brief.")}"""
    page("about.html", body, title=f"About & CV | {NAME}", description=f"{NAME}, Computational Physicist & Multiphysics Engineer in Florence: NTHU TEEP Fellow, BMSCE Highest Research Distinction, FRSA, and D.S. Kothari Fellow.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Start a Project</h1>
      <p class="lede">Structured technical intake for solver verification audits, physics-constrained neural surrogates, Bayesian diagnostics, and research collaborations.</p>
    </div></section>
    <div class="wrap">
      <div class="contact-grid section">
        <div class="contact-card">
          <h2>Direct Channels</h2>
          <a class="email-big" href="mailto:{EMAIL}?subject=Project%20enquiry">{EMAIL}</a>
          <div class="actions"><button class="btn btn-primary" type="button" data-copy="{EMAIL}">Copy email</button><button class="btn" type="button" data-prefill-call>Request 15-min scoping call</button><a class="btn" href="mailto:{EMAIL}?subject=Enquiry">Email app</a></div>
          <dl class="facts">
            <div><dt>Location &amp; Overlap</dt> <dd>Florence, Italy (CET / UTC+1) · EU &amp; US East Coast overlap</dd></div>
            <div><dt>Response Time</dt> <dd>Within one working day</dd></div>
            <div><dt>Confidentiality</dt> <dd>Mutual NDA signed prior to reviewing CAD, meshes, or telemetry</dd></div>
            <div><dt>IP Ownership</dt> <dd>100% client ownership of custom solvers, surrogates, and verification harnesses</dd></div>
          </dl>
          <h3>Engagement FAQ</h3>
          <ul class="faq-list">
            <li><strong>Typical sprint durations</strong><p>Track 01 Verification Audits run 1–2 weeks; Track 02 Conserved Surrogates &amp; Digital Twins run 3–6 weeks; Track 03 SciML Evals are scoped by milestone or retainer.</p></li>
            <li><strong>Deliverable format</strong><p>Reproducible source code (C++/Python/OpenFOAM/PyTorch), mesh-convergence &amp; OOD validation reports, and containerized execution scripts.</p></li>
          </ul>
          <h3>Profiles</h3>
          <ul class="links">{links}</ul>
        </div>
        <div>
          <form class="brief" id="inquire" data-brief data-to="{EMAIL}" data-endpoint="" aria-labelledby="brief-h" novalidate>
            <h2 class="subhead" id="brief-h">Technical Project Intake</h2>
            <p class="brief-note">Validates your scoping parameters client-side, generates an immediate structured confirmation summary, and routes cleanly via Gmail, Outlook, email app, or clipboard copy.</p>
            <div class="brief-grid">
              <label>Name &amp; Organisation<input name="name" type="text" autocomplete="organization" required placeholder="e.g., Dr. Elena Rossi · Thermal R&amp;D"></label>
              <label>Work Email<input name="email" type="email" autocomplete="email" required placeholder="name@company.com"></label>
              <label>Engagement Track<select name="type" required>
                <option value="">Select track</option>
                <option>Track 01 · Solver, Mesh &amp; Multiphysics Verification Audit (1–2 wks)</option>
                <option>Track 02 · Physics-Constrained Surrogate &amp; Digital Twin (3–6 wks)</option>
                <option>Track 03 · Scientific ML &amp; Frontier Physics Evals (Milestone/Retainer)</option>
                <option>Bayesian Inference / Uncertainty Quantification</option>
                <option>Academic Research Collaboration</option>
              </select></label>
              <label>Current Solver / Stack<input name="stack" type="text" placeholder="OpenFOAM, ANSYS, COMSOL, PyTorch/JAX, C++"></label>
              <label>Budget / Scope Tier<select name="budget">
                <option value="">Select tier</option>
                <option>Audit Sprint (€3k – €8k)</option>
                <option>Surrogate / Twin Build (€10k – €25k)</option>
                <option>Multi-Month Retainer (€25k+)</option>
                <option>Academic Grant / Joint Paper</option>
                <option>To scope on call</option>
              </select></label>
              <label>Target Timeline<select name="timeline">
                <option value="">Select timeline</option>
                <option>Immediate (within 2 weeks)</option>
                <option>1–2 months (Q1/Q2)</option>
                <option>Quarter+ / Ongoing</option>
                <option>Flexible</option>
              </select></label>
              <label>Mutual NDA Required?<select name="nda">
                <option value="">Select</option>
                <option>Yes — before sharing technical files</option>
                <option>No — public / pre-NDA discussion</option>
                <option>To confirm</option>
              </select></label>
              <label class="wide">Technical Problem, Deliverables &amp; Constraints<textarea name="summary" rows="6" required placeholder="Describe the physical regime, current bottleneck or solver setup, available CAD/data, and the engineering decision that depends on the result."></textarea></label>
            </div>
            <div class="actions">
              <button class="btn btn-primary" type="submit" data-via="gmail">Open in Gmail</button>
              <button class="btn" type="submit" data-via="outlook">Open in Outlook</button>
              <button class="btn" type="submit" data-via="mail">Email App</button>
              <button class="btn" type="submit" data-via="copy">Copy Structured Brief</button>
            </div>
            <div class="brief-confirm" data-brief-confirm hidden aria-live="polite"></div>
            <p class="brief-status" data-brief-status aria-live="polite"></p>
          </form>
        </div>
      </div>
    </div>"""
    contact_ld = '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ContactPage", "name": f"Start a Project | {NAME}", "url": SITE + "contact.html", "mainEntity": {"@id": SITE + "#person"}}, ensure_ascii=False) + "</script>"
    page("contact.html", body, title=f"Start a Project | {NAME}", description="Technical intake desk for solver verification audits, physics-constrained neural surrogates, Bayesian UQ, and research collaborations.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>' + ld_graph() + contact_ld)

def build_lab():
    def slider(name, label, aria_lbl, lo, hi, step, val):
        return f'<label class="fig-slider">{label} <output data-val="{name}"></output><input type="range" aria-label="{e(aria_lbl)}" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
    p_rec = BY_SLUG["recollapse"]
    p_lrd = BY_SLUG["little-red-dots"]
    p_wdm = BY_SLUG["wave-dark-matter"]
    p_kah = BY_SLUG["kahler-stability-wall"]
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Interactive Physics &amp; Cosmology Lab</h1>
      <p class="lede">Focused laboratory workspace housing the four physics and cosmology simulators migrated off the homepage, plus explicit numerical convergence and browser MCMC verification tools.</p>
      <div class="actions">
        <a class="btn btn-primary" href="index.html#cold-plate-twin">Cold-Plate Digital Twin</a>
        <a class="btn" href="quantum-lab.html">Multiphysics Suite (Cryo / Fusion / HBM)</a>
        <a class="btn" href="quantum-worlds.html">Quantum Worlds Monograph</a>
      </div>
    </div></section>
    <div class="wrap">
      <div class="lab-ws" data-lab-workspace>
        <div class="lab-ws-nav" role="tablist" aria-label="Select interactive simulator">
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="true" data-lab-pick="recollapse"><strong>01 · Dark Energy Recollapse</strong><span>No-Scale Supergravity · 3,714 SNe</span></button>
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="false" data-lab-pick="lrd"><strong>02 · JWST Little Red Dots</strong><span>455 LRDs · 0.984 AUC</span></button>
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="false" data-lab-pick="wavedm"><strong>03 · Wave Dark Matter</strong><span>Ultralight m₂₂ Forecast</span></button>
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="false" data-lab-pick="kahler"><strong>04 · Kähler Stability Wall</strong><span>arXiv:2611.08491 · 3D Atlas</span></button>
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="false" data-lab-pick="heat"><strong>05 · Heat Convergence</strong><span>FTCS Stability &amp; Order</span></button>
          <button type="button" class="lab-ws-btn" role="tab" aria-selected="false" data-lab-pick="bayes"><strong>06 · Browser MCMC</strong><span>20,000-Step Metropolis</span></button>
        </div>
        <div class="lab-ws-stage">
          <section class="lab-demo" id="recollapse" data-lab-panel="recollapse" aria-labelledby="h-rec">
            <div class="section-head"><h2 class="section-title" id="h-rec">No-Scale Supergravity Dark Energy Solver</h2><a class="text-link" href="{project_href('recollapse')}">Full Case Study →</a></div>
            <p class="lab-lede">{e(p_rec["question"])}</p>
            {results_list(p_rec, "results results-compact")}
            {figure_block("recollapse")}
          </section>

          <section class="lab-demo" id="lrd" data-lab-panel="lrd" hidden aria-labelledby="h-lrd">
            <div class="section-head"><h2 class="section-title" id="h-lrd">JWST Little Red Dots Classifier</h2><a class="text-link" href="{project_href('little-red-dots')}">Full Case Study →</a></div>
            <p class="lab-lede">{e(p_lrd["question"])}</p>
            {results_list(p_lrd, "results results-compact")}
            {figure_block("lrd")}
          </section>

          <section class="lab-demo" id="wavedm" data-lab-panel="wavedm" hidden aria-labelledby="h-wdm">
            <div class="section-head"><h2 class="section-title" id="h-wdm">Ultralight Wave Dark Matter Forecast</h2><a class="text-link" href="{project_href('wave-dark-matter')}">Full Case Study →</a></div>
            <p class="lab-lede">{e(p_wdm["question"])}</p>
            {results_list(p_wdm, "results results-compact")}
            {figure_block("wavedm")}
          </section>

          <section class="lab-demo" id="kahler" data-lab-panel="kahler" hidden aria-labelledby="h-kahler">
            <div class="section-head"><h2 class="section-title" id="h-kahler">The Kähler Stability Wall Explorer</h2><a class="text-link" href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491 →</a></div>
            <p class="lab-lede">Vary the anti-D3 uplift and watch the volume minimum and barrier merge at the saddle-node point U_σ = U_σσ = 0. The interactive 3D atlas lazy-loads on selection.</p>
            {figure_block("fold")}
            <div class="lab-frame" style="margin-top:1.75rem">
              <iframe title="The Kähler stability wall: interactive 3D model" data-lazy-src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
              <div class="lab-frame-bar"><span>Reduced 3D string-compactification potential &amp; 6,400 flux scan.</span><a href="research/kahler-stability-wall/">Open in full tab →</a></div>
            </div>
          </section>

          <section class="lab-demo" id="heat" data-lab="heat" data-lab-panel="heat" hidden aria-labelledby="h-heat">
            <div class="section-head"><h2 class="section-title" id="h-heat">Heat Conduction &amp; Order of Convergence</h2></div>
            <p class="lab-lede">The heat equation u<sub>t</sub> = u<sub>xx</sub> solved with explicit finite differences and checked against e<sup>−π²t</sup> sin πx. Refine N to observe second-order convergence; push Fourier number r past 0.5 to trigger CFL instability.</p>
            <div class="fig-panel">
              <div class="fig-plot">
                <svg data-plot="profile" viewBox="0 0 600 340" role="img" aria-label="Numerical and exact temperature profiles at t = 0.1"></svg>
                <svg data-plot="conv" viewBox="0 0 600 240" role="img" aria-label="Maximum error against grid spacing on logarithmic axes" class="lab-second"></svg>
              </div>
              <div class="fig-read">
                {slider("n", "Grid intervals N", "Number of spatial grid intervals N", 6, 80, 1, 20)}
                {slider("r", "Fourier number r = Δt / Δx²", "Fourier stability number r", 0.1, 0.6, 0.01, 0.4)}
                <dl>
                  <div><dt>Maximum error at t = 0.1</dt> <dd data-out="err">—</dd></div>
                  <div><dt>Observed order of convergence</dt> <dd data-out="order">—</dd></div>
                  <div><dt>Time steps</dt> <dd data-out="steps">—</dd></div>
                </dl>
                <p class="fig-tip" data-out="state" aria-live="polite"></p>
              </div>
              <p class="fig-cap"><b>Computed live in your browser.</b> Forward-time, centred-space scheme illustrating manufactured/exact solution verification prior to production CFD deployment.</p>
            </div>
          </section>

          <section class="lab-demo" id="bayes" data-lab="bayes" data-lab-panel="bayes" hidden aria-labelledby="h-bayes">
            <div class="section-head"><h2 class="section-title" id="h-bayes">Bayesian Inference with Browser MCMC</h2></div>
            <p class="lab-lede">A 20,000-step Metropolis–Hastings sampler checked directly against its exact analytic posterior.</p>
            <div class="fig-panel">
              <div class="fig-plot">
                <svg data-plot="fit" viewBox="0 0 600 340" role="img" aria-label="Data, true line and lines drawn from the posterior"></svg>
                <svg data-plot="post" viewBox="0 0 600 210" role="img" aria-label="Posterior of the slope: MCMC histogram and analytic curve" class="lab-second"></svg>
              </div>
              <div class="fig-read">
                {slider("npts", "Data points", "Number of synthetic data points", 5, 100, 1, 20)}
                {slider("sigma", "Noise σ", "Measurement noise standard deviation sigma", 0.2, 4, 0.1, 1.5)}
                <div class="actions"><button class="btn" type="button" data-redraw>Draw new data</button></div>
                <dl>
                  <div><dt>Slope from MCMC</dt> <dd data-out="mcmc">—</dd></div>
                  <div><dt>Slope, analytic posterior</dt> <dd data-out="exact">—</dd></div>
                  <div><dt>Distance from true slope 1.2</dt> <dd data-out="pull">—</dd></div>
                  <div><dt>Acceptance rate</dt> <dd data-out="acc">—</dd></div>
                </dl>
              </div>
              <p class="fig-cap"><b>Computed live on synthetic data.</b> Same analytical-posterior and injection-recovery validation discipline applied to supernova cosmology and JWST surveys.</p>
            </div>
          </section>
        </div>
      </div>
    </div>"""
    page("lab.html", body, title=f"Interactive Lab | {NAME}",
         description="Interactive physics and cosmology laboratory workspace: Dark Energy Recollapse Solver, JWST Little Red Dots Classifier, Wave Dark Matter Forecast, Kähler Stability Wall Explorer, Heat Convergence, and Browser MCMC.",
         active="lab", og_image="research/kahler-stability-wall/og-cover.png",
         extra=(
             '\n  <script defer src="assets/v3/lab-workspace.js?v=' + v("assets/v3/lab-workspace.js") + '"></script>'
             '\n  <script defer src="assets/v3/figures.js?v=' + v("assets/v3/figures.js") + '"></script>'
             '\n  <script defer src="assets/v3/fold.js?v=' + v("assets/v3/fold.js") + '"></script>'
             '\n  <script defer src="assets/v3/lab.js?v=' + v("assets/v3/lab.js") + '"></script>'
         ))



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
      <div class="actions"><a class="btn btn-primary" href="/">Home</a><a class="btn" href="/research.html">Research</a><a class="btn" href="/publications.html">Publications</a><a class="btn" href="/work.html">Work</a><a class="btn" href="/contact.html">Contact</a></div>
    </div>"""
    # 404 is served at arbitrary depths, so it uses root-absolute asset paths.
    out = head(title=f"Page not found | {NAME}", description="This page does not exist.", path="404.html", prefix="/", noindex=True)
    out += header(None, "/") + '\n  <main id="main">' + body + "\n  </main>" + footer("/")
    (ROOT / "404.html").write_text(out, "utf8")


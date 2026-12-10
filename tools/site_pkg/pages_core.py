from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar
from .pages_essays import ESSAYS, ood_torture_block

def build_home():
    top_honours = profile["honours"][:4]
    recog_rows = "".join(
        f'<li><div><strong>{e(h["title"])}</strong><span>{e(h["org"])} ({e(h["year"])})</span></div></li>'
        for h in top_honours
    )
    affil_list = " · ".join(["NAOJ", "Sapienza", "ENEA", "NTHU", "University of Warsaw", "Dassault Systèmes", "University of Florence"])

    body = f"""
    <section class="cinema-hero" aria-labelledby="hero-h">
      <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
      <canvas class="photon-layer" data-photon-canvas aria-hidden="true"></canvas>
      <div class="wrap">
        <div class="cinema-hero-copy">
          <p class="cinema-eyebrow">University of Florence · Computational Physics &amp; Multiphysics Engineering</p>
          <h1 class="hero-name" id="hero-h">{e(NAME)}</h1>
          <p class="hero-role-sub">Computational Physicist &amp; Multiphysics Engineer</p>
          <p class="lede">Research across early-universe cosmology, string compactifications, and observational inference — paired with verified C++/OpenFOAM multiphysics solvers and physics-constrained neural surrogates.</p>
          <div class="actions">
            <a class="btn btn-primary" href="research.html">All Research &amp; Papers</a>
            <a class="btn" href="lab.html">Periastra Labs</a>
          </div>
          <p class="cinema-hero-status"><strong>Florence, Italy (CET)</strong> · Research Collaborations, Doctoral/Postdoctoral Exchange &amp; Technical Advisory</p>
        </div>
      </div>
      <a class="cinema-scroll-cue" href="#pillars">↓ Research Pillars &amp; Live Verification</a>
      <div class="cinema-hero-hud" data-photon-hud aria-live="polite">
        <span><strong>PHOTON SPHERE</strong> · r = 1.5 r_s</span>
        <span>CLICK ANYWHERE TO FIRE PHOTON</span>
      </div>
    </section>

    <section class="band" aria-label="Verified research record and institutional affiliations">
      <div class="wrap">
        {metrics_band()}
        <div class="proof-affil"><strong>Institutional Record</strong><span>{e(affil_list)}</span></div>
      </div>
    </section>

    <section class="pillars-sec" id="pillars" aria-labelledby="pillars-h">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title" id="pillars-h">Two Disciplines, One Mathematical Standard</h2>
          <a class="text-link" href="research.html">Complete Research Archive &amp; Papers →</a>
        </div>
        <ul class="pillars-grid">
          <li class="pillar-col">
            <span class="pillar-num">Fundamental Physics &amp; Cosmology</span>
            <h2>Early-Universe Theory, String Compactifications &amp; Inference</h2>
            <p>Analytical derivations and covariance-aware Bayesian inference confronting supergravity inflation, moduli stability boundaries, and dark-energy decay against precision cosmological surveys.</p>
            <ul class="pillar-points">
              <li><strong>The Kähler Stability Wall (arXiv:2611.08491):</strong> Exact saddle-node fold governing anti-D3 brane uplift and 6,400 flux filters.</li>
              <li><strong>ACT DR6, DESI DR2 &amp; Supernovae:</strong> Inflationary attractors, emergent <em>f(T)</em> gravity, and redshift tomography across 3,714 SNe.</li>
              <li><strong>JWST Observational ML:</strong> Out-of-field validated LightGBM selection of 455 Little Red Dots (0.984 AUC) and ultralight dark matter bounds.</li>
            </ul>
            <div style="margin-top:.35rem"><a class="text-link" href="research.html#theory">Browse theory &amp; observational work →</a></div>
          </li>
          <li class="pillar-col">
            <span class="pillar-num">Continuum Multiphysics &amp; Conserved SciML</span>
            <h2>Verified CFD/Thermal Solvers &amp; Physics-Constrained Surrogates</h2>
            <p>Coupled C++17 and OpenFOAM finite-volume models verified to &lt; 10⁻⁸ discrete residuals, paired with millisecond neural operators that enforce exact global conservation laws and flag out-of-envelope extrapolation.</p>
            <ul class="pillar-points">
              <li><strong>Cold-Plate Digital Twin:</strong> 0.057% mean energy-balance residual (&lt; 0.65 °C max T<sub>j</sub> deviation vs. 1.8M-cell OpenFOAM FVM) + MCMC fault inversion.</li>
              <li><strong>Open-Source Multiphysics Benchmarks:</strong> Cryo-TPMS CFD × PC-UFNO (18–100 K), HELIX-FCI Fusion MHD × GaugeCurl-FNO, and DiffCool-3D stacked HBM.</li>
              <li><strong>Experimental &amp; Industrial Validation:</strong> Wind-tunnel bio-inspired airfoil aeroacoustics (−6 dB) and Dassault Systèmes orthotics (−5.5% mass, &gt; 10⁶ cycles).</li>
            </ul>
            <div style="margin-top:.35rem"><a class="text-link" href="lab.html">Enter Periastra Labs →</a></div>
          </li>
        </ul>
      </div>
    </section>

    <section class="sandbox-sec" id="cold-plate-twin" aria-labelledby="twin-h">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title" id="twin-h">Live Verification Instrument · Cold-Plate Digital Twin</h2>
          <a class="text-link" href="lab.html">Explore all models in Periastra Labs →</a>
        </div>
        <p class="lab-lede" style="margin-top:0;margin-bottom:1.5rem">Browser-executed 5-member PyTorch POD-conserved surrogate paired with Metropolis–Hastings fault inversion: 0.057% mean energy-balance residual (&lt; 0.65 °C max T<sub>j</sub> deviation vs. 1.8M-cell OpenFOAM FVM across 1.0–2.5 kW single-phase liquid cooling).</p>
        {figure_block("thermal_twin")}
      </div>
    </section>

    <section class="recog-sec" id="recognition" aria-labelledby="recog-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="recog-h">Academic Distinctions &amp; Fellowships</h2><a class="text-link" href="about.html">About &amp; Institutional Record →</a></div>
        <ul class="recog-list unnumbered">{recog_rows}</ul>
      </div>
    </section>

    {cta_band("Research Collaborations & Technical Engineering Advisory", "Open to joint cosmology and multiphysics research, doctoral/postdoctoral exchange, and focused solver-verification or surrogate sprints from Florence (CET).")}"""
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
      <p class="crumb"><a href="../research.html">All Research</a> / <a href="../research.html#{'engineering' if kind == 'engineering' else ('astro' if kind == 'data' else 'theory')}">{e(FIELD_LABEL.get(kind, ''))}</a></p>
      <h1>{e(p['title'])}</h1>
      <p class="lede"><em>{e(p['question'])}</em></p>
      {results_list(p, "results results-head")}
    </div></section>
    {f'<div class="wrap case-figure">{figure_block(p["figure"], "../")}</div>' if p.get("figure") else ""}
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2 class="subhead" id="problem">Physical Problem &amp; Overview</h2>
          <p class="big">{e(p['summary'])}</p>
          {f'<h2 class="subhead" id="approach">Governing Equations &amp; Solver Approach</h2><ol class="steps">{steps}</ol>' if steps else ''}
          <div id="outputs">{outputs}</div>
          <nav class="project-nav" aria-label="Next case study"><span></span><a class="next" href="{nxt['slug']}.html"><span>Next case study</span><strong>{e(nxt['title'])}</strong></a></nav>
        </div>
        <aside class="margin">
          <ul class="case-toc" aria-label="Case study sections">
            <li><a href="#problem">Physical Problem</a></li>
            {'<li><a href="#approach">Equations &amp; Approach</a></li>' if steps else ''}
            {'<li><a href="#outputs">Validation &amp; Outputs</a></li>' if outputs else ''}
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

    TIER_MAP = {
        "inflation-act-desi": ("peer", "PEER-REVIEWED"),
        "pbh-sigw-bounce": ("peer", "PEER-REVIEWED"),
        "quantum-phase-space": ("peer", "PEER-REVIEWED"),
        "emergent-ft-gravity": ("peer", "PEER-REVIEWED"),
        "satellite-servicing": ("peer", "PEER-REVIEWED"),
        "kahler-stability-wall": ("preprint", "ARXIV PREPRINT"),
        "recollapse": ("preprint", "PREPRINT / MCMC"),
        "spacetime-foundations": ("preprint", "THEORY NOTE"),
        "running-hubble": ("data", "OBSERVATIONAL / DATA"),
        "little-red-dots": ("data", "OBSERVATIONAL / ML"),
        "wave-dark-matter": ("data", "OBSERVATIONAL / DATA"),
        "frb-lensing": ("data", "OBSERVATIONAL / DATA"),
        "superluminous-supernovae": ("data", "OBSERVATIONAL / DATA"),
        "qatar-1b": ("data", "OBSERVATIONAL / DATA"),
        "solar-radio-plasma": ("data", "OBSERVATIONAL / DATA"),
        "asteroid-search": ("data", "OBSERVATIONAL / DATA"),
        "bio-inspired-aeroacoustics": ("exp", "EXPERIMENTAL / LAB"),
        "orthotic-systems": ("exp", "INDUSTRY / LAB"),
        "battery-thermal-management": ("exp", "EXPERIMENTAL / LAB"),
        "ammonia-hydrogen-combustion": ("exp", "ENGINEERING / CFD"),
        "deep-space-power": ("exp", "ENGINEERING / SYS"),
        "thermal-digital-twin": ("solver", "COMPUTATIONAL SOLVER"),
        "quantum-cfd-ml": ("solver", "COMPUTATIONAL SOLVER"),
        "fusion-mhd-ml": ("solver", "COMPUTATIONAL SOLVER"),
        "gpu-datacenter-physics": ("solver", "COMPUTATIONAL SOLVER"),
    }

    LAB_LINK_MAP = {
        "thermal-digital-twin": ("lab.html#continuum", "Launch Live Twin"),
        "quantum-cfd-ml": ("quantum-cfd-ml.html", "Open Solver Monograph"),
        "fusion-mhd-ml": ("fusion-mhd-ml.html", "Open Solver Monograph"),
        "gpu-datacenter-physics": ("gpu-datacenter-physics.html", "Open Solver Monograph"),
        "kahler-stability-wall": ("lab.html#kahler", "Open 3D Wall Explorer"),
        "recollapse": ("lab.html#recollapse", "Open Recollapse Solver"),
        "little-red-dots": ("lab.html#lrd", "Open LRD Explorer"),
        "wave-dark-matter": ("lab.html#wavedm", "Open Wave DM Forecast"),
    }

    def render_study_row(p):
        slug = p["slug"]
        t_key, t_lbl = TIER_MAP.get(slug, ("data", "RESEARCH STUDY"))
        top = p["results"][0] if p.get("results") else None
        metric_html = f'<div class="archive-metric"><strong>{e(top[0])}</strong> <span>{e(top[1])}</span></div>' if top else '<div class="archive-metric"><span>—</span></div>'
        period = p.get("period") or "2025–2026"
        inst = " · ".join(x for x in [p.get("institution"), p.get("tools")] if x)
        links = [f'<a href="{project_href(slug)}">Full Dossier →</a>']
        if slug in LAB_LINK_MAP:
            lhref, llbl = LAB_LINK_MAP[slug]
            if lhref != project_href(slug):
                links.append(f'<a href="{lhref}">{llbl}</a>')
        for pid in p.get("papers", [])[:1]:
            pub = ALL_PUBS.get(pid)
            if pub and pub.get("arxiv"):
                links.append(f'<a href="https://arxiv.org/abs/{e(pub["arxiv"])}">arXiv:{e(pub["arxiv"])}</a>')
            elif pub and pub.get("doi"):
                links.append(f'<a href="https://doi.org/{e(pub["doi"])}">DOI</a>')
        if p.get("repo"):
            links.append(f'<a href="{e(p["repo"])}">GitHub Source</a>')
        return f"""<li class="archive-item" data-archive-item data-tier="{t_key}">
          <div><span class="archive-year">{e(period)}</span><br><span class="vtag tier-{t_key}">{t_lbl}</span></div>
          <div class="archive-body">
            <h3><a href="{project_href(slug)}">{e(p['title'])}</a></h3>
            <p class="archive-q">{e(p['question'])}</p>
            {f'<p class="archive-inst">{e(inst)}</p>' if inst else ''}
            <div class="archive-links">{''.join(links)}</div>
          </div>
          {metric_html}
        </li>"""

    solver_slugs = ["thermal-digital-twin", "quantum-cfd-ml", "fusion-mhd-ml", "gpu-datacenter-physics"]
    theory_list = [p for p in PROJECTS if p.get("kind") == "theory"]
    astro_list = [p for p in PROJECTS if p.get("kind") == "data"]
    eng_list = [p for p in PROJECTS if p.get("kind") == "engineering" and p["slug"] not in solver_slugs]
    solver_list = [BY_SLUG[s] for s in solver_slugs if s in BY_SLUG]

    def pub_li(p, tier_key):
        raw = ref(p, show_tools=True)
        return raw.replace('<li class="ref"', f'<li class="ref" data-archive-item data-tier="{tier_key}"', 1)

    rev_html = "".join(
        f'<li class="ref" data-solo="1" data-archive-item data-tier="preprint"><div><span class="t">{e(p["title"])}</span><span class="a"><b>S. K. Singh</b></span><span class="v">' +
        (f'<span class="status">{e(p["status"])}</span>' if p.get("status") else f'<span>{e(p.get("year", ""))}</span>') +
        '</span></div></li>' for p in rev
    )
    talk_html = "".join(
        f'<li class="ref" data-solo="1" data-archive-item data-tier="data"><div><span class="t">{e(t["title"])}</span><span class="v"><span>{e(t["kind"])}, {e(t["event"])}' +
        (f', {e(t["place"])}' if t.get("place") else "") + f' ({e(t["year"])})</span>' +
        (f'<span><a href="{e(t["url"])}">Record</a></span>' if t.get("url") else "") + "</span></div></li>" for t in talks
    )
    essay_rows = "".join(
        f'<li class="archive-item" data-archive-item data-tier="preprint"><div><span class="archive-year">Essay</span><br><span class="vtag tier-preprint">TECHNICAL NOTE</span></div>'
        f'<div class="archive-body"><h3><a href="essays/{es["slug"]}.html">{e(es["title"])}</a></h3><p class="archive-q">{e(es["dek"])}</p>'
        f'<div class="archive-links"><a href="essays/{es["slug"]}.html">Read Technical Note →</a></div></div>'
        f'<div class="archive-metric"><span>{e(es["tag"])}</span></div></li>'
        for es in ESSAYS
    )

    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Complete Research &amp; Engineering Archive</h1>
      <p class="lede">Every study, computational solver, peer-reviewed paper, arXiv preprint, and conference talk in one unified ledger — {len(PROJECTS)} technical studies, {len(arts)} peer-reviewed articles, {len(pre)} preprints, {len(rev)} submitted manuscripts, and {len(talks)} talks ({M["citations_display"]} citations).</p>
      <div class="actions">
        <a class="btn btn-primary" href="#publications">Jump to Publication Ledger ↓</a>
        <a class="btn" href="lab.html">Periastra Labs</a>
        <a class="btn" href="about.html">About</a>
      </div>
    </div></section>

    <div class="archive-controls" data-research-filter>
      <div class="wrap archive-controls-inner">
        <div class="archive-row-top">
          <div class="chips" role="group" aria-label="Filter by research division">
            <button type="button" class="chip" data-res-part="all" aria-pressed="true">All</button>
            <button type="button" class="chip" data-res-part="theory" aria-pressed="false">Theory &amp; Cosmology</button>
            <button type="button" class="chip" data-res-part="astro" aria-pressed="false">Astrophysics &amp; ML</button>
            <button type="button" class="chip" data-res-part="engineering" aria-pressed="false">Engineering &amp; Lab</button>
            <button type="button" class="chip" data-res-part="solvers" aria-pressed="false">Multiphysics Solvers</button>
            <button type="button" class="chip" data-res-part="publications" aria-pressed="false">Papers &amp; Talks</button>
          </div>
          <input class="filter-input" style="max-width:20rem" type="search" data-res-q placeholder="Filter by topic, journal, arXiv, solver…" aria-label="Search all research studies and publications">
        </div>
        <div class="archive-row-top">
          <div class="chips" role="group" aria-label="Filter by verification tier">
            <button type="button" class="chip" data-res-tier="all" aria-pressed="true">All Tiers</button>
            <button type="button" class="chip" data-res-tier="peer" aria-pressed="false">Peer-Reviewed</button>
            <button type="button" class="chip" data-res-tier="preprint" aria-pressed="false">arXiv / Preprint</button>
            <button type="button" class="chip" data-res-tier="data" aria-pressed="false">Observational / Data</button>
            <button type="button" class="chip" data-res-tier="exp" aria-pressed="false">Experimental / Lab</button>
            <button type="button" class="chip" data-res-tier="solver" aria-pressed="false">Computational Solver</button>
            <button type="button" class="chip" data-toggle-plain aria-pressed="false">Plain-English Takeaways</button>
          </div>
          <span class="filter-count" style="margin:0" data-res-count aria-live="polite"></span>
        </div>
      </div>
    </div>

    <div class="wrap">
      <section class="archive-sec" id="theory" data-archive-part="theory" aria-labelledby="h-arc-theory">
        <div class="archive-head"><h2 id="h-arc-theory">Theoretical Physics &amp; Cosmology</h2><span>String Theory, Inflation &amp; Gravitation</span></div>
        <ul class="archive-list">{''.join(render_study_row(p) for p in theory_list)}</ul>
      </section>

      <section class="archive-sec" id="astro" data-archive-part="astro" aria-labelledby="h-arc-astro">
        <div class="archive-head"><h2 id="h-arc-astro">Observational Astrophysics &amp; Scientific ML</h2><span>JWST, Supernovae &amp; FRB Inference</span></div>
        <ul class="archive-list">{''.join(render_study_row(p) for p in astro_list)}</ul>
      </section>

      <section class="archive-sec" id="engineering" data-archive-part="engineering" aria-labelledby="h-arc-eng">
        <div class="archive-head"><h2 id="h-arc-eng">Applied Mechanical Engineering, CFD &amp; Hardware</h2><span>Wind Tunnel, Dassault Lab &amp; Propulsion</span></div>
        <ul class="archive-list">{''.join(render_study_row(p) for p in eng_list)}</ul>
      </section>

      <section class="archive-sec" id="solvers" data-archive-part="solvers" aria-labelledby="h-arc-solvers">
        <div class="archive-head"><h2 id="h-arc-solvers">Open-Source Multiphysics &amp; SciML Research Codes</h2><span>Verified Computational Benchmarks · C++17 / OpenFOAM / PyTorch</span></div>
        <ul class="archive-list">{''.join(render_study_row(p) for p in solver_list)}</ul>
      </section>

      <section class="archive-sec" id="publications" data-archive-part="publications" aria-labelledby="h-arc-pubs">
        <div class="archive-head"><h2 id="h-arc-pubs">Complete Publication &amp; Talk Ledger</h2><span>Journal Articles · Preprints · Submitted · Talks</span></div>
        <div data-pub-sub id="articles" style="margin-bottom:2.25rem">
          <h3 class="subhead">Peer-Reviewed Journal Articles</h3>
          <div class="narrow"><ol class="refs">{''.join(pub_li(p, 'peer') for p in arts)}</ol></div>
        </div>
        <div data-pub-sub id="preprints" style="margin-bottom:2.25rem">
          <h3 class="subhead">arXiv Preprints</h3>
          <div class="narrow"><ol class="refs" style="--start:{n1}">{''.join(pub_li(p, 'preprint') for p in pre)}</ol></div>
        </div>
        <div data-pub-sub id="in-review" style="margin-bottom:2.25rem">
          <h3 class="subhead">Submitted &amp; In-Review Manuscripts</h3>
          <div class="narrow"><ol class="refs" style="--start:{n1 + len(pre)}">{rev_html}</ol></div>
        </div>
        <div data-pub-sub id="talks">
          <h3 class="subhead">Conference Talks &amp; Posters</h3>
          <div class="narrow"><ol class="refs">{talk_html}</ol></div>
        </div>
      </section>

      <section class="archive-sec" id="notes" data-archive-part="notes" aria-labelledby="h-arc-notes">
        <div class="archive-head"><h2 id="h-arc-notes">First-Principles Technical Notes</h2><span>Engineering &amp; Physics Essays</span></div>
        <ul class="archive-list">{essay_rows}</ul>
      </section>
    </div>"""
    page("research.html", body, title=f"Research & Publications | {NAME}", description="Complete research archive of Swapnil Kumar Singh: 25 theoretical physics, observational cosmology, mechanical engineering, and multiphysics studies alongside 33 peer-reviewed articles, preprints, and talks.", active="research",
         extra=(
             '\n  <script defer src="assets/v3/research-archive.js?v=' + v("assets/v3/research-archive.js") + '"></script>'
             '\n  <script defer src="assets/v3/pub-tools.js?v=' + v("assets/v3/pub-tools.js") + '"></script>'
             + ld_graph(articles=pubs["articles"] + pubs["preprints"])
         ))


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
      <h1>About</h1>
      <p class="lede">Computational Physicist &amp; Multiphysics Engineer in Florence — bridging continuum mechanical engineering (thermal/fluid transport) and theoretical physics (cosmology, field theory) into verifiable scientific computing.</p>
      <div class="actions">
        <a class="btn btn-primary" href="research.html">All Research</a>
        <a class="btn" href="lab.html">Periastra Labs</a>
        <a class="btn" href="contact.html#inquire">Contact</a>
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
              <a class="btn btn-primary" href="research.html">Research &amp; Papers</a>
              <a class="btn" href="lab.html">Periastra Labs</a>
              <a class="btn" href="private.html">Encrypted PI Dossier</a>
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
    page("about.html", body, title=f"About | {NAME}", description=f"{NAME}, Computational Physicist & Multiphysics Engineer in Florence: NTHU TEEP Fellow, BMSCE Highest Research Distinction, FRSA, and D.S. Kothari Fellow.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Contact &amp; Collaborate</h1>
      <p class="lede">Direct channels for academic research collaborations, doctoral/postdoctoral exchange, and focused technical engineering advisory from Florence (CET).</p>
    </div></section>
    <div class="wrap">
      <section class="tracks-sec" id="advisory" style="padding-top:2.75rem;padding-bottom:2.75rem;border-top:0" aria-labelledby="adv-h">
        <div class="section-head">
          <h2 class="section-title" id="adv-h">Engineering Advisory &amp; Technical Sprint Scopes</h2>
          <a class="text-link" href="services.html#roi-calc">Simulation ROI Estimator →</a>
        </div>
        <ul class="tracks-grid">
          <li class="track-col">
            <span class="track-num">1–2 Weeks · Audit</span>
            <h3>Solver, Mesh &amp; Multiphysics Verification</h3>
            <p class="track-best"><strong>Best for:</strong> Hardware and R&amp;D teams facing solver divergence, unvalidated turbulence setups, or coupled conjugate heat transfer bottlenecks.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Independent mesh-convergence proof, boundary-condition and turbulence-model audit (OpenFOAM, ANSYS, COMSOL), analytical verification, and engineering risk report.</p>
          </li>
          <li class="track-col">
            <span class="track-num">3–6 Weeks · Build</span>
            <h3>Physics-Constrained Surrogates &amp; Digital Twins</h3>
            <p class="track-best"><strong>Best for:</strong> Engineering teams requiring real-time parametric sweeps or sensor-driven fault diagnostics where full 3D FVM/FEM simulation is prohibitive.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Automated DoE pipelines, conservation-enforced PyTorch/JAX surrogates, calibrated OOD epistemic trust gates, and containerized MCMC sensor-calibration packages.</p>
          </li>
          <li class="track-col">
            <span class="track-num">Milestone / Retainer · Research</span>
            <h3>Scientific Machine Learning &amp; Physics Evals</h3>
            <p class="track-best"><strong>Best for:</strong> Frontier AI laboratories and deep-tech research groups developing scientific reasoning benchmarks or domain-specific physical models.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Graduate- and research-grade theoretical and computational physics problem suites (GR, fluids, statistical physics, quantum systems) with automated verification harnesses.</p>
          </li>
        </ul>
      </section>

      <div class="contact-grid section" style="border-top:1px solid var(--rule)">
        <div class="contact-card">
          <h2>Direct Channels</h2>
          <a class="email-big" href="mailto:{EMAIL}?subject=Research%20%2F%20Project%20enquiry">{EMAIL}</a>
          <div class="actions"><button class="btn btn-primary" type="button" data-copy="{EMAIL}">Copy email</button><button class="btn" type="button" data-prefill-call>Request 15-min call</button><a class="btn" href="mailto:{EMAIL}?subject=Enquiry">Email app</a></div>
          <dl class="facts">
            <div><dt>Location &amp; Overlap</dt> <dd>Florence, Italy (CET / UTC+1) · EU &amp; US East Coast overlap</dd></div>
            <div><dt>Response Time</dt> <dd>Within one working day</dd></div>
            <div><dt>Confidentiality</dt> <dd>Mutual NDA signed prior to reviewing CAD, meshes, or telemetry</dd></div>
            <div><dt>IP Ownership</dt> <dd>100% client ownership of custom solvers, surrogates, and verification harnesses</dd></div>
          </dl>
          <h3>Academic &amp; Research Links</h3>
          <ul class="links">{links}</ul>
        </div>
        <div>
          <form class="brief" id="inquire" data-brief data-to="{EMAIL}" data-endpoint="" aria-labelledby="brief-h" novalidate>
            <h2 class="subhead" id="brief-h">Technical Project &amp; Collaboration Intake</h2>
            <p class="brief-note">Validates your scoping parameters client-side, generates an immediate structured confirmation summary, and routes cleanly via Gmail, Outlook, email app, or clipboard copy.</p>
            <div class="brief-grid">
              <label>Name &amp; Organisation<input name="name" type="text" autocomplete="organization" required placeholder="e.g., Prof. / Dr. Elena Rossi · Thermal R&amp;D"></label>
              <label>Work / Academic Email<input name="email" type="email" autocomplete="email" required placeholder="name@institution.edu"></label>
              <label>Enquiry Type<select name="type" required>
                <option value="">Select enquiry type</option>
                <option>Academic Research Collaboration / Seminar</option>
                <option>Solver, Mesh &amp; Multiphysics Verification (1–2 wks)</option>
                <option>Physics-Constrained Surrogate &amp; Digital Twin (3–6 wks)</option>
                <option>Scientific ML &amp; Frontier Physics Evals</option>
                <option>Bayesian Inference / Uncertainty Quantification</option>
              </select></label>
              <label>Current Solver / Stack<input name="stack" type="text" placeholder="OpenFOAM, ANSYS, COMSOL, PyTorch/JAX, C++"></label>
              <label>Scope / Budget Tier<select name="budget">
                <option value="">Select tier</option>
                <option>Academic Joint Paper / Grant</option>
                <option>Audit Sprint (€3k – €8k)</option>
                <option>Surrogate / Twin Build (€10k – €25k)</option>
                <option>Multi-Month Retainer (€25k+)</option>
                <option>To scope on call</option>
              </select></label>
              <label>Target Timeline<select name="timeline">
                <option value="">Select timeline</option>
                <option>Immediate (within 2 weeks)</option>
                <option>1–2 months</option>
                <option>Quarter+ / Ongoing</option>
                <option>Flexible</option>
              </select></label>
              <label>Mutual NDA Required?<select name="nda">
                <option value="">Select</option>
                <option>Yes — before sharing technical files</option>
                <option>No — public / academic discussion</option>
                <option>To confirm</option>
              </select></label>
              <label class="wide">Technical Problem, Deliverables &amp; Constraints<textarea name="summary" rows="6" required placeholder="Describe the physical regime, research question or solver bottleneck, available CAD/data, and desired outcome."></textarea></label>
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
    contact_ld = '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ContactPage", "name": f"Contact | {NAME}", "url": SITE + "contact.html", "mainEntity": {"@id": SITE + "#person"}}, ensure_ascii=False) + "</script>"
    page("contact.html", body, title=f"Contact & Collaborate | {NAME}", description="Contact Swapnil Kumar Singh for academic research collaborations, solver verification audits, physics-constrained neural surrogates, and Bayesian UQ.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>' + ld_graph() + contact_ld)

def build_lab():
    def slider(name, label, aria_lbl, lo, hi, step, val):
        return f'<label class="fig-slider">{label} <output data-val="{name}"></output><input type="range" aria-label="{e(aria_lbl)}" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'

    lab_cfg = json.loads((ROOT / "content/periastra_lab.json").read_text("utf8"))
    p_rec = BY_SLUG["recollapse"]
    p_lrd = BY_SLUG["little-red-dots"]
    p_wdm = BY_SLUG["wave-dark-matter"]
    q_gci = json.loads((ROOT / "quantum-cfd/data/verification_gci.json").read_text("utf8"))
    f_ver = json.loads((ROOT / "fusion-mhd/data/verification_gci.json").read_text("utf8"))
    g_ver = json.loads((ROOT / "gpu-datacenter/data/verification.json").read_text("utf8"))

    # Data-driven Index view (extensible via content/periastra_lab.json)
    index_groups = []
    for dom in lab_cfg["domains"]:
        items = [x for x in lab_cfg["instruments"] if x["domain"] == dom["id"]]
        if not items:
            continue
        rows = []
        for it in items:
            if it.get("mode") == "live" and it.get("sub"):
                primary_act = f'<button type="button" class="pl-act-live" data-pl-launch="{e(it["domain"])}" data-pl-sub="{e(it["sub"])}">Run live →</button>'
                sec_act = f'<a class="pl-act-link" href="{e(it["href"])}">{e(it["href_label"])}</a>' if it.get("href") else ""
                acts = f"{primary_act}{sec_act}"
            else:
                acts = f'<a class="pl-act-live" href="{e(it["href"])}">{e(it.get("href_label", "Open"))} →</a>'
            rows.append(
                f'<li class="pl-row">'
                f'<div class="pl-row-info"><h3>{e(it["title"])}</h3><p>{e(it["summary"])}</p></div>'
                f'<div class="pl-row-metric">{e(it["metric"])}</div>'
                f'<div class="pl-row-actions">{acts}</div>'
                f'</li>'
            )
        index_groups.append(
            f'<section class="pl-group" aria-labelledby="pl-g-{e(dom["id"])}">'
            f'<div class="pl-group-head"><h2 id="pl-g-{e(dom["id"])}">{e(dom["label"])}</h2><span>{len(items)} modules</span></div>'
            f'<ul class="pl-list">{"".join(rows)}</ul>'
            f'</section>'
        )

    domain_tabs = '<button type="button" class="pl-tab" role="tab" aria-selected="true" data-pl-domain="index">Index</button>' + "".join(
        f'<button type="button" class="pl-tab" role="tab" aria-selected="false" data-pl-domain="{e(d["id"])}">{e(d["label"])}</button>'
        for d in lab_cfg["domains"]
    )

    body = f"""
    <div class="pl-shell">
      <section class="pl-hero" aria-labelledby="lab-h">
        <div class="wrap pl-hero-inner">
          <h1 id="lab-h">{e(lab_cfg["brand"])}</h1>
          <p class="pl-descriptor">{e(lab_cfg["descriptor"])}</p>
        </div>
      </section>

      <nav class="pl-nav" aria-label="Periastra Labs domains">
        <div class="wrap">
          <div class="pl-tabs" role="tablist">{domain_tabs}</div>
        </div>
      </nav>

      <div class="wrap pl-main">
        <section data-pl-panel="index" id="index" aria-label="Periastra Labs module index">
          {"".join(index_groups)}
          <p class="pl-registry-note">Modular architecture · {len(lab_cfg["instruments"])} active instruments across {len(lab_cfg["domains"])} physics domains — extensible as new quantum, thermal, fusion, and physical-intelligence engines come online.</p>
        </section>

        <section data-pl-panel="thermal" id="continuum" hidden aria-label="Thermal and Fluids Workbenches">
          <div data-sub-group>
            <div class="pl-subbar">
              <div class="pl-subtabs" role="tablist" aria-label="Thermal and Fluids instruments">
                <button type="button" class="pl-subtab" role="tab" aria-selected="true" data-sub-pick="coldplate">Cold-Plate Digital Twin</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="hbm">DiffCool-3D · Stacked HBM</button>
              </div>
              <a class="pl-act-link" href="projects/thermal-digital-twin.html">Verification Dossier →</a>
            </div>

            <div id="twin-inline" data-sub-panel="coldplate">
              {figure_block("thermal_twin")}
            </div>

            <div id="hbm" data-sub-panel="hbm" hidden>
              <div class="pl-bench-head">
                <h2>DiffCool-3D · Stacked HBM Thermal Co-Design</h2>
                <a class="pl-act-link" href="gpu-datacenter-physics.html">Open Full Monograph →</a>
              </div>
              <p class="pl-bench-lede">Differentiable 3-tier finite-volume solver optimizing spatially graded TPMS porosity and copper TSV density via O(1)-memory Implicit Function Theorem adjoints — holding 20-Hi to 32-Hi stacking below the 85 °C JEDEC ceiling.</p>
              <div class="pl-stage-frame">
                <div class="pl-stage-vis" data-pl-stage="hbm"><canvas width="960" height="360" aria-hidden="true"></canvas></div>
                <div class="pl-stage-bar">
                  <span data-pl-readout>Graded porosity · Sweep cursor across viewport</span>
                  <a href="gpu-datacenter-physics.html">Full 3D Solver →</a>
                </div>
              </div>
              <details class="pl-specs">
                <summary>Model Specification &amp; Validity Boundaries</summary>
                <dl>
                  <div><dt>Governing Equations</dt><dd>∇·(k<sub>eff</sub> ∇T) + q<sub>leak</sub>(T) + q<sub>refresh</sub>(T) = 0 coupled to variable-permeability Darcy flow and TSV conduction.</dd></div>
                  <div><dt>Verified Proof</dt><dd>Adjoint vs. finite-difference relative error {g_ver['adjoint_check']['max_rel_err_eps']:.2e}; 3-tier Roache T<sub>max</sub> GCI {g_ver['roache_gci']['t_max_mem_c']['gci_fine_pct']:.2f}%.</dd></div>
                  <div><dt>Explicit Limitations</dt><dd>Continuum effective-medium porous model under single-phase liquid cooling (ASHRAE W30). Sub-micron ballistic phonon transport and boiling are excluded.</dd></div>
                </dl>
              </details>
            </div>
          </div>
        </section>

        <section data-pl-panel="fusion" id="fusion" hidden aria-label="Fusion and Cryogenic Workbenches">
          <div data-sub-group>
            <div class="pl-subbar">
              <div class="pl-subtabs" role="tablist" aria-label="Fusion and Cryogenics instruments">
                <button type="button" class="pl-subtab" role="tab" aria-selected="true" data-sub-pick="cryo">Cryo-TPMS CFD × PC-UFNO</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="mhd">HELIX-FCI Fusion Blanket MHD</button>
              </div>
              <a class="pl-act-link" href="research.html#solvers">All Solver Benchmarks →</a>
            </div>

            <div id="cryo" data-sub-panel="cryo">
              <div class="pl-bench-head">
                <h2>Cryo-TPMS CFD × PC-UFNO</h2>
                <a class="pl-act-link" href="quantum-cfd-ml.html">Open Full Monograph →</a>
              </div>
              <p class="pl-bench-lede">Geometric multigrid Navier–Stokes on an STL-sliced helical gyroid coupled to Debye T³ heat-capacity freeze-out and Kapitza R<sub>K</sub> ∝ T⁻³ interface discontinuities in gaseous helium (18–100 K).</p>
              <div class="pl-stage-frame">
                <div class="pl-stage-vis" data-pl-stage="cryo"><canvas width="960" height="360" aria-hidden="true"></canvas></div>
                <div class="pl-stage-bar">
                  <span data-pl-readout>Inlet T = 18–100 K · Sweep cursor to freeze</span>
                  <a href="quantum-cfd-ml.html">Full Cryo-CFD Monograph →</a>
                </div>
              </div>
              <details class="pl-specs">
                <summary>Model Specification &amp; Validity Boundaries</summary>
                <dl>
                  <div><dt>Verified Proof</dt><dd>Fine-grid 384×128 divergence RMS {q_gci['grids']['fine_384x128']['div_rms']:.2e} s⁻¹; Poiseuille energy residual {q_gci['poiseuille_check']['energy_bal_err']:.2e}; Roache ΔP GCI {q_gci['roache_gci']['dp_pa']['gci_fine_pct']:.2f}%.</dd></div>
                  <div><dt>Explicit Limitations</dt><dd>Laminar single-phase gaseous He (18–100 K, Re ≤ 600) on a 2D mid-plane slice. Two-phase boiling, radiation, and physical cryostat testing are outside scope.</dd></div>
                </dl>
              </details>
            </div>

            <div id="mhd" data-sub-panel="mhd" hidden>
              <div class="pl-bench-head">
                <h2>HELIX-FCI Fusion Blanket MHD</h2>
                <a class="pl-act-link" href="fusion-mhd-ml.html">Open Full Monograph →</a>
              </div>
              <p class="pl-bench-lede">Coupled liquid-metal PbLi magnetohydrodynamics, neutron DPA degradation, and plane-strain thermo-elasticity with curl-exact GaugeCurl-FNO preserving discrete ∇·u = 0 and ∇·J = 0.</p>
              <div class="pl-stage-frame">
                <div class="pl-stage-vis" data-pl-stage="mhd"><canvas width="960" height="360" aria-hidden="true"></canvas></div>
                <div class="pl-stage-bar">
                  <span data-pl-readout>Toroidal field B = 1–12 T · Sweep cursor</span>
                  <a href="fusion-mhd-ml.html">Full Fusion MHD Monograph →</a>
                </div>
              </div>
              <details class="pl-specs">
                <summary>Model Specification &amp; Validity Boundaries</summary>
                <dl>
                  <div><dt>Verified Proof</dt><dd>Hartmann analytical profile L₂ error {f_ver['hartmann_analytical']['hartmann_l2_err']*100:.2f}%; thermo-elastic bar check {f_ver['thermo_elastic_bar']['thermo_bar_err']:.1e}; curl-exact divergence closure.</dd></div>
                  <div><dt>Explicit Limitations</dt><dd>Reduced 2D poloidal duct cross-section; 3D manifold entry-length MHD pressure drops and plant-scale economics are parametric models, not experimental tokamak data.</dd></div>
                </dl>
              </details>
            </div>
          </div>
        </section>

        <section data-pl-panel="quantum" id="physics" hidden aria-label="Quantum and Cosmology Models">
          <div data-sub-group>
            <div class="pl-subbar">
              <div class="pl-subtabs" role="tablist" aria-label="Quantum and Cosmology instruments">
                <button type="button" class="pl-subtab" role="tab" aria-selected="true" data-sub-pick="kahler">Kähler Stability Wall</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="recollapse">Dark Energy Recollapse</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="lrd">JWST Little Red Dots</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="wavedm">Wave Dark Matter</button>
              </div>
              <a class="pl-act-link" href="quantum-worlds.html">Quantum Worlds Atlas →</a>
            </div>

            <section id="kahler" data-sub-panel="kahler" aria-labelledby="h-kahler">
              <div class="pl-bench-head"><h2 id="h-kahler">The Kähler Stability Wall</h2><a class="pl-act-link" href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491 →</a></div>
              <p class="pl-bench-lede">Exact cubic saddle-node normal form V(x) = x³/3 − a x governing where anti-D3 brane uplift merges the volume minimum with its decompactification barrier (U<sub>σ</sub> = U<sub>σσ</sub> = 0).</p>
              {figure_block("fold", "__NO_LINK__")}
              <div class="lab-frame" style="margin-top:1.75rem">
                <iframe title="The Kähler stability wall: interactive 3D model" data-lazy-src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
                <div class="lab-frame-bar"><span>Reduced 3D string-compactification potential &amp; 6,400 flux scan.</span><a href="research/kahler-stability-wall/">Open in full tab →</a></div>
              </div>
            </section>

            <section id="recollapse" data-sub-panel="recollapse" hidden aria-labelledby="h-rec">
              <div class="pl-bench-head"><h2 id="h-rec">Radiative Dark Energy &amp; Cosmic Recollapse</h2><a class="pl-act-link" href="{project_href('recollapse')}">Case Study →</a></div>
              <p class="pl-bench-lede">{e(p_rec["question"])}</p>
              {figure_block("recollapse")}
            </section>

            <section id="lrd" data-sub-panel="lrd" hidden aria-labelledby="h-lrd">
              <div class="pl-bench-head"><h2 id="h-lrd">JWST Little Red Dots Demographics</h2><a class="pl-act-link" href="{project_href('little-red-dots')}">Case Study →</a></div>
              <p class="pl-bench-lede">{e(p_lrd["question"])}</p>
              {figure_block("lrd")}
            </section>

            <section id="wavedm" data-sub-panel="wavedm" hidden aria-labelledby="h-wdm">
              <div class="pl-bench-head"><h2 id="h-wdm">Ultralight Wave Dark Matter Forecast</h2><a class="pl-act-link" href="{project_href('wave-dark-matter')}">Case Study →</a></div>
              <p class="pl-bench-lede">{e(p_wdm["question"])}</p>
              {figure_block("wavedm")}
            </section>
          </div>
        </section>

        <section data-pl-panel="verification" id="verification" hidden aria-label="Numerical Verification Primers">
          <div data-sub-group>
            <div class="pl-subbar">
              <div class="pl-subtabs" role="tablist" aria-label="Numerical Verification instruments">
                <button type="button" class="pl-subtab" role="tab" aria-selected="true" data-sub-pick="heat">FTCS Heat Conduction</button>
                <button type="button" class="pl-subtab" role="tab" aria-selected="false" data-sub-pick="bayes">Metropolis–Hastings MCMC</button>
              </div>
              <a class="pl-act-link" href="research.html#solvers">Verification Archive →</a>
            </div>

            <section id="heat" data-lab="heat" data-sub-panel="heat" aria-labelledby="h-heat">
              <div class="pl-bench-head"><h2 id="h-heat">FTCS Heat Conduction &amp; Order of Convergence</h2></div>
              <p class="pl-bench-lede">Explicit finite-difference heat equation u<sub>t</sub> = u<sub>xx</sub> checked directly against exact e<sup>−π²t</sup> sin πx. Refine N to measure second-order convergence; push Fourier number r past 0.5 to trigger CFL instability.</p>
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
                <p class="fig-cap"><b>Exact-solution verification primer.</b> Illustrates the same order-of-convergence discipline applied to production CFD and thermal solvers.</p>
              </div>
            </section>

            <section id="bayes" data-lab="bayes" data-sub-panel="bayes" hidden aria-labelledby="h-bayes">
              <div class="pl-bench-head"><h2 id="h-bayes">20,000-Step Browser Metropolis–Hastings vs. Analytic Posterior</h2></div>
              <p class="pl-bench-lede">Linear Bayesian inference sampled live in your browser and checked directly against its exact closed-form posterior.</p>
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
                <p class="fig-cap"><b>Synthetic calibration primer.</b> Exact-posterior and injection-recovery verification discipline used across supernova and JWST pipelines.</p>
              </div>
            </section>
          </div>
        </section>
      </div>
    </div>"""
    page("lab.html", body, title=f"Periastra Labs | {NAME}",
         description="Periastra Labs — Quantum & Multiphysics Engineering by Swapnil Kumar Singh: extensible workbench and directory across Thermal & Fluids, Fusion & Cryogenics, Quantum & Cosmology, and Verification.",
         active="lab", og_image="research/kahler-stability-wall/og-cover.png",
         extra=(
             '\n  <script defer src="assets/v3/periastra-lab.js?v=' + v("assets/v3/periastra-lab.js") + '"></script>'
             '\n  <script defer src="assets/v3/twin.js?v=' + v("assets/v3/twin.js") + '"></script>'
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


from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar
from .pages_essays import ESSAYS, ood_torture_block

def build_home():
    selected = [p for p in pubs["articles"] if p.get("selected")][:4]
    featured = sorted([p for p in PROJECTS if p.get("featured")], key=lambda p: p["featured"])
    catalogue_rows = ""
    for i, p in enumerate(featured, 1):
        top = p["results"][0] if p.get("results") else ("", "")
        metric_html = f'<span class="cat-metric">{e(top[0])}<small>{e(top[1])}</small></span>' if top[0] else '<span class="cat-metric">—</span>'
        meta = " · ".join(x for x in [FIELD_LABEL.get(p.get("kind"), ""), p.get("period", "")] if x)
        catalogue_rows += f"""<li><a href="{project_href(p['slug'])}">
          <span class="cat-num">{i:02d}</span>
          <span class="cat-title"><strong>{e(p['title'])}</strong><span>{e(p['question'])}</span></span>
          {metric_html}
          <span class="cat-meta">{e(meta)}</span>
          <span class="cat-arrow" aria-hidden="true">→</span>
        </a></li>"""
    refs = "".join(ref(p) for p in selected)
    essay_rows = "".join(
        f'<li><a href="essays/{es["slug"]}.html"><span class="essay-tag">Note {["I","II","III"][idx]} · {e(es["tag"])}</span><h3>{e(es["title"])}</h3><p>{e(es["dek"])}</p></a></li>'
        for idx, es in enumerate(ESSAYS)
    )
    # Build unified observatory panels: Powers-of-Ten + OOD Torture Test + Thermal Twin + Cosmology/Fold
    obs_tabs = [
        ("tab-powers", "panel-powers", "I · 61-Decade Scale"),
        ("tab-ood", "panel-ood", "II · Black-Box vs. Conserved AI"),
        ("tab-thermal_twin", "panel-thermal_twin", "III · Thermal Twin"),
        ("tab-recollapse", "panel-recollapse", "IV · Recollapse"),
        ("tab-lrd", "panel-lrd", "V · Little Red Dots"),
        ("tab-fold", "panel-fold", "VI · Kähler Wall"),
    ]
    obs_tab_html = "".join(f'<button type="button" role="tab" id="{tid}" aria-controls="{pid}">{lbl}</button>' for tid, pid, lbl in obs_tabs)

    extra_panels = ""
    for k, _, slug in [
        ("thermal_twin", "Thermal digital twin", "thermal-digital-twin"),
        ("recollapse", "Will the Universe recollapse?", "recollapse"),
        ("lrd", "The rise and fall of little red dots", "little-red-dots"),
        ("fold", "The Kähler stability wall", "kahler-stability-wall"),
    ]:
        p = BY_SLUG[slug]
        extra_panels += f"""<div role="tabpanel" id="panel-{k}" aria-labelledby="tab-{k}" hidden>
          <div class="motion-head"><div><h3><a href="{project_href(slug)}">{e(p.get("headline") or p["title"])}</a></h3><p>{e(p["question"])}</p></div>
          {results_list(p, "results results-compact")}</div>
          {figure_block(k)}
        </div>"""

    # Bespoke pen-plotter SVG marginalia illustration (saddle-node fold & conservation caustic)
    plotter_svg = """<svg viewBox="0 0 320 210" role="img" aria-label="Pen-plotter diagram of saddle-node stability fold and geodesic rays">
      <line x1="24" y1="176" x2="298" y2="176" stroke="var(--rule-2)" stroke-width="1"/>
      <line x1="24" y1="22" x2="24" y2="176" stroke="var(--rule-2)" stroke-width="1"/>
      <path d="M24 148 Q95 148 145 104 T292 34" fill="none" stroke="var(--olive)" stroke-width="1.35" stroke-dasharray="4 3"/>
      <path d="M36 164 C96 42, 168 184, 286 44" fill="none" stroke="var(--ink)" stroke-width="1.5"/>
      <path d="M36 142 C108 72, 178 156, 286 68" fill="none" stroke="var(--disk)" stroke-width="1.6"/>
      <circle cx="158" cy="112" r="4" fill="var(--disk)"/>
      <circle cx="102" cy="96" r="3.5" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.3"/>
      <line x1="158" y1="112" x2="158" y2="176" stroke="var(--disk)" stroke-width="1" stroke-dasharray="2 3"/>
      <text x="32" y="34" font-family="var(--display)" font-style="italic" font-size="13" fill="var(--ink-2)">U(σ, a)</text>
      <text x="165" y="110" font-family="var(--mono)" font-size="9.5" fill="var(--disk)">U_σ = U_σσ = 0</text>
      <text x="220" y="164" font-family="var(--mono)" font-size="9" fill="var(--olive)">∇·q = 0</text>
      <text x="278" y="192" font-family="var(--display)" font-style="italic" font-size="12" fill="var(--ink-3)">σ</text>
    </svg>"""

    body = f"""
    <section class="folio-hero" aria-labelledby="name">
      <div class="wrap folio-hero-grid">
        <div>
          <p class="folio-kicker">Florence · MMXXVI · {e(profile["title"])}</p>
          <h1 id="name">{e(NAME)}</h1>
          <p class="lede">{e(profile["lede"])}</p>
          <div class="actions">
            <a class="btn btn-primary" href="work.html">Selected work</a>
            <a class="btn" href="impact.html">Commercial impact</a>
          </div>
          <p class="hero-meta">{e(profile["availability"])}</p>
        </div>
        <figure class="plate-frame" style="margin:0">
          <div class="plate-meta-top"><span><strong>PLATE I</strong> · SCHWARZSCHILD NULL GEODESICS</span><span>r / r_s · θ = 85°</span></div>
          <div class="plate-viewport">
            <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
            <div class="plate-ticks" aria-hidden="true"></div>
          </div>
          <figcaption class="plate-caption"><strong>FIG. 0.1</strong><span>Real-time WebGL2 geodesic lensing &amp; magnetized disk emission.</span></figcaption>
        </figure>
      </div>
    </section>

    <section class="band" aria-label="Record in numbers"><div class="wrap">{metrics_band()}</div></section>

    <section class="section section-tight" aria-labelledby="tracks-h">
      <div class="wrap tufte-spread">
        <div>
          <h2 class="sr-only" id="tracks-h">Core disciplines</h2>
          <ol class="folio-disciplines">
            <li>
              <span class="folio-roman">I.</span>
              <div>
                <h3>Conserved CFD, Neural Operators &amp; Hardware</h3>
                <p>Coupled C++17 and OpenFOAM solvers verified to &lt;10⁻⁸ discrete residuals, paired with 0.05 ms POD/FNO surrogates and fail-closed OOD gates.</p>
                <div class="folio-inline-links"><a href="#tab-ood">OOD Stress Test</a><a href="services.html#roi-calc">ROI Estimator</a><a href="impact.html">Commercial Impact</a></div>
              </div>
            </li>
            <li>
              <span class="folio-roman">II.</span>
              <div>
                <h3>Cosmology, Stability Walls &amp; Inference</h3>
                <p>Analytical and high-precision numerical work across string compactification stability boundaries, supergravity inflation, and JWST statistics.</p>
                <div class="folio-inline-links"><a href="#tab-powers">61-Decade Scale</a><a href="publications.html">{OUTPUTS} Publications</a><a href="quantum-lab.html">Multiphysics Lab</a></div>
              </div>
            </li>
            <li>
              <span class="folio-roman">III.</span>
              <div>
                <h3>Credentials, Grants &amp; Encrypted Dossier</h3>
                <p>Eight verified technical domains, international research appointments across four countries, and a locally decrypted NDA client dossier.</p>
                <div class="folio-inline-links"><a href="about.html">About &amp; CV</a><a href="private.html">Encrypted Dossier</a><a href="contact.html#inquire">Contact</a></div>
              </div>
            </li>
          </ol>
        </div>
        <aside class="tufte-margin" aria-label="Editorial note on methodology">
          <span class="tufte-margin-k">MARGIN NOTE · FIG. 1</span>
          <div class="plotter-fig">{plotter_svg}</div>
          <p><strong>One mathematical standard across 61 decades.</strong> Whether stabilizing a Kähler volume against anti-D3 uplift or arresting 32-Hi HBM thermal runaway, exact conservation laws and catastrophe geometry govern what survives out-of-distribution.</p>
        </aside>
      </div>
    </section>

    <section class="section" id="motion" aria-labelledby="obs-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="obs-h">Plate II · Interactive Observatory</h2><a class="text-link" href="quantum-lab.html">Multiphysics Lab</a></div>
        <div class="motion" data-tabs>
          <div class="tabs" role="tablist" aria-label="Interactive physics models">{obs_tab_html}</div>

          <div role="tabpanel" id="panel-powers" aria-labelledby="tab-powers">
            <div class="pot-shell" style="border:0;background:transparent" data-powers-of-ten>
              <div class="pot-top" style="background:transparent;padding-left:0;padding-right:0;padding-top:0">
                <div class="pot-readout-scale" data-pot-scale>L ≈ 10²⁶ m<span data-pot-scale-sub>Observable Hubble horizon</span></div>
                <button type="button" class="btn btn-primary" data-pot-play>▶ Guided 61-decade zoom</button>
              </div>
              <div class="pot-grid" style="border:1px solid var(--rule);overflow:hidden">
                <div class="pot-stage">
                  <canvas data-pot-canvas width="640" height="340" role="img" aria-label="Interactive visualization morphing across 61 orders of magnitude from cosmological horizon to Planck scale"></canvas>
                  <div class="pot-hud"><span data-pot-hud-l>log₁₀(L / m) = 26.0</span><span data-pot-hud-r>61 decades</span></div>
                </div>
                <div class="pot-info">
                  <div>
                    <p class="pot-regime-kicker" data-pot-kicker>Cosmology · 10²⁶ m</p>
                    <h3 data-pot-title>Cosmological Horizon &amp; Recollapse</h3>
                    <p style="margin-top:.5rem" data-pot-desc>Joint DESI DR2, ACT DR6, and 3,714-supernova MCMC bounds on dark-energy decay.</p>
                  </div>
                  <div class="pot-eq" data-pot-eq>H²(z) / H₀² = Ω_m(1+z)³ + Ω_DE exp[3 ∫ (1 + w(z′)) d ln(1+z′)]</div>
                  <dl class="pot-meta">
                    <div><dt>Invariant</dt><dd data-pot-inv>∇_μ G^μν = 0 · R-hat ≤ 1.002</dd></div>
                    <div><dt>Benchmark</dt><dd data-pot-metric>3,714 SNe · 0.984 AUC</dd></div>
                  </dl>
                  <div><a class="btn btn-primary" data-pot-link href="projects/recollapse.html">Open Study →</a></div>
                </div>
              </div>
              <div class="pot-scrub" style="background:transparent;border-top:0;padding-left:0;padding-right:0;padding-bottom:0">
                <div class="pot-scrub-row">
                  <span>10²⁶ m</span>
                  <input type="range" data-pot-slider aria-label="Scrub physical length scale across 61 orders of magnitude" min="0" max="61" step="0.2" value="0">
                  <span>10⁻³⁵ m</span>
                </div>
                <div class="pot-stops" data-pot-stops role="group" aria-label="Jump to physical scale regime"></div>
              </div>
            </div>
          </div>

          <div role="tabpanel" id="panel-ood" aria-labelledby="tab-ood" hidden>
            {ood_torture_block()}
            <details class="verify-drawer">
              <summary>Benchmark Spec <span>150 ID · 140 OOD · C++17 FVM</span></summary>
              <div class="verify-drawer-body">
                <div><strong>Ground Truth</strong>C++17 FVM CHT (96²/288², 0.49% GCI, &lt;10⁻⁸ residual) + OpenFOAM check.</div>
                <div><strong>Split</strong>150 ID + 140 OOD (up to 2.95 kW, &lt;1.4 L/min), matched parameter budget.</div>
                <div><strong>Energy Balance</strong>Conserved POD 0.057% ID / 0.062% OOD vs. MLP 3.27% / 7.58% (57× tighter).</div>
                <div><strong>OOD Gate</strong>Mahalanobis MD &gt; 3.94 + ensemble σ &gt; 1.38 °C → 100.0% OOD recall.</div>
              </div>
            </details>
          </div>

          {extra_panels}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="work-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="work-h">Catalogue of Selected Work</h2><a class="text-link" href="work.html">All 25 studies</a></div>
        <ol class="folio-catalogue">{catalogue_rows}</ol>
      </div>
    </section>

    <section class="section" aria-labelledby="papers-h">
      <div class="wrap">
        <div class="editorial-split">
          <div>
            <div class="section-head"><h2 class="section-title" id="papers-h">Selected Publications</h2><a class="text-link" href="publications.html">All {OUTPUTS} outputs</a></div>
            <ol class="refs">{refs}</ol>
          </div>
          <div>
            <div class="section-head"><h2 class="section-title" id="essays-h">Technical Notes</h2><a class="text-link" href="essays.html">All essays</a></div>
            <ul class="essay-index">{essay_rows}</ul>
          </div>
        </div>
        {orgs_block()}
      </div>
    </section>
    {cta_band()}"""
    extra = '\n  <script defer src="assets/blackhole-gateway-v3.js?v=16"></script>\n  <script defer src="assets/v3/powers-of-ten.js?v='+v("assets/v3/powers-of-ten.js")+'"></script>\n  <script defer src="assets/v3/ood-torture.js?v='+v("assets/v3/ood-torture.js")+'"></script>\n  <script defer src="assets/v3/fold.js?v='+v("assets/v3/fold.js")+'"></script>\n  <script defer src="assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>\n  <script defer src="assets/v3/twin.js?v='+v("assets/v3/twin.js")+'"></script>\n  <script defer src="assets/v3/guided-tours.js?v='+v("assets/v3/guided-tours.js")+'"></script>' + ld_graph(website=True, service=True, articles=[x for x in pubs["articles"] if x.get("selected")] + [ALL_PUBS["kahler-wall"]])
    page("index.html", body, title=f"{NAME}, {profile['title']}", description=profile["lede"], transparent=False, extra=extra)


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


def build_research():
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
    sections = ""
    for f in proj["fields"]:
        rows = "".join(project_row(p) for p in PROJECTS if p["field"] == f["id"])
        sections += f"""
      <section class="section" id="{f['id']}" aria-labelledby="h-{f['id']}">
        <h2 class="section-title" id="h-{f['id']}">{e(f['title'])}</h2>
        <p class="section-intro">{e(f['intro'])}</p>
        <ul class="project-list">{rows}</ul>
      </section>"""
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Research</h1>
      <p class="lede">{e(profile["bio"][1].split(". ")[0])}.</p>
      <div class="actions"><a class="btn btn-primary" href="quantum-worlds.html">Quantum worlds</a><a class="btn" href="publications.html">Publications</a><a class="btn" href="lab.html">Interactive lab</a></div>
    </div></section>
    <div class="wrap">
      <section class="section" aria-labelledby="h-motion">
        <h2 class="section-title" id="h-motion">Current work</h2>
        {motion_module()}
      </section>
      <section class="section" aria-labelledby="h-themes">
        <h2 class="section-title" id="h-themes">Themes</h2>
        <div class="themes">{theme_html}
        </div>
      </section>{sections}
    </div>"""
    page("research.html", body, title=f"Research | {NAME}", description="Research in early-universe cosmology, string compactification, late-time cosmology and engineering physics.", active="research",
         extra='\n  <script defer src="assets/v3/fold.js?v='+v("assets/v3/fold.js")+'"></script>\n  <script defer src="assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>\n  <script defer src="assets/v3/twin.js?v='+v("assets/v3/twin.js")+'"></script>')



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
      <p class="lede">{OUTPUTS} papers, manuscripts and talks in cosmology, gravitation, astrophysics and high-energy theory: {len(arts)} journal articles, {len(pre)} preprints, {len(rev)} further manuscripts and {len(talks)} conference talks.</p>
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
    page("publications.html", body, title=f"Publications | {NAME}", description="Journal articles, preprints and talks by Swapnil Kumar Singh in cosmology, gravitation and high-energy theory.", active="publications",
         extra='\n  <script defer src="assets/v3/pub-tools.js?v=' + v("assets/v3/pub-tools.js") + '"></script>\n  <script defer src="assets/v3/constellation.js?v=' + v("assets/v3/constellation.js") + '"></script>' + ld_graph(articles=pubs["articles"] + pubs["preprints"]))


def build_about():
    bio = "".join(f"<p>{e(p)}</p>" for p in profile["bio"])
    now_items = profile["currently"] + [
        {"label": "Certified Skills", "text": "8 domains verified (micro1 AI Interview)", "href": "#certifications"},
        {"label": "Phone / Direct", "text": "+39 379 366 2325", "href": "tel:+393793662325"},
        {"label": "Email", "text": EMAIL, "href": f"mailto:{EMAIL}"},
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
    honours = "".join(f'<li><strong>{e(h["title"])}</strong><span>{e(h["org"])}, {e(h["year"])}</span></li>' for h in profile["honours"])
    funding = "".join(f'<li><strong>{e(f["amount"])}</strong><span>{e(f["source"])}. {e(f["for"])}.</span></li>' for f in profile["funding"])
    stack = "".join(f"<div><dt>{e(s['area'])}</dt><dd>{e(s['items'])}</dd></div>" for s in profile["toolkit"] + [x for x in profile["stack"] if x["area"] in ("Physics codes", "Data")])
    edu = "".join(f'<li><strong>{e(x["degree"])}</strong><span>{e(x["place"])}, {e(x["dates"])} · {e(x["detail"])}</span></li>' for x in profile["education"])
    training = "".join(f'<li>{e(t)}</li>' for t in profile["training"])
    activities = "".join(f'<li><strong>{e(a["title"])}</strong><span>{e(a["text"])}</span></li>' for a in profile["activities"])

    certified_skills = [
        "Applied Aerodynamics Experience",
        "CLI-Based Aerodynamics Tool Expertise",
        "Coding Experience",
        "General Relativity & Gravitational Theory (incl. torsion)",
        "Cosmology & Inflationary Theory",
        "Holography (boundaries/branes) & related String/QFT foundations",
        "Holographic Codes / Quantum information-inspired holography",
        "Technical scientific writing & LaTeX (derivations, explanations, review)",
    ]
    cert_list = "".join(f"<li>{e(s)}</li>" for s in certified_skills)

    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>About</h1>
      <p class="lede">Computational Physicist &amp; Multiphysics Simulation Architect in Florence — uniting continuum engineering CFD/FEA, Bayesian uncertainty quantification, and perturbative field theory into verifiable commercial solvers and peer-reviewed research.</p>
    </div></section>

    <section class="band" aria-label="Research and engineering record in numbers"><div class="wrap">{metrics_band()}</div></section>

    <div class="wrap">
      <section class="section" aria-label="Profile">
        <div class="about-grid">
          <figure class="portrait"><img src="assets/portrait-about.webp" width="1122" height="1402" alt="Portrait of {e(NAME)}"></figure>
          <div class="text">{bio}
            <p>Rather than treating industrial simulation and theoretical physics as separate careers, I bring formal derivation rigor straight into production numerical software: coupled C++17 &amp; OpenFOAM solvers verified to &lt;10⁻⁸ discrete residuals, 0.05 ms POD-conserved surrogates that hold physical balance out-of-distribution, and multi-chain MCMC pipelines with calibrated 95% credible intervals.</p>
            <div class="actions">
              <a class="btn btn-primary" href="impact.html">Explore commercial impact</a>
              <a class="btn" href="work.html">Selected work</a>
              <a class="btn" href="contact.html#inquire">Describe your project</a>
            </div>
          </div>
          <dl class="now">{now}</dl>
        </div>
      </section>

      <section class="section" aria-labelledby="h-edge">
        <h2 class="section-title" id="h-edge">The Dual-Discipline Advantage</h2>
        <ul class="three-col">
          <li><h3>Exact Conservation Laws</h3><p>Theoretical field-theory precision prevents the silent unphysical drift common in unconstrained black-box neural networks—cutting surrogate energy leakage 57× vs. standard MLPs.</p></li>
          <li><h3>Production Engineering CFD &amp; FEA</h3><p>Hands-on mastery of OpenFOAM, ANSYS, COMSOL, aeroacoustics wind-tunnel testing, and Dassault Systèmes fatigue optimisation grounded in real hardware constraints.</p></li>
          <li><h3>Auditable Statistical Rigor</h3><p>Every inference study ships with cross-chain convergence checks (R-hat &le; 1.002), 50-digit arithmetic spot tests, or blind injection-recovery calibration.</p></li>
        </ul>
      </section>

      <section class="section" id="certifications" aria-labelledby="h-cert">
        <h2 class="section-title" id="h-cert">AI-Assessed Certifications &amp; Verified Skills</h2>
        <p class="funding-total"><strong>8 Verified Domains</strong> Awarded December 2026 via micro1 live technical &amp; coding evaluations</p>
        <div class="cert-gallery">
          <figure class="cert-card">
            <img src="assets/micro1-certificate.jpg" width="1024" height="663" alt="Official micro1 certification issued December 1, 2026 to Swapnil Kumar Singh, signed by CEO Ali Ansari">
            <figcaption><strong>Official AI Interview Certificate (December 1, 2026):</strong> Recognising outstanding technical performance across theoretical physics, coding, and aerodynamics assessments.</figcaption>
          </figure>
          <figure class="cert-card">
            <img src="assets/micro1-certified-skills.png" width="1024" height="518" alt="micro1 Talent Portal showing Swapnil Kumar Singh profile and 8 Certified Skills">
            <figcaption><strong>Verified Talent Portal Record (Florence, Italy):</strong> Live portal status displaying all 8 skills meeting minimum certification thresholds.</figcaption>
          </figure>
        </div>
        <ul class="cert-badges">{cert_list}</ul>
      </section>

      <section class="section" aria-labelledby="h-where">
        <h2 class="section-title" id="h-where">Appointments &amp; Engineering Leadership</h2>
        <p class="about-sub">International Research Appointments</p>
        <ul class="where">{research_roles}</ul>
        <p class="about-sub">Applied Engineering, CFD &amp; Hardware Development</p>
        <ul class="where">{eng_roles}</ul>
      </section>

      <section class="section" aria-labelledby="h-honours">
        <h2 class="section-title" id="h-honours">Honours, Fellowships &amp; Design Patent</h2>
        <ul class="honours">{honours}</ul>
      </section>

      <section class="section" aria-labelledby="h-funding">
        <h2 class="section-title" id="h-funding">Competitive Research Funding</h2>
        <p class="funding-total"><strong>₹{sum(int(''.join(c for c in f["amount"] if c.isdigit())) for f in profile["funding"]):,}</strong> (~€26k) across {len(profile["funding"])} competitive grants</p>
        <ul class="honours funding">{funding}</ul>
      </section>

      <section class="section" aria-labelledby="h-stack">
        <h2 class="section-title" id="h-stack">Technical Stack &amp; Datasets</h2>
        <dl class="skills">{stack}</dl>
      </section>

      <section class="section" aria-labelledby="h-train">
        <h2 class="section-title" id="h-train">Specialized Schools &amp; Research Networks</h2>
        <ul class="training-grid">{training}</ul>
        <p class="about-sub">Scientific Community &amp; Citizen Science</p>
        <ul class="honours">{activities}</ul>
      </section>

      <section class="section" aria-labelledby="h-edu">
        <h2 class="section-title" id="h-edu">Education</h2>
        <ul class="honours">{edu}</ul>
      </section>
    </div>
    {cta_band("Working on complex thermal hardware, CFD verification, or frontier physics AI?", "Reach out from Florence (CET) with your simulation challenge, noisy dataset, or collaboration brief.")}"""
    page("about.html", body, title=f"About | {NAME}", description=f"{NAME}, Engineer and Computational Physicist in Florence: certified in Aerodynamics, Coding, General Relativity, Cosmology, Holography and LaTeX.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    services = "".join(f'<li>{e(s["title"])}</li>' for s in consulting["services"])
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Contact</h1>
      <p class="lede">Research collaborations, engineering studies and data analysis.</p>
    </div></section>
    <div class="wrap">
      <div class="contact-grid section">
        <div class="contact-card">
          <h2>Email</h2>
          <a class="email-big" href="mailto:{EMAIL}?subject=Project%20enquiry">{EMAIL}</a>
          <div class="actions"><button class="btn btn-primary" type="button" data-copy="{EMAIL}">Copy email</button><button class="btn" type="button" data-prefill-call>Request 15-min call</button><a class="btn" href="mailto:{EMAIL}?subject=Enquiry">Email app</a></div>
          <dl class="facts">
            <div><dt>Based in</dt><dd>Florence, Italy (CET)</dd></div>
            <div><dt>Working</dt><dd>Remotely, with teams anywhere</dd></div>
            <div><dt>Response</dt><dd>Within one working day</dd></div>
          </dl>
          <h3>Profiles</h3>
          <ul class="links">{links}</ul>
        </div>
        <div>
          <form class="brief" id="inquire" data-brief data-to="{EMAIL}" data-endpoint="" aria-labelledby="brief-h" novalidate>
            <h2 class="subhead" id="brief-h">Describe your project</h2>
            <p class="brief-note">Assembles a structured draft for Gmail, Outlook, your desktop email client, or clipboard copy.</p>
            <div class="brief-grid">
              <label>Name / company<input name="name" type="text" autocomplete="organization" required></label>
              <label>Work email<input name="email" type="email" autocomplete="email" required></label>
              <label>Project area<select name="type" required>
                <option value="">Select</option>
                <option>Simulation study (CFD, thermal, structural)</option>
                <option>Bayesian modelling or data analysis</option>
                <option>Scientific machine learning</option>
                <option>AI evaluation and benchmark authoring</option>
                <option>Technical review</option>
                <option>Research collaboration</option>
                <option>Other</option>
              </select></label>
              <label>Timeline<select name="timeline">
                <option value="">Select</option>
                <option>Within 2 weeks</option>
                <option>2–4 weeks</option>
                <option>1–3 months</option>
                <option>Longer or ongoing</option>
                <option>Not fixed</option>
              </select></label>
              <label>NDA required?<select name="nda">
                <option value="">Select</option>
                <option>Yes</option>
                <option>No</option>
                <option>To discuss</option>
              </select></label>
              <label class="wide">Brief summary<textarea name="summary" rows="6" required placeholder="The question, the data or models you already have, and the decision that depends on the answer."></textarea></label>
            </div>
            <div class="actions">
              <button class="btn btn-primary" type="submit" data-via="gmail">Open in Gmail</button>
              <button class="btn" type="submit" data-via="outlook">Open in Outlook</button>
              <button class="btn" type="submit" data-via="mail">Email app</button>
              <button class="btn" type="submit" data-via="copy">Copy brief</button>
            </div>
            <p class="brief-status" data-brief-status aria-live="polite"></p>
          </form>
          <h2 class="subhead">What to include</h2>
          <ol class="steps">
            <li>The question you need answered, and the decision that depends on it.</li>
            <li>What already exists: drawings, CAD, data, earlier simulations or papers.</li>
            <li>Your timeline, and any fixed dates.</li>
            <li>Constraints such as software your team uses or confidentiality requirements.</li>
          </ol>
          <h2 class="subhead">Services</h2>
          <ul class="ticks">{services}</ul>
          <h2 class="subhead">How a project runs</h2>
          <ol class="process process-compact">{''.join(f'<li><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>' for x in consulting["process"])}</ol>
        </div>
      </div>
    </div>"""
    contact_ld = '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ContactPage", "name": f"Contact | {NAME}", "url": SITE + "contact.html", "mainEntity": {"@id": SITE + "#person"}}, ensure_ascii=False) + "</script>"
    page("contact.html", body, title=f"Contact | {NAME}", description="Contact Swapnil Kumar Singh about simulation, inference, scientific machine learning or physics expertise for your team.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>' + ld_graph() + contact_ld)

def build_lab():
    def slider(name, label, lo, hi, step, val):
        return f'<label class="fig-slider">{label} <output data-val="{name}"></output><input type="range" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Interactive lab</h1>
      <p class="lede">Numerical models that run in your browser: a string-theory potential from a recent paper, a heat-conduction solver checked against its exact solution, and a Bayesian sampler checked against its analytic posterior.</p>
      <ul class="toc"><li><a href="#kahler">The Kähler stability wall</a></li><li><a href="#heat">Heat conduction and convergence</a></li><li><a href="#bayes">Bayesian inference with MCMC</a></li><li><a href="index.html#tab-powers">Powers-of-Ten zoom</a></li><li><a href="index.html#tab-ood">OOD Torture Test</a></li><li><a href="quantum-worlds.html">Quantum worlds: QM to QG</a></li></ul>
    </div></section>
    <div class="wrap">
      <section class="section lab-demo" id="kahler" aria-labelledby="h-kahler">
        <div class="section-head"><h2 class="section-title" id="h-kahler">The Kähler stability wall</h2><a class="text-link" href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491</a></div>
        <p class="lab-lede">Vary the uplift and watch the volume minimum and its barrier converge at the critical point, where the effective theory stops being valid.</p>
        <div class="lab-frame">
          <iframe title="The Kähler stability wall: interactive model" src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
          <div class="lab-frame-bar"><span>The reduced potential of the paper, explored in 3D.</span><a href="research/kahler-stability-wall/">Open in its own tab</a></div>
        </div>
        <div class="movements">
          <article><h3>The boundary</h3><p>The positive-tension stability wall is found analytically, at the saddle-node point where the Kähler minimum merges with its decompactification barrier.</p></article>
          <article><h3>Where the effective theory breaks</h3><p>Near the wall the modulus mass and barrier height scale critically. A Schur-complement test shows when integrating out the volume stops being justified.</p></article>
          <article><h3>Flux filters</h3><p>Throat, tadpole, conifold, normalisation and mass-matrix conditions restrict candidate compact realisations. They are necessary, not sufficient: no compact vacuum is claimed.</p></article>
        </div>
      </section>

      <section class="section lab-demo" id="heat" data-lab="heat" aria-labelledby="h-heat">
        <div class="section-head"><h2 class="section-title" id="h-heat">Heat conduction and convergence</h2></div>
        <p class="lab-lede">The heat equation u<sub>t</sub> = u<sub>xx</sub> on a rod with fixed ends, solved with explicit finite differences and compared with the exact solution e<sup>−π²t</sup> sin πx. Refine the grid to see second-order convergence; push the Fourier number past ½ to see the scheme lose stability.</p>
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
          <p class="fig-cap"><b>Computed live in your browser.</b> Forward-time, centred-space scheme. The same verification, exact or manufactured solutions with measured convergence order, is applied to production CFD and thermal models before their results are used.</p>
        </div>
      </section>

      <section class="section lab-demo" id="bayes" data-lab="bayes" aria-labelledby="h-bayes">
        <div class="section-head"><h2 class="section-title" id="h-bayes">Bayesian inference with MCMC</h2></div>
        <p class="lab-lede">A straight line fitted to noisy data with a Metropolis sampler: 20,000 steps, run in your browser. Because the model is linear, the exact posterior is known, so the sampler can be checked against it.</p>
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
              <div><dt>Distance from the true slope 1.2</dt><dd data-out="pull">—</dd></div>
              <div><dt>Acceptance rate</dt><dd data-out="acc">—</dd></div>
            </dl>
          </div>
          <p class="fig-cap"><b>Computed live on synthetic data.</b> Flat priors and known noise. The same checks, a sampler compared with a known answer and injections with known truths, are used in the full-covariance supernova and JWST analyses on the work pages.</p>
        </div>
      </section>
    </div>"""
    page("lab.html", body, title=f"Interactive lab | {NAME}",
         description="Numerical models in the browser: the Kähler stability wall, a heat-conduction solver with measured convergence, and a Bayesian MCMC sampler checked against its exact posterior.",
         active="research", og_image="research/kahler-stability-wall/og-cover.png",
         extra='\n  <script defer src="assets/v3/lab.js?v=' + v("assets/v3/lab.js") + '"></script>')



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


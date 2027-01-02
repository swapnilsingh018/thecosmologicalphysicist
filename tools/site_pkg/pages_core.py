from .common import *
from .common import _ld_person, _ld_service, _ld_article, _quantum_portal_bar
from .pages_essays import ESSAYS, ood_torture_block
from .pages_research_notes import latest_research_strip_html

def build_home():
    top_honours = profile["honours"][:4]
    recog_rows = "".join(
        f'<li><div><strong>{e(h["title"])}</strong><span>{e(h["org"])} ({e(h["year"])})</span></div></li>'
        for h in top_honours
    )
    affil_list = " · ".join(["NAOJ", "Sapienza", "ENEA", "NTHU", "University of Warsaw", "Dassault Systèmes", "University of Florence"])
    div_home_cards = "".join(
        f'<li><a class="flagship-div-card" href="lab.html#div-{e(d["id"])}">'
        f'<span class="flagship-div-stage">'
        f'<img src="{e(d["logo"])}" alt="{e(d["name"])} 3D emblem" width="160" height="160" decoding="async"/>'
        f'<small>Div {e(d["code"])}</small>'
        f'</span>'
        f'<span class="flagship-div-body">'
        f'<strong>{e(d["name"])}</strong>'
        f'<span class="flagship-div-ind">{e(d["industry"])}</span>'
        f'</span>'
        f'</a></li>'
        for d in DIVISIONS
    )

    body = f"""
    <section class="cinema-hero" aria-labelledby="hero-h">
      <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
      <div class="wrap">
        <div class="cinema-hero-copy">
          <h1 class="hero-name" id="hero-h">{e(NAME)}</h1>
          <p class="hero-role-sub">Computational Physicist &amp; Multiphysics Engineer</p>
          <p class="lede">Cosmology, multiphysics solvers, and verifiable scientific AI.</p>
          <div class="actions">
            <a class="btn btn-primary" href="research.html">All Research &amp; Papers</a>
            <a class="btn" href="lab.html">Periastra Labs</a>
            <a class="btn" href="contact.html?area=Physics-Constrained%20Surrogate%20%26%20Digital%20Twin%20(3%E2%80%936%20wks)&amp;timeline=Immediate%20(within%202%20weeks)#inquire">Hire / Scope a Sprint</a>
          </div>
          <p class="cinema-hero-status"><strong>Florence, Italy</strong></p>
        </div>
      </div>
      <a class="cinema-scroll-cue" href="#pillars">↓ Research Pillars &amp; Live Verification</a>
    </section>

    <section class="band" aria-label="Verified research record, institutional affiliations, and Periastra Labs flagship systems">
      <div class="wrap">
        {metrics_band()}
        <div class="proof-affil"><strong>Institutional Record</strong><span>{e(affil_list)}</span></div>
        <div class="flagship-strip" aria-labelledby="flagship-h">
          <div class="flagship-strip-head">
            <div>
              <span class="flagship-eyebrow">Periastra Labs · Production Engines</span>
              <h2 id="flagship-h">Verified Scientific AI &amp; Conservation Infrastructure</h2>
            </div>
            <div class="actions" style="margin-top:0">
              <a class="btn btn-primary" href="studio.html">Open Periastra Studio IDE →</a>
              <a class="btn" href="workbench.html">{workbench_tool_count()} Offline Tools</a>
              <a class="btn" href="diligence.html">Technical Verification Dossier</a>
              <a class="btn" href="services.html#flagship-engines">Hire / Scope a Sprint</a>
            </div>
          </div>
          <ul class="flagship-grid is-4">
            <li>
              <a class="flagship-item" href="traceproof.html">
                <span class="flagship-meta">Periastra Atlas · Commercial v3.0 · PCB OS</span>
                <span class="flagship-title-row"><strong>Periastra TraceProof</strong><span class="flagship-arrow" aria-hidden="true">→</span></span>
                <span class="flagship-desc">3D multi-layer PCB digital twin, return-path EMI, AC PDN with ngspice-47, causal S21/TDR/Eye &amp; constant-free Prager-Synge Gen-3 certifier.</span>
                <span class="flagship-stat"><b>0.9 s</b> HackRF One · <b>+50 dB</b> auto-fix · <b>43.3&times;</b> Gen-3 speedup</span>
              </a>
            </li>
            <li>
              <a class="flagship-item" href="coolops.html">
                <span class="flagship-meta">Periastra Atlas · Commercial v3.0 · Liquid-Cooling OS</span>
                <span class="flagship-title-row"><strong>Periastra CoolOps</strong><span class="flagship-arrow" aria-hidden="true">→</span></span>
                <span class="flagship-desc">9-domain liquid-cooling digital twin, 3D hall workstation, Slurm/K8s admission &amp; fail-closed Modbus-TCP/Redfish OT interlock.</span>
                <span class="flagship-stat"><b>0 / 35,040</b> EU ERA5 hrs · <b>0 / 2,000</b> false-safe · <b>0.338 ms</b> rollback</span>
              </a>
            </li>
            <li>
              <a class="flagship-item" href="phyx-verifier.html">
                <span class="flagship-meta">Periastra Aether · Enterprise v3.0 · 9-World RLVR OS</span>
                <span class="flagship-title-row"><strong>Periastra PhyX-Verifier</strong><span class="flagship-arrow" aria-hidden="true">→</span></span>
                <span class="flagship-desc">9 dual-solver physical-law worlds catching 100 percent of reward hackers in GRPO and TRL scientific post-training.</span>
                <span class="flagship-stat"><b>9 / 9</b> hackers caught · <b>14 / 14</b> diligence gates · <b>1,866 ms</b></span>
              </a>
            </li>
            <li>
              <a class="flagship-item" href="gridproof.html">
                <span class="flagship-meta">Periastra Helios · Enterprise v7.0 · Grid-to-Silicon EMT OS</span>
                <span class="flagship-title-row"><strong>Periastra GridProof</strong><span class="flagship-arrow" aria-hidden="true">→</span></span>
                <span class="flagship-desc">345 kV IEEE 118-Bus EMT, 800VDC FDTD busway &amp; 300 MW AI rack load-step certification with Apple Metal GPU screening.</span>
                <span class="flagship-stat"><b>343k /s</b> Metal sweeps · <b>0.0027%</b> ngspice parity · <b>47 / 47</b> pass</span>
              </a>
            </li>
          </ul>
          <div class="flagship-divisions" aria-label="Periastra Labs six industry divisions">
            <div class="flagship-div-head">
              <span class="flagship-div-label">
                <img src="assets/periastra-suite/periastra-emblem-3d.jpg" alt="Periastra Labs 3D emblem" width="28" height="28" decoding="async"/>
                <span>Periastra Labs · Six Specialized Industry Divisions</span>
              </span>
              <a class="text-link" href="lab.html#divisions">Explore all 6 divisions &amp; software →</a>
            </div>
            <ul class="flagship-div-grid">{div_home_cards}</ul>
          </div>
          {engagement_trust_strip()}
        </div>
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
        '\n  <script defer src="assets/blackhole-gateway-v3.js?v=' + v("assets/blackhole-gateway-v3.js") + '"></script>'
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
        <a class="btn btn-primary" href="#flagship-engines">Enterprise Software &amp; Adapters</a>
        <a class="btn" href="#architecture-matrix">Architecture Comparison Matrix</a>
        <a class="btn" href="#roi-calc">Simulation ROI calculator</a>
        <a class="btn" href="impact.html">Research to profit impact</a>
        <button class="btn" type="button" onclick="window.print()">Print 2-page Capabilities Brief (PDF)</button>
      </div>
      <ul class="toc">{toc}</ul>
    </div></section>
    <div class="wrap">
      <section class="section" id="flagship-engines" aria-labelledby="h-engines">
        <div class="section-head"><h2 class="section-title" id="h-engines">Periastra Labs Production Software &amp; Custom Enterprise Adapters</h2><a class="text-link" href="lab.html">Explore Periastra Labs →</a></div>
        <p style="color:var(--ink-2);max-width:74ch;margin:-.35rem 0 1.35rem">Beyond standalone consulting, Periastra Labs ships open-source, zero-dependency verification and physics-neural engines. Hire me to wrap your proprietary OpenFOAM, ANSYS, COMSOL, or scientific AI post-training stack inside these conserved architectures—fully on-premise with SHA-256 provenance ledgers.</p>
        <ul class="three-col">
          <li style="display:flex;flex-direction:column;justify-content:space-between;gap:.85rem">
            <div>
              <p style="font-family:var(--font-mono);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#d49b54;margin:0 0 .35rem">Certified Hybrid PNN · Apache-2.0</p>
              <h3 style="margin:0 0 .45rem">Periastra PNN Custom Surrogate Sprint</h3>
              <p style="margin:0 0 .7rem">Wrap slow CFD/FEA/thermal solvers inside differentiable First-Law projection (&Pi;<sub>FVM</sub>), split-conformal error bounds, and automatic exact fallback. Verified at <strong>0 / 200</strong> unsafe false clearances (vs 43 / 200 for Soft-PINNs) and <strong>7.60&times;10<sup>&minus;15</sup></strong> max conservation error.</p>
            </div>
            <div class="actions" style="margin:0">
              <a class="btn btn-primary" href="contact.html?area=Scientific%20ML%20and%20certified%20surrogates&amp;summary=Custom%20Periastra%20PNN%20certified%20surrogate%20adapter%20for%20our%20simulation%20solver.#inquire">Scope PNN Adapter →</a>
              <a class="btn" href="pnn.html">Live Workbench</a>
            </div>
          </li>
          <li style="display:flex;flex-direction:column;justify-content:space-between;gap:.85rem">
            <div>
              <p style="font-family:var(--font-mono);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#d49b54;margin:0 0 .35rem">AI Post-Training RLVR · Live on PyPI</p>
              <h3 style="margin:0 0 .45rem">Periastra RLVR Custom Verifier Environments</h3>
              <p style="margin:0 0 .7rem">Bespoke parametrically infinite physics &amp; engineering RLVR environments for HuggingFace TRL GRPO and Prime Intellect post-training. Verified at <strong>0 / 190 (0.0%)</strong> red-team reward-hack rate vs <strong>114 / 190 (60.0%)</strong> fooling naive graders.</p>
            </div>
            <div class="actions" style="margin:0">
              <a class="btn btn-primary" href="contact.html?area=AI%20RLVR%20physics%20verifiers&amp;summary=Custom%20anti-gaming%20physics%20RLVR%20environments%20for%20GRPO%20post-training.#inquire">Scope RLVR Suite →</a>
              <a class="btn" href="rlvr.html">RLVR Studio</a>
            </div>
          </li>
          <li style="display:flex;flex-direction:column;justify-content:space-between;gap:.85rem">
            <div>
              <p style="font-family:var(--font-mono);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#d49b54;margin:0 0 .35rem">Conservation Runtime · 646 Verified Cases</p>
              <h3 style="margin:0 0 .45rem">Periastra Guard Runtime Integration</h3>
              <p style="margin:0 0 .7rem">Drop-in double-precision conservation projectors (2D MAC curl <strong>2.7&times;10<sup>&minus;17</sup></strong>, Dykstra Debye enthalpy) and OOD escalation gates protecting your existing PyTorch / neural-operator deployments in production.</p>
            </div>
            <div class="actions" style="margin:0">
              <a class="btn btn-primary" href="contact.html?area=Conservation-law%20ML%20runtime&amp;summary=Integrating%20Periastra%20Guard%20conservation%20projection%20into%20our%20production%20ML%20pipeline.#inquire">Scope Integration →</a>
              <a class="btn" href="lawbench.html">Open LawBench</a>
            </div>
          </li>
        </ul>
      </section>
      <section class="section" id="architecture-matrix" aria-labelledby="h-matrix">
        <div class="section-head">
          <h2 class="section-title" id="h-matrix">Buyer Architecture Decision Matrix &amp; Sprint Scopes</h2>
          <a class="text-link" href="contact.html#inquire">Open Scoping Intake →</a>
        </div>
        <p class="arch-matrix-lede">Compare open-source Periastra software stacks and fixed-scope engineering sprints by verification standard, deliverables, and deployment footprint—then launch a pre-filled scoping brief in one click.</p>
        <div class="arch-matrix-bar">
          <div class="chips" role="group" aria-label="Filter Periastra architecture and advisory tracks" data-arch-filter>
            <button type="button" class="chip" data-arch-cat="all" aria-pressed="true">All Tracks (5)</button>
            <button type="button" class="chip" data-arch-cat="thermal" aria-pressed="false">Datacenter &amp; Thermal</button>
            <button type="button" class="chip" data-arch-cat="sciml" aria-pressed="false">SciML Surrogates</button>
            <button type="button" class="chip" data-arch-cat="rlvr" aria-pressed="false">AI Post-Training RLVR</button>
            <button type="button" class="chip" data-arch-cat="audit" aria-pressed="false">CFD, FEA &amp; Bayesian Verification</button>
          </div>
          <p class="arch-matrix-status" data-arch-status aria-live="polite">Showing all 5 production tracks &amp; sprint scopes</p>
        </div>
        <div class="arch-matrix-wrap">
          <table class="arch-matrix" data-arch-matrix>
            <thead>
              <tr>
                <th scope="col">Track &amp; License</th>
                <th scope="col">Primary Buyer Problem</th>
                <th scope="col">Verified Deliverables</th>
                <th scope="col">Verification Standard</th>
                <th scope="col">Deployment &amp; Stack</th>
                <th scope="col">Scope &amp; Action</th>
              </tr>
            </thead>
            <tbody>
              <tr data-cats="thermal">
                <td data-label="Track &amp; License">
                  <span class="arch-kicker">Commercial v3.0 · Proprietary · Patent Pending</span>
                  <strong><a href="coolops.html">Periastra CoolOps</a></strong>
                </td>
                <td data-label="Primary Buyer Problem">120–140 kW NVIDIA MGX liquid-cooled AI halls needing deterministic thermal-hydraulic safety and 40%+ cooling energy reduction</td>
                <td data-label="Verified Deliverables">5-page interactive operations workstation, 9-domain multiphysics engine, isolated Modbus-TCP/Redfish OT stack &amp; SQLite WAL ledger (<code>physical_facility_validated: false</code>)</td>
                <td data-label="Verification Standard"><strong>0 / 35,040</strong> EU ERA5 breaches (4 hubs), <strong>0 / 2,000</strong> false-safe CBF admissions, <strong>0.0116%</strong> 2D FVM GCI, <strong>0.338 ms</strong> readback rollback</td>
                <td data-label="Deployment &amp; Stack">Isolated OT Linux/macOS jumpbox, zero third-party deps, Vertiv/CoolIT/Motivair/Redfish</td>
                <td data-label="Scope &amp; Action">
                  <span class="arch-tier">14-Day Zero-Write Shadow Pilot · Mutual NDA</span>
                  <div class="actions"><a class="btn btn-primary" href="coolops/deployment.html#pilot-request">Schedule Shadow Pilot →</a><a class="btn" href="coolops.html#terminal-stage">5-Pillar Proof</a></div>
                </td>
              </tr>
              <tr data-cats="sciml thermal">
                <td data-label="Track &amp; License">
                  <span class="arch-kicker">Certified PNN · Apache-2.0</span>
                  <strong><a href="pnn.html">Periastra PNN</a></strong>
                </td>
                <td data-label="Primary Buyer Problem">Slow 3D CFD/FEA/thermal queues replaced with conservation-guaranteed sub-ms surrogates</td>
                <td data-label="Verified Deliverables">Custom OpenFOAM/ANSYS/C++17 adapter, differentiable First-Law projection (<code>&Pi;<sub>FVM</sub></code>), conformal error bands &amp; exact FVM fallback</td>
                <td data-label="Verification Standard"><strong>0 / 200</strong> unsafe false clearances (vs 43 / 200 Soft-PINNs), <code>7.60&times;10<sup>&minus;15</sup></code> max conservation error</td>
                <td data-label="Deployment &amp; Stack">PyTorch / JAX wrapper + on-prem solver bridge</td>
                <td data-label="Scope &amp; Action">
                  <span class="arch-tier">3–6 Wks · Scoped per brief</span>
                  <div class="actions"><a class="btn btn-primary" href="contact.html?preset=pnn#inquire">Scope PNN →</a><a class="btn" href="pnn.html">Workbench</a></div>
                </td>
              </tr>
              <tr data-cats="rlvr">
                <td data-label="Track &amp; License">
                  <span class="arch-kicker">PyPI Live · periastra-rlvr</span>
                  <strong><a href="rlvr.html">Periastra RLVR</a></strong>
                </td>
                <td data-label="Primary Buyer Problem">Reward hacking, hardcoded returns &amp; physical drift in scientific AI post-training</td>
                <td data-label="Verified Deliverables">Parametrically infinite physics environments + 5-gate verifier (<code>AST</code>, <code>python -I</code>, Conservation Zero, Physical IPT, SHA-256 receipt)</td>
                <td data-label="Verification Standard"><strong>0 / 190 (0.0%)</strong> red-team cheat pass rate vs <code>114 / 190 (60.0%)</code> fooling naive graders</td>
                <td data-label="Deployment &amp; Stack"><code>pip install periastra-rlvr</code>, TRL GRPO, Prime <code>verifiers.v1</code>, HTTP worker</td>
                <td data-label="Scope &amp; Action">
                  <span class="arch-tier">Milestone / Retainer · Scoped per brief</span>
                  <div class="actions"><a class="btn btn-primary" href="contact.html?preset=rlvr#inquire">Scope RLVR →</a><a class="btn" href="rlvr.html">Studio</a></div>
                </td>
              </tr>
              <tr data-cats="sciml thermal">
                <td data-label="Track &amp; License">
                  <span class="arch-kicker">Runtime Guard · 646 Runs</span>
                  <strong><a href="lawbench.html">Periastra Guard</a></strong>
                </td>
                <td data-label="Primary Buyer Problem">Production ML / neural operators drifting across continuity, curl, or energy conservation</td>
                <td data-label="Verified Deliverables">Double-precision 2D/3D MAC curl &amp; Dykstra Debye enthalpy projectors + Mahalanobis OOD escalation gate + cryptographic receipts</td>
                <td data-label="Verification Standard"><strong>646</strong> FVM runs verified, <code>2.7&times;10<sup>&minus;17</sup></code> MAC curl residual, <code>1.26&times;10<sup>&minus;13</sup>%</code> max thermal leak</td>
                <td data-label="Deployment &amp; Stack">Zero-dep Python, PyTorch/JAX hook, CLI &amp; OpenFOAM CI sidecar</td>
                <td data-label="Scope &amp; Action">
                  <span class="arch-tier">2–4 Wks · Scoped per brief</span>
                  <div class="actions"><a class="btn btn-primary" href="contact.html?preset=guard#inquire">Scope Guard →</a><a class="btn" href="lawbench.html">LawBench</a></div>
                </td>
              </tr>
              <tr data-cats="audit thermal">
                <td data-label="Track &amp; License">
                  <span class="arch-kicker">Advisory · 100% Client IP</span>
                  <strong><a href="work.html">CFD, FEA &amp; Bayesian Verification</a></strong>
                </td>
                <td data-label="Primary Buyer Problem">Solver divergence, unvalidated CHT/turbulence setups, or noisy test-rig sensor calibration</td>
                <td data-label="Verified Deliverables">3-grid Richardson GCI proof, boundary/turbulence patches, PyMC/emcee/Cobaya MCMC pipeline &amp; engineering risk report</td>
                <td data-label="Verification Standard">Cross-chain <strong>R-hat &le; 1.002</strong>, blind injection-recovery (<code>95%</code> credible coverage), analytical checks</td>
                <td data-label="Deployment &amp; Stack">OpenFOAM, ANSYS Fluent/Mechanical, COMSOL, C++17, Python MCMC</td>
                <td data-label="Scope &amp; Action">
                  <span class="arch-tier">1–2 Wks · Scoped per brief</span>
                  <div class="actions"><a class="btn btn-primary" href="contact.html?preset=audit#inquire">Scope Verification →</a><a class="btn" href="work.html">Case Studies</a></div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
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
      <div class="actions" style="margin-top:1.25rem">
        <a class="btn btn-primary" href="services.html#flagship-engines">Periastra Software &amp; Adapters</a>
        <a class="btn" href="impact.html#case-matrix">Commercial Impact Matrix</a>
        <a class="btn" href="contact.html?preset=audit&amp;summary=Reviewing%20case%20studies%20and%20scoping%20a%20simulation%2C%20surrogate%2C%20or%20Bayesian%20engagement.#inquire">Scope Similar Work</a>
      </div>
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
    <div class="wrap">
      <div class="work-engines-bar" aria-label="Periastra Labs production software">
        <div class="work-engines-copy">
          <strong>Periastra Labs · Production Engines</strong>
          <span>These research and solver validations directly power our open-source and enterprise engineering stack.</span>
        </div>
        <div class="work-engines-links">
          <a href="pnn.html">Periastra PNN →</a>
          <a href="rlvr.html">Periastra RLVR →</a>
          <a href="lawbench.html">Periastra Guard →</a>
          <a href="coolops.html">Periastra CoolOps →</a>
        </div>
      </div>
      {constellation_block()}{groups}
    </div>
    {cta_band()}
"""
    page("work.html", body, title=f"Work: case studies | {NAME}", description="Case studies in simulation, engineering analysis, Bayesian inference and theoretical physics.", active="work",
         extra='\n  <script defer src="assets/v3/constellation.js?v=' + v("assets/v3/constellation.js") + '"></script>' + ld_graph(service=True))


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


def _project_engine_bridge(p):
    slug = p["slug"]
    kind = p.get("kind")
    if slug == "thermal-digital-twin":
        return {
            "kicker": "Production Software Lineage · Periastra PNN, Guard & CoolOps",
            "title": "Deployed as Periastra PNN, Periastra Guard & Periastra CoolOps",
            "desc": "This C++17 / OpenFOAM / POD digital twin forms the empirical baseline for Periastra PNN (0 / 200 unsafe clears), Periastra Guard (646 FVM runs), and Periastra CoolOps.",
            "links": [
                ("../pnn.html", "Periastra PNN Workbench →"),
                ("../lawbench.html", "Periastra Guard & LawBench →"),
                ("../coolops.html", "Periastra CoolOps Control Room →"),
                ("../impact.html#case-matrix", "Commercial Case Matrix →"),
            ],
            "cta_label": "Scope PNN / Thermal Twin Sprint",
            "cta_href": "../contact.html?preset=pnn&area=Physics-Constrained%20Surrogate%20%26%20Digital%20Twin%20(3%E2%80%936%20wks)&summary=Scoping%20a%20conserved%20thermal%20digital%20twin%20or%20Periastra%20PNN%20surrogate%20sprint.#inquire",
        }
    if slug in ("battery-thermal-management",):
        return {
            "kicker": "Related Periastra Engines · EV Thermal & RLVR",
            "title": "Accelerated with Periastra PNN & Verified by Periastra RLVR",
            "desc": "Battery electro-thermal coupled CHT and 4C SEI thermal-runaway constraints map directly into Periastra PNN certified surrogates and the Periastra RLVR battery environment.",
            "links": [
                ("../pnn.html", "Periastra PNN Workbench →"),
                ("../rlvr.html", "Periastra RLVR Studio →"),
                ("../services.html#roi-calc", "Simulation ROI Estimator →"),
            ],
            "cta_label": "Scope Battery Thermal Sprint",
            "cta_href": "../contact.html?preset=pnn&area=Physics-Constrained%20Surrogate%20%26%20Digital%20Twin%20(3%E2%80%936%20wks)&summary=Scoping%20high-power%20battery%20thermal%20management%20CFD%20or%20Periastra%20PNN%20surrogate.#inquire",
        }
    if slug in ("satellite-servicing", "deep-space-power"):
        return {
            "kicker": "Related Periastra Engines · Orbital & Aerospace Verification",
            "title": "Connected to Periastra RLVR Symplectic & Kepler Verifiers",
            "desc": "Multi-impulse orbital transfer and spacecraft energy budgets share first-principles symplectic and conservation invariants with the Periastra RLVR orbital environments.",
            "links": [
                ("../rlvr.html", "Periastra RLVR Studio →"),
                ("../services.html#simulation", "Simulation & Verification Advisory →"),
                ("../impact.html#case-matrix", "Commercial Case Matrix →"),
            ],
            "cta_label": "Scope Aerospace / RLVR Work",
            "cta_href": "../contact.html?preset=audit&area=Solver%2C%20Mesh%20%26%20Multiphysics%20Verification%20(1%E2%80%932%20wks)&summary=Scoping%20aerospace%20simulation%2C%20trajectory%20verification%2C%20or%20RLVR%20environments.#inquire",
        }
    if kind == "engineering":
        return {
            "kicker": "Applied CFD, FEA & Multiphysics Advisory",
            "title": "Turn Solver Verification into Production Margin",
            "desc": "Pair Richardson GCI mesh independence and experimental/FEA validation with Periastra Guard conservation runtimes or custom OpenFOAM/ANSYS verification sprints.",
            "links": [
                ("../services.html#simulation", "CFD / FEA Verification Services →"),
                ("../services.html#roi-calc", "Simulation ROI Estimator →"),
                ("../lawbench.html", "Periastra Guard Runtime →"),
            ],
            "cta_label": "Scope CFD / FEA Verification",
            "cta_href": "../contact.html?preset=audit&area=Solver%2C%20Mesh%20%26%20Multiphysics%20Verification%20(1%E2%80%932%20wks)&summary=Scoping%20a%201-2%20week%20CFD%2C%20thermal%2C%20or%20FEA%20verification%20audit.#inquire",
        }
    if kind == "data":
        return {
            "kicker": "Related Periastra Engines · Bayesian UQ & Scientific ML",
            "title": "Calibration, Out-of-Field Generalization & Trust Gates",
            "desc": "Out-of-field ML validation and multi-chain Bayesian inference methods translate directly to industrial fault inversion, conformal trust gating, and Periastra RLVR UQ verifiers.",
            "links": [
                ("../rlvr.html", "Periastra RLVR (Bayesian UQ) →"),
                ("../impact.html#live-uq", "Live Bayesian MCMC Twin →"),
                ("../services.html#inference", "Bayesian Inference Advisory →"),
            ],
            "cta_label": "Scope Bayesian / ML Pipeline",
            "cta_href": "../contact.html?preset=research&area=Bayesian%20Inference%20%2F%20Uncertainty%20Quantification&summary=Scoping%20Bayesian%20inference%2C%20uncertainty%20quantification%2C%20or%20out-of-field%20ML%20validation.#inquire",
        }
    return {
        "kicker": "Related Periastra Systems · Theoretical Physics & RLVR Evals",
        "title": "Analytical Derivation Rigor & Physics AI Verifiers",
        "desc": "Stability-wall analysis, arbitrary-precision checks, and covariant perturbation pipelines inform Periastra RLVR verifiers and Quantum Worlds interactive monographs.",
        "links": [
            ("../rlvr.html", "Periastra RLVR Studio →"),
            ("../quantum-worlds.html", "Quantum Worlds Monograph →"),
            ("../impact.html#frontier-evals", "Scientific AI Physics Evals →"),
        ],
        "cta_label": "Propose Research / Eval Suite",
        "cta_href": "../contact.html?preset=research&area=Academic%20Research%20Collaboration%20%2F%20Seminar&summary=Proposing%20a%20theoretical%20physics%20collaboration%20or%20physics%20AI%20evaluation%20suite.#inquire",
    }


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
        method_tags = "".join(f"<li>{e(m)}</li>" for m in p.get("methods", []))
        exec_box = ""
        if p.get("headline") or method_tags:
            exec_box = (
                '<div class="case-exec-box" aria-label="Executive takeaway and methodology">'
                '<span class="case-exec-kicker">Executive Takeaway &amp; Methodology</span>'
                + (f'<p>{e(p["headline"])}</p>' if p.get("headline") else "")
                + (f'<ul class="tags">{method_tags}</ul>' if method_tags else "")
                + "</div>"
            )
        bridge = _project_engine_bridge(p)
        bridge_links = "".join(f'<a href="{e(href)}">{e(lbl)}</a>' for href, lbl in bridge["links"])
        bridge_box = f"""
          <aside class="case-engine-box" aria-labelledby="h-bridge-{e(p['slug'])}">
            <span class="case-exec-kicker">{e(bridge['kicker'])}</span>
            <h3 id="h-bridge-{e(p['slug'])}">{e(bridge['title'])}</h3>
            <p>{e(bridge['desc'])}</p>
            <div class="case-engine-links">{bridge_links}</div>
            <div class="actions" style="margin-top:0">
              <a class="btn btn-primary" href="{e(bridge['cta_href'])}">{e(bridge['cta_label'])}</a>
              <a class="btn" href="../work.html">All Case Studies</a>
            </div>
          </aside>"""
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
          {exec_box}
          <h2 class="subhead" id="problem">Physical Problem &amp; Overview</h2>
          <p class="big">{e(p['summary'])}</p>
          {f'<h2 class="subhead" id="approach">Governing Equations &amp; Solver Approach</h2><ol class="steps">{steps}</ol>' if steps else ''}
          <div id="outputs">{outputs}</div>
          {bridge_box}
          <nav class="project-nav" aria-label="Next case study"><span></span><a class="next" href="{nxt['slug']}.html"><span>Next case study</span><strong>{e(nxt['title'])}</strong></a></nav>
        </div>
        <aside class="margin">
          <ul class="case-toc" aria-label="Case study sections">
            <li><a href="#problem">Physical Problem</a></li>
            {'<li><a href="#approach">Equations &amp; Approach</a></li>' if steps else ''}
            {'<li><a href="#outputs">Validation &amp; Outputs</a></li>' if outputs else ''}
            <li><a href="#h-bridge-{e(p['slug'])}">Periastra Systems &amp; Scope</a></li>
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
            graph_items.append({"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": p["title"], "description": p["question"],
                                "codeRepository": p["repo"], "programmingLanguage": ["C++", "Python", "JavaScript"],
                                "author": {"@id": SITE + "#person"}})
        crumbs = "".join('\n  <script type="application/ld+json">' + json.dumps(g, ensure_ascii=False) + "</script>" for g in graph_items)
        og_img = "assets/og-thermal-twin.png" if p["slug"] == "thermal-digital-twin" else None
        page(f"projects/{p['slug']}.html", body, title=f"{p['title']} | {NAME}", description=p["question"], active="work", og_image=og_img, extra=extra + crumbs)


def build_research():
    arts, pre, rev, talks = pubs["articles"], pubs["preprints"], pubs["in_review"], pubs["talks"]
    n1 = len(arts)

    TIER_MAP = {
        "inflation-act-desi": ("peer", "Peer-reviewed"),
        "pbh-sigw-bounce": ("peer", "Peer-reviewed"),
        "quantum-phase-space": ("peer", "Peer-reviewed"),
        "emergent-ft-gravity": ("peer", "Peer-reviewed"),
        "satellite-servicing": ("peer", "Peer-reviewed"),
        "kahler-stability-wall": ("preprint", "arXiv preprint"),
        "recollapse": ("preprint", "Preprint / MCMC"),
        "spacetime-foundations": ("preprint", "Theory note"),
        "running-hubble": ("data", "Observational / data"),
        "little-red-dots": ("data", "Observational / ML"),
        "wave-dark-matter": ("data", "Observational / data"),
        "frb-lensing": ("data", "Observational / data"),
        "superluminous-supernovae": ("data", "Observational / data"),
        "qatar-1b": ("data", "Observational / data"),
        "solar-radio-plasma": ("data", "Observational / data"),
        "asteroid-search": ("data", "Observational / data"),
        "bio-inspired-aeroacoustics": ("exp", "Experimental / lab"),
        "orthotic-systems": ("exp", "Industry / lab"),
        "battery-thermal-management": ("exp", "Experimental / lab"),
        "ammonia-hydrogen-combustion": ("exp", "Engineering / CFD"),
        "deep-space-power": ("exp", "Engineering / sys"),
        "thermal-digital-twin": ("solver", "Computational solver"),
        "quantum-cfd-ml": ("solver", "Computational solver"),
        "fusion-mhd-ml": ("solver", "Computational solver"),
        "gpu-datacenter-physics": ("solver", "Computational solver"),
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
        t_key, t_lbl = TIER_MAP.get(slug, ("data", "Research study"))
        top = p["results"][0] if p.get("results") else None
        metric_html = f'<div class="archive-metric"><strong>{e(top[0])}</strong> <span>{e(top[1])}</span></div>' if top else '<div class="archive-metric"><span>—</span></div>'
        period = p.get("period") or "2025–2026"
        inst = " · ".join(x for x in [p.get("institution"), p.get("tools")] if x)
        links = [f'<a href="{project_href(slug)}">Read Study →</a>']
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
        f'<li class="archive-item" data-archive-item data-tier="preprint"><div><span class="archive-year">Essay</span><br><span class="vtag tier-preprint">Technical note</span></div>'
        f'<div class="archive-body"><h3><a href="essays/{es["slug"]}.html">{e(es["title"])}</a></h3><p class="archive-q">{e(es["dek"])}</p>'
        f'<div class="archive-links"><a href="essays/{es["slug"]}.html">Read Technical Note →</a></div></div>'
        f'<div class="archive-metric"><span>{e(es["tag"])}</span></div></li>'
        for es in ESSAYS
    )

    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Complete Research &amp; Engineering Archive</h1>
      <p class="lede">Research studies, computational solvers, peer-reviewed papers, arXiv preprints, and conference talks from the University of Florence and international collaborations — {len(PROJECTS)} technical studies, {len(arts)} peer-reviewed articles, {len(pre)} preprints, {len(rev)} submitted manuscripts, and {len(talks)} talks ({M["citations_display"]} citations).</p>
      <div class="actions">
        <a class="btn btn-primary" href="#publications">Jump to Publication Ledger ↓</a>
        <a class="btn" href="lab.html">Periastra Labs</a>
        <a class="btn" href="services.html#flagship-engines">Engineering Advisory</a>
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
            <button type="button" class="chip" data-toggle-plain aria-pressed="false">Summaries</button>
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
        <div class="work-engines-bar" style="margin-top:0;margin-bottom:1.25rem" aria-label="Periastra Labs production software">
          <div class="work-engines-copy">
            <strong>Periastra Labs · Production Software</strong>
            <span>Benchmarks below underpin our Apache-2.0 verification engines and custom enterprise adapters.</span>
          </div>
          <div class="work-engines-links">
            <a href="pnn.html">Periastra PNN →</a>
            <a href="rlvr.html">Periastra RLVR →</a>
            <a href="lawbench.html">Periastra Guard →</a>
            <a href="coolops.html">Periastra CoolOps →</a>
            <a href="services.html#flagship-engines">Scope Custom Adapter →</a>
          </div>
        </div>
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
      {latest_research_strip_html()}

      <aside class="case-engine-box" aria-labelledby="h-research-bridge" style="margin-bottom:1.5rem">
        <span class="case-exec-kicker">From Archive to Production · Periastra Labs &amp; Advisory</span>
        <h3 id="h-research-bridge">Translate Verified Physics Theory into Production Systems</h3>
        <p>The analytical derivations, FVM benchmarks, and Bayesian pipelines indexed above directly power Periastra CoolOps {COOLOPS_VER}, Periastra PNN, Periastra RLVR, and Periastra Guard—available for custom enterprise deployment and fixed-scope R&amp;D sprints.</p>
        <div class="case-engine-links">
          <a href="coolops.html">Periastra CoolOps →</a>
          <a href="pnn.html">Periastra PNN →</a>
          <a href="rlvr.html">Periastra RLVR →</a>
          <a href="lawbench.html">Periastra Guard →</a>
          <a href="services.html#architecture-matrix">Compare Sprint Scopes →</a>
        </div>
        <div class="actions" style="margin-top:0">
          <a class="btn btn-primary" href="contact.html?preset=audit#inquire">Scope Engineering Sprint →</a>
          <a class="btn" href="contact.html?preset=research#inquire">Propose Research Collaboration</a>
        </div>
      </aside>
    </div>
    {cta_band("Research Collaborations, Physics Evals & Technical Advisory", "Open to joint cosmology and multiphysics papers, academic exchanges, and fixed-scope CFD, surrogate, or RLVR verification sprints from Florence (CET).")}"""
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
          <button type="button" class="chip" data-toggle-plain aria-pressed="false">Summaries</button>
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
        {"label": "Periastra Labs", "text": "Founder & Principal Scientist (PNN, RLVR, Guard, CoolOps)", "href": "lab.html"},
        {"label": "Advisory", "text": "Available for fixed-scope CFD, SciML & RLVR sprints (CET)", "href": "services.html#flagship-engines"},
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
      <p class="lede">Computational Physicist &amp; Multiphysics Engineer at the University of Florence and Founder of Periastra Labs — uniting early-universe cosmology, verifiable scientific AI software, and industrial CFD/thermal advisory.</p>
      <div class="actions">
        <a class="btn btn-primary" href="services.html#flagship-engines">Advisory &amp; Periastra Software</a>
        <a class="btn" href="research.html">Research &amp; Papers</a>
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
            <p>As Founder &amp; Principal Scientist at <a href="lab.html">Periastra Labs</a>, I translate that dual mathematical and hardware background into open-source and enterprise verification software: <a href="pnn.html">Periastra PNN</a> (0 / 200 unsafe thermal false clearances, 7.60&times;10⁻¹⁵ First-Law closure), <a href="rlvr.html">Periastra RLVR</a> (PyPI-live anti-gaming verifiers blocking 190 / 190 red-team exploits), and <a href="lawbench.html">Periastra Guard</a> (verified across 646 FVM runs).</p>
            <p>Alongside my research in Florence, I collaborate directly with hardware, datacenter, energy, and AI post-training teams on fixed-scope engineering sprints and technical advisory—delivering GCI-verified OpenFOAM/ANSYS verification studies, 0.05 ms conserved surrogates, Bayesian MCMC fault diagnostics, and custom RLVR environments with full client IP ownership.</p>
            <div class="actions">
              <a class="btn btn-primary" href="contact.html?preset=audit#inquire">Hire / Scope a Sprint</a>
              <a class="btn" href="research.html">Research &amp; Papers</a>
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
          <li><h3>Reproducible Statistical Rigor</h3><p>Every inference study ships with cross-chain convergence diagnostics (R-hat &le; 1.002), arbitrary-precision analytical spot checks, or blind injection-recovery calibration.</p></li>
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
    {cta_band("Thermal hardware, CFD verification, and scientific ML", "Reach out from Florence (CET) with your simulation challenge, noisy dataset, or collaboration brief.")}"""
    page("about.html", body, title=f"About | {NAME}", description=f"{NAME}, Computational Physicist & Multiphysics Engineer in Florence: NTHU TEEP Fellow, BMSCE Highest Research Distinction, FRSA, and D.S. Kothari Fellow.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Contact &amp; Collaborate</h1>
      <p class="lede">Direct channels for academic research collaborations, doctoral/postdoctoral exchange, and focused technical engineering advisory from Florence (CET).</p>
      <div class="actions" style="margin-top:1.25rem">
        <a class="btn btn-primary" href="#inquire">Technical Intake Form ↓</a>
        <a class="btn" href="mailto:{EMAIL}?subject=Research%20%2F%20Project%20enquiry">{EMAIL}</a>
        <button class="btn" type="button" data-copy="{EMAIL}">Copy email</button>
      </div>
    </div></section>
    <div class="wrap">
      <section class="tracks-sec" id="advisory" style="padding-top:2.75rem;padding-bottom:2.75rem;border-top:0" aria-labelledby="adv-h">
        <div class="section-head">
          <h2 class="section-title" id="adv-h">Engineering Advisory &amp; Technical Sprint Scopes</h2>
          <div class="adv-head-links">
            <a class="text-link" href="services.html#architecture-matrix">Compare Stack &amp; Sprints →</a>
            <a class="text-link" href="services.html#roi-calc">Simulation ROI Estimator →</a>
          </div>
        </div>
        <ul class="tracks-grid">
          <li class="track-col">
            <span class="track-num">1–2 Weeks · Verification</span>
            <h3>Solver, Mesh &amp; Multiphysics Verification</h3>
            <p class="track-best"><strong>Best for:</strong> Hardware and R&amp;D teams facing solver divergence, unvalidated turbulence setups, or coupled conjugate heat transfer bottlenecks.</p>
            <p class="track-deliv"><strong>Deliverables:</strong> Independent mesh-convergence proof, boundary-condition and turbulence-model verification (OpenFOAM, ANSYS, COMSOL), analytical verification, and engineering risk report.</p>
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
            <p class="track-best"><strong>Best for:</strong> Scientific AI laboratories and research groups developing physical reasoning benchmarks or domain-specific physical models.</p>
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
            <p class="brief-note">Select a preconfigured scoping template below or fill in your parameters. Validates client-side, generates an immediate structured confirmation summary, and routes cleanly via Gmail, Outlook, email app, or clipboard copy.</p>
            <div class="brief-presets-wrap">
              <span class="brief-presets-lbl">Preconfigured Technical Brief Templates</span>
              <div class="brief-presets" role="group" aria-label="Preconfigured engagement brief templates">
                <button type="button" class="brief-preset-card" data-brief-preset="coolops" aria-pressed="false">
                  <span class="brief-preset-meta">Stage 3/4 · Design Partner</span>
                  <strong>CoolOps Rig / Shadow Telemetry</strong>
                  <span class="brief-preset-desc">Read-only DLC shadow twin, cold-plate test rig or GPU leakage validation</span>
                </button>
                <button type="button" class="brief-preset-card" data-brief-preset="pnn" aria-pressed="false">
                  <span class="brief-preset-meta">3–6 Wks · Scoped per brief</span>
                  <strong>Custom PNN Surrogate Sprint</strong>
                  <span class="brief-preset-desc">Periastra PNN certified First-Law thermal, battery, or HTS surrogate</span>
                </button>
                <button type="button" class="brief-preset-card" data-brief-preset="rlvr" aria-pressed="false">
                  <span class="brief-preset-meta">Milestone / Retainer · Scoped per brief</span>
                  <strong>Physics RLVR Verifier Suite</strong>
                  <span class="brief-preset-desc">Anti-gaming 5-gate Physical IPT &amp; TRL GRPO / Prime environments</span>
                </button>
                <button type="button" class="brief-preset-card" data-brief-preset="guard" aria-pressed="false">
                  <span class="brief-preset-meta">2–4 Wks · Scoped per brief</span>
                  <strong>Periastra Guard Conservation Runtime</strong>
                  <span class="brief-preset-desc">Drop-in MAC curl / enthalpy projectors &amp; OOD gate for existing ML</span>
                </button>
                <button type="button" class="brief-preset-card" data-brief-preset="audit" aria-pressed="false">
                  <span class="brief-preset-meta">1–2 Wks · Scoped per brief</span>
                  <strong>CFD, Thermal &amp; FEA Numerical Verification</strong>
                  <span class="brief-preset-desc">GCI mesh-independence proof, CHT convergence &amp; solver patches</span>
                </button>
                <button type="button" class="brief-preset-card" data-brief-preset="research" aria-pressed="false">
                  <span class="brief-preset-meta">Joint Paper / Seminar · Academic</span>
                  <strong>Research Collaboration</strong>
                  <span class="brief-preset-desc">Cosmology, string compactifications, JWST ML, or multiphysics</span>
                </button>
              </div>
            </div>
            <div class="brief-grid">
              <label>Name &amp; Organisation<input name="name" type="text" autocomplete="organization" required placeholder="Full name and affiliation"></label>
              <label>Work / Academic Email<input name="email" type="email" autocomplete="email" required placeholder="name@organization.org"></label>
              <label>Enquiry Type<select name="type" required>
                <option value="">Select enquiry type</option>
                <option>Academic Research Collaboration / Seminar</option>
                <option>Solver, Mesh &amp; Multiphysics Verification (1–2 wks)</option>
                <option>Physics-Constrained Surrogate &amp; Digital Twin (3–6 wks)</option>
                <option>Scientific ML &amp; Physics Evals</option>
                <option>Bayesian Inference / Uncertainty Quantification</option>
              </select></label>
              <label>Current Solver / Stack<input name="stack" type="text" placeholder="OpenFOAM, ANSYS, COMSOL, PyTorch/JAX, C++"></label>
              <label>Engagement Format<select name="budget">
                <option value="">Select format</option>
                <option>TraceProof Pro ($49/mo)</option>
                <option>Single-Board Pass ($79)</option>
                <option>Team CI/CD ($199/mo)</option>
                <option>€1,800 Fixed-Fee Rescue Sprint (5 business days)</option>
                <option>Academic Joint Paper / Grant</option>
                <option>Diagnostic / Verification (1–2 wks)</option>
                <option>Surrogate / Model Build (3–6 wks)</option>
                <option>Multi-Month Advisory / Retainer</option>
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
    page("contact.html", body, title=f"Contact & Collaborate | {NAME}", description="Contact Swapnil Kumar Singh for academic research collaborations, solver numerical verification studies, physics-constrained neural surrogates, and Bayesian UQ.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>' + ld_graph() + contact_ld)

def build_lab():
    lab_cfg = json.loads((ROOT / "content/periastra_lab.json").read_text("utf8").replace("{COOLOPS_VER}", COOLOPS_VER))
    tree_json = json.dumps(lab_cfg["tree"], ensure_ascii=False, separators=(",", ":"))

    tree_filters = '<button type="button" class="pl-tree-btn" data-pl-tree-filter="all" aria-pressed="true">Full Connectome</button>' + "".join(
        f'<button type="button" class="pl-tree-btn" data-pl-tree-filter="{e(d["id"])}" aria-pressed="false">{e(d["label"])}</button>'
        for d in lab_cfg["tree"]["domains"]
    )

    portal_boxes = []
    for p in lab_cfg["portals"]:
        specs_html = "".join(
            f'<div><dt>{e(k)}</dt><dd>{e(val)}</dd></div>'
            for k, val in p.get("specs", [])
        )
        wide_cls = ' class="pl-box-wide"' if p.get("wide") else ""
        portal_boxes.append(
            f'<li id="{e(p["id"])}"{wide_cls}>'
            f'<a class="pl-box" href="{e(p["href"])}">'
            f'<div class="pl-box-vis">'
            f'<span class="pl-box-tag">{e(p["tag"])}</span>'
            f'<canvas data-pl-card-anim="{e(p["anim"])}" width="540" height="260" aria-hidden="true"></canvas>'
            f'</div>'
            f'<div class="pl-box-body">'
            f'<h2>{e(p["title"])}</h2>'
            f'<p>{e(p["summary"])}</p>'
            f'<dl class="pl-box-specs">{specs_html}</dl>'
            f'<span class="pl-box-cta">{e(p.get("cta", "Enter →"))}</span>'
            f'</div>'
            f'</a></li>'
        )

    division_cards = []
    division_tabs = []
    division_panels = []
    for idx_d, d in enumerate(DIVISIONS):
        metrics_html = "".join(
            f'<div><dt>{e(mk)}</dt><dd>{e(mv)}</dd></div>'
            for mk, mv in d.get("metrics", [])
        )
        sw_html = "".join(
            f'<a class="pl-div-sw-pill" href="{e(s["href"])}"><strong>{e(s["name"])}</strong><span>{e(s["kind"])}</span></a>'
            for s in d.get("software", [])
        )
        division_cards.append(
            f'<article class="pl-div-card" id="div-{e(d["id"])}" style="--div-accent:{e(d["accent"])}">'
            f'<div class="pl-div-stage">'
            f'<span class="pl-div-stage-code">Div {e(d["code"])} · Sub-Company</span>'
            f'<img class="pl-div-3d" src="{e(d["logo"])}" alt="{e(d["name"])} 3D emblem" width="220" height="220" decoding="async"/>'
            f'</div>'
            f'<div class="pl-div-inner">'
            f'<div class="pl-div-id">'
            f'<h3>{e(d["name"])}</h3>'
            f'<p class="pl-div-ind">{e(d["industry"])}</p>'
            f'</div>'
            f'<p class="pl-div-sum">{e(d["summary"])}</p>'
            f'<dl class="pl-div-metrics">{metrics_html}</dl>'
            f'<div class="pl-div-sw-wrap">'
            f'<span class="pl-div-sw-label">Software &amp; Engines</span>'
            f'<div class="pl-div-sw-list">{sw_html}</div>'
            f'</div>'
            f'<div class="pl-div-foot"><a class="px-quiet-link" href="{e(d["cta_href"])}">{e(d["cta_label"])}</a></div>'
            f'</div>'
            f'</article>'
        )
        is_first = idx_d == 0
        division_tabs.append(
            f'<button type="button" role="tab"{" class=\"is-active\"" if is_first else ""} data-px-vert="d-{e(d["id"])}" aria-selected="{"true" if is_first else "false"}">'
            f'<img class="pl-tab-emblem" src="{e(d["logo"])}" alt="" width="22" height="22" aria-hidden="true" decoding="async"/>'
            f'<span>{e(d["code"])} · {e(d["short"])}</span>'
            f'</button>'
        )
        sw_links = "".join(
            f'<a href="{e(s["href"])}">{e(s["name"])} →</a>'
            for s in d.get("software", [])
        )
        vert_metrics_html = "".join(
            f'<div><dt>{e(mk)}</dt><dd>{e(mv)}</dd></div>'
            for mk, mv in d.get("metrics", [])
        )
        vis_src = d.get("visual", d["logo"])
        vis_cap = d.get("visual_caption", d["industry"])
        division_panels.append(
            f'<div class="px-vert-body" data-px-vert-panel="d-{e(d["id"])}" role="tabpanel"{"" if is_first else " hidden"}>'
            f'<div class="pl-vert-grid">'
            f'<div class="pl-vert-left">'
            f'<div class="pl-vert-div-head">'
            f'<img src="{e(d["logo"])}" alt="{e(d["name"])} 3D emblem" width="68" height="68" decoding="async"/>'
            f'<div><strong>{e(d["name"])}</strong><span>{e(d["industry"])}</span></div>'
            f'</div>'
            f'<p class="px-vert-copy">{e(d["summary"])}</p>'
            f'<dl class="pl-div-metrics pl-vert-metrics">{vert_metrics_html}</dl>'
            f'<div class="px-links">{sw_links}</div>'
            f'</div>'
            f'<figure class="pl-vert-visual">'
            f'<img src="{e(vis_src)}" alt="{e(d["name"])} engineering visualization" width="1280" height="720" loading="lazy" decoding="async"/>'
            f'<figcaption><span>{e(d["name"])}</span><span>{e(vis_cap)}</span></figcaption>'
            f'</figure>'
            f'</div>'
            f'</div>'
        )
    divisions_grid_html = "".join(division_cards)
    division_tabs_html = "".join(division_tabs)
    division_panels_html = "".join(division_panels)

    body = f"""
    <div class="pl-shell" data-px-lab>
      <section class="px-lab-hero" aria-labelledby="lab-h">
        <canvas id="pl-ambient-cv" class="pl-ambient-cv" aria-hidden="true"></canvas>
        <div class="wrap" style="position:relative;z-index:2">
          <div class="pl-brand-ribbon">
            <img class="pl-emblem-sm" src="assets/periastra-suite/periastra-emblem-3d.jpg" alt="Periastra Labs 3D emblem" width="42" height="42" decoding="async"/>
            <span class="pl-brand-name">Periastra Labs</span>
            <span class="pl-brand-sub">6 Industry Divisions</span>
          </div>

          <div class="px-hero-head">
            <div style="min-width:0;flex:1">
              <h1 id="lab-h" class="px-h1">Where Intelligence <em>Obeys Physics.</em></h1>
              <p class="px-lede">Native C++20 and GPU multi-physics operating systems with constant-free (C = 1.000) error certification and automated hardware repair.</p>
            </div>
            <div class="px-hero-cta">
              <div class="actions" style="margin:0">
                <a class="btn btn-primary" href="traceproof.html">Explore TraceProof</a>
                <a class="btn" href="why-periastra.html">Why Periastra?</a>
                <a class="btn" href="studio.html">Studio IDE</a>
              </div>
              <a class="px-quiet-link" href="diligence.html">Technical Due Diligence →</a>
            </div>
          </div>

          <div class="px-stage-wrap">
            <div class="px-stage-bar">
              <div class="px-mode-line" role="group" aria-label="Switch live multiphysics regime">
                <button type="button" class="is-active" data-px-mode="traceproof" aria-pressed="true">PCB EMI &amp; Gen-3</button>
                <button type="button" data-px-mode="coolops" aria-pressed="false">AI Data Center</button>
                <button type="button" data-px-mode="mhd" aria-pressed="false">Fusion MHD</button>
                <button type="button" data-px-mode="cryo" aria-pressed="false">Cryo-TPMS</button>
                <button type="button" data-px-mode="hbm4" aria-pressed="false">32-Hi HBM4</button>
              </div>
              <div class="px-stage-meta">
                <label class="pl-stress-ctrl">Stress <input id="px-stress-rng" type="range" min="80" max="220" value="100"/> <span id="px-stress-val">1.0x</span></label>
                <span class="px-dot" aria-hidden="true"></span>
                <span id="px-fps-out" class="px-fps">Live</span>
                <button type="button" id="px-anim-toggle" class="px-ghost-btn">Pause</button>
              </div>
            </div>

            <div class="px-cv-wrap">
              <canvas id="px-hero-cv" width="1160" height="510" role="img" aria-label="Interactive 3D hardware-coupled multiphysics simulation comparing Periastra certified physics against uncertified baselines with draggable split curtain"></canvas>
            </div>

            <div class="px-telemetry">
              <dl class="px-telem-cols">
                <div><dt>Engine</dt><dd id="px-hud-engine">Periastra TraceProof v3.0</dd></div>
                <div><dt>Flux Closure</dt><dd id="px-hud-closure" style="color:#6ee7b7">2.2&times;10⁻¹⁶</dd></div>
                <div><dt>Certified</dt><dd id="px-hud-cert" style="color:#6ee7b7">+8.1 dB · 97 m&Omega;</dd></div>
                <div><dt>Baseline</dt><dd id="px-hud-base" style="color:#fca5a5">&minus;41.9 dB · 4 Splits</dd></div>
              </dl>
              <div class="px-telem-foot">
                <p id="px-probe-out" class="px-probe" aria-live="polite">Hover to probe field · Drag curtain to compare</p>
                <a id="px-hud-link" class="px-quiet-link" href="traceproof.html">Open TraceProof PCB OS →</a>
              </div>
            </div>
          </div>

          <nav class="px-jump pl-sticky-nav" aria-label="Periastra Labs sections">
            <a href="#divisions">6 Divisions</a>
            <a href="#products">Operating Systems</a>
            <a href="#gen3-thesis">Gen-3 Lab</a>
            <a href="#pareto-explorer">Pareto</a>
            <a href="#verification-ledger">Benchmarks</a>
            <a href="#roi-calc">ROI</a>
            <a href="#platform">Architecture</a>
            <a href="#industries">Industries</a>
            <a href="#leadership">Leadership</a>
            <a href="#all-tools">{workbench_tool_count()} Tools</a>
            <a href="contact.html?preset=coolops#inquire">Deploy</a>
          </nav>

          <!-- Animated Investor Telemetry Proof Strip -->
          <div class="pl-proof-band pl-reveal">
            <div><strong data-count-to="43.3" data-count-dec="1" data-count-suffix="x">43.3x</strong><span>Gen-3 Speedup (C = 1.000)</span></div>
            <div><strong data-count-to="343000" data-count-suffix=" /s">343,000 /s</strong><span>Metal GPU EMT Sweeps</span></div>
            <div><strong data-count-to="35040" data-count-suffix=" hrs">35,040 hrs</strong><span>EU ERA5 Zero-Breach Sim</span></div>
            <div><strong data-count-to="0.0027" data-count-dec="4" data-count-suffix="%">0.0027%</strong><span>Berkeley ngspice-47 Delta</span></div>
            <div><strong data-count-to="100" data-count-suffix="%">100%</strong><span>RLVR Anti-Hack Catch (9/9)</span></div>
          </div>
        </div>
      </section>

      <!-- ==================== SIX SUB-COMPANY DIVISIONS OF PERIASTRA LABS ==================== -->
      <section class="px-sec" id="divisions" aria-labelledby="pl-div-h">
        <div class="wrap">
          <div class="pl-div-apex">
            <div class="pl-div-apex-brand">
              <div class="pl-div-apex-seal">
                <img src="assets/periastra-suite/periastra-emblem-3d.jpg" alt="Periastra Labs 3D emblem" width="84" height="84" decoding="async"/>
              </div>
              <div style="min-width:0;flex:1">
                <p class="px-kicker" style="margin-bottom:.3rem">Periastra Labs · Parent Company Architecture</p>
                <h2 id="pl-div-h" class="px-h2" style="margin:0">Six Specialized Industry Divisions. One Certified Mathematical Core.</h2>
                <p class="px-lede" style="margin:.65rem 0 0;max-width:74ch">Periastra Labs organizes its operating systems, verified solvers, and domain research into six dedicated sub-companies — Aether, Vanguard, Atlas, Helios, Meridian, and Aurum — each engineered for its target physical industry.</p>
              </div>
            </div>
            <div class="pl-div-tree-bar" aria-hidden="true">
              <span class="pl-div-tree-stem"></span>
              <span class="pl-div-tree-rail"></span>
            </div>
          </div>

          <div class="pl-div-grid">
            {divisions_grid_html}
          </div>
        </div>
      </section>

      <!-- ==================== FULL PERIASTRA COMMERCIAL OS SUITE ==================== -->
      <section class="px-sec" id="products" aria-labelledby="pl-prod-h">
        <div class="wrap">
          <div class="pl-sec-head">
            <div>
              <p class="px-kicker">Commercial &amp; Enterprise Operating Systems</p>
              <h2 id="pl-prod-h" class="px-h2" style="margin-bottom:.6rem">Four native multi-physics platforms. One certified mathematical core.</h2>
              <p class="px-lede">Compiled in C++20 and Apple Metal GPU with external Berkeley ngspice-47 cross-verification, constant-free error certification, and zero cloud IP egress.</p>
            </div>
            <div class="pl-os-tabs" role="tablist" aria-label="Inspect core Periastra operating systems">
              <button type="button" role="tab" class="is-active" data-pl-os="traceproof" aria-selected="true">01 · TraceProof PCB</button>
              <button type="button" role="tab" data-pl-os="coolops" aria-selected="false">02 · CoolOps AI-DC</button>
              <button type="button" role="tab" data-pl-os="phyx" aria-selected="false">03 · PhyX-Verifier</button>
              <button type="button" role="tab" data-pl-os="gridproof" aria-selected="false">04 · GridProof EMT</button>
            </div>
          </div>

          <!-- Interactive Featured OS Deck -->
          <div class="pl-deck">
            <div class="pl-deck-vis">
              <img id="plDeckImg" src="assets/periastra-suite/traceproof_01_3d_twin.png" alt="Periastra TraceProof v3.0 3D multi-layer PCB digital twin workstation" width="1440" height="900"/>
              <button type="button" class="pl-deck-zoom" id="plDeckZoom">Inspect 2880x1800 Capture</button>
            </div>
            <div class="pl-deck-info">
              <div class="pl-deck-head">
                <img id="plDeckLogo" class="pl-prod-logo-lg" src="assets/periastra-suite/logo-traceproof.svg" alt="Periastra TraceProof logo" width="46" height="46"/>
                <div>
                  <span class="pl-deck-tag" id="plDeckTag">Commercial v3.0 · Quantum &amp; FDTD PCB Multi-Physics OS</span>
                  <h3 id="plDeckTitle">Periastra TraceProof v3.0</h3>
                </div>
              </div>
              <p id="plDeckCopy">Local C++20 and Apple Metal GPU pre-compliance workstation for real KiCad 8/9/10 and Altium IPC-2581 boards: 3D copper digital twin, return-path EMI, AC PDN verified against Berkeley ngspice-47, causal Djordjevic-Sarkar S-parameters and PRBS-7 eye diagrams, and constant-free (C = 1.000) Prager-Synge certification.</p>
              <dl class="pl-deck-stats" id="plDeckStats">
                <div><dt>Real-Board Solve</dt><dd>0.9 s (4.4 MB)</dd></div>
                <div><dt>Auto-Fix Gain</dt><dd>+50.0 dB EMI</dd></div>
                <div><dt>Gen-3 Speedup</dt><dd>43.3x · div 2.2e-16</dd></div>
              </dl>
              <div class="pl-deck-cta">
                <a id="plDeckLink" class="btn btn-primary" href="traceproof.html">Open TraceProof OS →</a>
                <a id="plDeckSecLink" class="btn" href="traceproof.html#pricing">View Licensing ($49/mo)</a>
              </div>
            </div>
          </div>

          <!-- Complete 4-Product Commercial Cards -->
          <div class="pl-prod-grid">
            <a class="pl-prod-card" href="traceproof.html">
              <div class="pl-prod-thumb">
                <img src="assets/periastra-suite/traceproof_04_gen3_certifier.png" alt="Periastra TraceProof Gen-3 Prager-Synge 3D elevation certifier" loading="lazy"/>
                <span class="pl-prod-badge">Periastra Atlas · v3.0</span>
              </div>
              <div class="pl-prod-body">
                <div class="pl-prod-title-row">
                  <img class="pl-prod-logo" src="assets/periastra-suite/logo-traceproof.svg" alt="TraceProof logo" width="32" height="32"/>
                  <h3>Periastra TraceProof</h3>
                </div>
                <p>KiCad and Altium IPC-2581 pre-compliance EMI, AC PDN (ngspice-47), causal S21/TDR/Eye, and Gen-3 certification.</p>
                <div class="pl-prod-metrics"><span>0.9 s HackRF</span><span>+50 dB Fix</span><span>$49/mo</span></div>
              </div>
            </a>

            <a class="pl-prod-card" href="coolops.html">
              <div class="pl-prod-thumb">
                <img src="assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png" alt="Periastra CoolOps v3.0 3D liquid-cooled AI data center hall twin" loading="lazy"/>
                <span class="pl-prod-badge">Periastra Atlas · v3.0</span>
              </div>
              <div class="pl-prod-body">
                <div class="pl-prod-title-row">
                  <img class="pl-prod-logo" src="assets/periastra-suite/logo-coolops.svg" alt="CoolOps logo" width="32" height="32"/>
                  <h3>Periastra CoolOps</h3>
                </div>
                <p>9-domain liquid-cooling digital twin and fail-closed Modbus-TCP/Redfish supervisory barrier for 120–180 kW AI racks.</p>
                <div class="pl-prod-metrics"><span>0 / 35,040 Breaches</span><span>40–45% Cut</span><span>0.338 ms</span></div>
              </div>
            </a>

            <a class="pl-prod-card" href="phyx-verifier.html">
              <div class="pl-prod-thumb">
                <img src="assets/periastra-suite/phyx_verifier_01_os.png" alt="Periastra PhyX-Verifier v3.0 dual-solver anti-reward-hacking scorecard" loading="lazy"/>
                <span class="pl-prod-badge">Periastra Aether · v3.0</span>
              </div>
              <div class="pl-prod-body">
                <div class="pl-prod-title-row">
                  <img class="pl-prod-logo" src="assets/periastra-suite/logo-phyx.svg" alt="PhyX-Verifier logo" width="32" height="32"/>
                  <h3>Periastra PhyX-Verifier</h3>
                </div>
                <p>9 dual-solver physical-law worlds plus Prime Hub v2.0.0 7-tool multiphysics adjoint lab (FDTD vs. 2D Helmholtz, RK4 vs. Implicit CN, 4 hidden corners, SHA-256 certificates).</p>
                <div class="pl-prod-metrics"><span>9/9 Caught</span><span>352/352 Hub Pass</span><span>0.0 GRPO Drift</span></div>
              </div>
            </a>

            <a class="pl-prod-card" href="gridproof.html">
              <div class="pl-prod-thumb">
                <img src="assets/periastra-suite/gridproof_01_os.png" alt="Periastra GridProof v7.0 live grid-to-silicon EMT digital twin" loading="lazy"/>
                <span class="pl-prod-badge">Periastra Helios · v7.0</span>
              </div>
              <div class="pl-prod-body">
                <div class="pl-prod-title-row">
                  <img class="pl-prod-logo" src="assets/periastra-suite/logo-gridproof.svg" alt="GridProof logo" width="32" height="32"/>
                  <h3>Periastra GridProof</h3>
                </div>
                <p>Coupled 345 kV IEEE 118-Bus EMT, 800VDC FDTD busway, and 300 MW AI cluster power certification on Metal GPU.</p>
                <div class="pl-prod-metrics"><span>343k /s</span><span>0.0027% ngspice</span><span>47/47 Pass</span></div>
              </div>
            </a>
          </div>

          <!-- Core Mathematical Infrastructure Strip -->
          <div class="pl-core-strip">
            <a href="pnn.html"><img src="assets/periastra-suite/emblem-aether-3d.jpg" alt="" width="34" height="34" aria-hidden="true" decoding="async"/><div><strong>Periastra PNN (&Pi;<sub>FVM</sub>)</strong><span>Flux-exact neural surrogates · 0/200 unsafe clears</span></div></a>
            <a href="rlvr.html"><img src="assets/periastra-suite/emblem-aether-3d.jpg" alt="" width="34" height="34" aria-hidden="true" decoding="async"/><div><strong>Periastra RLVR</strong><span>PyPI open verifiers · 0/190 red-team bypass</span></div></a>
            <a href="lawbench.html"><img src="assets/periastra-suite/emblem-aether-3d.jpg" alt="" width="34" height="34" aria-hidden="true" decoding="async"/><div><strong>Periastra Guard</strong><span>MAC curl &amp; Debye projectors · 2.7e-17 div</span></div></a>
            <a href="studio.html"><img src="assets/periastra-suite/periastra-emblem-3d.jpg" alt="" width="34" height="34" aria-hidden="true" decoding="async"/><div><strong>Periastra Studio IDE</strong><span>{workbench_tool_count()} browser float64 solvers · zero upload</span></div></a>
          </div>
        </div>
      </section>

      <!-- ==================== INTERACTIVE LIVE GEN-3 PRAGER-SYNGE SIMULATOR ==================== -->
      <section class="px-sec" id="gen3-thesis" aria-labelledby="pl-gen3-h">
        <div class="wrap">
          <div class="pl-sec-head">
            <div>
              <p class="px-kicker">Interactive Live Verification Engine</p>
              <h2 id="pl-gen3-h" class="px-h2" style="margin-bottom:.55rem">Stress-test Gen-3 certification live.</h2>
              <p class="px-lede">Click or drag anywhere inside the simulation to drop an unseen out-of-distribution thermal hotspot. Watch Gen-2 neural surrogates silently miss the spike while Periastra Prager-Synge (C = 1.000) flags the exact cells and repairs only the localized subdomain.</p>
            </div>
            <div class="pl-os-tabs">
              <button type="button" id="plG3SplitBtn" class="is-active">Plane Split: Active</button>
              <button type="button" id="plG3ViewBtn">View: 3D Surface</button>
              <label class="pl-stress-ctrl" style="padding:.4rem .75rem;border:1px solid var(--px-line);border-radius:6px">Power <input id="plG3Pwr" type="range" min="55" max="145" value="100"/></label>
            </div>
          </div>

          <div class="pl-live-stage pl-reveal">
            <canvas id="pl-gen3-cv" class="pl-gen3-cv" role="img" aria-label="Interactive 3-panel real-time simulation comparing Gen-2 black-box surrogate error, Periastra Prager-Synge error indicator, and Gen-3 localized Schwarz repair"></canvas>
            <dl class="pl-live-kpis">
              <div><dt>Gen-2 Silent OOD Miss</dt><dd id="plG3OutErr" style="color:#fca5a5">&minus;37.1 °C missed</dd></div>
              <div><dt>Prager-Synge Flagged Domain</dt><dd id="plG3OutFlag" style="color:#f5be5b">6.30% cells</dd></div>
              <div><dt>Gen-3 Repair Speedup</dt><dd id="plG3OutSpd" style="color:#6ee7b7">35.9x faster</dd></div>
              <div><dt>Discrete Flux Closure</dt><dd id="plG3OutDiv" style="color:#6ee7b7">2.2&times;10⁻¹⁶</dd></div>
            </dl>
          </div>

          <!-- Interactive 4-Stage Mathematical Pipeline Inspector -->
          <div class="pl-math-box pl-reveal">
            <div class="pl-stage-tabs" role="tablist" aria-label="Inspect 4-stage Gen-3 mathematical pipeline">
              <button type="button" role="tab" class="is-active" data-pl-stage="s1" aria-selected="true"><span>01</span>Predict (Neural Warm-Start)</button>
              <button type="button" role="tab" data-pl-stage="s2" aria-selected="false"><span>02</span>Certify (Prager-Synge C=1)</button>
              <button type="button" role="tab" data-pl-stage="s3" aria-selected="false"><span>03</span>Repair (Localized Schwarz)</button>
              <button type="button" role="tab" data-pl-stage="s4" aria-selected="false"><span>04</span>Enforce (Fail-Closed Sign-Off)</button>
            </div>
            <div class="pl-stage-detail">
              <pre class="pl-eq-line" id="plStageEq">u_pred = F_theta(k_eff, q_src)   [t ~ 0.4 ms · untrusted warm-start]</pre>
              <p id="plStageDesc">Any fast spectral operator, Fourier Neural Operator (FNO), or diffusion surrogate proposes a full-field solution in sub-millisecond time. Periastra never trusts raw neural output for engineering sign-off.</p>
              <div class="pl-eq-proof" id="plStageProof">Input stage · Compatible with PyTorch, ONNX, PhysicsNeMo &amp; native spectral operators</div>
            </div>
          </div>
        </div>
      </section>

      <!-- ==================== INTERACTIVE INVESTOR PARETO EXPLORER & BRAND EMBLEM ==================== -->
      <section class="px-sec" id="pareto-explorer" aria-labelledby="pl-par-h">
        <div class="wrap">
          <div class="pl-par-grid">
            <div>
              <p class="px-kicker">Quantitative Speed vs. Accuracy Trade-Off</p>
              <h2 id="pl-par-h" class="px-h2" style="margin-bottom:.75rem">Interactive Pareto envelope across real benchmarks.</h2>
              <p class="px-lede" style="margin-bottom:1.25rem">Hover any point to inspect verified solve times against mathematically certified error bounds. Periastra occupies the lower-left zone that neither Gen-1 classical solvers nor Gen-2 uncertified neural surrogates can reach.</p>
              <div class="pl-pareto-box">
                <canvas id="pl-pareto-cv" role="img" aria-label="Interactive log-log scatter plot of solve runtime versus certified error bound comparing Gen-1 classical solvers, Gen-2 neural surrogates, and Periastra Gen-3 systems"></canvas>
                <p id="pl-pareto-tip" class="pl-pareto-tip">Hover any benchmark node to inspect verified metrics.</p>
              </div>
            </div>

            <div class="pl-emblem-card pl-reveal">
              <img src="assets/periastra-suite/periastra-emblem-3d.jpg" alt="Periastra Labs gravitational-caustic blade 3D company mark" loading="lazy"/>
              <div class="pl-emblem-foot">
                <div>
                  <strong>Periastra Caustic-Blade Mark</strong>
                  <span>Asymmetric gravitational-lens P-blade · C = 1.000 emerald cusp</span>
                </div>
                <div class="pl-emblem-links">
                  <a class="px-quiet-link" href="assets/periastra-suite/periastra-logo.svg">SVG Mark →</a>
                  <a class="px-quiet-link" href="assets/periastra-suite/periastra-wordmark.svg">Wordmark →</a>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- ==================== FILTERABLE VERIFICATION PROVENANCE LEDGER ==================== -->
      <section class="px-sec" id="verification-ledger" aria-labelledby="pl-led-h">
        <div class="wrap">
          <div class="pl-sec-head pl-reveal">
            <div>
              <p class="px-kicker">Measured Verification Provenance</p>
              <h2 id="pl-led-h" class="px-h2" style="margin-bottom:.5rem">Every published figure traced to live runs.</h2>
              <p class="px-lede">Filter verified native C++20, Apple Metal GPU, and external solver cross-checks across all four Periastra operating systems.</p>
            </div>
            <div class="pl-os-tabs" role="group" aria-label="Filter verification ledger by platform">
              <button type="button" class="is-active" data-pl-ledger="all" aria-pressed="true">All Systems</button>
              <button type="button" data-pl-ledger="traceproof" aria-pressed="false">TraceProof</button>
              <button type="button" data-pl-ledger="coolops" aria-pressed="false">CoolOps</button>
              <button type="button" data-pl-ledger="phyx" aria-pressed="false">PhyX-Verifier</button>
              <button type="button" data-pl-ledger="gridproof" aria-pressed="false">GridProof</button>
            </div>
          </div>

          <div class="pl-cmp-wrap pl-reveal" style="margin-bottom:2rem">
            <table class="pl-cmp-tbl">
              <thead>
                <tr>
                  <th>Platform</th>
                  <th>Commercial Enterprise Release</th>
                  <th>Public Reference / Hub Package</th>
                  <th>Integration &amp; Deployment Interfaces</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Periastra CoolOps</strong></td>
                  <td><code>v3.0.0</code> · Private Enterprise Repo (115/115 tests · 16 OpenFOAM v2406 decks)</td>
                  <td><code>v1.2.0</code> · Public Open-Core Reference Kernel (53 tests)</td>
                  <td>Python SDK, OpenAPI 3.1 REST, Prometheus, Modbus-TCP/BACnet/Redfish, Slurm, Kubernetes, Docker</td>
                </tr>
                <tr>
                  <td><strong>Periastra TraceProof</strong></td>
                  <td><code>v3.0.0</code> · Private Enterprise Repo (22/22 verified · Yee FDTD adjoint)</td>
                  <td>Interactive browser preview on <code>/traceproof.html</code></td>
                  <td>Local C++20 / Apple Metal GPU CLI, KiCad &amp; IPC-2581 ingestion, ngspice-47 <code>.subckt</code>, Touchstone <code>.s2p</code></td>
                </tr>
                <tr>
                  <td><strong>Periastra PhyX-Verifier</strong></td>
                  <td><code>v3.0.0</code> · Private 9-World Enterprise RLVR Platform (14/14 gates)</td>
                  <td><code>v2.0.0</code> · Public Prime Intellect Hub ToolEnv (<code>periastra-multiphysics-adjoint-rlvr</code>)</td>
                  <td><code>verifiers.ToolEnv</code>, TRL GRPO / PPO reward hooks, SHA-256 Proof-of-Physics receipts</td>
                </tr>
                <tr>
                  <td><strong>Periastra GridProof</strong></td>
                  <td><code>v7.0.0</code> · Private Enterprise EMT &amp; 800VDC Substation OS (47/47 gates)</td>
                  <td>Interactive browser preview on <code>/gridproof.html</code></td>
                  <td>C++20 / Apple Metal GPU contingency screener, IEEE 118-Bus EMT, ngspice-47 parity verifier</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="pl-cmp-wrap pl-reveal">
            <table class="pl-cmp-tbl">
              <thead>
                <tr>
                  <th>Platform</th>
                  <th>Real Benchmark Case</th>
                  <th>Runtime</th>
                  <th>Measured Physical Metric</th>
                  <th>Conservation / External Parity</th>
                </tr>
              </thead>
              <tbody>
                <tr data-pl-sys="traceproof">
                  <td><strong>TraceProof v3.0</strong></td>
                  <td><code>hackrf_one.kicad_pcb</code> (4.4 MB · 3,817 tracks)</td>
                  <td>926 ms</td>
                  <td>PDN 110.5 m&Omega; · Gen-3 9.5x speedup</td>
                  <td style="color:#6ee7b7">div 2.1e-16 · Metal vs CPU 0.00018 dB</td>
                </tr>
                <tr data-pl-sys="traceproof">
                  <td><strong>TraceProof v3.0</strong></td>
                  <td><code>periastra_usb_buck_4layer</code> (Before &rarr; Auto-Fix)</td>
                  <td>980 ms</td>
                  <td>EMI &minus;41.9 dB &rarr; +8.1 dB (+50.0 dB)</td>
                  <td style="color:#6ee7b7">PDN 394.8 &rarr; 97.1 m&Omega; · Kirchhoff 2.9e-8</td>
                </tr>
                <tr data-pl-sys="traceproof">
                  <td><strong>TraceProof v3.0</strong></td>
                  <td><code>altium_ev_bms_ipc2581.xml</code> (IPC-2581 Rev B)</td>
                  <td>1.27 ms (Gen-3)</td>
                  <td>43.3x faster · Bound &le;0.92% (I_eff 1.60)</td>
                  <td style="color:#6ee7b7">div 2.2e-16 · 100% QoI containment</td>
                </tr>
                <tr data-pl-sys="traceproof">
                  <td><strong>TraceProof v3.0</strong></td>
                  <td>10 Gbps Causal Channel (Djordjevic-Sarkar)</td>
                  <td>0.84 ms</td>
                  <td>IL &minus;4.01 dB · Eye 506.8 mV / 0.94 UI</td>
                  <td style="color:#6ee7b7">Passivity max|S|&sup2; = 0.9895 &le; 1.000</td>
                </tr>
                <tr data-pl-sys="coolops">
                  <td><strong>CoolOps v3.0</strong></td>
                  <td>10 MW AI Cluster · 4 EU Cities (2025 ERA5)</td>
                  <td>&lt; 9 ms / step</td>
                  <td>40–45% cooling cut · &euro;296k–&euro;360k/yr sim</td>
                  <td style="color:#6ee7b7">0 / 35,040 breaches · 1st-Law 1.85e-16</td>
                </tr>
                <tr data-pl-sys="coolops">
                  <td><strong>CoolOps v3.0</strong></td>
                  <td>Modbus-TCP Supervisory Interlock Stress</td>
                  <td>0.338 ms rollback</td>
                  <td>0 / 2,000 Monte Carlo unsafe approvals</td>
                  <td style="color:#6ee7b7">100% +5 C sensor-drift refusal</td>
                </tr>
                <tr data-pl-sys="phyx">
                  <td><strong>PhyX-Verifier v3.0</strong></td>
                  <td>9-World Adversarial RLVR Foundry Suite</td>
                  <td>1,866 ms total</td>
                  <td>9 / 9 hackers zeroed vs 9 / 9 naive fooled</td>
                  <td style="color:#6ee7b7">14 / 14 diligence gates · 18 / 18 pytest</td>
                </tr>
                <tr data-pl-sys="gridproof">
                  <td><strong>GridProof v7.0</strong></td>
                  <td>345 kV IEEE 118-Bus EMT + 120 m 800VDC FDTD</td>
                  <td>164 ms EMT / 291 ms GPU</td>
                  <td>343,000 contingencies/s · 0.15 m FDTD</td>
                  <td style="color:#6ee7b7">0.0027% Berkeley ngspice-47 · 47/47 pass</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- ==================== INTERACTIVE ENGINEERING ROI CALCULATOR ==================== -->
      <section class="px-sec" id="roi-calc" aria-labelledby="pl-roi-h">
        <div class="wrap">
          <div class="pl-roi-grid pl-reveal">
            <div>
              <p class="px-kicker">Commercial Value Simulator</p>
              <h2 id="pl-roi-h" class="px-h2" style="margin-bottom:.7rem">Estimate annual EMC respin savings.</h2>
              <p class="px-lede" style="margin-bottom:1.5rem">Model the financial and schedule impact of running local-first pre-compliance physics before booking an external EMC test chamber.</p>
              <div class="pl-roi-sliders">
                <label><span>Commercial Boards per Year</span><strong id="roiBoardsVal">8 boards/yr</strong><input id="roiBoards" type="range" min="2" max="40" value="8"/></label>
                <label><span>Average Cost per Failed Spin</span><strong id="roiCostVal">$28k / respin</strong><input id="roiCost" type="range" min="10" max="75" value="28"/></label>
                <label><span>Historical Spin-1 Fail Rate</span><strong id="roiFailVal">45% spin-1 fail</strong><input id="roiFail" type="range" min="20" max="70" value="45"/></label>
              </div>
            </div>
            <div class="pl-roi-out">
              <div class="pl-roi-big">
                <span>Estimated Annual Respin Savings</span>
                <strong id="roiSaveOut">$78,624</strong>
                <div class="pl-roi-bar"><div id="roiBarFill" class="pl-roi-fill" style="width:45%"></div></div>
              </div>
              <dl class="pl-roi-stats">
                <div><dt>Schedule Recovered</dt><dd id="roiWeeksOut">13 eng weeks</dd></div>
                <div><dt>Payback Multiple</dt><dd id="roiMultOut">134x ROI</dd></div>
              </dl>
              <div class="pl-deck-cta">
                <a class="btn btn-primary" href="traceproof.html#pricing">Start TraceProof ($49/mo) →</a>
                <a class="btn" href="contact.html#inquire">Book Enterprise Pilot</a>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="px-sec" id="platform" aria-labelledby="px-plat-h">
        <div class="wrap">
          <p class="px-kicker">Architecture</p>
          <h2 id="px-plat-h" class="px-h2">Five layers from exact PDEs to sovereign deployment.</h2>

          <div class="px-split">
            <div class="px-rail" role="tablist" aria-label="Periastra 5-layer architecture">
              <button type="button" role="tab" class="is-active" data-px-stack="l1" aria-selected="true"><span>01</span>Exact FVM &amp; STEP CAD</button>
              <button type="button" role="tab" data-px-stack="l2" aria-selected="false"><span>02</span><span style="font:inherit;color:inherit">Hard-Projected PNN (&Pi;<sub>FVM</sub>)</span></button>
              <button type="button" role="tab" data-px-stack="l3" aria-selected="false"><span>03</span>Anti-Gaming RLVR</button>
              <button type="button" role="tab" data-px-stack="l4" aria-selected="false"><span>04</span>Fail-Closed OT Control</button>
              <button type="button" role="tab" data-px-stack="l5" aria-selected="false"><span>05</span>Offline On-Premise Stack</button>
            </div>

            <div class="px-stage-copy">
              <div class="px-layer" data-px-stack-panel="l1" role="tabpanel">
                <h3>First-principles conservation and watertight ISO 10303-21 CAD.</h3>
                <p>Double-precision finite-volume CHT, staggered MAC Navier–Stokes (<code>||&nabla;&middot;u|| = 2.7&times;10⁻¹⁷</code>), exact Shah–London hydraulics, native C++20/Metal PCB field solvers, and OpenFOAM + STEP AP214 exports.</p>
                <dl class="px-inline-stats">
                  <div><dt>Tuckerman–Pease R_th</dt><dd>&minus;1.1% parity</dd></div>
                  <div><dt>Roache 3-Grid GCI</dt><dd>0.037%</dd></div>
                  <div><dt>MAC Helmholtz Div</dt><dd>6.7&times;10⁻¹³</dd></div>
                </dl>
                <div class="px-links"><a href="traceproof.html">TraceProof PCB OS →</a><a href="workbench/openfoam-generator.html">OpenFOAM ZIP Generator →</a><a href="workbench/cfd-gci.html">Roache GCI Calculator →</a></div>
              </div>

              <div class="px-layer" data-px-stack-panel="l2" role="tabpanel" hidden>
                <h3>Differentiable conservation projection with Prager-Synge certification.</h3>
                <p>Neural surrogates run orders of magnitude faster than classical solvers, while Prager-Synge equilibrated fluxes and Dykstra + Helmholtz–Hodge projections eliminate silent enthalpy leaks and repair out-of-distribution states automatically.</p>
                <dl class="px-inline-stats">
                  <div><dt>Unsafe False Clears</dt><dd>0 / 200</dd></div>
                  <div><dt>Soft-PINN Baseline</dt><dd>43 / 200</dd></div>
                  <div><dt>Flux Closure</dt><dd>2.2&times;10⁻¹⁶</dd></div>
                </dl>
                <div class="px-links"><a href="pnn.html">Periastra PNN →</a><a href="traceproof.html#gen3-arch">Gen-3 Prager-Synge Certifier →</a></div>
              </div>

              <div class="px-layer" data-px-stack-panel="l3" role="tabpanel" hidden>
                <h3>Dual-solver physical oracles and IPT for scientific RLVR.</h3>
                <p>Eliminates reward hacking during HuggingFace TRL <code>GRPOTrainer</code> and Prime Intellect post-training across 9 parametrically infinite continuous-physics environments.</p>
                <dl class="px-inline-stats">
                  <div><dt>PhyX Anti-Hack</dt><dd>9 / 9 (100%)</dd></div>
                  <div><dt>Naive Grader Fooled</dt><dd>114 / 190</dd></div>
                  <div><dt>CPU Throughput</dt><dd>448–1,261 /s</dd></div>
                </dl>
                <div class="px-links"><a href="phyx-verifier.html">PhyX-Verifier OS →</a><a href="rlvr.html">Periastra RLVR →</a><a href="workbench/rlvr-auditor.html">RLVR Invariance Suite →</a></div>
              </div>

              <div class="px-layer" data-px-stack-panel="l4" role="tabpanel" hidden>
                <h3>Fail-closed OT advisory control with authoritative PLC interlocks.</h3>
                <p>Defaults strictly to <code>READ_ONLY_ADVISORY</code>, enforces live Alduchov–Eskridge dew-point floors and 10-fault refusal at <code>3.36 ms</code> P99 (<code>physical_facility_validated: false</code>; seeking Stage 3 partners).</p>
                <dl class="px-inline-stats">
                  <div><dt>Qualification Gates</dt><dd>14 / 14 Pass</dd></div>
                  <div><dt>10k Unsafe Writes</dt><dd>0 / 10,000</dd></div>
                  <div><dt>Stage 6 Drills</dt><dd>10 / 10 Pass</dd></div>
                </dl>
                <div class="px-links"><a href="coolops.html#physicsx-cockpit">CoolOps Cockpit →</a><a href="gridproof.html">GridProof EMT OS →</a><a href="workbench/bms-auditor.html">BMS Conservation Diagnostics →</a></div>
              </div>

              <div class="px-layer" data-px-stack-panel="l5" role="tabpanel" hidden>
                <h3>Zero external dependencies, zero data egress, cryptographic receipts.</h3>
                <p>Runs locally on Apple Silicon Metal GPU, Linux workstations, or offline OT infrastructure with SHA-256 verification manifests and full client IP sovereignty.</p>
                <dl class="px-inline-stats">
                  <div><dt>Cloud Egress</dt><dd>0 bytes</dd></div>
                  <div><dt>Verification Integrity</dt><dd>SHA-256 WAL</dd></div>
                  <div><dt>Response SLA</dt><dd>&le; 24h CET</dd></div>
                </dl>
                <div class="px-links"><a href="diligence.html">Due-Diligence Room →</a><a href="workbench.html">All {workbench_tool_count()} Live Tools →</a></div>
              </div>
            </div>

            <div class="pl-stack-diagram" aria-label="Interactive 5-layer isometric physics-AI architecture diagram">
              <svg viewBox="0 0 380 400" fill="none" role="img" aria-label="Five-layer Periastra architecture from exact FVM and CAD up to offline sovereign deployment">
                <defs>
                  <linearGradient id="stAct" x1="40" y1="0" x2="340" y2="400" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stop-color="#f5be5b"/><stop offset="100%" stop-color="#34d399"/>
                  </linearGradient>
                  <linearGradient id="stSpine" x1="190" y1="24" x2="190" y2="376" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stop-color="#34d399" stop-opacity="0.8"/><stop offset="100%" stop-color="#f5be5b" stop-opacity="0.85"/>
                  </linearGradient>
                </defs>
                <!-- Central vertical conservation spine -->
                <line x1="190" y1="24" x2="190" y2="376" stroke="url(#stSpine)" stroke-width="1.6" stroke-dasharray="4 4"/>
                <!-- Painter's order: Layer 01 (Foundation, bottom) -> Layer 05 (Sovereign, top) -->
                <g class="pl-iso-layer is-active" data-px-stack-node="l1">
                  <polygon points="190,312 346,348 190,384 34,348" class="pl-iso-face"/>
                  <text x="190" y="344" text-anchor="middle" class="pl-iso-num">01 · Foundation</text>
                  <text x="190" y="359" text-anchor="middle" class="pl-iso-lbl">Exact FVM, MAC &amp; ISO STEP CAD</text>
                </g>
                <g class="pl-iso-layer" data-px-stack-node="l2">
                  <polygon points="190,238 346,274 190,310 34,274" class="pl-iso-face"/>
                  <text x="190" y="270" text-anchor="middle" class="pl-iso-num">02 · Surrogate</text>
                  <text x="190" y="285" text-anchor="middle" class="pl-iso-lbl">Hard-Projected PNN &amp; Prager-Synge</text>
                </g>
                <g class="pl-iso-layer" data-px-stack-node="l3">
                  <polygon points="190,164 346,200 190,236 34,200" class="pl-iso-face"/>
                  <text x="190" y="196" text-anchor="middle" class="pl-iso-num">03 · Oracles</text>
                  <text x="190" y="211" text-anchor="middle" class="pl-iso-lbl">Dual-Solver Anti-Gaming RLVR</text>
                </g>
                <g class="pl-iso-layer" data-px-stack-node="l4">
                  <polygon points="190,90 346,126 190,162 34,126" class="pl-iso-face"/>
                  <text x="190" y="122" text-anchor="middle" class="pl-iso-num">04 · Interlock</text>
                  <text x="190" y="137" text-anchor="middle" class="pl-iso-lbl">Fail-Closed OT / PLC Control</text>
                </g>
                <g class="pl-iso-layer" data-px-stack-node="l5">
                  <polygon points="190,16 346,52 190,88 34,52" class="pl-iso-face"/>
                  <text x="190" y="48" text-anchor="middle" class="pl-iso-num">05 · Sovereign</text>
                  <text x="190" y="63" text-anchor="middle" class="pl-iso-lbl">Offline On-Premise &amp; SHA-256</text>
                </g>
              </svg>
              <span class="pl-stack-hint">Click any layer in the isometric stack to inspect</span>
            </div>
          </div>
        </div>
      </section>

      <section class="px-sec" id="industries" aria-labelledby="px-ind-h">
        <div class="wrap">
          <p class="px-kicker">Industry Verticals · Sub-Company Index</p>
          <h2 id="px-ind-h" class="px-h2">Built for safety-critical physical systems.</h2>

          <div class="px-underline-tabs" role="tablist" aria-label="Select Periastra Labs division">
            {division_tabs_html}
          </div>

          {division_panels_html}
        </div>
      </section>

      <section class="px-sec pl-team-sec" id="leadership" aria-labelledby="pl-team-h">
        <div class="wrap">
          <div class="pl-team-head">
            <div>
              <p class="px-kicker">Leadership &amp; Organizational Core</p>
              <h2 id="pl-team-h" class="px-h2" style="margin-bottom:0">Founding executive team.</h2>
            </div>
            <div class="pl-team-status">
              <span class="pl-team-dot" aria-hidden="true"></span>
              <span>Periastra Labs · Florence, Italy</span>
            </div>
          </div>

          <div class="pl-org-tree" data-pl-team>
            <div class="pl-org-apex">
              <article class="pl-team-card pl-team-ceo is-focused" data-team-card="exec" tabindex="0">
                <div class="pl-team-glow" aria-hidden="true"></div>
                <div class="pl-team-top">
                  <div class="pl-team-avatar pl-team-avatar-lg">
                    <img src="assets/team/swapnil-singh.jpg?v=20261225r3" alt="Swapnil Kumar Singh, Founder, Chief Executive Officer and Chief Physicist at Periastra Labs" width="84" height="84" decoding="async"/>
                  </div>
                  <div class="pl-team-id">
                    <span class="pl-team-idx">01 · Executive Apex</span>
                    <h3>Swapnil Kumar Singh</h3>
                    <p class="pl-team-role">Founder, Chief Executive Officer &amp; Chief Physicist</p>
                  </div>
                </div>
                <p class="pl-team-bio">Directs scientific vision, certified physical-AI architecture, multiphysics adjoint engines, and enterprise research partnerships.</p>
                <div class="pl-team-tags">
                  <span>Chief Executive</span>
                  <span>Multiphysics Core</span>
                  <span>R&amp;D Strategy</span>
                </div>
                <div class="pl-team-foot">
                  <a class="pl-team-mail" href="mailto:swapnilsingh.ph@gmail.com">swapnilsingh.ph@gmail.com</a>
                  <button type="button" class="pl-team-copy" data-team-copy="swapnilsingh.ph@gmail.com" aria-label="Copy Swapnil Kumar Singh email">Copy</button>
                </div>
              </article>
            </div>

            <div class="pl-org-branch" aria-hidden="true">
              <span class="pl-org-stem"></span>
              <span class="pl-org-hub"></span>
              <span class="pl-org-bar"></span>
              <span class="pl-org-drop pl-org-drop-l"></span>
              <span class="pl-org-drop pl-org-drop-r"></span>
            </div>

            <div class="pl-org-tier2">
              <article class="pl-team-card" data-team-card="ops" tabindex="0">
                <div class="pl-team-glow" aria-hidden="true"></div>
                <div class="pl-team-top">
                  <div class="pl-team-avatar">
                    <img src="assets/team/rajesh-kumawat.jpg?v=20261225r3" alt="Rajesh Kumar Kumawat, Head of Operations and Organizational Architecture at Periastra Labs" width="76" height="76" decoding="async"/>
                  </div>
                  <div class="pl-team-id">
                    <span class="pl-team-idx">02 · Operations</span>
                    <h3>Rajesh Kumar Kumawat</h3>
                    <p class="pl-team-role">Head of Operations &amp; Organizational Architecture</p>
                  </div>
                </div>
                <p class="pl-team-bio">Directs company operations, organizational design, institutional governance, and commercial pilot delivery workflows.</p>
                <div class="pl-team-tags">
                  <span>Operations</span>
                  <span>Org. Structure</span>
                  <span>Governance</span>
                </div>
                <div class="pl-team-foot">
                  <a class="pl-team-mail" href="mailto:rajeshkumarkumawat202@gmail.com">rajeshkumarkumawat202@gmail.com</a>
                  <button type="button" class="pl-team-copy" data-team-copy="rajeshkumarkumawat202@gmail.com" aria-label="Copy Rajesh Kumar Kumawat email">Copy</button>
                </div>
              </article>

              <article class="pl-team-card" data-team-card="tech" tabindex="0">
                <div class="pl-team-glow" aria-hidden="true"></div>
                <div class="pl-team-top">
                  <div class="pl-team-avatar">
                    <img src="assets/team/syed-taimoor-ali.jpg?v=20261225r3" alt="Syed Taimoor Nawaz Ali, Head of Technology and Systems Engineering at Periastra Labs" width="76" height="76" decoding="async"/>
                  </div>
                  <div class="pl-team-id">
                    <span class="pl-team-idx">03 · Technology</span>
                    <h3>Syed Taimoor Nawaz Ali</h3>
                    <p class="pl-team-role">Head of Technology &amp; Systems Engineering</p>
                  </div>
                </div>
                <p class="pl-team-bio">Directs core platform engineering, software performance optimization, systems reliability, and continuous technical improvement.</p>
                <div class="pl-team-tags">
                  <span>Platform Tech</span>
                  <span>Optimization</span>
                  <span>Systems</span>
                </div>
                <div class="pl-team-foot">
                  <a class="pl-team-mail" href="mailto:nsyedtaimoor@gmail.com">nsyedtaimoor@gmail.com</a>
                  <button type="button" class="pl-team-copy" data-team-copy="nsyedtaimoor@gmail.com" aria-label="Copy Syed Taimoor Nawaz Ali email">Copy</button>
                </div>
              </article>
            </div>
          </div>

          <div class="pl-team-rail" role="tablist" aria-label="Periastra Labs organizational pillars">
            <button type="button" class="pl-rail-node is-active" data-team-rail="exec">
              <span>01</span><strong>Physics Vision &amp; Executive Mandate</strong>
            </button>
            <span class="pl-rail-link" aria-hidden="true"></span>
            <button type="button" class="pl-rail-node" data-team-rail="ops">
              <span>02</span><strong>Operations &amp; Organizational Structure</strong>
            </button>
            <span class="pl-rail-link" aria-hidden="true"></span>
            <button type="button" class="pl-rail-node" data-team-rail="tech">
              <span>03</span><strong>Technology &amp; Continuous Improvement</strong>
            </button>
          </div>
        </div>
      </section>

      {workbench_directory_band("all-tools")}

      <section class="pl-tree-sec" id="connectome" aria-label="Periastra Labs neural research tree">
        <div class="wrap" style="margin-bottom:1.25rem">
          <p class="px-kicker">Connectome</p>
          <h2 class="px-h2" style="margin-bottom:0">Cross-domain physics &amp; symmetry map.</h2>
        </div>
        <div class="pl-tree-wrap">
          <div class="pl-tree-stage" data-pl-tree-stage>
            <canvas width="1360" height="740" role="img" aria-label="Interactive neural research tree mapping Periastra Labs domains, solvers, and cross-domain physical symmetries"></canvas>
            <div class="pl-tree-tip" data-pl-tree-tip hidden></div>
          </div>
          <div class="pl-tree-bar">
            <div class="pl-tree-filters" role="group" aria-label="Spotlight physics domain">{tree_filters}</div>
          </div>
        </div>
      </section>

      <section class="pl-portals-sec" id="portals" aria-label="Direct-entry animated solver and model portals">
        <div class="wrap">
          <p class="px-kicker">Portals</p>
          <h2 class="px-h2" style="margin-bottom:1.6rem">Interactive solvers &amp; research engines.</h2>
          <ul class="pl-boxes">{"".join(portal_boxes)}</ul>
          {engagement_trust_strip()}
        </div>
      </section>
    </div>

    <!-- Full-Resolution Capture Lightbox -->
    <div id="plLightbox" class="pl-lb" role="dialog" aria-modal="true" aria-labelledby="plLbTitle" hidden>
      <div class="pl-lb-inner">
        <div class="pl-lb-bar">
          <span id="plLbTitle">Periastra OS Capture</span>
          <button type="button" id="plLbClose">Close [Esc]</button>
        </div>
        <img id="plLbImg" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/%3E" alt="Periastra OS high-resolution capture"/>
      </div>
    </div>

    <script id="pl-tree-data" type="application/json">{tree_json}</script>
    <script>
      (function () {{
        var isFile = window.location.protocol === "file:";
        var assetPrefix = isFile ? "" : "/";
        function assetPath(p) {{
          if (!p || p.charAt(0) === "/" || /^https?:\\/\\//i.test(p)) return p;
          return assetPrefix + p.replace(/^\\.\\//, "");
        }}
        function routePath(p) {{
          if (!p || p.charAt(0) === "/" || /^https?:\\/\\//i.test(p)) return p;
          if (isFile) return p;
          var parts = p.split("#");
          var base = parts[0].replace(/^\\.\\//, "").replace(/\\.html$/i, "");
          var hash = parts.length > 1 ? "#" + parts.slice(1).join("#") : "";
          return "/" + base + hash;
        }}
        var DECK = {{
          traceproof: {{
            logo: assetPath("assets/periastra-suite/logo-traceproof.svg"),
            img: assetPath("assets/periastra-suite/traceproof_01_3d_twin.png"),
            tag: "Commercial v3.0 · Quantum &amp; FDTD PCB Multi-Physics OS",
            title: "Periastra TraceProof v3.0",
            copy: "Local C++20 and Apple Metal GPU pre-compliance workstation for real KiCad 8/9/10 and Altium IPC-2581 boards: 3D copper digital twin, return-path EMI, AC PDN verified against Berkeley ngspice-47, causal Djordjevic-Sarkar S-parameters and PRBS-7 eye diagrams, and constant-free (C = 1.000) Prager-Synge certification.",
            stats: [["Real-Board Solve", "0.9 s (4.4 MB)"], ["Auto-Fix Gain", "+50.0 dB EMI"], ["Gen-3 Speedup", "43.3x · div 2.2e-16"]],
            href: routePath("traceproof.html"),
            cta: "Open TraceProof OS →",
            secHref: routePath("traceproof.html#pricing"),
            secCta: "View Licensing ($49/mo)"
          }},
          coolops: {{
            logo: assetPath("assets/periastra-suite/logo-coolops.svg"),
            img: assetPath("assets/periastra-suite/coolops_04_quantum_adjoint_v3.png?v=20261225r2"),
            tag: "Commercial v3.0 · Quantum-to-MW Liquid-Cooling Supervisory OS",
            title: "Periastra CoolOps v3.0",
            copy: "Deterministic 9-domain liquid-cooling digital twin, 24-station quantum BTE/Kapitza graded cold-plate adjoint verified across 16 independent 3D OpenFOAM v2406 CHT runs (165k-cell 4-grid p=1.96–2.03, -1.86 °C Equal-ΔP, -2.62 °C Equal-Pump, -6.06 °C 2.4 kW Rubin-Ultra, -4.43 °C 3D transient N+1), and fail-closed CBF OS. Verified across 115/115 tests and 6/6 live Modbus-TCP + Ashrae 135 BACnet/IP + Redfish HIL FAT.",
            stats: [["Tests & Live OT FAT", "115/115 · 6/6 FAT"], ["3D OpenFOAM v2406", "16/16 · 165k G4"], ["Full 4-Stream TCO", "€378k–€544k /yr"]],
            href: routePath("coolops.html"),
            cta: "Open CoolOps OS →",
            secHref: routePath("coolops/deployment.html#pilot-request"),
            secCta: "Scope 14-Day Shadow Pilot"
          }},
          phyx: {{
            logo: assetPath("assets/periastra-suite/logo-phyx.svg"),
            img: assetPath("assets/periastra-suite/phyx_verifier_01_os.png"),
            tag: "Enterprise v3.0 · Dual-Solver RLVR OS & Prime Hub v2.0.0 Lab",
            title: "Periastra PhyX-Verifier v3.0",
            copy: "Nine parametrically infinite dual-solver conservation worlds catching 9/9 adversarial physics reward hackers plus our live Prime Intellect Hub v2.0.0 7-tool ToolEnv (Yee FDTD vs. 2D Complex Helmholtz PDE, RK4 vs. Implicit Crank-Nicolson 0.0001 V delta, 4 hidden corners, and SHA-256 Proof-of-Physics Certificates).",
            stats: [["Anti-Hack Rate", "9 / 9 (100.0%)"], ["Prime Hub v2.0", "160 / 160 · 7 Tools"], ["GRPO Provenance", "0.0 Drift · SHA-256"]],
            href: routePath("phyx-verifier.html"),
            cta: "Open PhyX-Verifier OS →",
            secHref: "https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-multiphysics-adjoint-rlvr",
            secCta: "Install on Prime Hub"
          }},
          gridproof: {{
            logo: assetPath("assets/periastra-suite/logo-gridproof.svg"),
            img: assetPath("assets/periastra-suite/gridproof_01_os.png"),
            tag: "Enterprise v7.0 · Grid-to-Silicon 345 kV EMT & 800VDC OS",
            title: "Periastra GridProof v7.0",
            copy: "Coupled 345 kV IEEE 118-Bus 3-phase EMT (354 nodes in 164 ms), 120 m FDTD 800VDC busway simulation at 0.15 m resolution, and 300 MW AI cluster load-step protection. Screens 100,000 contingencies in 291 ms (343k/s) on Apple Metal GPU with 0.0027 percent ngspice-47 parity.",
            stats: [["Metal GPU Rate", "343k /s Sweeps"], ["ngspice Parity", "0.0027% Max Delta"], ["Verification", "48 / 48 Pass"]],
            href: routePath("gridproof.html"),
            cta: "Open GridProof OS →",
            secHref: routePath("contact.html#inquire"),
            secCta: "Scope Substation Pilot"
          }}
        }};
        var curKey = "traceproof";
        var logoEl = document.getElementById("plDeckLogo");
        var img = document.getElementById("plDeckImg");
        var tag = document.getElementById("plDeckTag");
        var ttl = document.getElementById("plDeckTitle");
        var cpy = document.getElementById("plDeckCopy");
        var sts = document.getElementById("plDeckStats");
        var lnk = document.getElementById("plDeckLink");
        var slk = document.getElementById("plDeckSecLink");
        document.querySelectorAll("[data-pl-os]").forEach(function (b) {{
          b.addEventListener("click", function () {{
            var k = b.getAttribute("data-pl-os");
            var d = DECK[k];
            if (!d) return;
            curKey = k;
            document.querySelectorAll("[data-pl-os]").forEach(function (x) {{
              var on = x === b;
              x.classList.toggle("is-active", on);
              x.setAttribute("aria-selected", on ? "true" : "false");
            }});
            if (logoEl) {{ logoEl.src = d.logo; logoEl.alt = d.title + " logo"; }}
            img.src = d.img; img.alt = d.title + " live workstation capture";
            tag.textContent = d.tag; ttl.textContent = d.title; cpy.textContent = d.copy;
            sts.innerHTML = d.stats.map(function (s) {{ return "<div><dt>" + s[0] + "</dt><dd>" + s[1] + "</dd></div>"; }}).join("");
            lnk.href = d.href; lnk.textContent = d.cta;
            slk.href = d.secHref; slk.textContent = d.secCta;
          }});
        }});
        var lb = document.getElementById("plLightbox");
        var lbImg = document.getElementById("plLbImg");
        var lbTitle = document.getElementById("plLbTitle");
        function openLb() {{
          var d = DECK[curKey];
          if (!lb || !d) return;
          lbImg.src = d.img; lbTitle.textContent = d.title + " · 2880x1800 Live OS Capture";
          lb.hidden = false;
        }}
        function closeLb() {{ if (lb) lb.hidden = true; }}
        var zBtn = document.getElementById("plDeckZoom");
        if (zBtn) zBtn.addEventListener("click", openLb);
        if (img) img.addEventListener("click", openLb);
        var cBtn = document.getElementById("plLbClose");
        if (cBtn) cBtn.addEventListener("click", closeLb);
        if (lb) lb.addEventListener("click", function (ev) {{ if (ev.target === lb) closeLb(); }});
        window.addEventListener("keydown", function (ev) {{ if (ev.key === "Escape") closeLb(); }});

        // Dynamic Leadership cards: cursor spotlight + subtle 3D tilt + linked org rail + email copy
        var teamCards = Array.from(document.querySelectorAll("[data-team-card]"));
        var teamRail = Array.from(document.querySelectorAll("[data-team-rail]"));
        function focusLeader(key) {{
          teamCards.forEach(function (c) {{
            c.classList.toggle("is-focused", c.getAttribute("data-team-card") === key);
          }});
          teamRail.forEach(function (r) {{
            r.classList.toggle("is-active", r.getAttribute("data-team-rail") === key);
          }});
        }}
        teamCards.forEach(function (card) {{
          var key = card.getAttribute("data-team-card");
          card.addEventListener("mouseenter", function () {{ focusLeader(key); }});
          card.addEventListener("focusin", function () {{ focusLeader(key); }});
          card.addEventListener("mousemove", function (ev) {{
            var r = card.getBoundingClientRect();
            var x = ((ev.clientX - r.left) / r.width) * 100;
            var y = ((ev.clientY - r.top) / r.height) * 100;
            card.style.setProperty("--mx", x.toFixed(1) + "%");
            card.style.setProperty("--my", y.toFixed(1) + "%");
            var rx = ((0.5 - (ev.clientY - r.top) / r.height) * 5.0).toFixed(2);
            var ry = (((ev.clientX - r.left) / r.width - 0.5) * 6.0).toFixed(2);
            card.style.transform = "perspective(760px) rotateX(" + rx + "deg) rotateY(" + ry + "deg) translateY(-3px)";
          }});
          card.addEventListener("mouseleave", function () {{
            card.style.transform = "";
          }});
        }});
        teamRail.forEach(function (btn) {{
          btn.addEventListener("click", function () {{
            var key = btn.getAttribute("data-team-rail");
            focusLeader(key);
            var target = document.querySelector('[data-team-card="' + key + '"]');
            if (target) target.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
          }});
        }});
        document.querySelectorAll("[data-team-copy]").forEach(function (btn) {{
          btn.addEventListener("click", function (ev) {{
            ev.stopPropagation();
            var val = btn.getAttribute("data-team-copy") || "";
            if (navigator.clipboard && navigator.clipboard.writeText) {{
              navigator.clipboard.writeText(val).catch(function () {{}});
            }}
            var prev = btn.textContent;
            btn.textContent = "Copied";
            btn.classList.add("is-copied");
            setTimeout(function () {{
              btn.textContent = prev;
              btn.classList.remove("is-copied");
            }}, 1400);
          }});
        }});
      }})();
    </script>"""
    lab_css = """
  <style>
    .px-lab-hero { padding: 4.5rem 0 2.5rem; position: relative; overflow: hidden; }
    .pl-ambient-cv { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 0; opacity: .82; }
    .pl-stress-ctrl { display: inline-flex; align-items: center; gap: .45rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .pl-stress-ctrl input[type=range] { width: 72px; accent-color: var(--px-accent); }
    .pl-live-stage {
      background: #080706; border: 1px solid rgba(245, 190, 91, .24); border-radius: 14px; padding: 14px;
      box-shadow: 0 24px 70px rgba(0, 0, 0, .62);
    }
    .pl-gen3-cv { width: 100%; height: 320px; display: block; cursor: crosshair; border-radius: 8px; }
    .pl-live-kpis {
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem;
      margin: 12px 0 0; padding: 12px 6px 2px; border-top: 1px solid rgba(245, 190, 91, .14);
    }
    @media (max-width: 720px) { .pl-live-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pl-live-kpis dt { font-family: var(--font-mono); font-size: .64rem; text-transform: uppercase; letter-spacing: .09em; color: var(--ink-3); }
    .pl-live-kpis dd { margin: .25rem 0 0; font-family: var(--font-mono); font-size: 1rem; font-weight: 700; }
    .pl-par-grid { display: grid; grid-template-columns: 1.45fr .75fr; gap: 2rem; align-items: stretch; }
    @media (max-width: 960px) { .pl-par-grid { grid-template-columns: 1fr; } }
    .pl-pareto-box { background: #080706; border: 1px solid rgba(245, 190, 91, .22); border-radius: 12px; padding: 12px; }
    .pl-pareto-box canvas { width: 100%; height: 265px; display: block; cursor: crosshair; }
    .pl-pareto-tip { margin: 8px 4px 0; font-family: var(--font-mono); font-size: .74rem; color: #f5be5b; }
    .pl-emblem-card {
      background: #060505; border: 1px solid rgba(245, 190, 91, .28); border-radius: 14px; overflow: hidden;
      display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 22px 60px rgba(0, 0, 0, .6);
    }
    .pl-emblem-card img { width: 100%; height: auto; display: block; }
    .pl-emblem-foot {
      padding: 12px 16px; border-top: 1px solid rgba(245, 190, 91, .16);
      display: flex; flex-direction: column; gap: .5rem;
    }
    .pl-emblem-foot strong { display: block; font-size: .95rem; color: var(--px-ink); }
    .pl-emblem-foot span { display: block; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-3); }
    .pl-emblem-links { display: flex; gap: 1rem; }

    /* Silky Smooth Progressive Scroll Reveals, Sticky Sub-Nav & Proof Band */
    .pl-reveal { opacity: 1; transform: translateY(0); transition: opacity .55s cubic-bezier(.16,1,.3,1), transform .55s cubic-bezier(.16,1,.3,1); }
    .pl-reveal.pl-pending { opacity: 0; transform: translateY(14px); }
    .pl-reveal.is-visible { opacity: 1; transform: translateY(0); }
    .pl-sticky-nav {
      position: sticky; top: 58px; z-index: 30; backdrop-filter: blur(12px);
      background: rgba(9, 7, 5, .78); border-radius: 999px; padding: .62rem 1.15rem !important;
      border: 1px solid rgba(245, 190, 91, .16) !important; margin-top: 1.65rem !important;
      display: flex !important; flex-wrap: nowrap !important; align-items: center;
      justify-content: space-between; gap: .75rem 1.05rem !important;
      overflow-x: auto; scrollbar-width: none;
    }
    .pl-sticky-nav::-webkit-scrollbar { display: none; }
    .pl-sticky-nav a { white-space: nowrap; flex: 0 0 auto; font-size: .68rem !important; }
    .pl-sticky-nav a.is-current { color: var(--px-accent); }

    .pl-proof-band {
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1rem;
      margin-top: 1.8rem; padding: 1.25rem 1.35rem; border-radius: 14px;
      background: linear-gradient(145deg, rgba(22, 16, 12, .88), rgba(10, 8, 6, .92));
      border: 1px solid rgba(245, 190, 91, .2);
    }
    @media (max-width: 960px) { .pl-proof-band { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pl-proof-band strong { display: block; font-family: var(--font-mono); font-size: 1.45rem; color: var(--px-accent); font-variant-numeric: tabular-nums; }
    .pl-proof-band span { display: block; font-family: var(--font-mono); font-size: .67rem; color: var(--ink-3); margin-top: .22rem; letter-spacing: .04em; text-transform: uppercase; }

    /* Interactive 4-Stage Math Pipeline Inspector */
    .pl-math-box {
      margin-top: 1.5rem; border: 1px solid rgba(245, 190, 91, .2); border-radius: 12px;
      background: rgba(14, 11, 9, .86); overflow: hidden;
    }
    .pl-stage-tabs { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 1px solid rgba(245, 190, 91, .14); }
    @media (max-width: 820px) { .pl-stage-tabs { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .pl-stage-tabs button {
      background: transparent; border: 0; border-right: 1px solid rgba(245, 190, 91, .1);
      padding: .9rem 1rem; text-align: left; font-family: var(--font-mono); font-size: .74rem; color: var(--ink-3);
      cursor: pointer; transition: background .16s ease, color .16s ease;
    }
    .pl-stage-tabs button span { color: var(--px-accent); margin-right: .5rem; }
    .pl-stage-tabs button:hover { background: rgba(255, 122, 69, .08); color: var(--px-ink); }
    .pl-stage-tabs button.is-active { background: rgba(255, 122, 69, .18); color: var(--px-ink); font-weight: 700; }
    .pl-stage-detail { padding: 1.2rem 1.4rem; }
    .pl-eq-line {
      margin: 0 0 .85rem; padding: .8rem 1rem; border-radius: 7px; background: #070504;
      border: 1px solid rgba(245, 190, 91, .18); color: #f5be5b; font-family: var(--font-mono);
      font-size: .82rem; overflow-x: auto; white-space: pre-wrap;
    }
    .pl-stage-detail p { margin: 0 0 .65rem; font-size: .95rem; line-height: 1.6; color: var(--ink-2); max-width: 78ch; }
    .pl-eq-proof { font-family: var(--font-mono); font-size: .72rem; color: #6ee7b7; }

    /* Interactive ROI Simulator */
    .pl-roi-grid {
      display: grid; grid-template-columns: 1.15fr 1fr; gap: 2.2rem; align-items: center;
      padding: 1.8rem; border-radius: 16px; border: 1px solid rgba(245, 190, 91, .22);
      background: linear-gradient(155deg, rgba(20, 15, 11, .9), rgba(10, 8, 6, .95));
    }
    @media (max-width: 880px) { .pl-roi-grid { grid-template-columns: 1fr; } }
    .pl-roi-sliders { display: flex; flex-direction: column; gap: 1rem; }
    .pl-roi-sliders label { display: grid; grid-template-columns: 1fr auto; gap: .45rem 1rem; align-items: center; font-family: var(--font-mono); font-size: .76rem; color: var(--ink-2); }
    .pl-roi-sliders strong { color: var(--px-accent); }
    .pl-roi-sliders input[type=range] { grid-column: 1 / -1; width: 100%; accent-color: var(--px-accent); }
    .pl-roi-out { background: #080706; border: 1px solid rgba(245, 190, 91, .18); border-radius: 12px; padding: 1.4rem; }
    .pl-roi-big span { display: block; font-family: var(--font-mono); font-size: .68rem; text-transform: uppercase; letter-spacing: .1em; color: var(--ink-3); }
    .pl-roi-big strong { display: block; font-family: var(--font-mono); font-size: 2.3rem; color: #6ee7b7; margin: .35rem 0 .7rem; font-variant-numeric: tabular-nums; }
    .pl-roi-bar { height: 7px; border-radius: 999px; background: rgba(245, 190, 91, .14); overflow: hidden; margin-bottom: 1.2rem; }
    .pl-roi-fill { height: 100%; background: linear-gradient(90deg, #ff7a45, #f5be5b, #34d399); border-radius: 999px; transition: width .25s ease; }
    .pl-roi-stats { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin: 0 0 1.25rem; padding: .9rem 0; border-top: 1px solid var(--px-line); border-bottom: 1px solid var(--px-line); }
    .pl-roi-stats dt { font-family: var(--font-mono); font-size: .64rem; text-transform: uppercase; letter-spacing: .08em; color: var(--ink-3); }
    .pl-roi-stats dd { margin: .25rem 0 0; font-family: var(--font-mono); font-size: 1.05rem; color: var(--px-ink); font-weight: 700; }
    .pl-brand-ribbon {
      display: inline-flex; align-items: center; gap: .72rem; margin-bottom: 1.35rem;
      padding: .36rem 1.05rem .36rem .42rem; border-radius: 999px;
      background: rgba(18, 13, 10, .82); border: 1px solid rgba(245, 190, 91, .28);
      box-shadow: 0 8px 26px rgba(0, 0, 0, .42);
    }
    .pl-emblem-sm { width: 34px; height: 34px; border-radius: 50%; object-fit: cover; border: 1px solid rgba(255, 122, 69, .45); display: block; }
    .pl-brand-name { font-size: .9rem; font-weight: 700; letter-spacing: .12em; color: var(--px-ink); text-transform: uppercase; }
    .pl-deck-head { display: flex; align-items: center; gap: .9rem; margin-bottom: .8rem; }
    .pl-deck-head h3 { margin: 0; }
    .pl-prod-logo-lg { width: 46px; height: 46px; border-radius: 10px; display: block; flex-shrink: 0; }
    .pl-prod-title-row { display: flex; align-items: center; gap: .6rem; margin-bottom: .5rem; }
    .pl-prod-title-row h3 { margin: 0; }
    .pl-prod-logo { width: 30px; height: 30px; border-radius: 7px; display: block; flex-shrink: 0; }

    .px-kicker { font-family: var(--font-mono); font-size: .68rem; letter-spacing: .2em; text-transform: uppercase; color: var(--px-accent-soft); margin: 0 0 .8rem; }
    .px-hero-head {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2.5rem;
      margin-bottom: 2.3rem;
    }
    .px-h1 { font-size: clamp(2.85rem, 6vw, 4.75rem); font-weight: 400; line-height: .98; letter-spacing: -.032em; margin: 0 0 .9rem; color: var(--px-ink); }
    .px-h1 em { font-style: italic; color: var(--px-accent); }
    .px-h2 { font-size: clamp(1.65rem, 3.1vw, 2.5rem); font-weight: 400; line-height: 1.12; letter-spacing: -.022em; margin: 0 0 2rem; color: var(--px-ink); max-width: 26ch; }
    .px-lede { max-width: 58ch; font-size: 1.06rem; line-height: 1.58; color: var(--ink-2); margin: 0; }
    .px-hero-cta { display: flex; flex-direction: column; align-items: flex-end; gap: .75rem; }
    @media (max-width: 820px) { .px-hero-cta { align-items: flex-start; } }
    .px-quiet-link { font-family: var(--font-mono); font-size: .74rem; color: var(--px-accent); text-decoration: none; letter-spacing: .02em; transition: opacity .15s; }
    .px-quiet-link:hover { opacity: .78; text-decoration: underline; text-underline-offset: 4px; }

    /* Frameless Cinema Stage */
    .px-stage-wrap {
      position: relative;
      border-radius: 16px;
      border: 1px solid rgba(255, 245, 225, .11);
      background: #080706;
      overflow: hidden;
      box-shadow:
        -40px -20px 110px -40px rgba(46, 118, 228, .22),
        40px 20px 110px -40px rgba(232, 148, 60, .24),
        0 32px 80px rgba(0, 0, 0, .72);
    }
    .px-stage-bar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: .75rem;
      padding: .85rem 1.25rem;
      border-bottom: 1px solid rgba(255, 245, 225, .07);
      background: rgba(12, 10, 9, .85);
    }
    .px-mode-line { display: flex; flex-wrap: wrap; gap: 1.4rem; }
    .px-mode-line button {
      background: none; border: 0; padding: .2rem 0; position: relative;
      color: var(--ink-3); font-family: var(--font-mono); font-size: .74rem; letter-spacing: .04em; cursor: pointer;
      transition: color .18s;
    }
    .px-mode-line button:hover { color: var(--px-ink); }
    .px-mode-line button:focus, .px-rail button:focus, .px-underline-tabs button:focus, .pl-os-tabs button:focus { outline: none; box-shadow: none; }
    .px-mode-line button:focus-visible, .px-rail button:focus-visible, .px-underline-tabs button:focus-visible, .pl-os-tabs button:focus-visible { outline: 1.5px solid var(--px-accent); outline-offset: 4px; }
    .px-mode-line button.is-active { color: var(--px-ink); }
    .px-mode-line button.is-active::after {
      content: ""; position: absolute; left: 0; right: 0; bottom: -4px; height: 1.5px; background: var(--px-accent);
    }
    .px-stage-meta { display: flex; align-items: center; gap: .65rem; font-family: var(--font-mono); font-size: .7rem; color: var(--ink-3); }
    .px-dot { width: 6px; height: 6px; border-radius: 50%; background: #6ee7b7; box-shadow: 0 0 8px #6ee7b7; }
    .px-fps { color: #6ee7b7; font-variant-numeric: tabular-nums; }
    .px-ghost-btn {
      background: none; border: 1px solid rgba(255, 245, 225, .14); border-radius: 999px; padding: .18rem .65rem;
      color: var(--ink-2); font-family: var(--font-mono); font-size: .67rem; cursor: pointer;
    }
    .px-ghost-btn:hover { border-color: #f4be57; color: #f4be57; }
    .px-cv-wrap { background: #060505; cursor: ew-resize; }
    .px-cv-wrap canvas { width: 100%; display: block; }

    .px-telemetry { padding: 1.1rem 1.25rem 1rem; border-top: 1px solid rgba(255, 245, 225, .07); background: #090807; }
    .px-telem-cols { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem 1.5rem; margin: 0 0 .95rem; }
    @media (max-width: 760px) { .px-telem-cols { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .px-telem-cols dt { font-family: var(--font-mono); font-size: .62rem; text-transform: uppercase; letter-spacing: .1em; color: var(--ink-3); }
    .px-telem-cols dd { margin: .24rem 0 0; font-family: var(--font-mono); font-size: .88rem; color: #fbf5eb; font-variant-numeric: tabular-nums; }
    .px-telem-foot {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: .6rem;
      padding-top: .85rem; border-top: 1px solid rgba(255, 245, 225, .06);
    }
    .px-probe { font-family: var(--font-mono); font-size: .71rem; color: var(--ink-3); margin: 0; }

    .px-jump {
      display: flex; flex-wrap: wrap; gap: 1.6rem; justify-content: center;
      margin-top: 2.2rem; padding-top: 1.4rem; border-top: 1px solid var(--px-line-soft);
    }
    .px-jump a { font-family: var(--font-mono); font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-3); text-decoration: none; }
    .px-jump a:hover { color: var(--px-accent); }

    /* Commercial Flagship OS Deck & Product Grid */
    .pl-sec-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2rem; margin-bottom: 2rem; }
    .pl-os-tabs { display: flex; flex-wrap: wrap; gap: .45rem; }
    .pl-os-tabs button {
      background: rgba(18, 14, 11, .75); border: 1px solid var(--px-line); border-radius: 6px;
      padding: .55rem .9rem; font-family: var(--font-mono); font-size: .74rem; color: var(--ink-2); cursor: pointer;
      transition: all .16s ease;
    }
    .pl-os-tabs button:hover { border-color: var(--px-accent); color: var(--px-ink); }
    .pl-os-tabs button.is-active { background: rgba(255, 122, 69, .18); border-color: var(--px-accent); color: var(--px-accent); font-weight: 700; }

    .pl-deck {
      display: grid; grid-template-columns: 1.28fr 1fr; gap: 2rem; align-items: center;
      background: rgba(14, 11, 9, .86); border: 1px solid rgba(245, 190, 91, .22); border-radius: 16px;
      padding: 1.4rem; margin-bottom: 2rem; box-shadow: 0 22px 60px rgba(0, 0, 0, .55);
    }
    @media (max-width: 960px) { .pl-deck { grid-template-columns: 1fr; } }
    .pl-deck-vis { position: relative; border-radius: 10px; overflow: hidden; border: 1px solid rgba(255, 245, 225, .12); background: #070605; }
    .pl-deck-vis img { width: 100%; height: auto; display: block; cursor: zoom-in; }
    .pl-deck-zoom {
      position: absolute; right: 12px; bottom: 12px; background: rgba(9, 7, 5, .86); color: #f5be5b;
      border: 1px solid rgba(245, 190, 91, .45); border-radius: 6px; padding: .38rem .75rem;
      font-family: var(--font-mono); font-size: .7rem; cursor: pointer;
    }
    .pl-deck-zoom:hover { background: rgba(255, 122, 69, .24); color: #fff; }
    .pl-deck-tag { display: inline-block; font-family: var(--font-mono); font-size: .68rem; text-transform: uppercase; letter-spacing: .12em; color: var(--px-accent); margin-bottom: .55rem; }
    .pl-deck-info h3 { font-size: clamp(1.55rem, 2.4vw, 2.05rem); font-weight: 400; margin: 0 0 .8rem; color: var(--px-ink); }
    .pl-deck-info p { font-size: .98rem; line-height: 1.62; color: var(--ink-2); margin: 0 0 1.35rem; }
    .pl-deck-stats {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .8rem;
      padding: 1rem 0; margin: 0 0 1.35rem; border-top: 1px solid var(--px-line); border-bottom: 1px solid var(--px-line);
    }
    @media (max-width: 560px) { .pl-deck-stats { grid-template-columns: 1fr; } }
    .pl-deck-stats dt { font-family: var(--font-mono); font-size: .62rem; text-transform: uppercase; letter-spacing: .09em; color: var(--ink-3); }
    .pl-deck-stats dd { margin: .25rem 0 0; font-family: var(--font-mono); font-size: .92rem; color: #6ee7b7; font-weight: 700; }
    .pl-deck-cta { display: flex; flex-wrap: wrap; gap: .75rem; }

    .pl-prod-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1.2rem; margin-bottom: 1.6rem; }
    @media (max-width: 1080px) { .pl-prod-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 600px) { .pl-prod-grid { grid-template-columns: 1fr; } }
    .pl-prod-card {
      display: flex; flex-direction: column; text-decoration: none;
      background: rgba(16, 12, 10, .82); border: 1px solid var(--px-line); border-radius: 12px; overflow: hidden;
      transition: transform .16s ease, border-color .16s ease;
    }
    .pl-prod-card:hover { transform: translateY(-3px); border-color: var(--px-accent); }
    .pl-prod-thumb { position: relative; aspect-ratio: 16 / 10; overflow: hidden; background: #070605; border-bottom: 1px solid var(--px-line-soft); }
    .pl-prod-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .pl-prod-badge {
      position: absolute; left: 10px; top: 10px; padding: .2rem .55rem; border-radius: 4px;
      background: rgba(9, 7, 5, .86); border: 1px solid rgba(245, 190, 91, .35);
      font-family: var(--font-mono); font-size: .64rem; color: var(--px-accent);
    }
    .pl-prod-body { padding: 1rem 1.05rem 1.15rem; display: flex; flex-direction: column; flex: 1; }
    .pl-prod-body h3 { margin: 0 0 .45rem; font-size: 1.1rem; color: var(--px-ink); font-weight: 600; }
    .pl-prod-body p { margin: 0 0 .9rem; font-size: .88rem; line-height: 1.5; color: var(--ink-2); flex: 1; }
    .pl-prod-metrics { display: flex; flex-wrap: wrap; gap: .45rem; font-family: var(--font-mono); font-size: .68rem; color: #6ee7b7; }
    .pl-prod-metrics span { padding: .18rem .48rem; border-radius: 4px; background: rgba(52, 211, 153, .10); border: 1px solid rgba(52, 211, 153, .25); }

    .pl-core-strip {
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem;
      padding-top: 1.25rem; border-top: 1px solid var(--px-line);
    }
    @media (max-width: 900px) { .pl-core-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 520px) { .pl-core-strip { grid-template-columns: 1fr; } }
    .pl-core-strip a {
      display: flex; align-items: center; gap: .75rem; padding: .85rem .95rem; border-radius: 10px;
      border: 1px solid var(--px-line-soft); background: rgba(15, 12, 9, .62); text-decoration: none;
      transition: border-color .16s ease, transform .16s ease;
    }
    .pl-core-strip a:hover { border-color: var(--px-accent); transform: translateY(-1px); }
    .pl-core-strip a img {
      width: 34px; height: 34px; border-radius: 8px; object-fit: cover; flex: 0 0 auto;
      background: #000; border: 1px solid rgba(245, 190, 91, .35);
    }
    .pl-core-strip a > div { display: flex; flex-direction: column; gap: .18rem; min-width: 0; }
    .pl-core-strip strong { font-size: .95rem; color: var(--px-ink); }
    .pl-core-strip span { font-family: var(--font-mono); font-size: .7rem; color: var(--ink-3); }

    /* Six Sub-Company Divisions Grid (3D Emblem Studio Stage) */
    .pl-brand-sub {
      padding: .16rem .5rem; border-radius: 999px;
      border: 1px solid rgba(245, 190, 91, .32); background: rgba(245, 190, 91, .09);
      font-family: var(--font-mono); font-size: .64rem; letter-spacing: .07em;
      text-transform: uppercase; color: var(--px-accent);
    }
    .pl-div-apex {
      padding: 1.65rem 1.85rem 1.35rem; border-radius: 16px; margin-bottom: 1.85rem;
      background: radial-gradient(circle at 8% 35%, rgba(245, 190, 91, .12), transparent 42%),
                  linear-gradient(155deg, rgba(16, 12, 10, .96), rgba(7, 6, 5, .98));
      border: 1px solid rgba(245, 190, 91, .32);
      box-shadow: 0 20px 48px rgba(0, 0, 0, .42);
    }
    .pl-div-apex-brand { display: flex; align-items: center; gap: 1.35rem; flex-wrap: wrap; }
    .pl-div-apex-seal {
      width: 88px; height: 88px; border-radius: 18px; overflow: hidden; flex: 0 0 auto;
      background: #000; border: 1.5px solid rgba(245, 190, 91, .48);
      box-shadow: 0 0 28px rgba(245, 190, 91, .16), 0 8px 22px rgba(0, 0, 0, .55);
    }
    .pl-div-apex-seal img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .pl-div-tree-bar { display: flex; flex-direction: column; align-items: center; margin-top: 1.15rem; }
    .pl-div-tree-stem { width: 1px; height: 14px; background: linear-gradient(180deg, rgba(245, 190, 91, .6), rgba(52, 211, 153, .4)); }
    .pl-div-tree-rail { width: 78%; height: 1px; background: linear-gradient(90deg, transparent, rgba(245, 190, 91, .45), rgba(52, 211, 153, .45), transparent); }
    .pl-div-grid {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.35rem;
    }
    @media (max-width: 1080px) { .pl-div-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 680px) { .pl-div-grid { grid-template-columns: 1fr; } }
    .pl-div-card {
      display: flex; flex-direction: column; overflow: hidden;
      border-radius: 15px; background: rgba(13, 10, 8, .92);
      border: 1px solid var(--px-line);
      border-top: 2px solid var(--div-accent, var(--px-accent));
      box-shadow: 0 14px 34px rgba(0, 0, 0, .34);
      transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    }
    .pl-div-card:hover {
      transform: translateY(-4px);
      border-color: var(--div-accent, var(--px-accent));
      box-shadow: 0 22px 46px rgba(0, 0, 0, .52);
    }
    .pl-div-stage {
      position: relative; height: 186px; display: flex; align-items: center; justify-content: center;
      background: radial-gradient(circle at 50% 55%, rgba(245, 190, 91, .11), #000 68%);
      border-bottom: 1px solid var(--px-line-soft); overflow: hidden;
    }
    .pl-div-stage-code {
      position: absolute; top: 12px; left: 12px; z-index: 2;
      padding: .2rem .55rem; border-radius: 999px;
      background: rgba(8, 6, 5, .82); border: 1px solid rgba(245, 190, 91, .34);
      font-family: var(--font-mono); font-size: .62rem; letter-spacing: .08em; text-transform: uppercase;
      color: var(--px-accent); backdrop-filter: blur(6px);
    }
    .pl-div-3d {
      width: 174px; height: 174px; object-fit: contain; display: block;
      mix-blend-mode: lighten;
      transition: transform .35s cubic-bezier(.22, 1, .36, 1);
    }
    .pl-div-card:hover .pl-div-3d { transform: scale(1.06); }
    .pl-div-inner { padding: 1.15rem 1.25rem 1.2rem; display: flex; flex-direction: column; gap: .85rem; flex: 1; }
    .pl-div-id { min-width: 0; }
    .pl-div-id h3 { margin: 0; font-size: 1.25rem; line-height: 1.18; color: var(--px-ink); font-weight: 600; letter-spacing: -.01em; }
    .pl-div-ind { margin: .25rem 0 0; font-family: var(--font-mono); font-size: .72rem; letter-spacing: .03em; color: var(--px-accent); }
    .pl-div-sum { margin: 0; font-size: .87rem; line-height: 1.56; color: var(--ink-2); }
    .pl-div-metrics {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .5rem;
      margin: 0; padding: .65rem .72rem; border-radius: 9px;
      background: rgba(7, 5, 4, .78); border: 1px solid var(--px-line-soft);
    }
    .pl-div-metrics dt {
      font-family: var(--font-mono); font-size: .58rem; text-transform: uppercase;
      letter-spacing: .05em; color: var(--ink-3);
    }
    .pl-div-metrics dd {
      margin: .18rem 0 0; font-family: var(--font-mono); font-size: .74rem;
      font-weight: 600; color: #6ee7b7;
    }
    .pl-div-sw-wrap { display: flex; flex-direction: column; gap: .48rem; flex: 1; }
    .pl-div-sw-label {
      font-family: var(--font-mono); font-size: .62rem; letter-spacing: .08em;
      text-transform: uppercase; color: var(--ink-3);
    }
    .pl-div-sw-list { display: flex; flex-wrap: wrap; gap: .42rem; }
    .pl-div-sw-pill {
      display: inline-flex; align-items: center; gap: .38rem;
      padding: .3rem .58rem; border-radius: 6px; text-decoration: none;
      background: rgba(255, 255, 255, .035); border: 1px solid var(--px-line-soft);
      transition: border-color .15s ease, background .15s ease;
    }
    .pl-div-sw-pill:hover { border-color: var(--px-accent); background: rgba(245, 190, 91, .10); }
    .pl-div-sw-pill strong { font-size: .75rem; color: var(--px-ink); font-weight: 600; }
    .pl-div-sw-pill span { font-family: var(--font-mono); font-size: .6rem; color: var(--ink-3); }
    .pl-div-foot { padding-top: .6rem; border-top: 1px solid var(--px-line-soft); }
    .px-underline-tabs button { display: inline-flex; align-items: center; gap: .48rem; }
    .pl-tab-emblem { width: 22px; height: 22px; border-radius: 6px; object-fit: cover; border: 1px solid rgba(245, 190, 91, .35); background: #000; flex: 0 0 auto; }
    .pl-vert-div-head { display: flex; align-items: center; gap: 1rem; margin-bottom: .85rem; }
    .pl-vert-div-head img { width: 68px; height: 68px; border-radius: 14px; object-fit: cover; background: #000; border: 1.5px solid rgba(245, 190, 91, .4); box-shadow: 0 8px 22px rgba(0, 0, 0, .4); flex: 0 0 auto; }
    .pl-vert-div-head strong { display: block; font-size: 1.18rem; color: var(--px-ink); }
    .pl-vert-div-head span { display: block; font-family: var(--font-mono); font-size: .74rem; color: var(--px-accent); margin-top: .15rem; }
    .pl-vert-grid {
      display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 2.25rem; align-items: center;
    }
    @media (max-width: 960px) { .pl-vert-grid { grid-template-columns: 1fr; gap: 1.5rem; } }
    .pl-vert-left { display: flex; flex-direction: column; gap: .95rem; }
    .pl-vert-left .px-vert-copy { margin: 0; }
    .pl-vert-metrics { max-width: 460px; }
    .pl-vert-visual {
      margin: 0; border-radius: 14px; overflow: hidden;
      background: #050404; border: 1px solid rgba(245, 190, 91, .28);
      box-shadow: 0 20px 50px rgba(0, 0, 0, .52);
    }
    .pl-vert-visual img {
      width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; display: block;
    }
    .pl-vert-visual figcaption {
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: .4rem 1rem;
      padding: .68rem 1rem; background: rgba(10, 8, 6, .95);
      border-top: 1px solid var(--px-line-soft);
      font-family: var(--font-mono); font-size: .66rem; color: var(--ink-2);
    }
    .pl-vert-visual figcaption span:first-child { color: var(--px-accent); font-weight: 600; text-transform: uppercase; letter-spacing: .06em; }

    /* Interactive 5-Layer Isometric Stack Diagram */
    .pl-stack-diagram {
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      padding: 1.1rem 1rem .9rem; border-radius: 14px;
      background: radial-gradient(circle at 50% 50%, rgba(245, 190, 91, .08), rgba(8, 6, 5, .92) 72%);
      border: 1px solid var(--px-line);
    }
    .pl-stack-diagram svg { width: 100%; max-width: 340px; height: auto; display: block; }
    .pl-iso-layer { cursor: pointer; transition: transform .22s ease; }
    .pl-iso-layer:hover { transform: translateY(-3px); }
    .pl-iso-face {
      fill: rgba(16, 13, 10, .92); stroke: rgba(245, 190, 91, .28); stroke-width: 1.3;
      transition: fill .2s ease, stroke .2s ease, stroke-width .2s ease;
    }
    .pl-iso-layer:hover .pl-iso-face { stroke: rgba(245, 190, 91, .75); fill: rgba(28, 21, 15, .95); }
    .pl-iso-layer.is-active .pl-iso-face {
      fill: rgba(34, 24, 15, .96); stroke: url(#stAct); stroke-width: 2.4;
      filter: drop-shadow(0 0 12px rgba(245, 190, 91, .25));
    }
    .pl-iso-num {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 9px;
      letter-spacing: 1.2px; text-transform: uppercase; fill: #a69582; font-weight: 600;
    }
    .pl-iso-lbl {
      font-family: system-ui, -apple-system, sans-serif; font-size: 10.5px;
      fill: #d8cfc3; font-weight: 500;
    }
    .pl-iso-layer.is-active .pl-iso-num { fill: #34d399; }
    .pl-iso-layer.is-active .pl-iso-lbl { fill: #fff6e8; font-weight: 600; }
    .pl-stack-hint {
      margin-top: .35rem; font-family: var(--font-mono); font-size: .62rem;
      letter-spacing: .05em; color: var(--ink-3); text-align: center;
    }

    /* Gen-3 Pipeline & Comparison Table */
    .pl-pipe {
      list-style: none; padding: 0; margin: 0 0 2rem;
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1.15rem;
    }
    @media (max-width: 960px) { .pl-pipe { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 540px) { .pl-pipe { grid-template-columns: 1fr; } }
    .pl-pipe li {
      padding: 1.2rem; border-radius: 10px; border: 1px solid var(--px-line);
      background: rgba(16, 12, 10, .72);
    }
    .pl-pipe span { display: block; font-family: var(--font-mono); font-size: .68rem; text-transform: uppercase; letter-spacing: .12em; color: var(--px-accent); margin-bottom: .45rem; }
    .pl-pipe strong { display: block; font-size: 1.08rem; color: var(--px-ink); margin-bottom: .45rem; }
    .pl-pipe p { margin: 0; font-size: .88rem; line-height: 1.52; color: var(--ink-2); }

    .pl-cmp-wrap { overflow-x: auto; border: 1px solid var(--px-line); border-radius: 12px; background: rgba(14, 11, 9, .78); }
    .pl-cmp-tbl { width: 100%; border-collapse: collapse; font-family: var(--font-mono); font-size: .78rem; }
    .pl-cmp-tbl th, .pl-cmp-tbl td { padding: .85rem 1rem; border-bottom: 1px solid var(--px-line-soft); text-align: left; }
    .pl-cmp-tbl th { font-size: .68rem; text-transform: uppercase; letter-spacing: .08em; color: var(--ink-3); background: rgba(9, 7, 5, .6); }
    .pl-cmp-tbl tr.is-gen3 { background: rgba(52, 211, 153, .06); }

    /* Brand Identity Section */
    .pl-id-grid { display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 3rem; align-items: center; }
    @media (max-width: 800px) { .pl-id-grid { grid-template-columns: 1fr; gap: 1.75rem; } }
    .pl-id-emblem {
      border-radius: 18px; overflow: hidden; border: 1px solid rgba(245, 190, 91, .32);
      box-shadow: 0 20px 55px rgba(0, 0, 0, .62); background: #080706;
    }
    .pl-id-emblem img { width: 100%; height: auto; display: block; }
    .pl-motto {
      margin: 0 0 1.25rem; padding: .9rem 1.25rem; border-left: 2.5px solid var(--px-accent);
      background: rgba(255, 122, 69, .06); font-size: 1.22rem; font-style: italic; color: var(--px-ink); line-height: 1.45;
    }
    .pl-id-downloads { display: flex; flex-wrap: wrap; gap: 1.4rem; }

    /* Lightbox Modal */
    :root[data-theme="light"] .pl-live-stage,
    :root[data-theme="light"] .pl-pareto-box,
    :root[data-theme="light"] .px-stage-wrap {
      --bg: #08090b;
      --ink: #f5f2ec;
      --ink-1: #f5f2ec;
      --ink-2: #cfc7ba;
      --ink-3: #a39a8c;
      --on-ink: #08090b;
      --px-ink: #f5f2ec;
      --px-accent: #f5be5b;
      color: #f5f2ec;
    }
    .pl-lb {
      position: fixed; inset: 0; z-index: 9999; background: rgba(5, 4, 3, .88); backdrop-filter: blur(6px);
      display: flex; align-items: center; justify-content: center; padding: 24px;
    }
    .pl-lb[hidden] { display: none; }
    .pl-lb-inner {
      max-width: 1240px; width: 100%; background: #100c0a; border: 1px solid rgba(245, 190, 91, .38);
      border-radius: 12px; overflow: hidden; box-shadow: 0 28px 80px rgba(0, 0, 0, .85);
    }
    .pl-lb-bar {
      display: flex; justify-content: space-between; align-items: center; padding: 10px 16px;
      border-bottom: 1px solid rgba(245, 190, 91, .2); font-family: var(--font-mono); font-size: .78rem; color: #f5be5b;
    }
    .pl-lb-bar button {
      background: transparent; color: #f6f0e6; border: 1px solid rgba(245, 190, 91, .35);
      border-radius: 5px; padding: 4px 10px; font-family: var(--font-mono); font-size: .72rem; cursor: pointer;
    }
    .pl-lb-inner img { width: 100%; height: auto; display: block; max-height: 82vh; object-fit: contain; background: #070504; }

    /* Spacious Sections */
    .px-sec { padding: 4.5rem 0; border-top: 1px solid var(--px-line); scroll-margin-top: 84px; }
    .px-split { display: grid; grid-template-columns: minmax(0, 270px) minmax(0, 1fr) minmax(0, 340px); gap: 2.25rem; align-items: start; }
    @media (max-width: 1120px) { .px-split { grid-template-columns: minmax(0, 260px) minmax(0, 1fr); } .pl-stack-diagram { grid-column: 1 / -1; } }
    @media (max-width: 820px) { .px-split { grid-template-columns: minmax(0, 1fr); gap: 1.75rem; } }
    .px-rail { display: flex; flex-direction: column; }
    .px-rail button {
      display: flex; align-items: baseline; gap: .9rem; text-align: left;
      background: none; border: 0; border-bottom: 1px solid var(--px-line);
      padding: 1rem .4rem; color: var(--ink-3); font-size: .95rem; cursor: pointer;
      transition: color .18s, border-color .18s;
    }
    .px-rail button span { font-family: var(--font-mono); font-size: .68rem; color: var(--ink-3); }
    .px-rail button:hover { color: var(--px-ink); }
    .px-rail button.is-active { color: var(--px-ink); border-bottom-color: var(--px-accent); }
    .px-rail button.is-active span { color: var(--px-accent); }

    .px-layer[hidden], .px-vert-body[hidden] { display: none; }
    .px-layer h3 { font-size: clamp(1.35rem, 2.2vw, 1.75rem); font-weight: 400; line-height: 1.24; color: var(--px-ink); margin: 0 0 .9rem; }
    .px-layer p { font-size: 1rem; line-height: 1.66; color: var(--ink-2); max-width: 60ch; margin: 0 0 1.8rem; }
    .px-inline-stats {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.25rem;
      padding: 1.25rem 0; margin: 0 0 1.5rem;
      border-top: 1px solid var(--px-line); border-bottom: 1px solid var(--px-line);
    }
    @media (max-width: 600px) { .px-inline-stats { grid-template-columns: minmax(0, 1fr); } }
    .px-inline-stats dt { font-family: var(--font-mono); font-size: .64rem; text-transform: uppercase; letter-spacing: .1em; color: var(--ink-3); }
    .px-inline-stats dd { margin: .25rem 0 0; font-family: var(--font-mono); font-size: 1.05rem; color: var(--px-ok); }
    .px-links { display: flex; flex-wrap: wrap; gap: 1.5rem; }
    .px-links a { font-family: var(--font-mono); font-size: .78rem; color: var(--px-accent); text-decoration: none; }
    .px-links a:hover { text-decoration: underline; text-underline-offset: 4px; }

    .px-underline-tabs {
      display: flex; flex-wrap: wrap; gap: 1.8rem;
      border-bottom: 1px solid var(--px-line); margin-bottom: 2rem;
    }
    .px-underline-tabs button {
      background: none; border: 0; padding: 0 0 .9rem; position: relative;
      color: var(--ink-3); font-family: var(--font-mono); font-size: .78rem; cursor: pointer;
    }
    .px-underline-tabs button:hover { color: var(--px-ink); }
    .px-underline-tabs button.is-active { color: var(--px-ink); }
    .px-underline-tabs button.is-active::after {
      content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; background: var(--px-accent);
    }
    .px-vert-copy { font-size: 1.12rem; line-height: 1.66; color: var(--ink-2); max-width: 66ch; margin: 0 0 1.5rem; }

    .px-dir-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 1.5rem 2rem; margin-bottom: 2.5rem; }
    .px-dir-lede { font-size: .98rem; color: var(--ink-2); margin: 0; max-width: 58ch; }
    .px-dir-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 2rem 2.25rem; }
    @media (max-width: 1080px) { .px-dir-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 620px) { .px-dir-grid { grid-template-columns: minmax(0, 1fr); } }
    .px-dir-col h3 {
      font-family: var(--font-mono); font-size: .66rem; text-transform: uppercase; letter-spacing: .14em; color: var(--px-accent-soft);
      margin: 0 0 .85rem; padding-bottom: .65rem; border-bottom: 1px solid var(--px-line);
    }
    .px-dir-col ul { list-style: none; margin: 0; padding: 0; }
    .px-dir-col li { border-bottom: 1px solid var(--px-line-soft); }
    .px-dir-col a {
      display: flex; justify-content: space-between; align-items: center; gap: .6rem;
      padding: .62rem 0; font-size: .88rem; color: var(--ink-2); text-decoration: none; transition: color .15s;
    }
    .px-dir-col a span { font-family: var(--font-mono); font-size: .74rem; color: var(--ink-3); transition: transform .15s, color .15s; }
    .px-dir-col a:hover { color: var(--px-ink); }
    .px-dir-col a:hover span { color: var(--px-accent); transform: translateX(3px); }

    /* Light Mode editorial surface overrides for Periastra Labs */
    :root[data-theme="light"] .pl-ambient-cv { opacity: .45; }
    :root[data-theme="light"] .pl-brand-ribbon {
      background: rgba(255, 252, 247, .94); border-color: rgba(165, 92, 28, .28);
      box-shadow: 0 6px 20px rgba(34, 24, 14, .08);
    }
    :root[data-theme="light"] .pl-sticky-nav {
      background: rgba(251, 247, 240, .94); border-color: rgba(140, 110, 78, .22) !important;
      box-shadow: 0 6px 18px rgba(34, 24, 14, .07);
    }
    :root[data-theme="light"] .pl-proof-band {
      background: linear-gradient(145deg, #fffdf9, #f5ede0);
      border-color: rgba(140, 110, 78, .24);
      box-shadow: 0 10px 28px rgba(34, 24, 14, .06);
    }
    :root[data-theme="light"] .pl-os-tabs button {
      background: #fffcf7; border-color: rgba(140, 110, 78, .26); color: #4a3f35;
    }
    :root[data-theme="light"] .pl-os-tabs button:hover {
      background: #faf1e4; border-color: var(--px-accent); color: #1a1410;
    }
    :root[data-theme="light"] .pl-os-tabs button.is-active {
      background: rgba(200, 75, 24, .12); border-color: #c84b18; color: #9c380e;
    }
    :root[data-theme="light"] .pl-deck {
      background: #fffdf9; border-color: rgba(140, 110, 78, .26);
      box-shadow: 0 16px 40px rgba(34, 24, 14, .08);
    }
    :root[data-theme="light"] .pl-deck-stats dd { color: #0f7653; }
    :root[data-theme="light"] .pl-prod-card {
      background: #fffdf9; border-color: rgba(140, 110, 78, .24);
      box-shadow: 0 8px 24px rgba(34, 24, 14, .05);
    }
    :root[data-theme="light"] .pl-prod-metrics { color: #0f7653; }
    :root[data-theme="light"] .pl-prod-metrics span {
      background: rgba(15, 118, 83, .08); border-color: rgba(15, 118, 83, .24);
    }
    :root[data-theme="light"] .pl-core-strip a {
      background: #fffcf7; border-color: rgba(140, 110, 78, .22);
    }
    :root[data-theme="light"] .pl-div-apex {
      background: linear-gradient(155deg, #fffdf9, #f5ede0); border-color: rgba(140, 110, 78, .28);
      box-shadow: 0 14px 34px rgba(34, 24, 14, .08);
    }
    :root[data-theme="light"] .pl-div-card {
      background: #fffdf9; border-color: rgba(140, 110, 78, .26);
      box-shadow: 0 10px 28px rgba(34, 24, 14, .07);
    }
    :root[data-theme="light"] .pl-div-stage {
      background: radial-gradient(circle at 50% 55%, rgba(245, 190, 91, .16), #050404 70%);
      border-bottom-color: rgba(140, 110, 78, .24);
    }
    :root[data-theme="light"] .pl-div-stage-code {
      color: #f5be5b; background: rgba(10, 8, 6, .88); border-color: rgba(245, 190, 91, .45);
    }
    :root[data-theme="light"] .pl-div-ind { color: #9c380e; }
    :root[data-theme="light"] .pl-stack-diagram {
      background: linear-gradient(155deg, #fffdf9, #f5ede0); border-color: rgba(140, 110, 78, .26);
    }
    :root[data-theme="light"] .pl-iso-face { fill: #fffdf9; stroke: rgba(140, 110, 78, .35); }
    :root[data-theme="light"] .pl-iso-layer.is-active .pl-iso-face { fill: #18130f; stroke: url(#stAct); }
    :root[data-theme="light"] .pl-iso-lbl { fill: #2c241d; }
    :root[data-theme="light"] .pl-iso-layer.is-active .pl-iso-lbl { fill: #fff6e8; }
    :root[data-theme="light"] .pl-vert-visual { border-color: rgba(140, 110, 78, .32); box-shadow: 0 16px 38px rgba(34, 24, 14, .12); }
    :root[data-theme="light"] .pl-div-metrics {
      background: #f6efe3; border-color: rgba(140, 110, 78, .22);
    }
    :root[data-theme="light"] .pl-div-metrics dd { color: #0f7653; }
    :root[data-theme="light"] .pl-div-sw-pill {
      background: #faf4ea; border-color: rgba(140, 110, 78, .24);
    }
    :root[data-theme="light"] .pl-div-sw-pill:hover {
      background: #f4e6d0; border-color: #c84b18;
    }
    :root[data-theme="light"] .pl-pipe li,
    :root[data-theme="light"] .pl-math-box,
    :root[data-theme="light"] .pl-cmp-wrap {
      background: #fffdf9; border-color: rgba(140, 110, 78, .24);
    }
    :root[data-theme="light"] .pl-stage-tabs button {
      border-right-color: rgba(140, 110, 78, .18); color: #54493e;
    }
    :root[data-theme="light"] .pl-stage-tabs button.is-active {
      background: rgba(200, 75, 24, .11); color: #1a1410;
    }
    :root[data-theme="light"] .pl-eq-line {
      background: #f5ede0; border-color: rgba(140, 110, 78, .28); color: #7c3510;
    }
    :root[data-theme="light"] .pl-eq-proof { color: #0f7653; }
    :root[data-theme="light"] .pl-cmp-tbl th { background: #f5ede0; color: #5c4f42; }
    :root[data-theme="light"] .pl-cmp-tbl tr.is-gen3 { background: rgba(15, 118, 83, .07); }
    :root[data-theme="light"] .pl-roi-grid {
      background: linear-gradient(155deg, #fffdf9, #f5ede0); border-color: rgba(140, 110, 78, .26);
    }
    :root[data-theme="light"] .pl-roi-out {
      background: #fffcf7; border-color: rgba(140, 110, 78, .24);
    }
    :root[data-theme="light"] .pl-roi-big strong { color: #0f7653; }
    :root[data-theme="light"] .pl-emblem-card {
      background: #fffdf9; border-color: rgba(140, 110, 78, .28);
      box-shadow: 0 16px 38px rgba(34, 24, 14, .09);
    }
    :root[data-theme="light"] .pl-emblem-foot { border-top-color: rgba(140, 110, 78, .2); }
    :root[data-theme="light"] .pl-live-kpis dt { color: #c8bba8; }
    :root[data-theme="light"] .pl-live-stage { box-shadow: 0 18px 44px rgba(34, 24, 14, .14); }
    .pl-team-sec { padding-top: 2.5rem; padding-bottom: 2.6rem; }
    .pl-team-head {
      display: flex; align-items: flex-end; justify-content: space-between; gap: 1rem;
      flex-wrap: wrap; margin-bottom: 1.35rem;
    }
    .pl-team-status {
      display: inline-flex; align-items: center; gap: .5rem;
      font-family: var(--mono); font-size: .72rem; letter-spacing: .09em; text-transform: uppercase;
      color: var(--px-muted); border: 1px solid rgba(255, 255, 255, .1);
      padding: .36rem .78rem; border-radius: 999px; background: rgba(255, 255, 255, .025);
    }
    .pl-team-dot {
      width: 7px; height: 7px; border-radius: 50%; background: #6ee7b7;
      box-shadow: 0 0 0 0 rgba(110, 231, 183, .55);
      animation: plTeamPulse 2.4s ease-out infinite;
    }
    @keyframes plTeamPulse {
      0% { box-shadow: 0 0 0 0 rgba(110, 231, 183, .55); }
      70% { box-shadow: 0 0 0 7px rgba(110, 231, 183, 0); }
      100% { box-shadow: 0 0 0 0 rgba(110, 231, 183, 0); }
    }
    .pl-org-tree {
      max-width: 920px; margin: 0 auto;
    }
    .pl-org-apex {
      display: flex; justify-content: center;
    }
    .pl-team-ceo {
      width: 100%; max-width: 470px;
    }
    .pl-org-branch {
      position: relative; height: 42px; width: 100%; max-width: 920px; margin: 0 auto;
    }
    .pl-org-stem {
      position: absolute; left: 50%; top: 0; width: 1px; height: 21px;
      transform: translateX(-50%);
      background: linear-gradient(180deg, rgba(212, 162, 106, .75), rgba(212, 162, 106, .35));
    }
    .pl-org-hub {
      position: absolute; left: 50%; top: 21px; width: 7px; height: 7px; border-radius: 50%;
      transform: translate(-50%, -50%);
      background: var(--px-accent); box-shadow: 0 0 12px rgba(212, 162, 106, .7);
    }
    .pl-org-bar {
      position: absolute; left: 25%; right: 25%; top: 21px; height: 1px;
      background: linear-gradient(90deg, rgba(212, 162, 106, .35), rgba(212, 162, 106, .72), rgba(212, 162, 106, .35));
    }
    .pl-org-drop {
      position: absolute; top: 21px; width: 1px; height: 21px;
      background: linear-gradient(180deg, rgba(212, 162, 106, .45), rgba(212, 162, 106, .78));
    }
    .pl-org-drop-l { left: 25%; }
    .pl-org-drop-r { right: 25%; }
    .pl-org-tier2 {
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.15rem;
    }
    .pl-team-card {
      position: relative; overflow: hidden; display: flex; flex-direction: column; gap: .68rem;
      padding: 1.05rem 1.2rem .95rem; border-radius: 16px;
      background: linear-gradient(155deg, rgba(255, 255, 255, .036), rgba(212, 162, 106, .026));
      border: 1px solid rgba(255, 255, 255, .085);
      transition: transform .22s ease, border-color .24s ease, box-shadow .24s ease, background .24s ease;
      will-change: transform;
    }
    .pl-team-glow {
      position: absolute; inset: 0; pointer-events: none; opacity: 0;
      background: radial-gradient(240px circle at var(--mx, 50%) var(--my, 28%), rgba(212, 162, 106, .16), transparent 72%);
      transition: opacity .25s ease;
    }
    .pl-team-card:hover .pl-team-glow,
    .pl-team-card.is-focused .pl-team-glow { opacity: 1; }
    .pl-team-card::before {
      content: ""; position: absolute; inset: 0 0 auto 0; height: 1px;
      background: linear-gradient(90deg, transparent, rgba(212, 162, 106, .6), transparent);
      opacity: .45; transition: opacity .24s ease;
    }
    .pl-team-card.is-focused,
    .pl-team-card:hover {
      border-color: rgba(212, 162, 106, .52);
      box-shadow: 0 16px 36px rgba(0, 0, 0, .38), 0 0 0 1px rgba(212, 162, 106, .14);
    }
    .pl-team-card.is-focused::before,
    .pl-team-card:hover::before { opacity: 1; }
    .pl-team-top { position: relative; z-index: 1; display: flex; align-items: center; gap: .95rem; }
    .pl-team-avatar {
      flex: 0 0 76px; width: 76px; height: 76px; border-radius: 50%; overflow: hidden;
      padding: 2px;
      background: linear-gradient(135deg, rgba(212, 162, 106, .85), rgba(212, 162, 106, .18));
      box-shadow: 0 8px 22px rgba(0, 0, 0, .44);
    }
    .pl-team-avatar-lg {
      flex: 0 0 84px; width: 84px; height: 84px;
      background: linear-gradient(135deg, rgba(236, 185, 118, .98), rgba(212, 162, 106, .28));
      box-shadow: 0 10px 26px rgba(0, 0, 0, .48), 0 0 18px rgba(212, 162, 106, .2);
    }
    .pl-team-avatar img {
      width: 100%; height: 100%; object-fit: cover; border-radius: 50%; display: block;
      background: #14151a;
      transition: transform .35s cubic-bezier(.22, 1, .36, 1);
    }
    .pl-team-card:hover .pl-team-avatar img,
    .pl-team-card.is-focused .pl-team-avatar img { transform: scale(1.06); }
    .pl-team-id { min-width: 0; }
    .pl-team-idx {
      display: block; font-family: var(--mono); font-size: .64rem; letter-spacing: .12em;
      text-transform: uppercase; color: var(--px-accent); margin-bottom: .16rem;
    }
    .pl-team-id h3 {
      margin: 0 0 .2rem; font-family: var(--serif); font-size: 1.18rem;
      font-weight: 500; line-height: 1.15; color: var(--px-ink);
    }
    .pl-team-role {
      margin: 0; font-size: .77rem; line-height: 1.32; color: rgba(238, 224, 206, .86); font-weight: 500;
    }
    .pl-team-bio {
      position: relative; z-index: 1; margin: 0; font-size: .8rem; line-height: 1.5; color: var(--px-muted); flex: 1;
    }
    .pl-team-tags {
      position: relative; z-index: 1; display: flex; flex-wrap: wrap; gap: .38rem;
    }
    .pl-team-tags span {
      font-family: var(--mono); font-size: .64rem; letter-spacing: .04em;
      color: rgba(238, 224, 206, .8); background: rgba(255, 255, 255, .04);
      border: 1px solid rgba(255, 255, 255, .09); border-radius: 6px; padding: .18rem .48rem;
      transition: border-color .2s ease, color .2s ease;
    }
    .pl-team-card.is-focused .pl-team-tags span,
    .pl-team-card:hover .pl-team-tags span {
      border-color: rgba(212, 162, 106, .34); color: var(--px-ink);
    }
    .pl-team-foot {
      position: relative; z-index: 1; padding-top: .62rem; border-top: 1px solid rgba(255, 255, 255, .07);
      display: flex; align-items: center; justify-content: space-between; gap: .5rem;
    }
    .pl-team-mail {
      font-family: var(--mono); font-size: .7rem; color: var(--px-accent);
      text-decoration: none; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
      transition: opacity .18s ease;
    }
    .pl-team-mail:hover { opacity: .82; text-decoration: underline; }
    .pl-team-copy {
      flex: 0 0 auto; font-family: var(--mono); font-size: .64rem; letter-spacing: .06em; text-transform: uppercase;
      color: var(--px-muted); background: rgba(255, 255, 255, .04);
      border: 1px solid rgba(255, 255, 255, .12); border-radius: 6px; padding: .22rem .5rem;
      cursor: pointer; transition: border-color .18s ease, color .18s ease, background .18s ease;
    }
    .pl-team-copy:hover { border-color: var(--px-accent); color: var(--px-ink); }
    .pl-team-copy.is-copied { border-color: #6ee7b7; color: #6ee7b7; background: rgba(110, 231, 183, .1); }
    .pl-team-rail {
      margin-top: .95rem; display: flex; align-items: center; gap: .6rem;
      padding: .55rem .8rem; border-radius: 12px;
      background: rgba(255, 255, 255, .02); border: 1px solid rgba(255, 255, 255, .07);
    }
    .pl-rail-node {
      flex: 1; display: inline-flex; align-items: center; justify-content: center; gap: .48rem;
      padding: .36rem .65rem; border-radius: 8px; border: 1px solid transparent;
      background: transparent; color: var(--px-muted); cursor: pointer;
      font-size: .74rem; transition: all .2s ease;
    }
    .pl-rail-node span {
      font-family: var(--mono); font-size: .65rem; color: var(--px-accent);
    }
    .pl-rail-node strong { font-weight: 500; }
    .pl-rail-node:hover { color: var(--px-ink); background: rgba(255, 255, 255, .035); }
    .pl-rail-node.is-active {
      color: var(--px-ink); background: rgba(212, 162, 106, .1);
      border-color: rgba(212, 162, 106, .34);
    }
    .pl-rail-link {
      flex: 0 0 22px; height: 1px;
      background: linear-gradient(90deg, rgba(212, 162, 106, .2), rgba(212, 162, 106, .6), rgba(212, 162, 106, .2));
    }
    @media (max-width: 820px) {
      .pl-org-tier2 { grid-template-columns: 1fr; }
      .pl-org-bar, .pl-org-drop { display: none; }
      .pl-org-branch { height: 28px; }
      .pl-org-stem { height: 28px; }
      .pl-org-hub { top: 14px; }
      .pl-team-rail { flex-direction: column; align-items: stretch; }
      .pl-rail-link { display: none; }
    }
    :root[data-theme="light"] .pl-team-status {
      background: #fffcf7; border-color: rgba(140, 110, 78, .26); color: #5c4f42;
    }
    :root[data-theme="light"] .pl-team-card {
      background: linear-gradient(155deg, #fffdf9, #faf2e6);
      border-color: rgba(140, 110, 78, .24);
      box-shadow: 0 8px 24px rgba(34, 24, 14, .05);
    }
    :root[data-theme="light"] .pl-team-card.is-focused,
    :root[data-theme="light"] .pl-team-card:hover {
      border-color: #c84b18; box-shadow: 0 14px 32px rgba(34, 24, 14, .1);
    }
    :root[data-theme="light"] .pl-team-id h3 { color: #1a1410; }
    :root[data-theme="light"] .pl-team-role { color: #3c3127; }
    :root[data-theme="light"] .pl-team-tags span {
      background: #f5ede0; border-color: rgba(140, 110, 78, .24); color: #4a3f35;
    }
    :root[data-theme="light"] .pl-team-foot { border-top-color: rgba(140, 110, 78, .18); }
    :root[data-theme="light"] .pl-team-mail { color: #9c380e; }
    :root[data-theme="light"] .pl-team-copy {
      background: #fffcf7; border-color: rgba(140, 110, 78, .28); color: #5c4f42;
    }
    :root[data-theme="light"] .pl-team-rail {
      background: #fffdf9; border-color: rgba(140, 110, 78, .22);
    }
    :root[data-theme="light"] .pl-rail-node.is-active {
      background: rgba(200, 75, 24, .1); border-color: rgba(200, 75, 24, .34); color: #1a1410;
    }
  </style>"""
    lab_seo = (
        '\n  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">'
        '\n  <meta name="keywords" content="Periastra Labs, TraceProof, CoolOps, PhyX-Verifier, GridProof, PCB EMI pre-compliance, KiCad EMI simulator, Altium IPC-2581, PDN impedance ngspice, Prager-Synge error certification, certified physical AI, liquid-cooled AI data centers, RLVR physics verifier, IEEE 118-Bus EMT">'
        '\n  <script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Organization",
                    "@id": f"{SITE}lab.html#periastra",
                    "name": "Periastra Labs",
                    "url": f"{SITE}lab.html",
                    "logo": f"{SITE}assets/periastra-suite/periastra-emblem-3d.jpg",
                    "founder": {"@type": "Person", "name": NAME, "jobTitle": "Founder, Chief Executive Officer & Chief Physicist", "email": "mailto:swapnilsingh.ph@gmail.com", "url": SITE},
                    "member": [
                        {"@type": "Person", "name": NAME, "jobTitle": "Founder, Chief Executive Officer & Chief Physicist", "email": "mailto:swapnilsingh.ph@gmail.com"},
                        {"@type": "Person", "name": "Rajesh Kumar Kumawat", "jobTitle": "Head of Operations & Organizational Architecture", "email": "mailto:rajeshkumarkumawat202@gmail.com"},
                        {"@type": "Person", "name": "Syed Taimoor Nawaz Ali", "jobTitle": "Head of Technology & Systems Engineering", "email": "mailto:nsyedtaimoor@gmail.com"},
                    ],
                    "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
                    "knowsAbout": [
                        "PCB EMI Pre-Compliance", "KiCad and Altium IPC-2581 Field Solvers",
                        "AC PDN Cavity Impedance", "Prager-Synge Error Certification",
                        "Liquid-Cooled AI Data Centers", "Scientific RLVR Verification",
                        "345 kV Electromagnetic Transients"
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": "How does Periastra TraceProof verify KiCad and Altium IPC-2581 PCBs before EMC testing?",
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": "Periastra TraceProof parses .kicad_pcb and IPC-2581 files locally in C++20 and Apple Metal GPU, solving return-path EMI, AC PDN cavity impedance cross-checked with Berkeley ngspice-47, 2D Laplace trace impedance, causal Djordjevic-Sarkar S-parameters and eye diagrams, coupled DC IR-drop, and constant-free Prager-Synge error certification in under one second."
                            }
                        },
                        {
                            "@type": "Question",
                            "name": "How does Periastra Gen-3 Certified Physical AI differ from black-box neural PDE surrogates?",
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": "Periastra treats fast neural operators strictly as untrusted warm-starts, certifies constant-free (C = 1.000) Prager-Synge equilibrated-flux error bounds with discrete divergence below 1e-15, and repairs only flagged out-of-distribution cells via localized Schwarz subdomains, delivering 5x to 54x speedup with proven theorem containment."
                            }
                        }
                    ]
                }
            ]
        }, ensure_ascii=False)
        + "</script>"
    )
    page("lab.html", body, title=f"Periastra Labs — Certified Physical AI & Multi-Physics OS | {NAME}",
         description="Periastra Labs: TraceProof PCB EMI/PDN OS for KiCad & Altium IPC-2581, CoolOps AI Data-Center Cooling OS, PhyX-Verifier 9-World RLVR OS, and GridProof 345 kV EMT OS with constant-free Prager-Synge certification.",
         active="lab", og_image="assets/periastra-suite/periastra-emblem-3d.jpg",
         extra=lab_seo + lab_css + '\n  <script defer src="assets/v3/periastra-lab-dynamics.js?v=' + v("assets/v3/periastra-lab-dynamics.js") + '"></script>\n  <script defer src="assets/v3/periastra-lab.js?v=' + v("assets/v3/periastra-lab.js") + '"></script>\n  <script defer src="assets/periastra-suite/lab-gen3-live.js?v=' + v("assets/periastra-suite/lab-gen3-live.js") + '"></script>' + ld_graph(website=True, service=True, org=True))



def build_private():
    body = f"""
    <section class="page-head private-head"><div class="wrap">
      <h1 data-wb-title>PI &amp; client dossier</h1>
      <p class="lede" data-wb-note>Confidential workflows, reproduction scripts and work in progress. Looking for public case studies? See <a href="work.html">Work</a>.</p>
      <form class="private-form" data-private-form autocomplete="off">
        <label for="pw">Access code</label>
        <div class="private-row"><input id="pw" type="password" required minlength="10" autocomplete="current-password"><button class="btn btn-primary" type="submit">Open dossier</button></div>
        <p class="private-status" data-private-status aria-live="polite"></p>
      <p class="private-request">Need an access key? <a href="contact.html?area=Technical%20review&amp;timeline=Within%202%20weeks&amp;summary=Requesting%20an%20access%20passphrase%20for%20the%20encrypted%20PI%20%26%20Client%20Dossier.%0A%0AOrganisation%20%2F%20purpose%3A%20#inquire">Request access key →</a> · <a href="coolops-vault.html">Open CoolOps Executive Vault →</a> · <a href="os.html">Operations OS →</a></p>
      </form>
      <div class="dossier-preview" aria-label="What is inside the encrypted dossier">
        <article class="dossier-card"><h3>Solver Workflows</h3><p>Interactive flow graphs, convergence gates, and C++/OpenFOAM/PyTorch recipes.</p></article>
        <article class="dossier-card"><h3>Reproduction Scripts</h3><p>Exact CLI commands, stacks, and harnesses for technical due diligence.</p></article>
        <article class="dossier-card"><h3>Active Manuscripts</h3><p>Pre-submission derivations, progress trackers, and open mathematical directions.</p></article>
        <article class="dossier-card"><h3>Local AES-256-GCM</h3><p>Zero-knowledge browser decryption; your key never touches any server.</p></article>
      </div>
      <div class="wb-meta" data-wb-meta hidden><span data-wb-updated></span><button class="btn" type="button" data-wb-print>Print or save as PDF</button><button class="btn" type="button" data-wb-lock>Close portfolio</button></div>
    </div></section>
    <div data-workbench hidden>
      <nav class="pf-subnav" aria-label="Portfolio sections"><div class="wrap"><ol data-wb-toc></ol></div></nav>
      <div class="wrap pf-body" data-wb-panels></div>
    </div>"""
    page("private.html", body, title=f"Research portfolio | {NAME}", description="Research portfolio of Swapnil Kumar Singh. Access is by invitation.", noindex=True,
         active="portfolio", extra='\n  <script defer src="assets/v3/private.js?v=' + v("assets/v3/private.js") + '"></script>')


def build_os():
    body = """
    <section class="page-head private-head" data-os-locked><div class="wrap">
      <h1>Private Founder OS</h1>
      <p class="lede">Encrypted founder workspace for Periastra Labs divisions, planning, IP tracking, and playbooks. Public research and platforms are at <a href="lab.html">Periastra Labs</a>.</p>
      <form class="private-form" data-os-form autocomplete="off">
        <label for="os-pw">Passphrase</label>
        <div class="private-row"><input id="os-pw" type="password" required minlength="10" autocomplete="current-password"><button class="btn btn-primary" type="submit">Open console</button></div>
        <p class="private-status" data-os-status aria-live="polite"></p>
      </form>
    </div></section>
    <div data-os-stage hidden></div>"""
    extra = (
        '\n  <link rel="stylesheet" href="assets/v3/skilltree-os.css?v=' + v("assets/v3/skilltree-os.css") + '">'
        '\n  <script defer src="assets/v3/skilltree-os.js?v=' + v("assets/v3/skilltree-os.js") + '"></script>'
    )
    page(
        "os.html",
        body,
        title=f"Private Founder OS | {NAME}",
        description="Private founder workspace for Swapnil Kumar Singh.",
        noindex=True,
        extra=extra,
    )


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
    pub_total = len(pubs["articles"]) + len(pubs["preprints"]) + len(pubs["in_review"]) + len(pubs["talks"])
    body = f"""
    <div class="wrap lost">
      <p class="code" aria-hidden="true">404</p>
      <h1>There is nothing at this address.</h1>
      <p>This path may have moved or been archived. Jump directly to Periastra Labs production engines, technical advisory services, or press <kbd>⌘K</kbd> / <kbd>/</kbd> to search across all {workbench_tool_count()} solvers, {len(PROJECTS)} case studies, and {pub_total} publications.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/services.html#architecture-matrix">Explore Services &amp; Matrix →</a>
        <button class="btn" type="button" data-open-cmdk>Search Site (⌘K / /)</button>
        <a class="btn" href="/impact.html">Commercial Impact</a>
        <a class="btn" href="/contact.html?preset=audit#inquire">Scope a Sprint</a>
        <a class="btn" href="/">Home</a>
      </div>
      <section class="flagship-strip lost-recovery" aria-label="Periastra Labs flagship systems">
        <div class="flagship-strip-head">
          <div>
            <span class="flagship-eyebrow">Periastra Labs · Production Engines</span>
            <h2>Jump to a Core Platform</h2>
          </div>
          <a class="text-link" href="/lab.html">Explore Full Lab →</a>
        </div>
        <ul class="flagship-grid lost-grid">
          <li>
            <a class="flagship-item" href="/coolops.html">
              <div>
                <div class="flagship-meta">Commercial v3.0 · Proprietary · Patent Pending</div>
                <div class="flagship-title-row"><strong>Periastra CoolOps</strong><span class="flagship-arrow" aria-hidden="true">→</span></div>
                <p class="flagship-desc">9-domain liquid-cooling multiphysics OS, 3D hall digital twin, Slurm/K8s admission &amp; 35,040-hr European verification.</p>
              </div>
              <div class="flagship-stat"><b>0 / 35,040</b> EU ERA5 hrs · <b>0 / 2,000</b> false-safe · <b>0.338 ms</b> rollback</div>
            </a>
          </li>
          <li>
            <a class="flagship-item" href="/pnn.html">
              <div>
                <div class="flagship-meta">Certified PNN · Apache-2.0</div>
                <div class="flagship-title-row"><strong>Periastra PNN</strong><span class="flagship-arrow" aria-hidden="true">→</span></div>
                <p class="flagship-desc">Differentiable First-Law projection (&Pi;<sub>FVM</sub>), split-conformal bounds &amp; exact solver fallback.</p>
              </div>
              <div class="flagship-stat"><b>0 / 200</b> unsafe clears vs 43 / 200 Soft-PINN · <b>7.60&times;10<sup>&minus;15</sup></b> error</div>
            </a>
          </li>
          <li>
            <a class="flagship-item" href="/rlvr.html">
              <div>
                <div class="flagship-meta"><code>pip install periastra-rlvr</code> · PyPI</div>
                <div class="flagship-title-row"><strong>Periastra RLVR</strong><span class="flagship-arrow" aria-hidden="true">→</span></div>
                <p class="flagship-desc">9 parametrically infinite physics environments with AST, <code>python -I</code> &amp; Physical IPT gates.</p>
              </div>
              <div class="flagship-stat"><b>0 / 190 (0.0%)</b> red-team cheat rate vs 114 / 190 naive graders</div>
            </a>
          </li>
          <li>
            <a class="flagship-item" href="/lawbench.html">
              <div>
                <div class="flagship-meta">LawBench · 646 FVM Runs</div>
                <div class="flagship-title-row"><strong>Periastra Guard</strong><span class="flagship-arrow" aria-hidden="true">→</span></div>
                <p class="flagship-desc">Double-precision MAC curl &amp; Debye enthalpy projectors with Mahalanobis OOD gating.</p>
              </div>
              <div class="flagship-stat"><b>2.7&times;10<sup>&minus;17</sup></b> MAC curl residual · <b>1.26&times;10<sup>&minus;13</sup>%</b> max thermal leak</div>
            </a>
          </li>
        </ul>
        <div class="case-engine-links" style="margin:1.25rem 0 0">
          <a href="/work.html">25 Case Studies →</a>
          <a href="/research.html">Complete Research &amp; Publication Ledger →</a>
          <a href="/essays.html">Technical Essays →</a>
          <a href="/about.html">About Swapnil Kumar Singh →</a>
        </div>
      </section>
    </div>"""
    # 404 is served at arbitrary depths, so it uses root-absolute asset paths.
    out = head(title=f"Page not found | {NAME}", description="This page does not exist.", path="404.html", prefix="/", noindex=True)
    out += header(None, "/") + '\n  <main id="main">' + body + "\n  </main>" + footer("/")
    (ROOT / "404.html").write_text(out, "utf8", newline="\n")


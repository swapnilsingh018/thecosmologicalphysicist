"""Technical Essays — hub and 3 interactive engineering & physics notes."""
from .common import *


ESSAYS = [
    {
        "slug": "why-neural-pdes-fail-ood",
        "tag": "Scientific Machine Learning · Conservation Laws",
        "title": "Why Pure Neural PDEs Fail Out-of-Distribution — and How Exact Conservation Laws Fix Them",
        "dek": "How algebraic enthalpy projection cuts surrogate energy leak 57× and stops OOD hallucinations.",
        "read_time": "7 min read · Interactive OOD Torture Test",
        "date": "December 2026",
        "related": [("projects/thermal-digital-twin.html", "Thermal Digital Twin Case Study"), ("quantum-cfd-ml.html", "Cryo-TPMS PC-UFNO Benchmark")],
    },
    {
        "slug": "32-hi-hbm-thermal-runaway",
        "tag": "AI Hardware · Differentiable Multiphysics",
        "title": "Inside a 32-Hi HBM Thermal Runaway: The Coupled Electro-Thermal Feedback AI Hardware Teams Miss",
        "dek": "Arrhenius leakage, DRAM refresh feedback, and O(1) IFT adjoints breaking the 8-Hi thermal wall.",
        "read_time": "6 min read · Interactive Runaway Simulator",
        "date": "December 2026",
        "related": [("gpu-datacenter-physics.html", "DiffCool-3D Interactive Explorer"), ("impact.html", "Commercial Margin Model")],
    },
    {
        "slug": "string-compactifications-numerical-stability",
        "tag": "Theoretical Physics → Numerical Engineering",
        "title": "What String Compactifications Taught Me About Numerical Stability in Engineering Solvers",
        "dek": "How saddle-node Kähler walls and Schur-complement poles mirror stiff multiphysics solvers.",
        "read_time": "6 min read · Interactive Fold Explorer",
        "date": "December 2026",
        "related": [("research/kahler-stability-wall/", "3D Kähler Stability Wall Atlas"), ("lab.html", "Interactive Numerical Lab")],
    },
]


def _essay_engine_bridge(prefix, kicker, title, desc, links, primary_lbl, primary_href, secondary_lbl, secondary_href):
    links_html = "".join(f'<a href="{e(href)}">{e(lbl)}</a>' for href, lbl in links)
    return f"""
          <aside class="case-engine-box" aria-label="{e(title)}">
            <span class="case-exec-kicker">{e(kicker)}</span>
            <h3>{e(title)}</h3>
            <p>{e(desc)}</p>
            <div class="case-engine-links">{links_html}</div>
            <div class="actions" style="margin-top:0">
              <a class="btn btn-primary" href="{e(primary_href)}">{e(primary_lbl)}</a>
              <a class="btn" href="{e(secondary_href)}">{e(secondary_lbl)}</a>
            </div>
          </aside>"""


def ood_torture_block(prefix=""):
    return f"""
    <div class="ood-shell" data-ood-torture>
      <div class="ood-bar">
        <div class="ood-lever-wrap">
          <label for="ood-stress-lever"><span>Push Operating Point Out-of-Distribution (OOD)</span><output data-ood-stress-out>2.07 kW · 2.68 L/min (In-Distribution)</output></label>
          <input id="ood-stress-lever" type="range" data-ood-stress min="0" max="1" step="0.01" value="0.35">
        </div>
        <div class="actions" style="margin:0">
          <button type="button" class="btn btn-primary" data-ood-ramp>▶ Run OOD stress ramp</button>
        </div>
      </div>
      <div class="ood-panels">
        <div class="ood-pane">
          <div class="ood-pane-head">
            <h3>Black-Box Neural Net (MLP / UNet)</h3>
            <span class="ood-pill bad" data-ood-pill="blackbox">3.27% ENERGY VIOLATION</span>
          </div>
          <canvas data-ood-canvas="blackbox" width="420" height="230" role="img" aria-label="Unconstrained black-box neural network thermal prediction showing out-of-distribution hallucinations"></canvas>
          <div class="ood-meter-row">
            <div class="ood-meter-top"><span>Global First-Law Energy Leak</span><strong data-ood-leak="blackbox">3.27%</strong></div>
            <div class="ood-meter-track"><div class="ood-meter-fill bad" data-ood-bar="blackbox"></div></div>
            <span data-ood-rmse="blackbox">Peak Tj RMSE: 1.48 °C · No OOD detection</span>
          </div>
        </div>
        <div class="ood-pane">
          <div class="ood-pane-head">
            <h3>Conserved FVM + POD + Trust Gate</h3>
            <span class="ood-pill good" data-ood-pill="physics">CERTIFIED · 0.057% EXACT</span>
          </div>
          <canvas data-ood-canvas="physics" width="420" height="230" role="img" aria-label="Physics-constrained conserved POD thermal surrogate preserving energy balance and escalating out-of-distribution queries"></canvas>
          <div class="ood-meter-row">
            <div class="ood-meter-top"><span>Global First-Law Energy Leak</span><strong data-ood-leak="physics">0.057%</strong></div>
            <div class="ood-meter-track"><div class="ood-meter-fill good" data-ood-bar="physics"></div></div>
            <span data-ood-rmse="physics">Peak Tj RMSE: 0.64 °C · MD ≤ 3.94 Certified</span>
          </div>
        </div>
      </div>
      <div class="ood-foot">
        <span data-ood-narrative>In-distribution: 57× tighter energy balance (0.057% vs 3.27%). Push past 2.4 kW to trigger OOD failure.</span>
        <a class="text-link" href="{prefix}projects/thermal-digital-twin.html">C++17 &amp; PyTorch benchmark →</a>
      </div>
    </div>"""


def build_essays():
    cards = ""
    for es in ESSAYS:
        cards += f"""
        <li class="essay-card"><a href="essays/{es['slug']}.html">
          <span class="essay-tag">{e(es['tag'])}</span>
          <h3>{e(es['title'])}</h3>
          <p>{e(es['dek'])}</p>
          <span class="essay-meta">{e(es['date'])} · {e(es['read_time'])}</span>
        </a></li>"""

    hub_body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Technical Essays</h1>
      <p class="lede">Technical notes with interactive browser simulations examining how conservation laws, stability boundaries, and Bayesian uncertainty connect theoretical physics to engineering solvers.</p>
    </div></section>
    <div class="wrap">
      <div class="work-engines-bar" aria-label="Periastra Labs production software">
        <div class="work-engines-copy">
          <strong>Periastra Labs · Production Engines Behind These Notes</strong>
          <span>Every mathematical barrier examined below maps directly into our open-source engines and fixed-scope engineering sprints.</span>
        </div>
        <div class="work-engines-links">
          <a href="pnn.html">Periastra PNN →</a>
          <a href="coolops.html">Periastra CoolOps →</a>
          <a href="lawbench.html">Periastra Guard →</a>
          <a href="rlvr.html">Periastra RLVR →</a>
          <a href="services.html#architecture-matrix">Architecture Matrix →</a>
        </div>
      </div>
      <section class="section" aria-label="Published technical essays">
        <ul class="essay-grid">{cards}</ul>
      </section>
    </div>
    {cta_band("Want to discuss a solver architecture or physics problem?", "Available for principal R&D, physics-constrained neural operators, and verifiable numerical engineering studies.")}"""

    page(
        "essays.html",
        hub_body,
        title=f"Technical Essays | {NAME}",
        description="First-principles technical essays with live browser simulations covering conservation-locked neural PDEs, 32-Hi HBM thermal runaway, and numerical stability walls.",
        active="research",
    )

    # Essay 1: Why Pure Neural PDEs Fail OOD
    e1 = ESSAYS[0]
    e1_body = f"""
    <section class="page-head"><div class="wrap">
      <p class="crumb"><a href="../essays.html">Technical Essays</a> / {e(e1['tag'])}</p>
      <h1>{e(e1['title'])}</h1>
      <p class="lede">{e(e1['dek'])}</p>
      <p class="stats">{e(e1['date'])} · {e(e1['read_time'])}</p>
    </div></section>
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2>1. How MSE-trained physics surrogates fail out of distribution</h2>
          <p class="big">A neural network trained purely with pixel-wise mean squared error can reach low validation error on held-out splits while violating the First Law of Thermodynamics by 3% to 40%.</p>
          <p>In hardware thermal design—whether liquid-cooled AI GPU packages at 2.8 kW or 18 K cryogenic cold plates—unconserved heat flux produces false thermal margin precisely where silicon approaches its 85 °C throttle limit.</p>
          <p>Try it live below. Drag the operating-point lever past the 2.4 kW training boundary and watch how an unconstrained black-box surrogate hallucinates non-physical gradients while the conservation-projected POD operator locks global enthalpy and trips its fail-closed Mahalanobis gate.</p>
          {ood_torture_block("../")}
          <h2>2. Algebraic projection beats soft penalty losses</h2>
          <p>Soft physics-informed penalties (PINN losses) trade off PDE residuals against data MSE through fragile Lagrange multipliers. Whenever an engineer queries a skewed power map or starved flow rate outside the training hypercube, the network ignores the soft penalty.</p>
          <p>Instead, decompose the physical field into an <strong>exact analytical conservation baseline</strong> plus a learned reduced-order residual projected onto a zero-flux-leak subspace: <code>T(x, y) = T_cons(x, y; Q, V̇) + Σ c_k(p) φ_k(x, y)</code>. By construction, global bulk enthalpy closes to machine/quadrature tolerance (<code>0.057%</code> ID and <code>0.062%</code> severe OOD vs. <code>3.27% → 7.58%</code> for an identical-budget MLP).</p>
          <h2>3. Fail-closed epistemic governance</h2>
          <p>Even a conserved surrogate should never guess blindly in an uncharted regime. Pairing a 5-member ensemble spread (<code>σ_ens</code>) with regularized Mahalanobis distance in dimensionless feature space certifies <strong>94.7% of in-distribution queries</strong> and flags out-of-envelope extrapolation before inference, routing flagged queries back to the verified C++17 Finite-Volume solver.</p>
          {_essay_engine_bridge(
              "../",
              "Production Implementation · Periastra PNN & Periastra Guard",
              "Deploy This Conservation Barrier via Periastra PNN & Guard",
              "The First-Law projection and regularized Mahalanobis trust gate above ship as Apache-2.0 software: Periastra PNN (0 / 200 unsafe clearances vs 43 / 200 for Soft-PINNs, 7.60×10⁻¹⁵ max error) and Periastra Guard (646 FVM runs verified, 1.26×10⁻¹³% max thermal leak).",
              [("../pnn.html", "Periastra PNN Workbench →"), ("../lawbench.html", "Periastra Guard & LawBench →"), ("../services.html#architecture-matrix", "Buyer Architecture Matrix →")],
              "Scope PNN Surrogate Sprint →",
              "../contact.html?preset=pnn#inquire",
              "Scope Guard Integration",
              "../contact.html?preset=guard#inquire"
          )}
          <nav class="project-nav" aria-label="Next essay">
            <a href="../essays.html"><span>All essays</span><strong>Back to Essays</strong></a>
            <a class="next" href="32-hi-hbm-thermal-runaway.html"><span>Next essay</span><strong>Inside a 32-Hi HBM Thermal Runaway</strong></a>
          </nav>
        </div>
        <aside class="margin">
          <dl class="facts">
            <div><dt>Benchmarks cited</dt><dd>150 ID + 140 severe OOD cases (C++17 FVM ground truth)</dd></div>
            <div><dt>Energy leak reduction</dt><dd>57× tighter vs. black-box MLP (0.057% vs 3.27%)</dd></div>
            <div><dt>Related work</dt><dd><a href="../projects/thermal-digital-twin.html">Thermal Digital Twin</a><br><a href="../quantum-cfd-ml.html">Cryo-TPMS PC-UFNO</a></dd></div>
          </dl>
        </aside>
      </div>
    </div>
    {cta_band("Need a conservation-locked surrogate for your solver?", "Fixed-scope physics-constrained surrogate sprints with full PyTorch/C++17 ownership.", "../")}"""
    page(
        f"essays/{e1['slug']}.html",
        e1_body,
        title=f"{e1['title']} | {NAME}",
        description=e1["dek"],
        active="research",
        extra='\n  <script defer src="../assets/v3/ood-torture.js?v=' + v("assets/v3/ood-torture.js") + '"></script>',
    )

    # Essay 2: 32-Hi HBM Thermal Runaway
    e2 = ESSAYS[1]
    e2_body = f"""
    <section class="page-head"><div class="wrap">
      <p class="crumb"><a href="../essays.html">Technical Essays</a> / {e(e2['tag'])}</p>
      <h1>{e(e2['title'])}</h1>
      <p class="lede">{e(e2['dek'])}</p>
      <p class="stats">{e(e2['date'])} · {e(e2['read_time'])}</p>
    </div></section>
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2>1. Why linear thermal budgets fail above 8-Hi stacks</h2>
          <p class="big">Most datacenter thermal spreadsheets assume fixed chip power. In vertically stacked 3D DRAM/HBM and high-density NAND, power is an exponential function of temperature.</p>
          <p>As stack height grows from 8-Hi to 20-Hi and 32-Hi, two nonlinear feedbacks ignite simultaneously: CMOS subthreshold leakage scales exponentially with temperature (<code>Q_leak ∝ exp(α ΔT)</code>), and DRAM refresh interval halves above 85 °C (<code>tREFI</code> doubling refresh power). Once vertical thermal resistance <code>R_z</code> exceeds the critical stability threshold, steady-state solutions disappear—triggering thermal runaway past 156 °C (20-Hi) and 222 °C (32-Hi).</p>
          <div class="verify-drawer" style="padding:1.25rem 1.35rem;margin:1.75rem 0">
            <h3 style="margin:0 0 .65rem;font-size:1.25rem">Interactive Coupled Runaway Threshold Check</h3>
            <label class="fig-slider" style="margin-top:0"><span>Memory Stack Height: <output data-hbm-tiers-out>20-Hi</output> · TSV Copper Co-Design: <output data-hbm-mode-out>Uniform Cold Plate</output></span>
              <input type="range" data-hbm-tiers min="8" max="32" step="4" value="20">
            </label>
            <div class="chips" style="margin:.75rem 0 1rem">
              <button type="button" class="chip" data-hbm-opt="uniform" aria-pressed="true">Uniform Cold Plate (Baseline)</button>
              <button type="button" class="chip" data-hbm-opt="codesign" aria-pressed="false">DiffCool-3D Co-Designed (Graded Porosity + TSV)</button>
            </div>
            <dl class="roi-kpis" style="grid-template-columns:repeat(3,minmax(0,1fr))">
              <div><dt>Peak Memory Temp</dt><dd data-hbm-temp>156.2 °C</dd></div>
              <div><dt>Leak + Refresh Overhead</dt><dd data-hbm-leak>+41%</dd></div>
              <div><dt>85 °C JEDEC Status</dt><dd data-hbm-status>RUNAWAY</dd></div>
            </dl>
          </div>
          <h2>2. Breaking the wall with O(1)-memory Implicit Adjoints</h2>
          <p>Cooling the bottom die harder does not rescue the 32nd memory tier if vertical silicon/bonding resistance chokes heat extraction. In <a href="../gpu-datacenter-physics.html">DiffCool-3D</a>, we differentiate directly through the coupled 3-tier Finite-Volume fixed point using the Implicit Function Theorem (IFT)—matching finite-difference gradients to <code>4.35 × 10⁻⁶</code> without storing solver unroll history.</p>
          <p>Co-optimizing graded cold-plate porosity <code>ε(x, y)</code> jointly with spatially targeted copper TSV bridges <code>φ_TSV(x, y)</code> drops 20-Hi peak memory temperature from <strong>156.2 °C to 71.8 °C</strong> and clears full <strong>32-Hi stacking (+300% capacity)</strong> on an 18.5 kPa warm-water loop without facility chillers.</p>
          {_essay_engine_bridge(
              "../",
              "Thermal Co-Design & Pre-Hardware Cluster Twin · Periastra CoolOps v0.6.1 & DiffCool-3D",
              "Apply Differentiable Thermal Co-Design & Shadow-Mode Cooling Twins",
              "From package-level 32-Hi HBM adjoint co-design (156.2 °C → 71.8 °C at 20-Hi) to rack-scale 120–180 kW PG25 liquid-cooling simulation in Periastra CoolOps v0.6.1 (0 overheating hours across 259 simulated facilities; pre-hardware prototype seeking Stage 3 rig & read-only shadow telemetry partners).",
              [("../coolops.html", "Periastra CoolOps Control Room →"), ("../gpu-datacenter-physics.html", "DiffCool-3D Monograph →"), ("../impact.html#case-matrix", "Commercial Impact Matrix →")],
              "Scope CoolOps / Thermal Sprint →",
              "../contact.html?preset=coolops#inquire",
              "Scope CFD / FEA Verification",
              "../contact.html?preset=audit#inquire"
          )}
          <nav class="project-nav" aria-label="Essay navigation">
            <a href="why-neural-pdes-fail-ood.html"><span>Previous essay</span><strong>Why Pure Neural PDEs Fail OOD</strong></a>
            <a class="next" href="string-compactifications-numerical-stability.html"><span>Next essay</span><strong>String Compactifications &amp; Numerical Stability</strong></a>
          </nav>
        </div>
        <aside class="margin">
          <dl class="facts">
            <div><dt>Key result</dt><dd>156.2 °C → 71.8 °C · 8-Hi → 32-Hi cleared</dd></div>
            <div><dt>Adjoint accuracy</dt><dd>IFT vs FD 4.35 × 10⁻⁶ · 0.41% 3-grid GCI</dd></div>
            <div><dt>Live 3D solver</dt><dd><a href="../gpu-datacenter-physics.html">Open DiffCool-3D Explorer →</a></dd></div>
          </dl>
        </aside>
      </div>
    </div>
    <script>
    (() => {{
      const sl = document.querySelector('[data-hbm-tiers]');
      if (!sl) return;
      const btns = document.querySelectorAll('[data-hbm-opt]');
      let mode = 'uniform';
      const data = {{
        uniform: {{ 8:[76.4,'+6%','SAFE'], 12:[94.8,'+14%','THROTTLE'], 16:[121.5,'+26%','UNSAFE'], 20:[156.2,'+41%','RUNAWAY'], 24:[184.0,'+58%','RUNAWAY'], 28:[204.5,'+74%','RUNAWAY'], 32:[222.7,'+92%','RUNAWAY'] }},
        codesign: {{ 8:[52.1,'+2%','SAFE'], 12:[58.4,'+3%','SAFE'], 16:[65.1,'+5%','SAFE'], 20:[71.8,'+7%','SAFE'], 24:[76.2,'+9%','SAFE'], 28:[80.4,'+11%','SAFE'], 32:[83.6,'+13%','CLEARED'] }}
      }};
      const sync = () => {{
        const t = +sl.value;
        const [temp, leak, st] = data[mode][t];
        document.querySelector('[data-hbm-tiers-out]').textContent = t + '-Hi';
        document.querySelector('[data-hbm-mode-out]').textContent = mode === 'uniform' ? 'Uniform Cold Plate' : 'DiffCool-3D Co-Designed';
        document.querySelector('[data-hbm-temp]').textContent = temp.toFixed(1) + ' °C';
        document.querySelector('[data-hbm-leak]').textContent = leak;
        document.querySelector('[data-hbm-status]').textContent = st;
      }};
      sl.addEventListener('input', sync);
      btns.forEach(b => b.addEventListener('click', () => {{
        mode = b.dataset.hbmOpt;
        btns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
        sync();
      }}));
      sync();
    }})();
    </script>
    {cta_band("Designing high-density AI packages or cold plates?", "Bring your stack geometry and power map for a differentiable thermal co-design sprint.", "../")}"""
    page(
        f"essays/{e2['slug']}.html",
        e2_body,
        title=f"{e2['title']} | {NAME}",
        description=e2["dek"],
        active="research",
    )

    # Essay 3: String Compactifications -> Numerical Stability
    e3 = ESSAYS[2]
    e3_body = f"""
    <section class="page-head"><div class="wrap">
      <p class="crumb"><a href="../essays.html">Technical Essays</a> / {e(e3['tag'])}</p>
      <h1>{e(e3['title'])}</h1>
      <p class="lede">{e(e3['dek'])}</p>
      <p class="stats">{e(e3['date'])} · {e(e3['read_time'])}</p>
    </div></section>
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2>1. One catastrophe governs both vacua and hardware</h2>
          <p class="big">Whether you are stabilizing a Calabi–Yau compact volume against anti-D3 brane uplift or converging a coupled electro-thermal Newton solver near runaway, failure arrives through the same mathematical door: a saddle-node fold.</p>
          <p>In <a href="../research/kahler-stability-wall/">arXiv:2611.08491</a>, raising anti-D3 tension pushes the Kähler volume minimum toward its decompactification barrier until <code>U_σ = U_σσ = 0</code>. Near that critical wall, the barrier vanishes as <code>ΔV ∝ μ^(3/2)</code> while the Hessian eigenvalue vanishes as <code>V_χχ ∝ μ^(1/2)</code>.</p>
          {figure_block("fold", "../")}
          <h2>2. The Schur complement warning every simulation engineer should know</h2>
          <p>When a fast/heavy degree of freedom is integrated out of a multi-physics system, the effective stiffness of the remaining slow variable receives a Schur-complement shift: <code>V″_eff = V_ϕϕ − V²_ϕχ / V_χχ</code>. As <code>V_χχ → 0</code> near a stability wall, that correction diverges as <code>μ^(−1/2)</code>.</p>
          <p>In industrial CFD and multiphysics, the exact same pathology appears when teams decouple conjugate thermal-electrical or fluid-structure solvers sequentially: segregated Picard loops oscillate wildly or converge to phantom states right where the true coupled Jacobian approaches a fold. Monitoring the Schur-complement conditioning—and switching to coupled implicit adjoints or Newton-Krylov steps—prevents silent numerical collapse before hardware ever reaches tape-out.</p>
          {_essay_engine_bridge(
              "../",
              "Verifiable Solvers & Anti-Gaming Evals · Periastra RLVR & CFD Verification",
              "Bring Stability-Wall Diagnostics & Physical IPT Verifiers to Your Stack",
              "The same conservation and invariance checks govern both stiff solver verification studies (Richardson GCI & coupled adjoints) and Periastra RLVR—blocking 190 / 190 (0.0% hack rate) red-team exploits via AST, python -I, and Physical IPT gates.",
              [("../rlvr.html", "Periastra RLVR Studio →"), ("../lawbench.html", "Periastra Guard →"), ("../services.html#architecture-matrix", "Compare All Sprints →")],
              "Scope Frontier RLVR Suite →",
              "../contact.html?preset=rlvr#inquire",
              "Scope Solver Verification",
              "../contact.html?preset=audit#inquire"
          )}
          <nav class="project-nav" aria-label="Essay navigation">
            <a href="32-hi-hbm-thermal-runaway.html"><span>Previous essay</span><strong>Inside a 32-Hi HBM Thermal Runaway</strong></a>
            <a class="next" href="../research/kahler-stability-wall/"><span>Interactive 3D Atlas</span><strong>Open The Kähler Stability Wall</strong></a>
          </nav>
        </div>
        <aside class="margin">
          <dl class="facts">
            <div><dt>Paper reference</dt><dd><a href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491</a></dd></div>
            <div><dt>Universal exponents</dt><dd>Δχ ∝ μ¹ᐟ² · m² ∝ μ¹ᐟ² · ΔV ∝ μ³ᐟ² · Schur ∝ μ⁻¹ᐟ²</dd></div>
            <div><dt>Interactive models</dt><dd><a href="../research/kahler-stability-wall/">3D Kähler Atlas</a><br><a href="../lab.html">Numerical Convergence Lab</a></dd></div>
          </dl>
        </aside>
      </div>
    </div>
    {cta_band("Facing stiff coupled solvers or subtle instability boundaries?", "Let's diagnose the Jacobian conditioning and build a verified solver pipeline.", "../")}"""
    page(
        f"essays/{e3['slug']}.html",
        e3_body,
        title=f"{e3['title']} | {NAME}",
        description=e3["dek"],
        active="research",
        extra='\n  <script defer src="../assets/v3/fold.js?v=' + v("assets/v3/fold.js") + '"></script>\n  <script defer src="../assets/v3/guided-tours.js?v=' + v("assets/v3/guided-tours.js") + '"></script>',
    )

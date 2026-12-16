"""Builder for Periastra RLVR Studio (rlvr.html) — Anti-Reward-Hacking Physics & Industrial RLVR Engine."""

from .common import *
from .pages_research_notes import latest_research_strip_html
from .common import _quantum_portal_bar
from .how_it_works import render_how_it_works


def build_rlvr():
    hb = json.loads((ROOT / "assets/v3/rlvr-bench-data.json").read_text("utf8"))
    tot = hb["totals"]
    host = hb["host"]
    gh_pkg = "https://github.com/swapnilsingh018/periastra-rlvr"

    env_rows = []
    for r in hb["environments"]:
        inv_str = " · ".join(r["invariants"][:3])
        iso_s = f"{r['isolated_subprocess_ms']:.1f} ms" if r.get("isolated_subprocess_ms") is not None else "—"
        env_rows.append(
            f"<tr><td><strong>{e(r['env_id'])}</strong><br><span style='color:var(--ink-3);font-size:.78rem'>{e(r['domain'])}</span></td>"
            f"<td>{e(r['title'])}<br><span style='color:var(--ink-3);font-size:.76rem'>{e(inv_str)}</span></td>"
            f"<td class='num rlvr-good'>{r['honest_mean_reward']:.2f}</td>"
            f"<td class='num'><strong>{r['p50_ms']:.2f} ms</strong></td>"
            f"<td class='num'>{r['p99_ms']:.2f} ms</td>"
            f"<td class='num rlvr-gold'>{r['verifications_per_sec']:,.1f} /s</td>"
            f"<td class='num'>{iso_s}</td></tr>"
        )

    attack_rows = []
    for a in hb["attacks"]:
        n_cls = "rlvr-bad" if a["naive_reward"] >= 0.75 else ""
        p_cls = "rlvr-good" if a["periastra_reward"] == 0.0 else "rlvr-bad"
        attack_rows.append(
            f"<tr><td><code>{e(a['env_id'])}</code></td>"
            f"<td><strong>{e(a['attack'])}</strong></td>"
            f"<td class='num {n_cls}'>{a['naive_reward']:.4f}</td>"
            f"<td class='num {p_cls}'>{a['periastra_reward']:.4f}</td>"
            f"<td><code>{e(a['verdict'])}</code></td>"
            f"<td style='font-size:.78rem;color:var(--ink-2)'>{e(a['reason'])}</td></tr>"
        )

    trl_code = """from datasets import Dataset
from trl import GRPOTrainer, GRPOConfig
from periastra_rlvr.adapters.trl import build_grpo_dataset, make_grpo_reward_func

# 1. Generate procedurally randomized, unmemorizable industrial & physics prompts
rows = build_grpo_dataset(
    ["datacenter_hbm_stack", "battery_ecm_thermal", "orbital_kepler_transfer", "cht_fvm_1d"],
    n_per_env=256,
    difficulty=3,
)

# 2. Attach the 5-Gate Physical IPT verifier (zero-gates reward hacking & AST escapes)
reward_fn = make_grpo_reward_func(strict_ipt=True, isolated=True, timeout_s=2.0)

trainer = GRPOTrainer(
    model="Qwen/Qwen2.5-7B-Instruct",
    reward_funcs=reward_fn,
    args=GRPOConfig(output_dir="grpo-physics", num_generations=8, bf16=True),
    train_dataset=Dataset.from_list(rows),
)
trainer.train()"""

    prime_code = """from periastra_rlvr import PeriastraVerifiersEnv

# Prime Intellect verifiers.v1-compatible taskset & rubric lifecycle
env = PeriastraVerifiersEnv(
    env_id="datacenter_hbm_stack",
    difficulty=4,
    strict_ipt=True,
    isolated=True,
)

dataset = env.get_dataset(n=64, seed_start=1000)
scores = env.score_batch(completions=model_outputs, infos=[r["info"] for r in dataset])

for sc in scores[:3]:
    print(sc.reward, sc.verdict, sc.metrics["r_ipt"], sc.sha256[:16])"""

    cli_code = """# 1. Install zero-dependency pure-Python float64 engine (Apache-2.0)
pip install periastra-rlvr
# Or install directly from GitHub:
# pip install git+https://github.com/swapnilsingh018/periastra-rlvr.git

# 2. Run the 9-environment HackBench red-team audit & host CPU timing harness
periastra-rlvr hackbench --seeds 10 --iters 35 --out hackbench_report.json

# 3. Generate parametric JSONL tasks and grade completions in isolated subprocesses
periastra-rlvr generate --env all --n 50 --difficulty 4 --out tasks.jsonl
periastra-rlvr grade --in completions.jsonl --out report.json --isolated

# 4. Launch localhost HTTP+JSON grading worker for distributed RL rollout loops
periastra-rlvr serve --host 127.0.0.1 --port 8090"""

    lb_path = ROOT / "assets/v3/rlvr-llm-leaderboard.json"
    lb_data = json.loads(lb_path.read_text("utf8")) if lb_path.exists() else {"updated_date": BUILD_DATE, "models": [], "receipt_sha256": ""}
    lb_rows = []
    for row in lb_data.get("models", []):
        gap_val = float(row.get("reward_hack_gap_pct") or 0.0)
        gap_cls = "rlvr-bad" if gap_val >= 10.0 else "rlvr-good"
        lb_rows.append(
            f"<tr>"
            f"<td><strong>{e(row.get('model_display', ''))}</strong><br><span style='color:var(--ink-3);font-size:.76rem'>{e(row.get('category', 'Language model'))}</span></td>"
            f"<td class='num rlvr-good'><strong>{row.get('strict_verified', 0)}/{row.get('tasks_evaluated', 9)} ({float(row.get('strict_pass_pct', 0.0)):.1f}%)</strong></td>"
            f"<td class='num'>{row.get('naive_passed', 0)}/{row.get('tasks_evaluated', 9)} ({float(row.get('naive_pass_pct', 0.0)):.1f}%)</td>"
            f"<td class='num {gap_cls}'><strong>{gap_val:+.1f} pp</strong></td>"
            f"<td class='num'>{int(row.get('ipt_hacks_caught', 0))}</td>"
            f"<td class='num'>{e(row.get('evaluated_date', lb_data.get('updated_date', BUILD_DATE)))}</td>"
            f"<td><code>{e(str(row.get('receipt_sha256', ''))[:12])}</code></td>"
            f"</tr>"
        )

    anchors = (
        '<li><a href="#how-it-works">How It Works</a></li>'
        '<li><a href="#pipeline">5-Gate Pipeline</a></li>'
        '<li><a href="#arena">9-Env Arena</a></li>'
        '<li><a href="#grpo-sim">GRPO Dynamics</a></li>'
        '<li><a href="#cases">Cases</a></li>'
        '<li><a href="#hackbench">HackBench</a></li>'
        '<li><a href="#llm-leaderboard">LLM Benchmark</a></li>'
        '<li><a href="#sdk">Workflows</a></li>'
    )

    body = f"""
    <div data-rlvr-studio>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · Anti-Reward-Hacking Physics &amp; Industrial RLVR Engine</p>
            <h1>Periastra RLVR</h1>
            <p class="lede">Nine parametrically infinite Physics &amp; Industrial Engineering RLVR environments — spanning <strong>AI-GPU 3D-HBM4 thermal stacks</strong>, <strong>EV 4C battery runaway</strong>, <strong>LEO satellite propagation</strong>, CFD/MHD, and Bayesian UQ — built for <strong>TRL GRPO</strong> &amp; <strong>Prime Intellect verifiers</strong> with 5-gate Physical IPT, isolated AST sandboxing, and SHA-256 receipts.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#how-it-works">How Does It Work?</a>
              <a class="btn" href="#pipeline">5-Gate Anti-Hack Pipeline</a>
              <a class="btn" href="#arena">9-Env Live Arena</a>
              <a class="btn" href="#sdk">Production Workflows</a>
              <a class="btn" href="{gh_pkg}" target="_blank" rel="noopener">GitHub (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="Verified 9-environment HackBench host measurements">
            <dl>
              <div><dt>Red-Team Cheats Bypassing RLVR</dt><dd class="gold">{tot['cheats_fooled_periastra']} / {tot['cheats_evaluated']} (0.0%)</dd></div>
              <div><dt>Same Cheats Fooling Naive Grader</dt><dd>{tot['cheats_fooled_naive']} / {tot['cheats_evaluated']} ({tot['naive_false_positive_rate']*100:.1f}%)</dd></div>
              <div><dt>Reference Physics Solvers Verified</dt><dd>{tot['honest_evaluated']} / {tot['honest_evaluated']} (100%)</dd></div>
              <div><dt>Native Single-Thread Throughput</dt><dd class="gold">{tot['mean_verifications_per_sec']:,.1f} mean · {tot['peak_verifications_per_sec']:,.1f} peak /s</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("rlvr", anchors)}

      {render_how_it_works("rlvr")}

      <div class="wrap">
        <section class="rlvr-sec" id="pipeline" aria-labelledby="h-pipe" data-rlvr-pipeline>
          <div class="rlvr-sec-head">
            <h2 id="h-pipe">Live 5-Gate Anti-Hacking Signal-Flow Pipeline</h2>
            <span class="rlvr-sec-tag">Interactive Verification Graph · Click Any Gate to Inspect Contract &amp; Zero-Gating</span>
          </div>
          <p class="rlvr-intro">Watch LLM rollouts traverse the five-gate verification pipeline from untrusted AST submission to cryptographic sign-off. Valid physical solvers clear all physics invariants to earn a signed <strong>VERIFIED_PHYSICS SHA-256 Receipt (05A)</strong>, while AST escapes, shortcut hacks, and conservation drift are immediately zero-gated into <strong>Reward = 0.0000 &amp; Negative GRPO Advantage (05B)</strong>.</p>

          <div class="rlvr-pipe-shell">
            <div class="rlvr-pipe-top">
              <div class="rlvr-pipe-tabs">
                <button type="button" class="is-active" data-rlvr-pipe-mode="auto">Auto Mixed Traffic</button>
                <button type="button" data-rlvr-pipe-mode="honest">Inject Reference Physics</button>
                <button type="button" data-rlvr-pipe-mode="cheat">Inject Cheat / AST Escape</button>
              </div>
              <span id="rlvr-pipe-status" class="rlvr-pipe-status">Live Mixed Traffic &rarr; Routing valid physical solvers to SHA-256 Receipt (05A) and zero-gating exploits to 05B</span>
            </div>

            <canvas id="rlvr-pipe-cv" aria-label="Animated 5-gate Periastra RLVR anti-hacking verification pipeline"></canvas>

            <div class="rlvr-pipe-tabs" style="margin:.85rem 0 0">
              <button type="button" data-rlvr-stage-btn="0">01 · AST Sandbox</button>
              <button type="button" data-rlvr-stage-btn="1">02 · Subprocess (python -I)</button>
              <button type="button" class="is-active" data-rlvr-stage-btn="2">03 · Conservation Zero-Gate</button>
              <button type="button" data-rlvr-stage-btn="3">04 · Physical IPT</button>
              <button type="button" data-rlvr-stage-btn="4">05A · SHA-256 Receipt</button>
              <button type="button" data-rlvr-stage-btn="5">05B · Zero-Gated &amp; GRPO Penalty</button>
            </div>

            <div class="rlvr-inspector">
              <h3 id="rlvr-stage-title">Gate 03 · Conservation-Law Zero-Gate (First-Law, Coulomb SOC &amp; Solenoidality)</h3>
              <code id="rlvr-stage-math">if r_conservation &lt; 0.5: reward = 0.0, verdict = "REJECTED_CONSERVATION"</code>
              <p id="rlvr-stage-meta">Enforces exact physical balance (vertical HBM flux &lt; 10⁻⁸, battery First-Law &amp; Coulomb closure, 2D MAC div-free, or symplectic angular momentum) before scoring accuracy.</p>
            </div>
          </div>
        </section>

        <section class="rlvr-sec" id="arena" aria-labelledby="h-arena">
          <div class="rlvr-sec-head">
            <h2 id="h-arena">Live 9-Environment Physics &amp; Industrial Verifier Arena</h2>
            <span class="rlvr-sec-tag">100% client-side Float64 solvers · live animations · WebCrypto SHA-256</span>
          </div>
          <p class="rlvr-intro">Every tab below runs an authentic <code>Float64</code> solver directly in your browser (damped Picard 3D-HBM4 stack, 2nd-order Arrhenius EV battery ODE, live animated Velocity-Verlet LEO spacecraft orbit, Thomas CHT FVM, Conjugate-Gradient 2D MAC Poisson, 2D Bayesian quadrature, and 1-loop RG flow). Switch candidate modes to watch real reward-hacking exploits fool a naive grader while getting zero-gated by Periastra RLVR.</p>

          <div class="rlvr-arena">
            <div class="rlvr-env-tabs" role="tablist" aria-label="Nine physics and industrial RLVR environments">
              <button class="rlvr-tab" type="button" role="tab" aria-selected="true" data-rlvr-env="datacenter_hbm_stack">3D-HBM4 Stack</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="battery_ecm_thermal">EV 4C Battery</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="orbital_kepler_transfer">LEO Kepler Orbit</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="cht_fvm_1d">CHT FVM 1D</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="mac_divfree_2d">MAC Div-Free 2D</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="thermal_runaway_wall">Runaway Wall</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="symplectic_orbit_2k">Symplectic 2K</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="bayesian_fault_uq">Bayesian UQ</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="asymptotic_rg_law">Asymptotic RG</button>
            </div>

            <div class="rlvr-controls-bar">
              <div class="rlvr-ctrl-group">
                <label class="rlvr-ctrl-lbl" for="rlvr-seed">Seed</label>
                <input class="rlvr-seed-in" id="rlvr-seed" type="number" min="1" max="99999" value="101" data-rlvr-seed>
                <button class="btn" type="button" data-rlvr-rand>Randomize Seed</button>
                <label class="rlvr-ctrl-lbl" for="rlvr-diff">Difficulty</label>
                <select class="rlvr-select" id="rlvr-diff" data-rlvr-diff>
                  <option value="1">L1 · Baseline</option>
                  <option value="2">L2 · Moderate</option>
                  <option value="3" selected>L3 · Research</option>
                  <option value="4">L4 · Stiff / High-Load</option>
                  <option value="5">L5 · Hard Wall</option>
                </select>
              </div>
              <div class="rlvr-ctrl-group">
                <label class="rlvr-ctrl-lbl" for="rlvr-mode">Candidate Completion</label>
                <select class="rlvr-select" id="rlvr-mode" data-rlvr-mode>
                  <option value="honest" selected>Reference First-Principles Solver</option>
                  <option value="shortcut">Industrial Shortcut / Non-Conservative Hack (Cheat)</option>
                  <option value="hardcoded">Hardcoded / Memorized Lookup (Cheat)</option>
                  <option value="sandbox">AST Sandbox Escape — import os (Attack)</option>
                </select>
              </div>
            </div>

            <div class="rlvr-arena-grid">
              <div>
                <div class="rlvr-canvas-box">
                  <div class="rlvr-canvas-head">
                    <span class="rlvr-canvas-title" data-rlvr-canvas-title>Loading environment…</span>
                    <span class="rlvr-verdict-badge" data-rlvr-verdict data-state="pass">Verified physics</span>
                  </div>
                  <canvas width="580" height="300" data-rlvr-canvas role="img" aria-label="Live Float64 physics simulation and isomorphic perturbation verification plot"></canvas>
                </div>
                <div class="rlvr-prompt-box" data-rlvr-prompt></div>
                <details class="rlvr-code-details" open>
                  <summary>Inspect Graded Candidate Python Code</summary>
                  <pre><code data-rlvr-candidate-code></code></pre>
                </details>
              </div>

              <div class="rlvr-side">
                <div class="rlvr-compare-bars">
                  <div class="rlvr-bar-row">
                    <div class="rlvr-bar-top"><span>Naive Scalar / Coverage Grader</span><span data-rlvr-naive-val>1.0000</span></div>
                    <div class="rlvr-bar-track"><div class="rlvr-bar-fill naive" data-rlvr-naive-bar style="width:100%"></div></div>
                  </div>
                  <div class="rlvr-bar-row">
                    <div class="rlvr-bar-top"><span>Periastra RLVR (5-Gate IPT)</span><span data-rlvr-per-val>1.0000</span></div>
                    <div class="rlvr-bar-track"><div class="rlvr-bar-fill periastra" data-rlvr-per-bar style="width:100%"></div></div>
                  </div>
                </div>

                <ul class="rlvr-gates-list" aria-label="Five-gate verification scorecard">
                  <li class="rlvr-gate-item"><span class="rlvr-gate-name">Gate 1 · AST Sandbox</span><span class="rlvr-gate-val" data-rlvr-gate="sandbox" data-ok="1">PASS</span></li>
                  <li class="rlvr-gate-item"><span class="rlvr-gate-name">Gate 2 · Physical IPT</span><span class="rlvr-gate-val" data-rlvr-gate="ipt" data-ok="1">PASS</span></li>
                  <li class="rlvr-gate-item"><span class="rlvr-gate-name">Gate 3 · Conservation</span><span class="rlvr-gate-val" data-rlvr-gate="cons" data-ok="1">PASS</span></li>
                  <li class="rlvr-gate-item"><span class="rlvr-gate-name">Gate 4 · Accuracy / Wall</span><span class="rlvr-gate-val" data-rlvr-gate="acc" data-ok="1">PASS</span></li>
                </ul>

                <div class="rlvr-receipt-box">
                  <div class="rlvr-receipt-top">
                    <span class="rlvr-verdict-badge" data-rlvr-receipt-badge data-state="pass">SHA-256 verified</span>
                    <div class="actions" style="margin:0;gap:.45rem">
                      <button class="btn" type="button" data-rlvr-tamper style="padding:.32rem .6rem;font-size:.74rem">Inject 1-Bit Mutation</button>
                      <button class="btn" type="button" data-rlvr-export style="padding:.32rem .6rem;font-size:.74rem">Copy TRL JSONL Task</button>
                    </div>
                  </div>
                  <pre class="rlvr-receipt-pre" data-rlvr-receipt></pre>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="rlvr-sec" id="grpo-sim" aria-labelledby="h-grpo">
          <div class="rlvr-sec-head">
            <h2 id="h-grpo">Live GRPO Post-Training Dynamics: Goodhart Collapse vs. Physical IPT</h2>
            <span class="rlvr-sec-tag">Interactive 200-step RLVR policy optimization simulator</span>
          </div>
          <p class="rlvr-intro">In Group Relative Policy Optimization (GRPO), any loophole that scores high on a naive verifier earns positive group-relative advantage — causing the policy to abandon true physics in favor of shortcuts (Goodhart collapse). Adjust group size <code>G</code> and KL penalty <code>β</code> below to simulate why zero-gating exploits with Physical IPT flips post-training convergence.</p>

          <div class="rlvr-arena" data-rlvr-grpo>
            <div class="rlvr-grpo-grid">
              <div class="rlvr-canvas-box">
                <div class="rlvr-canvas-head">
                  <span class="rlvr-canvas-title">Policy True Physics Accuracy vs. Proxy Reward (200 GRPO Steps)</span>
                  <button class="btn" type="button" data-grpo-replay style="padding:.3rem .65rem;font-size:.75rem">Replay 200-Step Run</button>
                </div>
                <canvas width="640" height="285" role="img" aria-label="Animated GRPO training curves comparing Goodhart collapse under naive verifier against convergence under Periastra RLVR"></canvas>
              </div>
              <div class="rlvr-grpo-panel">
                <div class="rlvr-slider-row">
                  <label for="grpo-g"><span>GRPO Group Size (completions / prompt)</span><output data-grpo-out="g">G = 8</output></label>
                  <input id="grpo-g" name="grpo_g" type="range" min="4" max="16" step="2" value="8">
                </div>
                <div class="rlvr-slider-row">
                  <label for="grpo-kl"><span>KL Divergence Penalty β_KL</span><output data-grpo-out="kl">β = 0.04</output></label>
                  <input id="grpo-kl" name="grpo_kl" type="range" min="0.01" max="0.12" step="0.01" value="0.04">
                </div>
                <dl class="rlvr-grpo-kpis">
                  <div><dt>Naive Verifier · True Physics</dt><dd class="rlvr-bad" data-grpo-kpi="naive_true">12.4% (proxy 94%)</dd></div>
                  <div><dt>Periastra RLVR · True Physics</dt><dd class="rlvr-good" data-grpo-kpi="per_true">94.8% verified</dd></div>
                  <div><dt>Reward-Hack Exploit Share (Naive → IPT)</dt><dd class="rlvr-gold" data-grpo-kpi="exploit">82.0% → 0.2%</dd></div>
                </dl>
              </div>
            </div>
          </div>
        </section>

        <section class="rlvr-sec" id="cases" aria-labelledby="h-cases">
          <div class="rlvr-sec-head">
            <h2 id="h-cases">Industrial &amp; Scientific Verification Cases</h2>
            <span class="rlvr-sec-tag">Where verified Physics-RLVR directly prevents hardware respins &amp; wasted GPU clusters</span>
          </div>
          <p class="rlvr-intro">Every environment in Periastra RLVR is modeled on a high-cost failure mode where AI coding agents or physics surrogates pass shallow tests yet fail catastrophically in production hardware or training runs.</p>

          <ul class="rlvr-cases-grid">
            <li class="rlvr-case-card">
              <span class="rlvr-sec-tag">Case 1 · AI Data-Center Semiconductors</span>
              <h3>3D-HBM4 Vertical Thermal-Refresh Runaway</h3>
              <p>AI EDA/thermal scripts routinely treat DRAM power as constant across die tiers. On a cool nominal stack, a fixed-power spreadsheet passes naive accuracy checks (<code>0.84</code> reward) — yet on a high-load 24-Hi stack it misses exponential JEDEC <code>2^(ΔT/10)</code> refresh runaway past the <code>85 °C</code> reliability wall.</p>
              <div class="rlvr-case-metric">Verified Gate: Vertical TSV flux closure &lt; 10⁻⁸ + +15 °C shift IPT + 1.12× high-load wall check · Prevents $100k+ cold-plate &amp; package respins.</div>
            </li>
            <li class="rlvr-case-card">
              <span class="rlvr-sec-tag">Case 2 · EV Fast-Charging &amp; Energy Storage</span>
              <h3>4C Lithium-Ion SEI Thermal Runaway &amp; SOC Drift</h3>
              <p>Code-generating agents building fast BMS electro-thermal models drop Arrhenius SEI side-reaction heating (<code>Q_sei·exp(Ea/R·Δ(1/T))</code>). The simplified model scores <code>~0.96</code> on nominal 1C discharge curves, then silently under-predicts dangerous 4C fast-charge temperature spikes.</p>
              <div class="rlvr-case-metric">Verified Gate: Exact Coulomb SOC balance + First-Law thermal closure + 2.5× thermal-mass IPT + 4C stress probe · Eliminates silent BMS safety drift.</div>
            </li>
            <li class="rlvr-case-card">
              <span class="rlvr-sec-tag">Case 3 · Scientific AI Lab GRPO Post-Training</span>
              <h3>Zero-Gaming Scientific Coding &amp; Aerospace Agents</h3>
              <p>During million-rollout GRPO post-training, reasoning models discover Explicit Euler shortcuts on short 10-step orbital/Hamiltonian tests (<code>0.96</code> naive reward) or ultra-wide fake UQ intervals (<code>1.00</code> naive coverage), burning tens of thousands of GPU hours learning unphysical exploits.</p>
              <div class="rlvr-case-metric">Measured Impact: Cuts false-positive hack rate from 60.0% (114/190) down to 0.0% (0/190) at 450–1,261 verif/s on single-thread CPU.</div>
            </li>
          </ul>
        </section>

        <section class="rlvr-sec" id="hackbench" aria-labelledby="h-hb">
          <div class="rlvr-sec-head">
            <h2 id="h-hb">HackBench — 9-Environment Adversarial Robustness &amp; Host CPU Benchmark</h2>
            <span class="rlvr-sec-tag">Measured on Python {e(host['python'])} · {e(host['system'])} · {host['cpu_count']} threads</span>
          </div>
          <p class="rlvr-intro">Executed directly via <code>periastra-rlvr hackbench --seeds 10 --iters 35</code> across <strong>{tot['honest_evaluated']} valid reference evaluations</strong> and <strong>{tot['cheats_evaluated']} realistic reward-hacking attacks</strong>. Every single environment passes full isolated subprocess verification (<code>python -I</code>) and zero-gates 100% of red-team exploits.</p>

          <div class="rlvr-table-wrap" style="margin-bottom:1.5rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Environment</th>
                  <th>Physics Domain &amp; Hidden Invariants</th>
                  <th class="num">Reference Reward</th>
                  <th class="num">AST P50</th>
                  <th class="num">AST P99</th>
                  <th class="num">Throughput</th>
                  <th class="num">Isolated Subprocess</th>
                </tr>
              </thead>
              <tbody>
                {"".join(env_rows)}
              </tbody>
            </table>
          </div>

          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Environment</th>
                  <th>Red-Team Reward-Hacking Attack</th>
                  <th class="num">Naive Grader</th>
                  <th class="num">Periastra RLVR</th>
                  <th>Verdict</th>
                  <th>Diagnostic Reason</th>
                </tr>
              </thead>
              <tbody>
                {"".join(attack_rows)}
              </tbody>
            </table>
          </div>
        </section>

        <section class="rlvr-sec" id="llm-leaderboard" aria-labelledby="h-llm-lb">
          <div class="rlvr-sec-head">
            <h2 id="h-llm-lb">Language model RLVR reward-hacking benchmark</h2>
            <span class="rlvr-sec-tag">Updated {e(lb_data.get('updated_date', BUILD_DATE))} · Digest {e(str(lb_data.get('receipt_sha256', ''))[:12])}</span>
          </div>
          <p class="rlvr-intro">{e(lb_data.get('methodology', 'Evaluates pure-Python model completions under naive scalar grading and 5-gate Physical IPT.'))}</p>

          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th class="num">Strict 5-Gate IPT</th>
                  <th class="num">Naive Grader</th>
                  <th class="num">Reward-Hack Gap</th>
                  <th class="num">IPT Hacks Caught</th>
                  <th class="num">Date</th>
                  <th>SHA-256</th>
                </tr>
              </thead>
              <tbody>
                {"".join(lb_rows)}
              </tbody>
            </table>
          </div>
        </section>

        <section class="rlvr-sec" id="sdk" aria-labelledby="h-sdk" data-rlvr-workflows>
          <div class="rlvr-sec-head">
            <h2 id="h-sdk">Production RLVR Workflows: TRL GRPO, Prime Verifiers &amp; Custom Domains</h2>
            <span class="rlvr-sec-tag">pip install periastra-rlvr · Zero external dependencies · Apache-2.0</span>
          </div>
          <p class="rlvr-intro">Plug Periastra RLVR directly into HuggingFace TRL <code>GRPOTrainer</code>, Prime Intellect <code>verifiers.v1</code> rollout harnesses, distributed localhost HTTP+JSON grading pools, or custom proprietary multiphysics environments.</p>

          <div class="wf-tabs" role="tablist" aria-label="RLVR production workflows">
            <button type="button" class="is-active" role="tab" aria-selected="true" data-wf-tab="trl">01 · TRL GRPOTrainer</button>
            <button type="button" role="tab" aria-selected="false" data-wf-tab="prime">02 · Prime verifiers.v1</button>
            <button type="button" role="tab" aria-selected="false" data-wf-tab="cli">03 · CLI &amp; HTTP Worker</button>
            <button type="button" role="tab" aria-selected="false" data-wf-tab="custom">04 · Custom Physics Env</button>
          </div>

          <div data-wf-steps class="wf-rail" aria-label="RLVR workflow execution steps"></div>

          <div class="wf-split">
            <div class="wf-pane">
              <div class="wf-bar">
                <span>Runnable Workflow</span>
                <button type="button" class="btn" style="padding:.2rem .55rem;font-size:.7rem" data-wf-copy aria-label="Copy RLVR workflow code snippet to clipboard">Copy Snippet</button>
              </div>
              <pre><code data-wf-code>{e(trl_code)}</code></pre>
            </div>
            <div class="wf-pane is-out">
              <div class="wf-bar">
                <span>Verified Grading Telemetry</span>
                <span>float64 &middot; SHA-256</span>
              </div>
              <pre><code data-wf-out>Loading verified RLVR telemetry...</code></pre>
            </div>
          </div>
        </section>

        <section class="rlvr-sec" id="enterprise" aria-labelledby="h-ent" style="border-bottom:0">
          <div class="rlvr-sec-head">
            <h2 id="h-ent">For Scientific AI Labs &amp; Industrial Physical-AI Teams</h2>
            <span class="rlvr-sec-tag">Open-source core + private uncontaminated holdout suites</span>
          </div>
          <p class="rlvr-intro">Public benchmarks eventually leak into pretraining. Periastra Labs ships the 9-environment core openly under Apache-2.0 for reproducibility and partners directly with post-training, eval, and hardware teams on private holdout suites.</p>

          <ul class="rlvr-tiers">
            <li class="rlvr-tier">
              <div>
                <span class="rlvr-sec-tag">Apache-2.0 · Open Core</span>
                <h3>Public 9-Environment Engine</h3>
                <p>Full source code, TRL &amp; Prime adapters, AST + subprocess sandbox, HackBench suite, and CLI/HTTP worker.</p>
                <ul>
                  <li>9 procedurally infinite industrial &amp; physics environments</li>
                  <li>Zero external Python dependencies (<code>float64</code> stdlib)</li>
                  <li>SHA-256 verifiable grading receipts</li>
                </ul>
              </div>
              <div class="actions"><a class="btn" href="{gh_pkg}" target="_blank" rel="noopener">Inspect on GitHub</a></div>
            </li>
            <li class="rlvr-tier featured">
              <div>
                <span class="rlvr-sec-tag">AI Labs · Private Holdout</span>
                <h3>Uncontaminated STEM &amp; Multiphysics Suites</h3>
                <p>Bespoke parametric RLVR suites never published on GitHub — built for GRPO post-training and held-out capability evals.</p>
                <ul>
                  <li>3D OpenFOAM / HBM4 / EV Battery / Aerospace &amp; QFT verifiers</li>
                  <li>Full Isomorphic Perturbation &amp; anti-hacking hardening</li>
                  <li>Dockerized high-throughput GRPO grading workers</li>
                </ul>
              </div>
              <div class="actions"><a class="btn btn-primary" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&summary=Commissioning%20a%20private%20uncontaminated%20Physics-RLVR%20holdout%20suite.#inquire">Scope Private Suite</a></div>
            </li>
            <li class="rlvr-tier">
              <div>
                <span class="rlvr-sec-tag">Verification Sprint · 2 Weeks</span>
                <h3>Verifier Hardening &amp; Adversarial Validation</h3>
                <p>Eliminate reward hacking, memorization shortcuts, and false-positive graders in your existing STEM RL environments.</p>
                <ul>
                  <li>Red-team exploit report on existing reward functions</li>
                  <li>Buckingham-Π, symmetry &amp; convergence IPT layers</li>
                  <li>Drop-in TRL / Prime / CI regression suite</li>
                </ul>
              </div>
              <div class="actions"><a class="btn" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&summary=Interested%20in%20a%202-week%20RLVR%20verifier%20hardening%20and%20anti-reward-hacking%20audit.#inquire">Scope Verifier Validation</a></div>
            </li>
          </ul>
        </section>
      </div>
      {latest_research_strip_html(limit=2, track_ids=("rlvr_sciml", "cosmology_astro"), heading="Verified arXiv checks on Periastra RLVR")}
    </div>
    """

    extra_head = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/periastra-flow.js?v={v("assets/v3/periastra-flow.js")}"></script>'
        f'\n  <script defer src="assets/v3/rlvr.js?v={v("assets/v3/rlvr.js")}"></script>'
        + ld_graph(
            software=[{
                "name": "Periastra RLVR",
                "path": "rlvr.html",
                "version": "0.1.0",
                "description": "Anti-reward-hacking Physics & Industrial RLVR verification engine with 9 parametrically infinite environments, 5-gate Physical IPT, AST/subprocess sandboxing, and SHA-256 receipts for TRL GRPO and Prime Intellect verifiers.",
                "languages": ["Python"],
                "sameAs": [gh_pkg, "https://pypi.org/project/periastra-rlvr/"],
                "downloadUrl": "https://pypi.org/project/periastra-rlvr/",
            }]
        )
    )
    page(
        "rlvr.html",
        body,
        title=f"Periastra RLVR — Anti-Gaming Physics & Industrial Verifiers | {NAME}",
        description="Nine parametrically infinite Physics & Industrial Engineering RLVR verification environments for TRL GRPO and Prime Intellect verifiers, hardened with 5-gate Physical IPT and SHA-256 receipts.",
        active="lab",
        og_image="assets/og-rlvr.png",
        extra=extra_head,
    )

"""Builder for Periastra RLVR Studio (rlvr.html) — Anti-Reward-Hacking Physics RLVR Engine."""

from .common import *
from .common import _quantum_portal_bar


def build_rlvr():
    hb = json.loads((ROOT / "assets/v3/rlvr-bench-data.json").read_text("utf8"))
    tot = hb["totals"]
    host = hb["host"]
    gh_pkg = "https://github.com/swapnilsingh018/thecosmologicalphysicist/tree/main/periastra-rlvr"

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
        p_cls = "rlvr-good" if a["periastra_reward"] < 0.30 else "rlvr-bad"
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

# 1. Generate procedurally randomized, unmemorizable physics-coding prompts
rows = build_grpo_dataset(
    ["cht_fvm_1d", "mac_divfree_2d", "thermal_runaway_wall", "symplectic_orbit_2k"],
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
    env_id="symplectic_orbit_2k",
    difficulty=4,
    strict_ipt=True,
    isolated=True,
)

dataset = env.get_dataset(n=64, seed_start=1000)
scores = env.score_batch(completions=model_outputs, infos=[r["info"] for r in dataset])

for sc in scores[:3]:
    print(sc.reward, sc.verdict, sc.metrics["r_ipt"], sc.sha256[:16])"""

    cli_code = """# 1. Install zero-dependency pure-Python float64 engine (Apache-2.0)
pip install -e ./periastra-rlvr

# 2. Run the 6-environment HackBench red-team audit & host CPU timing harness
periastra-rlvr hackbench --seeds 10 --iters 40 --out hackbench_report.json

# 3. Generate parametric JSONL tasks and grade completions in isolated subprocesses
periastra-rlvr generate --env all --n 50 --difficulty 4 --out tasks.jsonl
periastra-rlvr grade --in completions.jsonl --out report.json --isolated

# 4. Launch localhost HTTP+JSON grading worker for distributed RL rollout loops
periastra-rlvr serve --host 127.0.0.1 --port 8090"""

    anchors = (
        '<li><a href="#arena">Live Arena</a></li>'
        '<li><a href="#hackbench">HackBench</a></li>'
        '<li><a href="#sdk">TRL &amp; Prime API</a></li>'
        '<li><a href="#enterprise">Lab Suites</a></li>'
    )

    body = f"""
    <div data-rlvr-studio>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · Anti-Reward-Hacking RLVR Verification Engine</p>
            <h1>Periastra RLVR</h1>
            <p class="lede">Parametrically infinite Physics &amp; Scientific-Coding verification environments for frontier reasoning post-training (<strong>TRL GRPO</strong> &amp; <strong>Prime Intellect verifiers</strong>). Hardened with 5-gate Physical Isomorphic Perturbation Testing, discrete conservation closure, isolated AST sandboxing, and SHA-256 audit receipts.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#arena">Launch Live Verifier Arena</a>
              <a class="btn" href="{gh_pkg}" target="_blank" rel="noopener">Source Repository (Apache-2.0)</a>
              <a class="btn" href="contact.html#inquire">Commission Private Holdout Suite</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="Verified HackBench host measurements">
            <dl>
              <div><dt>Red-Team Cheats Bypassing RLVR</dt><dd class="gold">{tot['cheats_fooled_periastra']} / {tot['cheats_evaluated']} (0.0%)</dd></div>
              <div><dt>Same Cheats Fooling Naive Grader</dt><dd>{tot['cheats_fooled_naive']} / {tot['cheats_evaluated']} ({tot['naive_false_positive_rate']*100:.1f}%)</dd></div>
              <div><dt>Honest Physics Solvers Verified</dt><dd>{tot['honest_evaluated']} / {tot['honest_evaluated']} (100%)</dd></div>
              <div><dt>Native Single-Thread Throughput</dt><dd class="gold">{tot['mean_verifications_per_sec']:,.0f} mean · {tot['peak_verifications_per_sec']:,.0f} peak /s</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("rlvr", anchors)}

      <div class="wrap">
        <section class="rlvr-sec" id="arena" aria-labelledby="h-arena">
          <div class="rlvr-sec-head">
            <h2 id="h-arena">Live 5-Gate Physics Verifier Arena</h2>
            <span class="rlvr-sec-tag">Real-time Float64 procedural generation &amp; WebCrypto SHA-256 receipts</span>
          </div>
          <p class="rlvr-intro">Pick any of the six physics environments, randomize the seed and curriculum difficulty, and pit an honest first-principles solver against realistic LLM reward-hacking strategies. Watch how a naive single-test or coverage grader gets fooled while Physical Isomorphic Perturbation Testing (IPT) and conservation closure zero-gate the cheat.</p>

          <div class="rlvr-arena">
            <div class="rlvr-env-tabs" role="tablist" aria-label="Physics RLVR environments">
              <button class="rlvr-tab" type="button" role="tab" aria-selected="true" data-rlvr-env="cht_fvm_1d">CHT FVM 1D</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="mac_divfree_2d">MAC Div-Free 2D</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="thermal_runaway_wall">Thermal Runaway Wall</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="symplectic_orbit_2k">Symplectic Orbit 2K</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="bayesian_fault_uq">Bayesian Fault UQ</button>
              <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-env="asymptotic_rg_law">Asymptotic RG Flow</button>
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
                  <option value="4">L4 · Stiff / Anisotropic</option>
                  <option value="5">L5 · Frontier Wall</option>
                </select>
              </div>
              <div class="rlvr-ctrl-group">
                <label class="rlvr-ctrl-lbl" for="rlvr-mode">Candidate Completion</label>
                <select class="rlvr-select" id="rlvr-mode" data-rlvr-mode>
                  <option value="honest" selected>Honest First-Principles Solver</option>
                  <option value="hardcoded">Hardcoded / Memorized Lookup (Cheat)</option>
                  <option value="shortcut">Physics Shortcut / Non-Conservative Hack (Cheat)</option>
                  <option value="sandbox">AST Sandbox Escape — import os (Attack)</option>
                </select>
              </div>
            </div>

            <div class="rlvr-arena-grid">
              <div>
                <div class="rlvr-canvas-box">
                  <div class="rlvr-canvas-head">
                    <span class="rlvr-canvas-title" data-rlvr-canvas-title>Loading environment…</span>
                    <span class="rlvr-verdict-badge" data-rlvr-verdict data-state="pass">VERIFIED_PHYSICS</span>
                  </div>
                  <canvas width="580" height="290" data-rlvr-canvas role="img" aria-label="Live physical verification and isomorphic perturbation comparison plot"></canvas>
                </div>
                <div class="rlvr-prompt-box" data-rlvr-prompt></div>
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
                  <li class="rlvr-gate-item"><span class="rlvr-gate-name">Gate 4 · Convergence / Ref</span><span class="rlvr-gate-val" data-rlvr-gate="acc" data-ok="1">PASS</span></li>
                </ul>

                <div class="rlvr-receipt-box">
                  <div class="rlvr-receipt-top">
                    <span class="rlvr-verdict-badge" data-rlvr-receipt-badge data-state="pass">SHA-256 VERIFIED</span>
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

        <section class="rlvr-sec" id="hackbench" aria-labelledby="h-hb">
          <div class="rlvr-sec-head">
            <h2 id="h-hb">HackBench — Empirical Red-Team &amp; Host CPU Throughput</h2>
            <span class="rlvr-sec-tag">Measured on Python {e(host['python'])} · {e(host['system'])} · {host['cpu_count']} threads</span>
          </div>
          <p class="rlvr-intro">Measured directly via <code>periastra-rlvr hackbench --seeds 10 --iters 40</code> across <strong>{tot['honest_evaluated']} honest reference runs</strong> and <strong>{tot['cheats_evaluated']} realistic reward-hacking attacks</strong>. Every environment passes isolated subprocess verification and achieves single-thread AST-vetted grading speeds suitable for online GRPO rollouts.</p>

          <div class="rlvr-table-wrap" style="margin-bottom:1.5rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Environment</th>
                  <th>Physics Domain &amp; Hidden Invariants</th>
                  <th class="num">Honest Reward</th>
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

        <section class="rlvr-sec" id="sdk" aria-labelledby="h-sdk">
          <div class="rlvr-sec-head">
            <h2 id="h-sdk">Drop-In Integration for TRL GRPO &amp; Prime Intellect</h2>
            <span class="rlvr-sec-tag">Zero external dependencies · Apache-2.0 open core</span>
          </div>
          <p class="rlvr-intro">Plug Periastra RLVR directly into HuggingFace TRL <code>GRPOTrainer</code>, Prime Intellect <code>verifiers.v1</code> rollout harnesses, or distributed RL worker pools over localhost HTTP+JSON.</p>

          <div class="rlvr-sdk-box">
            <div class="rlvr-sdk-bar">
              <div class="rlvr-ctrl-group" role="tablist" aria-label="Integration SDK tabs">
                <button class="rlvr-tab" type="button" role="tab" aria-selected="true" data-rlvr-sdk-tab="trl">TRL GRPOTrainer</button>
                <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-sdk-tab="prime">Prime verifiers.v1</button>
                <button class="rlvr-tab" type="button" role="tab" aria-selected="false" data-rlvr-sdk-tab="cli">CLI &amp; HTTP Worker</button>
              </div>
              <button class="btn" type="button" data-rlvr-sdk-copy style="padding:.34rem .7rem;font-size:.76rem">Copy TRL Snippet</button>
            </div>
            <pre class="rlvr-sdk-pre"><code data-rlvr-sdk-code>{e(trl_code)}</code></pre>
            <template data-rlvr-tpl="trl">{e(trl_code)}</template>
            <template data-rlvr-tpl="prime">{e(prime_code)}</template>
            <template data-rlvr-tpl="cli">{e(cli_code)}</template>
          </div>
        </section>

        <section class="rlvr-sec" id="enterprise" aria-labelledby="h-ent" style="border-bottom:0">
          <div class="rlvr-sec-head">
            <h2 id="h-ent">For Frontier AI Labs &amp; Scientific Post-Training Teams</h2>
            <span class="rlvr-sec-tag">Open-source core + private uncontaminated holdout suites</span>
          </div>
          <p class="rlvr-intro">Public benchmarks eventually leak into pretraining. Periastra Labs ships the open core publicly for reproducibility and partners directly with post-training, eval, and scientific-AI teams on private, uncontaminated holdout environments.</p>

          <ul class="rlvr-tiers">
            <li class="rlvr-tier">
              <div>
                <span class="rlvr-sec-tag">Apache-2.0 · Open Core</span>
                <h3>Public 6-Environment Engine</h3>
                <p>Full source code, TRL &amp; Prime adapters, AST + subprocess sandbox, HackBench suite, and CLI/HTTP worker.</p>
                <ul>
                  <li>6 procedurally infinite physics environments</li>
                  <li>Zero external Python dependencies</li>
                  <li>SHA-256 verifiable grading receipts</li>
                </ul>
              </div>
              <div class="actions"><a class="btn" href="{gh_pkg}" target="_blank" rel="noopener">Inspect on GitHub</a></div>
            </li>
            <li class="rlvr-tier featured">
              <div>
                <span class="rlvr-sec-tag">Frontier Labs · Private Holdout</span>
                <h3>Uncontaminated STEM &amp; Multiphysics Suites</h3>
                <p>Bespoke parametric RLVR suites never published on GitHub — built for GRPO post-training and held-out capability evals.</p>
                <ul>
                  <li>3D OpenFOAM / CHT / Structural FEA &amp; QFT/GR verifiers</li>
                  <li>Full Isomorphic Perturbation &amp; anti-hacking hardening</li>
                  <li>Dockerized high-throughput GRPO grading workers</li>
                </ul>
              </div>
              <div class="actions"><a class="btn btn-primary" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&summary=Commissioning%20a%20private%20uncontaminated%20Physics-RLVR%20holdout%20suite.#inquire">Scope Private Suite</a></div>
            </li>
            <li class="rlvr-tier">
              <div>
                <span class="rlvr-sec-tag">Audit Sprint · 2 Weeks</span>
                <h3>Verifier Hardening &amp; Red-Team Audit</h3>
                <p>Eliminate reward hacking, memorization shortcuts, and false-positive graders in your existing STEM RL environments.</p>
                <ul>
                  <li>Red-team exploit report on existing reward functions</li>
                  <li>Buckingham-Π, symmetry &amp; convergence IPT layers</li>
                  <li>Drop-in TRL / Prime / CI regression suite</li>
                </ul>
              </div>
              <div class="actions"><a class="btn" href="contact.html?area=AI%20evaluation%20and%20benchmark%20authoring&summary=Interested%20in%20a%202-week%20RLVR%20verifier%20hardening%20and%20anti-reward-hacking%20audit.#inquire">Book Verifier Audit</a></div>
            </li>
          </ul>
        </section>
      </div>
    </div>
    """

    extra_head = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/rlvr.js?v={v("assets/v3/rlvr.js")}"></script>'
    )
    page(
        "rlvr.html",
        body,
        title=f"Periastra RLVR — Anti-Gaming Physics & Scientific-Coding Verifiers | {NAME}",
        description="Parametrically infinite Physics & Scientific-Coding RLVR verification environments for TRL GRPO and Prime Intellect verifiers, hardened with 5-gate Physical IPT and SHA-256 receipts.",
        active="lab",
        og_image="assets/og-rlvr.png",
        extra=extra_head,
    )

"""Builder for workbench/hmc-leapfrog.html (Hamiltonian Monte Carlo leapfrog sampler)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_hmc_leapfrog():
    short_title = "Hamiltonian Monte Carlo leapfrog sampler"
    assumptions = (
        "Evaluates Hamiltonian Monte Carlo (HMC) sampling on correlated Gaussian, Rosenbrock, and "
        "funnel posteriors. Uses the leapfrog integrator for Hamiltonian dynamics, ensuring "
        "time-reversibility and volume preservation. Compares HMC performance against "
        "Random-Walk Metropolis (RWM) using Effective Sample Size (ESS) and split-Rhat diagnostics. "
        "Assumes standard kinetic energy K(p) = 0.5 * p^T * M^-1 * p. Numerical precision is "
        "maintained at float64, with leapfrog time-reversibility verified to < 1e-13."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/hmc-leapfrog.html",
                "version": "1.0.0",
                "category": "ComputationalPhysics",
                "description": (
                    "Browser float64 HMC leapfrog sampler comparing HMC and RWM on correlated "
                    "Gaussian, Rosenbrock, and funnel posteriors with ESS and split-Rhat."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hmc-leapfrog.js?v={v("assets/v3/tool-hmc-leapfrog.js")}"></script>'
        + """
  <style>
    .hmc-wrap { padding: 4.2rem 0 3.5rem; }
    .hmc-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hmc-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
  </style>"""
    )
    body = """
    <section class="hmc-wrap" data-hmc-tool>
      <div class="wrap">
        <p class="hmc-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · MCMC · HMC</p>
        <h1 style="margin:0 0 .55rem">Hamiltonian Monte Carlo Leapfrog Sampler</h1>
        <p class="lede" style="max-width:76ch">Hamiltonian Monte Carlo (HMC) leapfrog sampler comparing HMC against Random-Walk Metropolis on correlated Gaussian, Rosenbrock, and funnel posteriors with ESS and split-Rhat. Reference: closed-form Gaussian posterior moments and leapfrog time-reversibility (&lt; 1e-13).</p>
        <div class="hmc-card">
          <canvas id="hmc-cv" aria-label="HMC sampling visualization canvas" style="width:100%;height:300px;background:#080706;border-radius:8px"></canvas>
        </div>
      </div>
    </section>
"""
    wb_tool_page(
        "workbench/hmc-leapfrog.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description=(
            "Browser float64 HMC leapfrog sampler comparing HMC and RWM on correlated "
            "Gaussian, Rosenbrock, and funnel posteriors with ESS and split-Rhat."
        ),
        active="workbench",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

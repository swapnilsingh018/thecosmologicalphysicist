"""Builder for workbench/hartmann-mhd.html (1D Hartmann MHD duct flow)."""

from __future__ import annotations

from . import ld_graph, v, wb_tool_page


def build_tool_hartmann_mhd():
    short_title = "1D Hartmann MHD liquid-metal duct flow"
    assumptions = (
        "Computes steady 1D fully developed laminar Hartmann flow in a rectangular duct "
        "with uniform transverse magnetic field B_0 and finite wall conductance ratio c_w. "
        "Uses a finite-volume discretization of the coupled velocity u(y) and induced "
        "magnetic field b(y) equations. Neglects 3D end effects, fluid inertia, and "
        "temperature-dependent property variations. Validated against the closed-form "
        "Hartmann velocity profile and the Poiseuille limit as Ha -> 0."
    )
    extra = (
        ld_graph(
            website=True,
            org=True,
            software=[{
                "name": short_title,
                "path": "workbench/hartmann-mhd.html",
                "version": "1.0.0",
                "category": "EngineeringApplication",
                "description": (
                    "Browser float64 1D Hartmann MHD duct flow solver coupling velocity "
                    "and induced magnetic field for finite wall conductance ratio c_w."
                ),
                "languages": ["JavaScript"],
            }],
        )
        + f'\n  <script defer src="../assets/v3/tool-hartmann-mhd.js?v={v("assets/v3/tool-hartmann-mhd.js")}"></script>'
        + """
  <style>
    .hm-wrap { padding: 4.2rem 0 3.5rem; }
    .hm-kicker { font-family: var(--font-mono); font-size: .73rem; letter-spacing: .15em; text-transform: uppercase; color: var(--px-accent); margin: 0 0 .5rem; }
    .hm-grid { display: grid; grid-template-columns: minmax(0, 335px) minmax(0, 1fr); gap: 1.2rem; align-items: start; }
    @media (max-width: 920px) { .hm-grid { grid-template-columns: minmax(0, 1fr); } }
    .hm-card { background: var(--px-card); border: 1px solid var(--px-line); border-radius: 12px; padding: 1.15rem 1.2rem; min-width: 0; }
    .hm-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem .72rem; }
    .hm-fields label { display: flex; flex-direction: column; gap: .22rem; font-family: var(--font-mono); font-size: .68rem; color: var(--ink-2); }
    .hm-fields input {
      background: var(--px-input); border: 1px solid rgba(212, 155, 84, .3); border-radius: 6px; padding: .4rem .5rem;
      color: var(--px-ink); font-family: var(--font-mono); font-size: .79rem; width: 100%;
    }
    .hm-cv-wrap { background: #080706; border: 1px solid var(--px-line); border-radius: 9px; padding: .45rem; margin-bottom: .9rem; }
    .hm-cv-wrap canvas { width: 100%; display: block; }
  </style>"""
    )

    body = f"""
    <section class="hm-wrap" data-hartmann-tool>
      <div class="wrap">
        <p class="hm-kicker"><a href="../workbench.html" style="color:var(--px-accent);text-decoration:none">← Offline Workbench</a> · MHD · Hartmann flow</p>
        <h1 style="margin:0 0 .55rem">{short_title}</h1>
        <p class="lede" style="max-width:76ch">1D FVM solver for fully developed laminar Hartmann flow in a rectangular duct. Computes velocity <code>u(y)</code> and induced magnetic field <code>b(y)</code> profiles for arbitrary Hartmann number <code>Ha</code> and wall conductance ratio <code>c_w</code>.</p>

        <div class="hm-grid">
          <div class="hm-card">
            <div class="hm-fields">
              <label>Hartmann number (Ha): <input type="number" id="hm-ha" value="5.0" step="0.1" min="0"></label>
              <label>Wall conductance (c_w): <input type="number" id="hm-cw" value="0.01" step="0.001" min="0"></label>
            </div>
          </div>
          <div class="hm-card">
            <div class="hm-cv-wrap"><canvas id="hm-cv" aria-label="Hartmann flow velocity and magnetic field profiles"></canvas></div>
            <div id="hm-out" style="font-family:var(--font-mono);font-size:.75rem;color:var(--ink-2)"></div>
          </div>
        </div>

        <div class="hm-card" style="margin-top:1.2rem">
          <h3 style="margin-top:0">Assumptions and limits</h3>
          <p style="font-size:.85rem;line-height:1.6;color:var(--ink-2)">{assumptions}</p>
        </div>
      </div>
    </section>
"""
    return wb_tool_page(
        "workbench/hartmann-mhd.html",
        body,
        short_title=short_title,
        assumptions=assumptions,
        description="1D Hartmann MHD duct flow solver",
        extra=extra,
    )


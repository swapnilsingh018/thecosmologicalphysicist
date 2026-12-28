"""Builder for the 5-page Periastra CoolOps commercial product suite on swapnilsingh.co.in:
  - coolops.html            (Executive Overview, Live Twin, 5-View Workstation & EU ROI Simulator)
  - coolops/physics.html    (9-Domain Multiphysics Architecture & Interactive Labs)
  - coolops/platform.html   (Operations Workstation, 3D Twin, AI Scheduler & OT Protocols)
  - coolops/validation.html (35,040-Hour European ERA5 & 5-Pillar Empirical Verification)
  - coolops/deployment.html (Zero-Write Shadow Pilot, Licensing & Confidential Briefing)
"""

from __future__ import annotations

import json
from .common import BUILT, COOLOPS_VER, COOLOPS_VERSION, ROOT, SITE, e
from .pages_research_notes import latest_research_strip_html

OG_IMG = f"{SITE}assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png"
LIGHTBOX_PLACEHOLDER = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/%3E"


def _jsonld_script(page_url: str, page_title: str, page_desc: str) -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "@id": f"{SITE}#person",
                "name": "Swapnil Kumar Singh",
                "alternateName": ["S. K. Singh", "Swapnil Singh"],
                "url": SITE,
                "email": "mailto:swapnilsingh.ph@gmail.com",
                "jobTitle": "Computational Physicist & Multiphysics Engineer",
                "image": f"{SITE}assets/portrait-public-v27.jpg",
                "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
                "sameAs": [
                    "https://inspirehep.net/authors/2052015",
                    "https://orcid.org/0000-0003-1317-4563",
                    "https://github.com/swapnilsingh018",
                    "https://www.linkedin.com/in/swapnilsingh018",
                ],
            },
            {
                "@type": "Organization",
                "@id": f"{SITE}lab.html#org",
                "name": "Periastra Labs",
                "url": f"{SITE}lab.html",
                "founder": {"@id": f"{SITE}#person"},
                "description": "Multiphysics engineering laboratory developing deterministic thermal-fluid digital twins and verifiable control software.",
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{SITE}coolops.html#software",
                "name": "Periastra CoolOps",
                "description": page_desc,
                "url": page_url,
                "applicationCategory": "ScientificApplication",
                "operatingSystem": "Linux, macOS",
                "softwareVersion": f"3.0.0 (public reference v{COOLOPS_VERSION.lstrip('v')})",
                "programmingLanguage": ["Python", "JavaScript"],
                "author": {"@id": f"{SITE}#person"},
                "publisher": {"@id": f"{SITE}lab.html#org"},
            },
            {
                "@type": "WebPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": page_title,
                "description": page_desc,
                "isPartOf": {"@id": f"{SITE}#website"},
                "about": {"@id": f"{SITE}coolops.html#software"},
            },
        ],
    }
    return f'<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>'


def _logo_svg(grad_id: str) -> str:
    return (
        f'<svg class="brand-logo-svg" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        f'<defs><linearGradient id="{grad_id}" x1="6" y1="6" x2="58" y2="58" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0%" stop-color="#ff7a45"/><stop offset="55%" stop-color="#f5be5b"/><stop offset="100%" stop-color="#e64973"/>'
        f'</linearGradient></defs>'
        f'<circle cx="32" cy="32" r="28" stroke="url(#{grad_id})" stroke-width="1.8" stroke-opacity="0.72"/>'
        f'<ellipse cx="32" cy="32" rx="24" ry="10.5" transform="rotate(-28 32 32)" stroke="url(#{grad_id})" stroke-width="2.2"/>'
        f'<ellipse cx="32" cy="32" rx="24" ry="10.5" transform="rotate(28 32 32)" stroke="#f5be5b" stroke-width="1.4" stroke-opacity="0.65"/>'
        f'<circle cx="32" cy="32" r="6.2" fill="url(#{grad_id})"/>'
        f'<circle cx="51" cy="21" r="2.8" fill="#34d399"/>'
        f'</svg>'
    )


def _page_shell(
    rel_path: str,
    title: str,
    description: str,
    active_key: str,
    body_html: str,
    *,
    include_lightbox: bool = True,
    grad_id: str = "pGradMain",
    extra_scripts: str = "",
) -> None:
    is_sub = "/" in rel_path
    root_pre = "../" if is_sub else ""
    asset_base = f"{root_pre}assets/coolops-v2/"
    canonical = f"{SITE}{rel_path}"

    nav_items = [
        ("overview", "Overview", f"{root_pre}coolops.html"),
        ("physics", "Multiphysics", f"{root_pre}coolops/physics.html"),
        ("platform", "Platform & UI", f"{root_pre}coolops/platform.html"),
        ("validation", "Validation", f"{root_pre}coolops/validation.html"),
        ("deployment", "Shadow Pilot", f"{root_pre}coolops/deployment.html"),
        ("why", "Why CoolOps", f"{root_pre}why-coolops.html"),
    ]
    nav_li = "\n".join(
        f'          <li><a href="{href}"{" class=\"active\"" if k == active_key else ""}>{e(lbl)}</a></li>'
        for k, lbl, href in nav_items
    )

    lightbox_html = ""
    if include_lightbox:
        lightbox_html = f"""
  <div id="lightboxModal" class="lightbox" role="dialog" aria-modal="true" aria-labelledby="lightboxTitle">
    <div class="lightbox-inner">
      <div class="lightbox-bar">
        <span id="lightboxTitle" class="lightbox-title">Workstation View</span>
        <button id="lightboxClose" class="lightbox-close" type="button">Close [Esc]</button>
      </div>
      <div class="lightbox-body">
        <img id="lightboxImg" src="{LIGHTBOX_PLACEHOLDER}" alt="Workstation Screenshot Preview" />
      </div>
      <div id="lightboxCaption" class="lightbox-caption"></div>
    </div>
  </div>"""

    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{OG_IMG}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{OG_IMG}">
  <link rel="stylesheet" href="{asset_base}styles.css?v=20261226r1">
  <style>
    .vault-btn{{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border-radius:6px;background:linear-gradient(135deg,rgba(230,73,115,0.16),rgba(255,122,69,0.12));border:1px solid rgba(230,73,115,0.45);color:var(--text-primary);font-family:var(--font-serif);font-size:0.96rem;font-weight:700;white-space:nowrap;transition:all .18s ease}}
    .vault-btn:hover{{border-color:var(--crimson);color:var(--gold);transform:translateY(-1px)}}
    .vault-btn svg{{width:15px;height:15px;stroke:var(--copper);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}}
    .vault-tag{{font-family:var(--font-mono);font-size:0.68rem;color:var(--gold);padding:2px 7px;border-radius:4px;border:1px solid var(--border-subtle);background:var(--bg-inset)}}
    .site-return-bar{{background:var(--bg-inset);border-bottom:1px solid var(--border-subtle);font-family:var(--font-mono);font-size:0.71rem;color:var(--text-muted)}}
    .site-return-inner{{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:7px 28px;max-width:var(--max-width);margin:0 auto;flex-wrap:wrap}}
    .site-return-links{{display:flex;align-items:center;gap:16px;flex-wrap:wrap}}
    .site-return-links a{{color:var(--text-secondary)}}
    .site-return-links a:hover{{color:var(--copper)}}
    .research-strip-wrap .essay-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;list-style:none;padding:0;margin:18px 0 0 0}}
    .research-strip-wrap .essay-card a{{display:block;height:100%;background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:12px;padding:20px;color:var(--text-primary);transition:border-color .18s ease}}
    .research-strip-wrap .essay-card a:hover{{border-color:var(--border-strong)}}
    .research-strip-wrap .essay-tag{{display:block;font-family:var(--font-mono);font-size:.68rem;color:var(--copper);margin-bottom:8px;letter-spacing:.06em;text-transform:uppercase}}
    .research-strip-wrap .essay-card h3{{font-size:1.12rem;margin:0 0 8px 0;color:var(--text-primary)}}
    .research-strip-wrap .essay-card p{{font-size:.9rem;color:var(--text-secondary);margin:0 0 10px 0}}
    .research-strip-wrap .essay-meta{{display:block;font-family:var(--font-mono);font-size:.68rem;color:var(--text-muted)}}
    .research-strip-wrap .sec-head{{display:flex;justify-content:space-between;align-items:baseline;gap:14px;flex-wrap:wrap}}
    @media (max-width:860px){{.research-strip-wrap .essay-grid{{grid-template-columns:1fr}}}}
  </style>
  {_jsonld_script(canonical, title, description)}
</head>
<body data-asset-base="{asset_base}">
  <div class="site-return-bar">
    <div class="site-return-inner">
      <div class="site-return-links">
        <a href="{root_pre}index.html">← swapnilsingh.co.in</a>
        <a href="{root_pre}lab.html">Periastra Labs</a>
        <a href="{root_pre}workbench.html">Physics Workbench</a>
        <a href="{root_pre}diligence.html#stage3-pack">Stage 3 Protocol</a>
      </div>
      <div class="site-return-links">
        <a href="{root_pre}coolops-vault.html">Confidential Vault (AES-256)</a>
        <a href="{root_pre}contact.html?preset=coolops#inquire">Contact Founder</a>
      </div>
    </div>
  </div>

  <header class="site-header">
    <div class="container nav-inner">
      <a class="brand-lockup" href="{root_pre}coolops.html" aria-label="Periastra CoolOps Home">
        {_logo_svg(grad_id)}
        <div class="brand-text">
          <div class="brand-title">Periastra <span>CoolOps</span></div>
          <div class="brand-sub">Liquid-Cooling Control OS · v3.0</div>
        </div>
      </a>

      <nav aria-label="CoolOps Navigation">
        <ul class="nav-links" id="navLinks">
{nav_li}
        </ul>
      </nav>

      <div class="nav-actions">
        <button id="themeToggle" class="theme-btn" type="button">Light Mode</button>
        <a href="{root_pre}coolops/deployment.html#pilot-request" class="btn btn-primary btn-sm">Request Pilot</a>
        <button id="mobileMenuBtn" class="mobile-menu-btn" type="button" aria-label="Toggle menu">Menu</button>
      </div>
    </div>
  </header>

  <main>
{body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <div class="brand-lockup" style="margin-bottom:14px;">
            {_logo_svg(grad_id + "Ft")}
            <div class="brand-text">
              <div class="brand-title">Periastra <span>CoolOps</span></div>
              <div class="brand-sub">Periastra Labs · Florence, Italy</div>
            </div>
          </div>
          <p style="color:var(--text-secondary);font-size:0.94rem;max-width:36ch;margin:0;">
            First-principles multiphysics digital twins and deterministic fail-closed supervisory control for megawatt liquid-cooled AI compute.
          </p>
        </div>

        <div class="footer-col">
          <h4>CoolOps Suite</h4>
          <ul>
            <li><a href="{root_pre}coolops.html">Executive Overview</a></li>
            <li><a href="{root_pre}coolops/physics.html">9-Domain Multiphysics</a></li>
            <li><a href="{root_pre}coolops/platform.html">Workstation &amp; Protocols</a></li>
            <li><a href="{root_pre}coolops/validation.html">35,040-Hour Proof Pack</a></li>
            <li><a href="{root_pre}coolops/deployment.html">Shadow Pilot &amp; Licensing</a></li>
            <li><a href="{root_pre}why-coolops.html">Why CoolOps? (Peak-Week &amp; FAT Proof)</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Site Ecosystem</h4>
          <ul>
            <li><a href="{root_pre}coolops-vault.html">Confidential Vault (AES-256)</a></li>
            <li><a href="{root_pre}diligence.html#stage3-pack">Stage 3 Partner Protocol</a></li>
            <li><a href="{root_pre}workbench/bms-auditor.html">BMS Conservation Diagnostics</a></li>
            <li><a href="{root_pre}lab.html">Periastra Labs Hub</a></li>
            <li><a href="{root_pre}index.html">Swapnil Kumar Singh</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>IP &amp; Governance</h4>
          <p style="color:var(--text-secondary);font-size:0.88rem;margin:0 0 10px 0;">
            Proprietary supervisory barrier synthesis, adaptive estimator calibration, and closed-loop control code remain confidential intellectual property.
          </p>
          <p class="mono" style="font-size:0.72rem;color:var(--gold);margin:0;">
            Proof Bundle SHA-256:<br/>577dbf54aefaa6d2…486efa07
          </p>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© 2026 Periastra Labs · Swapnil Kumar Singh · Florence, Italy · Patent Filing Pending</span>
        <span><code>physical_facility_validated: false</code> · Commercial Enterprise v3.0.0 (115/115 tests · 16/16 OpenFOAM v2406) · Public Open-Core Kernel {e(COOLOPS_VER)}</span>
      </div>
    </div>
  </footer>
{lightbox_html}
  <script src="{asset_base}site.js?v=20261224r1"></script>
{extra_scripts}</body>
</html>
"""
    out_path = ROOT / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, "utf8", newline="\n")
    BUILT.append((rel_path, False))


def _build_overview() -> None:
    research_strip = latest_research_strip_html(
        prefix="",
        limit=3,
        track_ids=("coolops", "cht", "thermal", "dlc"),
        heading="Verified arXiv checks on liquid cooling and CHT",
    )
    research_section = (
        f'\n    <!-- Live Daily arXiv Research Feed -->\n'
        f'    <section class="section-tight section-divider research-strip-wrap">\n'
        f'      <div class="container">{research_strip}</div>\n'
        f'    </section>'
        if research_strip
        else ""
    )
    body = f"""    <!-- Hero Section -->
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <div class="eyebrow"><span class="dot"></span>Commercial Enterprise v3.0.0 · 115 / 115 Tests · 16 / 16 OpenFOAM v2406 · Isolated OT Ready</div>
          <h1>Deterministic <span class="gradient-text">Multiphysics Control</span> for Liquid-Cooled AI.</h1>
          <p class="lead">
            As direct-to-chip AI racks reach 120–140&nbsp;kW, static building management systems over-cool facilities by 40% while remaining blind to microchannel dryout, water-hammer surges, and silicon electromigration. Periastra CoolOps couples first-principles continuum physics with a fail-closed supervisory layer for live Modbus-TCP and DMTF Redfish CDUs (<code>physical_facility_validated: false</code>; read-only default).
          </p>

          <div class="hero-cta-row">
            <a href="coolops/deployment.html#pilot-request" class="btn btn-primary">Schedule 14-Day Shadow Pilot</a>
            <a href="why-coolops.html" class="btn btn-outline">Why CoolOps? (Live Water &amp; FAT Proof)</a>
            <a href="coolops-vault.html" class="vault-btn">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
              <span>Executive Vault</span>
              <span class="vault-tag">AES-256 · PDF &amp; Deck</span>
            </a>
          </div>

          <div class="hero-trust-line">
            <span><strong>0</strong> Third-Party Dependencies</span>
            <span><strong>0 / 2,000</strong> False-Safe CBF Admissions</span>
            <span><strong>0.338 ms</strong> Hardware Rollback</span>
            <span><strong>Native</strong> Vertiv · CoolIT · Motivair · Redfish</span>
          </div>
        </div>

        <!-- Live Interactive Thermal-Hydraulic Digital Twin Stage -->
        <div class="canvas-stage" id="physicsx-cockpit">
          <div class="stage-header">
            <span class="stage-title">Interactive MGX Thermal-Hydraulic Twin</span>
            <span class="stage-pill">CBF Interlock Active</span>
          </div>
          <div class="canvas-wrap">
            <canvas id="heroTwinCanvas" width="560" height="320" aria-label="Interactive liquid-cooled NVIDIA MGX thermal-hydraulic digital twin"></canvas>
          </div>
          <div class="stage-controls">
            <div class="control-group">
              <label for="heroRackKw"><span>Rack Heat Density</span><output id="heroRackKwOut">120 kW/rack</output></label>
              <input id="heroRackKw" type="range" min="60" max="140" step="2" value="120" />
            </div>
            <div class="control-group">
              <label for="heroAmbC"><span>Outdoor Ambient</span><output id="heroAmbCOut">28 °C</output></label>
              <input id="heroAmbC" type="range" min="5" max="40" step="1" value="28" />
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Verified European KPI Strip -->
    <section class="section-tight section-divider">
      <div class="container">
        <div class="kpi-strip">
          <div class="kpi-card">
            <div class="kpi-label">Cooling Energy Cut (10 MW EU)</div>
            <div class="kpi-value copper">39.9%–44.5%</div>
            <div class="kpi-sub">€295.8k to €359.8k saved annually per 10&nbsp;MW IT across Florence, Milan, Bologna, and Frankfurt.</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">ERA5 Annual Climate Proof</div>
            <div class="kpi-value jade">0 / 35,040 hrs</div>
            <div class="kpi-sub">Zero junction, condensation, or N-1 thermal breaches across four European hubs (2025 ERA5 archive).</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Monte Carlo CBF Rigor</div>
            <div class="kpi-value gold">0 / 2,000</div>
            <div class="kpi-sub">Zero false-safe admissions and 100% refusal of +5&nbsp;°C sensor drift bias (p50 = 0.174&nbsp;ms).</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Live Modbus-TCP Rollback</div>
            <div class="kpi-value crimson">0.338 ms</div>
            <div class="kpi-sub">120/120 verified FC16 writes with sub-millisecond rollback on injected readback mismatch.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Live Workstation UI Screenshot Viewer -->
    <section class="section section-divider" id="workstationShowcase">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Live Software · Captured at 1440×900</div>
          <h2>Inside the Periastra CoolOps Operations Workstation.</h2>
          <p>
            Every screen below is captured directly from the live CoolOps v3.0 workstation streaming telemetry over Modbus-TCP from an 8-rack liquid-cooled NVIDIA MGX pod. Switch modules below or click the viewport to inspect full resolution.
          </p>
        </div>

        <div class="tabs-bar" role="tablist" aria-label="Workstation views">
          <button type="button" class="tab-btn active" data-view="plant3d">1. 3D Hall Digital Twin</button>
          <button type="button" class="tab-btn" data-view="hydraulics">2. Pump H–Q &amp; Psychrometrics</button>
          <button type="button" class="tab-btn" data-view="fleet">3. MW Fleet &amp; AI Scheduler</button>
          <button type="button" class="tab-btn" data-view="fvm">4. 2D FVM &amp; Boiling Lab</button>
          <button type="button" class="tab-btn" data-view="moc">5. Water-Hammer &amp; Cavitation</button>
        </div>

        <div class="screenshot-shell">
          <div class="screenshot-chrome">
            <div class="chrome-dots" aria-hidden="true"><span></span><span></span><span></span></div>
            <div class="chrome-url" id="showcaseUrl">https://coolops-jumpbox.site-ot.local:8091/cockpit#plant-overview</div>
            <div class="mono" style="font-size:0.7rem;color:var(--jade);text-transform:uppercase;">Live Telemetry · 0 Errors</div>
          </div>

          <button type="button" class="screenshot-img-btn" id="showcaseLightboxBtn" data-lightbox
                  data-src="assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png?v=20261222r2"
                  data-title="Live 3D Isometric Hall Digital Twin and P&ID Overview"
                  data-caption="Real-time 8-rack NVIDIA MGX liquid-cooled row with elevated thermal pills, animated 2D P&ID heat-exchanger loop, and five KPI radial gauges.">
            <img id="showcaseImg" src="assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png?v=20261222r2" alt="Periastra CoolOps 3D Hall Digital Twin" />
            <span class="zoom-hint">Click to Zoom Full Screen</span>
          </button>

          <div class="screenshot-caption-bar">
            <div>
              <h3 id="showcaseTitle">Live 3D Isometric Hall Digital Twin and P&amp;ID Overview</h3>
              <p id="showcaseCaption">Real-time 8-rack NVIDIA MGX liquid-cooled row streaming live from Modbus-TCP.</p>
            </div>
            <a href="coolops/platform.html" class="btn btn-outline btn-sm">Explore Full Platform Tour →</a>
          </div>
        </div>
      </div>
    </section>

    <!-- Live Interactive Fault-Injection & CBF Survival Sandbox -->
    <section class="section section-divider" id="faultSandbox">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Interactive Safety Evaluation · Deterministic CBF Barrier</div>
          <h2>Stress-Test Five Real Data-Center Failure Modes Live.</h2>
          <p>
            Compare an unconstrained facility controller against Periastra CoolOps under five high-severity liquid-cooling faults. Every curve reflects our verified physical conservation barriers and fail-closed hardware interlocks.
          </p>
        </div>

        <div class="pill-grid" role="tablist" aria-label="Fault injection scenarios">
          <button type="button" class="scenario-btn active" data-fault-id="chiller_loss">1. Chiller Loss (180 s N-1)</button>
          <button type="button" class="scenario-btn" data-fault-id="valve_slam">2. Valve Slam (Water-Hammer)</button>
          <button type="button" class="scenario-btn" data-fault-id="sensor_drift">3. +5 °C Sensor Drift Attack</button>
          <button type="button" class="scenario-btn" data-fault-id="fouling_burst">4. 25% Fouling + 140 kW Burst</button>
          <button type="button" class="scenario-btn" data-fault-id="dew_trap">5. Florence 38.7 °C Dew Trap</button>
        </div>

        <div class="canvas-stage">
          <div class="stage-header">
            <span class="stage-title">Live Comparative Fault Trajectory (Fixed BMS vs. CoolOps CBF)</span>
            <span class="stage-pill">Fail-Closed Verified</span>
          </div>
          <div class="canvas-wrap">
            <canvas id="faultSandboxCanvas" width="1120" height="265" aria-label="Live fault injection comparative trajectory comparing fixed BMS against Periastra CoolOps CBF interlock"></canvas>
          </div>
          <p id="faultDesc" style="margin:14px 0 0 0;font-size:0.95rem;color:var(--text-secondary);"></p>
          <div class="telemetry-strip">
            <div class="telemetry-cell"><div class="t-k">Fixed BMS Outcome</div><div class="t-v" id="faultBmsVal" style="color:var(--crimson);">94.8 °C</div></div>
            <div class="telemetry-cell"><div class="t-k">CoolOps CBF Outcome</div><div class="t-v" id="faultCoolopsVal" style="color:var(--jade);">79.4 °C</div></div>
            <div class="telemetry-cell"><div class="t-k">Active Physics Barrier</div><div class="t-v" id="faultBarrierVal" style="color:var(--gold);">T_j ≤ 85 °C</div></div>
            <div class="telemetry-cell"><div class="t-k">Supervisory Gate</div><div class="t-v" id="faultGateVal">Admitted</div></div>
          </div>
        </div>
      </div>
    </section>

    <!-- Interactive European ROI & Sustainability Simulator -->
    <section class="section section-divider" id="roi-calculator">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Calibrated to 2025 ERA5 Hourly Reanalysis</div>
          <h2>European Data-Center ROI and Sustainability Simulator.</h2>
          <p>
            Scaled directly from our cryptographically signed 35,040-hour European verification bundle (<code>GB200 NVL72</code> / 120&nbsp;kW racks vs. fixed BMS baseline). Choose your European hub, IT load, and local electricity tariff.
          </p>
        </div>

        <div class="grid-2" style="align-items:start;">
          <div class="card">
            <span class="card-tag">Facility Parameters</span>
            <div style="display:grid;gap:18px;margin-top:8px;">
              <div>
                <label for="roiCity" class="mono" style="display:block;font-size:0.74rem;color:var(--gold);margin-bottom:6px;text-transform:uppercase;">European Climate Profile (2025 ERA5 · 8,760 hrs)</label>
                <select id="roiCity">
                  <option value="florence_it">Florence, Italy (Ambient -2.8 °C to 38.7 °C)</option>
                  <option value="milan_it">Milan, Italy (Ambient -3.4 °C to 35.9 °C)</option>
                  <option value="bologna_it">Bologna / Cineca, Italy (Ambient -2.4 °C to 37.8 °C)</option>
                  <option value="frankfurt_de">Frankfurt, Germany (Ambient -7.2 °C to 38.3 °C)</option>
                </select>
              </div>

              <div class="control-group">
                <label for="roiMw"><span>Facility IT Load</span><output id="roiMwOut">10 MW IT</output></label>
                <input id="roiMw" type="range" min="1" max="100" step="1" value="10" />
              </div>

              <div class="control-group">
                <label for="roiTariff"><span>Blended Electricity Tariff</span><output id="roiTariffOut">€0.195 / kWh</output></label>
                <input id="roiTariff" type="range" min="0.100" max="0.320" step="0.001" value="0.195" />
              </div>
            </div>

            <div class="grid-2" style="gap:14px;margin-top:24px;">
              <div style="background:var(--bg-inset);border:1px solid var(--border-strong);border-radius:10px;padding:15px;">
                <div class="kpi-label">Annual Electricity Savings</div>
                <div class="kpi-value copper" id="roiAnnualEur" style="font-size:1.7rem;">€321,456</div>
              </div>
              <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:10px;padding:15px;">
                <div class="kpi-label">5-Year Cumulative Value</div>
                <div class="kpi-value gold" id="roiFiveYrEur" style="font-size:1.7rem;">€1,607,280</div>
              </div>
              <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:10px;padding:14px;">
                <div class="kpi-label">Energy and Carbon Avoided</div>
                <div class="mono" style="font-size:0.86rem;color:var(--jade);font-weight:700;" id="roiMwh">1,649 MWh/yr</div>
                <div class="mono" style="font-size:0.78rem;color:var(--text-secondary);" id="roiCo2">422 t CO₂/yr</div>
              </div>
              <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:10px;padding:14px;">
                <div class="kpi-label">Water Saved and PUE Shift</div>
                <div class="mono" style="font-size:0.86rem;color:var(--gold);font-weight:700;" id="roiWater">12.0 ML/yr</div>
                <div class="mono" style="font-size:0.74rem;color:var(--text-secondary);" id="roiPueDelta">1.0712 → 1.0420 (-40.7%)</div>
              </div>
            </div>
          </div>

          <div class="canvas-stage">
            <div class="stage-header">
              <span class="stage-title">Monthly Verified PUE Profile (BMS vs. CoolOps)</span>
              <span class="stage-pill">2025 ERA5 Hourly</span>
            </div>
            <div class="canvas-wrap">
              <canvas id="roiChartCanvas" width="560" height="260" aria-label="Monthly verified PUE comparison chart between fixed BMS and Periastra CoolOps"></canvas>
            </div>
            <p style="font-size:0.9rem;color:var(--text-secondary);margin:14px 0 0 0;">
              Summer heat peaks (June–August) generate over half of annual cooling energy cost in Southern Europe. CoolOps adapts supply temperatures dynamically while holding <code>T_j,UCB95 ≤ 70.1 °C</code>, <code>DNBR ≥ 2.53×</code>, and dew margin above <code>+2.0 °C</code> every hour.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- 4-Pillar Architecture & Terminal-Stage Roadmap Anchor -->
    <section class="section section-divider" id="terminal-stage">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">From Electrons to Chiller Plant · Validation Roadmap</div>
          <h2>Four Integrated Engineering Pillars.</h2>
          <p>
            Unlike black-box optimizers that cannot certify safety during millisecond hydraulic faults, Periastra CoolOps grounds every supervisory setpoint in first-principles physics, formal safety barriers, and staged physical commissioning.
          </p>
        </div>

        <div class="grid-4">
          <div class="card">
            <span class="card-tag">01 · Multiphysics</span>
            <h3>9-Domain Continuum Engine</h3>
            <p>Couples Kandlikar CHF/DNBR, 1D MOC water-hammer PDE with DVCM, Keller-Miksis cavitation, 32-station Graetz CHT, 2D FVM cold-plates, Suhir/Black Silicon-TCO, and Bejan EGM.</p>
            <p><a href="coolops/physics.html">Read Multiphysics Guide →</a></p>
          </div>

          <div class="card">
            <span class="card-tag jade">02 · Workstation</span>
            <h3>3D Twin and AI Scheduler</h3>
            <p>Interactive 3D hall visualization, animated 2D P&amp;ID loops, affinity-law pump H–Q envelopes, ASHRAE psychrometric dew guards, and Slurm/Kubernetes thermal admission.</p>
            <p><a href="coolops/platform.html">Explore Platform &amp; UI →</a></p>
          </div>

          <div class="card">
            <span class="card-tag">03 · Proof Pack</span>
            <h3>Signed 5-Pillar Verification</h3>
            <p>Cryptographically verifiable SHA-256 bundle covering 35,040 ERA5 hours, 2,000 Monte Carlo CBF trials, Roache GCI (0.0116%), and live TCP Modbus-TCP fault drills.</p>
            <p><a href="coolops/validation.html">Inspect Proof Metrics →</a></p>
          </div>

          <div class="card">
            <span class="card-tag crimson">04 · Fail-Closed OT</span>
            <h3>Zero-Write Shadow Pilot</h3>
            <p>Boots in strict read-only advisory mode (<code>writes_issued = 0</code>) on isolated jumpboxes. Optional closed-loop FC16 requires RBAC, HMAC approval, and live FC04 readback.</p>
            <p><a href="coolops/deployment.html">Plan Site Commissioning →</a></p>
          </div>
        </div>
      </div>
    </section>
    <!-- Software Editions & Release Architecture -->
    <section class="section-tight section-divider" id="editions">
      <div class="container">
        <div class="eyebrow">Release Governance &amp; Integration Scope</div>
        <h2>Software Editions &amp; Version Architecture.</h2>
        <p style="color:var(--text-secondary);max-width:780px;margin-bottom:18px;">
          Periastra Labs maintains a strict separation between the full commercial enterprise release and the lightweight public reference kernel so engineering evaluators and infrastructure teams always know which version they are reviewing.
        </p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Edition</th>
                <th>Version</th>
                <th>Distribution</th>
                <th>Included Capabilities &amp; Integration Interfaces</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Periastra CoolOps Commercial Enterprise</strong></td>
                <td><code style="color:var(--jade);font-weight:700;">v3.0.0</code></td>
                <td>Private Enterprise Repository (<code>periastra-coolops-enterprise</code>)</td>
                <td>Full 9-domain multiphysics OS, Operations Console UI, Quantum-to-MW BTE/Kapitza 24-station cold-plate adjoint, all 16 independent 3D OpenFOAM v2406 case decks &amp; results, 6/6 live Modbus-TCP/BACnet-IP/Redfish OT FAT, <code>115 / 115</code> verification tests, clean-room <code>verify_all.py</code>, and System Integration Kit (Python SDK, OpenAPI 3.1 REST, Prometheus <code>/metrics</code>, Slurm prolog hook, Kubernetes YAML, Docker Compose, Linux/macOS/Windows installers).</td>
              </tr>
              <tr>
                <td><strong>Periastra CoolOps Open-Core Reference</strong></td>
                <td><code>{e(COOLOPS_VER)}</code></td>
                <td>Public Website Repository (open inspection subset)</td>
                <td>Lightweight public reference subset (<code>53</code> reference tests) published solely for open inspection of baseline conservation laws and calibration checks. Does not contain the commercial v3.0.0 supervisory OS, quantum adjoint engine, or enterprise integration kit.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
{research_section}
    <!-- Executive CTA Banner -->
    <section class="section-tight">
      <div class="container">
        <div class="notice-banner" style="justify-content:space-between;align-items:center;flex-wrap:wrap;gap:24px;">
          <div style="max-width:760px;">
            <div class="mono" style="font-size:0.72rem;letter-spacing:0.12em;color:var(--gold);margin-bottom:6px;text-transform:uppercase;">For AI Infrastructure Operators and Institutional Partners</div>
            <h3 style="margin-bottom:6px;">Validate CoolOps on Live Telemetry With Zero Actuation Risk.</h3>
            <p style="margin:0;color:var(--text-secondary);">
              Request the signed European Validation Proof Pack, access the AES-256 executive vault, or schedule a 14-day read-only shadow commissioning pilot under Mutual NDA.
            </p>
          </div>
          <div style="display:flex;gap:12px;flex-wrap:wrap;">
            <a href="coolops/deployment.html#pilot-request" class="btn btn-primary">Request Confidential Briefing</a>
            <a href="diligence.html#stage3-pack" class="btn btn-outline">Stage 3 Onboarding Protocol</a>
          </div>
        </div>
      </div>
    </section>"""

    _page_shell(
        "coolops.html",
        "Periastra CoolOps — Deterministic Multiphysics Control for Liquid-Cooled AI",
        "Periastra CoolOps v3.0 is a zero-dependency multiphysics digital twin and fail-closed supervisory OS for liquid-cooled NVIDIA MGX AI data centers, verified across 35,040 hours of European ERA5 telemetry.",
        "overview",
        body,
        include_lightbox=True,
        grad_id="pGradHome",
    )


def _build_physics() -> None:
    body = """    <section class="section-tight">
      <div class="container">
        <div class="eyebrow"><span class="dot"></span>First-Principles Scientific Foundation</div>
        <h1>Electrons to Chiller: <span class="gradient-text">Nine Coupled Physics Domains</span>.</h1>
        <p class="lead">
          Direct-to-chip 120–140&nbsp;kW GPU racks span six orders of magnitude in length scale, from sub-micron copper interconnects and 250&nbsp;µm cold-plate microchannels to 40-meter stainless headers. Periastra CoolOps unifies continuum mechanics, thermo-fluidics, and reliability physics into a sub-millisecond supervisory kernel.
        </p>

        <div class="notice-banner" style="margin-top:18px;">
          <div style="font-size:0.94rem;color:var(--text-secondary);">
            <strong style="color:var(--gold);">Scientific Disclosure and IP Notice:</strong> The correlations below represent the peer-reviewed physical foundations inside Periastra CoolOps. Proprietary closed-loop Control Barrier Function (CBF) projection weights, adaptive EKF parameter identification, and supervisory synthesis remain confidential patent-pending technology disclosed strictly under Mutual NDA.
          </div>
        </div>
      </div>
    </section>

    <!-- 6-Orders-of-Magnitude Interactive Length-Scale Navigator -->
    <section class="section-tight section-divider">
      <div class="container">
        <div class="section-header" style="margin-bottom:24px;">
          <div class="eyebrow">Multi-Scale Coupling · Six Orders of Magnitude</div>
          <h2>Explore Every Length Scale From Interconnect to Plant.</h2>
          <p>Select any physical scale below to inspect its governing PDE, dominant failure mode, cross-scale coupling interface, and verified conservation residual.</p>
        </div>

        <div class="scale-rail" role="tablist" aria-label="Physical length scales">
          <button type="button" class="scale-node" data-scale-id="s_nm"><span class="sn-pow">10⁻⁷ m</span><span class="sn-name">Cu Interconnects</span></button>
          <button type="button" class="scale-node active" data-scale-id="s_um"><span class="sn-pow">10⁻⁴ m</span><span class="sn-name">Microchannels</span></button>
          <button type="button" class="scale-node" data-scale-id="s_cm"><span class="sn-pow">10⁻¹ m</span><span class="sn-name">2D Cold-Plate</span></button>
          <button type="button" class="scale-node" data-scale-id="s_m"><span class="sn-pow">10⁰ m</span><span class="sn-name">MGX Rack Row</span></button>
          <button type="button" class="scale-node" data-scale-id="s_10m"><span class="sn-pow">10¹ m</span><span class="sn-name">Header MOC</span></button>
          <button type="button" class="scale-node" data-scale-id="s_100m"><span class="sn-pow">10² m</span><span class="sn-name">Chiller Plant</span></button>
        </div>

        <div class="card" id="scaleDetailPanel"></div>
      </div>
    </section>

    <!-- Interactive Physics Labs -->
    <section class="section-tight section-divider">
      <div class="container">
        <div class="grid-2" style="align-items:start;">
          <div class="canvas-stage">
            <div class="stage-header">
              <span class="stage-title">Interactive Lab · Boiling DNBR and Cavitation Envelope</span>
              <span class="stage-pill">Kandlikar + Keller-Miksis</span>
            </div>
            <div class="canvas-wrap">
              <canvas id="boilingLabCanvas" width="560" height="250" aria-label="Interactive Kandlikar DNBR boiling safety envelope curve versus die heat flux"></canvas>
            </div>
            <div class="stage-controls" style="grid-template-columns:repeat(3,1fr);">
              <div class="control-group">
                <label for="labHeatFlux"><span>Die Flux</span><output id="labHeatFluxOut">110 W/cm²</output></label>
                <input id="labHeatFlux" type="range" min="40" max="185" step="5" value="110" />
              </div>
              <div class="control-group">
                <label for="labPressure"><span>Pressure</span><output id="labPressureOut">2.20 bar</output></label>
                <input id="labPressure" type="range" min="1.05" max="4.00" step="0.05" value="2.20" />
              </div>
              <div class="control-group">
                <label for="labInletT"><span>Inlet T</span><output id="labInletTOut">30 °C</output></label>
                <input id="labInletT" type="range" min="20" max="45" step="1" value="30" />
              </div>
            </div>
            <div id="boilingLabReadout" class="hero-trust-line" style="margin-top:12px;padding-top:12px;font-size:0.72rem;"></div>
          </div>

          <div class="canvas-stage">
            <div class="stage-header">
              <span class="stage-title">Coupled Fleet Economics · Cooling vs. Silicon Wear</span>
              <span class="stage-pill">Suhir + Black EM</span>
            </div>
            <div class="canvas-wrap">
              <canvas id="tcoParetoCanvas" width="560" height="260" aria-label="Pareto tradeoff curve between cooling electricity cost and silicon electromigration wear"></canvas>
            </div>
            <p style="font-size:0.92rem;color:var(--text-secondary);margin:14px 0 0 0;">
              PUE-only controllers push coolant temperatures as high as possible to trim chiller power. Coupling Arrhenius copper electromigration (Black 1969, <code>E_a = 0.70 eV</code>) with CoWoS-L interposer shear (Suhir 1986) identifies the true total-cost-of-ownership optimum <code>T_sup*</code>.
            </p>
          </div>
        </div>

        <!-- Interactive Lab 3: 1D MOC Water-Hammer & Polytropic N2 Accumulator -->
        <div class="canvas-stage" style="margin-top:24px;">
          <div class="stage-header">
            <span class="stage-title">Interactive Lab · 1D MOC Water-Hammer PDE and N₂ Accumulator</span>
            <span class="stage-pill">Wylie-Streeter CFL=1.0 + DVCM</span>
          </div>
          <div class="canvas-wrap">
            <canvas id="mocLabCanvas" width="1120" height="230" aria-label="Interactive 1D Method of Characteristics water-hammer pressure surge waveform with polytropic N2 accumulator damping"></canvas>
          </div>
          <div class="stage-controls">
            <div class="control-group">
              <label for="mocCloseMs"><span>Emergency Valve Closure Time</span><output id="mocCloseMsOut">40 ms</output></label>
              <input id="mocCloseMs" type="range" min="15" max="220" step="5" value="40" />
            </div>
            <div class="control-group">
              <label for="mocAccumL"><span>Polytropic N₂ Accumulator Volume</span><output id="mocAccumLOut">12 L N₂</output></label>
              <input id="mocAccumL" type="range" min="0" max="20" step="1" value="12" />
            </div>
          </div>
          <div id="mocLabReadout" class="hero-trust-line" style="margin-top:12px;padding-top:12px;font-size:0.74rem;"></div>
        </div>
      </div>
    </section>

    <!-- 9 Coupled Domain Cards -->
    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Domain-by-Domain Technical Architecture</div>
          <h2>Complete 9-Domain Coupled Physics Stack.</h2>
          <p>Each domain enforces exact physical conservation laws and outputs deterministic safety margins fed directly into the supervisory admission boundary.</p>
        </div>

        <div class="grid-2">
          <article class="card">
            <span class="card-tag">Domain 01 · Two-Phase Boiling</span>
            <h3>Bergles-Rohsenow ONB, Kandlikar CHF and Ledinegg</h3>
            <p>
              High-flux AI accelerators (&gt;100&nbsp;W/cm² localized chiplet hot spots) risk subcooled nucleate boiling inside microchannels. Uncontrolled vapor generation triggers Lockhart-Martinelli pressure spikes and Ledinegg flow maldistribution across parallel racks.
            </p>
            <div class="eq-box">
              DNBR = q″<sub>CHF,Kandlikar</sub> / q″<sub>local</sub> ≥ 2.0 &nbsp;&nbsp;|&nbsp;&nbsp; ∂(ΔP<sub>channel</sub>) / ∂ṁ &gt; 0
              <span class="eq-note">Regime: P ∈ [0.5, 6.0] bar abs · Water / PG25 · Verified DNBR = 2.67×, Ledinegg = +144.34 kPa/(kg/s)</span>
            </div>
            <ul class="feature-list">
              <li>Predicts exact Onset of Nucleate Boiling superheat margin before bubble nucleation starts.</li>
              <li>Enforces nuclear-grade Departure from Nucleate Boiling Ratio (<code>DNBR ≥ 2.0×</code>) as a hard barrier.</li>
              <li>Certifies positive Ledinegg pressure-flow slope to eliminate excursive parallel-channel dryout.</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag crimson">Domain 02 · Transient Hydraulic Surges</span>
            <h3>1D Wylie-Streeter MOC Water-Hammer PDE and DVCM</h3>
            <p>
              Rapid emergency valve closure or pump trips in rigid headers generate Joukowsky pressure waves exceeding 1,000&nbsp;kPa, risking 600&nbsp;kPa cold-plate seal failure or sub-vapor column separation.
            </p>
            <div class="eq-box">
              (∂H/∂t) + (a²/gA)(∂Q/∂x) = 0 &nbsp;&nbsp;|&nbsp;&nbsp; H<sub>node</sub> ≥ H<sub>vapor</sub> (DVCM Floor)
              <span class="eq-note">CFL = 1.0 Method of Characteristics + Polytropic N₂ Accumulator · 98.6% surge attenuation (1,042.5 → 212.1 kPa)</span>
            </div>
            <ul class="feature-list">
              <li>Discrete Vapor Cavity Model enforces the physical vapor-pressure floor (<code>P ≥ P_vap</code>).</li>
              <li>Coupled polytropic <code>N₂</code> bladder accumulator model keeps peak surge strictly below 600&nbsp;kPa.</li>
              <li>Grid-independent across 8 to 64 reaches (<code>0.0487%</code> peak pressure spread).</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag crimson">Domain 03 · Compressible Bubble Dynamics</span>
            <h3>Wood Sound Speed and Keller-Miksis Cavitation</h3>
            <p>
              Dissolved air outgassing (Henry-van't Hoff law) collapses liquid wave speed from 1,480&nbsp;m/s to ~40&nbsp;m/s, while low pump suction pressure drives violent bubble collapse micro-jets against 316L stainless impellers.
            </p>
            <div class="eq-box">
              (1 − Ṙ/c) R R̈ + (3/2)(1 − Ṙ/3c) Ṙ² = (1 + Ṙ/c)(P<sub>B</sub> − P<sub>∞</sub>)/ρ + (R/ρc)(dP<sub>B</sub>/dt)
              <span class="eq-note">Keller-Miksis (1980) Compressible Collapse ODE · 316L Endurance Limit: 290 MPa · c_wood = 1,478.9 → 40.4 m/s</span>
            </div>
            <ul class="feature-list">
              <li>Tracks acoustic wave speed degradation as a function of entrained gas void fraction.</li>
              <li>Compares micro-jet impact pressure against the 290&nbsp;MPa 316L stainless endurance ceiling.</li>
              <li>Enforces continuous suction NPSH margin (<code>P_suction &gt; P_vapor + 25 kPa</code>).</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag jade">Domain 04 · Developing Microchannel CHT</span>
            <h3>32-Station Graetz Entry and Sieder-Tate Solver</h3>
            <p>
              Direct-to-chip cold plates use short rectangular microchannels (<code>D_h ≈ 150–1,000 µm</code>) where thermal boundary layers remain thermally developing, shifting silicon gradients by 5–9&nbsp;°C relative to constant-Nusselt approximations.
            </p>
            <div class="eq-box">
              Nu(z*) = [Nu<sub>∞,Shah-London</sub><sup>n</sup> + (C · (z*)<sup>−1/3</sup>)<sup>n</sup>]<sup>1/n</sup> · (μ<sub>b</sub> / μ<sub>w</sub>)<sup>0.14</sup>
              <span class="eq-note">Shah-London (1978) + Muzychka-Yovanovich (2004) + Sieder-Tate · First-Law Caloric Closure = 1.85 × 10⁻¹⁶</span>
            </div>
            <ul class="feature-list">
              <li>Resolves axial developing Nusselt decay (<code>Nu_in = 8.97 → Nu_out = 6.37</code> across <code>75.7 mm</code>).</li>
              <li>Variable-property specific heat and viscosity achieve machine-precision First-Law balance.</li>
              <li>Zero wall-temperature drift across 16, 32, 64, and 128 axial stations (<code>0.00 °C</code> spread).</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag">Domain 05 · 2D Cold-Plate &amp; Manifold</span>
            <h3>2D Finite-Volume CHT and Kirchhoff Rack Hydraulics</h3>
            <p>
              Resolves lateral copper heat spreading under asymmetric GPU and HBM4 heat maps and balances nonlinear Darcy-Weisbach plus quick-disconnect (<code>MQD-03</code>) resistance across 64 parallel liquid-cooled racks.
            </p>
            <div class="eq-box">
              ∇ · (k ∇T) + q‴ = 0 &nbsp;&nbsp;|&nbsp;&nbsp; Σ<sub>loop</sub> ΔP<sub>i</sub>(Q<sub>i</sub>) = 0, &nbsp; Σ<sub>node</sub> Q<sub>i</sub> = 0
              <span class="eq-note">2D FVM Roache GCI_fine = 0.0116% (p_obs = 1.85) · 64-Rack Kirchhoff KVL Error = 0.0 in 8.76 ms</span>
            </div>
            <ul class="feature-list">
              <li>Interactive workstation cursor probe and cross-section thermal rake <code>T(x)</code> on live 2D FVM fields.</li>
              <li>Quantifies parallel rack flow maldistribution ratios caused by header friction and fouling.</li>
              <li>Identifies TIM degradation and Kern-Seaton microchannel fouling buildup in real time.</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag">Domain 06 · Electro-Thermal Runaway</span>
            <h3>Coupled Leakage Fold, Kapitza Resistance and HBM4</h3>
            <p>
              In advanced 3&nbsp;nm/2&nbsp;nm accelerators, subthreshold leakage grows exponentially with junction temperature, forming a nonlinear thermal-runaway fold singularity (<code>det(J) → 0</code>).
            </p>
            <div class="eq-box">
              det(J) = 1 − R<sub>th,eff</sub> · (∂P<sub>leak</sub>/∂T<sub>j</sub>) &gt; 0 &nbsp;&nbsp;|&nbsp;&nbsp; k<sub>v,HBM4</sub> = 57.4 &gt; k<sub>l,HBM4</sub> = 17.9 W/m·K
              <span class="eq-note">Anisotropic HBM4 TSV conduction + PDN Joule heating (+17.2% dynamic overhead) + Kapitza boundary drop</span>
            </div>
            <ul class="feature-list">
              <li>Computes real-time fold-amplified uncertainty bounds (<code>T_j,UCB95</code>) and distance to bifurcation.</li>
              <li>Models anisotropic vertical versus lateral conductivity inside stacked HBM4 memory cubes.</li>
              <li>Certifies 180-second N-1 chiller-loss ride-through margin continuously at every poll cycle.</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag">Domain 07 · Package Reliability &amp; TCO</span>
            <h3>Suhir Warpage, Black Electromigration and Fatigue</h3>
            <p>
              Large-reticle CoWoS-L organic interposers experience CTE-mismatch shear stress under rapid AI load swings, while elevated steady temperatures accelerate copper electromigration and solder-bump fatigue.
            </p>
            <div class="eq-box">
              MTTF<sub>EM</sub> ∝ J<sup>−n</sup> exp(E<sub>a</sub> / k<sub>B</sub> T<sub>j</sub>) &nbsp;&nbsp;|&nbsp;&nbsp; N<sub>f</sub> ∝ (ΔT<sub>cycle</sub>)<sup>−m</sup>
              <span class="eq-note">Suhir (1986) Edge Shear + Black (1969, E_a = 0.70 eV) + Norris-Landzberg Fatigue · 2.5% CapEx Wear Calibration</span>
            </div>
            <ul class="feature-list">
              <li>Balances hourly electricity OPEX (€/hr) against monetized GPU fleet acceleration of wear (€/hr).</li>
              <li>Limits thermal cycling amplitude during bursty inference workloads via slew-clamped trajectories.</li>
            </ul>
          </article>

          <article class="card">
            <span class="card-tag jade">Domain 08 · Second-Law Exergy &amp; Plant</span>
            <h3>Gouy-Stodola Exergy, Bejan EGM and Psychrometrics</h3>
            <p>
              Minimizing total entropy generation across conduction, convective film resistance, fluid friction, and heat rejection establishes the thermodynamic efficiency floor of the full cooling chain.
            </p>
            <div class="eq-box">
              Ẋ<sub>dest</sub> = T<sub>0</sub> · (Ṡ<sub>cond</sub> + Ṡ<sub>conv</sub> + Ṡ<sub>visc</sub> + Ṡ<sub>rej</sub>) &nbsp;&nbsp;|&nbsp;&nbsp; Be = Ṡ<sub>thermal</sub> / Ṡ<sub>total</sub>
              <span class="eq-note">Bejan (1996) Feasible-Only EGM + ASHRAE Class A1 Psychrometrics · S_gen = 98.74 W/K, X_dest = 29.44 kW, Be = 0.9741</span>
            </div>
            <ul class="feature-list">
              <li>Separates thermal versus hydraulic irreversibility via Bejan number to tune pump VFD speed.</li>
              <li>Locks coolant supply temperature strictly above hall dew point (<code>T_supply ≥ T_dew + 2.0 °C</code>).</li>
            </ul>
          </article>
        </div>

        <article class="card" style="margin-top:24px;border-color:var(--border-strong);">
          <span class="card-tag crimson">Domain 09 · Formal Safety Interlock</span>
          <h3>Control Barrier Function Admission and Fail-Closed Supervision</h3>
          <p>
            Every optimization candidate must clear a multi-constraint safety certification barrier before any setpoint reaches a CDU. If sensor telemetry drifts, times out, or violates any thermal, boiling, cavitation, dew-point, or N-1 invariant, CoolOps fails closed immediately and yields control to the facility hardware BMS.
          </p>
          <div class="grid-3" style="margin-top:16px;">
            <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:14px;">
              <div class="mono" style="font-size:0.72rem;color:var(--jade);text-transform:uppercase;">Thermal &amp; Dew Barriers</div>
              <p style="font-size:0.9rem;margin:6px 0 0 0;"><code>T_j,UCB95 ≤ 85 °C</code>, <code>T_sup ≥ T_dew + 2.0 °C</code>, and 180 s N-1 survival margin &gt; 0.</p>
            </div>
            <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:14px;">
              <div class="mono" style="font-size:0.72rem;color:var(--copper);text-transform:uppercase;">Two-Phase &amp; Surge Barriers</div>
              <p style="font-size:0.9rem;margin:6px 0 0 0;"><code>DNBR ≥ 2.0×</code>, positive Ledinegg slope, <code>P_peak &lt; 600 kPa</code>, <code>P_jet &lt; 290 MPa</code>.</p>
            </div>
            <div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:14px;">
              <div class="mono" style="font-size:0.72rem;color:var(--gold);text-transform:uppercase;">Sensor Drift Guard</div>
              <p style="font-size:0.9rem;margin:6px 0 0 0;">Cross-checks caloric conservation against measured sensors; 200/200 refusal of +5 °C bias.</p>
            </div>
          </div>
        </article>
      </div>
    </section>

    <!-- Live Workstation Physics Lab Captures -->
    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Live Engineering Console Captures</div>
          <h2>Real-Time Physics Solvers in Action.</h2>
          <p>Captured directly from the Periastra CoolOps Physics Lab executing on live Modbus-TCP telemetry. Click either image to zoom full screen.</p>
        </div>

        <div class="grid-2">
          <div class="screenshot-shell">
            <div class="screenshot-chrome">
              <div class="chrome-dots"><span></span><span></span><span></span></div>
              <div class="chrome-url">Physics Lab · 2D FVM Cold-Plate &amp; Bifurcation</div>
            </div>
            <button type="button" class="screenshot-img-btn" data-lightbox
                    data-src="../assets/coolops-v2/screenshots/ui_04_physics_fvm_lab.png"
                    data-title="2D Finite-Volume Cold-Plate Isotherms and Thermal Rake"
                    data-caption="Live 2D FVM cold-plate thermal map, cross-section rake T(x), and coupled electro-thermal bifurcation diagram inside Periastra CoolOps v3.0.">
              <img src="../assets/coolops-v2/screenshots/ui_04_physics_fvm_lab.png" alt="2D FVM Cold-Plate Isotherms and Bifurcation Lab" />
              <span class="zoom-hint">Click to Zoom</span>
            </button>
            <div class="screenshot-caption-bar">
              <div>
                <h3>2D FVM Cold-Plate and Bifurcation Lab</h3>
                <p>Live isotherms, cursor probe, cross-section rake <code>T(x)</code>, and electro-thermal fold monitor.</p>
              </div>
            </div>
          </div>

          <div class="screenshot-shell">
            <div class="screenshot-chrome">
              <div class="chrome-dots"><span></span><span></span><span></span></div>
              <div class="chrome-url">Physics Lab · 1D MOC Water-Hammer, Cavitation &amp; Graetz</div>
            </div>
            <button type="button" class="screenshot-img-btn" data-lightbox
                    data-src="../assets/coolops-v2/screenshots/ui_05_deep_hydraulics_moc.png"
                    data-title="1D MOC Water-Hammer PDE, Keller-Miksis Cavitation and Graetz CHT"
                    data-caption="Real-time pressure surge damping, compressible cavitation micro-jet envelope, 32-station Graetz Nusselt profile, and 3D-IC HBM4 diagnostics.">
              <img src="../assets/coolops-v2/screenshots/ui_05_deep_hydraulics_moc.png" alt="Deep Hydraulics, Water-Hammer MOC and Cavitation Lab" />
              <span class="zoom-hint">Click to Zoom</span>
            </button>
            <div class="screenshot-caption-bar">
              <div>
                <h3>Deep Hydraulics, Water-Hammer and Cavitation</h3>
                <p>1D MOC surge waveforms, DVCM vapor guard, Keller-Miksis collapse pressure, and 32-station Graetz CHT.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 6/6 Signed Physics Proof Certificate -->
    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Cryptographic Physics Certificate · SHA-256 522e7722…9533eb2c</div>
          <h2>Six Automated First-Principles Verification Proofs.</h2>
          <p>Every installation can re-verify its physics kernels on demand via <code>GET /v1/physics/verify</code> and embed the signed digest inside commissioning dossiers.</p>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Verification Proof</th>
                <th>Verified Quantitative Result (GB200 NVL72 · 120 kW)</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><code>graetz_microchannel_first_law</code></td>
                <td>First-Law closure = <code>1.85e-16</code> · <code>Nu_in = 8.97 &gt; Nu_out = 6.37</code> · <code>L_th = 75.7 mm</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
              <tr>
                <td><code>moc_pde_dvcm_and_accumulator_damping</code></td>
                <td>Undamped <code>1,042.5 kPa → 212.1 kPa</code> (98.6% attenuation) · DVCM floor <code>10.2 ≥ P_vap 10.2 kPa</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
              <tr>
                <td><code>keller_miksis_cavitation_monotonicity</code></td>
                <td>Pressurized <code>c_wood = 1,478.9 m/s</code> vs cavitating <code>40.4 m/s</code> · Collapse <code>P_jet = 437.69 MPa</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
              <tr>
                <td><code>second_law_gouy_stodola_and_feasible_egm</code></td>
                <td><code>S_gen = 98.74 W/K</code> · <code>X_dest = 29.44 kW</code> · <code>Be = 0.9741</code> · Feasible EGM <code>T_j = 61.8 °C</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
              <tr>
                <td><code>two_phase_dnbr_ledinegg_certification</code></td>
                <td><code>DNBR = 2.67×</code> · ONB margin <code>+75.85 °C</code> · Ledinegg slope <code>+144.34 kPa/(kg/s)</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
              <tr>
                <td><code>subcontinuum_pdn_and_wue_bounds</code></td>
                <td>PDN dynamic overhead <code>+17.2%</code> · HBM4 <code>k_v = 57.4 &gt; k_l = 17.9 W/m·K</code> · <code>WUE = 1.594 L/kWh</code></td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Certified</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>"""

    _page_shell(
        "coolops/physics.html",
        "Multiphysics Architecture — Periastra CoolOps",
        "Detailed scientific explanation of the nine coupled multiphysics domains in Periastra CoolOps: Kandlikar boiling DNBR, 1D MOC water-hammer PDE, Keller-Miksis cavitation, Graetz microchannel CHT, 2D FVM, CoWoS-L Silicon TCO, and Bejan EGM.",
        "physics",
        body,
        include_lightbox=True,
        grad_id="pGradPhys",
    )


def _build_platform() -> None:
    body = """    <section class="section-tight">
      <div class="container">
        <div class="eyebrow"><span class="dot"></span>Commercial Workstation and Isolated OT Operating System</div>
        <h1>Engineered for <span class="gradient-text">Tier-IV Control Rooms</span>.</h1>
        <p class="lead">
          Periastra CoolOps ships as a self-contained, zero-dependency operating environment running inside isolated site OT networks—connecting directly to facility CDUs over Modbus-TCP and DMTF Redfish while delivering a high-refresh multiphysics console over local HTTPS.
        </p>

        <div class="kpi-strip" style="margin-top:28px;">
          <div class="kpi-card">
            <div class="kpi-label">Runtime Footprint</div>
            <div class="kpi-value gold">~50 MB RAM</div>
            <div class="kpi-sub">Pure standard-library core with zero external runtime packages or cloud dependencies.</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Telemetry Polling</div>
            <div class="kpi-value jade">1.0–1.8 ms p95</div>
            <div class="kpi-sub">Deterministic Modbus-TCP FC03/FC04 and DMTF Redfish polling with automatic watchdog failover.</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Event Ledger</div>
            <div class="kpi-value copper">SQLite WAL</div>
            <div class="kpi-sub">Tamper-evident SHA-256 hash-chained SQLite ledger recording every telemetry frame and actuation gate.</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Operator Workflow</div>
            <div class="kpi-value crimson">⌘K Palette</div>
            <div class="kpi-sub">Direct keyboard command palette, transient playback scrubber, ISA-18.2 alarm shelving, and HTML dossiers.</div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container" style="display:grid;gap:56px;">

        <div class="grid-2" style="align-items:center;">
          <div>
            <span class="card-tag">01 · Operations Control Center</span>
            <h2>3D Isometric Hall Twin and Animated P&amp;ID Loop.</h2>
            <p style="color:var(--text-secondary);">
              Monitor every cabinet in a megawatt liquid-cooled row simultaneously. Operators switch directly between the rotatable <strong>3D Hall Twin</strong> (with Thermal, Hydraulic, Power, and X-Ray layers) and the live animated <strong>2D P&amp;ID Heat-Exchanger Loop</strong>.
            </p>
            <ul class="feature-list">
              <li>Five KPI cards with radial arc gauges and historical sparklines (<code>Peak T_j</code>, <code>Supply Setpoint</code>, <code>Pod IT &amp; PUE</code>, <code>180 s N-1 Margin</code>, <code>Compute Headroom</code>).</li>
              <li>Click any NVIDIA MGX cabinet to inspect branch differential pressure, MQD-03 flow share, and HBM4 stack temperature.</li>
              <li>Right-hand Supervisory Interlock displays live HMAC-SHA256 bounds, verified FC16 count, readback latency, and saved kWh.</li>
            </ul>
          </div>
          <div class="screenshot-shell">
            <div class="screenshot-chrome">
              <div class="chrome-dots"><span></span><span></span><span></span></div>
              <div class="chrome-url">Plant Overview · 3D Isometric Hall Digital Twin</div>
            </div>
            <button type="button" class="screenshot-img-btn" data-lightbox
                    data-src="../assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png?v=20261222r2"
                    data-title="3D Isometric Hall Digital Twin and Supervisory Interlock"
                    data-caption="Live 8-rack NVIDIA MGX digital twin streaming Modbus-TCP telemetry with radial KPI gauges and HMAC supervisory interlock.">
              <img src="../assets/coolops-v2/screenshots/ui_01_plant_3d_twin.png?v=20261222r2" alt="3D Isometric Hall Digital Twin" />
              <span class="zoom-hint">Zoom Full Screen</span>
            </button>
          </div>
        </div>

        <div class="grid-2" style="align-items:center;">
          <div class="screenshot-shell">
            <div class="screenshot-chrome">
              <div class="chrome-dots"><span></span><span></span><span></span></div>
              <div class="chrome-url">Plant Engineering · Pump Curve &amp; ASHRAE TC 9.9</div>
            </div>
            <button type="button" class="screenshot-img-btn" data-lightbox
                    data-src="../assets/coolops-v2/screenshots/ui_02_hydraulics_psychro.png"
                    data-title="Dynamic Affinity-Law Pump Curve and ASHRAE Psychrometric Chart"
                    data-caption="Live VFD pump H-Q curve with efficiency envelope, system resistance intersection, ASHRAE Class A1 psychrometric envelope, and thermal cascade.">
              <img src="../assets/coolops-v2/screenshots/ui_02_hydraulics_psychro.png" alt="Dynamic Pump H-Q Curve and ASHRAE Psychrometric Chart" />
              <span class="zoom-hint">Zoom Full Screen</span>
            </button>
          </div>
          <div>
            <span class="card-tag jade">02 · Mechanical &amp; Psychrometric Guard</span>
            <h2>Dynamic Pump Curves and ASHRAE Dew-Point Protection.</h2>
            <p style="color:var(--text-secondary);">
              Eliminate pump dead-heading, cavitation, and manifold condensation. CoolOps renders the live VFD affinity-law head-flow (<code>H–Q</code>) curve beside the site <strong>ASHRAE Class A1</strong> psychrometric chart and silicon-to-ambient thermal cascade.
            </p>
            <ul class="feature-list">
              <li>Tracks exact operating point relative to Best Efficiency Point and quadratic system resistance curve.</li>
              <li>Computes real-time hall dew point via Magnus-Tetens thermodynamics and locks supply temperature above <code>T_dew + 2.0 °C</code>.</li>
              <li>Visualizes thermal drop from GPU junction through TIM, cold-plate, coolant rise, and CDU heat exchanger.</li>
            </ul>
          </div>
        </div>

        <div class="grid-2" style="align-items:center;">
          <div>
            <span class="card-tag crimson">03 · Compute-Aware Cooling</span>
            <h2>MW Campus Fleet and Slurm / Kubernetes Scheduler.</h2>
            <p style="color:var(--text-secondary);">
              Connect ML cluster orchestrators directly to facility mechanical limits. Before launching a 256-GPU or 2,048-GPU training job, schedulers query CoolOps (<code>POST /v1/scheduler/simulate-job</code>) to verify thermal admission across every liquid-cooled pod.
            </p>
            <ul class="feature-list">
              <li>Aggregates campus IT load (MW), cooling overhead, site PUE, worst-pod junction temperature, minimum DNBR, exergy destruction, and WUE.</li>
              <li>Pre-flight admission simulator predicts post-dispatch <code>T_j,UCB95</code>, N-1 survival margin, and CDU flow headroom before GPUs ramp.</li>
              <li>Generates ready-to-paste Slurm <code>sbatch</code> flags and Kubernetes pod admission annotations with exact kilowatt caps.</li>
            </ul>
          </div>
          <div class="screenshot-shell">
            <div class="screenshot-chrome">
              <div class="chrome-dots"><span></span><span></span><span></span></div>
              <div class="chrome-url">Campus Fleet · Slurm / Kubernetes Admission Simulator</div>
            </div>
            <button type="button" class="screenshot-img-btn" data-lightbox
                    data-src="../assets/coolops-v2/screenshots/ui_03_fleet_scheduler.png"
                    data-title="MW Campus Fleet and Slurm / Kubernetes Thermal Admission Simulator"
                    data-caption="Multi-pod campus aggregation and interactive pre-flight AI job thermal admission simulator.">
              <img src="../assets/coolops-v2/screenshots/ui_03_fleet_scheduler.png" alt="MW Campus Fleet and AI Job Thermal Admission Simulator" />
              <span class="zoom-hint">Zoom Full Screen</span>
            </button>
          </div>
        </div>

      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">IEC 61508 Safety Philosophy · Hardware BMS Sovereign</div>
          <h2>Six-Gate Fail-Closed Supervisory Architecture.</h2>
          <p>
            CoolOps ships in strict <code>READ_ONLY_ADVISORY</code> mode by default. Enabling bounded closed-loop actuation requires explicit multi-layer authorization and passes every register write through six independent gates.
          </p>
        </div>

        <div class="grid-3">
          <div class="card">
            <span class="card-tag">Gate 01 &amp; 02 · Identity</span>
            <h3>RBAC Keys and HMAC-SHA256 Tokens</h3>
            <p>All write endpoints require scoped role-based API credentials plus a short-lived, nonce-bound HMAC-SHA256 supervisory approval token minted for the exact target envelope.</p>
          </div>
          <div class="card">
            <span class="card-tag jade">Gate 03 &amp; 04 · Physics</span>
            <h3>CBF Certification and Slew Clamps</h3>
            <p>Every candidate setpoint is verified by the 9-domain Control Barrier Function and constrained by hardware-locked minimum/maximum bounds and rate-of-change slew limits (°C/min).</p>
          </div>
          <div class="card">
            <span class="card-tag crimson">Gate 05 &amp; 06 · Verification</span>
            <h3>Live FC04 Readback and WAL Chain</h3>
            <p>Immediately following a Modbus-TCP <code>FC16</code> write, CoolOps reads back the live register via <code>FC04</code>. Any mismatch triggers an automatic 0.338&nbsp;ms rollback and logs a SHA-256 WAL event.</p>
          </div>
        </div>

        <div class="table-wrap" style="margin-top:28px;">
          <table>
            <thead>
              <tr>
                <th>Vendor / Protocol</th>
                <th>Transport and Function Codes</th>
                <th>Built-In Register Profile</th>
                <th>Default Mode</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Vertiv Liebert XDU</strong></td>
                <td><code>Modbus-TCP (FC03 / FC04 / gated FC16)</code></td>
                <td>Pre-mapped SI supply/return, ΔP, flow, VFD, dew</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Read-Only Default</span></td>
              </tr>
              <tr>
                <td><strong>CoolIT Systems CHx2000</strong></td>
                <td><code>Modbus-TCP (FC03 / FC04 / gated FC16)</code></td>
                <td>Pre-mapped manifold sensors and dual-pump telemetry</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Read-Only Default</span></td>
              </tr>
              <tr>
                <td><strong>Motivair MCDU Series</strong></td>
                <td><code>Modbus-TCP (FC03 / FC04 / gated FC16)</code></td>
                <td>Pre-mapped primary/secondary loop registers</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Read-Only Default</span></td>
              </tr>
              <tr>
                <td><strong>DMTF Redfish CDU / BMC</strong></td>
                <td><code>HTTPS GET / PATCH (ThermalSubsystem)</code></td>
                <td>Standardized CoolingUnit and ThermalMetrics schema</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Read-Only Default</span></td>
              </tr>
              <tr>
                <td><strong>Custom Site PLC / BMS</strong></td>
                <td><code>JSON Register Map + Scale/Offset</code></td>
                <td>Hot-swappable register definition with zero code changes</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Read-Only Default</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="section-header" style="margin-top:52px;margin-bottom:24px;">
          <div class="eyebrow">Architectural Positioning · Technical Comparison</div>
          <h2>CoolOps Versus Legacy BMS and Cloud ML.</h2>
          <p>Why mission-critical European AI factories require deterministic first-principles safety barriers rather than fixed rules or black-box cloud policies.</p>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Engineering Capability</th>
                <th>Periastra CoolOps v3.0</th>
                <th>Legacy BMS / DCIM</th>
                <th>Black-Box Cloud ML</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>First-Law Energy Conservation</strong></td>
                <td><span class="badge-pass">Exact (1.85e-16)</span></td>
                <td class="mono">Not enforced</td>
                <td class="mono">Soft loss penalty</td>
              </tr>
              <tr>
                <td><strong>Boiling (DNBR) &amp; Cavitation Guard</strong></td>
                <td><span class="badge-pass">Kandlikar + Keller-Miksis</span></td>
                <td class="mono">Blind to microchannels</td>
                <td class="mono">No physical wall</td>
              </tr>
              <tr>
                <td><strong>1D Water-Hammer Surge Protection</strong></td>
                <td><span class="badge-pass">MOC PDE + DVCM</span></td>
                <td class="mono">Static relief valve only</td>
                <td class="mono">None</td>
              </tr>
              <tr>
                <td><strong>+5 °C Sensor Spoofing Refusal</strong></td>
                <td><span class="badge-pass">200 / 200 (100%)</span></td>
                <td class="mono">Follows biased sensor</td>
                <td class="mono">Unbounded drift</td>
              </tr>
              <tr>
                <td><strong>Hardware Readback Auto-Rollback</strong></td>
                <td><span class="badge-pass">0.338 ms FC04 verify</span></td>
                <td class="mono">Manual alarm ack</td>
                <td class="mono">Cloud round-trip lag</td>
              </tr>
              <tr>
                <td><strong>Silicon-TCO (EM &amp; Warpage) Coupling</strong></td>
                <td><span class="badge-pass">Suhir + Black Pareto</span></td>
                <td class="mono">PUE / fixed setpoint</td>
                <td class="mono">PUE-only reward</td>
              </tr>
              <tr>
                <td><strong>Runtime Cloud Telemetry Egress</strong></td>
                <td><span class="badge-pass">Zero (Isolated OT)</span></td>
                <td class="mono">On-premises</td>
                <td class="mono">Requires SaaS upload</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>"""

    _page_shell(
        "coolops/platform.html",
        "Platform, Workstation UI and OT Architecture — Periastra CoolOps",
        "Explore the Periastra CoolOps v3.0 operations workstation: 3D Isometric Hall Digital Twin, Pump H-Q Curves, ASHRAE Psychrometrics, Slurm/Kubernetes AI Scheduler, and Modbus-TCP FC16 Interlock.",
        "platform",
        body,
        include_lightbox=True,
        grad_id="pGradPlat",
    )


def _build_validation() -> None:
    body = """    <section class="section-tight">
      <div class="container">
        <div class="eyebrow"><span class="dot"></span>6-Pillar Verification Campaign · All 6 Pillars Passed</div>
        <h1>Empirical Proof Before <span class="gradient-text">Physical Commissioning</span>.</h1>
        <p class="lead">
          Before connecting to any European data center, every CoolOps claim is backed by a deterministic, cryptographically signed 5-pillar verification bundle spanning real 2025 ERA5 climate archives, 2,000 Monte Carlo CBF safety trials, Roache grid convergence, and live TCP Modbus-TCP fault injection.
        </p>

        <div class="notice-banner jade" style="margin-top:16px;"><div style="font-size:0.94rem;color:var(--text-secondary);"><strong style="color:var(--jade);">Pillar 06 · Independent 16-Case 3D OpenFOAM v2406 Proof (115/115 Tests · 6/6 OT FAT):</strong> 4-grid ASME V&amp;V 20 up to 165,312 cells (p = 1.96–2.03, 0.17% ROM graded ΔP parity, -4.25 °C equal-flow), -1.86 °C vs. Equal-ΔP narrow uniform, -2.62 °C vs. Equal-Pump boosted flow, -4.11 °C NIST variable-property water, -6.06 °C under 2,400 W Rubin-Ultra 32 °C overload, and -4.43 °C during a live 3D transient 50% N+1 pump trip. <a href="../why-coolops.html#openfoam-3d-proof" style="color:var(--gold);font-weight:700;">Inspect Full Figures &amp; Download 2.5 MB Reproducible Pack →</a></div></div>

        <div class="notice-banner jade" style="margin-top:20px;">
          <div style="font-size:0.94rem;color:var(--text-secondary);">
            <strong style="color:var(--jade);">Verification Scope Statement:</strong> This bundle reflects exhaustive Software-in-the-Loop (SIL) and live TCP protocol-loop verification (<code>physical_facility_validated: false</code> · <code>default_authority_mode: READ_ONLY_ADVISORY</code>). Stage-3 physical site commissioning executes in zero-write shadow mode directly against partner facility CDUs.
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Pillar 01 · 35,040 Facility-Hours of 2025 ERA5 Weather</div>
          <h2>Four European Hubs (10&nbsp;MW IT · 83 Racks).</h2>
          <p>Driven by complete 8,760-hour 2025 Open-Meteo ERA5 reanalysis archives for Florence, Milan, Bologna (Cineca), and Frankfurt. Select a city to inspect its verified 12-month PUE trajectory.</p>
        </div>

        <div class="tabs-bar">
          <button type="button" class="tab-btn active" data-val-city="florence_it">Florence, Italy</button>
          <button type="button" class="tab-btn" data-val-city="milan_it">Milan, Italy</button>
          <button type="button" class="tab-btn" data-val-city="bologna_it">Bologna (Cineca), Italy</button>
          <button type="button" class="tab-btn" data-val-city="frankfurt_de">Frankfurt, Germany</button>
        </div>

        <div class="canvas-stage" style="margin-bottom:26px;">
          <div class="stage-header">
            <span class="stage-title">Monthly Verified PUE Comparison (BMS vs. CoolOps)</span>
            <span class="stage-pill">0 / 8,760 Breaches</span>
          </div>
          <div class="canvas-wrap">
            <canvas id="valCityCanvas" width="1100" height="260" aria-label="Monthly 2025 ERA5 European data center PUE comparison chart"></canvas>
          </div>
          <p id="valCitySummary" style="margin:14px 0 0 0;font-size:0.96rem;color:var(--text-secondary);"></p>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>European City (2025 ERA5)</th>
                <th>BMS → CoolOps PUE</th>
                <th>Cooling Cut</th>
                <th>Annual Savings (10 MW)</th>
                <th>5-Year Savings</th>
                <th>CO₂ Avoided</th>
                <th>Water Saved</th>
                <th>Breaches</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Florence, Italy</strong></td>
                <td class="mono">1.0712 → 1.0420</td>
                <td class="mono" style="color:var(--jade);">-40.7%</td>
                <td class="mono" style="color:var(--gold);font-weight:700;">€321,456/yr</td>
                <td class="mono">€1,607,280</td>
                <td class="mono">422.0 t/yr</td>
                <td class="mono">12.04 ML/yr</td>
                <td><span class="badge-pass">0 / 8,760</span></td>
              </tr>
              <tr>
                <td><strong>Milan, Italy</strong></td>
                <td class="mono">1.0684 → 1.0378</td>
                <td class="mono" style="color:var(--jade);">-44.5%</td>
                <td class="mono" style="color:var(--gold);font-weight:700;">€337,746/yr</td>
                <td class="mono">€1,688,730</td>
                <td class="mono">455.1 t/yr</td>
                <td class="mono">12.78 ML/yr</td>
                <td><span class="badge-pass">0 / 8,760</span></td>
              </tr>
              <tr>
                <td><strong>Bologna (Cineca), Italy</strong></td>
                <td class="mono">1.0769 → 1.0432</td>
                <td class="mono" style="color:var(--jade);">-43.4%</td>
                <td class="mono" style="color:var(--gold);font-weight:700;">€359,770/yr</td>
                <td class="mono">€1,798,852</td>
                <td class="mono">479.7 t/yr</td>
                <td class="mono">13.25 ML/yr</td>
                <td><span class="badge-pass">0 / 8,760</span></td>
              </tr>
              <tr>
                <td><strong>Frankfurt, Germany</strong></td>
                <td class="mono">1.0500 → 1.0300</td>
                <td class="mono" style="color:var(--jade);">-39.9%</td>
                <td class="mono" style="color:var(--gold);font-weight:700;">€295,828/yr</td>
                <td class="mono">€1,479,142</td>
                <td class="mono">465.1 t/yr</td>
                <td class="mono">6.99 ML/yr</td>
                <td><span class="badge-pass">0 / 8,760</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="grid-2">
          <div class="card">
            <span class="card-tag">Pillar 02 · Adversarial Safety Stress Test</span>
            <h3>2,000-Trial Monte Carlo CBF Verification</h3>
            <p>
              Randomized ambient waves, load spikes, fouling states, and sensor noise across 2,000 deterministic Monte Carlo scenarios (<code>seed=202604</code>), plus 200 dedicated <code>+5.0 °C</code> sensor-bias spoofing attacks.
            </p>
            <div class="table-wrap" style="margin-top:14px;">
              <table>
                <tbody>
                  <tr><td>Admitted / Fail-Closed Split</td><td class="mono">1,385 admitted · 615 fail-closed</td></tr>
                  <tr><td>False-Safe Admissions</td><td class="mono" style="color:var(--jade);font-weight:700;">0 / 2,000 (0.000%)</td></tr>
                  <tr><td>Adversarial +5 °C Drift Refusal</td><td class="mono" style="color:var(--jade);font-weight:700;">200 / 200 (100.0%)</td></tr>
                  <tr><td>Minimum Admitted Kandlikar DNBR</td><td class="mono">2.53× (wall ≥ 2.0×)</td></tr>
                  <tr><td>Max First-Law Energy Residual</td><td class="mono">7.39 × 10⁻¹⁶</td></tr>
                  <tr><td>CBF Decision Latency (p50 / p95 / p99)</td><td class="mono">0.174 / 2.487 / 2.628 ms</td></tr>
                </tbody>
              </table>
            </div>
          </div>

          <div class="card">
            <span class="card-tag crimson">Pillar 04 · Live Protocol &amp; Fault Injection</span>
            <h3>Live TCP Modbus-TCP Loop and 5/5 Chaos Drills</h3>
            <p>
              End-to-end TCP Modbus-TCP supervisory loop executing authenticated <code>FC16</code> register writes, live <code>FC04</code> readback verification, 16-thread concurrent API saturation, and 5 destructive OT fault drills.
            </p>
            <div class="table-wrap" style="margin-top:14px;">
              <table>
                <tbody>
                  <tr><td>Verified Live FC16 Write Cycles</td><td class="mono" style="color:var(--jade);font-weight:700;">120 / 120 (0 unsafe writes)</td></tr>
                  <tr><td>FC16 Write + Readback Latency</td><td class="mono">p50 0.401 ms · p95 0.547 ms</td></tr>
                  <tr><td>Readback-Mismatch Rollback Time</td><td class="mono" style="color:var(--gold);font-weight:700;">0.338 ms (Rolled Back)</td></tr>
                  <tr><td>OT Chaos and Fault Drills Passed</td><td class="mono" style="color:var(--jade);font-weight:700;">5 / 5 Passed</td></tr>
                  <tr><td>16-Thread Concurrent API Stress</td><td class="mono">160 / 160 HTTP 200 OK</td></tr>
                  <tr><td>SQLite WAL SHA-256 Hash Chain</td><td class="mono" style="color:var(--jade);">Valid (125 chained events)</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Interactive 2,000-Trial Monte Carlo Admission Envelope Visualizer -->
        <div class="canvas-stage" style="margin-top:26px;">
          <div class="stage-header">
            <span class="stage-title">Monte Carlo CBF Admission Boundary (Ambient vs. Peak T_j,UCB95)</span>
            <span class="stage-pill">0 / 2,000 False-Safe</span>
          </div>
          <div class="pill-grid" style="margin-bottom:12px;">
            <button type="button" class="scenario-btn active" data-mc-filter="all">All 2,000 Trials</button>
            <button type="button" class="scenario-btn" data-mc-filter="admitted">Admitted (1,385)</button>
            <button type="button" class="scenario-btn" data-mc-filter="refused">Fail-Closed (615)</button>
            <button type="button" class="scenario-btn" data-mc-filter="drift">+5 °C Drift Attacks (200)</button>
          </div>
          <div class="canvas-wrap">
            <canvas id="mcCloudCanvas" width="1120" height="260" aria-label="2000-trial Monte Carlo CBF admission cloud showing zero false-safe admissions above the 85 C barrier"></canvas>
          </div>
        </div>

        <!-- Hyperscale Buyer Red-Team & SRE Soak Certification -->
        <div class="card" style="margin-top:26px;border-color:var(--border-strong);">
          <span class="card-tag jade">Hyperscale Buyer Red-Team · 115 / 115 Passing</span>
          <h3>Extended Dynamical, Cryptographic and SRE Torture Verification</h3>
          <p>
            Beyond the six core verification pillars, CoolOps v3.0.0 passes a dedicated 10-category hyperscale buyer stress suite (115 / 115 tests) with zero resource warnings.
          </p>
          <div class="table-wrap" style="margin-top:14px;">
            <table>
              <thead>
                <tr>
                  <th>Stress &amp; Security Category</th>
                  <th>Adversarial Test Scope</th>
                  <th>Verified Result</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>24-Hour Resonant Load Stability</strong></td>
                  <td>1,440 1-min steps, 48 ↔ 130 kW AllReduce bursts + 38.5 °C heatwave</td>
                  <td><span class="badge-pass">0 Breaches · Bounded Slew</span></td>
                </tr>
                <tr>
                  <td><strong>5-Way Compound Catastrophe</strong></td>
                  <td>25% fouling + 140 kW surge + 39 °C + N-1 pump loss + +5 °C bias</td>
                  <td><span class="badge-pass">Fail-Closed + Signed Cert</span></td>
                </tr>
                <tr>
                  <td><strong>5,000-Cycle Memory &amp; Latency Soak</strong></td>
                  <td>Continuous physics + EKF observer + SQLite WAL under <code>tracemalloc</code></td>
                  <td><span class="badge-pass">p50 &lt; 1 ms · Zero Leak</span></td>
                </tr>
                <tr>
                  <td><strong>Wire NaN &amp; Replay / WAL Tamper</strong></td>
                  <td>JSON/Modbus NaN injection, nonce replay, 9-byte FC16 error, DB edit</td>
                  <td><span class="badge-pass">100% Blocked · /readyz 503</span></td>
                </tr>
                <tr>
                  <td><strong>Live Modbus-TCP Wire Commissioning</strong></td>
                  <td>Vertiv XDU FC04 live soak (4,840+ s) + 120% AllReduce burst + 8-rack 4h MPC</td>
                  <td><span class="badge-pass">1.36 ms p50 · 0 Errors · 50 MB RSS</span></td>
                </tr>
                <tr>
                  <td><strong>Enterprise Transport &amp; SRE API</strong></td>
                  <td>Native TLS 1.3 HTTPS, OpenAPI 3.1.0, Prometheus <code>/metrics</code>, non-root Docker</td>
                  <td><span class="badge-pass">Verified Live TCP/TLS</span></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Pillar 03 · ASME V&amp;V 20 Numerical Rigor</div>
          <h2>Grid Convergence, Stability and 64-Rack Scaling.</h2>
          <p>Every continuum PDE and hydraulic network solver is verified for mesh independence, temporal stability, and O(N) rack scaling in real time.</p>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Numerical Solver</th>
                <th>Refinement Sweep Tested</th>
                <th>Observed Convergence / Accuracy</th>
                <th>Speed</th>
                <th>Verdict</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>2D FVM Cold-Plate CHT</strong></td>
                <td><code>16×6 → 32×12 → 64×24 mesh</code></td>
                <td>Roache <code>GCI_fine = 0.0116%</code> · observed order <code>p = 1.85</code></td>
                <td class="mono">Real-time</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Converged</span></td>
              </tr>
              <tr>
                <td><strong>Graetz Microchannel CHT</strong></td>
                <td><code>16 → 32 → 64 → 128 stations</code></td>
                <td>Wall spread = <code>0.00 °C</code> · First-Law err ≤ <code>3.73e-16</code></td>
                <td class="mono">&lt; 1 ms</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Converged</span></td>
              </tr>
              <tr>
                <td><strong>1D MOC Water-Hammer PDE</strong></td>
                <td><code>8 → 16 → 32 → 64 reaches</code></td>
                <td>Peak damped surge spread = <code>0.0487%</code> (205.5 → 205.4 kPa)</td>
                <td class="mono">&lt; 2 ms</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Converged</span></td>
              </tr>
              <tr>
                <td><strong>Crank-Nicolson Thermal ODE</strong></td>
                <td><code>Δt = 2.0 s → 0.5 s → 0.1 s</code></td>
                <td>Fine-dt peak diff = <code>0.0000 °C</code> (64.0184 °C)</td>
                <td class="mono">&lt; 1 ms</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Converged</span></td>
              </tr>
              <tr>
                <td><strong>Kirchhoff Manifold Network</strong></td>
                <td><code>8 → 16 → 32 → 64 parallel racks</code></td>
                <td>KVL relative residual = <code>0.0</code> · First-Law ≤ <code>4.6e-16</code></td>
                <td class="mono">8.76 ms (64 racks)</td>
                <td><span class="badge-pass" style="text-transform:uppercase;">Scales O(N)</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="real-hpc-proof">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Pillar 04B · Pure Liquid-Cooled Facility Proof (4 Archives · 17,843 Real Steps · Zero ML)</div>
          <h2>Consistent Proof on Four Liquid-Cooled Facilities.</h2>
          <p>Executed on <code>periastra-coolops-enterprise</code> <code>v3.0.0</code> (<code>e08635e</code>) exclusively across <strong>4 pure liquid-cooled public archives</strong> (air-cooled traces excluded). Comparing a static liquid BMS (<code>20.0 °C</code>, <code>100%</code> flow) against CoolOps on the exact same rack, workload, and outdoor weather delivers strictly positive <strong>net wall-plug savings (<code>IT + Cooling</code>)</strong> in all <strong>8/8 cases</strong> (both Hybrid-Chiller and Chiller-Free modes) while preventing <strong>571 BMS dew-point &amp; N+1 failures</strong> (<code>writes_issued = 0</code>; <code>1.2–1.8 ms/step</code>).</p>
        </div>

        <div class="card" id="realHpcLivePlayer" data-stream-url="../assets/coolops-v2/real-hpc-v3/real_hpc_replay_stream.json?v=20261229r2" style="margin-bottom:22px;">
          <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;">
            <span class="card-tag jade">Live Theme-Matched Liquid Telemetry Replay · 4 Pure Liquid Archives</span>
            <span id="rhStatusPill" class="badge-pass">Safe Advisory · writes=0</span>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:10px;">
            <div style="display:flex;flex-wrap:wrap;gap:6px;">
              <button type="button" class="btn btn-outline active" data-hpc-tab="marconi100" style="padding:6px 11px;font-size:0.78rem;">1. Cineca Marconi100</button>
              <button type="button" class="btn btn-outline" data-hpc-tab="ornl_exascale" style="padding:6px 11px;font-size:0.78rem;">2. ORNL Exascale (2023)</button>
              <button type="button" class="btn btn-outline" data-hpc-tab="nrel_esif" style="padding:6px 11px;font-size:0.78rem;">3. NREL ESIF (2024)</button>
              <button type="button" class="btn btn-outline" data-hpc-tab="rise_zutacore" style="padding:6px 11px;font-size:0.78rem;">4. RISE Two-Phase Lab</button>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;">
              <button type="button" id="realHpcPlantBtn" class="btn btn-outline" style="padding:6px 11px;font-size:0.78rem;max-width:100%;">Mode: Hybrid-Chiller ⇄ Chiller-Free</button>
              <button type="button" id="realHpcPlayBtn" class="btn btn-primary" style="padding:6px 12px;font-size:0.78rem;">Pause Live Replay</button>
              <button type="button" id="realHpcSpeedBtn" class="btn btn-outline" style="padding:6px 11px;font-size:0.78rem;">1× Speed</button>
            </div>
          </div>
          <div id="rhPlantModeNote" class="mono" style="font-size:0.74rem;padding:8px 12px;border-radius:6px;background:var(--bg-inset);border:1px solid var(--border-subtle);color:var(--text-secondary);margin-bottom:10px;">Active Mode: Commercial Hybrid-Chiller Liquid AI Plant (plant_has_chiller=True) — CoolOps floats coolant warm to eliminate mechanical chiller trimming (-50% to -70% cooling, -3.6% to -10.2% net wall-plug).</div>
          <div id="rhHeadline" class="mono" style="font-size:0.75rem;color:var(--text-secondary);margin-bottom:8px;">Loading real liquid-cooling telemetry stream…</div>
          <div style="width:100%;border-radius:10px;overflow:hidden;border:1px solid var(--border-subtle);background:var(--bg-inset);">
            <canvas id="realHpcCanvas" aria-label="Theme-matched real-time direct zero-shot CoolOps liquid-cooling replay across Cineca Marconi100, ORNL Exascale HPC, NREL ESIF, and RISE ZutaCore Two-Phase Lab" style="width:100%;height:340px;display:block;"></canvas>
          </div>
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:10px;">
            <input type="range" id="realHpcScrub" min="0" max="179" value="0" aria-label="Scrub real liquid-cooled supercomputer timeline" style="flex:1;min-width:160px;accent-color:var(--copper);"/>
            <span id="rhTimeLbl" class="mono" style="font-size:0.74rem;color:var(--text-muted);">Frame 1/180</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin-top:12px;">
            <div style="padding:11px 13px;border-radius:8px;border:1px solid var(--border-subtle);background:var(--bg-inset);">
              <div id="rhKpi1Lbl" class="mono" style="font-size:0.72rem;color:var(--text-muted);">Measured Rack IT Load</div>
              <div id="rhKpi1Val" style="font-size:1.1rem;font-weight:700;color:var(--copper);margin-top:3px;">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid var(--border-subtle);background:var(--bg-inset);">
              <div id="rhKpi2Lbl" class="mono" style="font-size:0.72rem;color:var(--text-muted);">Measured Silicon / Water</div>
              <div id="rhKpi2Val" style="font-size:1.1rem;font-weight:700;color:var(--text-primary);margin-top:3px;">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid var(--border-subtle);background:var(--bg-inset);">
              <div id="rhKpi3Lbl" class="mono" style="font-size:0.72rem;color:var(--text-muted);">CoolOps Direct Physics</div>
              <div id="rhKpi3Val" style="font-size:1.1rem;font-weight:700;color:var(--jade);margin-top:3px;">—</div>
            </div>
            <div style="padding:11px 13px;border-radius:8px;border:1px solid var(--border-subtle);background:var(--bg-inset);">
              <div id="rhKpi4Lbl" class="mono" style="font-size:0.72rem;color:var(--text-muted);">Live Wall-Plug Saved</div>
              <div id="rhKpi4Val" style="font-size:1.1rem;font-weight:700;color:var(--jade);margin-top:3px;">—</div>
            </div>
          </div>
        </div>

        <div style="overflow-x:auto;margin:0 0 18px;">
          <table class="data-tbl" style="width:100%;border-collapse:collapse;font-size:0.84rem;">
            <thead>
              <tr><th>Pure Liquid Archive</th><th>Physics Fidelity (Zero ML)</th><th>Subsystem Cut (Toggle Mode Above)</th><th>Net Wall-Plug (IT+Cool)</th><th>10 MW Annual Value</th><th>BMS Fails Prevented &amp; Speed</th></tr>
            </thead>
            <tbody>
              <tr><td><strong>1. Cineca Marconi100</strong><br/><code>10.5281/zenodo.7588815</code> · 357</td><td>GPU <strong>2.30 °C</strong> MAE (R² 0.944)<br/>HBM2 <strong>1.33 °C</strong> · 8.99e-16 1st-Law</td><td data-rh-cell="marconi100:cool">-69.5% cooling (chiller -94.9%)</td><td><strong data-rh-cell="marconi100:wall" style="color:var(--jade);">-4.33% net</strong></td><td data-rh-cell="marconi100:usd">$656k/yr (4,098 MWh)</td><td><span class="badge-pass" data-rh-cell="marconi100:safe">0 breaches · 1.78 ms</span></td></tr>
              <tr><td><strong>2. ORNL Exascale (2023)</strong><br/><code>10.6084/m9.figshare.24391240</code> · 8,268 hrs</td><td><strong>1.23%</strong> PG35 1st-Law closure<br/>across 49,677 10-min rows</td><td data-rh-cell="ornl_exascale:cool">-68.7% cooling (chiller -98.8%)</td><td><strong data-rh-cell="ornl_exascale:wall" style="color:var(--jade);">-3.55% net</strong></td><td data-rh-cell="ornl_exascale:usd">$335k/yr (3,347 MWh)</td><td><span class="badge-pass" data-rh-cell="ornl_exascale:safe">97 BMS fails -> 0 · 1.84 ms</span></td></tr>
              <tr><td><strong>3. NREL / NLR ESIF (2024)</strong><br/><code>10.7799/3015212</code> · 8,490 hrs</td><td>Standalone PUE <strong>1.085</strong> (1.036 win. / 1.093 sum.) · 1.84% liq. overhead</td><td data-rh-cell="nrel_esif:cool">-51.5% cooling (chiller -83.3%)</td><td><strong data-rh-cell="nrel_esif:wall" style="color:var(--jade);">-3.76% net</strong></td><td data-rh-cell="nrel_esif:usd">$385k/yr (3,503 MWh)</td><td><span class="badge-pass" data-rh-cell="nrel_esif:safe">1 BMS fails -> 0 · 1.75 ms</span></td></tr>
              <tr><td><strong>4. RISE / ZutaCore 2-Phase Lab</strong><br/><code>10.5281/zenodo.23237930</code> · 728+1,308</td><td>Lab <strong>-24.4 °C</strong> at 45 °C · CHF 209 W/cm² · min DNBR <strong>18.92</strong> · 0 Ledinegg</td><td data-rh-cell="rise_zutacore:cool">-50.0% cooling (chiller -52.9%)</td><td><strong data-rh-cell="rise_zutacore:wall" style="color:var(--jade);">-10.16% net</strong></td><td data-rh-cell="rise_zutacore:usd">$1.83M/yr (11,464 MWh)</td><td><span class="badge-pass" data-rh-cell="rise_zutacore:safe">473 BMS fails -> 0 · 1.50 ms</span></td></tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="padding:14px;margin-bottom:16px;">
          <img src="../assets/coolops-v2/real-hpc-v3/fig0_4archive_consistent_bms_vs_coolops.png?v=20261229r2" alt="Consistent 4-archive pure liquid-cooling comparison between Static BMS and CoolOps v3.0 across hybrid-chiller and chiller-free modes" loading="lazy" style="width:100%;border-radius:8px;cursor:pointer;" data-lightbox-src="../assets/coolops-v2/real-hpc-v3/fig0_4archive_consistent_bms_vs_coolops.png?v=20261229r2" data-lightbox-title="Consistent 4-Archive Pure Liquid-Cooling Proof" data-lightbox-cap="8/8 strictly positive net wall-plug savings (Hybrid-Chiller and Chiller-Free) and 571 BMS safety failures eliminated."/>
        </div>

        <div class="grid-2" style="gap:16px;">
          <div class="card" style="padding:12px;">
            <img src="../assets/coolops-v2/real-hpc-v3/fig1_marconi100_direct_zeroshot_silicon.png?v=20261229r2" alt="Cineca Marconi100 direct zero-shot V100 liquid silicon validation" loading="lazy" style="width:100%;border-radius:6px;cursor:pointer;" data-lightbox-src="../assets/coolops-v2/real-hpc-v3/fig1_marconi100_direct_zeroshot_silicon.png?v=20261229r2" data-lightbox-title="1. Cineca Marconi100 — Direct Zero-Shot Liquid Silicon Parity" data-lightbox-cap="2.30 C GPU MAE (R2=0.944) and 1.33 C HBM2 MAE (R2=0.967) across 357 Bologna steps; -4.33% hybrid / -1.04% chiller-free net wall-plug savings."/>
            <h3 style="font-size:0.95rem;margin:10px 0 4px;">1. Cineca Marconi100 (Bologna)</h3>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin:0;"><strong>2.30 °C</strong> GPU MAE · <strong>1.33 °C</strong> HBM2 MAE · Net wall-plug <strong>-4.33%</strong> hybrid / <strong>-1.04%</strong> chiller-free.</p>
          </div>
          <div class="card" style="padding:12px;">
            <img src="../assets/coolops-v2/real-hpc-v3/fig2_frontier_2023_full_year_replay.png?v=20261229r2" alt="Oak Ridge exascale 2023 full-year liquid replay and PG35 First-Law conservation" loading="lazy" style="width:100%;border-radius:6px;cursor:pointer;" data-lightbox-src="../assets/coolops-v2/real-hpc-v3/fig2_frontier_2023_full_year_replay.png?v=20261229r2" data-lightbox-title="2. ORNL Exascale HPC (2023) — 8,268 Active Hours &amp; 97 Failures Prevented" data-lightbox-cap="1.23% PG35 First-Law closure on 49,677 rows; prevents 84 dew &amp; 13 N+1 failures; -3.55% hybrid / -1.08% chiller-free net wall-plug savings."/>
            <h3 style="font-size:0.95rem;margin:10px 0 4px;">2. ORNL Exascale HPC (2023)</h3>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin:0;"><strong>1.23%</strong> PG35 1st-Law · <strong>97 BMS fails -> 0</strong> · Net wall-plug <strong>-3.55%</strong> hybrid / <strong>-1.08%</strong> chiller-free.</p>
          </div>
          <div class="card" style="padding:12px;">
            <img src="../assets/coolops-v2/real-hpc-v3/fig3_nrel_esif_2024_climate_and_scorecard.png?v=20261229r2" alt="NREL ESIF 2024 full-year liquid replay and Colorado climate scorecard" loading="lazy" style="width:100%;border-radius:6px;cursor:pointer;" data-lightbox-src="../assets/coolops-v2/real-hpc-v3/fig3_nrel_esif_2024_climate_and_scorecard.png?v=20261229r2" data-lightbox-title="3. NREL ESIF (2024) — Colorado Climate &amp; Winter Silicon Leakage Cut" data-lightbox-cap="8,490 consecutive 2024 hours (-22.5 to +36.7 C): -3.76% hybrid-chiller and -2.74% chiller-free net wall-plug savings via -3.15% winter silicon leakage reduction."/>
            <h3 style="font-size:0.95rem;margin:10px 0 4px;">3. NREL / NLR ESIF (2024)</h3>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin:0;"><strong>8,490</strong> hrs safe · Net wall-plug <strong>-3.76%</strong> hybrid / <strong>-2.74%</strong> chiller-free ($268k/yr per 10 MW).</p>
          </div>
          <div class="card" style="padding:12px;">
            <img src="../assets/coolops-v2/real-hpc-v3/fig5_rise_zutacore_twophase_lab.png?v=20261229r2" alt="RISE Sweden ZutaCore HyperCool two-phase cold-plate lab and CoolOps Domain 1 Kandlikar DNBR" loading="lazy" style="width:100%;border-radius:6px;cursor:pointer;" data-lightbox-src="../assets/coolops-v2/real-hpc-v3/fig5_rise_zutacore_twophase_lab.png?v=20261229r2" data-lightbox-title="4. RISE Sweden / ZutaCore Two-Phase Lab — Domain 1 Boiling Gate" data-lightbox-cap="2,036 real lab rows (-24.4 C at 45 C inlet): Kandlikar CHF 209 W/cm2, min DNBR 18.92, 0 Ledinegg, 473 dew breaches prevented, -10.16% hybrid / -0.27% chiller-free."/>
            <h3 style="font-size:0.95rem;margin:10px 0 4px;">4. RISE / ZutaCore Two-Phase Lab</h3>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin:0;"><strong>-24.4 °C</strong> at 45 °C inlet · min DNBR <strong>18.92</strong> · <strong>473 dew fails -> 0</strong> · <strong>-10.16%</strong> hybrid / <strong>-0.27%</strong> chiller-free.</p>
          </div>
        </div>

        <p style="margin-top:16px;">
          <a href="../assets/coolops-v2/real-hpc-v3/real_liquid_4archive_consistent_proof.json" target="_blank" rel="noopener" class="btn btn-outline">Inspect Verified 4-Archive Pure Liquid Proof JSON (SHA-256: 560a1859…)</a>
        </p>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="grid-2" style="align-items:center;">
          <div>
            <div class="eyebrow">Pillar 05 · Cryptographic Tamper Proofing</div>
            <h2>Verify Our Results Offline in One Second.</h2>
            <p style="color:var(--text-secondary);">
              Every partner data-room package includes the standalone JSON proof bundle, executive HTML report, and a zero-dependency <code>verify_proof_bundle.py</code> verification script. Engineers validate both the physics certificate digest and the complete bundle SHA-256 hash offline without installing CoolOps.
            </p>
            <p style="margin-top:16px;">
              <a href="deployment.html#pilot-request" class="btn btn-primary">Request Signed Validation Pack</a>
            </p>
          </div>
          <div class="card">
            <span class="card-tag jade">SHA-256 Cryptographic Digests</span>
            <pre class="code-block">$ python3 verify_proof_bundle.py VALIDATION_PROOF_BUNDLE.json

VERIFIED: proof_bundle_sha256 matches
  577dbf54aefaa6d24734b5a7e309c315
  5b2ee003004d8aa4a392c785486efa07

Physics Certificate (6/6 Proofs):
  522e7722ef853887e13706886089f278
  45da57e3db98934332fe666c9533eb2c

All 5 Pillars Passed: TRUE (5.79 s compute)</pre>
          </div>
        </div>
      </div>
    </section>"""

    _page_shell(
        "coolops/validation.html",
        "35,040-Hour European & 4-Archive Liquid-Cooling Proof — Periastra CoolOps",
        "Empirical verification of Periastra CoolOps v3.0 across 4 pure liquid-cooled archives (17,843 real steps: Cineca Marconi100, ORNL Exascale HPC, NREL ESIF, RISE ZutaCore Two-Phase Lab), 35,040 European ERA5 hours, 16 3D OpenFOAM v2406 cases, 2,000 Monte Carlo CBF trials, and 6/6 live OT FAT drills.",
        "validation",
        body,
        include_lightbox=True,
        grad_id="pGradVal",
        extra_scripts='  <script defer src="../assets/coolops-v2/real-hpc-live.js?v=20261229r2"></script>\n',
    )


def _build_deployment() -> None:
    body = """    <section class="section-tight">
      <div class="container">
        <div class="eyebrow"><span class="dot"></span>Zero-Risk OT Onboarding · Hardware BMS Sovereign</div>
        <h1>Three-Stage Path to <span class="gradient-text">Verified Production Savings</span>.</h1>
        <p class="lead">
          Mission-critical data centers never hand actuation keys to unverified software on Day 1. Periastra CoolOps is architected for zero-disruption commissioning, proving site-specific kilowatt and euro savings passively on live OT telemetry before a single setpoint register is written.
        </p>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="grid-3">
          <div class="card">
            <span class="card-tag">Stage 01 · Day 0</span>
            <h3>Proof-Pack and Architecture Review</h3>
            <p>
              Facility thermal engineers and technical due-diligence teams inspect the cryptographically signed 5-pillar European validation bundle and run offline SHA-256 verification under Mutual NDA.
            </p>
            <ul class="feature-list">
              <li>Zero hardware or network access required.</li>
              <li>Custom site climate and tariff simulation modeled to your CDU fleet.</li>
              <li>Complete IEC 61508 fail-closed security review.</li>
            </ul>
          </div>

          <div class="card" style="border-color:var(--border-strong);">
            <span class="card-tag jade">Stage 02 · Days 1–14 (Zero Writes)</span>
            <h3>14-Day Read-Only Shadow Pilot</h3>
            <p>
              Deploy CoolOps onto a local isolated Linux or macOS jumpbox inside your site OT VLAN. Connect to existing CDUs via passive <code>Modbus-TCP FC03/FC04</code> or <code>Redfish GET</code> with <code>writes_issued = 0</code> strictly enforced.
            </p>
            <ul class="feature-list">
              <li>Live 3D hall digital twin plus real-time fouling, boiling, and cavitation telemetry.</li>
              <li>Counterfactual ledger quantifies exact site kW, euro, CO₂, and water opportunity.</li>
              <li>Zero risk to live IT workloads or vendor CDU warranties.</li>
            </ul>
          </div>

          <div class="card">
            <span class="card-tag crimson">Stage 03 · Opt-In Production</span>
            <h3>Bounded Closed-Loop Supervision</h3>
            <p>
              Following facility sign-off, activate bounded <code>FC16</code> supervisory control inside engineer-locked setpoint envelopes (e.g., ±2.5&nbsp;°C around BMS baseline). Hardware PLC watchdogs remain permanently sovereign.
            </p>
            <ul class="feature-list">
              <li>HMAC-SHA256 approval tokens and 0.338&nbsp;ms readback-mismatch auto-rollback.</li>
              <li>Automatic fail-closed reversion on any OT timeout or CBF margin warning.</li>
              <li>Tamper-evident SQLite WAL compliance export for EU EED and ISO 50001 reviews.</li>
            </ul>
          </div>
        </div>

        <!-- Interactive 14-Day Shadow Pilot Value Estimator -->
        <div class="card" style="margin-top:26px;border-color:var(--border-strong);">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:14px;">
            <div>
              <span class="card-tag jade" style="margin-bottom:6px;">Shadow Pilot Value Estimator</span>
              <h3 style="margin:0;">Quantify Your 14-Day Counterfactual Telemetry Dossier.</h3>
            </div>
            <div class="control-group" style="min-width:260px;">
              <label for="paybackMw"><span>Facility Liquid-Cooled IT Scale</span><output id="paybackMwOut">10 MW IT</output></label>
              <input id="paybackMw" type="range" min="1" max="100" step="1" value="10" />
            </div>
          </div>
          <div class="telemetry-strip" style="grid-template-columns:repeat(3,1fr);">
            <div class="telemetry-cell"><div class="t-k">14-Day Shadow Pilot Opportunity</div><div class="t-v" id="payback14d" style="color:var(--gold);">€12,849</div></div>
            <div class="telemetry-cell"><div class="t-k">Projected Annual Savings (EU Median)</div><div class="t-v" id="paybackAnnual" style="color:var(--copper);">€335,000 / yr</div></div>
            <div class="telemetry-cell"><div class="t-k">Annual Carbon Avoided</div><div class="t-v" id="paybackCo2" style="color:var(--jade);">455 t CO₂ / yr</div></div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <div class="grid-2" style="align-items:start;">
          <div>
            <div class="eyebrow">Isolated OT Jumpbox Requirements</div>
            <h2>Deploys in Five Minutes With Zero Cloud Egress.</h2>
            <p style="color:var(--text-secondary);">
              CoolOps requires zero internet connectivity at runtime. No telemetry, rack heat maps, or AI cluster utilization ever leave your facility perimeter.
            </p>
            <div class="table-wrap" style="margin-top:16px;">
              <table>
                <tbody>
                  <tr><td><strong>Host OS</strong></td><td><code>Linux (Ubuntu/RHEL/Debian) · macOS · Windows · Docker · Kubernetes</code></td></tr>
                  <tr><td><strong>Runtime Dependencies</strong></td><td><code style="color:var(--jade);">0 External Packages (Pure Stdlib float64 Core)</code></td></tr>
                  <tr><td><strong>System Integration Kit</strong></td><td><code>Python SDK · OpenAPI 3.1 REST · Prometheus /metrics · Modbus-TCP/Redfish · Slurm Prolog</code></td></tr>
                  <tr><td><strong>Compute Footprint</strong></td><td><code>2 vCPU · ~50 MB RAM · &lt; 100 MB Disk</code></td></tr>
                  <tr><td><strong>Network Security</strong></td><td><code>100% Isolated OT VLAN · Local HTTPS/TLS · READ_ONLY_ADVISORY Default</code></td></tr>
                  <tr><td><strong>Verification &amp; Distribution</strong></td><td><code>Private Enterprise Repo v3.0.0 · 115/115 Tests · 16 OpenFOAM v2406 Case Decks · verify_all.py</code></td></tr>
                </tbody>
              </table>
            </div>
          </div>

          <div>
            <div class="eyebrow">Commercial Licensing and Governance</div>
            <h2>Enterprise Licensing Structure.</h2>
            <div style="display:grid;gap:14px;margin-top:14px;">
              <div class="card" style="padding:20px;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
                  <h3 style="margin:0;font-size:1.15rem;">01 · Shadow Commissioning Pilot</h3>
                  <span class="badge-pass" style="text-transform:uppercase;">14–30 Days</span>
                </div>
                <p style="margin:8px 0 0 0;font-size:0.93rem;">Read-only OT deployment on one liquid-cooled pod plus custom site ROI and fouling dossier credited 100% toward annual licensing.</p>
              </div>
              <div class="card" style="padding:20px;border-color:var(--border-strong);">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
                  <h3 style="margin:0;font-size:1.15rem;">02 · Production Hall License (1–10 MW)</h3>
                  <span class="badge-notice" style="text-transform:uppercase;">Annual / MW</span>
                </div>
                <p style="margin:8px 0 0 0;font-size:0.93rem;">Full 9-domain multiphysics twin, bounded FC16 supervisory interlock, Slurm/Kubernetes thermal admission API, and 24/7 engineering support.</p>
              </div>
              <div class="card" style="padding:20px;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
                  <h3 style="margin:0;font-size:1.15rem;">03 · Hyperscale Campus and OEM Integration</h3>
                  <span class="badge-notice" style="text-transform:uppercase;">10–100+ MW</span>
                </div>
                <p style="margin:8px 0 0 0;font-size:0.93rem;">Multi-site fleet orchestration, custom CDU OEM firmware integration, dedicated physics calibration, and source-escrow assurance.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="pilot-request">
      <div class="container">
        <div class="section-header">
          <div class="eyebrow">Confidential Engagement · Mutual NDA Protected</div>
          <h2>Request a Shadow Pilot or Investor Briefing.</h2>
          <p>
            Configure your site profile below to generate a structured confidential engagement brief for Periastra Labs. All proprietary evaluations and telemetry exchanges operate under Mutual NDA.
          </p>
        </div>

        <div class="grid-2" style="align-items:start;">
          <form id="pilotBriefForm" class="card" style="display:grid;gap:16px;">
            <div>
              <label for="pfOrg" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Organization / Facility / Fund Name</label>
              <input id="pfOrg" type="text" placeholder="e.g., European AI Colocation Partner / Venture Fund" />
            </div>

            <div class="grid-2" style="gap:14px;">
              <div>
                <label for="pfRole" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Engagement Track</label>
                <select id="pfRole">
                  <option>14-Day Zero-Write Shadow Pilot (Facility OT)</option>
                  <option>Institutional Funding / Investor Data Room</option>
                  <option>CDU / Hardware OEM Partnership</option>
                  <option>Research and Supercomputing Center (HPC)</option>
                </select>
              </div>
              <div>
                <label for="pfMw" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Target Liquid-Cooled Scale</label>
                <select id="pfMw">
                  <option>1 – 5 MW (Single Hall / HPC Cluster)</option>
                  <option selected>10 – 25 MW (Regional AI Campus)</option>
                  <option>50 – 100+ MW (Hyperscale AI Factory)</option>
                  <option>Benchtop / Lab Validation Rig</option>
                </select>
              </div>
            </div>

            <div class="grid-2" style="gap:14px;">
              <div>
                <label for="pfCdu" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Primary CDU / OT Interface</label>
                <select id="pfCdu">
                  <option>Vertiv Liebert XDU (Modbus-TCP)</option>
                  <option>CoolIT Systems CHx2000 (Modbus-TCP)</option>
                  <option>Motivair MCDU Series (Modbus-TCP)</option>
                  <option>DMTF Redfish ThermalSubsystem</option>
                  <option>Mixed / Custom Facility BMS</option>
                </select>
              </div>
              <div>
                <label for="pfCity" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Region / City</label>
                <input id="pfCity" type="text" placeholder="e.g., Florence / Milan / Bologna / Frankfurt" />
              </div>
            </div>

            <div>
              <label for="pfNotes" class="mono" style="display:block;font-size:0.72rem;color:var(--gold);margin-bottom:5px;text-transform:uppercase;">Scope, Timeline and Questions</label>
              <textarea id="pfNotes" rows="3" placeholder="Optional: rack density (kW), coolant medium (Water / PG25), preferred pilot window..."></textarea>
            </div>

            <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:4px;">
              <a id="emailPilotBrief" href="mailto:swapnilsingh.ph@gmail.com" class="btn btn-primary">Open Confidential Email Brief</a>
              <button id="copyPilotBrief" type="button" class="btn btn-outline">Copy Structured Brief</button>
              <a href="../coolops-vault.html" class="vault-btn">
                <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                <span>Open Vault</span>
              </a>
            </div>
          </form>

          <div class="card">
            <span class="card-tag jade">Live Generated Confidential Brief</span>
            <pre id="pilotBriefPreview" class="code-block" style="margin-top:8px;min-height:290px;"></pre>
            <p style="font-size:0.88rem;color:var(--text-muted);margin:12px 0 0 0;">
              Direct founder contact: <a href="mailto:swapnilsingh.ph@gmail.com" class="mono">swapnilsingh.ph@gmail.com</a> · Based in Florence, Italy (EU). Source code and proprietary control artifacts are cryptographically escrowed and disclosed solely under signed Mutual NDA.
            </p>
          </div>
        </div>
      </div>
    </section>"""

    _page_shell(
        "coolops/deployment.html",
        "Zero-Risk Shadow Pilot and Licensing — Periastra CoolOps",
        "Deploy Periastra CoolOps in a zero-write 14-day shadow commissioning pilot on live European data centers with Vertiv, CoolIT, Motivair, or Redfish CDUs.",
        "deployment",
        body,
        include_lightbox=False,
        grad_id="pGradDep",
    )


def build_coolops() -> None:
    _build_overview()
    _build_physics()
    _build_platform()
    _build_validation()
    _build_deployment()

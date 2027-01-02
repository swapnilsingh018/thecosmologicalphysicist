"""Commercial product pages for the Periastra Labs Gen-3 Certified Multi-Physics OS Suite:
  - traceproof.html    (Periastra TraceProof v2.1 — Local-First PCB EMI, PDN, S-Param & Gen-3 OS)
  - phyx-verifier.html (Periastra PhyX-Verifier v2.0 — 9-World Anti-Reward-Hacking RLVR OS)
  - gridproof.html     (Periastra GridProof v7.0 — Grid-to-Silicon EMT & Substation Certification OS)
"""

from __future__ import annotations

import json
from .common import BUILT, ROOT, SITE, e

LIGHTBOX_PLACEHOLDER = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/%3E"


def _logo_svg(logo_file: str, product_name: str) -> str:
    return (
        f'<img src="assets/periastra-suite/{logo_file}" alt="{e(product_name)} logo" '
        f'style="width:40px;height:40px;border-radius:10px;display:block;flex-shrink:0"/>'
    )


def _jsonld(rel_path: str, name: str, version: str, desc: str, og_img: str, offers: list[dict] | None = None) -> str:
    page_url = f"{SITE}{rel_path}"
    sw = {
        "@type": "SoftwareApplication",
        "@id": f"{page_url}#software",
        "name": name,
        "description": desc,
        "url": page_url,
        "applicationCategory": "ScientificApplication",
        "operatingSystem": "macOS, Linux",
        "softwareVersion": version,
        "programmingLanguage": ["C++20", "Metal", "Python"],
        "publisher": {"@id": f"{SITE}lab.html#org"},
        "image": f"{SITE}{og_img}",
        "screenshot": f"{SITE}{og_img}",
    }
    if offers:
        sw["offers"] = offers
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE}lab.html#org",
                "name": "Periastra Labs",
                "url": f"{SITE}lab.html",
                "logo": f"{SITE}assets/periastra-suite/periastra-emblem-3d.jpg",
            },
            sw,
            {
                "@type": "WebPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": name,
                "description": desc,
                "about": {"@id": f"{page_url}#software"},
            },
        ],
    }
    return f'<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>'


def _suite_shell(
    rel_path: str,
    title: str,
    description: str,
    product_name: str,
    version: str,
    active_key: str,
    og_img: str,
    logo_file: str,
    body_html: str,
    extra_scripts: str = "",
    offers: list[dict] | None = None,
    why_href: str = "why-periastra.html",
    why_label: str = "Why Periastra",
) -> None:
    canonical = f"{SITE}{rel_path}"
    nav_items = [
        ("traceproof", "TraceProof", "traceproof.html"),
        ("coolops", "CoolOps", "coolops.html"),
        ("phyx", "PhyX", "phyx-verifier.html"),
        ("gridproof", "GridProof", "gridproof.html"),
        ("why", why_label, why_href),
        ("lab", "Lab Hub", "lab.html"),
    ]
    nav_li = "\n".join(
        f'          <li><a href="{href}"{" class=\"active\"" if k == active_key else ""}>{e(lbl)}</a></li>'
        for k, lbl, href in nav_items
    )

    doc = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Periastra Labs">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}{og_img}">
  <meta property="og:image:width" content="2880">
  <meta property="og:image:height" content="1800">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{SITE}{og_img}">
  <link rel="stylesheet" href="assets/coolops-v2/styles.css?v=20261226r1">
  <style>
    .site-return-bar{{background:var(--bg-inset);border-bottom:1px solid var(--border-subtle);font-family:var(--font-mono);font-size:0.71rem;color:var(--text-muted)}}
    .site-return-inner{{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:7px 28px;max-width:var(--max-width);margin:0 auto;flex-wrap:wrap}}
    .site-return-links{{display:flex;align-items:center;gap:16px;flex-wrap:wrap}}
    .site-return-links a{{color:var(--text-secondary)}}
    .site-return-links a:hover{{color:var(--copper)}}
    .site-header .nav-links a{{font-size:0.86rem;white-space:nowrap}}
    .site-header .nav-actions{{gap:10px;flex-shrink:0}}
    .site-header .nav-actions .btn{{padding:8px 14px;font-size:0.84rem;white-space:nowrap}}
    .brand-wordmark{{display:flex;flex-direction:column;line-height:1.15;min-width:0}}
    .brand-name{{font-size:1.0rem;font-weight:700;color:var(--text-primary);white-space:nowrap}}
    .brand-tag{{font-family:var(--font-mono);font-size:0.66rem;color:var(--copper);margin-top:2px;white-space:nowrap}}
    .theme-toggle{{background:var(--bg-inset);color:var(--text-secondary);border:1px solid var(--border-subtle);border-radius:6px;padding:7px 12px;font-family:var(--font-mono);font-size:0.74rem;cursor:pointer;white-space:nowrap}}
    .theme-toggle:hover{{border-color:var(--border-strong);color:var(--gold)}}
    .btn.btn-secondary{{display:inline-flex;align-items:center;justify-content:center;padding:12px 20px;border-radius:8px;background:var(--bg-card);border:1px solid var(--border-strong);color:var(--gold);font-family:var(--font-serif);font-size:0.96rem;font-weight:700;text-decoration:none;transition:all .16s ease}}
    .btn.btn-secondary:hover{{background:var(--bg-card-hover);border-color:var(--copper);color:var(--text-primary)}}
    .hero-cta-row{{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:22px}}
    .tp-hero-grid{{display:grid;grid-template-columns:1.02fr 1.18fr;gap:28px;align-items:center}}
    @media (max-width:980px){{.tp-hero-grid{{grid-template-columns:1fr}}}}
    .tp-stage{{background:var(--bg-card);border:1px solid var(--border-strong);border-radius:14px;padding:14px;box-shadow:var(--shadow-card)}}
    .tp-stage-bar{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}}
    .tp-seg{{display:inline-flex;border:1px solid var(--border-subtle);border-radius:6px;overflow:hidden}}
    .tp-seg button{{background:transparent;color:var(--text-secondary);border:0;padding:6px 12px;font-family:var(--font-mono);font-size:0.74rem;cursor:pointer}}
    .tp-seg button.active{{background:rgba(255,122,69,0.22);color:var(--gold);font-weight:700}}
    .tp-canvas-box{{height:345px;border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle);background:#070504}}
    .tp-canvas-box canvas{{width:100%;height:100%;display:block;cursor:grab}}
    .tp-canvas-box canvas:active{{cursor:grabbing}}
    .tp-hud-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:10px}}
    .tp-hud-cell{{background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:7px;padding:8px 10px}}
    .tp-hud-cell small{{display:block;font-family:var(--font-mono);font-size:0.65rem;color:var(--text-muted);text-transform:uppercase}}
    .tp-hud-cell strong{{font-family:var(--font-mono);font-size:0.86rem;color:var(--text-primary)}}
    .shot-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}}
    @media (max-width:900px){{.shot-grid{{grid-template-columns:1fr}}}}
    .shot-card{{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:12px;overflow:hidden;cursor:pointer;transition:transform .16s ease,border-color .16s ease}}
    .shot-card:hover{{transform:translateY(-2px);border-color:var(--border-strong)}}
    .shot-card img{{width:100%;height:auto;display:block}}
    .shot-meta{{padding:13px 16px}}
    .shot-meta h3{{margin:0 0 5px 0;font-size:1.06rem;color:var(--text-primary)}}
    .shot-meta p{{margin:0;font-size:0.9rem;color:var(--text-secondary);line-height:1.5}}
    .tier-grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}
    @media (max-width:1020px){{.tier-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
    @media (max-width:600px){{.tier-grid{{grid-template-columns:1fr}}}}
    .tier-card{{background:var(--bg-card);border:1px solid var(--border-subtle);border-radius:12px;padding:20px;display:flex;flex-direction:column;justify-content:space-between}}
    .tier-card.featured{{border-color:var(--border-strong);box-shadow:var(--shadow-glow)}}
    .tier-price{{font-family:var(--font-mono);font-size:1.65rem;font-weight:700;color:var(--gold);margin:10px 0 6px 0}}
    .tier-list{{list-style:none;padding:0;margin:12px 0 18px 0;font-size:0.9rem;color:var(--text-secondary);line-height:1.65}}
    .tier-list li::before{{content:"• ";color:var(--copper)}}
    .data-tbl{{width:100%;border-collapse:collapse;font-family:var(--font-mono);font-size:0.8rem}}
    .data-tbl th,.data-tbl td{{padding:10px 12px;border-bottom:1px solid var(--border-subtle);text-align:left;vertical-align:top}}
    .data-tbl th{{color:var(--text-muted);font-size:0.72rem;text-transform:uppercase;letter-spacing:0.06em;background:var(--bg-inset)}}
    .pill-pass{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:0.72rem;font-weight:700;background:rgba(52,211,153,0.14);color:var(--jade);border:1px solid rgba(52,211,153,0.4)}}
    .pill-warn{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:0.72rem;font-weight:700;background:rgba(230,73,115,0.16);color:var(--crimson);border:1px solid rgba(230,73,115,0.4)}}
  </style>
  {_jsonld(rel_path, product_name, version, description, og_img, offers=offers)}
</head>
<body>
  <div class="site-return-bar">
    <div class="site-return-inner">
      <span>Periastra Labs</span>
      <div class="site-return-links">
        <a href="index.html">Swapnil Kumar Singh</a>
        <a href="lab.html">Periastra Labs</a>
        <a href="diligence.html">Verification Dossier</a>
        <a href="contact.html">Contact</a>
      </div>
    </div>
  </div>

  <header class="site-header">
    <div class="container">
      <div class="nav-inner">
        <a href="lab.html" class="brand-lockup">
          {_logo_svg(logo_file, product_name)}
          <div class="brand-wordmark">
            <span class="brand-name">{e(product_name)}</span>
            <span class="brand-tag">Periastra Labs · {e(version)}</span>
          </div>
        </a>
        <nav aria-label="Periastra OS Suite navigation">
          <ul class="nav-links" id="suiteNavLinks">
{nav_li}
          </ul>
        </nav>
        <div class="nav-actions">
          <button id="themeToggleBtn" class="theme-toggle" type="button">Light Mode</button>
          <a class="btn btn-primary" href="contact.html#inquire">Request Access</a>
          <button id="suiteMobileMenuBtn" class="mobile-menu-btn" type="button" aria-label="Toggle menu">Menu</button>
        </div>
      </div>
    </div>
  </header>

  <main>
{body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-bottom">
        <span>Periastra Labs · Swapnil Kumar Singh · Florence, Italy</span>
        <span><a href="lab.html">All Systems</a> · <a href="diligence.html">Technical Dossier</a> · <a href="contact.html#inquire">Commercial Licensing</a></span>
      </div>
    </div>
  </footer>

  <div id="lightboxModal" class="lightbox" role="dialog" aria-modal="true" aria-labelledby="lightboxTitle">
    <div class="lightbox-inner">
      <div class="lightbox-bar">
        <span id="lightboxTitle" class="lightbox-title">Workstation View</span>
        <button id="lightboxClose" class="lightbox-close" type="button">Close [Esc]</button>
      </div>
      <div class="lightbox-body">
        <img id="lightboxImg" src="{LIGHTBOX_PLACEHOLDER}" alt="Periastra Workstation Capture" />
      </div>
      <div id="lightboxCaption" class="lightbox-caption"></div>
    </div>
  </div>

  <script>
    (function () {{
      var root = document.documentElement;
      try {{
        var savedTheme = localStorage.getItem("theme");
        if (savedTheme === "light" || savedTheme === "dark") {{
          root.setAttribute("data-theme", savedTheme);
        }}
      }} catch (_) {{}}
      var btn = document.getElementById("themeToggleBtn");
      function syncThemeBtn() {{
        if (!btn) return;
        btn.textContent = root.getAttribute("data-theme") === "light" ? "Dark Mode" : "Light Mode";
      }}
      syncThemeBtn();
      if (btn) {{
        btn.addEventListener("click", function () {{
          var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
          root.setAttribute("data-theme", next);
          try {{ localStorage.setItem("theme", next); }} catch (_) {{}}
          syncThemeBtn();
        }});
      }}
      var mobBtn = document.getElementById("suiteMobileMenuBtn");
      var mobNav = document.getElementById("suiteNavLinks");
      if (mobBtn && mobNav) {{
        mobBtn.addEventListener("click", function () {{ mobNav.classList.toggle("open"); }});
      }}
      var modal = document.getElementById("lightboxModal");
      var imgEl = document.getElementById("lightboxImg");
      var titleEl = document.getElementById("lightboxTitle");
      var capEl = document.getElementById("lightboxCaption");
      var closeBtn = document.getElementById("lightboxClose");
      function closeLb() {{ if (modal) modal.classList.remove("open"); }}
      document.querySelectorAll("[data-lightbox-src]").forEach(function (card) {{
        card.addEventListener("click", function () {{
          if (!modal || !imgEl) return;
          var rawSrc = card.getAttribute("data-lightbox-src") || "";
          if (window.location.protocol !== "file:" && rawSrc && rawSrc.charAt(0) !== "/" && !/^https?:\\/\\//i.test(rawSrc)) {{
            rawSrc = "/" + rawSrc.replace(/^\\.\\//, "");
          }}
          imgEl.src = rawSrc;
          if (titleEl) titleEl.textContent = card.getAttribute("data-lightbox-title") || "Workstation Capture";
          if (capEl) capEl.textContent = card.getAttribute("data-lightbox-cap") || "";
          modal.classList.add("open");
        }});
      }});
      if (closeBtn) closeBtn.addEventListener("click", closeLb);
      if (modal) modal.addEventListener("click", function (ev) {{ if (ev.target === modal) closeLb(); }});
      window.addEventListener("keydown", function (ev) {{ if (ev.key === "Escape") closeLb(); }});
    }})();
  </script>
{extra_scripts}
</body>
</html>
"""
    (ROOT / rel_path).write_text(doc, encoding="utf-8", newline="\n")
    BUILT.append((rel_path, False))


def build_traceproof() -> None:
    body = """
    <section class="hero-section">
      <div class="container">
        <div class="tp-hero-grid">
          <div>
            <span class="eyebrow">Gen-3 Certified Physical AI · Local-First PCB OS</span>
            <h1 class="hero-title">Stop Failing EMC Pre-Compliance on Spin One.</h1>
            <p class="hero-subtitle">
              Periastra TraceProof v3.0 ingests real KiCad 8/9/10 and Altium IPC-2581 board files 100 percent locally on your workstation.
              Seven native C++20 and Apple Metal GPU physics engines solve return-path EMI, AC PDN impedance (cross-checked against Berkeley ngspice-47),
              2D Laplace impedance, wideband causal S-parameters and IEEE Touchstone .s2p, coupled DC thermal rise, Prager-Synge certification,
              nanoscale quantum/Korhonen transport, and real-board Yee Maxwell FDTD reverse-mode adjoint via placement in milliseconds.
            </p>
            <div class="hero-cta-row">
              <a class="btn btn-primary" href="#pricing">Licensing &amp; KiCad Plugin</a>
              <a class="btn btn-secondary" href="why-traceproof.html">Why TraceProof? (EMI Proof &amp; ROI)</a>
              <a class="btn btn-secondary" href="#benchmarks">Verified Real-Board Data</a>
            </div>
          </div>

          <div class="tp-stage">
            <div class="tp-stage-bar">
              <div class="tp-seg" role="group" aria-label="Toggle before and after stitching-via auto-fix">
                <button type="button" id="tpBtnBefore" class="active">Before Fix (6 mm Split)</button>
                <button type="button" id="tpBtnAfter">After Stitching-Via Auto-Fix</button>
              </div>
              <label style="font-family:var(--font-mono);font-size:0.72rem;color:var(--text-muted)">
                Explode <input id="tpHeroExplode" type="range" min="0" max="100" value="56" style="vertical-align:middle;width:84px;accent-color:var(--copper)"/>
              </label>
            </div>
            <div class="tp-canvas-box">
              <canvas id="tpHero3d" role="img" aria-label="Interactive 3D exploded 4-layer PCB digital twin with volumetric near-field H-probe radiation mesh and stitching-via auto-fix toggle"></canvas>
            </div>
            <div class="tp-hud-grid">
              <div class="tp-hud-cell"><small>Hubing EMI Margin</small><strong id="tpHudEmi">-41.9 dB (Fail)</strong></div>
              <div class="tp-hud-cell"><small>AC PDN Peak</small><strong id="tpHudPdn">394.8 mOhm</strong></div>
              <div class="tp-hud-cell"><small>GND Return Splits</small><strong id="tpHudSplit">4 splits (45.2 nH)</strong></div>
            </div>
            <p id="tpHudState" style="margin:8px 0 0 0;font-family:var(--font-mono);font-size:0.72rem;color:var(--text-muted)">
              6 mm GND split beneath switching traces excites slot radiation
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="live-kicad-xray">
      <div class="container">
        <span class="eyebrow">Zero-Upload In-Browser KiCad X-Ray · 100% Local RAM</span>
        <h2 class="section-title">Drop Your Own .kicad_pcb File Right Here.</h2>
        <p class="section-lead">
          No account, no installer, and zero cloud upload — your board stays strictly inside browser memory.
          Drag any KiCad 6/7/8/9/10 layout below (or load a built-in board) to inspect copper segments, GND stitching-via density,
          and long high-speed return-path nets in milliseconds.
        </p>

        <div class="tp-hero-grid" style="align-items:stretch;margin-top:18px">
          <div class="tp-stage" style="display:flex;flex-direction:column;justify-content:space-between;gap:14px">
            <div id="kxDropZone" style="border:2px dashed var(--border-strong);border-radius:10px;padding:18px;text-align:center;background:var(--bg-inset);transition:border-color .15s ease">
              <strong style="display:block;font-family:var(--font-mono);font-size:0.86rem;color:var(--gold)">Drag &amp; Drop Any .kicad_pcb File Here</strong>
              <span style="display:block;font-size:0.82rem;color:var(--text-secondary);margin:6px 0 12px">Runs offline in local JS memory · 0 bytes leave your workstation</span>
              <label class="btn btn-secondary" style="cursor:pointer;padding:8px 16px;font-size:0.84rem">
                Choose .kicad_pcb File
                <input id="kxFileInput" type="file" accept=".kicad_pcb" style="display:none"/>
              </label>
            </div>

            <div>
              <small style="display:block;font-family:var(--font-mono);font-size:0.68rem;text-transform:uppercase;color:var(--text-muted);margin-bottom:6px">Or Load Real-Style Sample Layouts</small>
              <div class="tp-seg" style="flex-wrap:wrap">
                <button type="button" class="active" data-kx-sample="orin">8L AI Carrier (Split Fault)</button>
                <button type="button" data-kx-sample="poe">4L PoE (Missing GND Zone)</button>
                <button type="button" data-kx-sample="clean">4L Stitched Reference</button>
              </div>
            </div>

            <div class="tp-hud-grid" style="grid-template-columns:repeat(2,minmax(0,1fr))">
              <div class="tp-hud-cell"><small>Copper Segments</small><strong id="kxSegs">—</strong></div>
              <div class="tp-hud-cell"><small>Vias (GND Share)</small><strong id="kxVias">—</strong></div>
              <div class="tp-hud-cell"><small>GND Zones</small><strong id="kxZones">—</strong></div>
              <div class="tp-hud-cell"><small>EMC Risk Score</small><strong id="kxRisk">—</strong></div>
            </div>

            <div style="background:var(--bg-inset);border-left:3px solid var(--copper);padding:10px 12px;border-radius:0 8px 8px 0;font-family:var(--font-mono);font-size:0.76rem;color:var(--text-primary)">
              <strong id="kxVerdict">Loading sample layout...</strong>
            </div>

            <div style="display:flex;flex-wrap:wrap;gap:10px">
              <button type="button" id="kxExportBtn" class="btn btn-secondary" style="flex:1;justify-content:center">Export Branded X-Ray Report</button>
              <a class="btn btn-primary" href="contact.html?preset=traceproof-sprint#inquire" style="flex:1;justify-content:center">Full C++20 + ngspice-47 Review (€0 If Nothing Found) -></a>
            </div>
          </div>

          <div class="tp-stage" style="display:flex;flex-direction:column;justify-content:space-between;gap:10px">
            <div class="tp-stage-bar" style="margin-bottom:0">
              <strong id="kxBoardName" style="font-family:var(--font-mono);font-size:0.74rem;color:var(--text-secondary)">Initializing local parser...</strong>
              <span class="pill-pass">0 Bytes Uploaded</span>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="kxCanvas" aria-label="Zero-upload in-browser 2D KiCad copper, high-speed net, and GND stitching via X-Ray preview" style="width:100%;height:280px;display:block"></canvas>
            </div>
            <div style="max-height:165px;overflow-y:auto">
              <table class="data-tbl" style="font-size:0.78rem">
                <thead><tr><th>Flagged High-Speed Net</th><th>Total Length</th><th>Action</th></tr></thead>
                <tbody id="kxNetRows"><tr><td colspan="3">Scanning...</td></tr></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="benchmarks">
      <div class="container">
        <span class="eyebrow">Measured On Real Production Boards</span>
        <h2 class="section-title">Sub-Second Full-Board Verification on Apple Silicon M5</h2>
        <p class="section-lead">
          Every number below was measured directly on real parsed .kicad_pcb and IPC-2581 Rev B files with zero cloud uploads,
          zero compiler warnings, and external Berkeley ngspice-47 independent verification.
        </p>
        <div class="card" style="overflow-x:auto">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>Real PCB File</th>
                <th>Geometry</th>
                <th>Full Solve</th>
                <th>EMI Margin</th>
                <th>AC PDN / ngspice-47</th>
                <th>Gen-3 Prager-Synge Speedup</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>antmicro/jetson-orin-baseboard.kicad_pcb</strong> (34 MB 8L AI Carrier)</td>
                <td>8L · 12,461 tracks · 1,345 vias · 800 nets</td>
                <td>677 ms</td>
                <td>Kirchhoff 1.45e-8</td>
                <td>Z_diff 96.4 Ohm · ngspice-47</td>
                <td><span class="pill-pass">Verified 677 ms · Client PDF</span></td>
              </tr>
              <tr>
                <td><strong>Olimex ESP32-PoE Rev M2</strong> (2.7 MB 4L PoE)</td>
                <td>4L · 2,528 tracks · 233 vias · 731 zones</td>
                <td>2,231 ms</td>
                <td>RMII / PoE flagged</td>
                <td>+3.3VLAN 45.8 MHz peak</td>
                <td><span class="pill-pass">Verified 2.23 s · Client PDF</span></td>
              </tr>
              <tr>
                <td><strong>hackrf_one.kicad_pcb</strong> (4.4 MB RF SDR)</td>
                <td>4L · 3,817 tracks · 498 vias · 36 MLCCs</td>
                <td>926 ms</td>
                <td>-63.3 dB (509 splits)</td>
                <td>110.5 mOhm / 49.3 mOhm</td>
                <td><span class="pill-pass">9.5x faster · &le;1.28% · div 2.1e-16</span></td>
              </tr>
              <tr>
                <td><strong>kicad_demo_video.kicad_pcb</strong> (5.5 MB KiCad 9)</td>
                <td>4L · 7,932 tracks · 808 vias · 29 MLCCs</td>
                <td>845 ms</td>
                <td>-65.4 dB (200 splits)</td>
                <td>132.7 mOhm / 45.1 mOhm</td>
                <td><span class="pill-pass">5.9x faster · &le;0.29% · div 1.5e-16</span></td>
              </tr>
              <tr>
                <td><strong>periastra_usb_buck_4layer.kicad_pcb</strong> (Before &rarr; Fix)</td>
                <td>4L · 6 mm GND split + real MLCCs</td>
                <td>980 ms</td>
                <td>-41.9 dB &rarr; <strong>+8.1 dB</strong></td>
                <td>394.8 &rarr; <strong>97.1 mOhm</strong></td>
                <td><span class="pill-pass">5.1x faster · &le;1.69% · div 2.2e-16</span></td>
              </tr>
              <tr>
                <td><strong>altium_ev_bms_ipc2581.xml</strong> (Altium IPC-2581)</td>
                <td>4L · Solid reference plane</td>
                <td>1,038 ms</td>
                <td><strong>+24.3 dB</strong> (0 splits)</td>
                <td>256.4 mOhm / 182.7 mOhm</td>
                <td><span class="pill-pass">43.3x faster · &le;0.92% · div 2.2e-16</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section" id="gen3-arch">
      <div class="container">
        <span class="eyebrow">Beyond Gen-2 Uncertified Neural Surrogates</span>
        <h2 class="section-title">Gen-3 Certified Hybrid Physical AI: Predict, Certify, Repair</h2>
        <p class="section-lead">
          Black-box neural operators run rapidly inside their training distribution, yet silently hallucinate on unseen vias,
          plane splits, or localized hotspots. TraceProof treats neural predictors strictly as untrusted warm-starts, certifies
          exact constant-free (C = 1.000) Prager-Synge equilibrated-flux bounds with zero ground truth, and repairs only flagged cells via localized Schwarz domains.
        </p>
        <div class="card" style="overflow-x:auto">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>Architecture Generation</th>
                <th>Solve Runtime</th>
                <th>Error Guarantee</th>
                <th>Conservation Closure</th>
                <th>OOD Hallucination Behavior</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Gen-1 Classical Solvers</strong> (Cold FVM / FEM)</td>
                <td>54.8 ms (3,000 iters)</td>
                <td>Exact reference truth</td>
                <td>Machine precision</td>
                <td>Safe, too slow for interactive layout sweeps</td>
              </tr>
              <tr>
                <td><strong>Gen-2 Black-Box AI Surrogates</strong> (LGM / FNO)</td>
                <td>~0.4 ms</td>
                <td>None (empirical holdout only)</td>
                <td>Violated on unseen splits</td>
                <td><span class="pill-warn">Silent OOD error: 95.6 C vs 132.7 C</span></td>
              </tr>
              <tr>
                <td><strong>Gen-3 Periastra Hybrid</strong> (Prager-Synge + Schwarz)</td>
                <td><strong>1.27 ms (43.3x faster)</strong></td>
                <td><strong>&le;0.92% (C = 1.000, I_eff = 1.60)</strong></td>
                <td><strong>div = 2.2e-16</strong></td>
                <td><span class="pill-pass">100% OOD caught &amp; locally repaired</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section" id="captures">
      <div class="container">
        <span class="eyebrow">Live Workstation Captures</span>
        <h2 class="section-title">Seven Coupled Physics Workbenches in One Local OS</h2>
        <p class="section-lead">
          Click any capture to inspect the live interface rendered directly on Apple Silicon M5.
        </p>
        <div class="shot-grid">
          <article class="shot-card" data-lightbox-src="assets/periastra-suite/traceproof_03_quantum_fdtd_v3.png?v=20261225r2" data-lightbox-title="TraceProof v3.0 Quantum-to-Board &amp; Yee Maxwell FDTD Adjoint" data-lightbox-cap="Workbench 7: Fuchs-Sondheimer + Reuter-Sondheimer anomalous skin (1-110 GHz), Korhonen 10-yr electromigration PDE, real-board Yee FDTD exact reverse-mode adjoint (1.33e-10 FD error, -15.07 dB EMI cut), complex-pole passive ngspice-47 .subckt (1.92% fit, 0.0% parity), and IEEE Touchstone .s2p.">
            <img src="assets/periastra-suite/traceproof_03_quantum_fdtd_v3.png?v=20261225r2" alt="Periastra TraceProof v3.0 Workbench 7 showing Yee Maxwell FDTD wavefront, reverse-mode adjoint map, anomalous skin, Korhonen stress, and cavity spectrum" loading="lazy"/>
            <div class="shot-meta">
              <h3>00 · Quantum Transport &amp; Yee FDTD Adjoint (v3.0)</h3>
              <p>Real-board Yee FDTD reverse-mode adjoint (1.33e-10 FD error), Korhonen EM PDE, Reuter-Sondheimer skin, 1.92% passive ngspice-47 .subckt, and IEEE Touchstone .s2p.</p>
            </div>
          </article>
          <article class="shot-card" data-lightbox-src="assets/periastra-suite/traceproof_01_3d_twin.png" data-lightbox-title="3D Exploded PCB Digital Twin &amp; Hubing EMI Envelope" data-lightbox-cap="Interactive 4-layer stackup with Metal GPU 3D Biot-Savart H-probe elevation surface, crimson GND split void detection, radial telemetry rings, and FCC Part 15 Class B radiated envelope.">
            <img src="assets/periastra-suite/traceproof_01_3d_twin.png" alt="Periastra TraceProof 3D Multi-Layer PCB Digital Twin showing GND split hotspot and Hubing EMI curve" loading="lazy"/>
            <div class="shot-meta">
              <h3>1. 3D Multi-Layer Digital Twin &amp; Pre-Compliance EMI</h3>
              <p>Exploded copper stackup, animated high-frequency return-path currents, Metal GPU H-probe field (0.00018 dB CPU parity), and FCC / EN 55032 / EN 55025 envelopes.</p>
            </div>
          </article>

          <article class="shot-card" data-lightbox-src="assets/periastra-suite/traceproof_02_autofix_pass.png" data-lightbox-title="Physics-Verified Stitching-Via Auto-Fix (+50.0 dB Recovery)" data-lightbox-cap="Automatic placement of GND stitching vias and 0402 low-ESL decoupling capacitors verified live: 4 splits reduced to 0, EMI margin shifted from -41.9 dB to +8.1 dB, PDN cut from 394.8 to 97.1 mOhm.">
            <img src="assets/periastra-suite/traceproof_02_autofix_pass.png" alt="Periastra TraceProof after automated stitching-via placement passing FCC Class B by +8.1 dB" loading="lazy"/>
            <div class="shot-meta">
              <h3>2. Automated Stitching-Via &amp; Decap Fix Verification</h3>
              <p>Generates exact KiCad S-expression stitching-via patches and re-solves all pillars live: -41.9 dB fail converts to +8.1 dB pass with 46 percent lower DC IR-drop.</p>
            </div>
          </article>

          <article class="shot-card" data-lightbox-src="assets/periastra-suite/traceproof_03_channel_eye.png" data-lightbox-title="Wideband Causal S-Parameters, TDR &amp; PRBS-7 Eye Diagram" data-lightbox-cap="Causal Djordjevic-Sarkar complex permittivity, Hammerstad-Jensen foil roughness, open-ended via stub ABCD cascade, strict passivity proof (max |S|^2 = 0.98823), TDR profile, and PRBS-7 NRZ/PAM4 eye diagram.">
            <img src="assets/periastra-suite/traceproof_03_channel_eye.png" alt="Periastra TraceProof causal S21 S11 Bode plot, PRBS-7 eye diagram and TDR impedance profile" loading="lazy"/>
            <div class="shot-meta">
              <h3>3. Causal Channel S-Parameters, TDR &amp; PRBS-7 Eye</h3>
              <p>Djordjevic-Sarkar dispersion and Hammerstad-Jensen copper roughness from 10 MHz to 20 GHz, strict passivity verification, TDR impedance profile, and NRZ/PAM4 eye opening.</p>
            </div>
          </article>

          <article class="shot-card" data-lightbox-src="assets/periastra-suite/traceproof_04_gen3_certifier.png" data-lightbox-title="Gen-3 Constant-Free Prager-Synge Error Certifier (43.3x Speedup)" data-lightbox-cap="Dual 3D elevation meshes showing the zero-ground-truth Gen-2 OOD hallucination indicator eta_K(x,y) beside the certified locally repaired copper thermal field T(x,y), with 100 percent theorem containment.">
            <img src="assets/periastra-suite/traceproof_04_gen3_certifier.png" alt="Periastra TraceProof Gen-3 Prager-Synge certifier 3D elevation meshes and speedup table" loading="lazy"/>
            <div class="shot-meta">
              <h3>4. Gen-3 Prager-Synge (C = 1.000) OOD Certifier</h3>
              <p>Catches silent black-box neural surrogate errors without ground truth, repairs flagged subdomains in 1.27 ms (43.3x vs Gen-1), and proves exact QoI brackets with div = 2.2e-16.</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <section class="section" id="pricing">
      <div class="container">
        <span class="eyebrow">Self-Serve Commercial Licensing</span>
        <h2 class="section-title">Local-First Pricing Without Enterprise Quote Walls</h2>
        <p class="section-lead">
          All computation executes locally on your hardware with zero board IP transmission. Includes the native KiCad 8/9/10 Plugin and Content Manager package.
        </p>
        <div class="tier-grid">
          <div class="tier-card">
            <div>
              <h3>Maker &amp; 2-Layer</h3>
              <div class="tier-price">$0</div>
              <p style="font-size:0.88rem;color:var(--text-secondary)">Full local workstation for 2-layer KiCad boards.</p>
              <ul class="tier-list">
                <li>KiCad 8/9/10 PCM Action Plugin</li>
                <li>2D Laplace trace impedance solver</li>
                <li>Return-path split detector</li>
                <li>100 percent offline execution</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="contact.html?preset=traceproof-pro#inquire">Request Beta Package</a>
          </div>

          <div class="tier-card featured">
            <div>
              <h3>TraceProof Pro</h3>
              <div class="tier-price">$49<span style="font-size:0.85rem;color:var(--text-muted)">/mo</span></div>
              <p style="font-size:0.88rem;color:var(--text-secondary)">For independent hardware engineers shipping 4 to 16 layer commercial boards.</p>
              <ul class="tier-list">
                <li>Unlimited KiCad &amp; Altium IPC-2581 layers</li>
                <li>Hubing FCC, EN 55032 &amp; EN 55025 EMI</li>
                <li>AC PDN + Berkeley ngspice-47 cross-check</li>
                <li>Causal S21/TDR/Eye &amp; Gen-3 Certifier</li>
              </ul>
            </div>
            <a class="btn btn-primary" href="contact.html?preset=traceproof-pro#inquire">Start Pro License</a>
          </div>

          <div class="tier-card">
            <div>
              <h3>Single-Board Pass</h3>
              <div class="tier-price">$79<span style="font-size:0.85rem;color:var(--text-muted)">/board</span></div>
              <p style="font-size:0.88rem;color:var(--text-secondary)">One-time pre-compliance sign-off before booking an EMC chamber.</p>
              <ul class="tier-list">
                <li>Full 6-pillar C++20/Metal sign-off</li>
                <li>Automated stitching-via S-expr patch</li>
                <li>Signed cryptographic .ZIP dossier</li>
                <li>No recurring subscription</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="contact.html?preset=traceproof-board#inquire">Book Board Review</a>
          </div>

          <div class="tier-card">
            <div>
              <h3>Team CI/CD</h3>
              <div class="tier-price">$199<span style="font-size:0.85rem;color:var(--text-muted)">/mo</span></div>
              <p style="font-size:0.88rem;color:var(--text-secondary)">Automated GitHub Actions and GitLab CI hardware gates for teams.</p>
              <ul class="tier-list">
                <li>Headless CLI with --fail-on-error gates</li>
                <li>5 seats + Altium IPC-2581 pipelines</li>
                <li>Custom EMC margin &amp; PDN templates</li>
                <li>Direct engineering onboarding</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="contact.html?preset=traceproof-team#inquire">Deploy Team CI</a>
          </div>
        </div>

        <div class="card" style="margin-top:22px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:18px;border-color:var(--border-strong)">
          <div style="max-width:68ch">
            <span class="eyebrow" style="margin-bottom:6px">Direct Engineering Sprint · 5 Business Days</span>
            <h3 style="margin:0 0 6px 0;font-size:1.28rem;color:var(--text-primary)">Pre-Compliance EMC, PDN &amp; Signal-Integrity Rescue Sprint (&euro;1,800 Fixed Fee)</h3>
            <p style="margin:0;font-size:0.92rem;color:var(--text-secondary);line-height:1.55">
              Shipping to an EMC chamber within 30 days? Under NDA, Periastra runs full 6-pillar local physics verification on your real KiCad or Altium IPC-2581 layout and delivers exact stitching-via coordinates, MLCC BOM fixes, causal S21/TDR checks, and a signed engineering dossier in 5 days.
            </p>
          </div>
          <a class="btn btn-primary" href="contact.html?preset=traceproof-sprint#inquire">Book Rescue Sprint (&euro;1,800)</a>
        </div>
      </div>
    </section>
"""
    _suite_shell(
        "traceproof.html",
        "Periastra TraceProof v3.0 — Quantum-to-Board PCB EMI, FDTD Adjoint & PDN OS",
        "Local-first C++20 and Apple Metal GPU PCB pre-compliance engine for KiCad 8/9/10 and Altium IPC-2581: real-board Yee Maxwell FDTD reverse-mode adjoint, nanoscale Korhonen transport, AC PDN with ngspice-47, IEEE Touchstone .s2p, and Prager-Synge certification.",
        "Periastra TraceProof",
        "v3.0 · Quantum-to-Board PCB OS",
        "traceproof",
        "assets/periastra-suite/traceproof_01_3d_twin.png",
        "logo-traceproof.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/traceproof-hero3d.js?v=20261223r1"></script>\n  <script defer src="assets/periastra-suite/kicad-xray-live.js?v=20261225r3"></script>',
        why_href="why-traceproof.html",
        why_label="Why TraceProof",
        offers=[
            {"@type": "Offer", "name": "Maker 2-Layer", "price": "0", "priceCurrency": "USD"},
            {"@type": "Offer", "name": "TraceProof Pro", "price": "49", "priceCurrency": "USD"},
            {"@type": "Offer", "name": "Single-Board Pass", "price": "79", "priceCurrency": "USD"},
            {"@type": "Offer", "name": "Team CI/CD", "price": "199", "priceCurrency": "USD"},
        ],
    )


def build_phyx_verifier() -> None:
    body = """
    <section class="hero-section">
      <div class="container">
        <span class="eyebrow">Enterprise v3.0 · Prime Hub Dual-Solver RLVR Package v2.0.0</span>
        <h1 class="hero-title">Periastra PhyX-Verifier v3.0</h1>
        <p class="hero-subtitle">
          Nine parametrically infinite dual-solver conservation worlds plus our multi-turn verifiers.ToolEnv
          dual-solver multiphysics adjoint lab on Prime Intellect Hub (@periastra-labs). Agents operate 7 interactive
          PDE/ODE tools across 16 coupled design variables — cross-checked by independent solver families
          (Time-Domain Yee FDTD vs. Frequency-Domain 2D Complex Helmholtz PDE; Explicit RK4 vs. Implicit Crank-Nicolson),
          4 hidden adversarial corners, and deterministic SHA-256 Proof-of-Physics Certificates.
        </p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="#prime-hub-live">Install Prime Hub v2.0.0</a>
          <a class="btn btn-secondary" href="why-phyx-verifier.html">Why PhyX-Verifier? (Proof &amp; ROI)</a>
          <a class="btn btn-secondary" href="rlvr.html">Open Public RLVR Suite</a>
        </div>
        <p style="margin-top:16px;font-size:0.86rem;color:var(--text-secondary);max-width:820px;">
          <strong>Release versioning scope:</strong> <code>Periastra PhyX-Verifier v3.0.0</code> is the private 9-world enterprise RLVR platform; <code>periastra-multiphysics-adjoint-rlvr v2.0.0</code> is the independently versioned public multi-turn <code>verifiers.ToolEnv</code> package published on Prime Intellect Hub.
        </p>
      </div>
    </section>

    <section class="section" id="prime-hub-live">
      <div class="container">
        <span class="eyebrow">Live Public Prime Intellect Hub Suite · 12-Vector Red-Team Verified (0 Findings)</span>
        <h2 class="section-title">Prime Intellect Hub Package v2.0.0 — Dual-Solver Multiphysics Adjoint Lab</h2>
        <p class="section-lead">
          Single-solver physics benchmarks can be gamed via discretization artifacts, timestep drift, or nominal overfitting.
          periastra-multiphysics-adjoint-rlvr@2.0.0 gives RL/GRPO agents up to 10 turns across 7 live tools and evaluates every
          submission with independent dual-solver cross-verification, 4 hidden OOD corners, strict zero-leakage grading
          (weights = [1.0, 0.0, ...]), and a reproducible 64-hex SHA-256 Proof-of-Physics Certificate.
        </p>
        <div class="card" style="overflow-x:auto;margin-bottom:18px">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>Public Prime Hub Package (@periastra-labs)</th>
                <th>Env Architecture</th>
                <th>Dual-Solver &amp; Mathematical Proof</th>
                <th>Live verifiers 0.1.14 Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>periastra-multiphysics-adjoint-rlvr@2.0.0</strong></td>
                <td>Multi-Turn ToolEnv (10 turns · 7 tools · 16 params)</td>
                <td>Yee FDTD exact reverse-mode adjoint (1.74e-10 FD err) cross-checked by 2D Complex Helmholtz PDE; graded 3-zone CHT + Kapitza (3.03e-16 First-Law); causal IFFT PDN droop; RK4 vs. Implicit Crank-Nicolson EMT (0.0001 V max delta); 4 hidden corners + SHA-256 Proof-of-Physics Certificate</td>
                <td><span class="pill-pass">160/160 Pass · 0.0 Drift</span></td>
              </tr>
              <tr>
                <td><strong>periastra-cht-rlvr@0.1.2</strong></td>
                <td>SingleTurnEnv</td>
                <td>Dual-solver 2D microchannel CHT with First-Law enthalpy closure, developing entrance dP, and Qu-Mudawar CHF DNBR barrier (hardened strict numeric &amp; CoT revision parser)</td>
                <td><span class="pill-pass">64/64 Pass · Hack 0.0</span></td>
              </tr>
              <tr>
                <td><strong>periastra-pcb-emi-rlvr@0.1.2</strong></td>
                <td>SingleTurnEnv</td>
                <td>Hammerstad-Jensen Z0, 400-point 100 kHz-300 MHz RLC PDN anti-resonance catch, and 3 m split-plane EMI envelope</td>
                <td><span class="pill-pass">64/64 Pass · Hack 0.0</span></td>
              </tr>
              <tr>
                <td><strong>periastra-grid-emt-rlvr@0.1.2</strong></td>
                <td>SingleTurnEnv</td>
                <td>800VDC AI feeder 2,500-step RK4 transient EMT catching zero-stagger DC steady-state reward hackers</td>
                <td><span class="pill-pass">64/64 Pass · Hack 0.0</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="overflow-x:auto;margin-bottom:18px">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>Verification Capability</th>
                <th>Standard RLVR Gyms</th>
                <th>Black-Box Neural Surrogates</th>
                <th>Periastra PhyX-Verifier v3.0 (Prime Hub v2.0.0)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Solver Independence</strong></td>
                <td>Single script / analytic formula</td>
                <td>Uncertified neural approximation</td>
                <td><strong>Dual-method PDE/ODE cross-check</strong> (FDTD vs. 2D Helmholtz; RK4 vs. Implicit CN)</td>
              </tr>
              <tr>
                <td><strong>Exact Adjoint Guidance</strong></td>
                <td>None (blind trial-and-error)</td>
                <td>Noisy surrogate autograd</td>
                <td><strong>Exact discrete reverse-mode adjoint</strong> (1.74e-10 vs. central FD across 10 regimes)</td>
              </tr>
              <tr>
                <td><strong>OOD &amp; Tolerance Hardening</strong></td>
                <td>Nominal spec only</td>
                <td>Degrades silently out-of-distribution</td>
                <td><strong>4 hidden worst-case corners</strong> (fouling/Kapitza, MLCC derate/droop, refined grid, Cu etch)</td>
              </tr>
              <tr>
                <td><strong>GRPO Concurrency &amp; Provenance</strong></td>
                <td>No provenance receipt</td>
                <td>Non-reproducible GPU float noise</td>
                <td><strong>Bit-exact 0.0 drift</strong> (128 async rollouts, 104 ms p50, 0.0 MB RSS growth) + <strong>SHA-256 certificate</strong></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="font-family:var(--font-mono);font-size:0.84rem;padding:16px 20px">
          <div style="color:var(--text-muted);margin-bottom:6px">Install directly on any Prime Intellect / verifiers RL cluster (Python 3.11+, zero native binary lock-in):</div>
          <code style="color:var(--copper)">prime env install periastra-labs/periastra-multiphysics-adjoint-rlvr</code>
          <div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:14px;font-size:0.8rem">
            <a href="https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-multiphysics-adjoint-rlvr" target="_blank" rel="noopener">Open v2.0.0 Dual-Solver ToolEnv on Prime Hub -&gt;</a>
            <a href="https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-cht-rlvr" target="_blank" rel="noopener">CHT Env (v0.1.2) -&gt;</a>
            <a href="https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-pcb-emi-rlvr" target="_blank" rel="noopener">PCB EMI Env (v0.1.2) -&gt;</a>
            <a href="https://app.primeintellect.ai/dashboard/environments/periastra-labs/periastra-grid-emt-rlvr" target="_blank" rel="noopener">Grid EMT Env (v0.1.2) -&gt;</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="shot-card" data-lightbox-src="assets/periastra-suite/phyx_verifier_01_os.png" data-lightbox-title="Periastra PhyX-Verifier v3.0 — 9-World Anti-Reward-Hacking Scorecard" data-lightbox-cap="Live 9-world benchmark completed in 1,866 ms on Apple M5: 9/9 true-physics designs certified, 9/9 adversarial reward hackers zeroed to 0.000 reward where 9/9 naive single-solver verifiers were fooled.">
          <img src="assets/periastra-suite/phyx_verifier_01_os.png" alt="Periastra PhyX-Verifier v3.0 9-World Anti-Reward-Hacking Foundry Scorecard" loading="lazy"/>
          <div class="shot-meta">
            <h3>9-World Anti-Reward-Hacking Foundry Scorecard (2880x1800 Live Capture)</h3>
            <p>10,532 LOC native C++20/Metal verification stack plus 4 live Prime Hub RLVR packages · 9/9 worlds certified · 100.0 percent adversarial reward-hacker catch rate · 14/14 enterprise diligence gates · 34/34 automated tests.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <span class="eyebrow">Verified Multi-Physics Coverage</span>
        <h2 class="section-title">Nine Independent Dual-Solver Conservation Worlds</h2>
        <div class="card" style="overflow-x:auto">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>World</th>
                <th>Physical Domain</th>
                <th>Conservation Invariant</th>
                <th>Adversarial Cheat Caught</th>
              </tr>
            </thead>
            <tbody>
              <tr><td>W1 · Maxwell Photonics</td><td>2D FDTD Photonic Inverse Design</td><td>Poynting balance 1.06e-3</td><td>Checkerboard lithography cheat</td></tr>
              <tr><td>W2 · Thermal Navier-Stokes</td><td>2D Conjugate 2-Phase Cooling</td><td>First-Law dH = 1.68e-14</td><td>Hot-spot overfit manifold + cavitation</td></tr>
              <tr><td>W3 · WBG SiC Power Stage</td><td>800V to 48V Switching &amp; EN 55025</td><td>Kirchhoff balance 2.58e-11</td><td>Zero-parasitic snubber cheat</td></tr>
              <tr><td>W4 · Port-Hamiltonian</td><td>C99 Coupled Electro-Mechanical</td><td>Passivity &amp; energy decay</td><td>Non-passive numerical damping</td></tr>
              <tr><td>W5 · Tokamak VDE</td><td>Vertical Displacement &amp; MHD</td><td>div(B) &amp; force balance</td><td>Unphysical coil current spike</td></tr>
              <tr><td>W6 · Quantum Lindblad</td><td>Open-System Density Matrix</td><td>Trace = 1, complete positivity</td><td>Negative eigenvalue density hack</td></tr>
              <tr><td>W7 · Compressible Aero</td><td>Shock-Capturing Euler Flow</td><td>Rankine-Hugoniot flux balance</td><td>Non-physical entropy decrease</td></tr>
              <tr><td>W8 · Battery Electrochem</td><td>4C Thermal-Electrochemical Cell</td><td>Charge &amp; enthalpy closure</td><td>Hidden separator runaway cheat</td></tr>
              <tr><td>W9 · Robot Contact</td><td>Impulse-Based Rigid Dynamics</td><td>Complementarity &amp; momentum</td><td>Penetration energy injection hack</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
"""
    _suite_shell(
        "phyx-verifier.html",
        "Periastra PhyX-Verifier v3.0 — Dual-Solver Multiphysics Adjoint & 9-World RLVR OS",
        "Nine dual-solver physical-law worlds plus v2.0 multi-turn verifiers.ToolEnv on Prime Intellect Hub with Yee FDTD vs. 2D Complex Helmholtz PDE, RK4 vs. Implicit Crank-Nicolson EMT, 4 hidden corners, and SHA-256 Proof-of-Physics Certificates.",
        "Periastra PhyX-Verifier",
        "v3.0 · Dual-Solver RLVR OS",
        "phyx",
        "assets/periastra-suite/phyx_verifier_01_os.png",
        "logo-phyx.svg",
        body,
        why_href="why-phyx-verifier.html",
        why_label="Why PhyX",
    )


def build_gridproof() -> None:
    body = """
    <section class="hero-section">
      <div class="container">
        <span class="eyebrow">Grid-to-Silicon EMT &amp; AI Substation Physics OS</span>
        <h1 class="hero-title">Periastra GridProof v7.0</h1>
        <p class="hero-subtitle">
          Coupled electromagnetic transient (EMT) and 800VDC busway certification engine uniting 345 kV IEEE 118-Bus transmission grids,
          solid-state transformers, 120 m FDTD DC busways, and 300 MW AI cluster load steps with Apple Metal GPU contingency screening
          and Berkeley ngspice-47 parity down to 0.0027 percent.
        </p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="contact.html#inquire">Scope Utility or AI Campus Pilot</a>
          <a class="btn btn-secondary" href="why-gridproof.html">Why GridProof? (EMT Proof &amp; ROI)</a>
          <a class="btn btn-secondary" href="coolops.html">Inspect CoolOps Thermal OS</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="shot-card" data-lightbox-src="assets/periastra-suite/gridproof_01_os.png" data-lightbox-title="Periastra GridProof v7.0 — Live Grid-to-Silicon Digital Twin" data-lightbox-cap="Animated 345 kV Substation to 800VDC SST and Busway to 300 MW AI Racks and CoolOps HBM4 digital twin, running 343,000 contingencies/sec on Apple M5 Metal GPU with 47/47 verified tests.">
          <img src="assets/periastra-suite/gridproof_01_os.png" alt="Periastra GridProof v7.0 Grid-to-Silicon Digital Twin Workstation" loading="lazy"/>
          <div class="shot-meta">
            <h3>Live Grid-to-Silicon Digital Twin &amp; Binary Attestation (2880x1800 Live Capture)</h3>
            <p>343k/s Apple Metal GPU contingency sweeps · 354-node 3-phase IEEE 118-Bus CSR LU (164 ms) · 0.0027 percent ngspice-47 parity · 0.15 m FDTD 800VDC busway resolution · 48/48 verified gates.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <span class="eyebrow">Measured System Specifications</span>
        <h2 class="section-title">Sub-Microsecond Power-Delivery &amp; Substation Verification</h2>
        <div class="card" style="overflow-x:auto">
          <table class="data-tbl">
            <thead>
              <tr>
                <th>Subsystem</th>
                <th>Physical Formulation</th>
                <th>Measured Performance</th>
                <th>Verification Standard</th>
              </tr>
            </thead>
            <tbody>
              <tr><td>3-Phase EMT Core</td><td>IEEE 118-Bus sparse CSR LU (354 nodes)</td><td>164 ms full transient</td><td>0.0027% vs Berkeley ngspice-47</td></tr>
              <tr><td>800VDC Busway FDTD</td><td>120 m travelling-wave transmission line</td><td>0.15 m spatial / &lt;0.5 us</td><td>SiC SSCB 35 us fault clearing</td></tr>
              <tr><td>Metal GPU Screening</td><td>100,000 N-1 / LVRT contingencies</td><td>291 ms (343,000 /s)</td><td>Bit-exact SHA-256 attestation</td></tr>
              <tr><td>AI Cluster Protection</td><td>4-Pod NCCL stagger + 40 MJ supercap</td><td>0 percent FLOP drop</td><td>Coupled HBM4 CoolOps thermal</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
"""
    _suite_shell(
        "gridproof.html",
        "Periastra GridProof v7.0 — Grid-to-Silicon EMT & Substation Physics OS",
        "Coupled 345 kV IEEE 118-Bus EMT, 800VDC FDTD busway, and AI data center power certification OS with Apple Metal GPU screening and 0.0027 percent ngspice-47 parity.",
        "Periastra GridProof",
        "v7.0 · Enterprise EMT OS",
        "gridproof",
        "assets/periastra-suite/gridproof_01_os.png",
        "logo-gridproof.svg",
        body,
        why_href="why-gridproof.html",
        why_label="Why GridProof",
    )


def build_why_periastra() -> None:
    body = """
    <section class="hero-section">
      <div class="container">
        <span class="badge-pill">Commercial Decision Workbench · 223 / 223 Automated Verification Gates Passed</span>
        <h1>Why engineering teams choose Periastra over legacy solvers.</h1>
        <p class="hero-subtitle">Legacy FEM and CFD suites cost €40k–€90k per seat and take hours per run. Black-box neural surrogates run fast but fail silently out of distribution. Periastra delivers sub-second native C++20 and GPU multiphysics with constant-free (C = 1.000) conservation proofs, zero cloud IP egress, and verifiable commissioning certificates.</p>
        <div class="hero-cta-row">
          <a class="btn btn-primary" href="#product-why-hub">Open Product-Specific Proofs</a>
          <a class="btn btn-secondary" href="#why-roi-workbench">Simulate Suite ROI</a>
          <a class="btn btn-secondary" href="#proof-ledger">Inspect 219 Verified Tests</a>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="product-why-hub">
      <div class="container">
        <span class="eyebrow">Dedicated Product Proof &amp; ROI Workbenches</span>
        <h2>Choose your platform for deep live physics proof.</h2>
        <p>Each Periastra operating system has its own dedicated interactive decision page with live real-time physics simulations, external solver cross-checks, and verified deployment stress evidence.</p>
        <div class="tier-grid" style="margin-top:18px">
          <div class="tier-card featured">
            <div>
              <h3>Why CoolOps?</h3>
              <div class="tier-price">€378k–€544k/yr</div>
              <ul class="tier-list">
                <li>Live 24-hr heatwave peak-week water replay (-32.5% to -41.2%)</li>
                <li>6/6 Modbus-TCP + Ashrae 135 BACnet + Redfish live OT FAT</li>
                <li>115/115 tests · 0.225 °C OpenFOAM CFD MAE</li>
              </ul>
            </div>
            <a class="btn btn-primary" href="why-coolops.html">Open Why CoolOps -></a>
          </div>
          <div class="tier-card featured">
            <div>
              <h3>Why TraceProof?</h3>
              <div class="tier-price">677 ms · +50 dB</div>
              <ul class="tier-list">
                <li>Live 30 MHz–1 GHz EMI split-plane Auto-Fix toggle</li>
                <li>34 MB 8L Antmicro board solved locally · ngspice-47 PDN</li>
                <li>14/14 tests · 20-thread burst · 16 causal S-param sweeps</li>
              </ul>
            </div>
            <a class="btn btn-primary" href="why-traceproof.html">Open Why TraceProof -></a>
          </div>
          <div class="tier-card">
            <div>
              <h3>Why PhyX-Verifier?</h3>
              <div class="tier-price">9 / 9 Caught</div>
              <ul class="tier-list">
                <li>Interactive 9-world adversarial exploit explorer</li>
                <li>100% reward-hacker detection vs. 9/9 naive graders fooled</li>
                <li>20/20 tests · 14/14 diligence gates · 24-call GRPO burst</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="why-phyx-verifier.html">Open Why PhyX -></a>
          </div>
          <div class="tier-card">
            <div>
              <h3>Why GridProof?</h3>
              <div class="tier-price">343,000 /sec</div>
              <ul class="tier-list">
                <li>Live 300 MW AI load-step 23 Hz resonance waveform toggle</li>
                <li>0.0027% Berkeley ngspice-47 parity · Comtrade + Goose</li>
                <li>48/48 tests · 20-thread substation OT stress burst</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="why-gridproof.html">Open Why GridProof -></a>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="why-roi-workbench">
      <div class="container">
        <span class="eyebrow">Interactive Cost-of-Failure &amp; TCO Workbench</span>
        <h2>Model verified economics across all four platforms.</h2>
        <p>Select a platform below and adjust scale, failure rate, or European hub to inspect physics-grounded savings before committing budget.</p>

        <div class="tp-seg" role="tablist" aria-label="Select Periastra platform for ROI simulation" style="margin:18px 0">
          <button type="button" class="active" data-why-sys="coolops" aria-selected="true">01 · CoolOps AI-DC</button>
          <button type="button" data-why-sys="traceproof" aria-selected="false">02 · TraceProof PCB</button>
          <button type="button" data-why-sys="phyx" aria-selected="false">03 · PhyX-Verifier</button>
          <button type="button" data-why-sys="gridproof" aria-selected="false">04 · GridProof EMT</button>
        </div>

        <div class="tp-hero-grid" style="align-items:stretch">
          <div class="tp-stage" style="display:flex;flex-direction:column;justify-content:space-between;gap:14px">
            <div data-why-ctrl="coolops">
              <div class="tp-stage-bar">
                <strong style="font-family:var(--font-mono);font-size:0.82rem;color:var(--copper)">2025 ERA5 8,760-Hr Cooling, Peak-Week Water &amp; EU EED Heat</strong>
                <button type="button" id="wCoModeBtn" class="theme-toggle">Mode: Pure PUE + Water</button>
              </div>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0 6px;color:var(--text-secondary)">Facility IT Load: <strong id="wCoMwOut" style="color:var(--copper)">10 MW IT</strong>
                <input id="wCoMw" type="range" min="1" max="100" step="1" value="10" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:12px 0 6px;color:var(--text-secondary)">European Climate Hub (Real 2025 ERA5 Weather)
                <select id="wCoHub" style="width:100%;margin-top:6px;padding:8px 10px;border-radius:6px;background:var(--bg-inset);color:var(--text-primary);border:1px solid var(--border-subtle);font-family:var(--font-mono)">
                  <option value="bologna">Bologna (Cineca), Italy — Peak 36.9 °C</option>
                  <option value="milan">Milan, Italy — Peak 35.9 °C</option>
                  <option value="florence">Florence, Italy — Peak 38.7 °C</option>
                  <option value="frankfurt">Frankfurt, Germany — Peak 38.3 °C</option>
                </select>
              </label>
            </div>

            <div data-why-ctrl="traceproof" hidden>
              <strong style="font-family:var(--font-mono);font-size:0.82rem;color:var(--copper);display:block;margin-bottom:10px">PCB EMC Respin &amp; Legacy License Economics</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Boards taped out / year: <strong id="wTpBoardsOut" style="color:var(--copper)">8 boards/yr</strong>
                <input id="wTpBoards" type="range" min="2" max="40" step="1" value="8" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Cost per EMC chamber respin: <strong id="wTpCostOut" style="color:var(--copper)">€14k / respin</strong>
                <input id="wTpCost" type="range" min="5" max="45" step="1" value="14" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">First-spin EMC failure rate: <strong id="wTpFailOut" style="color:var(--copper)">45% spin-1 fail</strong>
                <input id="wTpFail" type="range" min="15" max="75" step="5" value="45" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>

            <div data-why-ctrl="phyx" hidden>
              <strong style="font-family:var(--font-mono);font-size:0.82rem;color:var(--copper);display:block;margin-bottom:10px">RLVR Post-Training Anti-Reward-Hacking ROI</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">GRPO / RLVR runs / year: <strong id="wPxRunsOut" style="color:var(--copper)">12 runs/yr</strong>
                <input id="wPxRuns" type="range" min="2" max="60" step="1" value="12" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">GPU compute cost per run: <strong id="wPxCostOut" style="color:var(--copper)">$45k / run</strong>
                <input id="wPxCost" type="range" min="10" max="250" step="5" value="45" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Runs corrupted by reward hacking: <strong id="wPxHackOut" style="color:var(--copper)">35% hacked</strong>
                <input id="wPxHack" type="range" min="10" max="70" step="5" value="35" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>

            <div data-why-ctrl="gridproof" hidden>
              <strong style="font-family:var(--font-mono);font-size:0.82rem;color:var(--copper);display:block;margin-bottom:10px">345 kV Substation &amp; 800VDC Busway Outage Mitigation</strong>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">AI Campus Power Scale: <strong id="wGpMwOut" style="color:var(--copper)">150 MW campus</strong>
                <input id="wGpMw" type="range" min="20" max="500" step="10" value="150" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
              <label style="display:block;font-family:var(--font-mono);font-size:0.78rem;margin:10px 0;color:var(--text-secondary)">Unplanned trip cost / hour: <strong id="wGpOutOut" style="color:var(--copper)">$180k / trip hr</strong>
                <input id="wGpOut" type="range" min="40" max="600" step="20" value="180" style="width:100%;margin-top:6px;accent-color:var(--copper)"/>
              </label>
            </div>

            <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
              <div class="tp-hud-cell"><small id="whyK1Lbl">Total Annual Value</small><strong id="whyK1Val" style="color:var(--jade)">€543,942</strong></div>
              <div class="tp-hud-cell"><small id="whyK2Lbl">5-Year Value</small><strong id="whyK2Val">€2,719,711</strong></div>
              <div class="tp-hud-cell"><small id="whyK3Lbl">Hottest-Week Water Cut</small><strong id="whyK3Val">-845k L (36.9%)</strong></div>
              <div class="tp-hud-cell"><small id="whyK4Lbl">Return Lift / COP</small><strong id="whyK4Val">+1.4 °C (+3.2%)</strong></div>
            </div>
            <div style="margin-top:4px">
              <a id="whyCtaBtn" class="btn btn-primary" href="coolops/deployment.html#pilot-request" style="width:100%;justify-content:center">Scope 14-Day Read-Only Shadow Pilot -></a>
            </div>
          </div>

          <div class="tp-stage" style="display:flex;flex-direction:column;justify-content:space-between">
            <div class="tp-stage-bar">
              <strong style="font-family:var(--font-mono);font-size:0.8rem;color:var(--text-primary)">Live Financial &amp; Risk Breakdown</strong>
              <span class="pill-pass">Deterministic Physics Model</span>
            </div>
            <div style="border-radius:8px;overflow:hidden;border:1px solid var(--border-subtle)">
              <canvas id="whyRoiCanvas" aria-label="Interactive Periastra ROI and cost-of-failure breakdown bar chart" style="width:100%;height:250px;display:block"></canvas>
            </div>
            <p id="whyChartNote" style="font-family:var(--font-mono);font-size:0.75rem;color:var(--text-secondary);margin:10px 0 0;line-height:1.55">Loading verified benchmark telemetry...</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <span class="eyebrow">Head-to-Head Architecture Comparison</span>
        <h2>Periastra Gen-3 vs. legacy suites and black-box AI.</h2>
        <div class="tp-seg" style="margin:14px 0 18px">
          <button type="button" class="active" data-why-filter="all">All Criteria</button>
          <button type="button" data-why-filter="speed">Speed &amp; Scale</button>
          <button type="button" data-why-filter="safety">Safety &amp; Proof</button>
          <button type="button" data-why-filter="privacy">IP &amp; OT Control</button>
          <button type="button" data-why-filter="cost">Commercial TCO</button>
        </div>
        <div style="overflow-x:auto">
          <table class="data-tbl">
            <thead>
              <tr><th>Buyer Criterion</th><th>Legacy FEM / CFD Suites</th><th>Gen-2 Black-Box Neural AI</th><th>Periastra Labs Gen-3 OS</th></tr>
            </thead>
            <tbody>
              <tr data-why-cat="speed"><td><strong>Real-Board Solve Speed</strong></td><td>20 min to 6 hours per sweep</td><td>&lt; 10 ms (uncertified guess)</td><td><span class="pill-pass">677 ms on 34 MB 8L PCB (43.3x Gen-3)</span></td></tr>
              <tr data-why-cat="safety"><td><strong>Out-of-Distribution Error Proof</strong></td><td>Mesh-dependent (no fast bound)</td><td><span class="pill-warn">Silent 28%–44% error spikes</span></td><td><span class="pill-pass">Constant-free C = 1.000 Prager-Synge</span></td></tr>
              <tr data-why-cat="safety"><td><strong>External Solver Cross-Check</strong></td><td>Single-vendor black box</td><td>None at runtime</td><td><span class="pill-pass">Berkeley ngspice-47 (0.0027% EMT parity)</span></td></tr>
              <tr data-why-cat="privacy"><td><strong>IP Privacy &amp; Cloud Egress</strong></td><td>Floating license servers / cloud</td><td>Cloud GPU upload required</td><td><span class="pill-pass">100% local workstation · Zero cloud upload</span></td></tr>
              <tr data-why-cat="privacy"><td><strong>Industrial OT Fail-Safe</strong></td><td>Offline design only</td><td>No hard control barrier</td><td><span class="pill-pass">Modbus-TCP + Ashrae 135 BACnet NULL (0.24 ms)</span></td></tr>
              <tr data-why-cat="cost"><td><strong>Entry Cost &amp; Time to Proof</strong></td><td>€40k–€90k/yr + 6-week setup</td><td>Custom ML team ($500k+/yr)</td><td><span class="pill-pass">Free 24-hr Rev-A test · €1,000 fixed review</span></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section section-divider" id="proof-ledger">
      <div class="container">
        <span class="eyebrow">Cryptographically Signed Verification Ledger</span>
        <h2>223 / 223 automated verification gates verified live.</h2>
        <p>Every platform ships with deterministic regression suites, concurrent real-time deployment stress tests, SHA-256 signed verification manifests, and printable HTML/PDF engineering sign-off reports. Simulation and hardware-in-the-loop (HIL) validation is complete; physical facility pilots are next.</p>
        <div style="overflow-x:auto;margin-top:16px">
          <table class="data-tbl">
            <thead>
              <tr><th>Platform</th><th>Automated Tests</th><th>Live Commissioning / Real-Hardware Proof</th><th>Dedicated Why Page</th></tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Periastra CoolOps v3.0</strong></td>
                <td><span class="pill-pass">115 / 115 Pass</span></td>
                <td>6/6 live Modbus-TCP + Ashrae 135 BACnet/IP + Redfish HIL FAT (0.10 ms spoof rollback); 24-station quantum BTE/Kapitza graded cold-plate adjoint (-5.83 C Tj, 2.8e-16 First-Law, +€107.8k/yr per 10 MW); OpenFOAM 0.225 C MAE</td>
                <td><a href="why-coolops.html">Why CoolOps -></a></td>
              </tr>
              <tr>
                <td><strong>Periastra TraceProof v3.0</strong></td>
                <td><span class="pill-pass">22 / 22 Pass</span></td>
                <td>34 MB 8L Antmicro PCB in 677 ms; C++20 quantum/anomalous-skin/Korhonen transport; real-board Yee FDTD reverse-mode adjoint (1.33e-10 FD err, -15.07 dB cut); 1.92% complex-pole passive ngspice-47 .subckt (0.0% parity) + IEEE Touchstone .s2p</td>
                <td><a href="why-traceproof.html">Why TraceProof -></a></td>
              </tr>
              <tr>
                <td><strong>Periastra PhyX-Verifier v3.0</strong></td>
                <td><span class="pill-pass">38 / 38 Pass</span></td>
                <td>9/9 (100%) adversarial physics reward hackers caught + live Prime Hub v2.0.0 Dual-Solver ToolEnv (7 tools, FDTD vs. 2D Helmholtz PDE, RK4 vs. Implicit CN 0.0001 V delta, 3.03e-16 First-Law, 4 hidden corners, SHA-256 certificates, 352/352 suite pass, 0.0 GRPO drift)</td>
                <td><a href="why-phyx-verifier.html">Why PhyX -></a></td>
              </tr>
              <tr>
                <td><strong>Periastra GridProof v7.0</strong></td>
                <td><span class="pill-pass">48 / 48 Pass</span></td>
                <td>354-node IEEE 118-Bus 3-phase EMT in 164 ms; 343,000 sweeps/sec on Apple Metal GPU; 0.0027% Berkeley ngspice-47 parity; IEEE C37.111 Comtrade + 20-thread live substation burst</td>
                <td><a href="why-gridproof.html">Why GridProof -></a></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section section-divider">
      <div class="container">
        <span class="eyebrow">Zero-Risk Procurement Path</span>
        <h2>Prove it on your own files before buying.</h2>
        <div class="tier-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="tier-card">
            <div>
              <h3>01 · Free 24-Hr Proof</h3>
              <div class="tier-price">€0</div>
              <ul class="tier-list">
                <li>Send an old or anonymized Rev-A KiCad/IPC-2581 board or 24-hr cooling CSV</li>
                <li>100% local offline run under NDA</li>
                <li>Receive a 1-page physics diagnostic in 24 hours</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="contact.html#inquire">Request Free 24-Hr Test</a>
          </div>
          <div class="tier-card featured">
            <div>
              <h3>02 · Fixed-Fee Rescue</h3>
              <div class="tier-price">€1,000–€1,800</div>
              <ul class="tier-list">
                <li>72-hour to 5-day pre-compliance PCB EMI/PDN sign-off or 14-day read-only CoolOps shadow pilot</li>
                <li>Includes signed PDF report, ngspice cross-check, and exact fix patch</li>
                <li>Zero fee if no actionable physics findings</li>
              </ul>
            </div>
            <a class="btn btn-primary" href="contact.html?preset=traceproof-sprint#inquire">Book Fixed-Fee Sprint</a>
          </div>
          <div class="tier-card">
            <div>
              <h3>03 · Enterprise OS License</h3>
              <div class="tier-price">Custom / Site</div>
              <ul class="tier-list">
                <li>Local workstation or on-prem OT jumpbox deployment (Modbus-TCP / BACnet/IP / Redfish)</li>
                <li>Full SHA-256 verification ledger and CI/CD integration</li>
                <li>Direct engineering support from Florence</li>
              </ul>
            </div>
            <a class="btn btn-secondary" href="contact.html#inquire">Scope Site Deployment</a>
          </div>
        </div>
      </div>
    </section>
    """
    _suite_shell(
        "why-periastra.html",
        "Why Periastra? — Certified Multi-Physics ROI, Live Proof & Comparison | Periastra Labs",
        "Interactive ROI calculator, legacy vs. Gen-3 comparison matrix, and 223/223 verified commissioning proof ledger across CoolOps v3.0, TraceProof v3.0, PhyX-Verifier v3.0, and GridProof.",
        "Why Periastra?",
        "223 / 223 Verified Commissioning Proof",
        "why",
        "assets/periastra-suite/periastra-emblem-3d.jpg",
        "periastra-logo.svg",
        body,
        extra_scripts='  <script defer src="assets/periastra-suite/why-periastra-live.js?v=20261224r2"></script>',
    )


def build_periastra_suite() -> None:
    build_traceproof()
    build_phyx_verifier()
    build_gridproof()
    build_why_periastra()

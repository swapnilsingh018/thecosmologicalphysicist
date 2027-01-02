#!/usr/bin/env python3
"""Build the website from content/*.json.

Usage:  python3 tools/build.py
Writes every page into the repository root (and projects/), plus sitemap.xml.
Edit the JSON in content/, then run this again. Standard library only.
"""
import json, math, html, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SITE = "https://www.swapnilsingh.co.in/"
YEAR = "2026"


def _load_coolops_version() -> str:
    pkg_dir = ROOT / "periastra-coolops"
    if pkg_dir.exists():
        p_str = str(pkg_dir)
        if p_str not in sys.path:
            sys.path.insert(0, p_str)
        try:
            import periastra_coolops  # type: ignore
            return str(periastra_coolops.__version__)
        except Exception:
            pass
    return "0.9.0"


COOLOPS_VERSION = _load_coolops_version()
COOLOPS_VER = f"v{COOLOPS_VERSION}"

profile = json.loads((ROOT / "content/profile.json").read_text("utf8"))
pubs = json.loads((ROOT / "content/publications.json").read_text("utf8"))
proj = json.loads((ROOT / "content/projects.json").read_text("utf8"))
consulting = json.loads((ROOT / "content/consulting.json").read_text("utf8"))
divisions_cfg = json.loads((ROOT / "content/divisions.json").read_text("utf8"))
DIVISIONS = divisions_cfg["divisions"]
FIELDS = {f["id"]: f for f in proj["fields"]}
PROJECTS = proj["projects"]
BY_SLUG = {p["slug"]: p for p in PROJECTS}
ALL_PUBS = {p["id"]: p for p in pubs["articles"] + pubs["preprints"]}

e = lambda s: html.escape(str(s), quote=True)
NAME = profile["name"]
EMAIL = profile["email"]
# Profile links with an empty href (e.g. ORCID before it is filled in) are not shown anywhere.
LINKS = [l for l in profile["links"] if l.get("href")]
OG_DEFAULT = "assets/og-card.png"
ME_LINKS = "".join(f'\n  <link rel="me" href="{e(l["href"])}">' for l in LINKS if "search" not in l["href"])
MAIL_LINK = '<a class="email-big" href="mailto:' + EMAIL + '?subject={subject}">' + EMAIL + '</a>'
BUILD_DATE = "2026-12-23"


def project_href(slug, prefix=""):
    p = BY_SLUG[slug]
    return prefix + (p["href"] if p.get("href") else f"projects/{slug}.html")


# ---------------------------------------------------------------- shell
NAV = [("research", "Research", "research.html"),
       ("lab", "Periastra Labs", "lab.html"),
       ("studio", "Studio", "studio.html"),
       ("workbench", "Workbench", "workbench.html"),
       ("about", "About", "about.html")]

_SEARCH_ITEMS = []

_SHORT_TOOL_LABELS = {
    "coolops.html": "CoolOps Control Room",
    "pnn.html": "Periastra PNN (Π_FVM) Workbench",
    "workbench/dlc-sizer.html": "AI-DC Liquid-Cooling & N+1 Sizer",
    "workbench/pump-curve-vfd.html": "CDU Pump Curve, VFD & NPSH",
    "workbench/cdu-hx-ntu.html": "CDU Brazed-Plate ε–NTU HX",
    "workbench/buffer-tank-sizer.html": "180 s Surge & Buffer Tank Sizer",
    "workbench/pipe-network-dp.html": "Manifold & Pipe Network ΔP",
    "workbench/pue-water-tco.html": "Global PUE, WUE & Carbon TCO",
    "workbench/psychrometric-chart.html": "ASHRAE W1–W5 Psychrometrics",
    "workbench/bms-auditor.html": "BMS Conservation & Fouling Diagnostics",
    "workbench/coldplate-designer.html": "Microchannel Cold-Plate CAD",
    "workbench/coldplate-pareto.html": "Cold-Plate Pareto Optimizer",
    "workbench/thermal-tim-stackup.html": "GPU 3D Laplace TIM Stack-Up",
    "workbench/hbm4-thermal.html": "32-Hi HBM4 Saddle-Node Fold",
    "workbench/stefan-phase-change.html": "Neumann–Stefan Phase-Change PCM",
    "workbench/natural-convection-ra.html": "Churchill–Chu & Elenbaas Fins",
    "workbench/openfoam-generator.html": "OpenFOAM chtMultiRegion ZIP Gen",
    "workbench/openfoam-log.html": "OpenFOAM Residual Log Analyzer",
    "workbench/cfd-gci.html": "Roache 3-Grid CFD GCI + LaTeX",
    "workbench/lbm-poiseuille-d2q9.html": "Lattice-Boltzmann D2Q9 Poiseuille",
    "workbench/fvm-upwind-peclet.html": "FVM Peclet & TVD Limiter Lab",
    "workbench/heat-equation-cn.html": "Crank–Nicolson Spectral Stability",
    "workbench/shock-tube-sod.html": "1D Euler Riemann & Sod Shock-Tube",
    "workbench/fem-euler-bernoulli.html": "1D Hermite FEM Beam & Buckling",
    "workbench/schrodinger-splitstep.html": "1D Schrödinger FFT Tunneling",
    "workbench/pinn-checker.html": "PINN Conservation & MAC Inspector",
    "workbench/rlvr-auditor.html": "RLVR 5-Gate Invariance Suite",
    "workbench/conformal-calibrator.html": "Split-Conformal OOD Calibrator",
    "workbench/mcmc-diagnostics.html": "Bayesian MCMC Split-R̂ & ESS",
    "workbench/hts-quench.html": "20 T REBCO HTS Quench MIITS",
    "workbench/ev-4c-runaway.html": "EV 21700 4C Arrhenius Runaway",
    "workbench/kepler-symplectic.html": "Symplectic vs. RK4 Kepler Orbit",
    "workbench/pbh-sigw.html": "Scalar-Induced GWs & PBH Spectrum",
    "workbench/kerr-shadow-raytracer.html": "Kerr Black Hole Shadow Raytracer",
    "workbench/hartmann-mhd.html": "1D Hartmann MHD Liquid-Metal Duct",
    "workbench/hmc-leapfrog.html": "Hamiltonian Monte Carlo Leapfrog",
    "workbench/adjoint-coldplate-topo.html": "Adjoint Cold-Plate Topology",
    "workbench/navier-stokes-cavity.html": "2D Navier–Stokes Cavity CFD",
    "workbench/two-phase-chf.html": "Two-Phase Flow Boiling & CHF",
    "workbench/hbm4-bifurcation-lab.html": "HBM4 Saddle-Node Bifurcation Lab",
    "workbench/neural-pde-ood.html": "Neural PDE OOD & Π_FVM Lab",
    "workbench/cosmo-tensions.html": "Cosmological Tensions & FLRW",
}


def _clean_tool_label(href, raw_title):
    if href in _SHORT_TOOL_LABELS:
        return _SHORT_TOOL_LABELS[href]
    lbl = raw_title.replace("Auditor", "Suite").replace("Audit", "Diagnostics").strip()
    return lbl if len(lbl) <= 44 else (lbl[:41].rstrip(" —–-:,") + "…")


def _tool_directory_bucket(href, title, kw=""):
    s = (href + " " + title + " " + kw).lower()
    if any(k in s for k in ("coolops", "dlc-sizer", "pump-curve", "cdu-hx", "buffer-tank", "pipe-network", "pue-water", "psychrometric", "bms-auditor")):
        return 0
    if any(k in s for k in ("coldplate", "tim-stackup", "hbm4", "stefan", "natural-convection", "fin", "pcm", "conduction", "radiation")):
        return 1
    if any(k in s for k in ("openfoam", "cfd-gci", "lbm-", "fvm-", "heat-equation", "shock-tube", "euler", "riemann", "compressible", "navier", "advection", "burgers", "fem-")):
        return 2
    return 3


def workbench_tool_count():
    """Canonical total interactive workbench solvers: all unique workbench/*.html files + 4 flagship tools (Studio, Diligence, CoolOps, PNN)."""
    wb_hrefs = {x.get("href", "") for x in _SEARCH_ITEMS if x.get("href", "").startswith("workbench/")}
    wb_dir = ROOT / "workbench"
    if wb_dir.exists():
        wb_hrefs.update(f"workbench/{p.name}" for p in wb_dir.glob("*.html"))
    return (len(wb_hrefs) if wb_hrefs else 40) + 4  # + Studio, Diligence, CoolOps, PNN


def workbench_directory_band(section_id="all-tools"):
    """Dynamic 4-column Swiss hairline directory auto-synced with every live workbench solver."""
    buckets = [
        ("AI Data Centers & Hydraulics", [("CoolOps Control Room", "coolops.html")]),
        ("Thermal Hardware & Packaging", []),
        ("CFD, Gas Dynamics & Numerical PDEs", []),
        ("Quantum, SciML, UQ & Relativistic", [("Periastra PNN (Π_FVM) Workbench", "pnn.html")]),
    ]
    seen = {"coolops.html", "pnn.html"}
    for item in _SEARCH_ITEMS:
        href = item.get("href", "")
        if not href.startswith("workbench/") or href in seen:
            continue
        seen.add(href)
        b_idx = _tool_directory_bucket(href, item.get("title", ""), item.get("keywords", ""))
        buckets[b_idx][1].append((_clean_tool_label(href, item.get("title", href)), href))

    n_total = workbench_tool_count()
    cols_html = "".join(
        '<div class="px-dir-col">'
        f'<h3>{e(heading)}</h3>'
        '<ul>' + "".join(f'<li><a href="{href}">{e(lbl)} <span>→</span></a></li>' for lbl, href in items) + '</ul>'
        '</div>'
        for heading, items in buckets
    )
    return f"""
      <section class="px-sec px-dir-sec" id="{section_id}" aria-labelledby="h-{section_id}">
        <div class="wrap">
          <div class="px-dir-head">
            <div>
              <p class="px-kicker">Offline Workbench · {n_total} local solvers</p>
              <h2 id="h-{section_id}" class="px-h2" style="margin-bottom:.4rem">Every automated solver, one click away.</h2>
              <p class="px-dir-lede">All {n_total} client-side <code>float64</code> tools run locally in browser RAM with zero server upload and WebCrypto SHA-256 receipts.</p>
            </div>
            <div class="actions" style="margin:0">
              <a class="btn btn-primary" href="workbench.html">Filter &amp; Search All {n_total} Tools →</a>
              <a class="btn" href="diligence.html">Due-Diligence Room</a>
            </div>
          </div>
          <div class="px-dir-grid">{cols_html}</div>
        </div>
      </section>"""


# ---------- Structured data: one connected @graph ----------
def _ld_person():
    return {"@type": "Person", "@id": SITE + "#person", "name": NAME, "alternateName": ["S. K. Singh", "Swapnil Singh"],
            "url": SITE, "email": "mailto:" + EMAIL, "jobTitle": profile["title"], "image": SITE + "assets/portrait-public-v27.jpg",
            "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
            "affiliation": {"@type": "CollegeOrUniversity", "name": "Università degli Studi di Firenze", "alternateName": "University of Florence", "url": "https://www.unifi.it/"},
            "alumniOf": {"@type": "CollegeOrUniversity", "name": "BMS College of Engineering", "address": {"@type": "PostalAddress", "addressLocality": "Bengaluru", "addressCountry": "IN"}},
            "knowsAbout": ["Theoretical cosmology", "Cosmic inflation", "String compactification", "Computational fluid dynamics",
                           "Heat transfer", "Finite-element analysis", "Bayesian inference", "Markov chain Monte Carlo",
                           "Scientific machine learning", "Multiphysics simulation"],
            "sameAs": [l["href"] for l in LINKS if l["href"].startswith("http") and "search" not in l["href"]],
            "identifier": [{"@type": "PropertyValue", "propertyID": "ORCID", "value": l["href"].rsplit("/", 1)[-1]} for l in LINKS if "orcid.org" in l["href"]]}


def _ld_service():
    return {"@type": "ProfessionalService", "@id": SITE + "#consulting", "name": f"{NAME}: computational physics, simulation and Bayesian inference",
            "url": SITE + "services.html", "email": "mailto:" + EMAIL, "areaServed": "Worldwide", "founder": {"@id": SITE + "#person"},
            "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services", "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": sv["title"], "description": sv["short"]}} for sv in consulting["services"]]}}


def _ld_article(a):
    authors = [{"@id": SITE + "#person"} if x == "me" else {"@type": "Person", "name": x} for x in a.get("authors", []) if x != "et al."]
    same = [f"https://doi.org/{a['doi']}"] if a.get("doi") else []
    if a.get("arxiv"): same.append(f"https://arxiv.org/abs/{a['arxiv']}")
    art = {"@type": "ScholarlyArticle", "headline": a["title"], "name": a["title"], "author": authors, "datePublished": str(a.get("year", ""))}
    if same: art["url"] = same[0]; art["sameAs"] = same
    if a.get("doi"): art["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": a["doi"]}
    if a.get("venue"):
        per = {"@type": "Periodical", "name": a["venue"]}
        art["isPartOf"] = {"@type": "PublicationVolume", "volumeNumber": str(a["volume"]), "isPartOf": per} if a.get("volume") else per
    elif a.get("arxiv"):
        art["publisher"] = {"@type": "Organization", "name": "arXiv"}
    return art


def _ld_org():
    sub_orgs = [
        {
            "@type": "Organization",
            "@id": f"{SITE}lab.html#div-{d['id']}",
            "name": d["name"],
            "url": f"{SITE}lab.html#div-{d['id']}",
            "logo": f"{SITE}{d['logo']}",
            "description": f"{d['industry']}: {d['summary']}",
            "parentOrganization": {"@id": SITE + "lab.html#org"},
        }
        for d in DIVISIONS
    ]
    return {
        "@type": "Organization",
        "@id": SITE + "lab.html#org",
        "name": "Periastra Labs",
        "alternateName": ["Periastra", "Periastra Labs Multi-Physics OS"],
        "url": SITE + "lab.html",
        "logo": SITE + "assets/periastra-suite/periastra-emblem-3d.jpg",
        "image": SITE + "assets/periastra-suite/periastra-emblem-3d.jpg",
        "founder": {"@id": SITE + "#person"},
        "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
        "sameAs": [
            "https://www.linkedin.com/company/periastra-labs/",
            "https://github.com/swapnilsingh018",
        ],
        "description": "Certified Physical AI and local-first multi-physics operating systems across six specialized divisions — Periastra Aether, Vanguard, Atlas, Helios, Meridian, and Aurum — building CoolOps, TraceProof, PhyX-Verifier, GridProof, Periastra PNN, and Periastra RLVR.",
        "knowsAbout": [
            "Certified Physical AI",
            "Periastra CoolOps AI Data-Center Liquid Cooling",
            "Periastra TraceProof KiCad and Altium PCB EMI Pre-Compliance",
            "Periastra PhyX-Verifier Scientific RLVR",
            "Periastra GridProof 345 kV EMT and 800VDC Substation Simulation",
            "Prager-Synge Error Certification",
            "Physics-Constrained Neural Networks",
            "Fusion Magnetohydrodynamics",
            "Discrete Adjoint Topology Optimization",
        ],
        "subOrganization": sub_orgs,
    }


def _ld_software(sw):
    doc = {
        "@type": "SoftwareApplication",
        "@id": SITE + sw["path"] + "#software",
        "name": sw["name"],
        "description": sw["description"],
        "url": SITE + sw["path"],
        "applicationCategory": sw.get("category", "ScientificApplication"),
        "operatingSystem": "Linux, macOS, Windows",
        "softwareVersion": sw["version"],
        "license": sw.get("license", "https://opensource.org/licenses/Apache-2.0"),
        "programmingLanguage": sw.get("languages", ["Python"]),
        "author": {"@id": SITE + "#person"},
        "publisher": {"@id": SITE + "lab.html#org"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
    }
    if sw.get("sameAs"):
        doc["sameAs"] = sw["sameAs"]
    if sw.get("downloadUrl"):
        doc["downloadUrl"] = sw["downloadUrl"]
    return doc


def ld_graph(*, person=True, website=False, service=False, org=False, articles=(), software=()):
    g = []
    if person: g.append(_ld_person())
    if org or software: g.append(_ld_org())
    if website: g.append({
        "@type": "WebSite",
        "@id": SITE + "#website",
        "url": SITE,
        "name": "Periastra Labs · " + NAME,
        "alternateName": ["Periastra Labs", NAME],
        "publisher": {"@id": SITE + "#person"},
        "inLanguage": "en",
        "potentialAction": {
            "@type": "SearchAction",
            "target": SITE + "workbench.html?q={search_term_string}",
            "query-input": "required name=search_term_string",
        },
    })
    if service: g.append(_ld_service())
    g += [_ld_article(a) for a in articles]
    g += [_ld_software(sw) for sw in software]
    return '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + "</script>"


import hashlib


def v(path):
    """Version query from LF-normalized content, so Windows and Linux CI produce identical hashes."""
    raw = (ROOT / path).read_bytes()
    if str(path).endswith((".css", ".js", ".json", ".svg", ".html", ".xml", ".txt")):
        raw = raw.replace(b"\r\n", b"\n")
    return hashlib.md5(raw).hexdigest()[:8]


def head(*, title, description, path, prefix="", og_image=OG_DEFAULT, noindex=False, extra=""):
    canonical = SITE + ("" if path == "index.html" else path)
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    idx_ver = f"?v={v('assets/v3/search-index.json')}" if (ROOT / "assets/v3/search-index.json").exists() else ""
    og_ver = f"?v={v(og_image)}" if (ROOT / og_image).exists() else ""
    fav_ver = f"?v={v('assets/favicon.svg')}" if (ROOT / "assets/favicon.svg").exists() else ""
    touch_ver = f"?v={v('assets/apple-touch-icon.png')}" if (ROOT / "assets/apple-touch-icon.png").exists() else ""
    return f"""<!doctype html>
<html lang="en" data-root-prefix="{prefix}" data-search-index="{prefix}assets/v3/search-index.json{idx_ver}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{e(NAME)}">
  {robots}
  <meta name="theme-color" content="#070606">
  <meta name="color-scheme" content="dark light">
  <script>try{{var t=localStorage.getItem("theme")||"dark";document.documentElement.dataset.theme=t}}catch(e){{}}</script>
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{e(NAME)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}{og_image}{og_ver}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(title)}">
  <meta property="og:locale" content="en_GB">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{SITE}{og_image}{og_ver}">{ME_LINKS}
  <link rel="icon" href="{prefix}assets/favicon.svg{fav_ver}" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{prefix}assets/apple-touch-icon.png{touch_ver}">
  <link rel="preload" href="{prefix}assets/fonts/lm-roman-10.woff" as="font" type="font/woff" crossorigin>
  <link rel="preload" href="{prefix}assets/fonts/crimson-pro.woff" as="font" type="font/woff" crossorigin>
  <link rel="preload" href="{prefix}assets/v3/site.css?v={v('assets/v3/site.css')}" as="style">
  <link rel="preload" href="{prefix}assets/v3/cinema.css?v={v('assets/v3/cinema.css')}" as="style">
  <link rel="stylesheet" href="{prefix}assets/v3/site.css?v={v('assets/v3/site.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/kinetics.css?v={v('assets/v3/kinetics.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/upgrades.css?v={v('assets/v3/upgrades.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/cinema.css?v={v('assets/v3/cinema.css')}">
  <script defer src="{prefix}assets/v3/site.js?v={v('assets/v3/site.js')}"></script>
  <script defer src="{prefix}assets/v3/kinetics.js?v={v('assets/v3/kinetics.js')}"></script>
  <script defer src="{prefix}assets/v3/command-palette.js?v={v('assets/v3/command-palette.js')}"></script>
  <script defer src="{prefix}assets/v3/inspire.js?v={v('assets/v3/inspire.js')}"></script>{extra}
</head>"""


def header(active, prefix="", transparent=False):
    items = []
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{prefix}{href}"{cur}>{label}</a></li>')
    cta_cur = ' aria-current="page"' if active == "contact" else ""
    items.append('<li class="cmd-trigger-item nav-util-start"><button class="cmd-trigger" type="button" data-open-cmdk aria-label="Search site, papers, and solvers (Command K)"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><kbd>⌘K</kbd></button></li>')
    items.append('<li class="theme-item"><button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch between light and dark theme">'
                 '<svg class="sun" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="3"/><path d="M8 1v1.6M8 13.4V15M1 8h1.6M13.4 8H15M3 3l1.1 1.1M11.9 11.9 13 13M3 13l1.1-1.1M11.9 4.1 13 3"/></svg>'
                 '<svg class="moon" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.5 9.6A5.6 5.6 0 0 1 6.4 2.5a5.6 5.6 0 1 0 7.1 7.1z"/></svg></button></li>')
    items.append(f'<li class="nav-cta-item"><a class="btn btn-primary nav-cta" href="{prefix}contact.html"{cta_cur}>Contact</a></li>')
    t = " data-transparent" if transparent else ""
    return f"""
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header"{t}>
    <div class="wrap">
      <a class="site-name" href="{prefix}index.html">{e(NAME)}</a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><i aria-hidden="true"></i><span>Menu</span></button>
      <nav class="site-nav" id="site-nav" aria-label="Main">
        <ul>{''.join(items)}</ul>
      </nav>
    </div>
  </header>"""


def footer(prefix=""):
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    core_pages = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in [
        ("All Research & Publications", "research.html"),
        ("Periastra Labs", "lab.html"),
        ("Technical Essays", "essays.html"),
        ("About", "about.html"),
        ("Daily Research Notes", "research-notes.html"),
        ("Contact & Advisory", "contact.html"),
        ("PI & Client Dossier", "private.html"),
        ("Operations OS (Private)", "os.html"),
    ])
    lab_modules = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in [
        ("Periastra Studio (Live 3D IDE)", "studio.html"),
        (f"Offline Workbench ({workbench_tool_count()} tools)", "workbench.html"),
        ("Technical Verification Dossier", "diligence.html"),
        ("Periastra CoolOps AI-DC", "coolops.html"),
        ("Periastra Guard &amp; LawBench", "lawbench.html"),
        ("Cryo-TPMS CFD × PC-UFNO", "quantum-cfd-ml.html"),
        ("HELIX-FCI Fusion MHD", "fusion-mhd-ml.html"),
        ("Quantum Worlds (QM → QG)", "quantum-worlds.html"),
    ])
    return f"""
  <footer class="site-footer" id="contact">
    <div class="wrap top">
      <div class="footer-lead">
        <h2>{e(NAME)}</h2>
        <a class="email" href="mailto:{EMAIL}">{EMAIL}</a>
      </div>
      <div><h3>Navigation</h3><ul>{core_pages}</ul></div>
      <div><h3>Periastra Labs</h3><ul>{lab_modules}</ul></div>
      <div><h3>Profiles</h3><ul>{links}</ul></div>
    </div>
    <div class="wrap bottom">
      <span>© {YEAR} {e(NAME)} · Florence, Italy</span>
      <span class="footer-small"><a href="{prefix}privacy.html">Privacy</a><a class="os-lock-pill" href="{prefix}os.html">Private OS</a></span>
    </div>
  </footer>
</body>
</html>
"""


def page(path, body, *, title, description, active=None, transparent=False, noindex=False, og_image=None, extra=""):
    prefix = "../" if "/" in path else ""
    kw = {"og_image": og_image} if og_image else {}
    if path.startswith("workbench/"):
        extra = (
            extra
            + f'\n  <link rel="stylesheet" href="{prefix}assets/v3/workbench-pro.css?v={v("assets/v3/workbench-pro.css")}">'
            + f'\n  <script defer src="{prefix}assets/v3/workbench-pro.js?v={v("assets/v3/workbench-pro.js")}"></script>'
        )
    out = head(title=title, description=description, path=path, prefix=prefix, noindex=noindex, extra=extra, **kw)
    out += header(active, prefix, transparent) + "\n  <main id=\"main\">" + body + "\n  </main>" + footer(prefix)
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(out, "utf8", newline="\n")
    BUILT.append((path, noindex))


BUILT = []


# ---------------------------------------------------------------- shared blocks
M = profile["metrics"]
N_PAPERS = len(pubs["articles"]) + len(pubs["preprints"])
OUTPUTS = M.get("papers_display", "15+")
FIELD_LABEL = {"engineering": "Engineering and simulation", "data": "Data, inference and machine learning", "theory": "Theory and modelling"}


def metrics_band(cls=""):
    tiles = [
        (M.get("papers_display", "15+"), "Peer-reviewed publications & preprints", ""),
        (M["citations_display"], "Citations (Google Scholar & INSPIRE-HEP)", ""),
        (M["projects_display"], "Research & engineering projects", ""),
        (M.get("funding_eur", "~€26k"), "Competitive research fellowships & grants", ""),
    ]
    items = "".join(f'<div><dt>{e(l)}<span class="sr-only">: </span></dt> <dd{a}>{e(v)}</dd></div>' for v, l, a in tiles)
    return f'<dl class="metrics {cls}" aria-label="Verified record in numbers">{items}</dl>'


def results_list(p, cls="results"):
    if not p.get("results"):
        return ""
    items = "".join(f'<div><dt>{e(lbl)}<span class="sr-only">: </span></dt> <dd>{e(val)}</dd></div>' for val, lbl in p["results"])
    return f'<dl class="{cls}">{items}</dl>'


def work_card(p, prefix=""):
    top = p["results"][0] if p.get("results") else None
    metric = f'<p class="card-metric"><span class="card-metric-val">{e(top[0])}</span> <span class="card-metric-lbl">{e(top[1])}</span></p>' if top else ""
    takeaway = f'<p class="card-takeaway">{e(p["headline"])}</p>' if p.get("headline") else ""
    return f"""<li class="work-card"><a href="{project_href(p['slug'], prefix)}">
      <p class="card-kind">{e(FIELD_LABEL.get(p.get('kind'), ''))}</p>
      {metric}
      <h3>{e(p['title'])}</h3>
      {takeaway}
      <p class="card-org">{e(p.get('institution') or p.get('role') or '')}</p>
    </a></li>"""


def engagement_trust_strip(prefix=""):
    return f"""
    <aside class="trust-sla-strip" aria-label="Engagement SLA, confidentiality and IP ownership">
      <div class="trust-sla-items">
        <span><strong>Florence (CET / UTC+1)</strong> · EU &amp; US East overlap</span>
        <span><strong>&lt;1 Working Day</strong> · Direct technical response</span>
        <span><strong>Mutual NDA</strong> · Signed prior to CAD or telemetry</span>
        <span><strong>100% Client IP</strong> · Full Git &amp; solver ownership</span>
      </div>
      <div class="actions" style="margin-top:0">
        <a class="btn btn-primary" href="{prefix}services.html#architecture-matrix">Compare Stack &amp; Sprints →</a>
        <a class="btn" href="{prefix}contact.html?preset=audit#inquire">Scope Brief</a>
      </div>
    </aside>"""


def cta_band(title="Start a project", text="Simulation studies, Bayesian modelling, scientific machine learning and research collaborations.", prefix=""):
    return f"""
    <section class="cta-band" aria-labelledby="cta-h">
      <div class="wrap">
        <h2 id="cta-h">{e(title)}</h2>
        <p>{e(text)}</p>
        <div class="actions"><a class="btn btn-primary" href="{prefix}contact.html#inquire">Describe your project</a><button class="btn" type="button" data-copy="{EMAIL}">Copy email</button></div>
      </div>
    </section>"""



# ---------------------------------------------------------------- references
def authors(lst):
    if not lst:
        return ""
    return ", ".join("<b>S. K. Singh</b>" if a == "me" else e(a) for a in lst)


def ref_links(p):
    out = []
    if p.get("arxiv"):
        out.append(f'<a href="https://arxiv.org/abs/{p["arxiv"]}">arXiv:{p["arxiv"]}</a>')
    if p.get("doi"):
        out.append(f'<a href="https://doi.org/{p["doi"]}">DOI</a>')
    if p.get("url"):
        out.append(f'<a href="{e(p["url"])}">Journal page</a>')
    if p.get("inspire") and not (p.get("doi") or p.get("arxiv")):
        out.append('<a href="https://inspirehep.net/authors/2052015">INSPIRE-HEP</a>')
    return out


def _bibtex_for(p):
    key = f"Singh{p.get('year', '2026')}_{p.get('id', 'paper').replace('-', '_')}"
    auths = " and ".join("Swapnil Kumar Singh" if a == "me" else a for a in p.get("authors", ["me"]) if a != "et al.")
    lines = [f"@article{{{key},", f"  author = {{{auths}}},", f"  title = {{{p['title']}}},", f"  year = {{{p.get('year', '')}}},"]
    if p.get("venue"): lines.append(f"  journal = {{{p['venue']}}},")
    if p.get("volume"): lines.append(f"  volume = {{{p['volume']}}},")
    if p.get("pages"): lines.append(f"  pages = {{{p['pages']}}},")
    if p.get("doi"): lines.append(f"  doi = {{{p['doi']}}},")
    if p.get("arxiv"): lines.append(f"  eprint = {{{p['arxiv']}}},")
    lines.append("}")
    return "\n".join(lines)


def _plain_takeaway(p):
    if p.get("plain"):
        return p["plain"]
    t = p["title"].lower()
    if "kähler" in t or "kahler" in t:
        return "Derives the critical anti-D3 brane tension where compact string vacua lose stability and single-field effective theory breaks down."
    if "inflation" in t or "attractor" in t:
        return "Tests early-universe inflationary potentials directly against ACT DR6 and DESI DR2 cosmological datasets."
    if "little red dots" in t or "jwst" in t:
        return "Measures the completeness-corrected abundance and redshift distribution of high-redshift JWST compact sources."
    if "recollapse" in t or "dark energy" in t or "no-scale" in t:
        return "Forecasts whether dynamical dark energy consistent with DESI BAO leads to future cosmic turnaround and recollapse."
    if "hubble" in t or "supernov" in t or "tomography" in t:
        return "Tests whether the inferred Hubble expansion rate drifts systematically with redshift across 3,714 Type Ia supernovae."
    if "wave" in t or "fuzzy" in t or "dark matter" in t:
        return "Quantifies how ultralight bosonic dark matter suppresses early dwarf-galaxy formation and derives deep-survey exclusion bounds."
    if "phase" in t or "gup" in t or "deformed" in t:
        return "Establishes covariant quantum phase-space deformations preserving gauge and Lorentz consistency."
    if "bounce" in t or "primordial black" in t or "gravitational wave" in t:
        return "Computes primordial black hole formation and scalar-induced gravitational-wave spectra in non-singular bounce cosmologies."
    if "frb" in t or "lensing" in t:
        return "Uses gravitationally lensed fast radio bursts as cosmological distance and dark-matter probes."
    return f"Analytical and numerical study published in {p.get('venue') or 'theoretical physics and cosmology'} ({p.get('year', '2026')})."


def ref(p, prefix="", show_tools=False):
    a = authors(p.get("authors"))
    title = e(p["title"])
    href = (f"https://arxiv.org/abs/{p['arxiv']}" if p.get("arxiv") else f"https://doi.org/{p['doi']}" if p.get("doi") else p.get("url"))
    if href:
        title = f'<a href="{e(href)}">{title}</a>'
    venue = []
    if p.get("venue"):
        v = f'<i>{e(p["venue"])}</i>'
        if p.get("volume"):
            v += f' {e(p["volume"])}'
        if p.get("pages"):
            v += f', {e(p["pages"])}'
        v += f' ({e(p["year"])})'
        venue.append(v)
    elif p.get("year"):
        venue.append(f'arXiv preprint ({e(p["year"])})')
    if p.get("status"):
        venue.append(f'<span class="status">{e(p["status"])}</span>')
    venue += ref_links(p)
    if p.get("lab"):
        venue.append(f'<a href="{prefix}lab.html#kahler">Interactive model</a>')
    if show_tools:
        venue.append(f'<button type="button" class="pub-bib-btn" data-copy-bib="{e(_bibtex_for(p))}">Copy BibTeX</button>')
    keys = " ".join(x for x in [p.get("arxiv", ""), p.get("doi", "").lower()] if x)
    cites = f'<span class="cites" data-cites="{e(keys)}" hidden></span>' if keys else ""
    a_html = f'<span class="a">{a}</span>' if a else ""
    plain_html = f'<span class="pub-plain" data-pub-plain hidden>{e(_plain_takeaway(p))}</span>' if show_tools else ""
    solo = "1" if p.get("authors") == ["me"] else "0"
    return f'<li class="ref" data-solo="{solo}"><div><span class="t">{title}</span>{a_html}<span class="v">{"".join(f"<span>{x}</span>" for x in venue)}{cites}</span>{plain_html}</div></li>'


def constellation_block():
    return """
    <div class="const-wrap" data-constellation hidden>
      <div class="const-bar">
        <div class="chips" style="margin:0" role="group" aria-label="Highlight unifying mathematical engine">
          <button type="button" class="chip" data-const-engine="all" aria-pressed="true">All 5 Engines</button>
          <button type="button" class="chip" data-const-engine="conservation" aria-pressed="false">Exact Conservation FVM</button>
          <button type="button" class="chip" data-const-engine="operators" aria-pressed="false">POD &amp; Neural Operators</button>
          <button type="button" class="chip" data-const-engine="bayesian" aria-pressed="false">Bayesian MCMC &amp; UQ</button>
          <button type="button" class="chip" data-const-engine="stability" aria-pressed="false">Stability Walls &amp; RG</button>
          <button type="button" class="chip" data-const-engine="geometry" aria-pressed="false">Relativistic &amp; Quantum Geometry</button>
        </div>
      </div>
      <div class="const-stage">
        <canvas data-const-canvas width="960" height="420" role="img" aria-label="Interactive knowledge constellation connecting theoretical physics papers and engineering solvers by shared mathematical engines"></canvas>
      </div>
      <div class="const-detail" data-const-detail>
        <span>Hover or click any node to see how <strong>5 shared mathematical engines</strong> unite theoretical physics and production engineering.</span>
      </div>
    </div>"""


def build_search_index():
    idx = [
        {"group": "Periastra Labs", "title": "Periastra Studio — Live 3D Float64 Multiphysics IDE", "sub": "Zero-upload live 3D hardware-coupled multiphysics IDE with split-curtain comparison, fault injection & WebCrypto SHA-256 receipts (GB200, HBM4, HTS Quench, EV 4C)", "tag": "Studio", "href": "studio.html", "keywords": "periastra studio live 3d ide multiphysics float64 diff field gb200 hbm4 quench ev battery"},
        {"group": "Engineering Tools", "title": "Offline Engineering Tools Workbench", "sub": "Zero-upload browser-native float64 calculators & analyzers: Roache CFD GCI, OpenFOAM, BMS conservation diagnostics & SciML verifiers", "tag": "Tools", "href": "workbench.html", "keywords": "workbench engineering tools calculators offline client side cfd openfoam bms"},
        {"group": "Engineering Tools", "title": "Adjoint topology optimisation of a cold plate", "sub": "2D Darcy-Brinkman CHT PDE + Helmholtz density filter + smooth Heaviside projection with chain-rule reverse-mode adjoint sensitivities", "tag": "Tool", "href": "workbench/adjoint-coldplate-topo.html", "keywords": "adjoint topology optimization helmholtz filter heaviside projection differentiable cfd cold plate darcy brinkman microchannel svg"},
        {"group": "Engineering Tools", "title": "1D Hartmann MHD liquid-metal duct flow", "sub": "FVM coupled velocity and induced magnetic field for finite wall conductance ratio c_w, Hartmann profile and Poiseuille limit", "tag": "Tool", "href": "workbench/hartmann-mhd.html", "keywords": "hartmann mhd liquid metal duct fusion magnetohydrodynamics wall conductance fvm poiseuille"},
        {"group": "Engineering Tools", "title": "Scalar-induced gravitational waves and PBHs", "sub": "Float64 Kohri-Terada radiation-era transfer kernel computing Omega_GW(f), resonant peak f_res, PBH mass fraction f(M) & PTA/LISA curves", "tag": "Tool", "href": "workbench/pbh-sigw.html", "keywords": "scalar induced gravitational waves sigw pbh primordial black holes kohri terada pta lisa cosmology power spectrum"},
        {"group": "Engineering Tools", "title": "Kerr black hole shadow raytracer", "sub": "Float64 RK4 Boyer-Lindquist null geodesics, Page-Thorne (1974) thin-disk flux, Cunningham redshift g, Bardeen shadow curve & EHT fringes", "tag": "Tool", "href": "workbench/kerr-shadow-raytracer.html", "keywords": "kerr black hole geodesic raytracer general relativity page thorne cunningham bardeen shadow eht photon ring m87 sgra"},
        {"group": "Engineering Tools", "title": "Hamiltonian Monte Carlo leapfrog sampler", "sub": "Time-reversible leapfrog HMC vs Random-Walk Metropolis on correlated Gaussian, Rosenbrock, and funnel posteriors with ESS and split-Rhat", "tag": "Tool", "href": "workbench/hmc-leapfrog.html", "keywords": "hamiltonian monte carlo hmc leapfrog mcmc symplectic bayesian rosenbrock funnel ess rhat"},
        {"group": "Engineering Tools", "title": "2D lid-driven cavity Navier-Stokes solver", "sub": "Staggered MAC projection solver with 2D DCT-II Neumann pressure solve (||div u||_inf < 1e-10), streamlines & Ghia (1982) benchmark", "tag": "Tool", "href": "workbench/navier-stokes-cavity.html", "keywords": "navier stokes lid driven cavity cfd mac projection dct poisson ghia 1982 incompressible vorticity streamlines"},
        {"group": "Engineering Tools", "title": "Two-phase microchannel flow boiling and CHF", "sub": "Lockhart-Martinelli pressure drop, Chen/Kandlikar boiling HTC, equilibrium quality & Katto-Ohno (1984) critical heat flux", "tag": "Tool", "href": "workbench/two-phase-chf.html", "keywords": "two phase microchannel flow boiling chf critical heat flux lockhart martinelli kandlikar chen katto ohno r134a hfe7100"},
        {"group": "Engineering Tools", "title": "HBM4 saddle-node thermal bifurcation solver", "sub": "Keller pseudo-arclength S-curve continuation through det(J)=0, IFT fold sensitivities dQ_crit/dR_TSV & 3D TSV cutaway", "tag": "Tool", "href": "workbench/hbm4-bifurcation-lab.html", "keywords": "hbm4 32hi bifurcation saddle node keller pseudo arclength implicit function theorem ift fold sensitivity tsv runaway"},
        {"group": "Engineering Tools", "title": "Roache 3-Grid CFD GCI & ASME V&V 20 LaTeX Generator", "sub": "Exact nonlinear fixed-point GCI solver (r21 != r32), Richardson continuum extrapolation, plot & publication LaTeX table", "tag": "Tool", "href": "workbench/cfd-gci.html", "keywords": "roache gci cfd mesh independence asme vv20 richardson extrapolation latex celik calculator"},
        {"group": "Engineering Tools", "title": "OpenFOAM Residual & Convergence Log Analyzer", "sub": "Local browser parser for log.simpleFoam & chtMultiRegionFoam: residual plot, oscillation detector, fvSolution fixes & SVG/JSON export", "tag": "Tool", "href": "workbench/openfoam-log.html", "keywords": "openfoam log analyzer residual simplefoam pimplefoam chtmultiregionfoam fvsolution convergence svg json"},
        {"group": "Engineering Tools", "title": "OpenFOAM chtMultiRegionFoam Cold-Plate ZIP Generator", "sub": "Zero-upload float64 thermophysics calculator & pure-JS PKZIP builder generating a runnable 9-file OpenFOAM CHT case", "tag": "Tool", "href": "workbench/openfoam-generator.html", "keywords": "openfoam case generator zip chtmultiregionfoam blockmeshdict fvschemes fvsolution cold plate pg25 water"},
        {"group": "Engineering Tools", "title": "BMS & Liquid-Cooling First-Law Conservation & Fouling Diagnostics", "sub": "Client-side CSV diagnostic tool for PG25 First-Law closure, swapped RTDs, frozen sensors, flow loss, biofouling RUL & SHA-256 report", "tag": "Tool", "href": "workbench/bms-auditor.html", "keywords": "bms auditor liquid cooling telemetry csv first law fouling rul swapped rtd stuck sensor dew point coolops"},
        {"group": "Engineering Tools", "title": "Microchannel Cold-Plate Designer + Parametric 2D CAD SVG", "sub": "Shah–London Nu/Po, fin efficiency η_f, Tuckerman–Pease benchmark, junction R_th waterfall & live 2D CAD SVG export", "tag": "Tool", "href": "workbench/coldplate-designer.html", "keywords": "microchannel cold plate designer shah london nusselt fin efficiency tuckerman pease thermal resistance svg cad"},
        {"group": "Engineering Tools", "title": "AI Data-Center Liquid-Cooling & N+1 Sizer", "sub": "Shareable-URL GB200/GB300/MI355X/H200 pod sizer: CDU flow, ASHRAE dew floor, 180s N+1 pump-trip transient, free-cooling & pPUE", "tag": "Tool", "href": "workbench/dlc-sizer.html", "keywords": "ai datacenter liquid cooling sizer gb200 gb300 mi355x cdu flow ashrae dew point n+1 ppue tco free cooling"},
        {"group": "Engineering Tools", "title": "RLVR Reward-Hacking Stress-Tester & GRPOTrainer Builder", "sub": "8-exploit red-team simulator comparing naive scalar graders vs. 5-gate Physical IPT (0/190 HackBench) + TRL GRPO & Prime codegen", "tag": "Tool", "href": "workbench/rlvr-auditor.html", "keywords": "rlvr reward hacking auditor grpo trl prime intellect verifiers ipt hackbench post-training"},
        {"group": "Engineering Tools", "title": "Neural PDE / PINN Conservation & Divergence Inspector", "sub": "Local 2D field inspector computing First-Law leak, MAC ||∇·u||_∞, Dykstra + Helmholtz-Hodge Π_FVM projection & 3-up diff heatmap", "tag": "Tool", "href": "workbench/pinn-checker.html", "keywords": "pinn neural pde conservation divergence inspector mac dykstra projection fvm guard heatmap"},
        {"group": "Engineering Tools", "title": "Neural PDE OOD and FVM projection", "sub": "In-browser trained RBF neural PDE surrogate tested in-distribution and out-of-distribution before and after orthogonal macro-volume FVM projection", "tag": "Tool", "href": "workbench/neural-pde-ood.html", "keywords": "neural pde ood out of distribution fvm conservation projection pythagorean conformal surrogate rbf"},
        {"group": "Engineering Tools", "title": "Split-Conformal Uncertainty & OOD Coverage Calibrator", "sub": "Local residuals CSV calibrator: Vovk/Lei quantiles q_{1-α}, empirical coverage curve, KS OOD shift alerts & LaTeX table", "tag": "Tool", "href": "workbench/conformal-calibrator.html", "keywords": "split conformal uncertainty quantification uq ood shift ks test coverage calibration latex"},
        {"group": "Engineering Tools", "title": "16-Hi / 32-Hi HBM4 Coupled Thermal Runaway Solver", "sub": "Arrhenius leakage + JEDEC 2^(ΔT/10) refresh continuation solver pinpointing exact Saddle-Node Fold Q_crit & tier gradients", "tag": "Tool", "href": "workbench/hbm4-thermal.html", "keywords": "hbm4 32hi 16hi thermal runaway arrhenius jedec refresh saddle node fold continuation dram tsv"},
        {"group": "Engineering Tools", "title": "20 T REBCO HTS Magnet Quench & MIITS Simulator", "sub": "Float64 RK4 cryogenic quench integrator with NIST copper magnetoresistance, Debye heat capacity, dump circuit & CSV export", "tag": "Tool", "href": "workbench/hts-quench.html", "keywords": "hts rebco fusion magnet quench miits hotspot cryogenic rk4 dump resistor rrr tokamak"},
        {"group": "Engineering Tools", "title": "ASHRAE W1–W5 Psychrometric & Free-Cooling Envelope Explorer", "sub": "Interactive float64 psychrometric chart with ASHRAE A1 polygon, W17–W45 dew floor, Stull wet-bulb & 6-hub climate overlay", "tag": "Tool", "href": "workbench/psychrometric-chart.html", "keywords": "ashrae psychrometric chart w1 w5 dew point wet bulb humidity ratio enthalpy free cooling datacenter"},
        {"group": "Engineering Tools", "title": "Cold-plate thermal-hydraulic Pareto optimiser", "sub": "288-geometry multi-objective sweep extracting non-dominated R_th vs. hydraulic pumping power Pareto front & knee point", "tag": "Tool", "href": "workbench/coldplate-pareto.html", "keywords": "cold plate pareto optimizer microchannel thermal resistance pumping power multiobjective knee csv"},
        {"group": "Engineering Tools", "title": "Bayesian MCMC Split-R̂ & Effective Sample Size Diagnostics", "sub": "Client-side multi-chain CSV diagnostic tool computing Vehtari/Gelman split-R̂, Geyer IPS ESS, MCSE, trace & ACF plots + LaTeX table", "tag": "Tool", "href": "workbench/mcmc-diagnostics.html", "keywords": "bayesian mcmc gelman rubin split rhat ess effective sample size mcse acf posterior pymc stan cosmology"},
        {"group": "Engineering Tools", "title": "Cosmological tensions and FLRW distance explorer", "sub": "Flat w0-wa FLRW distance calculator and 4D Metropolis-Hastings posterior explorer for H0, S8, and w0-wa tensions", "tag": "Tool", "href": "workbench/cosmo-tensions.html", "keywords": "cosmology tensions h0 s8 w0 wa flrw luminosity distance angular diameter metropolis hastings mcmc planck shoes desi"},
        {"group": "Engineering Tools", "title": "Liquid-Cooling Manifold & Pipe Network Hydraulic Solver", "sub": "Colebrook–White Darcy–Weisbach parallel rack header solver (U vs Z): flow maldistribution %, starvation alerts & CSV export", "tag": "Tool", "href": "workbench/pipe-network-dp.html", "keywords": "manifold hydraulic solver pipe network colebrook white darcy weisbach maldistribution balancing u header z header"},
        {"group": "Engineering Tools", "title": "Global AI Data-Center PUE, WUE & Carbon TCO Comparator", "sub": "8-hub 5-yr TCO, PUE, WUE & Scope 2 carbon comparison between air chillers and direct liquid cooling with Print/PDF spec", "tag": "Tool", "href": "workbench/pue-water-tco.html", "keywords": "pue wue carbon tco datacenter liquid cooling air cooled savings global hubs roi"},
        {"group": "Engineering Tools", "title": "Cooling-Loop Surge Tank & 180 s Buffer Vessel Sizer", "sub": "Transient enthalpy capacity sizer for PG25/Water 60–300 s chiller ride-through under N+1/2N topologies, ASME geometry & coast-down ODE", "tag": "Tool", "href": "workbench/buffer-tank-sizer.html", "keywords": "buffer tank surge vessel sizer 180s ride through chiller outage pg25 water n+1 2n asme expansion slab load"},
        {"group": "Engineering Tools", "title": "Brazed-Plate CDU Heat Exchanger ε–NTU & Fouling Solver", "sub": "Exact counter-flow Kays–London ε–NTU and LMTD solver computing axial T(x/L) profiles, fouling degradation R_f, LaTeX table & SHA-256 certificate", "tag": "Tool", "href": "workbench/cdu-hx-ntu.html", "keywords": "cdu heat exchanger bphe brazed plate ntu lmtd counter flow fouling resistance approach temperature latex"},
        {"group": "Engineering Tools", "title": "Centrifugal CDU Pump Curve, Affinity-Law VFD & Cavitation NPSH Solver", "sub": "Parallel pump-system intersection, Hydraulic Institute affinity laws (Q∝N, H∝N², P∝N³), VFD vs. valve power savings, and NPSH_a − NPSH_r cavitation margin", "tag": "Tool", "href": "workbench/pump-curve-vfd.html", "keywords": "centrifugal pump curve vfd affinity laws npsh cavitation suction margin cdu parallel hydraulics"},
        {"group": "Engineering Tools", "title": "GPU Die-to-Coolant Thermal Resistance Stack-Up & 3D Laplace Spreading Solver", "sub": "Exact 3D Fourier-cosine separation-of-variables spreading + TIM1/IHS/TIM2 voiding + QMC P95/P99 junction envelope, LaTeX & SHA-256", "tag": "Tool", "href": "workbench/thermal-tim-stackup.html", "keywords": "gpu thermal resistance stackup tim voiding 3d laplace spreading lee song au direct die ihs lid monte carlo"},
        {"group": "Engineering Tools", "title": "Crank–Nicolson vs. Explicit FTCS Stability & Von Neumann Spectral Solver", "sub": "Parabolic diffusion solver comparing Crank–Nicolson, Backward Euler, and Explicit FTCS against exact Fourier series with |G(κΔx)| curves", "tag": "Tool", "href": "workbench/heat-equation-cn.html", "keywords": "crank nicolson ftcs heat equation von neumann stability amplification factor fourier number thomas tridiagonal"},
        {"group": "Engineering Tools", "title": "1D Convection–Diffusion Finite-Volume Peclet Number & TVD Limiter Laboratory", "sub": "Exact Patankar profile vs. CDS, UDS, Hybrid, and TVD van-Leer/Minmod/Superbee MUSCL schemes across cell Peclet Pe_Δ with flux closure", "tag": "Tool", "href": "workbench/fvm-upwind-peclet.html", "keywords": "finite volume fvm peclet number upwind central differencing tvd van leer minmod superbee scarborough patankar"},
        {"group": "Engineering Tools", "title": "1D Neumann–Stefan Solid–Liquid Phase-Change Moving-Boundary PCM Solver", "sub": "Exact two-phase Neumann–Stefan analytical moving-front solution paired with First-Law FVM enthalpy integration for PCM buffering", "tag": "Tool", "href": "workbench/stefan-phase-change.html", "keywords": "stefan neumann phase change melting moving boundary pcm paraffin gallium enthalpy fvm latent heat"},
        {"group": "Engineering Tools", "title": "Churchill–Chu & Elenbaas Natural Convection Cavity & Fin-Array Solver", "sub": "Rayleigh–Prandtl–Nusselt vertical plate, Bar-Cohen–Rohsenow Elenbaas fin-spacing S_opt, and MacGregor–Emery enclosure cavity solver", "tag": "Tool", "href": "workbench/natural-convection-ra.html", "keywords": "natural convection churchill chu elenbaas rayleigh nusselt fin spacing bar cohen rohsenow cavity enclosure"},
        {"group": "Engineering Tools", "title": "Incompressible D2Q9 BGK/TRT Poiseuille & Knudsen Slip Laboratory", "sub": "Lattice-Boltzmann D2Q9 Guo-forced microchannel comparing BGK vs. TRT (Λ=3/16) and Maxwell slip against exact Cf·Re = 24 theory", "tag": "Tool", "href": "workbench/lbm-poiseuille-d2q9.html", "keywords": "lattice boltzmann lbm d2q9 bgk trt poiseuille knudsen slip microchannel guo forcing kinetic cfd"},
        {"group": "Engineering Tools", "title": "1D Split-Operator Fourier Schrödinger Wavepacket & Tunneling Lab", "sub": "Unitary Strang-split FFT quantum propagator verifying barrier tunneling, double-barrier resonance, Eckart sech^2 scattering & Glauber states", "tag": "Tool", "href": "workbench/schrodinger-splitstep.html", "keywords": "schrodinger wavepacket split operator fft quantum tunneling double barrier eckart harmonic oscillator ehrenfest unitarity"},
        {"group": "Engineering Tools", "title": "1D Euler Compressible Gas Dynamics Riemann & Sod Shock-Tube Solver", "sub": "Exact Newton-Raphson Rankine-Hugoniot Riemann solver paired with MUSCL-HLLC (van Leer) and Rusanov FVM integrators", "tag": "Tool", "href": "workbench/shock-tube-sod.html", "keywords": "euler compressible gas dynamics riemann sod shock tube hllc rusanov muscl rarefaction contact discontinuity"},
        {"group": "Engineering Tools", "title": "1D Fourth-Order Hermite Finite-Element Euler–Bernoulli Beam & Buckling Solver", "sub": "Cholesky C1 Hermite cubic FEM static deflection, bending moment, shear force & symmetric Jacobi Euler buckling eigenmodes", "tag": "Tool", "href": "workbench/fem-euler-bernoulli.html", "keywords": "fem finite element hermite euler bernoulli beam deflection buckling eigenmode bending moment shear cantilever"},
        {"group": "Engineering Tools", "title": "EV 21700 4C Fast-Charge & Arrhenius SEI Runaway Simulator", "sub": "Coupled ECM R0(T) + First-Law cell heat balance + Hatchard Arrhenius SEI decomposition ODE with thermal derating & CSV export", "tag": "Tool", "href": "workbench/ev-4c-runaway.html", "keywords": "ev battery 21700 4c fast charge ecm arrhenius sei thermal runaway derating lithium ion"},
        {"group": "Engineering Tools", "title": "Multi-Orbit Symplectic vs. Euler / RK4 Kepler Propagator", "sub": "Störmer–Verlet Symplectic vs. Explicit Euler & RK4 across eccentric orbits: exact < 1e-14 angular momentum & bounded energy", "tag": "Tool", "href": "workbench/kepler-symplectic.html", "keywords": "kepler symplectic orbital propagator verlet rk4 euler hamiltonian energy drift angular momentum aerospace"},
        {"group": "Core Pages", "title": "Technical Dossier & Cryptographic Verification Suite", "sub": "Single executive URL uniting CoolOps, PNN, RLVR & Guard with live WebCrypto SHA-256 receipt verifier and direct NDA or pilot initiation", "tag": "Executive", "href": "diligence.html", "keywords": "due diligence investor executive verifier sha256 receipt coolops pnn rlvr guard nda"},
        {"group": "Periastra Labs", "title": "Why Periastra? — Certified Multi-Physics ROI, Live Proof & Comparison", "sub": "Interactive 4-platform ROI workbench, legacy vs Gen-3 comparison matrix, and 223/223 verified commissioning proof ledger", "tag": "ROI & Proof", "href": "why-periastra.html", "keywords": "why periastra roi tco comparison commissioning fat bacnet modbus ngspice prager synge peak week water waste heat"},
        {"group": "Periastra Labs", "title": "Why Periastra CoolOps? — Peak-Week Water, 6-Scenario OT FAT & EED TCO", "sub": "Live 24-hr heatwave water replay, 6/6 Modbus/BACnet/Redfish HIL FAT proof, 0.225 C OpenFOAM MAE, and €378k-€544k/yr 4-stream value", "tag": "Why Buy", "href": "why-coolops.html", "keywords": "why coolops liquid cooling heatwave water bacnet modbus redfish fat openfoam eed waste heat roi"},
        {"group": "Periastra Labs", "title": "Why Periastra TraceProof? — Sub-Second PCB EMI/PDN Proof & ROI", "sub": "Live 30 MHz-1 GHz EMI Auto-Fix (+50 dB), 34 MB 8L Antmicro board in 677 ms, ngspice-47 PDN, causal S-params, and signed PDF report", "tag": "Why Buy", "href": "why-traceproof.html", "keywords": "why traceproof pcb emi pdn respin roi antmicro olimex kicad altium ngspice sparam auto fix"},
        {"group": "Periastra Labs", "title": "Why Periastra PhyX-Verifier v3.0? — Dual-Solver Multiphysics RLVR Proof", "sub": "9/9 reward hackers caught + live Prime Hub v2.0.0 7-tool dual-solver ToolEnv (FDTD vs. 2D Helmholtz, RK4 vs. Implicit CN, SHA-256 certificates)", "tag": "Why Buy", "href": "why-phyx-verifier.html", "keywords": "why phyx verifier rlvr grpo reward hacking 9 worlds dual solver helmholtz adjoint prime intellect hub sha256"},
        {"group": "Periastra Labs", "title": "Why Periastra GridProof? — 345 kV EMT, 343k/s Metal GPU & ngspice Proof", "sub": "Live 300 MW AI load-step 23 Hz damping simulator, 0.0027% ngspice-47 parity, IEEE 118-bus EMT, and Comtrade forensics", "tag": "Why Buy", "href": "why-gridproof.html", "keywords": "why gridproof emt substation 800vdc busway metal gpu ngspice comtrade resonance"},
        {"group": "Periastra Labs", "title": "Periastra TraceProof v3.0 — Local-First PCB EMI, PDN & Gen-3 Physics OS", "sub": "Native C++20 and Apple Metal GPU PCB pre-compliance engine for KiCad 8/9/10 and Altium IPC-2581 with ngspice-47, causal S-parameters, TDR/Eye, and constant-free Prager-Synge certification", "tag": "Flagship", "href": "traceproof.html", "keywords": "periastra traceproof pcb emi pdn ngspice kicad altium ipc2581 sparam tdr eye prager synge gen3 metal"},
        {"group": "Periastra Labs", "title": "Periastra PhyX-Verifier v3.0 — Dual-Solver Multiphysics Adjoint & 9-World RLVR OS", "sub": "Nine dual-solver RLVR worlds + Prime Hub v2.0.0 7-tool ToolEnv (1.74e-10 FDTD adjoint, 2D Helmholtz PDE, 0.0001 V RK4/CN, 4 hidden corners, SHA-256 certificates)", "tag": "Flagship", "href": "phyx-verifier.html", "keywords": "periastra phyx verifier rlvr grpo dual solver anti reward hacking conservation metal gpu prime intellect toolenv helmholtz adjoint"},
        {"group": "Periastra Labs", "title": "Periastra GridProof v7.0 — Grid-to-Silicon EMT & Substation Physics OS", "sub": "Coupled 345 kV IEEE 118-Bus EMT, 800VDC FDTD busway, and AI data center power certification with 343k/s Metal GPU screening and 0.0027 percent ngspice-47 parity", "tag": "Flagship", "href": "gridproof.html", "keywords": "periastra gridproof emt ieee 118 bus 800vdc busway fdtd ngspice substation metal gpu"},
        {"group": "Periastra Labs", "title": f"Periastra CoolOps {COOLOPS_VER} — AI Cluster Liquid Cooling (Pre-Hardware)", "sub": "Pre-hardware simulation prototype (0 overheat hrs across 259 sim facilities), STEP CAD, SIL Modbus-TCP/Redfish & 7-stage terminal roadmap", "tag": "Flagship", "href": "coolops.html", "keywords": f"periastra coolops {COOLOPS_VER} liquid cooling datacenter pg25 modbus redfish sil terminal stage roadmap shadow"},
        {"group": "Periastra Labs", "title": "Periastra PNN — Certified Physics-Neural Networks", "sub": "Differentiable First-Law projection & split-conformal bounds for CFD/FEA surrogates (0/200 false clearances · 7.60e-15 error)", "tag": "Flagship", "href": "pnn.html", "keywords": "periastra pnn certified physics neural network surrogate fvm conformal quench"},
        {"group": "Periastra Labs", "title": "Periastra RLVR — Anti-Gaming Physics Verifiers", "sub": "9 parametrically infinite industrial & physics RLVR environments for TRL GRPO & Prime Intellect (0/190 hack rate)", "tag": "Flagship", "href": "rlvr.html", "keywords": "periastra rlvr grpo trl prime intellect verifiers hackbench ipt reward hacking physics hbm4 battery kepler"},
        {"group": "Periastra Labs", "title": "Periastra Guard & LawBench — Conservation-Law Runtime", "sub": "Double-precision conservation projectors, split-conformal escalation, client CPU timing suite & BYOD verifier (646 FVM runs)", "tag": "Flagship", "href": "lawbench.html", "keywords": "periastra guard lawbench conservation projector ood conformal rlvr physics certificate sha256 byod cpu benchmark"},
        {"group": "Core Pages", "title": "Services & Buyer Architecture Decision Matrix", "sub": "Compare CoolOps, PNN, RLVR, Guard & CFD/FEA sprints by verification standard, deliverables, and pricing tier", "tag": "Advisory", "href": "services.html#architecture-matrix", "keywords": "services advisory consulting compare matrix sprint pricing periastra stack openfoam ansys"},
        {"group": "Core Pages", "title": "Commercial Impact & Quantified Client Case Matrix", "sub": "Verified outcomes across liquid-cooled datacenters, 32-Hi HBM4, fusion MHD, cryogenic CFD, and RLVR post-training", "tag": "Impact", "href": "impact.html", "keywords": "impact commercial roi case matrix profit speedup thermal hbm4 datacenter fusion cryo"},
        {"group": "Core Pages", "title": "Work — 25 Engineering, Data & Theory Case Studies", "sub": "Full archive of wind tunnel, combustion, battery, C++17 FVM digital twin, JWST ML & theoretical physics projects", "tag": "Work", "href": "work.html", "keywords": "work projects case studies engineering aerodynamics combustion battery mcmc astronomy"},
        {"group": "Core Pages", "title": "All Research Work & Publication Ledger", "sub": "All 25 studies across physics, cosmology, astrophysics, engineering & multiphysics + 33 papers and talks", "tag": "Research", "href": "research.html", "keywords": "research all work studies papers publications cosmology engineering multiphysics"},
        {"group": "Core Pages", "title": "Periastra Labs — Six Sub-Company Divisions & Multiphysics HQ", "sub": "Periastra Aether, Vanguard, Atlas, Helios, Meridian & Aurum — certified physics operating systems across six industries", "tag": "Periastra", "href": "lab.html", "keywords": "periastra labs aether vanguard atlas helios meridian aurum divisions sub companies multiphysics"},
        *[
            {
                "group": "Periastra Divisions",
                "title": f"{d['name']} — {d['industry']}",
                "sub": d["summary"],
                "tag": f"Div {d['code']}",
                "href": f"lab.html#div-{d['id']}",
                "keywords": f"periastra {d['id']} {d['short'].lower()} {d['industry'].lower()} " + " ".join(s["name"].lower() for s in d["software"]),
            }
            for d in DIVISIONS
        ],
        {"group": "Core Pages", "title": "About Swapnil Kumar Singh", "sub": "University of Florence physicist & Founder of Periastra Labs: fellowships, grants & technical stack", "tag": "About", "href": "about.html", "keywords": "about bio fellowships teep frsa kothari florence periastra founder"},
        {"group": "Core Pages", "title": "Contact, Collaborations & Preconfigured Technical Briefs", "sub": "Prefilled project scoping templates (CoolOps, PNN, RLVR, Guard, CFD Audit, Research), NDA & 1-day CET response", "tag": "Contact", "href": "contact.html#inquire", "keywords": "contact collaborate advisory audit surrogate nda brief scope hire"},
        {"group": "Scoping Presets", "title": "Scope: CoolOps Stage 3 Lab Rig / Read-Only Shadow Site", "sub": "Prefill read-only shadow telemetry or cold-plate rig validation partnership brief (physical_facility_validated: false)", "tag": "Design Partner", "href": "contact.html?preset=coolops#inquire", "keywords": "scope coolops pilot datacenter shadow telemetry rig modbus redfish liquid cooling"},
        {"group": "Scoping Presets", "title": "Scope: Custom Periastra PNN Surrogate Sprint", "sub": "Prefill 3–6 week First-Law conserved PyTorch/JAX surrogate & solver adapter brief", "tag": "Surrogate", "href": "contact.html?preset=pnn#inquire", "keywords": "scope pnn surrogate sprint pytorch jax openfoam solver adapter"},
        {"group": "Scoping Presets", "title": "Scope: Physics RLVR Verifier Suite", "sub": "Prefill custom anti-gaming 5-gate Physical IPT & TRL GRPO / Prime environment brief", "tag": "RLVR", "href": "contact.html?preset=rlvr#inquire", "keywords": "scope rlvr verifier suite trl grpo prime post-training reward hacking"},
        {"group": "Scoping Presets", "title": "Scope: Periastra Guard Conservation Runtime", "sub": "Prefill 2–4 week MAC curl / enthalpy projector & OOD escalation gate integration brief", "tag": "Guard", "href": "contact.html?preset=guard#inquire", "keywords": "scope guard runtime conservation projection ood gate sha256"},
        {"group": "Scoping Presets", "title": "Scope: CFD, Thermal & FEA Numerical Verification", "sub": "Prefill 1–2 week Richardson GCI mesh convergence, CHT or Bayesian MCMC audit brief", "tag": "Verification", "href": "contact.html?preset=audit#inquire", "keywords": "scope audit cfd fea thermal mesh convergence gci mcmc bayesian openfoam ansys"},
        {"group": "Periastra Labs", "title": "Cold-Plate Conjugate Heat Transfer Digital Twin", "sub": "Live 5-member PyTorch POD surrogate, MCMC fault diagnostics & FVM validation bounds", "tag": "Continuum", "href": "index.html#cold-plate-twin", "keywords": "cold plate thermal twin ood trust gate mcmc validation bounds"},
        {"group": "Periastra Labs", "title": "Cryo-TPMS CFD × PC-UFNO", "sub": "2D Multigrid Navier–Stokes + Debye–Casimir–Kapitza conjugate transport (18–100 K gaseous He)", "tag": "CFD × ML", "href": "quantum-cfd-ml.html", "keywords": "cryogenic tpms gyroid tesla cfd pc-ufno kapitza"},
        {"group": "Periastra Labs", "title": "HELIX-FCI Fusion Blanket MHD × GaugeCurl-FNO", "sub": "2D poloidal liquid-metal MHD duct with exact curl divergence-free projection", "tag": "Fusion", "href": "fusion-mhd-ml.html", "keywords": "fusion tokamak mhd hartmann gaugecurl fno stress"},
        {"group": "Periastra Labs", "title": "DiffCool-3D: Stacked Memory Thermal Co-Design", "sub": "3-tier FVM porous cold plate + TSV thermal network with IFT adjoint gradients", "tag": "3D Solver", "href": "gpu-datacenter-physics.html", "keywords": "gpu datacenter 32-hi hbm tsv adjoint thermal runaway"},
        {"group": "Periastra Labs", "title": "Quantum Worlds: QM to Quantum Gravity", "sub": "Crank–Nicolson Schrödinger, 1-loop RG, black-hole horizons & Page curve islands", "tag": "Monograph", "href": "quantum-worlds.html", "keywords": "quantum mechanics qft gravity page curve horizon"},
        {"group": "Periastra Labs", "title": "The Kähler Stability Wall (3D Interactive Atlas)", "sub": "arXiv:2611.08491 · Orbit the 3D string compactification potential & 6,400 flux scan", "tag": "3D Atlas", "href": "research/kahler-stability-wall/", "keywords": "kahler stability wall string theory brane antibrane fold"},
        {"group": "Additional Resources", "title": "Simulation-Bottleneck & ROI Estimator", "sub": "Estimate compute & sweep compression from physics-constrained surrogates", "tag": "Tool", "href": "services.html#roi-calc", "keywords": "roi calculator consulting cost savings speedup"},
        {"group": "Additional Resources", "title": "Technical Essays (First-Principles Notes)", "sub": "Technical notes on OOD neural PDEs, 32-Hi thermal runaway, and stability walls", "tag": "Essays", "href": "essays.html", "keywords": "essays notes technical writing"},
        {"group": "Additional Resources", "title": "Daily research notes", "sub": "Short notes cross-checking recent arXiv preprints against local float64 solvers and signed receipts", "tag": "Notes", "href": "research-notes.html", "keywords": "daily research notes arxiv verification telemetry"},
        {"group": "Additional Resources", "title": "PI & Client Encrypted Dossier", "sub": "Browser-decrypted AES-256-GCM confidential workflows & reproduction scripts", "tag": "Dossier", "href": "private.html", "keywords": "private dossier encrypted vault password"},
        {"group": "Additional Resources", "title": "Operations Console", "sub": "Private encrypted workspace for internal workflows and scheduling", "tag": "Private", "href": "os.html", "keywords": "private operations console workflows encrypted"},
    ]
    for slug, title, sub in [
        ("why-neural-pdes-fail-ood", "Essay: Why Pure Neural PDEs Fail Out-of-Distribution", "Conservation projection & fail-closed Mahalanobis gating"),
        ("32-hi-hbm-thermal-runaway", "Essay: Inside a 32-Hi HBM Thermal Runaway", "Coupled Arrhenius leakage, DRAM refresh & IFT adjoints"),
        ("string-compactifications-numerical-stability", "Essay: String Compactifications & Numerical Stability", "Saddle-node Kähler walls & Schur-complement conditioning"),
    ]:
        idx.append({"group": "Technical Essays", "title": title, "sub": sub, "tag": "Essay", "href": f"essays/{slug}.html", "keywords": f"{title} {sub}"})
    rn_path = ROOT / "content/research_dispatches.json"
    if rn_path.exists():
        try:
            for d in json.loads(rn_path.read_text("utf8")).get("dispatches", [])[:30]:
                idx.append({
                    "group": "Daily Research Notes",
                    "title": d["title"],
                    "sub": d.get("dek", ""),
                    "tag": d.get("arxiv_id") or d.get("date", "Note"),
                    "href": f"research-notes/{d['slug']}.html",
                    "keywords": f"{d.get('track_label', '')} {d.get('arxiv_id', '')} {d.get('verification_engine', '')}",
                })
        except Exception:
            pass
    for p in PROJECTS:
        idx.append({
            "group": "Case Studies",
            "title": p["title"],
            "sub": p.get("question", ""),
            "tag": p.get("kind", "project").title(),
            "href": project_href(p["slug"]),
            "keywords": f"{p.get('tools', '')} {p.get('institution', '')} {p.get('summary', '')[:120]}",
        })
    for p in pubs["articles"] + pubs["preprints"]:
        href = f"https://arxiv.org/abs/{p['arxiv']}" if p.get("arxiv") else (f"https://doi.org/{p['doi']}" if p.get("doi") else "publications.html")
        idx.append({
            "group": "Publications",
            "title": p["title"],
            "sub": f"{p.get('venue') or 'arXiv preprint'} ({p.get('year', '')}) · {p.get('arxiv') or p.get('doi') or ''}",
            "tag": p.get("arxiv") or str(p.get("year", "")),
            "href": href,
            "keywords": " ".join(p.get("authors", [])) + " " + (p.get("arxiv") or "") + " " + (p.get("venue") or ""),
        })
    # Auto-discover any newly added workbench/*.html files not yet manually listed in idx so counts never drift
    wb_dir = ROOT / "workbench"
    if wb_dir.exists():
        known_wb = {it.get("href", "") for it in idx}
        for wb_p in sorted(wb_dir.glob("*.html")):
            href = f"workbench/{wb_p.name}"
            if href in known_wb:
                continue
            raw_html = wb_p.read_text("utf8", errors="ignore")
            t_m = re.search(r"<title>(.*?)</title>", raw_html, re.S | re.I)
            d_m = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', raw_html, re.I)
            title = (t_m.group(1).split("—")[0].split("|")[0].strip() if t_m else wb_p.stem.replace("-", " ").title())
            sub = d_m.group(1).strip() if d_m else "Browser float64 interactive solver"
            idx.append({
                "group": "Engineering Tools",
                "title": title,
                "sub": sub[:160],
                "tag": "Tool",
                "href": href,
                "keywords": f"{wb_p.stem.replace('-', ' ')} {title} {sub[:100]}".lower(),
            })
            known_wb.add(href)
    _SEARCH_ITEMS.clear()
    _SEARCH_ITEMS.extend(idx)
    (ROOT / "assets/v3/search-index.json").write_text(json.dumps({"items": idx}, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")

def path_from(fn, x0, x1, X, Y, n=160):
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append(f"{'M' if i == 0 else 'L'}{X(x):.1f} {Y(fn(x)):.1f}")
    return "".join(pts)


def fig_inflation():
    W, H, L, R, T, B = 360, 230, 34, 344, 16, 196
    X = lambda x: L + (x - 0) / 8 * (R - L)
    Y = lambda y: B - y / 1.25 * (B - T)
    V = lambda f: math.tanh(f / math.sqrt(6)) ** 2
    d = path_from(V, 0, 8, X, Y)
    bx = 6.2
    return f"""<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="f2a">
  <title id="f2a">Plateau-shaped inflaton potential with the field rolling slowly toward the minimum</title>
  <path class="plot-axis" d="M{L} {T} V{B} H{R}"/>
  <path class="plot-curve" d="{d}"/>
  <path class="plot-curve hot" d="M{X(bx)-6:.1f} {Y(V(bx))-14:.1f} H{X(4.6):.1f} m7 -4 l-7 4 l7 4"/>
  <circle class="plot-dot" cx="{X(bx):.1f}" cy="{Y(V(bx))-5:.1f}" r="5"/>
  <text class="plot-label" x="{L+8}" y="{T+12}">V(φ)</text>
  <text class="plot-label" x="{R-14}" y="{B+20}">φ</text>
  <text class="plot-note" x="{X(4.3):.1f}" y="{Y(V(bx))-26:.1f}">slow roll</text>
</svg>"""


def fig_fold():
    W, H, L, R, T, B = 360, 230, 34, 344, 16, 196
    X = lambda x: L + (x + 2) / 4.2 * (R - L)
    Y = lambda y: B - (y + 1.6) / 3.2 * (B - T)
    curves = []
    for a, cls in [(1.0, "plot-curve soft"), (0.42, "plot-curve"), (0.0, "plot-curve hot dash")]:
        d = path_from(lambda x, a=a: max(-1.6, min(1.6, x ** 3 / 3 - a * x)), -2, 2.2, X, Y)
        curves.append(f'<path class="{cls}" d="{d}"/>')
    r = math.sqrt(0.42)
    return f"""<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="f2b">
  <title id="f2b">A potential with a minimum and a barrier that merge as the uplift increases</title>
  <path class="plot-axis" d="M{L} {T} V{B} H{R}"/>
  {''.join(curves)}
  <circle class="plot-ring" cx="{X(-r):.1f}" cy="{Y(-r**3/3 + .42*r):.1f}" r="4"/>
  <circle class="plot-dot" cx="{X(r):.1f}" cy="{Y(r**3/3 - .42*r):.1f}" r="4.5"/>
  <text class="plot-label" x="{L+8}" y="{T+12}">V(σ)</text>
  <text class="plot-label" x="{R-14}" y="{B+20}">σ</text>
  <text class="plot-note" x="{X(.35):.1f}" y="{Y(.62):.1f}">wall</text>
</svg>"""


def fig_hubble():
    W, H, L, R, T, B = 360, 230, 34, 344, 16, 196
    X = lambda z: L + z / 2.0 * (R - L)
    Y = lambda h: B - (h - 64) / 12 * (B - T)
    pts = [(.06, 73.2, .9), (.22, 72.4, 1.0), (.42, 71.5, 1.2), (.7, 70.8, 1.5), (1.05, 70.1, 1.9), (1.5, 69.4, 2.4)]
    marks = []
    for z, h, s in pts:
        marks.append(f'<path class="plot-curve soft" d="M{X(z):.1f} {Y(h-s):.1f} V{Y(h+s):.1f}"/><circle class="plot-dot" cx="{X(z):.1f}" cy="{Y(h):.1f}" r="3.6"/>')
    trend = path_from(lambda z: 73.6 - 2.9 * math.log(1 + z) * 1.45, 0, 1.9, X, Y, 60)
    return f"""<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="f2c">
  <title id="f2c">Schematic: the Hubble constant fitted in redshift bins, drifting downward with redshift</title>
  <path class="plot-axis" d="M{L} {T} V{B} H{R}"/>
  <path class="plot-curve soft dash" d="M{L} {Y(70.6):.1f} H{R}"/>
  <path class="plot-curve" d="{trend}"/>
  {''.join(marks)}
  <text class="plot-label" x="{L+8}" y="{T+12}">H₀(z)</text>
  <text class="plot-label" x="{R-14}" y="{B+20}">z</text>
  <text class="plot-note" x="{R-60}" y="{Y(70.6)-8:.1f}">constant</text>
</svg>"""


def fig_fold_interactive():
    return """<div class="fold" data-fold>
  <svg viewBox="0 0 560 320" role="img" aria-labelledby="f3t">
    <title id="f3t">Interactive plot of V(x; a) = x³/3 − a x. Moving the slider changes a.</title>
    <path class="plot-grid" d="M48 154 H540"/>
    <path class="plot-axis" d="M48 18 V290 H540"/>
    <line class="plot-curve soft dash" data-gap x1="0" y1="0" x2="0" y2="0"/>
    <path class="plot-curve hot" data-curve d=""/>
    <circle class="plot-ring" data-max r="5.5" cx="0" cy="0"/>
    <circle class="plot-dot" data-min r="6" cx="0" cy="0"/>
    <text class="plot-label" x="58" y="36">V(x; a)</text>
    <text class="plot-label" x="524" y="312">x</text>
  </svg>
  <div class="fold-controls">
    <label for="fold-a">a</label>
    <input id="fold-a" type="range" min="-0.3" max="1" step="0.01" value="0.6" aria-describedby="fold-help">
    <output for="fold-a">0.60</output>
  </div>
  <dl class="fold-read">
    <div><dt>Barrier height ΔV = (4/3) a<sup>3/2</sup></dt><dd data-dv></dd></div>
    <div><dt>Curvature at minimum V″ = 2a<sup>1/2</sup></dt><dd data-m2></dd></div>
    <p class="fold-state" data-state aria-live="polite"></p>
  </dl>
</div>"""


# ---------------------------------------------------------------- pages

FIGDATA = {k: json.loads((ROOT / f"content/figures/{k}.json").read_text("utf8")) for k in ["recollapse", "lrd", "wavedm"]}


def figure_block(key, prefix=""):
    data = f'<script type="application/json" data-fig-data>{json.dumps(FIGDATA[key], ensure_ascii=False, separators=(",", ":"))}</script>' if key in FIGDATA else ""
    if key == "recollapse":
        return f"""<div class="fig-panel" data-figure="recollapse">{data}
      <div class="fig-plot"><svg viewBox="0 0 600 340" role="img" aria-label="Scale factor of the Universe against time for the best-fitting no-scale dark-energy model, compared with ΛCDM"></svg>
        <div class="chips" data-controls aria-label="Supernova sample"></div></div>
      <dl class="fig-read">
        <div><dt>Δχ² against ΛCDM</dt><dd data-out="dchi2"></dd></div>
        <div><dt>Expansion stops in</dt><dd data-out="turn"></dd></div>
        <div><dt>Recollapse in</dt><dd data-out="crunch"></dd></div>
        <div><dt>Equation of state today</dt><dd data-out="w"></dd></div>
      </dl>
      <p class="fig-cap"><b>Fit to data.</b> Best-fitting solutions integrated forward with the paper's own code, for DESI DR2 BAO and CMB combined with each supernova sample. The ring marks turnaround, the filled dot the crunch; dashed: ΛCDM.</p>
    </div>"""
    if key == "lrd":
        return f"""<div class="fig-panel" data-figure="lrd">{data}
      <div class="fig-plot"><svg viewBox="0 0 600 340" role="img" aria-label="Completeness-corrected number density of little red dots against redshift, with the best-fitting peaked model"></svg>
        <div class="chips" data-controls aria-label="View"></div></div>
      <div class="fig-read">
        <p class="fig-tip" data-tip aria-live="polite">Hover or focus a point for its value.</p>
        <h4>Little red dots per JWST field</h4>
        <ol class="bars" data-bars></ol>
      </div>
      <p class="fig-cap"><b>Measured.</b> Number densities corrected for completeness, purity and redshift migration (m<sub>F444W</sub> ≤ 27). The curve is the best-fitting model with a peak at z = 5.24.</p>
    </div>"""
    if key == "wavedm":
        return f"""<div class="fig-panel" data-figure="wavedm">{data}
      <div class="fig-plot"><svg viewBox="0 0 600 300" role="img" aria-label="Suppression of the halo mass function by wave dark matter for the chosen boson mass"></svg>
        <label class="fig-slider"><span>Boson mass m<sub>ψ</sub> = <output data-m22></output> × 10⁻²² eV</span>
          <input type="range" min="-0.3" max="1.3" step="0.01" value="0.34" aria-label="Boson mass, logarithmic"></label>
        <p class="fig-note">Half of all haloes are missing below <span data-mhalf></span> M☉.</p></div>
      <div class="fig-read">
        <h4>Which survey could tell?</h4>
        <div class="chips" data-areas aria-label="Survey type and area"></div>
        <div class="chips" data-depths aria-label="5σ depth"></div>
        <dl><div><dt>Galaxies at 12 &lt; z &lt; 17</dt><dd data-n></dd></div><div><dt>Boson mass excluded (95%)</dt><dd data-reach></dd></div></dl>
        <div class="meter" data-meter aria-hidden="true"><i></i></div>
        <p class="fig-note">Depth, not area, breaks the degeneracy with galaxy physics.</p>
      </div>
      <p class="fig-cap"><b>Analytical model and forecast.</b> Left: the suppression used in the paper, n<sub>ψ</sub>/n<sub>CDM</sub> = [1 + (M/M₀)<sup>−2</sup>]<sup>−1</sup> with M₀ = 2.4 × 10¹⁰ m₂₂<sup>−4/3</sup> M☉. Right: forecast 95% limits with all galaxy physics refitted.</p>
    </div>"""
    if key == "fold":
        btn_html = '' if prefix == "__NO_LINK__" else f'<div class="actions"><a class="btn" href="{prefix}lab.html#kahler">Open the 3D model</a></div>'
        return f"""<div class="fig-panel fig-panel-fold"><div class="fig-plot">{fig_fold_interactive()}</div>
      <div class="fig-read"><p>Drag <span class="math">a</span> toward zero. Near the wall the potential reduces to <span class="math">V = x<sup>3</sup>/3 − a x</span> — the minimum and the barrier close in on each other, the barrier height falls as <span class="math">a<sup>3/2</sup></span> and the curvature as <span class="math">a<sup>1/2</sup></span>.</p>
      {btn_html}</div>
      <p class="fig-cap"><b>Analytical model.</b> The normal form of the potential near the stability wall, from arXiv:2611.08491; no data are plotted.</p></div>"""
    if key == "thermal_twin":
        def sl(idx, lbl, aria_lbl, lo, hi, step, val, unit, dec=1):
            return (
                f'<label class="fig-slider"><span>{lbl}: <output data-twin-val="{idx}"></output> {unit}</span>'
                f'<input type="range" aria-label="{e(aria_lbl)}" data-twin-param="{idx}" data-dec="{dec}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
            )
        schematic_svg = """<svg class="twin-schematic" viewBox="0 0 640 190" role="img" aria-label="Schematic cross-section of split-flow copper microchannel cold plate with dual silicon dies and thermal interface layer">
          <rect x="24" y="138" width="592" height="28" fill="rgba(200,100,32,0.14)" stroke="rgba(242,185,104,0.5)" stroke-width="1"/>
          <rect x="24" y="96" width="592" height="42" fill="rgba(247,244,238,0.03)" stroke="rgba(247,244,238,0.22)" stroke-width="1"/>
          <line x1="320" y1="70" x2="320" y2="166" stroke="#f2b968" stroke-width="1.5" stroke-dasharray="4 3"/>
          <path d="M320 76 V114 M320 114 H104 M320 114 H536" fill="none" stroke="#f2b968" stroke-width="1.5"/>
          <polygon points="104,114 114,109 114,119" fill="#f2b968"/><polygon points="536,114 526,109 526,119" fill="#f2b968"/>
          <rect x="92" y="84" width="170" height="12" fill="rgba(212,77,39,0.35)" stroke="#d44d27" stroke-width="1"/>
          <rect x="378" y="84" width="170" height="12" fill="rgba(212,77,39,0.35)" stroke="#d44d27" stroke-width="1"/>
          <rect x="92" y="54" width="170" height="30" fill="rgba(242,185,104,0.16)" stroke="#f2b968" stroke-width="1.2"/>
          <rect x="378" y="54" width="170" height="30" fill="rgba(242,185,104,0.16)" stroke="#f2b968" stroke-width="1.2"/>
          <text x="177" y="73" text-anchor="middle" font-family="var(--mono)" font-size="11" fill="#fff6e5">Silicon die 1 (q₁″)</text>
          <text x="463" y="73" text-anchor="middle" font-family="var(--mono)" font-size="11" fill="#fff6e5">Silicon die 2 (q₂″)</text>
          <text x="320" y="34" text-anchor="middle" font-family="var(--mono)" font-size="10.5" fill="#f2b968">Split manifold inlet · T_in ∈ [25, 45] °C · 1.5–4.5 L/min</text>
          <text x="320" y="156" text-anchor="middle" font-family="var(--mono)" font-size="10" fill="var(--ink-2)">Copper baseplate + graded microchannels (k_s = 398 W/m·K) · ∮(ρ c_p T u − k∇T)·n dS = Q_die</text>
        </svg>"""
        return f"""<div class="twin-shell" data-thermal-twin data-bundle="{prefix}assets/v3/thermal-twin-bundle.json?v={v('assets/v3/thermal-twin-bundle.json')}">
      <div class="twin-bar" role="tablist" aria-label="Cold-Plate Digital Twin views">
        <button type="button" role="tab" id="twin-tab-forward" aria-controls="twin-panel-forward" aria-selected="true" data-twin-mode="forward" aria-pressed="true">Forward Design &amp; OOD Gate</button>
        <button type="button" role="tab" id="twin-tab-bayes" aria-controls="twin-panel-bayes" aria-selected="false" data-twin-mode="bayes" aria-pressed="false">Bayesian MCMC Diagnostics</button>
        <button type="button" role="tab" id="twin-tab-bounds" aria-controls="twin-panel-bounds" aria-selected="false" data-twin-mode="bounds" aria-pressed="false">Validation &amp; Operating Envelope</button>
      </div>
      <div class="twin-body" role="tabpanel" id="twin-panel-forward" aria-labelledby="twin-tab-forward" data-twin-panel="forward">
        <div class="twin-grid">
          <div class="twin-visuals">
            <div class="twin-stage">
              <canvas data-twin-canvas width="480" height="480" aria-label="2D junction temperature heatmap of the multi-die cold plate"></canvas>
              <svg data-twin-overlay role="img" aria-label="Cold plate die footprints, split-flow manifold spine and six sensor locations"></svg>
            </div>
            <p class="fig-tip" data-twin-tip aria-live="polite">Hover over the cold plate to inspect local junction temperature T<sub>j</sub> and heat flux q″.</p>
            <svg data-twin-profile viewBox="0 0 600 210" role="img" aria-label="Centerline temperature profile across Die 1 and Die 2"></svg>
          </div>
          <div class="twin-controls">
            <div class="chips" data-twin-presets aria-label="Operating scenario presets"></div>
            <details class="twin-params-acc" data-twin-accordion>
              <summary>Adjust 10 Physical Parameters <span class="acc-hint">Power · Flow · Geometry · Faults</span></summary>
              <div class="twin-sliders">
                {sl(0, "Package power Q", "Package thermal power in Watts", 900, 2950, 10, 1800, "W", 0)}
                {sl(1, "Coolant flow V̇", "Coolant volumetric flow rate in liters per minute", 0.9, 4.6, 0.05, 3.2, "L/min", 2)}
                {sl(2, "Inlet temp T<sub>in</sub>", "Coolant inlet temperature in degrees Celsius", 22, 46, 0.5, 32, "°C", 1)}
                {sl(3, "Channel pitch p₀", "Microchannel fin pitch in millimeters", 0.25, 0.55, 0.01, 0.32, "mm", 2)}
                {sl(4, "Fin grading g<sub>fin</sub>", "Spatial fin grading ratio", 0.0, 0.40, 0.01, 0.25, "", 2)}
                {sl(5, "Hotspot ratio η", "Peak-to-average die hotspot ratio", 1.3, 4.3, 0.05, 2.8, "", 2)}
                {sl(6, "Die skew α", "Power asymmetry skew between Die 1 and Die 2", -0.35, 0.35, 0.01, 0.0, "", 2)}
                {sl(7, "TIM voiding δ<sub>TIM</sub>", "Thermal interface material delamination factor", 0.0, 2.8, 0.05, 0.0, "", 2)}
                {sl(8, "Channel fouling β", "Microchannel fouling blockage fraction", 0.0, 0.48, 0.01, 0.0, "", 2)}
                {sl(9, "Split bias γ", "Manifold left-right flow maldistribution bias", -0.25, 0.25, 0.01, 0.0, "", 2)}
              </div>
            </details>
            <dl class="twin-kpis">
              <div><dt>Peak junction T<sub>j,max</sub> ± σ<sub>ens</sub></dt> <dd data-twin-out="tjmax">82.57 ± 0.23 °C</dd></div>
              <div><dt>Thermal resistance R<sub>th</sub></dt> <dd data-twin-out="rth">28.10 mK/W</dd></div>
              <div><dt>Pressure drop Δp</dt> <dd data-twin-out="dp">6.39 kPa</dd></div>
              <div><dt>Bulk outlet T<sub>out</sub></dt> <dd data-twin-out="tout">40.12 °C</dd></div>
              <div><dt>Mean energy-balance residual</dt> <dd data-twin-out="energy">0.057%</dd></div>
              <div><dt>Inference latency</dt> <dd data-twin-out="speed">0.05 ms</dd></div>
            </dl>
            <noscript><p class="fig-note">Nominal precomputed operating point (1.8 kW, 3.2 L/min, 32 °C inlet): T<sub>j,max</sub> = 82.57 ± 0.23 °C, R<sub>th</sub> = 28.10 mK/W, Δp = 6.39 kPa, T<sub>out</sub> = 40.12 °C. Enable JavaScript for live parameter sweeps and Bayesian inversion.</p></noscript>
            <div class="twin-trust ok" data-twin-trust aria-live="polite">Nominal operating point (1.8 kW, 3.2 L/min, 32 °C inlet): inside the calibrated envelope.</div>
            <div class="twin-export-bar">
              <button type="button" class="btn" data-twin-copy-json>Copy JSON Telemetry</button>
              <span class="twin-export-status" data-twin-json-status aria-live="polite">Exports active input vector, T<sub>j</sub>, Δp, residual, and Mahalanobis OOD score.</span>
            </div>
          </div>
        </div>
        <p class="fig-cap" style="margin-top:1.25rem"><b>Live browser surrogate.</b> Runs the 5-member PyTorch POD-conserved residual ensemble directly in your browser on top of bulk-enthalpy conservation (0.057% mean energy-balance residual, &lt; 0.65 °C max T<sub>j</sub> deviation vs. 1.8M-cell OpenFOAM FVM across 1.0–2.5 kW single-phase liquid cooling). Epistemic Ensemble + Mahalanobis Trust Gate: 94.7% in-distribution certification rate; flags out-of-envelope extrapolation before inference.</p>
      </div>
      <div class="twin-body" role="tabpanel" id="twin-panel-bayes" aria-labelledby="twin-tab-bayes" data-twin-panel="bayes" hidden>
        <p class="lab-lede" style="margin-top:0">Inject an invisible hardware fault into the cold plate, corrupt the 6 sparse sensors (4 cold-plate thermistors + 2 offset on-die diodes) and manifold Δp with realistic measurement noise (σ<sub>T</sub> = 0.45 °C, σ<sub>p</sub> = 0.15 kPa), and run a live Metropolis–Hastings Bayesian inversion directly in your browser.</p>
        <div class="chips" data-fault-presets aria-label="Fault scenarios"></div>
        <div class="actions" style="margin-top:1rem"><button class="btn btn-primary" type="button" data-run-mcmc>Sample noisy telemetry &amp; run MCMC</button></div>
        <dl class="twin-bayes-read">
          <div><dt>Noisy sensor telemetry</dt> <dd data-bayes-out="telemetry">Run MCMC to sample</dd></div>
          <div><dt>Sampler speed</dt> <dd data-bayes-out="runtime">Run MCMC to measure</dd></div>
          <div><dt>Recovered TIM voiding δ<sub>TIM</sub> (95% CI)</dt> <dd data-bayes-out="tim">Awaiting sample</dd></div>
          <div><dt>Recovered channel fouling β<sub>foul</sub> (95% CI)</dt> <dd data-bayes-out="foul">Awaiting sample</dd></div>
          <div style="grid-column:1/-1"><dt>Posterior predictive peak T<sub>j,max</sub></dt> <dd data-bayes-out="tj">Awaiting sample</dd></div>
        </dl>
        <div class="twin-bayes-grid">
          <svg data-post="tim" viewBox="0 0 400 175" role="img" aria-label="Posterior distribution of hidden TIM voiding fault"></svg>
          <svg data-post="foul" viewBox="0 0 400 175" role="img" aria-label="Posterior distribution of hidden microchannel fouling"></svg>
        </div>
      </div>
      <div class="twin-body" role="tabpanel" id="twin-panel-bounds" aria-labelledby="twin-tab-bounds" data-twin-panel="bounds" hidden>
        <div class="twin-bounds-grid">
          <div>
            <h3 class="twin-bounds-h">Verified Physical Operating Envelope</h3>
            <dl class="facts twin-env-facts">
              <div><dt>Working fluid</dt> <dd>Single-phase water / glycol (temperature-dependent ρ, μ, k<sub>f</sub>, c<sub>p</sub>)</dd></div>
              <div><dt>Package heat load Q</dt> <dd>Q ∈ [1.0, 2.5] kW (certified ID); OOD stress tested up to 2.95 kW</dd></div>
              <div><dt>Volumetric flow rate V̇</dt> <dd>1.5–4.5 L/min (split-manifold parallel microchannels)</dd></div>
              <div><dt>Coolant inlet temperature T<sub>in</sub></dt> <dd>T<sub>in</sub> ∈ [25, 45] °C</dd></div>
              <div><dt>Ground-truth reference</dt> <dd>1.8M-cell hexahedral OpenFOAM <code>chtMultiRegionSimpleFoam</code> + C++17 FVM CHT (0.49% fine-grid GCI, &lt; 10⁻⁸ discrete energy residual)</dd></div>
              <div><dt>OOD Trust Gate</dt> <dd>Epistemic Ensemble + Mahalanobis Trust Gate: 94.7% in-distribution certification rate; flags out-of-envelope extrapolation before inference</dd></div>
            </dl>
          </div>
          <div>
            <h3 class="twin-bounds-h">Split-Flow Microchannel Schematic &amp; Conservation</h3>
            {schematic_svg}
          </div>
        </div>
        <h3 class="twin-bounds-h" style="margin-top:1.75rem">Mean and worst-case error: conserved POD vs. MLP</h3>
        <div class="bench-wrap"><table class="bench-table">
          <thead><tr><th>Metric (1.0–2.5 kW Single-Phase Liquid Cooling)</th><th>Conserved POD Ensemble (Mean)</th><th>Conserved POD (Worst-Case L<sub>∞</sub>)</th><th>Unconstrained Black-Box MLP (Mean)</th><th>Black-Box MLP (Worst-Case L<sub>∞</sub>)</th></tr></thead>
          <tbody>
            <tr><td>Global Energy-Balance Residual</td><td><strong>0.057%</strong></td><td><strong>0.062% (OOD)</strong></td><td>3.27%</td><td>11.4% (OOD)</td></tr>
            <tr><td>Peak Junction T<sub>j,max</sub> Error (vs. 1.8M-cell FVM)</td><td><strong>&lt; 0.65 °C</strong> (ID)</td><td><strong>1.34 °C</strong> RMSE</td><td>3.12 °C RMSE</td><td>9.40 °C (OOD)</td></tr>
            <tr><td>Pressure Drop Δp Error</td><td><strong>0.09 kPa</strong></td><td><strong>0.24 kPa</strong></td><td>0.48 kPa</td><td>1.85 kPa</td></tr>
            <tr><td>Evaluation Latency / Escalation</td><td><strong>0.05 ms</strong> (94.7% ID cert)</td><td>Fail-closed → FVM</td><td>0.04 ms (silent drift)</td><td>Unflagged</td></tr>
          </tbody>
        </table></div>
      </div>
    </div>"""
    if key == "battery":
        return """<div class="fig-panel" data-eng-fig="battery">
      <div class="fig-plot"><svg viewBox="0 0 600 320" role="img" aria-label="Analytical cell temperature versus heat load for the 3P4S liquid and phase-change cooling architecture"></svg>
        <div class="chips" data-controls aria-label="Cooling configuration"></div></div>
      <div class="fig-read">
        <label class="fig-slider"><span>Heat load per cell Q<sub>cell</sub>: <output data-val="qcell"></output></span><input type="range" name="qcell" min="250" max="1250" step="25" value="1000"></label>
        <label class="fig-slider"><span>Coolant flow factor: <output data-val="flowx"></output></span><input type="range" name="flowx" min="0.5" max="1.5" step="0.05" value="1.0"></label>
        <dl><div><dt>Steady-state cell temperature</dt><dd data-out="tcell">—</dd></div><div><dt>Margin below 333 K limit</dt><dd data-out="margin">—</dd></div></dl>
      </div>
      <p class="fig-cap"><b>Analytical thermal-resistance model.</b> Anchored to the 291.1 K steady-state cell temperature at 1 kW per cell and 40 °C ambient in the 3P4S honeycomb liquid + PCM CHT study.</p>
    </div>"""
    if key == "aero":
        return """<div class="fig-panel" data-eng-fig="aero">
      <div class="fig-plot"><svg viewBox="0 0 600 320" role="img" aria-label="Schematic acoustic spectrum trade-off comparing baseline airfoil and bio-inspired tubercles with serrated trailing edges"></svg>
        <div class="chips" data-controls aria-label="Airfoil geometry"></div></div>
      <div class="fig-read">
        <dl><div><dt>Overall sound pressure level</dt><dd data-out="spl">—</dd></div><div><dt>Aerodynamic trade-off</dt><dd data-out="lift">—</dd></div></dl>
        <p class="fig-note">RANS SST k–ω + Ffowcs Williams–Hawkings aeroacoustic analogy validated in the wind tunnel at Re = 5 × 10⁵.</p>
      </div>
      <p class="fig-cap"><b>Schematic trade-off envelope.</b> Anchored to the wind-tunnel validated metrics (−6 dB noise reduction, &lt; 3% lift penalty); not raw spectral bins.</p>
    </div>"""
    if key == "orthotic":
        return """<div class="fig-panel" data-eng-fig="orthotic">
      <div class="fig-plot"><svg viewBox="0 0 600 320" role="img" aria-label="ASME S–N fatigue curve and topology-optimised mass reduction margin"></svg>
        <div class="chips" data-controls aria-label="Structural geometry"></div></div>
      <div class="fig-read">
        <label class="fig-slider"><span>Duty-cycle load factor: <output data-val="load"></output></span><input type="range" name="load" min="0.6" max="1.4" step="0.05" value="1.0"></label>
        <dl><div><dt>Predicted fatigue endurance</dt><dd data-out="cycles">—</dd></div><div><dt>Structural mass change</dt><dd data-out="mass">—</dd></div></dl>
      </div>
      <p class="fig-cap"><b>ASME S–N endurance model.</b> Anchored to the 5.5% topology-optimised mass reduction maintaining &gt; 10⁶ fatigue cycles at nominal gait load.</p>
    </div>"""
    return ""


MOTION = [("thermal_twin", "Thermal digital twin", "thermal-digital-twin"),
          ("recollapse", "Will the Universe recollapse?", "recollapse"),
          ("lrd", "The rise and fall of little red dots", "little-red-dots"),
          ("wavedm", "Wave dark matter at cosmic dawn", "wave-dark-matter"),
          ("fold", "The Kähler stability wall", "kahler-stability-wall")]


def motion_module(prefix=""):
    tabs = "".join(f'<button type="button" role="tab" id="tab-{k}" aria-controls="panel-{k}">{e(t)}</button>' for k, t, _ in MOTION)
    panels = ""
    for k, t, slug in MOTION:
        p = BY_SLUG[slug]
        panels += f"""<div role="tabpanel" id="panel-{k}" aria-labelledby="tab-{k}">
          <div class="motion-head"><div><h3><a href="{project_href(slug, prefix)}">{e(p.get("headline") or p["title"])}</a></h3><p>{e(p["question"])}</p></div>
          {results_list(p, "results results-compact")}</div>
          {figure_block(k, prefix)}
        </div>"""
    return f'<div class="motion" data-tabs><div class="tabs" role="tablist" aria-label="Research figures">{tabs}</div>{panels}</div>'


# ---------------------------------------------------------------- pages
def project_row(p):
    meta = ", ".join(x for x in [p.get("period"), p.get("institution")] if x)
    return f"""<li class="project-row"><a href="{project_href(p['slug'])}"><div><h3>{e(p['title'])}</h3><p>{e(p['question'])}</p></div><div class="meta">{e(meta)}</div></a></li>"""


def split_items(text):
    """Split a comma-separated list, keeping commas inside parentheses."""
    out, depth, cur = [], 0, ""
    for ch in text.replace(";", ","):
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    return [x for x in out + [cur.strip()] if x]


KEY_TOOLS = ("OpenFOAM", "ANSYS", "COMSOL", "Python", "JAX", "PyTorch", "C and C++", "Julia", "PyMC", "Markov chain", "nested sampling", "Docker")


def toolkit_block(heading=True):
    cards = ""
    for t in profile["toolkit"]:
        items = split_items(t["items"])
        key = ' class="key"'
        tags = "".join(f'<li{key if any(k.lower() in x.lower() for k in KEY_TOOLS) else ""}>{e(x[:1].upper() + x[1:])}</li>' for x in items)
        cards += f'<li class="skill"><div class="skill-top"><h3>{e(t["area"])}</h3></div><ul class="tags">{tags}</ul></li>'
    head = ('<div class="toolkit-head"><h2 class="section-title">Technical skill set</h2>'
            '<p>Tools and methods in day-to-day use, from mesh to posterior.</p></div>') if heading else ""
    return f'<div class="toolkit{"" if heading else " toolkit-bare"}">{head}<ul class="skillset">{cards}</ul></div>'


def orgs_block(heading="Research and engineering with"):
    items = "".join(f"<li>{e(o)}</li>" for o in profile["organisations"])
    return f'<div class="orgs"><h2>{heading}</h2><ul>{items}</ul></div>'


def _quantum_portal_bar(active_track, anchor_html=""):
    p_hub = ' aria-current="page"' if active_track == "hub" else ""
    p_st = ' aria-current="page"' if active_track == "studio" else ""
    p_wb = ' aria-current="page"' if active_track == "workbench" else ""
    p_co = ' aria-current="page"' if active_track == "coolops" else ""
    p_pnn = ' aria-current="page"' if active_track == "pnn" else ""
    p_rlvr = ' aria-current="page"' if active_track == "rlvr" else ""
    p_lb = ' aria-current="page"' if active_track == "lawbench" else ""
    p_qw = ' aria-current="page"' if active_track == "qw" else ""
    p_cfd = ' aria-current="page"' if active_track == "cfd" else ""
    p_fus = ' aria-current="page"' if active_track == "fusion" else ""
    p_dc = ' aria-current="page"' if active_track == "datacenter" else ""
    return f"""
    <nav class="qc-portal-bar monograph-subbar" aria-label="Periastra Labs module switcher">
      <div class="wrap qc-portal-inner">
        <div class="qc-track-switch">
          <a class="qc-track-pill" href="lab.html"{p_hub}>← Periastra Labs</a>
          <a class="qc-track-pill" href="studio.html"{p_st}>Studio IDE</a>
          <a class="qc-track-pill" href="workbench.html"{p_wb}>Tools Hub</a>
          <a class="qc-track-pill" href="coolops.html"{p_co}>CoolOps AI-DC</a>
          <a class="qc-track-pill" href="pnn.html"{p_pnn}>PNN Workbench</a>
          <a class="qc-track-pill" href="rlvr.html"{p_rlvr}>RLVR Studio</a>
          <a class="qc-track-pill" href="lawbench.html"{p_lb}>LawBench</a>
          <a class="qc-track-pill" href="quantum-cfd-ml.html"{p_cfd}>Cryo-TPMS CFD</a>
          <a class="qc-track-pill" href="fusion-mhd-ml.html"{p_fus}>Fusion MHD</a>
          <a class="qc-track-pill" href="gpu-datacenter-physics.html"{p_dc}>DiffCool-3D HBM</a>
          <a class="qc-track-pill" href="quantum-worlds.html"{p_qw}>Quantum Worlds</a>
        </div>
        <ul class="qc-anchor-links">{anchor_html}</ul>
      </div>
    </nav>"""



REDIRECTS = {
    "world.html": "index.html", "news.html": "index.html", "quiet-hours.html": "index.html",
"ideas.html": "research.html", "projects.html": "work.html",
    "cosmology.html": "research.html#theory", "computation.html": "work.html",
    "engineering.html": "work.html#engineering", "consulting.html": "services.html",
    "sprints.html": "impact.html", "cv.html": "about.html",
    "ai-cooling-cfd.html": "impact.html#live-twin", "scientific-ai.html": "impact.html#frontier-evals",
    "lab/index.html": "../lab.html",
    "lab/coolops.html": "../coolops.html",
    "lab/traceproof.html": "../traceproof.html",
    "lab/why-periastra.html": "../why-periastra.html",
    "lab/why-coolops.html": "../why-coolops.html",
    "lab/why-traceproof.html": "../why-traceproof.html",
    "lab/why-phyx-verifier.html": "../why-phyx-verifier.html",
    "lab/why-gridproof.html": "../why-gridproof.html",
    "lab/phyx-verifier.html": "../phyx-verifier.html",
    "lab/gridproof.html": "../gridproof.html",
}


def build_redirects():
    for src, dst in REDIRECTS.items():
        out_path = ROOT / src
        out_path.parent.mkdir(parents=True, exist_ok=True)
        canon_dst = dst.lstrip("./")
        out_path.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Moved | {e(NAME)}</title>
<meta name="robots" content="noindex, follow"><meta name="description" content="This page has moved.">
<meta http-equiv="refresh" content="0; url={dst}"><link rel="canonical" href="{SITE}{'' if canon_dst == 'index.html' else canon_dst}">
<script>location.replace({json.dumps(dst)} + location.hash);</script>
<style>body{{background:#000;color:#ece7dd;font:18px Georgia,serif;padding:3rem}}a{{color:#e3a764}}</style></head>
<body><p>This page has moved to <a href="{dst}">{canon_dst.split('#')[0]}</a>.</p></body></html>
""", "utf8", newline="\n")


def build_sitemap():
    pri = {"index.html": ("weekly", "1.0"), "why-periastra.html": ("weekly", "0.99"), "why-coolops.html": ("weekly", "0.99"), "why-traceproof.html": ("weekly", "0.99"), "why-phyx-verifier.html": ("weekly", "0.99"), "why-gridproof.html": ("weekly", "0.99"), "studio.html": ("weekly", "0.99"), "workbench.html": ("weekly", "0.98"), "workbench/cfd-gci.html": ("weekly", "0.95"), "workbench/openfoam-log.html": ("weekly", "0.95"), "workbench/openfoam-generator.html": ("weekly", "0.95"), "workbench/bms-auditor.html": ("weekly", "0.95"), "workbench/coldplate-designer.html": ("weekly", "0.95"), "workbench/dlc-sizer.html": ("weekly", "0.95"), "workbench/rlvr-auditor.html": ("weekly", "0.95"), "workbench/pinn-checker.html": ("weekly", "0.95"), "workbench/conformal-calibrator.html": ("weekly", "0.95"), "workbench/hbm4-thermal.html": ("weekly", "0.95"), "workbench/hts-quench.html": ("weekly", "0.95"), "workbench/ev-4c-runaway.html": ("weekly", "0.95"), "workbench/kepler-symplectic.html": ("weekly", "0.95"), "workbench/psychrometric-chart.html": ("weekly", "0.95"), "workbench/coldplate-pareto.html": ("weekly", "0.95"), "workbench/mcmc-diagnostics.html": ("weekly", "0.95"), "workbench/pipe-network-dp.html": ("weekly", "0.95"), "workbench/pue-water-tco.html": ("weekly", "0.95"), "workbench/buffer-tank-sizer.html": ("weekly", "0.95"), "workbench/cdu-hx-ntu.html": ("weekly", "0.95"), "workbench/pump-curve-vfd.html": ("weekly", "0.95"), "workbench/thermal-tim-stackup.html": ("weekly", "0.95"), "workbench/heat-equation-cn.html": ("weekly", "0.95"), "workbench/fvm-upwind-peclet.html": ("weekly", "0.95"), "workbench/stefan-phase-change.html": ("weekly", "0.95"), "workbench/natural-convection-ra.html": ("weekly", "0.95"), "workbench/lbm-poiseuille-d2q9.html": ("weekly", "0.95"), "workbench/schrodinger-splitstep.html": ("weekly", "0.95"), "workbench/shock-tube-sod.html": ("weekly", "0.95"), "workbench/fem-euler-bernoulli.html": ("weekly", "0.95"), "workbench/adjoint-coldplate-topo.html": ("weekly", "0.98"), "workbench/kerr-shadow-raytracer.html": ("weekly", "0.98"), "workbench/hbm4-bifurcation-lab.html": ("weekly", "0.98"), "workbench/neural-pde-ood.html": ("weekly", "0.95"), "workbench/cosmo-tensions.html": ("weekly", "0.95"), "workbench/navier-stokes-cavity.html": ("weekly", "0.95"), "workbench/two-phase-chf.html": ("weekly", "0.95"), "diligence.html": ("weekly", "0.98"), "traceproof.html": ("weekly", "0.99"), "phyx-verifier.html": ("weekly", "0.98"), "gridproof.html": ("weekly", "0.98"), "coolops.html": ("weekly", "0.99"), "pnn.html": ("weekly", "0.99"), "rlvr.html": ("weekly", "0.99"), "lawbench.html": ("weekly", "0.98"), "lab.html": ("weekly", "1.0"), "services.html": ("weekly", "0.95"), "impact.html": ("weekly", "0.95"),
           "quantum-lab.html": ("weekly", "0.95"), "gpu-datacenter-physics.html": ("weekly", "0.95"),
           "quantum-cfd-ml.html": ("weekly", "0.95"), "fusion-mhd-ml.html": ("weekly", "0.95"),
           "research.html": ("monthly", "0.9"), "quantum-worlds.html": ("monthly", "0.9"),
           "essays.html": ("weekly", "0.9"),
           "essays/why-neural-pdes-fail-ood.html": ("monthly", "0.85"),
           "essays/32-hi-hbm-thermal-runaway.html": ("monthly", "0.85"),
           "essays/string-compactifications-numerical-stability.html": ("monthly", "0.85"),
           "research-notes.html": ("daily", "0.9"),
           "publications.html": ("weekly", "0.9"), "work.html": ("monthly", "0.85"),
           "about.html": ("monthly", "0.85"), "contact.html": ("monthly", "0.85")}
    urls = list(pri)
    urls += [f"projects/{p['slug']}.html" for p in PROJECTS if not p.get("href")]
    urls.append("research/kahler-stability-wall/")
    seen_urls = set(urls)
    for built_path, is_noindex in BUILT:
        if is_noindex or built_path == "404.html" or built_path in seen_urls:
            continue
        urls.append(built_path)
        seen_urls.add(built_path)
    body = ""
    for u in urls:
        default_cf = ("weekly", "0.8") if u.startswith(("research-notes/", "workbench/")) else ("monthly", "0.6")
        cf, pr = pri.get(u, default_cf)
        body += f"  <url><loc>{SITE}{'' if u == 'index.html' else u}</loc><lastmod>{BUILD_DATE}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n"
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n', "utf8", newline="\n")
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "GPTBot", "ClaudeBot", "PerplexityBot"]
    private_disallow = "Disallow: /os.html\nDisallow: /dashboard.html\nDisallow: /private.html\n"
    robots = f"User-agent: *\nAllow: /\n{private_disallow}\n" + "".join(f"User-agent: {b}\nAllow: /\n{private_disallow}\n" for b in bots) + f"Sitemap: {SITE}sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots, "utf8", newline="\n")


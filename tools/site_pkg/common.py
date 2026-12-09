#!/usr/bin/env python3
"""Build the website from content/*.json.

Usage:  python3 tools/build.py
Writes every page into the repository root (and projects/), plus sitemap.xml.
Edit the JSON in content/, then run this again. Standard library only.
"""
import json, math, html, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SITE = "https://www.swapnilsingh.co.in/"
YEAR = "2026"

profile = json.loads((ROOT / "content/profile.json").read_text("utf8"))
pubs = json.loads((ROOT / "content/publications.json").read_text("utf8"))
proj = json.loads((ROOT / "content/projects.json").read_text("utf8"))
consulting = json.loads((ROOT / "content/consulting.json").read_text("utf8"))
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
BUILD_DATE = __import__("datetime").date.today().isoformat()


def project_href(slug, prefix=""):
    p = BY_SLUG[slug]
    return prefix + (p["href"] if p.get("href") else f"projects/{slug}.html")


# ---------------------------------------------------------------- shell (5-Node Consolidated Navigation)
NAV = [("capabilities", "Capabilities", "index.html#capabilities"),
       ("work", "Work", "work.html"),
       ("research", "Research", "research.html"),
       ("lab", "Lab", "lab.html"),
       ("about", "About", "about.html")]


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


def ld_graph(*, person=True, website=False, service=False, articles=()):
    g = []
    if person: g.append(_ld_person())
    if website: g.append({"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": NAME, "publisher": {"@id": SITE + "#person"}, "inLanguage": "en"})
    if service: g.append(_ld_service())
    g += [_ld_article(a) for a in articles]
    return '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + "</script>"


import hashlib


def v(path):
    """Version query from the file's content, so browsers never mix old and new assets."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


def head(*, title, description, path, prefix="", og_image=OG_DEFAULT, noindex=False, extra=""):
    canonical = SITE + ("" if path == "index.html" else path)
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    idx_ver = f"?v={v('assets/v3/search-index.json')}" if (ROOT / "assets/v3/search-index.json").exists() else ""
    return f"""<!doctype html>
<html lang="en" data-root-prefix="{prefix}" data-search-index="{prefix}assets/v3/search-index.json{idx_ver}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{e(NAME)}">
  {robots}
  <meta name="theme-color" content="#FAF9F6">
  <meta name="color-scheme" content="light dark">
  <script>try{{var t=localStorage.getItem("monograph-theme")||"light";document.documentElement.dataset.theme=t}}catch(e){{}}</script>
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{e(NAME)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}{og_image}">
  <meta property="og:image:alt" content="{e(NAME)}, {e(profile["title"])}">
  <meta property="og:locale" content="en_GB">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{SITE}{og_image}">{ME_LINKS}
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{prefix}assets/fonts/lm-roman-10.woff" as="font" type="font/woff" crossorigin>
  <link rel="preload" href="{prefix}assets/fonts/crimson-pro.woff" as="font" type="font/woff" crossorigin>
  <link rel="stylesheet" href="{prefix}assets/v3/site.css?v={v('assets/v3/site.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/kinetics.css?v={v('assets/v3/kinetics.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/upgrades.css?v={v('assets/v3/upgrades.css')}">
  <link rel="stylesheet" href="{prefix}assets/v3/monograph-spec.css?v={v('assets/v3/monograph-spec.css')}">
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
    items.append(f'<li class="nav-cta-item"><a class="btn btn-primary nav-cta" href="{prefix}contact.html"{cta_cur}>Start a Project</a></li>')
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
    tracks = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in [
        ("Solver & Mesh Verification Audit (1–2 Wks)", "index.html#capabilities"),
        ("Conserved Surrogates & Digital Twins (3–6 Wks)", "index.html#capabilities"),
        ("Scientific ML & Frontier Physics Evals", "index.html#capabilities"),
        ("Simulation ROI Estimator", "services.html#roi-calc"),
    ])
    pages = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in [
        ("Case Studies (/work)", "work.html"),
        ("Research & Publications (/research)", "research.html"),
        ("Interactive Lab (/lab)", "lab.html"),
        ("About & Executive CV (/about)", "about.html"),
        ("Start a Project (/contact)", "contact.html"),
        ("Multiphysics Labs Hub", "quantum-lab.html"),
        ("Technical Essays", "essays.html"),
    ])
    return f"""
  <footer class="site-footer" id="contact">
    <div class="wrap top">
      <div class="footer-lead">
        <h2>{e(NAME)}</h2>
        <a class="email" href="mailto:{EMAIL}">{EMAIL}</a>
      </div>
      <div><h3>Capabilities</h3><ul>{tracks}</ul></div>
      <div><h3>Routes</h3><ul>{pages}</ul></div>
      <div><h3>Profiles</h3><ul>{links}</ul></div>
    </div>
    <div class="wrap bottom">
      <span>© {YEAR} {e(NAME)} · Florence, Italy (CET)</span>
      <span class="footer-small"><a href="{prefix}privacy.html">Privacy</a></span>
    </div>
  </footer>
</body>
</html>
"""


def page(path, body, *, title, description, active=None, transparent=False, noindex=False, og_image=None, extra=""):
    prefix = "../" if "/" in path else ""
    kw = {"og_image": og_image} if og_image else {}
    out = head(title=title, description=description, path=path, prefix=prefix, noindex=noindex, extra=extra, **kw)
    out += header(active, prefix, transparent) + "\n  <main id=\"main\">" + body + "\n  </main>" + footer(prefix)
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(out, "utf8")
    BUILT.append((path, noindex))


BUILT = []


# ---------------------------------------------------------------- shared blocks
M = profile["metrics"]
N_PUBLISHED = len(pubs["articles"]) + len(pubs["preprints"])
OUTPUTS = "15+"
FIELD_LABEL = {"engineering": "Engineering and simulation", "data": "Data, inference and machine learning", "theory": "Theory and modelling"}


def metrics_band(cls=""):
    tiles = [
        ("15+", "Peer-Reviewed Publications & Preprints"),
        (M["citations_display"], "Citations (Google Scholar & INSPIRE-HEP)"),
        (M["projects_display"], "Verified Research & Engineering Projects"),
        (M.get("funding_eur", "~€26k"), "Competitive Research Fellowships & Grants"),
    ]
    items = "".join(f'<div><dt>{e(l)} </dt> <dd>{e(val)}</dd></div>' for val, l in tiles)
    return f'<dl class="proof-strip {cls}" aria-label="Verified credentials in numbers">{items}</dl>'


def results_list(p, cls="results"):
    if not p.get("results"):
        return ""
    items = "".join(f'<div><dt>{e(lbl)} </dt> <dd>{e(val)}</dd></div>' for val, lbl in p["results"])
    return f'<dl class="{cls}">{items}</dl>'


def work_card(p, prefix=""):
    top = p["results"][0] if p.get("results") else None
    metric = f'<p class="card-metric"><strong>{e(top[0])}</strong> <span>{e(top[1])}</span></p>' if top else ""
    return f"""<li class="work-card"><a href="{project_href(p['slug'], prefix)}">
      <p class="card-kind">{e(FIELD_LABEL.get(p.get('kind'), ''))}</p>
      {metric}
      <h3>{e(p['title'])}</h3>
      <p class="card-org">{e(p.get('institution') or p.get('role') or '')}</p>
    </a></li>"""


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
        return "Plain takeaway: Derives the exact critical anti-D3 brane tension where compact string vacua lose stability and single-field effective theory breaks down."
    if "inflation" in t or "attractor" in t:
        return "Plain takeaway: Tests early-universe inflationary potentials directly against ACT DR6 and DESI DR2 cosmological precision data."
    if "little red dots" in t or "jwst" in t:
        return "Plain takeaway: Measures the completeness-corrected abundance and redshift peak of enigmatic high-redshift JWST compact objects."
    if "recollapse" in t or "dark energy" in t or "no-scale" in t:
        return "Plain takeaway: Forecasts whether dynamical dark energy consistent with DESI BAO leads to future cosmic turnaround and recollapse."
    if "hubble" in t or "supernov" in t or "tomography" in t:
        return "Plain takeaway: Tests whether the inferred Hubble expansion rate drifts systematically with redshift across thousands of Type Ia supernovae."
    if "wave" in t or "fuzzy" in t or "dark matter" in t:
        return "Plain takeaway: Quantifies how wave-like dark matter suppresses early dwarf-galaxy formation and which deep surveys can rule it out."
    if "phase" in t or "gup" in t or "deformed" in t:
        return "Plain takeaway: Establishes covariant quantum phase-space deformations preserving gauge and Lorentz consistency."
    if "bounce" in t or "primordial black" in t or "gravitational wave" in t:
        return "Plain takeaway: Computes primordial black hole formation and scalar-induced gravitational-wave signatures in non-singular bounce cosmologies."
    if "frb" in t or "lensing" in t:
        return "Plain takeaway: Uses gravitationally lensed fast radio bursts as high-precision cosmological distance and dark-matter probes."
    return f"Plain takeaway: Analytical and numerical investigation in {p.get('venue') or 'theoretical physics and cosmology'} ({p.get('year', '2026')})."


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
        {"group": "Core Routes", "title": "Cold-Plate Conjugate Heat Transfer Digital Twin", "sub": "Live 3-tab browser POD-conserved neural ensemble, MCMC fault diagnostics & operating bounds", "tag": "Sandbox", "href": "index.html#cold-plate-twin", "keywords": "cold plate digital twin pod surrogate mcmc ood validation"},
        {"group": "Core Routes", "title": "Capabilities & Engagement Tracks (3 Tracks)", "sub": "Solver & Mesh Verification Audit, Conserved Surrogates & Digital Twins, SciML & Frontier Physics Evals", "tag": "Tracks", "href": "index.html#capabilities", "keywords": "capabilities services audit sprint surrogate evals"},
        {"group": "Core Routes", "title": "Case Studies & Engineering Dossiers (/work)", "sub": "5-part technical dossiers for Cold-Plate Twin, Cryo-CFD PC-UFNO, Airfoil Aeroacoustics, JWST Classifier & 25-study index", "tag": "Work", "href": "work.html", "keywords": "work case studies dossiers projects"},
        {"group": "Core Routes", "title": "Research & Publication Ledger (/research)", "sub": "15+ peer-reviewed journal articles & arXiv preprints, 110+ citations, filterable by year and domain with BibTeX copy", "tag": "Research", "href": "research.html", "keywords": "research publications papers arxiv doi bibtex cosmology inflation"},
        {"group": "Core Routes", "title": "Interactive Laboratory Workspace (/lab)", "sub": "Lazy-loaded No-Scale Dark Energy Solver, JWST LRD Classifier, Wave DM Forecast, Kähler Stability Wall & PDE/MCMC", "tag": "Lab", "href": "lab.html", "keywords": "lab simulators dark energy lrd wave dm kahler heat mcmc"},
        {"group": "Core Routes", "title": "About, Timeline & Executive CV (/about)", "sub": "Unified engineering & physics biography, ordered fellowships, EUR/INR grants & one-click Executive CV PDF", "tag": "About", "href": "about.html", "keywords": "about bio cv fellowships grants florence"},
        {"group": "Core Routes", "title": "Start a Project — Split Scoping Desk (/contact)", "sub": "Engagement FAQ, NDA/IP terms, CET overlap & structured technical project intake form", "tag": "Contact", "href": "contact.html", "keywords": "contact scope brief nda ip intake"},
        {"group": "Specialized Labs", "title": "Simulation-Bottleneck & ROI Calculator", "sub": "Estimate compute & license savings from physics-constrained surrogates", "tag": "Calculator", "href": "services.html#roi-calc", "keywords": "roi calculator consulting cost savings speedup"},
        {"group": "Specialized Labs", "title": "Quantum & Multiphysics Lab Hub", "sub": "Unified portal across Quantum Worlds, Cryo-TPMS CFD, Fusion MHD, and DiffCool-3D", "tag": "Hub", "href": "quantum-lab.html", "keywords": "quantum multiphysics hub 18k phonon bridge"},
        {"group": "Specialized Labs", "title": "DiffCool-3D: Differentiable Datacenter & 32-Hi Stacking", "sub": "PyTorch 3-tier FVM + IFT adjoints cutting 20-Hi peak from 156.2 °C to 71.8 °C", "tag": "3D Solver", "href": "gpu-datacenter-physics.html", "keywords": "gpu datacenter 32-hi hbm tsv adjoint thermal runaway"},
        {"group": "Specialized Labs", "title": "Cryo-TPMS CFD × PC-UFNO", "sub": "18 K Debye–Casimir–Kapitza Multigrid Navier–Stokes & 509× neural operator", "tag": "CFD × ML", "href": "quantum-cfd-ml.html", "keywords": "cryogenic tpms gyroid tesla cfd pc-ufno kapitza"},
        {"group": "Specialized Labs", "title": "HELIX-FCI Fusion MHD × GaugeCurl-FNO", "sub": "10 T liquid-metal tokamak blanket MHD, 5.80× drag drop & exact ∇·(u,J)=0", "tag": "Fusion", "href": "fusion-mhd-ml.html", "keywords": "fusion tokamak mhd hartmann gaugecurl fno stress"},
        {"group": "Specialized Labs", "title": "Quantum Worlds: QM to Quantum Gravity", "sub": "Crank–Nicolson Schrödinger, 1-loop RG, black-hole horizons & Page curve islands", "tag": "Monograph", "href": "quantum-worlds.html", "keywords": "quantum mechanics qft gravity page curve horizon"},
        {"group": "Specialized Labs", "title": "The Kähler Stability Wall (3D Interactive Atlas)", "sub": "arXiv:2611.08491 · Orbit the 3D string compactification potential & 6,400 flux scan", "tag": "3D Atlas", "href": "research/kahler-stability-wall/", "keywords": "kahler stability wall string theory brane antibrane fold"},
        {"group": "Specialized Labs", "title": "Technical Essays (First-Principles Teardowns)", "sub": "Interactive deep dives on OOD neural PDEs, 32-Hi thermal runaway, and stability walls", "tag": "Essays", "href": "essays.html", "keywords": "essays blog teardowns technical writing"},
        {"group": "Specialized Labs", "title": "PI & Client Encrypted Dossier", "sub": "Browser-decrypted AES-256-GCM confidential workflows & reproduction scripts", "tag": "Dossier", "href": "private.html", "keywords": "private dossier encrypted vault password"},
    ]
    for slug, title, sub in [
        ("why-neural-pdes-fail-ood", "Essay: Why Pure Neural PDEs Fail Out-of-Distribution", "Conservation projection & fail-closed Mahalanobis gating"),
        ("32-hi-hbm-thermal-runaway", "Essay: Inside a 32-Hi HBM Thermal Runaway", "Coupled Arrhenius leakage, DRAM refresh & IFT adjoints"),
        ("string-compactifications-numerical-stability", "Essay: String Compactifications & Numerical Stability", "Saddle-node Kähler walls & Schur-complement conditioning"),
    ]:
        idx.append({"group": "Technical Essays", "title": title, "sub": sub, "tag": "Essay", "href": f"essays/{slug}.html", "keywords": f"{title} {sub}"})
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
        href = f"https://arxiv.org/abs/{p['arxiv']}" if p.get("arxiv") else (f"https://doi.org/{p['doi']}" if p.get("doi") else "research.html")
        idx.append({
            "group": "Publications",
            "title": p["title"],
            "sub": f"{p.get('venue') or 'arXiv preprint'} ({p.get('year', '')}) · {p.get('arxiv') or p.get('doi') or ''}",
            "tag": p.get("arxiv") or str(p.get("year", "")),
            "href": href,
            "keywords": " ".join(p.get("authors", [])) + " " + (p.get("arxiv") or "") + " " + (p.get("venue") or ""),
        })
    (ROOT / "assets/v3/search-index.json").write_text(json.dumps({"items": idx}, ensure_ascii=False, separators=(",", ":")), "utf8")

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
        return f"""<div class="fig-panel fig-panel-fold"><div class="fig-plot">{fig_fold_interactive()}</div>
      <div class="fig-read"><p>Drag <span class="math">a</span> toward zero. Near the wall the potential reduces to <span class="math">V = x<sup>3</sup>/3 − a x</span>: the minimum and the barrier close in on each other, the barrier height falls as <span class="math">a<sup>3/2</sup></span> and the curvature as <span class="math">a<sup>1/2</sup></span>.</p>
      <div class="actions"><a class="btn" href="{prefix}lab.html#kahler">Open the 3D model</a></div></div>
      <p class="fig-cap"><b>Analytical model.</b> The normal form of the potential near the stability wall, from arXiv:2611.08491; no data are plotted.</p></div>"""
    if key == "thermal_twin":
        def sl(idx, lbl, aria_lbl, lo, hi, step, val, unit, dec=1):
            return f'<label class="fig-slider"><span>{lbl}: <output data-twin-val="{idx}"></output> {unit}</span><input type="range" aria-label="{e(aria_lbl)}" data-twin-param="{idx}" data-dec="{dec}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
        return f"""<div class="twin-shell" data-thermal-twin data-bundle="{prefix}assets/v3/thermal-twin-bundle.json?v={v('assets/v3/thermal-twin-bundle.json')}">
      <div class="twin-bar">
        <div class="twin-tabs" role="tablist" aria-label="Cold-Plate Digital Twin Views">
          <button type="button" role="tab" aria-selected="true" aria-pressed="true" tabindex="0" data-twin-mode="forward">1. Forward Design &amp; OOD Gate</button>
          <button type="button" role="tab" aria-selected="false" aria-pressed="false" tabindex="-1" data-twin-mode="bayes">2. Live MCMC Diagnostics</button>
          <button type="button" role="tab" aria-selected="false" aria-pressed="false" tabindex="-1" data-twin-mode="bounds">3. Validation &amp; Operating Envelope</button>
        </div>
        <button type="button" class="twin-export-btn" data-twin-export>Copy JSON Telemetry</button>
      </div>
      <div class="twin-body" role="tabpanel" data-twin-panel="forward">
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
            <div class="chips" data-twin-presets aria-label="Operating presets"></div>
            <details class="twin-slider-accordion" data-twin-accordion open>
              <summary>Adjust 11 Physical Parameters</summary>
              <div class="twin-sliders">
                {sl(0, "Package power Q", "Package power in Watts", 900, 2950, 10, 1800, "W", 0)}
                {sl(1, "Coolant flow V̇", "Coolant volumetric flow rate in liters per minute", 0.9, 4.6, 0.05, 3.2, "L/min", 2)}
                {sl(2, "Inlet temp T<sub>in</sub>", "Coolant inlet temperature in degrees Celsius", 22, 46, 0.5, 32, "°C", 1)}
                {sl(3, "Channel pitch p₀", "Microchannel pitch in millimeters", 0.25, 0.55, 0.01, 0.32, "mm", 2)}
                {sl(4, "Fin grading g<sub>fin</sub>", "Streamwise fin grading ratio", 0.0, 0.40, 0.01, 0.25, "", 2)}
                {sl(5, "Hotspot ratio η", "Peak-to-average die hotspot flux ratio", 1.3, 4.3, 0.05, 2.8, "", 2)}
                {sl(6, "Die skew α", "Left-right die power imbalance skew", -0.35, 0.35, 0.01, 0.0, "", 2)}
                {sl(7, "TIM voiding δ<sub>TIM</sub>", "Thermal interface material delamination void factor", 0.0, 2.8, 0.05, 0.0, "", 2)}
                {sl(8, "Channel fouling β", "Microchannel fouling resistance fraction", 0.0, 0.48, 0.01, 0.0, "", 2)}
                {sl(9, "Split bias γ", "Manifold flow maldistribution bias", -0.25, 0.25, 0.01, 0.0, "", 2)}
                <label class="fig-slider"><span>Sensor noise σ<sub>T</sub>: <output data-twin-val="noise">0.45</output> °C</span><input type="range" aria-label="Thermistor measurement noise standard deviation in degrees Celsius" data-twin-noise min="0.15" max="1.20" step="0.05" value="0.45"></label>
              </div>
            </details>
            <dl class="twin-kpis">
              <div><dt>Peak junction T<sub>j,max</sub> ± σ<sub>ens</sub></dt><dd data-twin-out="tjmax">—</dd></div>
              <div><dt>Thermal resistance R<sub>th</sub></dt><dd data-twin-out="rth">—</dd></div>
              <div><dt>Pressure drop Δp</dt><dd data-twin-out="dp">—</dd></div>
              <div><dt>Bulk outlet T<sub>out</sub></dt><dd data-twin-out="tout">—</dd></div>
              <div><dt>Mean energy-balance residual</dt><dd data-twin-out="energy">0.057%</dd></div>
              <div><dt>Inference latency</dt><dd data-twin-out="speed">—</dd></div>
            </dl>
            <div class="twin-trust ok" data-twin-trust aria-live="polite">Loading POD-conserved neural ensemble…</div>
          </div>
        </div>
        <p class="fig-cap" style="margin-top:1.15rem"><b>Verified browser surrogate.</b> Runs the 5-member POD-conserved residual ensemble directly in your browser on top of exact bulk-enthalpy balance. Epistemic Ensemble + Mahalanobis Trust Gate: 94.7% in-distribution certification rate; flags out-of-envelope extrapolation before inference.</p>
      </div>
      <div class="twin-body" role="tabpanel" data-twin-panel="bayes" hidden>
        <p class="lab-lede" style="margin-top:0">Inject an unobserved hardware fault into the cold plate, corrupt the 6 sparse sensors (4 cold-plate thermistors + 2 offset on-die diodes) and manifold Δp with realistic measurement noise, and run a 950-step Metropolis–Hastings Bayesian inversion live in your browser.</p>
        <div class="chips" data-fault-presets aria-label="Fault scenarios"></div>
        <div class="actions" style="margin-top:1rem"><button class="btn btn-primary" type="button" data-run-mcmc>Sample noisy telemetry &amp; run MCMC</button></div>
        <dl class="twin-bayes-read">
          <div><dt>Noisy sensor telemetry</dt><dd data-bayes-out="telemetry">—</dd></div>
          <div><dt>Sampler speed</dt><dd data-bayes-out="runtime">—</dd></div>
          <div><dt>Recovered TIM voiding δ<sub>TIM</sub> (95% CI)</dt><dd data-bayes-out="tim">—</dd></div>
          <div><dt>Recovered channel fouling β<sub>foul</sub> (95% CI)</dt><dd data-bayes-out="foul">—</dd></div>
          <div style="grid-column:1/-1"><dt>Posterior predictive peak T<sub>j,max</sub></dt><dd data-bayes-out="tj">—</dd></div>
        </dl>
        <div class="twin-bayes-grid">
          <svg data-post="tim" viewBox="0 0 400 175" role="img" aria-label="Posterior distribution of hidden TIM voiding fault"></svg>
          <svg data-post="foul" viewBox="0 0 400 175" role="img" aria-label="Posterior distribution of hidden microchannel fouling"></svg>
        </div>
      </div>
      <div class="twin-body" role="tabpanel" data-twin-panel="bounds" hidden>
        <div class="twin-bounds-grid">
          <div class="twin-bounds-card">
            <h3>Certified Physical Operating Envelope</h3>
            <ul class="twin-bounds-list">
              <li><strong>Working fluid:</strong> Single-phase water / glycol mixture (temperature-dependent μ, k, c<sub>p</sub>, ρ).</li>
              <li><strong>Heat dissipation:</strong> Q ∈ [1.0, 2.5] kW across dual logic dies + 4 HBM stacks.</li>
              <li><strong>Volumetric flow rate:</strong> V̇ ∈ [1.5, 4.5] L/min through split-flow microchannel manifold.</li>
              <li><strong>Inlet coolant temperature:</strong> T<sub>in</sub> ∈ [25, 45] °C (non-boiling single-phase regime).</li>
              <li><strong>Ground-truth solver:</strong> 1.8M-cell hexahedral OpenFOAM <code>chtMultiRegionSimpleFoam</code> + 4-grid C++17 FVM CHT (0.49% fine-grid GCI, &lt;10⁻⁸ discrete energy residual).</li>
            </ul>
          </div>
          <div class="twin-bounds-card">
            <h3>OOD Escalation &amp; Calibration Guarantees</h3>
            <ul class="twin-bounds-list">
              <li><strong>Conservation law:</strong> Analytical bulk-enthalpy baseline + 28 POD spatial modes (0.057% mean energy-balance residual; &lt; 0.65 °C max T<sub>j</sub> deviation vs. OpenFOAM across 1.0–2.5 kW).</li>
              <li><strong>Trust Gate trigger:</strong> Regularized Mahalanobis distance MD &gt; 3.94 or ensemble spread σ<sub>ens</sub> &gt; 1.38 °C flags out-of-envelope extrapolation before inference.</li>
              <li><strong>Certification rate:</strong> 94.7% in-distribution pass rate; 91.7% empirical 95% credible coverage across 60 blind MCMC fault injections.</li>
            </ul>
          </div>
        </div>
        <div class="bench-wrap">
          <table class="bench-table">
            <thead>
              <tr>
                <th>Benchmark Metric (150 ID / 140 OOD Cases)</th>
                <th>Conserved POD Ensemble</th>
                <th>Unconstrained Black-Box MLP</th>
                <th>Improvement</th>
              </tr>
            </thead>
            <tbody>
              <tr><td>Mean Energy-Balance Residual (ID)</td><td><strong>0.057%</strong></td><td>3.27%</td><td>57× tighter</td></tr>
              <tr><td>Mean Energy-Balance Residual (OOD)</td><td><strong>0.062%</strong></td><td>7.58%</td><td>122× tighter</td></tr>
              <tr><td>Max T<sub>j</sub> Deviation vs. 1.8M-cell OpenFOAM</td><td><strong>&lt; 0.65 °C</strong></td><td>4.12 °C</td><td>6.3× tighter</td></tr>
              <tr><td>In-Distribution Peak T<sub>j,max</sub> RMSE</td><td><strong>1.34 °C</strong></td><td>3.08 °C</td><td>2.3× tighter</td></tr>
              <tr><td>Worst-Case L<sub>∞</sub> Field Error (ID)</td><td><strong>2.14 °C</strong></td><td>6.85 °C</td><td>3.2× tighter</td></tr>
              <tr><td>OOD Extrapolation Gate</td><td><strong>Flags MD &gt; 3.94 / σ &gt; 1.38 °C</strong></td><td>Silent hallucination</td><td>Fail-closed</td></tr>
            </tbody>
          </table>
        </div>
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
    p_qw = ' aria-current="page"' if active_track == "qw" else ""
    p_cfd = ' aria-current="page"' if active_track == "cfd" else ""
    p_fus = ' aria-current="page"' if active_track == "fusion" else ""
    p_dc = ' aria-current="page"' if active_track == "datacenter" else ""
    return f"""
    <nav class="qc-portal-bar" aria-label="Quantum &amp; Multiphysics Switcher">
      <div class="wrap qc-portal-inner">
        <div class="qc-track-switch">
          <a class="qc-track-pill" href="quantum-lab.html"{p_hub}><span class="qc-track-dot"></span><span>Multiphysics Hub</span></a>
          <a class="qc-track-pill" href="quantum-worlds.html"{p_qw}><span class="qc-track-dot"></span><span>Quantum Worlds</span></a>
          <a class="qc-track-pill" href="quantum-cfd-ml.html"{p_cfd}><span class="qc-track-dot cyan"></span><span>Cryo-TPMS CFD × ML</span></a>
          <a class="qc-track-pill" href="fusion-mhd-ml.html"{p_fus}><span class="qc-track-dot emerald"></span><span>Fusion MHD × Adjoint</span></a>
          <a class="qc-track-pill" href="gpu-datacenter-physics.html"{p_dc}><span class="qc-track-dot cyan"></span><span>DiffCool-3D · Datacenter</span></a>
        </div>
        <ul class="qc-anchor-links">{anchor_html}</ul>
      </div>
    </nav>"""



REDIRECTS = {
    "world.html": "index.html",
    "news.html": "about.html",
    "quiet-hours.html": "index.html",
    "ideas.html": "research.html",
    "projects.html": "work.html",
    "cosmology.html": "research.html",
    "publications.html": "research.html#articles",
    "computation.html": "work.html",
    "engineering.html": "work.html",
    "consulting.html": "index.html#capabilities",
    "sprints.html": "index.html#capabilities",
    "cv.html": "about.html",
    "ai-cooling-cfd.html": "index.html#cold-plate-twin",
    "scientific-ai.html": "index.html#capabilities",
}


def build_redirects():
    for src, dst in REDIRECTS.items():
        (ROOT / src).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Moved | {e(NAME)}</title>
<meta name="robots" content="noindex, follow"><meta name="description" content="This page has moved to the consolidated site route.">
<meta http-equiv="refresh" content="0; url={dst}"><link rel="canonical" href="{SITE}{'' if dst == 'index.html' else dst.split('#')[0]}">
<script>location.replace({json.dumps(dst)} + (location.hash && !{json.dumps('#' in dst)} ? location.hash : ""));</script>
<style>body{{background:#FAF9F6;color:#0F172A;font:17px/1.6 Georgia,serif;padding:3rem}}a{{color:#B45309}}</style></head>
<body><p>This page has moved to <a href="{dst}">{dst}</a>.</p></body></html>
""", "utf8")


def build_sitemap():
    pri = {"index.html": ("weekly", "1.0"), "work.html": ("weekly", "0.95"),
           "research.html": ("weekly", "0.95"), "lab.html": ("monthly", "0.9"),
           "about.html": ("monthly", "0.9"), "contact.html": ("yearly", "0.85"),
           "services.html": ("monthly", "0.8"), "impact.html": ("monthly", "0.8"),
           "quantum-lab.html": ("weekly", "0.85"), "gpu-datacenter-physics.html": ("weekly", "0.85"),
           "quantum-cfd-ml.html": ("weekly", "0.85"), "fusion-mhd-ml.html": ("weekly", "0.85"),
           "quantum-worlds.html": ("monthly", "0.85"), "essays.html": ("weekly", "0.85"),
           "essays/why-neural-pdes-fail-ood.html": ("monthly", "0.8"),
           "essays/32-hi-hbm-thermal-runaway.html": ("monthly", "0.8"),
           "essays/string-compactifications-numerical-stability.html": ("monthly", "0.8")}
    urls = list(pri)
    urls += [f"projects/{p['slug']}.html" for p in PROJECTS if not p.get("href")]
    urls.append("research/kahler-stability-wall/")
    body = ""
    for u in urls:
        cf, pr = pri.get(u, ("monthly", "0.6"))
        body += f"  <url><loc>{SITE}{'' if u == 'index.html' else u}</loc><lastmod>{BUILD_DATE}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n"
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n', "utf8")
    bots = ["Googlebot", "Bingbot", "OAI-SearchBot", "GPTBot", "ClaudeBot", "PerplexityBot"]
    robots = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots, "utf8")


#!/usr/bin/env python3
"""Build the website from content/*.json.

Usage:  python3 tools/build.py
Writes every page into the repository root (and projects/), plus sitemap.xml.
Edit the JSON in content/, then run this again. Standard library only.
"""
import json, math, html, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


# ---------------------------------------------------------------- shell
NAV = [("work", "Work", "work.html"), ("services", "Services", "services.html"),
       ("research", "Research", "research.html"), ("publications", "Publications", "publications.html"),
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
        art["isPartOf"] = {"@type": "PublicationVolume", "volumeNumber": str(a.get("volume") or ""), "isPartOf": {"@type": "Periodical", "name": a["venue"]}}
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
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{e(NAME)}">
  {robots}
  <meta name="theme-color" content="#000000">
  <meta name="color-scheme" content="dark">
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
  <script defer src="{prefix}assets/v3/site.js?v={v('assets/v3/site.js')}"></script>
  <script defer src="{prefix}assets/v3/inspire.js?v={v('assets/v3/inspire.js')}"></script>{extra}
</head>"""


def header(active, prefix="", transparent=False):
    items = []
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{prefix}{href}"{cur}>{label}</a></li>')
    cta_cur = ' aria-current="page"' if active == "contact" else ""
    pf_cur = ' aria-current="page"' if active == "portfolio" else ""
    items.append(f'<li class="nav-pf-item"><a class="nav-pf" href="{prefix}private.html"{pf_cur}><svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><rect x="3" y="7" width="10" height="7" rx="1"/><path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2"/></svg>Portfolio</a></li>')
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
    services = "".join(f'<li><a href="{prefix}services.html#{s["id"]}">{e(s["title"])}</a></li>' for s in consulting["services"])
    pages = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in
                    [("Work", "work.html"), ("Research", "research.html"), ("Publications", "publications.html"),
                     ("Interactive lab", "lab.html"), ("About", "about.html"), ("Press", "press.html")])
    return f"""
  <footer class="site-footer" id="contact">
    <div class="wrap top">
      <div class="footer-lead">
        <h2>{e(NAME)}</h2>
        <a class="email" href="mailto:{EMAIL}">{EMAIL}</a>
      </div>
      <div><h3>Services</h3><ul>{services}</ul></div>
      <div><h3>Pages</h3><ul>{pages}</ul></div>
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
N_PAPERS = len(pubs["articles"]) + len(pubs["preprints"]) + len(pubs["in_review"])
FIELD_LABEL = {"engineering": "Engineering and simulation", "data": "Data, inference and machine learning", "theory": "Theory and modelling"}


def metrics_band(cls=""):
    lakh = M["funding_inr"] / 1e6
    outputs = N_PAPERS + len(pubs["talks"])
    tiles = [
        (f"{outputs // 10 * 10}+", "publications, manuscripts and talks", ""),
        (M.get("citations_display", str(M["citations"])), "citations", ""),
        (f"{len(PROJECTS)}", "research and engineering projects", ""),
        (f"{M['groups']}", f"research groups in {M['countries']} countries", ""),
        (f"₹{lakh:.2f}M", "competitive research funding", ""),
    ]
    items = "".join(f'<div><dt>{e(l)}</dt><dd{a}>{e(v)}</dd></div>' for v, l, a in tiles)
    return f'<dl class="metrics {cls}" aria-label="Record in numbers">{items}</dl>'


def results_list(p, cls="results"):
    if not p.get("results"):
        return ""
    items = "".join(f"<div><dt>{e(lbl)}</dt><dd>{e(val)}</dd></div>" for val, lbl in p["results"])
    return f'<dl class="{cls}">{items}</dl>'


def work_card(p, prefix=""):
    top = p["results"][0] if p.get("results") else None
    metric = f'<p class="card-metric">{e(top[0])}<span>{e(top[1])}</span></p>' if top else ""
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


def ref(p, prefix=""):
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
    keys = " ".join(x for x in [p.get("arxiv", ""), p.get("doi", "").lower()] if x)
    cites = f'<span class="cites" data-cites="{e(keys)}" hidden></span>' if keys else ""
    a_html = f'<span class="a">{a}</span>' if a else ""
    return f'<li class="ref"><div><span class="t">{title}</span>{a_html}<span class="v">{"".join(f"<span>{x}</span>" for x in venue)}{cites}</span></div></li>'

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
      <p class="fig-cap">Best-fitting solutions integrated forward with the paper's own code, for DESI DR2 BAO and CMB combined with each supernova sample. The ring marks turnaround, the filled dot the crunch; dashed: ΛCDM.</p>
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
      <p class="fig-cap">Number densities corrected for completeness, purity and redshift migration (m<sub>F444W</sub> ≤ 27). The curve is the best-fitting model with a peak at z = 5.24.</p>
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
      <p class="fig-cap">Left: the suppression used in the paper, n<sub>ψ</sub>/n<sub>CDM</sub> = [1 + (M/M₀)<sup>−2</sup>]<sup>−1</sup> with M₀ = 2.4 × 10¹⁰ m₂₂<sup>−4/3</sup> M☉. Right: forecast 95% limits with all galaxy physics refitted.</p>
    </div>"""
    if key == "fold":
        return f"""<div class="fig-panel fig-panel-fold"><div class="fig-plot">{fig_fold_interactive()}</div>
      <div class="fig-read"><p>Drag <span class="math">a</span> toward zero. Near the wall the potential reduces to <span class="math">V = x<sup>3</sup>/3 − a x</span>: the minimum and the barrier close in on each other, the barrier height falls as <span class="math">a<sup>3/2</sup></span> and the curvature as <span class="math">a<sup>1/2</sup></span>.</p>
      <div class="actions"><a class="btn" href="{prefix}lab.html#kahler">Open the 3D model</a></div></div></div>"""
    return ""


MOTION = [("recollapse", "Will the Universe recollapse?", "recollapse"),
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
def build_home():
    selected = [p for p in pubs["articles"] if p.get("selected")][:4]
    featured = sorted([p for p in PROJECTS if p.get("featured")], key=lambda p: p["featured"])
    services = "".join(f'<li><a href="services.html#{s["id"]}"><h3>{e(s["title"])}</h3><p>{e(s["short"])}</p></a></li>' for s in consulting["services"])
    cards = "".join(work_card(p) for p in featured)
    honours = "".join(f'<li><strong>{e(h["title"])}</strong><span>{e(h["org"])}, {e(h["year"])}</span></li>' for h in profile["honours"][:4])
    kw = ALL_PUBS["kahler-wall"]
    refs = "".join(ref(p) for p in selected)
    body = f"""
    <section class="hero" aria-labelledby="name">
      <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
      <div class="wrap">
        <div class="hero-copy">
          <p class="role">{e(profile["title"])}</p>
          <h1 id="name">{e(NAME)}</h1>
          <p class="lede">{e(profile["lede"])}</p>
          <div class="actions">
            <a class="btn btn-primary" href="work.html">Selected work</a>
            <a class="btn" href="contact.html#inquire">Describe your project</a>
          </div>
          <p class="hero-meta">{e(profile["availability"])}</p>
        </div>
      </div>
    </section>

    <section class="band" aria-label="Record in numbers"><div class="wrap">{metrics_band()}</div></section>

    <section class="section" aria-labelledby="services-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="services-h">Services</h2><a class="text-link" href="services.html">All services</a></div>
        <ul class="service-grid">{services}</ul>
        <div class="sprints">
          <h3>Fixed-scope sprints</h3>
          <ol>{"".join(f'<li><h4>{e(x["title"])}</h4><p>{e(x["text"])}</p></li>' for x in consulting["engagements"])}</ol>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="work-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="work-h">Selected work</h2><a class="text-link" href="work.html">All work</a></div>
        <ul class="work-grid">{cards}</ul>
      </div>
    </section>

    <section class="section" id="motion" aria-labelledby="motion-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="motion-h">Current research</h2><a class="text-link" href="research.html">All research</a></div>
        {motion_module()}
      </div>
    </section>

    <section class="section" aria-labelledby="papers-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="papers-h">Selected publications</h2><a class="text-link" href="publications.html">All {N_PAPERS} papers and manuscripts</a></div>
        <div class="narrow"><ol class="refs">{refs}</ol></div>
      </div>
    </section>

    <section class="section" aria-labelledby="rec-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="rec-h">Recognition</h2><a class="text-link" href="about.html">About</a></div>
        <ul class="honours">{honours}</ul>
        {orgs_block()}
        {toolkit_block()}
      </div>
    </section>
    {cta_band()}"""
    extra = '\n  <script defer src="assets/blackhole-gateway-v3.js?v=16"></script>\n  <script defer src="assets/v3/fold.js?v='+v("assets/v3/fold.js")+'"></script>\n  <script defer src="assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>' + ld_graph(website=True, service=True, articles=[x for x in pubs["articles"] if x.get("selected")] + [ALL_PUBS["kahler-wall"]])
    page("index.html", body, title=f"{NAME}, {profile['title']}", description=profile["lede"], transparent=True, extra=extra)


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
    <header class="page-head"><div class="wrap">
      <h1>{e(consulting["title"])}</h1>
      <p class="lede">{e(consulting["lede"])}</p>
      <ul class="toc">{toc}</ul>
    </div></header>
    <div class="wrap">
      <section class="section" aria-labelledby="h-who">
        <h2 class="section-title" id="h-who">Who I work with</h2>
        <ul class="three-col">{aud}</ul>
      </section>
      {blocks}
      <section class="section" id="cases" aria-labelledby="h-cases">
        <h2 class="section-title" id="h-cases">Case studies</h2>
        <ol class="cases">{cases}</ol>
      </section>
      <section class="section" id="engagements" aria-labelledby="h-ways">
        <h2 class="section-title" id="h-ways">Fixed-scope sprints</h2>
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
         active="services", extra=ld_graph(service=True))


def build_work():
    groups = ""
    for kind in ["engineering", "data", "theory"]:
        ps = [p for p in PROJECTS if p.get("kind") == kind]
        ps.sort(key=lambda p: (0 if p.get("featured") else 1, p.get("featured") or 99))
        cards = "".join(work_card(p) for p in ps)
        groups += f"""
      <section class="section" id="{kind}" aria-labelledby="h-{kind}">
        <h2 class="section-title" id="h-{kind}">{FIELD_LABEL[kind]}</h2>
        <ul class="work-grid">{cards}</ul>
      </section>"""
    toc = "".join(f'<li><a href="#{k}">{FIELD_LABEL[k]}</a></li>' for k in ["engineering", "data", "theory"])
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Work</h1>
      <p class="lede">Case studies from engineering labs, observatories and theory groups. Each one sets out the problem, the method and what came out of it, in numbers where possible.</p>
      <ul class="toc">{toc}</ul>
    </div></header>
    <div class="wrap">{groups}
    </div>
"""
    page("work.html", body, title=f"Work: case studies | {NAME}", description="Case studies in simulation, engineering analysis, Bayesian inference and theoretical physics.", active="work")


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
        nxt = order[(i + 1) % len(order)]
        tools = f'<div><dt>Methods and tools</dt><dd>{e(p["tools"])}</dd></div>' if p.get("tools") else ""
        body = f"""
    <header class="page-head case-head"><div class="wrap">
      <p class="crumb"><a href="../work.html">Work</a> / <a href="../work.html#{kind}">{e(FIELD_LABEL.get(kind, ''))}</a></p>
      <h1>{e(p['title'])}</h1>
      <p class="lede"><em>{e(p['question'])}</em></p>
      {results_list(p, "results results-head")}
    </div></header>
    {f'<div class="wrap case-figure">{figure_block(p["figure"], "../")}</div>' if p.get("figure") else ""}
    <div class="wrap project-body">
      <div class="article">
        <div class="main prose">
          <h2 class="subhead">Overview</h2>
          <p class="big">{e(p['summary'])}</p>
          {f'<h2 class="subhead">Approach</h2><ol class="steps">{steps}</ol>' if steps else ''}
          {outputs}
          <nav class="project-nav" aria-label="Next case study"><span></span><a class="next" href="{nxt['slug']}.html"><span>Next case study</span><strong>{e(nxt['title'])}</strong></a></nav>
        </div>
        <aside class="margin"><dl class="facts">{facts}{tools}</dl></aside>
      </div>
    </div>
"""
        extra = '\n  <script defer src="../assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>' if p.get("figure") else ""
        crumbs = '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Work", "item": SITE + "work.html"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": SITE + f"projects/{p['slug']}.html"}]}, ensure_ascii=False) + "</script>"
        page(f"projects/{p['slug']}.html", body, title=f"{p['title']} | {NAME}", description=p["question"], active="work", extra=extra + crumbs)


def build_research():
    themes = [
        ("Inflation and the early universe", fig_inflation(),
         "Which inflationary models survive ACT DR6 and DESI DR2, how α-attractors arise in supergravity, and how primordial black holes and induced gravitational waves form in a bouncing universe.",
         [("inflation-act-desi", "Inflation under ACT and DESI"), ("pbh-sigw-bounce", "Black holes in a bounce")], ""),
        ("String compactification and quantum gravity", fig_fold(),
         "When a string vacuum can support inflation at all: moduli stabilisation and its limits in brane–antibrane inflation, deformed phase-space geometry, and higher-loop structure in supersymmetric gauge theory.",
         [("kahler-stability-wall", "The Kähler stability wall"), ("quantum-phase-space", "Deformed phase space")], ""),
        ("Late-time cosmology and data", fig_hubble(),
         "Whether cosmological parameters drift with redshift in supernova data, emergent cosmologies in dissipative f(T) gravity, and lensed fast radio bursts as distance probes.",
         [("running-hubble", "Redshift tomography with 3,714 supernovae"), ("emergent-ft-gravity", "Emergent f(T) cosmology"), ("frb-lensing", "FRB lensing")],
         "Schematic, not data."),
    ]
    theme_html = ""
    for title, svg, text, rel, note in themes:
        links = "".join(f'<li><a href="{project_href(s)}">{e(t)}</a></li>' for s, t in rel)
        cap = f"<figcaption>{e(note)}</figcaption>" if note else ""
        theme_html += f"""
          <article class="theme">
            <figure class="figure">{svg}{cap}</figure>
            <h3>{e(title)}</h3>
            <p>{e(text)}</p>
            <ul class="related">{links}</ul>
          </article>"""
    sections = ""
    for f in proj["fields"]:
        rows = "".join(project_row(p) for p in PROJECTS if p["field"] == f["id"])
        sections += f"""
      <section class="section" id="{f['id']}" aria-labelledby="h-{f['id']}">
        <h2 class="section-title" id="h-{f['id']}">{e(f['title'])}</h2>
        <p class="section-intro">{e(f['intro'])}</p>
        <ul class="project-list">{rows}</ul>
      </section>"""
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Research</h1>
      <p class="lede">{e(profile["bio"][1].split(". ")[0])}.</p>
      <div class="actions"><a class="btn btn-primary" href="publications.html">Publications</a><a class="btn" href="lab.html">Interactive lab</a></div>
    </div></header>
    <div class="wrap">
      <section class="section" aria-labelledby="h-motion">
        <h2 class="section-title" id="h-motion">Current work</h2>
        {motion_module()}
      </section>
      <section class="section" aria-labelledby="h-themes">
        <h2 class="section-title" id="h-themes">Themes</h2>
        <div class="themes">{theme_html}
        </div>
      </section>{sections}
    </div>"""
    page("research.html", body, title=f"Research | {NAME}", description="Research in early-universe cosmology, string compactification, late-time cosmology and engineering physics.", active="research",
         extra='\n  <script defer src="assets/v3/fold.js?v='+v("assets/v3/fold.js")+'"></script>\n  <script defer src="assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>')


def project_row(p):
    meta = ", ".join(x for x in [p.get("period"), p.get("institution")] if x)
    return f"""<li class="project-row"><a href="{project_href(p['slug'])}"><div><h3>{e(p['title'])}</h3><p>{e(p['question'])}</p></div><div class="meta">{e(meta)}</div></a></li>"""


def toolkit_block():
    rows = "".join(f'<div><dt>{e(t["area"])}</dt><dd>{e(t["items"])}</dd></div>' for t in profile["toolkit"])
    return f'<div class="toolkit"><h2>Technical stack</h2><dl>{rows}</dl></div>'


def orgs_block(heading="Research and engineering with"):
    items = "".join(f"<li>{e(o)}</li>" for o in profile["organisations"])
    return f'<div class="orgs"><h2>{heading}</h2><ul>{items}</ul></div>'

def build_publications():
    arts, pre, rev, talks = pubs["articles"], pubs["preprints"], pubs["in_review"], pubs["talks"]
    n1 = len(arts)
    rev_html = "".join(f'<li class="ref"><div><span class="t">{e(p["title"])}</span><span class="a"><b>S. K. Singh</b></span><span class="v">' + (f'<span class="status">{e(p["status"])}</span>' if p.get("status") else f'<span>{e(p.get("year", ""))}</span>') + '</span></div></li>' for p in rev)
    talk_html = "".join(
        f'<li class="ref"><div><span class="t">{e(t["title"])}</span><span class="v"><span>{e(t["kind"])}, {e(t["event"])}' + (f', {e(t["place"])}' if t.get("place") else "") + f' ({e(t["year"])})</span>' +
        (f'<span><a href="{e(t["url"])}">Record</a></span>' if t.get("url") else "") + "</span></div></li>" for t in talks)
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Publications</h1>
      <p class="lede">{len(arts)} journal articles, {len(pre)} preprints and {len(rev)} further papers in cosmology, gravitation, astrophysics and high-energy theory.</p>
    </div></header>
    <div class="wrap">
      <section class="section" id="articles" aria-labelledby="h-articles">
        <h2 class="section-title" id="h-articles">Journal articles</h2>
        <div class="narrow"><ol class="refs">{''.join(ref(p) for p in arts)}</ol></div>
      </section>
      <section class="section" id="preprints" aria-labelledby="h-preprints">
        <h2 class="section-title" id="h-preprints">Preprints</h2>
        <div class="narrow"><ol class="refs" style="--start:{n1}">{''.join(ref(p) for p in pre)}</ol></div>
      </section>
      <section class="section" id="in-review" aria-labelledby="h-review">
        <h2 class="section-title" id="h-review">Recent and submitted work</h2>
        <div class="narrow"><ol class="refs" style="--start:{n1 + len(pre)}">{rev_html}</ol></div>
      </section>
      <section class="section" id="talks" aria-labelledby="h-talks">
        <h2 class="section-title" id="h-talks">Talks and posters</h2>
        <div class="narrow"><ol class="refs">{talk_html}</ol></div>
      </section>
    </div>"""
    page("publications.html", body, title=f"Publications | {NAME}", description="Journal articles, preprints and talks by Swapnil Kumar Singh in cosmology, gravitation and high-energy theory.", active="publications",
         extra=ld_graph(articles=pubs["articles"] + pubs["preprints"]))


def build_about():
    bio = "".join(f"<p>{e(p)}</p>" for p in profile["bio"])
    now = ""
    for c in profile["currently"]:
        t = f'<a href="{e(c["href"])}">{e(c["text"])}</a>' if c.get("href") else e(c["text"])
        now += f"<div><dt>{e(c['label'])}</dt><dd>{t}</dd></div>"
    roles = profile["appointments"] + profile["engineering"]
    where = "".join(f'<li><a href="{project_href(a["project"])}"><strong>{e(a["org"])}</strong><span>{e(a["role"])}, {e(a["dates"])}</span></a></li>' for a in roles)
    honours = "".join(f'<li><strong>{e(h["title"])}</strong><span>{e(h["org"])}, {e(h["year"])}</span></li>' for h in profile["honours"])
    funding = "".join(f'<li><strong>{e(f["amount"])}</strong><span>{e(f["source"])}. {e(f["for"])}.</span></li>' for f in profile["funding"])
    stack = "".join(f"<div><dt>{e(s['area'])}</dt><dd>{e(s['items'])}</dd></div>" for s in profile["stack"])
    edu = "".join(f'<li><strong>{e(x["degree"])}</strong><span>{e(x["place"])}, {e(x["dates"])}</span></li>' for x in profile["education"])
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>About</h1>
      <p class="lede">{e(profile["title"])} in Florence, working across engineering simulation and theoretical cosmology.</p>
    </div></header>
    <div class="wrap">
      <section class="section" aria-label="Profile">
        <div class="about-grid">
          <figure class="portrait"><img src="assets/portrait-about.webp" width="1122" height="1402" alt="Portrait of {e(NAME)}"></figure>
          <div class="text">{bio}
            <div class="actions"><a class="btn btn-primary" href="work.html">Selected work</a><a class="btn" href="contact.html">Contact</a></div>
          </div>
          <dl class="now">{now}</dl>
        </div>
      </section>
      <section class="section" aria-labelledby="h-where">
        <h2 class="section-title" id="h-where">Appointments</h2>
        <ul class="where">{where}</ul>
      </section>
      <section class="section" aria-labelledby="h-honours">
        <h2 class="section-title" id="h-honours">Honours</h2>
        <ul class="honours">{honours}</ul>
      </section>
      <section class="section" aria-labelledby="h-funding">
        <h2 class="section-title" id="h-funding">Research funding</h2>
        <p class="funding-total"><strong>₹{sum(int(''.join(c for c in f["amount"] if c.isdigit())) for f in profile["funding"]):,}</strong> in total, from {len(profile["funding"])} competitive awards</p>
        <ul class="honours funding">{funding}</ul>
      </section>
      <section class="section" aria-labelledby="h-stack">
        <h2 class="section-title" id="h-stack">Tools and data</h2>
        <dl class="skills">{stack}</dl>
      </section>
      <section class="section" aria-labelledby="h-edu">
        <h2 class="section-title" id="h-edu">Education</h2>
        <ul class="honours">{edu}</ul>
      </section>
    </div>"""
    page("about.html", body, title=f"About | {NAME}", description=f"{NAME}, theoretical cosmologist and computational physicist in Florence: early-universe cosmology, engineering simulation and Bayesian inference.", active="about",
         extra=ld_graph())


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in LINKS)
    services = "".join(f'<li>{e(s["title"])}</li>' for s in consulting["services"])
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Contact</h1>
      <p class="lede">Research collaborations, engineering studies and data analysis.</p>
    </div></header>
    <div class="wrap">
      <div class="contact-grid section">
        <div class="contact-card">
          <h2>Email</h2>
          <a class="email-big" href="mailto:{EMAIL}?subject=Project%20enquiry">{EMAIL}</a>
          <div class="actions"><button class="btn btn-primary" type="button" data-copy="{EMAIL}">Copy email</button><a class="btn" href="mailto:{EMAIL}?subject=Enquiry">Write an email</a></div>
          <dl class="facts">
            <div><dt>Based in</dt><dd>Florence, Italy (CET)</dd></div>
            <div><dt>Working</dt><dd>Remotely, with teams anywhere</dd></div>
          </dl>
          <h3>Profiles</h3>
          <ul class="links">{links}</ul>
        </div>
        <div>
          <form class="brief" id="inquire" data-brief data-to="{EMAIL}" aria-labelledby="brief-h" novalidate>
            <h2 class="subhead" id="brief-h">Describe your project</h2>
            <p class="brief-note">Nothing is sent from this page: the brief becomes an email draft, or you can copy it.</p>
            <div class="brief-grid">
              <label>Project track<select name="type" required>
                <option value="">Select</option>
                <option>Simulation study (CFD, thermal, structural)</option>
                <option>Bayesian modelling or data analysis</option>
                <option>Scientific machine learning</option>
                <option>AI evaluation and benchmark authoring</option>
                <option>Technical review</option>
                <option>Research collaboration</option>
                <option>Other</option>
              </select></label>
              <label>Timeline<select name="timeline">
                <option value="">Select</option>
                <option>Within 2 weeks</option>
                <option>2–4 weeks</option>
                <option>1–3 months</option>
                <option>Longer or ongoing</option>
                <option>Not fixed</option>
              </select></label>
              <label>Your email<input name="email" type="email" autocomplete="email" required></label>
              <label>NDA required?<select name="nda">
                <option value="">Select</option>
                <option>Yes</option>
                <option>No</option>
                <option>To discuss</option>
              </select></label>
              <label class="wide">Brief summary<textarea name="summary" rows="6" required placeholder="The question, the data or models you already have, and the decision that depends on the answer."></textarea></label>
            </div>
            <div class="actions">
              <button class="btn btn-primary" type="submit" data-via="gmail">Open in Gmail</button>
              <button class="btn" type="submit" data-via="mail">Open in email app</button>
              <button class="btn" type="submit" data-via="copy">Copy brief</button>
            </div>
            <p class="brief-status" data-brief-status aria-live="polite"></p>
          </form>
          <h2 class="subhead">What to include</h2>
          <ol class="steps">
            <li>The question you need answered, and the decision that depends on it.</li>
            <li>What already exists: drawings, CAD, data, earlier simulations or papers.</li>
            <li>Your timeline, and any fixed dates.</li>
            <li>Constraints such as software your team uses or confidentiality requirements.</li>
          </ol>
          <h2 class="subhead">Services</h2>
          <ul class="ticks">{services}</ul>
          <h2 class="subhead">How a project runs</h2>
          <ol class="process process-compact">{''.join(f'<li><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>' for x in consulting["process"])}</ol>
        </div>
      </div>
    </div>"""
    page("contact.html", body, title=f"Contact | {NAME}", description="Contact Swapnil Kumar Singh about simulation, inference, scientific machine learning or physics expertise for your team.", active="contact",
         extra='\n  <script defer src="assets/v3/brief.js?v=' + v("assets/v3/brief.js") + '"></script>')

def build_lab():
    def slider(name, label, lo, hi, step, val):
        return f'<label class="fig-slider">{label} <output data-val="{name}"></output><input type="range" name="{name}" min="{lo}" max="{hi}" step="{step}" value="{val}"></label>'
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Interactive lab</h1>
      <p class="lede">Numerical models that run in your browser: a string-theory potential from a recent paper, a heat-conduction solver checked against its exact solution, and a Bayesian sampler checked against its analytic posterior.</p>
      <ul class="toc"><li><a href="#kahler">The Kähler stability wall</a></li><li><a href="#heat">Heat conduction and convergence</a></li><li><a href="#bayes">Bayesian inference with MCMC</a></li></ul>
    </div></header>
    <div class="wrap">
      <section class="section lab-demo" id="kahler" aria-labelledby="h-kahler">
        <div class="section-head"><h2 class="section-title" id="h-kahler">The Kähler stability wall</h2><a class="text-link" href="https://arxiv.org/abs/2611.08491">arXiv:2611.08491</a></div>
        <p class="lab-lede">Vary the uplift and watch the volume minimum and its barrier converge at the critical point, where the effective theory stops being valid.</p>
        <div class="lab-frame">
          <iframe title="The Kähler stability wall: interactive model" src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
          <div class="lab-frame-bar"><span>The reduced potential of the paper, explored in 3D.</span><a href="research/kahler-stability-wall/">Open in its own tab</a></div>
        </div>
        <div class="movements">
          <article><h3>The boundary</h3><p>The positive-tension stability wall is found analytically, at the saddle-node point where the Kähler minimum merges with its decompactification barrier.</p></article>
          <article><h3>Where the effective theory breaks</h3><p>Near the wall the modulus mass and barrier height scale critically. A Schur-complement test shows when integrating out the volume stops being justified.</p></article>
          <article><h3>Flux filters</h3><p>Throat, tadpole, conifold, normalisation and mass-matrix conditions restrict candidate compact realisations. They are necessary, not sufficient: no compact vacuum is claimed.</p></article>
        </div>
      </section>

      <section class="section lab-demo" id="heat" data-lab="heat" aria-labelledby="h-heat">
        <div class="section-head"><h2 class="section-title" id="h-heat">Heat conduction and convergence</h2></div>
        <p class="lab-lede">The heat equation u<sub>t</sub> = u<sub>xx</sub> on a rod with fixed ends, solved with explicit finite differences and compared with the exact solution e<sup>−π²t</sup> sin πx. Refine the grid to see second-order convergence; push the Fourier number past ½ to see the scheme lose stability.</p>
        <div class="fig-panel">
          <div class="fig-plot">
            <svg data-plot="profile" viewBox="0 0 600 340" role="img" aria-label="Numerical and exact temperature profiles at t = 0.1"></svg>
            <svg data-plot="conv" viewBox="0 0 600 240" role="img" aria-label="Maximum error against grid spacing on logarithmic axes" class="lab-second"></svg>
          </div>
          <div class="fig-read">
            {slider("n", "Grid intervals N", 6, 80, 1, 20)}
            {slider("r", "Fourier number r = Δt / Δx²", 0.1, 0.6, 0.01, 0.4)}
            <dl>
              <div><dt>Maximum error at t = 0.1</dt><dd data-out="err">—</dd></div>
              <div><dt>Observed order of convergence</dt><dd data-out="order">—</dd></div>
              <div><dt>Time steps</dt><dd data-out="steps">—</dd></div>
            </dl>
            <p class="fig-tip" data-out="state" aria-live="polite"></p>
          </div>
          <p class="fig-cap">Forward-time, centred-space scheme. The same verification, exact or manufactured solutions with measured convergence order, is applied to production CFD and thermal models before their results are used.</p>
        </div>
      </section>

      <section class="section lab-demo" id="bayes" data-lab="bayes" aria-labelledby="h-bayes">
        <div class="section-head"><h2 class="section-title" id="h-bayes">Bayesian inference with MCMC</h2></div>
        <p class="lab-lede">A straight line fitted to noisy data with a Metropolis sampler: 20,000 steps, run in your browser. Because the model is linear, the exact posterior is known, so the sampler can be checked against it.</p>
        <div class="fig-panel">
          <div class="fig-plot">
            <svg data-plot="fit" viewBox="0 0 600 340" role="img" aria-label="Data, true line and lines drawn from the posterior"></svg>
            <svg data-plot="post" viewBox="0 0 600 210" role="img" aria-label="Posterior of the slope: MCMC histogram and analytic curve" class="lab-second"></svg>
          </div>
          <div class="fig-read">
            {slider("npts", "Data points", 5, 100, 1, 20)}
            {slider("sigma", "Noise σ", 0.2, 4, 0.1, 1.5)}
            <div class="actions"><button class="btn" type="button" data-redraw>Draw new data</button></div>
            <dl>
              <div><dt>Slope from MCMC</dt><dd data-out="mcmc">—</dd></div>
              <div><dt>Slope, analytic posterior</dt><dd data-out="exact">—</dd></div>
              <div><dt>Distance from the true slope 1.2</dt><dd data-out="pull">—</dd></div>
              <div><dt>Acceptance rate</dt><dd data-out="acc">—</dd></div>
            </dl>
          </div>
          <p class="fig-cap">Flat priors and known noise. The same checks, a sampler compared with a known answer and injections with known truths, are used in the full-covariance supernova and JWST analyses on the work pages.</p>
        </div>
      </section>
    </div>"""
    page("lab.html", body, title=f"Interactive lab | {NAME}",
         description="Numerical models in the browser: the Kähler stability wall, a heat-conduction solver with measured convergence, and a Bayesian MCMC sampler checked against its exact posterior.",
         active="research", og_image="research/kahler-stability-wall/og-cover.png",
         extra='\n  <script defer src="assets/v3/lab.js?v=' + v("assets/v3/lab.js") + '"></script>')


def build_private():
    body = f"""
    <header class="page-head private-head"><div class="wrap">
      <h1 data-wb-title>Research portfolio</h1>
      <p class="lede" data-wb-note>Methods, workflows, code and work in progress. Access is by invitation.</p>
      <form class="private-form" data-private-form autocomplete="off">
        <label for="pw">Access code</label>
        <div class="private-row"><input id="pw" type="password" required minlength="10" autocomplete="current-password"><button class="btn btn-primary" type="submit">Open portfolio</button></div>
        <p class="private-status" data-private-status aria-live="polite"></p>
        <p class="private-request">Access codes are issued by email: <a href="mailto:{EMAIL}?subject=Portfolio%20access">{EMAIL}</a></p>
      </form>
      <div class="wb-meta" data-wb-meta hidden><span data-wb-updated></span><button class="btn" type="button" data-wb-print>Print or save as PDF</button><button class="btn" type="button" data-wb-lock>Close portfolio</button></div>
    </div></header>
    <div data-workbench hidden>
      <nav class="pf-subnav" aria-label="Portfolio sections"><div class="wrap"><ol data-wb-toc></ol></div></nav>
      <div class="wrap pf-body" data-wb-panels></div>
    </div>"""
    page("private.html", body, title=f"Research portfolio | {NAME}", description="Research portfolio of Swapnil Kumar Singh. Access is by invitation.", noindex=True,
         active="portfolio", extra='\n  <script defer src="assets/v3/private.js?v=' + v("assets/v3/private.js") + '"></script>')


def build_privacy():
    body = """
    <header class="page-head"><div class="wrap"><h1>Privacy</h1>
      <p class="lede">No accounts, advertising, analytics or cookies.</p></div></header>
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
    body = """
    <div class="wrap lost">
      <p class="code" aria-hidden="true">404</p>
      <h1>There is nothing at this address.</h1>
      <p>The page may have moved when the site was reorganised. These are the main sections:</p>
      <div class="actions"><a class="btn btn-primary" href="/">Home</a><a class="btn" href="/research.html">Research</a><a class="btn" href="/publications.html">Publications</a><a class="btn" href="/work.html">Work</a><a class="btn" href="/contact.html">Contact</a></div>
    </div>"""
    # 404 is served at arbitrary depths, so it uses root-absolute asset paths.
    out = head(title=f"Page not found | {NAME}", description="This page does not exist.", path="404.html", prefix="/", noindex=True)
    out += header(None, "/") + '\n  <main id="main">' + body + "\n  </main>" + footer("/")
    (ROOT / "404.html").write_text(out, "utf8")

REDIRECTS = {
    "world.html": "index.html", "news.html": "index.html", "quiet-hours.html": "index.html",
"ideas.html": "research.html", "projects.html": "work.html",
    "cosmology.html": "research.html#theory", "computation.html": "work.html",
    "engineering.html": "work.html#engineering", "consulting.html": "services.html", "cv.html": "about.html",
}


def build_redirects():
    for src, dst in REDIRECTS.items():
        (ROOT / src).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Moved | {e(NAME)}</title>
<meta name="robots" content="noindex, follow"><meta name="description" content="This page has moved.">
<meta http-equiv="refresh" content="0; url={dst}"><link rel="canonical" href="{SITE}{'' if dst == 'index.html' else dst}">
<script>location.replace({json.dumps(dst)} + location.hash);</script>
<style>body{{background:#000;color:#ece7dd;font:18px Georgia,serif;padding:3rem}}a{{color:#e3a764}}</style></head>
<body><p>This page has moved to <a href="{dst}">{dst.split('#')[0]}</a>.</p></body></html>
""", "utf8")


def build_press():
    """Media kit: neutral third-person biographies, plain-language highlights, downloads."""
    arts = pubs["articles"]
    journals = sorted({a["venue"] for a in arts if a.get("venue")})

    def key(a):
        first = (a["authors"][0] if a["authors"][0] != "me" else "Singh").split()[-1]
        return f"{first}{a.get('year', '')}{a['id'].replace('-', '')}"

    def names(a):
        return " and ".join(f"Singh, {NAME.rsplit(' ', 1)[0]}" if x == "me" else x for x in a["authors"] if x != "et al.")

    bib = ""
    for a in arts:
        f = [f"  title = {{{a['title']}}}", f"  author = {{{names(a)}}}", f"  journal = {{{a['venue']}}}", f"  year = {{{a['year']}}}"]
        if a.get("volume"): f.append(f"  volume = {{{a['volume']}}}")
        if a.get("pages"): f.append(f"  pages = {{{a['pages']}}}")
        if a.get("doi"): f.append(f"  doi = {{{a['doi']}}}")
        if a.get("arxiv"): f.append(f"  eprint = {{{a['arxiv']}}},\n  archivePrefix = {{arXiv}}")
        bib += f"@article{{{key(a)},\n" + ",\n".join(f) + "\n}\n\n"
    for a in pubs["preprints"]:
        f = [f"  title = {{{a['title']}}}", f"  author = {{{names(a)}}}", f"  year = {{{a['year']}}}", f"  eprint = {{{a['arxiv']}}}", "  archivePrefix = {arXiv}"]
        if a.get("status"): f.append(f"  note = {{{a['status']}}}")
        bib += f"@misc{{{key(a)},\n" + ",\n".join(f) + "\n}\n\n"
    (ROOT / "assets/press").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/press/publications.bib").write_text(bib, "utf8")

    short = (f"{NAME} is a theoretical cosmologist and computational physicist based in Florence, Italy. "
             "He received a Bachelor of Engineering in mechanical engineering from BMS College of Engineering, Bengaluru, in 2025, "
             "and is studying for a master's degree in physical and astrophysical sciences at the University of Florence. "
             "His research concerns the early universe, including inflation in supergravity and string theory, primordial black holes, "
             "and tests of cosmological models with cosmic microwave background, supernova and JWST data. "
             "His work has appeared in journals including the European Physical Journal C, Annals of Physics and the Journal of High Energy Astrophysics.")
    long = [short.rsplit(" His work has appeared", 1)[0],
            ("Singh has held research appointments with groups in Japan, Italy, Poland, Taiwan, Egypt and India, including a 2026 summer research fellowship "
             "with the National Astronomical Observatory of Japan and ENEA–Sapienza University of Rome, a 2025 Global Outstanding Youth Fellowship (TEEP) "
             "at the Institute of Astronomy, National Tsing Hua University, and a 2025 research internship at the Institute of Theoretical Physics, University of Warsaw. "
             f"He has authored {len(arts)} journal articles, in venues including the European Physical Journal C, Annals of Physics, Physics of the Dark Universe "
             "and the Journal of High Energy Astrophysics. In 2026 he released, as sole author, a study of the stability wall in perturbative brane–antibrane inflation "
             "(arXiv:2611.08491)."),
            ("Before turning to physics, Singh worked on engineering simulation: an undergraduate thesis on bio-inspired aeroacoustics funded by the "
             "Vision Group on Science and Technology, Government of Karnataka, and a three-year project with the Dassault Systèmes Product Innovation Lab "
             "funded by La Fondation Dassault Systèmes. He was elected a Fellow of the Royal Society of Arts in 2023.")]
    long_text = " ".join(long)
    highlights = [
        ("The Kähler stability wall in brane–antibrane inflation", "arXiv:2611.08491 (2026), sole author",
         "Models of inflation in string theory need the size of the extra dimensions to stay fixed while inflation happens. The paper shows that there is an exact limit on how much energy can be added before that fixed size is lost, and that close to this limit the simplified equations used in most models stop being reliable.",
         "lab.html#kahler"),
        ("Inflation under ACT DR6 and DESI DR2", "Journal of High Energy Astrophysics 54 (2026)",
         "New measurements of the cosmic microwave background by the Atacama Cosmology Telescope, combined with the DESI galaxy survey, narrowed the range of allowed inflation models. The study computes the predictions of several families of models and tests which remain consistent with the data.",
         "projects/inflation-act-desi.html"),
        ("Primordial black holes and pulsar timing arrays", "European Physical Journal C 85, 472 (2025)",
         "Pulsar timing arrays have detected a background of low-frequency gravitational waves. The paper studies whether black holes formed in a universe that bounced, rather than beginning from a singularity, can account for the signal, and finds that a specific negative non-Gaussian signature is needed.",
         "projects/pbh-sigw-bounce.html")]
    hl = "".join(f'<li><p class="press-venue">{e(v)}</p><h3>{e(t)}</h3><p>{e(x)}</p><a class="text-link" href="{h}">More detail</a></li>' for t, v, x, h in highlights)
    facts = [("Name", NAME), ("Also published as", "S. K. Singh"), ("Field", "Theoretical cosmology; computational physics"),
             ("Based in", "Florence, Italy"),
             ("Education", "BE Mechanical Engineering, BMS College of Engineering (2025); MS Physical and Astrophysical Sciences, University of Florence (in progress)"),
             ("Journals", ", ".join(journals))]
    facts_html = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
    facts_html += '<div><dt>Research record</dt><dd><a href="https://inspirehep.net/authors/2052015">INSPIRE-HEP</a></dd></div>'
    contact = MAIL_LINK.format(subject="Media%20enquiry")
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Press and media</h1>
      <p class="lede">Biographies, research summaries, a photograph and a publication index for journalists, editors and event organisers.</p>
      <ul class="toc"><li><a href="#bio">Biography</a></li><li><a href="#highlights">Research highlights</a></li><li><a href="#facts">Facts</a></li><li><a href="#downloads">Downloads</a></li><li><a href="#media-contact">Contact</a></li></ul>
    </div></header>
    <div class="wrap">
      <section class="section" id="bio" aria-labelledby="h-bio">
        <h2 class="section-title" id="h-bio">Biography</h2>
        <div class="press-bios">
          <article><div class="press-bio-head"><h3>Short, about 100 words</h3><button class="btn" type="button" data-copy="{e(short)}">Copy</button></div><p>{e(short)}</p></article>
          <article><div class="press-bio-head"><h3>Long, about 250 words</h3><button class="btn" type="button" data-copy="{e(long_text)}">Copy</button></div>{"".join(f"<p>{e(x)}</p>" for x in long)}</article>
        </div>
      </section>
      <section class="section" id="highlights" aria-labelledby="h-hl">
        <h2 class="section-title" id="h-hl">Research highlights</h2>
        <ol class="press-highlights">{hl}</ol>
      </section>
      <section class="section" id="facts" aria-labelledby="h-facts">
        <h2 class="section-title" id="h-facts">Facts</h2>
        <dl class="press-facts">{facts_html}</dl>
      </section>
      <section class="section" id="downloads" aria-labelledby="h-dl">
        <h2 class="section-title" id="h-dl">Downloads</h2>
        <ul class="press-downloads">
          <li><img src="assets/portrait-public-v27.jpg" alt="{e(NAME)}" width="160" height="200" loading="lazy"><div><h3>Photograph</h3><p>JPEG, 1122 × 1402 pixels. Free to use with coverage of this work.</p><a class="btn" href="assets/portrait-public-v27.jpg" download="portrait.jpg">Download photograph</a></div></li>
          <li><div><h3>Publication index</h3><p>BibTeX for {len(arts)} journal articles and {len(pubs["preprints"])} preprints.</p><a class="btn" href="assets/press/publications.bib" download>Download BibTeX</a></div></li>
        </ul>
      </section>
      <section class="section" id="media-contact" aria-labelledby="h-mc">
        <h2 class="section-title" id="h-mc">Media contact</h2>
        <p class="press-contact">{contact}</p>
        <div class="actions"><button class="btn btn-primary" type="button" data-copy="{e(EMAIL)}">Copy email</button></div>
      </section>
    </div>"""
    page("press.html", body, title=f"Press and media | {NAME}",
         description=f"Media kit for {NAME}: neutral biographies, research highlights in plain language, photograph and BibTeX publication index.",
         extra=ld_graph())


def build_sitemap():
    pri = {"index.html": ("weekly", "1.0"), "services.html": ("monthly", "0.9"), "research.html": ("monthly", "0.9"),
           "publications.html": ("weekly", "0.9"), "work.html": ("monthly", "0.8"), "about.html": ("monthly", "0.8"),
           "lab.html": ("monthly", "0.8"), "press.html": ("monthly", "0.7"), "contact.html": ("yearly", "0.6")}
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

if __name__ == "__main__":
    build_home(); build_services(); build_work(); build_projects(); build_research()
    build_publications(); build_about(); build_contact(); build_lab(); build_private(); build_privacy(); build_404()
    build_press(); build_redirects(); build_sitemap()
    print(f"Built {len(BUILT) + 1} pages, {len(REDIRECTS)} redirects and sitemap.xml")

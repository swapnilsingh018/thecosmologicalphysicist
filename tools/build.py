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


def project_href(slug, prefix=""):
    p = BY_SLUG[slug]
    return prefix + (p["href"] if p.get("href") else f"projects/{slug}.html")


# ---------------------------------------------------------------- shell
NAV = [("work", "Work", "work.html"), ("services", "Services", "services.html"),
       ("research", "Research", "research.html"), ("publications", "Publications", "publications.html"),
       ("about", "About", "about.html")]


import hashlib


def v(path):
    """Version query from the file's content, so browsers never mix old and new assets."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


def head(*, title, description, path, prefix="", og_image="assets/portrait-public-v27.jpg", noindex=False, extra=""):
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
  <meta name="twitter:card" content="summary_large_image">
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
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in profile["links"])
    services = "".join(f'<li><a href="{prefix}services.html#{s["id"]}">{e(s["title"])}</a></li>' for s in consulting["services"])
    pages = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in
                    [("Work", "work.html"), ("Research", "research.html"), ("Publications", "publications.html"),
                     ("Interactive lab", "lab.html"), ("About", "about.html")])
    return f"""
  <footer class="site-footer" id="contact">
    <div class="wrap top">
      <div class="footer-lead">
        <h2>{e(NAME)}</h2>
        <p>{e(profile["title"])}, Florence, Italy. Simulation, inference and theory for engineering and research teams.</p>
        <a class="email" href="mailto:{EMAIL}">{EMAIL}</a>
      </div>
      <div><h3>Services</h3><ul>{services}</ul></div>
      <div><h3>Pages</h3><ul>{pages}</ul></div>
      <div><h3>Profiles</h3><ul>{links}</ul></div>
    </div>
    <div class="wrap bottom">
      <span>© {YEAR} {e(NAME)}</span>
      <p class="visitor-count" data-visitor-count hidden><span class="live-dot" aria-hidden="true"></span><span><span data-visitor-number></span> unique visitors</span></p>
      <span class="footer-small"><a href="{prefix}private.html">Research portfolio</a><a href="{prefix}privacy.html">Privacy</a></span>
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
FIELD_LABEL = {"engineering": "Engineering and simulation", "data": "Data and inference", "theory": "Theory and modelling"}


def metrics_band(cls=""):
    lakh = M["funding_inr"] / 1e6
    outputs = N_PAPERS + len(pubs["talks"])
    tiles = [
        (f"{outputs // 10 * 10}+", "publications, manuscripts and talks", ""),
        (f"{M['citations']}", "citations on INSPIRE-HEP", ' data-live="cites"'),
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


def cta_band(title="Research collaborations and engineering projects", text="Enquiries about research collaborations and engineering projects are welcome. The research portfolio, with case files, workflows, code and manuscripts in preparation, is available on request.", prefix=""):
    return f"""
    <section class="cta-band" aria-labelledby="cta-h">
      <div class="wrap">
        <h2 id="cta-h">{e(title)}</h2>
        <p>{e(text)}</p>
        <div class="actions"><a class="btn btn-primary" href="{prefix}contact.html">Contact</a><a class="btn" href="mailto:{EMAIL}?subject=Portfolio%20access%20request">Request portfolio access</a></div>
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
        venue.append(f'<a href="{prefix}lab.html">Interactive model</a>')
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
      <div class="actions"><a class="btn" href="{prefix}lab.html">Open the 3D model</a></div></div></div>"""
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
    services += '<li class="service-more"><a href="private.html"><div><h3>Research portfolio</h3><p>Current projects, workflows, code and manuscripts, for prospective supervisors, collaborators and employers.</p></div><span class="go">View portfolio</span></a></li>'
    cards = "".join(work_card(p) for p in featured)
    honours = "".join(f'<li><strong>{e(h["title"])}</strong><span>{e(h["org"])}, {e(h["year"])}</span></li>' for h in profile["honours"][:4])
    kw = ALL_PUBS["kahler-wall"]
    refs = "".join(ref(p) for p in selected)
    body = f"""
    <section class="hero" aria-labelledby="name">
      <div class="bh-stage" id="blackhole-entry" data-gateway-mode="portal"><canvas id="blackhole-gateway-canvas" aria-hidden="true"></canvas></div>
      <div class="wrap">
        <div class="hero-copy">
          <p class="role">{e(profile["title"])} · MS candidate, University of Florence</p>
          <h1 id="name">{e(NAME)}</h1>
          <p class="lede">{e(profile["lede"])}</p>
          <div class="actions">
            <a class="btn btn-primary" href="private.html">View portfolio</a>
            <a class="btn" href="work.html">Selected work</a>
            <a class="btn" href="contact.html">Contact</a>
          </div>
        </div>
      </div>
    </section>

    <section class="band" aria-label="Record in numbers"><div class="wrap">{metrics_band()}</div></section>

    <section class="section" aria-labelledby="services-h">
      <div class="wrap">
        <div class="section-head"><h2 class="section-title" id="services-h">Services</h2><a class="text-link" href="services.html">All services</a></div>
        <ul class="service-grid">{services}</ul>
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
      </div>
    </section>
    {cta_band()}"""
    extra = '\n  <script defer src="assets/blackhole-gateway-v3.js?v=16"></script>\n  <script defer src="assets/v3/fold.js?v='+v("assets/v3/fold.js")+'"></script>\n  <script defer src="assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>\n  <script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "Person", "name": NAME, "url": SITE, "email": "mailto:" + EMAIL,
        "jobTitle": profile["title"], "address": {"@type": "PostalAddress", "addressLocality": "Florence", "addressCountry": "IT"},
        "knowsAbout": ["Computational physics", "CFD", "Heat transfer", "Finite-element analysis", "Bayesian inference", "Cosmology"],
        "image": SITE + "assets/portrait-about.webp", "sameAs": [l["href"] for l in profile["links"]]}, ensure_ascii=False) + "</script>"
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
      <section class="section" aria-labelledby="h-ways">
        <h2 class="section-title" id="h-ways">Ways to work together</h2>
        <ul class="three-col">{eng}</ul>
      </section>
      <section class="section" aria-labelledby="h-process">
        <h2 class="section-title" id="h-process">How a project runs</h2>
        <ol class="process">{steps}</ol>
      </section>
    </div>
    {cta_band()}"""
    page("services.html", body, title=f"Services: simulation, inference and physics expertise | {NAME}",
         description="High-fidelity simulation, thermal and flow engineering, FEA and design optimisation, Bayesian data analysis and graduate-level physics expertise.",
         active="services")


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
    {cta_band("Need something similar?")}"""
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
    {cta_band("Need something similar?", prefix="../")}"""
        extra = '\n  <script defer src="../assets/v3/figures.js?v='+v("assets/v3/figures.js")+'"></script>' if p.get("figure") else ""
        page(f"projects/{p['slug']}.html", body, title=f"{p['title']} | {NAME}", description=p["question"], active="work", extra=extra)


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
      {metrics_band("metrics-compact")}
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
    page("publications.html", body, title=f"Publications | {NAME}", description="Journal articles, preprints and talks by Swapnil Kumar Singh in cosmology, gravitation and high-energy theory.", active="publications")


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
            <div class="actions"><a class="btn btn-primary" href="private.html">View portfolio</a><a class="btn" href="contact.html">Contact</a></div>
          </div>
          <dl class="now">{now}</dl>
        </div>
      </section>
      <section class="section" aria-labelledby="h-numbers">
        <h2 class="section-title" id="h-numbers">In numbers</h2>
        {metrics_band()}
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
    </div>
    {cta_band()}"""
    page("about.html", body, title=f"About | {NAME}", description=f"{NAME}, computational physicist in Florence: engineering simulation, Bayesian inference and theoretical cosmology.", active="about")


def build_contact():
    links = "".join(f'<li><a href="{e(l["href"])}">{e(l["label"])}</a></li>' for l in profile["links"])
    services = "".join(f'<li>{e(s["title"])}</li>' for s in consulting["services"])
    body = f"""
    <header class="page-head"><div class="wrap">
      <h1>Contact</h1>
      <p class="lede">For research collaborations and engineering projects. Access to the research portfolio is available on request.</p>
    </div></header>
    <div class="wrap">
      <div class="contact-grid section">
        <div class="contact-card">
          <h2>Email</h2>
          <a class="email-big" href="mailto:{EMAIL}?subject=Project%20enquiry">{EMAIL}</a>
          <div class="actions"><a class="btn btn-primary" href="mailto:{EMAIL}?subject=Enquiry">Write an email</a><a class="btn" href="mailto:{EMAIL}?subject=Portfolio%20access%20request">Request portfolio access</a></div>
          <dl class="facts">
            <div><dt>Based in</dt><dd>Florence, Italy (CET)</dd></div>
            <div><dt>Working</dt><dd>Remotely, with teams anywhere</dd></div>
          </dl>
          <h3>Profiles</h3>
          <ul class="links">{links}</ul>
        </div>
        <div>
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
    page("contact.html", body, title=f"Contact | {NAME}", description="Contact Swapnil Kumar Singh about simulation, inference or physics expertise for your team.", active="contact")

def build_lab():
    body = """
    <header class="page-head"><div class="wrap">
      <p class="crumb"><a href="research.html">Research</a> / <a href="research.html#theory">Cosmology and theory</a></p>
      <h1>The Kähler stability wall</h1>
      <p class="lede">An interactive companion to arXiv:2611.08491. Vary the uplift and watch the volume minimum and its barrier converge at the critical point.</p>
      <div class="actions"><a class="btn btn-primary" href="https://arxiv.org/abs/2611.08491">Read the paper</a><a class="btn" href="https://arxiv.org/pdf/2611.08491">PDF</a><a class="btn" href="research/kahler-stability-wall/">Open full screen</a></div>
    </div></header>
    <div class="wrap">
      <div class="lab-frame">
        <iframe title="The Kähler stability wall: interactive model" src="research/kahler-stability-wall/" loading="lazy" allow="fullscreen" allowfullscreen></iframe>
        <div class="lab-frame-bar"><span>The reduced potential of the paper, explored in 3D.</span><a href="research/kahler-stability-wall/">Open in its own tab</a></div>
      </div>
      <section class="section" aria-labelledby="h-moves">
        <h2 class="section-title" id="h-moves">What the paper shows</h2>
        <div class="movements">
          <article><h3>The boundary</h3><p>The positive-tension stability wall is found analytically, at the saddle-node point where the Kähler minimum merges with its decompactification barrier.</p></article>
          <article><h3>Where the effective theory breaks</h3><p>Near the wall the modulus mass and barrier height scale critically. A Schur-complement test shows when integrating out the volume stops being justified.</p></article>
          <article><h3>Flux filters</h3><p>Throat, tadpole, conifold, normalisation and mass-matrix conditions restrict candidate compact realisations. They are necessary, not sufficient: no compact vacuum is claimed.</p></article>
        </div>
      </section>
      <section class="section" aria-labelledby="h-cite">
        <h2 class="section-title" id="h-cite">Cite</h2>
        <div class="article"><div class="main"><ol class="refs"><li class="ref"><div><span class="t">The Kähler stability wall in perturbative brane–antibrane inflation</span><span class="a"><b>S. K. Singh</b></span><span class="v"><span>arXiv:2611.08491 [hep-th] (2026)</span><span><a href="https://arxiv.org/abs/2611.08491">arXiv</a></span></span></div></li></ol></div><aside class="margin"></aside></div>
      </section>
    </div>"""
    page("lab.html", body, title=f"The Kähler stability wall: interactive model | {NAME}",
         description="Interactive companion to arXiv:2611.08491: explore where the Kähler minimum and its barrier merge in brane–antibrane inflation.",
         active="research", og_image="research/kahler-stability-wall/og-cover.png")


def build_private():
    body = f"""
    <header class="page-head private-head"><div class="wrap">
      <p class="crumb">{e(NAME)} · {e(profile["title"])}</p>
      <h1 data-wb-title>Research portfolio</h1>
      <p class="lede" data-wb-note>Confidential case files: methods, workflows, code and work in progress. Access is provided to prospective supervisors, collaborators and employers.</p>
      <form class="private-form" data-private-form autocomplete="off">
        <label for="pw">Access code</label>
        <div class="private-row"><input id="pw" type="password" required minlength="10" autocomplete="current-password"><button class="btn btn-primary" type="submit">Open portfolio</button></div>
        <p class="private-status" data-private-status aria-live="polite"></p>
        <p class="private-request">No access code? <a href="mailto:{EMAIL}?subject=Portfolio%20access%20request">Request access by email</a>.</p>
      </form>
      <div class="wb-meta" data-wb-meta hidden><span data-wb-updated></span><button class="btn" type="button" data-wb-print>Print or save as PDF</button><button class="btn" type="button" data-wb-lock>Close portfolio</button></div>
    </div></header>
    <div data-workbench hidden>
      <nav class="pf-subnav" aria-label="Portfolio sections"><div class="wrap"><ol data-wb-toc></ol></div></nav>
      <div class="wrap pf-body" data-wb-panels></div>
    </div>"""
    page("private.html", body, title=f"Research portfolio | {NAME}", description="Research portfolio of Swapnil Kumar Singh, available on request.", noindex=True,
         active="portfolio", extra='\n  <script defer src="assets/v3/private.js?v=' + v("assets/v3/private.js") + '"></script>')


def build_privacy():
    body = """
    <header class="page-head"><div class="wrap"><h1>Privacy</h1>
      <p class="lede">No accounts, forms, advertising or cookies.</p></div></header>
    <div class="wrap"><div class="article" style="padding-top:3.5rem"><div class="main prose">
      <h2>Who is responsible</h2>
      <p>This is the personal research website of Swapnil Kumar Singh, Florence, Italy. Write to <a href="mailto:swapnilsingh.ph@gmail.com">swapnilsingh.ph@gmail.com</a> with any privacy question.</p>
      <h2>Visitor statistics</h2>
      <p>Visits are counted with <a href="https://www.goatcounter.com/help/privacy">GoatCounter</a>, which uses no cookies and does not store IP addresses. It records the page visited, the referring site, browser type, screen size and approximate country, and uses a short-lived hash to count each visitor once. The total number of unique visitors is shown at the foot of each page. The legal basis is a legitimate interest in knowing, in aggregate, how the site is used (Art. 6(1)(f) GDPR).</p>
      <h2>Hosting and other services</h2>
      <p>The site is hosted on GitHub Pages, which processes connection data such as IP addresses to deliver pages (<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>). All typefaces are served from this site; nothing is loaded from Google. Pages that list publications ask the public INSPIRE-HEP database for current citation counts; that request contains no personal data beyond what any web request carries. The private area is encrypted: its contents are decrypted in your browser with the password, which is never sent anywhere. Links to arXiv, INSPIRE-HEP, journals, GitHub and LinkedIn lead to sites with their own policies.</p>
      <h2>Email</h2>
      <p>If you write to me, I use your message and address only to reply, and keep them no longer than the conversation needs.</p>
      <h2>Your rights</h2>
      <p>You can ask for access to, correction or deletion of personal data I hold about you, and you can complain to the Garante per la protezione dei dati personali.</p>
      <p class="margin-note">Last updated 25 November 2026.</p>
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


def build_sitemap():
    urls = ["index.html", "services.html", "work.html", "research.html", "publications.html", "about.html", "contact.html", "lab.html"]
    urls += [f"projects/{p['slug']}.html" for p in PROJECTS if not p.get("href")]
    urls.append("research/kahler-stability-wall/")
    body = "".join(f"  <url><loc>{SITE}{'' if u == 'index.html' else u}</loc></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n', "utf8")


if __name__ == "__main__":
    build_home(); build_services(); build_work(); build_projects(); build_research()
    build_publications(); build_about(); build_contact(); build_lab(); build_private(); build_privacy(); build_404()
    build_redirects(); build_sitemap()
    print(f"Built {len(BUILT) + 1} pages, {len(REDIRECTS)} redirects and sitemap.xml")

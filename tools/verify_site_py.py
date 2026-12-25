"""Zero-dependency Python mirror of Check site CI (links, canonicals, metadata, sitemap, A11y, actions, JSON-LD, CSS assets, style gate)."""

from __future__ import annotations

from html.parser import HTMLParser
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED_FILE = ROOT / "tools" / "style_banned.txt"

# P4 flips the expanded style gate to blocking after clearing all baseline violations.
STYLE_GATE_BLOCKING = True

ACRONYM_ALLOWLIST = {
    "ASHRAE", "OPENFOAM", "REBCO", "MUSCL", "JEDEC", "MODBUS", "REDFISH",
    "PYTORCH", "COMSOL", "ANSYS", "MATLAB", "PYTHON", "GITHUB", "ARXIV",
    "ORCID", "INSPIRE", "SQLITE", "MIITS", "BMSCE", "EXOTIC", "CAPEX",
    "IPMVP", "HTTPS", "ASCII", "LIGHTGBM", "WENO5", "SSPRK", "CHORIN",
    "SPARC", "UNIFI", "MNRAS", "SCIML", "NVIDIA", "INTEL", "LINUX",
    "MACOS", "WINDOWS", "DOCKER", "AP214", "EMAIL", "PHONE", "LATEX",
    "PHOTON", "BLACK", "SCHWARZSCHILD", "WEBGL", "PKZIP", "HTML5",
    "BYTES", "BENCH", "TRUST", "STAGE", "COOLOPS", "LAWBENCH", "HELIX",
    "PERIASTRA", "FLORENCE", "ITALY", "INDIA", "TOKYO", "PARIS", "MILAN",
    "WARSAW", "TAIWAN", "GITHUB", "VERCEL", "CLOUDFLARE",
}

# Tight allowlist strictly for genuine acronyms / proper technical identifiers (5+ uppercase letters)
REAL_ACRONYMS = {
    "ASHRAE", "OPENFOAM", "REBCO", "MUSCL", "JEDEC", "MODBUS", "REDFISH",
    "PYTORCH", "COMSOL", "ANSYS", "MATLAB", "GITHUB", "ARXIV", "ORCID",
    "INSPIRE", "SQLITE", "MIITS", "BMSCE", "EXOTIC", "CAPEX", "IPMVP",
    "HTTPS", "ASCII", "LIGHTGBM", "SPARC", "MNRAS", "SCIML", "NVIDIA",
    "INTEL", "LINUX", "MACOS", "WINDOWS", "DOCKER", "AP214", "LATEX",
    "WEBGL", "PKZIP", "SSPRK", "ENEA", "NAOJ", "NTHU", "FRSA", "TEEP",
    "CERN", "ITER", "JWST", "DESI", "NASA", "NIST", "IEEE", "ASME",
    "DMTF", "SLURM", "CUDNN", "PYPI", "WASM", "SIMD", "NVL72", "GB200",
    "GB300", "HBM3E", "MI355X", "COWOS", "NOON", "UFNO", "PINNS", "RLVR",
    "GRPO", "PANTHEON", "DESI", "PLANCK", "EUCLID", "EHT", "VLBI", "FLRW",
    "HELIX", "SARSTEM", "PLUTO", "REBOUND", "AMUSE", "COSMOS", "CHIME",
    "SAIFR", "UNESP", "REYES", "STARRS", "ASTRODEEP", "AUROC", "IAPWS",
    "ERCOT", "SCADA", "PFLOP", "RAFMS", "SUGRA", "JSONL", "PRIMER", "GRMHD",
}

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U00002608"
    "\U0000260A-\U000026FF"
    "\U00002700-\U000027BF"
    "]+",
    flags=re.UNICODE,
)

ALLCAPS_RE = re.compile(r"\b[A-Z]{5,}\b")
EXCLAM_RE = re.compile(r"(?<![!])!(?!=)")
ADDITIONALLY_RE = re.compile(r"(?:^|[.?!]\s+)Additionally\b")
NOT_JUST_BUT_RE = re.compile(r"\bnot\s+just\b[^.!?]{1,80}\bbut\b", re.I)


def load_banned_terms() -> list[str]:
    if not BANNED_FILE.exists():
        return []
    terms: list[str] = []
    for raw in BANNED_FILE.read_text("utf8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        terms.append(line)
    return terms


def compile_banned_pattern(terms: list[str]) -> re.Pattern[str] | None:
    if not terms:
        return None
    parts = [re.escape(t) for t in sorted(terms, key=len, reverse=True)]
    return re.compile(r"\b(?:" + "|".join(parts) + r")\b", re.I)


def _extract_jsonld_strings(obj, out: list[str], key: str = "") -> None:
    skip_keys = {"@context", "@id", "@type", "url", "sameAs", "downloadUrl", "license", "image", "email", "inLanguage", "datePublished"}
    if key in skip_keys:
        return
    if isinstance(obj, str):
        s = obj.strip()
        if s and not re.match(r"^(?:https?:|mailto:|tel:)", s, re.I):
            out.append(s)
    elif isinstance(obj, list):
        for item in obj:
            _extract_jsonld_strings(item, out, key)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _extract_jsonld_strings(v, out, k)


class _PageGateParser(HTMLParser):
    """Collect canvas ARIA issues, .actions button issues, JSON-LD payloads, headings, attrs, and visible text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._div_stack: list[bool] = []
        self._in_actions_depth = 0
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self._in_title = False
        self._title_buf: list[str] = []
        self._heading_tag: str | None = None
        self._heading_buf: list[str] = []
        self._skip_text_depth = 0
        self.visible_text: list[str] = []
        self.attr_texts: list[tuple[str, str]] = []
        self.title_text: str = ""
        self.headings: list[tuple[str, str]] = []
        self.canvas_issues: list[str] = []
        self.action_issues: list[str] = []
        self.jsonld_blocks: list[str] = []
        self.ids: list[str] = []
        self.has_katex: bool = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        classes = set(attr_map.get("class", "").split())
        if attr_map.get("id"):
            self.ids.append(attr_map["id"])
        if tag in ("script", "link"):
            src_ref = (attr_map.get("src") or attr_map.get("href") or "").lower()
            if "katex" in src_ref or "mathjax" in src_ref:
                self.has_katex = True
        if tag == "div":
            is_actions = "actions" in classes
            self._div_stack.append(is_actions)
            if is_actions:
                self._in_actions_depth += 1
        elif tag in ("a", "button") and self._in_actions_depth > 0:
            if "btn" not in classes:
                href_or_type = attr_map.get("href") or attr_map.get("type") or ""
                self.action_issues.append(f"<{tag} {href_or_type}> inside .actions missing .btn class")
        elif tag == "canvas":
            has_label = bool(attr_map.get("aria-label", "").strip())
            is_hidden = attr_map.get("aria-hidden", "").strip().lower() == "true"
            if not (has_label or is_hidden):
                ident = attr_map.get("id") or attr_map.get("class") or "unnamed"
                self.canvas_issues.append(f"<canvas {ident}> missing aria-label or aria-hidden='true'")
        elif tag == "script" and attr_map.get("type", "").strip().lower() == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_buf = []
        elif tag == "title":
            self._in_title = True
            self._title_buf = []
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading_tag = tag
            self._heading_buf = []
        elif tag == "meta":
            mname = attr_map.get("name", "").lower()
            mprop = attr_map.get("property", "").lower()
            content = attr_map.get("content", "").strip()
            if content and (mname in ("description", "twitter:title", "twitter:description") or mprop in ("og:title", "og:description")):
                self.attr_texts.append((f"meta[{mname or mprop}]", content))

        for ak in ("alt", "aria-label"):
            av = attr_map.get(ak, "").strip()
            if av:
                self.attr_texts.append((f"{tag}[{ak}]", av))

        if tag in ("script", "style", "code", "pre"):
            self._skip_text_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "code", "pre") and self._skip_text_depth > 0:
            self._skip_text_depth -= 1
        if tag == "div" and self._div_stack:
            if self._div_stack.pop():
                self._in_actions_depth = max(0, self._in_actions_depth - 1)
        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld_blocks.append("".join(self._jsonld_buf))
            self._jsonld_buf = []
        elif tag == "title" and self._in_title:
            self._in_title = False
            self.title_text = "".join(self._title_buf).strip()
            self._title_buf = []
        elif self._heading_tag == tag:
            htxt = " ".join("".join(self._heading_buf).split())
            if htxt:
                self.headings.append((tag, htxt))
            self._heading_tag = None
            self._heading_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        elif self._in_title:
            self._title_buf.append(data)
        else:
            if self._heading_tag is not None:
                self._heading_buf.append(data)
            if self._skip_text_depth == 0 and data.strip():
                self.visible_text.append(data.strip())


def _check_css_assets(issues: list[str]) -> None:
    """Verify non-data CSS url(...) references exist on disk."""
    for css_path in sorted((ROOT / "assets").rglob("*.css")):
        css = css_path.read_text("utf8", errors="ignore")
        cleaned = re.sub(r'url\(["\']?data:[^)"\']*["\']?\)', "", css, flags=re.I)
        for m in re.finditer(r'url\(["\']?([^)"\']+)["\']?\)', cleaned):
            ref = m.group(1).strip()
            if not ref or re.match(r"^(?:https?:|data:|#|%23)", ref, re.I):
                continue
            target = (css_path.parent / ref.split("?", 1)[0].split("#", 1)[0]).resolve()
            if not str(target).startswith(str(ROOT.resolve())) or not target.exists():
                issues.append(f"{css_path.relative_to(ROOT)}: missing CSS asset {ref}")


def _check_style_on_page(
    rel: str,
    parser: _PageGateParser,
    jsonld_strings: list[str],
    banned_pat: re.Pattern[str] | None,
) -> list[str]:
    v: list[str] = []

    def scan_text(where: str, text: str) -> None:
        if banned_pat:
            for m in banned_pat.finditer(text):
                v.append(f"{rel}: banned term {m.group(0)!r} in {where}")
        if EMOJI_RE.search(text):
            v.append(f"{rel}: emoji in {where}")
        if ADDITIONALLY_RE.search(text):
            v.append(f"{rel}: sentence-opening 'Additionally' in {where}")
        if NOT_JUST_BUT_RE.search(text):
            v.append(f"{rel}: 'not just ... but' pattern in {where}")

    if parser.title_text:
        scan_text("title", parser.title_text)
    for where, text in parser.attr_texts:
        scan_text(where, text)
    for text in jsonld_strings:
        scan_text("json-ld", text)

    visible_joined = " ".join(parser.visible_text)
    scan_text("visible text", visible_joined)

    # Exclamation marks in visible text
    if EXCLAM_RE.search(visible_joined):
        v.append(f"{rel}: exclamation mark in visible text")

    # Unrendered template placeholders like {assumptions} or {coolops_ver} in visible text
    for m in re.finditer(r"\{[a-z][a-z0-9_]{2,}\}", visible_joined):
        v.append(f"{rel}: unrendered template placeholder {m.group(0)!r} in visible text")

    # Unrendered inline $...$ LaTeX on pages without KaTeX/MathJax (excludes currency like $1,500)
    if not parser.has_katex:
        for m in re.finditer(r"\$(?!\s*\d[\d,.]*(?:[kKmMbB]|\s|/|[-–]))([A-Za-z\\][^$\n]{0,40})\$", visible_joined):
            v.append(f"{rel}: unrendered inline LaTeX {m.group(0)!r} in visible text")

    # Structural integrity: exactly 1 H1, no duplicate IDs, no duplicate 'Assumptions and limits'
    h1_count = sum(1 for htag, _ in parser.headings if htag == "h1")
    if h1_count != 1:
        v.append(f"{rel}: expected exactly 1 <h1>, found {h1_count}")
    assump_count = sum(1 for htag, htxt in parser.headings if htag == "h2" and htxt.lower() == "assumptions and limits")
    if assump_count > 1:
        v.append(f"{rel}: duplicate 'Assumptions and limits' <h2> headings ({assump_count})")
    seen_ids: set[str] = set()
    dup_ids: set[str] = set()
    for elem_id in parser.ids:
        if elem_id in seen_ids:
            dup_ids.add(elem_id)
        seen_ids.add(elem_id)
    if dup_ids:
        v.append(f"{rel}: duplicate HTML id attribute(s): {sorted(dup_ids)}")

    # ALL-CAPS words of 5+ letters in visible text (excluding real acronyms)
    seen_caps: set[str] = set()
    for m in ALLCAPS_RE.finditer(visible_joined):
        w = m.group(0)
        if w in REAL_ACRONYMS or w in seen_caps:
            continue
        seen_caps.add(w)
        v.append(f"{rel}: ALL-CAPS word {w!r} in visible text")

    # Headings longer than 10 words
    for htag, htxt in parser.headings:
        words = [tok for tok in re.split(r"\s+", htxt) if tok and tok not in ("—", "–", "-", "·", "/", "|", "&", "×", "→", "←")]
        if len(words) > 10:
            v.append(f"{rel}: <{htag}> has {len(words)} words (>10): {htxt!r}")

    return v


def main() -> int:
    report_style = "--style-report" in sys.argv
    issues: list[str] = []
    style_issues: list[str] = []

    banned_terms = load_banned_terms()
    banned_pat = compile_banned_pattern(banned_terms)

    markers = [
        re.compile(pat, re.I)
        for pat in (
            r"chatgpt",
            r"openai",
            r"codex",
            r"luckyarbor",
            r"\b(?:made|built|powered|generated)\s+(?:by|with)\s+(?:an?\s+)?AI\b",
        )
    ]
    html_files: list[pathlib.Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part.startswith(".") or part in ("tools", "tests", "ops", "web", "node_modules", "dist") for part in p.relative_to(ROOT).parts):
            continue
        if p.suffix.lower() == ".html":
            html_files.append(p)
        if p.suffix.lower() in (".html", ".css", ".js", ".svg", ".xml"):
            src = p.read_text("utf8", errors="ignore")
            if any(m.search(src) for m in markers):
                issues.append(f"{p.relative_to(ROOT)}: platform marker found")

    _check_css_assets(issues)

    # Verify RLVR LLM leaderboard JSON has zero leaked provider prefixes and zero duplicate models
    lb_path = ROOT / "assets" / "v3" / "rlvr-llm-leaderboard.json"
    if lb_path.exists():
        try:
            lb_data = json.loads(lb_path.read_text("utf8"))
            seen_models: set[str] = set()
            for row in lb_data.get("models") or []:
                md = str(row.get("model_display") or "").strip()
                if re.match(r"(?i)^(gemini|groq|openrouter):", md):
                    issues.append(f"rlvr-llm-leaderboard.json: leaked internal provider prefix in {md!r}")
                norm = re.sub(r"\s*\([^)]+\)\s*$", "", md).lower().strip()
                if norm in seen_models:
                    issues.append(f"rlvr-llm-leaderboard.json: duplicate canonical model row {md!r}")
                seen_models.add(norm)
        except Exception as exc:
            issues.append(f"rlvr-llm-leaderboard.json: invalid JSON ({exc})")

    legacy_tone_pat = re.compile(
        r"\b(honest\w*|audit\w*|1-click|zero-hype|hiring room|delve|unleash|game[- ]chang\w*|supercharge|no fluff)\b",
        re.I,
    )

    smap = (ROOT / "sitemap.xml").read_text("utf8")
    for f in sorted(html_files):
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        html = f.read_text("utf8")
        is_redir = 'http-equiv="refresh"' in html
        if rel == "404.html" or is_redir:
            if 'name="robots" content="noindex' not in html:
                issues.append(f"{rel}: must be noindex")
            if is_redir:
                m = re.search(r'content="0; url=([^"#]+)', html)
                if not m or not (f.parent / m.group(1)).exists():
                    issues.append(f"{rel}: redirect target missing")
            if rel == "404.html":
                p404 = _PageGateParser()
                p404.feed(html)
                p404.close()
                style_issues.extend(_check_style_on_page(rel, p404, [], banned_pat))
            continue
        pub = "/" if rel == "index.html" else ("/" + rel[:-10] if rel.endswith("/index.html") else "/" + rel)
        target_url = "https://www.swapnilsingh.co.in" + pub
        cm = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        if not cm or cm.group(1) != target_url:
            issues.append(f"{rel}: bad canonical")
        if not re.search(r'<meta[^>]*name="description"', html):
            issues.append(f"{rel}: missing description")
        if not re.search(r'<meta[^>]*property="og:title"', html):
            issues.append(f"{rel}: missing OG title")
        og_img = re.search(r'<meta[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)["\']', html)
        if not og_img:
            issues.append(f"{rel}: missing OG image")
        elif og_img.group(1).startswith("https://www.swapnilsingh.co.in/"):
            img_rel = og_img.group(1).split("https://www.swapnilsingh.co.in/", 1)[1].split("?", 1)[0]
            if not (ROOT / img_rel).exists():
                issues.append(f"{rel}: missing OG image asset {img_rel}")
        if re.search(r"will appear here|complete record will open here|This page will later", html, re.I):
            issues.append(f"{rel}: unfinished placeholder")
        for m in re.finditer(r'\b(?:href|src)=["\']([^"\']+)["\']', html):
            link = m.group(1)
            if re.match(r"^(?:https?:|mailto:|tel:|data:|javascript:|#)", link, re.I):
                continue
            parts = link.split("#", 1)
            pn = parts[0].split("?")[0]
            frag = parts[1] if len(parts) > 1 else ""
            res = (f.parent / (pn or ".")).resolve()
            if not str(res).startswith(str(ROOT.resolve())):
                issues.append(f"{rel}: out-of-root {link}")
                continue
            if not res.exists():
                issues.append(f"{rel}: missing {link}")
                continue
            if frag and pn.endswith(".html"):
                if f'id="{frag}"' not in res.read_text("utf8"):
                    issues.append(f"{rel}: missing fragment {link}")
        if 'name="robots" content="noindex' not in html:
            sm_pub = "" if rel == "index.html" else (rel[:-10] if rel.endswith("/index.html") else rel)
            if f"https://www.swapnilsingh.co.in/{sm_pub}" not in smap:
                issues.append(f"Sitemap missing {rel}")

        parser = _PageGateParser()
        parser.feed(html)
        parser.close()
        for msg in parser.canvas_issues:
            issues.append(f"{rel}: {msg}")
        for msg in parser.action_issues:
            issues.append(f"{rel}: {msg}")
        for chunk in parser.visible_text:
            m_tone = legacy_tone_pat.search(chunk)
            if m_tone:
                issues.append(f"{rel}: non-academic/informal phrasing {m_tone.group(0)!r} in visible text")

        jsonld_strings: list[str] = []
        for idx, raw_ld in enumerate(parser.jsonld_blocks):
            try:
                parsed_ld = json.loads(raw_ld)
            except json.JSONDecodeError as exc:
                issues.append(f"{rel}: invalid JSON-LD #{idx + 1}: {exc}")
                continue
            if not isinstance(parsed_ld, dict) or "@context" not in parsed_ld or ("@type" not in parsed_ld and "@graph" not in parsed_ld):
                issues.append(f"{rel}: incomplete JSON-LD #{idx + 1} keys")
            else:
                _extract_jsonld_strings(parsed_ld, jsonld_strings)
                graph_nodes = parsed_ld.get("@graph") if isinstance(parsed_ld.get("@graph"), list) else [parsed_ld]
                for gnode in graph_nodes:
                    if isinstance(gnode, dict) and gnode.get("@type") == "Person" and gnode.get("name") != "Swapnil Kumar Singh":
                        issues.append(f"{rel}: corrupted Person JSON-LD name {gnode.get('name')!r}")

        style_issues.extend(_check_style_on_page(rel, parser, jsonld_strings, banned_pat))

        if rel == "coolops.html":
            coolops_ver = "0.9.0"
            pkg_dir = ROOT / "periastra-coolops"
            if pkg_dir.exists():
                if str(pkg_dir) not in sys.path:
                    sys.path.insert(0, str(pkg_dir))
                try:
                    import periastra_coolops  # type: ignore
                    coolops_ver = str(periastra_coolops.__version__)
                except Exception:
                    pass
            expected_ver = f"v{coolops_ver}"
            for req in (expected_ver, "physical_facility_validated: false", 'id="terminal-stage"'):
                if req not in html:
                    issues.append(f"coolops.html: missing required CO-25 marker {req!r}")
            for banned in (
                "hardware-in-the-loop",
                "PLC HIL",
                "HIL GATES",
                "Blind Chronological",
                "6-Software Quantitative Benchmark",
                "100% MC-1000",
                "v0.5.1",
                "v0.6.0",
            ):
                if banned.lower() in html.lower():
                    issues.append(f"coolops.html: CO-25 banned overstated/stale claim found: {banned!r}")
        if "pip install periastra-pnn" in html.lower():
            issues.append(f"{rel}: nonexistent PyPI install command 'pip install periastra-pnn'")
        if re.search(r"dt\s*\{[^}]*text-transform\s*:\s*uppercase", html, re.I):
            for dt_m in re.finditer(r"<dt[^>]*>(.*?)</dt>", html, re.S | re.I):
                dt_txt = dt_m.group(1)
                if re.search(r"[αβγδεζηθκλμνξπρστυφχψω]|&(?:alpha|beta|gamma|delta|epsilon|zeta|eta|theta|kappa|lambda|mu|nu|xi|pi|rho|sigma|tau|phi|chi|psi|omega);", dt_txt):
                    issues.append(f"{rel}: CSS text-transform:uppercase on <dt> corrupts lowercase Greek symbol in {dt_txt!r}")
                    break

    # Canonical workbench tool count consistency gate (single source of truth across site, search index, and console)
    wb_dir = ROOT / "workbench"
    if wb_dir.exists():
        wb_disk = sorted(f"workbench/{p.name}" for p in wb_dir.glob("*.html"))
        expected_total = len(wb_disk) + 4  # + Studio, Diligence, CoolOps, PNN
        si_path = ROOT / "assets/v3/search-index.json"
        if si_path.exists():
            try:
                si_items = json.loads(si_path.read_text("utf8")).get("items", [])
                si_wb = {it.get("href", "") for it in si_items if str(it.get("href", "")).startswith("workbench/")}
                missing_si = sorted(set(wb_disk) - si_wb)
                if missing_si:
                    issues.append(f"assets/v3/search-index.json: missing workbench tools {missing_si}")
            except Exception as exc:
                issues.append(f"assets/v3/search-index.json: unreadable ({exc})")
        wb_index = ROOT / "workbench.html"
        if wb_index.exists():
            wb_html = wb_index.read_text("utf8", errors="ignore")
            missing_cards = [h for h in wb_disk if f'href="{h}"' not in wb_html]
            if missing_cards:
                issues.append(f"workbench.html: missing live_tools cards for {missing_cards}")
            if f"{expected_total} Solvers." not in wb_html:
                issues.append(f"workbench.html: expected '{expected_total} Solvers.' heading to match {len(wb_disk)} workbench files + 4 flagship tools")
        for pg_name, needle in (
            ("index.html", f"{expected_total} Offline Tools"),
            ("lab.html", f"{expected_total} Live Tools"),
            ("studio.html", f"{expected_total} Live Tools"),
        ):
            pg_p = ROOT / pg_name
            if pg_p.exists() and needle not in pg_p.read_text("utf8", errors="ignore"):
                issues.append(f"{pg_name}: missing canonical workbench count marker {needle!r}")

    if report_style:
        for line in style_issues:
            print(line)
        print(f"STYLE_VIOLATIONS_TOTAL: {len(style_issues)}")
        return 0

    if STYLE_GATE_BLOCKING and style_issues:
        issues.extend(style_issues)

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"PASS: {len(html_files)} HTML files, canonicals, links, metadata, sitemap, canvas ARIA, .actions buttons, JSON-LD & CSS assets (style violations: {len(style_issues)}, blocking={STYLE_GATE_BLOCKING}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

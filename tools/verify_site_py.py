"""Zero-dependency Python mirror of Check site CI (links, canonicals, metadata, sitemap, A11y, actions, JSON-LD, CSS assets)."""

from __future__ import annotations

from html.parser import HTMLParser
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


class _PageGateParser(HTMLParser):
    """Collect canvas ARIA issues, <div class='actions'> button class issues, and JSON-LD payloads."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._div_stack: list[bool] = []
        self._in_actions_depth = 0
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self._skip_text_depth = 0
        self.visible_text: list[str] = []
        self.canvas_issues: list[str] = []
        self.action_issues: list[str] = []
        self.jsonld_blocks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        classes = set(attr_map.get("class", "").split())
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

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        elif self._skip_text_depth == 0 and data.strip():
            self.visible_text.append(data.strip())


def _check_css_assets(issues: list[str]) -> None:
    """Verify non-data CSS url(...) references exist on disk."""
    for css_path in sorted((ROOT / "assets").rglob("*.css")):
        css = css_path.read_text("utf8", errors="ignore")
        # Strip inline data: URIs so internal SVG filter url(%23id) refs do not false-positive
        cleaned = re.sub(r'url\(["\']?data:[^)"\']*["\']?\)', "", css, flags=re.I)
        for m in re.finditer(r'url\(["\']?([^)"\']+)["\']?\)', cleaned):
            ref = m.group(1).strip()
            if not ref or re.match(r"^(?:https?:|data:|#|%23)", ref, re.I):
                continue
            target = (css_path.parent / ref.split("?", 1)[0].split("#", 1)[0]).resolve()
            if not str(target).startswith(str(ROOT.resolve())) or not target.exists():
                issues.append(f"{css_path.relative_to(ROOT)}: missing CSS asset {ref}")


def main() -> int:
    issues: list[str] = []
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
        if not p.is_file() or any(part.startswith(".") or part == "tools" for part in p.parts):
            continue
        if p.suffix.lower() == ".html":
            html_files.append(p)
        if p.suffix.lower() in (".html", ".css", ".js", ".svg", ".xml"):
            src = p.read_text("utf8", errors="ignore")
            if any(m.search(src) for m in markers):
                issues.append(f"{p.relative_to(ROOT)}: platform marker found")

    _check_css_assets(issues)

    smap = (ROOT / "sitemap.xml").read_text("utf8")
    for f in html_files:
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
        tone_pat = re.compile(
            r"\b(honest\w*|audit\w*|1-click|zero-hype|hiring room|delve|unleash|game[- ]chang\w*|supercharge|no fluff)\b",
            re.I,
        )
        for chunk in parser.visible_text:
            m_tone = tone_pat.search(chunk)
            if m_tone:
                issues.append(f"{rel}: non-academic/informal phrasing {m_tone.group(0)!r} in visible text")
        for idx, raw_ld in enumerate(parser.jsonld_blocks):
            try:
                parsed_ld = json.loads(raw_ld)
            except json.JSONDecodeError as exc:
                issues.append(f"{rel}: invalid JSON-LD #{idx + 1}: {exc}")
                continue
            if not isinstance(parsed_ld, dict) or "@context" not in parsed_ld or ("@type" not in parsed_ld and "@graph" not in parsed_ld):
                issues.append(f"{rel}: incomplete JSON-LD #{idx + 1} keys")

        if rel == "coolops.html":
            for req in ("v0.6.1", "physical_facility_validated: false", 'id="terminal-stage"'):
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

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"PASS: {len(html_files)} HTML files, canonicals, links, metadata, sitemap, canvas ARIA, .actions buttons, JSON-LD & CSS assets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

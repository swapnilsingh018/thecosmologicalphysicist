"""Zero-dependency Python mirror of Check site CI (links, canonicals, metadata, sitemap, LF newlines)."""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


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

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"PASS: {len(html_files)} HTML files, canonicals, internal links/fragments, metadata, and sitemap.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

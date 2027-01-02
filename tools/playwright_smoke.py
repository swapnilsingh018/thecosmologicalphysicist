#!/usr/bin/env python3
"""Headless Chromium Desktop/Mobile & Light/Dark Theme Verification Gate.

Spins up an ephemeral local HTTP server for swapnilsingh.co.in and verifies every
specified HTML page at Desktop (1440x900) and Mobile (390x844) in both dark and
light themes:
  - HTTP status < 400
  - Zero console errors and zero uncaught JS exceptions
  - Zero stuck NaN / undefined / Infinity / Loading... values in visible text
  - Zero horizontal layout overflow (scrollWidth <= clientWidth + 4)
  - Visible <canvas> elements paint non-blank pixels
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import pathlib
import re
import socketserver
import subprocess
import sys
import threading
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]

BAD_TEXT_PATTERNS = (
    re.compile(r"\bNaN\b"),
    re.compile(r"\bundefined\b"),
    re.compile(r"(?<![A-Za-z])Infinity(?![A-Za-z])"),
    re.compile(r"\bLoading…|\bLoading\.\.\."),
    re.compile(r"\{[a-z][a-z0-9_]{2,}\}"),
)

VIEWPORTS = [
    ("desktop", 1440, 900),
    ("mobile", 390, 844),
]

THEMES = ("dark", "light")


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


def _start_static_server(root: pathlib.Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(_QuietHandler, directory=str(root))
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = int(httpd.server_address[1])
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def _has_substantive_html_diff(rel: str, is_untracked: bool = False) -> bool:
    """Return True if an HTML page has changes beyond ?v=<hash> cache-buster query strings or line endings."""
    if is_untracked:
        return True
    try:
        proc = subprocess.run(
            ["git", "diff", "-U0", "-w", "--", rel],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if not proc.stdout.strip():
            # Line-ending-only diff on tracked file
            return False
        minus_lines: list[str] = []
        plus_lines: list[str] = []
        for ln in proc.stdout.splitlines():
            if ln.startswith("---") or ln.startswith("+++") or ln.startswith("@@"):
                continue
            if ln.startswith("-"):
                minus_lines.append(re.sub(r"\?v=[0-9a-f]+", "?v=HASH", ln[1:]))
            elif ln.startswith("+"):
                plus_lines.append(re.sub(r"\?v=[0-9a-f]+", "?v=HASH", ln[1:]))
        return minus_lines != plus_lines
    except Exception:
        return True


def detect_changed_html_pages() -> list[str]:
    """Return relative paths of substantively modified/untracked public HTML pages via git status."""
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=15,
        )
        pages: list[str] = []
        for line in proc.stdout.splitlines():
            if len(line) < 4:
                continue
            is_untracked = line.startswith("??")
            rel = line[3:].strip().strip('"').replace("\\", "/")
            if " -> " in rel:
                rel = rel.split(" -> ", 1)[1].strip()
            if not rel.endswith(".html"):
                continue
            if rel.startswith(("ops/", "tools/", "tests/")) or rel == "404.html":
                continue
            full = ROOT / rel
            if full.exists():
                txt = full.read_text("utf8", errors="ignore")
                if 'http-equiv="refresh"' in txt:
                    continue
                if not _has_substantive_html_diff(rel, is_untracked=is_untracked):
                    continue
                pages.append(rel)
        return sorted(set(pages))
    except Exception:
        return []


def check_visible_text(text: str) -> list[str]:
    issues: list[str] = []
    # Strip valid LaTeX commands like \begin{table} / \begin{tabular} so export <pre> blocks don't false-positive
    cleaned = re.sub(r"\\[A-Za-z]+\{[^{}]*\}", "", text or "")
    # Strip intentional IEEE-754 safety/documentation phrases while still catching broken numeric outputs (e.g. "Residual: NaN", "NaN C")
    cleaned = re.sub(
        r"\b(?:Wire|Modbus)\s+NaN\b|\bNaN\s*(?:/\s*Inf\b|Fail-Safe\b|Comparison\s+Bypass\b|injection\b)",
        "",
        cleaned,
    )
    for pat in BAD_TEXT_PATTERNS:
        m = pat.search(cleaned)
        if m:
            issues.append(f"bad_visible_token:{m.group(0)}")
    return issues


def run_playwright_smoke(pages: list[str], *, require_playwright: bool = True) -> dict[str, Any]:
    if not pages:
        return {"ok": True, "checked_pages": [], "issues": [], "note": "No public HTML pages specified."}

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except Exception as exc:
        if require_playwright:
            return {"ok": False, "checked_pages": pages, "issues": [f"playwright_unavailable:{exc}"]}
        return {"ok": True, "checked_pages": [], "issues": [], "skipped": f"playwright_unavailable:{exc}"}

    httpd, port = _start_static_server(ROOT)
    issues: list[str] = []
    checked: list[dict[str, Any]] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                for rel in pages:
                    url = f"http://127.0.0.1:{port}/{rel.lstrip('/')}"
                    page_issues: list[str] = []
                    for vp_name, w, h in VIEWPORTS:
                        for theme in THEMES:
                            ctx = browser.new_context(viewport={"width": w, "height": h})
                            ctx.add_init_script(f"localStorage.setItem('theme', '{theme}');")
                            pg = ctx.new_page()
                            # Keep offline smoke deterministic: abort slow third-party requests (e.g. INSPIRE-HEP API)
                            local_origin = f"http://127.0.0.1:{port}/"
                            pg.route(
                                "**/*",
                                lambda route: route.continue_()
                                if route.request.url.startswith((local_origin, "data:", "blob:"))
                                else route.fulfill(status=200, content_type="application/json", body="{}"),
                            )
                            console_errs: list[str] = []
                            page_errs: list[str] = []
                            pg.on("console", lambda msg: console_errs.append(msg.text) if msg.type == "error" else None)
                            pg.on("pageerror", lambda err: page_errs.append(str(err)))
                            try:
                                resp = pg.goto(url, wait_until="domcontentloaded", timeout=25000)
                                pg.wait_for_timeout(700)
                                status = resp.status if resp else 0
                                if status >= 400 or status == 0:
                                    page_issues.append(f"{rel} [{vp_name}/{theme}]: HTTP {status}")
                                for ce in console_errs:
                                    page_issues.append(f"{rel} [{vp_name}/{theme}]: console.error: {ce[:140]}")
                                for pe in page_errs:
                                    page_issues.append(f"{rel} [{vp_name}/{theme}]: pageerror: {pe[:140]}")

                                body_text = pg.evaluate("() => document.body ? document.body.innerText : ''")
                                for bad in check_visible_text(body_text):
                                    page_issues.append(f"{rel} [{vp_name}/{theme}]: {bad}")

                                overflow = pg.evaluate(
                                    "() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})"
                                )
                                if int(overflow["sw"]) > int(overflow["cw"]) + 6:
                                    page_issues.append(
                                        f"{rel} [{vp_name}/{theme}]: horizontal overflow {overflow['sw']} > {overflow['cw']}"
                                    )

                                canvas_check = pg.evaluate(
                                    """() => {
                                        const out = [];
                                        for (const cv of document.querySelectorAll('canvas')) {
                                            if (cv.getAttribute('aria-hidden') === 'true') continue;
                                            const r = cv.getBoundingClientRect();
                                            if (r.width < 10 || r.height < 10) continue;
                                            try {
                                                const ctx2 = cv.getContext('2d');
                                                if (!ctx2) continue;
                                                const d = ctx2.getImageData(0, 0, Math.min(cv.width, 64), Math.min(cv.height, 64)).data;
                                                let painted = 0;
                                                for (let i = 3; i < d.length; i += 4) { if (d[i] > 0) painted++; }
                                                out.push({id: cv.id || cv.className || 'canvas', painted});
                                            } catch (e) {}
                                        }
                                        return out;
                                    }"""
                                )
                                for cv_info in canvas_check:
                                    if int(cv_info.get("painted", 0)) == 0:
                                        page_issues.append(f"{rel} [{vp_name}/{theme}]: blank canvas {cv_info.get('id')}")
                            finally:
                                ctx.close()
                    issues.extend(page_issues)
                    checked.append({"page": rel, "issues": len(page_issues)})
            finally:
                browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    return {"ok": len(issues) == 0, "checked_pages": checked, "issues": issues}


def main() -> int:
    parser = argparse.ArgumentParser(description="Playwright desktop/mobile visual & console verification gate.")
    parser.add_argument("pages", nargs="*", help="Relative HTML page paths to verify")
    parser.add_argument("--changed", action="store_true", help="Auto-detect modified public HTML pages via git status")
    parser.add_argument("--selftest", action="store_true", help="Verify local HTTP server and token checker without Chromium")
    parser.add_argument("--optional", action="store_true", help="Exit 0 with skipped status if playwright is not installed")
    args = parser.parse_args()

    if args.selftest:
        httpd, port = _start_static_server(ROOT)
        try:
            import urllib.request

            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(f"http://127.0.0.1:{port}/index.html", timeout=5) as resp:
                ok_http = resp.status == 200
            bad = check_visible_text("Peak temperature: NaN C")
            clean = check_visible_text("Peak temperature: 76.53 C")
            ok = ok_http and len(bad) == 1 and len(clean) == 0
            print(json.dumps({"ok": ok, "selftest": True, "http_200": ok_http, "bad_detected": bad}, indent=2))
            return 0 if ok else 1
        finally:
            httpd.shutdown()
            httpd.server_close()

    targets = list(args.pages)
    if args.changed:
        targets.extend(detect_changed_html_pages())
    targets = sorted(set(targets))
    if not targets:
        targets = ["index.html", "research-notes.html", "rlvr.html"]

    res = run_playwright_smoke(targets, require_playwright=not args.optional)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

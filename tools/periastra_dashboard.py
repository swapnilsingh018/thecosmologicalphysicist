#!/usr/bin/env python3
"""Render the unified Periastra Operations Console HTML using assets/v3/skilltree-os.{css,js}."""
from __future__ import annotations

import json
import pathlib
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSS_PATH = ROOT / "assets" / "v3" / "skilltree-os.css"
JS_PATH = ROOT / "assets" / "v3" / "skilltree-os.js"


def render_dashboard_html(state: dict[str, Any]) -> str:
    css = CSS_PATH.read_text(encoding="utf-8")
    js = JS_PATH.read_text(encoding="utf-8")
    safe_json = (
        json.dumps(state, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Periastra Operations Console</title>
  <style>
    @font-face {{ font-family: "LM Roman"; src: url("/assets/fonts/lm-roman-10.woff") format("woff"); font-weight: 400; font-style: normal; font-display: swap; }}
    @font-face {{ font-family: "Crimson Pro"; src: url("/assets/fonts/crimson-pro.woff") format("woff"); font-weight: 400; font-style: normal; font-display: swap; }}
    @font-face {{ font-family: "Fira Sans"; src: url("/assets/fonts/fira-sans.woff") format("woff"); font-weight: 400; font-style: normal; font-display: swap; }}
    @font-face {{ font-family: "Fira Sans"; src: url("/assets/fonts/fira-sans-medium.woff") format("woff"); font-weight: 500; font-style: normal; font-display: swap; }}
    html, body {{ margin: 0; padding: 0; background: #08090b; color: #f5f2ec; }}
{css}
  </style>
</head>
<body>
  <div id="periastra-app"></div>
  <script>
{js}
  </script>
  <script>
    (function () {{
      const STATE = {safe_json};
      const isHttp = location.protocol === 'http:' || location.protocol === 'https:';
      window.PeriastraConsole.mount(document.getElementById('periastra-app'), STATE, {{ liveApi: isHttp }});
    }})();
  </script>
</body>
</html>
"""

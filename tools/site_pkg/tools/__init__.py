"""Modular builders for new and upgraded Periastra Workbench tools."""

from __future__ import annotations

import re

from ..common import e, ld_graph, page, v


def wb_tool_page(
    path: str,
    body: str,
    *,
    short_title: str,
    assumptions: str,
    description: str,
    active: str = "workbench",
    og_image: str = "assets/og-periastra.png",
    extra: str = "",
):
    body = re.sub(
        r"<h1([^>]*)>.*?</h1>",
        lambda m: f"<h1{m.group(1)}>{e(short_title)}</h1>",
        body,
        count=1,
        flags=re.S,
    )
    assumptions_html = (
        '\n    <section class="wrap" style="padding:0 0 2.5rem" aria-labelledby="assumptions-h">'
        '<div style="border-top:1px solid var(--px-line);padding-top:1.25rem;max-width:74ch">'
        '<h2 id="assumptions-h" style="font-size:1rem;margin:0 0 .45rem;color:var(--px-ink)">Assumptions and limits</h2>'
        f'<p style="font-size:.88rem;line-height:1.62;color:var(--ink-2);margin:0">{e(assumptions)}</p>'
        "</div></section>"
    )
    body = body + assumptions_html
    extra = re.sub(r'"name":\s*"[^"]+"', f'"name": "{short_title}"', extra, count=1)
    return page(
        path,
        body,
        title=f"{short_title} | Periastra Workbench",
        description=description,
        active=active,
        og_image=og_image,
        extra=extra,
    )


__all__ = ["e", "ld_graph", "v", "wb_tool_page"]

#!/usr/bin/env python3
"""
Periastra 1-Page Custom PoV Technical Tear-Down & Paid SOW Generator (v4).

Generates a bespoke, print-to-PDF executive HTML memorandum (`ops/sows/pov_<id>_<slug>.html`)
combining live LangGraph prospect research, sqlite-vec semantic portfolio matches, and verified
local physics solver receipts into a scoped 2-Week Paid Proof-of-Value Audit SOW.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
from typing import Any

import ops_workflow
import periastra_engines
import periastra_knowledge
import periastra_llm
import periastra_memory


def _ensure_pov_column(ops_dir: pathlib.Path) -> None:
    conn = periastra_engines.init_engine_db(ops_dir)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(opportunities)").fetchall()}
    if "pov_path" not in cols:
        conn.execute("ALTER TABLE opportunities ADD COLUMN pov_path TEXT DEFAULT ''")
        conn.commit()
    conn.close()


def generate_pov_brief(ops_dir: pathlib.Path, opp_id: int, allow_network: bool = True) -> dict[str, Any]:
    """Generate a custom 1-page technical PoV feasibility memo & printable SOW for an opportunity."""
    _ensure_pov_column(ops_dir)
    conn = periastra_engines.init_engine_db(ops_dir)
    opp = conn.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    conn.close()
    if not opp:
        raise ValueError(f"Opportunity #{opp_id} not found")

    raw_title = str(opp["title"] or "Technical Feasibility Brief")
    title = re.sub(r"^(?:Re:\s*|Fwd:\s*)+", "", raw_title, flags=re.IGNORECASE).strip() or raw_title
    org = str(opp["org"] or "Prospect Team")
    contact_name = str(opp["contact_name"] or "Engineering Lead")
    contact_email = str(opp["contact_email"] or "")
    summary = str(opp["research_summary"] or opp["summary"] or "")
    est_eur = int(opp["est_value_eur"] or 7500)
    pov_fee_eur = max(3500, min(9500, int(round((est_eur * 0.45) / 500.0) * 500)))

    source = str(opp["source"] or "")
    track_match = periastra_knowledge.match_verified_proof(title, summary, org=org, source=source)
    receipt = periastra_engines._select_verified_physics_receipt(ops_dir, title, summary, org=org, source=source)
    all_rag = periastra_memory.search_memory(ops_dir, f"{title} {org} {summary}", top_k=6, allow_network=allow_network)
    # Never expose internal winning_hook CRM records in external client-facing SOW PDFs
    rag_hits = [h for h in all_rag if h.get("kind") != "winning_hook" and str(h.get("url") or "").startswith("https://www.swapnilsingh.co.in/")][:3]
    # Guarantee the exact verified track proof is always the #1 matched proof in the SOW
    if not any(h.get("url") == track_match["proof_url"] for h in rag_hits):
        rag_hits.insert(0, {"title": track_match["proof_title"], "url": track_match["proof_url"], "kind": track_match["track_name"], "content": track_match["verified_receipt"]})
        rag_hits = rag_hits[:3]
    cal_url = periastra_llm.load_secrets(ops_dir).get("CALCOM_URL", "")

    rag_txt = "\n".join(f"- {h['title']} ({h['url']}): {h['content'][:180]}" for h in rag_hits)

    # Structured executive copy via live free LLM (with clean deterministic fallback)
    sections = {
        "problem": f"Addressing {title} at {org} requires reproducible numerical verification, explicit conservation bounds, and clear failure-mode characterization before committing full engineering compute.",
        "deliverables": [
            "Week 1 — Baseline Diagnostic & Verification Harness: reproduce target boundary conditions and quantify current numerical residual, mesh/grid sensitivity, or constraint drift.",
            "Week 2 — Prototype Solver / Projection Layer & Sensitivity Benchmark: deliver runnable Python/C++/OpenFOAM verification kernel with automated regression tests.",
            "Executive Engineering Handover: 1-page quantitative readout, reproducible repository, and clear go/no-go scaling roadmap.",
        ],
        "acceptance": f"All code ships with deterministic unit tests and explicit physical tolerance bounds modeled on our verified baseline: {receipt}",
    }

    if allow_network and periastra_llm.get_provider_status(ops_dir)["llm_ready"]:
        prompt = (
            f"Prospect: {contact_name} at {org}\n"
            f"Track: {track_match['track_name']} (Pricing anchor: {track_match['pricing_anchor']})\n"
            f"Technical Context: {title}\n"
            f"Researched Details: {summary[:900]}\n"
            f"Exact Domain-Matched Verified Receipt (use ONLY this domain's numbers — NEVER mix unrelated engines): {receipt}\n"
            f"Matched Portfolio Proofs:\n{rag_txt}\n\n"
            'Return ONLY valid JSON with exact keys: {"problem": "2-3 concrete plain-text sentences on their exact technical bottleneck", '
            '"deliverables": ["Week 1 deliverable (1-2 sentences)", "Week 2 deliverable (1-2 sentences)", "Final handover artifact (1 sentence)"], '
            '"acceptance": "2 sentences defining quantitative verification tolerances using ONLY the verified domain metrics above"}. '
            "ZERO LaTeX ($...$, \\nabla, \\times), ZERO hype words, ZERO exclamation marks. Scope strictly fits <=18 hrs/week Florence delivery."
        )
        res = periastra_llm.generate_text(
            ops_dir,
            "pov-sow-architect",
            periastra_llm.DEEP_TECH_SYSTEM_PROMPT,
            prompt,
            max_tokens=560,
            enforce_style_gate=False,
            tier="reasoning",
        )
        if res and res.get("text"):
            jm = re.search(r"\{[\s\S]*\}", res["text"])
            if jm:
                try:
                    parsed = json.loads(jm.group(0))
                    if isinstance(parsed.get("problem"), str) and len(parsed["problem"]) > 30:
                        sections["problem"] = ops_workflow.sanitize_plain_text(parsed["problem"])
                    if isinstance(parsed.get("deliverables"), list) and len(parsed["deliverables"]) >= 2:
                        sections["deliverables"] = [ops_workflow.sanitize_plain_text(str(x)) for x in parsed["deliverables"][:4]]
                    if isinstance(parsed.get("acceptance"), str) and len(parsed["acceptance"]) > 25:
                        sections["acceptance"] = ops_workflow.sanitize_plain_text(parsed["acceptance"])
                except Exception:
                    pass

    today_s = dt.date.today().strftime("%d %b %Y")
    slug = ops_workflow.slugify(f"{org}-{title}", max_len=44)
    sow_dir = ops_dir / "sows"
    sow_dir.mkdir(parents=True, exist_ok=True)
    out_file = sow_dir / f"pov_{opp_id:03d}_{slug}.html"

    deliv_html = "".join(f"<li>{html.escape(d)}</li>" for d in sections["deliverables"])
    proofs_html = "".join(
        f'<li><a href="{html.escape(h["url"])}" target="_blank" rel="noopener">{html.escape(h["title"])}</a> '
        f'<span class="muted">({html.escape(h["kind"])})</span></li>'
        for h in rag_hits
        if h.get("url")
    )
    cal_block = (
        f'<a class="cta-link" href="{html.escape(cal_url)}" target="_blank" rel="noopener">Schedule 15-Min Scoping Call (CET) ↗</a>'
        if cal_url
        else '<span class="muted">Reply directly to swapnilsingh.ph@gmail.com to confirm a 15-minute CET scoping call.</span>'
    )

    page_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Periastra Labs — 2-Week Technical PoV Brief ({html.escape(org)})</title>
<style>
  :root {{ --ink:#121418; --ink2:#3e4552; --line:#d9d5cc; --accent:#9a6b25; --bg:#faf8f4; --card:#ffffff; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:28px; background:#0b0d12; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif; color:var(--ink); }}
  .sheet {{ max-width:860px; margin:0 auto; background:var(--card); border-radius:10px; padding:34px 40px; box-shadow:0 18px 50px rgba(0,0,0,.38); }}
  .toolbar {{ max-width:860px; margin:0 auto 14px; display:flex; justify-content:space-between; align-items:center; color:#d8d3c9; font-size:13px; }}
  .btn {{ background:#ebb568; color:#0b0d12; border:none; border-radius:6px; padding:7px 14px; font-weight:600; cursor:pointer; }}
  .head {{ display:flex; justify-content:space-between; align-items:flex-start; border-bottom:2px solid var(--ink); padding-bottom:14px; margin-bottom:18px; gap:18px; }}
  .brand {{ font-size:11px; letter-spacing:.14em; text-transform:uppercase; color:var(--accent); font-weight:700; margin-bottom:4px; }}
  h1 {{ margin:0; font-size:21px; line-height:1.25; }}
  .meta {{ text-align:right; font-size:12px; color:var(--ink2); line-height:1.5; white-space:nowrap; }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:16px; }}
  .box {{ border:1px solid var(--line); background:var(--bg); border-radius:7px; padding:12px 14px; font-size:13px; line-height:1.5; }}
  .box h2 {{ margin:0 0 6px; font-size:11px; text-transform:uppercase; letter-spacing:.1em; color:var(--accent); }}
  h3 {{ margin:14px 0 6px; font-size:12px; text-transform:uppercase; letter-spacing:.1em; color:var(--accent); }}
  p {{ margin:0 0 10px; font-size:13.5px; line-height:1.58; color:var(--ink); }}
  ul, ol {{ margin:0 0 12px; padding-left:20px; font-size:13.3px; line-height:1.56; }}
  li {{ margin-bottom:5px; }}
  .receipt {{ border-left:3px solid var(--accent); background:#f5efe4; padding:10px 14px; font-size:12.8px; line-height:1.5; margin:12px 0; }}
  .terms {{ width:100%; border-collapse:collapse; margin-top:8px; font-size:12.8px; }}
  .terms td, .terms th {{ border:1px solid var(--line); padding:7px 10px; text-align:left; }}
  .terms th {{ background:var(--bg); font-size:11px; text-transform:uppercase; letter-spacing:.06em; color:var(--ink2); }}
  .foot {{ margin-top:18px; padding-top:12px; border-top:1px solid var(--line); display:flex; justify-content:space-between; align-items:center; font-size:12px; color:var(--ink2); gap:12px; flex-wrap:wrap; }}
  .cta-link {{ color:var(--accent); font-weight:600; text-decoration:none; }}
  .muted {{ color:var(--ink2); }}
  @media print {{
    @page {{ size:A4; margin:12mm; }}
    body {{ background:#fff; padding:0; }}
    .toolbar {{ display:none; }}
    .sheet {{ box-shadow:none; padding:0; max-width:none; border-radius:0; }}
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <span>Periastra Labs · Executive 1-Page PoV Brief (#{opp_id})</span>
    <button class="btn" onclick="window.print()">Print / Save as PDF</button>
  </div>
  <article class="sheet">
    <header class="head">
      <div>
        <div class="brand">Periastra Labs · Technical Proof-of-Value SOW</div>
        <h1>{html.escape(title)}</h1>
      </div>
      <div class="meta">
        <strong>Prepared for:</strong> {html.escape(contact_name)} ({html.escape(org)})<br>
        {f'<span>{html.escape(contact_email)}</span><br>' if contact_email else ''}
        <strong>Date:</strong> {today_s} · <strong>Ref:</strong> PL-POV-{opp_id:03d}
      </div>
    </header>

    <h3>1. Engineering Problem Statement</h3>
    <p>{html.escape(sections['problem'])}</p>

    <h3>2. Scoped 2-Week Proof-of-Value Deliverables</h3>
    <ol>{deliv_html}</ol>

    <h3>3. Quantitative Verification Gate &amp; Prior Proven Receipts</h3>
    <p>{html.escape(sections['acceptance'])}</p>
    <div class="receipt"><strong>Verified Periastra Baseline Receipt:</strong> {html.escape(receipt)}</div>

    <div class="grid2">
      <div class="box">
        <h2>Matched Public Portfolio Proofs</h2>
        <ul>{proofs_html}</ul>
      </div>
      <div class="box">
        <h2>Commercial Structure (Fixed-Fee Wedge)</h2>
        <table class="terms">
          <tr><th>Phase</th><th>Duration</th><th>Fixed Fee</th></tr>
          <tr><td><strong>2-Week PoV Audit</strong></td><td>10 business days</td><td><strong>€{pov_fee_eur:,}</strong></td></tr>
          <tr><td>Optional Full Sprint</td><td>4–8 weeks</td><td>Scoped post-PoV (€{est_eur:,}+)</td></tr>
        </table>
        <p style="margin:8px 0 0;font-size:12px;color:var(--ink2)">Mutual NDA signed prior to data exchange. 100% client IP ownership on custom project code and verification reports.</p>
      </div>
    </div>

    <footer class="foot">
      <div><strong>Swapnil Kumar Singh</strong> · Computational Physicist &amp; Multiphysics Engineer · Florence, Italy (CET)<br>https://www.swapnilsingh.co.in · swapnilsingh.ph@gmail.com</div>
      <div>{cal_block}</div>
    </footer>
  </article>
</body>
</html>
"""
    out_file.write_text(page_html, encoding="utf-8")

    conn = periastra_engines.init_engine_db(ops_dir)
    conn.execute("UPDATE opportunities SET pov_path = ? WHERE id = ?", (str(out_file), opp_id))
    conn.commit()
    conn.close()

    return {
        "ok": True,
        "opp_id": opp_id,
        "org": org,
        "pov_fee_eur": pov_fee_eur,
        "pov_path": str(out_file),
        "pov_url": f"/sows/{out_file.name}",
        "rag_matches": len(rag_hits),
    }

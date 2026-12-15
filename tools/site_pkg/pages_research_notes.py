"""Daily Research Notes and Live Product Verification Telemetry pages."""
from .common import *


def _load_dispatches() -> list[dict]:
    p = ROOT / "content" / "research_dispatches.json"
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text("utf8"))
        return list(data.get("dispatches") or [])
    except Exception:
        return []


def _load_telemetry() -> dict:
    p = ROOT / "content" / "daily_product_telemetry.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text("utf8"))
    except Exception:
        return {}


def latest_research_strip_html(prefix: str = "", limit: int = 3) -> str:
    """Compact verified research-notes strip for research.html and lab.html."""
    items = _load_dispatches()[:limit]
    if not items:
        return ""
    cards = []
    for d in items:
        cards.append(
            f'<li class="essay-card"><a href="{prefix}research-notes/{e(d["slug"])}.html">'
            f'<span class="essay-tag">{e(d.get("track_label", "Research Note"))} · arXiv:{e(d.get("arxiv_id", ""))}</span>'
            f'<h3>{e(d["title"])}</h3>'
            f'<p>{e(d.get("dek", ""))}</p>'
            f'<span class="essay-meta">{e(d.get("date", ""))} · {e(d.get("verification_engine", ""))} · SHA-256 {e(d.get("receipt_sha256", "")[:12])}</span>'
            f'</a></li>'
        )
    return f"""
    <section class="band" id="daily-research-notes" aria-labelledby="h-daily-rn">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title" id="h-daily-rn">Daily research notes and engine checks</h2>
          <a class="text-link" href="{prefix}research-notes.html">All research notes →</a>
        </div>
        <ul class="essay-grid">{"".join(cards)}</ul>
      </div>
    </section>"""


def build_research_notes():
    dispatches = _load_dispatches()
    telemetry = _load_telemetry()
    engines = telemetry.get("engines") or {}
    updated_date = telemetry.get("date") or BUILD_DATE

    eng_rows = []
    for eng_id, meta in [
        ("periastra-rlvr", ("Periastra RLVR", "rlvr.html")),
        ("periastra-guard", ("Periastra Guard", "lawbench.html")),
        ("periastra-coolops", ("Periastra CoolOps", "coolops.html")),
        ("periastra-adjoint-cht", ("Periastra Adjoint CHT", "workbench/adjoint-coldplate-topo.html")),
    ]:
        rec = engines.get(eng_id) or {}
        st = str(rec.get("status") or "pending").lower()
        st_lbl = "PASS" if st == "pass" else st.upper()
        metric = str(rec.get("summary_metric") or "Awaiting scheduled verification run.")
        sha = str(rec.get("receipt_sha256") or "none")[:16]
        eng_rows.append(
            f"<tr>"
            f"<td><a href=\"{meta[1]}\"><strong>{e(meta[0])}</strong></a></td>"
            f"<td><code>{e(st_lbl)}</code></td>"
            f"<td>{e(metric)}</td>"
            f"<td><code>{e(sha)}</code></td>"
            f"</tr>"
        )

    cards = []
    for d in dispatches:
        cards.append(
            f'<li class="essay-card"><a href="research-notes/{e(d["slug"])}.html">'
            f'<span class="essay-tag">{e(d.get("track_label", "Research"))} · arXiv:{e(d.get("arxiv_id", ""))}</span>'
            f'<h3>{e(d["title"])}</h3>'
            f'<p>{e(d.get("dek", ""))}</p>'
            f'<span class="essay-meta">{e(d.get("date", ""))} · {e(d.get("verification_engine", ""))} · SHA-256 {e(d.get("receipt_sha256", "")[:12])}</span>'
            f'</a></li>'
        )

    hub_body = f"""
    <section class="page-head"><div class="wrap">
      <h1>Daily research notes</h1>
      <p class="lede">Short technical notes cross-checking recent arXiv preprints against local float64 solvers and signed SHA-256 verification receipts.</p>
    </div></section>
    <div class="wrap">
      <section class="band" style="padding-top:0" aria-labelledby="h-tel-board">
        <div class="section-head">
          <h2 class="section-title" id="h-tel-board">Engine verification telemetry ({e(updated_date)})</h2>
          <span class="meta">Digest <code>{e(str(telemetry.get("overall_receipt_sha256", ""))[:16])}</code></span>
        </div>
        <div class="table-wrap" style="overflow-x:auto">
          <table class="data-table" style="width:100%;border-collapse:collapse">
            <thead>
              <tr>
                <th style="text-align:left;padding:.55rem .7rem">Engine</th>
                <th style="text-align:left;padding:.55rem .7rem">Status</th>
                <th style="text-align:left;padding:.55rem .7rem">Measured result</th>
                <th style="text-align:left;padding:.55rem .7rem">SHA-256</th>
              </tr>
            </thead>
            <tbody>
              {"".join(eng_rows)}
            </tbody>
          </table>
        </div>
      </section>

      <section class="band" aria-labelledby="h-rn-list">
        <h2 class="section-title" id="h-rn-list">Published technical notes ({len(dispatches)})</h2>
        <ul class="essay-grid">{"".join(cards)}</ul>
      </section>
    </div>
    {cta_band("Commission a verification study", "Fixed-scope multiphysics verification, conservation-law surrogates, and physics RLVR environments.")}"""

    page(
        "research-notes.html",
        hub_body,
        title=f"Daily research notes | {NAME}",
        description="Technical research notes cross-checking recent arXiv preprints against float64 conservation-law solvers and signed verification receipts.",
        active="research",
    )

    for d in dispatches:
        slug = d["slug"]
        arxiv_id = d.get("arxiv_id", "")
        arxiv_url = d.get("arxiv_url", f"https://arxiv.org/abs/{arxiv_id}")
        prod_href = "../" + str(d.get("product_href") or "lab.html").lstrip("/")
        wb_href = "../" + str(d.get("workbench_href") or "workbench.html").lstrip("/")

        note_body = f"""
        <article class="essay-article">
          <header class="essay-head"><div class="wrap">
            <a class="essay-back" href="../research-notes.html">← All research notes</a>
            <span class="essay-tag">{e(d.get("track_label", "Research Note"))} · {e(d.get("date", ""))}</span>
            <h1>{e(d["title"])}</h1>
            <p class="lede">{e(d.get("dek", ""))}</p>
            <p class="essay-byline">Reference preprint: <a href="{e(arxiv_url)}" target="_blank" rel="noopener">arXiv:{e(arxiv_id)}</a> ({e(d.get("paper_authors", ""))}, {e(d.get("paper_published", ""))})</p>
          </div></header>

          <div class="wrap essay-prose">
            <h2>Problem context</h2>
            <p><strong>Preprint:</strong> {e(d.get("paper_title", ""))}</p>
            <p>{e(d.get("problem", ""))}</p>

            <h2>Physical and numerical assessment</h2>
            <p>{e(d.get("analysis", ""))}</p>

            <h2>Local engine verification check</h2>
            <p>{e(d.get("verification_summary", ""))}</p>
            <ul>
              <li><strong>Engine:</strong> <code>{e(d.get("verification_engine", ""))}</code></li>
              <li><strong>Measured output:</strong> {e(d.get("verification_metric", ""))}</li>
              <li><strong>SHA-256 receipt prefix:</strong> <code>{e(d.get("receipt_sha256", ""))}</code></li>
            </ul>

            <h2>Assumptions and limits</h2>
            <p>{e(d.get("assumptions_and_limits", ""))}</p>

            <aside class="case-engine-box" aria-label="Related software and workbench">
              <span class="case-exec-kicker">Related software and solver</span>
              <h3>Inspect the code and browser workbench</h3>
              <p>Run the underlying float64 models directly in the browser or inspect the Apache-2.0 source packages.</p>
              <div class="actions" style="margin-top:0">
                <a class="btn btn-primary" href="{e(prod_href)}">{e(d.get("product_label", "Periastra Labs"))}</a>
                <a class="btn" href="{e(wb_href)}">{e(d.get("workbench_label", "Open Workbench"))}</a>
                <a class="btn" href="../services.html">Scope a sprint</a>
              </div>
            </aside>
          </div>
        </article>
        {cta_band("Discuss this topic", "Technical consulting on multiphysics solvers, conservation projections, and physics RLVR suites.", prefix="../")}"""

        page(
            f"research-notes/{slug}.html",
            note_body,
            title=f"{d['title']} | {NAME}",
            description=str(d.get("dek") or d["title"])[:160],
            active="research",
        )

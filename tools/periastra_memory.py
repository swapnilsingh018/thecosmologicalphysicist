#!/usr/bin/env python3
"""
Periastra Semantic RAG & Winning-Hook Memory Engine (sqlite-vec + gemini-embedding-001).

Indexes Swapnil's entire technical portfolio (projects, workbench solvers, real physics solver receipts,
and proven replied/winning outreach hooks) into a persistent vector index (`ops/periastra_memory.db`).

Degrades cleanly to pure-Python cosine similarity + deterministic hashed embeddings in minimal CI
environments without `sqlite-vec` or network keys.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import pathlib
import re
import sqlite3
import struct
import urllib.parse
import urllib.request
from typing import Any

import ops_workflow
import periastra_llm

try:
    import sqlite_vec
    HAS_SQLITE_VEC = True
except Exception:
    HAS_SQLITE_VEC = False
    sqlite_vec = None  # type: ignore[assignment]

ROOT = pathlib.Path(__file__).resolve().parents[1]
EMBED_DIM = 768
GEMINI_EMBED_MODEL = "models/gemini-embedding-001"


def _pack_f32(vec: list[float]) -> bytes:
    return struct.pack(f"<{len(vec)}f", *vec)


def _normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    if norm <= 1e-12:
        return vec
    return [x / norm for x in vec]


def _local_hash_embed(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Deterministic offline 768-dim token + trigram signed-projection embedding."""
    vec = [0.0] * dim
    tokens = re.findall(r"[a-z0-9_+-]{2,}", (text or "").lower())
    if not tokens:
        return vec
    feats: list[str] = list(tokens)
    for tok in tokens:
        if len(tok) >= 4:
            for i in range(len(tok) - 2):
                feats.append(f"3:{tok[i:i+3]}")
    for i in range(len(tokens) - 1):
        feats.append(f"2:{tokens[i]}_{tokens[i+1]}")
    for f in feats:
        h = hashlib.blake2b(f.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(h[:4], "little") % dim
        sign = 1.0 if (h[4] & 1) else -1.0
        vec[idx] += sign
    return _normalize(vec)


def _gemini_batch_embed(api_key: str, texts: list[str], dim: int = EMBED_DIM) -> list[list[float]] | None:
    """Batch embed up to 50 documents per call via Google AI Studio free gemini-embedding-001."""
    if not api_key or not texts:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/{GEMINI_EMBED_MODEL}:batchEmbedContents?key={urllib.parse.quote(api_key)}"
    out: list[list[float]] = []
    for start in range(0, len(texts), 40):
        chunk = texts[start : start + 40]
        payload = {
            "requests": [
                {
                    "model": GEMINI_EMBED_MODEL,
                    "content": {"parts": [{"text": t[:2400]}]},
                    "outputDimensionality": dim,
                }
                for t in chunk
            ]
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            embs = data.get("embeddings") or []
            if len(embs) != len(chunk):
                return None
            for e in embs:
                vals = [float(x) for x in (e.get("values") or [])]
                if len(vals) != dim:
                    return None
                out.append(_normalize(vals))
        except Exception:
            return None
    return out


def embed_texts(ops_dir: pathlib.Path, texts: list[str], allow_network: bool = True) -> tuple[list[list[float]], str]:
    """Return normalized 768-dim embeddings via Gemini free API (with offline hash fallback)."""
    if allow_network:
        gkey = periastra_llm.load_secrets(ops_dir).get("GEMINI_API_KEY", "")
        if gkey:
            vecs = _gemini_batch_embed(gkey, texts, dim=EMBED_DIM)
            if vecs is not None:
                return vecs, f"gemini-embedding-001:{EMBED_DIM}"
    return [_local_hash_embed(t, dim=EMBED_DIM) for t in texts], f"local_hash:{EMBED_DIM}"


def init_memory_db(ops_dir: pathlib.Path) -> tuple[sqlite3.Connection, bool]:
    db_path = ops_dir / "periastra_memory.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 15000")

    vec_loaded = False
    if HAS_SQLITE_VEC and sqlite_vec is not None:
        try:
            conn.enable_load_extension(True)
            sqlite_vec.load(conn)
            conn.enable_load_extension(False)
            vec_loaded = True
        except Exception:
            vec_loaded = False

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS memory_docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_key TEXT UNIQUE NOT NULL,
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            url TEXT DEFAULT '',
            content TEXT NOT NULL,
            embedding_backend TEXT DEFAULT '',
            embedding_json TEXT DEFAULT '',
            outcome_score REAL NOT NULL DEFAULT 1.0,
            updated_at TEXT NOT NULL
        )
        """
    )
    if vec_loaded:
        conn.execute(
            f"""
            CREATE VIRTUAL TABLE IF NOT EXISTS memory_vec USING vec0(
                doc_id INTEGER PRIMARY KEY,
                embedding float[{EMBED_DIM}]
            )
            """
        )
    conn.commit()
    return conn, vec_loaded


def _collect_portfolio_documents(ops_dir: pathlib.Path) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []

    # 1. Core verified physics receipts & solver capabilities
    receipts = [
        (
            "receipt:adjoint-cht",
            "solver_receipt",
            "Periastra Adjoint CHT — Darcy-Brinkman Conjugate Heat Transfer Discrete Adjoint",
            "https://www.swapnilsingh.co.in/workbench/adjoint-coldplate-topo.html",
            "Coupled Darcy-Brinkman conjugate heat transfer discrete adjoint topology optimization. Verified reverse-mode discrete adjoint sensitivities against central finite differences to max relative error 1.27e-8; Neumann Helmholtz filter + Heaviside chain sensitivity 6.26e-9. Ideal for cold-plate thermal design, microchannel CHT, OpenFOAM adjoint verification, and aerospace/fusion cooling.",
            1.25,
        ),
        (
            "receipt:guard-lawbench",
            "solver_receipt",
            "Periastra Guard & LawBench — Machine-Precision Solenoidal Conservation Projection",
            "https://www.swapnilsingh.co.in/lawbench.html",
            "Runtime divergence-free Hodge and curl projection layer for neural operators (FNO/PINN) and MHD/CFD surrogates. Enforces exact solenoidal constraints down to max discrete divergence 9.77e-15 (machine precision) without destabilizing rollouts. Ideal for stellarator MHD equilibrium, plasma physics, fusion magnetics, and incompressible fluid neural operators.",
            1.35,
        ),
        (
            "receipt:rlvr-pypi",
            "solver_receipt",
            "periastra-rlvr (PyPI 0.4.0) — Anti-Gaming Physics RLVR Environments",
            "https://www.swapnilsingh.co.in/projects/periastra-rlvr.html",
            "Open-source PyPI package periastra-rlvr 0.4.0 with 9 deterministic physics verification environments, AST execution firewall, and 0/950 adversarial reward-hacking pass rate. Ideal for AI post-training labs, GRPO/RLVR reasoning benchmarks, and scientific eval contracts.",
            1.30,
        ),
        (
            "receipt:coolops",
            "solver_receipt",
            "Periastra CoolOps — Liquid-Cooling Thermal Digital Twin (Pre-Hardware Read-Only Advisory)",
            "https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html",
            "Steady-state conjugate thermal closure validated at junction temperature Tj 84.5 C in strict pre-hardware read-only advisory mode. Covers direct liquid-cooled AI racks, CDU heat exchangers, ASME buffer tanks, and ASHRAE dew-point margin auditing.",
            1.15,
        ),
        (
            "receipt:two-phase-chf",
            "solver_receipt",
            "Two-Phase Microchannel Flow Boiling & Critical Heat Flux (CHF) Workbench",
            "https://www.swapnilsingh.co.in/workbench/two-phase-chf.html",
            "80-CV two-phase flow boiling microchannel solver (Lockhart-Martinelli, Mishima-Hibiki, Zivi void fraction, Chen-Kandlikar, Katto-Ohno CHF). First-Law enthalpy conservation relative error 1.263e-16, Chen superheat root closure 1.827e-12.",
            1.20,
        ),
    ]
    for dk, kind, title, url, body, score in receipts:
        docs.append({"doc_key": dk, "kind": kind, "title": title, "url": url, "content": body, "outcome_score": score})

    # 2. Site search-index.json (all ~115 built workbench solvers, case studies & publications!)
    idx_path = ROOT / "assets" / "v3" / "search-index.json"
    if not idx_path.exists():
        idx_path = ROOT / "search-index.json"
    if idx_path.exists():
        try:
            raw = json.loads(idx_path.read_text(encoding="utf-8"))
            items = raw.get("items", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
            for it in items[:140]:
                if not isinstance(it, dict):
                    continue
                rel_url = str(it.get("href") or it.get("url") or "").lstrip("/")
                if not rel_url or rel_url.startswith(("os.html", "private.html")):
                    continue
                full_url = rel_url if rel_url.startswith(("http://", "https://")) else f"https://www.swapnilsingh.co.in/{rel_url}"
                title = str(it.get("title") or rel_url).strip()
                sub = str(it.get("sub") or it.get("summary") or it.get("description") or "").strip()
                kw = str(it.get("keywords") or "").strip()
                grp = str(it.get("group") or "Site").strip()
                content = f"[{grp}] {title}. {sub} {kw}".strip()
                if len(content) < 20:
                    continue
                kind = "workbench" if "workbench/" in rel_url else ("case_study" if grp == "Case Studies" else ("publication" if grp == "Publications" else "portfolio_page"))
                boost = 1.22 if kind in ("workbench", "case_study") else (1.15 if grp == "Periastra Labs" else 1.0)
                docs.append(
                    {
                        "doc_key": f"site:{rel_url}",
                        "kind": kind,
                        "title": title,
                        "url": full_url,
                        "content": content[:1400],
                        "outcome_score": boost,
                    }
                )
        except Exception:
            pass

    # 3. Proven winning outreach hooks & replied CRM deals
    try:
        conn = ops_workflow.init_db(ops_dir)
        rows = conn.execute(
            """
            SELECT id, source, org, title, summary, crm_stage, url, proof_url
            FROM opportunities
            WHERE source = 'Gmail:Reply' OR crm_stage IN ('call_booked', 'proposal_sow', 'won')
            ORDER BY id DESC LIMIT 20
            """
        ).fetchall()
        conn.close()
        for r in rows:
            boost = 1.6 if r["crm_stage"] == "won" else 1.45
            docs.append(
                {
                    "doc_key": f"winning_hook:opp:{r['id']}",
                    "kind": "winning_hook",
                    "title": f"Proven Reply Hook ({r['org']}): {r['title']}",
                    "url": str(r["proof_url"] or r["url"] or ""),
                    "content": f"Verified human reply / engagement at {r['org']} on '{r['title']}': {r['summary']}",
                    "outcome_score": boost,
                }
            )
    except Exception:
        pass

    return docs


def index_portfolio_and_hooks(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Index Swapnil's entire portfolio, physics receipts, and winning hooks into sqlite-vec."""
    docs = _collect_portfolio_documents(ops_dir)
    if not docs:
        return {"ok": True, "indexed": 0, "vec_loaded": False, "backend": "none"}

    texts = [f"{d['title']}\n{d['content']}" for d in docs]
    vecs, backend = embed_texts(ops_dir, texts, allow_network=allow_network)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    conn, vec_loaded = init_memory_db(ops_dir)
    for d, v in zip(docs, vecs):
        conn.execute(
            """
            INSERT INTO memory_docs (doc_key, kind, title, url, content, embedding_backend, embedding_json, outcome_score, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(doc_key) DO UPDATE SET
                kind = excluded.kind,
                title = excluded.title,
                url = excluded.url,
                content = excluded.content,
                embedding_backend = excluded.embedding_backend,
                embedding_json = excluded.embedding_json,
                outcome_score = excluded.outcome_score,
                updated_at = excluded.updated_at
            """,
            (
                d["doc_key"],
                d["kind"],
                d["title"],
                d["url"],
                d["content"],
                backend,
                "" if vec_loaded else json.dumps(v),
                float(d["outcome_score"]),
                now,
            ),
        )
        doc_id = int(conn.execute("SELECT id FROM memory_docs WHERE doc_key = ?", (d["doc_key"],)).fetchone()["id"])
        if vec_loaded:
            conn.execute("DELETE FROM memory_vec WHERE doc_id = ?", (doc_id,))
            conn.execute("INSERT INTO memory_vec (doc_id, embedding) VALUES (?, ?)", (doc_id, _pack_f32(v)))

    conn.commit()
    total = int(conn.execute("SELECT COUNT(*) FROM memory_docs").fetchone()[0])
    hooks = int(conn.execute("SELECT COUNT(*) FROM memory_docs WHERE kind = 'winning_hook'").fetchone()[0])
    conn.close()
    return {"ok": True, "indexed": len(docs), "total_docs": total, "winning_hooks": hooks, "vec_loaded": vec_loaded, "backend": backend}


def search_memory(
    ops_dir: pathlib.Path,
    query: str,
    top_k: int = 4,
    allow_network: bool = True,
) -> list[dict[str, Any]]:
    """Retrieve the top-K semantically matched portfolio proofs and winning hooks via sqlite-vec."""
    conn, vec_loaded = init_memory_db(ops_dir)
    count = int(conn.execute("SELECT COUNT(*) FROM memory_docs").fetchone()[0])
    conn.close()
    if count == 0:
        index_portfolio_and_hooks(ops_dir, allow_network=allow_network)

    conn, vec_loaded = init_memory_db(ops_dir)
    # Match query embedding backend to the stored index backend for valid cosine/L2 geometry
    row_b = conn.execute("SELECT embedding_backend FROM memory_docs LIMIT 1").fetchone()
    stored_backend = str(row_b["embedding_backend"]) if row_b else ""
    use_net = allow_network and stored_backend.startswith("gemini-embedding")
    q_vecs, _ = embed_texts(ops_dir, [query], allow_network=use_net)
    q_vec = q_vecs[0]

    results: list[dict[str, Any]] = []
    if vec_loaded:
        rows = conn.execute(
            """
            SELECT m.id, m.doc_key, m.kind, m.title, m.url, m.content, m.outcome_score, v.distance
            FROM memory_vec v
            JOIN memory_docs m ON m.id = v.doc_id
            WHERE v.embedding MATCH ? AND k = ?
            ORDER BY v.distance ASC
            """,
            (_pack_f32(q_vec), max(top_k * 2, 8)),
        ).fetchall()
        for r in rows:
            dist = float(r["distance"])
            sim = max(0.0, 1.0 - (dist * dist) / 2.0)  # normalized L2 -> cosine similarity
            weighted = sim * float(r["outcome_score"] or 1.0)
            results.append(
                {
                    "doc_key": r["doc_key"],
                    "kind": r["kind"],
                    "title": r["title"],
                    "url": r["url"],
                    "content": r["content"][:420],
                    "similarity": round(sim, 3),
                    "score": round(weighted, 3),
                }
            )
    else:
        rows = conn.execute("SELECT doc_key, kind, title, url, content, outcome_score, embedding_json FROM memory_docs").fetchall()
        for r in rows:
            try:
                v = json.loads(r["embedding_json"]) if r["embedding_json"] else _local_hash_embed(f"{r['title']}\n{r['content']}")
            except Exception:
                v = _local_hash_embed(f"{r['title']}\n{r['content']}")
            sim = sum(a * b for a, b in zip(q_vec, v))
            weighted = sim * float(r["outcome_score"] or 1.0)
            results.append(
                {
                    "doc_key": r["doc_key"],
                    "kind": r["kind"],
                    "title": r["title"],
                    "url": r["url"],
                    "content": r["content"][:420],
                    "similarity": round(sim, 3),
                    "score": round(weighted, 3),
                }
            )
    conn.close()
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


def get_memory_status(ops_dir: pathlib.Path) -> dict[str, Any]:
    try:
        conn, vec_loaded = init_memory_db(ops_dir)
        total = int(conn.execute("SELECT COUNT(*) FROM memory_docs").fetchone()[0])
        hooks = int(conn.execute("SELECT COUNT(*) FROM memory_docs WHERE kind = 'winning_hook'").fetchone()[0])
        row_b = conn.execute("SELECT embedding_backend, updated_at FROM memory_docs ORDER BY updated_at DESC LIMIT 1").fetchone()
        vec_ver = ""
        if vec_loaded:
            try:
                vec_ver = str(conn.execute("SELECT vec_version()").fetchone()[0])
            except Exception:
                vec_ver = "loaded"
        conn.close()
        return {
            "sqlite_vec_loaded": vec_loaded,
            "sqlite_vec_version": vec_ver or "fallback",
            "total_docs": total,
            "winning_hooks": hooks,
            "embedding_backend": str(row_b["embedding_backend"]) if row_b else "unindexed",
            "updated_at": str(row_b["updated_at"]) if row_b else "",
        }
    except Exception:
        return {"sqlite_vec_loaded": False, "sqlite_vec_version": "error", "total_docs": 0, "winning_hooks": 0, "embedding_backend": "none", "updated_at": ""}

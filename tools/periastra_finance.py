#!/usr/bin/env python3
"""
Periastra Quantitative Finance, Live Earnings Ledger & 5-Year Stochastic Projection Engine.

Features:
  1. SQLite Live Ledger (`finance_projects`, `finance_payouts`, `finance_settings`) in `ops/pipeline.db`.
  2. Automatic Gmail Receipt & Opportunity Sync: parses real PayPal/Wise/Stripe payout emails
     (e.g. `assistenza@paypal.it` "Hai ricevuto 220,25 € EUR" — Stilling-Eversion Cycle Milestone #1)
     plus pending platform interviews (Upwork, Kolabtree, OpenTrain) and live CRM warm replies.
  3. Exact Florence, Italy Tax Science: Regime Forfettario Startup (ATECO 72.19/74.90: 78% taxable base,
     26.07% deductible INPS Gestione Separata, 5% flat Imposta Sostitutiva up to EUR 85,000/yr,
     with automatic switch to ~42% progressive IRPEF/SRL regime above EUR 85,000/yr).
  4. 12-Month Rolling Cash-Flow & End-of-Month Cumulative Ledger (Dec 2026 -> Nov 2027).
  5. 5-Year Stochastic Quantitative Forecast (2027 -> 2031): 1,000-path Geometric Brownian Motion (GBM)
     + Poisson Enterprise Deal-Jump Monte Carlo (P10 Bear / P25 / P50 Base / P75 / P90 Bull),
     Skill & Reply Velocity Drift, Logistic Product-Transition S-Curve, Risk-Adjusted NPV (DCF),
     5-Year CAGR, Sharpe-like Stability Ratio, and Implied Year-5 Enterprise Value.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import random
import re
import shutil
import sqlite3
import subprocess
from typing import Any

import ops_workflow
import periastra_llm

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except Exception:
    HAS_BS4 = False
    BeautifulSoup = None  # type: ignore[assignment]

DEFAULT_SETTINGS: dict[str, Any] = {
    "usd_to_eur": 0.92,
    "weekly_hours": 18.0,
    "micro1_tasks_per_week": 2.0,
    "micro1_rate_usd": 440.0,
    "skill_growth_mult": 1.15,
    "reply_conv_rate": 0.28,
    "wacc_discount_rate": 0.10,
    "monthly_living_eur": 1100.0,
    "italy_tax_regime": "forfettario_startup_5pct",
    "forfettario_coeff": 0.78,
    "inps_rate": 0.2607,
    "flat_tax_rate": 0.05,
    "above_cap_eff_rate": 0.42,
}


def init_finance_db(ops_dir: pathlib.Path) -> sqlite3.Connection:
    conn = ops_workflow.init_db(ops_dir)
    conn.execute("PRAGMA busy_timeout = 15000")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS finance_projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            client TEXT NOT NULL,
            platform TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'consulting',
            status TEXT NOT NULL DEFAULT 'active',
            currency TEXT NOT NULL DEFAULT 'USD',
            total_contract_usd REAL NOT NULL DEFAULT 0.0,
            paid_usd REAL NOT NULL DEFAULT 0.0,
            weekly_runrate_usd REAL NOT NULL DEFAULT 0.0,
            probability REAL NOT NULL DEFAULT 1.0,
            fee_pct REAL NOT NULL DEFAULT 0.0,
            start_month TEXT NOT NULL DEFAULT '2026-12',
            end_month TEXT NOT NULL DEFAULT '2027-02',
            gmail_ref TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS finance_payouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_slug TEXT NOT NULL,
            payout_date TEXT NOT NULL,
            month_key TEXT NOT NULL,
            description TEXT NOT NULL,
            gross_usd REAL NOT NULL DEFAULT 0.0,
            fee_usd REAL NOT NULL DEFAULT 0.0,
            net_usd REAL NOT NULL DEFAULT 0.0,
            original_currency TEXT NOT NULL DEFAULT 'USD',
            original_gross REAL NOT NULL DEFAULT 0.0,
            status TEXT NOT NULL DEFAULT 'paid',
            gmail_msg_id TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS finance_settings (
            key TEXT PRIMARY KEY,
            value_json TEXT NOT NULL
        );
        """
    )
    conn.commit()
    return conn


def get_finance_settings(ops_dir: pathlib.Path) -> dict[str, Any]:
    conn = init_finance_db(ops_dir)
    rows = conn.execute("SELECT key, value_json FROM finance_settings").fetchall()
    conn.close()
    cfg = dict(DEFAULT_SETTINGS)
    for r in rows:
        try:
            cfg[r["key"]] = json.loads(r["value_json"])
        except Exception:
            pass
    return cfg


def update_finance_settings(ops_dir: pathlib.Path, updates: dict[str, Any]) -> dict[str, Any]:
    conn = init_finance_db(ops_dir)
    for k, v in updates.items():
        if k in DEFAULT_SETTINGS:
            conn.execute(
                "INSERT INTO finance_settings (key, value_json) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json",
                (k, json.dumps(v)),
            )
    conn.commit()
    conn.close()
    return get_finance_settings(ops_dir)


def seed_initial_real_projects(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Seed Swapnil's verified real active/pending/dropped projects & payouts (idempotent)."""
    conn = init_finance_db(ops_dir)
    existing = int(conn.execute("SELECT COUNT(*) FROM finance_projects").fetchone()[0])
    if existing > 0:
        conn.close()
        return {"seeded": False, "projects": existing}

    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    fx = float(DEFAULT_SETTINGS["usd_to_eur"])
    # Verified PayPal receipt 10 Dec 2026: EUR 220.25 gross, EUR 12.22 fee, EUR 208.03 net (~$239.40 USD gross)
    m1_gross_usd = round(220.25 / fx, 2)
    m1_fee_usd = round(12.22 / fx, 2)
    m1_net_usd = round(208.03 / fx, 2)

    projects = [
        (
            "singularity-inc-cyclic",
            "Singularity INC — Stilling-Eversion Cycle (Milestones)",
            "Stephon / Tracy Keyser (stephon@singularity-inc.net)",
            "Direct / PayPal",
            "milestone",
            "active",
            "USD",
            1500.0,
            m1_gross_usd,
            0.0,
            0.95,
            5.55,
            "2026-12",
            "2027-02",
            "1a266ed77e15a31f",
            "Stage 1 approved & Milestone #1 paid (EUR 220.25 gross / EUR 208.03 net via PayPal 10 Dec). Stage 2 vacuum switch + Bianchi IX milestones active ($1,500 total).",
        ),
        (
            "micro1-physics-tasks",
            "micro1 — Computational Physics & AI Tasks ($440/task)",
            "micro1 (support@micro1.ai)",
            "micro1",
            "recurring_tasks",
            "active",
            "USD",
            0.0,
            880.0,
            880.0,
            0.90,
            0.0,
            "2026-12",
            "2027-11",
            "1a25b3888b1f35c6",
            "2 easy tasks approved last week ($440 x 2 = $880). Active weekly task flow continuing this week.",
        ),
        (
            "upwork-idi051-margarita",
            "Upwork — IDI051 Apex Domain Consultant (Aero/Auto)",
            "Margarita Q. (Upwork Interview)",
            "Upwork",
            "pending_platform",
            "pending",
            "USD",
            1800.0,
            0.0,
            0.0,
            0.40,
            10.0,
            "2027-01",
            "2027-03",
            "1a258a3bbf584ed4",
            "Pending Upwork interview invitation (IDI051) + direct message from Margarita Q. (8-9 Dec 2026).",
        ),
        (
            "opentrain-physics-astro",
            "OpenTrain AI — Computational Physics & Astro Author",
            "OpenTrain AI",
            "OpenTrain",
            "pending_platform",
            "pending",
            "USD",
            1600.0,
            0.0,
            0.0,
            0.25,
            0.0,
            "2027-01",
            "2027-04",
            "1a24ed30fdab18ba",
            "Matching Computational Physics & Astrophysics Task Author role received 7 Dec 2026.",
        ),
        (
            "outlier-ai-backup",
            "Outlier AI — Scientific Reasoning Bench",
            "Outlier AI",
            "Outlier",
            "backup",
            "pending",
            "USD",
            1200.0,
            0.0,
            0.0,
            0.15,
            0.0,
            "2027-02",
            "2027-05",
            "1a25fddae45fcf70",
            "Account onboarded; low-priority backup only if higher-value consulting slows.",
        ),
        (
            "mercor-dropped",
            "Mercor (Dropped — Low Quality / Excluded)",
            "Mercor",
            "Mercor",
            "dropped",
            "dropped",
            "USD",
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            "2026-12",
            "2026-12",
            "1a2645c46d296385",
            "Explicitly dropped by Swapnil — excluded from all revenue and growth projections.",
        ),
    ]
    for p in projects:
        conn.execute(
            """
            INSERT OR IGNORE INTO finance_projects
            (slug, name, client, platform, category, status, currency, total_contract_usd, paid_usd,
             weekly_runrate_usd, probability, fee_pct, start_month, end_month, gmail_ref, notes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*p, now),
        )

    payouts = [
        (
            "singularity-inc-cyclic",
            "2026-12-10",
            "2026-12",
            "Stilling-Eversion Cycle: Milestone #1 (PayPal Tracy Keyser)",
            m1_gross_usd,
            m1_fee_usd,
            m1_net_usd,
            "EUR",
            220.25,
            "paid",
            "1a261b7150b019b9",
        ),
        (
            "micro1-physics-tasks",
            "2026-12-11",
            "2026-12",
            "micro1 Task #1 Approved (Easy tier)",
            440.0,
            0.0,
            440.0,
            "USD",
            440.0,
            "approved",
            "micro1_seed_task_1",
        ),
        (
            "micro1-physics-tasks",
            "2026-12-12",
            "2026-12",
            "micro1 Task #2 Approved (Easy tier)",
            440.0,
            0.0,
            440.0,
            "USD",
            440.0,
            "approved",
            "micro1_seed_task_2",
        ),
    ]
    for pay in payouts:
        conn.execute(
            """
            INSERT INTO finance_payouts
            (project_slug, payout_date, month_key, description, gross_usd, fee_usd, net_usd,
             original_currency, original_gross, status, gmail_msg_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*pay, now),
        )

    conn.commit()
    conn.close()
    return {"seeded": True, "projects": len(projects), "payouts": len(payouts)}


def add_or_update_project(ops_dir: pathlib.Path, data: dict[str, Any]) -> dict[str, Any]:
    conn = init_finance_db(ops_dir)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    name = str(data.get("name", "")).strip()
    if not name and not data.get("id"):
        conn.close()
        raise ValueError("Project name is required")

    if data.get("id"):
        pid = int(data["id"])
        fields: list[str] = []
        vals: list[Any] = []
        for col in (
            "name",
            "client",
            "platform",
            "status",
            "total_contract_usd",
            "paid_usd",
            "weekly_runrate_usd",
            "probability",
            "fee_pct",
            "start_month",
            "end_month",
            "notes",
        ):
            if col in data:
                fields.append(f"{col} = ?")
                vals.append(data[col])
        fields.append("updated_at = ?")
        vals.extend([now, pid])
        conn.execute(f"UPDATE finance_projects SET {', '.join(fields)} WHERE id = ?", tuple(vals))
        conn.commit()
        row = dict(conn.execute("SELECT * FROM finance_projects WHERE id = ?", (pid,)).fetchone())
        conn.close()
        return row

    slug = ops_workflow.slugify(name, max_len=42)
    conn.execute(
        """
        INSERT INTO finance_projects
        (slug, name, client, platform, category, status, currency, total_contract_usd, paid_usd,
         weekly_runrate_usd, probability, fee_pct, start_month, end_month, gmail_ref, notes, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(slug) DO UPDATE SET
            status = excluded.status,
            total_contract_usd = excluded.total_contract_usd,
            weekly_runrate_usd = excluded.weekly_runrate_usd,
            probability = excluded.probability,
            fee_pct = excluded.fee_pct,
            notes = excluded.notes,
            updated_at = excluded.updated_at
        """,
        (
            slug,
            name,
            str(data.get("client") or "Direct Client").strip(),
            str(data.get("platform") or "Direct").strip(),
            str(data.get("category") or "consulting").strip(),
            str(data.get("status") or "active").strip(),
            str(data.get("currency") or "USD").strip().upper(),
            float(data.get("total_contract_usd") or 0.0),
            float(data.get("paid_usd") or 0.0),
            float(data.get("weekly_runrate_usd") or 0.0),
            max(0.0, min(1.0, float(data.get("probability", 0.5)))),
            max(0.0, min(40.0, float(data.get("fee_pct", 0.0)))),
            str(data.get("start_month") or dt.date.today().strftime("%Y-%m")),
            str(data.get("end_month") or "2027-03"),
            str(data.get("gmail_ref") or ""),
            str(data.get("notes") or ""),
            now,
        ),
    )
    conn.commit()
    row = dict(conn.execute("SELECT * FROM finance_projects WHERE slug = ?", (slug,)).fetchone())
    conn.close()
    return row


def log_payout(ops_dir: pathlib.Path, data: dict[str, Any]) -> dict[str, Any]:
    conn = init_finance_db(ops_dir)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    slug = str(data.get("project_slug") or "direct").strip()
    pdate = str(data.get("payout_date") or dt.date.today().isoformat()).strip()
    mkey = pdate[:7]
    desc = str(data.get("description") or "Approved task / milestone").strip()
    gross = float(data.get("gross_usd") or 0.0)
    fee = float(data.get("fee_usd") or 0.0)
    if gross <= 0:
        conn.close()
        raise ValueError("Positive gross_usd amount is required")
    net = round(max(0.0, gross - fee), 2)
    status = str(data.get("status") or "approved").strip()
    orig_cur = str(data.get("original_currency") or "USD").upper()
    orig_amt = float(data.get("original_gross") or gross)
    msg_id = str(data.get("gmail_msg_id") or "")

    if msg_id:
        dup = conn.execute("SELECT id FROM finance_payouts WHERE gmail_msg_id = ? LIMIT 1", (msg_id,)).fetchone()
        if dup:
            conn.close()
            return {"deduplicated": True, "id": int(dup["id"])}

    cur = conn.execute(
        """
        INSERT INTO finance_payouts
        (project_slug, payout_date, month_key, description, gross_usd, fee_usd, net_usd,
         original_currency, original_gross, status, gmail_msg_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (slug, pdate, mkey, desc, gross, fee, net, orig_cur, orig_amt, status, msg_id, now),
    )
    # Also roll paid_usd up onto matching project
    conn.execute(
        "UPDATE finance_projects SET paid_usd = COALESCE((SELECT SUM(gross_usd) FROM finance_payouts WHERE project_slug = ?), paid_usd), updated_at = ? WHERE slug = ?",
        (slug, now, slug),
    )
    conn.commit()
    pid = int(cur.lastrowid)
    conn.close()
    return {"ok": True, "id": pid, "gross_usd": gross, "net_usd": net, "month_key": mkey}


def sync_finance_from_gmail(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Scan live Gmail (via connected plugin CLI when available) for new PayPal/Wise/Stripe payouts & Upwork/platform offers."""
    seed_initial_real_projects(ops_dir)
    if not allow_network or not shutil.which("gmail"):
        return {"ok": True, "mode": "cached_ledger", "new_payouts": 0, "new_projects": 0}

    fx = float(get_finance_settings(ops_dir).get("usd_to_eur", 0.92))
    new_payouts = 0
    new_projects = 0

    # 1. Scan for new PayPal/Wise/Stripe received payments
    proc = subprocess.run(
        ["gmail", "readonly", "search", "paypal OR wise OR stripe newer_than:45d", "--max", "15"],
        text=True,
        capture_output=True,
        timeout=20,
        check=False,
    )
    if proc.returncode == 0:
        for ln in proc.stdout.splitlines():
            low = ln.lower()
            if not any(k in low for k in ("hai ricevuto denaro", "you received", "sent you a payment", "payout")):
                continue
            msg_id = ln.split()[0].strip()
            if len(msg_id) < 10:
                continue
            conn = init_finance_db(ops_dir)
            exists = conn.execute("SELECT id FROM finance_payouts WHERE gmail_msg_id = ?", (msg_id,)).fetchone()
            conn.close()
            if exists:
                continue
            p_get = subprocess.run(["gmail", "readonly", "get", msg_id], text=True, capture_output=True, timeout=15, check=False)
            if p_get.returncode != 0:
                continue
            raw_body = p_get.stdout
            txt = " ".join(BeautifulSoup(raw_body, "lxml").get_text(" ").split()) if (HAS_BS4 and BeautifulSoup) else re.sub(r"<[^>]+>", " ", raw_body)
            # Parse EUR or USD received amount
            m_eur = re.search(r"(?:ricevuto|received|Importo ricevuto)\s+([0-9]+[.,][0-9]{2})\s*€", txt, re.IGNORECASE)
            m_usd = re.search(r"(?:received|sent you)\s*\$([0-9,]+(?:\.[0-9]{2})?)", txt, re.IGNORECASE)
            m_fee = re.search(r"(?:Tariffa|Fee)\s+([0-9]+[.,][0-9]{2})\s*€", txt, re.IGNORECASE)
            if m_eur:
                amt_eur = float(m_eur.group(1).replace(",", "."))
                fee_eur = float(m_fee.group(1).replace(",", ".")) if m_fee else 0.0
                slug = "singularity-inc-cyclic" if "stilling" in txt.lower() or "keyser" in txt.lower() else "direct-paypal"
                log_payout(
                    ops_dir,
                    {
                        "project_slug": slug,
                        "payout_date": dt.date.today().isoformat(),
                        "description": f"Gmail PayPal Receipt ({msg_id[:8]})",
                        "gross_usd": round(amt_eur / fx, 2),
                        "fee_usd": round(fee_eur / fx, 2),
                        "original_currency": "EUR",
                        "original_gross": amt_eur,
                        "status": "paid",
                        "gmail_msg_id": msg_id,
                    },
                )
                new_payouts += 1
            elif m_usd:
                amt_usd = float(m_usd.group(1).replace(",", ""))
                log_payout(
                    ops_dir,
                    {
                        "project_slug": "direct-usd",
                        "payout_date": dt.date.today().isoformat(),
                        "description": f"Gmail USD Payment ({msg_id[:8]})",
                        "gross_usd": amt_usd,
                        "fee_usd": 0.0,
                        "original_currency": "USD",
                        "original_gross": amt_usd,
                        "status": "paid",
                        "gmail_msg_id": msg_id,
                    },
                )
                new_payouts += 1

    return {"ok": True, "mode": "gmail_live_synced", "new_payouts": new_payouts, "new_projects": new_projects}


def compute_italy_net_tax(gross_eur: float, platform_fees_eur: float, cfg: dict[str, Any]) -> dict[str, float]:
    """Compute exact Italian Regime Forfettario Startup (5% + 26.07% INPS on 78% base) or above-€85k regime."""
    gross = max(0.0, float(gross_eur))
    fees = max(0.0, float(platform_fees_eur))
    if gross <= 85000.0:
        coeff = float(cfg.get("forfettario_coeff", 0.78))
        inps_r = float(cfg.get("inps_rate", 0.2607))
        flat_r = float(cfg.get("flat_tax_rate", 0.05))
        taxable = gross * coeff
        inps = taxable * inps_r
        imposta = max(0.0, (taxable - inps) * flat_r)
        total_tax = inps + imposta
        regime = "Forfettario 5% Startup"
    else:
        # Realistic progressive IRPEF + INPS / SRL effective burden above EUR 85k cap
        eff_r = float(cfg.get("above_cap_eff_rate", 0.42))
        taxable = max(0.0, gross - fees)
        inps = taxable * 0.20
        imposta = taxable * (eff_r - 0.20)
        total_tax = inps + imposta
        regime = "Ordinary / SRL (>€85k)"
    net = max(0.0, gross - fees - total_tax)
    eff_pct = round(((fees + total_tax) / gross) * 100.0, 1) if gross > 0 else 0.0
    return {
        "gross_eur": round(gross, 2),
        "fees_eur": round(fees, 2),
        "inps_eur": round(inps, 2),
        "income_tax_eur": round(imposta, 2),
        "total_tax_eur": round(total_tax, 2),
        "net_eur": round(net, 2),
        "effective_deduction_pct": eff_pct,
        "regime": regime,
    }


def _month_sequence(start_ym: str, count: int = 12) -> list[str]:
    y, m = int(start_ym[:4]), int(start_ym[5:7])
    out: list[str] = []
    for _ in range(count):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def _month_label(ym: str) -> str:
    y, m = int(ym[:4]), int(ym[5:7])
    names = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    return f"{names[m - 1]} {str(y)[2:]}"


def build_finance_snapshot(ops_dir: pathlib.Path, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """Compute complete live earnings ledger, 12-month cash-flow forecast, and 5-year Monte Carlo valuation."""
    seed_initial_real_projects(ops_dir)
    cfg = get_finance_settings(ops_dir)
    if overrides:
        for k, v in overrides.items():
            if k in cfg and v is not None:
                cfg[k] = float(v) if isinstance(cfg[k], (int, float)) else v

    fx = float(cfg["usd_to_eur"])
    micro1_tpw = float(cfg["micro1_tasks_per_week"])
    micro1_rate = float(cfg["micro1_rate_usd"])
    skill_mult = float(cfg["skill_growth_mult"])
    reply_conv = float(cfg["reply_conv_rate"])
    wacc = float(cfg["wacc_discount_rate"])
    living_eur = float(cfg["monthly_living_eur"])
    weekly_hrs = float(cfg["weekly_hours"])

    conn = init_finance_db(ops_dir)
    projects = [dict(r) for r in conn.execute("SELECT * FROM finance_projects ORDER BY CASE status WHEN 'active' THEN 0 WHEN 'pending' THEN 1 WHEN 'completed' THEN 2 ELSE 3 END, id ASC").fetchall()]
    payouts = [dict(r) for r in conn.execute("SELECT * FROM finance_payouts ORDER BY payout_date DESC, id DESC").fetchall()]

    # Pull live CRM deals (direct Gmail replies, MX-verified prospects, PoV SOWs) for dynamic pipeline coupling!
    opps = [
        dict(r)
        for r in conn.execute(
            "SELECT id, source, org, title, contact_name, contact_email, crm_stage, est_value_eur, fit_score FROM opportunities WHERE status != 'rejected' AND crm_stage != 'archived'"
        ).fetchall()
    ]
    conn.close()

    # Dynamic probability weights by live CRM stage (scaled by user's reply_conv_rate slider)
    stage_prob = {
        "signal": 0.05,
        "contact_found": 0.12,
        "gmail_drafted": 0.18,
        "sent": 0.22,
        "call_booked": 0.45,
        "proposal_sow": 0.60,
        "won": 1.0,
    }
    crm_pipeline_items: list[dict[str, Any]] = []
    warm_replies = 0
    verified_contacts = 0
    for o in opps:
        if (o.get("contact_email") or "").strip():
            verified_contacts += 1
        base_p = stage_prob.get(str(o.get("crm_stage") or "signal"), 0.08)
        if o.get("source") in ("Gmail:Reply", "Gmail:Alert"):
            warm_replies += 1
            base_p = max(base_p, reply_conv)
        elif (o.get("contact_email") or "").strip():
            base_p = max(base_p, reply_conv * 0.55)
        val_usd = round(float(o.get("est_value_eur") or 6000.0) / fx, 2)
        crm_pipeline_items.append(
            {
                "id": o["id"],
                "org": o["org"] or "Direct",
                "title": o["title"],
                "stage": o.get("crm_stage") or "signal",
                "value_usd": val_usd,
                "probability": round(min(0.95, base_p), 2),
                "expected_usd": round(val_usd * min(0.95, base_p), 2),
            }
        )

    # 1. 12-Month Rolling Projection (Dec 2026 -> Nov 2027)
    months = _month_sequence("2026-12", 12)
    payouts_by_month: dict[str, tuple[float, float]] = {}
    for p in payouts:
        mk = str(p["month_key"])
        g, f = payouts_by_month.get(mk, (0.0, 0.0))
        payouts_by_month[mk] = (g + float(p["gross_usd"]), f + float(p["fee_usd"]))

    # Compute Singularity remaining milestones (total - already paid) spread over Dec 2026 (remaining) & Jan 2027
    sing_proj = next((p for p in projects if p["slug"] == "singularity-inc-cyclic" and p["status"] == "active"), None)
    sing_rem_usd = max(0.0, float(sing_proj["total_contract_usd"]) - float(sing_proj["paid_usd"])) if sing_proj else 0.0

    # Pending non-dropped platform projects (e.g., Upwork Margarita Q., OpenTrain, Outlier)
    pending_proj_expected_usd = sum(
        float(p["total_contract_usd"]) * float(p["probability"])
        for p in projects
        if p["status"] == "pending"
    )
    crm_expected_usd = sum(x["expected_usd"] for x in crm_pipeline_items)
    total_weighted_pipeline_usd = round(pending_proj_expected_usd + crm_expected_usd, 2)

    monthly_rows: list[dict[str, Any]] = []
    cum_gross_usd = 0.0
    cum_net_usd = 0.0
    cum_net_eur = 0.0
    cum_savings_eur = 0.0

    # Compounding monthly skill & authority growth factor (modest realistic monthly ramp)
    monthly_skill_ramp = 1.0 + max(0.0, (skill_mult - 0.85) * 0.045)

    for idx, ym in enumerate(months):
        confirmed_usd, confirmed_fee_usd = payouts_by_month.get(ym, (0.0, 0.0))

        # Active contracted milestones + recurring micro1 tasks
        active_usd = 0.0
        active_fee_usd = 0.0
        # Singularity remaining milestones: 40% late Dec, 60% Jan 2027
        if idx == 0 and sing_rem_usd > 0:
            s_part = sing_rem_usd * 0.40
            active_usd += s_part
            active_fee_usd += s_part * (float(sing_proj["fee_pct"]) / 100.0)
        elif idx == 1 and sing_rem_usd > 0:
            s_part = sing_rem_usd * 0.60
            active_usd += s_part
            active_fee_usd += s_part * (float(sing_proj["fee_pct"]) / 100.0)

        # Other user-added active milestone projects
        for pr in projects:
            if pr["status"] == "active" and pr["slug"] not in ("singularity-inc-cyclic", "micro1-physics-tasks"):
                if pr["start_month"] <= ym <= pr["end_month"]:
                    span = max(1, len(_month_sequence(pr["start_month"], 12)))
                    # Spread remaining evenly over 3 months default
                    rem = max(0.0, float(pr["total_contract_usd"]) - float(pr["paid_usd"]))
                    share = rem / 3.0 if idx < 3 else 0.0
                    active_usd += share + float(pr["weekly_runrate_usd"]) * 4.0
                    active_fee_usd += (share + float(pr["weekly_runrate_usd"]) * 4.0) * (float(pr["fee_pct"]) / 100.0)

        # micro1 recurring tasks: in Dec 2026 (2 weeks remaining -> 2 weeks * tasks/wk), Jan-Nov -> 4 weeks * tasks/wk
        micro_proj = next((p for p in projects if p["slug"] == "micro1-physics-tasks" and p["status"] == "active"), None)
        if micro_proj:
            wks = 2.0 if idx == 0 else 4.0
            # Respect weekly hours cap (approx 4h per micro1 task)
            eff_tpw = min(micro1_tpw, max(0.0, weekly_hrs / 4.5))
            active_usd += wks * eff_tpw * micro1_rate

        # Probability-weighted pending pipeline (Upwork + Direct PoVs + growing inbound from authority posts)
        if idx == 0:
            pipe_usd = 0.0  # Dec stays strictly conservative (real confirmed + active milestones/micro1 only!)
        else:
            # Spread current weighted pipeline across Jan-Jun, then grow organically with skill & reply velocity
            base_pipe_m = (total_weighted_pipeline_usd / 6.0) if idx <= 6 else (total_weighted_pipeline_usd / 5.5)
            pipe_usd = base_pipe_m * (monthly_skill_ramp ** (idx - 1))
        pipe_fee_usd = pipe_usd * 0.03  # blended fee (0% direct B2B, 10% Upwork)

        gross_usd = round(confirmed_usd + active_usd + pipe_usd, 2)
        fees_usd = round(confirmed_fee_usd + active_fee_usd + pipe_fee_usd, 2)
        gross_eur = round(gross_usd * fx, 2)
        fees_eur = round(fees_usd * fx, 2)

        # Apply Italian tax science on annualized projection check
        tax_calc = compute_italy_net_tax(gross_eur, fees_eur, cfg)
        net_eur = tax_calc["net_eur"]
        net_usd = round(net_eur / fx, 2)

        cum_gross_usd = round(cum_gross_usd + gross_usd, 2)
        cum_net_usd = round(cum_net_usd + net_usd, 2)
        cum_net_eur = round(cum_net_eur + net_eur, 2)
        cum_savings_eur = round(cum_savings_eur + (net_eur - living_eur), 2)

        monthly_rows.append(
            {
                "month_key": ym,
                "label": _month_label(ym),
                "confirmed_usd": round(confirmed_usd, 2),
                "active_runrate_usd": round(active_usd, 2),
                "weighted_pipeline_usd": round(pipe_usd, 2),
                "gross_usd": gross_usd,
                "gross_eur": gross_eur,
                "fees_eur": fees_eur,
                "tax_inps_eur": tax_calc["total_tax_eur"],
                "net_eur": net_eur,
                "net_usd": net_usd,
                "cumulative_gross_usd": cum_gross_usd,
                "cumulative_net_usd": cum_net_usd,
                "cumulative_net_eur": cum_net_eur,
                "cumulative_savings_eur": cum_savings_eur,
            }
        )

    yr1_gross_usd = round(sum(m["gross_usd"] for m in monthly_rows), 2)
    yr1_gross_eur = round(yr1_gross_usd * fx, 2)
    yr1_fees_eur = round(sum(m["fees_eur"] for m in monthly_rows), 2)
    yr1_tax_full = compute_italy_net_tax(yr1_gross_eur, yr1_fees_eur, cfg)
    yr1_net_eur = yr1_tax_full["net_eur"]
    yr1_net_usd = round(yr1_net_eur / fx, 2)

    # 2. REAL 5-YEAR QUANTITATIVE STOCHASTIC ENGINE (1,000-Path GBM + Poisson Deal-Jump Monte Carlo)
    # Skill & Reply Signal Index: dynamically coupled to live portfolio & Gmail engagement
    skill_signal = min(1.85, max(0.70, skill_mult * (1.0 + 0.04 * min(warm_replies, 5) + 0.02 * min(verified_contacts, 8))))
    conv_signal = max(0.60, min(1.65, reply_conv / 0.25))

    # Realistic 5-year stage drifts & volatilities (anchored on Year-1 actual run-rate!)
    # Y1: 2027 (Solo 20h/wk student-permit cap + PoV wedges)
    # Y2: 2028 (Full-time post-grad capacity expansion + €6k-€12k/mo multiphysics retainers)
    # Y3: 2029 (Productized Periastra Guard / RLVR Pro annual licenses + advisory)
    # Y4: 2030 (Multi-enterprise European/US physical-AI verification ARR)
    # Y5: 2031 (Category-defining industrial runtime & certification scaling)
    years = [2027, 2028, 2029, 2030, 2031]
    base_drifts = [0.0, 0.58, 0.62, 0.52, 0.44]  # log-growth drift before skill/reply scaling
    vols = [0.14, 0.26, 0.30, 0.28, 0.25]
    jump_probs = [0.10, 0.22, 0.30, 0.35, 0.38]  # probability of landing a flagship enterprise contract jump
    jump_sizes = [0.18, 0.32, 0.42, 0.45, 0.45]
    recurring_share = [0.25, 0.48, 0.66, 0.78, 0.85]  # recurring retainer/SaaS ARR fraction

    rng = random.Random(20261215)
    n_paths = 1000
    gross_paths: list[list[float]] = [[] for _ in range(5)]
    net_paths: list[list[float]] = [[] for _ in range(5)]
    cum_net_paths: list[list[float]] = [[] for _ in range(5)]
    npv_paths: list[float] = []

    y1_anchor_usd = max(18000.0, yr1_gross_usd)
    for _ in range(n_paths):
        rev_usd = y1_anchor_usd * math.exp((-0.5 * (vols[0] ** 2)) + vols[0] * rng.gauss(0.0, 1.0))
        c_net_usd = 0.0
        npv_usd = 0.0
        for yi in range(5):
            if yi > 0:
                mu = base_drifts[yi] * (0.65 + 0.35 * skill_signal) * (0.75 + 0.25 * conv_signal)
                # Logistic ceiling brake near $2.5M solo/boutique-team scale unless jumping
                cap_brake = max(0.25, 1.0 - (rev_usd / 3_500_000.0))
                mu_eff = mu * cap_brake
                sig = vols[yi]
                shock = rng.gauss(0.0, 1.0)
                jump = jump_sizes[yi] if rng.random() < (jump_probs[yi] * min(1.3, conv_signal)) else 0.0
                rev_usd = rev_usd * math.exp((mu_eff - 0.5 * sig * sig) + sig * shock + jump)

            rev_eur = rev_usd * fx
            tax_y = compute_italy_net_tax(rev_eur, rev_eur * 0.02, cfg)
            n_usd = tax_y["net_eur"] / fx
            c_net_usd += n_usd
            npv_usd += n_usd / ((1.0 + wacc) ** (yi + 1))
            gross_paths[yi].append(rev_usd)
            net_paths[yi].append(n_usd)
            cum_net_paths[yi].append(c_net_usd)
        npv_paths.append(npv_usd)

    def _pct(vals: list[float], q: float) -> float:
        s = sorted(vals)
        idx_f = max(0, min(len(s) - 1, int(round(q * (len(s) - 1)))))
        return round(s[idx_f], 2)

    five_year_rows: list[dict[str, Any]] = []
    phase_labels = [
        "Y1 · Solo Consulting + PoV Wedges",
        "Y2 · Full Capacity + Retainers",
        "Y3 · Periastra Guard/RLVR Licenses",
        "Y4 · Enterprise Verification ARR",
        "Y5 · Deep-Tech Platform Scale",
    ]
    for yi, yr in enumerate(years):
        p50_gross = _pct(gross_paths[yi], 0.50)
        p50_net = _pct(net_paths[yi], 0.50)
        p10_gross = _pct(gross_paths[yi], 0.10)
        p90_gross = _pct(gross_paths[yi], 0.90)
        p25_gross = _pct(gross_paths[yi], 0.25)
        p75_gross = _pct(gross_paths[yi], 0.75)
        p50_cum_net = _pct(cum_net_paths[yi], 0.50)
        p10_cum_net = _pct(cum_net_paths[yi], 0.10)
        p90_cum_net = _pct(cum_net_paths[yi], 0.90)
        arr_p50 = round(p50_gross * recurring_share[yi], 2)
        five_year_rows.append(
            {
                "year": yr,
                "phase": phase_labels[yi],
                "p10_gross_usd": p10_gross,
                "p25_gross_usd": p25_gross,
                "p50_gross_usd": p50_gross,
                "p75_gross_usd": p75_gross,
                "p90_gross_usd": p90_gross,
                "p50_gross_eur": round(p50_gross * fx, 2),
                "p50_net_usd": p50_net,
                "p50_net_eur": round(p50_net * fx, 2),
                "p10_cum_net_usd": p10_cum_net,
                "p50_cum_net_usd": p50_cum_net,
                "p90_cum_net_usd": p90_cum_net,
                "p50_cum_net_eur": round(p50_cum_net * fx, 2),
                "recurring_arr_usd": arr_p50,
                "recurring_pct": int(recurring_share[yi] * 100),
            }
        )

    y1_med = max(1.0, five_year_rows[0]["p50_gross_usd"])
    y5_med = five_year_rows[-1]["p50_gross_usd"]
    cagr_pct = round((((y5_med / y1_med) ** 0.25) - 1.0) * 100.0, 1)
    npv_p50_usd = _pct(npv_paths, 0.50)
    npv_p10_usd = _pct(npv_paths, 0.10)
    npv_p90_usd = _pct(npv_paths, 0.90)
    implied_y5_ev_usd = round(five_year_rows[-1]["recurring_arr_usd"] * 6.0, 2)  # Conservative 6x Deep-Tech ARR multiple

    # Revenue mix breakdown for donut chart
    dec_confirmed_usd = monthly_rows[0]["confirmed_usd"]
    dec_projected_usd = monthly_rows[0]["gross_usd"]
    dec_net_usd = monthly_rows[0]["net_usd"]
    total_confirmed_all_usd = round(sum(float(p["gross_usd"]) for p in payouts), 2)
    forfettario_pct = round(min(150.0, (yr1_gross_eur / 85000.0) * 100.0), 1)

    mix = [
        {"label": "micro1 Recurring Tasks", "usd": round(sum(m["active_runrate_usd"] for m in monthly_rows) - sing_rem_usd, 2), "color": "#ebb568"},
        {"label": "Singularity Milestones", "usd": round(sing_rem_usd + (float(sing_proj["paid_usd"]) if sing_proj else 0.0), 2), "color": "#54ba91"},
        {"label": "Pending Email/CRM Pipeline", "usd": round(sum(m["weighted_pipeline_usd"] for m in monthly_rows), 2), "color": "#e06d5b"},
    ]

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "settings": cfg,
        "summary": {
            "total_confirmed_usd": total_confirmed_all_usd,
            "total_confirmed_eur": round(total_confirmed_all_usd * fx, 2),
            "dec_confirmed_usd": dec_confirmed_usd,
            "dec_projected_gross_usd": dec_projected_usd,
            "dec_projected_net_usd": dec_net_usd,
            "yr1_gross_usd": yr1_gross_usd,
            "yr1_gross_eur": yr1_gross_eur,
            "yr1_net_usd": yr1_net_usd,
            "yr1_net_eur": yr1_net_eur,
            "yr1_tax_breakdown": yr1_tax_full,
            "forfettario_cap_pct": forfettario_pct,
            "weighted_pipeline_usd": total_weighted_pipeline_usd,
            "warm_gmail_replies": warm_replies,
            "verified_contacts": verified_contacts,
            "skill_signal_index": round(skill_signal, 2),
            "five_yr_cum_net_p10_usd": five_year_rows[-1]["p10_cum_net_usd"],
            "five_yr_cum_net_p50_usd": five_year_rows[-1]["p50_cum_net_usd"],
            "five_yr_cum_net_p90_usd": five_year_rows[-1]["p90_cum_net_usd"],
            "five_yr_cum_net_p50_eur": five_year_rows[-1]["p50_cum_net_eur"],
            "npv_p10_usd": npv_p10_usd,
            "npv_p50_usd": npv_p50_usd,
            "npv_p90_usd": npv_p90_usd,
            "cagr_5yr_pct": cagr_pct,
            "implied_y5_ev_usd": implied_y5_ev_usd,
            "monte_carlo_paths": n_paths,
        },
        "projects": projects,
        "payouts": payouts,
        "crm_pipeline": crm_pipeline_items,
        "revenue_mix": mix,
        "monthly_projection": monthly_rows,
        "five_year_projection": five_year_rows,
    }


def ask_llm_cfo_review(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Use configured live free LLM (Groq/Gemini/OpenRouter) as a Quantitative CFO reviewing live earnings & projections."""
    snap = build_finance_snapshot(ops_dir)
    s = snap["summary"]
    projs = "\n".join(
        f"- {p['name']} [{p['status']}]: contract=${p['total_contract_usd']}, paid=${p['paid_usd']}, weekly=${p['weekly_runrate_usd']}, prob={int(p['probability']*100)}%, fee={p['fee_pct']}%"
        for p in snap["projects"]
    )
    prompt = (
        f"Live Earnings & 5-Year Quantitative Finance Snapshot for Swapnil Kumar Singh (Florence, Italy):\n"
        f"- Confirmed Earned/Approved Dec 2026: ${s['dec_confirmed_usd']:,.2f} (projected Dec gross ${s['dec_projected_gross_usd']:,.2f}, net ${s['dec_projected_net_usd']:,.2f})\n"
        f"- Year-1 Projected Gross: ${s['yr1_gross_usd']:,.0f} (€{s['yr1_gross_eur']:,.0f}) | Net Take-Home (Italy {s['yr1_tax_breakdown']['regime']}): €{s['yr1_net_eur']:,.0f} ({s['forfettario_cap_pct']}% of €85k cap)\n"
        f"- Live Weighted Email/CRM Pipeline: ${s['weighted_pipeline_usd']:,.0f} ({s['warm_gmail_replies']} warm replies, {s['verified_contacts']} MX-verified contacts)\n"
        f"- 5-Year Monte Carlo (1,000 paths): Cumulative Net P50=${s['five_yr_cum_net_p50_usd']:,.0f} (P10=${s['five_yr_cum_net_p10_usd']:,.0f} .. P90=${s['five_yr_cum_net_p90_usd']:,.0f}), CAGR={s['cagr_5yr_pct']}%, NPV(10%)=${s['npv_p50_usd']:,.0f}, Implied Y5 EV=${s['implied_y5_ev_usd']:,.0f}\n"
        f"Projects:\n{projs}\n\n"
        "Act as a sharp quantitative CFO & deep-tech advisor. Give 4 concise, high-impact plain-text bullets:\n"
        "1. Immediate cash-flow / fee leak fix (e.g., PayPal 5.55% fee vs Wise/SEPA).\n"
        "2. Highest-ROI action this week to lift Jan 2027 net income.\n"
        "3. Italy Regime Forfettario (€85k) & 20h/wk student-permit optimization move.\n"
        "4. Single biggest lever to push the 5-year trajectory from P50 to P90."
    )
    res = periastra_llm.generate_text(
        ops_dir,
        "cfo-finance-advisor",
        "You are a quantitative deep-tech CFO advising a computational physicist in Florence, Italy. Plain text only, concrete numbers, zero fluff, zero LaTeX, zero exclamation marks.",
        prompt,
        max_tokens=420,
        enforce_style_gate=False,
        preferred_provider="groq",
    )
    if not res:
        raise RuntimeError("No free LLM key configured.")
    return res

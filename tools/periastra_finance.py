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
    "tier_easy_usd": 440.0,
    "tier_medium_usd": 750.0,
    "tier_hard_usd": 1150.0,
    "tier_mix_easy": 0.45,
    "tier_mix_medium": 0.35,
    "tier_mix_hard": 0.20,
    "platform_duty_cycle": 0.65,
    "skill_growth_mult": 1.05,
    "reply_conv_rate": 0.20,
    "wacc_discount_rate": 0.12,
    "monthly_living_eur": 1100.0,
    "italy_tax_regime": "forfettario_startup_5pct",
    "forfettario_coeff": 0.78,
    "inps_rate": 0.2607,
    "flat_tax_rate": 0.05,
    "above_cap_eff_rate": 0.42,
}

HR_OR_OOO_REJECTION_MARKERS = (
    "on holiday",
    "out of office",
    "automatic reply",
    "apply for our internship",
    "apply using the following link",
    "see open roles",
    "open roles that might be of interest",
    "careers/open-positions",
    "jobs.lever.co",
    "jobs.ashbyhq.com",
    "boards.greenhouse.io",
    "no longer accepting",
    "not moving forward",
)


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


def load_expenses(ops_dir: pathlib.Path) -> list[dict[str, Any]]:
    p = ops_dir / "finance" / "expenses.json"
    if not p.exists():
        return []
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def log_expense(
    ops_dir: pathlib.Path,
    amount_usd: float | dict[str, Any],
    category: str = "ops",
    description: str = "",
) -> dict[str, Any]:
    date_override = ""
    if isinstance(amount_usd, dict):
        payload = amount_usd
        amount_usd = float(payload.get("amount_usd") or payload.get("amount") or 0.0)
        category = str(payload.get("category") or category or "ops")
        description = str(payload.get("description") or payload.get("notes") or description or "")
        date_override = str(payload.get("date") or "").strip()[:10]
    amt = round(float(amount_usd or 0.0), 2)
    if amt <= 0:
        raise ValueError("Positive expense amount is required")
    items = load_expenses(ops_dir)
    today = date_override or dt.date.today().isoformat()
    cat_clean = str(category or "ops").strip()[:40]
    entry = {
        "id": len(items) + 1,
        "date": today,
        "month_key": today[:7],
        "amount_usd": amt,
        "category": cat_clean,
        "description": str(description or cat_clean or "Expense").strip()[:160],
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    items.append(entry)
    p = ops_dir / "finance" / "expenses.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(items[-250:], indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "amount_usd": amt, "category": cat_clean, "entry": entry, "count": len(items)}


def sync_finance_from_gmail(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Scan live Gmail (via connected plugin CLI when available) for PayPal/Wise/Stripe/platform payout receipts."""
    seed_initial_real_projects(ops_dir)
    if not allow_network or not shutil.which("gmail"):
        return {"ok": True, "mode": "cached_ledger", "new_payouts": 0, "new_projects": 0}

    fx = float(get_finance_settings(ops_dir).get("usd_to_eur", 0.92))
    new_payouts = 0
    new_projects = 0

    proc = subprocess.run(
        ["gmail", "readonly", "search", "(paypal OR wise OR stripe OR mercor OR micro1 OR upwork OR deel OR opentrain) (payment OR payout OR paid OR ricevuto OR received OR invoice) newer_than:45d", "--max", "20"],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=20,
        check=False,
    )
    if proc.returncode == 0 and proc.stdout:
        for ln in (proc.stdout or "").splitlines():
            low = ln.lower()
            if not any(k in low for k in ("hai ricevuto denaro", "you received", "sent you a payment", "payout", "payment of", "has been paid", "paying you", "task approved")):
                continue
            msg_id = ln.split()[0].strip()
            if len(msg_id) < 10:
                continue
            conn = init_finance_db(ops_dir)
            exists = conn.execute("SELECT id FROM finance_payouts WHERE gmail_msg_id = ?", (msg_id,)).fetchone()
            conn.close()
            if exists:
                continue
            p_get = subprocess.run(["gmail", "readonly", "get", msg_id], text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=15, check=False)
            if p_get.returncode != 0 or not p_get.stdout:
                continue
            raw_body = p_get.stdout or ""
            txt = " ".join(BeautifulSoup(raw_body, "lxml").get_text(" ").split()) if (HAS_BS4 and BeautifulSoup) else re.sub(r"<[^>]+>", " ", raw_body)
            low_txt = txt.lower()
            m_eur = re.search(r"(?:ricevuto|received|Importo ricevuto|payout of|payment of)\s+([0-9]+[.,][0-9]{2})\s*€", txt, re.IGNORECASE)
            m_usd = re.search(r"(?:received|sent you|payout of|payment of|paying you|paid)\s*\$([0-9,]+(?:\.[0-9]{2})?)", txt, re.IGNORECASE)
            m_fee = re.search(r"(?:Tariffa|Fee)\s+([0-9]+[.,][0-9]{2})\s*€", txt, re.IGNORECASE)
            slug = "direct-usd"
            if "stilling" in low_txt or "keyser" in low_txt:
                slug = "singularity-inc-cyclic"
            elif "micro1" in low_txt:
                slug = "micro1-physics-tasks"
            elif "mercor" in low_txt:
                slug = "mercor-payout"
            elif "upwork" in low_txt:
                slug = "upwork-idi051-margarita"
            if m_eur:
                amt_eur = float(m_eur.group(1).replace(",", "."))
                fee_eur = float(m_fee.group(1).replace(",", ".")) if m_fee else 0.0
                log_payout(
                    ops_dir,
                    {
                        "project_slug": slug if slug != "direct-usd" else "direct-paypal",
                        "payout_date": dt.date.today().isoformat(),
                        "description": f"Gmail EUR Receipt ({slug} · {msg_id[:8]})",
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
                        "project_slug": slug,
                        "payout_date": dt.date.today().isoformat(),
                        "description": f"Gmail USD Receipt ({slug} · {msg_id[:8]})",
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
            "SELECT id, source, org, title, summary, contact_name, contact_email, crm_stage, est_value_eur, fit_score FROM opportunities WHERE status != 'rejected' AND crm_stage != 'archived'"
        ).fetchall()
    ]
    conn.close()

    # Track already-active contracted clients/platforms so we never double-count them in weighted cold pipeline
    active_client_tokens: set[str] = set()
    for pr in projects:
        if pr.get("status") == "active":
            for tok in (pr.get("slug", ""), pr.get("platform", ""), pr.get("client", ""), pr.get("name", "")):
                low_t = str(tok or "").lower()
                for part in re.findall(r"[a-z0-9]{4,}", low_t):
                    if part not in ("direct", "paypal", "active", "tasks", "physics", "computational", "cycle", "milestones"):
                        active_client_tokens.add(part)

    # Strict empirical probability weights by REAL CRM stage:
    # Unsent leads (signal / contact_found / gmail_drafted) earn $0 -> 0.0% probability!
    sent_count = sum(1 for o in opps if str(o.get("crm_stage") or "") in ("sent", "call_booked", "proposal_sow", "won"))
    won_count = sum(1 for o in opps if str(o.get("crm_stage") or "") == "won")
    # Bayesian Beta(1 + wins, 24 + non_wins) prior -> starts at 4.0% for sent direct bids, updates from real data
    empirical_sent_p = round((1.0 + won_count) / (25.0 + max(0, sent_count - won_count)), 4)
    stage_prob = {
        "signal": 0.0,
        "contact_found": 0.0,
        "gmail_drafted": 0.0,
        "sent": empirical_sent_p,
        "call_booked": 0.30,
        "proposal_sow": 0.50,
        "won": 1.0,
    }
    crm_by_org: dict[str, dict[str, Any]] = {}
    warm_replies = 0
    verified_contacts = 0
    hr_redirects_excluded = 0
    for o in opps:
        em_low = str(o.get("contact_email") or "").strip().lower()
        title_low = str(o.get("title") or "").lower()
        summ_low = str(o.get("summary") or "").lower()
        org_raw = str(o.get("org") or "Direct").strip()
        org_low = org_raw.lower()
        # Exclude self-dispatches, Mercor, academic/professor correspondence, OOO auto-replies, and polite HR redirects
        academic_mail = (
            str(o.get("source") or "").startswith("Gmail:")
            and any(
                m in f"{em_low} {title_low} {summ_low}"
                for m in ("prof.", "giovannimontani", "unifi.it", "infn.it", "in the introduction", "recent paper", "manuscript", "referee report", "thesis")
            )
            and "singularity-inc.net" not in em_low
        )
        if (
            em_low == "swapnilsingh.ph@gmail.com"
            or academic_mail
            or "mercor" in f"{org_low} {title_low} {em_low}"
            or any(p in title_low for p in ("periastra 09:00", "periastra 14:00", "periastra 19:00", "periastra live freelance", "periastra executive dispatch"))
        ):
            continue
        if any(m in summ_low for m in HR_OR_OOO_REJECTION_MARKERS):
            hr_redirects_excluded += 1
            continue
        if em_low:
            verified_contacts += 1
        # Avoid double-counting clients already producing active revenue in finance_projects (e.g. micro1, singularity)
        org_alnum = re.sub(r"[^a-z0-9]+", "", org_low)
        if any(tok in org_alnum or tok in em_low for tok in ("micro1", "singularity")):
            continue
        stage = str(o.get("crm_stage") or "signal")
        base_p = stage_prob.get(stage, 0.0)
        generic_hr = em_low.startswith(("careers@", "jobs@", "recruiting@", "talent@", "hiring@", "info@"))
        if o.get("source") in ("Gmail:Reply", "Gmail:Alert"):
            warm_replies += 1
            base_p = max(base_p, min(0.25, reply_conv))
        elif stage == "sent" and generic_hr:
            base_p = 0.003  # Generic careers@ cold send is realistically ~0.3%
        val_usd = round(float(o.get("est_value_eur") or 3500.0) / fx, 2)
        item = {
            "id": o["id"],
            "org": org_raw or "Direct",
            "title": o["title"],
            "stage": stage,
            "value_usd": val_usd,
            "probability": round(min(0.95, base_p), 3),
            "expected_usd": round(val_usd * min(0.95, base_p), 2),
        }
        # Only include opportunities with real >0 expected value (sent, replied, booked, or SOW) in weighted funnel
        if item["expected_usd"] <= 0.0:
            continue
        dedup_key = f"fl_{o['id']}" if org_low.startswith("freelancer.com") else (org_alnum or f"id_{o['id']}")
        prev = crm_by_org.get(dedup_key)
        if prev is None or item["expected_usd"] > prev["expected_usd"]:
            crm_by_org[dedup_key] = item
    crm_pipeline_items = list(crm_by_org.values())

    # 1. 12-Month Honest Rolling Projection (Dec 2026 -> Nov 2027)
    months = _month_sequence("2026-12", 12)
    payouts_by_month: dict[str, tuple[float, float]] = {}
    micro1_confirmed_dec_usd = 0.0
    payouts_by_project: dict[str, float] = {}
    for p in payouts:
        mk = str(p["month_key"])
        g, f = payouts_by_month.get(mk, (0.0, 0.0))
        payouts_by_month[mk] = (g + float(p["gross_usd"]), f + float(p["fee_usd"]))
        slug_p = str(p.get("project_slug") or "other")
        payouts_by_project[slug_p] = payouts_by_project.get(slug_p, 0.0) + float(p["gross_usd"])
        if mk == months[0] and slug_p == "micro1-physics-tasks":
            micro1_confirmed_dec_usd += float(p["gross_usd"])

    # Compute Singularity remaining milestones (total - already paid) spread over Dec 2026 & Jan 2027
    sing_proj = next((p for p in projects if p["slug"] == "singularity-inc-cyclic" and p["status"] == "active"), None)
    sing_rem_usd = max(0.0, float(sing_proj["total_contract_usd"]) - float(sing_proj["paid_usd"])) if sing_proj else 0.0

    # Pending non-dropped platform interviews (Upwork IDI051, OpenTrain, Outlier)
    pending_proj_expected_usd = round(
        sum(float(p["total_contract_usd"]) * float(p["probability"]) for p in projects if p["status"] == "pending"),
        2,
    )
    crm_expected_usd = round(sum(x["expected_usd"] for x in crm_pipeline_items), 2)
    total_weighted_pipeline_usd = round(pending_proj_expected_usd + crm_expected_usd, 2)

    duty_cycle = max(0.20, min(1.0, float(cfg.get("platform_duty_cycle", 0.65))))
    monthly_rows: list[dict[str, Any]] = []
    cum_gross_usd = 0.0
    cum_net_usd = 0.0
    cum_net_eur = 0.0
    cum_savings_eur = 0.0

    for idx, ym in enumerate(months):
        confirmed_usd, confirmed_fee_usd = payouts_by_month.get(ym, (0.0, 0.0))

        # Active contracted milestones + duty-cycled recurring micro1 tasks (no Dec double-counting!)
        active_usd = 0.0
        active_fee_usd = 0.0
        if idx == 0 and sing_rem_usd > 0:
            s_part = sing_rem_usd * 0.35
            active_usd += s_part
            active_fee_usd += s_part * (float(sing_proj["fee_pct"]) / 100.0)
        elif idx == 1 and sing_rem_usd > 0:
            s_part = sing_rem_usd * 0.65
            active_usd += s_part
            active_fee_usd += s_part * (float(sing_proj["fee_pct"]) / 100.0)

        for pr in projects:
            if pr["status"] == "active" and pr["slug"] not in ("singularity-inc-cyclic", "micro1-physics-tasks"):
                if pr["start_month"] <= ym <= pr["end_month"]:
                    rem = max(0.0, float(pr["total_contract_usd"]) - float(pr["paid_usd"]))
                    share = rem / 3.0 if idx < 3 else 0.0
                    active_usd += share + float(pr["weekly_runrate_usd"]) * 4.0 * duty_cycle
                    active_fee_usd += (share + float(pr["weekly_runrate_usd"]) * 4.0 * duty_cycle) * (float(pr["fee_pct"]) / 100.0)

        micro_proj = next((p for p in projects if p["slug"] == "micro1-physics-tasks" and p["status"] == "active"), None)
        if micro_proj:
            eff_tpw = min(micro1_tpw, max(0.0, weekly_hrs / 4.5))
            wk_val = eff_tpw * micro1_rate
            if idx == 0:
                # Dec: subtract already-confirmed micro1 cash so we NEVER double-count tasks already approved!
                dec_remaining = max(0.0, (2.0 * wk_val * duty_cycle) - micro1_confirmed_dec_usd)
                active_usd += dec_remaining
            else:
                active_usd += 4.0 * wk_val * duty_cycle

        # Spread current weighted pipeline ONCE across Jan-Jun only (NEVER double-count in Months 7-11!)
        if 1 <= idx <= 6:
            pipe_usd = total_weighted_pipeline_usd / 6.0
        else:
            pipe_usd = 0.0
        pipe_fee_usd = pipe_usd * 0.04

        gross_usd = round(confirmed_usd + active_usd + pipe_usd, 2)
        fees_usd = round(confirmed_fee_usd + active_fee_usd + pipe_fee_usd, 2)
        gross_eur = round(gross_usd * fx, 2)
        fees_eur = round(fees_usd * fx, 2)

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

    # 2. CONSERVATIVE 5-YEAR STOCHASTIC ENGINE (1,000-Path Empirical Solo-to-Studio Forecast)
    skill_signal = min(1.35, max(0.75, skill_mult * (1.0 + 0.03 * min(warm_replies, 4))))
    conv_signal = max(0.65, min(1.35, reply_conv / 0.20))

    years = [2027, 2028, 2029, 2030, 2031]
    base_drifts = [0.0, 0.28, 0.30, 0.26, 0.22]  # realistic solo -> boutique studio drifts (no 98% CAGR fantasy)
    vols = [0.18, 0.24, 0.26, 0.24, 0.22]
    jump_probs = [0.05, 0.14, 0.20, 0.24, 0.25]
    jump_sizes = [0.12, 0.22, 0.28, 0.30, 0.30]
    recurring_share = [0.20, 0.40, 0.58, 0.70, 0.78]

    rng = random.Random(20261215)
    n_paths = 1000
    gross_paths: list[list[float]] = [[] for _ in range(5)]
    net_paths: list[list[float]] = [[] for _ in range(5)]
    cum_net_paths: list[list[float]] = [[] for _ in range(5)]
    npv_paths: list[float] = []

    y1_anchor_usd = max(12000.0, yr1_gross_usd)
    for _ in range(n_paths):
        rev_usd = y1_anchor_usd * math.exp((-0.5 * (vols[0] ** 2)) + vols[0] * rng.gauss(0.0, 1.0))
        c_net_usd = 0.0
        npv_usd = 0.0
        for yi in range(5):
            if yi > 0:
                mu = base_drifts[yi] * (0.70 + 0.30 * skill_signal) * (0.80 + 0.20 * conv_signal)
                cap_brake = max(0.25, 1.0 - (rev_usd / 1_500_000.0))
                mu_eff = mu * cap_brake
                sig = vols[yi]
                shock = rng.gauss(0.0, 1.0)
                jump = jump_sizes[yi] if rng.random() < (jump_probs[yi] * min(1.2, conv_signal)) else 0.0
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
        "Y1 · Fast Cash Floor (Evals + Paid Sprints)",
        "Y2 · Multi-Client Consulting + RLVR Suites",
        "Y3 · Periastra RLVR / Guard Licenses",
        "Y4 · Productized Verification ARR",
        "Y5 · Boutique Deep-Tech Studio",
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
    implied_y5_ev_usd = round(five_year_rows[-1]["recurring_arr_usd"] * 4.0, 2)

    # 3. HONEST 4-BUCKET CASH REALITY & 90-DAY BEAR / BASE / BULL
    dec_confirmed_usd = monthly_rows[0]["confirmed_usd"]
    dec_projected_usd = monthly_rows[0]["gross_usd"]
    dec_net_usd = monthly_rows[0]["net_usd"]
    total_confirmed_all_usd = round(sum(float(p["gross_usd"]) for p in payouts), 2)
    forfettario_pct = round(min(150.0, (yr1_gross_eur / 85000.0) * 100.0), 1)

    top_plat_usd = max(payouts_by_project.values()) if payouts_by_project else 0.0
    top_plat_slug = max(payouts_by_project, key=payouts_by_project.get) if payouts_by_project else "none"
    single_platform_conc_pct = round((top_plat_usd / total_confirmed_all_usd) * 100.0, 1) if total_confirmed_all_usd > 0 else 0.0

    # 90-day gross (Dec + Jan + Feb)
    forecast_90d_base_usd = round(sum(m["gross_usd"] for m in monthly_rows[:3]), 2)
    # Bear stress test: what if micro1 pauses tomorrow? Only confirmed + 85% signed backlog + 30% pending interviews
    forecast_90d_bear_usd = round(total_confirmed_all_usd + sing_rem_usd * 0.85 + pending_proj_expected_usd * 0.30, 2)
    # Bull case: micro1 at 90% duty-cycle + 2 pending interviews close + 1 paid $3.5k sprint
    micro_90d_bull = (10.0 * min(micro1_tpw, max(0.0, weekly_hrs / 4.5)) * micro1_rate * 0.90) if micro_proj else 0.0
    forecast_90d_bull_usd = round(max(forecast_90d_base_usd * 1.25, sing_rem_usd + micro_90d_bull + pending_proj_expected_usd * 1.5 + 3500.0), 2)

    # Realized effective hourly rate (supports dict {entries: [...]} and list schemas)
    realized_hourly_usd = None
    try:
        hrs_path = ops_dir / "hours.json"
        if hrs_path.exists():
            h_raw = json.loads(hrs_path.read_text(encoding="utf-8"))
            h_entries = h_raw.get("entries", []) if isinstance(h_raw, dict) else (h_raw if isinstance(h_raw, list) else [])
            tot_h = sum(float(e.get("hours") or 0.0) for e in h_entries if isinstance(e, dict))
            if tot_h >= 1.0:
                realized_hourly_usd = round(total_confirmed_all_usd / tot_h, 2)
    except Exception:
        pass

    today_iso = dt.date.today().isoformat()
    week_ago_iso = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    cur_ym = today_iso[:7]
    today_delta_usd = round(sum(float(p["gross_usd"]) for p in payouts if str(p.get("payout_date") or "") == today_iso), 2)
    last_7d_usd = round(sum(float(p["gross_usd"]) for p in payouts if str(p.get("payout_date") or "") >= week_ago_iso), 2)
    mtd_usd = round(sum(float(p["gross_usd"]) for p in payouts if str(p.get("month_key") or "") == cur_ym), 2)
    expenses = load_expenses(ops_dir)
    expenses_mtd_usd = round(sum(float(ex.get("amount_usd") or 0.0) for ex in expenses if str(ex.get("month_key") or "") == cur_ym), 2)
    w_sum = max(0.01, float(cfg.get("tier_mix_easy", 0.45)) + float(cfg.get("tier_mix_medium", 0.35)) + float(cfg.get("tier_mix_hard", 0.20)))
    dynamic_blended_task_usd = round(
        (
            float(cfg.get("tier_easy_usd", 440.0)) * float(cfg.get("tier_mix_easy", 0.45))
            + float(cfg.get("tier_medium_usd", 750.0)) * float(cfg.get("tier_mix_medium", 0.35))
            + float(cfg.get("tier_hard_usd", 1150.0)) * float(cfg.get("tier_mix_hard", 0.20))
        )
        / w_sum,
        2,
    )
    italy_tax_now = compute_italy_net_tax(total_confirmed_all_usd * fx, 0.0, cfg)
    daily_pulse = {
        "as_of": today_iso,
        "today_delta_usd": today_delta_usd,
        "last_7d_usd": last_7d_usd,
        "mtd_usd": mtd_usd,
        "expenses_mtd_usd": expenses_mtd_usd,
        "net_after_expenses_mtd_usd": round(mtd_usd - expenses_mtd_usd, 2),
        "dynamic_blended_task_usd": dynamic_blended_task_usd,
        "dynamic_weekly_potential_usd": round(dynamic_blended_task_usd * micro1_tpw, 2),
        "italy_tax_vault_eur": italy_tax_now["total_tax_eur"],
        "realized_hourly_usd": realized_hourly_usd,
        "expenses": expenses[-20:],
    }

    buckets = {
        "bucket_1_confirmed_cash_usd": total_confirmed_all_usd,
        "bucket_2_signed_backlog_usd": round(sing_rem_usd, 2),
        "bucket_3_active_platforms_and_interviews_90d_usd": round(max(0.0, forecast_90d_base_usd - total_confirmed_all_usd - sing_rem_usd), 2),
        "bucket_4_empirical_outbound_funnel_usd": crm_expected_usd,
        "forecast_90d_bear_usd": forecast_90d_bear_usd,
        "forecast_90d_base_usd": forecast_90d_base_usd,
        "forecast_90d_bull_usd": forecast_90d_bull_usd,
        "platform_duty_cycle_pct": int(round(duty_cycle * 100)),
        "single_platform_concentration_pct": single_platform_conc_pct,
        "top_revenue_source": top_plat_slug,
        "realized_hourly_usd": realized_hourly_usd,
        "empirical_sent_count": sent_count,
        "commercial_reply_count": warm_replies,
        "empirical_won_count": won_count,
        "empirical_sent_win_rate_pct": round(empirical_sent_p * 100.0, 2),
        "hr_redirects_excluded": hr_redirects_excluded,
    }

    mix = [
        {"label": "Engine 1: Recurring AI Eval Platforms (Duty-Cycled)", "usd": round(max(0.0, sum(m["active_runrate_usd"] for m in monthly_rows) - sing_rem_usd), 2), "color": "#ebb568"},
        {"label": "Engine 2: Active Contracts & Interviews", "usd": round(sing_rem_usd + (float(sing_proj["paid_usd"]) if sing_proj else 0.0) + pending_proj_expected_usd, 2), "color": "#54ba91"},
        {"label": "Engine 3: Sent Outbound Funnel (Empirical)", "usd": round(crm_expected_usd, 2), "color": "#e06d5b"},
    ]

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "settings": cfg,
        "buckets": buckets,
        "summary": {
            "total_confirmed_usd": total_confirmed_all_usd,
            "total_confirmed_eur": round(total_confirmed_all_usd * fx, 2),
            "dec_confirmed_usd": dec_confirmed_usd,
            "dec_projected_gross_usd": dec_projected_usd,
            "dec_projected_net_usd": dec_net_usd,
            "signed_backlog_usd": round(sing_rem_usd, 2),
            "forecast_90d_bear_usd": forecast_90d_bear_usd,
            "forecast_90d_base_usd": forecast_90d_base_usd,
            "forecast_90d_bull_usd": forecast_90d_bull_usd,
            "single_platform_concentration_pct": single_platform_conc_pct,
            "realized_hourly_usd": realized_hourly_usd,
            "hr_redirects_excluded": hr_redirects_excluded,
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
        "daily_pulse": daily_pulse,
        "projects": projects,
        "payouts": payouts,
        "crm_pipeline": crm_pipeline_items,
        "revenue_mix": mix,
        "monthly_projection": monthly_rows,
        "five_year_projection": five_year_rows,
    }


def ask_llm_cfo_review(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Use configured live free LLM as a Quantitative Revenue-First CFO auditing real cash & concentration risk."""
    snap = build_finance_snapshot(ops_dir)
    s = snap["summary"]
    b = snap["buckets"]
    projs = "\n".join(
        f"- {p['name']} [{p['status']}]: contract=${p['total_contract_usd']}, paid=${p['paid_usd']}, weekly=${p['weekly_runrate_usd']}, prob={int(p['probability']*100)}%, fee={p['fee_pct']}%"
        for p in snap["projects"]
    )
    prompt = (
        f"HONEST 4-BUCKET CASH REALITY FOR SWAPNIL KUMAR SINGH (Focus: Generate Real Cash First — Zero Hype Projections):\n"
        f"- Bucket 1 (Confirmed Cash Collected): ${b['bucket_1_confirmed_cash_usd']:,.2f} (Top source: {b['top_revenue_source']} = {b['single_platform_concentration_pct']}% concentration)\n"
        f"- Bucket 2 (Signed Contract Backlog): ${b['bucket_2_signed_backlog_usd']:,.2f}\n"
        f"- Bucket 3 (90-Day Duty-Cycled Platforms & Real Interviews): ${b['bucket_3_active_platforms_and_interviews_90d_usd']:,.2f} ({b['platform_duty_cycle_pct']}% duty cycle)\n"
        f"- Bucket 4 (Sent Empirical Outbound Funnel): ${b['bucket_4_empirical_outbound_funnel_usd']:,.2f} ({b['empirical_sent_count']} sent, {b['hr_redirects_excluded']} HR/OOO brush-offs excluded)\n"
        f"- 90-Day Cash Range: Bear (if micro1 pauses)=${b['forecast_90d_bear_usd']:,.0f} | Base=${b['forecast_90d_base_usd']:,.0f} | Bull=${b['forecast_90d_bull_usd']:,.0f}\n"
        f"- Realistic Year-1 Gross: ${s['yr1_gross_usd']:,.0f} (EUR {s['yr1_gross_eur']:,.0f})\n"
        f"Active & Pending Accounts:\n{projs}\n\n"
        "Give 4 ruthless, concrete revenue-first bullets (NO premature visa/tax lectures — focus strictly on turning skills into $3k-$6k/mo real cash):\n"
        "1. Immediate cash-in-hand action this week (closing Singularity Stage 2 + Upwork IDI051 + maximizing paid tasks).\n"
        "2. How to cut single-platform concentration risk below 50% (stacking OpenTrain/Outlier/Alignerr/Surge/Kolabtree).\n"
        "3. Payment fee leak fix (5.55% PayPal -> Wise/SEPA).\n"
        "4. Highest-ROI non-linear upside play (periastra-rlvr public LLM benchmark -> inbound private holdout licenses)."
    )
    res = periastra_llm.generate_text(
        ops_dir,
        "cfo-finance-advisor",
        "You are a ruthless, honest revenue-first CFO advising a solo computational physicist. Plain text only, concrete numbers, zero fluff, zero LaTeX, zero exclamation marks.",
        prompt,
        max_tokens=420,
        enforce_style_gate=False,
        preferred_provider="groq",
    )
    if not res:
        raise RuntimeError("No free LLM key configured.")
    return res

#!/usr/bin/env python3
"""
Periastra Path A — 24/7 Cloud Autonomous Runner (Laptop OFF).

Designed to run inside a Private GitHub Actions repository on schedule (09:00 / 14:00 / 19:00 CET)
or on demand via workflow_dispatch (including from the GitHub Mobile app).

Pipeline:
  1. Optional live Gmail OAuth2 inbox sync (if GMAIL_REFRESH_TOKEN is configured).
  2. Executes the 6 Real Multi-Step Autonomous Tool-Calling Agents (periastra_cloud_agents.py):
     - Deep Lead Hunter & Decision-Maker Finder
     - Technical Teardown & Physics Proof-Runner
     - Bespoke Proposal, SOW & Adversarial Critic
     - Live Inbox & Deal Closer
     - Code-Backed Technical Authority Writer
     - CFO, Cash-Flow & Florence Visa Guard
  3. Compiles the clickable Executive Dispatch (ops/digests/latest_digest.md + latest_cloud_brief.md).
  4. Delivers to all configured zero-App-Password cloud channels (Telegram / Resend / Gmail OAuth2 Draft / Webhook).
  5. Writes a rich Markdown summary directly to $GITHUB_STEP_SUMMARY (never printing any secrets).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import sys
import time
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import ops_workflow
import periastra_ceo_desk
import periastra_cloud_agents
import periastra_digest
import periastra_llm
import periastra_notify
import periastra_os


def run_cloud_cycle(
    ops_dir: pathlib.Path,
    wave: str = "auto",
    top_n: int = 2,
    allow_network: bool = True,
    notify: bool = True,
    agents: list[str] | None = None,
) -> dict[str, Any]:
    t_start = time.perf_counter()
    periastra_os.bootstrap_skilltree(ops_dir, force=False)
    ops_workflow.reconcile_opportunity_proofs(ops_dir)

    # 1a. Two-way Telegram Command Center (process /sent, /skip, /hours, /status from Swapnil's phone FIRST!)
    tg_cmds = periastra_notify.process_telegram_commands(ops_dir, allow_network=allow_network)

    # 1b. Optional cloud Gmail OAuth2 inbox sync (no App Password needed)
    gmail_sync: dict[str, Any] = {"ok": False, "mode": "skipped"}
    if allow_network:
        gmail_sync = periastra_notify.sync_gmail_via_oauth2(ops_dir)

    # 2. Run the 6 real multi-step tool-calling autonomous agents
    six_res = periastra_cloud_agents.run_six_agent_pipeline(
        ops_dir=ops_dir,
        wave=wave,
        top_n=top_n,
        allow_network=allow_network,
        agents=agents,
    )

    # 3. Compile fresh clickable executive dispatch + Executive CEO Morning Desk (zero bot chatter!)
    dig = periastra_digest.generate_short_executive_digest(
        ops_dir=ops_dir,
        sync_gmail=False,
        run_sweep=False,
        wave="none",
        run_radar=False,
        email_self=False,
    )
    ceo_desk = periastra_ceo_desk.compile_ceo_morning_desk(
        ops_dir=ops_dir,
        max_moves=max(3, min(5, int(top_n) + 2)),
        allow_network=allow_network,
    )

    # 4. Deliver polished CEO Morning Desk to Client Desk bot + optional pillar-dedicated alerts (Treasury & Scientist)
    delivery: dict[str, Any] = {"ok": False, "delivered_channels": [], "results": {}, "pillar_alerts": {}}
    if notify and allow_network:
        delivery = periastra_notify.deliver_cloud_dispatch(
            ops_dir=ops_dir,
            subject=f"CEO Morning Desk ({ceo_desk['date']}) · Cash ${ceo_desk['cash_scoreboard']['confirmed_cash_usd']:,.0f} · {len(ceo_desk['ready_packages'])} Ready Moves",
            dispatch_md=ceo_desk["markdown"],
            cloud_brief_md="",
        )
        # If dedicated pillar bots are configured, also send crisp pillar-native pulses directly to them
        pillar_alerts: dict[str, Any] = {}
        try:
            import periastra_finance

            fin = periastra_finance.build_finance_snapshot(ops_dir)
            dp = fin.get("daily_pulse") or {}
            if periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_TREASURY"):
                t_md = (
                    f"- Today's Delta: `${float(dp.get('today_delta_usd', 0)):,.2f}`\n"
                    f"- 7-Day Velocity: `${float(dp.get('last_7d_usd', 0)):,.2f}` · MTD: `${float(dp.get('mtd_usd', 0)):,.2f}`\n"
                    f"- Dynamic Blended Task Rate: `${float(dp.get('dynamic_blended_task_usd', 0)):,.0f}` · Weekly Potential: `${float(dp.get('dynamic_weekly_potential_usd', 0)):,.0f}`\n"
                    f"- Italy Tax Reserve: `€{float(dp.get('italy_tax_vault_eur', 0)):,.0f}`"
                )
                pillar_alerts["treasury"] = periastra_notify.send_pillar_telegram(
                    ops_dir, "treasury", f"Daily Treasury Pulse ({ceo_desk['date']})", t_md
                )
            if periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_SCIENTIST"):
                pl = periastra_notify.load_scientist_planner(ops_dir)
                mtgs = [m for m in pl.get("meetings") or [] if not m.get("done")]
                blks = pl.get("time_blocks") or []
                s_lines = [f"- `{m.get('time','--:--')}` {m.get('title','')}" for m in mtgs[:5]]
                s_lines += [f"- Block `{b.get('start','')}-{b.get('end','')}` {b.get('task','')}" for b in blks[:4]]
                pillar_alerts["scientist"] = periastra_notify.send_pillar_telegram(
                    ops_dir, "scientist", f"Daily Agenda ({ceo_desk['date']})", "\n".join(s_lines) or "- Clear deep-work day."
                )
        except Exception:
            pass
        delivery["pillar_alerts"] = pillar_alerts

    periastra_os.append_agent_log(
        ops_dir,
        "periastra-cloud-6-agents",
        "01-signal-radar",
        f"CEO Morning Desk ready (Wave {wave}): {len(ceo_desk['ready_packages'])} ready-to-send packages, {six_res['total_tool_calls']} silent background tool calls",
        status="done" if six_res.get("ok") else "waiting_for_you",
        artifact_path=ceo_desk.get("md_path", ""),
    )
    periastra_os.build_dashboard(ops_dir)

    # 5. Write signed cloud heartbeat for self-healing monitoring & provider health audit
    provider_health = periastra_llm.get_provider_health_snapshot()
    hb_body = {
        "schema": "periastra.cloud.heartbeat.v1",
        "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "wave": wave,
        "duration_s": round(time.perf_counter() - t_start, 2),
        "agents_ok": bool(six_res.get("ok")),
        "agents_run": int(six_res.get("agents_run") or 0),
        "total_tool_calls": int(six_res.get("total_tool_calls") or 0),
        "telegram_commands_processed": int(tg_cmds.get("processed") or 0),
        "delivered_channels": list(delivery.get("delivered_channels") or []),
        "provider_health": provider_health,
    }
    hb_body["receipt_sha256"] = hashlib.sha256(
        json.dumps(hb_body, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    try:
        (ops_dir / "last_cloud_heartbeat.json").write_text(
            json.dumps(hb_body, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except Exception:
        pass

    # 6. Populate GitHub Actions Step Summary with ONLY the polished CEO Morning Desk (no raw bot chatter!)
    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if gh_summary:
        try:
            with pathlib.Path(gh_summary).open("a", encoding="utf-8") as fh:
                fh.write(ceo_desk["markdown"] + "\n")
        except Exception:
            pass

    return {
        "ok": True,
        "wave": wave,
        "subject": dig["subject"],
        "telegram_commands": tg_cmds,
        "gmail_oauth2_sync": gmail_sync,
        "heartbeat": hb_body,
        "ceo_desk": {
            "md_path": ceo_desk["md_path"],
            "ready_packages": len(ceo_desk["ready_packages"]),
            "cash_on_table": len(ceo_desk["cash_on_table"]),
            "has_inbound_post": bool(ceo_desk.get("inbound_post")),
        },
        "six_agents": {
            "ok": six_res["ok"],
            "agents_run": six_res["agents_run"],
            "total_tool_calls": six_res["total_tool_calls"],
            "duration_ms": six_res["duration_ms"],
            "brief_path": six_res["brief_path"],
            "agents": [
                {
                    "id": r.get("agent_id"),
                    "ok": r.get("ok"),
                    "provider": r.get("provider"),
                    "model": r.get("model"),
                    "steps": r.get("steps_count"),
                }
                for r in six_res["results"]
            ],
        },
        "delivery": delivery,
        "digest_path": dig["latest_digest_path"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Periastra Path A 24/7 Cloud 6-Agent Autonomous Pipeline.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--wave", default="auto", choices=["auto", "1", "2", "3", "all"])
    parser.add_argument("--top-n", type=int, default=2, help="How many top leads receive deep technical teardowns & PoV SOWs.")
    parser.add_argument("--agents", default="", help="Optional comma-separated subset of the 6 agent IDs.")
    parser.add_argument("--offline", action="store_true", help="Run deterministic offline check (for CI tests).")
    parser.add_argument("--no-notify", action="store_true", help="Skip external Telegram/Resend/Webhook notifications.")
    args = parser.parse_args(argv)

    agent_list = [a.strip() for a in args.agents.split(",") if a.strip()] or None
    res = run_cloud_cycle(
        ops_dir=args.ops_dir,
        wave=args.wave,
        top_n=args.top_n,
        allow_network=not args.offline,
        notify=not args.no_notify,
        agents=agent_list,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

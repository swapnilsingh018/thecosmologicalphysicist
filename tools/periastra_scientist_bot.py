#!/usr/bin/env python3
"""
Periastra Pillar 00 — "The Scientist" Personal Executive Daily Assistant & Two-Way Telegram Bot.

Core capabilities (zero external dependencies beyond Python 3.10+ stdlib + local tools/):
  1. Persistent Executive Memory (`ops/scientist_planner.json`):
     - `weekly_timetable`: Mon..Sun recurring classes, campus locations, lab hours, standing blocks
     - `meetings`: One-off scheduled meetings & email-sourced events (with date, time, location)
     - `time_blocks`: Daily work, research, and study execution blocks
     - `study_tracks`: Syllabus mastery progress (0-100%)
     - `productivity_log`: Daily time invested (hours) vs. concrete tangible outputs shipped
     - `notes`: Private derivation & calculation scratchpad
  2. Two-Way Conversational Telegram Assistant (`TELEGRAM_BOT_SCIENTIST` with fallback to `TELEGRAM_BOT_TOKEN`):
     - Understands BOTH crisp slash commands (`/today`, `/timetable`, `/meet`, `/block`, `/done`, `/weekly`, `/study`, `/help`)
       AND natural conversational messages ("Meeting with Prof. Rossi tomorrow 15:00 at Physics Dept",
       "Monday 10:00-12:00 Cosmology lecture at Polo Scientifico", "Done 3h adjoint verification").
     - Automatically detects time conflicts, updates `ops/scientist_planner.json`, and replies immediately.
  3. Compelling Executive Dispatches (NOT dry bullet notes):
     - Daily 07:00 Morning Executive Briefing: opens with a 1-line Productivity Pulse, merges today's
       Weekly Timetable + Meetings + Research/Work blocks into a chronological Run-of-Show with locations
       and conflict flags, plus top priorities & study momentum.
     - Weekly Executive Productivity Report: total hours invested, deep-work ratio, outputs shipped,
       output-per-hour velocity, streak, and next week's timetable preview.
  4. Optional Gmail Meeting-Invite Auto-Detector: scans recent Gmail snapshot/inbox for meeting invites
     (Zoom/Meet/Calendar/slot confirmations) and surfaces them cleanly.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import sys
import urllib.request
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import periastra_notify  # noqa: E402

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEKDAY_FULL = {
    "mon": "Mon", "monday": "Mon",
    "tue": "Tue", "tues": "Tue", "tuesday": "Tue",
    "wed": "Wed", "wednesday": "Wed",
    "thu": "Thu", "thur": "Thu", "thurs": "Thu", "thursday": "Thu",
    "fri": "Fri", "friday": "Fri",
    "sat": "Sat", "saturday": "Sat",
    "sun": "Sun", "sunday": "Sun",
}

DEFAULT_WEEKLY_TIMETABLE: dict[str, list[dict[str, Any]]] = {
    "Mon": [],
    "Tue": [],
    "Wed": [],
    "Thu": [],
    "Fri": [],
    "Sat": [],
    "Sun": [],
}

HYBRID_TOKEN_SPEC: list[dict[str, Any]] = [
    {
        "id": "principia",
        "name": "Principia",
        "subtitle": "Physics Foundations & Exam Preparation",
        "zone": "day",
        "daily_target_hours": 6.0,
        "weekly_target_hours": 36.0,
        "token_hours": 1.0,
        "accent": "gold",
    },
    {
        "id": "horizon",
        "name": "Horizon",
        "subtitle": "Astrophysics & Cosmology Research",
        "zone": "day",
        "daily_target_hours": 2.5,
        "weekly_target_hours": 15.0,
        "token_hours": 1.0,
        "accent": "violet",
    },
    {
        "id": "vanguard",
        "name": "Vanguard",
        "subtitle": "Frontier Technologies & Engineering",
        "zone": "day",
        "daily_target_hours": 1.0,
        "weekly_target_hours": 7.0,
        "token_hours": 1.0,
        "accent": "cyan",
    },
    {
        "id": "night_desk",
        "name": "Night Desk",
        "subtitle": "AI Evaluation & Client Mandates",
        "zone": "night",
        "daily_target_hours": 5.0,
        "weekly_target_hours": 28.0,
        "token_hours": 1.0,
        "accent": "emerald",
    },
]

DEFAULT_WEEKLY_ROTATION: dict[str, dict[str, Any]] = {d: {"principia": [], "vanguard": ""} for d in WEEKDAYS}
DEFAULT_ANCHORS: list[dict[str, str]] = []


def import_schedule_template(
    ops_dir: pathlib.Path,
    payload: dict[str, Any],
    *,
    replace: bool = True,
) -> dict[str, Any]:
    """Bulk-load a structured weekly timetable, meetings, and daily time-blocks into Pillar 00."""
    cur = load_scientist_state(ops_dir)
    if replace:
        tt: dict[str, list[dict[str, Any]]] = {d: [] for d in WEEKDAYS}
        meetings: list[dict[str, Any]] = []
        blocks: list[dict[str, Any]] = []
    else:
        tt = {d: list(cur["weekly_timetable"].get(d) or []) for d in WEEKDAYS}
        meetings = list(cur.get("meetings") or [])
        blocks = list(cur.get("time_blocks") or [])

    if isinstance(payload.get("weekly_timetable"), dict):
        for raw_day, slots in payload["weekly_timetable"].items():
            wd = WEEKDAY_FULL.get(str(raw_day).strip().lower())
            if not wd or not isinstance(slots, list):
                continue
            for idx, s in enumerate(slots):
                if not isinstance(s, dict):
                    continue
                tt[wd].append(
                    {
                        "id": str(s.get("id") or f"tt-{wd.lower()}-{idx+1}"),
                        "start": str(s.get("start") or "09:00").strip(),
                        "end": str(s.get("end") or "").strip(),
                        "title": str(s.get("title") or "").strip(),
                        "location": str(s.get("location") or "Campus / Desk").strip(),
                        "category": str(s.get("category") or "Timetable").strip(),
                    }
                )
            tt[wd].sort(key=lambda x: _time_to_min(x.get("start", "")))

    if isinstance(payload.get("meetings"), list):
        for idx, m in enumerate(payload["meetings"]):
            if not isinstance(m, dict):
                continue
            meetings.append(
                {
                    "id": str(m.get("id") or f"m-imp-{idx+1}"),
                    "date": str(m.get("date") or _now_cet().date().isoformat()).strip()[:10],
                    "time": str(m.get("time") or "15:00").strip(),
                    "title": str(m.get("title") or "Meeting").strip(),
                    "participant": str(m.get("participant") or "").strip(),
                    "location": str(m.get("location") or "Video").strip(),
                    "done": bool(m.get("done")),
                }
            )

    if isinstance(payload.get("time_blocks"), list):
        for idx, b in enumerate(payload["time_blocks"]):
            if not isinstance(b, dict):
                continue
            blocks.append(
                {
                    "id": str(b.get("id") or f"b-imp-{idx+1}"),
                    "start": str(b.get("start") or "09:00").strip(),
                    "end": str(b.get("end") or "").strip(),
                    "task": str(b.get("task") or b.get("title") or "").strip(),
                    "category": str(b.get("category") or "Research").strip(),
                    "done": bool(b.get("done")),
                }
            )

    return save_scientist_state(
        ops_dir,
        {
            "weekly_timetable": tt,
            "meetings": meetings,
            "time_blocks": blocks,
            "study_tracks": cur.get("study_tracks") or [],
            "productivity_log": cur.get("productivity_log") or [],
            "notes": cur.get("notes") or "",
        },
    )


def _now_cet(utc_ref: dt.datetime | None = None) -> dt.datetime:
    """Exact Europe/Rome wall-clock time (exact EU DST: last Sunday of March 01:00 UTC -> last Sunday of October 01:00 UTC)."""
    utc_now = (utc_ref or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    try:
        from zoneinfo import ZoneInfo

        return utc_now.astimezone(ZoneInfo("Europe/Rome"))
    except Exception:
        y = utc_now.year
        mar31 = dt.datetime(y, 3, 31, 1, 0, tzinfo=dt.timezone.utc)
        dst_start = mar31 - dt.timedelta(days=(mar31.weekday() + 1) % 7)
        oct31 = dt.datetime(y, 10, 31, 1, 0, tzinfo=dt.timezone.utc)
        dst_end = oct31 - dt.timedelta(days=(oct31.weekday() + 1) % 7)
        offset_h = 2 if dst_start <= utc_now < dst_end else 1
        return utc_now.astimezone(dt.timezone(dt.timedelta(hours=offset_h)))


def load_scientist_state(ops_dir: pathlib.Path) -> dict[str, Any]:
    """Load and normalize the full Pillar 00 executive assistant state."""
    base = periastra_notify.load_scientist_planner(ops_dir)
    p = ops_dir / "scientist_planner.json"
    raw = {}
    if p.exists():
        try:
            loaded = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                raw = loaded
        except Exception:
            raw = {}

    tt_raw = raw.get("weekly_timetable")
    weekly_tt: dict[str, list[dict[str, Any]]] = {}
    if isinstance(tt_raw, dict) and any(tt_raw.get(d) for d in WEEKDAYS):
        for d in WEEKDAYS:
            weekly_tt[d] = list(tt_raw.get(d) or [])
    else:
        weekly_tt = json.loads(json.dumps(DEFAULT_WEEKLY_TIMETABLE))

    prod_log = list(raw.get("productivity_log") or [])
    tok_comp = raw.get("token_completions") if isinstance(raw.get("token_completions"), dict) else {}
    track_ts = raw.get("track_updated_at") if isinstance(raw.get("track_updated_at"), dict) else {}
    deleted_ids = [str(x) for x in (raw.get("deleted_ids") or []) if str(x).strip()][-150:]
    priorities = list(raw.get("priorities") or [])
    focus_notes = raw.get("focus_notes") if isinstance(raw.get("focus_notes"), dict) else {}
    out = {
        "meetings": list(base.get("meetings") or []),
        "time_blocks": list(base.get("time_blocks") or []),
        "study_tracks": list(base.get("study_tracks") or []),
        "weekly_timetable": weekly_tt,
        "priorities": priorities[-40:],
        "focus_notes": focus_notes,
        "token_spec": HYBRID_TOKEN_SPEC,
        "token_completions": tok_comp,
        "track_updated_at": track_ts,
        "deleted_ids": deleted_ids,
        "productivity_log": prod_log[-120:],
        "notes": str(base.get("notes") or ""),
        "updated_at": str(raw.get("updated_at") or base.get("updated_at") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")),
    }
    out["productivity_summary"] = compute_productivity_metrics(out)
    out["rolling_quotas"] = compute_rolling_token_quotas(out)
    out["today_schedule"] = build_day_run_of_show(out, _now_cet().date())
    return out


def save_scientist_state(ops_dir: pathlib.Path, data: dict[str, Any]) -> dict[str, Any]:
    """Persist full Pillar 00 executive state (preserving adaptive track hours, priorities, meetings & log)."""
    cur = load_scientist_state(ops_dir)
    weekly_tt = cur["weekly_timetable"]
    if isinstance(data.get("weekly_timetable"), dict):
        weekly_tt = {d: list(data["weekly_timetable"].get(d) or []) for d in WEEKDAYS}

    tok_comp = cur["token_completions"]
    if isinstance(data.get("token_completions"), dict):
        keys_sorted = sorted(str(k)[:10] for k in data["token_completions"].keys())[-45:]
        tok_comp = {k: dict(data["token_completions"][k] or {}) for k in keys_sorted if isinstance(data["token_completions"].get(k), dict)}

    track_ts = cur.get("track_updated_at") if isinstance(cur.get("track_updated_at"), dict) else {}
    if isinstance(data.get("track_updated_at"), dict):
        ts_keys = sorted(str(k)[:10] for k in data["track_updated_at"].keys())[-45:]
        track_ts = {k: dict(data["track_updated_at"][k] or {}) for k in ts_keys if isinstance(data["track_updated_at"].get(k), dict)}

    deleted_ids = cur.get("deleted_ids") if isinstance(cur.get("deleted_ids"), list) else []
    if isinstance(data.get("deleted_ids"), list):
        deleted_ids = [str(x) for x in data["deleted_ids"] if str(x).strip()][-150:]

    priorities = list(data["priorities"]) if isinstance(data.get("priorities"), list) else cur["priorities"]
    focus_notes = dict(data["focus_notes"]) if isinstance(data.get("focus_notes"), dict) else cur["focus_notes"]
    prod_log = list(data["productivity_log"]) if isinstance(data.get("productivity_log"), list) else cur["productivity_log"]
    out = {
        "meetings": list(data["meetings"]) if isinstance(data.get("meetings"), list) else cur["meetings"],
        "time_blocks": list(data["time_blocks"]) if isinstance(data.get("time_blocks"), list) else cur["time_blocks"],
        "study_tracks": list(data["study_tracks"]) if isinstance(data.get("study_tracks"), list) else cur["study_tracks"],
        "weekly_timetable": weekly_tt,
        "priorities": priorities[-40:],
        "focus_notes": focus_notes,
        "token_completions": tok_comp,
        "track_updated_at": track_ts,
        "deleted_ids": deleted_ids,
        "productivity_log": prod_log[-120:],
        "notes": str(data["notes"]) if "notes" in data else cur["notes"],
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    ops_dir.mkdir(parents=True, exist_ok=True)
    (ops_dir / "scientist_planner.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    out["token_spec"] = HYBRID_TOKEN_SPEC
    out["productivity_summary"] = compute_productivity_metrics(out)
    out["rolling_quotas"] = compute_rolling_token_quotas(out)
    out["today_schedule"] = build_day_run_of_show(out, _now_cet().date())
    return out


def compute_rolling_token_quotas(state: dict[str, Any], ref_date: dt.date | None = None) -> dict[str, Any]:
    """Compute today's adaptive focus hours + 7-day rolling balance per track (zero rigid clocks)."""
    today = ref_date or _now_cet().date()
    today_iso = today.isoformat()
    week_days = [(today - dt.timedelta(days=i)).isoformat() for i in range(7)]
    comp = state.get("token_completions") or {}
    today_map = comp.get(today_iso) if isinstance(comp.get(today_iso), dict) else {}

    tracks_out: list[dict[str, Any]] = []
    tot_done_today = 0.0
    tot_target_today = 0.0
    tot_week_hrs = 0.0
    tot_week_target = 0.0

    for spec in HYBRID_TOKEN_SPEC:
        tid = spec["id"]
        target_today = float(spec["daily_target_hours"])
        hrs_today = round(max(0.0, float(today_map.get(tid) or 0.0)), 2)
        week_hrs = round(
            sum(max(0.0, float((comp.get(d) or {}).get(tid) or 0.0)) for d in week_days if isinstance(comp.get(d), dict)),
            2,
        )
        week_target = float(spec["weekly_target_hours"])
        pct_today = round(min(100.0, (hrs_today / target_today) * 100.0)) if target_today > 0 else 0
        pct_week = round(min(100.0, (week_hrs / week_target) * 100.0)) if week_target > 0 else 0

        tot_done_today += hrs_today
        tot_target_today += target_today
        tot_week_hrs += week_hrs
        tot_week_target += week_target

        tracks_out.append(
            {
                "id": tid,
                "name": spec["name"],
                "subtitle": spec["subtitle"],
                "zone": spec["zone"],
                "accent": spec["accent"],
                "daily_target_hours": target_today,
                "hours_today": hrs_today,
                "done_today": hrs_today,
                "target_today": target_today,
                "today_pct": pct_today,
                "week_hours": week_hrs,
                "weekly_target_hours": week_target,
                "week_pct": pct_week,
            }
        )

    return {
        "as_of": today_iso,
        "tokens_done_today": round(tot_done_today, 2),
        "tokens_target_today": round(tot_target_today, 2),
        "token_hours_today": round(tot_done_today, 2),
        "today_token_hours": round(tot_done_today, 2),
        "week_token_hours": round(tot_week_hrs, 2),
        "week_target_hours": round(tot_week_target, 2),
        "tracks": tracks_out,
    }


def toggle_or_add_token(
    ops_dir: pathlib.Path,
    track_id: str,
    *,
    delta: float = 1.0,
    date_str: str = "",
    output: str = "",
) -> dict[str, Any]:
    """Adjust adaptive focus hours on a track (e.g. +0.5h, +1h, +1.5h, -0.5h) and optionally log output."""
    tid = str(track_id or "").strip().lower()
    alias = {
        "unifi": "principia",
        "study": "principia",
        "physics": "principia",
        "exam": "principia",
        "research": "horizon",
        "astro": "horizon",
        "cosmo": "horizon",
        "frontier": "vanguard",
        "quantum": "vanguard",
        "night": "night_desk",
        "night_ai": "night_desk",
        "night_freelance": "night_desk",
        "ai": "night_desk",
        "eval": "night_desk",
        "freelance": "night_desk",
        "mandates": "night_desk",
    }
    tid = alias.get(tid, tid)
    spec = next((s for s in HYBRID_TOKEN_SPEC if s["id"] == tid), None)
    if not spec:
        raise ValueError(f"Unknown track: {track_id}")
    st = load_scientist_state(ops_dir)
    day_iso = (date_str or _now_cet().date().isoformat())[:10]
    day_map = dict((st.get("token_completions") or {}).get(day_iso) or {})
    cur_h = float(day_map.get(tid) or 0.0)
    nxt_h = round(max(0.0, min(18.0, cur_h + float(delta))), 2)
    day_map[tid] = nxt_h
    comp = dict(st.get("token_completions") or {})
    comp[day_iso] = day_map
    st["token_completions"] = comp
    now_ms = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    ts_all = dict(st.get("track_updated_at") or {})
    ts_day = dict(ts_all.get(day_iso) or {})
    ts_day[tid] = now_ms
    ts_all[day_iso] = ts_day
    st["track_updated_at"] = ts_all
    if float(delta) > 0 and output.strip():
        st["productivity_log"].append(
            {
                "id": f"p-{now_ms}",
                "date": day_iso,
                "hours": round(float(delta), 2),
                "output": output.strip()[:220],
                "category": spec["name"],
                "_updated_at": now_ms,
            }
        )
    saved = save_scientist_state(ops_dir, st)
    return {
        "track": spec["name"],
        "track_id": tid,
        "date": day_iso,
        "changed_at": now_ms,
        "hours_today": nxt_h,
        "count_today": nxt_h,
        "rolling_quotas": saved["rolling_quotas"],
        "productivity_summary": saved["productivity_summary"],
    }


DEFAULT_CLOUD_WORKER_URL = "https://periastra-exact-cron.periastra-swapnil.workers.dev"


def _merge_by_id_list(
    existing_list: list[dict[str, Any]],
    incoming_list: list[dict[str, Any]],
    deleted_set: set[str],
    key_fn,
    cap: int,
) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    order: list[str] = []

    def _add(item: Any, is_incoming: bool) -> None:
        if not isinstance(item, dict):
            return
        iid = str(item.get("id") or key_fn(item)).strip()
        if not iid or iid in deleted_set:
            return
        if iid not in by_id:
            by_id[iid] = dict(item)
            order.append(iid)
            return
        prev = by_id[iid]
        prev_ts = int(prev.get("_updated_at") or 0)
        cur_ts = int(item.get("_updated_at") or 0)
        if (is_incoming and cur_ts >= prev_ts) or (not is_incoming and cur_ts > prev_ts):
            merged = dict(prev)
            merged.update(item)
            by_id[iid] = merged

    for it in existing_list or []:
        _add(it, False)
    for it in incoming_list or []:
        _add(it, True)
    return [by_id[k] for k in order][-cap:]


def merge_scientist_states(
    existing: dict[str, Any],
    incoming: dict[str, Any],
    *,
    changed_day: str = "",
    changed_track: str = "",
    changed_at: int = 0,
    deleted_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Non-destructive per-day, per-track CRDT merge matching the Cloudflare Worker gateway."""
    ex = existing if isinstance(existing, dict) else {}
    inc = incoming if isinstance(incoming, dict) else {}
    c_day = str(changed_day or "").strip()[:10]
    c_track = str(changed_track or "").strip()
    c_at = int(changed_at or 0) or int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)

    del_set: set[str] = set()
    for src in (ex.get("deleted_ids") or [], inc.get("deleted_ids") or [], deleted_ids or []):
        for x in src:
            sx = str(x).strip()
            if sx:
                del_set.add(sx)

    ex_tok = ex.get("token_completions") if isinstance(ex.get("token_completions"), dict) else {}
    inc_tok = inc.get("token_completions") if isinstance(inc.get("token_completions"), dict) else {}
    ex_ts_all = ex.get("track_updated_at") if isinstance(ex.get("track_updated_at"), dict) else {}
    inc_ts_all = inc.get("track_updated_at") if isinstance(inc.get("track_updated_at"), dict) else {}

    all_days = sorted(
        k for k in set(list(ex_tok.keys()) + list(inc_tok.keys())) if re.match(r"^\d{4}-\d{2}-\d{2}$", str(k))
    )[-45:]

    merged_tok: dict[str, dict[str, float]] = {}
    merged_ts: dict[str, dict[str, int]] = {}
    for day_key in all_days:
        ex_day = ex_tok.get(day_key) if isinstance(ex_tok.get(day_key), dict) else {}
        inc_day = inc_tok.get(day_key) if isinstance(inc_tok.get(day_key), dict) else {}
        ex_ts_day = ex_ts_all.get(day_key) if isinstance(ex_ts_all.get(day_key), dict) else {}
        inc_ts_day = inc_ts_all.get(day_key) if isinstance(inc_ts_all.get(day_key), dict) else {}
        out_day: dict[str, float] = {}
        out_ts_day: dict[str, int] = {}
        for tid in set(list(ex_day.keys()) + list(inc_day.keys())):
            has_ex = tid in ex_day
            has_inc = tid in inc_day
            ex_val = round(max(0.0, min(18.0, float(ex_day.get(tid) or 0.0))), 1)
            inc_val = round(max(0.0, min(18.0, float(inc_day.get(tid) or 0.0))), 1)
            ex_ts = int(ex_ts_day.get(tid) or 0)
            inc_ts = int(inc_ts_day.get(tid) or 0)
            if c_day and c_track and day_key == c_day and tid == c_track and inc_ts < c_at:
                inc_ts = c_at

            if has_inc and inc_ts > 0 and inc_ts >= ex_ts:
                out_day[tid] = inc_val
                out_ts_day[tid] = inc_ts
            elif has_ex and ex_ts > inc_ts:
                out_day[tid] = ex_val
                out_ts_day[tid] = ex_ts
            elif has_inc and not has_ex:
                out_day[tid] = inc_val
                if inc_ts > 0:
                    out_ts_day[tid] = inc_ts
            elif has_ex and not has_inc:
                out_day[tid] = ex_val
                if ex_ts > 0:
                    out_ts_day[tid] = ex_ts
            else:
                out_day[tid] = max(ex_val, inc_val)
                max_ts = max(ex_ts, inc_ts)
                if max_ts > 0:
                    out_ts_day[tid] = max_ts
        if out_day:
            merged_tok[day_key] = out_day
        if out_ts_day:
            merged_ts[day_key] = out_ts_day

    merged_prod = _merge_by_id_list(
        list(ex.get("productivity_log") or []),
        list(inc.get("productivity_log") or []),
        del_set,
        lambda it: f"{it.get('date', '')}|{it.get('hours', 0)}|{str(it.get('output', '')).strip()}",
        120,
    )
    merged_mtgs = _merge_by_id_list(
        list(ex.get("meetings") or []),
        list(inc.get("meetings") or []),
        del_set,
        lambda it: f"{it.get('date', '')}|{it.get('time', '')}|{str(it.get('title', '')).strip()}",
        80,
    )
    merged_pris = _merge_by_id_list(
        list(ex.get("priorities") or []),
        list(inc.get("priorities") or []),
        del_set,
        lambda it: f"{it.get('track', '')}|{it.get('due', '')}|{str(it.get('title', '')).strip()}",
        40,
    )

    inc_tt = inc.get("weekly_timetable") if isinstance(inc.get("weekly_timetable"), dict) else {}
    has_inc_tt = any(isinstance(v, list) and v for v in inc_tt.values())
    weekly_tt = inc_tt if has_inc_tt else (ex.get("weekly_timetable") or DEFAULT_WEEKLY_TIMETABLE)

    merged = dict(ex)
    merged.update(inc)
    merged["weekly_timetable"] = weekly_tt
    merged["focus_notes"] = {**(ex.get("focus_notes") or {}), **(inc.get("focus_notes") or {})}
    merged["notes"] = str(inc.get("notes") or ex.get("notes") or "")
    merged["token_completions"] = merged_tok
    merged["track_updated_at"] = merged_ts
    merged["deleted_ids"] = sorted(del_set)[-150:]
    merged["productivity_log"] = merged_prod
    merged["meetings"] = merged_mtgs
    merged["priorities"] = merged_pris
    merged["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    return merged


def get_cloud_sync_config(ops_dir: pathlib.Path) -> tuple[str, str]:
    """Return (worker_url, sync_token) from ops/secrets.json (or env vars if enabled)."""
    if os.environ.get("PERIASTRA_DISABLE_CLOUD_SYNC", "").strip() == "1":
        return "", ""
    url = ""
    tok = ""
    sec_p = ops_dir / "secrets.json"
    if sec_p.exists():
        try:
            sec = json.loads(sec_p.read_text(encoding="utf-8"))
            if isinstance(sec, dict):
                url = str(sec.get("CLOUDFLARE_WORKER_URL") or "").strip().rstrip("/")
                tok = str(sec.get("OS_SYNC_TOKEN") or sec.get("CRON_TRIGGER_SECRET") or "").strip()
        except Exception:
            pass
    if not tok:
        tok = str(os.environ.get("OS_SYNC_TOKEN") or os.environ.get("CRON_TRIGGER_SECRET") or "").strip()
    if not url:
        url = str(os.environ.get("CLOUDFLARE_WORKER_URL") or "").strip().rstrip("/") or DEFAULT_CLOUD_WORKER_URL
    if not tok:
        return "", ""
    return url, tok


def sync_scientist_with_cloud(
    ops_dir: pathlib.Path,
    *,
    mode: str = "pull",
    payload: dict[str, Any] | None = None,
    changed_day: str = "",
    changed_track: str = "",
    changed_at: int = 0,
    deleted_ids: list[str] | None = None,
    timeout: float = 6.0,
) -> dict[str, Any]:
    """Two-way bridge between local ops/scientist_planner.json and Cloudflare Worker /api/ephemeris."""
    worker_url, sync_token = get_cloud_sync_config(ops_dir)
    if not worker_url or not sync_token:
        return {"ok": False, "skipped": True, "reason": "OS_SYNC_TOKEN not configured"}
    now_ms = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    endpoint = f"{worker_url}/api/ephemeris?_t={now_ms}"
    headers = {
        "Authorization": f"Bearer {sync_token}",
        "User-Agent": "Periastra-Local-OS/2.0",
        "Cache-Control": "no-cache",
    }
    try:
        if mode == "push":
            local_state = payload if isinstance(payload, dict) else load_scientist_state(ops_dir)
            clean_planner = {
                k: v
                for k, v in local_state.items()
                if k not in ("token_spec", "productivity_summary", "rolling_quotas", "today_schedule")
            }
            req_body: dict[str, Any] = {
                "scientist_planner": clean_planner,
                "changed_day": str(changed_day or "")[:10],
                "changed_track": str(changed_track or ""),
                "changed_at": int(changed_at or now_ms),
                "deleted_ids": list(deleted_ids or []),
            }
            headers["Content-Type"] = "application/json"
            req = urllib.request.Request(
                endpoint,
                data=json.dumps(req_body, ensure_ascii=False).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                out = json.loads(resp.read().decode("utf-8"))
            if isinstance(out, dict) and out.get("ok") and isinstance(out.get("scientist_planner"), dict):
                saved = save_scientist_state(ops_dir, out["scientist_planner"])
                return {
                    "ok": True,
                    "mode": "push",
                    "synced_utc": out.get("synced_utc") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "scientist_planner": saved,
                }
            return {"ok": False, "mode": "push", "error": str((out or {}).get("error") or "Invalid gateway response")}

        req = urllib.request.Request(endpoint, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        if isinstance(out, dict) and out.get("ok") and isinstance(out.get("scientist_planner"), dict):
            local_cur = load_scientist_state(ops_dir)
            merged = merge_scientist_states(local_cur, out["scientist_planner"])
            saved = save_scientist_state(ops_dir, merged)
            if isinstance(out.get("vanguard_daily"), dict) and out["vanguard_daily"].get("domain"):
                try:
                    (ops_dir / "vanguard_daily.json").write_text(
                        json.dumps(out["vanguard_daily"], indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8",
                    )
                except Exception:
                    pass
            return {
                "ok": True,
                "mode": "pull",
                "synced_utc": out.get("synced_utc") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "scientist_planner": saved,
            }
        return {"ok": False, "mode": "pull", "error": str((out or {}).get("error") or "Invalid gateway response")}
    except Exception as exc:
        return {"ok": False, "mode": mode, "error": str(exc)[:180]}


def _time_to_min(hhmm: str) -> int:
    m = re.match(r"^\s*(\d{1,2})[:.](\d{2})", str(hhmm or ""))
    if not m:
        return 24 * 60 + 59
    return max(0, min(23, int(m.group(1)))) * 60 + max(0, min(59, int(m.group(2))))


def build_day_run_of_show(state: dict[str, Any], target_date: dt.date | None = None) -> list[dict[str, Any]]:
    """Fuse weekly recurring timetable + date-matched meetings + daily blocks into one chronological run-of-show."""
    day = target_date or _now_cet().date()
    day_iso = day.isoformat()
    wd = WEEKDAYS[day.weekday()]

    items: list[dict[str, Any]] = []
    for slot in (state.get("weekly_timetable") or {}).get(wd, []):
        items.append(
            {
                "source": "timetable",
                "start": str(slot.get("start") or "09:00"),
                "end": str(slot.get("end") or ""),
                "title": str(slot.get("title") or ""),
                "location": str(slot.get("location") or "Campus / Desk"),
                "category": str(slot.get("category") or "Timetable"),
                "done": False,
            }
        )
    for m in state.get("meetings") or []:
        m_date = str(m.get("date") or "").strip()
        if not m_date or m_date == day_iso:
            items.append(
                {
                    "source": "meeting",
                    "start": str(m.get("time") or "15:00"),
                    "end": str(m.get("end") or ""),
                    "title": str(m.get("title") or "Meeting"),
                    "location": str(m.get("location") or "Video"),
                    "participant": str(m.get("participant") or ""),
                    "category": "Meeting",
                    "done": bool(m.get("done")),
                }
            )
    for b in state.get("time_blocks") or []:
        items.append(
            {
                "source": "block",
                "start": str(b.get("start") or "09:00"),
                "end": str(b.get("end") or ""),
                "title": str(b.get("task") or ""),
                "location": "Focus",
                "category": str(b.get("category") or "Deep Work"),
                "done": bool(b.get("done")),
            }
        )

    items.sort(key=lambda x: (_time_to_min(x["start"]), 0 if x["source"] == "meeting" else 1))
    # Flag time overlaps ONLY between hard commitments (meeting <-> timetable, meeting <-> meeting, timetable <-> timetable)
    for i in range(len(items)):
        items[i]["conflict"] = False
        if items[i]["source"] == "block":
            continue
        s_i = _time_to_min(items[i]["start"])
        e_i = _time_to_min(items[i]["end"]) if items[i].get("end") else s_i + 45
        for j in range(i):
            if items[j]["source"] == "block":
                continue
            s_j = _time_to_min(items[j]["start"])
            e_j = _time_to_min(items[j]["end"]) if items[j].get("end") else s_j + 45
            if s_i < e_j and s_j < e_i:
                items[i]["conflict"] = True
                items[j]["conflict"] = True
    return items


def compute_productivity_metrics(state: dict[str, Any], ref_date: dt.date | None = None) -> dict[str, Any]:
    """Compute compelling daily & 7-day productivity intelligence: hours invested vs outputs shipped."""
    today = ref_date or _now_cet().date()
    today_iso = today.isoformat()
    yest_iso = (today - dt.timedelta(days=1)).isoformat()
    week_start = today - dt.timedelta(days=6)

    log = list(state.get("productivity_log") or [])
    today_entries = [e for e in log if str(e.get("date") or "") == today_iso]
    yest_entries = [e for e in log if str(e.get("date") or "") == yest_iso]
    week_entries = [e for e in log if str(e.get("date") or "") >= week_start.isoformat()]

    tok = state.get("token_completions") if isinstance(state.get("token_completions"), dict) else {}

    def _day_tok_hrs(iso_key: str) -> float:
        dm = tok.get(iso_key)
        if not isinstance(dm, dict):
            return 0.0
        return round(sum(max(0.0, float(v or 0.0)) for v in dm.values()), 2)

    today_log_hrs = round(sum(float(e.get("hours") or 0.0) for e in today_entries), 2)
    today_hrs = round(max(today_log_hrs, _day_tok_hrs(today_iso)), 2)
    today_out = len([e for e in today_entries if str(e.get("output") or "").strip()])
    yest_log_hrs = round(sum(float(e.get("hours") or 0.0) for e in yest_entries), 2)
    yest_hrs = round(max(yest_log_hrs, _day_tok_hrs(yest_iso)), 2)
    yest_out = len([e for e in yest_entries if str(e.get("output") or "").strip()])

    # 7-day rolling total takes max(productivity_log, token_completions) per day (no double-counting, no missed +1h clicks)
    week_days = [(today - dt.timedelta(days=i)).isoformat() for i in range(7)]
    week_hrs = 0.0
    for d_iso in week_days:
        d_log = sum(float(e.get("hours") or 0.0) for e in log if str(e.get("date") or "") == d_iso)
        week_hrs += max(d_log, _day_tok_hrs(d_iso))
    week_hrs = round(week_hrs, 2)
    week_out = len([e for e in week_entries if str(e.get("output") or "").strip()])

    # Compute active logging streak (consecutive days with >= 0.5h logged in either log or track tokens)
    logged_days = {str(e.get("date") or "") for e in log if float(e.get("hours") or 0.0) >= 0.5}
    for d_iso in tok.keys():
        if _day_tok_hrs(str(d_iso)) >= 0.5:
            logged_days.add(str(d_iso))
    streak = 0
    cursor = today if today_iso in logged_days else (today - dt.timedelta(days=1))
    while cursor.isoformat() in logged_days:
        streak += 1
        cursor -= dt.timedelta(days=1)

    # Category mix across last 7 days
    by_cat: dict[str, float] = {}
    for e in week_entries:
        cat = str(e.get("category") or "Deep Work").strip() or "Deep Work"
        by_cat[cat] = round(by_cat.get(cat, 0.0) + float(e.get("hours") or 0.0), 2)

    deep_hrs = sum(v for k, v in by_cat.items() if k.lower() in ("research", "laboratory", "deep work", "study", "execution"))
    deep_ratio = round((deep_hrs / week_hrs) * 100.0) if week_hrs > 0 else 0
    velocity = round(week_out / week_hrs, 2) if week_hrs > 0 else 0.0

    # Compelling 1-line executive productivity pulse (not dry notes!)
    if today_hrs > 0:
        one_liner = (
            f"Today: {today_hrs:.1f}h invested → {today_out} tangible output{'s' if today_out != 1 else ''} shipped "
            f"(7d: {week_hrs:.1f}h · {week_out} deliverable{'s' if week_out != 1 else ''} · {streak}d streak)"
        )
    elif yest_hrs > 0:
        one_liner = (
            f"Yesterday: {yest_hrs:.1f}h invested → {yest_out} output{'s' if yest_out != 1 else ''} shipped · "
            f"7-day pace: {week_hrs:.1f}h ({deep_ratio}% deep focus · {streak}d streak)"
        )
    elif week_hrs > 0:
        one_liner = f"7-day pace: {week_hrs:.1f}h invested → {week_out} deliverable{'s' if week_out != 1 else ''} shipped ({deep_ratio}% deep focus)"
    else:
        one_liner = "Fresh day — log your first block with /done 2.5 <what you shipped> to activate your live output-to-time curve."

    return {
        "as_of": today_iso,
        "today_hours": today_hrs,
        "today_outputs": today_out,
        "yesterday_hours": yest_hrs,
        "yesterday_outputs": yest_out,
        "week_hours": week_hrs,
        "week_outputs": week_out,
        "deep_focus_pct": deep_ratio,
        "outputs_per_hour": velocity,
        "streak_days": streak,
        "by_category": by_cat,
        "one_line_pulse": one_liner,
    }


def log_productivity_entry(
    ops_dir: pathlib.Path,
    hours: float,
    output: str,
    category: str = "Deep Work",
    date_str: str = "",
) -> dict[str, Any]:
    """Log hours invested + concrete tangible output achieved."""
    hrs = round(float(hours or 0.0), 2)
    if hrs <= 0 or hrs > 24:
        raise ValueError("Hours must be between 0.1 and 24.0")
    st = load_scientist_state(ops_dir)
    entry = {
        "id": f"p-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
        "date": (date_str or _now_cet().date().isoformat())[:10],
        "hours": hrs,
        "output": str(output or "").strip()[:220],
        "category": str(category or "Deep Work").strip()[:40],
        "logged_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    st["productivity_log"].append(entry)
    saved = save_scientist_state(ops_dir, st)
    return {"ok": True, "entry": entry, "summary": saved["productivity_summary"]}


def sync_meetings_from_gmail_snapshot(ops_dir: pathlib.Path) -> int:
    """Scan ops/inbox/gmail_snapshot.json for scheduled meeting/calendar invites and add new ones."""
    snap_p = ops_dir / "inbox" / "gmail_snapshot.json"
    if not snap_p.exists():
        return 0
    try:
        msgs = (json.loads(snap_p.read_text(encoding="utf-8")).get("messages") or [])
    except Exception:
        return 0
    st = load_scientist_state(ops_dir)
    existing_keys = {f"{m.get('title','').lower()}|{m.get('date','')}" for m in st["meetings"]}
    added = 0
    for msg in msgs[:25]:
        subj = str(msg.get("subject") or "").strip()
        snip = str(msg.get("snippet") or "").strip()
        blob = f"{subj} {snip}"
        if not re.search(r"\b(invitation:|meeting|calendar invite|zoom|google meet|scheduled for|scoping call)\b", blob, re.I):
            continue
        tm_m = re.search(r"\b(\d{1,2}:\d{2})\b", blob)
        time_str = tm_m.group(1) if tm_m else "15:00"
        title = re.sub(r"^(Invitation|Updated invitation|Re|Fwd):\s*", "", subj, flags=re.I).strip()[:90]
        today_iso = _now_cet().date().isoformat()
        key = f"{title.lower()}|{today_iso}"
        if title and key not in existing_keys:
            st["meetings"].append(
                {
                    "id": f"gm-{str(msg.get('id') or added)[:10]}",
                    "date": today_iso,
                    "time": time_str,
                    "title": title,
                    "participant": str(msg.get("from") or "")[:60],
                    "location": "Meet / Email",
                    "done": False,
                }
            )
            existing_keys.add(key)
            added += 1
    if added > 0:
        save_scientist_state(ops_dir, st)
    return added


def compile_morning_executive_brief(ops_dir: pathlib.Path, target_date: dt.date | None = None) -> dict[str, Any]:
    """Compile a compelling, Chief-of-Staff 07:00 AM daily briefing (not dry notes)."""
    sync_meetings_from_gmail_snapshot(ops_dir)
    st = load_scientist_state(ops_dir)
    day = target_date or _now_cet().date()
    wd = WEEKDAYS[day.weekday()]
    day_label = day.strftime("%A, %d %b %Y")
    run_of_show = build_day_run_of_show(st, day)
    pm = compute_productivity_metrics(st, day)
    tracks = st.get("study_tracks") or []

    conflicts = [x for x in run_of_show if x.get("conflict")]
    mtgs_today = [x for x in run_of_show if x["source"] == "meeting" and not x.get("done")]
    campus_today = [x for x in run_of_show if x["source"] == "timetable"]
    rq = compute_rolling_token_quotas(st, day)
    priorities = [p for p in (st.get("priorities") or []) if not p.get("done")]
    focus_notes = st.get("focus_notes") or {}

    lines: list[str] = [
        f"# 00 · Ephemeris — Morning Executive Brief ({day_label})",
        f"**Productivity Pulse:** {pm['one_line_pulse']}",
        "",
        f"Good morning Swapnil. Today is **{wd}** — **{len(campus_today)} fixed commitment(s)**, **{len(mtgs_today)} meeting(s)**, and **{len(priorities)} active priority item(s)**.",
    ]
    if conflicts:
        lines.append(f"- **Schedule Alert:** {len(conflicts)} overlapping commitment(s) detected.")

    lines.append("")
    lines.append("## Today's Chronological Run-of-Show")
    if run_of_show:
        for item in run_of_show:
            span = f"{item['start']}–{item['end']}" if item.get("end") else item["start"]
            loc = f" · _{item['location']}_" if item.get("location") else ""
            flag = " **[CONFLICT]**" if item.get("conflict") else ""
            tag = "MEETING" if item["source"] == "meeting" else item.get("category", "Block").upper()
            lines.append(f"- `{span}` **[{tag}]** {item['title']}{loc}{flag}")
    else:
        lines.append("- Open day — allocate focus dynamically at your own pace.")

    if priorities:
        lines.append("")
        lines.append("## Active Priorities & Upcoming Exams")
        for pr in priorities[:5]:
            due = f" · _{pr['due']}_" if pr.get("due") else ""
            lines.append(f"- **[{str(pr.get('track') or 'Focus').upper()}]** {pr.get('title','')}{due}")

    lines.append("")
    lines.append("## 4-Track Adaptive Daily Focus (Your Timing)")
    for tr in rq["tracks"]:
        note = f" — _{focus_notes[tr['id']]}_" if focus_notes.get(tr["id"]) else ""
        today_h = float(tr.get("hours_today") or 0.0)
        today_tag = f"Today: `{today_h:.1f}h` · " if today_h > 0 else ""
        lines.append(f"- **{tr['name']}** ({today_tag}target `{tr['daily_target_hours']:.1f}h` · 7d: `{tr['week_hours']:.1f}h/{tr['weekly_target_hours']:.0f}h`){note}")

    lines.append("")
    lines.append("_Log anytime: `Done 2h <what you shipped>` or `Meeting tomorrow 15:00 <title> at <place>`._")
    md = "\n".join(lines).strip()

    out_p = ops_dir / "digests" / "scientist_morning_brief.md"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(md + "\n", encoding="utf-8")
    return {
        "date": day.isoformat(),
        "weekday": wd,
        "subject": f"07:00 Ephemeris Brief ({day_label}) · {len(run_of_show)} Commitments",
        "markdown": md,
        "one_line_pulse": pm["one_line_pulse"],
        "run_of_show_count": len(run_of_show),
        "conflicts": len(conflicts),
        "md_path": str(out_p),
    }


def compile_weekly_executive_report(ops_dir: pathlib.Path, ref_date: dt.date | None = None) -> dict[str, Any]:
    """Compile Monday 06:00 CET Weekly Executive Report + Rolling Balance & Upcoming Commitments."""
    st = load_scientist_state(ops_dir)
    today = ref_date or _now_cet().date()
    week_start = today - dt.timedelta(days=6)
    pm = compute_productivity_metrics(st, today)
    rq = compute_rolling_token_quotas(st, today)
    log = [e for e in (st.get("productivity_log") or []) if str(e.get("date") or "") >= week_start.isoformat()]
    tt = st.get("weekly_timetable") or {}
    priorities = [p for p in (st.get("priorities") or []) if not p.get("done")]
    closed_priorities = [
        p for p in (st.get("priorities") or [])
        if p.get("done") and str(p.get("completed_on") or today.isoformat()) >= week_start.isoformat()
    ]
    week_meetings = [
        m for m in (st.get("meetings") or [])
        if week_start.isoformat() <= str(m.get("date") or "") <= today.isoformat()
    ]

    hrs = max(pm["week_hours"], rq["week_token_hours"])
    outs = pm["week_outputs"]
    verdict = (
        "High-leverage execution week — strong conversion of focused hours into concrete deliverables."
        if hrs >= 25 and outs >= 5
        else (
            "Steady rolling progress — keep logging daily outputs to sharpen your time-to-output ratio."
            if hrs > 0
            else "New week open — log your hours and outputs daily to build next Monday's 06:00 executive scorecard."
        )
    )

    lines: list[str] = [
        f"# 00 · Ephemeris — Weekly Executive Report ({week_start.isoformat()} → {today.isoformat()})",
        f"**Executive Summary:** `{hrs:.1f}h` invested → `{outs}` tangible output(s) shipped · **{pm['deep_focus_pct']}% deep focus** · `{pm['streak_days']}-day` consistency streak.",
        "",
        f"_{verdict}_",
        "",
        "## 7-Day Rolling Focus Balance",
    ]
    for tr in rq["tracks"]:
        lines.append(f"- **{tr['name']}:** `{tr['week_hours']:.1f}h / {tr['weekly_target_hours']:.0f}h` ({tr['week_pct']}%)")

    lines.append("")
    lines.append("## Shipped Outputs This Week")
    if log:
        for e in log[-10:]:
            lines.append(f"- `{e['date']}` (`{float(e.get('hours') or 0):.1f}h` · {e.get('category','Focus')}): {e.get('output') or 'Focused session'}")
    else:
        lines.append("- Ready for your first logged output.")

    if week_meetings:
        lines.append("")
        lines.append("## Meetings & Schedule Logged This Week")
        for m in week_meetings[-10:]:
            st_mark = "✓" if m.get("done") else "•"
            loc = f" · {m['location']}" if m.get("location") else ""
            lines.append(f"- {st_mark} `{m.get('date','')} {m.get('time','')}` — {m.get('title','')}{loc}")

    if closed_priorities:
        lines.append("")
        lines.append("## Priorities Closed This Week")
        for pr in closed_priorities[-8:]:
            lines.append(f"- ✓ **{pr.get('track','Focus')}:** {pr.get('title','')}")

    if priorities:
        lines.append("")
        lines.append("## Active Priorities & Upcoming Exams")
        for pr in priorities[:8]:
            due = f" ({pr['due']})" if pr.get("due") else ""
            lines.append(f"- **{pr.get('track','Focus')}:** {pr.get('title','')}{due}")

    lines.append("")
    lines.append("## Next Week's Timetable Anchor")
    has_tt = False
    for d in WEEKDAYS:
        fixed = tt.get(d) or []
        if fixed:
            has_tt = True
            parts_d = []
            for s in fixed[:3]:
                t_raw = str(s.get("title") or "").strip()
                t_clean = (t_raw[:44].rsplit(" ", 1)[0] + "…") if len(t_raw) > 46 else t_raw
                parts_d.append(f"{s.get('start','')} {t_clean} ({s.get('location','')})")
            lines.append(f"- **{d}:** " + " · ".join(parts_d))
    if not has_tt:
        lines.append("- Fully flexible week — no fixed recurring commitments set.")

    md = "\n".join(lines).strip()
    out_p = ops_dir / "digests" / "scientist_weekly_report.md"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(md + "\n", encoding="utf-8")
    return {
        "week_start": week_start.isoformat(),
        "week_end": today.isoformat(),
        "subject": f"Monday 06:00 Ephemeris Weekly Report ({week_start.strftime('%d %b')}–{today.strftime('%d %b')}) · {hrs:.1f}h · {outs} Outputs",
        "markdown": md,
        "metrics": pm,
        "rolling_quotas": rq,
        "md_path": str(out_p),
    }


def handle_scientist_message(ops_dir: pathlib.Path, raw_text: str) -> tuple[str, str]:
    """Two-way conversational handler for Pillar 00 (The Scientist) Telegram Bot.

    Accepts BOTH slash commands AND plain conversational sentences about:
      - Meetings / email invites / events ("Meeting tomorrow 15:00 with Dr. Rossi at Physics Dept")
      - Weekly timetable slots ("Mon 10:00-12:00 QFT lecture at Polo Scientifico")
      - Daily completed work & outputs ("Done 3.5h derived Bianchi IX bounce stability")
      - Schedule / Weekly Report requests ("today", "agenda", "weekly report")
    Returns (action_key, html_reply).
    """
    txt = (raw_text or "").strip()
    if not txt:
        return "ignored", ""

    # Strip optional /s prefix if user invoked via master bot
    if txt.lower().startswith("/s "):
        txt = txt[3:].strip()

    low = txt.lower()
    parts = txt.split()
    cmd = parts[0].split("@", 1)[0].lower() if txt.startswith("/") else ""

    # 1. Help
    if cmd in ("/help", "/start") or low in ("help", "commands"):
        return (
            "help",
            (
                "<b>00 · Ephemeris — Chief of Staff</b>\n"
                "<i>07:00 Morning Schedule · 19:00 Vanguard Frontier Tech · Mon 06:00 Weekly Report</i>\n"
                "Talk to me naturally or use quick commands:\n"
                "• <code>/today</code> — Today's 07:00 Schedule &amp; Focus Pulse\n"
                "• <code>/vanguard</code> — Today's 19:00 Vanguard Frontier Monograph &amp; News\n"
                "• <code>/weekly</code> — Monday 06:00 Weekly Executive Report\n"
                "• <code>/priority Written Exam 2026-12-28</code> — Add exam or active priority\n"
                "• <code>/meet 15:30 Scoping call</code> or <code>Meeting tomorrow 15:00 with Prof. Rossi</code>\n"
                "• <code>/done 2.5 Verified Kerr shadow solver</code> — Log hours &amp; shipped deliverable\n"
                "• <code>/token principia 1.5</code> — Quick-log focus hours on any track"
            ),
        )

    # 2a. Direct Hours / Progress Query ("What was my today's total no. of hrs?", "/hours", "/stats")
    if cmd in ("/stats", "/hrs", "/progress") or (
        re.search(r"\b(hours?|hrs?|how much|total.*(hr|hour|time)|progress|summary)\b", low)
        and not re.match(r"^(?:/done|done|finished|completed|worked|logged|/token|/log)\b", low)
    ):
        today = _now_cet().date()
        st = load_scientist_state(ops_dir)
        pm = compute_productivity_metrics(st, today)
        rq = compute_rolling_token_quotas(st, today)
        today_tot = max(pm["today_hours"], rq["today_token_hours"])
        week_tot = max(pm["week_hours"], rq["week_token_hours"])
        lines_h = [
            f"<b>00 · Ephemeris — Focus Hours ({today.strftime('%a %d %b')})</b>",
            f"• <b>Today Total:</b> <code>{today_tot:.1f}h</code> ({pm['today_outputs']} deliverable{'s' if pm['today_outputs'] != 1 else ''})",
            f"• <b>7-Day Rolling:</b> <code>{week_tot:.1f}h</code> ({pm['week_outputs']} deliverables)",
            "",
        ]
        for tr in rq["tracks"]:
            lines_h.append(
                f"• <b>{html.escape(tr['name'])}:</b> <code>{tr['hours_today']:.1f}h / {tr['daily_target_hours']:.1f}h</code> today · 7d <code>{tr['week_hours']:.1f}h</code>"
            )
        return "hours_query", "\n".join(lines_h)

    # 2b. Daily Briefing / Today's Schedule
    if cmd in ("/today", "/agenda", "/schedule") or re.search(r"^(today|my schedule|what.*schedule|morning brief|agenda)\b", low):
        brief = compile_morning_executive_brief(ops_dir)
        return ("agenda" if cmd == "/agenda" else "today"), periastra_notify._markdown_to_telegram_html(brief["markdown"])

    # 3. Weekly Executive Productivity Report
    if cmd in ("/weekly", "/report", "/week") or re.search(r"\b(weekly report|week report|productivity report|my week)\b", low):
        rep = compile_weekly_executive_report(ops_dir)
        return "weekly", periastra_notify._markdown_to_telegram_html(rep["markdown"])

    # 3b. Vanguard Evening Frontier Tech Report on demand (/vanguard) — preserve today's live news cache!
    if cmd == "/vanguard" or re.search(r"\b(vanguard|frontier tech|frontier report|evening brief)\b", low):
        import periastra_vanguard

        today_iso = _now_cet().date().isoformat()
        cached = periastra_vanguard.load_vanguard_state(ops_dir)
        if cached.get("as_of") == today_iso and cached.get("markdown"):
            vrep = cached
        else:
            vrep = periastra_vanguard.compile_vanguard_evening_report(ops_dir, allow_network=False)
        return "vanguard", periastra_notify._markdown_to_telegram_html(vrep["markdown"])

    # 3c. Focus Hour Quick-Log (/token or /log principia|horizon|vanguard|night_desk [hours] [optional output])
    if cmd in ("/token", "/log") and len(parts) >= 2:
        t_key = parts[1].strip()
        delta_h = 1.0
        rest_parts = parts[2:]
        if rest_parts and re.match(r"^\d+(?:\.\d+)?h?$", rest_parts[0], re.I):
            delta_h = float(rest_parts[0].rstrip("hH"))
            rest_parts = rest_parts[1:]
        out_desc = " ".join(rest_parts).strip()
        try:
            res = toggle_or_add_token(ops_dir, t_key, delta=delta_h, output=out_desc)
            rq = res["rolling_quotas"]
            bar = " · ".join(f"{t['name']} {t['hours_today']:.1f}/{t['daily_target_hours']:.1f}h" for t in rq["tracks"])
            return (
                "token",
                f"<b>+{delta_h:.1f}h Logged · {html.escape(res['track'])}</b> (<code>{res['hours_today']:.1f}h</code> today)\n• <b>Today:</b> {html.escape(bar)}\n• <b>7-Day Rolling:</b> <code>{rq['week_token_hours']:.1f}h</code>",
            )
        except ValueError:
            return "invalid", "Usage: <code>/token principia|horizon|vanguard|night_desk [hours] [optional output]</code>"

    # 3d. Add Dynamic Priority / Upcoming Exam (/priority <title> [YYYY-MM-DD])
    if cmd in ("/priority", "/exam") and len(parts) >= 2:
        body_p = txt[len(parts[0]):].strip()
        due_str = ""
        m_due = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", body_p)
        if m_due:
            due_str = m_due.group(1)
            body_p = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", "", body_p).strip(" -:,.")
        track_lbl = "Principia"
        if re.search(r"\b(cosmo|astro|horizon|paper|thesis)\b", body_p, re.I):
            track_lbl = "Horizon"
        elif re.search(r"\b(vanguard|frontier|quantum|pqc)\b", body_p, re.I):
            track_lbl = "Vanguard"
        elif re.search(r"\b(night|client|eval|mandate|deliverable)\b", body_p, re.I):
            track_lbl = "Night Desk"
        st = load_scientist_state(ops_dir)
        st["priorities"].append(
            {
                "id": f"pr-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                "title": body_p[:120] or "Active Priority",
                "due": due_str,
                "track": track_lbl,
                "done": False,
                "completed_on": "",
            }
        )
        save_scientist_state(ops_dir, st)
        due_note = f" · Due <code>{due_str}</code>" if due_str else ""
        return (
            "priority",
            f"<b>Priority Added ({html.escape(track_lbl)})</b>\n• {html.escape(body_p[:120])}{due_note}\n• Included in your 07:00 Morning Brief.",
        )

    # 4. Log Productive Hours + Output (/done or "Done 2.5h ..." / "Worked 3h on ...")
    m_done = re.match(r"^(?:/done|done|finished|completed|worked|logged)\s+(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hours?)?\b\s*(.*)$", txt, re.I)
    if m_done:
        hrs = float(m_done.group(1))
        desc = m_done.group(2).strip() or "Focused session"
        if re.search(r"\b(exam|study|principia|lecture|course|problem set|chapter|revision)\b", desc, re.I):
            cat, tid = "Principia", "principia"
        elif re.search(r"\b(vanguard|frontier|quantum|post-quantum|hardware|engineering)\b", desc, re.I):
            cat, tid = "Vanguard", "vanguard"
        elif re.search(r"\b(night|eval|client|freelance|contract|mandate|sow|task)\b", desc, re.I):
            cat, tid = "Night Desk", "night_desk"
        else:
            cat, tid = "Horizon", "horizon"
        res = log_productivity_entry(ops_dir, hrs, desc, category=cat)
        try:
            toggle_or_add_token(ops_dir, tid, delta=hrs)
        except Exception:
            pass
        pm = res["summary"]
        return (
            "done",
            (
                f"<b>Output Logged</b> · <code>{hrs:.1f}h</code> ({html.escape(cat)}) — {html.escape(desc)}\n"
                f"• <b>Pulse:</b> {html.escape(pm['one_line_pulse'])}"
            ),
        )

    # 5. Weekly Timetable Slot (/timetable Mon 10:00-12:00 ... OR "Monday 10:00-12:00 QFT at Polo")
    tt_body = txt[len(parts[0]):].strip() if cmd in ("/timetable", "/tt") else txt
    m_tt = re.match(
        r"^(mon(?:day)?|tue(?:s|sday)?|wed(?:nesday)?|thu(?:r|rs|rsday)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?)\s+"
        r"(\d{1,2}[:.]\d{2})(?:\s*[-–to]+\s*(\d{1,2}[:.]\d{2}))?\s+(.+)$",
        tt_body,
        re.I,
    )
    if m_tt:
        wd = WEEKDAY_FULL[m_tt.group(1).lower()]
        start_t = m_tt.group(2).replace(".", ":")
        end_t = (m_tt.group(3) or "").replace(".", ":")
        rest = m_tt.group(4).strip()
        loc = "Campus / Desk"
        title = rest
        m_loc = re.search(r"\s+(?:at|@|in)\s+([^,;]+)$", rest, re.I)
        if m_loc:
            loc = m_loc.group(1).strip()
            title = rest[: m_loc.start()].strip()
        cat = "Campus" if re.search(r"\b(class|lecture|college|university|campus|polo|dept|exam|seminar)\b", rest, re.I) else "Research"
        st = load_scientist_state(ops_dir)
        st["weekly_timetable"].setdefault(wd, []).append(
            {
                "id": f"tt-{wd.lower()}-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                "start": start_t,
                "end": end_t,
                "title": title,
                "location": loc,
                "category": cat,
            }
        )
        st["weekly_timetable"][wd].sort(key=lambda s: _time_to_min(s.get("start", "")))
        save_scientist_state(ops_dir, st)
        span = f"{start_t}–{end_t}" if end_t else start_t
        return (
            "timetable",
            f"<b>Weekly Timetable Updated ({wd})</b>\n• <code>{html.escape(span)}</code> — {html.escape(title)} <i>({html.escape(loc)})</i>\n• Included automatically in every {wd} 07:00 Morning Brief.",
        )

    # 6. Schedule a Meeting / Event (/meet OR natural "Meeting tomorrow 15:00 with ... at ...")
    if cmd == "/meet" or re.search(r"\b(meeting|event|call|appointment|seminar|interview|slot|scheduled|email.*meet)\b", low):
        body = txt[len(parts[0]):].strip() if cmd == "/meet" else txt
        day = _now_cet().date()
        if re.search(r"\btomorrow\b", body, re.I):
            day = day + dt.timedelta(days=1)
        else:
            m_iso = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", body)
            m_dmy = re.search(r"\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", body, re.I)
            m_mdy = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{1,2})\b", body, re.I)
            mon_map = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
            if m_iso:
                try:
                    day = dt.date.fromisoformat(m_iso.group(1))
                except ValueError:
                    pass
            elif m_dmy:
                try:
                    cand = dt.date(day.year, mon_map[m_dmy.group(2).lower()[:3]], int(m_dmy.group(1)))
                    if cand < day - dt.timedelta(days=7):
                        cand = dt.date(day.year + 1, cand.month, cand.day)
                    day = cand
                except ValueError:
                    pass
            elif m_mdy:
                try:
                    cand = dt.date(day.year, mon_map[m_mdy.group(1).lower()[:3]], int(m_mdy.group(2)))
                    if cand < day - dt.timedelta(days=7):
                        cand = dt.date(day.year + 1, cand.month, cand.day)
                    day = cand
                except ValueError:
                    pass
            else:
                for wkey, wshort in WEEKDAY_FULL.items():
                    if re.search(rf"\b{wkey}\b", body, re.I):
                        target_idx = WEEKDAYS.index(wshort)
                        delta = (target_idx - day.weekday()) % 7
                        if delta == 0 and re.search(r"\bnext\b", body, re.I):
                            delta = 7
                        day = day + dt.timedelta(days=delta)
                        break

        m_tm = re.search(r"\b(\d{1,2})[:.](\d{2})(?:\s*(am|pm))?\b|\b(\d{1,2})\s*(am|pm)\b", body, re.I)
        if m_tm:
            if m_tm.group(1):
                hh, mm = int(m_tm.group(1)), int(m_tm.group(2))
                ampm = (m_tm.group(3) or "").lower()
            else:
                hh, mm = int(m_tm.group(4)), 0
                ampm = (m_tm.group(5) or "").lower()
            if ampm == "pm" and hh < 12:
                hh += 12
            elif ampm == "am" and hh == 12:
                hh = 0
            time_str = f"{hh:02d}:{mm:02d}"
        else:
            time_str = "15:00"

        loc = "Video"
        m_loc = re.search(r"\s+(?:at|@|in)\s+([^,;]+)$", body, re.I)
        clean_title = body
        if m_loc:
            loc = m_loc.group(1).strip()
            clean_title = body[: m_loc.start()].strip()
        clean_title = re.sub(r"\b(20\d{2}-\d{2}-\d{2}|tomorrow|today|next)\b", "", clean_title, flags=re.I)
        clean_title = re.sub(r"\b\d{1,2}[:.]\d{2}(?:\s*(?:am|pm))?\b|\b\d{1,2}\s*(?:am|pm)\b", "", clean_title, flags=re.I)
        clean_title = re.sub(r"\s+", " ", clean_title).strip(" -:,.") or "Scheduled Meeting"

        st = load_scientist_state(ops_dir)
        st["meetings"].append(
            {
                "id": f"m-{int(dt.datetime.now(dt.timezone.utc).timestamp())}",
                "date": day.isoformat(),
                "time": time_str,
                "title": clean_title[:110],
                "participant": "",
                "location": loc[:60],
                "done": False,
                "reminded": False,
            }
        )
        saved = save_scientist_state(ops_dir, st)
        ros = build_day_run_of_show(saved, day)
        has_conflict = any(x.get("conflict") and x["title"] == clean_title[:110] for x in ros)
        warn = "\n• <b>Conflict Warning:</b> overlaps another slot on that day." if has_conflict else ""
        return (
            "meet",
            (
                f"<b>Scheduled on {day.strftime('%a %d %b')}</b>\n"
                f"• <code>{time_str}</code> — {html.escape(clean_title[:110])} <i>({html.escape(loc)})</i>{warn}\n"
                f"• Added to your 07:00 Morning Brief &amp; Pillar 00 Console."
            ),
        )

    # 7. Fall back to standard slash commands (/block, /study, /cash, /paid, /task, /expense, /sent, /skip, /hours)
    if txt.startswith("/"):
        return periastra_notify._execute_single_telegram_command(ops_dir, txt)

    # 8. Any other natural note -> append to today's private executive scratchpad + confirm!
    st = load_scientist_state(ops_dir)
    stamp = _now_cet().strftime("%Y-%m-%d %H:%M")
    st["notes"] = (st.get("notes", "").rstrip() + f"\n- [{stamp}] {txt}").strip()
    save_scientist_state(ops_dir, st)
    return (
        "note",
        (
            f"<b>Captured in Ephemeris Desk</b>\n"
            f"• {html.escape(txt[:180])}\n"
            f"<i>Tip: Use <code>/meet 15:00 Call</code>, <code>/priority Exam 2026-12-28</code>, <code>/done 2h Output</code>, or <code>/vanguard</code>.</i>"
        ),
    )


EPHEMERIS_QUICK_LOG_KEYBOARD: dict[str, Any] = {
    "inline_keyboard": [
        [
            {"text": "+0.5h Principia", "callback_data": "log:principia:0.5"},
            {"text": "+1h Principia", "callback_data": "log:principia:1.0"},
            {"text": "+1h Horizon", "callback_data": "log:horizon:1.0"},
        ],
        [
            {"text": "+1h Vanguard", "callback_data": "log:vanguard:1.0"},
            {"text": "+1h Night Desk", "callback_data": "log:night_desk:1.0"},
            {"text": "Vanguard Report", "callback_data": "cmd:vanguard"},
        ],
    ]
}


def handle_scientist_callback(ops_dir: pathlib.Path, cb_data: str) -> tuple[str, str]:
    """Process 1-tap Telegram inline buttons (`log:<track>:<hours>` or `cmd:vanguard`)."""
    raw = str(cb_data or "").strip()
    if raw == "cmd:vanguard":
        import periastra_vanguard

        today_iso = _now_cet().date().isoformat()
        cached = periastra_vanguard.load_vanguard_state(ops_dir)
        if cached.get("as_of") == today_iso and cached.get("markdown"):
            vrep = cached
        else:
            vrep = periastra_vanguard.compile_vanguard_evening_report(ops_dir, allow_network=False)
        return "vanguard", periastra_notify._markdown_to_telegram_html(vrep["markdown"])
    if raw.startswith("log:"):
        bits = raw.split(":")
        if len(bits) >= 3:
            tid = bits[1].strip()
            try:
                hrs = float(bits[2])
            except ValueError:
                hrs = 1.0
            res = toggle_or_add_token(ops_dir, tid, delta=hrs)
            rq = res["rolling_quotas"]
            bar = " · ".join(f"{t['name']} {t['hours_today']:.1f}h" for t in rq["tracks"])
            return (
                "callback_log",
                f"<b>+{hrs:.1f}h Logged · {html.escape(res['track'])}</b>\n• <b>Today:</b> {html.escape(bar)}\n• <b>7-Day Rolling:</b> <code>{rq['week_token_hours']:.1f}h</code>",
            )
    return "ignored", ""


def _send_html_safely(
    send_url: str,
    chat_id: str,
    reply_html: str,
    *,
    reply_markup: dict[str, Any] | None = None,
) -> None:
    """Send Telegram HTML safely in <=3700-char line-aligned chunks, attaching optional inline reply_markup to the final chunk."""
    chunks = periastra_notify._split_chunks(reply_html, max_len=3700)[:6]
    if not chunks:
        return
    last_idx = len(chunks) - 1
    for idx, chunk in enumerate(chunks):
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": chunk,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup and idx == last_idx:
            payload["reply_markup"] = reply_markup
        try:
            status, body = periastra_notify._post_json(send_url, payload)
            if status >= 400 or (isinstance(body, dict) and body.get("ok") is False):
                raise RuntimeError(f"Telegram HTML send failed ({status}): {body}")
        except Exception:
            plain = re.sub(r"<[^>]+>", "", chunk)[:3900]
            fallback: dict[str, Any] = {
                "chat_id": chat_id,
                "text": plain,
                "disable_web_page_preview": True,
            }
            if reply_markup and idx == last_idx:
                fallback["reply_markup"] = reply_markup
            status2, body2 = periastra_notify._post_json(send_url, fallback)
            if status2 >= 400 or (isinstance(body2, dict) and body2.get("ok") is False):
                raise RuntimeError(f"Telegram plain fallback failed ({status2}): {body2}")


def poll_scientist_bot(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Poll the dedicated Ephemeris Telegram bot (`TELEGRAM_BOT_SCIENTIST`) for messages & 1-tap callbacks."""
    tok = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_BOT_SCIENTIST")
    owner_chat_id = periastra_notify._env_or_secret(ops_dir, "TELEGRAM_CHAT_ID")
    if not allow_network or not tok or not owner_chat_id:
        return {"ok": False, "mode": "skipped_no_dedicated_token", "processed": 0, "actions": []}

    state_p = ops_dir / "telegram_scientist_state.json"
    st = json.loads(state_p.read_text("utf-8")) if state_p.exists() else {}
    last_uid = int(st.get("last_update_id") or 0)
    url = f"https://api.telegram.org/bot{tok}/getUpdates?timeout=0&limit=30"
    if last_uid > 0:
        url += f"&offset={last_uid + 1}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PeriastraScientist/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        if exc.code == 409:
            return {"ok": True, "mode": "webhook_active", "processed": 0, "actions": []}
        return {"ok": False, "mode": "error", "error": periastra_notify.redact_secrets(exc)[:180], "processed": 0, "actions": []}
    except Exception as exc:
        if "409" in str(exc):
            return {"ok": True, "mode": "webhook_active", "processed": 0, "actions": []}
        return {"ok": False, "mode": "error", "error": periastra_notify.redact_secrets(exc)[:180], "processed": 0, "actions": []}

    updates = data.get("result") or []
    max_uid = last_uid
    actions: list[dict[str, Any]] = []
    send_url = f"https://api.telegram.org/bot{tok}/sendMessage"
    ans_url = f"https://api.telegram.org/bot{tok}/answerCallbackQuery"
    for upd in updates:
        uid = int(upd.get("update_id") or 0)
        if uid > max_uid:
            max_uid = uid
        cb = upd.get("callback_query") or {}
        if cb:
            cb_chat = (cb.get("message") or {}).get("chat") or {}
            cb_from = cb.get("from") or {}
            cb_data = str(cb.get("data") or "").strip()
            if periastra_notify._is_authorized_owner_chat(cb_chat, cb_from, str(owner_chat_id)) and cb_data:
                act, reply_html = handle_scientist_callback(ops_dir, cb_data)
                actions.append({"update_id": uid, "text": cb_data[:64], "action": act})
                try:
                    periastra_notify._post_json(ans_url, {"callback_query_id": str(cb.get("id") or ""), "text": "Logged"})
                except Exception:
                    pass
                if reply_html:
                    _send_html_safely(send_url, owner_chat_id, reply_html)
            continue
        msg = upd.get("message") or upd.get("edited_message") or {}
        if not periastra_notify._is_authorized_owner_chat(msg.get("chat") or {}, msg.get("from") or {}, str(owner_chat_id)):
            continue
        txt = str(msg.get("text") or "").strip()
        if not txt:
            continue
        act, reply_html = handle_scientist_message(ops_dir, txt)
        actions.append({"update_id": uid, "text": txt[:64], "action": act})
        if reply_html:
            _send_html_safely(send_url, owner_chat_id, reply_html)

    if max_uid > last_uid or not state_p.exists():
        state_p.write_text(
            json.dumps(
                {
                    "last_update_id": max_uid,
                    "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "processed_last": len(actions),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return {"ok": True, "mode": "polled", "processed": len(actions), "last_update_id": max_uid, "actions": actions}


def register_telegram_command_menu(ops_dir: pathlib.Path, allow_network: bool = True) -> dict[str, Any]:
    """Register Telegram's native `/` clickable command menu on active Scientist & Master bots."""
    if not allow_network:
        return {"ok": False, "mode": "offline"}
    sci_cmds = [
        {"command": "today", "description": "07:00 Run-of-Show & Productivity Pulse"},
        {"command": "vanguard", "description": "19:00 Vanguard Frontier Tech Monograph"},
        {"command": "weekly", "description": "Monday 06:00 Weekly Executive Report"},
        {"command": "priority", "description": "Add exam or priority (Written Exam 2026-12-28)"},
        {"command": "meet", "description": "Schedule meeting or email event (15:00 Call)"},
        {"command": "done", "description": "Log hours & output (2.5 Derived Kerr shadows)"},
        {"command": "timetable", "description": "Add weekly slot (Mon 10:00-12:00 Class)"},
        {"command": "block", "description": "Add daily deep-work block (09:00-11:00 Focus)"},
        {"command": "help", "description": "Show natural-language & slash commands"},
    ]
    master_cmds = sci_cmds[:-1] + [
        {"command": "cash", "description": "Live daily cash delta & 90-day Treasury pulse"},
        {"command": "paid", "description": "Log real cash payout (12 Mercor bonus)"},
        {"command": "task", "description": "Log completed tier task (medium 2)"},
        {"command": "expense", "description": "Log expense (45 Cloud GPU)"},
        {"command": "status", "description": "Full Periastra executive scoreboard"},
        {"command": "help", "description": "Show all Periastra Telegram commands"},
    ]
    results: dict[str, Any] = {}
    for key, cmds in (("TELEGRAM_BOT_SCIENTIST", sci_cmds), ("TELEGRAM_BOT_TOKEN", master_cmds)):
        tok = periastra_notify._env_or_secret(ops_dir, key)
        if not tok:
            continue
        try:
            res = periastra_notify._post_json(
                f"https://api.telegram.org/bot{tok}/setMyCommands",
                {"commands": cmds},
            )
            ok_flag = bool(res[0]) if isinstance(res, tuple) else bool(res.get("ok"))
            results[key] = {"ok": ok_flag, "count": len(cmds)}
        except Exception as exc:
            results[key] = {"ok": False, "error": periastra_notify.redact_secrets(exc)[:140]}
    return {"ok": bool(results) and all(v.get("ok") for v in results.values()), "bots": results}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periastra Pillar 00 — Ephemeris Chief of Staff & Vanguard Evening Report.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--mode", choices=["morning", "weekly", "vanguard", "poll", "both"], default="morning")
    parser.add_argument("--setup-menu", action="store_true", help="Register native Telegram `/` command menu.")
    parser.add_argument("--import-template", type=pathlib.Path, default=None, help="Bulk-import JSON schedule template.")
    parser.add_argument("--offline", action="store_true", help="Compile briefs without sending Telegram messages.")
    parser.add_argument("--dedup", action="store_true", help="Skip sending if this schedule slot was already delivered (fallback guard).")
    args = parser.parse_args(argv)

    out: dict[str, Any] = {"ok": True, "mode": args.mode}
    if args.import_template:
        tpl_payload = json.loads(args.import_template.read_text(encoding="utf-8"))
        saved_tpl = import_schedule_template(args.ops_dir, tpl_payload, replace=True)
        out["imported"] = {
            "timetable_days": {d: len(saved_tpl["weekly_timetable"].get(d) or []) for d in WEEKDAYS},
            "meetings": len(saved_tpl.get("meetings") or []),
            "time_blocks": len(saved_tpl.get("time_blocks") or []),
        }
    if args.setup_menu and not args.offline:
        out["menu"] = register_telegram_command_menu(args.ops_dir, allow_network=True)
    if args.mode in ("poll", "morning", "weekly", "vanguard", "both"):
        out["poll"] = poll_scientist_bot(args.ops_dir, allow_network=not args.offline)
    if args.mode in ("morning", "both"):
        brief = compile_morning_executive_brief(args.ops_dir)
        out["morning_brief"] = {k: brief[k] for k in ("date", "subject", "one_line_pulse", "run_of_show_count", "conflicts", "md_path")}
        slot_k = f"ephemeris:morning:{brief['date']}"
        if not args.offline:
            if args.dedup and periastra_notify.was_slot_delivered(args.ops_dir, slot_k):
                out["morning_delivery"] = {"ok": True, "skipped": "already_delivered", "slot": slot_k}
            else:
                res = periastra_notify.send_pillar_telegram(
                    args.ops_dir,
                    "scientist",
                    brief["subject"],
                    brief["markdown"],
                    reply_markup=EPHEMERIS_QUICK_LOG_KEYBOARD,
                )
                out["morning_delivery"] = res
                if res.get("ok"):
                    periastra_notify.mark_slot_delivered(args.ops_dir, slot_k)
    if args.mode in ("weekly", "both"):
        rep = compile_weekly_executive_report(args.ops_dir)
        out["weekly_report"] = {k: rep[k] for k in ("week_start", "week_end", "subject", "md_path")}
        slot_k = f"ephemeris:weekly:{rep['week_start']}"
        if not args.offline:
            if args.dedup and periastra_notify.was_slot_delivered(args.ops_dir, slot_k):
                out["weekly_delivery"] = {"ok": True, "skipped": "already_delivered", "slot": slot_k}
            else:
                res = periastra_notify.send_pillar_telegram(
                    args.ops_dir, "scientist", rep["subject"], rep["markdown"]
                )
                out["weekly_delivery"] = res
                if res.get("ok"):
                    periastra_notify.mark_slot_delivered(args.ops_dir, slot_k)
    if args.mode in ("vanguard", "both"):
        import periastra_vanguard

        vrep = periastra_vanguard.compile_vanguard_evening_report(args.ops_dir, allow_network=not args.offline)
        out["vanguard_report"] = {
            "as_of": vrep["as_of"],
            "domain": vrep["domain"],
            "news_count": len(vrep["news"]),
            "provider": vrep["provider"],
            "md_path": vrep["md_path"],
        }
        slot_k = f"ephemeris:vanguard:{vrep['as_of']}"
        if not args.offline:
            if args.dedup and periastra_notify.was_slot_delivered(args.ops_dir, slot_k):
                out["vanguard_delivery"] = {"ok": True, "skipped": "already_delivered", "slot": slot_k}
            else:
                res = periastra_notify.send_pillar_telegram(
                    args.ops_dir, "scientist", vrep["subject"], vrep["markdown"]
                )
                out["vanguard_delivery"] = res
                if res.get("ok"):
                    periastra_notify.mark_slot_delivered(args.ops_dir, slot_k)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

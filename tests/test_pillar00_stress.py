#!/usr/bin/env python3
"""Comprehensive Pillar 00 (00 · Ephemeris) stress test:
- 10-day rolling renewal (auto-resets to 0.0h every morning while preserving 7-day Weekly Report totals)
- Exact future-date appointment scheduling & same-day notification filtering
- Natural-language hours queries ("What was my today's total no. Of hrs?")
- 50+ rapid button/token increments, clamping, and cache preservation
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import periastra_scientist_bot as sb  # noqa: E402
import periastra_vanguard as pv  # noqa: E402


class TestPillar00Stress(unittest.TestCase):
    def test_10_day_daily_renewal_and_rolling_weekly_report_accuracy(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            day0 = dt.date(2026, 12, 10)
            # Log 1.0h Principia + 0.5h Horizon each day for 10 consecutive days
            for i in range(10):
                d = (day0 + dt.timedelta(days=i)).isoformat()
                sb.toggle_or_add_token(ops_dir, "principia", delta=1.0, date_str=d, output=f"Study day {i + 1}")
                sb.toggle_or_add_token(ops_dir, "horizon", delta=0.5, date_str=d)

            # On Day 11 morning (before logging anything today): today MUST be 0.0h (auto-renewed!)
            day11 = day0 + dt.timedelta(days=10)
            st = sb.load_scientist_state(ops_dir)
            rq = sb.compute_rolling_token_quotas(st, day11)
            self.assertEqual(rq["today_token_hours"], 0.0)
            # 7-day rolling window covers [day11 - 6 .. day11] -> 6 logged days (days 4..9) * 1.5h = 9.0h
            self.assertAlmostEqual(rq["week_token_hours"], 9.0, places=2)

            wk = sb.compile_weekly_executive_report(ops_dir, ref_date=day11)
            self.assertIn("9.0h", wk["markdown"])
            self.assertIn("Principia", wk["markdown"])

    def test_exact_date_appointment_notifications_and_natural_hours_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            # Schedule future appointment using natural "22 Dec 15:00"
            act, rep = sb.handle_scientist_message(
                ops_dir,
                "Appointment 22 Dec 15:00 with Prof. Rossi at Polo Scientifico",
            )
            self.assertEqual(act, "meet")
            self.assertIn("15:00", rep)
            self.assertIn("Polo Scientifico", rep)

            st = sb.load_scientist_state(ops_dir)
            self.assertEqual(len(st["meetings"]), 1)
            appt_date = dt.date.fromisoformat(st["meetings"][0]["date"])
            self.assertEqual((appt_date.month, appt_date.day), (12, 22))
            self.assertFalse(st["meetings"][0].get("reminded", False))

            # Day BEFORE appointment: must NOT appear in Run-of-Show
            brief_before = sb.compile_morning_executive_brief(ops_dir, target_date=appt_date - dt.timedelta(days=1))
            self.assertNotIn("Prof. Rossi", brief_before["markdown"])

            # ON the appointment date itself: MUST appear in 07:00 Morning Brief!
            brief_on = sb.compile_morning_executive_brief(ops_dir, target_date=appt_date)
            self.assertIn("Prof. Rossi", brief_on["markdown"])
            self.assertIn("15:00", brief_on["markdown"])

            # Natural hours query ("What was my today's total no. Of hrs?")
            sb.toggle_or_add_token(ops_dir, "principia", delta=2.5)
            sb.toggle_or_add_token(ops_dir, "night_desk", delta=1.5)
            act_q, rep_q = sb.handle_scientist_message(ops_dir, "What was my today's total no. Of hrs?")
            self.assertEqual(act_q, "hours_query")
            self.assertIn("4.0h", rep_q)
            self.assertIn("Principia", rep_q)
            self.assertIn("Night Desk", rep_q)

    def test_rapid_button_taps_clamping_and_vanguard_cache_stress(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            # 40 rapid +0.5h taps -> must clamp cleanly at 18.0h max, never exceed
            for _ in range(40):
                sb.handle_scientist_callback(ops_dir, "log:principia:0.5")
            st = sb.load_scientist_state(ops_dir)
            today_iso = sb._now_cet().date().isoformat()
            self.assertEqual(st["token_completions"][today_iso]["principia"], 18.0)

            # 50 rapid -0.5h taps -> must clamp cleanly at 0.0h floor, never negative
            for _ in range(50):
                sb.toggle_or_add_token(ops_dir, "principia", delta=-0.5)
            st2 = sb.load_scientist_state(ops_dir)
            self.assertEqual(st2["token_completions"][today_iso]["principia"], 0.0)

            # Vanguard live news cache survives repeated /vanguard and button taps
            vrep = pv.compile_vanguard_evening_report(ops_dir, allow_network=False)
            vp = ops_dir / "vanguard_daily.json"
            vdata = json.loads(vp.read_text(encoding="utf-8"))
            vdata["news"] = [{"source": "arXiv", "date": today_iso, "title": "Stress Breakthrough", "url": "https://arxiv.org/abs/2612.00001", "takeaway": "Intact."}]
            vdata["markdown"] += "\n- Stress Breakthrough"
            vp.write_text(json.dumps(vdata, indent=2), encoding="utf-8")

            for _ in range(5):
                a1, h1 = sb.handle_scientist_message(ops_dir, "/vanguard")
                a2, h2 = sb.handle_scientist_callback(ops_dir, "cmd:vanguard")
                self.assertEqual(a1, "vanguard")
                self.assertEqual(a2, "vanguard")
                self.assertIn("Stress Breakthrough", h1)
                self.assertIn("Stress Breakthrough", h2)


if __name__ == "__main__":
    unittest.main()

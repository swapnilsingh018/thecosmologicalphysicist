#!/usr/bin/env python3
"""Unit & stress tests for Pillar 01 — Aurum Daily-Live Treasury & CFO Bot."""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import periastra_aurum_bot as aurum  # noqa: E402
import periastra_os  # noqa: E402


class TestAurumTreasuryBot(unittest.TestCase):
    def test_live_ledger_merge_daily_and_weekly_cfo_briefs(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ref = dt.date(2026, 12, 18)

            fin_dir = ops_dir / "finance"
            fin_dir.mkdir(parents=True, exist_ok=True)
            (fin_dir / "live_ledger.json").write_text(
                json.dumps(
                    {
                        "entries": [
                            {"id": "p1", "date": "2026-12-18", "kind": "payout", "amount_usd": 12.0, "note": "Mercor bonus"},
                            {"id": "t1", "date": "2026-12-18", "kind": "task", "tier": "medium", "count": 2, "amount_usd": 1500.0, "note": "2x medium eval"},
                            {"id": "t2", "date": "2026-12-18", "kind": "task", "tier": "frontier", "count": 1, "amount_usd": 1500.0, "reclassified_from": "easy", "note": "1x frontier task"},
                            {"id": "e1", "date": "2026-12-18", "kind": "expense", "amount_usd": 25.0, "note": "Cloud GPU"},
                        ],
                        "tier_cfg": {"easy": 440, "med": 750, "hard": 1150, "frontier": 1500, "tpw": 3, "wMed": 30, "wHard": 20, "wFront": 20},
                    }
                ),
                encoding="utf-8",
            )

            pulse = aurum.compute_live_treasury_pulse(ops_dir, ref_date=ref)
            self.assertGreaterEqual(pulse["today_in_usd"], 3012.0)
            self.assertEqual(pulse["today_out_usd"], 25.0)
            self.assertEqual(pulse["tier_counts_7d"]["medium"], 2)
            self.assertEqual(pulse["tier_counts_7d"]["frontier"], 1)
            # Blended rate: 0.30*440 + 0.30*750 + 0.20*1150 + 0.20*1500 = 132 + 225 + 230 + 300 = 887
            self.assertAlmostEqual(pulse["blended_task_rate_usd"], 887.0, places=1)
            self.assertAlmostEqual(pulse["weekly_runrate_usd"], 2661.0, places=1)
            self.assertGreater(pulse["tax_vault_eur"], 0.0)
            self.assertGreater(pulse["forfettario_cap_pct"], 0.0)

            daily = aurum.deliver_aurum_brief(ops_dir, mode="daily", allow_network=False, ref_date=ref)
            self.assertTrue(daily["ok"])
            self.assertTrue((fin_dir / "latest_aurum_brief.md").exists())
            self.assertTrue((fin_dir / "latest_aurum_brief.json").exists())

            weekly = aurum.compile_weekly_cfo_statement(ops_dir, ref_date=ref)
            self.assertIn("Weekly CFO Statement", weekly["html"])
            self.assertIn("2</code> Med", weekly["html"])
            self.assertIn("1</code> Frontier", weekly["html"])
            self.assertIn("€85,000", weekly["html"])


if __name__ == "__main__":
    unittest.main()

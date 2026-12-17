#!/usr/bin/env python3
"""Unit & stress tests for Pillar 01 — Aurum Free-Form Daily-Live Treasury & CFO Bot."""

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
    def test_free_form_live_ledger_and_dynamic_projections(self):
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
                            {"id": "p1", "date": "2026-12-18", "kind": "earning", "amount_usd": 12.0, "note": "Small bonus"},
                            {"id": "p2", "date": "2026-12-18", "kind": "earning", "amount_usd": 1500.0, "note": "Freelance physics work"},
                            {"id": "e1", "date": "2026-12-18", "kind": "expense", "amount_usd": 25.0, "note": "Compute"},
                        ],
                        "forecast_cfg": {"weekly_target_usd": 0},
                    }
                ),
                encoding="utf-8",
            )

            pulse = aurum.compute_live_treasury_pulse(ops_dir, ref_date=ref)
            self.assertGreaterEqual(pulse["today_in_usd"], 1512.0)
            self.assertEqual(pulse["today_out_usd"], 25.0)
            self.assertGreaterEqual(pulse["week_in_usd"], 1512.0)
            self.assertGreaterEqual(pulse["month_projected_usd"], 1512.0)
            self.assertGreater(pulse["tax_vault_eur"], 0.0)
            self.assertGreater(pulse["forfettario_cap_pct"], 0.0)

            daily = aurum.deliver_aurum_brief(ops_dir, mode="daily", allow_network=False, ref_date=ref)
            self.assertTrue(daily["ok"])
            self.assertTrue((fin_dir / "latest_aurum_brief.md").exists())
            self.assertTrue((fin_dir / "latest_aurum_brief.json").exists())

            weekly = aurum.compile_weekly_cfo_statement(ops_dir, ref_date=ref)
            self.assertIn("Weekly CFO Statement", weekly["html"])
            self.assertIn("€85,000", weekly["html"])
            self.assertIn("Dynamic Projections", weekly["html"])


if __name__ == "__main__":
    unittest.main()

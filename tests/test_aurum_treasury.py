#!/usr/bin/env python3
"""Unit & stress tests for Pillar 01 — Aurum Economist Weekly/Monthly/Annual CFO Bot."""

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
    def test_economist_weekly_monthly_and_annual_ledger_archival(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ref = dt.date(2026, 12, 19)  # Saturday

            fin_dir = ops_dir / "finance"
            fin_dir.mkdir(parents=True, exist_ok=True)
            (fin_dir / "live_ledger.json").write_text(
                json.dumps(
                    {
                        "entries": [
                            {"id": "p0", "date": "2026-12-10", "kind": "earning", "amount_usd": 880.0, "note": "Prior week work"},
                            {"id": "p1", "date": "2026-12-18", "kind": "earning", "amount_usd": 12.0, "note": "Small bonus"},
                            {"id": "p2", "date": "2026-12-19", "kind": "earning", "amount_usd": 1500.0, "note": "Freelance physics work"},
                            {"id": "e1", "date": "2026-12-19", "kind": "expense", "amount_usd": 25.0, "note": "Compute"},
                        ],
                        "forecast_cfg": {"weekly_target_usd": 0},
                    }
                ),
                encoding="utf-8",
            )

            m = aurum.compute_economist_metrics(ops_dir, ref_date=ref)
            # Current ISO week (Mon Dec 14 - Sun Dec 20) isolates only Dec 18 + Dec 19 ($1,512)
            self.assertEqual(m["week_in_usd"], 1512.0)
            self.assertEqual(m["week_out_usd"], 25.0)
            # Month (Dec) includes Dec 10 + Dec 18 + Dec 19 ($2,392)
            self.assertEqual(m["month_in_usd"], 2392.0)
            self.assertGreater(m["ewma_weekly_usd"], 0.0)
            self.assertGreater(m["volatility_cv_pct"], 0.0)
            self.assertGreater(m["annual_base_usd"], 0.0)
            self.assertGreater(m["safe_monthly_cap_eur"], 0.0)

            # Next week (Mon Dec 21) refreshes weekly counter cleanly to $0 while keeping month & annual!
            next_wk = aurum.compute_economist_metrics(ops_dir, ref_date=dt.date(2026, 12, 21))
            self.assertEqual(next_wk["week_in_usd"], 0.0)
            self.assertEqual(next_wk["month_in_usd"], 2392.0)

            # Next month (Jan 1, 2027) refreshes monthly counter cleanly to $0!
            next_mo = aurum.compute_economist_metrics(ops_dir, ref_date=dt.date(2027, 1, 1))
            self.assertEqual(next_mo["month_in_usd"], 0.0)

            # Deliver Saturday Weekly brief & verify persistent annual_ledger_2026.json
            wk_res = aurum.deliver_aurum_brief(ops_dir, mode="weekly", allow_network=False, ref_date=ref)
            self.assertTrue(wk_res["ok"])
            annual_p = fin_dir / "annual_ledger_2026.json"
            self.assertTrue(annual_p.exists())
            annual_data = json.loads(annual_p.read_text(encoding="utf-8"))
            self.assertIn(m["week_key"], annual_data["weekly_snapshots"])
            self.assertIn("2026-12", annual_data["monthly_snapshots"])
            self.assertIn("annual_band_usd", annual_data["annual_budget_metrics"])

            mo_res = aurum.compile_monthly_annual_close(ops_dir, ref_date=ref)
            self.assertIn("Monthly Close", mo_res["html"])
            self.assertIn("€85,000", mo_res["html"])


if __name__ == "__main__":
    unittest.main()

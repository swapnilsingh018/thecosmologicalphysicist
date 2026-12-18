import datetime as dt
import json
import pathlib
import sqlite3
import tempfile
import unittest

import tools.periastra_parallax_bot as parallax_bot


class TestParallaxDeals(unittest.TestCase):
    def test_mandates_and_pipeline_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops = pathlib.Path(tmp)
            st_dir = ops / "pillar_state"
            st_dir.mkdir(parents=True, exist_ok=True)
            (st_dir / "mandates.json").write_text(
                json.dumps(
                    {
                        "grants": [
                            {"id": "m1", "title": "EU Horizon Deep-Tech Call", "deadline": "Oct 2027", "funding": "€300k", "stage": "Drafting"},
                            {"id": "m2", "title": "RLVR Physics Benchmark Retainer", "deadline": "May 2027", "funding": "$6k/mo", "stage": "Won"},
                        ],
                        "items": [],
                    }
                ),
                encoding="utf-8",
            )
            db_path = ops / "pipeline.db"
            conn = sqlite3.connect(str(db_path))
            conn.execute(
                "CREATE TABLE opportunities (id INTEGER PRIMARY KEY, title TEXT, org TEXT, source TEXT, fit_score INTEGER, est_value_eur INTEGER, crm_stage TEXT, status TEXT, contact_email TEXT)"
            )
            conn.execute(
                "INSERT INTO opportunities VALUES (1, 'Thermal CHT Surrogate Contract', 'NovaHPC', 'direct', 91, 18000, 'contact_found', 'open', 'cto@novahpc.io')"
            )
            conn.execute(
                "INSERT INTO opportunities VALUES (2, 'Archived Lead', 'OldCo', 'direct', 88, 5000, 'archived', 'open', '')"
            )
            conn.commit()
            conn.close()

            res = parallax_bot.deliver_parallax_brief(ops, allow_network=False, ref_date=dt.date(2026, 12, 21))
            self.assertTrue(res["ok"])
            self.assertFalse(res["delivered"])
            m = res["metrics"]
            self.assertEqual(m["total_mandates"], 2)
            self.assertEqual(m["active_mandates"], 1)
            self.assertEqual(m["won_mandates"], 1)
            self.assertEqual(m["radar_total"], 1)
            self.assertEqual(m["radar_high_fit"], 1)
            self.assertEqual(m["radar_verified_contacts"], 1)
            self.assertTrue((st_dir / "latest_parallax_brief.md").exists())
            self.assertTrue((st_dir / "latest_parallax_brief.json").exists())

            rep = parallax_bot.compile_parallax_digest(ops, ref_date=dt.date(2026, 12, 21))
            self.assertIn("EU Horizon Deep-Tech Call", rep["html"])
            self.assertIn("Thermal CHT Surrogate Contract", rep["html"])
            self.assertIn("man:adv:0", json.dumps(rep["reply_markup"]))

            # Verify delivery_ledger idempotency guard skips duplicate scheduled runs
            import tools.periastra_notify as pn
            slot_k = "parallax:digest:2026-12-21"
            self.assertFalse(pn.was_slot_delivered(ops, slot_k))
            pn.mark_slot_delivered(ops, slot_k)
            self.assertTrue(pn.was_slot_delivered(ops, slot_k))
            dup = parallax_bot.deliver_parallax_brief(ops, allow_network=True, ref_date=dt.date(2026, 12, 21), dedup=True)
            self.assertTrue(dup["ok"])
            self.assertEqual(dup.get("skipped"), "already_delivered")


if __name__ == "__main__":
    unittest.main()

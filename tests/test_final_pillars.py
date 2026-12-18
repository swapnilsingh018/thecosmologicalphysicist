import datetime as dt
import json
import pathlib
import tempfile
import unittest

import tools.periastra_atlas_bot as atlas_bot
import tools.periastra_notify as pn
import tools.periastra_pulsar_bot as pulsar_bot
import tools.periastra_zenith_bot as zenith_bot


class TestFinalPillars04to06(unittest.TestCase):
    def test_pulsar_zenith_atlas_and_auto_prune(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops = pathlib.Path(tmp)
            st = ops / "pillar_state"
            st.mkdir(parents=True, exist_ok=True)

            # 04 Pulsar
            (st / "communications.json").write_text(
                json.dumps(
                    {
                        "dispatches": [
                            {"title": "Physics Verifiers vs LLM Judges", "channel": "LinkedIn", "status": "Draft"},
                            {"title": "32-Hi HBM4 Thermal Bifurcation", "channel": "X / Thread", "status": "Published"},
                        ],
                        "manuscripts": [
                            {"title": "Bianchi IX Non-Singular Bounce", "venue": "arXiv", "stage": "Under Review"}
                        ],
                    }
                ),
                encoding="utf-8",
            )
            p_res = pulsar_bot.deliver_pulsar_brief(ops, allow_network=False, ref_date=dt.date(2026, 12, 23))
            self.assertTrue(p_res["ok"])
            self.assertEqual(p_res["metrics"]["staged_dispatches"], 1)
            self.assertEqual(p_res["metrics"]["published_dispatches"], 1)
            self.assertEqual(p_res["metrics"]["active_manuscripts"], 1)
            self.assertTrue((st / "latest_pulsar_brief.json").exists())

            # 05 Zenith
            (st / "client_desk.json").write_text(
                json.dumps(
                    {
                        "milestones": [
                            {"title": "Stage 2 CHT Twin", "client": "Direct Client", "stage": "In Progress", "date": "2026-12-22"},
                            {"title": "Stage 1 Audit", "client": "Direct Client", "stage": "Invoiced", "date": "2026-12-10"},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            z_res = zenith_bot.deliver_zenith_brief(ops, allow_network=False, ref_date=dt.date(2026, 12, 22))
            self.assertTrue(z_res["ok"])
            self.assertEqual(z_res["metrics"]["active_milestones"], 1)
            self.assertEqual(z_res["metrics"]["invoiced_milestones"], 1)
            self.assertTrue((st / "latest_zenith_brief.json").exists())

            # 06 Atlas + auto-prune of completed ops > 24h old
            (st / "operations.json").write_text(
                json.dumps(
                    {
                        "items": [
                            {"id": "o1", "date": "2026-12-18", "text": "Old done check", "done": True},
                            {"id": "o2", "date": "2026-12-20", "text": "Today done check", "done": True},
                            {"id": "o3", "date": "2026-12-18", "text": "Still open task", "done": False},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            a_res = atlas_bot.deliver_atlas_brief(ops, allow_network=False, ref_date=dt.date(2026, 12, 20))
            self.assertTrue(a_res["ok"])
            self.assertEqual(a_res["metrics"]["pruned_completed"], 1)
            self.assertEqual(a_res["metrics"]["open_ops"], 1)
            self.assertEqual(a_res["metrics"]["total_ops"], 2)

            # Zero-duplicate dedup check
            pn.mark_slot_delivered(ops, f"atlas:weekly:{a_res['metrics']['week_key']}")
            dup = atlas_bot.deliver_atlas_brief(ops, allow_network=True, ref_date=dt.date(2026, 12, 20), dedup=True)
            self.assertEqual(dup.get("skipped"), "already_delivered")


if __name__ == "__main__":
    unittest.main()

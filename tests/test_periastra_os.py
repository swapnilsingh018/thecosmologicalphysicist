import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import periastra_os  # noqa: E402


class TestPeriastraSkillTreeOS(unittest.TestCase):
    def test_bootstrap_creates_all_48_workflows_and_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            res = periastra_os.bootstrap_skilltree(ops_dir)
            self.assertEqual(res["clusters"], 8)
            self.assertEqual(res["total_workflows"], 48)
            self.assertEqual(res["created_files"], 48)

            dash = pathlib.Path(res["dashboard_path"])
            state = json.loads(pathlib.Path(res["state_path"]).read_text(encoding="utf-8"))
            self.assertTrue(dash.exists())
            self.assertEqual(state["scoreboard"]["total_agents"], 42)
            self.assertEqual(state["scoreboard"]["knowledge_docs"], 6)
            self.assertIn("Periastra SkillTree OS", dash.read_text(encoding="utf-8"))

    def test_morning_page_and_human_signoff_loop(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            m = periastra_os.run_morning_page(ops_dir, check_network_pypi=False)
            self.assertEqual(m["brand_drafts"], 2)
            self.assertTrue(pathlib.Path(m["cv_exported"]).exists())

            state_before = json.loads(pathlib.Path(m["state_path"]).read_text(encoding="utf-8"))
            self.assertGreaterEqual(state_before["scoreboard"]["pending_signoffs"], 2)

            first = state_before["pending_approvals"][0]
            app = periastra_os.approve_or_reject(ops_dir, first["table"], first["id"], "approved")
            self.assertEqual(app["status"], "approved")

            state_after = json.loads((ops_dir / "os_state.json").read_text(encoding="utf-8"))
            self.assertEqual(
                state_after["scoreboard"]["pending_signoffs"],
                state_before["scoreboard"]["pending_signoffs"] - 1,
            )

    def test_visa_hour_cap_guard_tracks_weekly_and_annual_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            s1 = periastra_os.log_hours(ops_dir, 6.0, "OpenTrain AI", "RLVR verifier audit")
            self.assertEqual(s1["this_week_hours"], 6.0)
            self.assertEqual(s1["weekly_pct"], 30.0)

            s2 = periastra_os.log_hours(ops_dir, 10.0, "Thermal Client", "OpenFOAM GCI review")
            self.assertEqual(s2["this_week_hours"], 16.0)
            self.assertEqual(s2["weekly_pct"], 80.0)
            logs = periastra_os.read_agent_log(ops_dir, limit=5)
            self.assertEqual(logs[0]["agent_id"], "visa-hour-cap-guard")
            self.assertEqual(logs[0]["status"], "waiting_for_you")

    def test_per_node_logs_merge_without_conflicts_and_assign_nodes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.append_agent_log(ops_dir, "peer-note-drafter", "02-peer-outreach", "Drafted note", node_id="laptop_a_win")
            periastra_os.append_agent_log(ops_dir, "openfoam-gci-automator", "05-delivery-ops", "Ran GCI", node_id="laptop_b_macos")
            merged = periastra_os.read_agent_log(ops_dir, limit=10)
            self.assertEqual(len(merged), 2)
            nodes = {m["node"] for m in merged}
            self.assertEqual(nodes, {"laptop_a_win", "laptop_b_macos"})
            self.assertEqual(periastra_os.resolve_agent_node("06-proof-engine", "hourly-website-autopilot"), "Laptop B (macOS)")
            self.assertEqual(periastra_os.resolve_agent_node("01-signal-radar", "fit-and-tier-scorer"), "Laptop A (Windows)")
            self.assertEqual(periastra_os.resolve_agent_node("06-proof-engine", "weekly-inspire-arxiv-sync"), "GitHub Cloud")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Unit & stress tests for Pillar 02 — Aether Weekly Laboratory & IP Bot."""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import periastra_aether_bot as aether  # noqa: E402
import periastra_os  # noqa: E402


class TestAetherLaboratoryBot(unittest.TestCase):
    def test_laboratory_metrics_and_weekly_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ref = dt.date(2026, 12, 20)  # Sunday

            st_dir = ops_dir / "pillar_state"
            st_dir.mkdir(parents=True, exist_ok=True)
            (st_dir / "laboratory.json").write_text(
                json.dumps(
                    {
                        "sprints": [
                            {"id": "s1", "title": "Cryo-TPMS adjoint CHT benchmark", "track": "Thermal", "stage": "Active"},
                            {"id": "s2", "title": "RLVR 5-Gate anti-gaming suite", "track": "SciAI", "stage": "Verified"},
                            {"id": "s3", "title": "Universal float64 telemetry", "track": "Workbench", "stage": "Shipped"},
                        ],
                        "ip_assets": [
                            {"asset": "Differentiable FVM Projector", "domain": "SciML", "verification": "Float64", "track": "Core IP"}
                        ],
                        "items": [],
                    }
                ),
                encoding="utf-8",
            )

            m = aether.compute_aether_metrics(ops_dir, ref_date=ref)
            self.assertEqual(m["total_sprints"], 3)
            self.assertEqual(m["active_sprints"], 1)
            self.assertEqual(m["verified_sprints"], 1)
            self.assertEqual(m["shipped_sprints"], 1)
            self.assertEqual(m["ip_assets_count"], 1)
            self.assertAlmostEqual(m["completion_pct"], 66.7, places=1)

            res = aether.deliver_aether_brief(ops_dir, allow_network=False, ref_date=ref)
            self.assertTrue(res["ok"])
            self.assertTrue((st_dir / "latest_aether_brief.md").exists())
            self.assertTrue((st_dir / "latest_aether_brief.json").exists())

            dig = aether.compile_weekly_lab_digest(ops_dir, ref_date=ref)
            self.assertIn("Weekly Laboratory &amp; IP Digest", dig["html"])
            self.assertIn("Cryo-TPMS adjoint CHT benchmark", dig["html"])
            self.assertIn("Differentiable FVM Projector", dig["html"])


if __name__ == "__main__":
    unittest.main()

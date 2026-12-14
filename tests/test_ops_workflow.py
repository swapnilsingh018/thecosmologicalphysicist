import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import ops_sync  # noqa: E402
import ops_workflow  # noqa: E402


class TestOpsWorkflowAndSync(unittest.TestCase):
    def test_style_linter_catches_hype_and_allows_plain_prose(self):
        bad = "Unlock this revolutionary, game-changing CFD breakthrough!"
        violations = ops_workflow.lint_text(bad)
        self.assertTrue(any("unlock" in v for v in violations))
        self.assertTrue(any("exclamation" in v for v in violations))

        good = "Solves the 2D Darcy-Brinkman equations with OpenFOAM reference checks and R-hat <= 1.002."
        self.assertEqual(ops_workflow.lint_text(good), [])

    def test_opportunity_scoring_and_clean_application_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            res = ops_workflow.add_opportunity(
                ops_dir=ops_dir,
                source="Kolabtree",
                title="OpenFOAM conjugate heat transfer cold plate audit",
                org="ThermCore GmbH",
                summary="Need mesh-independence verification and surrogate thermal model for a 1.5 kW liquid cold plate.",
                url="https://example.com/job/123",
            )
            self.assertGreaterEqual(res["fit_score"], 75)
            self.assertEqual(res["style_violations"], [])
            draft = pathlib.Path(res["draft_path"]).read_text(encoding="utf-8")
            self.assertIn("thermal-digital-twin.html", draft)
            self.assertNotIn("€", draft)
            rows = ops_workflow.list_opportunities(ops_dir, min_score=70)
            self.assertEqual(len(rows), 1)

    def test_lead_dossier_and_sow_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            lead = ops_workflow.create_lead_dossier(
                ops_dir=ops_dir,
                name="Dr. Elena Rossi",
                org="Bologna Photonics",
                email="elena@example.org",
                domain="Bayesian MCMC sensor calibration",
                summary="Calibrating correlated thermal sensor offsets with 95% credible intervals.",
            )
            self.assertEqual(lead["style_violations"], [])
            self.assertTrue(pathlib.Path(lead["dossier_path"]).exists())

            sow = ops_workflow.create_sow_draft(
                ops_dir=ops_dir,
                lead_id=lead["lead_id"],
                deliverables=["Reproducible Python MCMC pipeline", "Convergence diagnostic report"],
                timeline="2 weeks from kickoff",
            )
            self.assertEqual(sow["style_violations"], [])
            sow_text = pathlib.Path(sow["sow_path"]).read_text(encoding="utf-8")
            self.assertIn("100% ownership", sow_text)
            self.assertIn("mutual NDA", sow_text)

    def test_brand_drafts_from_autopilot_log_pass_style_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            drafts = ops_workflow.draft_brand_posts(ops_dir=ops_dir, count=2)
            self.assertEqual(len(drafts), 2)
            for item in drafts:
                self.assertEqual(item["style_violations"], [], f"Violations in {item['source_ref']}: {item['style_violations']}")
                self.assertTrue(pathlib.Path(item["draft_path"]).exists())

    def test_cv_export_reads_content_json_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "cv.md"
            exported = ops_sync.export_cv(out)
            text = exported.read_text(encoding="utf-8")
            self.assertIn("Swapnil Kumar Singh", text)
            self.assertIn("Periastra", text)
            self.assertIn("Scoped" if "Scoped" in text else "Scope, deliverables", text)


if __name__ == "__main__":
    unittest.main()

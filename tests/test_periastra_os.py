import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import encrypt_skilltree  # noqa: E402
import periastra_os  # noqa: E402
import periastra_workforce  # noqa: E402


class TestPeriastraSkillTreeOS(unittest.TestCase):
    def test_aes256_gcm_matches_official_nist_sp800_38d_vectors(self):
        # NIST SP 800-38D Test Case 14 (256-bit key, 96-bit IV, 128-bit plaintext, empty AAD)
        key = bytes.fromhex("0000000000000000000000000000000000000000000000000000000000000000")
        iv = bytes.fromhex("000000000000000000000000")
        pt = bytes.fromhex("00000000000000000000000000000000")
        ct, tag = encrypt_skilltree.aes256_gcm_encrypt(key, iv, pt)
        self.assertEqual(ct.hex(), "cea7403d4d606b6e074ec5d3baf39d18")
        self.assertEqual(tag.hex(), "d0d1c8a799996bf0265b98b5d48ab919")
        self.assertEqual(encrypt_skilltree.aes256_gcm_decrypt(key, iv, ct, tag), pt)

        # NIST SP 800-38D Test Case 15 (non-zero 256-bit key, 64-byte plaintext)
        key2 = bytes.fromhex("feffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308")
        iv2 = bytes.fromhex("cafebabefacedbaddecaf888")
        pt2 = bytes.fromhex(
            "d9313225f88406e5a55909c5aff5269a"
            "86a7a9531534f7da2e4c303d8a318a72"
            "1c3c0c95956809532fcf0e2449a6b525"
            "b16aedf5aa0de657ba637b391aafd255"
        )
        ct2, tag2 = encrypt_skilltree.aes256_gcm_encrypt(key2, iv2, pt2)
        self.assertEqual(
            ct2.hex(),
            "522dc1f099567d07f47f37a32a84427d"
            "643a8cdcbfe5c0c97598a2bd2555d1aa"
            "8cb08e48590dbb3da7b08b1056828838"
            "c5f61e6393ba7a0abcc9f662898015ad",
        )
        self.assertEqual(tag2.hex(), "b094dac5d93471bdec1a502270e3cc6c")
        self.assertEqual(encrypt_skilltree.aes256_gcm_decrypt(key2, iv2, ct2, tag2), pt2)

        # Round-trip PBKDF2 + AES-GCM bundle and tamper rejection
        blob = encrypt_skilltree.encrypt_payload_bytes("periastra-test-passphrase", {"ok": 48})
        self.assertEqual(encrypt_skilltree.decrypt_payload_bytes("periastra-test-passphrase", blob), {"ok": 48})
        with self.assertRaises(ValueError):
            encrypt_skilltree.decrypt_payload_bytes("wrong-passphrase-1234", blob)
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
            self.assertEqual(periastra_os.resolve_agent_node("06-proof-engine", "hourly-website-autopilot"), "Compute Node")
            self.assertEqual(periastra_os.resolve_agent_node("01-signal-radar", "fit-and-tier-scorer"), "Command Node")
            self.assertEqual(periastra_os.resolve_agent_node("06-proof-engine", "weekly-inspire-arxiv-sync"), "Cloud CI")

    def test_brand_drafts_preserve_approved_status_and_resolve_tool_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.run_morning_page(ops_dir, check_network_pypi=False)
            state1 = json.loads((ops_dir / "os_state.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(state1["pending_approvals"]), 2)
            # Every brand draft for #56 / #57 should point to an exact workbench solver page, not generic workbench.html
            for item in state1["pending_approvals"]:
                self.assertIn("workbench/", item["preview"])
                self.assertNotIn("/workbench.html", item["preview"])

            first = state1["pending_approvals"][0]
            periastra_os.approve_or_reject(ops_dir, first["table"], first["id"], "approved")
            # Re-running morning page must NOT reset an already-approved item back to needs_review
            periastra_os.run_morning_page(ops_dir, check_network_pypi=False)
            state2 = json.loads((ops_dir / "os_state.json").read_text(encoding="utf-8"))
            self.assertEqual(state2["scoreboard"]["posts_approved"], 1)
            self.assertEqual(state2["scoreboard"]["pending_signoffs"], state1["scoreboard"]["pending_signoffs"] - 1)

    def test_workforce_registry_covers_all_42_employees_exactly(self):
        declared = {a[0] for c in periastra_os.CLUSTERS for a in c["agents"]}
        registered = set(periastra_workforce.AGENT_REGISTRY.keys())
        self.assertEqual(len(declared), 42)
        self.assertEqual(declared, registered)

    def test_all_42_employees_execute_fail_closed_with_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            results = periastra_workforce.run_workforce(ops_dir, wave=None, allow_network=False)
            self.assertEqual(len(results), 42)

            failed = [r for r in results if r["status"] == "failed"]
            self.assertEqual(failed, [], f"Unexpected failed employees: {failed}")
            for r in results:
                self.assertEqual(len(r["receipt_sha256"]), 64)
                self.assertGreaterEqual(r["duration_ms"], 1)
                self.assertIn(r["status"], {"done", "waiting_for_you", "needs_plugin"})

            # Verify real physics engines actually executed
            fd_proof = json.loads((ops_dir / "demos" / "adjoint_fd_micro_proof.json").read_text(encoding="utf-8"))
            self.assertTrue(fd_proof["passed"])
            self.assertLess(fd_proof["max_rel_err"], 1e-5)

            coolops_rep = json.loads((ops_dir / "delivery" / "openfoam_gci_readiness.json").read_text(encoding="utf-8"))
            self.assertTrue(coolops_rep["steady_state_converged"])
            self.assertFalse(coolops_rep["physical_facility_validated"])
            self.assertEqual(coolops_rep["default_authority_mode"], "READ_ONLY_ADVISORY")

            rlvr_rep = json.loads((ops_dir / "delivery" / "rlvr_factory_status.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(rlvr_rep["environments_count"], 1)
            self.assertTrue(rlvr_rep["ast_firewall_ok"])

            guard_rep = json.loads((ops_dir / "delivery" / "guard_certifier_status.json").read_text(encoding="utf-8"))
            self.assertTrue(guard_rep["passed"])
            self.assertLess(guard_rep["max_discrete_divergence"], 1e-13)

            state = periastra_os.collect_os_state(ops_dir)
            self.assertEqual(state["scoreboard"]["active_agents"], 42)
            self.assertEqual(state["scoreboard"]["employees_executed"], 42)
            self.assertEqual(state["scoreboard"]["failed_runs"], 0)
            self.assertGreaterEqual(state["scoreboard"]["total_employee_runs"], 42)

    def test_api_dispatch_runs_employee_department_and_workforce(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)

            c1, r1 = periastra_os.dispatch_api_post(
                ops_dir, "/api/run-agent", {"agent_id": "micro-demo-generator", "allow_network": False}
            )
            self.assertEqual(c1, 200)
            self.assertTrue(r1["ok"])
            self.assertEqual(r1["result"]["status"], "done")
            self.assertEqual(r1["state"]["scoreboard"]["employees_executed"], 1)

            c2, r2 = periastra_os.dispatch_api_post(
                ops_dir, "/api/run-department", {"cluster_id": "07-back-office-compliance", "allow_network": False}
            )
            self.assertEqual(c2, 200)
            self.assertTrue(r2["ok"])
            self.assertEqual(len(r2["result"]), 6)
            self.assertEqual(r2["state"]["scoreboard"]["employees_executed"], 7)

            c3, r3 = periastra_os.dispatch_api_post(
                ops_dir, "/api/run-workforce", {"wave": 1, "allow_network": False}
            )
            self.assertEqual(c3, 200)
            self.assertTrue(r3["ok"])
            self.assertGreaterEqual(len(r3["result"]), 16)
            self.assertEqual(r3["state"]["scoreboard"]["failed_runs"], 0)

            c4, r4 = periastra_os.dispatch_api_post(ops_dir, "/api/run-agent", {"agent_id": "nonexistent-agent"})
            self.assertEqual(c4, 400)
            self.assertIn("error", r4)

    def test_gmail_table_parser_and_triage_classifier(self):
        sample = (
            "ID                From                            Subject                                   Date\n"
            "----------------  ------------------------------  ----------------------------------------  -------------------------------\n"
            "1a2746e1065983d0  Dr. Example <lead@fusion.eu>    Re: OpenFOAM CHT surrogate brief          Mon, 14 Dec 2026 13:01:27 +0100\n"
            "1a2747feed31338c  Alex Ops <alex@aero.uk>         Automatic reply: Propulsor inquiry        Mon, 14 Dec 2026 12:21:08 +0000\n"
            "1a274b5a19eeac5e  Store <promo@news.shop.com>     Winter Sale Drop 02                       Mon, 14 Dec 2026 10:56:08 +0000\n"
        )
        rows = periastra_workforce._parse_gmail_search_table(sample)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["id"], "1a2746e1065983d0")
        self.assertEqual(periastra_workforce._classify_email(rows[0]), "client_or_peer_reply")
        self.assertEqual(periastra_workforce._classify_email(rows[1]), "out_of_office")
        self.assertEqual(periastra_workforce._classify_email(rows[2]), "noise_or_promo")

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            snap = ops_dir / "inbox" / "gmail_snapshot.json"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(json.dumps({"messages": rows}), encoding="utf-8")

            r_reply = periastra_workforce.run_employee(ops_dir, "reply-classifier", allow_network=False)
            self.assertEqual(r_reply["status"], "waiting_for_you")
            self.assertIn("1 peer/client replies", r_reply["summary"])

            r_triage = periastra_workforce.run_employee(ops_dir, "morning-inbox-triage", allow_network=False)
            self.assertEqual(r_triage["status"], "waiting_for_you")
            self.assertIn("1 priority", r_triage["summary"])

            state = periastra_os.collect_os_state(ops_dir)
            gmail_conn = next(c for c in state["connections"] if c["id"] == "gmail")
            self.assertEqual(gmail_conn["status"], "connected")

    def test_live_opportunity_ingestion_filters_noise_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            import ops_workflow

            # Non-technical title rejected even if summary mentions AI
            self.assertIsNone(
                ops_workflow.ingest_opportunity_if_new(
                    ops_dir, "Ashby:test", "Enterprise Account Executive - AI", "Sales role for physics AI platform", "TestCo", "https://example.com/sales"
                )
            )
            # Salaried FullTime job-board ad rejected in v2 (contract/direct leads only)
            self.assertIsNone(
                ops_workflow.ingest_opportunity_if_new(
                    ops_dir,
                    "Ashby:proxima-fusion",
                    "Computational Physicist - CFD & Thermal Simulation",
                    "FullTime Munich on-site salaried role for cryogenic fusion magnets",
                    "Proxima Fusion",
                    "https://example.com/fusion-cfd",
                )
            )
            # Mercor must be strictly blocked even if it says remote contract
            self.assertIsNone(
                ops_workflow.ingest_opportunity_if_new(
                    ops_dir,
                    "Ashby:mercor",
                    "Computational Physics & RLVR Verifier Specialist (Remote Contract)",
                    "Hourly contract building OpenFOAM CHT and RLVR verification rubrics for physics reasoning",
                    "Mercor",
                    "https://example.com/mercor-rlvr",
                    opportunity_kind="contract",
                )
            )
            # High-fit hourly/contract brief ingested once and deduplicated on repeat
            first = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Ashby:primeintellect",
                "Computational Physics & RLVR Verifier Specialist (Remote Contract)",
                "Hourly contract building OpenFOAM CHT and RLVR verification rubrics for physics reasoning",
                "Prime Intellect",
                "https://example.com/pi-rlvr",
                opportunity_kind="contract",
            )
            self.assertIsNotNone(first)
            self.assertGreaterEqual(first["fit_score"], 55)
            second = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Ashby:primeintellect",
                "Computational Physics & RLVR Verifier Specialist (Remote Contract)",
                "Hourly contract building OpenFOAM CHT and RLVR verification rubrics for physics reasoning",
                "Prime Intellect",
                "https://example.com/pi-rlvr",
                opportunity_kind="contract",
            )
            self.assertIsNone(second)
            # Genuine Remote technical job board listing ingested as remote_job
            rem_job = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "RemoteOK",
                "Senior Scientific ML & CFD Simulation Engineer (Remote Worldwide)",
                "Remote Worldwide Python PyTorch CFD surrogate modeling and numerical optimization role",
                "AeroTwin",
                "https://remoteok.com/remote-jobs/12345",
                opportunity_kind="remote_job",
            )
            self.assertIsNotNone(rem_job)
            # Direct GitHub issue lead with verified contact email ingested into CRM
            gh = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "GitHub:Issues",
                "Conjugate heat transfer adjoint divergence issue in chtMultiRegionFoam",
                "OpenFOAM CHT adjoint solver stalls at boundary interface; looking for verification guidance.",
                "neuraloperator",
                "https://github.com/neuraloperator/neuraloperator/issues/999",
                contact_name="Alex Researcher",
                contact_email="alex@fluidlab.org",
                opportunity_kind="consulting",
                est_value_eur=9500,
            )
            self.assertIsNotNone(gh)
            self.assertEqual(gh["crm_stage"], "contact_found")
            self.assertEqual(gh["contact_email"], "alex@fluidlab.org")
            self.assertEqual(gh["est_value_eur"], 9500)

    def test_edit_draft_and_promote_opportunity_to_lead_apis(self):
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            import ops_workflow

            opp = ops_workflow.add_opportunity(
                ops_dir,
                "Ashby:proxima-fusion",
                "Computational Physicist - Thermal CHT",
                "OpenFOAM conjugate heat transfer and adjoint verification",
                org="Proxima Fusion",
                url="https://example.com/pf",
            )
            c_ed, r_ed = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/edit-draft",
                {"table": "opportunities", "id": opp["id"], "content": "Calm technical peer note with zero hype."},
            )
            self.assertEqual(c_ed, 200)
            self.assertEqual(r_ed["result"]["style_violations"], [])

            c_pr, r_pr = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/opportunity-to-lead",
                {"id": opp["id"]},
            )
            self.assertEqual(c_pr, 200)
            self.assertTrue(pathlib.Path(r_pr["result"]["dossier_path"]).exists())
            self.assertEqual(r_pr["state"]["scoreboard"]["active_leads"], 1)

            # Verify physics receipts collector returns 4 structured entries
            periastra_workforce.run_department(ops_dir, "05-delivery-ops", allow_network=False)
            periastra_workforce.run_employee(ops_dir, "micro-demo-generator", allow_network=False)
            receipts = periastra_workforce.collect_physics_receipts(ops_dir)
            self.assertEqual(len(receipts), 4)
            self.assertTrue(all(p["verified"] for p in receipts))

    def test_llm_router_secret_isolation_failover_and_style_self_correction(self):
        from unittest import mock
        import periastra_llm

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)

            # Save secrets via API and assert ZERO raw secrets leak into os_state.json
            c_cfg, r_cfg = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/llm-config",
                {"GEMINI_API_KEY": "secret-gemini-12345", "GROQ_API_KEY": "secret-groq-67890", "CALCOM_URL": "https://cal.com/swapnil/15min"},
            )
            self.assertEqual(c_cfg, 200)
            self.assertTrue(r_cfg["state"]["llm"]["llm_ready"])
            state_json = json.dumps(r_cfg["state"])
            self.assertNotIn("secret-gemini-12345", state_json)
            self.assertNotIn("secret-groq-67890", state_json)

            # Verify automatic failover (Gemini fails -> Groq succeeds) AND style-gate auto-rewrite
            calls = []

            def fake_groq(url, key, sp, up, model, max_tokens, extra_headers=None, **kwargs):
                calls.append(up)
                if len(calls) == 1:
                    return "This revolutionary solution will unlock seamless results!"
                return "Coupled Darcy-Brinkman CHT verification completed with max relative error 1.27e-08."

            with mock.patch.object(periastra_llm, "_call_gemini", side_effect=RuntimeError("429 quota")), \
                 mock.patch.object(periastra_llm, "_call_openai_compat", side_effect=fake_groq):
                res = periastra_llm.generate_text(ops_dir, "peer-note-drafter", "sys", "draft note", enforce_style_gate=True)
                self.assertIsNotNone(res)
                self.assertEqual(res["provider"], "groq")
                self.assertEqual(res["style_retries"], 1)
                self.assertEqual(res["style_violations"], [])
                tel = periastra_llm.get_llm_telemetry(ops_dir)
                self.assertEqual(tel["ok_calls"], 1)
                self.assertGreaterEqual(tel["total_calls"], 2)

    def test_v2_plain_text_sanitizer_signature_lock_crm_and_gmail_draft_api(self):
        from unittest import mock
        import ops_workflow
        import periastra_llm

        raw = "Check max $|\\nabla \\cdot \\mathbf{u}|_\\infty = 9.77 \\times 10^{-15}$ and error $< 10^{-5}$."
        self.assertTrue(any("LaTeX" in v for v in ops_workflow.lint_text(raw)))
        clean = ops_workflow.sanitize_plain_text(raw)
        self.assertNotIn("$", clean)
        self.assertNotIn("\\nabla", clean)
        self.assertNotIn("\\times", clean)
        self.assertEqual(ops_workflow.lint_text(clean), [])

        wrong_sig = (
            "Hello Dr. Merlo,\n\n"
            "Short note on your CHT adjoint workflow.\n\n"
            "Best regards,\n"
            "Swapnil Kumar Singh\n"
            "Principal Technical GTM & Engineering Strategist"
        )
        locked = periastra_llm._attach_locked_signature(wrong_sig)
        self.assertNotIn("GTM", locked)
        self.assertIn(ops_workflow.LOCKED_EMAIL_SIGNATURE, locked)
        self.assertIn("https://www.swapnilsingh.co.in", locked)

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            opp = ops_workflow.add_opportunity(
                ops_dir,
                "Gmail:Reply",
                "Re: OpenFOAM CHT adjoint collaboration",
                "Direct reply discussing coupled conjugate heat transfer verification.",
                org="Proxima Fusion",
                url="https://mail.google.com/mail/u/0/#inbox/abc123",
                contact_name="Andrea Merlo",
                contact_email="amerlo@proximafusion.com",
                subject="Re: OpenFOAM CHT adjoint collaboration",
                gmail_message_id="abc123",
                est_value_eur=14000,
                opportunity_kind="consulting",
            )
            # Test /api/crm-update
            c_u, r_u = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/crm-update",
                {"id": opp["id"], "crm_stage": "proposal_sow", "est_value_eur": 18000},
            )
            self.assertEqual(c_u, 200)
            # Honest weighted pipeline_eur reflects 50% proposal_sow probability (+ signed backlog/interviews), never raw unweighted fantasy
            self.assertGreater(r_u["state"]["scoreboard"]["pipeline_eur"], 9000)
            self.assertLess(r_u["state"]["scoreboard"]["pipeline_eur"], 18000)

            # Test /api/gmail-draft (mocked to avoid touching live Gmail during unit test)
            fake_draft = {
                "ok": True,
                "mode": "gmail_plugin_draft",
                "draft_id": "r-987654",
                "to": "amerlo@proximafusion.com",
                "subject": "Re: OpenFOAM CHT adjoint collaboration",
                "outbox_path": str(ops_dir / "outbox" / "draft.txt"),
            }
            with mock.patch.object(periastra_llm, "create_real_gmail_draft", return_value=fake_draft):
                c_g, r_g = periastra_os.dispatch_api_post(
                    ops_dir,
                    "/api/gmail-draft",
                    {"id": opp["id"], "to_email": "amerlo@proximafusion.com", "subject": "Re: OpenFOAM CHT adjoint collaboration", "body": "Hello Andrea,\n\nHappy to share our adjoint CHT verification brief."},
                )
            self.assertEqual(c_g, 200)
            self.assertEqual(r_g["result"]["draft_id"], "r-987654")
            self.assertEqual(r_g["state"]["scoreboard"]["gmail_drafts_count"], 1)

    def test_real_engines_langgraph_trace_contacts_and_scheduler_apis(self):
        import ops_workflow
        import periastra_engines

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            opp = ops_workflow.add_opportunity(
                ops_dir,
                "arXiv:Author",
                "Solenoidal Neural Operators for Stellarator MHD",
                "Divergence-free operator networks for fusion magnetic fields.",
                org="arXiv Research",
                url="https://arxiv.org/abs/2601.00001",
                contact_name="Dr. Fusion",
                opportunity_kind="research_collab",
            )
            c_dr, r_dr = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/deep-research",
                {"id": opp["id"], "tone": "short", "allow_network": False},
            )
            self.assertEqual(c_dr, 200)
            self.assertTrue(r_dr["ok"])
            self.assertGreaterEqual(r_dr["result"]["critic_score"], 8)
            self.assertEqual(r_dr["result"]["style_violations"], [])
            self.assertIn(ops_workflow.LOCKED_EMAIL_SIGNATURE, r_dr["result"]["body"])
            trace = periastra_engines.get_latest_trace(ops_dir, opp["id"])
            self.assertIsNotNone(trace)
            self.assertGreaterEqual(len(trace["trace"]["nodes"]), 5)

            c_dc, r_dc = periastra_os.dispatch_api_post(ops_dir, "/api/discover-contacts", {"allow_network": False})
            self.assertEqual(c_dc, 200)
            self.assertTrue(r_dc["ok"])

            c_on, r_on = periastra_os.dispatch_api_post(ops_dir, "/api/scheduler-toggle", {"enabled": True})
            self.assertEqual(c_on, 200)
            self.assertTrue(r_on["result"]["enabled"])
            c_off, r_off = periastra_os.dispatch_api_post(ops_dir, "/api/scheduler-toggle", {"enabled": False})
            self.assertEqual(c_off, 200)
            self.assertFalse(r_off["result"]["enabled"])

            # Verify v4 sqlite-vec portfolio RAG memory + 1-page PoV SOW generator + follow-up cadence APIs
            c_mem, r_mem = periastra_os.dispatch_api_post(ops_dir, "/api/index-memory", {"allow_network": False})
            self.assertEqual(c_mem, 200)
            self.assertGreaterEqual(r_mem["result"]["total_docs"], 5)

            c_pov, r_pov = periastra_os.dispatch_api_post(ops_dir, "/api/generate-pov", {"id": opp["id"], "allow_network": False})
            self.assertEqual(c_pov, 200)
            self.assertTrue(pathlib.Path(r_pov["result"]["pov_path"]).exists())
            self.assertIn("/sows/pov_", r_pov["result"]["pov_url"])

            c_pol, r_pol = periastra_os.dispatch_api_post(ops_dir, "/api/poll-replies", {})
            self.assertEqual(c_pol, 200)
            self.assertIn("followups", r_pol["result"])

    def test_quantitative_finance_ledger_italy_tax_and_5yr_monte_carlo(self):
        import periastra_finance

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            snap = periastra_finance.build_finance_snapshot(ops_dir)
            self.assertEqual(len(snap["monthly_projection"]), 12)
            self.assertEqual(len(snap["five_year_projection"]), 5)
            self.assertEqual(snap["summary"]["monte_carlo_paths"], 1000)
            self.assertGreater(snap["summary"]["dec_confirmed_usd"], 1000.0)
            self.assertGreater(snap["summary"]["npv_p50_usd"], 100000.0)
            # Mercor must be explicitly dropped with zero weight
            mercor = next(p for p in snap["projects"] if p["slug"] == "mercor-dropped")
            self.assertEqual(mercor["status"], "dropped")
            self.assertEqual(mercor["probability"], 0.0)
            # Verify P10 <= P50 <= P90 ordering on every Monte Carlo year
            for row in snap["five_year_projection"]:
                self.assertLessEqual(row["p10_gross_usd"], row["p50_gross_usd"])
                self.assertLessEqual(row["p50_gross_usd"], row["p90_gross_usd"])

            # Verify /api/finance-payout and /api/finance-settings dynamically update projections
            c_p, r_p = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/finance-payout",
                {"project_slug": "micro1-physics-tasks", "payout_date": "2026-12-15", "gross_usd": 440.0, "description": "micro1 Task #3 Approved"},
            )
            self.assertEqual(c_p, 200)
            self.assertGreater(r_p["state"]["finance"]["summary"]["dec_confirmed_usd"], snap["summary"]["dec_confirmed_usd"])

            c_s, r_s = periastra_os.dispatch_api_post(ops_dir, "/api/finance-settings", {"micro1_tasks_per_week": 3.0})
            self.assertEqual(c_s, 200)
            self.assertGreater(r_s["state"]["finance"]["summary"]["yr1_gross_usd"], snap["summary"]["yr1_gross_usd"])

    def test_three_wave_radar_and_thrice_daily_digest(self):
        import datetime as dt
        import ops_workflow
        import periastra_digest
        import periastra_radars

        self.assertEqual(periastra_radars.detect_current_wave(dt.datetime(2026, 12, 15, 9, 0)), 1)
        self.assertEqual(periastra_radars.detect_current_wave(dt.datetime(2026, 12, 15, 14, 0)), 2)
        self.assertEqual(periastra_radars.detect_current_wave(dt.datetime(2026, 12, 15, 19, 0)), 3)

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ops_workflow.ingest_opportunity_if_new(
                ops_dir, "Gmail:Reply", "Re: Coupled MHD Adjoint", "Thermal MHD adjoint follow-up",
                org="CFS", url="https://mail.google.com/mail/u/0/#inbox/abc123",
                contact_email="lead@cfs.energy", opportunity_kind="direct_client", min_score=30,
            )
            ops_workflow.ingest_opportunity_if_new(
                ops_dir, "Freelancer:CFD", "OpenFOAM Cold Plate CFD Thermal Simulation",
                "Active paid Freelancer.com project (USD 500-1500 fixed). Need OpenFOAM CHT cold plate simulation.",
                org="Freelancer.com Client (USD 500-1500)", url="https://www.freelancer.com/projects/cfd/openfoam-123",
                opportunity_kind="freelance", min_score=30,
            )
            ops_workflow.ingest_opportunity_if_new(
                ops_dir, "Ashby:beyondmath", "Remote Computational Physics & PyTorch ML Engineer",
                "BeyondMath startup role (Remote, Europe). Scientific ML, PDE surrogate modeling, and CUDA simulation.",
                org="BeyondMath", url="https://jobs.ashbyhq.com/beyondmath/999",
                opportunity_kind="startup_contract", min_score=30,
            )
            ops_workflow.ingest_opportunity_if_new(
                ops_dir, "WWR:Remote", "Senior Python & Machine Learning Engineer (Remote Worldwide)",
                "WeWorkRemotely (Anywhere, Contract). Python PyTorch scientific modeling and optimization.",
                org="SimLab", url="https://weworkremotely.com/remote-jobs/999",
                opportunity_kind="remote_board", min_score=30,
            )
            # Academic arXiv papers must NEVER appear in the v6 freelance/startup dispatch
            ops_workflow.ingest_opportunity_if_new(
                ops_dir, "arXiv:Author", "Some Academic arXiv Preprint on Physics",
                "Pure academic preprint on cosmology and neural operators.",
                org="arXiv Lab", url="https://arxiv.org/abs/2612.99999",
                opportunity_kind="research_lab", min_score=30,
            )

            w_off = periastra_radars.run_wave(ops_dir, wave="1", allow_network=False)
            self.assertTrue(w_off["ok"])
            self.assertEqual(w_off["wave"], 1)

            dig = periastra_digest.generate_short_executive_digest(
                ops_dir, sync_gmail=False, run_sweep=False, wave="1", run_radar=False
            )
            self.assertTrue(dig["ok"])
            self.assertIn("Wave 1", dig["subject"])
            self.assertIn("3A. Warm Client Replies", dig["report"])
            self.assertIn("3B. Live Paid Freelance Projects", dig["report"])
            self.assertIn("3C. Live Startup Remote & Contract Roles", dig["report"])
            self.assertIn("3D. Global Remote & European Contract Job Boards", dig["report"])
            self.assertNotIn("Some Academic arXiv Preprint", dig["report"])
            self.assertEqual(dig["counts"]["direct_client"], 1)
            self.assertEqual(dig["counts"]["freelance"], 1)
            self.assertEqual(dig["counts"]["startup_contract"], 1)
            self.assertEqual(dig["counts"]["remote_board"], 1)
            self.assertTrue(pathlib.Path(dig["latest_subject_path"]).exists())

    def test_autonomous_tool_calling_agents_and_api_routes(self):
        import ops_workflow
        import periastra_agents

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            opp = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Freelancer:CFD",
                "Thermal FEA/CFD Cooling Optimization",
                "Active paid Freelancer.com project (USD 50/hr). Electronic enclosure cooling CHT simulation.",
                org="Freelancer Client",
                url="https://www.freelancer.com/projects/fea/thermal-test-123",
                opportunity_kind="freelance",
                min_score=30,
            )
            self.assertIsNotNone(opp)

            # Verify style-violation self-correction feedback on stage_tailored_application
            bad_stage = periastra_agents.execute_tool(
                ops_dir,
                "stage_tailored_application",
                {
                    "opp_id": opp["id"],
                    "subject": "Revolutionary CFD Offer!",
                    "proposal_body": "Hello! I offer a revolutionary cutting-edge simulation service for your enclosure!",
                },
                allow_network=False,
            )
            self.assertFalse(bad_stage["ok"])
            self.assertTrue(bad_stage.get("needs_fix"))
            self.assertGreaterEqual(len(bad_stage.get("violations") or []), 2)

            # Clean proposal passes with 0 violations and never auto-sends
            good_stage = periastra_agents.execute_tool(
                ops_dir,
                "stage_tailored_application",
                {
                    "opp_id": opp["id"],
                    "subject": "Thermal CHT cooling verification — technical note",
                    "proposal_body": "Hello, I reviewed your enclosure cooling brief. I model coupled conjugate heat transfer in OpenFOAM and verify mesh independence with ASME GCI. A directly relevant reference is https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html. Happy to scope a short verification sprint under mutual NDA.",
                },
                allow_network=False,
            )
            self.assertTrue(good_stage["ok"])
            self.assertEqual(good_stage["style_violations"], 0)
            self.assertFalse(good_stage["auto_sent"])

            # Verify live physics micro-proof tool & API routes
            mp = periastra_agents.execute_tool(ops_dir, "run_physics_micro_proof", {"engine": "adjoint-cht"}, allow_network=False)
            self.assertTrue(mp["ok"])
            self.assertIn("periastra-adjoint-cht", mp["summary"])

            c_ceo, r_ceo = periastra_os.dispatch_api_post(
                ops_dir, "/api/autonomous-ceo", {"mission": "Check pipeline and finance", "allow_network": False}
            )
            self.assertEqual(c_ceo, 200)
            self.assertTrue(r_ceo["ok"])
            self.assertGreaterEqual(r_ceo["result"]["steps_count"], 2)

            c_bid, r_bid = periastra_os.dispatch_api_post(
                ops_dir, "/api/autonomous-bid", {"id": opp["id"], "allow_network": False}
            )
            self.assertEqual(c_bid, 200)
            self.assertTrue(r_bid["ok"])
            self.assertGreaterEqual(len(r_bid["state"]["autonomous_runs"]), 2)

    def test_daily_refresh_tombstone_pruning_and_send_email_api(self):
        import sqlite3
        import ops_workflow
        import periastra_gmail
        import periastra_radars

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)

            # 1. Ingest 3 opportunities: one to delete forever, one stale (>10d), one warm Gmail reply
            opp_del = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Freelancer:CFD",
                "OpenFOAM Enclosure Cooling Project",
                "Need thermal CFD simulation. Contact: hiring@cooltest-example.com",
                org="CoolTest",
                url="https://www.freelancer.com/projects/cfd/cooltest-1",
                opportunity_kind="freelance",
                min_score=30,
            )
            opp_stale = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Ashby:physicsx",
                "Remote Physics ML Engineer",
                "PhysicsX remote scientific ML role for PDE surrogates.",
                org="PhysicsX",
                url="https://jobs.ashbyhq.com/physicsx/stale-99",
                opportunity_kind="startup_contract",
                min_score=30,
            )
            opp_warm = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Gmail:Reply",
                "Re: Adjoint CHT Milestone Scoping",
                "Warm reply from client ready for SOW.",
                org="Singularity",
                url="https://mail.google.com/mail/u/0/#inbox/warm777",
                contact_email="client@singularity-test.example",
                opportunity_kind="direct_client",
                min_score=30,
            )
            self.assertIsNotNone(opp_del)
            self.assertIsNotNone(opp_stale)
            self.assertIsNotNone(opp_warm)

            # Inline email discovery without network extracts hiring@cooltest-example.com
            c_fe, r_fe = periastra_os.dispatch_api_post(
                ops_dir, "/api/find-email", {"id": opp_del["id"], "allow_network": False}
            )
            self.assertEqual(c_fe, 200)
            self.assertEqual(r_fe["result"]["found"], 1)
            self.assertEqual(r_fe["result"]["details"][0]["email"], "hiring@cooltest-example.com")

            # Send-email strictly blocks without confirm=True
            c_nc, r_nc = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/send-email",
                {"id": opp_warm["id"], "to_email": "client@singularity-test.example", "subject": "Re: SOW", "body": "Hello, ready for a 15h/week sprint."},
            )
            self.assertEqual(c_nc, 400)
            self.assertFalse(r_nc["ok"])

            # Send-email blocks >20h/week Italy visa violation
            c_v, r_v = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/send-email",
                {
                    "id": opp_warm["id"],
                    "to_email": "client@singularity-test.example",
                    "subject": "Re: SOW",
                    "body": "Hello, I can commit 35 hours per week right away.",
                    "confirm": True,
                },
            )
            self.assertEqual(c_v, 400)
            self.assertFalse(r_v["ok"])

            # Valid confirmed send without GMAIL_APP_PASSWORD returns 1-click prefilled Gmail compose URL and marks sent
            c_ok, r_ok = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/send-email",
                {
                    "id": opp_warm["id"],
                    "to_email": "client@singularity-test.example",
                    "subject": "Re: Adjoint CHT Milestone Scoping",
                    "body": "Hello, happy to deliver Milestone 1 within 15 hours per week under mutual NDA.",
                    "confirm": True,
                },
            )
            self.assertEqual(c_ok, 200)
            self.assertEqual(r_ok["result"]["mode"], "gmail_web_compose")
            self.assertIn("mail.google.com/mail/?view=cm", r_ok["result"]["gmail_compose_url"])
            self.assertIn("gmail_status", r_ok["state"])

            # Delete permanently tombstones opp_del so re-ingesting identical URL/title returns None
            c_d, r_d = periastra_os.dispatch_api_post(
                ops_dir, "/api/delete-opportunity", {"id": opp_del["id"], "reason": "deleted_by_user"}
            )
            self.assertEqual(c_d, 200)
            self.assertTrue(r_d["result"]["tombstoned"])
            re_added = ops_workflow.ingest_opportunity_if_new(
                ops_dir,
                "Freelancer:CFD",
                "OpenFOAM Enclosure Cooling Project",
                "Duplicate re-scan after user deletion.",
                org="CoolTest",
                url="https://www.freelancer.com/projects/cfd/cooltest-1",
                opportunity_kind="freelance",
                min_score=30,
            )
            self.assertIsNone(re_added)

            # Backdate opp_stale to 12 days ago and run Daily Refresh Protocol -> prunes stale lead
            con = sqlite3.connect(ops_dir / "pipeline.db")
            try:
                con.execute(
                    "UPDATE opportunities SET created_at = '2026-01-01T00:00:00' WHERE id = ?",
                    (opp_stale["id"],),
                )
                con.commit()
            finally:
                con.close()
            c_dr, r_dr = periastra_os.dispatch_api_post(
                ops_dir, "/api/daily-refresh", {"wave": "1", "allow_network": False, "max_age_days": 7}
            )
            self.assertEqual(c_dr, 200)
            self.assertGreaterEqual(r_dr["result"]["pruned"]["pruned_stale"], 1)
            # Confirm warm sent URL helper builds clean URL
            url_check = periastra_gmail.build_gmail_web_compose_url("a@b.com", "Test Subject", "Body line")
            self.assertIn("to=a%40b.com", url_check)

    def test_robustness_guards_app_password_noise_finance_and_net_diag(self):
        import ops_workflow
        import periastra_finance
        import periastra_gmail
        import periastra_radars
        import periastra_workforce

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)

            # 1. Invalid 13-char password rejected before saving or authenticating
            self.assertFalse(periastra_gmail.is_valid_app_password("not16chars!@#"))
            self.assertTrue(periastra_gmail.is_valid_app_password("abcd efgh ijkl mnop"))
            c_bad, r_bad = periastra_os.dispatch_api_post(
                ops_dir, "/api/gmail-connect", {"address": "swapnilsingh.ph@gmail.com", "app_password": "short_pw_123!"}
            )
            self.assertEqual(c_bad, 400)
            self.assertIn("16 alphanumeric", r_bad["error"])

            # 2. Self-dispatches and Mercor never classified as client replies or ingested
            self.assertEqual(
                periastra_workforce._classify_email(
                    {"from": "Swapnil Singh <swapnilsingh.ph@gmail.com>", "subject": "Periastra 09:00 Dispatch — Wave 1 Freelance & Contractor Gigs", "snippet": ""}
                ),
                "noise_or_promo",
            )
            self.assertEqual(
                periastra_workforce._classify_email(
                    {"from": "Mercor Team <hello@mercor.com>", "subject": "New contract role", "snippet": ""}
                ),
                "noise_or_promo",
            )
            self.assertIsNone(
                ops_workflow.ingest_opportunity_if_new(
                    ops_dir, "Gmail:Reply", "Periastra 14:00 Dispatch — Wave 2", "Self email", org="Gmail", contact_email="swapnilsingh.ph@gmail.com", min_score=10
                )
            )
            self.assertIsNone(
                ops_workflow.ingest_opportunity_if_new(
                    ops_dir, "Greenhouse:nebius", "Senior Product Manager - Inference Platform", "PM role remote Europe", org="Nebius", url="https://nebius.example/pm", min_score=10
                )
            )
            self.assertFalse(periastra_radars._is_remote_or_eu_eligible("Asia Only", "Remote AI Engineer (India)", is_remote_flag=False))

            # 3. Finance deduplicates multiple SENT roles at the same org and excludes micro1/singularity double-counting
            sent_ids = []
            for idx in range(4):
                o_b = ops_workflow.add_opportunity(
                    ops_dir, "Ashby:baseten", f"Post-Training Researcher #{idx}", "Remote RLVR physics role", org="Baseten", url=f"https://baseten.example/{idx}", contact_email="lead@baseten.co", est_value_eur=8500
                )
                sent_ids.append(o_b["id"])
            o_m = ops_workflow.add_opportunity(
                ops_dir, "Himalayas:Contractor", "Physics Expert [Contractor]", "micro1 remote contractor", org="micro1", url="https://micro1.example/1", contact_email="careers@micro1.ai", est_value_eur=4800
            )
            sent_ids.append(o_m["id"])
            c_upd = ops_workflow.init_db(ops_dir)
            c_upd.executemany("UPDATE opportunities SET crm_stage = 'sent' WHERE id = ?", [(i,) for i in sent_ids])
            c_upd.commit()
            c_upd.close()
            fin = periastra_finance.build_finance_snapshot(ops_dir)
            orgs = [x["org"] for x in fin["crm_pipeline"]]
            self.assertEqual(orgs.count("Baseten"), 1)
            self.assertNotIn("micro1", orgs)

            # 4. Network diagnostic tracker flags blocked networks accurately
            periastra_radars._reset_net_diag()
            periastra_radars._record_net(False, "HTTP 403 (sandbox)")
            periastra_radars._record_net(False, "getaddrinfo failed")
            diag = periastra_radars._snapshot_net_diag()
            self.assertTrue(diag["network_blocked"])
            self.assertEqual(diag["failed"], 2)

    def test_six_real_cloud_agents_notifications_and_repo_export(self):
        import export_cloud_repo
        import ops_workflow
        import periastra_cloud_agents
        import periastra_cloud_runner
        import periastra_notify

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp) / "ops"
            export_dir = pathlib.Path(tmp) / "exported_cloud_repo"
            periastra_os.bootstrap_skilltree(ops_dir)
            # Plant a dummy secrets file to prove export_private_cloud_repo NEVER copies secrets
            (ops_dir / "secrets.json").write_text('{"GEMINI_API_KEY": "secret-do-not-export"}\n', encoding="utf-8")

            opp = ops_workflow.add_opportunity(
                ops_dir,
                "Ashby:proxima-fusion",
                "Senior Computational Physicist, Stellarator Optimization",
                "Proxima Fusion stellarator MHD optimization remote EU role.",
                org="Proxima Fusion",
                url="https://jobs.ashbyhq.com/proxima-fusion/test-1",
                contact_email="amerlo@proximafusion.com",
                est_value_eur=12000,
            )

            # 1. Technical teardown + adversarial critic checks
            td = periastra_cloud_agents.execute_cloud_tool(
                ops_dir,
                "save_technical_teardown",
                {
                    "opp_id": opp["id"],
                    "bottleneck": "Solenoidal current constraint drift in coil optimization surrogates.",
                    "matched_proof_url": "https://www.swapnilsingh.co.in/lawbench.html",
                    "measured_receipt": "max discrete divergence 9.77e-15",
                    "scoping_questions": ["Which equilibrium code generates your training equilibria?"],
                },
                allow_network=False,
            )
            self.assertTrue(td["ok"])
            self.assertTrue(pathlib.Path(td["teardown_path"]).exists())

            bad_crit = periastra_cloud_agents.execute_cloud_tool(
                ops_dir,
                "adversarial_critic_check",
                {
                    "opp_id": opp["id"],
                    "subject": "Application",
                    "body": "Hello, I am writing to apply for your job posting and can work 40 hours per week on it.",
                },
                allow_network=False,
            )
            self.assertFalse(bad_crit["ok"])
            self.assertLess(bad_crit["score"], 8)

            good_crit = periastra_cloud_agents.execute_cloud_tool(
                ops_dir,
                "adversarial_critic_check",
                {
                    "opp_id": opp["id"],
                    "subject": "Solenoidal coil surrogate divergence — technical note",
                    "body": (
                        "Hi Andrea, reviewing your stellarator coil surrogate work, standard unconstrained neural operators accumulate magnetic divergence across iterations. "
                        "In Periastra Guard (https://www.swapnilsingh.co.in/lawbench.html), our double-precision curl projection enforces 9.77e-15 max discrete divergence across 646 FVM runs. "
                        "Happy to scope a 2-week feasibility sprint under mutual NDA within 15 hours per week from Florence (CET). Would a 15-minute technical call Tuesday work?"
                    ),
                },
                allow_network=False,
            )
            self.assertTrue(good_crit["ok"])
            self.assertGreaterEqual(good_crit["score"], 8)

            # 2. Full 6-agent pipeline via /api/run-six-agents and cloud runner
            c_six, r_six = periastra_os.dispatch_api_post(
                ops_dir, "/api/run-six-agents", {"wave": "1", "top_n": 1, "allow_network": False}
            )
            self.assertEqual(c_six, 200)
            self.assertEqual(r_six["result"]["agents_run"], 6)
            self.assertTrue(pathlib.Path(r_six["result"]["brief_path"]).exists())

            cyc = periastra_cloud_runner.run_cloud_cycle(ops_dir, wave="1", top_n=1, allow_network=False, notify=False)
            self.assertTrue(cyc["ok"])
            self.assertEqual(cyc["six_agents"]["agents_run"], 6)

            # 3. Telegram HTML formatter & chunking
            tg_html = periastra_notify._markdown_to_telegram_html("## Top Lead\n- **[82/100]** [Apply](https://example.com)")
            self.assertIn('<a href="https://example.com">Apply</a>', tg_html)
            self.assertIn("<b>Top Lead</b>", tg_html)
            self.assertGreaterEqual(len(periastra_notify._split_chunks("line\n" * 1000, max_len=500)), 2)

            # 4. Private GitHub Actions cloud repo export excludes secrets.json strictly
            exp = export_cloud_repo.export_private_cloud_repo(ops_dir=ops_dir, target_dir=export_dir)
            self.assertTrue(exp["ok"])
            self.assertTrue(exp["secrets_excluded"])
            self.assertFalse((export_dir / "ops" / "secrets.json").exists())
            self.assertTrue((export_dir / ".github" / "workflows" / "periastra-cloud-agents.yml").exists())
            self.assertTrue((export_dir / "tools" / "periastra_cloud_runner.py").exists())
            self.assertEqual(len(exp.get("copied_engines") or []), 4)
            self.assertTrue((export_dir / "periastra-rlvr").is_dir())
            self.assertTrue((export_dir / "periastra-guard").is_dir())
            self.assertTrue((export_dir / "periastra-coolops").is_dir())
            self.assertTrue((export_dir / "periastra-adjoint-cht").is_dir())

    def test_verified_knowledge_4track_matching_and_live_4_engines(self):
        import ops_workflow
        import periastra_agents
        import periastra_cloud_agents
        import periastra_knowledge
        import periastra_radars

        # 1. Every single proof URL in VERIFIED_PROOF_CATALOG exists on disk (zero 404s)
        chk = periastra_knowledge.verify_catalog_urls()
        self.assertTrue(chk["ok"], f"Missing proof pages: {chk['missing']}")
        self.assertGreaterEqual(chk["count"], 15)

        # 2. Exact domain-accurate proof matching across all 4 tracks
        cases = [
            ("Ducted Propulsor Aeroacoustics (SST k-w + FW-H)", "Wind tunnel aeroacoustics", "Greenjets", "Gmail:Alert", "/projects/bio-inspired-aeroacoustics.html"),
            ("Plasma Edge Transport Physicist", "Stellarator optimization & MHD", "Proxima Fusion", "Ashby:proxima-fusion", "/fusion-mhd-ml.html"),
            ("Base Labs Research Scientist - RL Environments", "Post-training RLVR verifiers", "Baseten", "Ashby:baseten", "/rlvr.html"),
            ("Re: Co-author sought: closed cyclic cosmology (Stilling-Eversion Cycle)", "Cyclic cosmology bounce", "Singularity-Inc", "Gmail:Reply", "/projects/recollapse.html"),
            ("Direct Liquid Cooling CDU Digital Twin", "Modbus-TCP Redfish GB200 rack", "Submer", "Ashby:submer", "/coolops.html"),
            ("Cryogenic 18K Superconducting Cavity Thermal", "Dilution refrigerator helium Kapitza", "Bluefors", "Direct", "/quantum-cfd-ml.html"),
        ]
        for title, summary, org, src, expected_suffix in cases:
            m = periastra_knowledge.match_verified_proof(title, summary, org=org, source=src)
            self.assertTrue(
                m["proof_url"].endswith(expected_suffix),
                f"Expected {expected_suffix} for {org} / {title}, got {m['proof_url']}",
            )

        # 3. Strict physics/sim board filter blocks generic SaaS/grocery/Life-Sciences/Rails spam
        self.assertFalse(periastra_radars._matches_core_physics_sim("Enrollment Outreach Coordinator", "medical sales 1099"))
        self.assertFalse(periastra_radars._matches_core_physics_sim("AI Trainer (Life Sciences)", "biology clinical"))
        self.assertFalse(periastra_radars._matches_core_physics_sim("Engineering Manager (Ruby on Rails)", "web app"))
        self.assertFalse(periastra_radars._matches_core_physics_sim("Applied AI Engineer", "consent-based marketing"))
        self.assertTrue(periastra_radars._matches_core_physics_sim("Thermal FEA/CFD Cooling Optimization", "OpenFOAM conjugate heat transfer"))
        self.assertTrue(periastra_radars._matches_core_physics_sim("Base Labs Research Scientist - RL Environments", "GRPO verifiers"))

        # 4. Live execution of ALL 4 zero-dependency Periastra physics engines emits real SHA-256 receipts
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            for eng in ("rlvr", "guard", "coolops", "adjoint-cht"):
                res = periastra_agents.execute_tool(ops_dir, "run_physics_micro_proof", {"engine": eng}, allow_network=False)
                self.assertTrue(res["ok"], f"Live engine {eng} failed: {res}")
                self.assertTrue(res.get("live_verified"), f"Engine {eng} fell back instead of live execution: {res}")
                self.assertEqual(len(res.get("receipt_sha256") or ""), 16)

            # 5. Adversarial critic blocks 404 URLs, CoolOps dishonesty, and domain cross-contamination
            opp_fus = ops_workflow.add_opportunity(
                ops_dir,
                "Ashby:proxima-fusion",
                "Plasma Edge Transport Physicist",
                "Stellarator MHD optimization",
                org="Proxima Fusion",
                url="https://jobs.ashbyhq.com/proxima-fusion/crit-test",
            )
            cross_bad = periastra_cloud_agents.execute_cloud_tool(
                ops_dir,
                "adversarial_critic_check",
                {
                    "opp_id": opp_fus["id"],
                    "subject": "Stellarator note",
                    "body": "Hi Andrea, our periastra-rlvr achieved 0/950 red-team cheats at https://www.swapnilsingh.co.in/projects/periastra-rlvr.html and Periastra CoolOps works great in production. Happy to talk 15 minutes next week.",
                },
                allow_network=False,
            )
            self.assertFalse(cross_bad["ok"])
            joined_issues = " | ".join(cross_bad["issues"]).lower()
            self.assertIn("404", joined_issues)
            self.assertIn("coolops", joined_issues)
            self.assertIn("cross-contamination", joined_issues)

    def test_honest_4bucket_finance_hr_filter_and_rlvr_bench(self):
        import ops_workflow
        import periastra_finance
        import periastra_workforce
        import rlvr_llm_bench

        # 1. HR/internship redirects must NEVER be classified as warm client replies
        self.assertEqual(
            periastra_workforce._classify_email(
                {
                    "from": "Austin Carter <acarter@cfs.energy>",
                    "subject": "Re: Coupled 14.1 MeV DPA",
                    "snippet": "Hi Swapnil, I recommend that you apply for our internship using the following link: https://jobs.lever.co/cfsenergy/123",
                }
            ),
            "hr_redirect",
        )
        self.assertEqual(
            periastra_workforce._classify_email(
                {
                    "from": "Andrea Merlo <amerlo@proximafusion.com>",
                    "subject": "Re: Solenoidal GaugeCurl-FNO",
                    "snippet": "Hi Swapnil, Thanks for reaching out. See open roles that might be of interest for you: https://www.proximafusion.com/careers/open-positions",
                }
            ),
            "hr_redirect",
        )

        # 2. Honest 4-bucket finance: unsent leads & HR redirects MUST contribute $0.00 to outbound funnel!
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ops_workflow.add_opportunity(
                ops_dir,
                "Gmail:Reply",
                "Re: Solenoidal GaugeCurl-FNO",
                "Thanks for reaching out. See open roles that might be of interest for you: https://www.proximafusion.com/careers/open-positions",
                org="Proxima Fusion",
                contact_email="amerlo@proximafusion.com",
                est_value_eur=12000,
            )
            ops_workflow.add_opportunity(
                ops_dir,
                "Ashby:baseten",
                "Base Labs Research Scientist - RL Environments",
                "Unsent scraped listing.",
                org="Baseten",
                contact_email="careers@baseten.co",
                est_value_eur=8500,
            )
            snap = periastra_finance.build_finance_snapshot(ops_dir)
            bk = snap["buckets"]
            self.assertEqual(bk["bucket_4_empirical_outbound_funnel_usd"], 0.0)
            self.assertEqual(bk["hr_redirects_excluded"], 1)
            self.assertEqual(snap["summary"]["warm_gmail_replies"], 0)
            self.assertGreater(bk["bucket_1_confirmed_cash_usd"], 1000.0)
            self.assertGreater(bk["bucket_2_signed_backlog_usd"], 1000.0)
            self.assertLessEqual(bk["forecast_90d_bear_usd"], bk["forecast_90d_base_usd"])
            self.assertLessEqual(bk["forecast_90d_base_usd"], bk["forecast_90d_bull_usd"])
            self.assertGreater(bk["single_platform_concentration_pct"], 50.0)

            # 3. Engine 3 RLVR LLM Benchmark offline sanity check emits Markdown + SHA-256 receipt
            bench = rlvr_llm_bench.run_rlvr_llm_benchmark(ops_dir, difficulty=3, seeds=1, offline=True)
            self.assertTrue(bench["ok"])
            self.assertEqual(len(bench["receipt_sha256"]), 16)
            self.assertTrue(pathlib.Path(bench["md_path"]).exists())
            md_txt = pathlib.Path(bench["md_path"]).read_text(encoding="utf-8")
            self.assertIn("Private Uncontaminated Holdout Suites", md_txt)
            self.assertIn("100.0%", md_txt)

    def test_ceo_morning_desk_zero_noise_and_ready_packages(self):
        import ops_workflow
        import periastra_ceo_desk

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            ops_workflow.add_opportunity(
                ops_dir,
                "Freelancer:CFD",
                "Thermal FEA/CFD Cooling Optimization",
                "Need enclosure thermal CHT simulation at USD 50/hr.",
                org="Freelancer.com Client (USD 50-50/hr)",
                url="https://www.freelancer.com/projects/fea/Thermal-FEA-CFD-Cooling-Optimization",
                opportunity_kind="freelance",
                est_value_eur=1840,
            )
            ops_workflow.add_opportunity(
                ops_dir,
                "Ashby:baseten",
                "Base Labs Research Scientist - RL Environments",
                "Post-training RLVR verifiers.",
                org="Baseten",
                url="https://jobs.ashbyhq.com/baseten/1",
                contact_email="careers@baseten.co",
                est_value_eur=5500,
            )
            ops_workflow.add_opportunity(
                ops_dir,
                "Gmail:Reply",
                "Re: Solenoidal GaugeCurl-FNO",
                "Thanks for reaching out. See open roles that might be of interest for you: https://www.proximafusion.com/careers/open-positions",
                org="Proxima Fusion",
                contact_email="amerlo@proximafusion.com",
                est_value_eur=12000,
            )

            desk = periastra_ceo_desk.compile_ceo_morning_desk(ops_dir, max_moves=4, allow_network=False)
            self.assertTrue(pathlib.Path(desk["md_path"]).exists())
            self.assertGreaterEqual(len(desk["cash_on_table"]), 2)
            self.assertGreaterEqual(len(desk["ready_packages"]), 1)

            # HR redirect (Proxima Fusion) must NEVER appear in ready packages
            pkg_orgs = [p["org"] for p in desk["ready_packages"]]
            self.assertNotIn("Proxima Fusion", pkg_orgs)

            # Generic careers@ must NEVER appear as human_email or gmail_compose_url
            for p in desk["ready_packages"]:
                self.assertFalse(p["human_email"].startswith("careers@"))
                self.assertEqual(ops_workflow.lint_text(f"{p['subject']}\n{p['ready_message']}"), [])
                self.assertIn(ops_workflow.LOCKED_EMAIL_SIGNATURE, p["ready_message"])
                self.assertIn("https://www.swapnilsingh.co.in/", p["ready_message"])

            # Zero internal error chatter in CEO Markdown
            md = desk["markdown"].lower()
            self.assertNotIn("reached tool-call budget", md)
            self.assertNotIn("truncation", md)
            self.assertIn("real cash scoreboard", md)

    def test_cloud_agent_signoff_normalization_factual_guard_and_title_hygiene(self):
        import ops_workflow
        import periastra_agents
        import periastra_ceo_desk
        import periastra_cloud_agents

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            opp = ops_workflow.add_opportunity(
                ops_dir,
                "Himalayas:Contractor",
                "Copy of CFD & Aerodynamic Engineer (AI Training & Evaluation) [Contractor]",
                "Remote CFD contractor role.",
                org="Lifted",
                url="https://himalayas.app/jobs/cfd-test",
                est_value_eur=5000,
            )

            # 1. LLM-written trailing sign-off must NOT trigger false-positive truncation error
            staged = periastra_agents.execute_tool(
                ops_dir,
                "stage_tailored_application",
                {
                    "opp_id": opp["id"],
                    "subject": "CFD verification — technical note",
                    "proposal_body": (
                        "Hello,\n\nI reviewed your CFD brief and verify coupled CHT models in OpenFOAM with ASME GCI.\n"
                        "See https://www.swapnilsingh.co.in/projects/thermal-digital-twin.html for reference.\n\n"
                        "Best,\nSwapnil Kumar Singh"
                    ),
                },
                allow_network=False,
            )
            self.assertTrue(staged["ok"], f"Unexpected staging failure: {staged}")
            self.assertEqual(staged["style_violations"], 0)

            # Genuinely truncated mid-sentence prose MUST still be rejected
            trunc = periastra_agents.execute_tool(
                ops_dir,
                "stage_tailored_application",
                {
                    "opp_id": opp["id"],
                    "subject": "CFD verification — technical note",
                    "proposal_body": "Hello, I reviewed your CFD brief and would like to discuss how we can",
                },
                allow_network=False,
            )
            self.assertFalse(trunc["ok"])
            self.assertIn("proposal_body appears truncated mid-sentence", trunc.get("violations") or [])

            # 2. Agent 5 factual guard blocks IPT misexpansion & fabricated magnetic-field control claims
            bad_post = periastra_cloud_agents.execute_cloud_tool(
                ops_dir,
                "stage_authority_post",
                {
                    "channel": "linkedin",
                    "title": "RLVR magnetic-field control",
                    "body": "Over the past weeks I integrated periastra-rlvr into magnetic-field control with a five-gate physical information-preserving test (IPT) at https://www.swapnilsingh.co.in/rlvr.html.",
                },
                allow_network=False,
            )
            self.assertFalse(bad_post["ok"])
            self.assertTrue(bad_post.get("needs_fix"))
            joined_v = " ".join(bad_post.get("violations") or [])
            self.assertIn("Isomorphic Perturbation Tests", joined_v)
            self.assertIn("magnetic-field", joined_v)

            # 3. CEO Morning Desk strips "Copy of " prefix and never leaves unclosed "("
            import periastra_knowledge
            opp_row = {
                "org": "Lifted",
                "title": "Copy of CFD & Aerodynamic Engineer (AI Training & Evaluation) [Contractor]",
                "summary": "Remote CFD contractor role.",
                "source": "Himalayas:Contractor",
            }
            match = periastra_knowledge.match_verified_proof(opp_row["title"], opp_row["summary"], org=opp_row["org"], source=opp_row["source"])
            subj, _ = periastra_ceo_desk._build_guaranteed_clean_pitch(opp_row, match, receipt="")
            self.assertFalse(subj.lower().startswith("copy of"))
            self.assertEqual(subj.count("("), subj.count(")"))

            # 4. Academic professor replies never inflate commercial CRM Bucket 4, and On-site/hybrid is rejected
            import periastra_finance
            import periastra_radars
            import periastra_workforce

            self.assertEqual(
                periastra_workforce._classify_email(
                    {
                        "from": "prof.giovannimontani@gmail.com",
                        "subject": "Re: Confirmation of Today's Meeting Time",
                        "snippet": "Dear Swapnil, In the introduction you need to add also the recent paper.",
                    }
                ),
                "academic_or_research",
            )
            self.assertEqual(
                periastra_workforce._classify_email(
                    {
                        "from": "Singularity INC <stephon@singularity-inc.net>",
                        "subject": "Re: Co-author sought: closed cyclic cosmology (Stilling-Eversion Cycle)",
                        "snippet": "Hi Swapnil, ready for Stage 2 milestone.",
                    }
                ),
                "client_or_peer_reply",
            )
            self.assertFalse(
                periastra_radars._is_remote_or_eu_eligible(
                    "Amsterdam, Berlin, Ghent (EU) On-site/hybrid",
                    "Senior AI Engineer | Full-time | Amsterdam (EU) On-site/hybrid",
                    is_remote_flag=False,
                )
            )
            ops_workflow.add_opportunity(
                ops_dir,
                "Gmail:Reply",
                "Re: Confirmation of Today's Meeting Time",
                "Direct reply from prof.giovannimontani@gmail.com: In the introduction add the recent paper.",
                org="Gmail",
                url="https://mail.google.com/mail/u/0/#inbox/prof123",
                contact_email="prof.giovannimontani@gmail.com",
                est_value_eur=12000,
            )
            fin_check = periastra_finance.build_finance_snapshot(ops_dir)
            self.assertEqual(fin_check["buckets"]["bucket_4_empirical_outbound_funnel_usd"], 0.0)
            purged = ops_workflow.purge_stale_and_reviewed(ops_dir)
            self.assertGreaterEqual(purged["pruned_noise"], 1)

    def test_breakthrough_pillars_circuit_breaker_telegram_commands_and_followups(self):
        import json
        import ops_workflow
        import periastra_ceo_desk
        import periastra_cloud_runner
        import periastra_llm
        import periastra_notify

        # 1. LLM Provider Circuit Breaker trips after 2 consecutive 429 failures and resets cleanly
        periastra_llm.reset_provider_health()
        periastra_llm._record_provider_outcome("openrouter", False, 120, "HTTP Error 429: rate limit")
        self.assertFalse(periastra_llm._circuit_is_open("openrouter"))
        periastra_llm._record_provider_outcome("openrouter", False, 140, "HTTP Error 429: rate limit")
        self.assertTrue(periastra_llm._circuit_is_open("openrouter"))
        snap = periastra_llm.get_provider_health_snapshot()
        self.assertEqual(snap["openrouter"]["rate_limits"], 2)
        self.assertTrue(snap["openrouter"]["circuit_open"])
        periastra_llm._record_provider_outcome("openrouter", True, 90)
        self.assertFalse(periastra_llm._circuit_is_open("openrouter"))
        periastra_llm.reset_provider_health()

        # 2. Upgraded Telegram HTML converts fenced blocks to <pre>, inline backticks to <code>, and _italics_ to <i>
        tg_out = periastra_notify._markdown_to_telegram_html(
            "# Desk\n_Subtitle_\n- Cash: `$1,119`\n```text\nHello peer.\n```"
        )
        self.assertIn("<i>Subtitle</i>", tg_out)
        self.assertIn("<code>$1,119</code>", tg_out)
        self.assertIn("<pre>Hello peer.</pre>", tg_out)

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            o1 = ops_workflow.add_opportunity(
                ops_dir,
                "Trigger:PrimeIntellect-ai",
                "Engineering Release Wedge: Prime Intellect/prime",
                "Target startup engineering repo pushed 2026-12-16 (RLVR GRPO physics verifiers).",
                org="Prime Intellect",
                url="https://github.com/PrimeIntellect-ai/prime",
                contact_name="Alex Engineer",
                contact_email="alex@primeintellect.ai",
                est_value_eur=10000,
            )
            o2 = ops_workflow.add_opportunity(
                ops_dir,
                "Freelancer:CFD",
                "Thermal Enclosure CFD",
                "Paid CFD project.",
                org="ClientB",
                url="https://www.freelancer.com/projects/cfd/b1",
                est_value_eur=3500,
            )

            # 3. Two-way Telegram Commands: /status, /hours, /sent, /skip
            act_st, rep_st = periastra_notify._execute_single_telegram_command(ops_dir, "/status")
            self.assertEqual(act_st, "status")
            self.assertIn("Confirmed Cash", rep_st)

            act_hr, rep_hr = periastra_notify._execute_single_telegram_command(ops_dir, "/hours 4.5 micro1")
            self.assertEqual(act_hr, "hours")
            self.assertIn("4.50h", rep_hr)

            act_sent, rep_sent = periastra_notify._execute_single_telegram_command(ops_dir, f"/sent {o1['id']}")
            self.assertEqual(act_sent, "sent")
            self.assertIn("Day-4 bump scheduled", rep_sent)

            act_skip, rep_skip = periastra_notify._execute_single_telegram_command(ops_dir, f"/skip {o2['id']}")
            self.assertEqual(act_skip, "skip")
            self.assertIn("Permanently Tombstoned", rep_skip)

            # 4. Backdate Day-4 follow-up due date -> CEO Morning Desk auto-generates Follow-Up Bump
            meta_p = ops_dir / "contact_meta.json"
            meta = json.loads(meta_p.read_text("utf-8"))
            meta[str(o1["id"])]["followup_day4_due"] = "2020-01-01"
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")

            desk = periastra_ceo_desk.compile_ceo_morning_desk(ops_dir, max_moves=3, allow_network=False)
            self.assertEqual(len(desk["due_followups"]), 1)
            self.assertIn("Due Follow-Up Bumps", desk["markdown"])
            self.assertIn("Telegram Commands:", desk["markdown"])

            # 5. Signed cloud heartbeat written cleanly on cloud cycle
            cyc = periastra_cloud_runner.run_cloud_cycle(ops_dir, wave="1", top_n=1, allow_network=False, notify=False)
            self.assertTrue(cyc["ok"])
            hb_p = ops_dir / "last_cloud_heartbeat.json"
            self.assertTrue(hb_p.exists())
            hb = json.loads(hb_p.read_text("utf-8"))
            self.assertEqual(len(hb["receipt_sha256"]), 16)

    def test_seven_pillar_bots_scientist_planner_and_daily_live_treasury(self):
        import periastra_finance
        import periastra_notify

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)

            # 1. 7-Bot Pillar Routing Matrix
            matrix = periastra_notify.get_pillar_bot_matrix(ops_dir)
            self.assertEqual(len(matrix), 7)
            self.assertEqual([m["code"] for m in matrix], ["00", "01", "02", "03", "04", "05", "06"])

            # 2. Scientist Planner Telegram commands (/meet, /block, /study, /agenda)
            act_m, rep_m = periastra_notify._execute_single_telegram_command(ops_dir, "/meet 16:00 HBM4 thermal review")
            self.assertEqual(act_m, "meet")
            self.assertIn("16:00", rep_m)

            act_b, rep_b = periastra_notify._execute_single_telegram_command(ops_dir, "/block 09:00-11:30 Bianchi IX derivation")
            self.assertEqual(act_b, "block")
            self.assertIn("Bianchi IX", rep_b)

            act_s, rep_s = periastra_notify._execute_single_telegram_command(ops_dir, "/study Cosmology 88")
            self.assertEqual(act_s, "study")
            self.assertIn("88%", rep_s)

            act_a, rep_a = periastra_notify._execute_single_telegram_command(ops_dir, "/agenda")
            self.assertEqual(act_a, "agenda")
            self.assertIn("HBM4 thermal review", rep_a)

            # 3. Daily-Live Treasury Telegram commands (/paid, /task, /expense, /cash)
            act_p, rep_p = periastra_notify._execute_single_telegram_command(ops_dir, "/paid 12 Mercor bonus")
            self.assertEqual(act_p, "paid")
            self.assertIn("$12.00", rep_p)

            act_t, rep_t = periastra_notify._execute_single_telegram_command(ops_dir, "/task hard 1")
            self.assertEqual(act_t, "task")
            self.assertIn("Hard", rep_t)

            act_e, rep_e = periastra_notify._execute_single_telegram_command(ops_dir, "/expense 42 CloudGPU")
            self.assertEqual(act_e, "expense")
            self.assertIn("$42.00", rep_e)

            fin = periastra_finance.build_finance_snapshot(ops_dir)
            dp = fin["daily_pulse"]
            self.assertGreaterEqual(dp["today_delta_usd"], 1162.0)
            self.assertGreaterEqual(dp["expenses_mtd_usd"], 42.0)
            self.assertGreater(dp["dynamic_blended_task_usd"], 500.0)

            # 4. Live API endpoints (/api/scientist-planner & /api/finance-expense)
            c1, r1 = periastra_os.dispatch_api_post(ops_dir, "/api/scientist-planner", {"notes": "Adjoint check verified"})
            self.assertEqual(c1, 200)
            self.assertEqual(r1["result"]["notes"], "Adjoint check verified")
            c2, r2 = periastra_os.dispatch_api_post(ops_dir, "/api/finance-expense", {"amount_usd": 18, "category": "DNS", "notes": "Domain"})
            self.assertEqual(c2, 200)
            self.assertIn("scientist_planner", r2["state"])
            self.assertIn("pillar_bots", r2["state"])

    def test_exact_cron_dispatcher_and_workflow_lf_hygiene(self):
        import re
        import trigger_cloud_automations

        worker_js = (ROOT / "tools" / "periastra_cron_worker.js").read_text(encoding="utf-8")
        wrangler_toml = (ROOT / "tools" / "periastra_cron_wrangler.toml").read_text(encoding="utf-8")
        toml_crons = re.findall(r'"([^"\n]+)"', wrangler_toml.split("[triggers]", 1)[1])
        self.assertGreaterEqual(len(toml_crons), 1)
        self.assertLessEqual(len(toml_crons), 5, "Cloudflare Free Tier allows at most 5 cron triggers")
        self.assertIn("* * * * *", toml_crons)
        for expr in ("58 4 * * 1", "58 5 * * *", "17 6 * * *", "45 7 * * *", "13 13 * * *", "23 15 * * *", "58 17 * * *", "13 18 * * *", "29 5 * * 0"):
            self.assertIn(f"'{expr}'", worker_js, f"Cron {expr} missing from CRON_ROUTES in periastra_cron_worker.js")
        self.assertIn("export function matchesCron", worker_js)

        # All scheduled GitHub workflows must be pure Unix LF with zero UTF-8 BOM
        for wf in ("daily-research-and-products.yml", "daily-site-rd-upgrade.yml", "weekly-sync.yml"):
            raw = (ROOT / ".github" / "workflows" / wf).read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM found in {wf}")
            self.assertNotIn(b"\r\n", raw, f"CRLF found in {wf}")

        # Watchdog CLI pipeline definitions cover all 4 pipelines cleanly
        self.assertEqual(set(trigger_cloud_automations.PIPELINES.keys()), {"research", "rd", "cloud", "weekly"})
        res_no_tok = trigger_cloud_automations.dispatch_pipeline("cloud", "")
        self.assertFalse(res_no_tok["ok"])

    def test_scientist_daily_assistant_timetable_nlp_and_weekly_report(self):
        import datetime as _dt
        import periastra_notify
        import periastra_scientist_bot as sb

        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            today = sb._now_cet().date()
            today_day = sb.WEEKDAYS[today.weekday()]

            # 1. Natural-language weekly timetable feeding (no slash needed)
            a1, r1 = sb.handle_scientist_message(
                ops_dir, f"{today_day} 10:00-12:00 Quantum Field Theory at Polo Scientifico"
            )
            self.assertEqual(a1, "timetable")
            self.assertIn("Polo Scientifico", r1)

            # 2. Natural-language meeting scheduling overlapping the lecture -> triggers conflict detection
            a2, r2 = sb.handle_scientist_message(
                ops_dir, "Meeting today 11:00 with Prof. Rossi at Physics Dept"
            )
            self.assertEqual(a2, "meet")
            self.assertIn("11:00", r2)
            self.assertIn("Prof. Rossi", r2)

            # 3. Natural-language tomorrow meeting from email
            a3, r3 = sb.handle_scientist_message(
                ops_dir, "Meeting tomorrow 15:30 Thermal CFD sync on Google Meet"
            )
            self.assertEqual(a3, "meet")
            self.assertIn("15:30", r3)

            # 4. Natural-language productivity logging
            a4, r4 = sb.handle_scientist_message(
                ops_dir, "Done 3.5h derived Bianchi IX bounce stability"
            )
            self.assertEqual(a4, "done")
            self.assertIn("3.5h", r4)
            self.assertIn("Bianchi IX", r4)

            # 5. Chronological run-of-show merges timetable + meeting and flags overlap conflict
            state = sb.load_scientist_state(ops_dir)
            ros = sb.build_day_run_of_show(state, today)
            self.assertGreaterEqual(len(ros), 2)
            self.assertTrue(any(item.get("conflict") for item in ros))
            self.assertTrue(any("Polo Scientifico" in (item.get("location") or "") for item in ros))

            # 6. Morning 07:00 Executive Brief & Compelling Narrative Weekly Report
            brief = sb.compile_morning_executive_brief(ops_dir, target_date=today)
            self.assertIn("Productivity Pulse", brief["markdown"])
            self.assertIn("Run-of-Show", brief["markdown"])
            self.assertIn("Polo Scientifico", brief["markdown"])
            self.assertTrue(pathlib.Path(brief["md_path"]).exists())

            weekly = sb.compile_weekly_executive_report(ops_dir, ref_date=today)
            self.assertIn("3.5h", weekly["markdown"])
            self.assertIn("Next Week's Timetable Anchor", weekly["markdown"])
            self.assertGreaterEqual(weekly["metrics"]["week_outputs"], 1)
            self.assertTrue(pathlib.Path(weekly["md_path"]).exists())

            # 7. Dedicated Scientist Bot routes plain conversational text via periastra_notify
            act_conv, rep_conv = periastra_notify._execute_single_telegram_command(
                ops_dir, "/s Done 1.5h verified adjoint gradient"
            )
            self.assertEqual(act_conv, "done")
            self.assertIn("1.5h", rep_conv)

            # 8. Live API endpoints (/api/scientist-productivity & /api/scientist-weekly-report)
            c_p, r_p = periastra_os.dispatch_api_post(
                ops_dir,
                "/api/scientist-productivity",
                {"hours": 2.0, "output": "Published Kerr geodesic benchmark", "category": "research"},
            )
            self.assertEqual(c_p, 200)
            self.assertGreaterEqual(r_p["result"]["summary"]["today_hours"], 7.0)

            c_w, r_w = periastra_os.dispatch_api_post(ops_dir, "/api/scientist-weekly-report", {})
            self.assertEqual(c_w, 200)
            self.assertIn("Weekly Executive Report", r_w["result"]["markdown"])

            # 9. Clean template bulk-import workflow
            imp = sb.import_schedule_template(
                ops_dir,
                {
                    "weekly_timetable": {"Mon": [{"start": "09:30", "end": "11:30", "title": "Cosmology Lecture", "location": "Polo Scientifico", "category": "Campus"}]},
                    "meetings": [{"date": today.isoformat(), "time": "16:00", "title": "Supervisor Sync", "location": "Dept"}],
                    "time_blocks": [{"start": "13:00", "end": "15:00", "task": "Adjoint derivation", "category": "Research"}],
                },
                replace=True,
            )
            self.assertEqual(len(imp["weekly_timetable"]["Mon"]), 1)
            self.assertEqual(len(imp["meetings"]), 1)
            self.assertEqual(len(imp["time_blocks"]), 1)

            # 10. Hybrid Anchor + Atomic Token Budget (/token command + /api/scientist-token)
            act_tk, rep_tk = periastra_notify._execute_single_telegram_command(ops_dir, "/token principia Cosmology chapter 3")
            self.assertEqual(act_tk, "token")
            self.assertIn("Principia", rep_tk)
            c_tk, r_tk = periastra_os.dispatch_api_post(ops_dir, "/api/scientist-token", {"track_id": "horizon", "delta": 1})
            self.assertEqual(c_tk, 200)
            self.assertGreaterEqual(r_tk["result"]["rolling_quotas"]["tokens_done_today"], 2)

            # 11. Vanguard Evening Frontier Tech Sub-Pillar (Basics -> Advanced) + 1-tap Telegram callback
            import periastra_vanguard

            vrep = periastra_vanguard.compile_vanguard_evening_report(ops_dir, allow_network=False)
            self.assertIn("First Principles (Basics)", vrep["markdown"])
            self.assertIn("State-of-the-Art & Open Bottlenecks (Advanced)", vrep["markdown"])
            self.assertTrue(pathlib.Path(vrep["md_path"]).exists())

            act_cb, rep_cb = sb.handle_scientist_callback(ops_dir, "log:principia:0.5")
            self.assertEqual(act_cb, "callback_log")
            self.assertIn("+0.5h Logged", rep_cb)

            c_vr, r_vr = periastra_os.dispatch_api_post(ops_dir, "/api/vanguard-refresh", {"allow_network": False})
            self.assertEqual(c_vr, 200)
            self.assertIn("vanguard_daily", r_vr["state"])
            self.assertEqual(len(r_vr["state"]["vanguard_daily"].get("catalog") or []), 7)
            self.assertIn("equation", r_vr["state"]["vanguard_daily"])
            self.assertEqual(len(r_vr["state"]["vanguard_daily"].get("metrics") or []), 3)

            # 12. Regression guards: /token with custom hours, /priority, /vanguard preserving live news cache, weekly archive
            act_t2, rep_t2 = sb.handle_scientist_message(ops_dir, "/token principia 1.5 Quantum fields notes")
            self.assertEqual(act_t2, "token")
            self.assertIn("+1.5h Logged", rep_t2)

            act_pr, rep_pr = sb.handle_scientist_message(ops_dir, "/priority Written Exam Cosmology 2026-12-28")
            self.assertEqual(act_pr, "priority")
            self.assertIn("2026-12-28", rep_pr)

            # Seed today's cached live news in vanguard_daily.json and ensure /vanguard + cmd:vanguard DO NOT overwrite it
            vp = ops_dir / "vanguard_daily.json"
            vdata = json.loads(vp.read_text(encoding="utf-8"))
            vdata["news"] = [{"source": "arXiv", "date": today.isoformat(), "title": "Live Cached Breakthrough", "url": "https://arxiv.org/abs/9999.00001", "takeaway": "Kept intact."}]
            vdata["markdown"] = vdata["markdown"] + "\n- Live Cached Breakthrough"
            vp.write_text(json.dumps(vdata, indent=2), encoding="utf-8")

            act_vg, rep_vg = sb.handle_scientist_message(ops_dir, "/vanguard")
            self.assertEqual(act_vg, "vanguard")
            self.assertIn("Live Cached Breakthrough", rep_vg)

            act_vcb, rep_vcb = sb.handle_scientist_callback(ops_dir, "cmd:vanguard")
            self.assertEqual(act_vcb, "vanguard")
            self.assertIn("Live Cached Breakthrough", rep_vcb)
            self.assertEqual(len(json.loads(vp.read_text(encoding="utf-8"))["news"]), 1)

            # Weekly executive report archives meetings + closed priorities across the 7-day window
            st_arch = sb.load_scientist_state(ops_dir)
            st_arch["priorities"][0]["done"] = True
            st_arch["priorities"][0]["completed_on"] = today.isoformat()
            sb.save_scientist_state(ops_dir, st_arch)
            wk_arch = sb.compile_weekly_executive_report(ops_dir, ref_date=today)
            self.assertIn("Meetings & Schedule Logged This Week", wk_arch["markdown"])
            self.assertIn("Priorities Closed This Week", wk_arch["markdown"])

    def test_security_hardening_csrf_host_redaction_and_auth(self):
        import http.client
        import threading
        import periastra_notify

        # 1. Secret redaction scrubs bot tokens, API keys, Bearer headers, and query params
        dirty = (
            "HTTP 400 on https://api.telegram.org/bot9217022504:AAGJwei5ddV03-U5qtbMbfFj99IYBf5D2jU/sendMessage "
            "with Bearer ghp_1234567890abcdefghijklmno and ?key=AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz123"
        )
        red = periastra_notify.redact_secrets(dirty)
        self.assertNotIn("9217022504", red)
        self.assertNotIn("AAGJwei5", red)
        self.assertNotIn("ghp_12345", red)
        self.assertNotIn("AIzaSy", red)
        self.assertIn("bot[REDACTED]", red)

        # 2. Strict private-chat + sender authorization blocks group chats and spoofed senders
        self.assertTrue(periastra_notify._is_authorized_owner_chat({"id": 9007432082, "type": "private"}, {"id": 9007432082}, "9007432082"))
        self.assertFalse(periastra_notify._is_authorized_owner_chat({"id": 9007432082, "type": "group"}, {"id": 9007432082}, "9007432082"))
        self.assertFalse(periastra_notify._is_authorized_owner_chat({"id": 9007432082, "type": "private"}, {"id": 1111111}, "9007432082"))
        self.assertFalse(periastra_notify._is_authorized_owner_chat({"id": 1111111, "type": "private"}, {"id": 1111111}, "9007432082"))

        # 3. Local HTTP console enforces DNS-rebinding Host allowlist, CSRF Origin/Sec-Fetch-Site blocks, security headers & token auth
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            srv = periastra_os.create_dashboard_server(ops_dir, host="127.0.0.1", port=0, access_token="top-secret-token-xyz")
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                # DNS rebinding attempt (spoofed Host header) -> 403
                c1 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                c1.request("GET", "/api/state", headers={"Host": "evil.example.com:8787", "Authorization": "Bearer top-secret-token-xyz"})
                r1 = c1.getresponse()
                r1.read()
                self.assertEqual(r1.status, 403)
                self.assertEqual(r1.getheader("X-Frame-Options"), "DENY")
                self.assertEqual(r1.getheader("X-Content-Type-Options"), "nosniff")
                self.assertEqual(r1.getheader("Referrer-Policy"), "no-referrer")

                # Missing / wrong token -> 401
                c2 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                c2.request("GET", "/api/state", headers={"Authorization": "Bearer wrong"})
                r2 = c2.getresponse()
                r2.read()
                self.assertEqual(r2.status, 401)

                # Cross-origin CSRF POST -> 403
                c3 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                c3.request(
                    "POST",
                    "/api/scientist-planner",
                    body="{}",
                    headers={
                        "Authorization": "Bearer top-secret-token-xyz",
                        "Content-Type": "application/json",
                        "Origin": "https://evil.example.com",
                    },
                )
                r3 = c3.getresponse()
                r3.read()
                self.assertEqual(r3.status, 403)

                # Sec-Fetch-Site: cross-site POST -> 403
                c4 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                c4.request(
                    "POST",
                    "/api/scientist-planner",
                    body="{}",
                    headers={
                        "Authorization": "Bearer top-secret-token-xyz",
                        "Content-Type": "application/json",
                        "Sec-Fetch-Site": "cross-site",
                    },
                )
                r4 = c4.getresponse()
                r4.read()
                self.assertEqual(r4.status, 403)

                # Legitimate same-origin authorized GET -> 200
                c5 = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                c5.request("GET", "/api/state", headers={"Authorization": "Bearer top-secret-token-xyz"})
                r5 = c5.getresponse()
                r5.read()
                self.assertEqual(r5.status, 200)
                for conn in (c1, c2, c3, c4, c5):
                    conn.close()
            finally:
                srv.shutdown()
                srv.server_close()

    def test_cross_device_hours_merge_and_local_cloud_bridge(self):
        from unittest import mock
        import periastra_scientist_bot

        # 1. MacBook logs Principia 2.5h, Mobile logs Night Desk 1.5h on SAME day -> BOTH preserved
        mac_state = {
            "token_completions": {"2026-12-20": {"principia": 2.5}},
            "track_updated_at": {"2026-12-20": {"principia": 1000}},
            "productivity_log": [{"id": "p-mac", "date": "2026-12-20", "hours": 2.5, "output": "MacBook derivation"}],
            "meetings": [{"id": "m-1", "date": "2026-12-20", "time": "15:00", "title": "Advisor sync", "done": False}],
            "priorities": [{"id": "pr-1", "title": "Written exam", "done": False}],
            "deleted_ids": [],
        }
        mobile_state = {
            "token_completions": {"2026-12-20": {"night_desk": 1.5}},
            "track_updated_at": {"2026-12-20": {"night_desk": 2000}},
            "productivity_log": [{"id": "p-mob", "date": "2026-12-20", "hours": 1.5, "output": "Mobile eval"}],
            "meetings": [],
            "priorities": [],
            "deleted_ids": [],
        }
        merged = periastra_scientist_bot.merge_scientist_states(
            mac_state, mobile_state, changed_day="2026-12-20", changed_track="night_desk", changed_at=2000
        )
        self.assertEqual(merged["token_completions"]["2026-12-20"]["principia"], 2.5)
        self.assertEqual(merged["token_completions"]["2026-12-20"]["night_desk"], 1.5)
        self.assertEqual({x["id"] for x in merged["productivity_log"]}, {"p-mac", "p-mob"})
        self.assertEqual(len(merged["meetings"]), 1)

        # 2. Intentional undo (-0.5h -> 0.0h) with newer timestamp wins cleanly
        undo_state = {
            "token_completions": {"2026-12-20": {"principia": 0.0, "night_desk": 1.5}},
            "track_updated_at": {"2026-12-20": {"principia": 3000, "night_desk": 2000}},
            "deleted_ids": ["pr-1"],
        }
        after_undo = periastra_scientist_bot.merge_scientist_states(
            merged, undo_state, changed_day="2026-12-20", changed_track="principia", changed_at=3000, deleted_ids=["pr-1"]
        )
        self.assertEqual(after_undo["token_completions"]["2026-12-20"]["principia"], 0.0)
        self.assertEqual(after_undo["token_completions"]["2026-12-20"]["night_desk"], 1.5)
        self.assertEqual(after_undo["priorities"], [])

        # 3. Stale legacy client without track_updated_at NEVER wipes newer hours
        stale_mobile = {"token_completions": {"2026-12-20": {"night_desk": 0.0}}}
        protected = periastra_scientist_bot.merge_scientist_states(after_undo, stale_mobile)
        self.assertEqual(protected["token_completions"]["2026-12-20"]["night_desk"], 1.5)

        # 4. Local console POST /api/scientist-planner & /api/cloud-sync-now bridge cleanly to cloud
        with tempfile.TemporaryDirectory() as tmp:
            ops_dir = pathlib.Path(tmp)
            periastra_os.bootstrap_skilltree(ops_dir)
            calls = []

            def fake_sync(od, **kwargs):
                calls.append(kwargs)
                return {
                    "ok": True,
                    "mode": kwargs.get("mode", "pull"),
                    "synced_utc": "2026-12-20T10:00:00Z",
                    "scientist_planner": periastra_scientist_bot.load_scientist_state(od),
                }

            with mock.patch.object(periastra_scientist_bot, "sync_scientist_with_cloud", side_effect=fake_sync):
                code, res = periastra_os.dispatch_api_post(
                    ops_dir,
                    "/api/scientist-planner",
                    {
                        "token_completions": {"2026-12-20": {"principia": 2.0}},
                        "track_updated_at": {"2026-12-20": {"principia": 5000}},
                        "_sync_meta": {"changed_day": "2026-12-20", "changed_track": "principia", "changed_at": 5000},
                    },
                )
                self.assertEqual(code, 200)
                self.assertTrue(res["cloud_sync"]["ok"])
                self.assertEqual(calls[-1]["mode"], "push")
                self.assertEqual(calls[-1]["changed_track"], "principia")

                with mock.patch.object(
                    periastra_scientist_bot, "get_cloud_sync_config", return_value=("https://example.workers.dev", "tok")
                ):
                    code2, res2 = periastra_os.dispatch_api_post(ops_dir, "/api/cloud-sync-now", {})
                    self.assertEqual(code2, 200)
                    self.assertTrue(res2["ok"])
                    self.assertEqual(calls[-1]["mode"], "pull")


if __name__ == "__main__":
    unittest.main()

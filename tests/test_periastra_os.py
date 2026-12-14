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
            self.assertEqual(r_u["state"]["scoreboard"]["pipeline_eur"], 18000)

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


if __name__ == "__main__":
    unittest.main()

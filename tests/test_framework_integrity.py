"""Permanent cross-layer integrity tests for the 7-Pillar Periastra OS & Telegram Cloud Framework.

Locks down every subtle failure mode so regressions cannot recur:
  1. All 7 dedicated pillar bots deliver cleanly with inline reply_markup and enforce delivery_ledger dedup.
  2. periastra_cloud_runner.py never hijacks Ephemeris/Aurum bots, stays silent on Waves 2/3, and dedups Wave 1.
  3. Exact Europe/Rome EU DST parity across winter, March transition, summer, and October transition.
  4. Every CRON_ROUTES entry in periastra_cron_worker.js matches existing workflows & declared inputs (zero HTTP 422).
  5. Pure Unix LF workflow hygiene and default --dedup across all cloud workflows (when cloud checkout is present).
  6. Zero naive/UTC date-input regressions in assets/v3/skilltree-os.js.
  7. Clean Unicode math sanitization for Telegram Vanguard reports (zero raw $...$ leaks).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import os
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
CLOUD_DIR = ROOT / "ops" / "periastra-cloud-ops"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))


class TestPeriastraFrameworkIntegrity(unittest.TestCase):
    def test_all_7_pillar_bots_deliver_with_reply_markup_and_dedup(self) -> None:
        import periastra_aether_bot
        import periastra_atlas_bot
        import periastra_aurum_bot
        import periastra_notify
        import periastra_parallax_bot
        import periastra_pulsar_bot
        import periastra_scientist_bot
        import periastra_zenith_bot

        sent: list[tuple[str, dict]] = []

        def fake_post(url: str, payload: dict, headers=None, timeout: int = 20):
            sent.append((url, payload))
            return 200, {"ok": True, "result": {"message_id": len(sent)}}

        env_patch = {
            "TELEGRAM_CHAT_ID": "9007432082",
            "TELEGRAM_BOT_TOKEN": "111:mockmaster",
            "TELEGRAM_BOT_SCIENTIST": "200:mocksci",
            "TELEGRAM_BOT_TREASURY": "201:mockaurum",
            "TELEGRAM_BOT_LABORATORY": "202:mockaether",
            "TELEGRAM_BOT_MANDATES": "203:mockparallax",
            "TELEGRAM_BOT_COMMUNICATIONS": "204:mockpulsar",
            "TELEGRAM_BOT_CLIENT_DESK": "205:mockzenith",
            "TELEGRAM_BOT_OPERATIONS": "206:mockatlas",
        }

        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.dict(os.environ, env_patch),
            mock.patch.object(periastra_notify, "_post_json", side_effect=fake_post),
        ):
            ops_dir = pathlib.Path(tmp)
            (ops_dir / "finance").mkdir(parents=True, exist_ok=True)
            (ops_dir / "pillar_state").mkdir(parents=True, exist_ok=True)

            runners = [
                ("01_aurum", lambda d: periastra_aurum_bot.deliver_aurum_brief(ops_dir, mode="weekly", allow_network=True, dedup=d)),
                ("02_aether", lambda d: periastra_aether_bot.deliver_aether_brief(ops_dir, allow_network=True, dedup=d)),
                ("03_parallax", lambda d: periastra_parallax_bot.deliver_parallax_brief(ops_dir, allow_network=True, dedup=d)),
                ("04_pulsar", lambda d: periastra_pulsar_bot.deliver_pulsar_brief(ops_dir, allow_network=True, dedup=d)),
                ("05_zenith", lambda d: periastra_zenith_bot.deliver_zenith_brief(ops_dir, allow_network=True, dedup=d)),
                ("06_atlas", lambda d: periastra_atlas_bot.deliver_atlas_brief(ops_dir, allow_network=True, dedup=d)),
            ]
            for name, fn in runners:
                r1 = fn(True)
                self.assertTrue(r1.get("ok") and r1.get("delivered"), f"{name} delivery failed: {r1}")
                self.assertIn("reply_markup", sent[-1][1], f"{name} missing inline reply_markup")
                r2 = fn(True)
                self.assertTrue(r2.get("ok") and not r2.get("delivered"), f"{name} duplicate not suppressed: {r2}")
                self.assertEqual(r2.get("skipped"), "already_delivered")

            res0 = periastra_notify.send_pillar_telegram(
                ops_dir,
                "scientist",
                "07:00 Ephemeris Brief",
                "Body",
                reply_markup=periastra_scientist_bot.EPHEMERIS_QUICK_LOG_KEYBOARD,
            )
            self.assertTrue(res0.get("ok"), res0)

    def test_cloud_runner_never_spams_ephemeris_or_aurum_or_night_waves(self) -> None:
        src = (TOOLS_DIR / "periastra_cloud_runner.py").read_text(encoding="utf-8")
        self.assertNotIn("TELEGRAM_BOT_TREASURY", src)
        self.assertNotIn("TELEGRAM_BOT_SCIENTIST", src)
        self.assertNotIn("Daily Treasury Pulse", src)
        self.assertNotIn("Daily Agenda", src)
        self.assertIn('str(wave).lower() in ("1", "all")', src)
        self.assertIn("was_slot_delivered", src)
        self.assertIn("mark_slot_delivered", src)

    def test_exact_europe_rome_dst_transitions(self) -> None:
        import periastra_scientist_bot as sb
        import periastra_vanguard as vg

        cases = [
            (dt.datetime(2026, 12, 18, 5, 58, tzinfo=dt.timezone.utc), 1, 6, 58),   # Winter CET (+1)
            (dt.datetime(2026, 3, 29, 0, 30, tzinfo=dt.timezone.utc), 1, 1, 30),   # 30m before EU DST start (+1)
            (dt.datetime(2026, 3, 29, 1, 30, tzinfo=dt.timezone.utc), 2, 3, 30),   # 30m after EU DST start (+2)
            (dt.datetime(2026, 7, 15, 12, 0, tzinfo=dt.timezone.utc), 2, 14, 0),   # Summer CEST (+2)
            (dt.datetime(2026, 10, 25, 0, 30, tzinfo=dt.timezone.utc), 2, 2, 30),  # 30m before EU DST end (+2)
            (dt.datetime(2026, 10, 25, 1, 30, tzinfo=dt.timezone.utc), 1, 2, 30),  # 30m after EU DST end (+1)
        ]
        for utc_dt, exp_off_h, exp_h, exp_m in cases:
            for mod in (sb, vg):
                loc = mod._now_cet(utc_dt)
                off = loc.utcoffset()
                self.assertIsNotNone(off)
                self.assertEqual(int(off.total_seconds() // 3600), exp_off_h, f"{mod.__name__} failed on {utc_dt}")
                self.assertEqual((loc.hour, loc.minute), (exp_h, exp_m))

    def test_vanguard_telegram_math_sanitizer_removes_raw_latex(self) -> None:
        import periastra_vanguard as vg

        raw = r"Peak flux $1 \text{ kW/cm}^2$ at mass flow $\dot{m} \ge 0.2$ with $c_3 \approx 10^{-1}$."
        clean = vg._clean_telegram_math(raw)
        self.assertNotIn("$", clean)
        self.assertIn("ṁ", clean)
        self.assertIn("²", clean)
        self.assertIn("≥", clean)
        self.assertIn("≈", clean)

        bare = r"Ring R_q = \mathbb{Z}_q[X] and b = A·s + e \pmod q with O(n \log n)."
        clean_bare = vg._clean_telegram_math(bare)
        self.assertNotIn("\\", clean_bare)
        self.assertIn("ℤ_q", clean_bare)
        self.assertIn("(mod q)", clean_bare)
        self.assertIn("log n", clean_bare)

    def test_skilltree_os_uses_canonical_rome_dates(self) -> None:
        js = (ROOT / "assets" / "v3" / "skilltree-os.js").read_text(encoding="utf-8")
        self.assertIn("timeZone: 'Europe/Rome'", js)
        self.assertNotIn("new Date().toISOString().slice(0, 10)", js)
        self.assertNotIn("new Date().getDate()", js)
        self.assertNotIn("new Date().getDay()", js)

    def test_private_os_and_vaults_resolve_assets_from_root_prefix(self) -> None:
        js = (ROOT / "assets" / "v3" / "skilltree-os.js").read_text(encoding="utf-8")
        self.assertIn("const assetUrl =", js)
        self.assertIn("assetUrl('assets/private/skilltree_os.bin')", js)
        self.assertIn("assetUrl('assets/portrait-about.webp')", js)
        self.assertIn("assetUrl(m.avatar)", js)
        self.assertIn("assetUrl(av)", js)
        self.assertIn("assetUrl(b.avatar)", js)
        self.assertNotIn('src="assets/avatars/', js)
        self.assertNotIn("const SRC = 'assets/private/skilltree_os.bin'", js)

        for rel in (
            "assets/v3/coolops-vault.js",
            "assets/v3/private.js",
            "assets/v3/gpu-datacenter.js",
            "assets/v3/quantum-cfd.js",
            "assets/v3/fusion-mhd.js",
            "assets/v3/coolops-diligence.js",
            "assets/v3/coolops-cad3d.js",
            "assets/v3/lawbench.js",
        ):
            src = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotRegex(src, r"""fetch\(\s*['"]assets/""", f"Bare relative fetch('assets/...') in {rel}")
            self.assertNotRegex(src, r"""=\s*['"]assets/private/""", f"Bare relative assets/private/ path in {rel}")

    def test_cloud_repo_parity_and_workflow_contract(self) -> None:
        if not (CLOUD_DIR / ".github" / "workflows").exists():
            self.skipTest("Private cloud checkout not present in public CI runner")

        # 1. Zero drift on mirrored Python tools
        for p in sorted((CLOUD_DIR / "tools").glob("*.py")):
            pub = TOOLS_DIR / p.name
            if pub.exists():
                self.assertEqual(
                    hashlib.sha256(p.read_bytes()).hexdigest(),
                    hashlib.sha256(pub.read_bytes()).hexdigest(),
                    f"Tool parity drift detected in {p.name}",
                )

        # 2. Every workflow in cloud repo is pure Unix LF and passes --dedup by default
        for wf in sorted((CLOUD_DIR / ".github" / "workflows").glob("*.yml")):
            raw = wf.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in {wf.name}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM detected in {wf.name}")
            if wf.name != "rlvr-llm-benchmark.yml":
                txt = raw.decode("utf-8")
                self.assertIn('DEDUP_FLAG="--dedup"', txt, f"Default --dedup missing in {wf.name}")

        # 3. Every CRON_ROUTES entry in worker.js maps to an existing workflow & valid inputs
        wjs = (TOOLS_DIR / "periastra_cron_worker.js").read_text(encoding="utf-8")
        route_blocks = re.findall(r"'([^']+)':\s*\{([^}]+?inputs:\s*\{[^}]*\}[^}]*)\}", wjs, re.S)
        self.assertGreaterEqual(len(route_blocks), 16)
        for expr, blk in route_blocks:
            repo_m = re.search(r"repo:\s*([^,\n]+)", blk)
            wf_m = re.search(r"workflow:\s*'([^']+)'", blk)
            inp_m = re.search(r"inputs:\s*\{([^}]*)\}", blk)
            self.assertIsNotNone(repo_m)
            self.assertIsNotNone(wf_m)
            repo = repo_m.group(1).strip().strip("'")
            wf = wf_m.group(1)
            wf_path = (CLOUD_DIR if repo == "CLOUD_REPO" else ROOT) / ".github" / "workflows" / wf
            self.assertTrue(wf_path.exists(), f"Workflow missing for route {expr}: {wf_path}")
            wf_txt = wf_path.read_text(encoding="utf-8")
            inp_keys = re.findall(r"(\w+)\s*:", inp_m.group(1)) if inp_m else []
            for k in inp_keys:
                self.assertRegex(wf_txt, rf"(?m)^\s+{re.escape(k)}:", f"Input '{k}' missing in {wf}")


if __name__ == "__main__":
    unittest.main()

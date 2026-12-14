"""Reference tests for assets/v3/tool-openfoam-log.js (residual & continuity parser)."""

from __future__ import annotations

import math
import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-openfoam-log.js"

RE_TIME = re.compile(r"^Time\s*=\s*([0-9eE.+\-]+)")
RE_SOLVE = re.compile(
    r"Solving for ([A-Za-z0-9_.\-]+),\s*Initial residual\s*=\s*([0-9eE.+\-]+),\s*Final residual\s*=\s*([0-9eE.+\-]+)"
)
RE_CONT = re.compile(
    r"continuity errors\s*:\s*sum local\s*=\s*([0-9eE.+\-]+),\s*global\s*=\s*([0-9eE.+\-]+)"
)


def parse_log(text: str) -> dict:
    series: dict[str, list[dict[str, float]]] = {}
    cont: list[float] = []
    cur_t = 0.0
    for ln in text.splitlines():
        mt = RE_TIME.match(ln)
        if mt:
            cur_t = float(mt.group(1))
            continue
        ms = RE_SOLVE.search(ln)
        if ms:
            fld, ini, fin = ms.group(1), float(ms.group(2)), float(ms.group(3))
            if ini > 0:
                series.setdefault(fld, []).append({"t": cur_t or len(series.get(fld, [])) + 1, "init": ini, "final": fin})
            continue
        mc = RE_CONT.search(ln)
        if mc:
            cont.append(abs(float(mc.group(2))))
    return {"series": series, "cont": cont}


def diagnose(parsed: dict) -> dict:
    fields = list(parsed["series"].keys())
    if not fields:
        return {"status": "NO_DATA", "worst_final": None}
    worst_final = 0.0
    osc = False
    stalled = False
    for f in fields:
        arr = parsed["series"][f]
        last = arr[-1]["init"]
        worst_final = max(worst_final, last)
        tail = arr[max(0, len(arr) - 25):]
        flips = 0
        for k in range(2, len(tail)):
            d1 = tail[k - 1]["init"] - tail[k - 2]["init"]
            d2 = tail[k]["init"] - tail[k - 1]["init"]
            if d1 * d2 < 0:
                flips += 1
        spread = max(x["init"] for x in tail) / max(1e-20, min(x["init"] for x in tail))
        if flips >= 4 and spread > 1.35:
            osc = True
        if len(arr) >= 25 and last >= 1e-4 and abs(math.log10(last) - math.log10(tail[0]["init"])) < 0.25:
            stalled = True
    if osc:
        status = "OSCILLATING"
    elif stalled or worst_final >= 1e-4:
        status = "STALLED"
    else:
        status = "CONVERGED"
    return {"status": status, "worst_final": worst_final, "max_cont": max(parsed["cont"]) if parsed["cont"] else None}


class TestOpenfoamLog(unittest.TestCase):
    def test_converged_and_oscillating_classification(self) -> None:
        lines = []
        for i in range(1, 81):
            t = i / 80.0
            r = 0.5 * math.exp(-12.0 * t) + 1e-7
            lines.append(f"Time = {i}")
            lines.append(f"GAMG: Solving for p_rgh, Initial residual = {r:.4e}, Final residual = {r * 0.1:.4e}, No Iterations 4")
            lines.append("time step continuity errors : sum local = 1.0e-12, global = 2.5e-13, cumulative = 1.0e-12")
        res = diagnose(parse_log("\n".join(lines)))
        self.assertEqual(res["status"], "CONVERGED")
        self.assertLess(res["worst_final"], 1e-4)
        self.assertAlmostEqual(res["max_cont"], 2.5e-13, places=20)

        osc_lines = []
        for i in range(1, 61):
            r = 1e-2 * (1.0 + 0.7 * math.sin(i * 1.2))
            osc_lines.append(f"Time = {i}")
            osc_lines.append(f"GAMG: Solving for p_rgh, Initial residual = {r:.4e}, Final residual = {r * 0.1:.4e}, No Iterations 4")
        self.assertEqual(diagnose(parse_log("\n".join(osc_lines)))["status"], "OSCILLATING")

    def test_residual_above_1e_4_never_marked_converged(self) -> None:
        """Regression: a monotonically decaying run stopping at 4e-4 must not report CONVERGED."""
        lines = []
        for i in range(1, 61):
            r = 0.4 * ((4e-4 / 0.4) ** ((i - 1) / 59.0))
            lines.append(f"Time = {i}")
            lines.append(f"smoothSolver: Solving for Ux, Initial residual = {r:.4e}, Final residual = {r * 0.1:.4e}, No Iterations 3")
        res = diagnose(parse_log("\n".join(lines)))
        self.assertNotEqual(res["status"], "CONVERGED")
        self.assertAlmostEqual(res["worst_final"], 4e-4, delta=1e-6)

    def test_js_threshold_matches_1e_4(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("worstFinal >= 1e-4", src)
        self.assertNotIn("worstFinal > 1e-3", src)


if __name__ == "__main__":
    unittest.main()

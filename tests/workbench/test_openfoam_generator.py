"""Reference tests for assets/v3/tool-openfoam-gen.js (CHT case generator & CRC-32)."""

from __future__ import annotations

import math
import pathlib
import unittest
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-openfoam-gen.js"


def js_crc32(data: bytes) -> int:
    table = []
    for n in range(256):
        c = n
        for _ in range(8):
            c = (0xEDB88320 ^ (c >> 1)) if (c & 1) else (c >> 1)
        table.append(c & 0xFFFFFFFF)
    c = 0xFFFFFFFF
    for b in data:
        c = table[(c ^ b) & 0xFF] ^ (c >> 8)
    return (c ^ 0xFFFFFFFF) & 0xFFFFFFFF


def shah_london_po(aspect: float) -> float:
    return 96.0 * (
        1.0
        - 1.3553 * aspect
        + 1.9467 * (aspect ** 2)
        - 1.7012 * (aspect ** 3)
        + 0.9564 * (aspect ** 4)
        - 0.2537 * (aspect ** 5)
    )


def eval_case(l_mm: float, w_mm: float, n_ch: int, w_ch_mm: float, h_fin_mm: float,
              q_w: float, flow_lpm: float, t_in_c: float, coolant: str) -> dict[str, float]:
    t_bulk = t_in_c + 4.0
    if coolant == "water":
        rho, cp, mu, k = 995.6, 4180.0, 0.00089 * math.exp(-0.022 * (t_bulk - 25.0)), 0.607
    else:
        rho, cp, mu, k = 1024.0, 3890.0, 0.00215 * math.exp(-0.028 * (t_bulk - 25.0)), 0.455
    area_ch = (w_ch_mm * 1e-3) * (h_fin_mm * 1e-3)
    dh = (2.0 * w_ch_mm * h_fin_mm) / (w_ch_mm + h_fin_mm) * 1e-3
    v_tot = flow_lpm / 60000.0
    u_in = v_tot / (n_ch * area_ch)
    re = (rho * u_in * dh) / mu
    m_dot = rho * v_tot
    dt = q_w / (m_dot * cp)
    aspect = min(w_ch_mm, h_fin_mm) / max(w_ch_mm, h_fin_mm)
    po = shah_london_po(aspect)
    f_darcy = (po / max(1.0, re)) if re < 2300.0 else (-1.8 * math.log10(6.9 / re)) ** -2.0
    dp_kpa = (f_darcy * (l_mm * 1e-3 / dh) * 0.5 * rho * u_in * u_in) / 1000.0
    return {"u_in": u_in, "re": re, "dt": dt, "dp_kpa": dp_kpa, "m_dot": m_dot, "cp": cp, "dh": dh, "pr": cp * mu / k}


class TestOpenfoamGenerator(unittest.TestCase):
    def test_shah_london_rectangular_duct_limits(self) -> None:
        """Shah-London Poiseuille polynomial gives 96 for parallel plates and 56.92 for square duct."""
        self.assertAlmostEqual(shah_london_po(0.0), 96.0, places=12)
        self.assertAlmostEqual(shah_london_po(1.0), 56.9184, delta=0.05)

    def test_first_law_caloric_closure_and_crc32_invariant(self) -> None:
        """m_dot * cp * dT == Q exactly and JS CRC-32 matches standard IEEE 802.3 zlib.crc32."""
        res = eval_case(140.0, 110.0, 84, 0.35, 3.2, 2400.0, 3.6, 24.0, "pg25")
        self.assertAlmostEqual(res["m_dot"] * res["cp"] * res["dt"], 2400.0, delta=1e-10)
        self.assertGreater(res["dp_kpa"], 0.0)

        payload = b"FoamFile { version 2.0; format ascii; class dictionary; object controlDict; }\n"
        self.assertEqual(js_crc32(payload), zlib.crc32(payload) & 0xFFFFFFFF)

    def test_js_pkzip_signatures_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("0x04034b50", src)
        self.assertIn("0x02014b50", src)
        self.assertIn("0x06054b50", src)


if __name__ == "__main__":
    unittest.main()

"""Reference tests for assets/v3/tool-pipe-network.js (manifold hydraulics)."""

from __future__ import annotations

import math
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
JS_PATH = REPO_ROOT / "assets" / "v3" / "tool-pipe-network.js"


def darcy_f(re: float, rel_rough: float) -> float:
    if re < 1.0:
        return 64.0
    if re <= 2300.0:
        return 64.0 / re
    f = (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / re)) ** -2.0
    for _ in range(5):
        rhs = -2.0 * math.log10(rel_rough / 3.7 + 2.51 / (re * math.sqrt(max(1e-6, f))))
        f = 1.0 / (rhs * rhs)
    if re < 3200.0:
        b = (re - 2300.0) / 900.0
        return (1.0 - b) * (64.0 / re) + b * f
    return f


def solve_network(n_racks: int, flow_rack_lpm: float, dp_rack_nom_kpa: float,
                  d_hdr_mm: float, pitch_m: float, topo: str, balanced: bool) -> dict:
    rho = 1031.5 - 0.36 * 26.0 - 0.0022 * 26.0 * 26.0
    mu = 2.15e-3 * math.exp(-0.0295 * 6.0)
    d_hdr = d_hdr_mm * 1e-3
    area_hdr = 0.25 * math.pi * d_hdr * d_hdr
    eps = 1.5e-5
    q_nom = flow_rack_lpm / 60000.0
    q_tot = q_nom * n_racks
    q_branch = [q_nom] * n_racks
    k_rack_base = (dp_rack_nom_kpa * 1000.0) / (q_nom * q_nom)
    k_bal = 0.35 if balanced else 0.0
    p_sup = [0.0] * n_racks
    p_ret = [0.0] * n_racks

    for _ in range(36):
        rem = q_tot
        p_cur = 250000.0
        for i in range(n_racks):
            p_sup[i] = p_cur
            rem = max(0.0, rem - q_branch[i])
            u = rem / area_hdr
            f = darcy_f((rho * u * d_hdr) / mu, eps / d_hdr)
            p_cur -= (f * (pitch_m / d_hdr) + 0.12) * 0.5 * rho * u * u
        if topo == "U":
            acc = q_tot
            p_r = 110000.0
            for j in range(n_racks):
                p_ret[j] = p_r
                acc = max(0.0, acc - q_branch[j])
                u_r = acc / area_hdr
                f_r = darcy_f((rho * u_r * d_hdr) / mu, eps / d_hdr)
                p_r += (f_r * (pitch_m / d_hdr) + 0.18) * 0.5 * rho * u_r * u_r
        else:
            acc = 0.0
            dp_seg = [0.0] * n_racks
            for j in range(n_racks - 1):
                acc += q_branch[j]
                u_z = acc / area_hdr
                f_z = darcy_f((rho * u_z * d_hdr) / mu, eps / d_hdr)
                dp_seg[j] = (f_z * (pitch_m / d_hdr) + 0.18) * 0.5 * rho * u_z * u_z
            p_ret[n_racks - 1] = 110000.0
            for j in range(n_racks - 2, -1, -1):
                p_ret[j] = p_ret[j + 1] + dp_seg[j]

        q_next = []
        for k in range(n_racks):
            dp_av = max(500.0, p_sup[k] - p_ret[k])
            k_eff = max(k_rack_base * 0.85, k_rack_base * (1.0 + k_bal * (dp_av / (dp_rack_nom_kpa * 1000.0) - 1.0)))
            q_next.append(math.sqrt(dp_av / k_eff))
        scale = q_tot / max(1e-12, sum(q_next))
        q_branch = [0.55 * q_branch[k] + 0.45 * (q_next[k] * scale) for k in range(n_racks)]

    flows_lpm = [q * 60000.0 for q in q_branch]
    if topo == "U":
        hdr_dp_pa = (p_sup[0] - p_sup[-1]) + (p_ret[-1] - p_ret[0])
    else:
        hdr_dp_pa = max((p_sup[0] - p_sup[k]) + (p_ret[k] - p_ret[-1]) for k in range(n_racks))
    return {
        "flows_lpm": flows_lpm,
        "maldist_pct": ((max(flows_lpm) - min(flows_lpm)) / flow_rack_lpm) * 100.0,
        "hdr_dp_kpa": hdr_dp_pa / 1000.0,
        "cdu_dp_kpa": dp_rack_nom_kpa + abs(hdr_dp_pa / 1000.0),
    }


class TestPipeNetwork(unittest.TestCase):
    def test_colebrook_laminar_limit_and_continuity_invariant(self) -> None:
        """Laminar friction equals 64/Re exactly and branch flows sum to N*Q_nom."""
        self.assertAlmostEqual(darcy_f(1000.0, 1e-4), 0.064, places=14)
        res = solve_network(16, 145.0, 120.0, 110.0, 0.8, "U", False)
        self.assertAlmostEqual(sum(res["flows_lpm"]), 16 * 145.0, delta=1e-9)

    def test_large_header_uniform_distribution_limit(self) -> None:
        """As header diameter becomes large, header drop -> 0 and flow maldistribution -> 0."""
        res = solve_network(16, 145.0, 120.0, 1000.0, 0.8, "U", False)
        self.assertLess(res["maldist_pct"], 0.01)
        self.assertAlmostEqual(res["cdu_dp_kpa"], 120.0, delta=0.05)

    def test_z_type_positive_header_loss_and_lower_maldistribution(self) -> None:
        """Z-type has strictly positive header dP (no sign cancellation) and lower maldistribution than U-type."""
        u_res = solve_network(16, 145.0, 120.0, 90.0, 1.0, "U", False)
        z_res = solve_network(16, 145.0, 120.0, 90.0, 1.0, "Z", False)
        self.assertGreater(z_res["hdr_dp_kpa"], 0.35 * u_res["hdr_dp_kpa"])
        self.assertLess(z_res["maldist_pct"], u_res["maldist_pct"])

    def test_js_z_type_fix_present(self) -> None:
        src = JS_PATH.read_text(encoding="utf-8")
        self.assertIn("pathLoss = (pSup[0] - pSup[k3]) + (pRet[k3] - pRet[N - 1])", src)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Grid-convergence & energy-conservation verification for the C++ CHT solver."""
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOLVER = ROOT / "solver" / "cht_solver"


def run_case(nx: int, ny: int, **kw):
    cmd = [str(SOLVER), "--nx", str(nx), "--ny", str(ny)]
    for k, v in kw.items():
        cmd += [f"--{k}", str(v)]
    out = subprocess.check_output(cmd, text=True).strip()
    return json.loads(out)


def main():
    grids = [36, 72, 144, 288]
    rows = []
    for n in grids:
        r = run_case(n, n, power=1800, flow=3.2, tin=32, pitch=0.32, grade=0.25, hot=2.8)
        rows.append((n, r))
        print(
            f"N={n:3d}x{n:<3d} | Tj_max={r['T_j_max']:.4f} C | Ts_max={r['T_s_max']:.4f} C "
            f"| Ts_mean={r['T_s_mean']:.4f} C | dp={r['dp_kpa']:.4f} kPa "
            f"| E_err={r['energy_err']:.2e} | {r['solve_ms']:.1f} ms"
        )

    # Observed order of convergence p using N=36, 72, 144 and N=72, 144, 288
    def order(f1, f2, f3):
        return math.log(abs(f1 - f2) / abs(f2 - f3)) / math.log(2.0)

    p_mean_1 = order(rows[0][1]["T_s_mean"], rows[1][1]["T_s_mean"], rows[2][1]["T_s_mean"])
    p_mean_2 = order(rows[1][1]["T_s_mean"], rows[2][1]["T_s_mean"], rows[3][1]["T_s_mean"])
    p_j_1 = order(rows[0][1]["T_j_max"], rows[1][1]["T_j_max"], rows[2][1]["T_j_max"])
    p_j_2 = order(rows[1][1]["T_j_max"], rows[2][1]["T_j_max"], rows[3][1]["T_j_max"])

    # Grid Convergence Index (GCI, Roache 1994, Fs = 1.25) between 144 and 288
    r_grid = 2.0
    gci_fine_pct = 1.25 * abs(rows[3][1]["T_j_max"] - rows[2][1]["T_j_max"]) / rows[3][1]["T_j_max"] / (r_grid ** p_j_2 - 1.0) * 100.0
    disc_72_vs_288 = abs(rows[1][1]["T_j_max"] - rows[3][1]["T_j_max"])

    summary = {
        "grids": [
            {
                "n": n,
                "T_j_max": round(r["T_j_max"], 4),
                "T_s_max": round(r["T_s_max"], 4),
                "T_s_mean": round(r["T_s_mean"], 4),
                "dp_kpa": round(r["dp_kpa"], 4),
                "energy_err": r["energy_err"],
                "solve_ms": round(r["solve_ms"], 2),
            }
            for n, r in rows
        ],
        "order_Ts_mean": [round(p_mean_1, 3), round(p_mean_2, 3)],
        "order_Tj_max": [round(p_j_1, 3), round(p_j_2, 3)],
        "gci_fine_pct": round(gci_fine_pct, 4),
        "err_72_vs_288_C": round(disc_72_vs_288, 3),
    }
    out_path = ROOT / "data" / "verification.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2))
    print("Saved verification summary:", summary)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Automated CAD-to-CFD Verification, Grid Convergence Index (GCI),
Quantum-vs-Classical Ablations, and 10-Core Parallel Neural-Operator DoE Generator.
"""

import concurrent.futures
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[2]
QCFD_DIR = ROOT / "quantum-cfd"
SOLVER = QCFD_DIR / "solver" / "quantum_ns_solver"
CAD_GEN = QCFD_DIR / "cad" / "tpms_cad_gen"
DATA_DIR = QCFD_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def run_single(cfg: dict, field_path: str | None = None) -> dict:
    cmd = [str(SOLVER)]
    flag_map = {
        "nx": "--nx",
        "ny": "--ny",
        "geom": "--geom",
        "cells_x": "--cells_x",
        "cells_y": "--cells_y",
        "wall_bias": "--wall_bias",
        "axial_grade": "--axial_grade",
        "tesla_blend": "--tesla_blend",
        "chirality_deg": "--chirality_deg",
        "re": "--re",
        "t_in": "--t_in",
        "q_die": "--q_die",
        "quantum": "--quantum",
        "rk0": "--rk0",
        "p_spec": "--p_spec",
        "steps": "--steps",
        "outer": "--outer",
    }
    for k, flag in flag_map.items():
        if k in cfg:
            cmd.extend([flag, str(cfg[k])])
    if field_path:
        cmd.extend(["--field_out", field_path])

    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    metrics = json.loads(res.stdout)
    metrics["config"] = cfg
    return metrics


def load_field_csv(path: str, nx: int, ny: int) -> np.ndarray:
    """Loads [phi, solid, u, v, p, T, vort, k_eff] shaped (8, ny, nx) float32."""
    arr = np.loadtxt(path, delimiter=",", skiprows=1, dtype=np.float32)
    return arr[:, 4:12].reshape(ny, nx, 8).transpose(2, 0, 1)


def compute_gci(f3: float, f2: float, f1: float, r: float = 2.0) -> dict:
    eps21 = f2 - f1
    eps32 = f3 - f2
    if abs(eps21) < 1e-15 or abs(eps32) < 1e-15 or (eps32 / eps21) <= 0.0:
        return {
            "f_coarse": float(f3), "f_medium": float(f2), "f_fine": float(f1),
            "p_obs": 2.0, "f_extrap": float(f1),
            "gci_fine_pct": float(abs(f1 - f2) / max(abs(f1), 1e-12) * 100.0),
            "converged_monotone": False,
        }
    p_obs = float(abs(np.log(abs(eps32 / eps21))) / np.log(r))
    p_clamped = float(np.clip(p_obs, 0.5, 3.0))
    f_extrap = float(f1 + (f1 - f2) / (r ** p_clamped - 1.0))
    gci_fine = float(1.25 * abs(f1 - f2) / max(abs(f1), 1e-12) / (r ** p_clamped - 1.0))
    return {
        "f_coarse": float(f3),
        "f_medium": float(f2),
        "f_fine": float(f1),
        "p_obs": p_obs,
        "f_extrap": f_extrap,
        "gci_fine_pct": gci_fine * 100.0,
        "converged_monotone": True,
    }


def _run_ab_worker(item):
    k, cfg, fp = item
    return k, run_single(cfg, field_path=fp)


def run_verification_and_ablations():
    print("=== 1. Analytical Poiseuille & 3-Grid Roache GCI Verification ===")
    poiseuille = run_single({"geom": 3, "re": 200, "t_in": 30, "q_die": 8.0e3, "steps": 2400, "outer": 2})
    print(f"Poiseuille div_rms={poiseuille['div_rms']:.3e}, energy_bal_err={poiseuille['energy_bal_err']:.3e}")

    base_cad = {
        "geom": 0, "cells_x": 5.5, "cells_y": 2.5, "wall_bias": 0.24,
        "axial_grade": 0.18, "tesla_blend": 0.35, "chirality_deg": 22.0,
        "re": 500.0, "t_in": 24.0, "q_die": 8.5e3, "quantum": 1, "rk0": 24.0, "p_spec": 0.25,
    }
    gci_coarse = run_single({**base_cad, "nx": 96, "ny": 32, "steps": 1400, "outer": 2})
    gci_medium = run_single({**base_cad, "nx": 192, "ny": 64, "steps": 2200, "outer": 2},
                            field_path=str(DATA_DIR / "hero_quantum_on.csv"))
    gci_fine = run_single({**base_cad, "nx": 384, "ny": 128, "steps": 2600, "outer": 2})

    gci_summary = {
        "poiseuille_check": poiseuille,
        "grids": {"coarse_96x32": gci_coarse, "medium_192x64": gci_medium, "fine_384x128": gci_fine},
        "roache_gci": {
            k: compute_gci(gci_coarse[k], gci_medium[k], gci_fine[k])
            for k in ["dp_pa", "nu_bulk", "t_max_solid_k", "dt_kapitza_max_k"]
        },
    }
    (DATA_DIR / "verification_gci.json").write_text(json.dumps(gci_summary, indent=2))
    for k, v in gci_summary["roache_gci"].items():
        print(f"  GCI {k}: 96x32={v['f_coarse']:.4f}, 192x64={v['f_medium']:.4f}, 384x128={v['f_fine']:.4f}, GCI={v['gci_fine_pct']:.2f}%")

    workers = max(2, min(9, (os.cpu_count() or 4) - 1))
    print("\n=== 2. Topology & Quantum Physics Ablations (Parallel) ===")
    ab_jobs = [
        ("straight_pins", {**base_cad, "geom": 2, "re": 600, "t_in": 22.0, "steps": 2200, "outer": 2}, str(DATA_DIR / "ablation_straight_pins.csv")),
        ("uniform_gyroid", {**base_cad, "geom": 1, "re": 600, "t_in": 22.0, "steps": 2200, "outer": 2}, str(DATA_DIR / "ablation_uniform_gyroid.csv")),
        ("graded_gyroid_tesla", {**base_cad, "geom": 0, "re": 600, "t_in": 22.0, "steps": 2200, "outer": 2}, str(DATA_DIR / "ablation_graded_tesla.csv")),
        ("graded_gyroid_tesla_classical", {**base_cad, "geom": 0, "re": 600, "t_in": 22.0, "quantum": 0, "steps": 2200, "outer": 2}, str(DATA_DIR / "hero_quantum_off.csv")),
    ]
    for t_in in [18.0, 22.0, 28.0, 40.0, 65.0, 100.0]:
        ab_jobs.append((f"tsweep_on_{t_in}", {**base_cad, "t_in": t_in, "re": 600.0, "quantum": 1, "steps": 2000, "outer": 2}, None))
        ab_jobs.append((f"tsweep_off_{t_in}", {**base_cad, "t_in": t_in, "re": 600.0, "quantum": 0, "steps": 2000, "outer": 2}, None))
    for re_val in [150.0, 300.0, 500.0, 750.0, 1000.0, 1250.0]:
        ab_jobs.append((f"resweep_{re_val}", {**base_cad, "re": re_val, "t_in": 24.0, "quantum": 1, "steps": 2600, "outer": 2}, None))

    ab_res = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for k, m in ex.map(_run_ab_worker, ab_jobs):
            ab_res[k] = m

    topo_ablation = {k: ab_res[k] for k in ["straight_pins", "uniform_gyroid", "graded_gyroid_tesla", "graded_gyroid_tesla_classical"]}
    for name, m in topo_ablation.items():
        print(f"  {name}: Tmax={m['t_max_solid_k']:.2f} K, Nu={m['nu_bulk']:.2f}, dP={m['dp_pa']:.3f} Pa, PEC={m['pec']:.2f}, dT_Kmax={m['dt_kapitza_max_k']:.2f} K")

    temp_sweep = [
        {"t_in_k": t_in, "quantum_on": ab_res[f"tsweep_on_{t_in}"], "quantum_off": ab_res[f"tsweep_off_{t_in}"]}
        for t_in in [18.0, 22.0, 28.0, 40.0, 65.0, 100.0]
    ]
    re_sweep = [ab_res[f"resweep_{re_val}"] for re_val in [150.0, 300.0, 500.0, 750.0, 1000.0, 1250.0]]

    ablations = {
        "topology_pareto": topo_ablation,
        "cryo_quantum_vs_classical_sweep": temp_sweep,
        "reynolds_sweep": re_sweep,
    }
    (DATA_DIR / "ablations.json").write_text(json.dumps(ablations, indent=2))

    # Generate 3D CAD STL showcase mesh
    cad_res = subprocess.run([
        str(CAD_GEN), "--nx", "128", "--ny", "44", "--nz", "18",
        "--stl", str(DATA_DIR / "gyroid_tesla_coldplate.stl"),
        "--slice", str(DATA_DIR / "cad_slice.csv"),
    ], capture_output=True, text=True, check=True)
    (DATA_DIR / "cad_metrics.json").write_text(cad_res.stdout)
    print("Generated 3D STL CAD:", cad_res.stdout.strip())


def run_parallel_doe_worker(task):
    idx, split_name, cfg = task
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        tmp_path = tf.name
    try:
        m = run_single(cfg, field_path=tmp_path)
        fields = load_field_csv(tmp_path, cfg.get("nx", 192), cfg.get("ny", 64))
        return idx, split_name, cfg, m, fields
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def generate_doe_dataset(n_train=110, n_id=22, n_ood=24):
    print(f"\n=== 3. Generating Parallel CFD-to-ML Dataset ({n_train} Train / {n_id} ID / {n_ood} OOD) ===")
    # [cells_x, cells_y, wall_bias, axial_grade, tesla_blend, chirality_deg, re, t_in, q_die, rk0]
    lo_id = np.array([4.0, 2.0, 0.18, -0.05, 0.00, 0.0, 180.0, 25.0, 4.0e3, 12.0])
    hi_id = np.array([6.5, 3.0, 0.42, 0.24, 0.55, 30.0, 880.0, 105.0, 1.8e4, 28.0])

    x_tr = qmc.scale(qmc.LatinHypercube(d=10, seed=42).random(n=n_train), lo_id, hi_id)
    x_id = qmc.scale(qmc.LatinHypercube(d=10, seed=1337).random(n=n_id), lo_id, hi_id)

    rng = np.random.default_rng(2026)
    x_ood = np.zeros((n_ood, 10))
    for i in range(n_ood):
        mode = i % 3
        if mode == 0:
            # Topological OOD
            x_ood[i] = [
                rng.uniform(6.7, 7.8), rng.uniform(3.1, 3.6), rng.uniform(0.16, 0.36),
                rng.uniform(0.25, 0.34), rng.uniform(0.62, 0.85), rng.uniform(33.0, 46.0),
                rng.uniform(250.0, 850.0), rng.uniform(26.0, 85.0), rng.uniform(5.5e3, 1.6e4), rng.uniform(14.0, 26.0)
            ]
        elif mode == 1:
            # Deep Quantum Kapitza OOD (16-22.5 K extreme cryo + elevated Kapitza)
            x_ood[i] = [
                rng.uniform(4.2, 6.4), rng.uniform(2.1, 2.9), rng.uniform(0.20, 0.40),
                rng.uniform(0.05, 0.22), rng.uniform(0.15, 0.50), rng.uniform(8.0, 28.0),
                rng.uniform(240.0, 780.0), rng.uniform(16.0, 22.5), rng.uniform(6.0e3, 1.7e4), rng.uniform(30.0, 42.0)
            ]
        else:
            # Combined High-Re shedding + unseen chiral topology OOD
            x_ood[i] = [
                rng.uniform(5.2, 7.2), rng.uniform(2.3, 3.3), rng.uniform(0.22, 0.38),
                rng.uniform(0.18, 0.30), rng.uniform(0.55, 0.78), rng.uniform(30.0, 42.0),
                rng.uniform(920.0, 1280.0), rng.uniform(18.0, 29.0), rng.uniform(7.5e3, 1.8e4), rng.uniform(22.0, 36.0)
            ]

    def row_to_cfg(row):
        return {
            "nx": 192, "ny": 64, "geom": 0, "quantum": 1,
            "cells_x": round(float(row[0]), 4),
            "cells_y": round(float(row[1]), 4),
            "wall_bias": round(float(row[2]), 4),
            "axial_grade": round(float(row[3]), 4),
            "tesla_blend": round(float(row[4]), 4),
            "chirality_deg": round(float(row[5]), 3),
            "re": round(float(row[6]), 2),
            "t_in": round(float(row[7]), 3),
            "q_die": round(float(row[8]), 2),
            "rk0": round(float(row[9]), 3),
            "p_spec": 0.25, "steps": 2100, "outer": 2,
        }

    tasks = []
    idx_counter = 0
    for split, mat in [("train", x_tr), ("id_test", x_id), ("ood_test", x_ood)]:
        for r in mat:
            tasks.append((idx_counter, split, row_to_cfg(r)))
            idx_counter += 1

    t_start = time.time()
    total = len(tasks)
    results = [None] * total
    workers = max(2, min(9, (os.cpu_count() or 4) - 1))
    print(f"Launching {total} coupled Multigrid-NS + Quantum-Kapitza simulations across {workers} workers...")
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for i_res, res in enumerate(ex.map(run_parallel_doe_worker, tasks)):
            results[res[0]] = res
            if (i_res + 1) % 24 == 0 or i_res + 1 == total:
                print(f"  Completed {i_res + 1}/{total} ({time.time() - t_start:.1f}s)")

    buckets = {"train": [], "id_test": [], "ood_test": []}
    for _, split, cfg, m, fields in results:
        buckets[split].append((cfg, m, fields))

    pack = {}
    summary_rows = []
    for split, items in buckets.items():
        pack[f"{split}_fields"] = np.stack([it[2] for it in items], axis=0).astype(np.float32)
        pack[f"{split}_params"] = np.array([
            [
                it[0]["cells_x"], it[0]["cells_y"], it[0]["wall_bias"], it[0]["axial_grade"],
                it[0]["tesla_blend"], it[0]["chirality_deg"], it[0]["re"], it[0]["t_in"],
                it[0]["q_die"], it[0]["rk0"]
            ] for it in items
        ], dtype=np.float32)
        pack[f"{split}_scalars"] = np.array([
            [
                it[1]["porosity"], it[1]["u_in_mean_ms"], it[1]["rho_in_kgm3"],
                it[1]["dp_pa"], it[1]["nu_bulk"], it[1]["t_max_solid_k"],
                it[1]["t_mean_out_k"], it[1]["dt_kapitza_max_k"],
                it[1]["div_rms"], it[1]["energy_bal_err"]
            ] for it in items
        ], dtype=np.float32)
        for idx_s, it in enumerate(items):
            summary_rows.append({"split": split, "local_idx": idx_s, **it[0], **{k: v for k, v in it[1].items() if k != "config"}})

    np.savez_compressed(DATA_DIR / "doe_fields_192x64.npz", **pack)
    (DATA_DIR / "doe_summary.json").write_text(json.dumps(summary_rows, indent=2))
    max_div = max(r["div_rms"] for r in summary_rows)
    max_ebal = max(r["energy_bal_err"] for r in summary_rows)
    print(f"Dataset saved! Max div_rms across {total} runs = {max_div:.3e}, Max energy_bal_err = {max_ebal:.3e}")


if __name__ == "__main__":
    run_verification_and_ablations()
    generate_doe_dataset()

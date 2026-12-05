#!/usr/bin/env python3
"""
Packs verified C++17 STL/CFD/GCI/Ablation/DoE and PyTorch Neural-Operator results
into compact web-ready JSON (assets/v3/quantum-cfd-data.json). Zero fabricated values.
"""

import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "quantum-cfd" / "data"
OUT_PATH = ROOT / "assets" / "v3" / "quantum-cfd-data.json"


def load_downsampled_field(csv_path: Path, nx=192, ny=64, factor=2):
    """Exact 2x2 block average from verified 192x64 CFD field CSV down to 96x32 for lean web delivery."""
    arr = np.loadtxt(csv_path, delimiter=",", skiprows=1, dtype=np.float32)
    # cols: i,j,x_mm,y_mm,phi,solid,u_ms,v_ms,p_pa,T_k,vort_sinv,k_eff
    grid = arr[:, 4:12].reshape(ny, nx, 8)
    ny2, nx2 = ny // factor, nx // factor
    sub = grid.reshape(ny2, factor, nx2, factor, 8).mean(axis=(1, 3))
    # solid mask strictly binary >= 0.5
    solid = (sub[:, :, 1] >= 0.5).astype(int).flatten().tolist()
    return {
        "nx": nx2,
        "ny": ny2,
        "solid": solid,
        "u": [round(float(x), 5) for x in sub[:, :, 2].flatten()],
        "v": [round(float(x), 5) for x in sub[:, :, 3].flatten()],
        "p": [round(float(x), 4) for x in sub[:, :, 4].flatten()],
        "T": [round(float(x), 2) for x in sub[:, :, 5].flatten()],
        "vort": [round(float(x), 1) for x in sub[:, :, 6].flatten()],
    }


def downsample_2d_array(arr2d, factor=2, decimals=2):
    ny, nx = arr2d.shape
    sub = arr2d.reshape(ny // factor, factor, nx // factor, factor).mean(axis=(1, 3))
    return [round(float(x), decimals) for x in sub.flatten()]


def sample_stl_triangles(stl_path: Path, max_tris=1800):
    """Samples interior chiral Gyroid-Tesla lattice triangles from the binary STL for clean 60fps 3D orbit."""
    raw = stl_path.read_bytes()
    tri_count = struct.unpack("<I", raw[80:84])[0]
    rec_fmt = "<12fH"
    rec_size = 50
    lattice_tris = []
    for idx in range(tri_count):
        offset = 84 + idx * rec_size
        if offset + rec_size > len(raw):
            break
        vals = struct.unpack(rec_fmt, raw[offset:offset + rec_size])
        nz = vals[2]
        v1x, v1y, v1z = vals[3], vals[4], vals[5]
        v2x, v2y, v2z = vals[6], vals[7], vals[8]
        v3x, v3y, v3z = vals[9], vals[10], vals[11]
        cy = (v1y + v2y + v3y) / 3.0
        cz = (v1z + v2z + v3z) / 3.0
        cx = (v1x + v2x + v3x) / 3.0
        # Isolate interior lattice struts away from outer top/bottom/side chassis walls
        if 0.85 < cy < 11.15 and 0.38 < cz < 3.62:
            lattice_tris.append([
                round(v1x - 18.0, 2), round(v1y - 6.0, 2), round(v1z - 2.0, 2),
                round(v2x - 18.0, 2), round(v2y - 6.0, 2), round(v2z - 2.0, 2),
                round(v3x - 18.0, 2), round(v3y - 6.0, 2), round(v3z - 2.0, 2),
                round(nz, 2), round(cx / 36.0, 2),
            ])
    step = max(1, len(lattice_tris) // max_tris)
    verts = lattice_tris[::step][:max_tris]
    return {"total_stl_tris": int(tri_count), "lattice_tris": len(lattice_tris), "sampled": len(verts), "tris": verts}


def main():
    cad_metrics = json.loads((DATA_DIR / "cad_metrics.json").read_text())
    gci = json.loads((DATA_DIR / "verification_gci.json").read_text())
    ablations = json.loads((DATA_DIR / "ablations.json").read_text())
    ml_bench = json.loads((DATA_DIR / "ml_benchmark.json").read_text())
    doe = json.loads((DATA_DIR / "doe_summary.json").read_text())
    ml_show = json.loads((DATA_DIR / "ml_showcase_fields.json").read_text())

    fields = {
        "straight_pins": load_downsampled_field(DATA_DIR / "ablation_straight_pins.csv"),
        "uniform_gyroid": load_downsampled_field(DATA_DIR / "ablation_uniform_gyroid.csv"),
        "graded_tesla": load_downsampled_field(DATA_DIR / "ablation_graded_tesla.csv"),
        "classical_off": load_downsampled_field(DATA_DIR / "hero_quantum_off.csv"),
    }

    # Showcase ID #0 and OOD #1 comparisons
    id0_true = np.array(ml_show["id_case_0_true_fields"], dtype=np.float32)
    ood1_true = np.array(ml_show["ood_case_1_true_fields"], dtype=np.float32)
    ml_fields = {
        "id0": {
            "nx": 96, "ny": 32,
            "solid": [int(x >= 0.5) for x in downsample_2d_array(id0_true[1], 2, 2)],
            "T_true": downsample_2d_array(id0_true[5], 2, 2),
            "T_ufno": downsample_2d_array(np.array(ml_show["id_case_0_ufno_T"], dtype=np.float32), 2, 2),
            "T_unet": downsample_2d_array(np.array(ml_show["id_case_0_unet_T"], dtype=np.float32), 2, 2),
            "u_true": downsample_2d_array(id0_true[2], 2, 5),
        },
        "ood1": {
            "nx": 96, "ny": 32,
            "solid": [int(x >= 0.5) for x in downsample_2d_array(ood1_true[1], 2, 2)],
            "T_true": downsample_2d_array(ood1_true[5], 2, 2),
            "T_ufno": downsample_2d_array(np.array(ml_show["ood_case_1_ufno_T"], dtype=np.float32), 2, 2),
            "T_unet": downsample_2d_array(np.array(ml_show["ood_case_1_unet_T"], dtype=np.float32), 2, 2),
            "u_true": downsample_2d_array(ood1_true[2], 2, 5),
        },
    }

    stl_mesh = sample_stl_triangles(DATA_DIR / "gyroid_tesla_coldplate.stl", max_tris=2400)

    doe_points = [
        {
            "split": r["split"],
            "re": r["re"],
            "t_in": r["t_in"],
            "porosity": r["porosity"],
            "nu": r["nu_bulk"],
            "dp": r["dp_pa"],
            "t_max": r["t_max_solid_k"],
            "dt_k": r["dt_kapitza_max_k"],
            "ebal": r["energy_bal_err"],
            "div": r["div_rms"],
        }
        for r in doe
    ]

    bundle = {
        "cad": cad_metrics,
        "stl_mesh": stl_mesh,
        "gci": gci,
        "ablations": ablations,
        "ml": ml_bench,
        "fields": fields,
        "ml_fields": ml_fields,
        "doe_points": doe_points,
    }
    OUT_PATH.write_text(json.dumps(bundle, separators=(",", ":")))
    kb = OUT_PATH.stat().st_size / 1024.0
    print(f"Wrote {OUT_PATH} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()

"""True CPU micro-benchmark & throughput harness for Periastra Guard (SPEC/MLPerf style).

Executes warm-up + timed nanosecond-resolution (`time.perf_counter_ns`) runs
with peak heap allocation tracking (`tracemalloc`) across 6 real compute kernels:
  1. Real 5-member PyTorch POD forward pass (thermal-twin/data/surrogate_bundle.json)
  2. Dykstra joint First-Law + Second-Law convex projection (576-cell 24x24 cold plate)
  3. 18 K Nonlinear Debye c_p(T) enthalpy projection + Newton inversion (real 112-cell outlet)
  4. Full 192x64 (12,288-cell) 2D non-periodic MAC staggered curl + divergence audit
  5. Full 16x16x16 (4,096-cell) 3D Yee vector-potential curl + 3D divergence audit
  6. End-to-end Split-Conformal OOD gate + SHA-256 PhysicsCertificate sign & verify

Usage:
    PYTHONPATH=periastra-guard python3 -m periastra_guard.cpu_bench
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import statistics
import time
import tracemalloc
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

from .certificate import PhysicsCertificate
from .gates import SplitConformalOODGate
from .projectors import (
    DykstraAdmissibleProjector,
    MACCurl2D,
    NonlinearEnthalpyProjector,
    OrthogonalConservationProjector,
    YeeCurl3D,
    discrete_div_mac_2d,
    discrete_div_yee_3d,
)
from .real_audit import _eval_thermal_ensemble


def _detect_cpu_brand() -> str:
    if platform.system() == "Windows":
        try:
            import winreg  # type: ignore

            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            ) as key:
                name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
                if name:
                    return str(name).strip()
        except Exception:
            pass
    elif platform.system() == "Linux":
        try:
            for line in Path("/proc/cpuinfo").read_text("utf8", errors="ignore").splitlines():
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
        except Exception:
            pass
    return platform.processor() or platform.machine() or "Unknown CPU"


def _percentile(sorted_vals: List[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = (len(sorted_vals) - 1) * p
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)


def _time_kernel(
    name: str,
    domain: str,
    fn: Callable[[], float],
    warmup: int,
    iters: int,
    cells_per_iter: int,
    fvm_baseline_ms: float | None = None,
) -> Dict[str, Any]:
    for _ in range(warmup):
        fn()

    tracemalloc.start()
    tracemalloc.reset_peak()
    samples_ms: List[float] = []
    max_res = 0.0
    for _ in range(iters):
        t0 = time.perf_counter_ns()
        res = fn()
        dt_ms = (time.perf_counter_ns() - t0) / 1e6
        samples_ms.append(dt_ms)
        if res > max_res:
            max_res = res
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    s_sorted = sorted(samples_ms)
    p50 = _percentile(s_sorted, 0.50)
    p95 = _percentile(s_sorted, 0.95)
    p99 = _percentile(s_sorted, 0.99)
    mean_ms = statistics.fmean(s_sorted)
    std_ms = statistics.stdev(s_sorted) if len(s_sorted) > 1 else 0.0
    ops_sec = 1000.0 / max(p50, 1e-9)
    mcells_sec = (cells_per_iter * ops_sec) / 1e6 if cells_per_iter > 0 else 0.0

    entry: Dict[str, Any] = {
        "kernel": name,
        "domain": domain,
        "iters": iters,
        "cells_per_iter": cells_per_iter,
        "p50_ms": round(p50, 4),
        "p95_ms": round(p95, 4),
        "p99_ms": round(p99, 4),
        "mean_ms": round(mean_ms, 4),
        "std_ms": round(std_ms, 4),
        "min_ms": round(s_sorted[0], 4),
        "throughput_ops_s": round(ops_sec, 1),
        "throughput_mcells_s": round(mcells_sec, 3),
        "peak_alloc_kib": round(peak_bytes / 1024.0, 2),
        "verified_residual": float(f"{max_res:.3e}"),
    }
    if fvm_baseline_ms is not None:
        entry["fvm_baseline_ms"] = round(fvm_baseline_ms, 2)
        entry["speedup_vs_fvm"] = round(fvm_baseline_ms / max(p50, 1e-9), 1)
    return entry


def run_cpu_benchmark(
    repo_root: Path | None = None,
    quick: bool = False,
    write_output: bool = True,
) -> Dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[2]
    t_start = time.perf_counter()

    # Load real datasets
    bundle = json.loads((root / "thermal-twin/data/surrogate_bundle.json").read_text("utf8"))
    qc = json.loads((root / "assets/v3/quantum-cfd-data.json").read_text("utf8"))

    # 1. Real 5-Member PyTorch POD Forward Pass (Thermal-Twin)
    p_sample = [2150.0, 2.4, 34.0, 0.34, 0.22, 2.8, 0.08, 0.9, 0.12, 0.05]

    def k_thermal_net() -> float:
        ev = _eval_thermal_ensemble(bundle, p_sample)
        return abs(ev["t_out_exact"] - (34.0 + 2150.0 / ((2.4 / 60000.0) * 994.0 * 4179.0)))

    # 2. DykstraAdmissibleProjector on full 576-cell (24x24) Cold Plate
    n576 = 576
    out_cols = [j * 24 for j in range(24)] + [j * 24 + 23 for j in range(24)]
    a_576 = [[1.0 / len(out_cols) if i in out_cols else 0.0 for i in range(n576)]]
    tin_c = 34.0
    tout_c = 46.85
    proj_dyk = DykstraAdmissibleProjector(
        OrthogonalConservationProjector(a_576, [tout_c]),
        y_min=tin_c,
        max_iter=80,
    )
    raw_576 = [tin_c + 10.5 * (abs((k % 24) - 11.5) / 11.5) - 1.4 for k in range(n576)]

    def k_dykstra_576() -> float:
        y = proj_dyk(raw_576, b=[tout_c])
        out_m = sum(y[i] for i in out_cols) / len(out_cols)
        return abs(out_m - tout_c) / (tout_c - tin_c)

    # 3. 18 K Nonlinear Debye Enthalpy + Dykstra on REAL 112-cell Cryo-TPMS ood1 fluid outlet
    fld = qc["ml_fields"]["ood1"]
    nx_c, ny_c = fld["nx"], fld["ny"]
    solid_c = fld["solid"]
    t_true_c = fld["T_true"]
    t_unet_c = fld["T_unet"]
    out_idx_c = [j * nx_c + i for j in range(ny_c) for i in range(nx_c - 4, nx_c) if solid_c[j * nx_c + i] == 0]

    def cp_debye(t_k: float) -> float:
        u = max(4.0, t_k) / 30.0
        u3 = u * u * u
        return 1800.0 + 3400.0 * (u3 / (1.0 + u3))

    def h_debye(t_k: float) -> float:
        n_seg = 24
        step = (t_k - 10.0) / n_seg
        acc = cp_debye(10.0) + cp_debye(t_k)
        for s_i in range(1, n_seg):
            acc += (4.0 if s_i % 2 else 2.0) * cp_debye(10.0 + s_i * step)
        return acc * step / 3.0

    proj_cryo = NonlinearEnthalpyProjector(
        [1.0 / len(out_idx_c)] * len(out_idx_c), cp_debye, h_debye, t_min_k=4.0, t_max_k=500.0
    )
    t_in_cryo = min(t_true_c[k] for k in range(nx_c * ny_c) if solid_c[k] == 0)
    h_in_cryo = h_debye(t_in_cryo)
    h_tgt_cryo = sum(h_debye(t_true_c[k]) for k in out_idx_c) / len(out_idx_c)
    q_cryo = h_tgt_cryo - h_in_cryo
    t_unet_out = [t_unet_c[k] for k in out_idx_c]

    def k_cryo_debye() -> float:
        y = proj_cryo(t_unet_out, q_total_w=q_cryo, m_dot_kgs=1.0, t_in_k=t_in_cryo)
        h_post = sum(h_debye(v) for v in y) / len(y)
        return abs(h_post - h_tgt_cryo) / max(1.0, abs(h_tgt_cryo))

    # 4. Full 192x64 (12,288 cells) 2D Non-Periodic MAC Staggered Curl + Div Audit (Fusion MHD resolution)
    nx_m, ny_m = 192, 64
    dx_m, dy_m = 0.0025, 0.0018
    psi_2d = [
        [math.sin(math.pi * i / nx_m) * math.sin(math.pi * j / ny_m) + 0.25 * (j / ny_m) for j in range(ny_m + 1)]
        for i in range(nx_m + 1)
    ]
    psi_inf = max(max(abs(v) for v in row) for row in psi_2d)
    mac = MACCurl2D(dx=dx_m, dy=dy_m)

    def k_mac_2d() -> float:
        u_f, v_f = mac(psi_2d)
        div_g = discrete_div_mac_2d(u_f, v_f, dx=dx_m, dy=dy_m)
        dmax = max(max(abs(v) for v in row) for row in div_g)
        return (dmax * dx_m * dy_m) / psi_inf

    # 5. Full 16x16x16 (4,096 cells) 3D Yee Vector-Potential Curl + 3D Div Audit
    nx3, ny3, nz3 = 16, 16, 16
    dx3 = 0.005
    ax = [[[math.sin(0.2 * i + 0.1 * j) * math.cos(0.15 * k) for k in range(nz3 + 1)] for j in range(ny3 + 1)] for i in range(nx3)]
    ay = [[[math.cos(0.15 * i) * math.sin(0.2 * j + 0.1 * k) for k in range(nz3 + 1)] for j in range(ny3)] for i in range(nx3 + 1)]
    az = [[[math.sin(0.1 * i + 0.2 * k) * math.cos(0.15 * j) for k in range(nz3)] for j in range(ny3 + 1)] for i in range(nx3 + 1)]
    yee = YeeCurl3D(dx=dx3, dy=dx3, dz=dx3)

    def k_yee_3d() -> float:
        bx, by, bz = yee(ax, ay, az)
        div3 = discrete_div_yee_3d(bx, by, bz, dx=dx3, dy=dx3, dz=dx3)
        return max(max(max(abs(v) for v in col) for col in plane) for plane in div3)

    # 6. End-to-end Split-Conformal OOD Gate + SHA-256 PhysicsCertificate Sign & Verify
    bounds = bundle["meta"]["id_bounds"]
    x_tr = [[lo + ((i * 37 + j * 13) % 100) / 100.0 * (hi - lo) for j, (lo, hi) in enumerate(bounds)] for i in range(40)]
    x_cal = [[lo + ((i * 53 + j * 29) % 100) / 100.0 * (hi - lo) for j, (lo, hi) in enumerate(bounds)] for i in range(25)]
    gate = SplitConformalOODGate(alpha=0.05).fit(x_tr, x_cal)

    def k_gate_cert() -> float:
        dec = gate.evaluate(p_sample)
        cert = PhysicsCertificate(
            regime="cold_plate_cht",
            status=dec.status,
            inputs={"Q_W": 2150.0, "V_lpm": 2.4},
            conservation_residuals={"energy_leak_pct": 1.2e-13},
            ood_metrics={"composite": dec.composite_score, "threshold": dec.threshold},
        ).seal()
        return 0.0 if cert.verify() else 1.0

    scale = 0.25 if quick else 1.0
    kernels = [
        _time_kernel("Thermal 5-Net PyTorch POD", "Thermal CHT", k_thermal_net, max(2, int(8 * scale)), max(5, int(40 * scale)), 576, 25.97),
        _time_kernel("Dykstra 2D Admissible Projector", "Thermal CHT", k_dykstra_576, max(2, int(8 * scale)), max(5, int(50 * scale)), 576, 25.97),
        _time_kernel("18 K Debye Nonlinear h(T) + Dykstra", "Cryo-TPMS 18K", k_cryo_debye, max(1, int(4 * scale)), max(3, int(16 * scale)), len(out_idx_c), 6777.67),
        _time_kernel("2D MAC Staggered Curl (192×64)", "10T Fusion MHD", k_mac_2d, max(1, int(3 * scale)), max(3, int(12 * scale)), nx_m * ny_m, 14080.07),
        _time_kernel("3D Yee Vector-Potential Curl (16³)", "3D EM / MHD", k_yee_3d, max(1, int(3 * scale)), max(3, int(12 * scale)), nx3 * ny3 * nz3, 14080.07),
        _time_kernel("Split-Conformal Gate + SHA-256 Cert", "Runtime Firewall", k_gate_cert, max(5, int(20 * scale)), max(20, int(160 * scale)), 10, None),
    ]

    report: Dict[str, Any] = {
        "schema": "periastra.lawbench.cpu_bench.v1",
        "hardware": {
            "cpu_brand": _detect_cpu_brand(),
            "architecture": platform.machine(),
            "logical_cores": os.cpu_count() or 1,
            "os": f"{platform.system()} {platform.release()}",
            "runtime": f"CPython {platform.python_version()} (pure float64 stdlib, single-thread)",
        },
        "total_bench_wall_s": round(time.perf_counter() - t_start, 3),
        "kernels": kernels,
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report["bench_sha256"] = hashlib.sha256(canonical).hexdigest()

    if write_output:
        res_dir = root / "periastra-guard" / "results"
        res_dir.mkdir(parents=True, exist_ok=True)
        (res_dir / "cpu_benchmark_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    return report


if __name__ == "__main__":
    out = run_cpu_benchmark(quick=False, write_output=True)
    print(json.dumps(out, indent=2))

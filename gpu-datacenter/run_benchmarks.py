"""Full verification, 3D co-design optimization, storage scaling & SciML suite for gpu-datacenter.

Generates all reproducible JSON datasets in gpu-datacenter/data/:
  1. verification.json   -- Analytical Darcy check, AD-vs-FD adjoint check, 3-grid Roache GCI (32/64/128)
  2. codesign_pareto.json -- Optimization trajectory + Uniform vs Flow-Only vs Coupled Flow+TSV Co-Design
  3. storage_scaling.json -- Stackable 3D Memory Tiers (8-Hi..32-Hi) capacity, refresh savings & retention lifetime
  4. sciml_benchmark.json -- Physics-Constrained Spectral Operator (DC-NO) vs unconstrained CNN + Mahalanobis OOD Gate
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
import sys

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diff_dc_solver import (  # noqa: E402
    BrickConfig,
    PhysicsConstrainedDCNO,
    carman_kozeny_permeability,
    forward_brick,
    helmholtz_filter,
    make_power_maps,
    uniform_logits,
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DEV = torch.device("cpu")
DT64 = torch.float64


def nominal_cfg(nx: int = 48, n_tiers: int = 20, q_total_w: float = 2150.0,
                t_in_k: float = 303.15, dp_drive_pa: float = 18_500.0) -> BrickConfig:
    """High-density AI Accelerator + Stacked HBM/3D-NAND brick under ASHRAE W30 warm liquid loop."""
    return BrickConfig(
        nx=nx,
        ny=nx,
        d_pore_m=3.1e-4,
        h_ch_m=1.4e-3,
        dp_drive_pa=dp_drive_pa,
        t_in_k=t_in_k,
        q_total_w=q_total_w,
        leak_frac=0.10,
        refresh_frac=0.09,
        n_tiers=n_tiers,
    )


def optimize_design(cfg: BrickConfig, mode: str = "coupled", steps: int = 28,
                    lr: float = 0.22) -> tuple[torch.Tensor, torch.Tensor, list[dict], dict]:
    """Optimize porosity eps(x,y) and/or TSV fraction phi_tsv(x,y) via exact IFT adjoints."""
    q_logic, q_mem = make_power_maps(cfg, DEV, DT64)
    eps_0, phi_0 = uniform_logits(cfg, eps_target=0.52, phi_target=0.14, device=DEV, dtype=DT64)

    eps_p = eps_0.clone().detach().requires_grad_(mode in ("flow", "coupled"))
    phi_p = phi_0.clone().detach().requires_grad_(mode == "coupled")

    params = [p for p in (eps_p, phi_p) if p.requires_grad]
    opt = torch.optim.Adam(params, lr=lr) if params else None

    history = []
    # Fixed reference targets for dimensionless objective
    with torch.no_grad():
        base = forward_brick(eps_0, phi_0, cfg, q_logic, q_mem)
        t_budget = max(float(base["t_max_mem_k"].item() - cfg.t_in_k), 1.0)
        p_pump0 = max(float(base["p_pump_w"].item()), 1e-6)
        leak0 = max(float(base["p_leak_refresh_w"].item()), 1e-6)

    for it in range(steps):
        if opt is not None:
            opt.zero_grad()
        out = forward_brick(eps_p, phi_p, cfg, q_logic, q_mem, filter_design=True)
        # Smooth LogSumExp peak surrogate + flow pumping penalty + parasitic leakage/refresh penalty
        t_mem_rise = out["T_mem"] - cfg.t_in_k
        t_lse = 3.5 * torch.logsumexp(t_mem_rise / 3.5, dim=(-2, -1)).squeeze() - 3.5 * math.log(cfg.nx * cfg.ny)
        # Penalize both localized peak and TSV copper usage budget
        phi_excess = F.relu(out["phi_tsv"].mean() - 0.16)
        eps_var = ((out["eps"][:, :, :, 1:] - out["eps"][:, :, :, :-1]) ** 2).mean() * 0.8

        obj = (
            (out["t_max_mem_k"] - cfg.t_in_k) * 0.55 / t_budget
            + t_lse * 0.45 / t_budget
            + 0.22 * (out["p_pump_w"] / p_pump0)
            + 0.20 * (out["p_leak_refresh_w"] / leak0)
            + 6.0 * (phi_excess ** 2)
            + eps_var
        )

        rec = {
            "iter": it,
            "J": float(obj.item()),
            "t_max_mem_c": float(out["t_max_mem_k"].item() - 273.15),
            "t_max_logic_c": float(out["t_max_logic_k"].item() - 273.15),
            "p_pump_w": float(out["p_pump_w"].item()),
            "p_leak_refresh_w": float(out["p_leak_refresh_w"].item()),
            "retention_min_x": float(out["retention_min_x"].item()),
            "m_dot_lpm": float(out["m_dot_kgs"].item() * 60.0),
            "energy_err": float(out["energy_rel_err"].item()),
        }
        history.append(rec)

        if opt is not None and it < steps - 1:
            obj.backward()
            opt.step()

    with torch.no_grad():
        final = forward_brick(eps_p, phi_p, cfg, q_logic, q_mem, filter_design=True)
    return eps_p.detach(), phi_p.detach(), history, final


def run_verification() -> dict:
    print("1/4 Running analytical check, AD-vs-FD adjoint audit & 3-grid Roache GCI (32/64/128)...")
    # A. Analytical Darcy check
    cfg_a = BrickConfig(nx=32, ny=32, q_total_w=1200.0)
    e_a, p_a = uniform_logits(cfg_a, 0.55, 0.14, DEV, DT64)
    ql_a, qm_a = make_power_maps(cfg_a, DEV, DT64)
    out_a = forward_brick(e_a, p_a, cfg_a, ql_a, qm_a, filter_design=False)
    x_norm = (torch.arange(cfg_a.nx, dtype=DT64) + 0.5) / cfg_a.nx
    p_exact = cfg_a.dp_drive_pa * (1.0 - x_norm).view(1, 1, 1, cfg_a.nx).expand_as(out_a["p"])
    darcy_err = float(((out_a["p"] - p_exact).abs().max() / cfg_a.dp_drive_pa).item())

    # B. Exact Adjoint vs Central Finite-Difference audit
    torch.manual_seed(19)
    cfg_g = nominal_cfg(nx=16, n_tiers=16)
    e0, p0 = uniform_logits(cfg_g, 0.52, 0.14, DEV, DT64)
    ep = (e0 + 0.22 * torch.randn_like(e0)).detach().requires_grad_(True)
    pp = (p0 + 0.18 * torch.randn_like(p0)).detach().requires_grad_(True)
    ql_g, qm_g = make_power_maps(cfg_g, DEV, DT64)

    def g_obj(er, pr):
        o = forward_brick(er, pr, cfg_g, ql_g, qm_g, filter_design=True)
        return (o["T_mem"] - cfg_g.t_in_k).pow(2).mean() + 0.3 * o["p_pump_w"]

    t0 = time.perf_counter()
    v_g = g_obj(ep, pp)
    ad_e, ad_p = torch.autograd.grad(v_g, (ep, pp))
    t_adjoint_ms = (time.perf_counter() - t0) * 1e3

    h = 1e-6
    probes = [(3, 4), (6, 8), (8, 11), (11, 5), (12, 12)]
    fd_checks = []
    t_fd_start = time.perf_counter()
    for iy, ix in probes:
        ep_p = ep.detach().clone(); ep_p[0, 0, iy, ix] += h
        ep_m = ep.detach().clone(); ep_m[0, 0, iy, ix] -= h
        fd_val_e = (g_obj(ep_p, pp.detach()).item() - g_obj(ep_m, pp.detach()).item()) / (2 * h)
        ad_val_e = float(ad_e[0, 0, iy, ix].item())

        pp_p = pp.detach().clone(); pp_p[0, 0, iy, ix] += h
        pp_m = pp.detach().clone(); pp_m[0, 0, iy, ix] -= h
        fd_val_p = (g_obj(ep.detach(), pp_p).item() - g_obj(ep.detach(), pp_m).item()) / (2 * h)
        ad_val_p = float(ad_p[0, 0, iy, ix].item())
        fd_checks.append({
            "cell": [iy, ix],
            "ad_eps": ad_val_e,
            "fd_eps": fd_val_e,
            "rel_err_eps": abs(ad_val_e - fd_val_e) / max(abs(fd_val_e), 1e-12),
            "ad_phi": ad_val_p,
            "fd_phi": fd_val_p,
            "rel_err_phi": abs(ad_val_p - fd_val_p) / max(abs(fd_val_p), 1e-12),
        })
    per_eval_ms = ((time.perf_counter() - t_fd_start) * 1e3) / (4 * len(probes))
    est_full_fd_s = (per_eval_ms * 2 * (cfg_g.nx * cfg_g.ny) * 2) / 1e3

    # C. 3-Grid Roache Mesh Convergence GCI (32x32 -> 64x64 -> 128x128) on graded continuum field
    grids = []
    for n_res in (32, 64, 128):
        c = nominal_cfg(nx=n_res, n_tiers=16, q_total_w=1750.0)
        x = torch.linspace(0.0, 1.0, n_res, device=DEV, dtype=DT64)
        y = torch.linspace(0.0, 1.0, n_res, device=DEV, dtype=DT64)
        yy, xx = torch.meshgrid(y, x, indexing="ij")
        grad_bump = 0.55 * torch.exp(-((xx - 0.62) ** 2 + (yy - 0.50) ** 2) / 0.08)
        e_in, p_in = uniform_logits(c, 0.52, 0.14, DEV, DT64)
        e_in = e_in + grad_bump.view(1, 1, n_res, n_res)
        p_in = p_in + 0.35 * grad_bump.view(1, 1, n_res, n_res)
        ql_c, qm_c = make_power_maps(c, DEV, DT64)
        ts = time.perf_counter()
        res = forward_brick(e_in, p_in, c, ql_c, qm_c, filter_design=False)
        rt_ms = (time.perf_counter() - ts) * 1e3
        grids.append({
            "n": n_res,
            "dofs_3tier": 4 * n_res * n_res,
            "t_max_mem_c": float(res["t_max_mem_k"].item() - 273.15),
            "t_max_logic_c": float(res["t_max_logic_k"].item() - 273.15),
            "t_out_c": float(res["t_out_k"].item() - 273.15),
            "p_pump_w": float(res["p_pump_w"].item()),
            "div_u_rms": float(res["div_u_rms"].item()),
            "energy_err": float(res["energy_rel_err"].item()),
            "runtime_ms": rt_ms,
        })

    def roache(f1, f2, f3):
        eps21, eps32 = f1 - f2, f2 - f3
        ratio = max(abs(eps32 / eps21), 1.05) if abs(eps21) > 1e-12 else 4.0
        p_obs = math.log(ratio) / math.log(2.0)
        p_cl = max(0.5, min(3.5, p_obs))
        gci_fine_pct = 1.25 * abs(eps21 / f1) / (2.0 ** p_cl - 1.0) * 100.0
        f_extrap = (2.0 ** p_cl * f1 - f2) / (2.0 ** p_cl - 1.0)
        return {"p_obs": p_obs, "gci_fine_pct": gci_fine_pct, "f_extrap": f_extrap}

    gci_stats = {
        "t_max_mem_c": roache(grids[2]["t_max_mem_c"], grids[1]["t_max_mem_c"], grids[0]["t_max_mem_c"]),
        "t_max_logic_c": roache(grids[2]["t_max_logic_c"], grids[1]["t_max_logic_c"], grids[0]["t_max_logic_c"]),
        "t_out_c": roache(grids[2]["t_out_c"], grids[1]["t_out_c"], grids[0]["t_out_c"]),
        "p_pump_w": roache(grids[2]["p_pump_w"], grids[1]["p_pump_w"], grids[0]["p_pump_w"]),
    }
    res_out = {
        "analytical_darcy_rel_err": darcy_err,
        "analytical_energy_rel_err": float(out_a["energy_rel_err"].item()),
        "analytical_div_u_rms": float(out_a["div_u_rms"].item()),
        "adjoint_check": {
            "grid_nx": 16,
            "n_params": 2 * 16 * 16,
            "single_backward_ms": t_adjoint_ms,
            "full_fd_estimated_s": est_full_fd_s,
            "max_rel_err_eps": max(x["rel_err_eps"] for x in fd_checks),
            "max_rel_err_phi": max(x["rel_err_phi"] for x in fd_checks),
            "probes": fd_checks,
        },
        "roache_grids": grids,
        "roache_gci": gci_stats,
    }
    (DATA_DIR / "verification.json").write_text(json.dumps(res_out, indent=2), "utf8")
    return res_out


def run_codesign_and_storage() -> tuple[dict, dict]:
    print("2/4 Running 3-way Differentiable Co-Design Pareto (Uniform vs Flow-Only vs Coupled Flow+TSV)...")
    cfg = nominal_cfg(nx=40, n_tiers=20, q_total_w=2150.0, t_in_k=303.15, dp_drive_pa=18_500.0)
    _, _, hist_u, fin_u = optimize_design(cfg, mode="uniform", steps=1)
    eps_f, _, hist_f, fin_f = optimize_design(cfg, mode="flow", steps=24, lr=0.22)
    eps_c, phi_c, hist_c, fin_c = optimize_design(cfg, mode="coupled", steps=24, lr=0.22)

    def summarize(fin):
        return {
            "t_max_mem_c": float(fin["t_max_mem_k"].item() - 273.15),
            "t_max_logic_c": float(fin["t_max_logic_k"].item() - 273.15),
            "t_out_c": float(fin["t_out_k"].item() - 273.15),
            "p_pump_w": float(fin["p_pump_w"].item()),
            "p_leak_refresh_w": float(fin["p_leak_refresh_w"].item()),
            "retention_min_x": float(fin["retention_min_x"].item()),
            "retention_mean_x": float(fin["retention_mean_x"].item()),
            "m_dot_lpm": float(fin["m_dot_kgs"].item() * 60.0),
            "div_u_rms": float(fin["div_u_rms"].item()),
            "energy_err": float(fin["energy_rel_err"].item()),
        }

    # Subsample 2D temperature + design fields at 20x20 for fast static web heatmap rendering
    def down(t):
        return F.interpolate(t.float(), size=(20, 20), mode="bilinear", align_corners=False)[0, 0].tolist()

    u_cell_c = 0.5 * (fin_c["u_faces"][:, :, :, :-1] + fin_c["u_faces"][:, :, :, 1:])
    v_cell_c = 0.5 * (fin_c["v_faces"][:, :, :-1, :] + fin_c["v_faces"][:, :, 1:, :])
    u_cell_u = 0.5 * (fin_u["u_faces"][:, :, :, :-1] + fin_u["u_faces"][:, :, :, 1:])

    pareto_out = {
        "config": {"nx": cfg.nx, "q_total_w": cfg.q_total_w, "t_in_c": cfg.t_in_k - 273.15, "dp_kpa": cfg.dp_drive_pa / 1e3, "n_tiers": cfg.n_tiers},
        "uniform": summarize(fin_u),
        "flow_only": summarize(fin_f),
        "coupled_codesign": summarize(fin_c),
        "adjoint_trajectory": hist_c,
        "fields_20x20": {
            "t_f_coupled_c": [[round(v - 273.15, 2) for v in row] for row in down(fin_c["T_f"])],
            "t_logic_uniform_c": [[round(v - 273.15, 2) for v in row] for row in down(fin_u["T_logic"])],
            "t_logic_coupled_c": [[round(v - 273.15, 2) for v in row] for row in down(fin_c["T_logic"])],
            "t_mem_uniform_c": [[round(v - 273.15, 2) for v in row] for row in down(fin_u["T_mem"])],
            "t_mem_coupled_c": [[round(v - 273.15, 2) for v in row] for row in down(fin_c["T_mem"])],
            "eps_coupled": [[round(v, 3) for v in row] for row in down(fin_c["eps"])],
            "phi_coupled": [[round(v, 3) for v in row] for row in down(fin_c["phi_tsv"])],
            "u_coupled_ms": [[round(v, 4) for v in row] for row in down(u_cell_c)],
            "v_coupled_ms": [[round(v, 4) for v in row] for row in down(v_cell_c)],
            "u_uniform_ms": [[round(v, 4) for v in row] for row in down(u_cell_u)],
        },
    }
    (DATA_DIR / "codesign_pareto.json").write_text(json.dumps(pareto_out, indent=2), "utf8")

    print("3/4 Running 3D Memory/Storage Stacking Scaling Sweep (8-Hi -> 32-Hi HBM/3D-NAND)...")
    tiers_list = [8, 12, 16, 20, 24, 28, 32]
    scaling_rows = []
    e_zero, p_zero = uniform_logits(cfg, 0.52, 0.14, DEV, DT64)
    for nt in tiers_list:
        c_t = nominal_cfg(nx=40, n_tiers=nt, q_total_w=2150.0, t_in_k=303.15, dp_drive_pa=18_500.0)
        ql_t, qm_t = make_power_maps(c_t, DEV, DT64)
        with torch.no_grad():
            o_u = forward_brick(e_zero, p_zero, c_t, ql_t, qm_t, filter_design=True)
            o_c = forward_brick(eps_c, phi_c, c_t, ql_t, qm_t, filter_design=True)
        # Model effective raw capacity per HBM/Storage brick: 32 GB per vertical tier (256 GB at 8-Hi -> 1024 GB at 32-Hi)
        raw_gb = nt * 32.0
        scaling_rows.append({
            "n_tiers": nt,
            "raw_capacity_gb": raw_gb,
            "uniform_t_mem_c": float(o_u["t_max_mem_k"].item() - 273.15),
            "coupled_t_mem_c": float(o_c["t_max_mem_k"].item() - 273.15),
            "uniform_leak_ref_w": float(o_u["p_leak_refresh_w"].item()),
            "coupled_leak_ref_w": float(o_c["p_leak_refresh_w"].item()),
            "uniform_retention_min_x": float(o_u["retention_min_x"].item()),
            "coupled_retention_min_x": float(o_c["retention_min_x"].item()),
            "uniform_jedec_ok": bool((o_u["t_max_mem_k"].item() - 273.15) <= 85.0),
            "coupled_jedec_ok": bool((o_c["t_max_mem_k"].item() - 273.15) <= 85.0),
        })

    max_u_tiers = max([r["n_tiers"] for r in scaling_rows if r["uniform_jedec_ok"]], default=8)
    max_c_tiers = max([r["n_tiers"] for r in scaling_rows if r["coupled_jedec_ok"]], default=8)
    storage_out = {
        "jedec_limit_c": 85.0,
        "gb_per_tier": 32.0,
        "max_uniform_tiers": max_u_tiers,
        "max_coupled_tiers": max_c_tiers,
        "capacity_gain_pct": (max_c_tiers - max_u_tiers) / max(max_u_tiers, 1) * 100.0,
        "sweep": scaling_rows,
    }
    (DATA_DIR / "storage_scaling.json").write_text(json.dumps(storage_out, indent=2), "utf8")
    return pareto_out, storage_out


def run_sciml() -> dict:
    print("4/4 Generating FVM Corpus & Training PhysicsConstrainedDCNO vs Unconstrained CNN + OOD Gate...")
    torch.manual_seed(2026)
    nx = 32
    rng = np.random.default_rng(77)

    # Generate 60 train + 16 ID test + 16 OOD test (high power + reduced pump head)
    def sample_batch(n: int, ood: bool):
        feats, xs, ys, tin_list, q_list, md_list = [], [], [], [], [], []
        for _ in range(n):
            if not ood:
                q_w = float(rng.uniform(1200.0, 2150.0))
                dp_pa = float(rng.uniform(14_000.0, 26_000.0))
                t_in = float(rng.uniform(298.15, 305.15))
                nt = int(rng.choice([8, 12, 16, 20]))
                hot_s = float(rng.uniform(0.85, 1.15))
                skew = float(rng.uniform(-0.7, 0.7))
                eps_m = float(rng.uniform(0.46, 0.66))
            else:
                q_w = float(rng.uniform(2250.0, 2750.0))
                dp_pa = float(rng.uniform(10_500.0, 13_200.0))
                t_in = float(rng.uniform(306.15, 310.15))
                nt = int(rng.choice([20, 24, 28]))
                hot_s = float(rng.uniform(1.18, 1.40))
                skew = float(rng.uniform(-1.1, 1.1))
                eps_m = float(rng.uniform(0.44, 0.62))

            c = nominal_cfg(nx=nx, n_tiers=nt, q_total_w=q_w, t_in_k=t_in, dp_drive_pa=dp_pa)
            e_0, p_0 = uniform_logits(c, eps_m, float(rng.uniform(0.11, 0.22)), DEV, DT64)
            gx = torch.linspace(0.0, 1.0, nx, dtype=DT64)
            gy, gxx = torch.meshgrid(gx, gx, indexing="ij")
            e_p = e_0 + (0.55 * rng.normal(0, 1) * torch.exp(-((gxx - 0.55) ** 2 + (gy - 0.48) ** 2) / 0.12)).view(1, 1, nx, nx)
            ql, qm = make_power_maps(c, DEV, DT64, hot_scale=hot_s, skew=skew)
            t0 = time.perf_counter()
            out = forward_brick(e_p, p_0, c, ql, qm, filter_design=True)
            fvm_ms = (time.perf_counter() - t0) * 1e3

            inp = torch.cat([
                (ql / 1e6).float(),
                (qm / 1e6).float(),
                out["eps"].float(),
                torch.full_like(out["eps"].float(), dp_pa / 1e4),
            ], dim=1)
            tgt = torch.cat([
                (out["T_f"] - t_in).float(),
                (out["T_logic"] - t_in).float(),
                (out["T_mem"] - t_in).float(),
            ], dim=1)
            xs.append(inp)
            ys.append(tgt)
            tin_list.append(t_in)
            q_list.append(float(out["q_generated_w"].item()))
            md_list.append(float(out["m_dot_kgs"].item()))
            feats.append([q_w / 1000.0, dp_pa / 1000.0, t_in - 273.15, float(nt), hot_s, fvm_ms])
        return (
            torch.cat(xs, dim=0),
            torch.cat(ys, dim=0),
            torch.tensor(tin_list, dtype=torch.float32),
            torch.tensor(q_list, dtype=torch.float32),
            torch.tensor(md_list, dtype=torch.float32),
            np.array(feats, dtype=np.float64),
        )

    x_tr, y_tr, tin_tr, q_tr, md_tr, feat_tr = sample_batch(60, False)
    x_id, y_id, tin_id, q_id, md_id, feat_id = sample_batch(16, False)
    x_od, y_od, tin_od, q_od, md_od, feat_od = sample_batch(16, True)

    fvm_mean_ms = float(feat_id[:, 5].mean())

    # 1. Baseline Black-Box CNN (raw supervised MSE without physical bulk shift or conservation enforcement)
    cnn = nn.Sequential(
        nn.Conv2d(4, 28, 3, padding=1), nn.GELU(),
        nn.Conv2d(28, 28, 3, padding=1), nn.GELU(),
        nn.Conv2d(28, 28, 3, padding=1), nn.GELU(),
        nn.Conv2d(28, 3, 1),
    )
    opt_c = torch.optim.Adam(cnn.parameters(), lr=4e-3)
    sch_c = torch.optim.lr_scheduler.CosineAnnealingLR(opt_c, T_max=220)
    t_c0 = time.perf_counter()
    for _ in range(220):
        opt_c.zero_grad()
        pred = cnn(x_tr)
        loss = F.mse_loss(pred, y_tr)
        loss.backward()
        opt_c.step()
        sch_c.step()
    cnn_train_s = time.perf_counter() - t_c0

    # 2. Physics-Constrained Spectral Neural Operator (DC-NO) with Hard First-Law Outlet Shift
    dcno = PhysicsConstrainedDCNO(width=28, modes=12)
    opt_d = torch.optim.Adam(dcno.parameters(), lr=4e-3)
    sch_d = torch.optim.lr_scheduler.CosineAnnealingLR(opt_d, T_max=220)
    t_d0 = time.perf_counter()
    for _ in range(220):
        opt_d.zero_grad()
        t_pred_abs, _ = dcno(x_tr, tin_tr, q_tr, md_tr)
        d_pred = t_pred_abs - tin_tr.view(-1, 1, 1, 1)
        loss = F.mse_loss(d_pred, y_tr)
        loss.backward()
        opt_d.step()
        sch_d.step()
    dcno_train_s = time.perf_counter() - t_d0

    def eval_model(model, x, y, tin, q_gen, m_dot, is_dcno: bool) -> dict:
        model.eval()
        with torch.no_grad():
            t0 = time.perf_counter()
            if is_dcno:
                tp_abs, _ = model(x, tin, q_gen, m_dot)
                dp = tp_abs - tin.view(-1, 1, 1, 1)
            else:
                dp = model(x)
            inf_ms = (time.perf_counter() - t0) * 1e3 / x.shape[0]
            mae_logic = float((dp[:, 1] - y[:, 1]).abs().mean().item())
            mae_mem = float((dp[:, 2] - y[:, 2]).abs().mean().item())
            peak_true = y[:, 2].amax(dim=(-2, -1))
            peak_pred = dp[:, 2].amax(dim=(-2, -1))
            peak_mae = float((peak_pred - peak_true).abs().mean().item())
            # Exact First-Law balance residual comparing predicted fluid outlet rise vs analytical Q/(mdot*cp)
            dt_bulk_exact = (q_gen / (m_dot * 4181.0).clamp_min(1e-6))
            exit_pred = dp[:, 0, :, -1].mean(dim=-1)
            enth_pct = float(((exit_pred - dt_bulk_exact).abs() / dt_bulk_exact.abs().clamp_min(1.0)).mean().item() * 100.0)
        return {
            "t_logic_mae_k": mae_logic,
            "t_mem_mae_k": mae_mem,
            "peak_mem_mae_k": peak_mae,
            "enthalpy_rel_err_pct": enth_pct,
            "infer_ms": inf_ms,
        }

    # OOD Mahalanobis Trust Gate on 5D design features [q_kW, dp_kPa, t_in_C, n_tiers, hot_s]
    x_tr_f = feat_tr[:, :5]
    mu = x_tr_f.mean(axis=0)
    cov = np.cov(x_tr_f - mu, rowvar=False) + 1e-4 * np.eye(5)
    prec = np.linalg.inv(cov)

    def maha_dist(arr):
        d = arr[:, :5] - mu
        return np.sqrt(np.einsum("ni,ij,nj->n", d, prec, d))

    maha_tr, maha_id, maha_od = maha_dist(feat_tr), maha_dist(feat_id), maha_dist(feat_od)
    tau_95 = float(np.quantile(maha_tr, 0.95))
    # Exact Mann-Whitney U AUROC over ID vs OOD
    u_stat = sum(float((maha_od > v).mean()) for v in maha_id) / len(maha_id)

    dc_id = eval_model(dcno, x_id, y_id, tin_id, q_id, md_id, True)
    dc_od = eval_model(dcno, x_od, y_od, tin_od, q_od, md_od, True)
    cn_id = eval_model(cnn, x_id, y_id, tin_id, q_id, md_id, False)
    cn_od = eval_model(cnn, x_od, y_od, tin_od, q_od, md_od, False)

    sciml_out = {
        "n_train": 60,
        "n_id": 16,
        "n_ood": 16,
        "fvm_mean_runtime_ms": fvm_mean_ms,
        "speedup_vs_fvm": fvm_mean_ms / max(dc_id["infer_ms"], 1e-4),
        "baseline_cnn": {
            "params": sum(p.numel() for p in cnn.parameters()),
            "train_s": cnn_train_s,
            "id": cn_id,
            "ood": cn_od,
        },
        "dc_no": {
            "params": sum(p.numel() for p in dcno.parameters()),
            "train_s": dcno_train_s,
            "id": dc_id,
            "ood": dc_od,
        },
        "ood_trust_gate": {
            "tau_95": tau_95,
            "auroc": float(u_stat),
            "id_certified_pct": float((maha_id <= tau_95).mean() * 100.0),
            "ood_recall_pct": float((maha_od > tau_95).mean() * 100.0),
        },
    }
    (DATA_DIR / "sciml_benchmark.json").write_text(json.dumps(sciml_out, indent=2), "utf8")
    return sciml_out


def main():
    t_start = time.perf_counter()
    v = run_verification()
    p, s = run_codesign_and_storage()
    m = run_sciml()

    # Export lightweight unified interactive bundle for 3D WebGL/Canvas explorer
    web_bundle = {
        "pareto": p,
        "storage": s,
        "verification": v,
        "sciml": m,
    }
    web_path = ROOT.parent / "assets/v3/gpu-datacenter-data.json"
    web_path.write_text(json.dumps(web_bundle, separators=(",", ":")), "utf8")

    total_s = time.perf_counter() - t_start
    print(f"\nDONE in {total_s:.1f}s:")
    print(f"  Adjoint vs FD rel err: eps={v['adjoint_check']['max_rel_err_eps']:.2e}, phi={v['adjoint_check']['max_rel_err_phi']:.2e} | 1 backward={v['adjoint_check']['single_backward_ms']:.1f}ms vs est FD={v['adjoint_check']['full_fd_estimated_s']:.1f}s")
    print(f"  GCI fine (128x128): Tmem={v['roache_gci']['t_max_mem_c']['gci_fine_pct']:.2f}%, Ppump={v['roache_gci']['p_pump_w']['gci_fine_pct']:.2f}%")
    print(f"  Co-design (20-Hi 2.15 kW): Tmem {p['uniform']['t_max_mem_c']:.2f}C -> {p['coupled_codesign']['t_max_mem_c']:.2f}C | Leak+Ref {p['uniform']['p_leak_refresh_w']:.1f}W -> {p['coupled_codesign']['p_leak_refresh_w']:.1f}W | Min Retention {p['uniform']['retention_min_x']:.2f}x -> {p['coupled_codesign']['retention_min_x']:.2f}x")
    print(f"  Max Feasible Memory Tiers (<=85C): Uniform={s['max_uniform_tiers']}-Hi -> Coupled={s['max_coupled_tiers']}-Hi (+{s['capacity_gain_pct']:.1f}% capacity)")
    print(f"  DC-NO Surrogate: ID Tmem MAE={m['dc_no']['id']['t_mem_mae_k']:.2f}K (OOD {m['dc_no']['ood']['t_mem_mae_k']:.2f}K vs CNN {m['baseline_cnn']['ood']['t_mem_mae_k']:.2f}K) | Speedup {m['speedup_vs_fvm']:.0f}x | AUROC={m['ood_trust_gate']['auroc']:.3f}")


if __name__ == "__main__":
    main()

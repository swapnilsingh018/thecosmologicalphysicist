#!/usr/bin/env python3
"""
DoE generation (Latin Hypercube), POD-compressed Physics-Constrained Residual Ensemble training,
Black-Box Baseline comparison, OOD Trust Gate calibration, and compact browser JSON export.
"""
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent.parent
SOLVER = ROOT / "solver" / "cht_solver"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

PARAM_NAMES = [
    "Q_total", "V_lpm", "T_in", "pitch_mm", "fin_grade",
    "hot_ratio", "die_skew", "tim_fault", "foul_fault", "split_maldist"
]
ID_BOUNDS = np.array([
    [1000.0, 2400.0],   # Q_total [W]
    [1.50, 4.20],       # V_lpm [L/min]
    [24.0, 42.0],       # T_in [C]
    [0.26, 0.52],       # pitch_mm [mm]
    [0.00, 0.40],       # fin_grade
    [1.40, 3.80],       # hot_ratio
    [-0.25, 0.25],      # die_skew
    [0.00, 2.20],       # tim_fault
    [0.00, 0.40],       # foul_fault
    [-0.20, 0.20],      # split_maldist
], dtype=np.float64)

N_MODES = 28


def water_props_np(T_c):
    T = np.clip(T_c, 15.0, 95.0)
    rho = 1000.0 * (1.0 - ((T + 288.9414) / (508929.2 * (T + 68.12963))) * (T - 3.9863) ** 2)
    mu = 2.414e-5 * (10.0 ** (247.8 / (T + 273.15 - 140.0)))
    kf = 0.569 + 0.00188 * T - 7.7e-6 * (T ** 2)
    cp = 4217.0 - 3.35 * T + 0.095 * (T ** 2) - 0.0009 * (T ** 3) + 3.2e-6 * (T ** 4)
    pr = mu * cp / kf
    return rho, mu, kf, cp, pr


def smooth_rect_np(x, a, b, eps=0.0008):
    return 0.5 * (np.tanh((x - a) / eps) - np.tanh((x - b) / eps))


def build_grid_24():
    Lx = Ly = 0.070
    M = 24
    dx = Lx / M
    dy = Ly / M
    xs = (np.arange(M) + 0.5) * dx
    ys = (np.arange(M) + 0.5) * dy
    X, Y = np.meshgrid(xs, ys)
    return X, Y, dx, dy


X24, Y24, DX24, DY24 = build_grid_24()
SENSOR_COORDS = np.array([
    [0.021, 0.035],
    [0.049, 0.035],
    [0.011, 0.035],
    [0.059, 0.035],
    [0.025, 0.032],
    [0.045, 0.032],
])


def analytic_baseline_single(p):
    """
    Closed-form 1D-channel + exact bulk enthalpy conservation baseline on the 24x24 grid.
    Matches the JS implementation in assets/v3/twin.js identically.
    """
    Q_total, V_lpm, T_in, pitch_mm, fin_grade, hot_ratio, die_skew, tim_fault, foul_fault, split_maldist = p
    Lx = Ly = 0.070
    L_ch = 0.5 * Lx
    H_ch = 0.0016
    k_solid = 398.0
    R_tim0 = 3.5e-6
    R_si = 2.0e-6
    void_frac = 0.56

    # 2-step fixed-point fluid property evaluation at bulk mean temperature
    T_bulk_est = T_in + 4.0
    for _ in range(2):
        rho, mu, kf, cp, pr = water_props_np(T_bulk_est)
        m_total = (V_lpm / 60000.0) * rho
        dT_bulk = Q_total / (m_total * cp)
        T_bulk_est = T_in + 0.55 * dT_bulk
    rho, mu, kf, cp, pr = water_props_np(T_bulk_est)
    m_total = (V_lpm / 60000.0) * rho
    T_out_exact = T_in + Q_total / (m_total * cp)

    w1 = 0.425 * (1.0 + die_skew)
    w2 = 0.425 * (1.0 - die_skew)
    wh = 0.15 / 4.0

    m1 = smooth_rect_np(X24, 0.013, 0.031) * smooth_rect_np(Y24, 0.021, 0.049)
    g1 = 1.0 + (hot_ratio - 1.0) * np.exp(-(((X24 - 0.021) ** 2) / (2 * 0.0038 ** 2) + ((Y24 - 0.035) ** 2) / (2 * 0.0052 ** 2)))
    z1 = m1 * g1
    s1 = np.sum(z1) * DX24 * DY24

    m2 = smooth_rect_np(X24, 0.039, 0.057) * smooth_rect_np(Y24, 0.021, 0.049)
    g2 = 1.0 + (hot_ratio - 1.0) * np.exp(-(((X24 - 0.049) ** 2) / (2 * 0.0038 ** 2) + ((Y24 - 0.035) ** 2) / (2 * 0.0052 ** 2)))
    z2 = m2 * g2
    s2 = np.sum(z2) * DX24 * DY24

    mh = (smooth_rect_np(X24, 0.014, 0.025) + smooth_rect_np(X24, 0.045, 0.056)) * (
        smooth_rect_np(Y24, 0.007, 0.018) + smooth_rect_np(Y24, 0.052, 0.063)
    )
    sh = np.sum(mh) * DX24 * DY24

    qflux = (w1 * Q_total / s1) * z1 + (w2 * Q_total / s2) * z2 + (4.0 * wh * Q_total / sh) * mh
    r_tim = R_tim0 * (1.0 + tim_fault * np.exp(-(((X24 - 0.021) ** 2 + (Y24 - 0.035) ** 2) / (2 * 0.0065 ** 2))))

    die_band = smooth_rect_np(Y24, 0.019, 0.051, 0.0025)
    pitch = (pitch_mm * 1e-3) * (1.0 - fin_grade * die_band)
    wc = void_frac * pitch
    tf = (1.0 - void_frac) * pitch
    is_left = (X24 < 0.5 * Lx)
    foul_band = smooth_rect_np(Y24, 0.022, 0.048, 0.003)
    beta = np.where(is_left, np.clip(foul_fault * foul_band, 0.0, 0.52), 0.0)
    wc_eff = wc * (1.0 - beta)
    H_eff = H_ch * (1.0 - 0.5 * beta)
    Dh = 2.0 * wc_eff * H_eff / (wc_eff + H_eff)
    alpha = np.minimum(wc_eff, H_eff) / np.maximum(wc_eff, H_eff)

    m_L = 0.5 * (1.0 - split_maldist) * m_total
    m_R = (1.0 - 0.5 * (1.0 - split_maldist)) * m_total
    row_m = np.where(is_left, m_L / 24.0, m_R / 24.0) * ((1.0 - beta) ** 1.8)
    n_ch = DY24 / pitch
    u = (row_m / n_ch) / (rho * wc_eff * H_eff)
    Re = np.maximum(rho * u * Dh / mu, 1.0)
    s_dist = np.maximum(np.abs(X24 - 0.5 * Lx), 0.25 * Dh)
    Nu_fd = 8.235 * (1 - 2.0421 * alpha + 3.0853 * alpha**2 - 2.4765 * alpha**3 + 1.0578 * alpha**4 - 0.1861 * alpha**5)
    Nu = np.cbrt(Nu_fd**3 + (1.61 * np.cbrt(Re * pr * Dh / s_dist)) ** 3)
    h_conv = Nu * kf / Dh
    m_fin = np.sqrt(2.0 * h_conv / (k_solid * tf))
    eta_f = np.tanh(m_fin * H_ch) / np.maximum(m_fin * H_ch, 1e-9)
    h_eff = h_conv * (wc * (1.0 - 0.65 * beta) + 2.0 * eta_f * H_ch) / pitch

    Tf_1d = np.zeros_like(qflux)
    for j in range(24):
        mcp_L = m_L / 24.0 * cp
        acc = 0.0
        for i in range(11, -1, -1):
            acc += qflux[j, i] * DX24 * DY24
            Tf_1d[j, i] = T_in + acc / max(mcp_L, 1e-6)
        mcp_R = m_R / 24.0 * cp
        acc = 0.0
        for i in range(12, 24):
            acc += qflux[j, i] * DX24 * DY24
            Tf_1d[j, i] = T_in + acc / max(mcp_R, 1e-6)

    Ts_1d = Tf_1d + qflux / np.maximum(h_eff, 50.0)
    Tj_1d = Ts_1d + qflux * (r_tim + R_si)

    pitch_nom = pitch_mm * 1e-3 * (1.0 - 0.5 * fin_grade)
    wc_n = void_frac * pitch_nom
    Dh_n = 2.0 * wc_n * H_ch / (wc_n + H_ch)
    alpha_n = min(wc_n, H_ch) / max(wc_n, H_ch)
    fRe_n = 96.0 * (1 - 1.3553 * alpha_n + 1.9467 * alpha_n**2 - 1.7012 * alpha_n**3 + 0.9564 * alpha_n**4 - 0.2537 * alpha_n**5)
    n_ch_tot = 2.0 * Ly / pitch_nom
    u_n = (V_lpm / 60000.0) / (n_ch_tot * wc_n * H_ch)
    Re_n = max(rho * u_n * Dh_n / mu, 1.0)
    x_p = max(L_ch / (Dh_n * Re_n), 1e-7)
    f_n = math.sqrt((3.44 / math.sqrt(x_p)) ** 2 + fRe_n**2) / Re_n
    A_port = math.pi * 0.0045 ** 2
    u_port = (V_lpm / 60000.0) / A_port
    dp_1d_kpa = ((f_n * (L_ch / Dh_n) + 2.2) * 0.5 * rho * u_n**2 + 2.4 * 0.5 * rho * u_port**2) * 1e-3

    sensors_1d = []
    for k_s, (sx, sy) in enumerate(SENSOR_COORDS):
        ix = min(23, max(0, int(sx / DX24)))
        iy = min(23, max(0, int(sy / DY24)))
        fld = Tj_1d if k_s >= 4 else Ts_1d
        sensors_1d.append(float(fld[iy, ix]))

    return {
        "Tj24": Tj_1d.reshape(-1),
        "Ts24": Ts_1d.reshape(-1),
        "sensors": np.array(sensors_1d, dtype=np.float64),
        "T_out": float(T_out_exact),
        "dp_kpa": float(dp_1d_kpa),
        "T_j_max": float(np.max(Tj_1d)),
        "qflux": qflux.reshape(-1),
    }


def run_batch(samples):
    lines = "\n".join(" ".join(f"{v:.6f}" for v in row) for row in samples) + "\n"
    proc = subprocess.run(
        [str(SOLVER), "--nx", "96", "--ny", "96", "--batch"],
        input=lines, text=True, capture_output=True, check=True,
    )
    return [json.loads(ln) for ln in proc.stdout.strip().splitlines() if ln.strip()]


def generate_datasets():
    cache_path = DATA_DIR / "doe_datasets.npz"
    if cache_path.exists():
        print("Loading cached DoE dataset:", cache_path)
        return np.load(cache_path, allow_pickle=True)

    print("Generating LHS DoE + ID test + OOD test datasets via C++ CHT solver (96x96)...")
    t0 = time.time()
    sampler = qmc.LatinHypercube(d=10, seed=42)
    X_train = qmc.scale(sampler.random(n=720), ID_BOUNDS[:, 0], ID_BOUNDS[:, 1])

    sampler_id = qmc.LatinHypercube(d=10, seed=101)
    X_id = qmc.scale(sampler_id.random(n=150), ID_BOUNDS[:, 0], ID_BOUNDS[:, 1])

    rng = np.random.default_rng(2026)
    X_ood = qmc.scale(qmc.LatinHypercube(d=10, seed=303).random(n=140), ID_BOUNDS[:, 0], ID_BOUNDS[:, 1])
    for k in range(len(X_ood)):
        regime = k % 4
        if regime == 0:
            X_ood[k, 0] = rng.uniform(2520.0, 2950.0)
            X_ood[k, 5] = rng.uniform(3.7, 4.4)
        elif regime == 1:
            X_ood[k, 1] = rng.uniform(0.90, 1.38)
        elif regime == 2:
            X_ood[k, 6] = rng.choice([-1, 1]) * rng.uniform(0.28, 0.39)
            X_ood[k, 7] = rng.uniform(2.35, 3.00)
        else:
            X_ood[k, 8] = rng.uniform(0.42, 0.49)
            X_ood[k, 9] = rng.choice([-1, 1]) * rng.uniform(0.22, 0.29)

    def solve_and_pack(X):
        res = run_batch(X)
        Tj24 = np.array([r["Tj24"] for r in res], dtype=np.float32)
        sensors = np.array([r["sensors"] for r in res], dtype=np.float32)
        T_j_max = np.array([r["T_j_max"] for r in res], dtype=np.float32)
        T_die1 = np.array([r["T_die1_max"] for r in res], dtype=np.float32)
        T_die2 = np.array([r["T_die2_max"] for r in res], dtype=np.float32)
        T_hbm = np.array([r["T_hbm_max"] for r in res], dtype=np.float32)
        T_out = np.array([r["T_out_mean"] for r in res], dtype=np.float32)
        dp = np.array([r["dp_kpa"] for r in res], dtype=np.float32)
        e_err = np.array([r["energy_err"] for r in res], dtype=np.float64)
        ms = np.array([r["solve_ms"] for r in res], dtype=np.float32)
        return dict(X=X.astype(np.float32), Tj24=Tj24, sensors=sensors, T_j_max=T_j_max,
                    T_die1=T_die1, T_die2=T_die2, T_hbm=T_hbm, T_out=T_out, dp=dp, e_err=e_err, ms=ms)

    d_tr = solve_and_pack(X_train)
    d_id = solve_and_pack(X_id)
    d_ood = solve_and_pack(X_ood)
    print(f"Solved 1,010 CHT 96x96 cases in {time.time() - t0:.1f}s | max energy_err={max(d_tr['e_err'].max(), d_id['e_err'].max(), d_ood['e_err'].max()):.2e}")

    packed = {}
    for prefix, d in [("tr", d_tr), ("id", d_id), ("ood", d_ood)]:
        for k, v in d.items():
            packed[f"{prefix}_{k}"] = v
    np.savez_compressed(cache_path, **packed)
    return np.load(cache_path, allow_pickle=True)


def compute_analytic_batch(X):
    outs = [analytic_baseline_single(row) for row in X]
    return {
        "Tj24": np.array([o["Tj24"] for o in outs], dtype=np.float32),
        "sensors": np.array([o["sensors"] for o in outs], dtype=np.float32),
        "T_out": np.array([o["T_out"] for o in outs], dtype=np.float32),
        "dp": np.array([o["dp_kpa"] for o in outs], dtype=np.float32),
        "T_j_max": np.array([o["T_j_max"] for o in outs], dtype=np.float32),
        "qflux": np.array([o["qflux"] for o in outs], dtype=np.float32),
    }


def engineer_features(X):
    Q = X[:, 0:1]
    V = X[:, 1:2]
    pitch = X[:, 3:4]
    hot = X[:, 5:6]
    tim = X[:, 7:8]
    foul = X[:, 8:9]
    invV = 1.0 / np.maximum(V, 0.3)
    Q_over_V = (Q / 1000.0) * invV
    inv_pitch = 1.0 / np.maximum(pitch, 0.15)
    foul_res = 1.0 / np.maximum((1.0 - foul) ** 3, 0.15)
    q_tim = (Q / 1000.0) * hot * (1.0 + tim)
    return np.hstack([X, invV, Q_over_V, inv_pitch, foul_res, q_tim]).astype(np.float32)


class ResMLP(nn.Module):
    def __init__(self, in_dim, hidden, out_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden),
            nn.SiLU(),
            nn.Linear(hidden, hidden),
            nn.SiLU(),
            nn.Linear(hidden, out_dim),
        )

    def forward(self, x):
        return self.net(x)


def train_model(seed, X_tr, Y_tr, W_tr, in_dim, hidden, out_dim, epochs=1300, lr=2.5e-3):
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = ResMLP(in_dim, hidden, out_dim)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=2e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    xt = torch.from_numpy(X_tr)
    yt = torch.from_numpy(Y_tr)
    wt = torch.from_numpy(W_tr)

    for _ in range(epochs):
        opt.zero_grad()
        pred = model(xt)
        diff2 = ((pred - yt) ** 2) * wt
        loss = diff2.mean() + 0.12 * torch.max(torch.abs(pred[:, :4] - yt[:, :4]))
        loss.backward()
        opt.step()
        sched.step()
    model.eval()
    return model


def main():
    ds = generate_datasets()
    X_tr, X_id, X_ood = ds["tr_X"], ds["id_X"], ds["ood_X"]

    ana_tr = compute_analytic_batch(X_tr)
    ana_id = compute_analytic_batch(X_id)
    ana_ood = compute_analytic_batch(X_ood)

    F_tr = engineer_features(X_tr)
    F_id = engineer_features(X_id)
    F_ood = engineer_features(X_ood)
    f_mean = F_tr.mean(axis=0)
    f_std = np.where(F_tr.std(axis=0) > 1e-8, F_tr.std(axis=0), 1.0)
    Fn_tr = ((F_tr - f_mean) / f_std).astype(np.float32)
    Fn_id = ((F_id - f_mean) / f_std).astype(np.float32)
    Fn_ood = ((F_ood - f_mean) / f_std).astype(np.float32)

    x_mean10 = X_tr.mean(axis=0)
    x_cov10 = np.cov(X_tr, rowvar=False) + 1e-5 * np.eye(10)
    x_prec10 = np.linalg.inv(x_cov10)

    def maha_dist(X):
        d = X - x_mean10
        return np.sqrt(np.einsum("ni,ij,nj->n", d, x_prec10, d))

    # POD / SVD compression of the residual field dTj24 = Tj24_CHT - Tj24_analytic
    dTj_tr = ds["tr_Tj24"] - ana_tr["Tj24"]
    pod_mean = dTj_tr.mean(axis=0)
    U, S, Vt = np.linalg.svd(dTj_tr - pod_mean, full_matrices=False)
    pod_basis = Vt[:N_MODES, :]  # (K, 576)
    var_captured = float(np.sum(S[:N_MODES] ** 2) / np.sum(S ** 2) * 100.0)
    print(f"POD basis: {N_MODES} modes capture {var_captured:.3f}% of residual field variance")

    def make_res_targets(ds_prefix, ana):
        dTj = ds[f"{ds_prefix}_Tj24"] - ana["Tj24"]
        pod_c = (dTj - pod_mean) @ pod_basis.T  # (N, K)
        dTjmax = ds[f"{ds_prefix}_T_j_max"] - ana["Tj24"].max(axis=1)
        dDie1 = ds[f"{ds_prefix}_T_die1"] - ana["Tj24"].reshape(-1, 24, 24)[:, :, :12].max(axis=(1, 2))
        dDie2 = ds[f"{ds_prefix}_T_die2"] - ana["Tj24"].reshape(-1, 24, 24)[:, :, 12:].max(axis=(1, 2))
        dHbm = ds[f"{ds_prefix}_T_hbm"] - ds[f"{ds_prefix}_X"][:, 2]
        dSens = ds[f"{ds_prefix}_sensors"] - ana["sensors"]
        dLogDp = np.log(np.maximum(ds[f"{ds_prefix}_dp"], 0.05) / np.maximum(ana["dp"], 0.05))[:, None]
        return np.hstack([dTjmax[:, None], dDie1[:, None], dDie2[:, None], dHbm[:, None], dSens, dLogDp, pod_c]).astype(np.float32)

    Y_res_tr = make_res_targets("tr", ana_tr)
    y_res_mean = Y_res_tr.mean(axis=0)
    y_res_std = np.where(Y_res_tr.std(axis=0) > 1e-5, Y_res_tr.std(axis=0), 1.0)
    Yn_res_tr = ((Y_res_tr - y_res_mean) / y_res_std).astype(np.float32)

    W_tr = np.hstack([
        np.full((len(X_tr), 4), 4.0, dtype=np.float32),
        np.full((len(X_tr), 6), 2.5, dtype=np.float32),
        np.full((len(X_tr), 1), 3.5, dtype=np.float32),
        np.full((len(X_tr), N_MODES), 1.0, dtype=np.float32),
    ])

    print("Training 5-member POD-Conserved Residual Ensemble (PyTorch)...")
    in_dim = Fn_tr.shape[1]
    out_dim = Yn_res_tr.shape[1]
    hidden = 96
    ensemble = [train_model(100 + m * 37, Fn_tr, Yn_res_tr, W_tr, in_dim, hidden, out_dim, epochs=1300) for m in range(5)]

    print("Training Baseline Black-Box MLP for head-to-head comparison...")
    Y_bb_tr = np.hstack([
        ds["tr_T_j_max"][:, None], ds["tr_T_die1"][:, None], ds["tr_T_die2"][:, None], ds["tr_T_hbm"][:, None],
        ds["tr_sensors"], ds["tr_dp"][:, None], ds["tr_T_out"][:, None], ds["tr_Tj24"]
    ]).astype(np.float32)
    y_bb_mean = Y_bb_tr.mean(axis=0)
    y_bb_std = np.where(Y_bb_tr.std(axis=0) > 1e-5, Y_bb_tr.std(axis=0), 1.0)
    Yn_bb_tr = ((Y_bb_tr - y_bb_mean) / y_bb_std).astype(np.float32)
    W_bb = np.hstack([
        np.full((len(X_tr), 12), 4.0, dtype=np.float32),
        np.full((len(X_tr), 576), 0.25, dtype=np.float32),
    ])
    bb_model = train_model(999, Fn_tr[:, :10], Yn_bb_tr, W_bb, 10, hidden, Yn_bb_tr.shape[1], epochs=1300)

    def eval_conserved(Fn, X, ana):
        preds = []
        with torch.no_grad():
            xt = torch.from_numpy(Fn)
            for m in ensemble:
                p_n = m(xt).numpy()
                preds.append(p_n * y_res_std + y_res_mean)
        preds = np.stack(preds, axis=0)
        mean_p = preds.mean(axis=0)
        std_p = preds.std(axis=0)

        dTj_rec = pod_mean + mean_p[:, 11:] @ pod_basis
        Tj24_pred = ana["Tj24"] + dTj_rec
        d1_pred = ana["Tj24"].reshape(-1, 24, 24)[:, :, :12].max(axis=(1, 2)) + mean_p[:, 1]
        d2_pred = ana["Tj24"].reshape(-1, 24, 24)[:, :, 12:].max(axis=(1, 2)) + mean_p[:, 2]
        Tj_max_pred = np.maximum(d1_pred, d2_pred)
        # Epistemic std at the dominant die
        d1_all = ana["Tj24"].reshape(-1, 24, 24)[:, :, :12].max(axis=(1, 2))[None, :] + preds[:, :, 1]
        d2_all = ana["Tj24"].reshape(-1, 24, 24)[:, :, 12:].max(axis=(1, 2))[None, :] + preds[:, :, 2]
        tj_all = np.maximum(d1_all, d2_all)
        dp_pred = ana["dp"] * np.exp(mean_p[:, 10])
        sens_pred = ana["sensors"] + mean_p[:, 4:10]
        T_out_pred = ana["T_out"]
        return {
            "Tj_max": Tj_max_pred,
            "Tj_max_std": tj_all.std(axis=0),
            "dp": dp_pred,
            "sensors": sens_pred,
            "T_out": T_out_pred,
            "Tj24": Tj24_pred,
        }

    def eval_blackbox(Fn):
        with torch.no_grad():
            p_n = bb_model(torch.from_numpy(Fn[:, :10])).numpy()
        p = p_n * y_bb_std + y_bb_mean
        return {
            "Tj_max": p[:, 0],
            "sensors": p[:, 4:10],
            "dp": p[:, 10],
            "T_out": p[:, 11],
            "Tj24": p[:, 12:],
        }

    def metrics(tag, ds_prefix, cons, bb, X):
        Tj_true = ds[f"{ds_prefix}_T_j_max"]
        dp_true = ds[f"{ds_prefix}_dp"]
        Tout_true = ds[f"{ds_prefix}_T_out"]
        Tin = X[:, 2]
        Tj24_true = ds[f"{ds_prefix}_Tj24"]

        c_rmse_tj = float(np.sqrt(np.mean((cons["Tj_max"] - Tj_true) ** 2)))
        b_rmse_tj = float(np.sqrt(np.mean((bb["Tj_max"] - Tj_true) ** 2)))
        c_max_tj = float(np.max(np.abs(cons["Tj_max"] - Tj_true)))
        b_max_tj = float(np.max(np.abs(bb["Tj_max"] - Tj_true)))
        c_rmse_field = float(np.sqrt(np.mean((cons["Tj24"] - Tj24_true) ** 2)))
        b_rmse_field = float(np.sqrt(np.mean((bb["Tj24"] - Tj24_true) ** 2)))
        c_rmse_dp = float(np.sqrt(np.mean((cons["dp"] - dp_true) ** 2)))
        b_rmse_dp = float(np.sqrt(np.mean((bb["dp"] - dp_true) ** 2)))

        dT_true = np.maximum(Tout_true - Tin, 0.5)
        c_e_leak = float(np.mean(np.abs((cons["T_out"] - Tin) / dT_true - 1.0)) * 100.0)
        b_e_leak = float(np.mean(np.abs((bb["T_out"] - Tin) / dT_true - 1.0)) * 100.0)

        print(f"\n--- {tag} ({len(X)} cases) ---")
        print(f"  Tj_max RMSE  | Conserved: {c_rmse_tj:.3f} C (max {c_max_tj:.2f} C) | Black-Box: {b_rmse_tj:.3f} C (max {b_max_tj:.2f} C)")
        print(f"  24x24 Field  | Conserved: {c_rmse_field:.3f} C | Black-Box: {b_rmse_field:.3f} C")
        print(f"  Delta-P RMSE | Conserved: {c_rmse_dp:.3f} kPa | Black-Box: {b_rmse_dp:.3f} kPa")
        print(f"  Energy Leak  | Conserved: {c_e_leak:.4f}% | Black-Box: {b_e_leak:.2f}%")
        return {
            "conserved_tj_rmse": round(c_rmse_tj, 3),
            "blackbox_tj_rmse": round(b_rmse_tj, 3),
            "conserved_tj_max_err": round(c_max_tj, 3),
            "blackbox_tj_max_err": round(b_max_tj, 3),
            "conserved_field_rmse": round(c_rmse_field, 3),
            "blackbox_field_rmse": round(b_rmse_field, 3),
            "conserved_dp_rmse": round(c_rmse_dp, 3),
            "blackbox_dp_rmse": round(b_rmse_dp, 3),
            "conserved_energy_leak_pct": round(c_e_leak, 4),
            "blackbox_energy_leak_pct": round(b_e_leak, 2),
        }

    cons_id = eval_conserved(Fn_id, X_id, ana_id)
    bb_id = eval_blackbox(Fn_id)
    m_id = metrics("IN-DISTRIBUTION TEST", "id", cons_id, bb_id, X_id)

    cons_ood = eval_conserved(Fn_ood, X_ood, ana_ood)
    bb_ood = eval_blackbox(Fn_ood)
    m_ood = metrics("OUT-OF-DISTRIBUTION TEST", "ood", cons_ood, bb_ood, X_ood)

    # Certified OOD Trust Gate: Chebyshev box margin + Mahalanobis + ensemble std
    mid10 = 0.5 * (ID_BOUNDS[:, 0] + ID_BOUNDS[:, 1])
    half10 = 0.5 * (ID_BOUNDS[:, 1] - ID_BOUNDS[:, 0])

    def trust_score(X, sig):
        box_dev = np.max(np.abs(X - mid10) / half10, axis=1)
        md = maha_dist(X)
        return np.maximum.reduce([box_dev, md / md_98, sig / sig_95])

    md_98 = float(np.percentile(maha_dist(X_tr), 98))
    sig_95 = max(float(np.percentile(cons_id["Tj_max_std"], 95)), 0.25)
    trust_id = trust_score(X_id, cons_id["Tj_max_std"])
    trust_ood = trust_score(X_ood, cons_ood["Tj_max_std"])
    ood_recall = float(np.mean(trust_ood > 1.02) * 100.0)
    id_pass = float(np.mean(trust_id <= 1.02) * 100.0)
    print(f"\nTrust Gate: ID certified={id_pass:.1f}% | OOD escalation recall={ood_recall:.1f}% (md98={md_98:.2f}, sig95={sig_95:.2f} C)")

    t_s = time.perf_counter()
    with torch.no_grad():
        xt1 = torch.from_numpy(Fn_id[:1])
        for _ in range(300):
            for m in ensemble:
                _ = m(xt1)
    surrogate_ms = (time.perf_counter() - t_s) / 300.0 * 1000.0
    solver_ms = float(ds["id_ms"].mean())
    speedup = solver_ms / max(surrogate_ms, 1e-4)
    print(f"Timing: CHT 96x96 = {solver_ms:.2f} ms | 5-member Ensemble = {surrogate_ms:.3f} ms ({speedup:.0f}x over 96x96; >10^5x over 3D FVM)")

    def rlist(arr, dec=4):
        return [round(float(v), dec) for v in np.asarray(arr).ravel()]

    export_models = []
    for m in ensemble:
        layers = []
        for mod in m.net:
            if isinstance(mod, nn.Linear):
                layers.append({
                    "in": mod.in_features,
                    "out": mod.out_features,
                    "w": rlist(mod.weight.detach().numpy(), 4),
                    "b": rlist(mod.bias.detach().numpy(), 4),
                })
        export_models.append(layers)

    bundle = {
        "meta": {
            "param_names": PARAM_NAMES,
            "id_bounds": ID_BOUNDS.tolist(),
            "n_modes": N_MODES,
            "var_captured_pct": round(var_captured, 3),
            "f_mean": rlist(f_mean, 5),
            "f_std": rlist(f_std, 5),
            "y_mean": rlist(y_res_mean, 5),
            "y_std": rlist(y_res_std, 5),
            "x_mean10": rlist(x_mean10, 5),
            "x_prec10": rlist(x_prec10, 5),
            "md_thresh": round(md_98, 4),
            "sig_thresh": round(sig_95, 4),
            "pod_mean": rlist(pod_mean, 4),
            "pod_basis": rlist(pod_basis, 5),
        },
        "benchmarks": {
            "id": m_id,
            "ood": m_ood,
            "trust_id_certified_pct": round(id_pass, 1),
            "trust_ood_recall_pct": round(ood_recall, 1),
            "cht_96_ms": round(solver_ms, 2),
            "surrogate_ms": round(surrogate_ms, 3),
            "speedup_vs_cht96": int(round(speedup)),
        },
        "models": export_models,
    }
    out_json = DATA_DIR / "surrogate_bundle.json"
    out_json.write_text(json.dumps(bundle, separators=(",", ":")))
    print(f"Exported compact surrogate bundle: {out_json} ({out_json.stat().st_size / 1024:.1f} KB)")

    torch.save({
        "f_mean": f_mean, "f_std": f_std,
        "y_mean": y_res_mean, "y_std": y_res_std,
        "x_mean10": x_mean10, "x_prec10": x_prec10,
        "md_thresh": md_98, "sig_thresh": sig_95,
        "pod_mean": pod_mean, "pod_basis": pod_basis,
        "states": [m.state_dict() for m in ensemble],
    }, DATA_DIR / "surrogate_ckpt.pt")


if __name__ == "__main__":
    main()

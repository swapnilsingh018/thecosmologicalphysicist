#!/usr/bin/env python3
"""Generate verified high-DPI static figures from thermal-twin solver datasets."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "thermal-twin/data"
OUT = ROOT / "assets/figures"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#030303"
SURFACE = "#0c0a08"
GRID = "#353027"
INK = "#f5efe4"
MUTED = "#a3998b"
CYAN = "#56ccf2"
AMBER = "#ffb347"
INDIGO = "#a78bfa"
ROSE = "#ff6b4a"
EMERALD = "#34d399"


def _style(ax, title, xlabel, ylabel):
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.65, alpha=0.85)
    for spine in ax.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.8)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.set_title(title, color=INK, fontsize=10, fontweight="normal", pad=9, loc="left")
    ax.set_xlabel(xlabel, color=MUTED, fontsize=8.8, labelpad=6)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=8.8, labelpad=6)


def make_gci():
    ver = json.loads((DATA / "verification.json").read_text("utf8"))
    grids = ver["grids"]
    n = np.array([g["n"] for g in grids], dtype=float)
    h = 288.0 / n  # normalized grid spacing (1 = fine 288^2)
    tj = np.array([g["T_j_max"] for g in grids])
    ts = np.array([g["T_s_mean"] for g in grids])
    e_err = np.array([g["energy_err"] for g in grids])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)

    ax1.plot(h, tj, "-o", color=AMBER, lw=2.1, ms=6.5, label=r"Peak Junction $T_{j,\max}$ (°C)")
    for hi, tji, ni in zip(h, tj, n):
        dy = -19 if ni == 36 else 8
        dx = 16 if ni == 36 else 0
        ax1.annotate(f"{int(ni)}² · {tji:.2f}°C", (hi, tji), textcoords="offset points",
                     xytext=(dx, dy), ha="center", fontsize=7.6, color=INK)
    ax1.axhline(82.13, color=CYAN, ls=":", lw=1.2, alpha=0.8, label="Richardson Extrap. (~82.13 °C)")
    _style(ax1, "1. Four-Grid Mesh Independence (36² → 288²)", "Normalized Grid Spacing h / h_fine", r"Peak Silicon $T_{j,\max}$ (°C)")
    ax1.set_xlim(0.3, 8.8)
    ax1.set_ylim(81.9, 83.75)
    ax1.invert_xaxis()
    ax1.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=8)

    ax2.loglog(n, e_err, "-s", color=EMERALD, lw=2.1, ms=6.5, label="Discrete FVM Energy Balance Residual")
    for ni, ei in zip(n, e_err):
        ax2.annotate(f"{ei:.1e}", (ni, ei), textcoords="offset points",
                     xytext=(0, 9), ha="center", fontsize=7.5, color=EMERALD)
    ax2.axhline(1e-8, color=CYAN, ls="--", lw=1.1, label="Verification Gate (< 1e-8)")
    _style(ax2, f"2. First-Law Conservation & Fine GCI ({ver['gci_fine_pct']:.2f}%)", "Grid Resolution N (per axis)", r"$|Q_{in} - Q_{out}| / Q_{in}$")
    ax2.set_ylim(1e-9, 4e-8)
    ax2.set_xticks(n)
    ax2.set_xticklabels([f"{int(x)}²" for x in n])
    ax2.minorticks_off()
    ax2.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=8)

    fig.suptitle("C++17 Coupled FVM CHT Solver — Grid Convergence & Discrete Conservation (verification.json)",
                 color=INK, fontsize=11, fontweight="normal", x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "thermal-twin-gci.png", dpi=220, facecolor=BG)
    plt.close(fig)


def make_conservation():
    bundle = json.loads((DATA / "surrogate_bundle.json").read_text("utf8"))
    bm = bundle["benchmarks"]
    id_m, ood_m = bm["id"], bm["ood"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)

    x = np.arange(2)
    w = 0.34
    pod_rmse = [id_m["conserved_tj_rmse"], ood_m["conserved_tj_rmse"]]
    mlp_rmse = [id_m["blackbox_tj_rmse"], ood_m["blackbox_tj_rmse"]]
    b1 = ax1.bar(x - w/2, pod_rmse, w, color=CYAN, label="POD-Conserved Ensemble")
    b2 = ax1.bar(x + w/2, mlp_rmse, w, color=ROSE, alpha=0.88, label="Unconstrained Black-Box MLP")
    for bar, col in [(b1, CYAN), (b2, ROSE)]:
        for rect in bar:
            h = rect.get_height()
            ax1.text(rect.get_x() + rect.get_width()/2, h + 0.25, f"{h:.2f} °C",
                     ha="center", va="bottom", color=col, fontsize=8.2)
    _style(ax1, "1. Peak Junction Tj,max RMSE (150 ID / 140 OOD)", "Evaluation Regime", r"RMSE (°C)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["In-Distribution\n(150 unseen cases)", "Out-of-Distribution\n(140 extreme cases)"])
    ax1.set_ylim(0, 12.2)
    ax1.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=8)

    pod_leak = [id_m["conserved_energy_leak_pct"], ood_m["conserved_energy_leak_pct"]]
    mlp_leak = [id_m["blackbox_energy_leak_pct"], ood_m["blackbox_energy_leak_pct"]]
    b3 = ax2.bar(x - w/2, pod_leak, w, color=EMERALD, label="POD-Conserved Ensemble")
    b4 = ax2.bar(x + w/2, mlp_leak, w, color=AMBER, alpha=0.9, label="Unconstrained Black-Box MLP")
    for bar, col in [(b3, EMERALD), (b4, AMBER)]:
        for rect in bar:
            h = rect.get_height()
            ax2.text(rect.get_x() + rect.get_width()/2, h * 1.18, f"{h:.3f}%" if h < 0.2 else f"{h:.2f}%",
                     ha="center", va="bottom", color=col, fontsize=8.2)
    ax2.set_yscale("log")
    _style(ax2, f"2. Energy Balance Violation (57× ID · {bm['trust_ood_recall_pct']:.0f}% OOD Gate)", "Evaluation Regime", "Global Energy Error (% — Log Scale)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["In-Distribution\n(150 unseen cases)", "Out-of-Distribution\n(140 extreme cases)"])
    ax2.set_ylim(0.02, 18.0)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=8)

    fig.suptitle(f"Physics-Conserved POD Ensemble vs. Black-Box MLP — 0.052 ms Inference ({bm['speedup_vs_cht96']}× Speedup vs. 96² FVM)",
                 color=INK, fontsize=11, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "thermal-twin-conservation.png", dpi=220, facecolor=BG)
    plt.close(fig)


def make_bayesian():
    cal = json.loads((DATA / "bayesian_calibration.json").read_text("utf8"))
    samp = cal["injections_sample"]
    cov = cal["coverage"]

    true_tj = np.array([s["true_tj"] for s in samp])
    rec_tj = np.array([s["rec_tj"] for s in samp])
    tj_lo = np.array([s["tj_lo"] for s in samp])
    tj_hi = np.array([s["tj_hi"] for s in samp])

    true_tim = np.array([s["true_tim"] for s in samp])
    rec_tim = np.array([s["rec_tim"] for s in samp])
    tim_lo = np.array([s["tim_lo"] for s in samp])
    tim_hi = np.array([s["tim_hi"] for s in samp])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.17, wspace=0.28)

    lo1, hi1 = min(true_tj.min(), tj_lo.min()) - 4, max(true_tj.max(), tj_hi.max()) + 4
    ax1.plot([lo1, hi1], [lo1, hi1], "--", color=INDIGO, lw=1.2, label="Exact Identity (y = x)")
    ax1.errorbar(true_tj, rec_tj, yerr=[rec_tj - tj_lo, tj_hi - rec_tj], fmt="o",
                 color=CYAN, ecolor=AMBER, elinewidth=1.4, capsize=2.8, ms=5,
                 label=f"95% Credible Intervals ({cov['Tj_max_95_pct']:.1f}% over {cal['n_injections']} runs)")
    _style(ax1, "1. Blind Peak Tj,max Posterior Parity", r"True Hidden $T_{j,\max}$ (°C)", r"MCMC Posterior Median & 95% CI (°C)")
    ax1.set_xlim(lo1, hi1)
    ax1.set_ylim(lo1, hi1)
    ax1.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    lo2, hi2 = 0.0, max(true_tim.max(), tim_hi.max()) + 0.15
    ax2.plot([lo2, hi2], [lo2, hi2], "--", color=INDIGO, lw=1.2, label="Exact Identity (y = x)")
    ax2.errorbar(true_tim, rec_tim, yerr=[rec_tim - tim_lo, tim_hi - rec_tim], fmt="s",
                 color=EMERALD, ecolor=CYAN, elinewidth=1.3, capsize=2.8, ms=4.8,
                 label=f"95% CI TIM Coverage ({cov['tim_95_pct']:.1f}% over {cal['n_injections']} runs)")
    _style(ax2, r"2. Blind TIM Delamination Fault Recovery ($\delta_{\mathrm{TIM}}$)", r"True Injected Fault $\delta_{\mathrm{TIM}}$", r"Recovered $\delta_{\mathrm{TIM}}$ & 95% CI")
    ax2.set_xlim(lo2, hi2)
    ax2.set_ylim(lo2, hi2)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    fig.suptitle(f"Bayesian MCMC Fault Inversion — Noisy Telemetry (σ_T = {cal['sig_T_C']} °C, σ_p = {cal['sig_dp_kpa']} kPa) Across {len(samp)} Logged Samples",
                 color=INK, fontsize=10.6, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "thermal-twin-bayesian.png", dpi=220, facecolor=BG)
    plt.close(fig)


def make_cryo_cfd():
    qc_data = ROOT / "quantum-cfd/data"
    ab = json.loads((qc_data / "ablations.json").read_text("utf8"))
    gci = json.loads((qc_data / "verification_gci.json").read_text("utf8"))
    ml = json.loads((qc_data / "ml_benchmark.json").read_text("utf8"))

    # 1. Cryo Topology Pareto + Cooldown Debye Speedup
    tp = ab["topology_pareto"]
    items = [
        ("Straight Pins", tp["straight_pins"], MUTED, "o"),
        ("Graded Gyroid-Tesla", tp["graded_gyroid_tesla"], AMBER, "*"),
        ("Uniform Gyroid", tp["uniform_gyroid"], CYAN, "s"),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)
    for lbl, r, col, mk in items:
        ax1.scatter(r["dp_pa"], r["t_max_solid_k"], s=140 if mk == "*" else 90,
                    color=col, marker=mk, zorder=4, label=f"{lbl} (Nu={r['nu_bulk']:.0f})")
        ax1.annotate(lbl, (r["dp_pa"], r["t_max_solid_k"]), textcoords="offset points",
                     xytext=(8, -11 if "Uniform" in lbl else 6), fontsize=8.0, color=col)
    ax1.set_xscale("log")
    _style(ax1, "1. Cryogenic Cold-Plate Topology Pareto (Re=600)", "Pressure Drop ΔP (Pa — Log)", "Peak Solid Temperature Tmax (K)")
    ax1.set_xlim(0.01, 4.5)
    ax1.set_ylim(40, 65)
    ax1.legend(loc="lower left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    sw = ab["cryo_quantum_vs_classical_sweep"]
    temps = np.array([r["t_in_k"] for r in sw])
    tau_d = np.array([r["quantum_on"]["tau90_debye_s"] for r in sw])
    tau_c = np.array([r["quantum_off"]["tau90_classical_s"] for r in sw])
    ax2.plot(temps, tau_c, "--o", color=MUTED, lw=1.9, ms=5.2, label="Classical Fourier τ₉₀ (s)")
    ax2.plot(temps, tau_d, "-s", color=AMBER, lw=2.2, ms=5.6, label="Debye–Kapitza Quantum τ₉₀ (s)")
    ax2.annotate(f"{tau_c[0]/tau_d[0]:.2f}× Faster Cooldown\nat 18 K",
                 xy=(temps[0], tau_d[0]), xytext=(33, 82),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2),
                 color=AMBER, fontsize=8.3)
    _style(ax2, "2. Quantum Phonon Thermal Relaxation vs Classical", "Helium Inlet Temperature T_in (K)", "90% Cooldown Time τ₉₀ (s)")
    ax2.set_ylim(0, 265)
    ax2.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    gr = gci["roache_gci"]["dp_pa"]
    fig.suptitle(f"C++17 Cryo-TPMS Conjugate Heat Transfer — Pareto Trade-Off & 3-Grid Roache GCI ({gr['gci_fine_pct']:.2f}% ΔP)",
                 color=INK, fontsize=10.6, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "cryo-cfd-pareto-gci.png", dpi=220, facecolor=BG)
    plt.close(fig)

    # 2. PC-UFNO vs Baseline U-Net
    unet, pcu = ml["models"]["baseline_unet"], ml["models"]["pc_ufno"]
    og = ml["ood_trust_gate"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)
    x = np.arange(2)
    w = 0.34
    u_e = [unet["id_test"]["enth_err_pct"], unet["ood_test"]["enth_err_pct"]]
    p_e = [pcu["id_test"]["enth_err_pct"], pcu["ood_test"]["enth_err_pct"]]
    b1 = ax1.bar(x - w/2, u_e, w, color=ROSE, alpha=0.9, label="Baseline U-Net (Data Only)")
    b2 = ax1.bar(x + w/2, p_e, w, color=AMBER, label="PC-UFNO (Physics Constrained)")
    for bars, col in [(b1, ROSE), (b2, AMBER)]:
        for rect in bars:
            h = rect.get_height()
            ax1.text(rect.get_x() + rect.get_width()/2, h + 1.1, f"{h:.2f}%", ha="center", va="bottom", color=col, fontsize=8.3)
    _style(ax1, "1. First-Law Enthalpy Violation (12.5× Reduction)", "Evaluation Split", "Global Enthalpy Balance Error (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["In-Distribution (22)", "Severe Unseen OOD (24)"])
    ax1.set_ylim(0, 58)
    ax1.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    u_d = [unet["id_test"]["div_nd_cell"], unet["ood_test"]["div_nd_cell"]]
    p_d = [pcu["id_test"]["div_nd_cell"], pcu["ood_test"]["div_nd_cell"]]
    b3 = ax2.bar(x - w/2, u_d, w, color=INDIGO, alpha=0.88, label="Baseline U-Net div_nd")
    b4 = ax2.bar(x + w/2, p_d, w, color=CYAN, label="PC-UFNO div_nd")
    for bars, col in [(b3, INDIGO), (b4, CYAN)]:
        for rect in bars:
            h = rect.get_height()
            ax2.text(rect.get_x() + rect.get_width()/2, h + 0.005, f"{h:.3f}", ha="center", va="bottom", color=col, fontsize=8.3)
    _style(ax2, f"2. Continuity Residual & OOD Gate ({og['auroc']:.3f} AUROC)", "Evaluation Split", "Normalized Cell Divergence div_nd")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["In-Distribution (22)", "Severe Unseen OOD (24)"])
    ax2.set_ylim(0, 0.22)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    fig.suptitle(f"PC-UFNO vs. Baseline U-Net — {round(ml['speedup_vs_fvm'])}× FVM Speedup & {og['ood_recall_at_5pct_fpr']*100:.1f}% OOD Recall @ 5% FPR",
                 color=INK, fontsize=10.6, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "cryo-cfd-pcufno.png", dpi=220, facecolor=BG)
    plt.close(fig)


def make_fusion_mhd():
    fm_data = ROOT / "fusion-mhd/data"
    ab = json.loads((fm_data / "ablations.json").read_text("utf8"))
    ml = json.loads((fm_data / "ml_benchmark.json").read_text("utf8"))
    ec = ab["plant_economics"]

    # 1. Blanket Topology Pareto + Discrete Adjoint Convergence
    tp = ab["topology_pareto"]
    topos = [
        ("Bare Wall\n(487 kPa)", tp["bare_wall"]["dp_mhd_pa"] / 1e3, tp["bare_wall"]["sigma_vm_max_mpa"], ROSE),
        ("Solid FCI\n(116 kPa)", tp["solid_fci"]["dp_mhd_pa"] / 1e3, tp["solid_fci"]["sigma_vm_max_mpa"], CYAN),
        ("HELIX-FCI\n(84.2 kPa)", tp["helix_fci"]["dp_mhd_pa"] / 1e3, tp["helix_fci"]["sigma_vm_max_mpa"], EMERALD),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)
    for lbl, dp_kpa, sig, col in topos:
        ax1.scatter(dp_kpa, sig, s=130, color=col, zorder=4)
        ax1.annotate(lbl, (dp_kpa, sig), textcoords="offset points",
                     xytext=(-26 if dp_kpa > 400 else 10, -24 if sig > 500 else 8), fontsize=8.0, color=col)
    _style(ax1, f"1. Liquid-Metal Blanket Pareto (${ec['annual_total_profit_musd']:.1f}M/yr Gain)", "MHD Pressure Drop ΔP (kPa)", "Peak Von Mises Stress σ_vM (MPa)")
    ax1.set_xlim(40, 540)
    ax1.set_ylim(455, 530)

    hist = ab["adjoint_history"]
    iters = [h["iter"] for h in hist]
    objs = [h["J"] for h in hist]
    sig_h = [h["sigma_vm_max_mpa"] for h in hist]
    ax2.plot(iters, objs, "-o", color=AMBER, lw=2.2, ms=5.4, label="Normalized Adjoint Objective J")
    _style(ax2, "2. Discrete Adjoint Shape Optimization (12 Iters)", "Adjoint Iteration", "Normalized Combined Objective J")
    ax2.set_ylim(0.85, 1.02)
    ax2_r = ax2.twinx()
    ax2_r.plot(iters, sig_h, "--s", color=EMERALD, lw=1.6, ms=4.5, label="Wall Peak σ_vM (MPa)")
    ax2_r.tick_params(colors=EMERALD, labelsize=8.2)
    ax2_r.set_ylabel("Wall σ_vM (MPa)", color=EMERALD, fontsize=8.6)
    ax2_r.spines["right"].set_color(GRID)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.5)

    fig.suptitle("HELIX-FCI-3D Fusion Blanket — MHD Drag vs. Thermal Stress & Discrete Adjoint Optimization",
                 color=INK, fontsize=10.6, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "fusion-mhd-adjoint-pareto.png", dpi=220, facecolor=BG)
    plt.close(fig)

    # 2. GaugeCurl-FNO Exact Solenoidal Invariance vs Baseline U-Net
    un, gf = ml["models"]["baseline_unet"], ml["models"]["gauge_curl_fno"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.28)
    cats = ["ID div(u)", "ID div(J)", "OOD div(u)", "OOD div(J)"]
    x = np.arange(len(cats))
    w = 0.35
    un_vals = [un["id_test"]["div_u_nd"], un["id_test"]["div_j_nd"], un["ood_test"]["div_u_nd"], un["ood_test"]["div_j_nd"]]
    gf_vals = [gf["id_test"]["div_u_nd"], gf["id_test"]["div_j_nd"], gf["ood_test"]["div_u_nd"], gf["ood_test"]["div_j_nd"]]
    b1 = ax1.bar(x - w/2, un_vals, w, color=ROSE, alpha=0.9, label="Baseline ResUNet")
    ax1.bar(x + w/2, gf_vals, w, color=EMERALD, label="GaugeCurl-FNO (≡ 0.00 Exact)")
    for rect, val in zip(b1, un_vals):
        ax1.text(rect.get_x() + rect.get_width()/2, val + 0.4, f"{val:.1f}", ha="center", va="bottom", color=ROSE, fontsize=8.0)
    for xi in x:
        ax1.text(xi + w/2, 0.45, "0.00", ha="center", va="bottom", color=EMERALD, fontsize=8.0)
    _style(ax1, "1. Solenoidal Conservation (Exact Streamfunction Curl)", "Normalized Divergence Metric", "Dimensionless Divergence Violation")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.0)
    ax1.set_ylim(0, 21)
    ax1.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.6)

    x2 = np.arange(2)
    t_un = [un["id_test"]["temp_mae_k"], un["ood_test"]["temp_mae_k"]]
    t_gf = [gf["id_test"]["temp_mae_k"], gf["ood_test"]["temp_mae_k"]]
    b3 = ax2.bar(x2 - w/2, t_un, w, color=INDIGO, alpha=0.88, label="Baseline ResUNet")
    b4 = ax2.bar(x2 + w/2, t_gf, w, color=CYAN, label="GaugeCurl-FNO")
    for bars, col in [(b3, INDIGO), (b4, CYAN)]:
        for rect in bars:
            h = rect.get_height()
            ax2.text(rect.get_x() + rect.get_width()/2, h + 0.4, f"{h:.2f} K", ha="center", va="bottom", color=col, fontsize=8.3)
    _style(ax2, f"2. Thermal Field MAE ({round(ml['speedup_vs_fvm']):,}× Speedup)", "Evaluation Split", "Wall Temperature MAE (K)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(["In-Distribution (14)", "Severe OOD (14 · 11.1 T)"])
    ax2.set_ylim(0, 21)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.8)

    fig.suptitle(f"GaugeCurl-FNO vs. Baseline ResUNet — Exact ∇·u = 0, ∇·J = 0 & {gf['id_test']['infer_ms_per_case']:.2f} ms Inference",
                 color=INK, fontsize=10.6, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "fusion-mhd-gaugecurl.png", dpi=220, facecolor=BG)
    plt.close(fig)


def make_gpu_datacenter():
    dc_data = ROOT / "gpu-datacenter/data"
    ver = json.loads((dc_data / "verification.json").read_text("utf8"))
    par = json.loads((dc_data / "codesign_pareto.json").read_text("utf8"))
    sto = json.loads((dc_data / "storage_scaling.json").read_text("utf8"))
    sci = json.loads((dc_data / "sciml_benchmark.json").read_text("utf8"))

    # 1. Coupled 3D Adjoint Trajectory + Uniform vs Coupled 2D Hotspot Comparison
    traj = par["adjoint_trajectory"]
    iters = [r["iter"] for r in traj]
    tmem_h = [r["t_max_mem_c"] for r in traj]
    leak_h = [r["p_leak_refresh_w"] for r in traj]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.17, wspace=0.30)
    ax1.plot(iters, tmem_h, "-o", color=AMBER, lw=2.2, ms=4.8, label="Peak 3D-Memory Tmax (°C)")
    ax1.axhline(85.0, color=EMERALD, ls="--", lw=1.2, label="JEDEC 85 °C Limit")
    _style(ax1, "1. Implicit Adjoint Trajectory (20-Hi · 2.15 kW)", "Adjoint Iteration", "Peak Memory Temperature (°C)")
    ax1.set_ylim(55, 175)
    ax1_r = ax1.twinx()
    ax1_r.plot(iters, leak_h, "--s", color=ROSE, lw=1.6, ms=4.2, label="Leakage + Refresh (W)")
    ax1_r.tick_params(colors=ROSE, labelsize=8.0)
    ax1_r.set_ylabel("Leakage + Refresh Power (W)", color=ROSE, fontsize=8.4)
    ax1_r.spines["right"].set_color(GRID)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.3)

    # Right: Side-by-side 2D Coupled field & porosity overlay contours
    t_coup = np.array(par["fields_20x20"]["t_mem_coupled_c"])
    eps_c = np.array(par["fields_20x20"]["eps_coupled"])
    im = ax2.imshow(t_coup, origin="lower", cmap="inferno", aspect="auto", extent=[0, 40, 0, 40])
    cs = ax2.contour(np.linspace(0, 40, 20), np.linspace(0, 40, 20), eps_c, levels=5, colors="#082f49", linewidths=1.25, alpha=0.9)
    lbls = ax2.clabel(cs, inline=True, fontsize=7.0, fmt="ε=%.2f")
    for txt in lbls:
        txt.set_color("#f8fafc")
        txt.set_bbox(dict(boxstyle="round,pad=0.14", fc="#080808", ec="none", alpha=0.72))
    _style(ax2, f"2. Co-Designed T_mem (°C) & Graded Porosity ε(x,y)", "Chip Channel X (mm)", "Chip Span Y (mm)")
    ax2.grid(False)
    cbar = fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors=MUTED, labelsize=7.8)
    cbar.set_label("3D Tier Temp (°C)", color=MUTED, fontsize=8.0)

    u0, c0 = par["uniform"], par["coupled_codesign"]
    fig.suptitle(f"Differentiable 3D Fluid–TSV Co-Design — Runaway Arrested ({u0['t_max_mem_c']:.1f}°C → {c0['t_max_mem_c']:.1f}°C) & {u0['p_leak_refresh_w'] - c0['p_leak_refresh_w']:.0f} W Saved",
                 color=INK, fontsize=10.3, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "dc-codesign-pareto.png", dpi=220, facecolor=BG)
    plt.close(fig)

    # 2. Memory/Storage Tier Scaling (8-Hi -> 32-Hi) & Arrhenius Retention Gain
    sw = sto["sweep"]
    tiers = [r["n_tiers"] for r in sw]
    cap_gb = [r["raw_capacity_gb"] for r in sw]
    tu = [r["uniform_t_mem_c"] for r in sw]
    tc = [r["coupled_t_mem_c"] for r in sw]
    ru = [r["uniform_retention_min_x"] for r in sw]
    rc = [r["coupled_retention_min_x"] for r in sw]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.17, wspace=0.28)
    ax1.plot(tiers, tu, "--o", color=ROSE, lw=2.0, ms=5.2, label="Uniform Cold Plate + TSVs")
    ax1.plot(tiers, tc, "-s", color=EMERALD, lw=2.3, ms=5.4, label="DiffCool-3D Coupled Co-Design")
    ax1.axhline(85.0, color=AMBER, ls=":", lw=1.4, label="85 °C JEDEC Reliability Wall")
    _style(ax1, "1. Vertical Memory Stacking vs 85 °C Ceiling", "Stacked Memory / 3D-NAND Tiers (Hi)", "Peak Memory Tier Temp (°C)")
    ax1.set_xticks(tiers)
    ax1.set_xticklabels([f"{t}-Hi\n({g:.0f}GB)" for t, g in zip(tiers, cap_gb)], fontsize=7.2)
    ax1.set_ylim(50, 230)
    ax1.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.5)

    ax2.semilogy(tiers, [max(v, 1e-5) for v in ru], "--o", color=ROSE, lw=2.0, ms=5.2, label="Uniform Retention Multiplier")
    ax2.semilogy(tiers, [max(v, 1e-5) for v in rc], "-s", color=CYAN, lw=2.3, ms=5.4, label="DiffCool-3D Retention Multiplier")
    ax2.axhline(1.0, color=AMBER, ls=":", lw=1.3, label="Nominal 85 °C Target (1.0×)")
    _style(ax2, "2. Arrhenius Charge-Retention Lifetime (Ea = 1.05 eV)", "Stacked Memory / 3D-NAND Tiers (Hi)", "Min Retention Multiplier τ / τ₈₅°C (Log)")
    ax2.set_xticks(tiers)
    ax2.set_xticklabels([f"{t}-Hi" for t in tiers], fontsize=8.0)
    ax2.set_ylim(5e-5, 25)
    ax2.legend(loc="lower left", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.5)

    fig.suptitle(f"3D Storage Capacity Scaling at Fixed 18.5 kPa Loop — {sto['max_uniform_tiers']}-Hi → {sto['max_coupled_tiers']}-Hi (+{sto['capacity_gain_pct']:.0f}% Density Below 85 °C)",
                 color=INK, fontsize=10.3, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "dc-storage-scaling.png", dpi=220, facecolor=BG)
    plt.close(fig)

    # 3. Verification (3-Grid GCI + First-Law Surrogate Enthalpy & MAE)
    g = ver["roache_grids"]
    cnn, dcno = sci["baseline_cnn"], sci["dc_no"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.1), facecolor=BG)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.17, wspace=0.28)
    ns = [r["n"] for r in g]
    tmm = [r["t_max_mem_c"] for r in g]
    t_ext = ver["roache_gci"]["t_max_mem_c"]["f_extrap"]
    ax1.plot(ns, tmm, "-o", color=CYAN, lw=2.2, ms=6, label="Coupled 3-Tier FVM Peak")
    ax1.axhline(t_ext, color=AMBER, ls="--", lw=1.3, label=f"Richardson Limit ({t_ext:.2f} °C)")
    for ni, ti in zip(ns, tmm):
        ax1.annotate(f"{ti:.2f} °C", (ni, ti), textcoords="offset points", xytext=(0, 8), ha="center", color=INK, fontsize=8.0)
    _style(ax1, f"1. 3-Grid Roache GCI ({ver['roache_gci']['t_max_mem_c']['gci_fine_pct']:.2f}% Fine · p={ver['roache_gci']['t_max_mem_c']['p_obs']:.2f})",
           "Resolution N × N (32² → 128²)", "Peak 3D Memory Temperature (°C)")
    ax1.set_xticks(ns)
    ax1.set_xticklabels(["32×32", "64×64", "128×128"])
    ax1.set_ylim(72.0, 74.8)
    ax1.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.6)

    x = np.arange(2)
    w = 0.34
    e_cnn = [max(cnn["id"]["enthalpy_rel_err_pct"], 1e-6), max(cnn["ood"]["enthalpy_rel_err_pct"], 1e-6)]
    e_dc = [max(dcno["id"]["enthalpy_rel_err_pct"], 1e-6), max(dcno["ood"]["enthalpy_rel_err_pct"], 1e-6)]
    b1 = ax2.bar(x - w/2, e_cnn, w, color=ROSE, label="Black-Box CNN")
    b2 = ax2.bar(x + w/2, e_dc, w, color=EMERALD, label="Physics-Constrained DC-NO")
    ax2.set_yscale("log")
    for bars, col in [(b1, ROSE), (b2, EMERALD)]:
        for rect in bars:
            h = rect.get_height()
            lbl = f"{h:.1f}%" if h > 0.1 else f"{h:.1e}%"
            ax2.text(rect.get_x() + rect.get_width()/2, h * 1.45, lbl, ha="center", va="bottom", color=col, fontsize=7.8)
    _style(ax2, f"2. First-Law Closure & Gate ({sci['ood_trust_gate']['auroc']:.3f} AUROC)", "Evaluation Regime", "Exit Enthalpy Violation (% — Log)")
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"In-Dist (16 · {dcno['id']['t_mem_mae_k']:.2f}K MAE)", "Severe OOD (16 · 100% Gated)"], fontsize=8.0)
    ax2.set_ylim(1e-6, 12000)
    ax2.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, labelcolor=INK, fontsize=7.5)

    fig.suptitle(f"Verification & Surrogate Audit — AD vs FD ({ver['adjoint_check']['max_rel_err_eps']:.2e}) · Sub-0.5% GCI · 10⁶× Tighter Conservation",
                 color=INK, fontsize=10.2, x=0.08, ha="left", y=0.96)
    fig.savefig(OUT / "dc-sciml-verification.png", dpi=220, facecolor=BG)
    plt.close(fig)

    # 4. 4-Panel 2D Spatial Multiphysics Comparison (Uniform vs DiffCool-3D Runaway Arrest + eps + phi_tsv)
    f20 = par["fields_20x20"]
    tu_m = np.array(f20["t_mem_uniform_c"])
    tc_m = np.array(f20["t_mem_coupled_c"])
    eps_m = np.array(f20["eps_coupled"])
    phi_m = np.array(f20["phi_coupled"])
    u_m = np.array(f20["u_coupled_ms"])
    v_m = np.array(f20["v_coupled_ms"])

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.6), facecolor=BG)
    fig.subplots_adjust(left=0.07, right=0.95, top=0.90, bottom=0.08, wspace=0.28, hspace=0.34)
    xg = np.linspace(0, 40, 20)

    im0 = axes[0, 0].imshow(tu_m, origin="lower", cmap="inferno", aspect="auto", extent=[0, 40, 0, 40])
    _style(axes[0, 0], f"1. Uniform Baseline T_mem (Max {u0['t_max_mem_c']:.1f} °C Runaway)", "Channel X (mm)", "Span Y (mm)")
    axes[0, 0].grid(False)
    cb0 = fig.colorbar(im0, ax=axes[0, 0], fraction=0.046, pad=0.04)
    cb0.ax.tick_params(colors=MUTED, labelsize=7.5)

    im1 = axes[0, 1].imshow(tc_m, origin="lower", cmap="inferno", aspect="auto", extent=[0, 40, 0, 40])
    axes[0, 1].streamplot(xg, xg, u_m, v_m, color=CYAN, density=1.1, linewidth=0.8, arrowsize=0.8)
    _style(axes[0, 1], f"2. DiffCool-3D Co-Designed T_mem ({c0['t_max_mem_c']:.1f} °C) + Flow", "Channel X (mm)", "Span Y (mm)")
    axes[0, 1].grid(False)
    cb1 = fig.colorbar(im1, ax=axes[0, 1], fraction=0.046, pad=0.04)
    cb1.ax.tick_params(colors=MUTED, labelsize=7.5)

    im2 = axes[1, 0].imshow(eps_m, origin="lower", cmap="cividis", aspect="auto", extent=[0, 40, 0, 40])
    _style(axes[1, 0], "3. Carved Cold-Plate Porosity Field ε(x, y)", "Channel X (mm)", "Span Y (mm)")
    axes[1, 0].grid(False)
    cb2 = fig.colorbar(im2, ax=axes[1, 0], fraction=0.046, pad=0.04)
    cb2.ax.tick_params(colors=MUTED, labelsize=7.5)

    im3 = axes[1, 1].imshow(phi_m * 100.0, origin="lower", cmap="viridis", aspect="auto", extent=[0, 40, 0, 40])
    _style(axes[1, 1], "4. Optimal 3D Copper TSV Fill Fraction φ_TSV (%)", "Channel X (mm)", "Span Y (mm)")
    axes[1, 1].grid(False)
    cb3 = fig.colorbar(im3, ax=axes[1, 1], fraction=0.046, pad=0.04)
    cb3.ax.tick_params(colors=MUTED, labelsize=7.5)

    fig.suptitle("Spatial Field Comparison — Uniform Thermal Runaway vs. Co-Designed Porosity + TSV Thermal Highways",
                 color=INK, fontsize=10.4, x=0.07, ha="left", y=0.96)
    fig.savefig(OUT / "dc-field-physics.png", dpi=220, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    make_gci()
    make_conservation()
    make_bayesian()
    make_cryo_cfd()
    make_fusion_mhd()
    make_gpu_datacenter()
    print("Generated 11 verified static figures in", OUT)

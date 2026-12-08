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
    fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.17, wspace=0.28)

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
    fig.subplots_adjust(left=0.08, right=0.97, top=0.84, bottom=0.17, wspace=0.28)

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


if __name__ == "__main__":
    make_gci()
    make_conservation()
    make_bayesian()
    print("Generated 3 verified static figures in", OUT)

#!/usr/bin/env python3
"""
Real-time Bayesian Inverse Diagnostics & Injection-Recovery Calibration.
Given 6 noisy embedded cold-plate thermistors + differential pressure dp_kpa,
infers hidden operational faults:
  theta = [tim_fault, foul_fault, split_maldist]
and propagates posterior uncertainty onto peak die junction temperature T_j_max.
"""
import json
import time
from pathlib import Path

import emcee
import numpy as np
import torch

from train_surrogate import (
    ID_BOUNDS,
    ResMLP,
    analytic_baseline_single,
    engineer_features,
    run_batch,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


class SurrogatePredictor:
    def __init__(self, ckpt_path: Path):
        ckpt = torch.load(ckpt_path, weights_only=False)
        self.f_mean = ckpt["f_mean"]
        self.f_std = ckpt["f_std"]
        self.y_mean = ckpt["y_mean"]
        self.y_std = ckpt["y_std"]
        self.models = []
        in_dim = len(self.f_mean)
        out_dim = len(self.y_mean)
        for st in ckpt["states"]:
            hid = st["net.0.weight"].shape[0]
            m = ResMLP(in_dim, hid, out_dim)
            m.load_state_dict(st)
            m.eval()
            self.models.append(m)

    def predict(self, p10: np.ndarray):
        """Predict scalars & 6 sensors for single or batch 10D parameter vectors."""
        single = (p10.ndim == 1)
        X = p10[None, :] if single else p10
        ana_list = [analytic_baseline_single(row) for row in X]
        ana_d1 = np.array([a["Tj24"].reshape(24, 24)[:, :12].max() for a in ana_list], dtype=np.float64)
        ana_d2 = np.array([a["Tj24"].reshape(24, 24)[:, 12:].max() for a in ana_list], dtype=np.float64)
        ana_sens = np.array([a["sensors"] for a in ana_list], dtype=np.float64)
        ana_dp = np.array([a["dp_kpa"] for a in ana_list], dtype=np.float64)

        F = engineer_features(X)
        Fn = ((F - self.f_mean) / self.f_std).astype(np.float32)
        with torch.no_grad():
            xt = torch.from_numpy(Fn)
            preds = np.stack([m(xt).numpy() * self.y_std + self.y_mean for m in self.models], axis=0)
        mean_p = preds.mean(axis=0)
        tj_all = np.maximum(ana_d1[None, :] + preds[:, :, 1], ana_d2[None, :] + preds[:, :, 2])
        Tj_max = tj_all.mean(axis=0)
        sensors = ana_sens + mean_p[:, 4:10]
        dp = ana_dp * np.exp(mean_p[:, 10])
        out = {
            "Tj_max": Tj_max[0] if single else Tj_max,
            "Tj_max_std": tj_all.std(axis=0)[0] if single else tj_all.std(axis=0),
            "sensors": sensors[0] if single else sensors,
            "dp": dp[0] if single else dp,
        }
        return out


def run_mcmc_single(pred: SurrogatePredictor, known_op: np.ndarray, obs_sens: np.ndarray, obs_dp: float,
                    sig_T: float = 0.45, sig_dp: float = 0.15, nwalkers: int = 16, nsteps: int = 360, seed: int = 1):
    """
    known_op: first 7 params [Q_total, V_lpm, T_in, pitch_mm, fin_grade, hot_ratio, die_skew]
    theta = [tim_fault, foul_fault, split_maldist]
    """
    rng = np.random.default_rng(seed)
    lo = np.array([0.0, 0.0, -0.22])
    hi = np.array([2.4, 0.42, 0.22])

    def log_prob(theta):
        if np.any(theta < lo) or np.any(theta > hi):
            return -np.inf
        p10 = np.concatenate([known_op, theta])
        out = pred.predict(p10)
        chi2_T = np.sum(((out["sensors"] - obs_sens) / sig_T) ** 2)
        chi2_dp = ((out["dp"] - obs_dp) / sig_dp) ** 2
        # Weak physical prior favoring low fault unless data demand otherwise
        lp = -0.5 * (chi2_T + chi2_dp) - 0.15 * (theta[0] ** 2 + (theta[1] / 0.25) ** 2 + (theta[2] / 0.15) ** 2)
        return float(lp)

    # Multi-start rough grid init to avoid local traps
    init_center = np.array([0.5, 0.10, 0.0])
    p0 = np.clip(init_center + rng.normal(0, [0.3, 0.06, 0.05], size=(nwalkers, 3)), lo + 1e-3, hi - 1e-3)
    sampler = emcee.EnsembleSampler(nwalkers, 3, log_prob)
    sampler.run_mcmc(p0, nsteps, progress=False)
    chain = sampler.get_chain(discard=140, flat=True)

    # Propagate posterior samples to Tj_max
    sub = chain[::4]
    P10 = np.hstack([np.repeat(known_op[None, :], len(sub), axis=0), sub])
    post_out = pred.predict(P10)
    # Include surrogate epistemic std in posterior predictive draws
    tj_draws = post_out["Tj_max"] + rng.normal(0.0, np.maximum(post_out["Tj_max_std"], 0.15))

    return {
        "tim_q": np.percentile(chain[:, 0], [2.5, 16, 50, 84, 97.5]).tolist(),
        "foul_q": np.percentile(chain[:, 1], [2.5, 16, 50, 84, 97.5]).tolist(),
        "split_q": np.percentile(chain[:, 2], [2.5, 16, 50, 84, 97.5]).tolist(),
        "Tj_max_q": np.percentile(tj_draws, [2.5, 16, 50, 84, 97.5]).tolist(),
        "acc_frac": float(np.mean(sampler.acceptance_fraction)),
    }


def main():
    pred = SurrogatePredictor(DATA_DIR / "surrogate_ckpt.pt")
    rng = np.random.default_rng(777)

    # 1. Single showcase fault scenario: TIM delamination + partial channel fouling
    known_demo = np.array([1950.0, 2.8, 32.0, 0.32, 0.25, 3.0, 0.0], dtype=np.float64)
    true_fault = np.array([1.25, 0.28, 0.04], dtype=np.float64)
    true_p10 = np.concatenate([known_demo, true_fault])
    truth = run_batch([true_p10])[0]

    sig_T, sig_dp = 0.45, 0.15
    obs_sens = np.array(truth["sensors"]) + rng.normal(0.0, sig_T, size=6)
    obs_dp = float(truth["dp_kpa"]) + float(rng.normal(0.0, sig_dp))

    t0 = time.perf_counter()
    res_demo = run_mcmc_single(pred, known_demo, obs_sens, obs_dp, sig_T, sig_dp, nwalkers=16, nsteps=380, seed=42)
    mcmc_ms = (time.perf_counter() - t0) * 1000.0
    print(f"Showcase MCMC ({mcmc_ms:.0f} ms, acc={res_demo['acc_frac']:.2f}):")
    print(f"  True TIM={true_fault[0]:.2f} -> Recovered={res_demo['tim_q'][2]:.2f} [{res_demo['tim_q'][0]:.2f}, {res_demo['tim_q'][4]:.2f}]")
    print(f"  True Foul={true_fault[1]:.2f} -> Recovered={res_demo['foul_q'][2]:.2f} [{res_demo['foul_q'][0]:.2f}, {res_demo['foul_q'][4]:.2f}]")
    print(f"  True Split={true_fault[2]:.2f} -> Recovered={res_demo['split_q'][2]:.2f} [{res_demo['split_q'][0]:.2f}, {res_demo['split_q'][4]:.2f}]")
    print(f"  True Tj_max={truth['T_j_max']:.2f} C -> Posterior={res_demo['Tj_max_q'][2]:.2f} C (95% CI: [{res_demo['Tj_max_q'][0]:.2f}, {res_demo['Tj_max_q'][4]:.2f}])")

    # 2. Injection-recovery calibration across 60 synthetic truth injections solved by C++ CHT
    N_INJ = 60
    X_inj = np.zeros((N_INJ, 10))
    for k in range(N_INJ):
        X_inj[k, :7] = rng.uniform(ID_BOUNDS[:7, 0] * 1.05, ID_BOUNDS[:7, 1] * 0.95)
        X_inj[k, 7] = rng.uniform(0.05, 2.0)
        X_inj[k, 8] = rng.uniform(0.02, 0.36)
        X_inj[k, 9] = rng.uniform(-0.16, 0.16)

    truths = run_batch(X_inj)
    cov68_tj, cov95_tj = 0, 0
    cov68_tim, cov95_tim = 0, 0
    cov68_foul, cov95_foul = 0, 0
    inj_records = []

    for k in range(N_INJ):
        tr = truths[k]
        obs_s = np.array(tr["sensors"]) + rng.normal(0.0, sig_T, size=6)
        obs_p = float(tr["dp_kpa"]) + float(rng.normal(0.0, sig_dp))
        post = run_mcmc_single(pred, X_inj[k, :7], obs_s, obs_p, sig_T, sig_dp, nwalkers=14, nsteps=260, seed=100 + k)

        tj = tr["T_j_max"]
        if post["Tj_max_q"][1] <= tj <= post["Tj_max_q"][3]: cov68_tj += 1
        if post["Tj_max_q"][0] <= tj <= post["Tj_max_q"][4]: cov95_tj += 1
        if post["tim_q"][1] <= X_inj[k, 7] <= post["tim_q"][3]: cov68_tim += 1
        if post["tim_q"][0] <= X_inj[k, 7] <= post["tim_q"][4]: cov95_tim += 1
        if post["foul_q"][1] <= X_inj[k, 8] <= post["foul_q"][3]: cov68_foul += 1
        if post["foul_q"][0] <= X_inj[k, 8] <= post["foul_q"][4]: cov95_foul += 1

        inj_records.append({
            "true_tim": round(float(X_inj[k, 7]), 3),
            "rec_tim": round(post["tim_q"][2], 3),
            "tim_lo": round(post["tim_q"][0], 3),
            "tim_hi": round(post["tim_q"][4], 3),
            "true_foul": round(float(X_inj[k, 8]), 3),
            "rec_foul": round(post["foul_q"][2], 3),
            "true_tj": round(float(tj), 2),
            "rec_tj": round(post["Tj_max_q"][2], 2),
            "tj_lo": round(post["Tj_max_q"][0], 2),
            "tj_hi": round(post["Tj_max_q"][4], 2),
        })

    cal = {
        "n_injections": N_INJ,
        "sig_T_C": sig_T,
        "sig_dp_kpa": sig_dp,
        "mcmc_ms_demo": round(mcmc_ms, 1),
        "coverage": {
            "Tj_max_68_pct": round(100.0 * cov68_tj / N_INJ, 1),
            "Tj_max_95_pct": round(100.0 * cov95_tj / N_INJ, 1),
            "tim_68_pct": round(100.0 * cov68_tim / N_INJ, 1),
            "tim_95_pct": round(100.0 * cov95_tim / N_INJ, 1),
            "foul_68_pct": round(100.0 * cov68_foul / N_INJ, 1),
            "foul_95_pct": round(100.0 * cov95_foul / N_INJ, 1),
        },
        "demo": {
            "known_op": known_demo.tolist(),
            "true_fault": true_fault.tolist(),
            "true_Tj_max": round(float(truth["T_j_max"]), 2),
            "obs_sensors": [round(float(v), 2) for v in obs_sens],
            "obs_dp": round(obs_dp, 3),
            "posterior": res_demo,
        },
        "injections_sample": inj_records[:18],
    }
    out_path = DATA_DIR / "bayesian_calibration.json"
    out_path.write_text(json.dumps(cal, indent=2))
    print("Saved Bayesian injection-recovery calibration:", cal["coverage"])


if __name__ == "__main__":
    main()

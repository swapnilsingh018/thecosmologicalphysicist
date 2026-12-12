# Periastra CoolOps — Terminal Stage Master Engineering Plan (Stages 1 → 7)

Source Audit: *Periastra CoolOps: final report and path to the terminal stage* (Dec 12, 2026 · Swapnil Kumar Singh).
Target Repo: `../periastra-coolops` (Python package) + `thecosmologicalphysicist` (website `CO-25` parity).

---

## 0. Non-Negotiable Engineering Rules (Release Blockers at Every Stage)
1. **Fail closed:** On any doubt (missing data, failed check, non-converged solver, stale calibration, lost connection), recommend nothing and hand authority to BMS baseline, stating why.
2. **Never trade safety margin for savings:** Optimize against upper confidence bounds (UCB), never point predictions; site sets margins.
3. **Site protections stay authoritative:** Never disable, override, or delay hardware trips, PLC interlocks, or BMS alarms.
4. **Every write is approved, verified, reversible:** Named authenticated operator approval + read-back confirmation + tamper-evident ledger + instant baseline revert.
5. **State assumptions explicitly:** Every certificate and recommendation enumerates covered and uncovered scenarios.
6. **No silent defaults for measured channels:** Missing means missing; report dropped/imputed counts loudly.
7. **Reject implausible data loudly:** Validate bounds, units (°C vs °F, kPa vs bar/Pa), timestamps, and energy balance before use, naming the offending channel.
8. **Strict train/test separation:** Record every tuning point; validate only on untouched held-out points.
9. **No claim outruns evidence:** Advertise capabilities only after their stage gate passes.
10. **Name things accurately:** Simulated = "simulated"; modelled savings = "modelled"; software tests = "SIL", never "HIL".
11. **Realistic baselines:** No baseline may fail safety checks the product must pass.
12. **Independent references only:** Never validate a model against itself or a reference it was tuned to.
13. **Every fix lands with a regression test** that would have caught it.
14. **≥90% branch coverage** + second review on all safety-critical modules.
15. **CI stress suite gates every release (`CO-21`)**: independent-plant 200-facility Monte Carlo, 10-fault battery, 600-request API fuzzer, 20-client load test.
16. **Reproducibility:** Every published number regenerates from a tagged release + archived inputs.
17. **Secure by default:** TLS, authentication (`401`) on every compute endpoint, least privilege, vault secrets.
18. **Supply-chain hygiene:** Signed releases, SBOM, dependency scanning.
19. **Customer data isolation:** Encrypted at rest & transit; federated / opt-in only for fleet learning.

---

## 1. Stage 1 — Correct (P0 Defects & Claim Honesty)
**Target tickets:** `CO-01`–`CO-10`, `CO-21`, `CO-25`, `CO-26`, `CO-33`, `CO-35`, `CO-36`, `CO-38`, `CO-40`.
**Rule:** ALL 10 exit criteria must pass in the SAME CI run (zero partial passes).

| # | Exit Criterion | Target Modules in `periastra-coolops` | Implementation Spec | Acceptance Test |
|---|---|---|---|---|
| 1 | **10-fault diagnosis battery:** 0/10 injected faults rated `HEALTHY`; flow loss (`≥10%` / `20%`) and stuck sensor named explicitly | `diagnostics.py`, `fault_detector.py`, `calibration.py` | Replace single-scalar health score with multi-channel physics residuals (`ΔT_coolant`, `Q_elec vs m·cp·ΔT`, `ΔP vs K·m²`), rolling variance/flatline detector for stuck sensors (`std == 0` over N samples), and flow-loss signature (`ΔT_rise` + `ΔP_drop`). | `tests/test_stage1_fault_battery.py`: inject all 10 faults (20% flow loss, stuck sensor, +5 °C RTD bias, wrong ΔP units, fouling, valve stall, etc.); assert `status != "HEALTHY"` for all 10 and exact fault labels for flow loss & stuck sensor. |
| 2 | **Missing-value resilient calibration:** Completes cleanly with ≤50% missing on any single channel and reports dropped rows/counts; 100% missing returns explicit error | `telemetry_ingest.py`, `calibration.py` | Strip NaN/None per-row without crashing; track `dropped_samples_by_channel` & `imputation_count == 0` (never invent values); raise typed `MissingChannelError(channel=...)` if valid fraction < 50% or == 0%. | `tests/test_stage1_ingest_calibration.py`: test 10%, 30%, 50% missing on single channel (succeeds + exact drop report); test 100% missing (raises explicit error naming channel). |
| 3 | **Strict unit & plausibility validator:** Files in °F, bar, Pa, with 300 °C readings, or missing measured columns rejected 100% of the time naming the channel | `schema_validator.py`, `telemetry_ingest.py` | Hard unit heuristics & physical bounds: `T_sup ∈ [5, 55] °C`, `T_out ∈ [10, 75] °C`, `T_j ∈ [15, 115] °C` (reject >120 °C / °F clusters / 300 °C), `ΔP ∈ [5, 600] kPa` (reject bar `<5` or Pa `>5000`), required measured columns check with zero silent defaults. | `tests/test_stage1_schema_rejection.py`: parametrized fixtures in °F, bar, Pa, 300 °C spike, and omitted required columns; assert 100% rejection and exact channel name in error payload. |
| 4 | **Calibrated-drift refusal gate:** Allows ≥90% of hours with residuals within 3σ; refuses 100% after a 5 °C bias; never returns `RELIABLE` without live telemetry | `safety_gate.py`, `refusal.py` | Wire calibrated `r_cond_delta` and baseline offsets into refusal residual calculation (`r = y_live - y_pred_calibrated`); require `has_live_reading == True` and `staleness_s <= max_age_s` before ever returning `RELIABLE`. | `tests/test_stage1_refusal_gate.py`: 720h nominal + calibrated-drift sweep (≥90% allowed); inject +5 °C bias (100% refused); call with no live sample (assert `!= "RELIABLE"`). |
| 5 | **Hardened API & 600-request fuzzer:** 0 5xx errors and 0 2xx on invalid bodies across ≥600 fuzzed requests; `401` on every unauthenticated compute endpoint; `413` on oversized bodies; strict per-request compute budget | `server.py`, `auth.py`, `rate_limit.py` | Require Bearer/HMAC auth middleware on all compute routes (`401`); enforce `Content-Length` cap (`413`, e.g. 256 KB); cap horizon/racks/iterations per request (`400`/`422`) + timeout guard so no unauthenticated/heavy call can block worker for 94.5 s; return `429` under overload. | `tests/test_stage1_api_security_fuzz.py`: 600+ Hypothesis/seeded fuzz cases (0 5xx, 0 2xx on invalid); unauth compute requests -> `401`; oversized payload -> `413`; bounded compute time < 1 s. |
| 6 | **API concurrency load:** P99 latency < 200 ms with 0 failures at 20 concurrent clients | `server.py` | Switch from single-threaded blocking HTTP handler to `ThreadingHTTPServer` / bounded worker pool (`max_workers`) with pre-warmed lookup/solver state and strict request budget. | `tests/test_stage1_load_bench.py`: 20 concurrent threads × 20 requests each; assert 0 failures and `p99_ms < 200.0`. |
| 7 | **Slew-rate & live dew-point control bounds:** 0 hour-to-hour setpoint changes above slew limit over simulated year; recommended `T_sup` never within 2 °C of live psychrometric dew point | `optimizer.py`, `psychrometrics.py` | Replace constant dew-point floor with Magnus–Tetens live `T_dew(T_amb, RH) + 2.0 °C`; pass previous `T_sup_prev` into hourly/MPC optimizer and clamp `|T_sup(t) - T_sup(t-1)| <= max_slew_c_per_hr` (0 violations across 8,760 h). | `tests/test_stage1_control_slew_dew.py`: 8,760h Milan + Texas simulation; assert 0 slew violations and `min(T_sup - T_dew) >= 2.0`. |
| 8 | **Cryptographic write path & read-back:** Forged, expired, replayed, and wrong-site approvals all rejected; every accepted write verified by read-back | `ot_production.py`, `rbac.py` | Replace non-empty string check with HMAC-SHA256 signed approval token containing `(operator_id, site_id, nonce, expires_at, setpoint_hash)`; track consumed nonces in SQLite WAL; require immediate read-back match within tolerance before committing `APPLIED`. | `tests/test_stage1_write_path.py`: test empty/arbitrary string, forged HMAC, expired TTL, replayed nonce, wrong `site_id`, and read-back mismatch (all rejected); valid token + read-back passes and logs to WAL. |
| 9 | **Normal-operation safety invariant:** 0 overheating hours in independent-plant 200-facility Monte Carlo | `stress_suite.py` | Run independent-plant 200-facility Monte Carlo in CI; assert `overheating_hours == 0`. | `tests/test_stage1_monte_carlo_200.py`. |
| 10 | **Coverage, PyPI/GitHub/Website parity (`CO-25`, `CO-26`, `CO-38`):** ≥90% branch coverage on safety-critical modules; PyPI == GitHub version; README & website make zero claims beyond evidence | `.github/workflows/ci.yml`, `README.md`, `thecosmologicalphysicist` | `pytest --cov --cov-branch --cov-fail-under=90` on safety modules; `ruff`/`mypy` clean; website `CO-25` completed & CI-gated in `thecosmologicalphysicist/tools/verify_site_py.py`. | CI green + coverage report + website `verify_site_py.py` pass. |

---

## 2. Stage 2 — Prove the Engine (Independent References & Calibrated Uncertainty)
**Target tickets:** `CO-11`–`CO-20`, `CO-22`, `CO-23`, `CO-24`, `CO-34`.
**Entry condition:** All 10 Stage 1 exit criteria green in one CI run.

1. **OpenFOAM independent held-out reference (`CO-22`):** ≥30 untouched operating points never used for tuning + 3-grid Roache GCI mesh-independence study; chip-temperature MAE ≤ 1.0 °C, max error ≤ 2.5 °C.
2. **Literature validation directly through product functions (`CO-23`):** Tuckerman & Pease (1981) and Qu & Mudawar (2002) executed via actual `periastra_coolops` production functions (no standalone test copy); thermal resistance and ΔP each ≤ 10% mean error, all assumed parameters published.
3. **Calibrated conformal uncertainty (`CO-13`, `CO-15`):** Discrepancy term + split-conformal calibration achieving 93%–97% empirical coverage for stated 95% intervals on mismatch Monte Carlo.
4. **No-recovery pump-trip mode (`CO-12`):** Remove standby recovery assumption; keep ≥99% of Monte Carlo facility-hours within limits with ≥3 °C margin.
5. **Physical limit flags (`CO-11`, `CO-16`):** Chiller capacity derating, local subcooled boiling limit, and thermal runaway flags; optimizer hard-forbids any flagged state (never returns fake temperatures).
6. **Hardware constant provenance & range reporting (`CO-17`, `CO-18`):** Every hardware constant (especially silicon CMOS leakage sensitivity, which drives ~89% of modelled savings) carries a citation or explicit sensitivity range; all modelled savings reported as ranges.
7. **Real independent baselines & real weather (`CO-20`, `CO-24`, `CO-34`):** Pump-trip-safe PID, realistic weather-reset policy, and a real EnergyPlus / Modelica Buildings plant model using real TMY/EPW weather files; remove all hardcoded competitor numbers.

---

## 3. Stages 3 → 7 & Five Breakthrough Research Pillars
- **Stage 3 (Meet real hardware):** Measure leakage vs. T on ≥3 target-class GPUs; ≥20-point cold-plate test rig (e.g., University of Florence / ENEA, MAE ≤ 1.0 °C, ΔP ≤ 10%); 30 consecutive days read-only shadow telemetry at ≥1 real site (MAE ≤ 1.0 °C, P95 ≤ 2.0 °C, 93%–97% coverage).
- **Stage 4 (Read-only fault alerts — 2 design partners, 8 weeks, ≥99.5% availability):** On-site fault injections recall ≥ 95%, precision ≥ 90%, < 0.5 false alarms/100 racks/day, ≥1 real fault caught early, external pen-test clean, named references.
- **Stage 5 (Measure value & advisory setpoints):** ≥8-week randomized ON/OFF switchback test showing ≥2% facility energy saving OR ≥0.5% useful compute gain (95% CI excluding 0), 0 limit/dew-point/pump-trip breaches, ≥70% operator acceptance, ≥1 paid contract.
- **Stage 6 (Supervised control):** ≥1,000 approved writes with 0 violations & 100% read-back, 10/10 failover drills ≤ 10 s, third-party safety case sign-off + repeat pen-test clean.
- **Stage 7 (Terminal stage — Scale):** ≥10 paying sites meeting every Section 3 target, ≤14-day new-site onboarding, ≥1 OEM/CDU channel partner, ≥70% software gross margin, NRR > 100%.
- **Breakthrough Pillars:**
  - **Pillar A:** Open multi-site liquid-cooling benchmark (≥3 sites, ≥50 labelled faults, hidden test split).
  - **Pillar B:** Predictive fault estimation (≥7-day warning, ≥80% precision, 93–97% RUL intervals).
  - **Pillar C:** Compute–cooling coupling (Slurm/Kubernetes thermal headroom feed, ≥0.5% measured compute gain).
  - **Pillar D:** Provable safety (formal safe set + CBF/reachability filter + conformal monitor, 0 violations across ≥10,000 filtered recommendations).
  - **Pillar E:** Privacy-preserving federated fleet learning (14-day onboarding vs. from-scratch baseline).

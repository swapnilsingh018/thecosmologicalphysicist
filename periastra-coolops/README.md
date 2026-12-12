# Periastra CoolOps (`v0.7.0` — Stage 1 & Stage 2 Reference Engine)

Zero-dependency, fail-closed liquid-cooling digital twin, multi-channel fault diagnosis engine, calibrated split-conformal safety filter, slew/dew-point-bounded optimizer, cryptographic OT write controller, and hardened multi-threaded API server.

**Honest Validation Status:** `PHYSICAL_FACILITY_VALIDATED = False` · `DEFAULT_AUTHORITY_MODE = "READ_ONLY_ADVISORY"`.
All validation results in this package are **computational software simulations** and literature correlation checks. Physical GPU leakage measurements, cold-plate test-rig validation, and live datacenter shadow telemetry are gated on **Stages 3–7**.

## Stage 1 Exit Criteria Implemented
1. **10-Fault Diagnosis Battery (`diagnostics.py`):** 0/10 injected faults rated `HEALTHY`; explicitly names `COOLANT_FLOW_LOSS` (10%/20%), `STUCK_SENSOR`, `PRESSURE_UNIT_OR_SCALE_FAULT`, `HEAVY_FOULING_OR_BLOCKAGE`, `SENSOR_BIAS_OR_THERMAL_DRIFT`, `COOLANT_LEAK_OR_BYPASS`, `CDU_PUMP_TRIP_OR_MAJOR_FLOW_LOSS`, `STUCK_VALVE_OR_ACTUATOR`, `STALE_TELEMETRY_TIMEOUT`, and `ENERGY_BALANCE_MISMATCH`.
2. **Missing-Value Resilient Calibration (`validation.py`, `calibration.py`):** Tolerates up to 50% missing on any single channel without crashing or silently inventing values (`imputed_count = 0`), reports exact dropped counts per channel, and raises `MissingChannelError` at >50% / 100% missing.
3. **Strict Unit & Bounds Rejection (`validation.py`):** Rejects °F, bar, Pa, 300 °C spikes, and missing measured columns 100% of the time, naming the exact channel.
4. **Calibrated-Drift Refusal Gate (`safety.py`):** Incorporates calibrated `r_cond_delta` and bias; allows ≥90% of nominal hours within 3σ, refuses 100% after a +5 °C bias, and never returns `RELIABLE` without a live fresh sample.
5. **Hardened API & 600-Request Fuzzer (`server.py`):** Mandatory Bearer auth (`401`) on all compute endpoints, body limit (`413`), compute budgets, `429` backpressure, 0 server errors and 0 `2xx` responses on invalid bodies across 600+ fuzzed requests.
6. **Concurrent Load (`server.py`):** `ThreadingHTTPServer` achieves P99 latency `< 200 ms` with 0 failures at 20 concurrent clients.
7. **Control Slew & Live Dew-Point Bounds (`psychrometrics.py`, `optimizer.py`):** 0 hour-to-hour jumps above slew limit over 8,760 h; supply temperature never within 2.0 °C of live Magnus–Tetens dew point.
8. **Cryptographic Write Path & Read-Back (`ot_security.py`):** Rejects raw strings, forged HMACs, expired tokens, replayed nonces (SQLite WAL), and wrong sites; verifies every accepted write by actuator read-back with instant rollback on mismatch.
9. **Independent-Plant 200-Facility Monte Carlo (`stress_suite.py`):** 0 overheating hours across 200 random facilities.
10. **Constant Provenance & Pillars A–D (`provenance.py`, `benchmark_schema.py`, `optimizer.py`, `safety.py`):** Explicit silicon leakage sensitivity ranges, Slurm/Kubernetes thermal headroom feed, CBF safe-set filter, and anonymized open-benchmark schema.

## Run Tests & Gate Suite
```bash
PYTHONPATH=periastra-coolops python -m unittest discover -s periastra-coolops/tests -v
PYTHONPATH=periastra-coolops python -m periastra_coolops.cli stage1-gate
PYTHONPATH=periastra-coolops python -m periastra_coolops.cli provenance
```

## Verified Computational Gate Ledger (Dec 2026 · Simulated / Literature Only)
- **Unit & Stress Suite:** `22/22` tests passing (`0` failures); **97.45%** aggregate line coverage across all 5 safety-critical modules (`psychrometrics.py` `100.0%`, `ot_security.py` `99.15%`, `validation.py` `99.09%`, `safety.py` `96.63%`, `diagnostics.py` `94.78%`).
- **Stage 1 Gates:** `0/10` injected faults rated `HEALTHY`; `0` slew & `0` dew-point breaches across `8,760 h`; `0` `5xx` & `0` `2xx` on `620` fuzzed invalid API calls; P99 `<200 ms` at `20` concurrent clients; `0` overheating hours across `200` independent mismatch facilities (`2,400 h`).
- **Stage 2 Computational Core:** Tuckerman–Pease (1981) via product code (`6.41%` R_th error, `0.63%` dP error); Qu–Mudawar (2002) heated viscosity drag drop (`29.83%`, `0.0` first-law error); `94.0%` empirical 95%-conformal coverage (`n=400`); `99.04%` no-recovery 180 s pump-trip survival (`>= 3.0 C` margin).
- **Still Required Before Hardware Claims (Stages 2b–7):** Held-out 30-point OpenFOAM mesh study, real GPU leakage-vs-T measurement, physical cold-plate test rig, and 30-day read-only data-center shadow telemetry (`PHYSICAL_FACILITY_VALIDATED` remains `False`).

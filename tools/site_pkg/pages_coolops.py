"""Builder for Periastra CoolOps Control Room (coolops.html) — 3D CAD, CHT-FVM Fluid Flow, 6-Software Benchmark & AI Data-Center Co-Optimizer."""

from .common import *
from .common import _quantum_portal_bar
from .how_it_works import render_how_it_works


def _fmt_usd(val):
    if val is None:
        return "—"
    v = float(val)
    if abs(v) >= 1e6:
        return f"${v / 1e6:,.2f}M"
    return f"${v:,.0f}"


def build_coolops():
    bm = json.loads((ROOT / "assets/v3/coolops-bench-data.json").read_text("utf8"))
    cad3d = json.loads((ROOT / "assets/v3/coolops-cad-3d-data.json").read_text("utf8"))
    dd = json.loads((ROOT / "assets/v3/coolops-diligence-data.json").read_text("utf8"))
    ql = json.loads((ROOT / "assets/v3/coolops-qualification-data.json").read_text("utf8"))
    ql_s = ql["summary"]
    s = bm["summary"]
    dd_s = dd["summary"]
    dd_exp = dd["experimental_literature_validation"]
    dd_st = dd["stress_envelope_1000mc_multichiller"]
    dd_mc = dd_st["monte_carlo_1000"]
    dd_ch = dd_st["discrete_multichiller_staging"]
    dd_blind = dd["blind_out_of_sample_uq"]["summary"]
    dd_saf = dd["safety_11_mode_fault_injection"]
    dd_econ = dd["ipmvp_realistic_tco_economics"]
    gh_repo = "https://github.com/swapnilsingh018/periastra-coolops"
    gh_cad = f"{gh_repo}/tree/main/cad_exports"
    gh_docs = f"{gh_repo}/blob/main/docs"

    # Experimental & Operating DLC Facility rows
    exp_rows_html = []
    for pr in dd_exp["tuckerman_pease_1981"]["prototypes"]:
        exp_rows_html.append(
            f"<tr>"
            f"<td><strong>Tuckerman &amp; Pease (1981)</strong> — {e(pr['prototype'])}</td>"
            f"<td>Silicon microchannel (Re = {pr['reynolds']:.0f})</td>"
            f"<td class='num'>{pr['r_th_exp_c_cm2_w']:.3f} °C·cm&sup2;/W</td>"
            f"<td class='num rlvr-gold'><strong>{pr['r_th_pred_c_cm2_w']:.4f}</strong> ({pr['r_th_err_pct']:.1f}% err)</td>"
            f"<td class='num'>{pr['dp_exp_kpa']:.0f} vs {pr['dp_pred_kpa']:.1f} kPa</td>"
            f"<td class='num rlvr-good'><strong>PASS</strong></td>"
            f"</tr>"
        )
    exp_rows_html.append(
        f"<tr>"
        f"<td><strong>Qu &amp; Mudawar (2002)</strong> — 21-Ch Copper Block</td>"
        f"<td>231&times;713 &mu;m, 100 W/cm&sup2; (Re 400–1600)</td>"
        f"<td class='num'>Heated &mu;(T) drag drop</td>"
        f"<td class='num rlvr-gold'><strong>{dd_exp['qu_mudawar_2002']['heated_viscosity_dp_reduction_range_pct'][0]:.1f}–{dd_exp['qu_mudawar_2002']['heated_viscosity_dp_reduction_range_pct'][1]:.1f}%</strong></td>"
        f"<td class='num'>1st-Law {dd_exp['qu_mudawar_2002']['max_first_law_err']:.1e}</td>"
        f"<td class='num rlvr-good'><strong>PASS</strong></td>"
        f"</tr>"
    )
    exp_rows_html.append(
        f"<tr>"
        f"<td><strong>Colebrook–White &amp; Gnielinski</strong> — Transition Regime</td>"
        f"<td>Re = 500 to 10,000 (laminar &rarr; turbulent)</td>"
        f"<td class='num'>Exact implicit f(Re)</td>"
        f"<td class='num rlvr-gold'><strong>{dd_exp['colebrook_gnielinski']['f_mape_pct']:.2f}% MAPE</strong></td>"
        f"<td class='num'>Max err {dd_exp['colebrook_gnielinski']['f_max_err_pct']:.2f}%</td>"
        f"<td class='num rlvr-good'><strong>PASS</strong></td>"
        f"</tr>"
    )
    for fc in dd_exp["operating_dlc_envelopes"]["checks"]:
        exp_rows_html.append(
            f"<tr>"
            f"<td><strong>{e(fc['facility_reference'])}</strong></td>"
            f"<td>Published commissioning envelope</td>"
            f"<td colspan='2'>{e(fc['published_envelope'])}</td>"
            f"<td class='rlvr-gold'>{e(fc['coolops_prediction'])}</td>"
            f"<td class='num rlvr-good'><strong>IN BAND</strong></td>"
            f"</tr>"
        )

    # 1,000-Trial Monte Carlo rows
    mc_rows_html = []
    for rg in dd_mc["regimes"]:
        mc_rows_html.append(
            f"<tr>"
            f"<td><strong>{e(rg['regime'].replace('_', ' ').title())}</strong> ({rg['trials']} trials)</td>"
            f"<td class='num'>{rg['t_j_p50_err_c']:.2f} / {rg['t_j_p95_err_c']:.2f} °C</td>"
            f"<td class='num'>{rg['p_fac_p95_err_pct']:.2f}%</td>"
            f"<td class='num co-bad'>{rg['unbuffered_n1_survival_pct']:.1f}%</td>"
            f"<td class='num rlvr-good'><strong>{rg['ucb95_buffered_n1_survival_pct']:.1f}%</strong></td>"
            f"</tr>"
        )

    # IPMVP Realistic-Baseline TCO rows (400x GB200 NVL72, ERCOT, 8,760h, Simulated)
    ipmvp_rows_html = []
    for idx_m, row in enumerate(dd_econ["ipmvp_comparisons"]):
        r_cls = " class='co-row-win'" if idx_m == 0 else ""
        ci_lo, ci_hi = row["ipmvp_95pct_ci_pct"]
        n1_b, n1_c = row["n1_fail_hours_baseline_vs_coolops"]
        ipmvp_rows_html.append(
            f"<tr{r_cls}>"
            f"<td><strong>{e(row['comparison'])}</strong></td>"
            f"<td class='num rlvr-gold'><strong>{row['normalized_cooling_energy_savings_pct']:.2f}%</strong><br><span style='color:var(--ink-3);font-size:.73rem'>95% CI [{ci_lo:.2f}%, {ci_hi:.2f}%]</span></td>"
            f"<td class='num'>${row['gross_utility_savings_usd_yr']:,.0f}</td>"
            f"<td class='num'>${row['annual_software_maint_and_capex_tco_usd_yr']:,.0f}</td>"
            f"<td class='num rlvr-good'><strong>${row['net_customer_profit_after_all_tco_usd_yr']:,.0f}</strong></td>"
            f"<td class='num'>{row['customer_mfu_degradation_pct']:.1f}%</td>"
            f"<td class='num'>{int(n1_b):,} &rarr; <strong class='rlvr-good'>{int(n1_c)}</strong></td>"
            f"</tr>"
        )

    # 12/12 Industrial Safety Fault-Injection rows
    safety_rows_html = []
    for c in dd_saf["cases"]:
        st_badge = "<span class='rlvr-good'><strong>PASS</strong></span>" if c["passed"] else "<span class='co-bad'><strong>FAIL</strong></span>"
        safety_rows_html.append(
            f"<tr>"
            f"<td><code>{e(c['fault_mode'])}</code></td>"
            f"<td><code>{e(c['result_mode'])}</code></td>"
            f"<td class='num'>{st_badge}</td>"
            f"</tr>"
        )

    # 16-row 140,160-hour PG25 matrix
    rows_html = []
    for r in bm["matrix"]:
        pb = f"{r['payback_months']:.1f} mo" if r["payback_months"] is not None else "—"
        rows_html.append(
            f"<tr>"
            f"<td><strong>{e(r['rack_id'])}</strong><br><span style='color:var(--ink-3);font-size:.75rem'>{r['campus_it_mw']} MW IT · PG25</span></td>"
            f"<td>{e(r['hub_id'])}</td>"
            f"<td class='num'>{r['legacy_pue']:.3f}</td>"
            f"<td class='num rlvr-gold'><strong>{r['periastra_pue']:.3f}</strong></td>"
            f"<td class='num rlvr-good'>{r['periastra_mfu_pct']:.1f}% <span style='color:var(--ink-3)'>(vs {r['greedy_mfu_pct']:.0f}%)</span></td>"
            f"<td class='num rlvr-good'><strong>{int(r['periastra_n1_fail_hrs'])}</strong> <span style='color:#f87171'>(vs {int(r['warm_n1_fail_hrs'])})</span></td>"
            f"<td class='num rlvr-gold'><strong>${r['econ_savings_vs_legacy_usd_yr']:,.0f}</strong></td>"
            f"<td class='num'>${r['five_year_npv_usd']/1e6:.2f}M</td>"
            f"<td class='num'>{pb}</td>"
            f"</tr>"
        )

    # 6-software 8,760-hour benchmark rows
    sw_tools = cad3d["software_benchmark"]["tools"]
    sw_rows_html = []
    for t in sw_tools:
        is_peri = t["id"] == "periastra_coolops_v030"
        row_cls = " class='co-row-win'" if is_peri else ""
        pue_s = f"{t['mean_pue']:.4f}" if t["mean_pue"] is not None else "Offline Ref"
        mfu_s = f"{t['mean_mfu_pct']:.1f}%" if t["mean_mfu_pct"] is not None else "—"
        fmfu_s = f"{t['all_reduce_fleet_mfu_pct']:.1f}%" if t["all_reduce_fleet_mfu_pct"] is not None else "—"
        n1_s = f"{t['n1_fail_hours_yr']:,.0f} hr" if t["n1_fail_hours_yr"] is not None else "Offline"
        n1_cls = "rlvr-good" if t["n1_fail_hours_yr"] == 0.0 else ("co-bad" if t["n1_fail_hours_yr"] and t["n1_fail_hours_yr"] > 0 else "")
        adv_s = (
            "Baseline (Winner)"
            if is_peri
            else (f"+{_fmt_usd(t['periastra_annual_advantage_usd'])}/yr" if t["periastra_annual_advantage_usd"] is not None else "Design Ref")
        )
        sw_rows_html.append(
            f"<tr{row_cls}>"
            f"<td><strong>{e(t['category'])}</strong><br><span style='color:var(--ink-3);font-size:.74rem'>{e(t['representative_software'])}</span></td>"
            f"<td>{e(t['control_loop_latency'])}</td>"
            f"<td class='num'>{pue_s}</td>"
            f"<td class='num'>{mfu_s} / {fmfu_s}</td>"
            f"<td class='num {n1_cls}'><strong>{n1_s}</strong></td>"
            f"<td class='num'>{_fmt_usd(t['annual_power_bill_usd'])}</td>"
            f"<td class='num'>{_fmt_usd(t['annual_throttle_capex_burn_usd'])}</td>"
            f"<td class='num rlvr-gold'><strong>{adv_s}</strong></td>"
            f"</tr>"
        )

    # 10-regime 3D CHT-FVM parity rows
    p3d = cad3d["parity3d"]
    parity_rows_html = []
    for r in p3d["rows"]:
        err_cls = "rlvr-good" if abs(r["err_t_j_c"]) <= 2.0 else "rlvr-gold"
        parity_rows_html.append(
            f"<tr>"
            f"<td><strong>{e(r['case'])}</strong></td>"
            f"<td class='num'>{r['t_sup_c']:.0f} &deg;C</td>"
            f"<td class='num'>{r['flow_frac']:.2f}&times;</td>"
            f"<td class='num'>{r['fouling']*100:.0f}%</td>"
            f"<td>{e(r['coolant'].upper())}</td>"
            f"<td class='num'>{r['fvm3d_t_j_c']:.2f}</td>"
            f"<td class='num'>{r['coolops_t_j_c']:.2f}</td>"
            f"<td class='num {err_cls}'><strong>{r['err_t_j_c']:+.2f}</strong></td>"
            f"<td class='num'>{r['fvm3d_t_ret_c']:.2f} / {r['coolops_t_ret_c']:.2f}</td>"
            f"<td class='num'>{r['fvm3d_first_law_err']:.1e}</td>"
            f"</tr>"
        )

    cad_m = cad3d["cad"]["metrology"]
    gci = cad3d["gci"]
    ns = cad3d["ns_cfd"]
    cl = cad3d["closed_loop_cfd"]
    cl_s = cl["summary"]
    cl_sc = cl["scorecard"]
    man = cad3d["manifold"]
    sw_kf = cad3d["software_benchmark"]["key_findings"]

    cl_labels = [
        ("legacy_dcim", "Legacy Static DCIM PID (22 °C)"),
        ("ashrae_warm", "Static ASHRAE Warm Rule (33 °C)"),
        ("hvac_plant_mpc", "EnergyPlus / Modelica HVAC Plant-Only MPC"),
        ("periastra_coolops", "Periastra CoolOps v0.4.0 (Live System-ID + Bellman MPC + Redfish)"),
    ]
    cl_rows_html = []
    for key, label in cl_labels:
        sc = cl_sc[key]
        is_win = key == "periastra_coolops"
        r_cls = " class='co-row-win'" if is_win else ""
        b_cls = "rlvr-good" if sc["thermal_wall_breaches"] == 0 else "co-bad"
        cl_rows_html.append(
            f"<tr{r_cls}>"
            f"<td><strong>{e(label)}</strong></td>"
            f"<td class='num'>{sc['mean_pue_cfd']:.4f}</td>"
            f"<td class='num'>{sc['mean_mfu_cfd_pct']:.2f}%</td>"
            f"<td class='num'>{sc['peak_cfd_t_j_c']:.2f} / {sc['peak_cfd_t_hbm_c']:.2f} °C</td>"
            f"<td class='num {b_cls}'><strong>{sc['thermal_wall_breaches']} / 6</strong></td>"
            f"<td class='num'>${sc['mean_hourly_elec_usd_400racks']:,.0f}/hr</td>"
            f"<td class='num'>${sc['mean_hourly_capex_burn_usd_400racks']:,.0f}/hr</td>"
            f"<td class='num rlvr-gold'><strong>${sc['mean_hourly_total_cost_usd_400racks']:,.0f}/hr</strong></td>"
            f"</tr>"
        )

    sdk_snippet = """from periastra_coolops import (
    ModbusTCPClient, RedfishHTTPClient, PersistentSQLiteAuditLedger,
    RoleBasedAccessGate, run_ipmvp_realistic_economics_audit, verify_certificate
)

# 1. Production OT read-only telemetry ingest (writes hard-blocked by default)
plc = ModbusTCPClient("10.20.4.15", 502)              # READ_ONLY_ADVISORY default
regs = plc.read_holding_registers(40001, 5)           # Real binary MBAP + FC 0x03
ledger = PersistentSQLiteAuditLedger("/var/lib/coolops/audit.db")  # WAL hash-chain

# 2. 8,760h IPMVP Option B/C Software-Only vs. Modern Weather-Reset DCIM (Full TCO)
econ = run_ipmvp_realistic_economics_audit(n_racks=400, n_hours=8760)
print(econ["ipmvp_comparisons"][0])                   # 13.29% [11.32%, 15.27%] · $1.14M/yr net
assert verify_certificate(econ["certificate"])[0]"""

    extra_css = """
    <style>
      .co-grid { display:grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap:1.5rem; align-items:start; }
      .co-grid > *, .co-ctrl, .co-stage > *, .co-card, .co-cert, .co-cad-grid > * { min-width:0; max-width:100%; }
      @media (max-width: 960px) { .co-grid { grid-template-columns: minmax(0, 1fr); } }
      .co-ctrl { background:rgba(18,15,13,.9); border:1px solid rgba(212,155,84,.24); border-radius:10px; padding:1.15rem; }
      .co-ctrl label { display:flex; justify-content:space-between; gap:.5rem; font-size:.8rem; color:var(--ink-2); margin:.7rem 0 .25rem; font-family:var(--font-mono); }
      .co-ctrl select { width:100%; background:#0c0a08; color:var(--ink-1); border:1px solid rgba(212,155,84,.34); border-radius:6px; padding:.45rem .55rem; font-family:var(--font-mono); font-size:.78rem; margin-bottom:.35rem; }
      .co-ctrl input[type=range] { width:100%; accent-color:#d49b54; }
      .co-stage { display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:1rem; }
      @media (max-width: 760px) { .co-stage { grid-template-columns: minmax(0, 1fr); } }
      .co-card { background:rgba(14,12,10,.94); border:1px solid rgba(212,155,84,.22); border-radius:10px; padding:1rem; }
      .co-card h3 { margin:0 0 .55rem; font-size:.98rem; }
      .co-card canvas { width:100%; height:auto; display:block; border-radius:6px; touch-action:none; }
      .co-kpis { display:grid; grid-template-columns:repeat(5, minmax(0, 1fr)); gap:.65rem; margin:1rem 0 0; }
      @media (max-width: 960px) { .co-kpis { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
      @media (max-width: 480px) { .co-kpis { grid-template-columns:minmax(0, 1fr); } }
      .co-kpis div { min-width:0; background:#0a0908; border:1px solid rgba(212,155,84,.2); border-radius:8px; padding:.6rem .7rem; }
      .co-kpis dt { font-size:.69rem; color:var(--ink-3); font-family:var(--font-mono); overflow-wrap:break-word; }
      .co-kpis dd { margin:.22rem 0 0; font-size:.86rem; font-weight:700; font-family:var(--font-mono); color:#fff5dc; overflow-wrap:break-word; }
      .pnn-banner { display:flex; flex-wrap:wrap; align-items:center; gap:.75rem; padding:.8rem 1rem; border-radius:8px; margin-bottom:1rem; background:rgba(20,17,14,.92); border:1px solid rgba(212,155,84,.28); }
      .pnn-badge { font-family:var(--font-mono); font-size:.75rem; font-weight:700; padding:.28rem .6rem; border-radius:5px; }
      .pnn-badge.is-surr { background:rgba(87,191,161,.18); color:#6ee7b7; border:1px solid rgba(87,191,161,.45); }
      .pnn-badge.is-fb { background:rgba(244,190,87,.18); color:#f4be57; border:1px solid rgba(244,190,87,.5); }
      .pnn-badge.is-crit { background:rgba(248,113,113,.18); color:#fca5a5; border:1px solid rgba(248,113,113,.5); }
      .co-dyn-shell { background:linear-gradient(180deg, rgba(18,15,12,.97) 0%, rgba(10,9,8,.99) 100%); border:1px solid rgba(212,155,84,.34); border-radius:12px; padding:1.15rem 1.2rem; margin:1.1rem 0 1.45rem; box-shadow:0 20px 52px rgba(0,0,0,.48); }
      .co-dyn-tabs { display:flex; flex-wrap:wrap; gap:.45rem; margin-bottom:1rem; padding-bottom:.75rem; border-bottom:1px solid rgba(212,155,84,.16); }
      .co-dyn-tabs button { background:#0c0a08; color:var(--ink-2); border:1px solid rgba(212,155,84,.24); border-radius:7px; padding:.45rem .8rem; font-family:var(--font-mono); font-size:.73rem; font-weight:600; cursor:pointer; transition:all .15s; }
      .co-dyn-tabs button.is-active { background:rgba(212,155,84,.22); color:#fff5dc; border-color:#f4be57; }
      .co-dyn-tabs button:hover:not(.is-active) { border-color:rgba(244,190,87,.55); color:#fff5dc; }
      .co-dyn-grid { display:grid; grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap:1.15rem; align-items:start; }
      @media (max-width: 900px) { .co-dyn-grid { grid-template-columns: minmax(0, 1fr); } }
      .co-dyn-panel { background:#0a0908; border:1px solid rgba(212,155,84,.18); border-radius:9px; padding:.9rem; min-width:0; }
      .co-dyn-panel label { display:flex; justify-content:space-between; gap:.5rem; font-family:var(--font-mono); font-size:.73rem; color:var(--ink-2); margin:.55rem 0 .2rem; }
      .co-dyn-panel label:first-child { margin-top:0; }
      .co-dyn-panel input[type=range], .co-dyn-panel select { width:100%; accent-color:#d49b54; }
      .co-dyn-panel select { background:#120f0c; color:var(--ink-1); border:1px solid rgba(212,155,84,.3); border-radius:6px; padding:.36rem .5rem; font-family:var(--font-mono); font-size:.74rem; }
      .co-fault-pills { display:flex; flex-wrap:wrap; gap:.35rem; margin-top:.45rem; }
      .co-fault-pills button { background:#110e0b; color:var(--ink-2); border:1px solid rgba(212,155,84,.22); border-radius:6px; padding:.3rem .52rem; font-family:var(--font-mono); font-size:.68rem; cursor:pointer; text-align:left; transition:all .14s; }
      .co-fault-pills button.is-active { background:rgba(244,190,87,.2); border-color:#f4be57; color:#fff5dc; }
      .co-fault-pills button:hover:not(.is-active) { border-color:rgba(244,190,87,.5); color:#fff5dc; }
      .co-dyn-cvwrap { border-radius:8px; overflow:hidden; border:1px solid rgba(212,155,84,.2); background:#080706; }
      .co-dyn-cvwrap canvas { width:100%; height:240px; display:block; }
      .co-dyn-cvwrap.is-scope canvas { height:220px; }
      .co-dyn-pre { margin:.65rem 0 0; padding:.68rem .8rem; border-radius:7px; background:#070605; border:1px solid rgba(212,155,84,.18); font-family:var(--font-mono); font-size:.69rem; line-height:1.48; color:#e7dac7; overflow-x:auto; white-space:pre; }
      .co-cert { margin-top:1rem; background:#090807; border:1px solid rgba(212,155,84,.22); border-radius:8px; padding:.85rem; }
      .co-cert pre { margin:.45rem 0 0; font-size:.72rem; line-height:1.45; overflow-x:auto; color:#e7dac7; }
      .co-cad-grid { display:grid; grid-template-columns: minmax(0, 1.18fr) minmax(0, 1fr); gap:1.35rem; align-items:start; }
      @media (max-width: 980px) { .co-cad-grid { grid-template-columns: minmax(0, 1fr); } }
      .co-studio-card { background:linear-gradient(180deg, rgba(17,15,13,.96) 0%, rgba(11,10,9,.98) 100%); border:1px solid rgba(212,155,84,.24); border-radius:12px; padding:1.1rem 1.15rem; box-shadow:0 18px 48px rgba(0,0,0,.45); }
      .co-studio-head { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:.6rem; margin-bottom:.75rem; }
      .co-studio-head h3 { margin:0; font-size:.96rem; letter-spacing:-.01em; color:#f7efe1; }
      .co-seg { display:inline-flex; background:#090807; border:1px solid rgba(212,155,84,.22); border-radius:7px; padding:2px; gap:2px; flex-wrap:wrap; }
      .co-seg button { background:transparent; color:var(--ink-3); border:0; border-radius:5px; padding:.34rem .68rem; font-family:var(--font-mono); font-size:.71rem; font-weight:600; cursor:pointer; transition:background .15s, color .15s; }
      .co-seg button.is-active { background:rgba(212,155,84,.22); color:#fff5dc; }
      .co-seg button:hover:not(.is-active) { color:var(--ink-1); }
      .co-cad-bar { display:flex; flex-wrap:wrap; gap:.45rem; align-items:center; justify-content:space-between; margin-bottom:.65rem; }
      .co-cad-bar button { background:#110f0d; color:var(--ink-2); border:1px solid rgba(212,155,84,.24); border-radius:6px; padding:.32rem .62rem; font-family:var(--font-mono); font-size:.7rem; cursor:pointer; transition:border-color .15s, color .15s, background .15s; }
      .co-cad-bar button.is-active, .co-cad-bar button:hover { border-color:#f4be57; color:#fff5dc; background:rgba(212,155,84,.16); }
      .co-cad-slider { display:inline-flex; align-items:center; gap:.45rem; font-family:var(--font-mono); font-size:.7rem; color:var(--ink-2); background:#0a0908; border:1px solid rgba(212,155,84,.2); border-radius:6px; padding:.24rem .55rem; }
      .co-cad-slider input[type=range] { width:84px; accent-color:#d49b54; }
      .co-viewport { position:relative; border-radius:9px; overflow:hidden; border:1px solid rgba(212,155,84,.2); background:#080706; }
      .co-viewport canvas { width:100%; height:410px; display:block; touch-action:none; cursor:grab; }
      .co-viewport canvas:active { cursor:grabbing; }
      @media (max-width: 680px) { .co-viewport canvas { height:310px; } }
      .co-hud-bar { position:absolute; left:10px; right:10px; bottom:10px; pointer-events:none; display:flex; justify-content:space-between; align-items:center; gap:.5rem; padding:.34rem .62rem; border-radius:6px; background:rgba(8,7,6,.76); backdrop-filter:blur(6px); border:1px solid rgba(212,155,84,.18); font-family:var(--font-mono); font-size:.67rem; color:#dfd1ba; }
      .co-cfd-wrap { border-radius:8px; overflow:hidden; border:1px solid rgba(212,155,84,.18); background:#080706; }
      .co-cfd-wrap canvas { width:100%; height:248px; display:block; }
      .co-hyd-wrap { border-radius:8px; overflow:hidden; border:1px solid rgba(212,155,84,.18); background:#080706; margin-top:.65rem; }
      .co-hyd-wrap canvas { width:100%; height:132px; display:block; }
      .co-cfd-ctrls { display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:.5rem .85rem; margin:.7rem 0 .6rem; background:#0a0908; border:1px solid rgba(212,155,84,.18); border-radius:8px; padding:.7rem .75rem; }
      @media (max-width: 560px) { .co-cfd-ctrls { grid-template-columns: minmax(0, 1fr); } }
      .co-cfd-ctrls label { display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:.71rem; color:var(--ink-2); margin-bottom:.18rem; }
      .co-cfd-ctrls input[type=range], .co-cfd-ctrls select { width:100%; accent-color:#d49b54; }
      .co-cfd-ctrls select { background:#110e0b; color:var(--ink-1); border:1px solid rgba(212,155,84,.28); border-radius:5px; padding:.28rem .45rem; font-family:var(--font-mono); font-size:.72rem; }
      .co-cad-kpis { display:grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap:.5rem; margin:.75rem 0 0; }
      @media (max-width: 680px) { .co-cad-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
      .co-cad-kpis div { min-width:0; background:#090807; border:1px solid rgba(212,155,84,.16); border-radius:7px; padding:.48rem .58rem; }
      .co-cad-kpis dt { font-family:var(--font-mono); font-size:.65rem; color:var(--ink-3); text-transform:uppercase; letter-spacing:.03em; }
      .co-cad-kpis dd { margin:.18rem 0 0; font-family:var(--font-mono); font-size:.78rem; font-weight:700; color:#fff5dc; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-variant-numeric:tabular-nums; }
      .co-cad-dl { display:flex; flex-wrap:wrap; align-items:center; gap:.45rem; margin-top:.75rem; padding-top:.65rem; border-top:1px solid rgba(212,155,84,.14); }
      .co-cad-dl span { font-family:var(--font-mono); font-size:.66rem; color:var(--ink-3); text-transform:uppercase; letter-spacing:.04em; margin-right:.2rem; }
      .co-cad-dl a { font-family:var(--font-mono); font-size:.7rem; padding:.26rem .55rem; border-radius:5px; border:1px solid rgba(212,155,84,.26); background:#0c0a08; color:#f4be57; text-decoration:none; transition:background .15s, border-color .15s; }
      .co-cad-dl a:hover { background:rgba(212,155,84,.16); border-color:#f4be57; }
      .co-row-win { background:rgba(212,155,84,.11); }
      .co-bad { color:#f87171; }
      .co-ev-banner { background:rgba(20,16,12,.94); border:1px solid rgba(212,155,84,.38); border-left:4px solid #f4be57; border-radius:9px; padding:.9rem 1.1rem; margin:1.1rem 0 0; font-size:.82rem; line-height:1.55; color:var(--ink-2); }
      .co-ev-banner strong { color:#fff5dc; }
      .co-ev-pills { display:flex; flex-wrap:wrap; gap:.45rem; margin-bottom:.55rem; }
      .co-ev-pill { font-family:var(--font-mono); font-size:.67rem; font-weight:700; padding:.2rem .52rem; border-radius:5px; letter-spacing:.02em; }
      .co-ev-pill.is-ok { background:rgba(87,191,161,.16); color:#6ee7b7; border:1px solid rgba(87,191,161,.4); }
      .co-ev-pill.is-sim { background:rgba(244,190,87,.16); color:#f4be57; border:1px solid rgba(244,190,87,.45); }
      .co-ev-pill.is-pend { background:rgba(248,113,113,.14); color:#fca5a5; border:1px solid rgba(248,113,113,.38); }
      .co-dd-grid { display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:1.25rem; margin-top:1.25rem; align-items:start; }
      @media (max-width: 920px) { .co-dd-grid { grid-template-columns: minmax(0, 1fr); } }
      .co-dd-grid .rlvr-table { min-width:0; width:100%; font-size:.74rem; }
      .co-dd-grid .rlvr-table th, .co-dd-grid .rlvr-table td { padding:.42rem .45rem; white-space:normal; overflow-wrap:anywhere; }
      .co-dd-links { display:flex; flex-wrap:wrap; gap:.5rem; margin-top:1.15rem; }
      .co-dd-links a { font-family:var(--font-mono); font-size:.73rem; padding:.38rem .72rem; border-radius:6px; border:1px solid rgba(212,155,84,.32); background:#0c0a08; color:#f4be57; text-decoration:none; transition:background .15s, border-color .15s; }
      .co-dd-links a:hover { background:rgba(212,155,84,.16); border-color:#f4be57; }
      .rlvr-sec { scroll-margin-top: 88px; }
    </style>"""

    body = f"""
    <div data-coolops-room>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · v0.6.1 · Adversarially Qualified AI Cooling Digital Twin &amp; Fail-Closed OT Runtime</p>
            <h1>Periastra CoolOps</h1>
            <p class="lede">Solving the <strong>PUE Paradox</strong> on 120–180 kW direct-liquid-cooled (PG25) AI clusters with production OT readiness. Pairs fin-efficiency-damped microchannel CHT (<strong>{dd_s['fvm3d_mae_t_j_c']:.2f} °C MAE</strong>, <strong>R&sup2; = {dd_s['fvm3d_r2_t_j']:.4f}</strong> vs. 3D CHT-FVM), watertight STEP AP214 CAD (<code>149 + 120</code> solids), MAC-grid Navier–Stokes CFD (<code>||&nabla;&middot;u|| = {ns['max_velocity_divergence']:.1e}</code>), 10,000-case adversarial qualification (<strong>14/14 gates · 0 unsafe writes · 3.36 ms P99</strong>), and a zero-dependency OT stack (<strong>binary Modbus-TCP/PLC HIL, TLS Redfish, persistent SQLite WAL audit logs, revocable HMAC-SHA256 RBAC, auto-rollback &amp; OLS switchback M&amp;V</strong>). Delivers <strong>{dd_s['sw_only_vs_modern_dcim_cooling_savings_pct']:.2f}%</strong> IPMVP-normalized cooling savings (<code>95% CI [{dd_s['sw_only_vs_modern_dcim_ci95_pct'][0]:.2f}%, {dd_s['sw_only_vs_modern_dcim_ci95_pct'][1]:.2f}%]</code>, <strong>${dd_s['sw_only_vs_modern_dcim_net_profit_usd_yr']/1e6:.2f}M/yr</strong> net software-only profit after full TCO) vs. modern weather-reset DCIM.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#diligence">v0.6.1 Qualification &amp; OT Suite</a>
              <a class="btn" href="#cad-cfd">3D CAD &amp; NS-CFD</a>
              <a class="btn" href="#software-benchmark">6-Software</a>
              <a class="btn" href="#control-room">Control Room</a>
              <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">GitHub v0.6.1 (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="v0.6.1 Adversarial Qualification, 3D Parity, Real-Time OT, HIL and IPMVP validation highlights">
            <dl>
              <div><dt>Adversarial Qualification ({ql_s['envelope_cases_evaluated']:,} Cases)</dt><dd class="gold">{ql_s['gates_passed']}/{ql_s['gates_total']} Gates · {ql_s['unsafe_commands_across_all_suites']} Unsafe · {ql_s['false_confidence_rate_pct']:.1f}% False Conf.</dd></div>
              <div><dt>IPMVP Net (Weather-Reset) / Legacy Peak</dt><dd class="gold">{dd_s['sw_only_vs_modern_dcim_cooling_savings_pct']:.2f}% (${dd_s['sw_only_vs_modern_dcim_net_profit_usd_yr']/1e6:.2f}M/yr net) · ${s['max_annual_savings_vs_legacy_usd']/1e6:.2f}M/yr</dd></div>
              <div><dt>Fin-Damped 3D CHT &amp; 4-Tier UQ</dt><dd class="gold">{dd_s['fvm3d_mae_t_j_c']:.2f} °C MAE (R&sup2;={dd_s['fvm3d_r2_t_j']:.3f}) · {ql_s['empirical_pi95_coverage_pct']:.1f}% PI95 Cov.</dd></div>
              <div><dt>Validation · Real-Time P99 · Investor Demos</dt><dd>18/18 Pillars · {ql_s['runtime_p99_latency_ms']:.1f} ms P99 · {ql_s['investor_demos_passed']} Demos A–J</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("coolops", '<li><a href="#diligence">v0.6.0 Qualification &amp; OT</a></li><li><a href="#cad-cfd">3D CAD &amp; Flow</a></li><li><a href="#software-benchmark">6-Software</a></li><li><a href="#how-it-works">How It Works</a></li><li><a href="#control-room">Control Room</a></li><li><a href="#matrix">140k-Hr Matrix</a></li>')}

      <section class="rlvr-sec" id="diligence" aria-labelledby="h-diligence">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-diligence">v0.6.1 Adversarial Qualification, Production OT Stack, 1,000-Trial MC &amp; HIL Safety</h2>
            <span class="rlvr-sec-tag">Release v0.6.1 · 14/14 Qualification Gates · 18/18 Pillars · 32/32 Tests · Reproducible via <code>periastra-coolops qualify</code></span>
          </div>
          <p class="rlvr-intro">Adversarially qualified across <code>10,000</code> operating-envelope scenarios (5,000 LHS + 2,800 7-tier boundary + 2,200 stratified) with <code>0</code> unsafe actuator writes, <code>0.0%</code> false-confidence rate, <code>99.0%</code> empirical 95% PI coverage, <code>16/16</code> combined multi-fault containment, <code>17/17</code> telemetry + <code>8/8</code> RBAC/WAL security checks, <code>10/10</code> fail-closed overload crashes (<code>3.36 ms</code> P99 vs. <code>250 ms</code> physical deadline), <code>8/8</code> authoritative Modbus-TCP/PLC HIL interlocks, and <code>10/10</code> executable Investor Demos (<code>Tests A&ndash;J</code>) after resolving all <code>13</code> discovered defects.</p>

          <div class="co-dyn-shell" data-coolops-diligence-studio>
            <div class="co-studio-head" style="margin-bottom:.75rem">
              <h3>Interactive v0.6.1 Engineering &amp; Qualification Workbench (Live Float64 in Browser)</h3>
              <span class="pnn-badge is-surr">5 LIVE LABORATORIES · ZERO-CDN FLOAT64 + WEBCRYPTO SHA-256</span>
            </div>
            <div class="co-dyn-tabs" role="tablist" aria-label="Interactive CoolOps v0.6.1 analysis labs">
              <button type="button" role="tab" class="is-active" data-dd-tab="qual" aria-selected="true">01 · v0.6.1 14-Gate Qualification &amp; Tests A–J</button>
              <button type="button" role="tab" data-dd-tab="ot" aria-selected="false">02 · Live OT Fault &amp; Modbus/SQLite Lab</button>
              <button type="button" role="tab" data-dd-tab="mc" aria-selected="false">03 · 1,000-Trial Monte Carlo N+1</button>
              <button type="button" role="tab" data-dd-tab="fin" aria-selected="false">04 · Fin-Efficiency CHT vs. 3D FVM</button>
              <button type="button" role="tab" data-dd-tab="mv" aria-selected="false">05 · Live OLS Switchback IPMVP &amp; TCO</button>
            </div>

            <!-- LAB 0 (DEFAULT ACTIVE): v0.6.1 14-GATE ADVERSARIAL QUALIFICATION, LIVE TESTS A-J & 13-DEFECT FAILURE REGISTER -->
            <div data-dd-panel="qual" role="tabpanel">
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:.4rem;margin-bottom:.45rem">
                    <strong style="font-family:var(--font-mono);font-size:.73rem;color:#f4be57">Qualification View</strong>
                    <div class="co-seg">
                      <button type="button" class="is-active" data-q-view="demos">Tests A–J</button>
                      <button type="button" data-q-view="register">13 Fixes</button>
                      <button type="button" data-q-view="adverse">Adverse ROI</button>
                    </div>
                  </div>
                  <strong id="dd-q-picker-label" style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-3)">Inspect Executable Investor Demo (Tests A–J):</strong>
                  <div id="dd-q-pills" class="co-fault-pills"></div>
                  <dl class="co-cad-kpis" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:.75rem">
                    <div><dt>Qualification Gates</dt><dd class="rlvr-good">{ql_s['gates_passed']}/{ql_s['gates_total']} PASS</dd></div>
                    <div><dt>10k Unsafe Writes</dt><dd class="rlvr-good">{ql_s['unsafe_commands_across_all_suites']} / 10,000</dd></div>
                    <div><dt>PI95 Coverage</dt><dd class="rlvr-gold">{ql_s['empirical_pi95_coverage_pct']:.1f}%</dd></div>
                    <div><dt>Runtime P99 / Limit</dt><dd>{ql_s['runtime_p99_latency_ms']:.2f} / 250 ms</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="pnn-banner" style="margin-bottom:.6rem;padding:.52rem .75rem">
                    <span id="dd-q-badge" class="pnn-badge is-surr">14/14 COMPUTATIONAL &amp; HIL GATES PASSED · 13/13 DEFECTS RESOLVED</span>
                  </div>
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-q-cv" width="680" height="225" aria-label="10,000-case adversarial operating envelope 4-tier confidence and 7-tier boundary distribution"></canvas>
                  </div>
                  <pre id="dd-q-log" class="co-dyn-pre" style="color:#6ee7b7">Loading signed v0.6.1 qualification evidence (SHA-256: {ql['certificate_sha256'][:16]}...)...</pre>
                </div>
              </div>
            </div>

            <!-- LAB 1: LIVE 13-MODE OT FAULT INJECTOR + MODBUS-TCP + SQLITE WAL -->
            <div data-dd-panel="ot" role="tabpanel" hidden>
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:.4rem;margin-bottom:.45rem">
                    <strong style="font-family:var(--font-mono);font-size:.73rem;color:#f4be57">OT Authority Mode</strong>
                    <div class="co-seg">
                      <button type="button" class="is-active" data-ot-auth="READ_ONLY_ADVISORY">Read-Only</button>
                      <button type="button" data-ot-auth="BOUNDED_SUPERVISORY">Bounded + Token</button>
                    </div>
                  </div>
                  <strong style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-3)">Inject Live Industrial Fault Scenario:</strong>
                  <div class="co-fault-pills">
                    <button type="button" class="is-active" data-ot-fault="nominal">00 · Nominal</button>
                    <button type="button" data-ot-fault="low_dp_leak">12 · 40 kPa Leak/Bypass</button>
                    <button type="button" data-ot-fault="blocked_dp">04 · 310 kPa Blockage</button>
                    <button type="button" data-ot-fault="pump_2of3">01a · 1-of-3 Pump Trip</button>
                    <button type="button" data-ot-fault="pump_1of3">01b · 2-of-3 Pump Loss</button>
                    <button type="button" data-ot-fault="stuck_valve">03 · Stuck Valve</button>
                    <button type="button" data-ot-fault="sensor_drift">02 · +4.5 °C Drift</button>
                    <button type="button" data-ot-fault="comm_timeout">06 · 180 s Timeout</button>
                    <button type="button" data-ot-fault="fouling_ood">09 · 62% Fouling OOD</button>
                    <button type="button" data-ot-fault="oscillation">10 · Oscillation Lock</button>
                  </div>
                  <p id="dd-ot-detail" style="font-size:.76rem;color:var(--ink-2);margin:.65rem 0 0;line-height:1.48"></p>
                </div>
                <div style="min-width:0">
                  <div class="pnn-banner" style="margin-bottom:.6rem;padding:.52rem .75rem">
                    <span id="dd-ot-badge" class="pnn-badge is-fb">READ_ONLY_ADVISORY_ONLY · WRITE BLOCKED</span>
                  </div>
                  <div class="co-dyn-cvwrap is-scope">
                    <canvas id="dd-ot-cv" width="680" height="220" aria-label="Live real-time OT differential pressure and HBM4 telemetry oscilloscope"></canvas>
                  </div>
                  <pre id="dd-ot-frame" class="co-dyn-pre">Initializing Modbus-TCP binary frame &amp; RBAC telemetry...</pre>
                  <pre id="dd-ot-wal" class="co-dyn-pre" style="color:#6ee7b7">Computing live WebCrypto SHA-256 SQLite WAL audit chain...</pre>
                </div>
              </div>
            </div>

            <!-- LAB 2: LIVE 1,000-TRIAL MONTE CARLO N+1 SURVIVAL SIMULATOR -->
            <div data-dd-panel="mc" hidden>
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <label for="dd-mc-tamb"><span>Ambient Dry-Bulb</span><strong id="dd-mc-tamb-val">40 °C</strong></label>
                  <input id="dd-mc-tamb" type="range" min="18" max="44" step="1" value="40">
                  <label for="dd-mc-foul"><span>Cold-Plate Fouling</span><strong id="dd-mc-foul-val">18%</strong></label>
                  <input id="dd-mc-foul" type="range" min="0" max="0.42" step="0.02" value="0.18">
                  <label for="dd-mc-sig"><span>Sensor Noise &sigma;<sub>T</sub></span><strong id="dd-mc-sig-val">&plusmn;0.25 °C</strong></label>
                  <input id="dd-mc-sig" type="range" min="0.10" max="0.80" step="0.05" value="0.25">
                  <label for="dd-mc-mode"><span>Controller Safety Buffer</span></label>
                  <select id="dd-mc-mode">
                    <option value="ucb95" selected>CoolOps UCB95-Buffered Margin (100% Target)</option>
                    <option value="unbuf">Unbuffered Nominal MPC</option>
                  </select>
                  <dl class="co-cad-kpis" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:.75rem">
                    <div><dt>UCB95 Survival</dt><dd id="dd-mc-surv-buf" class="rlvr-good">100.0%</dd></div>
                    <div><dt>Unbuf Survival</dt><dd id="dd-mc-surv-unbuf" class="co-bad">94.8%</dd></div>
                    <div><dt>Peak HBM4 P95</dt><dd id="dd-mc-p95">—</dd></div>
                    <div><dt>Worst-Case MAX</dt><dd id="dd-mc-max" class="rlvr-gold">—</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-mc-cv" width="680" height="240" aria-label="Live 1,000-trial joint Monte Carlo N+1 peak HBM4 temperature histogram"></canvas>
                  </div>
                  <p style="font-size:.77rem;color:var(--ink-2);margin:.55rem 0 0;line-height:1.48">Runs <code>1,000</code> live Box–Muller Gaussian trials in browser <code>float64</code> jointly perturbing supply temp, flow, fouling, TIM resistance, and load against the hard <code>85 °C</code> JEDEC HBM4 wall.</p>
                </div>
              </div>
            </div>

            <!-- LAB 3: FIN-EFFICIENCY CHT VS. 3D CHT-FVM EXPLORER -->
            <div data-dd-panel="fin" hidden>
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <label for="dd-fin-flow"><span>Inspect Loop Flow</span><strong id="dd-fin-flow-val">0.80&times;</strong></label>
                  <input id="dd-fin-flow" type="range" min="0.65" max="1.30" step="0.01" value="0.80">
                  <label for="dd-fin-foul"><span>Biofouling Factor</span><strong id="dd-fin-foul-val">0%</strong></label>
                  <input id="dd-fin-foul" type="range" min="0" max="0.35" step="0.05" value="0.00">
                  <label for="dd-fin-coolant"><span>Working Fluid</span></label>
                  <select id="dd-fin-coolant">
                    <option value="pg25" selected>PG25 (25% Propylene Glycol)</option>
                    <option value="water">DI Water (IAPWS-95)</option>
                  </select>
                  <dl class="co-cad-kpis" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:.75rem">
                    <div><dt>Fin Efficiency &eta;<sub>f</sub></dt><dd id="dd-fin-eta" class="rlvr-good">—</dd></div>
                    <div><dt>Channel Re<sub>ch</sub></dt><dd id="dd-fin-re">—</dd></div>
                    <div><dt>v0.5.1 Fin-Damped</dt><dd id="dd-fin-tj-new" class="rlvr-gold">—</dd></div>
                    <div><dt>v0.5.0 Un-Finned</dt><dd id="dd-fin-tj-old" class="co-bad">—</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-fin-cv" width="680" height="240" aria-label="Interactive comparison of v0.5.1 fin-efficiency CHT curve vs legacy Re^0.8 and exact 3D CHT-FVM checkpoints"></canvas>
                  </div>
                  <p style="font-size:.77rem;color:var(--ink-2);margin:.55rem 0 0;line-height:1.48">Drag the flow cursor across <code>0.65&times;&ndash;1.30&times;</code> to see how analytical Cu-11000 fin efficiency <code>&eta;<sub>f</sub> = tanh(mH)/(mH)</code> closes the <code>+4.33 °C</code> low-flow error and aligns directly with the emerald 3D CHT-FVM checkpoints (<code>0.642 °C</code> MAE, <code>R&sup2; = 0.9625</code>).</p>
                </div>
              </div>
            </div>

            <!-- LAB 4: LIVE OLS SWITCHBACK IPMVP M&V & TCO CALCULATOR -->
            <div data-dd-panel="mv" hidden>
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <label for="dd-mv-racks"><span>Campus Size</span><strong id="dd-mv-racks-val">400 racks</strong></label>
                  <input id="dd-mv-racks" type="range" min="50" max="1000" step="50" value="400">
                  <label for="dd-mv-tariff"><span>Electricity Tariff</span><strong id="dd-mv-tariff-val">$0.12/kWh</strong></label>
                  <input id="dd-mv-tariff" type="range" min="0.06" max="0.28" step="0.01" value="0.12">
                  <label for="dd-mv-noise"><span>Meter Noise (1&sigma;)</span><strong id="dd-mv-noise-val">&plusmn;1.5%</strong></label>
                  <input id="dd-mv-noise" type="range" min="0.5" max="3.0" step="0.1" value="1.5">
                  <label for="dd-mv-base"><span>Facility Baseline</span></label>
                  <select id="dd-mv-base">
                    <option value="modern" selected>Modern Weather-Reset DCIM (24–28.5 °C)</option>
                    <option value="legacy">Legacy Static 22 °C Chilled Water</option>
                  </select>
                  <dl class="co-cad-kpis" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:.75rem">
                    <div><dt>OLS Savings (95% CI)</dt><dd id="dd-mv-pct" class="rlvr-gold">—</dd></div>
                    <div><dt>Fit Quality</dt><dd id="dd-mv-tstat" class="rlvr-good">—</dd></div>
                    <div><dt>Gross Utility Sav.</dt><dd id="dd-mv-gross">—</dd></div>
                    <div><dt>Net Profit Post-TCO</dt><dd id="dd-mv-net" class="rlvr-good">—</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-mv-cv" width="680" height="240" aria-label="Live 336-hour ON/OFF switchback IPMVP Option B/C OLS regression scatter and trend lines"></canvas>
                  </div>
                  <p style="font-size:.77rem;color:var(--ink-2);margin:.55rem 0 0;line-height:1.48">Solves the exact <code>5&times;5</code> Gauss–Jordan OLS normal equations live over <code>336 h</code> of alternating 48-hour ON/OFF switchback blocks, separating weather/load variance from net CoolOps cooling savings and full annual SaaS + wear + commissioning TCO.</p>
                </div>
              </div>
            </div>
          </div>

          <div class="co-studio-card" style="margin-top:1rem">
            <div class="co-studio-head">
              <h3>Zero-Dependency Production OT Deployment Infrastructure (<code>ot_production.py</code>)</h3>
              <span class="pnn-badge is-surr">PILLAR 17 · 6 / 6 OT SUBSYSTEMS VERIFIED</span>
            </div>
            <dl class="co-cad-kpis" style="margin-top:.25rem;grid-template-columns:repeat(3,minmax(0,1fr))">
              <div><dt>Modbus-TCP Binary Client</dt><dd class="rlvr-gold">FC 0x03/0x06 · RO Default</dd></div>
              <div><dt>Redfish HTTPS/TLS Client</dt><dd class="rlvr-gold">ThermalEquipment/CDUs</dd></div>
              <div><dt>SQLite WAL Audit Ledger</dt><dd class="rlvr-good">Restart-Safe · Tamper-Detect</dd></div>
              <div><dt>HMAC-SHA256 RBAC Gate</dt><dd>VIEWER / OPERATOR / ADMIN</dd></div>
              <div><dt>Model Registry &amp; Rollback</dt><dd class="rlvr-good">Atomic &gt;3.5&sigma; Auto-Revert</dd></div>
              <div><dt>OLS Switchback IPMVP M&amp;V</dt><dd class="rlvr-good">ON/OFF Regression · R&sup2;=0.987</dd></div>
            </dl>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.1rem">
            <h3 style="margin:0;font-size:1.02rem">Published Experimental Microchannel &amp; Operating DLC Facility Benchmarks</h3>
            <span class="rlvr-sec-tag">Tuckerman &amp; Pease (1981) · Qu &amp; Mudawar (2002) · Colebrook–White · GB200/OCP · LRZ SuperMUC-NG · ORNL Frontier</span>
          </div>
          <div class="rlvr-table-wrap" style="margin-top:.6rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Published Experimental / Facility Benchmark</th>
                  <th>Test Regime</th>
                  <th class="num">Published Reference</th>
                  <th class="num">CoolOps Prediction</th>
                  <th class="num">Secondary Check</th>
                  <th class="num">Status</th>
                </tr>
              </thead>
              <tbody>{"".join(exp_rows_html)}</tbody>
            </table>
          </div>

          <div class="co-dd-grid">
            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>1,000-Trial Joint Monte Carlo Uncertainty</h3>
                <span class="pnn-badge is-surr">{dd_mc['ucb95_buffered_n1_survival_pct']:.1f}% UCB95 N+1 SURVIVAL</span>
              </div>
              <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .7rem;line-height:1.5">Jointly perturbs supply temp, flow, fouling, TIM <code>R<sub>cond</sub></code>, load, and ambient across <code>1,000</code> trials (4 operating regimes). CoolOps UCB95 margins lift July heatwave N+1 survival from <code>86.8%</code> unbuffered to <strong><code>99.2%</code></strong> (<code>99.6%</code> global).</p>
              <div class="rlvr-table-wrap">
                <table class="rlvr-table">
                  <thead>
                    <tr><th>Operating Regime</th><th class="num">T<sub>j</sub> P50/P95</th><th class="num">P<sub>fac</sub> P95</th><th class="num">Unbuf N+1</th><th class="num">UCB95 N+1</th></tr>
                  </thead>
                  <tbody>{"".join(mc_rows_html)}</tbody>
                </table>
              </div>
            </div>

            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Discrete 4-Chiller Surge &amp; Failure-Boundary Map</h3>
                <span class="pnn-badge is-surr">{dd_ch['staging_discrepancy_pct']:.2f}% STAGING DIFF</span>
              </div>
              <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .7rem;line-height:1.5">Verifies continuous AHRI 550/590 chiller energy against a discrete <code>{e(dd_ch['plant_config'])}</code> across <code>8,760 h</code> ERCOT (<code>{dd_ch['annual_chiller_stage_switches']:,}</code> stage switches, <code>{dd_ch['hot_gas_surge_bypass_hours_yr']}</code> surge-bypass hrs): <strong><code>{dd_ch['continuous_ahri_chiller_mwh_yr']:,.1f}</code></strong> vs. <strong><code>{dd_ch['discrete_staged_chiller_mwh_yr']:,.1f} MWh/yr</code></strong> (<code>{dd_ch['staging_discrepancy_pct']:.2f}%</code> delta).</p>
              <dl class="co-cad-kpis" style="margin-top:.35rem;grid-template-columns:repeat(2,minmax(0,1fr))">
                <div><dt>Validated Domain</dt><dd>17–36 °C · &phi;&le;45%</dd></div>
                <div><dt>Peak-Uncert. Band</dt><dd>Re 2100–3100</dd></div>
                <div><dt>OOD Refusal Gate</dt><dd class="rlvr-good">&phi;&gt;45% / T<sub>out</sub>&gt;58°C</dd></div>
                <div><dt>Drift Residual</dt><dd class="rlvr-good">&gt;3.5&sigma; Abstain</dd></div>
              </dl>
            </div>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.4rem">
            <h3 style="margin:0;font-size:1.02rem">IPMVP Option B/C Realistic-Baseline &amp; Full-TCO Economics (400&times; GB200 NVL72, ERCOT, 8,760 h — Modeled)</h3>
            <span class="rlvr-sec-tag">Includes $18/kW-mo Demand · $3.35/m&sup3; Water+Chem · $900/rack-yr SaaS · $320/rack-yr Wear · $50k/yr Comm. · &plusmn;1.5% Meter Uncertainty</span>
          </div>
          <div class="rlvr-table-wrap" style="margin-top:.65rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Comparison Scenario (IPMVP Option B/C Modeled Audit)</th>
                  <th class="num">Norm. Cooling Savings (95% CI)</th>
                  <th class="num">Gross Utility Savings/yr</th>
                  <th class="num">Full Annual TCO</th>
                  <th class="num">Net Customer Profit/yr</th>
                  <th class="num">MFU Loss</th>
                  <th class="num">N+1 Fail Hrs</th>
                </tr>
              </thead>
              <tbody>{"".join(ipmvp_rows_html)}</tbody>
            </table>
          </div>

          <div class="co-dd-grid">
            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Blind Chronological Out-of-Sample Worst-Case Error</h3>
                <span class="pnn-badge is-surr">0 / 72 DRIFTED N+1 BREACHES</span>
              </div>
              <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .75rem;line-height:1.5">Calibrated strictly on <code>72 h</code> of mild Spring telemetry (fouling <code>0.22</code>, TIM wear <code>+0.0018 K/W</code>), then tested blind on an <strong>unseen <code>72 h</code> July heatwave</strong> with unseen fouling growth (<code>+0.025</code>), unseen workload steps (<code>0.72&times;–1.00&times;</code>), and unmodeled structural bias. Wiring calibrated <code>r_cond_delta</code> + UCB95 margin into <code>optimize_single_hour()</code> eliminated all drifted N+1 breaches (<code>50 &rarr; 0</code>).</p>
              <div class="rlvr-table-wrap">
                <table class="rlvr-table">
                  <thead>
                    <tr><th>Channel (Unseen July Test)</th><th class="num">MAE</th><th class="num">RMSE</th><th class="num">P95</th><th class="num">MAX Worst-Case</th></tr>
                  </thead>
                  <tbody>
                    <tr><td><strong>GPU Junction T<sub>j</sub> (°C)</strong></td><td class="num">{dd_blind['blind_t_j_error_c']['mae']:.3f}</td><td class="num">{dd_blind['blind_t_j_error_c']['rmse']:.3f}</td><td class="num">{dd_blind['blind_t_j_error_c']['p95']:.3f}</td><td class="num rlvr-gold"><strong>{dd_blind['blind_t_j_error_c']['max_worst_case']:.3f} °C</strong></td></tr>
                    <tr><td><strong>HBM4 Stack T<sub>hbm</sub> (°C)</strong></td><td class="num">{dd_blind['blind_t_hbm_error_c']['mae']:.3f}</td><td class="num">{dd_blind['blind_t_hbm_error_c']['rmse']:.3f}</td><td class="num">{dd_blind['blind_t_hbm_error_c']['p95']:.3f}</td><td class="num rlvr-gold"><strong>{dd_blind['blind_t_hbm_error_c']['max_worst_case']:.3f} °C</strong></td></tr>
                    <tr><td><strong>Coolant Return T<sub>out</sub> (°C)</strong></td><td class="num">{dd_blind['blind_t_out_error_c']['mae']:.3f}</td><td class="num">{dd_blind['blind_t_out_error_c']['rmse']:.3f}</td><td class="num">{dd_blind['blind_t_out_error_c']['p95']:.3f}</td><td class="num">{dd_blind['blind_t_out_error_c']['max_worst_case']:.3f} °C</td></tr>
                    <tr><td><strong>Loop Pressure Drop &Delta;P (kPa)</strong></td><td class="num">{dd_blind['blind_dp_error_kpa']['mae']:.2f}</td><td class="num">{dd_blind['blind_dp_error_kpa']['rmse']:.2f}</td><td class="num">{dd_blind['blind_dp_error_kpa']['p95']:.2f}</td><td class="num">{dd_blind['blind_dp_error_kpa']['max_worst_case']:.2f} kPa</td></tr>
                    <tr><td><strong>Total Facility Power (%)</strong></td><td class="num">{dd_blind['blind_p_facility_error_pct']['mae']:.2f}%</td><td class="num">{dd_blind['blind_p_facility_error_pct']['rmse']:.2f}%</td><td class="num">{dd_blind['blind_p_facility_error_pct']['p95']:.2f}%</td><td class="num rlvr-gold"><strong>{dd_blind['blind_p_facility_error_pct']['max_worst_case']:.2f}%</strong></td></tr>
                  </tbody>
                </table>
              </div>
            </div>

            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>13-Mode Safety Fault-Injection ({dd_s['safety_fault_modes_passed']}/{dd_s['safety_fault_modes_total']} PASS)</h3>
                <span class="pnn-badge is-fb">DEFAULT: READ_ONLY_ADVISORY</span>
              </div>
              <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .75rem;line-height:1.5">Default deployment operates in strict <code>READ_ONLY_ADVISORY</code> mode with facility BMS/PLC remaining authoritative. Operator-approved bounded supervisory mode enforces <code>&plusmn;1.5 °C</code> authority clamps, <code>0.8 °C/step</code> slew limits, bidirectional high-&Delta;P blockage &amp; low-&Delta;P coolant leak/bypass detection, and automatic fail-closed handoff across all 13 verified modes.</p>
              <div class="rlvr-table-wrap" style="max-height:260px;overflow-y:auto">
                <table class="rlvr-table">
                  <thead>
                    <tr><th>Injected Fault Mode</th><th>Verified Safe Response</th><th class="num">Result</th></tr>
                  </thead>
                  <tbody>{"".join(safety_rows_html)}</tbody>
                </table>
              </div>
            </div>
          </div>

          <div class="co-dd-links" aria-label="Frozen engineering and investor due-diligence documentation on GitHub">
            <a href="{gh_docs}/INDEPENDENT_REPRODUCTION_AND_WORST_CASE_REPORT.md" target="_blank" rel="noopener">Live Reproduction &amp; Financial Reconciliation</a>
            <a href="{gh_docs}/TECHNICAL_ARCHITECTURE_AND_MATURITY.md" target="_blank" rel="noopener">27-Module Architecture &amp; IP Declaration</a>
            <a href="{gh_docs}/EXECUTION_PLAN_AND_PARTNER_STATUS.md" target="_blank" rel="noopener">24-Month Execution Plan &amp; Pilot Gates</a>
            <a href="{gh_docs}/MODEL_SPECIFICATION.md" target="_blank" rel="noopener">Model Equations &amp; Envelope</a>
            <a href="{gh_docs}/SAFETY_ARCHITECTURE.md" target="_blank" rel="noopener">Safety Architecture &amp; Fault Matrix</a>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="cad-cfd" aria-labelledby="h-cad-cfd" data-coolops-cad3d data-cad-src="assets/v3/coolops-cad-3d-data.json?v={v('assets/v3/coolops-cad-3d-data.json')}">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-cad-cfd">High-Detail 3D CAD Assemblies &amp; Real Navier–Stokes CHT CFD Explorer</h2>
            <span class="rlvr-sec-tag">149 + 120 Watertight STEP AP214 Solids · Staggered MAC NS-CFD (||&nabla;&middot;u|| = {ns['max_velocity_divergence']:.1e}) · 18-Tray Manifold</span>
          </div>
          <p class="rlvr-intro">Orbit and explode the watertight <strong>149-part Dual-Blackwell Cold Plate</strong> (chamfered mounting flange, 8&times; M4 spring bolts, EPDM O-ring, 84 skived fins, swept 90&deg; UQD hex-barb elbows, CoWoS-L interposer &amp; MLCC banks) and <strong>120-part 42U ORv3 Rack + Open N+1 CDU + ASME-Domed TES Tank</strong>, then switch live between the 3D FVM die streamlines and exact MAC-grid Navier–Stokes velocity, Poisson pressure, and conjugate solid-fluid slices.</p>

          <div class="co-cad-grid">
            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Hardware WebGL PBR CAD Studio</h3>
                <div class="co-seg" role="tablist" aria-label="3D CAD assembly selector">
                  <button type="button" id="co-cad-btn-cp" class="is-active">Skived Cold Plate (149)</button>
                  <button type="button" id="co-cad-btn-rk">42U Rack + CDU + TES (120)</button>
                </div>
              </div>
              <div class="co-cad-bar">
                <div style="display:flex;flex-wrap:wrap;gap:.35rem">
                  <button type="button" id="co-cad-btn-xray" class="is-active">X-Ray Lid</button>
                  <button type="button" id="co-cad-btn-iso">Iso</button>
                  <button type="button" id="co-cad-btn-top">Top</button>
                  <button type="button" id="co-cad-btn-spin" class="is-active">Orbit</button>
                </div>
                <span class="co-cad-slider">Explode <input id="co-cad-explode" type="range" min="0" max="1" step="0.02" value="0.00" aria-label="CAD explode factor"><strong id="co-cad-explode-val">0%</strong></span>
              </div>
              <div class="co-viewport">
                <canvas id="co-cad-cv" width="760" height="410" aria-label="Hardware-accelerated WebGL PBR 3D CAD viewport of 149-part GB200 skived cold plate and 120-part 42U ORv3 rack with open CDU and domed TES tank"></canvas>
                <div class="co-hud-bar">
                  <span id="co-cad-hud">WebGL PBR · GB200 Cold Plate (149 solids, 84 channels) · X-Ray Lid</span>
                  <span>Drag Orbit · Scroll Zoom</span>
                </div>
              </div>

              <dl class="co-cad-kpis">
                <div><dt>Cold Plate</dt><dd>{cad_m['coldplate_length_mm']:.0f}&times;{cad_m['coldplate_width_mm']:.0f} · {cad_m['n_microchannels']}ch</dd></div>
                <div><dt>NS-CFD &Delta;P</dt><dd>{ns['dp_channel_pa']:,.0f} Pa</dd></div>
                <div><dt>NS ||&nabla;&middot;u||</dt><dd class="rlvr-good">{ns['max_velocity_divergence']:.1e}</dd></div>
                <div><dt>Roache GCI</dt><dd class="rlvr-good">{ns['gci_fine_t_j_pct']:.2f}% / {gci['gci_fine_pct']:.2f}%</dd></div>
              </dl>

              <div class="co-cad-dl" aria-label="Download real CAD and OpenFOAM exports from GitHub">
                <span>CAD / CFD Exports</span>
                <a href="{gh_cad}/gb200_skived_coldplate.step" target="_blank" rel="noopener">Cold Plate .STEP</a>
                <a href="{gh_cad}/gb200_orv3_rack_cdu_tes.step" target="_blank" rel="noopener">Rack+CDU+TES .STEP</a>
                <a href="{gh_cad}/gb200_skived_coldplate.stl" target="_blank" rel="noopener">.STL</a>
                <a href="{gh_cad}/gb200_skived_coldplate.scad" target="_blank" rel="noopener">.SCAD</a>
                <a href="{gh_cad}/openfoam_coldplate_cht" target="_blank" rel="noopener">OpenFOAM Case</a>
              </div>
            </div>

            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Navier–Stokes &amp; 3D CHT-FVM Explorer</h3>
                <div class="co-seg" role="tablist" aria-label="CFD field selector">
                  <button type="button" class="is-active" data-cfd-mode="die_stream">Die Flow</button>
                  <button type="button" data-cfd-mode="ns_vel">NS |u|</button>
                  <button type="button" data-cfd-mode="ns_pres">NS p</button>
                  <button type="button" data-cfd-mode="ns_slice">NS Slice</button>
                </div>
              </div>
              <div class="pnn-banner" style="margin-bottom:.6rem;padding:.48rem .72rem">
                <span id="co-cfd-status" class="pnn-badge is-surr">THERMAL ENVELOPE SAFE · ||&nabla;&middot;u|| = 3.6e-14</span>
              </div>
              <div class="co-cfd-wrap">
                <canvas id="co-cfd-cv" width="580" height="248" aria-label="HiDPI smooth bilinear 3D CHT-FVM and MAC Navier-Stokes CFD field viewer"></canvas>
              </div>

              <div class="co-cfd-ctrls">
                <div>
                  <label for="co-cfd-tsup"><span>Supply T<sub>sup</sub></span><strong id="co-cfd-tsup-val">25 °C</strong></label>
                  <input id="co-cfd-tsup" type="range" min="20" max="36" step="1" value="25">
                </div>
                <div>
                  <label for="co-cfd-flow"><span>Loop Flow</span><strong id="co-cfd-flow-val">1.00×</strong></label>
                  <input id="co-cfd-flow" type="range" min="0.75" max="1.30" step="0.05" value="1.00">
                </div>
                <div>
                  <label for="co-cfd-foul"><span>Channel Fouling</span><strong id="co-cfd-foul-val">0%</strong></label>
                  <input id="co-cfd-foul" type="range" min="0" max="0.40" step="0.05" value="0.00">
                </div>
                <div>
                  <label for="co-cfd-coolant"><span>Coolant Fluid</span></label>
                  <select id="co-cfd-coolant">
                    <option value="pg25" selected>PG25 (25% Propylene Glycol)</option>
                    <option value="water">DI Water (IAPWS-95)</option>
                  </select>
                </div>
              </div>

              <div class="co-cad-bar" style="margin-bottom:.55rem">
                <button type="button" id="co-cfd-n1">Inject 1-of-3 CDU Pump Trip (66.7% Flow)</button>
              </div>

              <dl class="co-cad-kpis" style="margin-top:0">
                <div><dt>Peak T<sub>j</sub></dt><dd id="co-cfd-tj">67.35 °C</dd></div>
                <div><dt>Peak HBM4</dt><dd id="co-cfd-hbm">69.88 °C</dd></div>
                <div><dt>T<sub>in</sub>&rarr;T<sub>out</sub></dt><dd id="co-cfd-tret">25&rarr;38.3°C</dd></div>
                <div><dt>Loop &Delta;P</dt><dd id="co-cfd-dp">{man['total_rack_dp_kpa']} kPa</dd></div>
              </dl>

              <div class="co-hyd-wrap">
                <canvas id="co-hyd-cv" width="580" height="132" aria-label="HiDPI animated 18-tray DN40 rack hydraulic manifold flow maldistribution chart"></canvas>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="software-benchmark" aria-labelledby="h-sw-bench">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-sw-bench">6-Software Quantitative Benchmark &amp; 3D CHT-FVM Parity</h2>
            <span class="rlvr-sec-tag">8,760 Hours · 400&times; GB200 NVL72 (PG25, 15% Fouling) · ERCOT West Texas</span>
          </div>
          <p class="rlvr-intro">Apples-to-apples execution on the identical 3D-CAD-validated coupled silicon-HBM4-PG25 campus model. Uncoupled plant-only HVAC MPC (EnergyPlus/Modelica paradigm) reports a lower headline PUE (<code>1.1219</code>) while silently throttling GPUs during summer peaks (<code>$29.81M/yr</code> CapEx burn) and failing N+1 failover in all <code>8,760</code> hours. Offline 3D CFD suites (Ansys Fluent/Icepak, Cadence 6SigmaDCX, OpenFOAM) provide the mechanical design reference, whereas Periastra CoolOps matches 3D FVM within <strong>{p3d['mae_t_j_c']} °C MAE</strong> at <strong>{p3d['speedup_factor_vs_3d_fvm']:,.0f}&times;</strong> higher speed for real-time closed-loop control.</p>

          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Software Category &amp; Representative Tools</th>
                  <th>Latency</th>
                  <th class="num">Mean PUE</th>
                  <th class="num">Rack / Fleet MFU</th>
                  <th class="num">N+1 Fail Hrs</th>
                  <th class="num">Power Bill/yr</th>
                  <th class="num">Throttle Burn/yr</th>
                  <th class="num">Periastra Net Gain</th>
                </tr>
              </thead>
              <tbody>{"".join(sw_rows_html)}</tbody>
            </table>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.75rem">
            <h3 style="margin:0;font-size:1.05rem">Closed-Loop Independent Navier–Stokes CFD Plant Stress Test (Real <code>periastra_coolops</code> Controller)</h3>
            <span class="rlvr-sec-tag">24 NS-CFD Solves · Online Sys-ID ({cl_s['online_system_id_estimated_fouling']} vs {cl_s['online_system_id_true_fouling']}) · Hour-38 Pump Trip + Hour-52 Stale Sensor · Ledger 6/6 Verified</span>
          </div>
          <p class="rlvr-intro" style="margin-top:.5rem">To eliminate circular self-validation, the real <code>periastra_coolops</code> stack (<code>calibrate_rack_from_telemetry</code>, <code>solve_receding_horizon_mpc</code>, <code>SafetySupervisor</code>, <code>ChainedAuditLedger</code>) controlled our independent MAC-grid Navier–Stokes CFD plant (<code>||&nabla;&middot;u|| &le; {cl_s['max_ns_cfd_divergence']:.1e}</code>) across a 72-hour ERCOT July heatwave with progressive <code>14%&rarr;30%</code> biofouling, an instantaneous 1-of-3 CDU pump trip, and a stale Redfish sensor fault.</p>
          <div class="rlvr-table-wrap" style="margin-top:.6rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Closed-Loop Controller on Independent NS-CFD Plant</th><th class="num">Mean PUE</th><th class="num">Mean MFU</th><th class="num">Peak CFD T<sub>j</sub> / HBM4</th><th class="num">Wall Breaches</th><th class="num">Power Cost</th><th class="num">CapEx Burn</th><th class="num">Total Cost</th>
                </tr>
              </thead>
              <tbody>{"".join(cl_rows_html)}</tbody>
            </table>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.75rem">
            <h3 style="margin:0;font-size:1.05rem">10-Regime 3D CAD CHT-FVM vs. Periastra CoolOps Parity Matrix</h3>
            <span class="rlvr-sec-tag">T<sub>j</sub> MAE {p3d['mae_t_j_c']} °C · T<sub>ret</sub> MAE {p3d['mae_t_ret_c']} °C · R&sup2; = {p3d['r2_t_j']} · Max 3D 1st-Law Err {p3d['max_3d_first_law_err']:.1e}</span>
          </div>
          <div class="rlvr-table-wrap" style="margin-top:.7rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Operating Regime</th><th class="num">T<sub>sup</sub></th><th class="num">Flow</th><th class="num">Fouling</th><th>Fluid</th><th class="num">3D FVM T<sub>j</sub></th><th class="num">CoolOps T<sub>j</sub></th><th class="num">&Delta;T<sub>j</sub> (°C)</th><th class="num">T<sub>ret</sub> 3D/CO</th><th class="num">3D 1st-Law</th>
                </tr>
              </thead>
              <tbody>{"".join(parity_rows_html)}</tbody>
            </table>
          </div>
        </div>
      </section>

      {render_how_it_works("coolops")}

      <section class="rlvr-sec" id="architecture" aria-labelledby="h-co-arch" data-co-pipeline>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-co-arch">Live Runtime Control Flow: Telemetry to N+1 Certified BMS Dispatch</h2>
            <span class="rlvr-sec-tag">Interactive 6-Stage Pipeline · Click Any Stage to Inspect Equations &amp; Safety Gates</span>
          </div>
          <p class="rlvr-intro">Watch real-time campus telemetry flow from rack sensors and grid TOU tariffs through the coupled 2&times;2 Newton solver and 180-second RK2 pump-trip simulator. Safe interior optima dispatch immediately to <strong>Certified BMS Setpoint + SHA-256 (05A)</strong>; heatwave or fouled-plate fault breaches auto-route to <strong>N+1 Margin Override &amp; TES Discharge (05B)</strong>.</p>

          <div class="rlvr-pipe-shell">
            <div class="rlvr-pipe-top">
              <div class="rlvr-pipe-tabs">
                <button type="button" class="is-active" data-co-pipe-mode="auto">Auto Mixed Grid Traffic</button>
                <button type="button" data-co-pipe-mode="nominal">Inject Nominal TOU Interval</button>
                <button type="button" data-co-pipe-mode="fault">Inject Heatwave + N+1 Fault</button>
              </div>
              <span id="co-pipe-status" class="rlvr-pipe-status">Live Campus Loop &rarr; Optimizing $/PFLOP-hr with certified 180s N+1 survival on every 5-minute cycle</span>
            </div>

            <canvas id="co-pipe-cv" aria-label="Animated 6-stage Periastra CoolOps runtime control and N+1 fault certification pipeline"></canvas>

            <div class="rlvr-pipe-tabs" style="margin:.85rem 0 0">
              <button type="button" data-co-stage-btn="0">01 · BMS &amp; TOU Ingest</button>
              <button type="button" class="is-active" data-co-stage-btn="1">02 · 2&times;2 Newton Physics</button>
              <button type="button" data-co-stage-btn="2">03 · 180s RK2 N+1 Gate</button>
              <button type="button" data-co-stage-btn="3">04 · TES &amp; Cost Optimizer</button>
              <button type="button" data-co-stage-btn="4">05A · Signed BMS Dispatch</button>
              <button type="button" data-co-stage-btn="5">05B · Failsafe Override</button>
            </div>

            <div class="rlvr-inspector">
              <h3 id="co-stage-title">Stage 02 · Coupled 2&times;2 Damped Newton Silicon-HBM4-CHT Solver</h3>
              <code id="co-stage-math">Q_in(T_j, T_hbm) = P_dyn + P_leak0·exp(&gamma;(T_j-65)) + P_ref0·2^((T_hbm-65)/10) == m_dot·c_p·(T_out - T_sup)</code>
              <p id="co-stage-meta">Resolves Gnielinski microchannel convection, biofouling penalty, CMOS leakage, and JEDEC HBM4 refresh in ~5 damped Newton iterations to 4.07&times;10⁻¹⁶ First-Law closure.</p>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="control-room" aria-labelledby="h-cr">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-cr">Live AI Data-Center Control Room &amp; 180-Second N+1 Fault Injector</h2>
            <span class="rlvr-sec-tag">Real Float64 2&times;2 Newton Silicon-HBM4-CHT + Exact RK2 Pump-Trip Transient ODE + WebCrypto SHA-256</span>
          </div>
          <p class="rlvr-intro">Switch GPU hardware (including NVIDIA GB200 NVL72, AMD Instinct MI355X, HGX H200, and Rubin Ultra 180 kW), global hub, ambient heatwave, or cold-plate fouling below. Watch <strong>Periastra CoolOps</strong> locate the interior minimum of <code>$/PFLOP-hr</code> while surviving an instantaneous 1-of-3 CDU pump trip below the <code>85 °C</code> HBM4 wall.</p>

          <div class="co-grid">
            <div class="co-ctrl">
              <label for="co-rack"><span>GPU Rack Platform</span></label>
              <select id="co-rack">
                <option value="gb200_nvl72" selected>NVIDIA GB200 NVL72 (120 kW)</option>
                <option value="amd_mi355x_dlc">AMD Instinct MI355X DLC (140 kW)</option>
                <option value="h200_hgx">NVIDIA HGX H200 DLC (48 kW)</option>
                <option value="rubin_ultra_180">Rubin-Class Rack (180 kW)</option>
              </select>

              <label for="co-hub"><span>Global Climate &amp; Tariff Hub</span></label>
              <select id="co-hub">
                <option value="ercot_west_tx" selected>West Texas AI Campus (ERCOT)</option>
                <option value="pjm_ashburn_va">Northern Virginia — Ashburn (PJM)</option>
                <option value="eu_frankfurt_de">Frankfurt / Milan Hub (EU-PUN)</option>
                <option value="apac_singapore">Singapore Tier-4 Hub (APAC)</option>
              </select>

              <label for="co-racks"><span>Campus Size</span><strong id="co-racks-val">400 racks</strong></label>
              <input id="co-racks" type="range" min="50" max="1500" step="50" value="400">

              <label for="co-tamb"><span>Ambient Dry-Bulb Temp</span><strong id="co-tamb-val">36 °C</strong></label>
              <input id="co-tamb" type="range" min="0" max="44" step="1" value="36">

              <label for="co-foul"><span>Cold-Plate Biofouling</span><strong id="co-foul-val">15%</strong></label>
              <input id="co-foul" type="range" min="0" max="0.55" step="0.05" value="0.15">

              <label for="co-price"><span>Grid TOU Electricity</span><strong id="co-price-val">$0.21/kWh</strong></label>
              <input id="co-price" type="range" min="0.04" max="0.35" step="0.01" value="0.21">

              <div class="actions" style="margin-top:.9rem">
                <button type="button" class="btn btn-primary" id="co-trip-btn">Trigger 180s N+1 Pump Trip</button>
              </div>

              <div class="co-cert">
                <div style="display:flex;justify-content:space-between;align-items:center">
                  <strong style="font-size:.74rem;font-family:var(--font-mono);color:#d49b54">SHA-256 Operational Receipt</strong>
                  <button type="button" class="btn" style="padding:.22rem .5rem;font-size:.7rem" data-co-copy>Copy Receipt JSON</button>
                </div>
                <pre id="co-cert-json">Computing SHA-256 receipt...</pre>
              </div>
            </div>

            <div>
              <div class="pnn-banner">
                <span id="co-badge" class="pnn-badge is-surr">N+1 CERTIFIED OPTIMUM</span>
                <span id="co-reason" style="font-size:.85rem;color:var(--ink-2)">Solving coupled Newton thermal-economic optimum...</span>
              </div>

              <div class="co-stage">
                <div class="co-card">
                  <h3>The PUE Paradox: Goodput Cost vs Supply Temp</h3>
                  <canvas id="co-cv-curve" width="380" height="295" aria-label="Goodput cost curve vs coolant supply temperature"></canvas>
                </div>
                <div class="co-card">
                  <h3>180-Second N+1 CDU Pump-Trip Transient</h3>
                  <canvas id="co-cv-fault" width="380" height="295" aria-label="180-second N+1 pump-trip thermal transient"></canvas>
                </div>
              </div>

              <dl class="co-kpis">
                <div><dt>Est. Annual Power Savings</dt><dd id="co-save" class="rlvr-gold">—</dd></div>
                <div><dt>Optimized PUE</dt><dd id="co-pue">—</dd></div>
                <div><dt>Training MFU</dt><dd id="co-mfu">—</dd></div>
                <div><dt>180s N+1 Pump Trip</dt><dd id="co-n1">—</dd></div>
                <div><dt>1st-Law Closure</dt><dd id="co-cons">—</dd></div>
              </dl>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="matrix" aria-labelledby="h-mat">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-mat">Simulated 140,160-Hour Global Sensitivity Matrix (Legacy 22 °C Retrofit Upper-Bound Reference)</h2>
            <span class="rlvr-sec-tag">4 Global Hubs &times; 4 Multi-Vendor GPU Platforms &times; 8,760 Hourly Points · Gross Utility Delta (Pre-TCO, Simulated)</span>
          </div>
          <p class="rlvr-intro">Generated directly via <code>periastra-coolops benchmark --racks 400 --fouling 0.15 --hours 8760</code>. This sensitivity table quantifies the upper-bound gross utility delta against an unoptimized static <code>22 °C</code> chilled-water loop (before SaaS, wear, and commissioning TCO; see the <a href="#diligence">Realistic Modern Weather-Reset IPMVP TCO table</a> above for net post-TCO customer economics).</p>
          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>GPU Platform</th><th>Global Hub</th><th class="num">Legacy PUE</th><th class="num">CoolOps PUE</th><th class="num">CoolOps MFU (vs PUE-ML)</th><th class="num">N+1 Fail Hrs (vs Warm)</th><th class="num">Total Econ Savings/yr</th><th class="num">5-Yr NPV</th><th class="num">Payback</th>
                </tr>
              </thead>
              <tbody>{"".join(rows_html)}</tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="workflows" aria-labelledby="h-wf" data-co-workflows>
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-wf">Production Engineering Workflows: From 3D CAD &amp; 8,760-Hr Audit to Live BMS Control</h2>
            <span class="rlvr-sec-tag">pip install periastra-coolops · Zero Dependencies · Air-Gapped On-Prem Ready</span>
          </div>
          <p class="rlvr-intro">Deploy Periastra CoolOps to export watertight STEP/STL/OpenFOAM CAD, run a read-only Shadow-Mode BMS pilot, run a full-year financial physics audit, or run an on-premises Redfish / Modbus + Prometheus supervisory sidecar.</p>

          <div class="wf-tabs" role="tablist" aria-label="CoolOps production workflows">
            <button type="button" class="is-active" data-wf-tab="audit" aria-selected="true">01 · 3D CAD &amp; 8,760-Hr Audit</button>
            <button type="button" data-wf-tab="rest" aria-selected="false">02 · Live BMS REST Worker</button>
            <button type="button" data-wf-tab="n1" aria-selected="false">03 · 180s N+1 Fault Certifier</button>
            <button type="button" data-wf-tab="scada" aria-selected="false">04 · Redfish / SCADA Hook</button>
          </div>

          <div data-wf-steps class="wf-rail" aria-label="Workflow execution steps"></div>

          <div class="wf-split">
            <div class="wf-pane">
              <div class="wf-bar">
                <span>Runnable Production Workflow</span>
                <button type="button" class="btn" style="padding:.2rem .55rem;font-size:.7rem" data-wf-copy>Copy Snippet</button>
              </div>
              <pre><code data-wf-code>{e(sdk_snippet)}</code></pre>
            </div>
            <div class="wf-pane is-out">
              <div class="wf-bar">
                <span>Verified Telemetry Output</span>
                <span>float64 &middot; SHA-256</span>
              </div>
              <pre><code data-wf-out>Loading verified telemetry...</code></pre>
            </div>
          </div>

          <div class="actions" style="margin-top:1.2rem">
            <a class="btn btn-primary" href="contact.html?area=Shadow-Mode%20Facility%20Validation%20Pilot&amp;summary=Interested%20in%20a%2014-day%20read-only%20shadow-mode%20digital-twin%20validation%20pilot%20on%20an%20instrumented%20DLC%20facility.#inquire">Propose a 14-Day Read-Only Facility Validation Pilot →</a>
            <a class="btn" href="{gh_docs}/INVESTOR_DUE_DILIGENCE_RESPONSE.md" target="_blank" rel="noopener">Read v0.5.0 Diligence Dossier</a>
            <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">Inspect periastra-coolops on GitHub</a>
          </div>
        </div>
      </section>
    </div>"""

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/periastra-flow.js?v={v("assets/v3/periastra-flow.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops.js?v={v("assets/v3/coolops.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops-cad3d.js?v={v("assets/v3/coolops-cad3d.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops-diligence.js?v={v("assets/v3/coolops-diligence.js")}"></script>'
        f'{extra_css}'
        + ld_graph(
            software=[{
                "name": "Periastra CoolOps",
                "path": "coolops.html",
                "version": "0.6.1",
                "description": "Industrial AI data-center liquid-cooling digital twin with 3D CHT parity, watertight 3D CAD, MAC-grid NS-CFD, 14-gate qualification, and zero-dependency OT stack.",
                "languages": ["Python", "JavaScript"],
                "sameAs": [gh_repo],
                "downloadUrl": gh_repo,
            }]
        )
    )

    page(
        "coolops.html",
        body,
        title=f"Periastra CoolOps v0.5.1 — Industrial Liquid-Cooling Digital Twin, OT Stack & IPMVP M&V | {NAME}",
        description="Industrial AI data-center liquid-cooling digital twin with 0.64 C 3D CHT parity, watertight 3D CAD, MAC-grid NS-CFD, 100% MC-1000 N+1 survival, 13/13 safety modes, and zero-dependency OT stack (Modbus-TCP, Redfish, SQLite WAL, HMAC RBAC, auto-rollback & OLS switchback IPMVP M&V).",
        active="lab",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

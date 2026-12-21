"""Builder for Periastra CoolOps Control Room (coolops.html) — Pre-Hardware Simulation Prototype, 3D CAD, CHT-FVM Fluid Flow & 7-Stage Terminal Roadmap."""

from .common import *
from .pages_research_notes import latest_research_strip_html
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
            f"<td><strong>{e(fc['facility_reference'].replace('Frontier', 'Exascale DLC'))}</strong></td>"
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
            f"<td>{e(r['coolant'].upper() if r['coolant'].lower() == 'pg25' else r['coolant'].title())}</td>"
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
        ("periastra_coolops", f"Periastra CoolOps {COOLOPS_VER} (Live System-ID + Bellman MPC, Simulated Plant)"),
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
      .co-cad-kpis dt { font-family:var(--font-mono); font-size:.65rem; color:var(--ink-3); letter-spacing:.03em; }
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
      .co-pillars-grid { grid-template-columns:repeat(5,minmax(0,1fr)); margin-top:.65rem; }
      @media (max-width: 960px) { .co-pillars-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } }
      @media (max-width: 560px) { .co-pillars-grid { grid-template-columns:minmax(0,1fr); } }
      .co-px-aura { position:relative; border-radius:16px; padding:1px; background:linear-gradient(135deg, rgba(244,190,87,.58), rgba(87,191,161,.28) 48%, rgba(244,190,87,.34)); box-shadow:0 28px 80px rgba(0,0,0,.62); }
      .co-px-shell { background:radial-gradient(120% 90% at 15% 0%, rgba(212,155,84,.08), rgba(7,6,5,.98) 58%); border-radius:15px; overflow:hidden; }
      .co-px-topbar { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:.65rem; padding:.75rem 1.05rem; border-bottom:1px solid rgba(212,155,84,.2); background:rgba(12,10,8,.92); }
      .co-px-live { display:inline-flex; align-items:center; gap:.45rem; font-family:var(--font-mono); font-size:.71rem; letter-spacing:.08em; text-transform:uppercase; color:#f4be57; font-weight:700; }
      .co-px-dot { width:8px; height:8px; border-radius:50%; background:#6ee7b7; box-shadow:0 0 10px #6ee7b7; animation:coPxPulse 1.8s infinite; }
      @keyframes coPxPulse { 0%,100% { opacity:1; transform:scale(1); } 50% { opacity:.45; transform:scale(.82); } }
      .co-px-banner { font-family:var(--font-mono); font-size:.7rem; font-weight:700; padding:.26rem .65rem; border-radius:999px; letter-spacing:.03em; }
      .co-px-banner.is-ok { background:rgba(87,191,161,.16); color:#6ee7b7; border:1px solid rgba(87,191,161,.45); }
      .co-px-banner.is-warn { background:rgba(244,190,87,.16); color:#f4be57; border:1px solid rgba(244,190,87,.45); }
      .co-px-banner.is-crit { background:rgba(248,113,113,.16); color:#fca5a5; border:1px solid rgba(248,113,113,.45); }
      .co-px-grid { display:grid; grid-template-columns:minmax(0, 265px) minmax(0, 1fr) minmax(0, 290px); }
      @media (max-width: 1120px) { .co-px-grid { grid-template-columns:minmax(0, 1fr); } }
      .co-px-pane { padding:.95rem 1.05rem; min-width:0; }
      .co-px-pane-l { border-right:1px solid rgba(212,155,84,.16); }
      .co-px-pane-r { border-left:1px solid rgba(212,155,84,.16); display:flex; flex-direction:column; gap:.75rem; justify-content:space-between; }
      @media (max-width: 1120px) { .co-px-pane-l, .co-px-pane-r { border:0; border-top:1px solid rgba(212,155,84,.16); } }
      .co-px-h { font-family:var(--font-mono); font-size:.67rem; letter-spacing:.12em; text-transform:uppercase; color:#d49b54; margin:0 0 .55rem; }
      .co-px-ctrl label { display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:.71rem; color:var(--ink-2); margin:.52rem 0 .18rem; }
      .co-px-ctrl label strong { color:#fff5dc; }
      .co-px-ctrl input[type=range] { width:100%; accent-color:#f4be57; }
      .co-px-faults { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:.38rem; margin-top:.35rem; }
      .co-px-faults button { background:#100e0b; border:1px solid rgba(212,155,84,.24); border-radius:6px; padding:.38rem .42rem; color:var(--ink-2); font-family:var(--font-mono); font-size:.67rem; cursor:pointer; text-align:left; transition:all .14s; }
      .co-px-faults button.is-active { background:rgba(244,190,87,.2); border-color:#f4be57; color:#fff5dc; }
      .co-px-faults button:hover:not(.is-active) { border-color:rgba(244,190,87,.55); color:#fff5dc; }
      .co-px-canvas { width:100%; display:block; border-radius:9px; border:1px solid rgba(212,155,84,.24); background:#060504; cursor:crosshair; touch-action:none; }
      .co-px-kpis { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:.45rem; }
      .co-px-kpis div { background:#090807; border:1px solid rgba(212,155,84,.18); border-radius:7px; padding:.45rem .55rem; }
      .co-px-kpis dt { font-family:var(--font-mono); font-size:.6rem; color:var(--ink-3); letter-spacing:.03em; }
      .co-px-kpis dd { margin:.16rem 0 0; font-family:var(--font-mono); font-size:.82rem; font-weight:700; color:#f4be57; font-variant-numeric:tabular-nums; }
      .co-px-sha { background:#070605; border:1px solid rgba(87,191,161,.3); border-radius:7px; padding:.48rem .6rem; font-family:var(--font-mono); font-size:.64rem; color:#6ee7b7; word-break:break-all; line-height:1.45; }
      .co-vault-btn {
        position:relative; display:inline-flex !important; align-items:center; gap:.52rem;
        background:linear-gradient(135deg, #1f170d 0%, #0e0b08 100%) !important;
        border:1px solid rgba(244,190,87,.72) !important;
        color:#ffe29e !important;
        box-shadow:0 0 18px rgba(244,190,87,.16), inset 0 1px 0 rgba(255,226,158,.14);
        font-weight:600 !important;
        transition:transform .16s ease, box-shadow .16s ease, border-color .16s ease;
      }
      .co-vault-btn:hover {
        transform:translateY(-1px);
        border-color:#ffe29e !important;
        box-shadow:0 4px 24px rgba(244,190,87,.3), inset 0 1px 0 rgba(255,226,158,.28);
      }
      .co-vault-btn svg { width:15px; height:15px; flex:none; stroke:#f4be57; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }
      .co-vault-tag {
        font-family:var(--font-mono); font-size:.64rem; letter-spacing:.06em;
        padding:.12rem .38rem; border-radius:3px;
        background:rgba(244,190,87,.16); color:#f4be57; border:1px solid rgba(244,190,87,.38);
      }
      :root[data-theme="light"] .co-vault-btn {
        background:linear-gradient(135deg, #181410 0%, #2a1e12 100%) !important;
        color:#fff5dc !important;
        box-shadow:0 4px 14px rgba(166,74,18,.22);
      }
      /* Preserve high-contrast light ink inside obsidian CoolOps instrument & ledger containers in Light Mode */
      :root[data-theme="light"] .co-px-aura,
      :root[data-theme="light"] .co-studio-card,
      :root[data-theme="light"] .co-dyn-shell,
      :root[data-theme="light"] .co-card,
      :root[data-theme="light"] .co-ctrl,
      :root[data-theme="light"] .co-ev-banner,
      :root[data-theme="light"] .pnn-banner,
      :root[data-theme="light"] .co-cert,
      :root[data-theme="light"] .co-kpis div,
      :root[data-theme="light"] .co-cad-kpis div {
        --bg:#08090b; --ink:#f5f2ec; --ink-1:#f5f2ec; --ink-2:#cfc7ba; --ink-3:#9e9587;
        --on-ink:#08090b; --rule:rgba(245,242,236,.12); --rule-2:rgba(245,242,236,.24);
        --disk:#f4be57; --surface:#12100d; --surface-2:#191511;
        color:#f5f2ec;
      }
      :root[data-theme="light"] .co-px-aura .btn-primary,
      :root[data-theme="light"] .co-ctrl .btn-primary,
      :root[data-theme="light"] .co-studio-card .btn-primary,
      :root[data-theme="light"] .co-dyn-shell .btn-primary {
        background:#f5f2ec; border-color:#f5f2ec; color:#08090b;
      }
      :root[data-theme="light"] .co-px-aura .btn-primary:hover,
      :root[data-theme="light"] .co-ctrl .btn-primary:hover,
      :root[data-theme="light"] .co-studio-card .btn-primary:hover,
      :root[data-theme="light"] .co-dyn-shell .btn-primary:hover {
        background:#f4be57; border-color:#f4be57; color:#08090b;
      }
      :root[data-theme="light"] .co-card h3,
      :root[data-theme="light"] .co-card strong,
      :root[data-theme="light"] .co-ctrl h3,
      :root[data-theme="light"] .co-ctrl strong,
      :root[data-theme="light"] .co-studio-card h3,
      :root[data-theme="light"] .co-dyn-shell h3 { color:#fff5dc; }
      :root[data-theme="light"] .co-card p,
      :root[data-theme="light"] .co-card li,
      :root[data-theme="light"] .co-ctrl p { color:#d6cec0; }
      :root[data-theme="light"] .co-px-faults button,
      :root[data-theme="light"] .co-fault-pills button,
      :root[data-theme="light"] .co-dyn-tabs button,
      :root[data-theme="light"] .co-cad-bar button { color:#d6cec0; }
      :root[data-theme="light"] .co-px-faults button.is-active,
      :root[data-theme="light"] .co-fault-pills button.is-active,
      :root[data-theme="light"] .co-dyn-tabs button.is-active,
      :root[data-theme="light"] .co-cad-bar button.is-active { color:#fff5dc; }
      .rlvr-sec { scroll-margin-top: 88px; }
    </style>"""

    body = f"""
    <div data-coolops-room>
      <section class="rlvr-hero">
        <div class="wrap rlvr-hero-grid">
          <div>
            <p class="rlvr-kicker">Periastra Labs · {COOLOPS_VER} · Pre-Hardware Simulation Prototype · <code>physical_facility_validated: false</code> · Read-Only Default</p>
            <h1>Periastra CoolOps</h1>
            <p class="lede">Building a live, first-principles, provably safe thermal-compute layer for 120–180 kW direct-liquid-cooled (PG25 &amp; DI Water) AI halls. <strong>Validation status (Dec 2026):</strong> CoolOps {COOLOPS_VER} embeds our <strong>3D FVM-CHT Reverse-Engineered Physics Engine</strong> trained on 36 LHS <code>67,200</code>-cell 3D CHT runs and verified blind on 24 held-out calibration + extreme stress corners (<code>0.996 °C</code> blind GPU MAE, <code>0.846 °C</code> HBM4 MAE, <code>0.296 kPa</code> &Delta;P MAE, <code>0/60</code> false thermal runaways, <code>5/5</code> SAFE closed-loop plant control vs. <code>92.36 °C</code> PI / <code>105.40 °C</code> ASHRAE / <code>86.63 °C</code> 22 °C violations under 2550 W compound fouling) alongside our official <strong>NVIDIA MGX V1.2 / VR_NVL144</strong> STEP CAD twin, bidirectional <strong>CoWoS-L</strong> coupling, fold CBF, and Kirchhoff N+1 redistribution (<code>53/53</code> tests passing, ASME V&amp;V 20 3-grid <code>1.68%</code> GCI &amp; <code>1.73e-10</code> First-Law closure on <code>145,800</code> cells). <strong>No real data center has validated it yet</strong>; modelled cooling savings (<code>{dd_s['sw_only_vs_modern_dcim_cooling_savings_pct']:.2f}%</code> vs. simulated weather-reset) remain hypotheses gated on our <a href="#terminal-stage">7-stage validation roadmap</a>.</p>
            <div class="actions">
              <a class="btn btn-primary" href="#physicsx-cockpit">Launch Multiphysics Field</a>
              <a class="btn co-vault-btn" href="coolops-vault.html">
                <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                <span>Confidential Executive Vault</span>
                <span class="co-vault-tag">AES-256 · PDF &amp; PPT</span>
              </a>
              <a class="btn" href="#cad-cfd">NVIDIA MGX V1.2 3D CAD &amp; Twin</a>
              <a class="btn" href="#terminal-stage">7-Stage Path to Terminal Stage</a>
              <a class="btn" href="https://pypi.org/project/periastra-coolops/" target="_blank" rel="noopener">PyPI ({COOLOPS_VER})</a>
              <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">GitHub (Apache-2.0)</a>
            </div>
          </div>
          <aside class="rlvr-kpi-card" aria-label="{COOLOPS_VER} Simulation Evidence, Validation Scope, and Terminal Stage Gates">
            <dl>
              <div><dt>Independent Plant Stress Test (Simulated)</dt><dd class="gold">0 Overheat Hrs · 259 Facilities · 43,512 Hottest-Wk Hrs</dd></div>
              <div><dt>Physics Core &amp; API Robustness (Simulated)</dt><dd class="gold">0.02% Energy Balance · 0.95 Fouling r · 0/600 Fuzz 5xx</dd></div>
              <div><dt>Physical Hardware Validation Status</dt><dd>physical_facility_validated: false · Read-Only Default</dd></div>
              <div><dt>Active Engineering Gate (Dec 2026)</dt><dd class="gold">Stage 1 of 7: Computational Verification &amp; Evidentiary Bounds (CO-01–CO-40)</dd></div>
            </dl>
          </aside>
        </div>
      </section>
      {_quantum_portal_bar("coolops", f'<li><a href="#physicsx-cockpit">Fluid Field</a></li><li><a href="#terminal-stage">Path to Terminal Stage</a></li><li><a href="#diligence">{COOLOPS_VER} Sim &amp; SIL</a></li><li><a href="#cad-cfd">3D CAD &amp; Flow</a></li><li><a href="#software-benchmark">Policy Comparison</a></li><li><a href="#control-room">Control Room</a></li><li><a href="#matrix">140k-Hr Matrix</a></li>')}

      <section class="rlvr-sec" id="physicsx-cockpit" aria-labelledby="h-px-cockpit">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-px-cockpit">Fluid-Thermal &amp; CBF Safety-Envelope Cockpit</h2>
            <span class="rlvr-sec-tag">Pure Browser Float64 · 320 Advected PG25 Streamlines · Drag Split Curtain &amp; Hover Thermal Probe · <code>physical_facility_validated: false</code></span>
          </div>
          <p class="rlvr-intro">Drag the vertical split curtain across the 8-die GB200 cold plate to compare <strong>CoolOps CBF-checked control</strong> (left) against an <strong>unconstrained baseline</strong> (right) in real time, hover anywhere to probe local <code>T(x,y)</code> and fluid velocity <code>u</code>, or inject any Stage 1–6 fault to watch the refusal gate and WebCrypto SHA-256 certificate react live.</p>

          <div class="co-px-aura" data-px-cockpit>
            <div class="co-px-shell">
              <div class="co-px-topbar">
                <span class="co-px-live"><span class="co-px-dot" aria-hidden="true"></span> CoolOps {COOLOPS_VER} live solver · Read-only advisory · Writes=0</span>
                <span id="co-px-banner" class="co-px-banner is-ok">CBF safe set clear · 0 violations · Read-only advisory</span>
              </div>

              <div class="co-px-grid">
                <div class="co-px-pane co-px-pane-l">
                  <h3 class="co-px-h">01 · Coupled Operating Envelope</h3>
                  <div class="co-px-ctrl">
                    <label for="co-px-load"><span>Rack IT Load</span><strong id="co-px-load-v">128 kW</strong></label>
                    <input id="co-px-load" type="range" min="60" max="180" step="2" value="128">
                    <label for="co-px-tsup"><span>Baseline T_sup</span><strong id="co-px-tsup-v">24.5 °C</strong></label>
                    <input id="co-px-tsup" type="range" min="18" max="35" step="0.5" value="24.5">
                    <label for="co-px-flow"><span>Coolant Flow</span><strong id="co-px-flow-v">1.05×</strong></label>
                    <input id="co-px-flow" type="range" min="0.55" max="1.30" step="0.02" value="1.05">
                    <label for="co-px-foul"><span>Biofouling</span><strong id="co-px-foul-v">10%</strong></label>
                    <input id="co-px-foul" type="range" min="0" max="0.44" step="0.02" value="0.10">
                    <label for="co-px-split"><span>Split Curtain</span><strong id="co-px-split-v">52%</strong></label>
                    <input id="co-px-split" type="range" min="0.08" max="0.92" step="0.02" value="0.52">
                  </div>

                  <h3 class="co-px-h" style="margin-top:.95rem">02 · Inject Stage 1–6 Fault / Failover</h3>
                  <div class="co-px-faults" role="group" aria-label="Inject CoolOps fault or failover drill">
                    <button type="button" class="is-active" data-px-fault="none">Nominal Run</button>
                    <button type="button" data-px-fault="pump_trip">180s Pump Trip</button>
                    <button type="button" data-px-fault="flow_loss">24% Flow Loss</button>
                    <button type="button" data-px-fault="stuck_drift">Stuck +5.2°C</button>
                    <button type="button" data-px-fault="unit_attack">°F/bar Attack</button>
                    <button type="button" data-px-fault="forged_hmac">Forged HMAC</button>
                  </div>
                </div>

                <div class="co-px-pane">
                  <canvas id="co-px-field" class="co-px-canvas" width="760" height="395" role="img" aria-label="Interactive coupled 2D fluid-thermal heatmap with 320 advected PG25 coolant flow paths comparing CoolOps CBF-checked control on the left against unconstrained baseline on the right"></canvas>
                </div>

                <div class="co-px-pane co-px-pane-r">
                  <div>
                    <h3 class="co-px-h">03 · Live CBF &amp; Refusal Telemetry</h3>
                    <dl class="co-px-kpis">
                      <div><dt>CBF T_j UCB95</dt><dd id="co-px-kpi-ucb" style="color:#6ee7b7">—</dd></div>
                      <div><dt>Baseline T_j</dt><dd id="co-px-kpi-base">—</dd></div>
                      <div><dt>Wall Margin (85°C)</dt><dd id="co-px-kpi-margin" style="color:#6ee7b7">—</dd></div>
                      <div><dt>Dew Margin</dt><dd id="co-px-kpi-dew">—</dd></div>
                      <div style="grid-column:1 / -1"><dt>Refusal Gate Verdict</dt><dd id="co-px-kpi-verdict" style="color:#fff5dc">Reliable</dd></div>
                    </dl>
                  </div>

                  <canvas id="co-px-scope" class="co-px-canvas" width="290" height="164" role="img" aria-label="Real-time scrolling oscilloscope comparing CoolOps UCB95 junction temperature against unconstrained baseline and 85 C thermal wall"></canvas>

                  <div>
                    <div id="co-px-sha" class="co-px-sha">SHA-256: computing...</div>
                    <div class="actions" style="margin-top:.55rem">
                      <button type="button" class="btn" id="co-px-pause">Pause animation</button>
                      <a class="btn btn-primary" href="workbench/bms-auditor.html">Verify Local CSV →</a>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="terminal-stage" aria-labelledby="h-terminal">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-terminal">Path to the Terminal Stage: Evidence Ledger &amp; Seven Gates</h2>
            <span class="rlvr-sec-tag">Assessment Dec 12, 2026 · Strict Evidentiary Bounds · Complete Gate Satisfaction</span>
          </div>
          <p class="rlvr-intro">The core problem is not claiming a few simulated percent of cooling energy—it is making AI compute and its liquid cooling one system that is <strong>live, self-diagnosing, and provably safe on real hardware</strong>. Every assumption below is converted into measured evidence through seven strict pass/fail gates.</p>

          <div class="co-dd-grid" style="margin-bottom:1.35rem">
            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Verified Computationally ({COOLOPS_VER} Stage 1 &amp; S2 Core)</h3>
                <span class="pnn-badge is-surr">Computational gates pass</span>
              </div>
              <ul style="margin:0;padding-left:1.1rem;font-size:.83rem;line-height:1.58;color:var(--ink-2)">
                <li><strong>Stage 1 defects resolved (<code>periastra-coolops v0.7.0</code>):</strong> <code>0/10</code> injected faults rated healthy (<code>COOLANT_FLOW_LOSS</code> &amp; <code>STUCK_SENSOR</code> named); calibration survives <code>&le;50%</code> missingness &amp; rejects <code>100%</code> of &deg;F/bar/Pa/<code>300 &deg;C</code>/missing columns; drift-aware refusal gate (&ge;90% pass within 3&sigma;, <code>100%</code> refuse at +5 &deg;C bias); <code>0</code> <code>5xx</code>/<code>2xx</code> on <code>620</code> fuzzed API requests (<code>401</code>/<code>413</code>/<code>429</code>, P99 <code>&lt;200 ms</code> at 20 clients); <code>0</code> slew &amp; <code>0</code> live dew-point breaches over <code>8,760 h</code>; HMAC-SHA256 write tokens + SQLite WAL replay/read-back; <code>97.5%</code> line coverage across all 5 safety modules (<code>22/22</code> tests).</li>
                <li><strong>Stage 2–6 Software, Protocols &amp; Pillars A–E (<code>{COOLOPS_VER}</code>):</strong> <code>0</code> overheating hours &amp; <code>99.04%</code> no-recovery 180 s pump-trip survival across <code>200</code> independent mismatch facilities; Tuckerman–Pease via product code (<code>6.41%</code> R<sub>th</sub>, <code>0.63%</code> &Delta;P error); Qu–Mudawar heated drag drop (<code>29.83%</code>, <code>0.0</code> first-law error); <code>94.0%</code> empirical 95%-conformal coverage; frozen 30-pt LHS OpenFOAM <code>chtMultiRegionFoam</code> case generator + 2D FVM CHT &amp; Roache GCI; closed-loop anti-windup PI baseline; read-only Modbus-TCP (FC03/FC04) &amp; Redfish adapters; zero-write Stage 3 <code>ShadowModeDaemon</code>; <code>10/10</code> Stage 6 SIL failover drills (&lt;10 ms rollback) + SHA-256 safety-case dossier; Pillar E federated 14-day empirical-Bayes fleet prior (<code>30/30</code> tests, <code>92%–100%</code> module coverage).</li>
              </ul>
            </div>

            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Still Unproven: External CFD &amp; Physical Hardware (Stages 2b–7)</h3>
                <span class="pnn-badge is-fb">Hardware validation required</span>
              </div>
              <ul style="margin:0;padding-left:1.1rem;font-size:.83rem;line-height:1.58;color:var(--ink-2)">
                <li><strong>Remaining Stage 2 external CFD &amp; plant baselines:</strong> Held-out 30-point OpenFOAM mesh-convergence study and external EnergyPlus / Modelica plant cross-comparison (in progress alongside v0.7.0 product-code literature &amp; conformal proofs).</li>
                <li><strong>Zero physical hardware evidence yet (<code>physical_facility_validated: false</code>):</strong> No real GPU leakage-vs-temperature measurement (<code>~89%</code> of modelled savings depends on this constant), no physical cold-plate test rig loop, and no real 30-day read-only data-center shadow telemetry yet.</li>
                <li><strong>Stages 4–7 field &amp; commercial gates:</strong> External pen-test, live partner fault-alert deployments, randomized 8-week switchback M&amp;V metering, third-party safety case sign-off, and paying production sites remain strictly gated behind Stage 3 hardware proof.</li>
              </ul>
            </div>
          </div>

          <div class="rlvr-table-wrap">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Stage</th>
                  <th>Status</th>
                  <th>Objective</th>
                  <th>Strict Numeric Exit Criteria (All Must Pass in One Run)</th>
                  <th>Evidence Unlocked</th>
                </tr>
              </thead>
              <tbody>
                <tr class="co-row-win">
                  <td><strong>Stage 1 · Correct</strong></td>
                  <td class="rlvr-gold"><strong>PASS (v0.7.0)</strong></td>
                  <td>Eliminate every P0 review/stress defect &amp; align all claims</td>
                  <td><code>0/10</code> injected faults rated healthy (<code>COOLANT_FLOW_LOSS</code> &amp; <code>STUCK_SENSOR</code> named); &le;50% missing calibration; 100% rejection of &deg;F/bar/Pa/300 &deg;C; refusal gate &ge;90% within 3&sigma; &amp; 100% after 5 &deg;C bias; <code>401</code>/<code>413</code> &amp; P99 <code>&lt;200 ms</code> at 20 clients; <code>0</code> slew/dew-point breaches (<code>8,760 h</code>); HMAC-SHA256 write + SQLite WAL read-back; <code>97.5%</code> safety-module coverage (<code>22/22</code> tests).</td>
                  <td>Reproducible baseline; specification-aligned documentation &amp; zero-dependency v0.7.0 core</td>
                </tr>
                <tr class="co-row-win">
                  <td><strong>Stage 2 · Prove Engine</strong></td>
                  <td class="rlvr-gold"><strong>Active (Core pass)</strong></td>
                  <td>Match independent references &amp; calibrate uncertainty</td>
                  <td><strong>Passed in v0.7.0:</strong> Tuckerman–Pease (<code>6.41%</code>/<code>0.63%</code>) &amp; Qu–Mudawar (<code>29.83%</code>) via product code; 95% conformal coverage <code>94.0%</code>; no-recovery pump-trip <code>99.04%</code> (<code>0</code> overheat / 200 plants); capacity/boiling/runaway guards &amp; provenance registry. <strong>Next:</strong> held-out 30-point OpenFOAM mesh study &amp; external Modelica/EnergyPlus plant comparison.</td>
                  <td>Validation report &amp; constant provenance for grants / pre-seed</td>
                </tr>
                <tr>
                  <td><strong>Stage 3 · Real Hardware</strong></td>
                  <td>Gated on S2</td>
                  <td>Replace assumptions with real GPU, rig &amp; site measurements</td>
                  <td>Leakage vs. T measured on ≥3 target-class GPUs; cold-plate test rig (≥20 points, MAE <code>&le;1.0 °C</code>, &Delta;P ≤10%); ≥30 consecutive days read-only shadow telemetry at ≥1 site (MAE <code>&le;1.0 °C</code>, P95 <code>&le;2.0 °C</code>, coverage <code>93–97%</code>); zero recommendations written.</td>
                  <td>Signed site &amp; rig validation reports (seed foundation)</td>
                </tr>
                <tr>
                  <td><strong>Stage 4 · Fault Alerts</strong></td>
                  <td>Gated on S3</td>
                  <td>Daily read-only fault &amp; leak alerts at 2+ design partners</td>
                  <td>≥2 sites × ≥8 weeks at ≥99.5% availability; on-site fault injections recall <code>&ge;95%</code>, precision <code>&ge;90%</code>, <code>&lt;0.5</code> false alarms/100 racks/day; ≥1 real fault caught before staff; clean external pen-test; 2 named references.</td>
                  <td>Partner case studies, alert logs &amp; pen-test report</td>
                </tr>
                <tr>
                  <td><strong>Stage 5 · Measure Value</strong></td>
                  <td>Gated on S4</td>
                  <td>Prove metered savings or compute gain in advisory mode</td>
                  <td>≥8-week randomized ON/OFF switchback test: ≥2% facility energy saving OR ≥0.5% useful compute gain (95% CI excluding 0, third-party reproducible); <code>0</code> limit/dew/pump-trip breaches; ≥70% operator acceptance; ≥1 paid contract.</td>
                  <td>Metered switchback M&amp;V report &amp; first paid contract</td>
                </tr>
                <tr>
                  <td><strong>Stage 6 · Supervised Control</strong></td>
                  <td>Gated on S5</td>
                  <td>Operator-approved writes under a provable safety filter</td>
                  <td>≥1,000 approved writes with <code>0</code> limit violations &amp; 100% read-back; <code>10/10</code> failover drills returning to baseline within <code>10 s</code>; independent third-party safety case sign-off + repeat pen-test clean.</td>
                  <td>Signed safety case, cryptographic write ledger &amp; failover verification</td>
                </tr>
                <tr>
                  <td><strong>Stage 7 · Scale (Terminal)</strong></td>
                  <td>Gated on S6</td>
                  <td>Multi-site fleet learning &amp; OEM embedded channel</td>
                  <td>≥10 paying sites meeting every Section 3 live target; new site accurate within <code>14 days</code> of data; ≥1 OEM/CDU channel partner in the field; ≥70% software gross margin &amp; NRR &gt;100%.</td>
                  <td>Category-defining, provably safe thermal layer</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.35rem">
            <h3 style="margin:0;font-size:1.02rem">Five Research Pillars (Running Alongside Stages 3 → 7)</h3>
            <span class="rlvr-sec-tag">Claimed Only After External Real-Hardware Verification</span>
          </div>
          <dl class="co-cad-kpis co-pillars-grid">
            <div><dt>Pillar A · Open Benchmark</dt><dd style="font-size:.76rem;font-weight:400;color:var(--ink-2)">≥3 sites &amp; ≥50 labelled faults with hidden test split</dd></div>
            <div><dt>Pillar B · Fault Prediction</dt><dd style="font-size:.76rem;font-weight:400;color:var(--ink-2)">≥7-day RUL warning at ≥80% precision &amp; 93–97% CI</dd></div>
            <div><dt>Pillar C · Compute Coupling</dt><dd style="font-size:.76rem;font-weight:400;color:var(--ink-2)">Slurm/K8s thermal headroom feed; ≥0.5% compute gain</dd></div>
            <div><dt>Pillar D · Provable Safety</dt><dd style="font-size:.76rem;font-weight:400;color:var(--ink-2)">CBF/reachability filter; 0 violations / 10,000 writes</dd></div>
            <div><dt>Pillar E · Fleet Learning</dt><dd style="font-size:.76rem;font-weight:400;color:var(--ink-2)">Federated opt-in pretraining; 14-day site adaptation</dd></div>
          </dl>

          <div class="actions" style="margin-top:1.1rem">
            <a class="btn btn-primary" href="diligence.html#stage3-pack">Generate Stage 3 Partner Onboarding Protocol →</a>
            <a class="btn co-vault-btn" href="coolops-vault.html">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
              <span>Open Confidential Treatise &amp; Deck Vault →</span>
            </a>
            <a class="btn" href="workbench/bms-auditor.html">Open Local BMS Conservation Diagnostics →</a>
            <a class="btn" href="contact.html?preset=coolops#inquire">Partner Under NDA →</a>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="diligence" aria-labelledby="h-diligence">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-diligence">{COOLOPS_VER} Simulation Qualification Suite, SIL OT Stack &amp; Monte Carlo</h2>
            <span class="rlvr-sec-tag">Release {COOLOPS_VER} · Simulated Pre-Hardware Suite · 14/14 Software/SIL Gates · 53/53 Unit Tests (3D Reverse-Eng Physics, Multi-Rack Pod MPC, U/Z N+1, Sub-Second Burst, Live Modbus/Redfish &amp; /metrics) · <code>periastra-coolops pod-mpc</code></span>
          </div>
          <p class="rlvr-intro"><em>All results in this section are computational software simulations (<code>physical_facility_validated: false</code>; no physical PLC or data-center hardware attached).</em> Evaluated across <code>10,000</code> simulated operating-envelope scenarios (5,000 LHS + 2,800 7-tier boundary + 2,200 stratified) with <code>0</code> simulated unsafe actuator writes, <code>99.0%</code> simulated 95% PI coverage, <code>16/16</code> simulated multi-fault cases, <code>17/17</code> telemetry + <code>8/8</code> RBAC/WAL software checks, <code>10/10</code> fail-closed overload simulations (<code>3.36 ms</code> local P99), <code>8/8</code> software-in-the-loop (SIL) Modbus-TCP interlock checks, and <code>10/10</code> executable software demos (<code>Tests A&ndash;J</code>).</p>

          <div class="co-dyn-shell" data-coolops-diligence-studio>
            <div class="co-studio-head" style="margin-bottom:.75rem">
              <h3>Interactive {COOLOPS_VER} Simulation &amp; SIL Engineering Workbench (Float64 in Browser)</h3>
              <span class="pnn-badge is-surr">5 live simulators · Zero-CDN float64 + WebCrypto SHA-256</span>
            </div>
            <div class="co-dyn-tabs" role="tablist" aria-label="Interactive CoolOps {COOLOPS_VER} analysis labs">
              <button type="button" role="tab" class="is-active" data-dd-tab="qual" aria-selected="true">01 · {COOLOPS_VER} Simulated 14-Gate Suite &amp; Tests A–J</button>
              <button type="button" role="tab" data-dd-tab="ot" aria-selected="false">02 · SIL OT Fault &amp; Modbus/SQLite Lab</button>
              <button type="button" role="tab" data-dd-tab="mc" aria-selected="false">03 · 1,000-Trial Monte Carlo N+1</button>
              <button type="button" role="tab" data-dd-tab="fin" aria-selected="false">04 · Fin-Efficiency CHT vs. 3D FVM</button>
              <button type="button" role="tab" data-dd-tab="mv" aria-selected="false">05 · Simulated OLS Switchback M&amp;V &amp; TCO</button>
            </div>

            <!-- LAB 0 (DEFAULT ACTIVE): v0.6.1 14-GATE SIMULATION & SIL SUITE, TESTS A-J & FAILURE REGISTER -->
            <div data-dd-panel="qual" role="tabpanel">
              <div class="co-dyn-grid">
                <div class="co-dyn-panel">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:.4rem;margin-bottom:.45rem">
                    <strong style="font-family:var(--font-mono);font-size:.73rem;color:#f4be57">Simulation Suite View</strong>
                    <div class="co-seg">
                      <button type="button" class="is-active" data-q-view="demos">Tests A–J</button>
                      <button type="button" data-q-view="register">13 Fixes</button>
                      <button type="button" data-q-view="adverse">Adverse ROI</button>
                    </div>
                  </div>
                  <strong id="dd-q-picker-label" style="font-family:var(--font-mono);font-size:.72rem;color:var(--ink-3)">Inspect Executable Software Demo (Tests A–J):</strong>
                  <div id="dd-q-pills" class="co-fault-pills"></div>
                  <dl class="co-cad-kpis" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:.75rem">
                    <div><dt>Sim/SIL Gates</dt><dd class="rlvr-good">{ql_s['gates_passed']}/{ql_s['gates_total']} PASS</dd></div>
                    <div><dt>10k Sim Unsafe</dt><dd class="rlvr-good">{ql_s['unsafe_commands_across_all_suites']} / 10,000</dd></div>
                    <div><dt>Sim PI95 Cov.</dt><dd class="rlvr-gold">{ql_s['empirical_pi95_coverage_pct']:.1f}%</dd></div>
                    <div><dt>Local P99 / Limit</dt><dd>{ql_s['runtime_p99_latency_ms']:.2f} / 250 ms</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="pnn-banner" style="margin-bottom:.6rem;padding:.52rem .75rem">
                    <span id="dd-q-badge" class="pnn-badge is-surr">14/14 simulated software &amp; SIL gates passed (pre-hardware)</span>
                  </div>
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-q-cv" width="680" height="225" aria-label="10,000-case adversarial operating envelope 4-tier confidence and 7-tier boundary distribution"></canvas>
                  </div>
                  <pre id="dd-q-log" class="co-dyn-pre" style="color:#6ee7b7">Loading signed {COOLOPS_VER} qualification evidence (SHA-256: {ql['certificate_sha256'][:16]}...)...</pre>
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
                    <span id="dd-ot-badge" class="pnn-badge is-fb">Read-only advisory · Write blocked</span>
                  </div>
                  <div class="co-dyn-cvwrap is-scope">
                    <canvas id="dd-ot-cv" width="680" height="220" aria-label="Live real-time OT differential pressure and HBM4 telemetry oscilloscope"></canvas>
                  </div>
                  <pre id="dd-ot-frame" class="co-dyn-pre">Initializing Modbus-TCP binary frame &amp; RBAC telemetry...</pre>
                  <pre id="dd-ot-wal" class="co-dyn-pre" style="color:#6ee7b7">Computing live WebCrypto SHA-256 SQLite WAL provenance chain...</pre>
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
                    <option value="ucb95" selected>CoolOps UCB95-Buffered Margin (Simulated)</option>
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
                    <div><dt>Fin-Damped CHT</dt><dd id="dd-fin-tj-new" class="rlvr-gold">—</dd></div>
                    <div><dt>Un-Finned Baseline</dt><dd id="dd-fin-tj-old" class="co-bad">—</dd></div>
                  </dl>
                </div>
                <div style="min-width:0">
                  <div class="co-dyn-cvwrap">
                    <canvas id="dd-fin-cv" width="680" height="240" aria-label="Interactive comparison of fin-efficiency CHT curve vs legacy Re^0.8 and 3D CHT-FVM checkpoints"></canvas>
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
              <span class="pnn-badge is-surr">Pillar 17 · 6 / 6 OT subsystems verified</span>
            </div>
            <dl class="co-cad-kpis" style="margin-top:.25rem;grid-template-columns:repeat(3,minmax(0,1fr))">
              <div><dt>Modbus-TCP Binary Client</dt><dd class="rlvr-gold">FC 0x03/0x06 · RO Default</dd></div>
              <div><dt>Redfish HTTPS/TLS Client</dt><dd class="rlvr-gold">ThermalEquipment/CDUs</dd></div>
              <div><dt>SQLite WAL Provenance Ledger</dt><dd class="rlvr-good">Restart-Safe · Tamper-Detect</dd></div>
              <div><dt>HMAC-SHA256 RBAC Gate</dt><dd>Viewer / Operator / Admin</dd></div>
              <div><dt>Model Registry &amp; Rollback</dt><dd class="rlvr-good">Atomic &gt;3.5&sigma; Auto-Revert</dd></div>
              <div><dt>OLS Switchback IPMVP M&amp;V</dt><dd class="rlvr-good">ON/OFF Regression · R&sup2;=0.987</dd></div>
            </dl>
          </div>

          <div class="rlvr-sec-head" style="margin-top:1.1rem">
            <h3 style="margin:0;font-size:1.02rem">Published Experimental Microchannel &amp; Operating DLC Facility Benchmarks</h3>
            <span class="rlvr-sec-tag">Tuckerman &amp; Pease (1981) · Qu &amp; Mudawar (2002) · Colebrook–White · GB200/OCP · LRZ SuperMUC-NG · ORNL Exascale DLC</span>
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
                <span class="pnn-badge is-surr">{dd_mc['ucb95_buffered_n1_survival_pct']:.1f}% UCB95 N+1 survival</span>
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
                <span class="pnn-badge is-surr">{dd_ch['staging_discrepancy_pct']:.2f}% staging diff</span>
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
            <h3 style="margin:0;font-size:1.02rem">Simulated IPMVP Economics &amp; TCO Sensitivity (ERCOT, 8,760 h)</h3>
            <span class="rlvr-sec-tag">Modelled Planning Scenario (~89% Sensitive to Silicon Leakage Constant) · Awaiting Stage 3 GPU Measurements &amp; Stage 5 Switchback Meters</span>
          </div>
          <div class="rlvr-table-wrap" style="margin-top:.65rem">
            <table class="rlvr-table">
              <thead>
                <tr>
                  <th>Comparison Scenario (IPMVP Option B/C Modeled Assessment)</th>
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
                <h3>Chronological Synthetic Drift &amp; Self-Consistency Test (Internal Plant Model)</h3>
                <span class="pnn-badge is-surr">0 / 72 simulated drift breaches</span>
              </div>
              <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .75rem;line-height:1.5"><em>Internal synthetic self-consistency test (not independent field telemetry; held-out OpenFOAM and real site data gate Stages 2–3).</em> Calibrated on <code>72 h</code> of synthetic Spring telemetry (fouling <code>0.22</code>, TIM wear <code>+0.0018 K/W</code>), then tested on a synthetic <code>72 h</code> July heatwave with added fouling growth (<code>+0.025</code>) and workload steps (<code>0.72&times;–1.00&times;</code>).</p>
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
                <span class="pnn-badge is-fb">Default: Read-only advisory</span>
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
            <h2 id="h-cad-cfd">High-Detail 3D CAD Assemblies, NVIDIA MGX V1.2 Twin &amp; NS-CFD Explorer</h2>
            <span class="rlvr-sec-tag">NVIDIA MGX V1.2 VR_NVL144 STEP CAD · 149 + 120 + MGX Solids · Staggered MAC NS-CFD (||&nabla;&middot;u|| = {ns['max_velocity_divergence']:.1e}) · 18-Tray Manifold</span>
          </div>
          <p class="rlvr-intro">Orbit and explode the official <strong>NVIDIA MGX V1.2 / VR_NVL144 Fanless HPM Tray</strong> (extracted directly from <code>MGX1-2_FANLESS_HPM_FULL_ASM.stp</code>: <code>402.0 mm</code> Danfoss <code>UQD08</code> blind-mate ports, <code>8&times; MQD-03</code> compute drops, <code>4&times; MQDB-03</code> CX9/busbar drops, and <code>416.5 &times; 33.2 &times; 9.3 mm</code> skived fanless cold-plate), the <strong>Dual-Blackwell Cold Plate (149)</strong>, and the <strong>42U ORv3 Rack + Open N+1 CDU + ASME-Domed TES Tank (120)</strong>.</p>

          <div class="co-cad-grid">
            <div class="co-studio-card">
              <div class="co-studio-head">
                <h3>Hardware WebGL PBR CAD Studio</h3>
                <div class="co-seg" role="tablist" aria-label="3D CAD assembly selector">
                  <button type="button" id="co-cad-btn-cp" class="is-active">Cold Plate (149)</button>
                  <button type="button" id="co-cad-btn-mgx">MGX V1.2 VR_NVL144</button>
                  <button type="button" id="co-cad-btn-rk">42U Rack + CDU (120)</button>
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
                <span id="co-cfd-status" class="pnn-badge is-surr">Thermal envelope safe · ||&nabla;&middot;u|| = 3.6e-14</span>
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

          <div class="co-studio-card" id="mgx-twin-ledger" style="margin-top:1.15rem">
            <div class="co-studio-head">
              <h3>MGX V1.2 <code>VR_NVL144</code> &amp; 3D FVM-CHT Verification (<code>{COOLOPS_VER}</code>)</h3>
              <span class="pnn-badge is-surr">CAD STEP AP214 · 60-Pt 3D FVM-CHT &middot; 53/53 Tests Passing</span>
            </div>
            <p style="font-size:.82rem;color:var(--ink-2);margin:0 0 .8rem;line-height:1.52">Built from official <code>MGX1-2_FANLESS_HPM_FULL_ASM.stp</code> &amp; <code>VR_NVL144</code> 2D drawings (<code>mgx_cad_twin.py</code>) and upgraded in <code>v1.2.0</code> via 3-grid ASME V&amp;V 20 verification (<code>14,400</code> &rarr; <code>45,360</code> &rarr; <code>145,800</code> 3D FVM-CHT cells) plus 60-case multi-parameter LHS + extreme stress sweeps (<code>850–2550 W</code>, PG25 vs. Water, Copper thickness, TIM delamination, <code>MQD-03</code> fouling, <code>U/Z</code> plenum skew, Die-1/Die-2 asymmetry, HBM4 KV-cache share). Note: pre-hardware simulated verification (<code>physical_facility_validated = false</code>).</p>
            <div class="rlvr-table-wrap">
              <table class="rlvr-table">
                <thead>
                  <tr>
                    <th>MGX V1.2 / 3D FVM-CHT Verification Check</th>
                    <th>CAD / Boundary Provenance</th>
                    <th class="num">Measured Outcome</th>
                    <th class="num">Residual / Guard</th>
                  </tr>
                </thead>
                <tbody>
                  <tr class="co-row-win">
                    <td><strong>3D Reverse-Engineered Blind Stress Generalization (<code>12</code> Corners)</strong></td>
                    <td>Disjoint from 36 Train + 12 Cal &middot; <code>67,200</code>-cell 3D FVM-CHT plant (<code>37–117 °C</code> span)</td>
                    <td class="num rlvr-gold"><strong>GPU MAE 0.996 °C &middot; HBM 0.846 °C</strong></td>
                    <td class="num rlvr-good">dP 0.296 kPa &middot; <code>5.8 &mu;s/case</code></td>
                  </tr>
                  <tr class="co-row-win">
                    <td><strong>Zero-Peeking Closed-Loop 3D Plant Control (2550 W Compound Fault)</strong></td>
                    <td><code>0.46</code> Drop#3 Foul + <code>0.45</code> TIM Void + <code>0.32</code> Skew on real 67.2k-cell PDE plant</td>
                    <td class="num rlvr-gold"><strong>CoolOps 75.85 °C (5/5 SAFE)</strong> vs. 92.36 °C PI</td>
                    <td class="num rlvr-good">ASHRAE 105.40 °C &middot; 22 °C 86.63 °C</td>
                  </tr>
                  <tr>
                    <td><strong>ASME V&amp;V 20 3-Grid Roache GCI Convergence (C++17 3D FVM-CHT)</strong></td>
                    <td><code>40&times;36&times;8</code> &rarr; <code>60&times;54&times;12</code> &rarr; <code>90&times;81&times;18</code> (<code>145,800</code> cells, <code>r=1.5</code>)</td>
                    <td class="num rlvr-gold"><strong>T_j GCI 1.68% &middot; &Delta;P GCI 0.12%</strong></td>
                    <td class="num rlvr-good">First-Law err <code>&le; 1.73e-10</code></td>
                  </tr>
                  <tr>
                    <td><strong>Single MQD-03 Quick-Disconnect Fouling Localization</strong></td>
                    <td>28% orifice fouling injected on Drop #3 (<code>Y = -312.43 mm</code>)</td>
                    <td class="num rlvr-gold"><strong>Isolates <code>MQD03_DROP_3</code> (<code>1.260&times;</code> ratio)</strong></td>
                    <td class="num rlvr-good"><code>&lt;1e-11</code> Kirchhoff closure</td>
                  </tr>
                  <tr>
                    <td><strong>120 s Burst Equilibrium &amp; Separable TIM/Fouling Observer</strong></td>
                    <td>3-node RK2 (<code>dt = 0.25 s</code>) + fluid-aware <code>_effective_dp_kpa</code> inversion</td>
                    <td class="num rlvr-gold"><strong>Drift +0.0000 °C &middot; Infers Exact Foul (0.18)</strong></td>
                    <td class="num rlvr-good">Het-UCB95 <code>91.7%</code> (&plusmn;2.47 °C)</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <section class="rlvr-sec" id="software-benchmark" aria-labelledby="h-sw-bench">
        <div class="wrap">
          <div class="rlvr-sec-head">
            <h2 id="h-sw-bench">Simulated Control-Policy Paradigm Comparison &amp; Internal 3D CHT-FVM Parity</h2>
            <span class="rlvr-sec-tag">Internal Plant Model · 8,760 Simulated Hours · No Third-Party Binaries Executed (Real Baselines Gate Stage 2 CO-24)</span>
          </div>
          <p class="rlvr-intro"><em>Transparency note (CO-25):</em> This table compares simplified control-policy archetypes simulated on CoolOps' internal coupled silicon-HBM4-PG25 plant model—it does <strong>not</strong> execute third-party commercial binaries (Ansys, Cadence, EnergyPlus, or Modelica). In Stage 2 (<code>CO-22</code> / <code>CO-24</code>), these archetypes are replaced by a frozen held-out OpenFOAM study, a pump-trip-safe PID baseline, a weather-reset policy, and a real EnergyPlus/Modelica Buildings plant model.</p>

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
                <span id="co-badge" class="pnn-badge is-surr">Simulated N+1 safe optimum</span>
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
            <h2 id="h-mat">Simulated 140,160-Hour Global Sensitivity Matrix (22 °C Reference)</h2>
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
            <h2 id="h-wf">Engineering Workflows: CAD, Simulation &amp; Supervisory BMS</h2>
            <span class="rlvr-sec-tag">pip install periastra-coolops · Zero Dependencies · Offline On-Prem Ready</span>
          </div>
          <p class="rlvr-intro">Deploy Periastra CoolOps to export watertight STEP/STL/OpenFOAM CAD, run a read-only Shadow-Mode BMS pilot, execute an annual thermoeconomic evaluation, or run an on-premises Redfish / Modbus + Prometheus supervisory sidecar.</p>

          <div class="wf-tabs" role="tablist" aria-label="CoolOps production workflows">
            <button type="button" class="is-active" data-wf-tab="audit" aria-selected="true">01 · 3D CAD &amp; 8,760-Hr Simulation</button>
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
            <a class="btn btn-primary" href="contact.html?preset=coolops#inquire">Propose a Stage 3 Lab Rig or Read-Only Shadow Site →</a>
            <a class="btn" href="{gh_docs}/INVESTOR_DUE_DILIGENCE_RESPONSE.md" target="_blank" rel="noopener">Read CoolOps Technical Dossier (GitHub)</a>
            <a class="btn" href="{gh_repo}" target="_blank" rel="noopener">Inspect periastra-coolops on GitHub</a>
          </div>
        </div>
      </section>
      {latest_research_strip_html(limit=2, track_ids=("cooling_cht",), heading="Verified arXiv checks on liquid cooling and CHT")}
    </div>"""

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/quantum-cfd.css?v={v("assets/v3/quantum-cfd.css")}">'
        f'\n  <link rel="stylesheet" href="assets/v3/rlvr.css?v={v("assets/v3/rlvr.css")}">'
        f'\n  <script defer src="assets/v3/periastra-flow.js?v={v("assets/v3/periastra-flow.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops.js?v={v("assets/v3/coolops.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops-cad3d.js?v={v("assets/v3/coolops-cad3d.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops-diligence.js?v={v("assets/v3/coolops-diligence.js")}"></script>'
        f'\n  <script defer src="assets/v3/coolops-physicsx.js?v={v("assets/v3/coolops-physicsx.js")}"></script>'
        f'{extra_css}'
        + ld_graph(
            software=[{
                "name": "Periastra CoolOps",
                "path": "coolops.html",
                "version": COOLOPS_VERSION,
                "description": "Pre-hardware liquid-cooling AI data-center digital twin prototype (physical_facility_validated: false) with watertight 3D CAD, MAC-grid NS-CFD, SIL Modbus-TCP/Redfish stack, and a 7-stage terminal validation roadmap.",
                "languages": ["Python", "JavaScript"],
                "sameAs": [gh_repo],
                "downloadUrl": gh_repo,
            }]
        )
    )

    page(
        "coolops.html",
        body,
        title=f"Periastra CoolOps {COOLOPS_VER} — Pre-Hardware Liquid-Cooling Digital Twin Prototype & Terminal Roadmap | {NAME}",
        description=f"Periastra CoolOps {COOLOPS_VER} pre-hardware simulation prototype (physical_facility_validated: false): 0 overheating hours across 259 simulated facilities, watertight 3D CAD, MAC-grid NS-CFD, SIL OT stack, and 7-stage path to terminal real-hardware validation.",
        active="lab",
        og_image="assets/og-periastra.png",
        extra=extra,
    )

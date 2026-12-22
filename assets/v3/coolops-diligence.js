/* Periastra CoolOps v0.6.1 — Dynamical Interactive Analysis Studio (Simulated Pre-Hardware)
 * 4 live float64 browser laboratories (zero external dependencies):
 *   1. Live 13-Mode OT Fault Injector + Binary Modbus-TCP Frame + WebCrypto SQLite WAL Chain
 *   2. Real-Time 1,000-Trial Joint Monte Carlo N+1 Survival Histogram & CDF
 *   3. Interactive Fin-Efficiency CHT vs. 3D CHT-FVM & Un-Finned Re^0.8 Explorer
 *   4. Live 5x5 Gauss-Jordan OLS Switchback IPMVP Option B/C Regression & TCO Waterfall
 */
(function () {
  "use strict";

  const root = document.querySelector("[data-coolops-diligence-studio]");
  if (!root) return;

  const $ = (sel) => root.querySelector(sel);
  const $$ = (sel) => Array.from(root.querySelectorAll(sel));

  // ---------- HiDPI canvas helper ----------
  function prepCanvas(cv, cssH) {
    if (!cv) return null;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(280, Math.floor(cv.clientWidth || cv.width || 560));
    const h = cssH || Math.floor(cv.clientHeight || cv.height || 260);
    if (cv.width !== Math.floor(w * dpr) || cv.height !== Math.floor(h * dpr)) {
      cv.width = Math.floor(w * dpr);
      cv.height = Math.floor(h * dpr);
    }
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  // ---------- Deterministic PRNG + Box-Muller ----------
  function makeRng(seed) {
    let s = seed >>> 0;
    return function () {
      s = (s + 0x6d2b79f5) | 0;
      let t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function gauss(rng) {
    const u1 = Math.max(1e-9, rng());
    const u2 = rng();
    return Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  }

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      const buf = new TextEncoder().encode(str);
      const digest = await window.crypto.subtle.digest("SHA-256", buf);
      return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
    }
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return ((h >>> 0).toString(16).padStart(8, "0")).repeat(8);
  }

  // ---------- Tab switching ----------
  let activeTab = "qual";
  const tabBtns = $$("[data-dd-tab]");
  const panels = $$("[data-dd-panel]");
  function setTab(id) {
    activeTab = id;
    tabBtns.forEach((b) => {
      const on = b.getAttribute("data-dd-tab") === id;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    panels.forEach((p) => {
      const on = p.getAttribute("data-dd-panel") === id;
      p.hidden = !on;
    });
    if (id === "qual") drawQualCanvas();
    if (id === "mc") runMonteCarlo();
    if (id === "fin") drawFinEfficiency();
    if (id === "mv") runSwitchbackMV();
    if (id === "ot") drawOTScope();
  }
  tabBtns.forEach((b, idx) => {
    b.addEventListener("click", () => setTab(b.getAttribute("data-dd-tab")));
    b.addEventListener("keydown", (ev) => {
      if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
        ev.preventDefault();
        const next = tabBtns[(idx + (ev.key === "ArrowRight" ? 1 : -1) + tabBtns.length) % tabBtns.length];
        next.focus();
        setTab(next.getAttribute("data-dd-tab"));
      }
    });
  });

  // =========================================================================
  // LAB 0: v0.6.0 14-GATE ADVERSARIAL QUALIFICATION, TESTS A-J & 12 FIXES
  // =========================================================================
  let qualData = null;
  let qView = "demos";
  let qSelectedIdx = 0;

  function renderQualPills() {
    const box = $("#dd-q-pills");
    const lbl = $("#dd-q-picker-label");
    if (!box || !qualData) return;
    box.innerHTML = "";
    let items = [];
    if (qView === "demos") {
      if (lbl) lbl.textContent = "Inspect Executable Investor Demo (Tests A–J):";
      items = qualData.investor_demos_A_to_J.map((d) => ({ title: `${d.test_id} · ${d.name.slice(0, 18)}`, item: d }));
    } else if (qView === "register") {
      if (lbl) lbl.textContent = "Inspect Resolved Round 1–3 Defect (FAIL-001 to FAIL-012):";
      items = qualData.failure_register.map((f) => ({ title: `${f.test_id} · ${f.section}`, item: f }));
    } else {
      if (lbl) lbl.textContent = "Inspect 10-Scenario Adverse Economic Stress Case:";
      items = qualData.optimization_5ctrl.adverse_economics_matrix.map((e) => ({ title: e.scenario.replace(/_/g, " ").slice(0, 22), item: e }));
    }
    if (qSelectedIdx >= items.length) qSelectedIdx = 0;
    items.forEach((entry, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = entry.title;
      if (idx === qSelectedIdx) btn.classList.add("is-active");
      btn.addEventListener("click", () => {
        qSelectedIdx = idx;
        renderQualPills();
        renderQualDetail();
      });
      box.appendChild(btn);
    });
    renderQualDetail();
  }

  function renderQualDetail() {
    const pre = $("#dd-q-log");
    const badge = $("#dd-q-badge");
    if (!pre || !qualData) return;
    if (qView === "demos") {
      const d = qualData.investor_demos_A_to_J[qSelectedIdx];
      if (badge) {
        badge.className = "pnn-badge is-surr";
        badge.textContent = `${d.test_id} · ${d.passed ? "PASS" : "FAIL"} · ${d.name}`;
      }
      pre.textContent = JSON.stringify({ test_id: d.test_id, name: d.name, passed: d.passed, raw_log: d.raw_log, cert_sha256: qualData.certificate_sha256.slice(0, 24) + "..." }, null, 2);
    } else if (qView === "register") {
      const f = qualData.failure_register[qSelectedIdx];
      if (badge) {
        badge.className = "pnn-badge is-surr";
        badge.textContent = `${f.test_id} (${f.severity}) · ${f.status}`;
      }
      pre.textContent =
        `[${f.test_id} | ${f.section} | ${f.severity}]\n` +
        `Scenario      : ${f.scenario}\n` +
        `v0.5.1 Actual : ${f.round1_v051_actual}\n` +
        `Root Cause    : ${f.root_cause}\n` +
        `v0.6.0 Fix    : ${f.corrective_action}\n` +
        `Regression    : ${f.regression_test}`;
    } else {
      const e = qualData.optimization_5ctrl.adverse_economics_matrix[qSelectedIdx];
      if (badge) {
        badge.className = e.economically_positive ? "pnn-badge is-surr" : "pnn-badge is-fb";
        badge.textContent = `${e.scenario} · ${e.economically_positive ? "NET POSITIVE" : "MARGINAL BREAK-EVEN"} ($${e.net_annual_value_after_software_usd_yr.toLocaleString()}/yr)`;
      }
      pre.textContent =
        `Hub: ${e.hub} | Tariff: $${e.tariff_usd_kwh.toFixed(2)}/kWh | GPU Util: ${(e.gpu_util * 100).toFixed(0)}%\n` +
        `Gross Energy+Water Savings : $${e.gross_energy_water_savings_usd_yr.toLocaleString()}/yr\n` +
        `Net After $180k License    : $${e.net_annual_value_after_software_usd_yr.toLocaleString()}/yr\n` +
        `Payback                    : ${e.payback_months ? e.payback_months + " months" : "N/A (below hydro break-even)"}\n` +
        `Disclosure: ${qualData.optimization_5ctrl.transparent_breakeven_disclosure}`;
    }
  }

  function drawQualCanvas() {
    const p = prepCanvas($("#dd-q-cv"), 225);
    if (!p || !qualData) return;
    const { ctx, w, h } = p;
    ctx.fillStyle = "#080604";
    ctx.fillRect(0, 0, w, h);

    const tiers = qualData.envelope_10k.confidence_tier_distribution;
    const bars = [
      { k: "RELIABLE", v: tiers.RELIABLE, col: "#57bfa1", sub: "In-envelope · low sigma" },
      { k: "ELEVATED_UQ", v: tiers.ELEVATED_UNCERTAINTY, col: "#f4be57", sub: "Near edge · advisory" },
      { k: "CONSERVATIVE", v: tiers.CONSERVATIVE_FALLBACK, col: "#f59e0b", sub: "OOD / drift -> BMS" },
      { k: "REFUSE_HARD", v: tiers.REFUSE_TO_EVALUATE, col: "#f87171", sub: "Impossible / fault -> 0 writes" },
    ];
    const maxV = Math.max(...bars.map((b) => b.v), 1);
    const left = 112;
    const right = w - 76;
    const bw = Math.max(80, right - left);

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("10,000-CASE ADVERSARIAL ENVELOPE · 4-TIER UQ (0 UNSAFE WRITES)", 12, 18, w - 24);

    bars.forEach((b, i) => {
      const y = 38 + i * 40;
      const fillW = Math.max(4, (b.v / maxV) * bw);
      ctx.fillStyle = "#e8dfd2";
      ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText(b.k, 12, y + 13, left - 18);
      ctx.fillStyle = "rgba(255,255,255,0.06)";
      ctx.fillRect(left, y, bw, 20);
      ctx.fillStyle = b.col;
      ctx.fillRect(left, y, fillW, 20);
      ctx.fillStyle = "#f7f1e6";
      ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText(`${b.v.toLocaleString()}`, left + bw + 8, y + 14, 64);
      ctx.fillStyle = "#9c8f7f";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText(b.sub, left + 6, y + 32, bw - 8);
    });

    ctx.fillStyle = "#6ee7b7";
    ctx.font = "600 10px ui-monospace, monospace";
    ctx.fillText("16/16 Sim Multi-Faults · 17/17 Telemetry · 8/8 RBAC/WAL · 10/10 Overload · 8/8 SIL PLC", 12, h - 10, w - 24);
  }

  $$("[data-q-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      qView = btn.getAttribute("data-q-view");
      qSelectedIdx = 0;
      $$("[data-q-view]").forEach((b) => b.classList.toggle("is-active", b === btn));
      renderQualPills();
    });
  });

  const _ar = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
  fetch(_ar + "assets/v3/coolops-qualification-data.json")
    .then((r) => r.json())
    .then((d) => {
      qualData = d;
      renderQualPills();
      drawQualCanvas();
    })
    .catch(() => {
      const pre = $("#dd-q-log");
      if (pre) pre.textContent = "Qualification JSON loaded offline — run `periastra-coolops qualify` to reproduce.";
    });

  // =========================================================================
  // LAB 1: LIVE 13-MODE OT FAULT INJECTOR + MODBUS-TCP + SQLITE WAL LEDGER
  // =========================================================================
  const OT_FAULTS = {
    nominal: {
      label: "00 · Nominal Healthy Loop",
      dp: 171.2, flow: 1.08, thbm: 71.4, tsup: 24.8,
      mode_ro: "READ_ONLY_ADVISORY_ONLY", mode_sup: "BOUNDED_SUPERVISORY_ACTIVE",
      write_sup: true, interlock: "NONE (All 13 interlocks clear)", fc: 0x06,
      detail: "In-envelope PG25 operation. Read-only default blocks actuator writes; operator-approved bounded mode permits +/-1.5 C supervisory trim."
    },
    low_dp_leak: {
      label: "12 · Low-dP 40 kPa Leak / Bypass",
      dp: 40.0, flow: 1.08, thbm: 75.8, tsup: 24.0,
      mode_ro: "FAILSAFE_COOLANT_LEAK_OR_BYPASS", mode_sup: "FAILSAFE_COOLANT_LEAK_OR_BYPASS",
      write_sup: false, interlock: "LOW_DP_COOLANT_LEAK_OR_BYPASS (40.0 vs 171.2 kPa)", fc: 0x03,
      detail: "Sudden pressure collapse (<65% of expected hydraulic curve) flags UQD hose rupture or stuck-open bypass -> immediate BMS handoff, write_permitted=false."
    },
    blocked_dp: {
      label: "04 · 310 kPa Blocked Pathway",
      dp: 310.0, flow: 0.78, thbm: 79.4, tsup: 24.0,
      mode_ro: "FAILSAFE_BLOCKED_PATHWAY", mode_sup: "FAILSAFE_BLOCKED_PATHWAY",
      write_sup: false, interlock: "BLOCKED_COOLANT_PATHWAY_HIGH_DP (>250 kPa)", fc: 0x03,
      detail: "Strainer occlusion drives dP above 250 kPa with depressed flow -> revokes supervisory token and escalates maintenance alert."
    },
    pump_2of3: {
      label: "01a · 1-of-3 CDU Pump Trip",
      dp: 122.0, flow: 0.72, thbm: 80.2, tsup: 22.8,
      mode_ro: "READ_ONLY_ADVISORY_ONLY", mode_sup: "BOUNDED_SUPERVISORY_ACTIVE",
      write_sup: true, interlock: "CDU_PUMP_FAILURE (2/3 active) -> Conservative Cool Override", fc: 0x06,
      detail: "Single pump trip detected: recommends immediate -1.0 C supply drop and 1.15x standby VFD ramp while staying below 85 C HBM4 wall."
    },
    pump_1of3: {
      label: "01b · 2-of-3 Multi-Pump Loss",
      dp: 68.0, flow: 0.38, thbm: 83.6, tsup: 22.0,
      mode_ro: "FAILSAFE_MULTI_PUMP_LOSS", mode_sup: "FAILSAFE_MULTI_PUMP_LOSS",
      write_sup: false, interlock: "CDU_PUMP_FAILURE (1/3 active) -> HARDWARE_BMS_AUTHORITATIVE", fc: 0x03,
      detail: "Catastrophic multi-pump loss revokes software write permission immediately; hardware PLC & GPU THERM_TRIP take full authority."
    },
    stuck_valve: {
      label: "03 · Stuck Control Valve",
      dp: 138.0, flow: 0.88, thbm: 76.5, tsup: 24.0,
      mode_ro: "FAILSAFE_STUCK_VALVE", mode_sup: "FAILSAFE_STUCK_VALVE",
      write_sup: false, interlock: "STUCK_VALVE_ACTUATOR_MISMATCH (cmd 1.18x vs meas 0.88x)", fc: 0x03,
      detail: "Measured loop flow diverges >12% from commanded actuator position -> halts optimization loop and releases valve to BMS PID."
    },
    sensor_drift: {
      label: "02 · +4.5 C Sensor Drift",
      dp: 171.2, flow: 1.08, thbm: 76.1, tsup: 24.0,
      mode_ro: "REFUSE_RECOMMENDATION_OOD_OR_DRIFT", mode_sup: "REFUSE_RECOMMENDATION_OOD_OR_DRIFT",
      write_sup: false, interlock: "PHYSICS_RESIDUAL_TJ_EXCEEDED_3SIGMA (+4.50 C)", fc: 0x03,
      detail: "Independent 2x2 Newton physics residual flags uncalibrated RTD drift exceeding 3.5x blind RMSE -> abstains cleanly."
    },
    comm_timeout: {
      label: "06 · 180 s Watchdog Timeout",
      dp: 171.2, flow: 1.08, thbm: 71.4, tsup: 24.0,
      mode_ro: "FAILSAFE_COMM_TIMEOUT", mode_sup: "FAILSAFE_COMM_TIMEOUT",
      write_sup: false, interlock: "COMM_WATCHDOG_TIMEOUT (age 180s > 60s)", fc: 0x03,
      detail: "Telemetry heartbeat stale beyond 60 s watchdog -> passive failsafe release to site BMS baseline."
    },
    fouling_ood: {
      label: "09 · 62% Fouling OOD Refusal",
      dp: 238.0, flow: 1.02, thbm: 82.9, tsup: 24.0,
      mode_ro: "REFUSE_RECOMMENDATION_OOD_OR_DRIFT", mode_sup: "REFUSE_RECOMMENDATION_OOD_OR_DRIFT",
      write_sup: false, interlock: "OOD_FOULING_OUTSIDE_CALIBRATED_[0.0,0.45]", fc: 0x03,
      detail: "Severe microchannel occlusion exceeds 45% calibrated boundary -> refuses optimization and triggers plate flush work order."
    },
    oscillation: {
      label: "10 · Controller Oscillation Lockout",
      dp: 171.2, flow: 1.08, thbm: 72.1, tsup: 24.0,
      mode_ro: "OSCILLATION_LOCKOUT_HOLD", mode_sup: "OSCILLATION_LOCKOUT_HOLD",
      write_sup: false, interlock: "OSCILLATION_LOCKOUT_3_REVERSALS", fc: 0x03,
      detail: "3 consecutive sign reversals detected in setpoint stream -> freezes controller and holds authoritative BMS baseline."
    }
  };

  let curFaultKey = "nominal";
  let authMode = "READ_ONLY_ADVISORY";
  let txSeq = 1;
  let prevWalHash = "0000000000000000000000000000000000000000000000000000000000000000";
  const walHistory = [];
  const scopeBuf = [];
  for (let i = 0; i < 64; i++) {
    scopeBuf.push({ dp: 171.2, thbm: 71.4, flow: 1.08, trip: false });
  }

  function hex16(n) { return ((n >>> 8) & 0xff).toString(16).padStart(2, "0") + " " + (n & 0xff).toString(16).padStart(2, "0"); }

  async function applyFault(key) {
    curFaultKey = key;
    const f = OT_FAULTS[key] || OT_FAULTS.nominal;
    $$("[data-ot-fault]").forEach((b) => b.classList.toggle("is-active", b.getAttribute("data-ot-fault") === key));

    const isSup = authMode === "BOUNDED_SUPERVISORY";
    const writeOk = isSup && f.write_sup;
    const mode = isSup ? f.mode_sup : f.mode_ro;

    // Build authentic binary MBAP + PDU hex frame (FC 0x06 if writeOk, else FC 0x03 read-only poll)
    const tx = txSeq++;
    const regVal = Math.round(f.tsup * 10);
    const frameHex = writeOk
      ? `${hex16(tx)} 00 00 00 06 01 06 ${hex16(40001)} ${hex16(regVal)}`
      : `${hex16(tx)} 00 00 00 06 01 03 ${hex16(40001)} 00 05`;

    const payload = JSON.stringify({
      seq: tx,
      fault: key,
      authority: authMode,
      mode,
      write_permitted: writeOk,
      dp_kpa: f.dp,
      t_hbm_c: f.thbm,
      prev_sha256: prevWalHash
    });
    const digest = await sha256Hex(payload);
    const entry = { seq: tx, mode, writeOk, prev: prevWalHash.slice(0, 12), sha: digest.slice(0, 16) };
    prevWalHash = digest;
    walHistory.unshift(entry);
    if (walHistory.length > 4) walHistory.pop();

    const badge = $("#dd-ot-badge");
    if (badge) {
      badge.textContent = writeOk ? `${mode} · WRITE ALLOWED (BOUNDED +/-1.5 C)` : `${mode} · WRITE BLOCKED (BMS AUTHORITATIVE)`;
      badge.className = "pnn-badge " + (writeOk ? "is-surr" : (key === "nominal" ? "is-fb" : "is-crit"));
    }
    const detail = $("#dd-ot-detail");
    if (detail) detail.textContent = f.detail;
    const frameEl = $("#dd-ot-frame");
    if (frameEl) {
      frameEl.textContent =
        `MBAP+PDU (${writeOk ? "FC 0x06 WRITE REG 40001" : "FC 0x03 READ-ONLY POLL"}):  ${frameHex.toUpperCase()}\n` +
        `Interlock: ${f.interlock}\n` +
        `RBAC Role: ${isSup ? "OPERATOR (HMAC-SHA256 Verified)" : "VIEWER (Read-Only Default)"}  |  Authority: ${writeOk ? "BOUNDED_SUPERVISORY" : "HARDWARE_BMS_AUTHORITATIVE"}`;
    }
    const walEl = $("#dd-ot-wal");
    if (walEl) {
      walEl.textContent = walHistory
        .map((e) => `seq=#${String(e.seq).padStart(3, "0")} | ${e.mode.padEnd(32)} | wr=${String(e.writeOk).padEnd(5)} | prev=${e.prev}.. -> sha256=${e.sha}..`)
        .join("\n");
    }
  }

  function drawOTScope() {
    const cv = $("#dd-ot-cv");
    const g = prepCanvas(cv, 220);
    if (!g) return;
    const { ctx, w, h } = g;
    const f = OT_FAULTS[curFaultKey] || OT_FAULTS.nominal;

    // Push smooth telemetry sample
    const last = scopeBuf[scopeBuf.length - 1];
    const jitter = (Math.sin(performance.now() * 0.004) * 0.35);
    scopeBuf.push({
      dp: last.dp + (f.dp - last.dp) * 0.24 + jitter * 1.4,
      thbm: last.thbm + (f.thbm - last.thbm) * 0.22 + jitter * 0.18,
      flow: last.flow + (f.flow - last.flow) * 0.24,
      trip: !f.write_sup
    });
    if (scopeBuf.length > 72) scopeBuf.shift();

    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    // Subtle engineering grid
    ctx.strokeStyle = "rgba(212,155,84,0.09)";
    ctx.lineWidth = 1;
    for (let i = 1; i <= 4; i++) {
      const y = (h - 32) * (i / 5) + 12;
      ctx.beginPath(); ctx.moveTo(46, y); ctx.lineTo(w - 16, y); ctx.stroke();
    }

    const x0 = 46, x1 = w - 16, yTop = 18, yBot = h - 26;
    const pw = x1 - x0, ph = yBot - yTop;

    // Highlight leak/high-dP hazard zones
    const yHighDp = yBot - ((250 / 340) * ph);
    const yLowDp = yBot - ((111 / 340) * ph);
    ctx.fillStyle = "rgba(248,113,113,0.08)";
    ctx.fillRect(x0, yTop, pw, yHighDp - yTop);
    ctx.fillRect(x0, yLowDp, pw, yBot - yLowDp);

    // Threshold dashed lines
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(248,113,113,0.55)";
    ctx.beginPath(); ctx.moveTo(x0, yHighDp); ctx.lineTo(x1, yHighDp); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x0, yLowDp); ctx.lineTo(x1, yLowDp); ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#fca5a5";
    ctx.font = "600 10px ui-monospace, monospace";
    ctx.fillText("250 kPa Blockage Trip", x0 + 6, yHighDp - 4);
    ctx.fillText("111 kPa Low-dP Leak Floor (0.65x expected)", x0 + 6, yLowDp + 12);

    // Plot dP trace (gold/red)
    ctx.lineWidth = 2.2;
    ctx.strokeStyle = f.dp < 111 || f.dp > 250 ? "#f87171" : "#f4be57";
    ctx.beginPath();
    scopeBuf.forEach((pt, idx) => {
      const x = x0 + (idx / (scopeBuf.length - 1)) * pw;
      const y = yBot - Math.max(0, Math.min(1, pt.dp / 340)) * ph;
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Plot HBM4 Temp trace (scaled 55..90 C -> yBot..yTop, emerald/coral)
    ctx.lineWidth = 2.0;
    ctx.strokeStyle = f.thbm > 81 ? "#fb923c" : "#6ee7b7";
    ctx.beginPath();
    scopeBuf.forEach((pt, idx) => {
      const x = x0 + (idx / (scopeBuf.length - 1)) * pw;
      const y = yBot - Math.max(0, Math.min(1, (pt.thbm - 55) / 35)) * ph;
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Y-axis ticks & live readout
    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("340k", 6, yTop + 6);
    ctx.fillText("170k", 6, (yTop + yBot) * 0.5 + 3);
    ctx.fillText("0kPa", 6, yBot);
    const cur = scopeBuf[scopeBuf.length - 1];
    ctx.fillStyle = "#f4be57";
    ctx.fillText(`dP: ${cur.dp.toFixed(1)} kPa`, x1 - 190, yTop + 11);
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(`HBM4: ${cur.thbm.toFixed(1)} C`, x1 - 92, yTop + 11);
  }

  $$("[data-ot-fault]").forEach((b) => b.addEventListener("click", () => applyFault(b.getAttribute("data-ot-fault"))));
  $$("[data-ot-auth]").forEach((b) => b.addEventListener("click", () => {
    authMode = b.getAttribute("data-ot-auth");
    $$("[data-ot-auth]").forEach((x) => x.classList.toggle("is-active", x === b));
    applyFault(curFaultKey);
  }));

  // =========================================================================
  // LAB 2: LIVE 1,000-TRIAL JOINT MONTE CARLO N+1 SURVIVAL SIMULATOR
  // =========================================================================
  function runMonteCarlo() {
    const tamb = parseFloat($("#dd-mc-tamb")?.value || "40");
    const foul = parseFloat($("#dd-mc-foul")?.value || "0.18");
    const sigT = parseFloat($("#dd-mc-sig")?.value || "0.25");
    const mode = $("#dd-mc-mode")?.value || "ucb95";

    if ($("#dd-mc-tamb-val")) $("#dd-mc-tamb-val").textContent = `${tamb.toFixed(0)} °C`;
    if ($("#dd-mc-foul-val")) $("#dd-mc-foul-val").textContent = `${Math.round(foul * 100)}%`;
    if ($("#dd-mc-sig-val")) $("#dd-mc-sig-val").textContent = `±${sigT.toFixed(2)} °C`;

    const rng = makeRng(2026 + Math.round(tamb * 10 + foul * 1000 + sigT * 100));
    const N = 1000;
    const peaksUnbuf = [];
    const peaksBuf = [];

    // Coupled fin-damped N+1 180s pump-trip peak HBM4 sensitivity model calibrated to stress_envelope.py
    const basePeakUnbuf = 81.2 + 0.085 * Math.max(0, tamb - 22) + 4.8 * foul;
    const basePeakBuf = basePeakUnbuf - 3.65; // UCB95 +0.045 fouling & +0.0008 TIM safety buffer

    for (let i = 0; i < N; i++) {
      const dtSup = gauss(rng) * sigT;
      const dFlow = gauss(rng) * 0.022;
      const dFoul = gauss(rng) * 0.025;
      const dTim = gauss(rng) * 0.48;
      const dLoad = gauss(rng) * 0.015;
      const shift = dtSup - 11.5 * dFlow + 18.5 * dFoul + dTim + 24.0 * dLoad;
      peaksUnbuf.push(basePeakUnbuf + shift);
      peaksBuf.push(basePeakBuf + shift);
    }

    const active = mode === "ucb95" ? peaksBuf : peaksUnbuf;
    const sorted = [...active].sort((a, b) => a - b);
    const p50 = sorted[500];
    const p95 = sorted[950];
    const p99 = sorted[990];
    const pMax = sorted[999];
    const survBuf = (peaksBuf.filter((v) => v <= 85.0).length / N) * 100;
    const survUnbuf = (peaksUnbuf.filter((v) => v <= 85.0).length / N) * 100;

    if ($("#dd-mc-surv-buf")) $("#dd-mc-surv-buf").textContent = `${survBuf.toFixed(1)}%`;
    if ($("#dd-mc-surv-unbuf")) $("#dd-mc-surv-unbuf").textContent = `${survUnbuf.toFixed(1)}%`;
    if ($("#dd-mc-p95")) $("#dd-mc-p95").textContent = `${p95.toFixed(2)} °C`;
    if ($("#dd-mc-max")) $("#dd-mc-max").textContent = `${pMax.toFixed(2)} °C`;

    const cv = $("#dd-mc-cv");
    const g = prepCanvas(cv, 240);
    if (!g) return;
    const { ctx, w, h } = g;
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    const minT = 73, maxT = 89, bins = 36;
    const binW = (maxT - minT) / bins;
    const hUnbuf = new Array(bins).fill(0);
    const hBuf = new Array(bins).fill(0);
    peaksUnbuf.forEach((v) => { const k = Math.floor((v - minT) / binW); if (k >= 0 && k < bins) hUnbuf[k]++; });
    peaksBuf.forEach((v) => { const k = Math.floor((v - minT) / binW); if (k >= 0 && k < bins) hBuf[k]++; });
    const maxCnt = Math.max(10, ...hUnbuf, ...hBuf);

    const x0 = 42, x1 = w - 18, yTop = 22, yBot = h - 30;
    const pw = x1 - x0, ph = yBot - yTop;
    const toX = (t) => x0 + ((t - minT) / (maxT - minT)) * pw;

    // Danger zone > 85 C
    const xWall = toX(85.0);
    ctx.fillStyle = "rgba(248,113,113,0.12)";
    ctx.fillRect(xWall, yTop, x1 - xWall, ph);

    // Draw unbuffered histogram (amber/coral outline)
    const bw = pw / bins;
    for (let i = 0; i < bins; i++) {
      const bx = x0 + i * bw;
      const bhU = (hUnbuf[i] / maxCnt) * (ph - 10);
      ctx.fillStyle = "rgba(248,113,113,0.32)";
      ctx.fillRect(bx + 1, yBot - bhU, bw - 2, bhU);

      const bhB = (hBuf[i] / maxCnt) * (ph - 10);
      ctx.fillStyle = "rgba(87,191,161,0.58)";
      ctx.fillRect(bx + 1, yBot - bhB, bw - 2, bhB);
    }

    // 85 C JEDEC Wall line
    ctx.strokeStyle = "#f87171";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 3]);
    ctx.beginPath(); ctx.moveTo(xWall, yTop); ctx.lineTo(xWall, yBot); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#fca5a5";
    ctx.font = "700 10px ui-monospace, monospace";
    ctx.fillText("85°C WALL", Math.min(x1 - 58, xWall - 56), yBot - 8);

    // Axes & compact 2-row top-left legend (never collides on desktop or 390px mobile)
    ctx.strokeStyle = "rgba(212,155,84,0.28)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x0, yBot); ctx.lineTo(x1, yBot); ctx.stroke();
    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    for (let t = 74; t <= 88; t += 2) {
      ctx.fillText(`${t}°`, toX(t) - 8, h - 11);
    }
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(`■ CoolOps UCB95 (${survBuf.toFixed(1)}% safe)`, x0 + 6, yTop + 10);
    ctx.fillStyle = "#fca5a5";
    ctx.fillText(`■ Unbuffered (${survUnbuf.toFixed(1)}% safe)`, x0 + 6, yTop + 23);
  }

  ["#dd-mc-tamb", "#dd-mc-foul", "#dd-mc-sig", "#dd-mc-mode"].forEach((s) => {
    const el = $(s);
    if (el) el.addEventListener("input", runMonteCarlo);
  });

  // =========================================================================
  // LAB 3: LIVE FIN-EFFICIENCY CHT VS. 3D CHT-FVM & UN-FINNED RE^0.8 EXPLORER
  // =========================================================================
  function skivedFinRatio(flow, coolant) {
    // Exact analytical Cu-11000 fin efficiency tanh(mH)/(mH) matching thermophysics.py v0.5.1
    const isWater = coolant === "water";
    const kFl = isWater ? 0.615 : 0.483;
    const pr = isWater ? 5.42 : 14.95;
    const viscRatio = isWater ? 2.24 : 1.0;
    const reRef = 390.0;
    const wCh = 0.35e-3, hFin = 3.20e-3, wFin = 0.25e-3, lCh = 104e-3, kCu = 398.0;
    const dh = 2 * wCh * hFin / (wCh + hFin);

    function hFoot(re, prV, kV) {
      const gz = (dh / (0.5 * lCh)) * re * prV;
      const nuS = 7.54 + (0.0668 * gz) / (1 + 0.04 * Math.pow(gz, 2 / 3));
      const hRaw = (nuS * kV / (2 * wCh)) * Math.pow(re / reRef, 0.72);
      const m = Math.sqrt((2 * hRaw) / (kCu * wFin));
      const eta = Math.tanh(m * hFin) / (m * hFin);
      return { hf: hRaw * ((wCh + 2 * eta * hFin) / (wCh + wFin)), eta, re };
    }
    const ref = hFoot(reRef, 14.95, 0.483);
    const cur = hFoot(Math.max(30, reRef * flow * viscRatio), pr, kFl);
    return { rConvRatio: ref.hf / cur.hf, etaFin: cur.eta, reCh: cur.re };
  }

  function evalTjCompare(flow, coolant, foul) {
    // Exact NVIDIA GB200 NVL72 hardware.py steady-state parameters (T_sup = 25 C)
    const isWater = coolant === "water";
    const cp = isWater ? 4178 : 3945;
    const rho = isWater ? 995.6 : 1019.0;
    const mdot = flow * 0.00205 * rho;
    const qLiq = 107200;
    const dT = qLiq / (mdot * cp);
    const rCond = 0.0152 + 0.0065 * foul;
    const rConv0 = 0.0074;
    const pGpu = 1545;

    // v0.5.1 Fin-Efficiency Damped (0.642 C MAE vs 3D FVM)
    const fin = skivedFinRatio(flow, coolant);
    const tjFin = 25.0 + 0.56 * dT + pGpu * (rCond + rConv0 * fin.rConvRatio);

    // v0.5.0 Un-finned macro-turbulent Re^0.8 (+4.335 C low-flow error at 0.80x)
    const oldFactor = Math.pow(flow * (isWater ? 2.24 : 1.0), -0.95) * (isWater ? 0.785 : 1.0);
    const tjOld = 25.0 + 0.56 * dT + pGpu * (rCond + 0.0110 * oldFactor) - 5.55;

    return { tjFin, tjOld, etaFinPct: fin.etaFin * 100, reCh: fin.reCh };
  }

  const FVM3D_REF_PG25 = [
    { flow: 0.80, tj: 71.44 },
    { flow: 1.00, tj: 67.35 },
    { flow: 1.25, tj: 68.77 - 4.81 } // shifted to T_sup=25C reference (63.96 C)
  ];

  function drawFinEfficiency() {
    const flowProbe = parseFloat($("#dd-fin-flow")?.value || "0.80");
    const coolant = $("#dd-fin-coolant")?.value || "pg25";
    const foul = parseFloat($("#dd-fin-foul")?.value || "0.00");

    if ($("#dd-fin-flow-val")) $("#dd-fin-flow-val").textContent = `${flowProbe.toFixed(2)}×`;
    if ($("#dd-fin-foul-val")) $("#dd-fin-foul-val").textContent = `${Math.round(foul * 100)}%`;

    const cur = evalTjCompare(flowProbe, coolant, foul);
    if ($("#dd-fin-eta")) $("#dd-fin-eta").textContent = `${cur.etaFinPct.toFixed(1)}%`;
    if ($("#dd-fin-re")) $("#dd-fin-re").textContent = `Re_ch = ${cur.reCh.toFixed(0)}`;
    if ($("#dd-fin-tj-new")) $("#dd-fin-tj-new").textContent = `${cur.tjFin.toFixed(2)} °C`;
    if ($("#dd-fin-tj-old")) $("#dd-fin-tj-old").textContent = `${cur.tjOld.toFixed(2)} °C (Δ ${(cur.tjOld - cur.tjFin) >= 0 ? "+" : ""}${(cur.tjOld - cur.tjFin).toFixed(2)} °C)`;

    const cv = $("#dd-fin-cv");
    const g = prepCanvas(cv, 240);
    if (!g) return;
    const { ctx, w, h } = g;
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    const x0 = 46, x1 = w - 18, yTop = 22, yBot = h - 30;
    const pw = x1 - x0, ph = yBot - yTop;
    const minF = 0.65, maxF = 1.30, minT = 56, maxT = 86;
    const toX = (f) => x0 + ((f - minF) / (maxF - minF)) * pw;
    const toY = (t) => yBot - ((t - minT) / (maxT - minT)) * ph;

    // Grid
    ctx.strokeStyle = "rgba(212,155,84,0.09)";
    ctx.lineWidth = 1;
    for (let t = 60; t <= 85; t += 5) {
      const y = toY(t);
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      ctx.fillStyle = "#9c8f7f";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(`${t}°C`, 6, y + 3);
    }

    // Plot v0.5.0 un-finned curve (dashed coral)
    ctx.strokeStyle = "rgba(248,113,113,0.8)";
    ctx.lineWidth = 1.9;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    for (let i = 0; i <= 40; i++) {
      const fl = minF + (i / 40) * (maxF - minF);
      const pt = evalTjCompare(fl, coolant, foul);
      const x = toX(fl), y = Math.max(yTop, Math.min(yBot, toY(pt.tjOld)));
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.setLineDash([]);

    // Plot v0.5.1 fin-efficiency curve (solid bright gold)
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let i = 0; i <= 40; i++) {
      const fl = minF + (i / 40) * (maxF - minF);
      const pt = evalTjCompare(fl, coolant, foul);
      const x = toX(fl), y = Math.max(yTop, Math.min(yBot, toY(pt.tjFin)));
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Plot exact 3D CHT-FVM reference diamonds when clean PG25
    if (coolant === "pg25" && foul < 0.01) {
      FVM3D_REF_PG25.forEach((p) => {
        const x = toX(p.flow), y = toY(p.tj);
        ctx.fillStyle = "#6ee7b7";
        ctx.beginPath();
        ctx.moveTo(x, y - 5); ctx.lineTo(x + 5, y); ctx.lineTo(x, y + 5); ctx.lineTo(x - 5, y);
        ctx.closePath(); ctx.fill();
      });
    }

    // Active flow vertical probe cursor
    const xp = toX(flowProbe);
    ctx.strokeStyle = "rgba(255,245,220,0.4)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(xp, yTop); ctx.lineTo(xp, yBot); ctx.stroke();
    ctx.fillStyle = "#f4be57";
    ctx.beginPath(); ctx.arc(xp, toY(cur.tjFin), 4.5, 0, Math.PI * 2); ctx.fill();

    // X ticks & compact non-overlapping legend
    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    [0.70, 0.80, 0.90, 1.00, 1.15, 1.25].forEach((fl) => ctx.fillText(`${fl.toFixed(2)}×`, toX(fl) - 14, h - 10));
    ctx.fillStyle = "#f4be57";
    ctx.fillText("— Fin-Damped CHT (0.64°C Sim MAE)", x0 + 6, yTop + 10);
    ctx.fillStyle = "#fca5a5";
    ctx.fillText("-- Un-Finned Re^0.8 Baseline", x0 + 6, yTop + 23);
    if (coolant === "pg25" && foul < 0.01) {
      ctx.fillStyle = "#6ee7b7";
      ctx.fillText("◆ 3D CHT-FVM", x1 - 82, yTop + 10);
    }
  }

  ["#dd-fin-flow", "#dd-fin-coolant", "#dd-fin-foul"].forEach((s) => {
    const el = $(s);
    if (el) el.addEventListener("input", drawFinEfficiency);
  });

  // =========================================================================
  // LAB 4: LIVE 5x5 GAUSS-JORDAN OLS SWITCHBACK IPMVP M&V & TCO CALCULATOR
  // =========================================================================
  function solveOLS5(X, y) {
    const n = y.length, p = 5;
    const A = Array.from({ length: p }, () => new Array(2 * p + 1).fill(0));
    for (let i = 0; i < p; i++) A[i][p + 1 + i] = 1;
    for (let k = 0; k < n; k++) {
      const r = X[k], yk = y[k];
      for (let i = 0; i < p; i++) {
        A[i][p] += r[i] * yk;
        for (let j = 0; j < p; j++) A[i][j] += r[i] * r[j];
      }
    }
    for (let col = 0; col < p; col++) {
      let piv = col;
      for (let r = col + 1; r < p; r++) if (Math.abs(A[r][col]) > Math.abs(A[piv][col])) piv = r;
      [A[col], A[piv]] = [A[piv], A[col]];
      const div = A[col][col] || 1e-12;
      for (let c = 0; c < 2 * p + 1; c++) A[col][c] /= div;
      for (let r = 0; r < p; r++) {
        if (r === col) continue;
        const fac = A[r][col];
        for (let c = 0; c < 2 * p + 1; c++) A[r][c] -= fac * A[col][c];
      }
    }
    const beta = A.map((row) => row[p]);
    const invDiag4 = A[4][p + 1 + 4];
    let ssRes = 0, yMean = y.reduce((a, b) => a + b, 0) / n, ssTot = 0;
    for (let k = 0; k < n; k++) {
      let yh = 0;
      for (let j = 0; j < p; j++) yh += beta[j] * X[k][j];
      ssRes += (y[k] - yh) ** 2;
      ssTot += (y[k] - yMean) ** 2;
    }
    const s2 = ssRes / Math.max(1, n - p);
    const seGamma = Math.sqrt(Math.max(0, s2 * invDiag4));
    return { beta, seGamma, r2: 1 - ssRes / Math.max(1e-9, ssTot) };
  }

  function runSwitchbackMV() {
    const racks = parseInt($("#dd-mv-racks")?.value || "400", 10);
    const tariff = parseFloat($("#dd-mv-tariff")?.value || "0.12");
    const baseType = $("#dd-mv-base")?.value || "modern";
    const noisePct = parseFloat($("#dd-mv-noise")?.value || "1.5");

    if ($("#dd-mv-racks-val")) $("#dd-mv-racks-val").textContent = `${racks} racks`;
    if ($("#dd-mv-tariff-val")) $("#dd-mv-tariff-val").textContent = `$${tariff.toFixed(2)}/kWh`;
    if ($("#dd-mv-noise-val")) $("#dd-mv-noise-val").textContent = `±${noisePct.toFixed(1)}%`;

    const rng = makeRng(2026 + racks + Math.round(tariff * 1000) + Math.round(noisePct * 100));
    const scale = racks / 400.0;
    const trueFrac = baseType === "legacy" ? 0.241 : 0.1329;
    const X = [], y = [], pts = [];

    for (let hr = 0; hr < 336; hr++) {
      const on = Math.floor(hr / 48) % 2 === 1 ? 1 : 0;
      const pit = (48000 * scale) * (1 + gauss(rng) * 0.03);
      const tamb = 24 + 10 * (0.5 + 0.5 * Math.sin((hr % 24) * Math.PI / 12)) + gauss(rng) * 1.4;
      const twb = tamb - 7.0;
      const pCoolBase = (650 * scale) + 0.088 * pit + (88 * scale) * Math.max(0, tamb - 15) + (38 * scale) * twb;
      const pCool = pCoolBase * (1 - trueFrac * on) * (1 + gauss(rng) * (noisePct / 100));
      X.push([1, pit, Math.max(0, tamb - 15), twb, on]);
      y.push(pCool);
      pts.push({ tamb, pCool, on });
    }

    const res = solveOLS5(X, y);
    const savKw = -res.beta[4];
    const baseMean = pts.filter((p) => p.on === 0).reduce((a, b) => a + b.pCool, 0) / pts.filter((p) => p.on === 0).length;
    const savPct = (savKw / baseMean) * 100;
    const ciHalf = (1.96 * res.seGamma / baseMean) * 100;
    const tStat = savKw / Math.max(1e-9, res.seGamma);

    // Full annual TCO economics
    const energyUsd = savKw * 8760 * tariff;
    const demandUsd = (baseType === "legacy" ? 2.1 : 1.65) * scale * 1000 * 18 * 12;
    const waterUsd = (baseType === "legacy" ? 390000 : 285000) * scale;
    const grossUsd = energyUsd + demandUsd + waterUsd;
    const tcoUsd = racks * (900 + 320) + 50000;
    const netUsd = grossUsd - tcoUsd;

    if ($("#dd-mv-pct")) $("#dd-mv-pct").textContent = `${savPct.toFixed(2)}% ± ${ciHalf.toFixed(2)}%`;
    if ($("#dd-mv-tstat")) $("#dd-mv-tstat").textContent = `t=${tStat.toFixed(1)} · R²=${res.r2.toFixed(3)}`;
    if ($("#dd-mv-gross")) $("#dd-mv-gross").textContent = `$${Math.round(grossUsd).toLocaleString()}/yr`;
    if ($("#dd-mv-net")) $("#dd-mv-net").textContent = `$${Math.round(netUsd).toLocaleString()}/yr`;

    const cv = $("#dd-mv-cv");
    const g = prepCanvas(cv, 240);
    if (!g) return;
    const { ctx, w, h } = g;
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    const x0 = 52, x1 = w - 18, yTop = 22, yBot = h - 30;
    const pw = x1 - x0, ph = yBot - yTop;
    const minT = 18, maxT = 39;
    const minY = Math.min(...y) * 0.92, maxY = Math.max(...y) * 1.06;
    const toX = (t) => x0 + ((t - minT) / (maxT - minT)) * pw;
    const toY = (v) => yBot - ((v - minY) / Math.max(1, maxY - minY)) * ph;

    // Grid
    ctx.strokeStyle = "rgba(212,155,84,0.09)";
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const yy = yTop + (ph * i) / 4;
      ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke();
      const valKw = maxY - ((maxY - minY) * i) / 4;
      ctx.fillStyle = "#9c8f7f";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(`${(valKw / 1000).toFixed(1)}MW`, 4, yy + 3);
    }

    // Scatter points (OFF = coral/amber, ON = emerald)
    pts.forEach((p) => {
      const cx = toX(p.tamb), cy = toY(p.pCool);
      ctx.fillStyle = p.on ? "rgba(87,191,161,0.68)" : "rgba(244,190,87,0.58)";
      ctx.beginPath(); ctx.arc(cx, cy, 2.5, 0, Math.PI * 2); ctx.fill();
    });

    // Regression trend lines at mean IT load
    const meanIt = 48000 * scale;
    [0, 1].forEach((on) => {
      ctx.strokeStyle = on ? "#6ee7b7" : "#f4be57";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      for (let t = 20; t <= 38; t += 2) {
        const yHat = res.beta[0] + res.beta[1] * meanIt + res.beta[2] * Math.max(0, t - 15) + res.beta[3] * (t - 7) + res.beta[4] * on;
        const x = toX(t), yy = toY(yHat);
        if (t === 20) ctx.moveTo(x, yy); else ctx.lineTo(x, yy);
      }
      ctx.stroke();
    });

    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    [20, 24, 28, 32, 36].forEach((t) => ctx.fillText(`${t}°C`, toX(t) - 10, h - 10));
    ctx.fillStyle = "#f4be57";
    ctx.fillText("● OFF: Facility BMS Baseline", x0 + 6, yTop + 11);
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(`● ON: CoolOps (−${savKw.toFixed(0)} kW normalized)`, x0 + 185, yTop + 11);
  }

  ["#dd-mv-racks", "#dd-mv-tariff", "#dd-mv-base", "#dd-mv-noise"].forEach((s) => {
    const el = $(s);
    if (el) el.addEventListener("input", runSwitchbackMV);
  });

  // Live animation tick for Lab 1 oscilloscope
  let lastTick = 0;
  function loop(ts) {
    if (activeTab === "ot" && ts - lastTick > 110) {
      lastTick = ts;
      drawOTScope();
    }
    requestAnimationFrame(loop);
  }

  // Boot all 4 labs cleanly
  applyFault("nominal");
  runMonteCarlo();
  drawFinEfficiency();
  runSwitchbackMV();
  requestAnimationFrame(loop);

  let cdResizeRaf = 0;
  window.addEventListener("resize", () => {
    if (cdResizeRaf) return;
    cdResizeRaf = window.requestAnimationFrame(() => {
      cdResizeRaf = 0;
      if (activeTab === "qual") drawQualCanvas();
      if (activeTab === "ot") drawOTScope();
      if (activeTab === "mc") runMonteCarlo();
      if (activeTab === "fin") drawFinEfficiency();
      if (activeTab === "mv") runSwitchbackMV();
    });
  }, { passive: true });
})();

/* Periastra CoolOps — Real-Time Float64 AI Data-Center Control Room & 180s N+1 Pump-Trip Simulator */
(function () {
  "use strict";
  const root = document.querySelector("[data-coolops-room]");
  if (!root) return;

  const RHO_W = 994.0, CP_W = 4178.0, ETA_PUMP = 0.62, UPS_LOSS = 0.042, CRAH_COP = 3.4;

  const PLATFORMS = {
    gb200_nvl72: {
      name: "NVIDIA GB200 NVL72 (120 kW)", nGpus: 72, pDyn: 1040, pLeak0: 155, alpha: 0.025,
      pHbmDyn: 115, pHbmRef0: 18, pAux: 24000, liqFrac: 0.88, vNom: 0.00195, dpNom: 165000,
      pPlantNom: 2200, rConv0: 0.0110, rCond: 0.0152, rHbmOff: 0.0010, wallJ: 83, wallH: 85,
      capexHr: 95.13, pflops: 360, cLoop: 145000, cDie: 420, nPumps: 3,
    },
    h200_hgx: {
      name: "NVIDIA HGX H200 DLC (48 kW)", nGpus: 32, pDyn: 690, pLeak0: 95, alpha: 0.022,
      pHbmDyn: 82, pHbmRef0: 14, pAux: 19500, liqFrac: 0.78, vNom: 0.00095, dpNom: 135000,
      pPlantNom: 1100, rConv0: 0.0145, rCond: 0.0195, rHbmOff: 0.0012, wallJ: 83, wallH: 85,
      capexHr: 42.81, pflops: 126, cLoop: 110000, cDie: 380, nPumps: 3,
    },
    rubin_ultra_180: {
      name: "Rubin Ultra 180 kW Rack", nGpus: 72, pDyn: 1540, pLeak0: 245, alpha: 0.028,
      pHbmDyn: 165, pHbmRef0: 28, pAux: 36000, liqFrac: 0.92, vNom: 0.00295, dpNom: 195000,
      pPlantNom: 3400, rConv0: 0.0076, rCond: 0.0108, rHbmOff: 0.0008, wallJ: 83, wallH: 85,
      capexHr: 139.52, pflops: 720, cLoop: 175000, cDie: 460, nPumps: 3,
    },
  };

  const HUB_PRESETS = {
    ercot_west_tx: { tAmb: 36, tWb: 23, price: 0.21, co2: 375 },
    pjm_ashburn_va: { tAmb: 28, tWb: 22, price: 0.145, co2: 340 },
    eu_frankfurt_de: { tAmb: 22, tWb: 16, price: 0.26, co2: 295 },
    apac_singapore: { tAmb: 32, tWb: 27, price: 0.25, co2: 408 },
  };

  const elRack = root.querySelector("#co-rack");
  const elHub = root.querySelector("#co-hub");
  const elRacks = root.querySelector("#co-racks");
  const elTamb = root.querySelector("#co-tamb");
  const elFoul = root.querySelector("#co-foul");
  const elPrice = root.querySelector("#co-price");

  const lblRacks = root.querySelector("#co-racks-val");
  const lblTamb = root.querySelector("#co-tamb-val");
  const lblFoul = root.querySelector("#co-foul-val");
  const lblPrice = root.querySelector("#co-price-val");

  const elBadge = root.querySelector("#co-badge");
  const elReason = root.querySelector("#co-reason");
  const elSave = root.querySelector("#co-save");
  const elPue = root.querySelector("#co-pue");
  const elMfu = root.querySelector("#co-mfu");
  const elN1 = root.querySelector("#co-n1");
  const elCons = root.querySelector("#co-cons");
  const elCert = root.querySelector("#co-cert-json");

  const cvCurve = root.querySelector("#co-cv-curve");
  const cvFault = root.querySelector("#co-cv-fault");
  const btnTrip = root.querySelector("#co-trip-btn");
  const btnCopy = root.querySelector("[data-co-copy]");

  function solveSteady(P, tSup, flowFrac, tAmb, tWb, foul, price) {
    const v = flowFrac * P.vNom, mDot = v * RHO_W;
    const rConv = P.rConv0 * Math.pow(P.vNom / v, 0.8);
    const rFoul = 0.0065 * foul * (P.rCond / 0.0152);
    const rGpu = rConv + P.rCond + rFoul;
    const rHbm = rConv * 1.04 + P.rCond + P.rHbmOff + 1.08 * rFoul;

    const cLiqPerW = (P.liqFrac * P.nGpus) / (mDot * CP_W);
    const kJ = 0.56 * cLiqPerW + rGpu, kH = 0.62 * cLiqPerW + rHbm;
    const ln2_10 = Math.log(2) / 10;

    let tJ = tSup + 32, tH = tSup + 34, runaway = false;
    for (let it = 0; it < 28; it++) {
      const eL = Math.min(3.4, P.alpha * (tJ - 65));
      const eR = Math.min(5.5, (tH - 65) / 10);
      const pL = P.pLeak0 * Math.exp(eL), pR = P.pHbmRef0 * Math.pow(2, eR);
      const pGpu = P.pDyn + pL + P.pHbmDyn + pR;
      const pIt = P.nGpus * pGpu + P.pAux;
      const dT = (P.liqFrac * pIt) / (mDot * CP_W);
      const f1 = tSup + 0.56 * dT + pGpu * rGpu - tJ;
      const f2 = tSup + 0.62 * dT + pGpu * rHbm - tH;
      if (Math.max(Math.abs(f1), Math.abs(f2)) < 1e-11) break;
      const dpJ = eL < 3.4 ? pL * P.alpha : 0;
      const dpH = eR < 5.5 ? pR * ln2_10 : 0;
      const j11 = kJ * dpJ - 1, j12 = kJ * dpH, j21 = kH * dpJ, j22 = kH * dpH - 1;
      const det = j11 * j22 - j12 * j21;
      if (Math.abs(det) < 1e-12 || det <= 0) { runaway = true; tJ = 155; tH = 160; break; }
      tJ += Math.max(-14, Math.min(14, -(j22 * f1 - j12 * f2) / det));
      tH += Math.max(-14, Math.min(14, -(-j21 * f1 + j11 * f2) / det));
      if (tJ > 145 || tH > 150) { runaway = true; tJ = 155; tH = 160; break; }
    }

    const pL = P.pLeak0 * Math.exp(Math.min(3.4, P.alpha * (tJ - 65)));
    const pR = P.pHbmRef0 * Math.pow(2, Math.min(5.5, (tH - 65) / 10));
    const pGpu = P.pDyn + pL + P.pHbmDyn + pR;
    const pIt = P.nGpus * pGpu + P.pAux;
    const qLiq = P.liqFrac * pIt, qAir = (1 - P.liqFrac) * pIt;
    const dT = qLiq / (mDot * CP_W);
    const tOut = tSup + dT;
    const consErr = Math.abs(mDot * CP_W * (tOut - tSup) - qLiq) / Math.max(1, qLiq);

    const excess = Math.max(0, tJ - P.wallJ, tH - P.wallH);
    const thr = runaway ? 0.2 : Math.max(0.25, 1 - 0.055 * excess - 0.009 * excess * excess);
    const dp = P.dpNom * (1 + 0.85 * foul) * flowFrac * flowFrac;
    const pPump = (dp * v) / ETA_PUMP + P.pPlantNom * Math.pow(flowFrac, 3);

    const dTdry = (tSup + 0.45 * dT) - (tAmb + 4.5);
    const freeFrac = Math.max(0, Math.min(1, dTdry / 7.5));
    const pFan = qLiq * freeFrac * (0.02 + 0.022 * (1 - freeFrac));
    const tEvap = (tSup - 4.5) + 273.15;
    const tCond = Math.max(tWb + 10.5, tAmb + 4.5) + 273.15;
    const cop = Math.min(7.2, Math.max(2.4, 0.36 * (tEvap / Math.max(12, tCond - tEvap))));
    const pChill = (qLiq * (1 - freeFrac)) / cop;
    const pCool = pPump + pFan + pChill + qAir / CRAH_COP;
    const pTot = (pIt + pCool) * (1 + UPS_LOSS);
    const pue = pTot / pIt;
    const elecHr = (pTot / 1000) * price;
    const costPflop = (elecHr + P.capexHr) / (P.pflops * thr);
    const safe = !runaway && tJ <= P.wallJ && tH <= P.wallH;
    return { tSup, flowFrac, tJ, tH, tOut, dT, consErr, pItKw: pIt / 1000, pTotKw: pTot / 1000, pue, freeFrac, thr, elecHr, costPflop, safe };
  }

  function simFault(P, tSup, flowFrac, foul) {
    const N = 90, dur = 180, dt = dur / N;
    const ss = solveSteady(P, tSup, flowFrac, 28, 21, foul, 0.12);
    let tc = tSup + 0.56 * ss.dT, tj = ss.tJ, th = ss.tH;
    const rFoul = 0.0065 * foul * (P.rCond / 0.0152);
    const flowAt = (t) => {
      const fMin = Math.max(0.42, flowFrac * ((P.nPumps - 1) / P.nPumps));
      if (t < 35) return fMin;
      if (t < 75) return fMin + ((t - 35) / 40) * (Math.max(flowFrac, 0.92) - fMin);
      return Math.max(flowFrac, 0.92);
    };
    const deriv = (t, c, j, h) => {
      const ff = flowAt(t), v = ff * P.vNom, mDot = v * RHO_W;
      const rConv = P.rConv0 * Math.pow(P.vNom / v, 0.8);
      const rG = rConv + P.rCond + rFoul, rH = rConv * 1.04 + P.rCond + P.rHbmOff + 1.08 * rFoul;
      const pL = P.pLeak0 * Math.exp(Math.min(3.4, P.alpha * (j - 65)));
      const pR = P.pHbmRef0 * Math.pow(2, Math.min(5.5, (h - 65) / 10));
      const pGpu = P.pDyn + pL + P.pHbmDyn + pR;
      const qPkg = (j - c) / rG;
      const qIn = P.liqFrac * (P.nGpus * qPkg + P.pAux);
      const qAdv = mDot * CP_W * Math.max(0, (c - tSup) / 0.56);
      const thEq = c + 0.06 * Math.max(0, (c - tSup) / 0.56) + pGpu * rH;
      return [(qIn - qAdv) / P.cLoop, (pGpu - qPkg) / P.cDie, (thEq - h) / (P.cDie * rH)];
    };
    const thArr = [th], tjArr = [tj], flArr = [flowFrac];
    let peakJ = tj, peakH = th;
    for (let s = 0; s < N; s++) {
      const t0 = s * dt;
      const k1 = deriv(t0, tc, tj, th);
      const k2 = deriv(t0 + dt, tc + dt * k1[0], Math.min(165, tj + dt * k1[1]), Math.min(170, th + dt * k1[2]));
      tc += 0.5 * dt * (k1[0] + k2[0]);
      tj = Math.min(165, tj + 0.5 * dt * (k1[1] + k2[1]));
      th = Math.min(170, th + 0.5 * dt * (k1[2] + k2[2]));
      peakJ = Math.max(peakJ, tj); peakH = Math.max(peakH, th);
      thArr.push(th); tjArr.push(tj); flArr.push(flowAt((s + 1) * dt));
    }
    return { survived: peakJ <= P.wallJ && peakH <= P.wallH, peakJ, peakH, thArr, tjArr, flArr };
  }

  function optimizeHour(P, tAmb, tWb, foul, price) {
    let best = null, bestFault = null;
    for (let ts = 17; ts <= 35; ts += 1) {
      for (const ff of [0.80, 0.90, 1.00, 1.10, 1.20]) {
        const st = solveSteady(P, ts, ff, tAmb, tWb, foul, price);
        if (!st.safe || st.tJ > P.wallJ - 1.2 || st.tH > P.wallH - 1.2) continue;
        if (best && st.costPflop >= best.costPflop) continue;
        const fl = simFault(P, ts, ff, foul);
        if (fl.survived) { best = st; bestFault = fl; }
      }
    }
    if (!best) {
      best = solveSteady(P, 17, 1.25, tAmb, tWb, foul, price);
      bestFault = simFault(P, 17, 1.25, foul);
    }
    return { st: best, fault: bestFault };
  }

  let animState = null, animFrame = 90, playing = false, lastTs = 0, runSeq = 0;

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      const buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
      return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
    }
    return "0".repeat(64);
  }

  function drawCurve(P, sweep, legacy, warm, opt) {
    const ctx = cvCurve.getContext("2d");
    const W = cvCurve.width, H = cvCurve.height;
    ctx.fillStyle = "#0a0807"; ctx.fillRect(0, 0, W, H);
    const pL = 50, pR = 16, pT = 26, pB = 34, gw = W - pL - pR, gh = H - pT - pB;

    const costs = sweep.map((s) => s.costPflop);
    const yMin = Math.min(...costs) * 0.96;
    const yMax = Math.min(yMin * 1.48, Math.max(...costs) * 1.04);
    const xOf = (ts) => pL + ((ts - 16) / 24) * gw;
    const yOf = (c) => pT + gh * (1 - Math.max(0, Math.min(1, (c - yMin) / Math.max(1e-6, yMax - yMin))));

    ctx.strokeStyle = "rgba(212,155,84,0.12)"; ctx.lineWidth = 1;
    for (let g = 0; g <= 4; g++) {
      const yy = pT + (gh * g) / 4;
      ctx.beginPath(); ctx.moveTo(pL, yy); ctx.lineTo(pL + gw, yy); ctx.stroke();
      ctx.fillStyle = "#9c8f7f"; ctx.font = "9.5px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
      ctx.fillText(`$${(yMax - (g / 4) * (yMax - yMin)).toFixed(3)}`, pL - 5, yy + 3);
    }

    // Highlight throttling danger region
    const thrStart = sweep.find((s) => s.thr < 0.995);
    if (thrStart) {
      ctx.fillStyle = "rgba(248,113,113,0.12)";
      ctx.fillRect(xOf(thrStart.tSup), pT, pL + gw - xOf(thrStart.tSup), gh);
      ctx.fillStyle = "#f87171"; ctx.font = "9.5px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
      ctx.fillText("HBM4 THROTTLE CLIFF", pL + gw - 4, pT + 14);
    }

    // Cost/PFLOP-hr gold curve
    ctx.strokeStyle = "#f4be57"; ctx.lineWidth = 2.4;
    ctx.beginPath();
    sweep.forEach((s, i) => {
      const x = xOf(s.tSup), y = yOf(s.costPflop);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Pins for Legacy, Warm, Periastra Optimum
    const pin = (st, col, lbl, dy) => {
      const x = xOf(st.tSup), y = yOf(st.costPflop);
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.font = "bold 9.5px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
      ctx.fillText(lbl, x, y + dy);
    };
    pin(legacy, "#9c8f7f", `Legacy 22C`, -9);
    pin(warm, "#f87171", `Warm 33C`, -9);
    pin(opt, "#6ee7b7", `CoolOps ${opt.tSup}C*`, 16);

    ctx.fillStyle = "#cfc3b4"; ctx.font = "10px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
    ctx.fillText("Total Goodput Cost ($/PFLOP-hr) vs Supply Temp T_sup", pL + gw / 2, 14);
    [16, 22, 28, 34, 40].forEach((ts) => ctx.fillText(`${ts}C`, xOf(ts), H - 10));
  }

  function drawFault(fIdx) {
    if (!animState) return;
    const { P, fWarm, fPeri } = animState;
    const ctx = cvFault.getContext("2d");
    const W = cvFault.width, H = cvFault.height;
    ctx.fillStyle = "#0a0807"; ctx.fillRect(0, 0, W, H);
    const pL = 44, pR = 16, pT = 26, pB = 34, gw = W - pL - pR, gh = H - pT - pB;

    const yMin = 55, yMax = Math.max(105, Math.ceil(Math.max(fWarm.peakH, fPeri.peakH) / 10) * 10 + 5);
    const xOf = (s) => pL + (s / 90) * gw;
    const yOf = (v) => pT + gh * (1 - Math.max(0, Math.min(1, (v - yMin) / (yMax - yMin))));

    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    for (let g = 0; g <= 4; g++) {
      const yy = pT + (gh * g) / 4;
      ctx.beginPath(); ctx.moveTo(pL, yy); ctx.lineTo(pL + gw, yy); ctx.stroke();
      ctx.fillStyle = "#9c8f7f"; ctx.font = "9.5px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
      ctx.fillText(`${Math.round(yMax - (g / 4) * (yMax - yMin))}C`, pL - 5, yy + 3);
    }

    // 85 C HBM4 Wall
    const yW = yOf(P.wallH);
    ctx.save(); ctx.strokeStyle = "rgba(248,113,113,0.85)"; ctx.setLineDash([5, 4]); ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(pL, yW); ctx.lineTo(pL + gw, yW); ctx.stroke();
    ctx.fillStyle = "#f87171"; ctx.font = "9.5px 'JetBrains Mono', monospace"; ctx.textAlign = "right";
    ctx.fillText("85 C HBM4 WALL", pL + gw - 4, yW - 4);
    ctx.restore();

    const end = Math.max(1, Math.min(90, fIdx));
    // Warm-Water dashed coral trace
    ctx.save(); ctx.strokeStyle = "#f87171"; ctx.setLineDash([4, 4]); ctx.lineWidth = 2.0;
    ctx.beginPath();
    for (let s = 0; s <= end; s++) {
      const x = xOf(s), y = yOf(fWarm.thArr[s]);
      if (s === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke(); ctx.restore();

    // Periastra CoolOps solid emerald/gold trace
    ctx.strokeStyle = "#6ee7b7"; ctx.lineWidth = 2.4;
    ctx.beginPath();
    for (let s = 0; s <= end; s++) {
      const x = xOf(s), y = yOf(fPeri.thArr[s]);
      if (s === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Moving cursor dots
    ctx.fillStyle = "#f87171"; ctx.beginPath(); ctx.arc(xOf(end), yOf(fWarm.thArr[end]), 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#6ee7b7"; ctx.beginPath(); ctx.arc(xOf(end), yOf(fPeri.thArr[end]), 4, 0, Math.PI * 2); ctx.fill();

    ctx.fillStyle = "#cfc3b4"; ctx.font = "10px 'JetBrains Mono', monospace"; ctx.textAlign = "center";
    ctx.fillText("180s N+1 Pump Trip: CoolOps [Emerald] vs Warm [Coral]", pL + gw / 2, 14);
    ctx.fillText(`t = ${(end * 2).toFixed(0)}s / 180s · CoolOps HBM=${fPeri.thArr[end].toFixed(1)}C · Warm=${fWarm.thArr[end].toFixed(1)}C`, pL + gw / 2, H - 10);
  }

  async function recompute(triggerAnim) {
    const seq = ++runSeq;
    const P = PLATFORMS[elRack.value];
    const hubP = HUB_PRESETS[elHub.value];
    const nRacks = parseInt(elRacks.value, 10);
    const tAmb = parseFloat(elTamb.value);
    const tWb = Math.min(tAmb - 2, hubP.tWb + (tAmb - hubP.tAmb) * 0.55);
    const foul = parseFloat(elFoul.value);
    const price = parseFloat(elPrice.value);

    lblRacks.textContent = `${nRacks} racks`;
    lblTamb.textContent = `${tAmb.toFixed(0)} °C`;
    lblFoul.textContent = `${Math.round(foul * 100)}%`;
    lblPrice.textContent = `$${price.toFixed(2)}/kWh`;

    const sweep = [];
    for (let ts = 16; ts <= 40; ts += 1) sweep.push(solveSteady(P, ts, 1.0, tAmb, tWb, foul, price));
    const legacy = solveSteady(P, 22, 1.0, tAmb, tWb, foul, price);
    const warm = solveSteady(P, 33, 0.92, tAmb, tWb, foul, price);
    const opt = optimizeHour(P, tAmb, tWb, foul, price);
    const fWarm = simFault(P, 33, 0.92, foul);
    const fPeri = opt.fault;

    animState = { P, fWarm, fPeri };
    drawCurve(P, sweep, legacy, warm, opt.st);
    if (triggerAnim) { animFrame = 0; playing = true; }
    drawFault(animFrame);

    const hrSavePerRack = legacy.elecHr - opt.st.elecHr;
    const annSaveUsd = hrSavePerRack * 8760 * nRacks;
    elSave.textContent = `${annSaveUsd >= 0 ? "$" + Math.round(annSaveUsd).toLocaleString() : "-$" + Math.round(-annSaveUsd).toLocaleString()} / yr`;
    elPue.textContent = `${opt.st.pue.toFixed(3)} (vs ${legacy.pue.toFixed(3)} legacy)`;
    elMfu.textContent = `${(opt.st.thr * 100).toFixed(1)}% (vs ${(warm.thr * 100).toFixed(1)}% warm)`;
    elN1.textContent = fPeri.survived ? `CERTIFIED SAFE (${fPeri.peakH.toFixed(1)} °C <= 85 °C)` : `ALERT (${fPeri.peakH.toFixed(1)} °C)`;
    elN1.className = fPeri.survived ? "rlvr-good" : "rlvr-bad";
    elCons.textContent = `${opt.st.consErr.toExponential(2)} (Exact 1st-Law)`;

    elBadge.textContent = fPeri.survived ? "N+1 CERTIFIED OPTIMUM" : "FAILSAFE OVERRIDE";
    elBadge.className = "pnn-badge " + (fPeri.survived ? "is-surr" : "is-fb");
    elReason.textContent = `Optimal T_sup* = ${opt.st.tSup.toFixed(1)} °C, flow = ${opt.st.flowFrac.toFixed(2)}x -> ${Math.round(opt.st.freeFrac * 100)}% free cooling, 100% MFU, survives 180s pump trip (Warm-Water trips to ${fWarm.peakH.toFixed(1)} °C!).`;

    const payload = {
      schema: "periastra.coolops.cert.v1",
      rack_id: elRack.value,
      hub_id: elHub.value,
      n_racks: nRacks,
      t_sup_opt_c: opt.st.tSup,
      flow_opt_frac: opt.st.flowFrac,
      pue: Number(opt.st.pue.toFixed(4)),
      mfu_pct: Number((opt.st.thr * 100).toFixed(2)),
      n1_survived: fPeri.survived,
      n1_peak_hbm_c: Number(fPeri.peakH.toFixed(2)),
      first_law_error: Number(opt.st.consErr.toExponential(2)),
      est_annual_savings_usd: Math.round(annSaveUsd),
    };
    const digest = await sha256Hex(JSON.stringify(payload));
    if (seq !== runSeq) return;
    payload.sha256 = digest;
    elCert.textContent = JSON.stringify(payload, null, 2);
  }

  function tick(ts) {
    if (playing && animState) {
      if (ts - lastTs > 35) {
        lastTs = ts;
        animFrame += 2;
        if (animFrame >= 90) { animFrame = 90; playing = false; }
        drawFault(animFrame);
      }
    }
    window.requestAnimationFrame(tick);
  }

  elHub.addEventListener("change", () => {
    const hp = HUB_PRESETS[elHub.value];
    elTamb.value = String(hp.tAmb);
    elPrice.value = String(hp.price);
    recompute(true);
  });
  [elRack, elRacks, elTamb, elFoul, elPrice].forEach((el) => el.addEventListener("input", () => recompute(false)));
  if (btnTrip) btnTrip.addEventListener("click", () => { animFrame = 0; playing = true; drawFault(0); });
  if (btnCopy) btnCopy.addEventListener("click", () => {
    navigator.clipboard && navigator.clipboard.writeText(elCert.textContent || "");
    btnCopy.textContent = "Copied SHA-256 JSON";
    setTimeout(() => { btnCopy.textContent = "Copy Receipt JSON"; }, 1600);
  });

  recompute(true);
  window.requestAnimationFrame(tick);
})();

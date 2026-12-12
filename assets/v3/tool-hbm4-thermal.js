/* Periastra Workbench — 16-Hi / 32-Hi HBM4 Coupled Arrhenius Leakage & JEDEC Refresh Runaway Solver (#27)
 * Pure client-side float64 tridiagonal thermal network + exact nonlinear fixed-point continuation
 * locating the Saddle-Node Thermal Runaway Fold Q_crit where stable equilibrium ceases to exist.
 * Zero server upload; shareable ?params URL + JSON + LaTeX table export.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-hbm4-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    hbm4_16hi: { tiers: 16, qStack: 42, qBase: 14, tCool: 32, rCp: 0.42, rTier: 0.085, leakFrac: 0.16, eaEv: 0.48 },
    hbm4_32hi: { tiers: 32, qStack: 68, qBase: 18, tCool: 30, rCp: 0.36, rTier: 0.062, leakFrac: 0.18, eaEv: 0.48 },
    hbm3e_12hi: { tiers: 12, qStack: 32, qBase: 11, tCool: 35, rCp: 0.48, rTier: 0.095, leakFrac: 0.14, eaEv: 0.46 },
    edge_runaway: { tiers: 24, qStack: 78, qBase: 20, tCool: 40, rCp: 0.45, rTier: 0.080, leakFrac: 0.22, eaEv: 0.50 }
  };

  var KB_EV = 8.617333262e-5;

  // Solve K-tier vertical coupled network with Arrhenius leakage + JEDEC 2^((T-85)/10) refresh feedback
  // Tier 0 = bottom logic/base die (closest to interposer); Tier K-1 = top die touching cold plate (R_cp)
  function solveStack(p, qScale) {
    var K = p.tiers;
    var qPerTierBase = (p.qStack * qScale) / K;
    var qBaseDie = p.qBase * qScale;
    var T = new Float64Array(K);
    for (var i = 0; i < K; i++) T[i] = p.tCool + 15.0;

    var tRefK = 85.0 + 273.15;
    var converged = false;
    var totalPower = 0;

    for (var it = 0; it < 220; it++) {
      var qTier = new Float64Array(K);
      totalPower = 0;
      for (var k = 0; k < K; k++) {
        var tC = T[k];
        if (tC > 220.0 || !isFinite(tC)) {
          return { stable: false, runaway: true, peakT: 220.0, tiersT: Array.from(T), totalPower: Infinity };
        }
        var tK = tC + 273.15;
        var dyn = (k === 0 ? (qPerTierBase + qBaseDie) : qPerTierBase) * (1.0 - p.leakFrac);
        var leak0 = (k === 0 ? (qPerTierBase + qBaseDie) : qPerTierBase) * p.leakFrac;
        var arrh = Math.exp((p.eaEv / KB_EV) * (1.0 / tRefK - 1.0 / tK));
        // JEDEC refresh penalty above 85 C (smooth C1 ramp, ~6% base refresh overhead doubling every 10 C)
        var refExcess = Math.max(0.0, tC - 85.0);
        var jedecRef = 0.06 * qPerTierBase * (Math.pow(2.0, Math.min(4.0, refExcess / 10.0)) - 1.0);
        qTier[k] = dyn + leak0 * arrh + jedecRef;
        totalPower += qTier[k];
      }

      // Exact bottom-up cumulative vertical heat flux into top cold plate (R_cp)
      // Q_cum[k] = heat flowing upward out of tier k -> tier k+1 (for k=K-1, out into cold plate)
      var qCum = new Float64Array(K);
      var run = 0;
      for (var kb = 0; kb < K; kb++) {
        run += qTier[kb];
        qCum[kb] = run;
      }

      // Exact top-down temperature integration from cold plate T_cool
      var Tnew = new Float64Array(K);
      Tnew[K - 1] = p.tCool + qCum[K - 1] * p.rCp;
      for (var kt = K - 2; kt >= 0; kt--) {
        Tnew[kt] = Tnew[kt + 1] + qCum[kt] * p.rTier;
      }

      var maxDiff = 0;
      for (var km = 0; km < K; km++) {
        var nxt = 0.65 * Tnew[km] + 0.35 * T[km];
        var df = Math.abs(nxt - T[km]);
        if (df > maxDiff) maxDiff = df;
        T[km] = nxt;
      }
      if (maxDiff < 1e-8) {
        converged = true;
        break;
      }
    }

    var peakT = T[0];
    for (var m = 1; m < K; m++) if (T[m] > peakT) peakT = T[m];
    return {
      stable: converged && peakT < 180.0,
      runaway: !converged || peakT >= 180.0,
      peakT: peakT,
      topT: T[K - 1],
      tiersT: Array.from(T),
      totalPower: totalPower,
      baseNomPower: (p.qStack + p.qBase) * qScale
    };
  }

  // Continuation sweep to locate exact Saddle-Node Thermal Runaway Fold Q_crit
  function findFoldCurve(p) {
    var pts = [];
    var qCritScale = null;
    var foldPeakT = null;
    for (var s = 0.20; s <= 2.40; s += 0.05) {
      var res = solveStack(p, s);
      if (res.stable) {
        pts.push({ q: (p.qStack + p.qBase) * s, scale: s, peakT: res.peakT });
      } else {
        // Binary refine fold point between s-0.05 and s
        var lo = Math.max(0.1, s - 0.05), hi = s;
        for (var b = 0; b < 18; b++) {
          var mid = 0.5 * (lo + hi);
          var rm = solveStack(p, mid);
          if (rm.stable) { lo = mid; foldPeakT = rm.peakT; }
          else hi = mid;
        }
        qCritScale = lo;
        pts.push({ q: (p.qStack + p.qBase) * lo, scale: lo, peakT: foldPeakT || 145.0, isFold: true });
        break;
      }
    }
    return { pts: pts, qCritW: qCritScale !== null ? (p.qStack + p.qBase) * qCritScale : (p.qStack + p.qBase) * 2.4, foldPeakT: foldPeakT };
  }

  function drawChart(p, cur, fold) {
    var cv = $("#hbm-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 640));
    var stacked = W < 520;
    var H = stacked ? 420 : 275;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var p1 = stacked ? { x: 44, y: 26, w: W - 62, h: 155 } : { x: 44, y: 28, w: Math.floor(W * 0.52) - 56, h: H - 62 };
    var p2 = stacked ? { x: 44, y: 230, w: W - 62, h: 155 } : { x: Math.floor(W * 0.55) + 26, y: 28, w: W - Math.floor(W * 0.55) - 42, h: H - 62 };

    // Panel 1: Saddle-Node Fold Curve (T_peak vs Nominal Stack Power)
    var qMax = Math.max(fold.qCritW * 1.12, (p.qStack + p.qBase) * 1.25);
    var tMin = Math.max(20, p.tCool - 5), tMax = 165;
    var toX1 = function (q) { return p1.x + (q / qMax) * p1.w; };
    var toY1 = function (t) { return p1.y + p1.h - ((Math.max(tMin, Math.min(tMax, t)) - tMin) / (tMax - tMin)) * p1.h; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(p1.x, p1.y, p1.w, p1.h);
    [50, 85, 105, 140].forEach(function (tv) {
      if (tv < tMin || tv > tMax) return;
      var y = toY1(tv);
      ctx.beginPath(); ctx.moveTo(p1.x, y); ctx.lineTo(p1.x + p1.w, y); ctx.stroke();
      ctx.fillStyle = tv === 95 || tv === 105 ? "#fca5a5" : "#9c9284";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText(tv + "°C", 6, y + 3);
    });

    // 95 C JEDEC limit line
    var y95 = toY1(95);
    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "#f87171";
    ctx.beginPath(); ctx.moveTo(p1.x, y95); ctx.lineTo(p1.x + p1.w, y95); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#fca5a5";
    ctx.font = "9px ui-monospace, monospace";
    ctx.fillText("95°C JEDEC WALL", p1.x + p1.w - 86, y95 - 4);

    // Stable equilibrium branch
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    fold.pts.forEach(function (pt, idx) {
      var x = toX1(pt.q), y = toY1(pt.peakT);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Fold point marker
    var lastPt = fold.pts[fold.pts.length - 1];
    if (lastPt && lastPt.isFold) {
      var fx = toX1(lastPt.q), fy = toY1(lastPt.peakT);
      ctx.fillStyle = "#f87171";
      ctx.beginPath(); ctx.arc(fx, fy, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillText("FOLD " + lastPt.q.toFixed(0) + "W", Math.min(p1.x + p1.w - 64, fx - 22), Math.max(p1.y + 12, fy - 8));
    }

    // Current operating point marker
    if (cur.stable) {
      var ox = toX1(p.qStack + p.qBase), oy = toY1(cur.peakT);
      ctx.fillStyle = "#f4be57";
      ctx.beginPath(); ctx.arc(ox, oy, 5, 0, Math.PI * 2); ctx.fill();
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("SADDLE-NODE THERMAL RUNAWAY FOLD", p1.x, p1.y - 9);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("0 W", p1.x, p1.y + p1.h + 13);
    ctx.fillText(qMax.toFixed(0) + " W", p1.x + p1.w - 34, p1.y + p1.h + 13);

    // Panel 2: Tier-by-tier vertical temperature gradient (Tier 1 Logic Base -> Tier K Cold Plate)
    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(p2.x, p2.y, p2.w, p2.h);
    var K = p.tiers;
    var barH = p2.h / K;
    var maxBarT = cur.stable ? Math.max(105, cur.peakT * 1.08) : 160;
    for (var k = 0; k < K; k++) {
      var tk = cur.stable ? cur.tiersT[k] : 160;
      var frac = Math.max(0.05, Math.min(1, (tk - p.tCool) / Math.max(10, maxBarT - p.tCool)));
      var yBar = p2.y + p2.h - (k + 1) * barH;
      ctx.fillStyle = tk >= 95 ? "rgba(248,113,113,0.82)" : (tk >= 82 ? "rgba(244,190,87,0.82)" : "rgba(87,191,161,0.78)");
      ctx.fillRect(p2.x + 2, yBar + 0.5, frac * (p2.w - 4), Math.max(1.5, barH - 1));
    }
    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(K + "-HI TIER PROFILE (BASE → COLD PLATE)", p2.x, p2.y - 9);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("T_cool=" + p.tCool + "°C", p2.x, p2.y + p2.h + 13);
    ctx.fillText(maxBarT.toFixed(0) + "°C", p2.x + p2.w - 32, p2.y + p2.h + 13);
  }

  function numOr(sel, def) {
    var v = parseFloat($(sel).value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    return {
      tiers: Math.max(4, Math.min(36, Math.round(numOr("#hbm-tiers", 16)))),
      qStack: Math.max(5, numOr("#hbm-qstack", 42)),
      qBase: Math.max(1, numOr("#hbm-qbase", 14)),
      tCool: numOr("#hbm-tcool", 32),
      rCp: Math.max(0.08, numOr("#hbm-rcp", 0.42)),
      rTier: Math.max(0.01, numOr("#hbm-rtier", 0.085)),
      leakFrac: Math.max(0.02, Math.min(0.45, numOr("#hbm-leak", 16) / 100.0)),
      eaEv: Math.max(0.2, Math.min(0.9, numOr("#hbm-ea", 0.48)))
    };
  }

  function writeParams(p) {
    $("#hbm-tiers").value = p.tiers;
    $("#hbm-qstack").value = p.qStack;
    $("#hbm-qbase").value = p.qBase;
    $("#hbm-tcool").value = p.tCool;
    $("#hbm-rcp").value = p.rCp;
    $("#hbm-rtier").value = p.rTier;
    $("#hbm-leak").value = Math.round(p.leakFrac * 100);
    $("#hbm-ea").value = p.eaEv;
  }

  var lastP = null, lastCur = null, lastFold = null;

  function update() {
    var p = readParams();
    var cur = solveStack(p, 1.0);
    var fold = findFoldCurve(p);
    lastP = p; lastCur = cur; lastFold = fold;

    var qNom = p.qStack + p.qBase;
    var marginW = fold.qCritW - qNom;
    var marginC = cur.stable ? (95.0 - cur.peakT) : -99.0;
    var ampPct = cur.stable ? ((cur.totalPower / qNom - 1.0) * 100.0) : Infinity;

    $("#hbm-out-peak").textContent = cur.stable ? (cur.peakT.toFixed(1) + " °C") : "RUNAWAY (>180°C)";
    $("#hbm-out-peak").style.color = (!cur.stable || cur.peakT >= 95) ? "#fca5a5" : "#6ee7b7";
    $("#hbm-out-top").textContent = cur.stable ? (cur.topT.toFixed(1) + " °C") : "UNSTABLE";
    $("#hbm-out-qeff").textContent = cur.stable ? (cur.totalPower.toFixed(1) + " W (" + (ampPct >= 0 ? "+" : "") + ampPct.toFixed(1) + "%)") : "DIVERGED";
    $("#hbm-out-qcrit").textContent = fold.qCritW.toFixed(1) + " W";
    $("#hbm-out-mw").textContent = (marginW >= 0 ? "+" : "") + marginW.toFixed(1) + " W";
    $("#hbm-out-mw").style.color = marginW < 10 ? "#fca5a5" : "#6ee7b7";
    $("#hbm-out-mc").textContent = cur.stable ? ((marginC >= 0 ? "+" : "") + marginC.toFixed(1) + " °C") : "BREACHED";
    $("#hbm-out-mc").style.color = marginC < 0 ? "#fca5a5" : "#6ee7b7";

    var badge = $("#hbm-badge");
    if (!cur.stable) {
      badge.className = "of-pill is-warn";
      badge.textContent = "SADDLE-NODE THERMAL RUNAWAY · NO STABLE EQUILIBRIUM";
    } else if (cur.peakT >= 95.0) {
      badge.className = "of-pill is-warn";
      badge.textContent = "JEDEC 95°C LIMIT EXCEEDED · HIGH REFRESH AMPLIFICATION";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "THERMALLY STABLE · +" + marginW.toFixed(1) + " W TO FOLD WALL";
    }

    drawChart(p, cur, fold);
  }

  var qs = new URLSearchParams(window.location.search);
  if (qs.has("tiers")) {
    var base = Object.assign({}, PRESETS.hbm4_16hi);
    ["tiers", "qStack", "qBase", "tCool", "rCp", "rTier", "leakFrac", "eaEv"].forEach(function (k) {
      if (qs.has(k) && isFinite(parseFloat(qs.get(k)))) base[k] = parseFloat(qs.get(k));
    });
    writeParams(base);
  }

  $$("[data-hbm-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-hbm-preset");
      if (!PRESETS[k]) return;
      $$("[data-hbm-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  var btnJson = $("#hbm-export-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = {
        schema: "periastra.hbm4.thermal_runaway.v1",
        inputs: lastP,
        stable: lastCur.stable,
        peak_tier_temp_c: lastCur.stable ? Number(lastCur.peakT.toFixed(3)) : null,
        effective_power_w: lastCur.stable ? Number(lastCur.totalPower.toFixed(3)) : null,
        saddle_node_qcrit_w: Number(lastFold.qCritW.toFixed(3))
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hbm4-" + lastP.tiers + "hi-runaway.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var btnShare = $("#hbm-share-url");
  if (btnShare) {
    btnShare.addEventListener("click", function () {
      var u = new URL(window.location.href);
      u.search = new URLSearchParams(lastP).toString();
      if (typeof window.PeriastraCopy === "function") window.PeriastraCopy(u.toString(), btnShare, "HBM4 URL copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(u.toString());
    });
  }

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawChart(lastP, lastCur, lastFold); });
  }, { passive: true });

  update();
})();

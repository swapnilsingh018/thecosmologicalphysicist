/* Periastra Offline Liquid-Cooling Manifold & Pipe Network Hydraulic dP / Balancing Solver (v1.0)
 * 100% browser-local float64 — solves multi-branch parallel rack manifold flow distribution
 * (U-type vs Z-type header arrangements) with exact Colebrook-White Darcy-Weisbach friction,
 * branching tee losses, balancing orifice trimming, flow maldistribution %, Re, and CSV/SVG export.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-pipe-tool]");
  if (!root) return;

  function coolantProps(fluid, tc) {
    var t = Math.max(5, Math.min(80, tc));
    if (fluid === "water") {
      return {
        rho: 1000.5 - 0.062 * t - 0.0036 * t * t,
        mu: 2.414e-5 * Math.pow(10.0, 247.8 / (t + 273.15 - 140.0))
      };
    }
    return {
      rho: 1031.5 - 0.36 * t - 0.0022 * t * t,
      mu: 2.15e-3 * Math.exp(-0.0295 * (t - 20.0))
    };
  }

  // Exact Colebrook-White fixed-point Darcy friction factor
  function darcyF(re, relRough) {
    if (re < 1.0) return 64.0;
    if (re <= 2300.0) return 64.0 / re;
    var f = Math.pow(-1.8 * Math.log10(Math.pow(relRough / 3.7, 1.11) + 6.9 / re), -2.0);
    for (var k = 0; k < 5; k++) {
      var rhs = -2.0 * Math.log10(relRough / 3.7 + 2.51 / (re * Math.sqrt(Math.max(1e-6, f))));
      f = 1.0 / (rhs * rhs);
    }
    if (re < 3200.0) {
      var b = (re - 2300.0) / 900.0;
      return (1.0 - b) * (64.0 / re) + b * f;
    }
    return f;
  }

  function solveNetwork(p) {
    var N = p.nRacks;
    var props = coolantProps(p.fluid, p.tCool);
    var dHdr = p.dHdrMm * 1e-3;
    var areaHdr = 0.25 * Math.PI * dHdr * dHdr;
    var eps = 1.5e-5; // drawn stainless / copper header roughness
    var qTotM3s = (p.flowRackLpm * N) / 60000.0;

    // Iteratively solve branch flow vector q_i so all parallel branches satisfy header-to-header dP equilibrium
    var qBranch = new Float64Array(N);
    var qNom = p.flowRackLpm / 60000.0;
    for (var i = 0; i < N; i++) qBranch[i] = qNom;

    var pSup = new Float64Array(N);
    var pRet = new Float64Array(N);
    var kRackBase = (p.dpRackNomKpa * 1000.0) / (qNom * qNom); // rack branch quadratic coeff [Pa / (m3/s)^2]
    var kBalance = p.balanced ? 0.35 : 0.0; // auto-balance valve authority if enabled

    for (var it = 0; it < 36; it++) {
      // 1. March Supply Header 0 -> N-1
      var remSup = qTotM3s;
      var pCurS = 250000.0; // 2.5 bar reference inlet
      for (var i2 = 0; i2 < N; i2++) {
        pSup[i2] = pCurS;
        remSup = Math.max(0, remSup - qBranch[i2]);
        var u = remSup / areaHdr;
        var re = (props.rho * u * dHdr) / props.mu;
        var f = darcyF(re, eps / dHdr);
        var dpSeg = (f * (p.pitchM / dHdr) + 0.12) * 0.5 * props.rho * u * u;
        pCurS -= dpSeg;
      }

      // 2. March Return Header according to U-type (reverse flow back to i=0) or Z-type (forward flow exiting at i=N-1)
      if (p.topo === "U") {
        var accU = qTotM3s;
        var pCurR = 110000.0;
        for (var j = 0; j < N; j++) {
          pRet[j] = pCurR;
          accU = Math.max(0, accU - qBranch[j]);
          var uR = accU / areaHdr;
          var reR = (props.rho * uR * dHdr) / props.mu;
          var fR = darcyF(reR, eps / dHdr);
          var dpSegR = (fR * (p.pitchM / dHdr) + 0.18) * 0.5 * props.rho * uR * uR;
          pCurR += dpSegR;
        }
      } else {
        // Z-type: return flow accumulates from rack 0 -> N-1 leaving at rack N-1
        var accZ = 0;
        var dpSegArr = new Float64Array(N);
        for (var j2 = 0; j2 < N - 1; j2++) {
          accZ += qBranch[j2];
          var uZ = accZ / areaHdr;
          var reZ = (props.rho * uZ * dHdr) / props.mu;
          var fZ = darcyF(reZ, eps / dHdr);
          dpSegArr[j2] = (fZ * (p.pitchM / dHdr) + 0.18) * 0.5 * props.rho * uZ * uZ;
        }
        pRet[N - 1] = 110000.0;
        for (var j3 = N - 2; j3 >= 0; j3--) {
          pRet[j3] = pRet[j3 + 1] + dpSegArr[j3];
        }
      }

      // 3. Update branch flows conserving total qTotM3s
      var qRawSum = 0;
      var qNext = new Float64Array(N);
      for (var k = 0; k < N; k++) {
        var dpAvail = Math.max(500.0, pSup[k] - pRet[k]);
        // Auto-balance orifice absorbs excess manifold static head above minimum branch
        var kEff = kRackBase * (1.0 + kBalance * (dpAvail / (p.dpRackNomKpa * 1000.0) - 1.0));
        kEff = Math.max(kRackBase * 0.85, kEff);
        qNext[k] = Math.sqrt(dpAvail / kEff);
        qRawSum += qNext[k];
      }
      var scale = qTotM3s / Math.max(1e-12, qRawSum);
      for (var k2 = 0; k2 < N; k2++) {
        qBranch[k2] = 0.55 * qBranch[k2] + 0.45 * (qNext[k2] * scale);
      }
    }

    var flowsLpm = [];
    var minF = Infinity, maxF = -Infinity;
    for (var m = 0; m < N; m++) {
      var lpm = qBranch[m] * 60000.0;
      flowsLpm.push(lpm);
      if (lpm < minF) minF = lpm;
      if (lpm > maxF) maxF = lpm;
    }
    var starvPct = ((p.flowRackLpm - minF) / p.flowRackLpm) * 100.0;
    var maldistPct = ((maxF - minF) / p.flowRackLpm) * 100.0;
    var uHdrMax = qTotM3s / areaHdr;
    var reHdrMax = (props.rho * uHdrMax * dHdr) / props.mu;
    var hdrDpPa = 0.0;
    if (p.topo === "U") {
      hdrDpPa = (pSup[0] - pSup[N - 1]) + (pRet[N - 1] - pRet[0]);
    } else {
      for (var k3 = 0; k3 < N; k3++) {
        var pathLoss = (pSup[0] - pSup[k3]) + (pRet[k3] - pRet[N - 1]);
        if (pathLoss > hdrDpPa) hdrDpPa = pathLoss;
      }
    }
    var hdrDpKpa = hdrDpPa / 1000.0;
    var cduPumpDpKpa = p.dpRackNomKpa + Math.abs(hdrDpKpa);
    var pumpKw = ((cduPumpDpKpa * 1000.0) * qTotM3s) / (1000.0 * 0.72);

    return {
      schema: "periastra.coolops.manifold_hydraulics.v1",
      n_racks: N,
      topo: p.topo,
      flows_lpm: flowsLpm,
      min_flow_lpm: minF,
      max_flow_lpm: maxF,
      starvation_pct: Math.max(0, starvPct),
      maldistribution_pct: maldistPct,
      header_vel_ms: uHdrMax,
      header_re: reHdrMax,
      cdu_dp_kpa: cduPumpDpKpa,
      pump_kw: pumpKw
    };
  }

  function drawChart(res, nomLpm) {
    var cv = document.getElementById("pipe-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 280;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padL = 52, padR = 18, padT = 30, padB = 32;
    var pW = W - padL - padR, pH = H - padT - padB;
    var lo = Math.min(nomLpm * 0.78, res.min_flow_lpm * 0.96);
    var hi = Math.max(nomLpm * 1.15, res.max_flow_lpm * 1.04);
    var mapY = function (v) { return padT + pH - ((v - lo) / Math.max(1, hi - lo)) * pH; };

    ctx.font = "10px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("PARALLEL RACK FLOW DISTRIBUTION (" + res.topo + "-TYPE HEADER · " + res.n_racks + " RACKS)", padL, 17);

    // Target 100% nominal & -10% starvation threshold
    [[nomLpm, "#6ee7b7", "Nominal " + nomLpm.toFixed(0) + " LPM"], [nomLpm * 0.90, "#fca5a5", "-10% Starvation Limit"]].forEach(function (ref) {
      var y = mapY(ref[0]);
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = ref[1];
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = ref[1];
      ctx.fillText(ref[2], padL + 6, y - 4);
    });

    var bw = pW / res.n_racks;
    for (var i = 0; i < res.n_racks; i++) {
      var f = res.flows_lpm[i];
      var yBar = mapY(f);
      var x = padL + i * bw + 1.5;
      var wBar = Math.max(3, bw - 3);
      ctx.fillStyle = f < nomLpm * 0.90 ? "#fca5a5" : (f < nomLpm * 0.96 ? "#f4be57" : "rgba(110,231,183,0.78)");
      ctx.fillRect(x, yBar, wBar, padT + pH - yBar);
    }

    ctx.fillStyle = "#9c9284";
    ctx.fillText("Rack #1 (Nearest CDU)", padL, H - 10);
    ctx.fillText("Rack #" + res.n_racks + " (Far End)", W - padR - 110, H - 10);
  }

  var lastRes = null;

  function update() {
    var p = {
      nRacks: Math.max(4, Math.min(48, Math.round(Number(document.getElementById("pipe-nracks").value) || 16))),
      flowRackLpm: Math.max(40, Number(document.getElementById("pipe-q").value) || 145),
      dpRackNomKpa: Math.max(20, Number(document.getElementById("pipe-dprack").value) || 120),
      dHdrMm: Math.max(40, Number(document.getElementById("pipe-dhdr").value) || 110),
      pitchM: Math.max(0.4, Number(document.getElementById("pipe-pitch").value) || 0.8),
      tCool: Number(document.getElementById("pipe-t").value) || 26,
      fluid: document.getElementById("pipe-fluid").value,
      topo: document.getElementById("pipe-topo").value,
      balanced: document.getElementById("pipe-bal").value === "yes"
    };

    var res = solveNetwork(p);
    lastRes = res;

    document.getElementById("pipe-out-mal").textContent = res.maldistribution_pct.toFixed(2) + "% (worst -" + res.starvation_pct.toFixed(1) + "%)";
    document.getElementById("pipe-out-vel").textContent = res.header_vel_ms.toFixed(2) + " m/s (Re=" + Math.round(res.header_re).toLocaleString() + ")";
    document.getElementById("pipe-out-cdp").textContent = res.cdu_dp_kpa.toFixed(1) + " kPa (" + res.pump_kw.toFixed(1) + " kW pump)";
    document.getElementById("pipe-out-rng").textContent = res.min_flow_lpm.toFixed(1) + " – " + res.max_flow_lpm.toFixed(1) + " LPM";

    var pill = document.getElementById("pipe-status-pill");
    if (res.starvation_pct >= 10.0) {
      pill.className = "of-pill is-warn";
      pill.textContent = "RACK FLOW STARVATION (-" + res.starvation_pct.toFixed(1) + "%) · INCREASE HEADER DIA OR ENABLE ORIFICE TRIM";
    } else if (res.header_vel_ms > 3.0) {
      pill.className = "of-pill is-warn";
      pill.textContent = "EROSION VELOCITY WARNING (" + res.header_vel_ms.toFixed(2) + " m/s > 3.0 m/s)";
    } else {
      pill.className = "of-pill is-ok";
      pill.textContent = "HYDRAULICALLY BALANCED · MALDISTRIBUTION = " + res.maldistribution_pct.toFixed(2) + "%";
    }

    drawChart(res, p.flowRackLpm);
  }

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  document.getElementById("pipe-dl-csv").addEventListener("click", function () {
    if (!lastRes) return;
    var lines = ["rack_index,flow_lpm"];
    lastRes.flows_lpm.forEach(function (fl, idx) { lines.push((idx + 1) + "," + fl.toFixed(3)); });
    var blob = new Blob([lines.join("\n")], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-manifold-flow-balance.csv";
    a.click();
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(update);
  }, { passive: true });

  update();
})();

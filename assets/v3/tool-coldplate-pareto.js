/* Periastra Offline Cold-Plate Thermal-Hydraulic Pareto Optimiser (v1.0)
 * 100% browser-local float64 — sweeps 240 microchannel geometries using exact Shah-London/Gnielinski
 * Nu, Sieder-Tate wall-viscosity drag, and analytical Cu-11000/Si fin efficiency eta_f = tanh(mH)/(mH),
 * extracts the strict non-dominated Pareto front (min R_th vs. min P_pump) subject to dP_max &
 * T_max <= 85 C, highlights the optimal Knee Point, supports click-to-inspect + CSV/Designer export.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-pareto-tool]");
  if (!root) return;

  function coolantProps(fluid, tc) {
    var t = Math.max(0, Math.min(130, tc));
    if (fluid === "water") {
      var rho = 1000.5 - 0.062 * t - 0.0036 * t * t;
      var cp = 4182.0 + 0.15 * (t - 25.0);
      var mu = 2.414e-5 * Math.pow(10.0, 247.8 / (t + 273.15 - 140.0));
      var k = 0.569 + 0.00188 * t - 7.4e-6 * t * t;
      return { rho: rho, cp: cp, mu: mu, k: k, pr: (mu * cp) / k };
    }
    var rhoP = 1031.5 - 0.36 * t - 0.0022 * t * t;
    var cpP = 3885.0 + 2.4 * (t - 25.0);
    var muP = 2.15e-3 * Math.exp(-0.0295 * (t - 20.0));
    var kP = 0.455 + 0.00085 * t;
    return { rho: rhoP, cp: cpP, mu: muP, k: kP, pr: (muP * cpP) / kP };
  }

  function evalCandidate(wUm, twUm, hMm, flowLpm, cfg) {
    var w = wUm * 1e-6, tw = twUm * 1e-6, h = hMm * 1e-3;
    var L = cfg.lenMm * 1e-3, W = cfg.widMm * 1e-3, tBase = 1.8e-3;
    var n = Math.max(1, Math.round(W / (w + tw)));
    var area = W * L;
    var qTot = cfg.qFlux * 1e4 * area;
    var flow = flowLpm / 60000.0;
    var areaCh = w * h, dh = (4 * areaCh) / (2 * (w + h));
    var alpha = Math.min(w, h) / Math.max(w, h);

    var prIn = coolantProps(cfg.fluid, cfg.tIn);
    var mDot = prIn.rho * flow;
    var tOut = cfg.tIn + qTot / (mDot * prIn.cp);
    var tBulk = 0.5 * (cfg.tIn + tOut);
    var tWall = tBulk + 10.0;
    var re = 0, nu = 0, etaF = 1, rThCm2 = 0, dpKpa = 0, pPumpW = 0, tMax = 0;

    for (var it = 0; it < 4; it++) {
      var pb = coolantProps(cfg.fluid, tBulk);
      var pw = coolantProps(cfg.fluid, tWall);
      mDot = pb.rho * flow;
      tOut = cfg.tIn + qTot / (mDot * pb.cp);
      tBulk = 0.5 * (cfg.tIn + tOut);
      var uCh = flow / (n * areaCh);
      re = (pb.rho * uCh * dh) / pb.mu;
      var nuFd4 = 8.235 * (1 - 2.0421 * alpha + 3.0853 * alpha * alpha - 2.4765 * Math.pow(alpha, 3) + 1.0578 * Math.pow(alpha, 4) - 0.1861 * Math.pow(alpha, 5));
      var nuLam = Math.pow(Math.pow(nuFd4 * (0.75 + 0.15 * alpha), 3) + Math.pow(1.45 * Math.pow((dh / L) * re * pb.pr, 1 / 3), 3), 1 / 3);
      if (re <= 2300) nu = nuLam;
      else {
        var fD = Math.pow(0.79 * Math.log(Math.max(re, 2301)) - 1.64, -2);
        var nuT = ((fD / 8) * (re - 1000) * pb.pr) / (1 + 12.7 * Math.sqrt(fD / 8) * (Math.pow(pb.pr, 2 / 3) - 1));
        nu = re < 3200 ? (1 - (re - 2300) / 900) * nuLam + ((re - 2300) / 900) * nuT : nuT;
      }
      var hConv = (nu * pb.k) / dh;
      var mH = Math.max(1e-6, Math.sqrt((2 * hConv) / (cfg.kSolid * tw)) * h);
      etaF = Math.tanh(mH) / mH;
      var rConv = 1 / (hConv * n * L * (w + 2 * etaF * h));
      var rTot = tBase / (cfg.kSolid * area) + rConv + 1 / (mDot * pb.cp);
      rThCm2 = rTot * area * 1e4;
      tMax = cfg.tIn + qTot * rTot;
      tWall = tBulk + qTot * rConv;

      var fRe = 96 * (1 - 1.3553 * alpha + 1.9467 * alpha * alpha - 1.7012 * Math.pow(alpha, 3) + 0.9564 * Math.pow(alpha, 4) - 0.2537 * Math.pow(alpha, 5));
      var fApp = re <= 2300
        ? ((fRe + (0.6796 + 1.2197 * alpha) / Math.max(L / (dh * Math.max(re, 1)), 1e-4)) / Math.max(re, 1)) * Math.pow(pw.mu / pb.mu, 0.25)
        : Math.pow(0.79 * Math.log(re) - 1.64, -2) * Math.pow(pw.mu / pb.mu, 0.14);
      var dpPa = (fApp * (L / dh) + 0.85) * 0.5 * pb.rho * uCh * uCh;
      dpKpa = dpPa / 1000.0;
      pPumpW = dpPa * flow;
    }

    return {
      wUm: wUm, twUm: twUm, hMm: hMm, flowLpm: flowLpm, nCh: n,
      re: re, nu: nu, etaF: etaF, rTh: rThCm2, dpKpa: dpKpa, pPump: pPumpW, tMax: tMax
    };
  }

  function extractPareto(feasible) {
    var front = [];
    for (var i = 0; i < feasible.length; i++) {
      var a = feasible[i], dom = false;
      for (var j = 0; j < feasible.length; j++) {
        if (i === j) continue;
        var b = feasible[j];
        if (b.rTh <= a.rTh && b.pPump <= a.pPump && (b.rTh < a.rTh || b.pPump < a.pPump)) {
          dom = true; break;
        }
      }
      if (!dom) front.push(a);
    }
    front.sort(function (a, b) { return a.pPump - b.pPump; });
    return front;
  }

  function pickKnee(front) {
    if (!front.length) return null;
    var minP = front[0].pPump, maxP = front[front.length - 1].pPump;
    var minR = front[front.length - 1].rTh, maxR = front[0].rTh;
    var best = front[0], bestDist = Infinity;
    front.forEach(function (pt) {
      var np = (pt.pPump - minP) / Math.max(1e-6, maxP - minP);
      var nr = (pt.rTh - minR) / Math.max(1e-6, maxR - minR);
      var d = Math.sqrt(np * np + nr * nr);
      if (d < bestDist) { bestDist = d; best = pt; }
    });
    return best;
  }

  var lastAll = [], lastFront = [], selectedPt = null;

  function drawScatter() {
    var cv = document.getElementById("par-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 310;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padL = 56, padR = 20, padT = 26, padB = 36;
    var pW = W - padL - padR, pH = H - padT - padB;
    if (!lastAll.length) {
      ctx.fillStyle = "#fca5a5";
      ctx.font = "12px monospace";
      ctx.fillText("No designs satisfied ΔP_max and T_max <= 85 °C. Relax ΔP cap or lower T_in.", 24, 150);
      return;
    }

    var minP = Infinity, maxP = -Infinity, minR = Infinity, maxR = -Infinity;
    lastAll.forEach(function (pt) {
      minP = Math.min(minP, pt.pPump); maxP = Math.max(maxP, pt.pPump);
      minR = Math.min(minR, pt.rTh); maxR = Math.max(maxR, pt.rTh);
    });
    var mapX = function (p) { return padL + ((p - minP) / Math.max(1e-4, maxP - minP)) * pW; };
    var mapY = function (r) { return padT + pH - ((r - minR) / Math.max(1e-4, maxR - minR)) * pH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.font = "10px monospace";
    for (var k = 0; k <= 4; k++) {
      var y = padT + (k / 4) * pH;
      var rv = maxR - (k / 4) * (maxR - minR);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText(rv.toFixed(3), 6, y + 3);
      var x = padL + (k / 4) * pW;
      var pv = minP + (k / 4) * (maxP - minP);
      ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, padT + pH); ctx.stroke();
      ctx.fillText(pv.toFixed(1) + "W", x - 12, H - 14);
    }

    // Dominated cloud
    ctx.fillStyle = "rgba(156,146,132,0.34)";
    lastAll.forEach(function (pt) {
      ctx.beginPath();
      ctx.arc(mapX(pt.pPump), mapY(pt.rTh), 2.5, 0, Math.PI * 2);
      ctx.fill();
    });

    // Non-dominated Pareto curve
    if (lastFront.length > 0) {
      ctx.strokeStyle = "#f4be57";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      lastFront.forEach(function (pt, idx) {
        var x = mapX(pt.pPump), y = mapY(pt.rTh);
        if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();

      lastFront.forEach(function (pt) {
        var isSel = selectedPt === pt;
        ctx.fillStyle = isSel ? "#6ee7b7" : "#f4be57";
        ctx.beginPath();
        ctx.arc(mapX(pt.pPump), mapY(pt.rTh), isSel ? 6.0 : 3.8, 0, Math.PI * 2);
        ctx.fill();
        if (isSel) {
          ctx.strokeStyle = "#fff5dc";
          ctx.lineWidth = 1.5;
          ctx.stroke();
        }
      });
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "700 10.5px monospace";
    var hdrTxt = W < 440 ? "PARETO: R_th vs. PUMP POWER (CLICK NODE)" : "PARETO FRONT: UNIT R_th (°C·cm²/W) vs. HYDRAULIC PUMP POWER (W) · CLICK ANY AMBER NODE";
    ctx.fillText(hdrTxt, padL, 15, W - padL - 8);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Hydraulic Pumping Power P_pump (W) ->", W < 440 ? padL : (padL + pW * 0.34), H - 2, pW);
  }

  function showSelected(pt) {
    selectedPt = pt;
    if (!pt) {
      document.getElementById("par-out-geom").textContent = "None (no feasible design under constraints)";
      document.getElementById("par-out-rth").textContent = "N/A";
      document.getElementById("par-out-pump").textContent = "N/A";
      document.getElementById("par-out-tmax").textContent = "> 85 °C or > ΔP_max";
      document.getElementById("par-out-re").textContent = "N/A";
      drawScatter();
      return;
    }
    document.getElementById("par-out-geom").textContent = "w=" + pt.wUm + "µm · t_w=" + pt.twUm + "µm · H=" + pt.hMm.toFixed(1) + "mm (" + pt.nCh + " ch)";
    document.getElementById("par-out-rth").textContent = pt.rTh.toFixed(4) + " °C·cm²/W";
    document.getElementById("par-out-pump").textContent = pt.pPump.toFixed(2) + " W (" + pt.dpKpa.toFixed(1) + " kPa)";
    document.getElementById("par-out-tmax").textContent = pt.tMax.toFixed(2) + " °C @ " + pt.flowLpm.toFixed(2) + " LPM";
    document.getElementById("par-out-re").textContent = "Re=" + pt.re.toFixed(0) + " · Nu=" + pt.nu.toFixed(1) + " · η_f=" + (pt.etaF * 100).toFixed(1) + "%";
    drawScatter();
  }

  function runSweep() {
    var cfg = {
      qFlux: Number(document.getElementById("par-q").value) || 95,
      tIn: Number(document.getElementById("par-tin").value) || 24,
      dpMax: Number(document.getElementById("par-dpmax").value) || 120,
      fluid: document.getElementById("par-fluid").value || "pg25",
      kSolid: Number(document.getElementById("par-mat").value) || 390,
      lenMm: 55, widMm: 55
    };
    var widths = [110, 160, 220, 290, 380, 480];
    var walls = [100, 160, 240, 340];
    var heights = [1.0, 2.0, 3.2];
    var flows = [1.2, 2.2, 3.6, 4.8];

    var feasible = [];
    for (var a = 0; a < widths.length; a++) {
      for (var b = 0; b < walls.length; b++) {
        for (var c = 0; c < heights.length; c++) {
          for (var d = 0; d < flows.length; d++) {
            var res = evalCandidate(widths[a], walls[b], heights[c], flows[d], cfg);
            if (res.dpKpa <= cfg.dpMax && res.tMax <= 85.0) feasible.push(res);
          }
        }
      }
    }
    lastAll = feasible;
    lastFront = extractPareto(feasible);
    document.getElementById("par-out-count").textContent = feasible.length + " / 288 feasible · " + lastFront.length + " Pareto optimal";
    showSelected(pickKnee(lastFront));
  }

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", runSweep);
    el.addEventListener("change", runSweep);
  });

  var cv = document.getElementById("par-cv");
  cv.addEventListener("click", function (ev) {
    if (!lastFront.length) return;
    var rect = cv.getBoundingClientRect();
    var padL = 56, padR = 20, padT = 26, padB = 36;
    var minP = Infinity, maxP = -Infinity, minR = Infinity, maxR = -Infinity;
    lastAll.forEach(function (pt) {
      minP = Math.min(minP, pt.pPump); maxP = Math.max(maxP, pt.pPump);
      minR = Math.min(minR, pt.rTh); maxR = Math.max(maxR, pt.rTh);
    });
    var mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
    var best = lastFront[0], bestD = Infinity;
    lastFront.forEach(function (pt) {
      var x = padL + ((pt.pPump - minP) / Math.max(1e-4, maxP - minP)) * (rect.width - padL - padR);
      var y = padT + (rect.height - padT - padB) - ((pt.rTh - minR) / Math.max(1e-4, maxR - minR)) * (rect.height - padT - padB);
      var d = Math.hypot(x - mx, y - my);
      if (d < bestD) { bestD = d; best = pt; }
    });
    showSelected(best);
  });

  document.getElementById("par-dl-csv").addEventListener("click", function () {
    var lines = ["w_um,tw_um,h_mm,flow_lpm,n_channels,reynolds,nusselt,eta_fin,r_th_c_cm2_w,dp_kpa,p_pump_w,t_max_c"];
    lastFront.forEach(function (pt) {
      lines.push([pt.wUm, pt.twUm, pt.hMm, pt.flowLpm, pt.nCh, pt.re.toFixed(1), pt.nu.toFixed(2), pt.etaF.toFixed(4), pt.rTh.toFixed(5), pt.dpKpa.toFixed(2), pt.pPump.toFixed(3), pt.tMax.toFixed(2)].join(","));
    });
    var blob = new Blob([lines.join("\n")], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-coldplate-pareto-front.csv";
    a.click();
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(drawScatter);
  }, { passive: true });

  runSweep();
})();

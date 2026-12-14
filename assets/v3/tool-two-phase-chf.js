/* Periastra Workbench — Two-Phase Microchannel Flow Boiling & Katto-Ohno CHF Solver
 * Pure client-side float64 thermal-hydraulics engine (zero external CDN, zero upload).
 * Equations:
 *   1. First-Law thermodynamic equilibrium quality x_e(z) = (Q*z/(m_dot*L) - cp_l*dT_sub) / h_fg
 *   2. Shah-London (1978) rectangular Po_D(alpha), Nu_lam(alpha) & Blasius turbulent friction
 *   3. Lockhart-Martinelli (1949) Chisholm (1967) / Mishima-Hibiki (1996) two-phase multiplier phi_l^2
 *   4. Zivi (1964) slip void fraction alpha and accelerational pressure drop dP_acc
 *   5. Kandlikar (1990/2004) NBD/CBD & Chen (1966) Forster-Zuber boiling heat transfer coefficients
 *   6. Katto-Ohno (1984) Weber-number critical heat flux (CHF) correlation
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-tpc-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var FLUIDS = {
    r134a: { label: "R134a (887 kPa)", tSat: 35.0, rhoL: 1167.5, rhoV: 44.0, muL: 1.72e-4, muV: 1.22e-5, cpL: 1471.0, kL: 0.0769, hFg: 168200.0, sigma: 0.0068, ffl: 1.63 },
    hfe7100: { label: "HFE-7100 (101 kPa)", tSat: 61.0, rhoL: 1412.0, rhoV: 9.85, muL: 3.70e-4, muV: 1.15e-5, cpL: 1255.0, kL: 0.0620, hFg: 111600.0, sigma: 0.0102, ffl: 1.30 },
    water: { label: "Water (101 kPa)", tSat: 100.0, rhoL: 958.4, rhoV: 0.598, muL: 2.82e-4, muV: 1.23e-5, cpL: 4216.0, kL: 0.6790, hFg: 2257000.0, sigma: 0.0589, ffl: 1.00 }
  };

  var PRESETS = {
    r134a_dc: { fluid: "r134a", q_tot: 1400, mdot_gps: 14, n_ch: 72, w_um: 300, h_um: 900, l_mm: 50, dt_sub: 3.0, c_mode: "chisholm" },
    hfe_nom: { fluid: "hfe7100", q_tot: 900, mdot_gps: 16, n_ch: 80, w_um: 300, h_um: 950, l_mm: 50, dt_sub: 2.5, c_mode: "chisholm" },
    water_hp: { fluid: "water", q_tot: 1800, mdot_gps: 4, n_ch: 60, w_um: 250, h_um: 800, l_mm: 50, dt_sub: 6.0, c_mode: "chisholm" },
    chf_wall: { fluid: "r134a", q_tot: 2200, mdot_gps: 10, n_ch: 60, w_um: 250, h_um: 800, l_mm: 50, dt_sub: 2.0, c_mode: "chisholm" }
  };

  var FIELDS = ["fluid", "q_tot", "mdot_gps", "n_ch", "w_um", "h_um", "l_mm", "dt_sub", "c_mode"];
  var NZ = 80;
  var rightView = "htc"; // htc | dp | chf
  var lastResult = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var val = parseFloat($("#tpc-" + id).value);
      if (!isFinite(val)) val = def;
      return Math.max(lo, Math.min(hi, val));
    };
    var fl = $("#tpc-fluid").value;
    if (!FLUIDS[fl]) fl = "r134a";
    var cm = $("#tpc-c_mode").value === "mishima" ? "mishima" : "chisholm";
    return {
      fluid: fl,
      q_tot: getN("q_tot", 1400, 10, 6000),
      mdot_gps: getN("mdot_gps", 14, 0.5, 100),
      n_ch: Math.round(getN("n_ch", 72, 4, 240)),
      w_um: getN("w_um", 300, 60, 2000),
      h_um: getN("h_um", 900, 100, 4000),
      l_mm: getN("l_mm", 50, 5, 200),
      dt_sub: getN("dt_sub", 3.0, 0.0, 60.0),
      c_mode: cm
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#tpc-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var ok = false;
    FIELDS.forEach(function (k) { if (qs.has(k)) { p[k] = qs.get(k); ok = true; } });
    if (ok) applyParams(p);
  }

  function shahLondon(alpha) {
    var a = alpha > 1.0 ? 1.0 / alpha : alpha;
    var a2 = a * a, a3 = a2 * a, a4 = a3 * a, a5 = a4 * a;
    var poD = 96.0 * (1.0 - 1.3553 * a + 1.9467 * a2 - 1.7012 * a3 + 0.9564 * a4 - 0.2537 * a5);
    var nuLam = 8.235 * (1.0 - 2.0421 * a + 3.0853 * a2 - 2.4765 * a3 + 1.0578 * a4 - 0.1861 * a5);
    return { poD: poD, nuLam: nuLam };
  }

  function frictionDarcy(re, poD) {
    if (re <= 1e-12) return 0.0;
    return re < 2300.0 ? poD / re : 0.3164 * Math.pow(re, -0.25);
  }

  function singlePhaseHTC(re, pr, kL, dh, nuLam) {
    var nu = re < 2300.0 ? nuLam : 0.023 * Math.pow(re, 0.8) * Math.pow(pr, 0.4);
    return (nu * kL) / dh;
  }

  function martinellC(reL, reV, dh, mode) {
    if (mode === "mishima") {
      var dhMm = dh * 1000.0;
      return 21.0 * (1.0 - Math.exp(-0.319 * dhMm));
    }
    var lt = reL >= 2000.0, vt = reV >= 2000.0;
    if (lt && vt) return 20.0;
    if (!lt && vt) return 12.0;
    if (lt && !vt) return 10.0;
    return 5.0;
  }

  function kattoOhnoCHF(G, L, dhe, dTsub, f) {
    var rr = f.rhoV / f.rhoL;
    var weL = Math.max(1e-6, (G * G * L) / (f.rhoL * f.sigma));
    var ldr = L / dhe;
    var cKo = ldr < 50.0 ? 0.25 : (ldr > 150.0 ? 0.34 : 0.25 + 0.0009 * (ldr - 50.0));
    var qc1 = (cKo * Math.pow(weL, -0.043)) / ldr;
    var qc2 = (0.10 * Math.pow(rr, 0.133) * Math.pow(weL, -1.0 / 3.0)) / (1.0 + 0.0031 * ldr);
    var qc3 = (0.098 * Math.pow(rr, 0.133) * Math.pow(weL, -0.433) * Math.pow(ldr, 0.27)) / (1.0 + 0.0031 * ldr);
    var qc4 = (0.0384 * Math.pow(rr, 0.6) * Math.pow(weL, -0.173)) / (1.0 + 0.28 * Math.pow(weL, -0.233) * ldr);

    var bo0 = qc1, kSubC = 0.0;
    if (rr < 0.15) {
      if (qc1 < qc2) {
        bo0 = qc1;
        kSubC = (0.261 / cKo) * Math.pow(weL, 0.043);
      } else {
        bo0 = qc2 < qc3 ? qc2 : qc3;
        kSubC = (0.833 * (0.0124 + 1.0 / ldr)) / (Math.pow(rr, 0.133) * Math.pow(weL, -1.0 / 3.0));
      }
    } else {
      bo0 = Math.min(qc1, qc4);
      kSubC = (1.12 * (1.52 * Math.pow(weL, -0.233) + 1.0 / ldr)) / (Math.pow(rr, 0.6) * Math.pow(weL, -0.173));
    }
    var kSub = 1.0 + Math.max(0.0, kSubC) * ((f.cpL * dTsub) / f.hFg);
    return { qChf: G * f.hFg * bo0 * kSub, bo0: bo0, kSub: kSub };
  }

  function chenBoilingHTC(xLoc, G, dh, qFlux, tBulk, f, nuLam, h1p) {
    var prL = (f.cpL * f.muL) / f.kL;
    var tSatK = f.tSat + 273.15;
    var dpDt = (f.rhoV * f.rhoL * f.hFg) / ((f.rhoL - f.rhoV) * tSatK);
    var cFz = 0.00122 * (
      Math.pow(f.kL, 0.79) * Math.pow(f.cpL, 0.45) * Math.pow(f.rhoL, 0.49)
      / (Math.pow(f.sigma, 0.5) * Math.pow(f.muL, 0.29) * Math.pow(f.hFg, 0.24) * Math.pow(f.rhoV, 0.24))
    );

    if (xLoc <= 0.0) {
      // Subcooled liquid unless wall superheat > 0 triggers subcooled nucleate boiling
      var twSingle = tBulk + qFlux / h1p;
      if (twSingle <= f.tSat) return { h: h1p, tw: twSingle };
      var reL0 = (G * dh) / f.muL;
      var S0 = 1.0 / (1.0 + 2.53e-6 * Math.pow(reL0, 1.17));
      var lo0 = Math.max(f.tSat, tBulk), hi0 = twSingle;
      for (var it0 = 0; it0 < 36; it0++) {
        var mid0 = 0.5 * (lo0 + hi0);
        var dts0 = Math.max(0.0, mid0 - f.tSat);
        var qEst0 = h1p * (mid0 - tBulk) + S0 * cFz * Math.pow(dts0, 0.99) * Math.pow(dpDt, 0.75) * (dts0 > 0 ? 1.0 : 0.0);
        if (qEst0 < qFlux) lo0 = mid0; else hi0 = mid0;
      }
      var twSub = 0.5 * (lo0 + hi0);
      return { h: qFlux / Math.max(1e-6, twSub - tBulk), tw: twSub };
    }

    var xC = Math.max(1e-4, Math.min(0.995, xLoc));
    var xttInv = Math.pow(xC / (1.0 - xC), 0.9) * Math.pow(f.rhoL / f.rhoV, 0.5) * Math.pow(f.muV / f.muL, 0.1);
    var F = xttInv <= 0.1 ? 1.0 : 2.35 * Math.pow(xttInv + 0.213, 0.736);
    var reL = Math.max(1e-3, (G * (1.0 - xC) * dh) / f.muL);
    var reTp = reL * Math.pow(F, 1.25);
    var S = 1.0 / (1.0 + 2.53e-6 * Math.pow(reTp, 1.17));
    var hL = reL < 1600.0 ? (nuLam * f.kL) / dh : 0.023 * Math.pow(reL, 0.8) * Math.pow(prL, 0.4) * (f.kL / dh);

    var lo = 1e-4, hi = 250.0;
    for (var it = 0; it < 38; it++) {
      var dt = 0.5 * (lo + hi);
      var hFz = cFz * Math.pow(dt, 0.24) * Math.pow(dpDt * dt, 0.75);
      if ((F * hL + S * hFz) * dt < qFlux) lo = dt; else hi = dt;
    }
    var dts = 0.5 * (lo + hi);
    return { h: qFlux / dts, tw: f.tSat + dts };
  }

  function solveSystem(p) {
    var f = FLUIDS[p.fluid];
    var w = p.w_um * 1e-6, h = p.h_um * 1e-6, L = p.l_mm * 1e-3;
    var mdot = p.mdot_gps * 1e-3;
    var aFlow = p.n_ch * w * h;
    var G = mdot / aFlow;
    var dh = (2.0 * w * h) / (w + h);
    var ph = w + 2.0 * h;
    var dhe = (4.0 * w * h) / ph;
    var aHeat = p.n_ch * ph * L;
    var qFlux = p.q_tot / aHeat;

    var sl = shahLondon(Math.min(w, h) / Math.max(w, h));
    var prL = (f.cpL * f.muL) / f.kL;
    var reLo = (G * dh) / f.muL;
    var fdLo = frictionDarcy(reLo, sl.poD);
    var dpdzLo = fdLo * ((G * G) / (2.0 * f.rhoL * dh));
    var hLo = singlePhaseHTC(reLo, prL, f.kL, dh, sl.nuLam);
    var hLoCand = reLo < 1600.0 ? (sl.nuLam * f.kL) / dh : 0.023 * Math.pow(reLo, 0.8) * Math.pow(prL, 0.4) * (f.kL / dh);

    var dz = L / NZ;
    var axial = [];
    var dpFric = 0.0, dpSingle = 0.0;
    var qCheck = 0.0;
    var twKMax = -1e9, twCMax = -1e9;
    var hKMax = 0.0, hCMax = 0.0;

    for (var i = 0; i < NZ; i++) {
      var zc = (i + 0.5) * dz;
      var xe = ((p.q_tot / mdot) * (zc / L) - f.cpL * p.dt_sub) / f.hFg;
      var tBulk = xe < 0.0 ? f.tSat + (xe * f.hFg) / f.cpL : f.tSat;
      qCheck += qFlux * p.n_ch * ph * dz;

      var dpdz;
      if (xe <= 1e-7) {
        dpdz = dpdzLo;
      } else {
        var x = Math.min(0.995, xe);
        var gL = (1.0 - x) * G, gV = x * G;
        var reL = Math.max(1e-3, (gL * dh) / f.muL);
        var reV = Math.max(1e-3, (gV * dh) / f.muV);
        var dpdzL = frictionDarcy(reL, sl.poD) * ((gL * gL) / (2.0 * f.rhoL * dh));
        var dpdzV = frictionDarcy(reV, sl.poD) * ((gV * gV) / (2.0 * f.rhoV * dh));
        var X = Math.sqrt(dpdzL / Math.max(1e-30, dpdzV));
        var C = martinellC(reL, reV, dh, p.c_mode);
        dpdz = dpdzL * (1.0 + C / X + 1.0 / (X * X));
      }
      dpFric += dpdz * dz;
      dpSingle += dpdzLo * dz;

      // Chen (1966)
      var chenRes = chenBoilingHTC(xe, G, dh, qFlux, tBulk, f, sl.nuLam, hLo);

      // Kandlikar (1990 / 2004) for saturated boiling; matched smoothly at subcooled boiling
      var hKand, twK;
      if (xe <= 1e-7) {
        hKand = chenRes.h;
        twK = chenRes.tw;
      } else {
        var xk = Math.max(1e-4, Math.min(0.995, xe));
        var bo = qFlux / (G * f.hFg);
        var co = Math.pow((1.0 - xk) / xk, 0.8) * Math.pow(f.rhoV / f.rhoL, 0.5);
        var hNbd = (0.6683 * Math.pow(co, -0.2) + 1058.0 * Math.pow(bo, 0.7) * f.ffl) * Math.pow(1.0 - xk, 0.8) * hLoCand;
        var hCbd = (1.136 * Math.pow(co, -0.9) + 667.2 * Math.pow(bo, 0.7) * f.ffl) * Math.pow(1.0 - xk, 0.8) * hLoCand;
        hKand = Math.max(hLo, Math.max(hNbd, hCbd));
        twK = f.tSat + qFlux / hKand;
      }

      if (twK > twKMax) twKMax = twK;
      if (chenRes.tw > twCMax) twCMax = chenRes.tw;
      if (hKand > hKMax) hKMax = hKand;
      if (chenRes.h > hCMax) hCMax = chenRes.h;

      axial.push({
        zMm: zc * 1000.0,
        xe: xe,
        tBulk: tBulk,
        twK: twK,
        twC: chenRes.tw,
        hK: hKand,
        hC: chenRes.h,
        dpCumKpa: dpFric / 1000.0,
        dp1pCumKpa: dpSingle / 1000.0
      });
    }

    var xOut = (p.q_tot / mdot - f.cpL * p.dt_sub) / f.hFg;
    var alphaOut = 0.0, dpAcc = 0.0;
    if (xOut > 1e-7) {
      var xo = Math.min(0.999, xOut);
      var sZivi = Math.pow(f.rhoL / f.rhoV, 1.0 / 3.0);
      alphaOut = 1.0 / (1.0 + ((1.0 - xo) / xo) * (f.rhoV / f.rhoL) * sZivi);
      dpAcc = G * G * ((xo * xo) / (f.rhoV * alphaOut) + ((1.0 - xo) * (1.0 - xo)) / (f.rhoL * (1.0 - alphaOut)) - 1.0 / f.rhoL);
    }
    var dpTot = dpFric + dpAcc;

    var chf = kattoOhnoCHF(G, L, dhe, p.dt_sub, f);
    var chfMargin = chf.qChf / qFlux;

    // First-Law enthalpy closure error
    var hGain = mdot * (f.cpL * p.dt_sub + xOut * f.hFg);
    var ebErr = Math.abs(hGain - qCheck) / Math.max(1.0, p.q_tot);

    // Katto-Ohno CHF curve over mass flux G in [0.35*G, 2.2*G]
    var chfCurve = [];
    for (var gi = 0; gi <= 36; gi++) {
      var gPt = G * (0.35 + (1.85 * gi) / 36.0);
      var cPt = kattoOhnoCHF(gPt, L, dhe, p.dt_sub, f);
      chfCurve.push({ G: gPt, qChfWcm2: cPt.qChf / 1e4 });
    }

    var zSatMm = (L * 1000.0 * (mdot * f.cpL * p.dt_sub)) / Math.max(1e-9, p.q_tot);

    return {
      params: p,
      fluid: f,
      G: G,
      dhUm: dh * 1e6,
      dheUm: dhe * 1e6,
      reLo: reLo,
      qFluxWcm2: qFlux / 1e4,
      qChfWcm2: chf.qChf / 1e4,
      chfMargin: chfMargin,
      xOut: xOut,
      alphaOut: alphaOut,
      dpTotKpa: dpTot / 1000.0,
      dpFricKpa: dpFric / 1000.0,
      dpAccKpa: dpAcc / 1000.0,
      dpSingleKpa: dpSingle / 1000.0,
      twKMax: twKMax,
      twCMax: twCMax,
      hKMax: hKMax,
      hCMax: hCMax,
      ebErr: ebErr,
      zSatMm: zSatMm,
      axial: axial,
      chfCurve: chfCurve
    };
  }

  function drawCanvas() {
    var cv = $("#tpc-cv");
    if (!cv || !lastResult) return;
    var r = lastResult;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 720;
    var stacked = W < 500;
    var H = stacked ? 560 : 350;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      cv.style.height = H + "px";
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var lX = 42;
    var lW = stacked ? (W - 64) : Math.floor(W * 0.43);
    var lY = 32;
    var lH = stacked ? 210 : (H - 64);

    // LEFT PANEL: Axial Temperatures (T_w Kandlikar amber, T_w Chen dashed ivory, T_bulk teal)
    var tMin = Math.min(r.fluid.tSat - r.params.dt_sub - 2.0, r.fluid.tSat - 10.0);
    var tMax = Math.max(r.twKMax, r.twCMax, r.fluid.tSat + 15.0) + 4.0;
    var pxZ = function (zMm) { return lX + (zMm / r.params.l_mm) * lW; };
    var pyT = function (T) { return lY + lH - ((T - tMin) / Math.max(5.0, tMax - tMin)) * lH; };

    ctx.strokeStyle = "rgba(212,155,84,0.12)";
    ctx.lineWidth = 1;
    for (var gt = 0; gt <= 3; gt++) {
      var gy = lY + (gt * lH) / 3;
      ctx.beginPath(); ctx.moveTo(lX, gy); ctx.lineTo(lX + lW, gy); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.beginPath(); ctx.moveTo(lX, lY); ctx.lineTo(lX, lY + lH); ctx.lineTo(lX + lW, lY + lH); ctx.stroke();

    if (r.zSatMm > 0 && r.zSatMm < r.params.l_mm) {
      var zx = pxZ(r.zSatMm);
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = "rgba(110,231,183,0.45)";
      ctx.beginPath(); ctx.moveTo(zx, lY); ctx.lineTo(zx, lY + lH); ctx.stroke();
      ctx.setLineDash([]);
    }

    var drawCurve = function (pts, xFn, yFn, col, lw, dash) {
      ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash || []);
      ctx.beginPath();
      for (var k = 0; k < pts.length; k++) {
        var cx = xFn(pts[k].zMm), cy = yFn(pts[k]);
        if (k === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
      }
      ctx.stroke();
      ctx.setLineDash([]);
    };

    drawCurve(r.axial, pxZ, function (pt) { return pyT(pt.tBulk); }, "#6ee7b7", 1.8, []);
    drawCurve(r.axial, pxZ, function (pt) { return pyT(pt.twC); }, "#fff5dc", 1.5, [4, 3]);
    drawCurve(r.axial, pxZ, function (pt) { return pyT(pt.twK); }, "#f4be57", 2.1, []);

    ctx.fillStyle = "#f4be57";
    ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
    ctx.fillText("Wall T_w (Kandlikar amber, Chen ivory)", lX, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText(tMax.toFixed(0) + "°", lX - 30, lY + 8);
    ctx.fillText(tMin.toFixed(0) + "°", lX - 30, lY + lH);
    ctx.fillText("z=0", lX, lY + lH + 16);
    ctx.fillText("L=" + r.params.l_mm.toFixed(0) + "mm (x_e=" + r.xOut.toFixed(2) + ")", lX + lW - 115, lY + lH + 16);

    // RIGHT PANEL: HTC / dP / CHF Curve
    var rX = stacked ? 44 : lX + lW + 48;
    var rW = stacked ? (W - 64) : (W - rX - 18);
    var rY = stacked ? (lY + lH + 54) : lY;
    var rH = stacked ? (H - rY - 26) : lH;
    var titleY = stacked ? (rY - 12) : 18;

    if (rW > 110 && rH > 80) {
      ctx.strokeStyle = "rgba(212,155,84,0.12)";
      ctx.lineWidth = 1;
      for (var gr = 0; gr <= 3; gr++) {
        var gyr = rY + (gr * rH) / 3;
        ctx.beginPath(); ctx.moveTo(rX, gyr); ctx.lineTo(rX + rW, gyr); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(rX, rY); ctx.lineTo(rX, rY + rH); ctx.lineTo(rX + rW, rY + rH); ctx.stroke();

      var prZ = function (zMm) { return rX + (zMm / r.params.l_mm) * rW; };

      if (rightView === "dp") {
        var dpHi = Math.max(1.0, r.dpTotKpa * 1.12);
        var pyP = function (dpv) { return rY + rH - (dpv / dpHi) * rH; };
        drawCurve(r.axial, prZ, function (pt) { return pyP(pt.dp1pCumKpa); }, "#6ee7b7", 1.7, [4, 3]);
        drawCurve(r.axial, prZ, function (pt) { return pyP(pt.dpCumKpa); }, "#f4be57", 2.1, []);
        ctx.fillStyle = "#f4be57";
        ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
        ctx.fillText("Fric dP(z) Two-Phase vs 1-Phase (teal)", rX, titleY);
        ctx.fillStyle = "#b5aca0";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText(dpHi.toFixed(1) + "k", rX - 36, rY + 8);
        ctx.fillText("0.0", rX - 28, rY + rH);
        ctx.fillText("0", rX, rY + rH + 16);
        ctx.fillText("dP_tot=" + r.dpTotKpa.toFixed(1) + " kPa", rX + rW - 104, rY + rH + 16);
      } else if (rightView === "chf") {
        var gLo = r.chfCurve[0].G, gHi = r.chfCurve[r.chfCurve.length - 1].G;
        var qHi = Math.max(r.qFluxWcm2 * 1.2, r.chfCurve[r.chfCurve.length - 1].qChfWcm2 * 1.15);
        var pxG = function (g) { return rX + ((g - gLo) / Math.max(1.0, gHi - gLo)) * rW; };
        var pyQ = function (q) { return rY + rH - (q / qHi) * rH; };

        ctx.strokeStyle = "#f4be57";
        ctx.lineWidth = 2.1;
        ctx.beginPath();
        for (var ci = 0; ci < r.chfCurve.length; ci++) {
          var cx = pxG(r.chfCurve[ci].G), cy = pyQ(r.chfCurve[ci].qChfWcm2);
          if (ci === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
        }
        ctx.stroke();

        // Applied heat flux dashed line & operating point dot
        var qOpY = pyQ(r.qFluxWcm2);
        ctx.setLineDash([4, 3]);
        ctx.strokeStyle = "#fca5a5";
        ctx.beginPath(); ctx.moveTo(rX, qOpY); ctx.lineTo(rX + rW, qOpY); ctx.stroke();
        ctx.setLineDash([]);

        ctx.fillStyle = r.chfMargin >= 1.0 ? "#6ee7b7" : "#f87171";
        ctx.beginPath(); ctx.arc(pxG(r.G), qOpY, 4.5, 0, Math.PI * 2); ctx.fill();

        ctx.fillStyle = "#f4be57";
        ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
        ctx.fillText("Katto-Ohno q_CHF(G) vs Wall q''", rX, titleY);
        ctx.fillStyle = "#b5aca0";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText(qHi.toFixed(0) + "W", rX - 32, rY + 8);
        ctx.fillText("0", rX - 18, rY + rH);
        ctx.fillText("G=" + gLo.toFixed(0), rX, rY + rH + 16);
        ctx.fillText(gHi.toFixed(0) + " kg/m2s", rX + rW - 76, rY + rH + 16);
      } else {
        var hHi = Math.max(5000.0, Math.max(r.hKMax, r.hCMax) * 1.1);
        var pyH = function (hv) { return rY + rH - (hv / hHi) * rH; };
        drawCurve(r.axial, prZ, function (pt) { return pyH(pt.hC); }, "#6ee7b7", 1.7, [4, 3]);
        drawCurve(r.axial, prZ, function (pt) { return pyH(pt.hK); }, "#f4be57", 2.1, []);
        ctx.fillStyle = "#f4be57";
        ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
        ctx.fillText("HTC h(z) Kandlikar (amber) vs Chen (teal)", rX, titleY);
        ctx.fillStyle = "#b5aca0";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText((hHi / 1000).toFixed(0) + "k", rX - 30, rY + 8);
        ctx.fillText("0", rX - 18, rY + rH);
        ctx.fillText("z=0", rX, rY + rH + 16);
        ctx.fillText("z=L", rX + rW - 22, rY + rH + 16);
      }
    }
  }

  function updateUI() {
    if (!lastResult) return;
    var r = lastResult;
    var pill = $("#tpc-badge");
    var ok = r.chfMargin >= 1.20 && r.xOut <= 0.90 && r.ebErr < 1e-12;
    var statusLabel = r.chfMargin < 1.0 ? "FAIL (CHF exceeded)" : (r.xOut > 0.95 ? "WARN (near dryout)" : (ok ? "PASS" : "WARN"));
    pill.textContent = statusLabel + " · CHF margin " + r.chfMargin.toFixed(2) + "x · x_out = " + r.xOut.toFixed(3) + " · 1st-Law err = " + r.ebErr.toExponential(1);
    pill.className = "of-pill " + (ok ? "is-ok" : "is-warn");

    $("#tpc-out-margin").textContent = r.chfMargin.toFixed(2) + "x (" + r.qChfWcm2.toFixed(1) + "/" + r.qFluxWcm2.toFixed(1) + ")";
    $("#tpc-out-dp").textContent = r.dpTotKpa.toFixed(2) + " kPa";
    $("#tpc-out-xout").textContent = r.xOut.toFixed(3) + " (alpha=" + r.alphaOut.toFixed(2) + ")";
    $("#tpc-out-twk").textContent = r.twKMax.toFixed(2) + " °C";
    $("#tpc-out-twc").textContent = r.twCMax.toFixed(2) + " °C";
    $("#tpc-out-eb").textContent = r.ebErr.toExponential(2);
    $("#tpc-note").textContent =
      r.fluid.label + " · D_h = " + r.dhUm.toFixed(0) + " um · G = " + r.G.toFixed(1) + " kg/(m2 s)" +
      " · dP_fric = " + r.dpFricKpa.toFixed(2) + " kPa (1-ph: " + r.dpSingleKpa.toFixed(2) + " kPa) · dP_acc = " + r.dpAccKpa.toFixed(2) + " kPa" +
      " · z_sat = " + r.zSatMm.toFixed(1) + " mm";

    var lines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "Microchannel Metric (" + r.fluid.label + ") & Value & Correlation / Limit \\\\",
      "\\midrule",
      "Hydraulic Diameter / Mass Flux & $" + r.dhUm.toFixed(1) + "\\;\\mu\\mathrm{m}\\; /\\; " + r.G.toFixed(1) + "\\;\\mathrm{kg/(m^2 s)}$ & " + r.params.n_ch + " channels, $\\mathrm{Re}_{lo}=" + r.reLo.toFixed(0) + "$ \\\\",
      "Wall Heat Flux / Katto--Ohno CHF & $" + r.qFluxWcm2.toFixed(2) + "$ / $" + r.qChfWcm2.toFixed(2) + "\\;\\mathrm{W/cm^2}$ & Margin $" + r.chfMargin.toFixed(2) + "\\times$ \\\\",
      "Two-Phase $\\Delta p_{\\mathrm{tot}}$ (Fric + Acc) & $" + r.dpTotKpa.toFixed(2) + "\\;\\mathrm{kPa}$ & 1-Phase $\\Delta p_{1\\phi}=" + r.dpSingleKpa.toFixed(2) + "\\;\\mathrm{kPa}$ \\\\",
      "Exit Quality / Zivi Void Fraction & $x_{e}=" + r.xOut.toFixed(3) + "\\; /\\; \\alpha=" + r.alphaOut.toFixed(3) + "$ & Enthalpy err $" + r.ebErr.toExponential(2) + "$ \\\\",
      "Peak Wall Temperature (Kandlikar / Chen) & $" + r.twKMax.toFixed(2) + "^\\circ\\mathrm{C}\\; /\\; " + r.twCMax.toFixed(2) + "^\\circ\\mathrm{C}$ & $T_{\\mathrm{sat}}=" + r.fluid.tSat.toFixed(1) + "^\\circ\\mathrm{C}$ \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#tpc-latex").textContent = lines.join("\n");
  }

  function recompute() {
    lastResult = solveSystem(readParams());
    updateUI();
    drawCanvas();
  }

  $$("[data-tpc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-tpc-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var key = btn.getAttribute("data-tpc-preset");
      if (PRESETS[key]) {
        applyParams(PRESETS[key]);
        recompute();
      }
    });
  });

  $$("[data-tpc-view]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-tpc-view]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      rightView = btn.getAttribute("data-tpc-view") || "htc";
      drawCanvas();
    });
  });

  FIELDS.forEach(function (k) {
    var el = $("#tpc-" + k);
    if (el) el.addEventListener("change", recompute);
  });

  $("#tpc-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    var btn = $("#tpc-share-url");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, url, "URL Copied", "Copy Shareable URL");
  });

  $("#tpc-dl-csv").addEventListener("click", function () {
    if (!lastResult) return;
    var rows = ["z_mm,x_e,T_bulk_C,T_wall_Kandlikar_C,T_wall_Chen_C,h_Kandlikar_Wm2K,h_Chen_Wm2K,dp_2p_kPa,dp_1p_kPa"];
    lastResult.axial.forEach(function (pt) {
      rows.push([
        pt.zMm.toFixed(3), pt.xe.toFixed(5), pt.tBulk.toFixed(3),
        pt.twK.toFixed(3), pt.twC.toFixed(3),
        pt.hK.toFixed(2), pt.hC.toFixed(2),
        pt.dpCumKpa.toFixed(4), pt.dp1pCumKpa.toFixed(4)
      ].join(","));
    });
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "two-phase-chf-axial-profile.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#tpc-dl-json").addEventListener("click", function () {
    if (!lastResult) return;
    var r = lastResult;
    var out = {
      schema: "periastra.workbench.two_phase_chf.v1",
      parameters: r.params,
      mass_flux_kg_m2s: Number(r.G.toFixed(4)),
      hydraulic_diameter_um: Number(r.dhUm.toFixed(3)),
      q_flux_w_cm2: Number(r.qFluxWcm2.toFixed(4)),
      katto_ohno_chf_w_cm2: Number(r.qChfWcm2.toFixed(4)),
      chf_margin: Number(r.chfMargin.toFixed(4)),
      dp_tot_kpa: Number(r.dpTotKpa.toFixed(4)),
      dp_fric_kpa: Number(r.dpFricKpa.toFixed(4)),
      dp_acc_kpa: Number(r.dpAccKpa.toFixed(4)),
      dp_single_phase_kpa: Number(r.dpSingleKpa.toFixed(4)),
      x_e_out: Number(r.xOut.toFixed(5)),
      zivi_alpha_out: Number(r.alphaOut.toFixed(5)),
      tw_kandlikar_max_c: Number(r.twKMax.toFixed(3)),
      tw_chen_max_c: Number(r.twCMax.toFixed(3)),
      enthalpy_closure_rel_err: Number(r.ebErr.toExponential(4))
    };
    var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "two-phase-chf-summary.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  window.addEventListener("resize", drawCanvas);
  loadFromQuery();
  recompute();
})();

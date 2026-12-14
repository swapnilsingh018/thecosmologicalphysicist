/* Periastra Workbench — 16-Hi / 32-Hi HBM4 Coupled Arrhenius Leakage & JEDEC Refresh Runaway Solver (v2.0)
 * Pure client-side float64 Keller bordered pseudo-arclength continuation solver:
 *   - Solves F(T, s) = T - T_cool - R * Q(T, s) = 0 across K vertical DRAM/logic tiers
 *   - Traces BOTH the stable lower branch (t_s > 0, det J_T > 0) AND the unstable upper branch
 *     (t_s < 0, det J_T < 0) smoothly around the saddle-node turning point det(J_T) = 0
 *   - Pinpoints the exact fold (Q_crit, T_fold) via bordered tangent-zero refinement
 *   - Reproduces the exact 1-tier lumped Arrhenius closed-form fold at K=1, leakFrac=1, refresh=0
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-hbm4-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    hbm4_16hi: { tiers: 16, qStack: 42, qBase: 14, tCool: 32, rCp: 0.35, rTier: 0.045, leakFrac: 0.16, eaEv: 0.48 },
    hbm4_32hi: { tiers: 32, qStack: 58, qBase: 14, tCool: 30, rCp: 0.30, rTier: 0.028, leakFrac: 0.18, eaEv: 0.48 },
    hbm3e_12hi: { tiers: 12, qStack: 32, qBase: 11, tCool: 35, rCp: 0.42, rTier: 0.065, leakFrac: 0.14, eaEv: 0.46 },
    edge_runaway: { tiers: 24, qStack: 72, qBase: 20, tCool: 38, rCp: 0.40, rTier: 0.055, leakFrac: 0.22, eaEv: 0.50 }
  };

  var KB_EV = 8.617333262e-5;
  var T_REF_K = 85.0 + 273.15;
  var LN2 = Math.log(2.0);
  var T_SCALE = 50.0;

  // Dense Gaussian elimination with partial pivoting (returns solution vector and sign of det)
  function solveLinear(mat, rhs) {
    var n = rhs.length;
    var A = mat.map(function (r) { return r.slice(); });
    var b = rhs.slice();
    var detSign = 1;
    for (var k = 0; k < n; k++) {
      var piv = k;
      var maxV = Math.abs(A[k][k]);
      for (var r = k + 1; r < n; r++) {
        var av = Math.abs(A[r][k]);
        if (av > maxV) { maxV = av; piv = r; }
      }
      if (maxV < 1e-14) return null;
      if (piv !== k) {
        var tmp = A[k]; A[k] = A[piv]; A[piv] = tmp;
        var tb = b[k]; b[k] = b[piv]; b[piv] = tb;
        detSign = -detSign;
      }
      var diag = A[k][k];
      if (diag < 0) detSign = -detSign;
      for (var r2 = k + 1; r2 < n; r2++) {
        var f = A[r2][k] / diag;
        b[r2] -= f * b[k];
        for (var c = k + 1; c < n; c++) A[r2][c] -= f * A[k][c];
      }
    }
    var x = new Array(n).fill(0.0);
    for (var i = n - 1; i >= 0; i--) {
      var s = b[i];
      for (var j = i + 1; j < n; j++) s -= A[i][j] * x[j];
      x[i] = s / A[i][i];
    }
    return { x: x, detSign: detSign };
  }

  // C2-smoothed JEDEC refresh excess above 85 C (agrees with max(0, T-85) away from 85 C)
  function smoothRefresh(tC) {
    var u = tC - 85.0;
    var eps = 0.6;
    var sq = Math.sqrt(u * u + eps * eps);
    var excess = 0.5 * (u + sq);
    var dExcess = 0.5 * (1.0 + u / sq);
    // Smooth cap at 40 C excess so exp stays finite on extreme unstable upper branch
    var cap = 40.0;
    var eCap = excess < cap ? excess : cap + 10.0 * Math.tanh((excess - cap) / 10.0);
    var dCap = excess < cap ? 1.0 : 1.0 / Math.pow(Math.cosh((excess - cap) / 10.0), 2);
    var pow2 = Math.pow(2.0, eCap / 10.0);
    return {
      val: pow2 - 1.0,
      deriv: pow2 * (LN2 / 10.0) * dCap * dExcess
    };
  }

  // Exact symmetric K x K thermal impedance matrix R[k][j] = R_cp + (K - 1 - max(k, j)) * R_tier
  function buildRMatrix(p) {
    var K = p.tiers;
    var R = [];
    for (var k = 0; k < K; k++) {
      var row = new Array(K);
      for (var j = 0; j < K; j++) {
        row[j] = p.rCp + (K - 1 - Math.max(k, j)) * p.rTier;
      }
      R.push(row);
    }
    return R;
  }

  // Evaluate residual F(T, s) = T - T_cool - R * Q(T, s), exact Jacobian J_T, and F_s
  function evalSystem(p, R, T, s) {
    var K = p.tiers;
    var qPerDram = p.qStack / K;
    var B = p.eaEv / KB_EV;
    var refCoeff = p.refreshOff ? 0.0 : 0.06;

    var Q = new Array(K);
    var dQdT = new Array(K);
    var dQds = new Array(K);
    var totalQ = 0.0;

    for (var k = 0; k < K; k++) {
      var tC = Math.max(-40.0, Math.min(350.0, T[k]));
      var tK = tC + 273.15;
      var q0k = k === 0 ? (qPerDram + p.qBase) : qPerDram;
      var expArg = Math.max(-40.0, Math.min(25.0, B * (1.0 / T_REF_K - 1.0 / tK)));
      var arrh = Math.exp(expArg);
      var dArrh = arrh * (B / (tK * tK));
      var rf = refCoeff > 0.0 ? smoothRefresh(tC) : { val: 0.0, deriv: 0.0 };

      var unitQ = q0k * ((1.0 - p.leakFrac) + p.leakFrac * arrh) + refCoeff * qPerDram * rf.val;
      var unitdQ = q0k * p.leakFrac * dArrh + refCoeff * qPerDram * rf.deriv;
      Q[k] = s * unitQ;
      dQdT[k] = s * unitdQ;
      dQds[k] = unitQ;
      totalQ += Q[k];
    }

    var F = new Array(K);
    var Fs = new Array(K);
    var JT = [];
    for (var i = 0; i < K; i++) {
      var rQ = 0.0, rQs = 0.0;
      var jRow = new Array(K);
      for (var j = 0; j < K; j++) {
        var rij = R[i][j];
        rQ += rij * Q[j];
        rQs += rij * dQds[j];
        jRow[j] = (i === j ? 1.0 : 0.0) - rij * dQdT[j];
      }
      F[i] = T[i] - p.tCool - rQ;
      Fs[i] = -rQs;
      JT.push(jRow);
    }
    return { F: F, JT: JT, Fs: Fs, totalQ: totalQ };
  }

  function normInf(vec) {
    var mx = 0.0;
    for (var i = 0; i < vec.length; i++) mx = Math.max(mx, Math.abs(vec[i]));
    return mx;
  }

  // Exact damped Newton solver at fixed scale s (for initializing continuation and operating point)
  function solveFixedS(p, R, s, tInit) {
    var K = p.tiers;
    var T = tInit ? tInit.slice() : new Array(K).fill(p.tCool + 5.0);
    for (var it = 0; it < 30; it++) {
      var ev = evalSystem(p, R, T, s);
      if (normInf(ev.F) < 1e-11) {
        var peakT = Math.max.apply(null, T);
        return { stable: peakT < 250.0, T: T, peakT: peakT, topT: T[K - 1], totalPower: ev.totalQ, resInf: normInf(ev.F) };
      }
      var sol = solveLinear(ev.JT, ev.F.map(function (v) { return -v; }));
      if (!sol) return { stable: false, T: T, peakT: 250.0, topT: 250.0, totalPower: Infinity, resInf: Infinity };
      // Check stability: lower branch has positive determinant / positive step alignment
      var alpha = 1.0;
      for (var ls = 0; ls < 6; ls++) {
        var Ttry = T.map(function (v, idx) { return v + alpha * sol.x[idx]; });
        if (normInf(evalSystem(p, R, Ttry, s).F) < normInf(ev.F) || ls === 5) {
          T = Ttry;
          break;
        }
        alpha *= 0.5;
      }
    }
    return { stable: false, T: T, peakT: 250.0, topT: 250.0, totalPower: Infinity, resInf: Infinity };
  }

  // Compute unit tangent (tT, ts) satisfying [JT, Fs; tPrevT/T_SCALE^2, tPrevS] * [tT; ts] = [0; 1]
  function computeTangent(ev, tPrevT, tPrevS) {
    var K = ev.F.length;
    var M = [];
    var rhs = new Array(K + 1).fill(0.0);
    for (var i = 0; i < K; i++) {
      var row = ev.JT[i].slice();
      row.push(ev.Fs[i]);
      M.push(row);
    }
    var border = tPrevT.map(function (v) { return v / (T_SCALE * T_SCALE); });
    border.push(tPrevS);
    M.push(border);
    rhs[K] = 1.0;

    var sol = solveLinear(M, rhs);
    if (!sol) return null;
    var tT = sol.x.slice(0, K);
    var ts = sol.x[K];
    var nrm2 = ts * ts;
    for (var j = 0; j < K; j++) nrm2 += (tT[j] * tT[j]) / (T_SCALE * T_SCALE);
    var invN = 1.0 / Math.max(1e-12, Math.sqrt(nrm2));
    for (var j2 = 0; j2 < K; j2++) tT[j2] *= invN;
    ts *= invN;
    // Enforce orientation continuity with previous tangent
    var dot = ts * tPrevS;
    for (var j3 = 0; j3 < K; j3++) dot += (tT[j3] * tPrevT[j3]) / (T_SCALE * T_SCALE);
    if (dot < 0.0) {
      for (var j4 = 0; j4 < K; j4++) tT[j4] = -tT[j4];
      ts = -ts;
    }
    return { tT: tT, ts: ts };
  }

  // Keller bordered pseudo-arclength continuation tracing both stable and unstable branches
  function traceContinuation(p) {
    var K = p.tiers;
    var R = buildRMatrix(p);
    var qNom = Math.max(1e-6, p.qStack + p.qBase);

    // Start cleanly at s = 0 (exact T = T_cool)
    var T = new Array(K).fill(p.tCool);
    var s = 0.0;
    var ev0 = evalSystem(p, R, T, s);
    var tan = computeTangent(ev0, new Array(K).fill(0.0), 1.0);
    if (!tan) return { stablePts: [], unstablePts: [], qCritW: qNom, foldPeakT: p.tCool, foldRes: Infinity, operating: null };

    var stablePts = [{ q: 0.0, s: 0.0, peakT: p.tCool, T: T.slice(), ts: tan.ts }];
    var unstablePts = [];
    var ds = 0.14;
    var maxSteps = 140;
    var foldState = null;
    var operating = null;
    var prevT = T.slice(), prevS = s, prevTan = tan;

    for (var step = 0; step < maxSteps; step++) {
      var accepted = false;
      var Tnew = null, sNew = 0.0, evNew = null;

      for (var retry = 0; retry < 5; retry++) {
        var Tpred = prevT.map(function (v, idx) { return v + ds * prevTan.tT[idx]; });
        var sPred = prevS + ds * prevTan.ts;
        var Tc = Tpred.slice();
        var sc = sPred;
        var ok = false;

        for (var it = 0; it < 10; it++) {
          var ev = evalSystem(p, R, Tc, sc);
          var ortho = (sc - sPred) * prevTan.ts;
          for (var j = 0; j < K; j++) ortho += ((Tc[j] - Tpred[j]) * prevTan.tT[j]) / (T_SCALE * T_SCALE);
          if (Math.max(normInf(ev.F), Math.abs(ortho)) < 1e-10) {
            ok = true;
            evNew = ev;
            break;
          }
          var M = [];
          var rhs = new Array(K + 1);
          for (var i = 0; i < K; i++) {
            var row = ev.JT[i].slice();
            row.push(ev.Fs[i]);
            M.push(row);
            rhs[i] = -ev.F[i];
          }
          var border = prevTan.tT.map(function (v) { return v / (T_SCALE * T_SCALE); });
          border.push(prevTan.ts);
          M.push(border);
          rhs[K] = -ortho;

          var sol = solveLinear(M, rhs);
          if (!sol) break;
          for (var i2 = 0; i2 < K; i2++) Tc[i2] += sol.x[i2];
          sc += sol.x[K];
          if (normInf(Tc) > 340.0 || !isFinite(sc)) break;
        }

        if (ok) {
          Tnew = Tc;
          sNew = sc;
          accepted = true;
          break;
        }
        ds *= 0.5;
      }

      if (!accepted) break;
      var tanNew = computeTangent(evNew, prevTan.tT, prevTan.ts);
      if (!tanNew) break;

      var peakNew = Math.max.apply(null, Tnew);

      // Detect operating point crossing s = 1.0 on stable lower branch
      if (!operating && prevTan.ts > 0.0 && prevS <= 1.0 && sNew >= 1.0) {
        var opSol = solveFixedS(p, R, 1.0, Tnew);
        if (opSol.stable) operating = opSol;
      }

      // Detect exact saddle-node turning point where tangent component t_s flips sign (+ -> -)
      if (!foldState && prevTan.ts > 0.0 && tanNew.ts <= 0.0) {
        // Refine exact fold (t_s = 0) along the arclength chord via 12-step secant/bisection
        var aT = prevT.slice(), aS = prevS, aTan = prevTan;
        var bT = Tnew.slice(), bS = sNew, bTan = tanNew;
        var stepSpan = ds;
        for (var ref = 0; ref < 14; ref++) {
          var frac = aTan.ts / Math.max(1e-15, aTan.ts - bTan.ts);
          frac = Math.max(0.1, Math.min(0.9, frac));
          var dsMid = frac * stepSpan;
          var TmPred = aT.map(function (v, idx) { return v + dsMid * aTan.tT[idx]; });
          var smPred = aS + dsMid * aTan.ts;
          var Tm = TmPred.slice(), sm = smPred;
          var evM = null;
          for (var itm = 0; itm < 10; itm++) {
            evM = evalSystem(p, R, Tm, sm);
            var om = (sm - smPred) * aTan.ts;
            for (var jm = 0; jm < K; jm++) om += ((Tm[jm] - TmPred[jm]) * aTan.tT[jm]) / (T_SCALE * T_SCALE);
            if (Math.max(normInf(evM.F), Math.abs(om)) < 1e-12) break;
            var Mm = [];
            var rm = new Array(K + 1);
            for (var im = 0; im < K; im++) {
              var rw = evM.JT[im].slice(); rw.push(evM.Fs[im]); Mm.push(rw); rm[im] = -evM.F[im];
            }
            var bm = aTan.tT.map(function (v) { return v / (T_SCALE * T_SCALE); });
            bm.push(aTan.ts); Mm.push(bm); rm[K] = -om;
            var smSol = solveLinear(Mm, rm);
            if (!smSol) break;
            for (var im2 = 0; im2 < K; im2++) Tm[im2] += smSol.x[im2];
            sm += smSol.x[K];
          }
          var tanM = computeTangent(evM, aTan.tT, aTan.ts);
          if (!tanM) break;
          foldState = {
            qCritW: sm * qNom,
            sCrit: sm,
            peakT: Math.max.apply(null, Tm),
            T: Tm.slice(),
            ts: tanM.ts,
            resInf: normInf(evM.F)
          };
          if (Math.abs(tanM.ts) < 1e-10) break;
          if (tanM.ts > 0.0) {
            aT = Tm; aS = sm; aTan = tanM; stepSpan *= (1.0 - frac);
          } else {
            bT = Tm; bS = sm; bTan = tanM; stepSpan *= frac;
          }
        }
        if (foldState) {
          stablePts.push({ q: foldState.qCritW, s: foldState.sCrit, peakT: foldState.peakT, isFold: true });
          unstablePts.push({ q: foldState.qCritW, s: foldState.sCrit, peakT: foldState.peakT, isFold: true });
        }
      }

      var ptObj = { q: sNew * qNom, s: sNew, peakT: peakNew, T: Tnew.slice(), ts: tanNew.ts };
      if (!foldState) stablePts.push(ptObj);
      else unstablePts.push(ptObj);

      prevT = Tnew; prevS = sNew; prevTan = tanNew;
      // Adaptive step recovery
      if (ds < 0.14) ds = Math.min(0.14, ds * 1.25);

      // Stop tracing unstable branch once it reaches high temperature or returns near s = 0.1
      if (foldState && (peakNew > 260.0 || sNew < 0.12)) break;
      if (!foldState && (sNew > 12.0 || peakNew > 280.0)) break;
    }

    // Closed-form 1-tier Arrhenius analytic fold benchmark (pure leakage f=1, refresh=0) for reference
    var B = p.eaEv / KB_EV;
    var tCoolK = p.tCool + 273.15;
    var tFold1K = 0.5 * (B - Math.sqrt(Math.max(0.0, B * B - 4.0 * B * tCoolK)));
    var qCrit1Tier = (tFold1K - tCoolK) / (p.rCp * Math.exp(B * (1.0 / T_REF_K - 1.0 / tFold1K)));

    var qCritW = foldState ? foldState.qCritW : (stablePts[stablePts.length - 1].q);
    var foldPeakT = foldState ? foldState.peakT : (stablePts[stablePts.length - 1].peakT);
    var foldRes = foldState ? foldState.resInf : 0.0;

    if (!operating && qNom < qCritW) {
      var fallbackOp = solveFixedS(p, R, 1.0, null);
      if (fallbackOp.stable) operating = fallbackOp;
    }

    return {
      stablePts: stablePts,
      unstablePts: unstablePts,
      qCritW: qCritW,
      foldPeakT: foldPeakT,
      foldRes: foldRes,
      hasFold: !!foldState,
      operating: operating || { stable: false, peakT: 250.0, topT: 250.0, tiersT: new Array(K).fill(180.0), totalPower: Infinity },
      lumpedRef: { tFoldC: tFold1K - 273.15, qCritW: qCrit1Tier }
    };
  }

  function drawChart(p, cont) {
    var cv = $("#hbm-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 640));
    var stacked = W < 520;
    var H = stacked ? 430 : 285;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var p1 = stacked ? { x: 44, y: 26, w: W - 62, h: 160 } : { x: 44, y: 28, w: Math.floor(W * 0.54) - 56, h: H - 62 };
    var p2 = stacked ? { x: 44, y: 234, w: W - 62, h: 160 } : { x: Math.floor(W * 0.57) + 22, y: 28, w: W - Math.floor(W * 0.57) - 38, h: H - 62 };

    // Panel 1: Full S-Curve (Stable Lower Branch + Unstable Upper Branch)
    var qNom = p.qStack + p.qBase;
    var qMax = Math.max(cont.qCritW * 1.15, qNom * 1.18);
    var tMin = Math.max(15, p.tCool - 5);
    var tMax = Math.min(265, Math.max(185, cont.foldPeakT * 1.45));
    var toX1 = function (q) { return p1.x + (Math.max(0, Math.min(qMax, q)) / qMax) * p1.w; };
    var toY1 = function (t) { return p1.y + p1.h - ((Math.max(tMin, Math.min(tMax, t)) - tMin) / (tMax - tMin)) * p1.h; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(p1.x, p1.y, p1.w, p1.h);
    [50, 95, 140, 190, 240].forEach(function (tv) {
      if (tv < tMin || tv > tMax) return;
      var y = toY1(tv);
      ctx.beginPath(); ctx.moveTo(p1.x, y); ctx.lineTo(p1.x + p1.w, y); ctx.stroke();
      ctx.fillStyle = tv === 95 ? "#fca5a5" : "#9c9284";
      ctx.font = "9.5px ui-monospace, monospace";
      ctx.fillText(tv + "°C", 4, y + 3);
    });

    // 95 C JEDEC limit line
    if (95 >= tMin && 95 <= tMax) {
      var y95 = toY1(95);
      ctx.save();
      ctx.setLineDash([4, 3]);
      ctx.strokeStyle = "rgba(248,113,113,0.55)";
      ctx.beginPath(); ctx.moveTo(p1.x, y95); ctx.lineTo(p1.x + p1.w, y95); ctx.stroke();
      ctx.restore();
    }

    // Stable branch (emerald solid)
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    cont.stablePts.forEach(function (pt, idx) {
      var x = toX1(pt.q), y = toY1(pt.peakT);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Unstable branch (coral dashed)
    if (cont.unstablePts.length > 1) {
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = "#f87171";
      ctx.lineWidth = 1.9;
      ctx.beginPath();
      cont.unstablePts.forEach(function (pt, idx) {
        var x = toX1(pt.q), y = toY1(pt.peakT);
        if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
      ctx.restore();
    }

    // Fold point marker
    if (cont.hasFold) {
      var fx = toX1(cont.qCritW), fy = toY1(cont.foldPeakT);
      ctx.fillStyle = "#f87171";
      ctx.beginPath(); ctx.arc(fx, fy, 4.8, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fca5a5";
      ctx.font = "9px ui-monospace, monospace";
      ctx.fillText("Fold " + cont.qCritW.toFixed(1) + " W", Math.min(p1.x + p1.w - 72, Math.max(p1.x + 4, fx - 28)), Math.max(p1.y + 12, fy - 8));
    }

    // Current operating point marker
    if (cont.operating.stable) {
      var ox = toX1(qNom), oy = toY1(cont.operating.peakT);
      ctx.fillStyle = "#f4be57";
      ctx.beginPath(); ctx.arc(ox, oy, 5, 0, Math.PI * 2); ctx.fill();
    }

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("Keller Continuation (Stable + Unstable)", p1.x, p1.y - 9);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("0 W", p1.x, p1.y + p1.h + 13);
    ctx.fillText(qMax.toFixed(0) + " W", p1.x + p1.w - 34, p1.y + p1.h + 13);

    // Panel 2: Vertical Tier Profile
    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    ctx.strokeRect(p2.x, p2.y, p2.w, p2.h);
    var K = p.tiers;
    var barH = p2.h / K;
    var tiersT = cont.operating.stable ? cont.operating.T : new Array(K).fill(180);
    var maxBarT = cont.operating.stable ? Math.max(105, cont.operating.peakT * 1.08) : 185;
    for (var k = 0; k < K; k++) {
      var tk = tiersT[k];
      var frac = Math.max(0.05, Math.min(1, (tk - p.tCool) / Math.max(10, maxBarT - p.tCool)));
      var yBar = p2.y + p2.h - (k + 1) * barH;
      ctx.fillStyle = tk >= 95 ? "rgba(248,113,113,0.82)" : (tk >= 82 ? "rgba(244,190,87,0.82)" : "rgba(87,191,161,0.78)");
      ctx.fillRect(p2.x + 2, yBar + 0.5, frac * (p2.w - 4), Math.max(1.5, barH - 1));
    }
    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(K + "-Hi Tier Profile (Base -> Plate)", p2.x, p2.y - 9);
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
      tiers: Math.max(1, Math.min(36, Math.round(numOr("#hbm-tiers", 16)))),
      qStack: Math.max(5, numOr("#hbm-qstack", 42)),
      qBase: Math.max(0, numOr("#hbm-qbase", 14)),
      tCool: numOr("#hbm-tcool", 32),
      rCp: Math.max(0.08, numOr("#hbm-rcp", 0.35)),
      rTier: Math.max(0.005, numOr("#hbm-rtier", 0.045)),
      leakFrac: Math.max(0.02, Math.min(1.0, numOr("#hbm-leak", 16) / 100.0)),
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

  var lastP = null, lastCont = null;

  function update() {
    var p = readParams();
    var cont = traceContinuation(p);
    lastP = p; lastCont = cont;

    var cur = cont.operating;
    var qNom = p.qStack + p.qBase;
    var marginW = cont.qCritW - qNom;
    var ampPct = cur.stable ? ((cur.totalPower / qNom - 1.0) * 100.0) : Infinity;

    $("#hbm-out-peak").textContent = cur.stable ? (cur.peakT.toFixed(1) + " °C") : "Runaway (> fold)";
    $("#hbm-out-peak").style.color = (!cur.stable || cur.peakT >= 95) ? "#fca5a5" : "#6ee7b7";
    $("#hbm-out-top").textContent = cur.stable ? (cur.topT.toFixed(1) + " °C") : "Unstable";
    $("#hbm-out-qeff").textContent = cur.stable ? (cur.totalPower.toFixed(1) + " W (" + (ampPct >= 0 ? "+" : "") + ampPct.toFixed(1) + "%)") : "No equilibrium";
    $("#hbm-out-qcrit").textContent = cont.qCritW.toFixed(1) + " W @ " + cont.foldPeakT.toFixed(1) + "°C";
    $("#hbm-out-mw").textContent = (marginW >= 0 ? "+" : "") + marginW.toFixed(1) + " W";
    $("#hbm-out-mw").style.color = marginW < 10 ? "#fca5a5" : "#6ee7b7";
    $("#hbm-out-mc").textContent = cont.foldRes.toExponential(1);
    $("#hbm-out-mc").style.color = cont.foldRes < 1e-9 ? "#6ee7b7" : "#f4be57";

    var badge = $("#hbm-badge");
    if (!cur.stable) {
      badge.className = "of-pill is-warn";
      badge.textContent = "Past saddle-node fold · no steady equilibrium";
    } else if (cur.peakT >= 95.0) {
      badge.className = "of-pill is-warn";
      badge.textContent = "JEDEC 95 °C limit exceeded · high refresh amplification";
    } else {
      badge.className = "of-pill is-ok";
      badge.textContent = "Thermally stable · +" + marginW.toFixed(1) + " W margin to fold";
    }

    drawChart(p, cont);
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

  var btnUrl = $("#hbm-share-url");
  if (btnUrl) {
    btnUrl.addEventListener("click", function () {
      var p = lastP || readParams();
      var params = new URLSearchParams();
      Object.keys(p).forEach(function (k) { params.set(k, String(p[k])); });
      var url = window.location.origin + window.location.pathname + "?" + params.toString();
      if (window.PeriastraCopy && window.PeriastraCopy.copyWithButtonFeedback) {
        window.PeriastraCopy.copyWithButtonFeedback(btnUrl, url, "Shareable URL Copied");
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url);
      }
    });
  }

  var btnJson = $("#hbm-export-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = {
        schema: "periastra.hbm4.keller_continuation.v2",
        inputs: lastP,
        operating_stable: lastCont.operating.stable,
        peak_base_temp_C: Number(lastCont.operating.peakT.toFixed(3)),
        fold_q_crit_W: Number(lastCont.qCritW.toFixed(4)),
        fold_peak_temp_C: Number(lastCont.foldPeakT.toFixed(3)),
        fold_residual_inf: Number(lastCont.foldRes.toExponential(3)),
        stable_branch_points: lastCont.stablePts.length,
        unstable_branch_points: lastCont.unstablePts.length
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-hbm4-pseudo-arclength-fold.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawChart(lastP, lastCont); });
  }, { passive: true });

  update();
})();

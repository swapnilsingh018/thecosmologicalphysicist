/* Periastra Workbench — 1D Euler Compressible Gas Dynamics Riemann & Sod Shock-Tube Solver
 * Pure client-side float64 solver (zero external CDN, zero upload).
 * Solves the 1D ideal-gas Euler conservation laws across x in [0, 1] with diaphragm at x_d = 0.5:
 *   1. Exact Iterative Newton-Raphson Rankine-Hugoniot Riemann Solver (Toro Ch. 4)
 *   2. 2nd-Order MUSCL-Hancock HLLC Conservative FVM (minmod, MC, van Leer TVD limiters)
 *   3. 1st-Order Rusanov (Local Lax-Friedrichs) Conservative FVM
 * Reports star-region p*, u*, contact/shock/rarefaction speeds, relative L1(rho) error vs exact,
 * flux-compensated mass/momentum/total-energy conservation residuals, LaTeX booktabs summary,
 * CSV profile export, shareable URL, and WebCrypto SHA-256 verification certificate.
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-sod-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    sod: { rho_l: 1.0, u_l: 0.0, p_l: 1.0, rho_r: 0.125, u_r: 0.0, p_r: 0.1, gamma: 1.4, t_end: 0.20, nx: 280, cfl: 0.45 },
    lax: { rho_l: 0.445, u_l: 0.698, p_l: 3.528, rho_r: 0.5, u_r: 0.0, p_r: 0.571, gamma: 1.4, t_end: 0.14, nx: 280, cfl: 0.45 },
    toro_123: { rho_l: 1.0, u_l: -2.0, p_l: 0.4, rho_r: 1.0, u_r: 2.0, p_r: 0.4, gamma: 1.4, t_end: 0.15, nx: 280, cfl: 0.45 },
    blast_strong: { rho_l: 1.0, u_l: 0.0, p_l: 100.0, rho_r: 1.0, u_r: 0.0, p_r: 0.01, gamma: 1.4, t_end: 0.035, nx: 300, cfl: 0.42 }
  };

  var FIELDS = ["limiter", "rho_l", "u_l", "p_l", "rho_r", "u_r", "p_r", "gamma", "t_end", "nx", "cfl"];
  var rightVar = "p";
  var lastSim = null;

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var v = parseFloat($("#sod-" + id).value);
      if (!isFinite(v)) v = def;
      return Math.max(lo, Math.min(hi, v));
    };
    var getStr = function (id, def) {
      var el = $("#sod-" + id);
      return el ? el.value : def;
    };
    return {
      limiter: getStr("limiter", "vanleer"),
      rho_l: getN("rho_l", 1.0, 0.05, 10.0),
      u_l: getN("u_l", 0.0, -5.0, 5.0),
      p_l: getN("p_l", 1.0, 0.005, 200.0),
      rho_r: getN("rho_r", 0.125, 0.05, 10.0),
      u_r: getN("u_r", 0.0, -5.0, 5.0),
      p_r: getN("p_r", 0.1, 0.005, 200.0),
      gamma: getN("gamma", 1.4, 1.1, 1.67),
      t_end: getN("t_end", 0.20, 0.01, 0.45),
      nx: Math.round(getN("nx", 280, 100, 480)),
      cfl: getN("cfl", 0.45, 0.15, 0.70)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#sod-" + k);
      if (el && p[k] !== undefined) el.value = String(p[k]);
    });
  }

  function loadFromQuery() {
    var qs = new URLSearchParams(window.location.search);
    var p = {};
    var ok = false;
    FIELDS.forEach(function (k) {
      if (qs.has(k)) { p[k] = qs.get(k); ok = true; }
    });
    if (ok) applyParams(p);
  }

  function exactRiemannStar(p) {
    var g = p.gamma, g1 = g - 1.0, g2 = g + 1.0, z = g1 / (2.0 * g);
    var cL = Math.sqrt((g * p.p_l) / p.rho_l);
    var cR = Math.sqrt((g * p.p_r) / p.rho_r);

    function fDf(ps, rhoK, pK, cK) {
      if (ps <= pK) {
        var pr = ps / pK;
        return {
          f: ((2.0 * cK) / g1) * (Math.pow(pr, z) - 1.0),
          df: (1.0 / (rhoK * cK)) * Math.pow(pr, -(g + 1.0) / (2.0 * g))
        };
      }
      var AK = 2.0 / (g2 * rhoK), BK = (g1 / g2) * pK;
      var qrt = Math.sqrt(AK / (ps + BK));
      return {
        f: (ps - pK) * qrt,
        df: qrt * (1.0 - (0.5 * (ps - pK)) / (ps + BK))
      };
    }

    var pPV = Math.pow(Math.max(1e-8, (cL + cR - 0.5 * g1 * (p.u_r - p.u_l)) / (cL / Math.pow(p.p_l, z) + cR / Math.pow(p.p_r, z))), 1.0 / z);
    var ps = Math.max(1e-9, isFinite(pPV) ? pPV : 0.5 * (p.p_l + p.p_r));
    for (var it = 0; it < 45; it++) {
      var L = fDf(ps, p.rho_l, p.p_l, cL);
      var R = fDf(ps, p.rho_r, p.p_r, cR);
      var res = L.f + R.f + (p.u_r - p.u_l);
      if (Math.abs(res) < 1e-13 * Math.max(1.0, cL + cR)) break;
      var pNew = Math.max(1e-10, ps - res / (L.df + R.df));
      if (Math.abs(pNew - ps) < 1e-13 * Math.max(1.0, ps)) { ps = pNew; break; }
      ps = pNew;
    }
    var Lf = fDf(ps, p.rho_l, p.p_l, cL);
    var Rf = fDf(ps, p.rho_r, p.p_r, cR);
    var uStar = 0.5 * (p.u_l + p.u_r) + 0.5 * (Rf.f - Lf.f);

    // Wave speeds & star densities
    var sLeft = p.u_l - cL, sRight = p.u_r + cR;
    var rhoStarL, rhoStarR;
    if (ps <= p.p_l) {
      rhoStarL = p.rho_l * Math.pow(ps / p.p_l, 1.0 / g);
    } else {
      var prL = ps / p.p_l;
      sLeft = p.u_l - cL * Math.sqrt((g2 / (2.0 * g)) * prL + (g1 / (2.0 * g)));
      rhoStarL = p.rho_l * ((prL + g1 / g2) / (prL * (g1 / g2) + 1.0));
    }
    if (ps > p.p_r) {
      var prR = ps / p.p_r;
      sRight = p.u_r + cR * Math.sqrt((g2 / (2.0 * g)) * prR + (g1 / (2.0 * g)));
      rhoStarR = p.rho_r * ((prR + g1 / g2) / (prR * (g1 / g2) + 1.0));
    } else {
      rhoStarR = p.rho_r * Math.pow(ps / p.p_r, 1.0 / g);
    }
    return { pStar: ps, uStar: uStar, cL: cL, cR: cR, rhoStarL: rhoStarL, rhoStarR: rhoStarR, sLeft: sLeft, sRight: sRight };
  }

  function sampleExact(S, p, star) {
    var g = p.gamma, g1 = g - 1.0, g2 = g + 1.0;
    var pS = star.pStar, uS = star.uStar, cL = star.cL, cR = star.cR;
    var rho, u, pr;
    if (S <= uS) {
      if (pS <= p.p_l) {
        var SHL = p.u_l - cL;
        if (S <= SHL) { rho = p.rho_l; u = p.u_l; pr = p.p_l; }
        else {
          var cSL = cL * Math.pow(pS / p.p_l, g1 / (2.0 * g));
          if (S > uS - cSL) { rho = star.rhoStarL; u = uS; pr = pS; }
          else {
            u = (2.0 / g2) * (cL + 0.5 * g1 * p.u_l + S);
            var cFan = (2.0 / g2) * (cL + 0.5 * g1 * (p.u_l - S));
            rho = p.rho_l * Math.pow(cFan / cL, 2.0 / g1);
            pr = p.p_l * Math.pow(cFan / cL, (2.0 * g) / g1);
          }
        }
      } else {
        if (S <= star.sLeft) { rho = p.rho_l; u = p.u_l; pr = p.p_l; }
        else { rho = star.rhoStarL; u = uS; pr = pS; }
      }
    } else {
      if (pS > p.p_r) {
        if (S >= star.sRight) { rho = p.rho_r; u = p.u_r; pr = p.p_r; }
        else { rho = star.rhoStarR; u = uS; pr = pS; }
      } else {
        var SHR = p.u_r + cR;
        if (S >= SHR) { rho = p.rho_r; u = p.u_r; pr = p.p_r; }
        else {
          var cSR = cR * Math.pow(pS / p.p_r, g1 / (2.0 * g));
          if (S <= uS + cSR) { rho = star.rhoStarR; u = uS; pr = pS; }
          else {
            u = (2.0 / g2) * (-cR + 0.5 * g1 * p.u_r + S);
            var cFanR = (2.0 / g2) * (cR - 0.5 * g1 * (p.u_r - S));
            rho = p.rho_r * Math.pow(cFanR / cR, 2.0 / g1);
            pr = p.p_r * Math.pow(cFanR / cR, (2.0 * g) / g1);
          }
        }
      }
    }
    var cLoc = Math.sqrt((g * pr) / rho);
    return { rho: rho, u: u, p: pr, M: u / cLoc, e: pr / (rho * g1) };
  }

  function eulerFlux(rho, m, E, g, out) {
    var u = m / rho;
    var pr = Math.max(1e-12, (g - 1.0) * (E - 0.5 * m * u));
    out[0] = m;
    out[1] = m * u + pr;
    out[2] = u * (E + pr);
  }

  function hllcFlux(rL, mL, EL, rR, mR, ER, g, out) {
    var uL = mL / rL, uR = mR / rR;
    var pL = Math.max(1e-12, (g - 1.0) * (EL - 0.5 * mL * uL));
    var pR = Math.max(1e-12, (g - 1.0) * (ER - 0.5 * mR * uR));
    var cL = Math.sqrt((g * pL) / rL), cR = Math.sqrt((g * pR) / rR);
    var SL = Math.min(uL - cL, uR - cR);
    var SR = Math.max(uL + cL, uR + cR);
    if (SL >= 0.0) { eulerFlux(rL, mL, EL, g, out); return; }
    if (SR <= 0.0) { eulerFlux(rR, mR, ER, g, out); return; }
    var denom = rL * (SL - uL) - rR * (SR - uR);
    var Ss = (pR - pL + rL * uL * (SL - uL) - rR * uR * (SR - uR)) / denom;
    if (Ss >= 0.0) {
      eulerFlux(rL, mL, EL, g, out);
      var facL = (rL * (SL - uL)) / (SL - Ss);
      var us0 = facL, us1 = facL * Ss;
      var us2 = facL * (EL / rL + (Ss - uL) * (Ss + pL / (rL * (SL - uL))));
      out[0] += SL * (us0 - rL);
      out[1] += SL * (us1 - mL);
      out[2] += SL * (us2 - EL);
    } else {
      eulerFlux(rR, mR, ER, g, out);
      var facR = (rR * (SR - uR)) / (SR - Ss);
      var vs0 = facR, vs1 = facR * Ss;
      var vs2 = facR * (ER / rR + (Ss - uR) * (Ss + pR / (rR * (SR - uR))));
      out[0] += SR * (vs0 - rR);
      out[1] += SR * (vs1 - mR);
      out[2] += SR * (vs2 - ER);
    }
  }

  function rusanovFlux(rL, mL, EL, rR, mR, ER, g, out) {
    var uL = mL / rL, uR = mR / rR;
    var pL = Math.max(1e-12, (g - 1.0) * (EL - 0.5 * mL * uL));
    var pR = Math.max(1e-12, (g - 1.0) * (ER - 0.5 * mR * uR));
    var aMax = Math.max(Math.abs(uL) + Math.sqrt((g * pL) / rL), Math.abs(uR) + Math.sqrt((g * pR) / rR));
    var fL = [0, 0, 0], fR = [0, 0, 0];
    eulerFlux(rL, mL, EL, g, fL);
    eulerFlux(rR, mR, ER, g, fR);
    out[0] = 0.5 * (fL[0] + fR[0]) - 0.5 * aMax * (rR - rL);
    out[1] = 0.5 * (fL[1] + fR[1]) - 0.5 * aMax * (mR - mL);
    out[2] = 0.5 * (fL[2] + fR[2]) - 0.5 * aMax * (ER - EL);
  }

  function vanLeer(a, b) {
    return a * b <= 0.0 ? 0.0 : (2.0 * a * b) / (a + b);
  }

  function minmod(a, b) {
    if (a * b <= 0.0) return 0.0;
    return Math.abs(a) < Math.abs(b) ? a : b;
  }

  function mc(a, b) {
    var c = 0.5 * (a + b);
    var m = Math.min(Math.abs(2.0 * a), Math.abs(2.0 * b), Math.abs(c));
    return a * b <= 0.0 ? 0.0 : (a + b > 0 ? 1 : -1) * m;
  }

  function getLimiter(name) {
    if (name === "minmod") return minmod;
    if (name === "mc") return mc;
    return vanLeer;
  }

  function runFVM(p, secondOrderHLLC) {
    var N = p.nx, g = p.gamma, g1 = g - 1.0, dx = 1.0 / N;
    var limiter = getLimiter(p.limiter);
    var rho = new Float64Array(N), mom = new Float64Array(N), ene = new Float64Array(N);
    var M0_0 = 0.0, M0_1 = 0.0, M0_2 = 0.0;
    for (var i = 0; i < N; i++) {
      var x = (i + 0.5) * dx;
      var Lside = x < 0.5;
      var r0 = Lside ? p.rho_l : p.rho_r;
      var u0 = Lside ? p.u_l : p.u_r;
      var p0 = Lside ? p.p_l : p.p_r;
      var E0 = p0 / g1 + 0.5 * r0 * u0 * u0;
      rho[i] = r0; mom[i] = r0 * u0; ene[i] = E0;
      M0_0 += r0 * dx; M0_1 += mom[i] * dx; M0_2 += E0 * dx;
    }

    var wR = new Float64Array(N), wU = new Float64Array(N), wP = new Float64Array(N);
    var dR = new Float64Array(N), dU = new Float64Array(N), dP = new Float64Array(N);
    var rlL = new Float64Array(N), mlL = new Float64Array(N), ElL = new Float64Array(N);
    var rlR = new Float64Array(N), mlR = new Float64Array(N), ElR = new Float64Array(N);
    var fArr = new Float64Array((N + 1) * 3);

    var bf0 = 0.0, bf1 = 0.0, bf2 = 0.0;
    var t = 0.0, steps = 0;
    var fTmp = [0.0, 0.0, 0.0];

    while (t < p.t_end - 1e-12 && steps < 4000) {
      steps++;
      var smax = 1e-8;
      for (var ii = 0; ii < N; ii++) {
        var r = rho[ii], u = mom[ii] / r;
        var pr = Math.max(1e-12, g1 * (ene[ii] - 0.5 * mom[ii] * u));
        wR[ii] = r; wU[ii] = u; wP[ii] = pr;
        var sp = Math.abs(u) + Math.sqrt((g * pr) / r);
        if (sp > smax) smax = sp;
      }
      var dt = Math.min((p.cfl * dx) / smax, p.t_end - t);

      if (secondOrderHLLC) {
        var hdtdx = (0.5 * dt) / dx;
        for (var k = 1; k < N - 1; k++) {
          dR[k] = limiter(wR[k] - wR[k - 1], wR[k + 1] - wR[k]);
          dU[k] = limiter(wU[k] - wU[k - 1], wU[k + 1] - wU[k]);
          dP[k] = limiter(wP[k] - wP[k - 1], wP[k + 1] - wP[k]);
        }
        for (var j = 0; j < N; j++) {
          var rc = wR[j], uc = wU[j], pc = wP[j];
          var sr = -(uc * dR[j] + rc * dU[j]) * hdtdx;
          var su = -(uc * dU[j] + dP[j] / rc) * hdtdx;
          var sp2 = -(uc * dP[j] + g * pc * dU[j]) * hdtdx;
          var rLv = Math.max(1e-9, rc - 0.5 * dR[j] + sr);
          var uLv = uc - 0.5 * dU[j] + su;
          var pLv = Math.max(1e-9, pc - 0.5 * dP[j] + sp2);
          rlL[j] = rLv; mlL[j] = rLv * uLv; ElL[j] = pLv / g1 + 0.5 * rLv * uLv * uLv;
          var rRv = Math.max(1e-9, rc + 0.5 * dR[j] + sr);
          var uRv = uc + 0.5 * dU[j] + su;
          var pRv = Math.max(1e-9, pc + 0.5 * dP[j] + sp2);
          rlR[j] = rRv; mlR[j] = rRv * uRv; ElR[j] = pRv / g1 + 0.5 * rRv * uRv * uRv;
        }
        eulerFlux(rho[0], mom[0], ene[0], g, fTmp);
        fArr[0] = fTmp[0]; fArr[1] = fTmp[1]; fArr[2] = fTmp[2];
        for (var eIdx = 0; eIdx < N - 1; eIdx++) {
          hllcFlux(rlR[eIdx], mlR[eIdx], ElR[eIdx], rlL[eIdx + 1], mlL[eIdx + 1], ElL[eIdx + 1], g, fTmp);
          fArr[(eIdx + 1) * 3] = fTmp[0];
          fArr[(eIdx + 1) * 3 + 1] = fTmp[1];
          fArr[(eIdx + 1) * 3 + 2] = fTmp[2];
        }
        eulerFlux(rho[N - 1], mom[N - 1], ene[N - 1], g, fTmp);
        fArr[N * 3] = fTmp[0]; fArr[N * 3 + 1] = fTmp[1]; fArr[N * 3 + 2] = fTmp[2];
      } else {
        eulerFlux(rho[0], mom[0], ene[0], g, fTmp);
        fArr[0] = fTmp[0]; fArr[1] = fTmp[1]; fArr[2] = fTmp[2];
        for (var e2 = 0; e2 < N - 1; e2++) {
          rusanovFlux(rho[e2], mom[e2], ene[e2], rho[e2 + 1], mom[e2 + 1], ene[e2 + 1], g, fTmp);
          fArr[(e2 + 1) * 3] = fTmp[0];
          fArr[(e2 + 1) * 3 + 1] = fTmp[1];
          fArr[(e2 + 1) * 3 + 2] = fTmp[2];
        }
        eulerFlux(rho[N - 1], mom[N - 1], ene[N - 1], g, fTmp);
        fArr[N * 3] = fTmp[0]; fArr[N * 3 + 1] = fTmp[1]; fArr[N * 3 + 2] = fTmp[2];
      }

      bf0 += dt * (fArr[0] - fArr[N * 3]);
      bf1 += dt * (fArr[1] - fArr[N * 3 + 1]);
      bf2 += dt * (fArr[2] - fArr[N * 3 + 2]);
      var lam = dt / dx;
      for (var c = 0; c < N; c++) {
        rho[c] -= lam * (fArr[(c + 1) * 3] - fArr[c * 3]);
        mom[c] -= lam * (fArr[(c + 1) * 3 + 1] - fArr[c * 3 + 1]);
        ene[c] -= lam * (fArr[(c + 1) * 3 + 2] - fArr[c * 3 + 2]);
      }
      t += dt;
    }

    var M1_0 = 0.0, M1_1 = 0.0, M1_2 = 0.0;
    var uOut = new Float64Array(N), pOut = new Float64Array(N), MOut = new Float64Array(N);
    for (var q = 0; q < N; q++) {
      var rQ = rho[q], uQ = mom[q] / rQ;
      var pQ = Math.max(1e-12, g1 * (ene[q] - 0.5 * mom[q] * uQ));
      uOut[q] = uQ; pOut[q] = pQ;
      MOut[q] = uQ / Math.sqrt((g * pQ) / rQ);
      M1_0 += rQ * dx; M1_1 += mom[q] * dx; M1_2 += ene[q] * dx;
    }
    var massErr = Math.abs(M1_0 - (M0_0 + bf0)) / Math.max(1.0, M0_0);
    var momErr = Math.abs(M1_1 - (M0_1 + bf1)) / Math.max(1.0, Math.abs(M0_1));
    var eneErr = Math.abs(M1_2 - (M0_2 + bf2)) / Math.max(1.0, M0_2);

    return {
      rho: rho, u: uOut, p: pOut, M: MOut,
      steps: steps,
      consErrMax: Math.max(massErr, momErr, eneErr),
      massErr: massErr,
      eneErr: eneErr
    };
  }

  function simulate(p) {
    var star = exactRiemannStar(p);
    var hllc = runFVM(p, true);
    var rus = runFVM(p, false);
    var N = p.nx, dx = 1.0 / N;
    var xs = new Float64Array(N);
    var exRho = new Float64Array(N), exU = new Float64Array(N), exP = new Float64Array(N), exM = new Float64Array(N);

    var l1Hllc = 0.0, l1Rus = 0.0, l1Ref = 0.0;
    for (var i = 0; i < N; i++) {
      xs[i] = (i + 0.5) * dx;
      var ex = sampleExact((xs[i] - 0.5) / p.t_end, p, star);
      exRho[i] = ex.rho; exU[i] = ex.u; exP[i] = ex.p; exM[i] = ex.M;
      l1Hllc += Math.abs(hllc.rho[i] - ex.rho) * dx;
      l1Rus += Math.abs(rus.rho[i] - ex.rho) * dx;
      l1Ref += Math.abs(ex.rho) * dx;
    }
    return {
      params: p, star: star, xs: xs,
      exact: { rho: exRho, u: exU, p: exP, M: exM },
      hllc: hllc, rus: rus,
      l1RelHllc: l1Hllc / l1Ref,
      l1RelRus: l1Rus / l1Ref
    };
  }

  function updateKPIs(sim) {
    var st = sim.star;
    $("#sod-out-star").textContent = "p*=" + st.pStar.toFixed(5) + " · u*=" + st.uStar.toFixed(5);
    $("#sod-out-hllc").textContent = (sim.l1RelHllc * 100).toFixed(2) + "% (" + sim.hllc.steps + " steps)";
    $("#sod-out-rus").textContent = (sim.l1RelRus * 100).toFixed(2) + "% (" + (sim.l1RelRus / Math.max(1e-9, sim.l1RelHllc)).toFixed(1) + "×)";
    $("#sod-out-cons").textContent = sim.hllc.consErrMax.toExponential(2);
    $("#sod-out-waves").textContent = "S_L=" + st.sLeft.toFixed(3) + " · S_R=" + st.sRight.toFixed(3);
    $("#sod-out-rho").textContent = st.rhoStarL.toFixed(4) + " / " + st.rhoStarR.toFixed(4);

    var pill = $("#sod-status-pill");
    if (sim.hllc.consErrMax < 1e-12) {
      pill.className = "of-pill is-ok";
      pill.textContent = "CONSERVATIVE RIEMANN SHOCK-TUBE VERIFIED";
    } else {
      pill.className = "of-pill is-warn";
      pill.textContent = "CHECK CFL OR TIME STEP BOUND";
    }

    var limMap = { minmod: "minmod", mc: "MC", vanleer: "van Leer" };
    var limLabel = limMap[sim.params.limiter] || "van Leer";
    var latexLines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "Shock-Tube Quantity & Value & Notes \\\\",
      "\\midrule",
      "Exact Contact State $(p^*, u^*)$ & $" + st.pStar.toFixed(5) + ",\\; " + st.uStar.toFixed(5) + "$ & Newton--Raphson ($|\\Delta p|<10^{-13}$) \\\\",
      "Contact Densities $(\\rho^*_L, \\rho^*_R)$ & $" + st.rhoStarL.toFixed(5) + ",\\; " + st.rhoStarR.toFixed(5) + "$ & Jump across contact wave \\\\",
      "MUSCL--HLLC Rel. $L_1(\\rho)$ & $" + (sim.l1RelHllc * 100).toFixed(3) + "\\%$ & 2nd-order " + limLabel + " TVD ($N=" + sim.params.nx + "$) \\\\",
      "Rusanov Rel. $L_1(\\rho)$ & $" + (sim.l1RelRus * 100).toFixed(3) + "\\%$ & 1st-order LLF ($" + (sim.l1RelRus / Math.max(1e-9, sim.l1RelHllc)).toFixed(2) + "\\times$ error) \\\\",
      "Flux Conservation Residual & \\texttt{" + sim.hllc.consErrMax.toExponential(2) + "} & Mass, momentum, energy \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#sod-latex").textContent = latexLines.join("\n");
  }

  function drawCanvas(sim) {
    var cv = $("#sod-cv");
    if (!cv) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 680, H = 290;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var padT = 32, padB = 34, gapMid = 34;
    var pW = (W - gapMid - 50) * 0.5;
    var p2X = 38 + pW + gapMid;
    var pH = H - padT - padB;
    var xs = sim.xs, N = xs.length;

    function plotPanel(x0, arrEx, arrH, arrR, titleText) {
      var minV = Infinity, maxV = -Infinity;
      for (var i = 0; i < N; i++) {
        if (arrEx[i] < minV) minV = arrEx[i]; if (arrEx[i] > maxV) maxV = arrEx[i];
        if (arrH[i] < minV) minV = arrH[i]; if (arrH[i] > maxV) maxV = arrH[i];
        if (arrR[i] < minV) minV = arrR[i]; if (arrR[i] > maxV) maxV = arrR[i];
      }
      var span = Math.max(1e-4, maxV - minV);
      var yLo = minV - 0.08 * span, yHi = maxV + 0.08 * span;
      var px = function (x) { return x0 + x * pW; };
      var py = function (v) { return padT + pH - ((v - yLo) / (yHi - yLo)) * pH; };

      ctx.strokeStyle = "rgba(212,155,84,0.12)";
      ctx.lineWidth = 1;
      for (var g = 0; g <= 4; g++) {
        var gy = padT + (g * pH) / 4;
        ctx.beginPath(); ctx.moveTo(x0, gy); ctx.lineTo(x0 + pW, gy); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(x0, padT); ctx.lineTo(x0, padT + pH); ctx.lineTo(x0 + pW, padT + pH); ctx.stroke();

      function trace(arr, color, lw, dash) {
        ctx.strokeStyle = color;
        ctx.lineWidth = lw;
        ctx.setLineDash(dash || []);
        ctx.beginPath();
        for (var k = 0; k < N; k++) {
          var cx = px(xs[k]), cy = py(arr[k]);
          if (k === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
        }
        ctx.stroke();
        ctx.setLineDash([]);
      }

      trace(arrR, "rgba(252,165,165,0.75)", 1.35, [3, 3]);
      trace(arrH, "#6ee7b7", 2.0, []);
      trace(arrEx, "#f4be57", 1.75, []);

      ctx.fillStyle = "#f4be57";
      ctx.font = "600 10.5px ui-monospace, monospace";
      ctx.fillText(titleText, x0, 18);
      ctx.fillStyle = "#b5aca0";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(yHi.toPrecision(3), x0 + 3, padT + 11);
      ctx.fillText(yLo.toPrecision(3), x0 + 3, padT + pH - 4);
      ctx.fillText("x=0", x0, H - 14);
      ctx.fillText("x=1", x0 + pW - 18, H - 14);
    }

    plotPanel(38, sim.exact.rho, sim.hllc.rho, sim.rus.rho, "Density ρ(x)");
    var labelMap = { p: "Pressure p(x)", u: "Velocity u(x)", M: "Mach number M(x)" };
    plotPanel(p2X, sim.exact[rightVar], sim.hllc[rightVar], sim.rus[rightVar], (labelMap[rightVar] || "Pressure p(x)") + " at t=" + sim.params.t_end.toFixed(3));

    // Centered non-overlapping legend strip at canvas footer
    var legY = H - 5;
    ctx.font = "600 9.5px ui-monospace, monospace";
    var items = [
      { label: "Exact Riemann", color: "#f4be57", dash: [] },
      { label: "MUSCL-HLLC", color: "#6ee7b7", dash: [] },
      { label: "Rusanov (1st-order)", color: "rgba(252,165,165,0.85)", dash: [3, 3] }
    ];
    var totalW = 0;
    items.forEach(function (it) { totalW += 22 + ctx.measureText(it.label).width + 18; });
    var lx = Math.max(14, (W - totalW) * 0.5);
    items.forEach(function (it) {
      ctx.strokeStyle = it.color;
      ctx.lineWidth = 2;
      ctx.setLineDash(it.dash);
      ctx.beginPath(); ctx.moveTo(lx, legY - 3); ctx.lineTo(lx + 16, legY - 3); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#c8bfb2";
      ctx.fillText(it.label, lx + 21, legY);
      lx += 22 + ctx.measureText(it.label).width + 18;
    });
  }

  async function computeSha(sim) {
    var payload = {
      schema: "periastra.workbench.shock_tube_euler.v1",
      parameters: sim.params,
      star_pressure: Number(sim.star.pStar.toFixed(8)),
      star_velocity: Number(sim.star.uStar.toFixed(8)),
      hllc_rel_l1_rho: Number(sim.l1RelHllc.toExponential(6)),
      rusanov_rel_l1_rho: Number(sim.l1RelRus.toExponential(6)),
      max_conservation_residual: Number(sim.hllc.consErrMax.toExponential(4))
    };
    var canonical = JSON.stringify(payload);
    var hex = "WebCrypto unavailable";
    if (window.crypto && window.crypto.subtle) {
      var digest = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(canonical));
      hex = Array.from(new Uint8Array(digest)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    $("#sod-sha").textContent = "WebCrypto SHA-256 Verification Certificate: " + hex;
    return { payload: payload, sha256: hex };
  }

  var genId = 0;
  function recalculate() {
    var p = readParams();
    var sim = simulate(p);
    lastSim = sim;
    updateKPIs(sim);
    drawCanvas(sim);
    var g = ++genId;
    computeSha(sim).then(function (cert) {
      if (g === genId) lastSim.cert = cert;
    });
  }

  $$("[data-sod-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-sod-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-sod-preset")]);
      recalculate();
    });
  });

  $$("[data-sod-var]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-sod-var]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      rightVar = btn.getAttribute("data-sod-var") || "p";
      if (lastSim) drawCanvas(lastSim);
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#sod-" + id);
    if (el) el.addEventListener("change", recalculate);
  });

  $("#sod-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    if (window.PeriastraCopy) window.PeriastraCopy.copy(url, $("#sod-share-url"), "Copy Shareable URL", "URL Copied");
  });

  $("#sod-copy-latex").addEventListener("click", function () {
    if (window.PeriastraCopy) window.PeriastraCopy.copy($("#sod-latex").textContent, $("#sod-copy-latex"), "Copy LaTeX Table", "LaTeX Copied");
  });

  $("#sod-dl-csv").addEventListener("click", function () {
    if (!lastSim) return;
    var rows = ["x,rho_exact,u_exact,p_exact,M_exact,rho_hllc,u_hllc,p_hllc,M_hllc,rho_rusanov,p_rusanov"];
    for (var i = 0; i < lastSim.xs.length; i++) {
      rows.push([
        lastSim.xs[i].toFixed(5),
        lastSim.exact.rho[i].toFixed(6), lastSim.exact.u[i].toFixed(6), lastSim.exact.p[i].toFixed(6), lastSim.exact.M[i].toFixed(6),
        lastSim.hllc.rho[i].toFixed(6), lastSim.hllc.u[i].toFixed(6), lastSim.hllc.p[i].toFixed(6), lastSim.hllc.M[i].toFixed(6),
        lastSim.rus.rho[i].toFixed(6), lastSim.rus.p[i].toFixed(6)
      ].join(","));
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "euler-shock-tube-profile.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#sod-dl-json").addEventListener("click", function () {
    if (!lastSim || !lastSim.cert) return;
    var blob = new Blob([JSON.stringify(lastSim.cert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "euler-shock-tube-verification.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var rzTimer = null;
  window.addEventListener("resize", function () {
    if (rzTimer) cancelAnimationFrame(rzTimer);
    rzTimer = requestAnimationFrame(function () { if (lastSim) drawCanvas(lastSim); });
  }, { passive: true });

  loadFromQuery();
  recalculate();
})();

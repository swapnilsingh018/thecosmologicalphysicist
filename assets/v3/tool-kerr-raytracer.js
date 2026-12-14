/* Periastra Workbench — Kerr Black Hole Geodesic Raytracer & Page-Thorne Disk Solver
 * Pure client-side float64 General Relativity solver (zero external CDN, zero upload, G = c = M = 1).
 * Physics & Numerics:
 *   - Boyer-Lindquist Kerr metric with dimensionless spin a/M in [0, 0.998] and inclination theta_0
 *   - Mino-time decoupled 2nd-order null geodesic ODEs integrated with RK4 in (u = 1/r, mu = cos theta)
 *   - Closed-form Mino-time azimuth rate d(phi)/d(tau) = lambda/(1-mu^2) + a*(2r - a*lambda)/Delta
 *   - Closed-form Bardeen-Press-Teukolsky (1972) prograde r_ISCO(a) and radiative efficiency eta_NT(a)
 *   - Closed-form Page-Thorne (1974) Eq. (15n) relativistic thin-disk flux F_PT(r) with F_PT(r <= r_ISCO) = 0
 *   - Cunningham (1975) gravitational and Doppler redshift factor g = 1 / [u^t (1 - lambda Omega_K)]
 *     where u^t = (1 + a / r^{3/2}) / sqrt(1 - 3/r + 2a / r^{3/2}), and bolometric beaming I_obs ~ g^4 F_PT
 *   - Bardeen (1973) analytical critical shadow curve (alpha_c, beta_c) and 230 GHz EHT visibility |V(b)|
 */
(function () {
  "use strict";
  var root = document.querySelector("[data-kerr-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var RES = 156; // 156x156 = 24,336 float64 RK4 geodesics
  var FOV = 18.0; // [-9 M, +9 M] screen coordinates
  var INV_TOL = 1e-4;

  var PRESETS = {
    m87: { spin: 0.90, inc_deg: 17.0, r_out: 14.0, theta_g: 3.83, name: "M87* (EHT 230 GHz)" },
    sgra: { spin: 0.94, inc_deg: 52.0, r_out: 14.0, theta_g: 5.03, name: "Sagittarius A*" },
    thorne_edge: { spin: 0.998, inc_deg: 85.0, r_out: 14.0, theta_g: 3.83, name: "Thorne Spin Bound (a=0.998)" },
    schwarzschild: { spin: 0.00, inc_deg: 78.0, r_out: 15.0, theta_g: 3.83, name: "Schwarzschild Limit (a=0)" }
  };

  var FIELDS = ["spin", "inc_deg", "r_out", "theta_g"];
  var viewMode = "full"; // full | n0 | subring | gfactor
  var rightMode = "vis"; // vis | pt
  var showBardeen = true;
  var isPaused = false;
  var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var plasmaTime = 0.0;
  var hoverPix = null;
  var lastCert = null;

  var NPIX = RES * RES;
  var bufCap = new Uint8Array(NPIX);
  var bufNcross = new Uint8Array(NPIX);
  var bufR0 = new Float32Array(NPIX), bufPhi0 = new Float32Array(NPIX), bufG0 = new Float32Array(NPIX);
  var bufR1 = new Float32Array(NPIX), bufPhi1 = new Float32Array(NPIX), bufG1 = new Float32Array(NPIX);
  var bufR2 = new Float32Array(NPIX), bufG2 = new Float32Array(NPIX);
  var bufHuErr = new Float32Array(NPIX);

  var offCv = document.createElement("canvas");
  offCv.width = RES;
  offCv.height = RES;
  var offCtx = offCv.getContext("2d");
  var imgData = offCtx.createImageData(RES, RES);

  var currentGeom = null;
  var visCurve = null;
  var bhBox = { x: 18, y: 30, size: 260 };

  function readParams() {
    var getN = function (id, def, lo, hi) {
      var val = parseFloat($("#kerr-" + id).value);
      if (!isFinite(val)) val = def;
      return Math.max(lo, Math.min(hi, val));
    };
    return {
      spin: getN("spin", 0.90, 0.0, 0.998),
      inc_deg: getN("inc_deg", 17.0, 4.0, 89.0),
      r_out: getN("r_out", 14.0, 8.0, 22.0),
      theta_g: getN("theta_g", 3.83, 1.0, 12.0)
    };
  }

  function applyParams(p) {
    FIELDS.forEach(function (k) {
      var el = $("#kerr-" + k);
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

  function kerrISCO(a) {
    var oneMa2 = Math.max(1e-12, 1.0 - a * a);
    var z1 = 1.0 + Math.cbrt(oneMa2) * (Math.cbrt(1.0 + a) + Math.cbrt(1.0 - a));
    var z2 = Math.sqrt(3.0 * a * a + z1 * z1);
    return 3.0 + z2 - Math.sqrt(Math.max(0.0, (3.0 - z1) * (3.0 + z1 + 2.0 * z2)));
  }

  function kerrEfficiency(rIsco) {
    return 1.0 - Math.sqrt(Math.max(0.0, 1.0 - 2.0 / (3.0 * rIsco)));
  }

  function cunninghamG(r, a, lam) {
    var r15 = r * Math.sqrt(r);
    var omegaK = 1.0 / (r15 + a);
    var numSq = 1.0 - 3.0 / r + (2.0 * a) / r15;
    if (numSq <= 1e-6) return 0.0;
    var oneMinusLam = 1.0 - lam * omegaK;
    if (oneMinusLam <= 1e-4) return 0.0;
    var utFactor = 1.0 + a / r15;
    return Math.sqrt(numSq) / (utFactor * oneMinusLam);
  }

  function pageThorneFlux(r, a, rIsco) {
    if (!(r > rIsco) || !isFinite(r)) return 0.0;
    var x = Math.sqrt(r);
    var x0 = Math.sqrt(rIsco);
    var x3p = x * x * x;
    if (Math.abs(a) < 1e-7) {
      var s3 = Math.sqrt(3.0);
      var br0 = (x - x0) - 0.5 * s3 * Math.log(((x - s3) / (x + s3)) * ((x0 + s3) / (x0 - s3)));
      var denom0 = 2.0 * x * x * x * x * (x3p - 3.0 * x);
      return denom0 > 0.0 ? Math.max(0.0, (3.0 / denom0) * br0) : 0.0;
    }
    var alpha = Math.acos(Math.max(-1.0, Math.min(1.0, a))) / 3.0;
    var x1 = 2.0 * Math.cos(alpha - Math.PI / 3.0);
    var x2 = 2.0 * Math.cos(alpha + Math.PI / 3.0);
    var x3 = -2.0 * Math.cos(alpha);
    var term1 = (3.0 * (x1 - a) * (x1 - a)) / (x1 * (x1 - x2) * (x1 - x3)) * Math.log((x - x1) / (x0 - x1));
    var term2 = (3.0 * (x2 - a) * (x2 - a)) / (x2 * (x2 - x1) * (x2 - x3)) * Math.log((x - x2) / (x0 - x2));
    var term3 = (3.0 * (x3 - a) * (x3 - a)) / (x3 * (x3 - x1) * (x3 - x2)) * Math.log((x - x3) / (x0 - x3));
    var br = (x - x0) - 1.5 * a * Math.log(x / x0) - term1 - term2 - term3;
    var denom = 2.0 * x * x * x * x * (x3p - 3.0 * x + 2.0 * a);
    return denom > 0.0 ? Math.max(0.0, (3.0 / denom) * br) : 0.0;
  }

  function computePTReference(a, rIsco, rOut) {
    var rMaxSearch = Math.max(rOut, 3.5 * rIsco);
    var nScan = 400;
    var fPeak = 0.0, rPeak = rIsco * 1.5;
    for (var i = 1; i <= nScan; i++) {
      var r = rIsco * Math.pow(rMaxSearch / rIsco, i / nScan);
      var f = pageThorneFlux(r, a, rIsco);
      if (f > fPeak) { fPeak = f; rPeak = r; }
    }
    // Refine peak with narrow golden-section search around bracket
    var lo = Math.max(rIsco * 1.0001, rPeak * 0.94);
    var hi = Math.min(rMaxSearch, rPeak * 1.06);
    var phiG = 0.6180339887498949;
    var c = hi - phiG * (hi - lo), d = lo + phiG * (hi - lo);
    var fc = pageThorneFlux(c, a, rIsco), fd = pageThorneFlux(d, a, rIsco);
    for (var it = 0; it < 28; it++) {
      if (fc < fd) { lo = c; c = d; fc = fd; d = lo + phiG * (hi - lo); fd = pageThorneFlux(d, a, rIsco); }
      else { hi = d; d = c; fd = fc; c = hi - phiG * (hi - lo); fc = pageThorneFlux(c, a, rIsco); }
    }
    rPeak = 0.5 * (lo + hi);
    fPeak = Math.max(1e-18, pageThorneFlux(rPeak, a, rIsco));

    // Newtonian comparison r^{-3}(1 - sqrt(r_isco / r)), analytic peak at r = (49/36)*r_isco
    var rPeakNewt = (49.0 / 36.0) * rIsco;
    var fPeakNewt = (1.0 - Math.sqrt(rIsco / rPeakNewt)) / (rPeakNewt * rPeakNewt * rPeakNewt);
    var pts = [];
    var nProf = 96;
    for (var k = 0; k <= nProf; k++) {
      var rk = rIsco + ((rOut - rIsco) * k) / nProf;
      var fk = pageThorneFlux(rk, a, rIsco) / fPeak;
      var fn = rk > rIsco ? ((1.0 - Math.sqrt(rIsco / rk)) / (rk * rk * rk)) / fPeakNewt : 0.0;
      pts.push({ r: rk, ptNorm: fk, newtNorm: fn });
    }
    return {
      rPeak: rPeak,
      fPeak: fPeak,
      fAtIsco: pageThorneFlux(rIsco, a, rIsco),
      etaNt: kerrEfficiency(rIsco),
      pts: pts
    };
  }

  function bardeenCriticalCurve(a, incDeg) {
    var th0 = (incDeg * Math.PI) / 180.0;
    var st = Math.sin(th0), ct = Math.cos(th0);
    var upper = [];
    if (a < 1e-6) {
      var R = Math.sqrt(27.0);
      for (var k = 0; k <= 120; k++) {
        var ph = (Math.PI * k) / 120;
        upper.push([R * Math.cos(ph), R * Math.sin(ph)]);
      }
      return { upper: upper, aLeft: -R, aRight: R, bTop: R };
    }
    var rpMin = 2.0 * (1.0 + Math.cos((2.0 / 3.0) * Math.acos(-a)));
    var rpMax = 2.0 * (1.0 + Math.cos((2.0 / 3.0) * Math.acos(a)));
    var nSample = 2000;
    var aLeft = 1e9, aRight = -1e9, bTop = 0.0;
    var raw = [];
    for (var i = 0; i <= nSample; i++) {
      var rp = rpMin + ((rpMax - rpMin) * i) / nSample;
      var xi = -(rp * rp * (rp - 3.0) + a * a * (rp + 1.0)) / (a * (rp - 1.0));
      var eta = -(rp * rp * rp * (rp * (rp - 3.0) * (rp - 3.0) - 4.0 * a * a)) / (a * a * (rp - 1.0) * (rp - 1.0));
      var b2 = eta + a * a * ct * ct - (xi * xi * ct * ct) / (st * st);
      if (b2 >= 0.0) {
        var alp = -xi / st;
        var bet = Math.sqrt(b2);
        if (alp < aLeft) aLeft = alp;
        if (alp > aRight) aRight = alp;
        if (bet > bTop) bTop = bet;
        raw.push([alp, bet]);
      }
    }
    var stride = Math.max(1, Math.floor(raw.length / 140));
    for (var m = 0; m < raw.length; m += stride) upper.push(raw[m]);
    if (raw.length > 0) upper.push(raw[raw.length - 1]);
    return { upper: upper, aLeft: aLeft, aRight: aRight, bTop: bTop };
  }

  function raytraceKerr(p) {
    var a = p.spin;
    var th0 = (p.inc_deg * Math.PI) / 180.0;
    var st = Math.sin(th0), ct = Math.cos(th0);
    var rPlus = 1.0 + Math.sqrt(Math.max(0.0, 1.0 - a * a));
    var rIsco = kerrISCO(a);
    var ptRef = computePTReference(a, rIsco, p.r_out);
    var rOut = p.r_out;
    var uHor = 1.0 / (rPlus * 1.006);
    var a2 = a * a;

    var maxHuGlobal = 0.0;
    var maxGGlobal = 0.0, minGGlobal = 10.0;
    var capturedCount = 0, subringCount = 0;

    for (var py = 0; py < RES; py++) {
      var beta = (0.5 - (py + 0.5) / RES) * FOV;
      var dm0 = beta * st;
      for (var px = 0; px < RES; px++) {
        var alpha = ((px + 0.5) / RES - 0.5) * FOV;
        var kIdx = py * RES + px;

        var lam = -alpha * st;
        var eta = beta * beta + ct * ct * (alpha * alpha - a2);
        var c2u = a2 - lam * lam - eta;
        var c3u = 2.0 * ((lam - a) * (lam - a) + eta);
        var c4u = -a2 * eta;
        var c2m = -(eta + lam * lam - a2);
        var c4m = -a2;

        var u = 0.0, du = 1.0;
        var m = ct, dm = dm0;
        var phi = 0.0;
        var hBase = 0.020 / (1.0 + 0.06 * Math.sqrt(Math.max(0.0, -c2u)));

        var r0 = 0.0, p0 = 0.0, g0 = 0.0;
        var r1 = 0.0, p1 = 0.0, g1 = 0.0;
        var r2 = 0.0, g2 = 0.0;
        var nCross = 0;
        var cap = 0;
        var maxHu = 0.0;

        for (var step = 0; step < 900; step++) {
          var h = hBase / (1.0 + 6.0 * u * u);

          var k1u = du, k1du = u * (c2u + u * (1.5 * c3u + 2.0 * c4u * u));
          var k1m = dm, k1dm = m * (c2m + 2.0 * c4m * m * m);

          var u2 = u + 0.5 * h * k1u, du2 = du + 0.5 * h * k1du;
          var m2 = m + 0.5 * h * k1m, dm2 = dm + 0.5 * h * k1dm;
          var k2u = du2, k2du = u2 * (c2u + u2 * (1.5 * c3u + 2.0 * c4u * u2));
          var k2m = dm2, k2dm = m2 * (c2m + 2.0 * c4m * m2 * m2);

          var u3 = u + 0.5 * h * k2u, du3 = du + 0.5 * h * k2du;
          var m3 = m + 0.5 * h * k2m, dm3 = dm + 0.5 * h * k2dm;
          var k3u = du3, k3du = u3 * (c2u + u3 * (1.5 * c3u + 2.0 * c4u * u3));
          var k3m = dm3, k3dm = m3 * (c2m + 2.0 * c4m * m3 * m3);

          var u4 = u + h * k3u, du4 = du + h * k3du;
          var m4 = m + h * k3m, dm4 = dm + h * k3dm;
          var k4u = du4, k4du = u4 * (c2u + u4 * (1.5 * c3u + 2.0 * c4u * u4));
          var k4m = dm4, k4dm = m4 * (c2m + 2.0 * c4m * m4 * m4);

          var uPrev = u, mPrev = m, phiPrev = phi;
          u += (h / 6.0) * (k1u + 2.0 * k2u + 2.0 * k3u + k4u);
          du += (h / 6.0) * (k1du + 2.0 * k2du + 2.0 * k3du + k4du);
          m += (h / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m);
          dm += (h / 6.0) * (k1dm + 2.0 * k2dm + 2.0 * k3dm + k4dm);

          var um = 0.5 * (uPrev + u);
          var mm = 0.5 * (mPrev + m);
          var sin2m = Math.max(1e-4, 1.0 - mm * mm);
          var delU = Math.max(1e-4, 1.0 - 2.0 * um + a2 * um * um);
          var dphi = lam / sin2m + (a * (2.0 * um - a * lam * um * um)) / delU;
          phi += h * dphi;

          if (step > 0 && mPrev * m <= 0.0) {
            var frac = Math.abs(mPrev) / Math.max(1e-12, Math.abs(mPrev) + Math.abs(m));
            var uHit = uPrev + frac * (u - uPrev);
            var phiHit = phiPrev + frac * (phi - phiPrev);
            if (uHit > 1e-4 && uHit < uHor) {
              var rHit = 1.0 / uHit;
              // Page-Thorne zero-torque boundary condition: no emission inside r_ISCO
              if (rHit > rIsco && rHit <= rOut) {
                var gf = cunninghamG(rHit, a, lam);
                if (gf > maxGGlobal) maxGGlobal = gf;
                if (gf > 0.05 && gf < minGGlobal) minGGlobal = gf;
                if (nCross === 0) { r0 = rHit; p0 = phiHit; g0 = gf; }
                else if (nCross === 1) { r1 = rHit; p1 = phiHit; g1 = gf; subringCount++; }
                else if (nCross === 2) { r2 = rHit; g2 = gf; }
              }
            }
            nCross++;
            if (nCross >= 3) break;
          }

          if (step % 8 === 0 && u > 0.02) {
            var hu = Math.abs(du * du - (1.0 + u * u * (c2u + u * (c3u + u * c4u))));
            if (hu > maxHu) maxHu = hu;
          }
          if (u >= uHor) { cap = 1; capturedCount++; break; }
          if (u < 0.0 && du < 0.0) break;
        }

        if (maxHu > maxHuGlobal) maxHuGlobal = maxHu;
        bufCap[kIdx] = cap;
        bufNcross[kIdx] = nCross;
        bufR0[kIdx] = r0; bufPhi0[kIdx] = p0; bufG0[kIdx] = g0;
        bufR1[kIdx] = r1; bufPhi1[kIdx] = p1; bufG1[kIdx] = g1;
        bufR2[kIdx] = r2; bufG2[kIdx] = g2;
        bufHuErr[kIdx] = maxHu;
      }
    }

    var bard = bardeenCriticalCurve(a, p.inc_deg);
    var dShadowAsym = (bard.aRight - bard.aLeft) * p.theta_g;
    return {
      params: p,
      rPlus: rPlus,
      rIsco: rIsco,
      pt: ptRef,
      bardeen: bard,
      dShadowUas: dShadowAsym,
      shadowShiftM: 0.5 * (bard.aRight + bard.aLeft),
      maxHuGlobal: maxHuGlobal,
      maxG: maxGGlobal,
      minG: minGGlobal < 9 ? minGGlobal : 1.0,
      capturedFrac: capturedCount / NPIX,
      subringPixels: subringCount
    };
  }

  function diskEmissivity(r, phi, t, rIsco, rOut, a, fPeak) {
    if (r <= rIsco || r > rOut) return 0.0;
    var fNorm = pageThorneFlux(r, a, rIsco) / Math.max(1e-18, fPeak);
    if (fNorm <= 0.0) return 0.0;
    var x = r / rIsco;
    var omegaK = 1.0 / (r * Math.sqrt(r) + a);
    var phRot = phi - omegaK * t;
    var lx = Math.log(Math.max(1.0, x));
    var shear = 1.0 + 0.14 * Math.cos(2.0 * phRot + 2.6 * lx) + 0.08 * Math.sin(3.0 * phRot - 3.8 * lx + 0.4 * r);
    return fNorm * Math.max(0.25, shear);
  }

  function shadeFrame(t) {
    if (!currentGeom) return;
    var p = currentGeom.params;
    var rIsco = currentGeom.rIsco, rOut = p.r_out, a = p.spin, fPeak = currentGeom.pt.fPeak;
    var data = imgData.data;

    var projX = new Float64Array(RES);
    var projY = new Float64Array(RES);
    var projRingX = new Float64Array(RES);
    var fluxTot = 0.0, fluxRing = 0.0;

    for (var py = 0; py < RES; py++) {
      for (var px = 0; px < RES; px++) {
        var k = py * RES + px;
        var i0 = 0.0, i1 = 0.0, i2 = 0.0;
        var r0 = bufR0[k], g0 = bufG0[k];
        if (r0 > rIsco && g0 > 0.0) {
          var g04 = g0 * g0 * g0 * g0;
          i0 = diskEmissivity(r0, bufPhi0[k], t, rIsco, rOut, a, fPeak) * g04;
        }
        var r1 = bufR1[k], g1 = bufG1[k];
        if (r1 > rIsco && g1 > 0.0) {
          var g14 = g1 * g1 * g1 * g1;
          i1 = diskEmissivity(r1, bufPhi1[k], t, rIsco, rOut, a, fPeak) * g14 * 1.15;
        }
        var r2 = bufR2[k], g2 = bufG2[k];
        if (r2 > rIsco && g2 > 0.0) {
          var g24 = g2 * g2 * g2 * g2;
          i2 = diskEmissivity(r2, 0.0, t, rIsco, rOut, a, fPeak) * g24 * 0.9;
        }

        var iSub = i1 + i2;
        var iTot = i0 + iSub;
        projX[px] += iTot;
        projY[py] += iTot;
        projRingX[px] += iSub;
        fluxTot += iTot;
        fluxRing += iSub;

        var R = 6, G = 5, B = 5;
        if (viewMode === "gfactor") {
          var gShow = g0 > 0 ? g0 : g1;
          if (bufCap[k] && gShow <= 0) {
            R = 5; G = 4; B = 4;
          } else if (gShow > 0) {
            var s = Math.max(-1, Math.min(1, (gShow - 1.0) * 1.8));
            if (s >= 0) {
              R = Math.round(212 * (1 - s) + 110 * s);
              G = Math.round(155 * (1 - s) + 231 * s);
              B = Math.round(84 * (1 - s) + 183 * s);
            } else {
              var u = -s;
              R = Math.round(212 * (1 - u) + 190 * u);
              G = Math.round(155 * (1 - u) + 45 * u);
              B = Math.round(84 * (1 - u) + 42 * u);
            }
          }
        } else {
          var val = viewMode === "n0" ? i0 : (viewMode === "subring" ? iSub * 1.8 : iTot);
          var tone = 1.0 - Math.exp(-val * 2.2);
          if (tone < 0.35) {
            var u1 = tone / 0.35;
            R = Math.round(7 + u1 * 148); G = Math.round(6 + u1 * 38); B = Math.round(5 + u1 * 12);
          } else if (tone < 0.75) {
            var u2 = (tone - 0.35) / 0.40;
            R = Math.round(155 + u2 * 89); G = Math.round(44 + u2 * 146); B = Math.round(17 + u2 * 70);
          } else {
            var u3 = (tone - 0.75) / 0.25;
            R = Math.round(244 + u3 * 11); G = Math.round(190 + u3 * 58); B = Math.round(87 + u3 * 135);
          }
        }
        var o = k * 4;
        data[o] = R; data[o + 1] = G; data[o + 2] = B; data[o + 3] = 255;
      }
    }
    offCtx.putImageData(imgData, 0, 0);

    if (!visCurve || Math.abs(t) < 0.05) {
      var uasToRad = Math.PI / (180.0 * 3600.0 * 1e6);
      var thetaG = p.theta_g;
      var dAlpha = FOV / RES;
      var nB = 72;
      var bArr = [], vH = [], vV = [], vRing = [];
      var invTot = 1.0 / Math.max(1e-12, fluxTot);
      var invRing = 1.0 / Math.max(1e-12, fluxRing);
      for (var bi = 0; bi <= nB; bi++) {
        var bGl = (28.0 * bi) / nB;
        var bRad = bGl * 1e9 * uasToRad * thetaG;
        var reH = 0, imH = 0, reV = 0, imV = 0, reR = 0, imR = 0;
        for (var q = 0; q < RES; q++) {
          var coord = ((q + 0.5) * dAlpha) - 0.5 * FOV;
          var ang = -2.0 * Math.PI * bRad * coord;
          var cs = Math.cos(ang), sn = Math.sin(ang);
          reH += projX[q] * cs; imH += projX[q] * sn;
          reV += projY[q] * cs; imV += projY[q] * sn;
          reR += projRingX[q] * cs; imR += projRingX[q] * sn;
        }
        bArr.push(bGl);
        vH.push(Math.hypot(reH, imH) * invTot);
        vV.push(Math.hypot(reV, imV) * invTot);
        vRing.push(Math.hypot(reR, imR) * invRing * (fluxRing * invTot));
      }
      visCurve = { b: bArr, vH: vH, vV: vV, vRing: vRing, ringFrac: fluxRing * invTot };
    }
  }

  function drawCanvas() {
    var cv = $("#kerr-cv");
    if (!cv || !currentGeom) return;
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var W = cv.clientWidth || 720;
    var stacked = W < 500;
    var H = stacked ? 540 : 335;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) {
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      cv.style.height = H + "px";
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var size = stacked ? Math.min(230, W - 36) : Math.min(H - 64, Math.floor(W * 0.48));
    var bx = stacked ? Math.floor((W - size) * 0.5) : 18;
    var by = 32;
    bhBox = { x: bx, y: by, size: size };

    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(offCv, bx, by, size, size);

    if (showBardeen && currentGeom.bardeen.upper.length > 2) {
      var up = currentGeom.bardeen.upper;
      var toPx = function (alp) { return bx + ((alp / FOV) + 0.5) * size; };
      var toPy = function (bet) { return by + (0.5 - (bet / FOV)) * size; };
      ctx.strokeStyle = "rgba(110, 231, 183, 0.88)";
      ctx.lineWidth = 1.45;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      for (var i = 0; i < up.length; i++) {
        if (i === 0) ctx.moveTo(toPx(up[i][0]), toPy(up[i][1]));
        else ctx.lineTo(toPx(up[i][0]), toPy(up[i][1]));
      }
      for (var j = up.length - 1; j >= 0; j--) {
        ctx.lineTo(toPx(up[j][0]), toPy(-up[j][1]));
      }
      ctx.closePath();
      ctx.stroke();
      ctx.setLineDash([]);
    }

    if (hoverPix) {
      var hx = bx + ((hoverPix.px + 0.5) / RES) * size;
      var hy = by + ((hoverPix.py + 0.5) / RES) * size;
      ctx.strokeStyle = "#fff5dc";
      ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.arc(hx, hy, 5, 0, Math.PI * 2); ctx.stroke();
    }

    ctx.strokeStyle = "rgba(212,155,84,0.4)";
    ctx.lineWidth = 1;
    ctx.strokeRect(bx, by, size, size);

    ctx.fillStyle = "#f4be57";
    ctx.font = "600 10.5px ui-monospace, monospace";
    ctx.fillText("Kerr Null Image (Bardeen Curve: teal)", bx, 18);
    ctx.fillStyle = "#b5aca0";
    ctx.font = "9.5px ui-monospace, monospace";
    ctx.fillText("α∈[−9M,+9M] · a/M=" + currentGeom.params.spin.toFixed(3) + " · θ₀=" + currentGeom.params.inc_deg.toFixed(0) + "°", bx, by + size + 16);

    var rX = stacked ? 38 : bx + size + 40;
    var rW = stacked ? (W - 56) : (W - rX - 18);
    var rY = stacked ? (by + size + 52) : by;
    var rH = stacked ? (H - rY - 26) : size;
    var titleY = stacked ? (rY - 12) : 18;

    if (rW > 110 && rH > 80) {
      ctx.strokeStyle = "rgba(212,155,84,0.12)";
      ctx.lineWidth = 1;
      for (var g2 = 0; g2 <= 3; g2++) {
        var gy2 = rY + (g2 * rH) / 3;
        ctx.beginPath(); ctx.moveTo(rX, gy2); ctx.lineTo(rX + rW, gy2); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(255,255,255,0.22)";
      ctx.beginPath(); ctx.moveTo(rX, rY); ctx.lineTo(rX, rY + rH); ctx.lineTo(rX + rW, rY + rH); ctx.stroke();

      if (rightMode === "pt") {
        var pt = currentGeom.pt;
        var rOut = currentGeom.params.r_out;
        var pxR = function (rr) { return rX + (rr / rOut) * rW; };
        var pyF = function (fn) { return rY + rH - Math.max(0.0, Math.min(1.05, fn)) * (rH - 12); };

        var iscoX = pxR(currentGeom.rIsco);
        ctx.fillStyle = "rgba(248, 113, 113, 0.08)";
        ctx.fillRect(rX, rY, iscoX - rX, rH);
        ctx.setLineDash([3, 3]);
        ctx.strokeStyle = "rgba(248, 113, 113, 0.65)";
        ctx.beginPath(); ctx.moveTo(iscoX, rY); ctx.lineTo(iscoX, rY + rH); ctx.stroke();
        ctx.setLineDash([]);

        // Newtonian dashed comparison curve
        ctx.strokeStyle = "rgba(110, 231, 183, 0.72)";
        ctx.lineWidth = 1.4;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        for (var pn = 0; pn < pt.pts.length; pn++) {
          var xn = pxR(pt.pts[pn].r), yn = pyF(pt.pts[pn].newtNorm);
          if (pn === 0) ctx.moveTo(xn, yn); else ctx.lineTo(xn, yn);
        }
        ctx.stroke();
        ctx.setLineDash([]);

        // Page-Thorne (1974) closed-form curve
        ctx.strokeStyle = "#f4be57";
        ctx.lineWidth = 2.1;
        ctx.beginPath();
        for (var pk = 0; pk < pt.pts.length; pk++) {
          var xp = pxR(pt.pts[pk].r), yp = pyF(pt.pts[pk].ptNorm);
          if (pk === 0) ctx.moveTo(xp, yp); else ctx.lineTo(xp, yp);
        }
        ctx.stroke();

        var peakX = pxR(pt.rPeak), peakY = pyF(1.0);
        ctx.fillStyle = "#f4be57";
        ctx.beginPath(); ctx.arc(peakX, peakY, 3.8, 0, Math.PI * 2); ctx.fill();

        ctx.fillStyle = "#f4be57";
        ctx.font = (stacked ? "600 9.5px" : "600 10.5px") + " ui-monospace, monospace";
        ctx.fillText(stacked ? "Page–Thorne F_PT vs Newtonian" : "Page–Thorne F_PT(r)/F_max (amber) vs Newtonian (teal)", rX, titleY);
        ctx.fillStyle = "#b5aca0";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText("1.0", rX - 24, rY + 14);
        ctx.fillText("0.5", rX - 24, rY + rH * 0.5 + 4);
        ctx.fillText("0.0", rX - 24, rY + rH);
        ctx.fillText("0 M", rX, rY + rH + 16);
        ctx.fillStyle = "#f87171";
        ctx.fillText("r_ISCO=" + currentGeom.rIsco.toFixed(2) + "M", iscoX - rX > 66 ? iscoX - 62 : Math.min(rX + rW - 76, iscoX + 4), rY + rH - 8);
        ctx.fillStyle = "#b5aca0";
        ctx.fillText("r_out=" + rOut.toFixed(0) + "M", rX + rW - 58, rY + rH + 16);
      } else if (visCurve) {
        var bMax = 28.0;
        var pxB = function (b) { return rX + (b / bMax) * rW; };
        var pyV = function (v) {
          var lv = Math.log10(Math.max(1e-3, v));
          return rY + ((-lv) / 3.0) * rH;
        };

        var ehtX = pxB(9.0);
        ctx.fillStyle = "rgba(212,155,84,0.06)";
        ctx.fillRect(rX, rY, ehtX - rX, rH);
        ctx.setLineDash([3, 3]);
        ctx.strokeStyle = "rgba(244,190,87,0.55)";
        ctx.beginPath(); ctx.moveTo(ehtX, rY); ctx.lineTo(ehtX, rY + rH); ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = "#f4be57";
        ctx.font = "9px ui-monospace, monospace";
        ctx.fillText("EHT 9 Gλ", rX + 4, rY + 12);
        ctx.fillStyle = "#6ee7b7";
        ctx.fillText("Space VLBI (n=1)", ehtX + 5, rY + 12);

        var drawVis = function (arr, col, lw, dash) {
          ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash || []);
          ctx.beginPath();
          for (var q = 0; q < arr.length; q++) {
            var vx = pxB(visCurve.b[q]), vy = pyV(arr[q]);
            if (q === 0) ctx.moveTo(vx, vy); else ctx.lineTo(vx, vy);
          }
          ctx.stroke();
          ctx.setLineDash([]);
        };
        drawVis(visCurve.vV, "rgba(252,165,165,0.68)", 1.3, [3, 3]);
        drawVis(visCurve.vH, "#f4be57", 2.0, []);
        drawVis(visCurve.vRing, "#6ee7b7", 1.75, []);

        ctx.fillStyle = "#f4be57";
        ctx.font = "600 10.5px ui-monospace, monospace";
        ctx.fillText("EHT Visibility log₁₀|V(b)| (E-W amber, n≥1 teal)", rX, titleY);
        ctx.fillStyle = "#b5aca0";
        ctx.font = "9.5px ui-monospace, monospace";
        ctx.fillText("10⁰", rX - 24, rY + 8);
        ctx.fillText("10⁻¹", rX - 28, rY + rH / 3 + 4);
        ctx.fillText("10⁻²", rX - 28, rY + (2 * rH) / 3 + 4);
        ctx.fillText("10⁻³", rX - 28, rY + rH);
        ctx.fillText("0 Gλ", rX, rY + rH + 16);
        ctx.fillText("28 Gλ", rX + rW - 32, rY + rH + 16);
      }
    }
  }

  function updateUI() {
    if (!currentGeom) return;
    var p = currentGeom.params, b = currentGeom.bardeen, pt = currentGeom.pt;
    var pill = $("#kerr-status-pill");
    var passed = isFinite(currentGeom.maxHuGlobal) && currentGeom.maxHuGlobal < INV_TOL;
    pill.textContent = (passed ? "PASS" : "FAIL") + " · max |H_u| = " + currentGeom.maxHuGlobal.toExponential(2) + " (< 1e-4) · Page–Thorne disk";
    pill.className = "of-pill " + (passed ? "is-ok" : "is-warn");

    $("#kerr-out-horiz").textContent = currentGeom.rPlus.toFixed(4) + " M / " + currentGeom.rIsco.toFixed(4) + " M";
    $("#kerr-out-shadow").textContent = "[" + b.aLeft.toFixed(3) + ", +" + b.aRight.toFixed(3) + "] M";
    $("#kerr-out-uas").textContent = currentGeom.dShadowUas.toFixed(2) + " μas (shift +" + currentGeom.shadowShiftM.toFixed(3) + " M)";
    $("#kerr-out-doppler").textContent = currentGeom.maxG.toFixed(3) + " / " + currentGeom.minG.toFixed(3);
    $("#kerr-out-ring").textContent = visCurve ? (visCurve.ringFrac * 100).toFixed(1) + "% flux (" + currentGeom.subringPixels + " px)" : "0.0% flux";
    $("#kerr-out-inv").textContent = currentGeom.maxHuGlobal.toExponential(2);
    $("#kerr-pt-bar").textContent =
      "Page–Thorne (1974): F_PT(r_ISCO) = " + pt.fAtIsco.toFixed(4) +
      " · η_NT = " + (pt.etaNt * 100).toFixed(2) + "%" +
      " · r_peak = " + pt.rPeak.toFixed(3) + " M (" + (pt.rPeak / currentGeom.rIsco).toFixed(3) + " r_ISCO)" +
      " · F_max = " + pt.fPeak.toExponential(3);

    var lines = [
      "\\begin{tabular}{@{}lll@{}}",
      "\\toprule",
      "Relativistic Observable ($a/M=" + p.spin.toFixed(3) + ",\\; \\theta_0=" + p.inc_deg.toFixed(1) + "^\\circ$) & Value & Analytic Reference \\\\",
      "\\midrule",
      "Event Horizon / Prograde ISCO & $" + currentGeom.rPlus.toFixed(4) + "\\,M\\; /\\; " + currentGeom.rIsco.toFixed(4) + "\\,M$ & Bardeen--Press--Teukolsky \\\\",
      "Radiative Efficiency / Flux Peak & $" + (pt.etaNt * 100).toFixed(2) + "\\%\\; /\\; " + pt.rPeak.toFixed(3) + "\\,M$ & Page--Thorne (1974), $F(r_{\\mathrm{ISCO}})=0$ \\\\",
      "Shadow Horizontal Span $[\\alpha_{\\min}, \\alpha_{\\max}]$ & $[" + b.aLeft.toFixed(4) + ",\\; +" + b.aRight.toFixed(4) + "]\\,M$ & Bardeen (1973) \\\\",
      "Angular Shadow Diameter ($\\theta_g=" + p.theta_g.toFixed(2) + "\\,\\mu$as) & $" + currentGeom.dShadowUas.toFixed(2) + "\\,\\mu\\mathrm{as}$ & EHT 230 GHz scale \\\\",
      "Cunningham Redshift $(g_{\\max}, g_{\\min})$ & $(" + currentGeom.maxG.toFixed(3) + ",\\; " + currentGeom.minG.toFixed(3) + ")$ & Cunningham (1975) $u^t(1-\\lambda\\Omega_K)$ \\\\",
      "Photon Subring Flux Share ($n\\ge 1$) & $" + (visCurve ? (visCurve.ringFrac * 100).toFixed(2) : "0.00") + "\\%$ & Space-VLBI $>15\\,\\mathrm{G}\\lambda$ \\\\",
      "\\bottomrule",
      "\\end{tabular}"
    ];
    $("#kerr-latex").textContent = lines.join("\n");
  }

  var shaGen = 0;
  function computeSha() {
    var g = ++shaGen;
    if (!currentGeom) return;
    var pt = currentGeom.pt;
    var payload = {
      schema: "periastra.workbench.kerr_geodesic_raytracer.v2",
      parameters: currentGeom.params,
      resolution: RES,
      r_plus_m: Number(currentGeom.rPlus.toFixed(6)),
      r_isco_m: Number(currentGeom.rIsco.toFixed(6)),
      eta_nt: Number(pt.etaNt.toFixed(6)),
      pt_r_peak_m: Number(pt.rPeak.toFixed(6)),
      pt_f_peak: Number(pt.fPeak.toExponential(6)),
      pt_f_at_isco: 0,
      bardeen_alpha_bounds_m: [Number(currentGeom.bardeen.aLeft.toFixed(6)), Number(currentGeom.bardeen.aRight.toFixed(6))],
      shadow_diameter_uas: Number(currentGeom.dShadowUas.toFixed(4)),
      max_redshift_g: Number(currentGeom.maxG.toFixed(5)),
      min_redshift_g: Number(currentGeom.minG.toFixed(5)),
      subring_flux_fraction: visCurve ? Number(visCurve.ringFrac.toFixed(5)) : 0,
      max_null_hamiltonian_err: Number(currentGeom.maxHuGlobal.toExponential(4)),
      null_invariant_tol: INV_TOL,
      null_invariant_pass: currentGeom.maxHuGlobal < INV_TOL
    };
    if (window.crypto && window.crypto.subtle) {
      window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(payload))).then(function (buf) {
        if (g !== shaGen) return;
        var hex = Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
        lastCert = { payload: payload, sha256: hex };
        $("#kerr-sha").textContent = "WebCrypto SHA-256 checksum digest: " + hex;
      });
    } else {
      lastCert = { payload: payload, sha256: null };
      $("#kerr-sha").textContent = "WebCrypto SHA-256 checksum digest: unavailable in insecure context";
    }
  }

  function rebuildGeodesics() {
    var p = readParams();
    visCurve = null;
    currentGeom = raytraceKerr(p);
    shadeFrame(plasmaTime);
    updateUI();
    drawCanvas();
    computeSha();
  }

  var cvEl = $("#kerr-cv");
  if (cvEl) {
    cvEl.addEventListener("pointermove", function (ev) {
      var rect = cvEl.getBoundingClientRect();
      var x = ev.clientX - rect.left, y = ev.clientY - rect.top;
      if (x < bhBox.x || x > bhBox.x + bhBox.size || y < bhBox.y || y > bhBox.y + bhBox.size) {
        hoverPix = null;
        return;
      }
      var px = Math.max(0, Math.min(RES - 1, Math.floor(((x - bhBox.x) / bhBox.size) * RES)));
      var py = Math.max(0, Math.min(RES - 1, Math.floor(((y - bhBox.y) / bhBox.size) * RES)));
      hoverPix = { px: px, py: py };
      var k = py * RES + px;
      var alp = ((px + 0.5) / RES - 0.5) * FOV;
      var bet = (0.5 - (py + 0.5) / RES) * FOV;
      var p = currentGeom.params;
      var th0 = (p.inc_deg * Math.PI) / 180.0;
      var lam = -alp * Math.sin(th0);
      var eta = bet * bet + Math.cos(th0) * Math.cos(th0) * (alp * alp - p.spin * p.spin);
      var ptNorm = bufR0[k] > currentGeom.rIsco
        ? (pageThorneFlux(bufR0[k], p.spin, currentGeom.rIsco) / currentGeom.pt.fPeak)
        : (bufR1[k] > currentGeom.rIsco ? (pageThorneFlux(bufR1[k], p.spin, currentGeom.rIsco) / currentGeom.pt.fPeak) : 0.0);
      var hitInfo = bufCap[k] ? "captured inside r_+"
        : (bufR0[k] > 0 ? "r₀=" + bufR0[k].toFixed(2) + "M, g₀=" + bufG0[k].toFixed(3) + ", F_PT/F_max=" + ptNorm.toFixed(3)
          : (bufR1[k] > 0 ? "n=1 ring r₁=" + bufR1[k].toFixed(2) + "M, g₁=" + bufG1[k].toFixed(3) : "escaped to infinity"));
      $("#kerr-probe").textContent = "Geodesic (α=" + alp.toFixed(2) + "M, β=" + bet.toFixed(2) + "M) · λ=" + lam.toFixed(2) + " · η=" + eta.toFixed(2)
        + " · n=" + bufNcross[k] + " · " + hitInfo + " · |H_u|=" + bufHuErr[k].toExponential(1);
    });
    cvEl.addEventListener("pointerleave", function () { hoverPix = null; });
  }

  $$("[data-kerr-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-kerr-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      applyParams(PRESETS[btn.getAttribute("data-kerr-preset")]);
      rebuildGeodesics();
    });
  });

  $$("[data-kerr-view]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      $$("[data-kerr-view]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      viewMode = btn.getAttribute("data-kerr-view") || "full";
      shadeFrame(plasmaTime);
      drawCanvas();
    });
  });

  FIELDS.forEach(function (id) {
    var el = $("#kerr-" + id);
    if (el) el.addEventListener("change", rebuildGeodesics);
  });

  $("#kerr-bardeen-toggle").addEventListener("click", function () {
    showBardeen = !showBardeen;
    $("#kerr-bardeen-toggle").textContent = showBardeen ? "Bardeen Curve: on" : "Bardeen Curve: off";
    drawCanvas();
  });

  $("#kerr-right-toggle").addEventListener("click", function () {
    rightMode = rightMode === "vis" ? "pt" : "vis";
    $("#kerr-right-toggle").textContent = rightMode === "vis" ? "Right Plot: EHT |V(b)|" : "Right Plot: Page–Thorne F(r)";
    drawCanvas();
  });

  $("#kerr-pause").addEventListener("click", function () {
    isPaused = !isPaused;
    $("#kerr-pause").textContent = isPaused ? "Resume Plasma Orbit" : "Pause Plasma Orbit";
  });

  $("#kerr-share-url").addEventListener("click", function () {
    var p = readParams();
    var qs = new URLSearchParams();
    FIELDS.forEach(function (k) { qs.set(k, String(p[k])); });
    var url = window.location.origin + window.location.pathname + "?" + qs.toString();
    var btn = $("#kerr-share-url");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, url, "URL Copied", "Copy Shareable URL");
  });

  $("#kerr-copy-latex").addEventListener("click", function () {
    var btn = $("#kerr-copy-latex");
    if (window.PeriastraCopy) window.PeriastraCopy.copyWithButtonFeedback(btn, $("#kerr-latex").textContent, "LaTeX Copied", "Copy LaTeX Table");
  });

  $("#kerr-dl-csv").addEventListener("click", function () {
    if (!visCurve) return;
    var rows = ["baseline_Glambda,V_horiz_norm,V_vert_norm,V_subring_norm"];
    for (var i = 0; i < visCurve.b.length; i++) {
      rows.push([visCurve.b[i].toFixed(3), visCurve.vH[i].toExponential(6), visCurve.vV[i].toExponential(6), visCurve.vRing[i].toExponential(6)].join(","));
    }
    var blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "kerr-eht-visibility-spectrum.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  $("#kerr-dl-json").addEventListener("click", function () {
    if (!lastCert) return;
    var blob = new Blob([JSON.stringify(lastCert, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "kerr-shadow-summary.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  var lastTs = performance.now();
  function rafLoop(ts) {
    var dt = Math.min(0.05, (ts - lastTs) / 1000.0);
    lastTs = ts;
    if (!isPaused && !reducedMotion && currentGeom) {
      plasmaTime += dt * 4.5;
      shadeFrame(plasmaTime);
      drawCanvas();
    }
    requestAnimationFrame(rafLoop);
  }

  loadFromQuery();
  rebuildGeodesics();
  requestAnimationFrame(rafLoop);
})();

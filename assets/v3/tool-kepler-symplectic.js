/* Periastra Workbench — Kepler Symplectic (Yoshida 4th / Velocity Verlet) & 1PN GR Propagator
 * Pure client-side float64 comparison of 4th-order Yoshida & 2nd-order Störmer-Verlet Symplectic
 * vs. Explicit Euler & Classic RK4 across eccentric Newtonian & 1PN Schwarzschild relativistic orbits.
 * Hamiltonian: H = 0.5*(vx^2 + vy^2) - 1/r - alpha_GR * L0^2 / r^3 (normalized mu = 1, a = 1).
 * Measures exact angular momentum conservation |dL/L0|, bounded Hamiltonian energy error |dE/E0|,
 * and numerical perihelion advance per orbit against Einstein's 1PN formula 6*pi*alpha_GR/(1 - e^2).
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-kepler-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  // Exact 4th-order Yoshida (1990) symplectic composition coefficients
  var CBRT2 = Math.cbrt(2.0);
  var Y_W1 = 1.0 / (2.0 - CBRT2);
  var Y_W0 = -CBRT2 / (2.0 - CBRT2);
  var Y_C = [0.5 * Y_W1, 0.5 * (Y_W0 + Y_W1), 0.5 * (Y_W0 + Y_W1), 0.5 * Y_W1];
  var Y_D = [Y_W1, Y_W0, Y_W1];

  var PRESETS = {
    rel_rosette: { ecc: 0.60, orbits: 25, stepsPerOrbit: 180, grAlpha: 0.0025, sym: "yoshida4", compare: "rk4" },
    gto: { ecc: 0.72, orbits: 40, stepsPerOrbit: 120, grAlpha: 0.0, sym: "yoshida4", compare: "euler" },
    molniya: { ecc: 0.74, orbits: 80, stepsPerOrbit: 180, grAlpha: 0.0, sym: "yoshida4", compare: "rk4" },
    leo_long: { ecc: 0.15, orbits: 150, stepsPerOrbit: 80, grAlpha: 0.0, sym: "verlet", compare: "euler" },
    comet_extreme: { ecc: 0.82, orbits: 30, stepsPerOrbit: 220, grAlpha: 0.001, sym: "yoshida4", compare: "rk4" }
  };

  function propagate(p) {
    var e = Math.max(0.0, Math.min(0.86, p.ecc));
    var grAlpha = Math.max(0.0, Math.min(0.006, p.grAlpha || 0.0));
    var dt = (2.0 * Math.PI) / p.stepsPerOrbit;
    var totalSteps = p.orbits * p.stepsPerOrbit;

    // Initial state at periapsis: r = 1 - e, v_y = sqrt((1 + e)/(1 - e))
    var x0 = 1.0 - e, y0 = 0.0;
    var vx0 = 0.0, vy0 = Math.sqrt((1.0 + e) / (1.0 - e));
    var L0 = x0 * vy0 - y0 * vx0;
    var grCoeff = grAlpha * L0 * L0;

    function energy(x, y, vx, vy) {
      var r = Math.hypot(x, y);
      return 0.5 * (vx * vx + vy * vy) - 1.0 / r - grCoeff / (r * r * r);
    }

    function accel(x, y) {
      var r2 = x * x + y * y;
      var r = Math.sqrt(r2);
      var r3 = r2 * r;
      var inv = -(1.0 / r3 + (3.0 * grCoeff) / (r3 * r2));
      return [x * inv, y * inv];
    }

    var E0 = energy(x0, y0, vx0, vy0);

    // 1. Symplectic state (4th-order Yoshida or 2nd-order Velocity Verlet)
    var sx = x0, sy = y0, svx = vx0, svy = vy0;
    var aInit = accel(sx, sy);
    var sax = aInit[0], say = aInit[1];

    // 2. Non-symplectic baseline (Explicit Euler or Classic RK4)
    var bx = x0, by = y0, bvx = vx0, bvy = vy0;

    var symPts = [{ x: sx, y: sy }];
    var basePts = [{ x: bx, y: by }];
    var driftSeries = [];
    var symMaxE = 0, symMaxL = 0, baseMaxE = 0, baseMaxL = 0;

    // Periapsis crossing detector with 3-point parabolic sub-step interpolation
    var prevR = Math.hypot(sx, sy);
    var prevPrevR = prevR;
    var prevAng = 0.0;
    var prevPrevAng = 0.0;
    var periAngles = [0.0];

    var stridePts = Math.max(1, Math.floor(totalSteps / 1100));
    var strideErr = Math.max(1, Math.floor(totalSteps / 140));

    for (var k = 1; k <= totalSteps; k++) {
      if (p.sym === "yoshida4") {
        for (var j = 0; j < 3; j++) {
          sx += Y_C[j] * dt * svx;
          sy += Y_C[j] * dt * svy;
          var ay = accel(sx, sy);
          svx += Y_D[j] * dt * ay[0];
          svy += Y_D[j] * dt * ay[1];
        }
        sx += Y_C[3] * dt * svx;
        sy += Y_C[3] * dt * svy;
      } else {
        svx += 0.5 * dt * sax;
        svy += 0.5 * dt * say;
        sx += dt * svx;
        sy += dt * svy;
        var aNew = accel(sx, sy);
        sax = aNew[0]; say = aNew[1];
        svx += 0.5 * dt * sax;
        svy += 0.5 * dt * say;
      }

      if (p.compare === "euler") {
        var ab = accel(bx, by);
        bx += dt * bvx;
        by += dt * bvy;
        bvx += dt * ab[0];
        bvy += dt * ab[1];
      } else {
        var a1 = accel(bx, by);
        var x2 = bx + 0.5 * dt * bvx, y2 = by + 0.5 * dt * bvy;
        var vx2 = bvx + 0.5 * dt * a1[0], vy2 = bvy + 0.5 * dt * a1[1];
        var a2 = accel(x2, y2);
        var x3 = bx + 0.5 * dt * vx2, y3 = by + 0.5 * dt * vy2;
        var vx3 = bvx + 0.5 * dt * a2[0], vy3 = bvy + 0.5 * dt * a2[1];
        var a3 = accel(x3, y3);
        var x4 = bx + dt * vx3, y4 = by + dt * vy3;
        var vx4 = bvx + dt * a3[0], vy4 = bvy + dt * a3[1];
        var a4 = accel(x4, y4);
        bx += (dt / 6.0) * (bvx + 2 * vx2 + 2 * vx3 + vx4);
        by += (dt / 6.0) * (bvy + 2 * vy2 + 2 * vy3 + vy4);
        bvx += (dt / 6.0) * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]);
        bvy += (dt / 6.0) * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]);
      }

      // Detect local radial minimum (periapsis) with 3-point parabolic sub-step interpolation
      var curR = Math.hypot(sx, sy);
      var curAng = Math.atan2(sy, sx);
      if (k >= 2 && prevR < prevPrevR && prevR <= curR && e > 0.02) {
        var denom = prevPrevR - 2.0 * prevR + curR;
        var delta = denom > 1e-18 ? 0.5 * (prevPrevR - curR) / denom : 0.0;
        if (delta < -0.5) delta = -0.5;
        if (delta > 0.5) delta = 0.5;
        var dMinus = prevAng - prevPrevAng;
        while (dMinus > Math.PI) dMinus -= 2.0 * Math.PI;
        while (dMinus < -Math.PI) dMinus += 2.0 * Math.PI;
        var dPlus = curAng - prevAng;
        while (dPlus > Math.PI) dPlus -= 2.0 * Math.PI;
        while (dPlus < -Math.PI) dPlus += 2.0 * Math.PI;
        var ang = prevAng + (delta >= 0 ? delta * dPlus : delta * dMinus);
        periAngles.push(ang);
      }
      prevPrevR = prevR;
      prevR = curR;
      prevPrevAng = prevAng;
      prevAng = curAng;

      var sE = Math.abs((energy(sx, sy, svx, svy) - E0) / Math.abs(E0));
      var sL = Math.abs(((sx * svy - sy * svx) - L0) / Math.abs(L0));
      var bR = Math.hypot(bx, by);
      var bE = isFinite(bR) && bR > 1e-4 ? Math.abs((energy(bx, by, bvx, bvy) - E0) / Math.abs(E0)) : 10.0;
      var bL = isFinite(bR) ? Math.abs(((bx * bvy - by * bvx) - L0) / Math.abs(L0)) : 10.0;

      if (sE > symMaxE) symMaxE = sE;
      if (sL > symMaxL) symMaxL = sL;
      if (bE > baseMaxE) baseMaxE = bE;
      if (bL > baseMaxL) baseMaxL = bL;

      if (k % stridePts === 0) {
        symPts.push({ x: sx, y: sy });
        if (bR < 8.0) basePts.push({ x: bx, y: by });
      }
      if (k % strideErr === 0) {
        driftSeries.push({ orb: k / p.stepsPerOrbit, symE: Math.max(1e-16, sE), baseE: Math.max(1e-16, bE) });
      }
    }

    // Average measured perihelion shift per orbit (unwrapped radians -> degrees)
    var measuredPrecessRad = 0.0;
    if (periAngles.length >= 2) {
      var sumD = 0.0;
      for (var m = 1; m < periAngles.length; m++) {
        var dAng = periAngles[m] - periAngles[m - 1];
        while (dAng > Math.PI) dAng -= 2.0 * Math.PI;
        while (dAng < -Math.PI) dAng += 2.0 * Math.PI;
        sumD += dAng;
      }
      measuredPrecessRad = sumD / (periAngles.length - 1);
    }
    var theoryPrecessRad = (6.0 * Math.PI * grAlpha) / Math.max(1e-6, 1.0 - e * e);

    return {
      symPts: symPts, basePts: basePts, driftSeries: driftSeries,
      symMaxE: symMaxE, symMaxL: symMaxL,
      baseMaxE: baseMaxE, baseMaxL: baseMaxL,
      measuredPrecessDeg: measuredPrecessRad * (180.0 / Math.PI),
      theoryPrecessDeg: theoryPrecessRad * (180.0 / Math.PI),
      periCount: Math.max(0, periAngles.length - 1),
      totalSteps: totalSteps
    };
  }

  function drawChart(p, res) {
    var cv = $("#kep-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 640));
    var stacked = W < 520;
    var H = stacked ? 440 : 280;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var p1 = stacked ? { x: 16, y: 26, w: W - 32, h: 180 } : { x: 16, y: 26, w: Math.floor(W * 0.46) - 24, h: H - 52 };
    var p2 = stacked ? { x: 48, y: 244, w: W - 64, h: 166 } : { x: Math.floor(W * 0.50) + 36, y: 26, w: W - Math.floor(W * 0.50) - 52, h: H - 52 };

    // Panel 1: 2D Orbital Phase-Space Trajectory
    ctx.strokeStyle = "rgba(212,155,84,0.16)";
    ctx.strokeRect(p1.x, p1.y, p1.w, p1.h);
    var cx = p1.x + p1.w * 0.55, cy = p1.y + p1.h * 0.50;
    var sc = Math.min(p1.w / 3.9, p1.h / 3.4);

    ctx.save();
    ctx.beginPath();
    ctx.rect(p1.x + 1, p1.y + 1, p1.w - 2, p1.h - 2);
    ctx.clip();

    // Baseline orbit (coral)
    ctx.strokeStyle = "rgba(248,113,113,0.52)";
    ctx.lineWidth = 1.15;
    ctx.beginPath();
    res.basePts.forEach(function (pt, idx) {
      var px = cx + pt.x * sc, py = cy - pt.y * sc;
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Symplectic orbit (emerald)
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    res.symPts.forEach(function (pt, idx) {
      var px = cx + pt.x * sc, py = cy - pt.y * sc;
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Central gravitating mass
    ctx.fillStyle = "#f4be57";
    ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    var grTag = p.grAlpha > 0 ? (" · 1PN α=" + p.grAlpha.toFixed(4)) : "";
    ctx.fillText("Orbit trajectory (e=" + p.ecc.toFixed(2) + grTag + ")", p1.x, p1.y - 8, p1.w);

    // Panel 2: Log10 Relative Energy Drift |dE/E0|
    ctx.strokeStyle = "rgba(212,155,84,0.16)";
    ctx.strokeRect(p2.x, p2.y, p2.w, p2.h);
    var minL = -13, maxL = 1;
    var toX2 = function (orb) { return p2.x + (orb / Math.max(1, p.orbits)) * p2.w; };
    var toY2 = function (val) {
      var lg = Math.max(minL, Math.min(maxL, Math.log10(Math.max(1e-16, val))));
      return p2.y + p2.h - ((lg - minL) / (maxL - minL)) * p2.h;
    };
    [-12, -9, -6, -3, 0].forEach(function (dec) {
      var y = toY2(Math.pow(10, dec));
      ctx.beginPath(); ctx.moveTo(p2.x, y); ctx.lineTo(p2.x + p2.w, y); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.font = "9px ui-monospace, monospace";
      ctx.fillText("1e" + dec, p2.x - 34, y + 3);
    });

    ctx.strokeStyle = "#f87171";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    res.driftSeries.forEach(function (pt, idx) {
      var x = toX2(pt.orb), y = toY2(pt.baseE);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    res.driftSeries.forEach(function (pt, idx) {
      var x = toX2(pt.orb), y = toY2(pt.symE);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    var symLbl = p.sym === "yoshida4" ? "Yoshida-4" : "Verlet-2";
    ctx.fillText("Log10 |ΔE/E₀| (" + symLbl + " vs " + p.compare.toUpperCase() + ")", p2.x, p2.y - 8, p2.w);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Orbit 0", p2.x, p2.y + p2.h + 13);
    ctx.fillText("Orbit " + p.orbits, p2.x + p2.w - 48, p2.y + p2.h + 13);
  }

  function numOr(sel, def) {
    var el = $(sel);
    if (!el) return def;
    var v = parseFloat(el.value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    var symEl = $("#kep-sym");
    return {
      ecc: Math.max(0.0, Math.min(0.86, numOr("#kep-ecc", 0.60))),
      orbits: Math.max(5, Math.min(250, Math.round(numOr("#kep-orbits", 25)))),
      stepsPerOrbit: Math.max(40, Math.min(500, Math.round(numOr("#kep-steps", 180)))),
      grAlpha: Math.max(0.0, Math.min(0.006, numOr("#kep-gr", 0.0025))),
      sym: symEl && symEl.value === "verlet" ? "verlet" : "yoshida4",
      compare: $("#kep-cmp").value === "euler" ? "euler" : "rk4"
    };
  }

  function writeParams(p) {
    $("#kep-ecc").value = p.ecc;
    $("#kep-orbits").value = p.orbits;
    $("#kep-steps").value = p.stepsPerOrbit;
    if ($("#kep-gr")) $("#kep-gr").value = p.grAlpha;
    if ($("#kep-sym")) $("#kep-sym").value = p.sym;
    $("#kep-cmp").value = p.compare;
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = propagate(p);
    lastP = p; lastRes = res;

    $("#kep-out-syme").textContent = res.symMaxE.toExponential(2);
    $("#kep-out-syml").textContent = res.symMaxL.toExponential(2);
    $("#kep-out-basee").textContent = res.baseMaxE.toExponential(2);
    $("#kep-out-basel").textContent = res.baseMaxL.toExponential(2);
    if ($("#kep-out-precess-num")) {
      $("#kep-out-precess-num").textContent = p.grAlpha > 0 ? (res.measuredPrecessDeg.toFixed(3) + "°/orb") : "0.000° (Newton)";
    }
    if ($("#kep-out-precess-th")) {
      $("#kep-out-precess-th").textContent = p.grAlpha > 0 ? (res.theoryPrecessDeg.toFixed(3) + "°/orb") : "0.000°/orb";
    }
    var lAdv = res.baseMaxL / Math.max(1e-15, res.symMaxL);
    $("#kep-out-ratio").textContent = lAdv >= 1e6 ? (lAdv.toExponential(1) + "× L-ratio") : (lAdv.toFixed(0) + "× L-ratio");
    $("#kep-out-steps").textContent = res.totalSteps.toLocaleString() + " float64 steps";

    drawChart(p, res);
  }

  $$("[data-kep-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-kep-preset");
      if (!PRESETS[k]) return;
      $$("[data-kep-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      writeParams(PRESETS[k]);
      update();
    });
  });

  root.querySelectorAll("input, select").forEach(function (el) {
    el.addEventListener("input", update);
    el.addEventListener("change", update);
  });

  var btnJson = $("#kep-dl-json");
  if (btnJson) {
    btnJson.addEventListener("click", function () {
      var out = {
        schema: "periastra.orbital.symplectic_1pn_audit.v2",
        inputs: lastP,
        symplectic_max_rel_energy_err: Number(lastRes.symMaxE.toExponential(4)),
        symplectic_max_rel_angmom_err: Number(lastRes.symMaxL.toExponential(4)),
        baseline_max_rel_energy_err: Number(lastRes.baseMaxE.toExponential(4)),
        baseline_max_rel_angmom_err: Number(lastRes.baseMaxL.toExponential(4)),
        measured_1pn_precession_deg_per_orbit: Number(lastRes.measuredPrecessDeg.toFixed(5)),
        einstein_1pn_formula_deg_per_orbit: Number(lastRes.theoryPrecessDeg.toFixed(5))
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-kepler-symplectic-1pn-audit.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf || !lastP) return;
    raf = requestAnimationFrame(function () { raf = 0; drawChart(lastP, lastRes); });
  }, { passive: true });

  update();
})();

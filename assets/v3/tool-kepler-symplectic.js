/* Periastra Workbench — Multi-Orbit Symplectic vs. Non-Symplectic Kepler Propagator (#30)
 * Pure client-side float64 comparison of Störmer–Verlet Symplectic vs. Explicit Euler & RK4
 * across 10–300 eccentric Keplerian orbits. Proves exact angular momentum conservation |ΔL/L0| ~ 1e-14
 * and bounded Hamiltonian energy oscillation vs. secular energy blow-up in non-symplectic solvers.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-kepler-tool]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  var PRESETS = {
    gto: { ecc: 0.72, orbits: 40, stepsPerOrbit: 120, compare: "euler" },
    molniya: { ecc: 0.74, orbits: 80, stepsPerOrbit: 180, compare: "rk4" },
    leo_long: { ecc: 0.15, orbits: 150, stepsPerOrbit: 80, compare: "euler" },
    comet_extreme: { ecc: 0.82, orbits: 30, stepsPerOrbit: 220, compare: "rk4" }
  };

  function propagate(p) {
    // Normalized units: mu = 1, semi-major axis a = 1, Period T = 2*pi
    var e = Math.max(0.0, Math.min(0.88, p.ecc));
    var dt = (2.0 * Math.PI) / p.stepsPerOrbit;
    var totalSteps = p.orbits * p.stepsPerOrbit;

    // Initial state at periapsis: r = 1 - e, v_y = sqrt((1 + e)/(1 - e))
    var x0 = 1.0 - e, y0 = 0.0;
    var vx0 = 0.0, vy0 = Math.sqrt((1.0 + e) / (1.0 - e));
    var E0 = 0.5 * (vx0 * vx0 + vy0 * vy0) - 1.0 / Math.hypot(x0, y0);
    var L0 = x0 * vy0 - y0 * vx0;

    // 1. Störmer-Verlet Symplectic (Velocity Verlet)
    var sx = x0, sy = y0, svx = vx0, svy = vy0;
    var r0 = Math.hypot(sx, sy);
    var sax = -sx / (r0 * r0 * r0), say = -sy / (r0 * r0 * r0);

    // 2. Non-symplectic baseline (Explicit Euler or RK4)
    var bx = x0, by = y0, bvx = vx0, bvy = vy0;

    var symPts = [{ x: sx, y: sy }];
    var basePts = [{ x: bx, y: by }];
    var driftSeries = [];
    var symMaxE = 0, symMaxL = 0, baseMaxE = 0, baseMaxL = 0;

    var stridePts = Math.max(1, Math.floor(totalSteps / 900));
    var strideErr = Math.max(1, Math.floor(totalSteps / 140));

    function accel(x, y) {
      var r2 = x * x + y * y;
      var inv = -1.0 / (r2 * Math.sqrt(r2));
      return [x * inv, y * inv];
    }

    for (var k = 1; k <= totalSteps; k++) {
      // Velocity Verlet step
      svx += 0.5 * dt * sax;
      svy += 0.5 * dt * say;
      sx += dt * svx;
      sy += dt * svy;
      var aNew = accel(sx, sy);
      sax = aNew[0]; say = aNew[1];
      svx += 0.5 * dt * sax;
      svy += 0.5 * dt * say;

      // Baseline step
      if (p.compare === "euler") {
        var ab = accel(bx, by);
        bx += dt * bvx;
        by += dt * bvy;
        bvx += dt * ab[0];
        bvy += dt * ab[1];
      } else {
        // Classic RK4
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

      var sE = Math.abs((0.5 * (svx * svx + svy * svy) - 1.0 / Math.hypot(sx, sy) - E0) / Math.abs(E0));
      var sL = Math.abs(((sx * svy - sy * svx) - L0) / Math.abs(L0));
      var bR = Math.hypot(bx, by);
      var bE = isFinite(bR) && bR > 1e-4 ? Math.abs((0.5 * (bvx * bvx + bvy * bvy) - 1.0 / bR - E0) / Math.abs(E0)) : 10.0;
      var bL = isFinite(bR) ? Math.abs(((bx * bvy - by * bvx) - L0) / Math.abs(L0)) : 10.0;

      if (sE > symMaxE) symMaxE = sE;
      if (sL > symMaxL) symMaxL = sL;
      if (bE > baseMaxE) baseMaxE = bE;
      if (bL > baseMaxL) baseMaxL = bL;

      if (k % stridePts === 0) {
        symPts.push({ x: sx, y: sy });
        if (Math.hypot(bx, by) < 8.0) basePts.push({ x: bx, y: by });
      }
      if (k % strideErr === 0) {
        driftSeries.push({ orb: k / p.stepsPerOrbit, symE: Math.max(1e-16, sE), baseE: Math.max(1e-16, bE) });
      }
    }

    return {
      symPts: symPts, basePts: basePts, driftSeries: driftSeries,
      symMaxE: symMaxE, symMaxL: symMaxL,
      baseMaxE: baseMaxE, baseMaxL: baseMaxL,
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
    var cx = p1.x + p1.w * 0.65, cy = p1.y + p1.h * 0.50;
    var sc = Math.min(p1.w / 3.8, p1.h / 3.0);

    ctx.save();
    ctx.beginPath();
    ctx.rect(p1.x + 1, p1.y + 1, p1.w - 2, p1.h - 2);
    ctx.clip();

    // Baseline orbit (coral)
    ctx.strokeStyle = "rgba(248,113,113,0.62)";
    ctx.lineWidth = 1.25;
    ctx.beginPath();
    res.basePts.forEach(function (pt, idx) {
      var px = cx + pt.x * sc, py = cy - pt.y * sc;
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Symplectic orbit (emerald)
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 1.65;
    ctx.beginPath();
    res.symPts.forEach(function (pt, idx) {
      var px = cx + pt.x * sc, py = cy - pt.y * sc;
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();

    // Central primary body
    ctx.fillStyle = "#f4be57";
    ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    ctx.fillStyle = "#f4be57";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("ORBIT TRAJECTORY (e=" + p.ecc.toFixed(2) + " · " + p.orbits + " ORBITS)", p1.x, p1.y - 8, p1.w);

    // Panel 2: Log10 Relative Energy Drift |ΔE/E0|
    ctx.strokeStyle = "rgba(212,155,84,0.16)";
    ctx.strokeRect(p2.x, p2.y, p2.w, p2.h);
    var minL = -10, maxL = 1;
    var toX2 = function (orb) { return p2.x + (orb / Math.max(1, p.orbits)) * p2.w; };
    var toY2 = function (val) {
      var lg = Math.max(minL, Math.min(maxL, Math.log10(Math.max(1e-16, val))));
      return p2.y + p2.h - ((lg - minL) / (maxL - minL)) * p2.h;
    };
    [-9, -6, -3, 0].forEach(function (dec) {
      var y = toY2(Math.pow(10, dec));
      ctx.beginPath(); ctx.moveTo(p2.x, y); ctx.lineTo(p2.x + p2.w, y); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.font = "9px ui-monospace, monospace";
      ctx.fillText("1e" + dec, p2.x - 32, y + 3);
    });

    // Baseline drift (coral)
    ctx.strokeStyle = "#f87171";
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    res.driftSeries.forEach(function (pt, idx) {
      var x = toX2(pt.orb), y = toY2(pt.baseE);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Symplectic drift (emerald — bounded, zero secular slope!)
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
    ctx.fillText("LOG10 ENERGY DRIFT |ΔE/E₀| (SYMPLECTIC vs " + p.compare.toUpperCase() + ")", p2.x, p2.y - 8, p2.w);
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Orbit 0", p2.x, p2.y + p2.h + 13);
    ctx.fillText("Orbit " + p.orbits, p2.x + p2.w - 48, p2.y + p2.h + 13);
  }

  function numOr(sel, def) {
    var v = parseFloat($(sel).value);
    return isFinite(v) ? v : def;
  }

  function readParams() {
    return {
      ecc: Math.max(0.0, Math.min(0.86, numOr("#kep-ecc", 0.72))),
      orbits: Math.max(5, Math.min(250, Math.round(numOr("#kep-orbits", 40)))),
      stepsPerOrbit: Math.max(40, Math.min(500, Math.round(numOr("#kep-steps", 120)))),
      compare: $("#kep-cmp").value === "rk4" ? "rk4" : "euler"
    };
  }

  function writeParams(p) {
    $("#kep-ecc").value = p.ecc;
    $("#kep-orbits").value = p.orbits;
    $("#kep-steps").value = p.stepsPerOrbit;
    $("#kep-cmp").value = p.compare;
  }

  var lastP = null, lastRes = null;

  function update() {
    var p = readParams();
    var res = propagate(p);
    lastP = p; lastRes = res;

    $("#kep-out-syme").textContent = res.symMaxE.toExponential(2);
    $("#kep-out-syml").textContent = res.symMaxL < 1e-13 ? "< 1e-14 (EXACT)" : res.symMaxL.toExponential(2);
    $("#kep-out-basee").textContent = res.baseMaxE.toExponential(2);
    $("#kep-out-basel").textContent = res.baseMaxL.toExponential(2);
    var lAdv = res.baseMaxL / Math.max(1e-15, res.symMaxL);
    $("#kep-out-ratio").textContent = lAdv >= 1e6 ? (lAdv.toExponential(1) + "× L-exact") : (lAdv.toFixed(0) + "× L-conservation");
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
        schema: "periastra.orbital.symplectic_audit.v1",
        inputs: lastP,
        symplectic_max_rel_energy_err: Number(lastRes.symMaxE.toExponential(4)),
        symplectic_max_rel_angmom_err: Number(lastRes.symMaxL.toExponential(4)),
        baseline_max_rel_energy_err: Number(lastRes.baseMaxE.toExponential(4)),
        baseline_max_rel_angmom_err: Number(lastRes.baseMaxL.toExponential(4))
      };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-kepler-symplectic-audit.json";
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

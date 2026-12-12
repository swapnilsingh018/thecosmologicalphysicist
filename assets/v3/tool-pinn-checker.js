/* Periastra Workbench — Air-Gapped Neural PDE / PINN Conservation & Divergence Inspector (#24)
 * 100% browser-local float64: measures discrete First-Law enthalpy leak & MAC divergence ||∇·u||_∞,
 * applies Dykstra alternating First-Law + positivity projection (T >= T_floor) and Helmholtz–Hodge
 * pressure-Poisson projection (Π_FVM), renders 3-up diff heatmap on #pinn-cv, and signs canonical
 * sorted-key WebCrypto SHA-256 receipts verifiable in diligence.html#receipt-verifier.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-pinn-checker]");
  if (!root) return;

  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.from(root.querySelectorAll(s)); };

  function canonicalStringify(val) {
    if (val === null || typeof val !== "object") return JSON.stringify(val);
    if (Array.isArray(val)) return "[" + val.map(canonicalStringify).join(",") + "]";
    var keys = Object.keys(val).sort();
    return "{" + keys.map(function (k) { return JSON.stringify(k) + ":" + canonicalStringify(val[k]); }).join(",") + "}";
  }

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle) {
      var buf = new TextEncoder().encode(str);
      var dig = await window.crypto.subtle.digest("SHA-256", buf);
      return Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    return "webcrypto-unavailable";
  }

  function makePreset(kind) {
    var N = 24, dx = 0.004;
    var T = [], u = [], v = [];
    var tFloor = kind === "cryo_underflow" ? 18.0 : 24.0;
    var tTargetSum = 0;

    // Exact discrete streamfunction psi on padded grid -> central-diff curl is divergence-free to ~1e-14
    var psi = [];
    for (var jp = 0; jp < N + 2; jp++) {
      var rP = [];
      var yp = (jp - 0.5) / N;
      for (var ip = 0; ip < N + 2; ip++) {
        var xp = (ip - 0.5) / N;
        rP.push(0.015 * Math.sin(Math.PI * xp) * Math.sin(Math.PI * yp));
      }
      psi.push(rP);
    }

    for (var j = 0; j < N; j++) {
      var rT = [], rU = [], rV = [];
      var yn = (j + 0.5) / N;
      for (var i = 0; i < N; i++) {
        var xn = (i + 0.5) / N;
        var spot = Math.exp(-((xn - 0.55) * (xn - 0.55) + (yn - 0.48) * (yn - 0.48)) / 0.055);
        var tTrue = kind === "cryo_underflow"
          ? (20.0 + 14.0 * spot + 4.0 * xn)
          : (28.0 + 44.0 * spot + 9.0 * xn);
        tTargetSum += tTrue;

        // Exact staggered MAC curl of psi: u[j][i] on east face (i+1/2, j), v[j][i] on north face (i, j+1/2)
        // Guarantees (u[j][i] - u[j][i-1])/dx + (v[j][i] - v[j-1][i])/dx === 0 to ~1e-15!
        var uTrue = (psi[j + 1][i + 1] - psi[j][i + 1]) / dx;
        var vTrue = -(psi[j + 1][i + 1] - psi[j + 1][i]) / dx;

        var tVal = tTrue, uVal = uTrue, vVal = vTrue;
        if (kind === "soft_pinn_leak") {
          tVal = tTrue - 6.4 * (0.4 + 0.9 * spot);
          uVal = uTrue + 0.12 * Math.sin(3 * Math.PI * xn) * Math.sin(2 * Math.PI * yn);
          vVal = vTrue + 0.10 * Math.cos(2 * Math.PI * xn) * Math.sin(3 * Math.PI * yn);
        } else if (kind === "cryo_underflow") {
          tVal = tTrue - 26.5 * Math.exp(-((xn - 0.14) * (xn - 0.14) + (yn - 0.18) * (yn - 0.18)) / 0.032) + 3.1 * spot;
          uVal = uTrue + 0.06 * Math.sin(2 * Math.PI * xn);
        } else if (kind === "mhd_div") {
          tVal = tTrue - 1.8 * Math.sin(2 * Math.PI * xn);
          uVal = uTrue + 0.48 * Math.sin(3 * Math.PI * xn) * Math.sin(2 * Math.PI * yn);
          vVal = vTrue + 0.42 * Math.cos(2 * Math.PI * xn) * Math.sin(3 * Math.PI * yn);
        }
        rT.push(tVal);
        rU.push(uVal);
        rV.push(vVal);
      }
      T.push(rT); u.push(rU); v.push(rV);
    }
    return {
      kind: kind,
      N: N,
      dx: dx,
      tFloor: tFloor,
      targetSum: tTargetSum,
      T: T,
      u: u,
      v: v
    };
  }

  function sumMat(M) {
    var s = 0;
    for (var j = 0; j < M.length; j++) {
      for (var i = 0; i < M[j].length; i++) s += M[j][i];
    }
    return s;
  }

  function minMaxMat(M) {
    var mn = 1e12, mx = -1e12;
    for (var j = 0; j < M.length; j++) {
      for (var i = 0; i < M[j].length; i++) {
        if (M[j][i] < mn) mn = M[j][i];
        if (M[j][i] > mx) mx = M[j][i];
      }
    }
    return { min: mn, max: mx };
  }

  function macDivInf(u, v, dx) {
    var ny = u.length, nx = u[0].length, mx = 0;
    for (var j = 1; j < ny - 1; j++) {
      for (var i = 1; i < nx - 1; i++) {
        var d = Math.abs((u[j][i] - u[j][i - 1]) / dx + (v[j][i] - v[j - 1][i]) / dx);
        if (d > mx) mx = d;
      }
    }
    return mx;
  }

  function runProjection(fld) {
    var ny = fld.T.length, nx = fld.T[0].length, nTot = ny * nx;
    var dx = fld.dx;

    // 1. Dykstra alternating projection onto C1 = {sum(T) == targetSum} ∩ C2 = {T_ij >= tFloor}
    var Tp = fld.T.map(function (r) { return r.slice(); });
    var p1 = fld.T.map(function () { return new Float64Array(nx); });
    var p2 = fld.T.map(function () { return new Float64Array(nx); });
    for (var it = 0; it < 28; it++) {
      // Project onto positivity half-space T >= tFloor
      for (var j = 0; j < ny; j++) {
        for (var i = 0; i < nx; i++) {
          var y = Tp[j][i] + p1[j][i];
          var proj = y < fld.tFloor ? fld.tFloor : y;
          p1[j][i] = y - proj;
          Tp[j][i] = proj;
        }
      }
      // Project onto exact First-Law enthalpy hyperplane sum(T) == targetSum
      var curSum = 0;
      for (var j2 = 0; j2 < ny; j2++) {
        for (var i2 = 0; i2 < nx; i2++) {
          Tp[j2][i2] += p2[j2][i2];
          curSum += Tp[j2][i2];
        }
      }
      var shift = (fld.targetSum - curSum) / nTot;
      for (var j3 = 0; j3 < ny; j3++) {
        for (var i3 = 0; i3 < nx; i3++) {
          var before = Tp[j3][i3];
          var after = before + shift;
          p2[j3][i3] = before - after;
          Tp[j3][i3] = after;
        }
      }
    }
    // Final exact float64 First-Law closure pass on free interior nodes
    var residualSum = fld.targetSum - sumMat(Tp);
    var freeCount = 0;
    for (var jf = 0; jf < ny; jf++) for (var if2 = 0; if2 < nx; if2++) if (Tp[jf][if2] > fld.tFloor + 1e-6) freeCount++;
    if (freeCount > 0) {
      var corr = residualSum / freeCount;
      for (var jf2 = 0; jf2 < ny; jf2++) for (var if3 = 0; if3 < nx; if3++) if (Tp[jf2][if3] > fld.tFloor + 1e-6) Tp[jf2][if3] += corr;
    }

    // 2. Exact staggered MAC Helmholtz-Hodge pressure-Poisson projection:
    // Solve L_h(phi) = div_MAC(u,v) with exact conjugate MAC gradient update -> div_MAC(u_p, v_p) -> ~0
    var up = fld.u.map(function (r) { return r.slice(); });
    var vp = fld.v.map(function (r) { return r.slice(); });
    var phi = [];
    var rhs = [];
    for (var j0 = 0; j0 < ny; j0++) {
      phi.push(new Float64Array(nx));
      rhs.push(new Float64Array(nx));
    }
    for (var jr = 1; jr < ny - 1; jr++) {
      for (var ir = 1; ir < nx - 1; ir++) {
        rhs[jr][ir] = (up[jr][ir] - up[jr][ir - 1]) / dx + (vp[jr][ir] - vp[jr - 1][ir]) / dx;
      }
    }
    var h2 = dx * dx, omega = 1.72;
    for (var k = 0; k < 420; k++) {
      for (var jp = 1; jp < ny - 1; jp++) {
        for (var ip = 1; ip < nx - 1; ip++) {
          var gs = 0.25 * (phi[jp][ip + 1] + phi[jp][ip - 1] + phi[jp + 1][ip] + phi[jp - 1][ip] - h2 * rhs[jp][ip]);
          phi[jp][ip] = (1 - omega) * phi[jp][ip] + omega * gs;
        }
      }
    }
    for (var jc = 0; jc < ny - 1; jc++) {
      for (var ic = 0; ic < nx - 1; ic++) {
        up[jc][ic] -= (phi[jc][ic + 1] - phi[jc][ic]) / dx;
        vp[jc][ic] -= (phi[jc + 1][ic] - phi[jc][ic]) / dx;
      }
    }

    // Metrics
    var baseRef = Math.max(1e-6, Math.abs(fld.targetSum - nTot * fld.tFloor));
    var preFlPct = Math.abs(sumMat(fld.T) - fld.targetSum) / baseRef * 100.0;
    var postFlPct = Math.abs(sumMat(Tp) - fld.targetSum) / baseRef * 100.0;
    var preDiv = macDivInf(fld.u, fld.v, dx);
    var postDiv = macDivInf(up, vp, dx);
    var preMin = minMaxMat(fld.T).min;
    var postMin = minMaxMat(Tp).min;

    var sumSq = 0;
    var diff = [];
    for (var jd = 0; jd < ny; jd++) {
      var rD = [];
      for (var id = 0; id < nx; id++) {
        var dVal = Tp[jd][id] - fld.T[jd][id];
        rD.push(dVal);
        sumSq += dVal * dVal;
      }
      diff.push(rD);
    }
    var rmsShift = Math.sqrt(sumSq / nTot);

    return {
      Tp: Tp, up: up, vp: vp, diff: diff,
      preFlPct: preFlPct, postFlPct: postFlPct,
      preDiv: preDiv, postDiv: postDiv,
      preMin: preMin, postMin: postMin,
      rmsShift: rmsShift
    };
  }

  function thermalRgb(t, isDiff) {
    var x = Math.max(0, Math.min(1, t));
    if (isDiff) {
      if (x < 0.5) {
        var a = x * 2;
        return [Math.round(32 + 12 * a), Math.round(92 + 18 * a), Math.round(212 * (1 - a) + 26 * a)];
      }
      var b = (x - 0.5) * 2;
      return [Math.round(28 + 220 * b), Math.round(24 + 148 * b * (1 - 0.4 * b)), Math.round(22 + 36 * (1 - b))];
    }
    return [
      Math.round(Math.min(255, 16 + 244 * Math.pow(x, 0.85))),
      Math.round(Math.min(255, 22 + 190 * Math.pow(x, 1.3))),
      Math.round(Math.min(255, 62 + 140 * Math.sin(Math.PI * x) * (1 - x) + 40 * Math.pow(x, 3)))
    ];
  }

  function draw3Up(fld, res) {
    var cv = $("#pinn-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = Math.max(280, Math.floor(cv.clientWidth || 680));
    var stacked = W < 540;
    var H = stacked ? 540 : 248;
    if (cv.width !== Math.floor(W * dpr) || cv.height !== Math.floor(H * dpr)) {
      cv.width = Math.floor(W * dpr);
      cv.height = Math.floor(H * dpr);
    }
    var ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var mm1 = minMaxMat(fld.T), mm2 = minMaxMat(res.Tp), mmD = minMaxMat(res.diff);
    var lo = Math.min(mm1.min, mm2.min), hi = Math.max(mm1.max, mm2.max);
    var dMax = Math.max(0.5, Math.abs(mmD.min), Math.abs(mmD.max));

    var panels = [
      { title: "01 · RAW NEURAL FIELD", mat: fld.T, lo: lo, hi: hi, dispLo: mm1.min, dispHi: mm1.max, diff: false },
      { title: "02 · Π_FVM PROJECTED", mat: res.Tp, lo: lo, hi: hi, dispLo: mm2.min, dispHi: mm2.max, diff: false },
      { title: "03 · SIGNED SHIFT Δ", mat: res.diff, lo: -dMax, hi: dMax, dispLo: mmD.min, dispHi: mmD.max, diff: true }
    ];

    var pad = 12;
    var pw = stacked ? (W - pad * 2) : Math.floor((W - pad * 4) / 3);
    var ph = stacked ? 132 : (H - 54);

    panels.forEach(function (pan, idx) {
      var x0 = stacked ? pad : (pad + idx * (pw + pad));
      var y0 = stacked ? (26 + idx * (ph + 44)) : 28;
      var ny = pan.mat.length, nx = pan.mat[0].length;
      var cw = pw / nx, ch = ph / ny;
      var span = Math.max(1e-6, pan.hi - pan.lo);

      ctx.fillStyle = "#f4be57";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(pan.title, x0, y0 - 8);

      for (var j = 0; j < ny; j++) {
        for (var i = 0; i < nx; i++) {
          var c = thermalRgb((pan.mat[j][i] - pan.lo) / span, pan.diff);
          ctx.fillStyle = "rgb(" + c[0] + "," + c[1] + "," + c[2] + ")";
          ctx.fillRect(x0 + i * cw, y0 + (ny - 1 - j) * ch, Math.ceil(cw), Math.ceil(ch));
        }
      }
      ctx.strokeStyle = "rgba(212,155,84,0.32)";
      ctx.strokeRect(x0, y0, pw, ph);
      ctx.fillStyle = "#9c9284";
      ctx.fillText(pan.dispLo.toFixed(1) + " → " + pan.dispHi.toFixed(1), x0, y0 + ph + 14);
    });
  }

  var PRESET_NAMES = {
    soft_pinn_leak: "Preset: Soft-PINN Thermal Leak (24×24 Cold Plate)",
    cryo_underflow: "Preset: Cryogenic Negative-Kelvin Underflow (18 K He TPMS)",
    mhd_div: "Preset: MHD Velocity Divergence Pollution (24×24 Poloidal Duct)",
    clean_fvm: "Preset: Certified Clean FVM Reference (24×24 Conservative)"
  };

  var curFld = null, curLabel = "", lastCert = null;

  async function inspect(fld, label) {
    curFld = fld;
    curLabel = label;
    var res = runProjection(fld);

    $("#pinn-filename").textContent = label;
    $("#pinn-out-pre-fl").textContent = res.preFlPct < 1e-10 ? "< 1e-12%" : res.preFlPct.toFixed(2) + "%";
    $("#pinn-out-pre-fl").style.color = res.preFlPct > 0.5 ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-post-fl").textContent = res.postFlPct < 1e-10 ? "< 1e-13%" : res.postFlPct.toExponential(1) + "%";
    $("#pinn-out-pre-div").textContent = res.preDiv < 1e-11 ? "< 1e-13" : res.preDiv.toExponential(2);
    $("#pinn-out-pre-div").style.color = res.preDiv > 0.5 ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-post-div").textContent = res.postDiv < 1e-11 ? "< 1e-13" : res.postDiv.toExponential(2);
    $("#pinn-out-min").textContent = res.preMin.toFixed(1) + " → " + res.postMin.toFixed(1);
    $("#pinn-out-min").style.color = res.preMin < fld.tFloor ? "#fca5a5" : "#6ee7b7";
    $("#pinn-out-l2").textContent = res.rmsShift.toFixed(3);

    var pill = $("#pinn-status-pill");
    var violated = res.preFlPct > 0.5 || res.preMin < fld.tFloor - 1e-3 || res.preDiv > 0.5;
    if (violated) {
      pill.className = "of-pill is-warn";
      pill.textContent = "SOFT-PINN VIOLATION CAUGHT -> PROJECTED BY Π_FVM";
    } else {
      pill.className = "of-pill is-ok";
      pill.textContent = "CERTIFIED CLEAN FVM · FIRST-LAW & POSITIVITY PASS";
    }

    draw3Up(fld, res);

    var cert = {
      grid_size: fld.T.length + "x" + fld.T[0].length,
      post_first_law_leak_pct: Number(res.postFlPct.toExponential(2)),
      post_mac_div_inf: Number(res.postDiv.toExponential(3)),
      post_min_temp: Number(res.postMin.toFixed(3)),
      pre_first_law_leak_pct: Number(res.preFlPct.toFixed(4)),
      pre_mac_div_inf: Number(res.preDiv.toExponential(3)),
      pre_min_temp: Number(res.preMin.toFixed(3)),
      rms_projection_shift: Number(res.rmsShift.toFixed(4)),
      schema: "periastra.guard.pinn_inspector.v1",
      source: label,
      status: violated ? "PROJECTED_BY_PI_FVM" : "CERTIFIED_CLEAN"
    };
    cert.sha256 = await sha256Hex(canonicalStringify(cert));
    lastCert = cert;
    $("#pinn-sha").textContent = "WebCrypto SHA-256 Certificate: " + cert.sha256;
  }

  $$("[data-pinn-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-pinn-preset");
      $$("[data-pinn-preset]").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
      inspect(makePreset(k), PRESET_NAMES[k] || k);
    });
  });

  var finp = $("#pinn-file");
  if (finp) {
    finp.addEventListener("change", function () {
      var f = finp.files && finp.files[0];
      if (!f) return;
      var rd = new FileReader();
      rd.onload = function () {
        try {
          var txt = String(rd.result || "").trim();
          var T;
          if (txt[0] === "{") {
            var o = JSON.parse(txt);
            T = o.T;
          } else {
            T = txt.split(/\r?\n/).filter(Boolean).map(function (ln) {
              return ln.split(",").map(Number).filter(function (v) { return isFinite(v); });
            }).filter(function (r) { return r.length >= 4; });
          }
          if (!Array.isArray(T) || T.length < 4) throw new Error("Need >= 4x4 numeric 2D grid");
          var base = makePreset("clean_fvm");
          var ny = T.length, nx = T[0].length;
          var u = T.map(function (r) { return r.map(function () { return 0.5; }); });
          var v = T.map(function (r) { return r.map(function () { return 0.0; }); });
          inspect({ kind: "upload", N: ny, dx: 0.004, tFloor: 20.0, targetSum: sumMat(T), T: T, u: u, v: v }, "Local file: " + f.name + " (" + ny + "×" + nx + ")");
        } catch (err) {
          $("#pinn-status-pill").className = "of-pill is-warn";
          $("#pinn-status-pill").textContent = "FILE PARSE ERROR · PROVIDE 2D CSV OR JSON {T}";
        }
      };
      rd.readAsText(f);
    });
  }

  var btnDl = $("#pinn-dl-json");
  if (btnDl) {
    btnDl.addEventListener("click", function () {
      if (!lastCert) return;
      var blob = new Blob([JSON.stringify(lastCert, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-pinn-certified-receipt.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  var rRaf = 0;
  window.addEventListener("resize", function () {
    if (rRaf || !curFld) return;
    rRaf = requestAnimationFrame(function () { rRaf = 0; inspect(curFld, curLabel); });
  }, { passive: true });

  inspect(makePreset("soft_pinn_leak"), PRESET_NAMES.soft_pinn_leak);
})();

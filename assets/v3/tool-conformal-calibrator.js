/* Periastra Offline Split-Conformal Uncertainty & OOD Coverage Calibrator (v1.0)
 * 100% browser-local float64 — computes exact finite-sample split-conformal quantiles
 * q_{1-alpha} = s_{(ceil((n_cal + 1)*(1 - alpha)))}, empirical coverage curve across
 * alpha in [0.01, 0.25], Two-Sample KS & residual-shift OOD alerts, LaTeX booktabs table,
 * and WebCrypto SHA-256 calibration receipt. Zero server upload.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-conformal-tool]");
  if (!root) return;

  // Deterministic PRNG for reproducible physics presets
  function mulberry32(seed) {
    return function () {
      var t = (seed += 0x6d2b79f5);
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function randn(rng) {
    var u = Math.max(1e-12, rng()), v = rng();
    return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
  }

  function buildPresetCSV(kind) {
    var rng = mulberry32(kind === "ood_shift" ? 909 : (kind === "hetero" ? 505 : 2026));
    var rows = ["split,y_true,y_pred"];
    var nCal = 120, nTest = 120;
    for (var i = 0; i < nCal + nTest; i++) {
      var split = i < nCal ? "cal" : "test";
      var x = (i % 120) / 120.0;
      var yPred = 58.0 + 18.0 * Math.sin(x * Math.PI * 2.0) + 4.0 * x;
      var err = 0.0;
      if (kind === "coolops_mismatch") {
        err = randn(rng) * 0.42 + (rng() < 0.06 ? randn(rng) * 0.65 : 0);
      } else if (kind === "ood_shift") {
        // Calibration nominal (sigma=0.45 C); Test suffers +2.4 C uncalibrated drift & 2.5x noise!
        err = split === "cal" ? randn(rng) * 0.45 : (2.35 + randn(rng) * 1.15);
      } else if (kind === "hetero") {
        var sig = 0.25 + 1.1 * x;
        err = randn(rng) * sig;
      } else {
        err = randn(rng) * 0.50;
      }
      var yTrue = yPred + err;
      rows.push(split + "," + yTrue.toFixed(4) + "," + yPred.toFixed(4));
    }
    return rows.join("\n");
  }

  function parseCSV(text) {
    var lines = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n").filter(function (l) {
      return l.trim().length > 0 && l.trim()[0] !== "#";
    });
    if (lines.length < 10) return { error: "CSV must have header + at least 10 numeric rows." };
    var hdr = lines[0].split(",").map(function (h) { return h.trim().toLowerCase(); });
    var iTrue = hdr.indexOf("y_true"), iPred = hdr.indexOf("y_pred"), iSplit = hdr.indexOf("split");
    if (iTrue === -1 || iPred === -1) {
      return { error: "CSV must include columns `y_true` and `y_pred` (optional `split`: cal/test)." };
    }
    var cal = [], test = [], all = [];
    for (var i = 1; i < lines.length; i++) {
      var p = lines[i].split(",");
      var yt = Number(p[iTrue]), yp = Number(p[iPred]);
      if (!isFinite(yt) || !isFinite(yp)) continue;
      var row = { yt: yt, yp: yp, res: Math.abs(yt - yp), signed: yt - yp };
      all.push(row);
      if (iSplit !== -1) {
        var sp = (p[iSplit] || "").trim().toLowerCase();
        if (sp === "cal" || sp === "calibration") cal.push(row);
        else test.push(row);
      }
    }
    if (iSplit === -1 || cal.length < 5 || test.length < 5) {
      var half = Math.floor(all.length / 2);
      cal = all.slice(0, half);
      test = all.slice(half);
    }
    if (cal.length < 5 || test.length < 5) return { error: "Need at least 5 calibration rows and 5 test rows." };
    return { cal: cal, test: test };
  }

  function conformalQuantile(sortedScores, alpha) {
    var n = sortedScores.length;
    var k = Math.ceil((n + 1) * (1.0 - alpha));
    if (k >= n) return sortedScores[n - 1];
    if (k < 1) return sortedScores[0];
    return sortedScores[k - 1];
  }

  function ksStatistic(aSorted, bSorted) {
    var i = 0, j = 0, na = aSorted.length, nb = bSorted.length, maxD = 0;
    while (i < na && j < nb) {
      var v = Math.min(aSorted[i], bSorted[j]);
      while (i < na && aSorted[i] <= v) i++;
      while (j < nb && bSorted[j] <= v) j++;
      var d = Math.abs(i / na - j / nb);
      if (d > maxD) maxD = d;
    }
    return maxD;
  }

  function drawChart(calRes, testRows, alpha, qVal, curve) {
    var cv = document.getElementById("cc-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 265;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var mid = Math.floor(W * 0.45);
    var padT = 28, padB = 28, pH = H - padT - padB;

    // Left panel: Coverage calibration curve (nominal 1-alpha vs empirical)
    var lx0 = 42, lW = mid - 56;
    ctx.font = "700 10px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText(W < 460 ? "COVERAGE CURVE" : "EMPIRICAL vs. NOMINAL COVERAGE", lx0, 16, lW);

    var mapCovX = function (nom) { return lx0 + ((nom - 0.75) / 0.25) * lW; };
    var mapCovY = function (emp) { return padT + pH - Math.max(0, Math.min(1, (emp - 0.40) / 0.60)) * pH; };

    ctx.strokeStyle = "rgba(212,155,84,0.16)";
    [0.50, 0.75, 0.90, 0.95, 1.0].forEach(function (v) {
      var y = mapCovY(v);
      ctx.beginPath(); ctx.moveTo(lx0, y); ctx.lineTo(lx0 + lW, y); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText(Math.round(v * 100) + "%", 6, y + 3);
    });

    // Ideal diagonal y = x
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(244,190,87,0.75)";
    ctx.beginPath();
    ctx.moveTo(mapCovX(0.75), mapCovY(0.75));
    ctx.lineTo(mapCovX(1.00), mapCovY(1.00));
    ctx.stroke();
    ctx.restore();

    // Empirical coverage trace
    ctx.strokeStyle = "#6ee7b7";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    curve.forEach(function (pt, idx) {
      var x = mapCovX(pt.nom), y = mapCovY(pt.emp);
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.fillStyle = "#9c9284";
    ctx.fillText("75%", lx0, H - 10);
    ctx.fillText("90%", mapCovX(0.90) - 10, H - 10);
    ctx.fillText("99%", lx0 + lW - 18, H - 10);

    // Right panel: Test Prediction Band y_pred +/- q and uncovered outliers
    var rx0 = mid + 34, rW = W - rx0 - 16;
    ctx.fillStyle = "#f4be57";
    ctx.fillText(W < 460 ? "BAND q=" + qVal.toFixed(2) : "TEST SET BAND: y_pred ± q_" + Math.round((1 - alpha) * 100) + " (q=" + qVal.toFixed(3) + ")", rx0, 16, rW);

    var showN = Math.min(testRows.length, 90);
    var mn = Infinity, mx = -Infinity;
    for (var i = 0; i < showN; i++) {
      mn = Math.min(mn, testRows[i].yt, testRows[i].yp - qVal);
      mx = Math.max(mx, testRows[i].yt, testRows[i].yp + qVal);
    }
    var span = Math.max(1e-3, mx - mn);
    var mapRX = function (k) { return rx0 + (k / Math.max(1, showN - 1)) * rW; };
    var mapRY = function (val) { return padT + pH - ((val - mn) / span) * pH; };

    // Shaded conformal interval ribbon
    ctx.fillStyle = "rgba(87,191,161,0.18)";
    ctx.beginPath();
    for (var k1 = 0; k1 < showN; k1++) {
      var x1 = mapRX(k1), yHi = mapRY(testRows[k1].yp + qVal);
      if (k1 === 0) ctx.moveTo(x1, yHi); else ctx.lineTo(x1, yHi);
    }
    for (var k2 = showN - 1; k2 >= 0; k2--) {
      ctx.lineTo(mapRX(k2), mapRY(testRows[k2].yp - qVal));
    }
    ctx.closePath();
    ctx.fill();

    // True test dots (emerald inside band, crimson outside)
    for (var k3 = 0; k3 < showN; k3++) {
      var tr = testRows[k3];
      var inside = tr.res <= qVal + 1e-12;
      ctx.fillStyle = inside ? "#6ee7b7" : "#fca5a5";
      ctx.beginPath();
      ctx.arc(mapRX(k3), mapRY(tr.yt), inside ? 2.2 : 3.4, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = "#9c9284";
    ctx.fillText(W < 460 ? "Emerald: in · Miss: red" : "Inside band: emerald · Misses: crimson", rx0, H - 10, rW);
  }

  var lastCSV = "";
  var lastReport = null;

  async function runCalibration(csvText, label) {
    lastCSV = csvText;
    var fnEl = document.getElementById("cc-filename");
    if (fnEl) fnEl.textContent = label;
    var parsed = parseCSV(csvText);
    var pill = document.getElementById("cc-status-pill");
    if (parsed.error) {
      pill.className = "of-pill is-warn";
      pill.textContent = "CSV ERROR: " + parsed.error;
      return;
    }

    var alpha = Number(document.getElementById("cc-alpha").value) || 0.05;
    var calScores = parsed.cal.map(function (r) { return r.res; }).sort(function (a, b) { return a - b; });
    var testScores = parsed.test.map(function (r) { return r.res; }).sort(function (a, b) { return a - b; });
    var qVal = conformalQuantile(calScores, alpha);

    var covered = 0, maeTest = 0, meanSigned = 0;
    parsed.test.forEach(function (r) {
      if (r.res <= qVal + 1e-12) covered++;
      maeTest += r.res;
      meanSigned += r.signed;
    });
    var empCov = covered / parsed.test.length;
    maeTest /= parsed.test.length;
    meanSigned /= parsed.test.length;
    var ks = ksStatistic(calScores, testScores);
    var calMed = calScores[Math.floor(calScores.length / 2)];
    var ksCrit = 1.36 * Math.sqrt((calScores.length + testScores.length) / (calScores.length * testScores.length));
    var oodShift = ks > ksCrit * 1.15 || empCov < (1.0 - alpha) - 0.05;

    // Curve across alpha in [0.01 .. 0.25]
    var curve = [];
    for (var a = 0.25; a >= 0.009; a -= 0.015) {
      var qa = conformalQuantile(calScores, a);
      var c = 0;
      parsed.test.forEach(function (r) { if (r.res <= qa + 1e-12) c++; });
      curve.push({ nom: 1.0 - a, emp: c / parsed.test.length, q: qa });
    }

    document.getElementById("cc-out-q").textContent = "±" + qVal.toFixed(4);
    document.getElementById("cc-out-cov").textContent = (empCov * 100).toFixed(2) + "% (target " + Math.round((1 - alpha) * 100) + "%)";
    document.getElementById("cc-out-mae").textContent = maeTest.toFixed(4);
    document.getElementById("cc-out-bias").textContent = (meanSigned >= 0 ? "+" : "") + meanSigned.toFixed(4);
    document.getElementById("cc-out-ks").textContent = ks.toFixed(3) + " (crit " + ksCrit.toFixed(3) + ")";
    document.getElementById("cc-out-n").textContent = calScores.length + " cal / " + testScores.length + " test";

    if (oodShift) {
      pill.className = "of-pill is-warn";
      pill.textContent = "OOD DISTRIBUTION SHIFT DETECTED (KS=" + ks.toFixed(2) + ", COV=" + (empCov * 100).toFixed(1) + "%) -> RECALIBRATE";
    } else {
      pill.className = "of-pill is-ok";
      pill.textContent = "EXCHANGEABLE & CALIBRATED · EMPIRICAL COVERAGE = " + (empCov * 100).toFixed(1) + "%";
    }

    // Publication LaTeX table (booktabs)
    var q90 = conformalQuantile(calScores, 0.10), q95 = conformalQuantile(calScores, 0.05), q99 = conformalQuantile(calScores, 0.01);
    var covAt = function (q) {
      var m = 0; parsed.test.forEach(function (r) { if (r.res <= q + 1e-12) m++; }); return (m / parsed.test.length * 100).toFixed(2);
    };
    var latex = [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Finite-Sample Split-Conformal Calibration ($n_{\\text{cal}}=" + calScores.length + "$, $n_{\\text{test}}=" + testScores.length + "$, $D_{\\text{KS}}=" + ks.toFixed(3) + "$).}",
      "\\begin{tabular}{lccc}",
      "\\toprule",
      "Target $(1-\\alpha)$ & Conformal Quantile $q_{1-\\alpha}$ & Empirical Test Coverage & Median $|r_{\\text{cal}}|$ \\\\",
      "\\midrule",
      "90.0\\% & " + q90.toFixed(4) + " & " + covAt(q90) + "\\% & " + calMed.toFixed(4) + " \\\\",
      "95.0\\% & " + q95.toFixed(4) + " & " + covAt(q95) + "\\% & " + calMed.toFixed(4) + " \\\\",
      "99.0\\% & " + q99.toFixed(4) + " & " + covAt(q99) + "\\% & " + calMed.toFixed(4) + " \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
    document.getElementById("cc-latex").textContent = latex;

    var report = {
      schema: "periastra.conformal_calibration.v1",
      source: label,
      alpha: alpha,
      n_cal: calScores.length,
      n_test: testScores.length,
      quantile_q: Number(qVal.toFixed(5)),
      empirical_coverage_pct: Number((empCov * 100).toFixed(2)),
      test_mae: Number(maeTest.toFixed(5)),
      ks_statistic: Number(ks.toFixed(4)),
      ood_shift_detected: oodShift
    };
    if (window.crypto && window.crypto.subtle) {
      var dig = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(report)));
      report.sha256 = Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    lastReport = report;
    document.getElementById("cc-sha").textContent = "WebCrypto SHA-256 Receipt: " + (report.sha256 || "ready");
    drawChart(calScores, parsed.test, alpha, qVal, curve);
  }

  var labels = {
    coolops_mismatch: "Preset: CoolOps Independent-Plant Mismatch Residuals (240 rows)",
    ood_shift: "Preset: Soft-PINN OOD Distribution Shift (+2.35°C Drift)",
    hetero: "Preset: Heteroscedastic CFD Surrogate Residuals",
    gaussian: "Preset: Clean Exchangeable Gaussian Residuals"
  };

  root.querySelectorAll("[data-cc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.querySelectorAll("[data-cc-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var k = btn.getAttribute("data-cc-preset");
      runCalibration(buildPresetCSV(k), labels[k] || k);
    });
  });

  document.getElementById("cc-alpha").addEventListener("change", function () {
    runCalibration(lastCSV || buildPresetCSV("coolops_mismatch"), document.getElementById("cc-filename").textContent);
  });

  var fileInput = document.getElementById("cc-file");
  if (fileInput) {
    fileInput.addEventListener("change", function (e) {
      var f = e.target.files && e.target.files[0];
      if (!f) return;
      var r = new FileReader();
      r.onload = function (ev) { runCalibration(String(ev.target.result || ""), "Local CSV: " + f.name); };
      r.readAsText(f);
    });
  }

  document.getElementById("cc-copy-latex").addEventListener("click", function () {
    var btn = document.getElementById("cc-copy-latex");
    var txt = document.getElementById("cc-latex").textContent;
    if (window.PeriastraCopy && window.PeriastraCopy.copyWithButtonFeedback) {
      window.PeriastraCopy.copyWithButtonFeedback(btn, txt, "Copied LaTeX");
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(txt);
    }
  });

  document.getElementById("cc-dl-json").addEventListener("click", function () {
    if (!lastReport) return;
    var blob = new Blob([JSON.stringify(lastReport, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-conformal-calibration.json";
    a.click();
  });

  document.getElementById("cc-dl-csv").addEventListener("click", function () {
    var blob = new Blob([lastCSV || buildPresetCSV("coolops_mismatch")], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-residuals-sample.csv";
    a.click();
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(function () {
      runCalibration(lastCSV || buildPresetCSV("coolops_mismatch"), document.getElementById("cc-filename").textContent);
    });
  }, { passive: true });

  runCalibration(buildPresetCSV("coolops_mismatch"), labels.coolops_mismatch);
})();

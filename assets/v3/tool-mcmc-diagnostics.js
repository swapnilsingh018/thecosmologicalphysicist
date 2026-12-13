/* Periastra Offline Bayesian MCMC Gelman-Rubin Split-Rhat & ESS Diagnostics (v1.0)
 * 100% browser-local float64 — computes exact Vehtari/Gelman split-Rhat across 2M half-chains,
 * Geyer initial-positive-sequence autocorrelation ESS, MCSE, 95% credible intervals, dual trace +
 * ACF canvas, publication LaTeX booktabs table, and WebCrypto SHA-256 diagnostics receipt.
 */
(function () {
  "use strict";

  var root = document.querySelector("[data-mcmc-tool]");
  if (!root) return;

  function mulberry32(seed) {
    return function () {
      var t = (seed += 0x6d2b79f5);
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function randn(rng) {
    return Math.sqrt(-2.0 * Math.log(Math.max(1e-12, rng()))) * Math.cos(2.0 * Math.PI * rng());
  }

  function buildPresetCSV(kind) {
    var rng = mulberry32(kind === "bimodal" ? 777 : (kind === "drift" ? 333 : (kind === "autocorr" ? 555 : 2026)));
    var rows = ["chain,iter,H0_km_s_Mpc"];
    var nChains = 4, nIter = 300;
    for (var c = 1; c <= nChains; c++) {
      var x = kind === "bimodal" && c === 4 ? 73.2 : 67.4;
      for (var t = 1; t <= nIter; t++) {
        if (kind === "converged") {
          x = 67.4 + 0.15 * (x - 67.4) + randn(rng) * 0.48;
        } else if (kind === "drift") {
          var trend = (c % 2 === 0 ? 1 : -1) * (1.8 * (t / nIter));
          x = 67.4 + trend + 0.72 * (x - 67.4 - trend) + randn(rng) * 0.35;
        } else if (kind === "bimodal") {
          var center = c === 4 ? 73.1 : 67.4;
          x = center + 0.25 * (x - center) + randn(rng) * 0.45;
        } else {
          // High autocorrelation AR(1) phi=0.92
          x = 67.4 + 0.92 * (x - 67.4) + randn(rng) * 0.22;
        }
        rows.push(c + "," + t + "," + x.toFixed(4));
      }
    }
    return rows.join("\n");
  }

  function parseChainsCSV(text) {
    var lines = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n").filter(function (l) {
      return l.trim().length > 0 && l.trim()[0] !== "#";
    });
    if (lines.length < 20) return { error: "CSV must have header + at least 20 posterior draws." };
    var hdr = lines[0].split(",").map(function (h) { return h.trim(); });
    var lower = hdr.map(function (h) { return h.toLowerCase(); });
    var iChain = lower.indexOf("chain");
    var iVal = hdr.length - 1;
    var paramName = hdr[iVal] || "theta";
    if (iChain === -1) return { error: "CSV must contain a `chain` column (1..M) and at least one numeric parameter column." };

    var map = {};
    for (var i = 1; i < lines.length; i++) {
      var parts = lines[i].split(",");
      var ch = (parts[iChain] || "").trim();
      var val = Number(parts[iVal]);
      if (!ch || !isFinite(val)) continue;
      if (!map[ch]) map[ch] = [];
      map[ch].push(val);
    }
    var keys = Object.keys(map).sort();
    if (keys.length < 2) return { error: "Need at least 2 distinct MCMC chains to compute Gelman–Rubin split-R̂." };
    var minLen = Math.min.apply(null, keys.map(function (k) { return map[k].length; }));
    if (minLen < 20) return { error: "Each chain must have at least 20 draws (found min " + minLen + ")." };
    // Equalize length to even count for exact split-half chains
    var L = minLen - (minLen % 2);
    var chains = keys.map(function (k) { return map[k].slice(0, L); });
    return { chains: chains, paramName: paramName, nChains: chains.length, nIter: L };
  }

  function mean(arr) {
    var s = 0; for (var i = 0; i < arr.length; i++) s += arr[i]; return s / arr.length;
  }
  function variance(arr, mu) {
    var s = 0; for (var i = 0; i < arr.length; i++) { var d = arr[i] - mu; s += d * d; }
    return s / Math.max(1, arr.length - 1);
  }

  function analyzeMCMC(parsed) {
    var chains = parsed.chains;
    var M = chains.length, N = chains[0].length;
    var half = N / 2;

    // 1. Split each chain into two halves -> 2M chains of length n = half
    var splits = [];
    for (var c = 0; c < M; c++) {
      splits.push(chains[c].slice(0, half));
      splits.push(chains[c].slice(half, N));
    }
    var Ms = splits.length;
    var means = splits.map(mean);
    var vars = splits.map(function (ch, idx) { return variance(ch, means[idx]); });

    var grandMean = mean(means);
    var W = mean(vars);
    var B = half * variance(means, grandMean);
    var varPlus = ((half - 1) / half) * W + B / half;
    var splitRhat = W > 1e-15 ? Math.sqrt(varPlus / W) : 1.0;

    // 2. Pooled autocorrelation across split chains + Geyer initial positive sequence ESS
    var maxLag = Math.min(35, Math.floor(half / 2) - 1);
    var acf = [];
    for (var lag = 1; lag <= maxLag; lag++) {
      var covSum = 0;
      for (var s = 0; s < Ms; s++) {
        var ch = splits[s], mu = means[s], cSum = 0;
        for (var i = 0; i < half - lag; i++) cSum += (ch[i] - mu) * (ch[i + lag] - mu);
        covSum += cSum / half;
      }
      var avgCov = covSum / Ms;
      var rho = 1.0 - (W - avgCov) / Math.max(1e-15, varPlus);
      acf.push(Math.max(-1, Math.min(1, rho)));
    }

    // Geyer initial positive sequence sum of consecutive pairs P_k = rho_{2k-1} + rho_{2k}
    var rhoSum = 0;
    for (var k = 0; k + 1 < acf.length; k += 2) {
      var pair = acf[k] + acf[k + 1];
      if (pair <= 0) break;
      rhoSum += pair;
    }
    var tauEff = Math.max(1.0, 1.0 + 2.0 * rhoSum);
    var totalDraws = M * N;
    var ess = totalDraws / tauEff;

    // 3. Summary quantiles
    var all = [];
    chains.forEach(function (ch) { for (var i = 0; i < ch.length; i++) all.push(ch[i]); });
    all.sort(function (a, b) { return a - b; });
    var sdAll = Math.sqrt(variance(all, grandMean));
    var mcse = sdAll / Math.sqrt(Math.max(1.0, ess));
    var q025 = all[Math.floor(0.025 * all.length)];
    var q500 = all[Math.floor(0.500 * all.length)];
    var q975 = all[Math.min(all.length - 1, Math.floor(0.975 * all.length))];

    var status = splitRhat <= 1.01 && ess >= 400
      ? "CONVERGED_PUBLICATION_GRADE"
      : (splitRhat > 1.05 ? "NON_CONVERGED_HIGH_RHAT" : "LOW_ESS_HIGH_AUTOCORRELATION");

    return {
      param: parsed.paramName,
      n_chains: M,
      draws_per_chain: N,
      total_draws: totalDraws,
      mean: grandMean,
      sd: sdAll,
      median: q500,
      ci95: [q025, q975],
      split_rhat: splitRhat,
      ess_bulk: ess,
      ess_ratio_pct: (ess / totalDraws) * 100.0,
      mcse: mcse,
      acf: acf,
      status: status,
      chains: chains
    };
  }

  function drawCanvas(res) {
    var cv = document.getElementById("mcmc-cv");
    if (!cv) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = cv.clientWidth || 680, H = 275;
    cv.width = Math.round(W * dpr);
    cv.height = Math.round(H * dpr);
    var ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, W, H);

    var mid = Math.floor(W * 0.56);
    var padT = 28, padB = 26, pH = H - padT - padB;

    // Left panel: Multi-chain trace plot
    var lx0 = 44, lW = mid - 58;
    ctx.font = "700 10px monospace";
    ctx.fillStyle = "#f4be57";
    ctx.fillText("MULTI-CHAIN TRACE (" + res.param + ")", lx0, 16);

    var mn = Infinity, mx = -Infinity;
    res.chains.forEach(function (ch) {
      for (var i = 0; i < ch.length; i++) { mn = Math.min(mn, ch[i]); mx = Math.max(mx, ch[i]); }
    });
    var span = Math.max(1e-6, mx - mn);
    var mapY = function (v) { return padT + pH - ((v - mn) / span) * pH; };

    ctx.strokeStyle = "rgba(212,155,84,0.14)";
    for (var g = 0; g <= 3; g++) {
      var yg = padT + (g / 3) * pH;
      ctx.beginPath(); ctx.moveTo(lx0, yg); ctx.lineTo(lx0 + lW, yg); ctx.stroke();
      ctx.fillStyle = "#9c9284";
      ctx.fillText((mx - (g / 3) * span).toFixed(1), 4, yg + 3);
    }

    var cols = ["#f4be57", "#6ee7b7", "#fb923c", "#e2d9cb"];
    res.chains.forEach(function (ch, idx) {
      ctx.strokeStyle = cols[idx % cols.length];
      ctx.globalAlpha = 0.82;
      ctx.lineWidth = 1.15;
      ctx.beginPath();
      for (var i = 0; i < ch.length; i++) {
        var x = lx0 + (i / Math.max(1, ch.length - 1)) * lW;
        var y = mapY(ch[i]);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    });
    ctx.globalAlpha = 1.0;

    // Right panel: Lag-k Autocorrelation bars
    var rx0 = mid + 32, rW = W - rx0 - 14;
    ctx.fillStyle = "#f4be57";
    ctx.fillText("AUTOCORRELATION ACF (LAG 1–25)", rx0, 16);
    var nShow = Math.min(25, res.acf.length);
    var y0 = padT + pH * 0.72;
    var mapAcf = function (r) { return y0 - r * (pH * 0.68); };

    ctx.strokeStyle = "rgba(212,155,84,0.35)";
    ctx.beginPath(); ctx.moveTo(rx0, y0); ctx.lineTo(rx0 + rW, y0); ctx.stroke();

    // Bartlett 95% band +/- 1.96/sqrt(N)
    var bart = 1.96 / Math.sqrt(res.total_draws);
    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "rgba(110,231,183,0.55)";
    ctx.beginPath(); ctx.moveTo(rx0, mapAcf(bart)); ctx.lineTo(rx0 + rW, mapAcf(bart)); ctx.stroke();
    ctx.restore();

    var bw = rW / nShow;
    for (var k = 0; k < nShow; k++) {
      var r = res.acf[k];
      var yBar = mapAcf(r);
      ctx.fillStyle = Math.abs(r) > bart * 2 ? "#fca5a5" : "#6ee7b7";
      ctx.fillRect(rx0 + k * bw + 1.5, Math.min(y0, yBar), Math.max(3, bw - 3), Math.abs(yBar - y0));
    }
    ctx.fillStyle = "#9c9284";
    ctx.fillText("Lag 1", rx0, H - 8);
    ctx.fillText("Lag " + nShow, rx0 + rW - 34, H - 8);
  }

  var lastCSV = "", lastReport = null;

  async function runAudit(csvText, label) {
    lastCSV = csvText;
    document.getElementById("mcmc-filename").textContent = label;
    var parsed = parseChainsCSV(csvText);
    var pill = document.getElementById("mcmc-status-pill");
    if (parsed.error) {
      pill.className = "of-pill is-warn";
      pill.textContent = "CSV ERROR: " + parsed.error;
      return;
    }
    var res = analyzeMCMC(parsed);

    document.getElementById("mcmc-out-rhat").textContent = res.split_rhat.toFixed(4);
    document.getElementById("mcmc-out-ess").textContent = Math.round(res.ess_bulk) + " (" + res.ess_ratio_pct.toFixed(1) + "%)";
    document.getElementById("mcmc-out-mean").textContent = res.mean.toFixed(3) + " ± " + res.sd.toFixed(3);
    document.getElementById("mcmc-out-ci").textContent = "[" + res.ci95[0].toFixed(2) + ", " + res.ci95[1].toFixed(2) + "]";
    document.getElementById("mcmc-out-mcse").textContent = res.mcse.toFixed(4);
    document.getElementById("mcmc-out-draws").textContent = res.n_chains + " × " + res.draws_per_chain + " (" + res.total_draws + ")";

    if (res.status === "CONVERGED_PUBLICATION_GRADE") {
      pill.className = "of-pill is-ok";
      pill.textContent = "CONVERGED · SPLIT-R̂ = " + res.split_rhat.toFixed(4) + " <= 1.01 · ESS = " + Math.round(res.ess_bulk);
    } else {
      pill.className = "of-pill is-warn";
      pill.textContent = res.status + " · SPLIT-R̂ = " + res.split_rhat.toFixed(3) + " · ESS = " + Math.round(res.ess_bulk);
    }

    var latex = [
      "\\begin{table}[htbp]",
      "\\centering",
      "\\caption{Bayesian MCMC Convergence Diagnostics (" + res.n_chains + " chains $\\times$ " + res.draws_per_chain + " draws).}",
      "\\begin{tabular}{lccccc}",
      "\\toprule",
      "Parameter & Mean $\\pm$ SD & 95\\% CI & Split-$\\hat{R}$ & $\\text{ESS}_{\\text{bulk}}$ & MCSE \\\\",
      "\\midrule",
      res.param.replace(/_/g, "\\_") + " & $" + res.mean.toFixed(3) + " \\pm " + res.sd.toFixed(3) + "$ & $[" + res.ci95[0].toFixed(2) + ",\\," + res.ci95[1].toFixed(2) + "]$ & " + res.split_rhat.toFixed(4) + " & " + Math.round(res.ess_bulk) + " & " + res.mcse.toFixed(4) + " \\\\",
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}"
    ].join("\n");
    document.getElementById("mcmc-latex").textContent = latex;

    var report = {
      schema: "periastra.mcmc_diagnostics.v1",
      param: res.param,
      n_chains: res.n_chains,
      draws_per_chain: res.draws_per_chain,
      mean: Number(res.mean.toFixed(5)),
      sd: Number(res.sd.toFixed(5)),
      ci95: [Number(res.ci95[0].toFixed(4)), Number(res.ci95[1].toFixed(4))],
      split_rhat: Number(res.split_rhat.toFixed(5)),
      ess_bulk: Number(res.ess_bulk.toFixed(1)),
      mcse: Number(res.mcse.toFixed(5)),
      status: res.status
    };
    if (window.crypto && window.crypto.subtle) {
      var dig = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(report)));
      report.sha256 = Array.from(new Uint8Array(dig)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    }
    lastReport = report;
    document.getElementById("mcmc-sha").textContent = "WebCrypto SHA-256 Receipt: " + (report.sha256 || "ready");
    drawCanvas(res);
  }

  var labels = {
    converged: "Preset: Converged 4-Chain Cosmology H0 Posterior (1,200 draws)",
    drift: "Preset: Non-Stationary Burn-In Drift (Split-R̂ Fail)",
    bimodal: "Preset: Mode-Trapped Bimodal Chain (Chain 4 Stuck)",
    autocorr: "Preset: High-Autocorrelation Metropolis (Low ESS)"
  };

  root.querySelectorAll("[data-mcmc-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      root.querySelectorAll("[data-mcmc-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      var k = btn.getAttribute("data-mcmc-preset");
      runAudit(buildPresetCSV(k), labels[k] || k);
    });
  });

  var fileInput = document.getElementById("mcmc-file");
  if (fileInput) {
    fileInput.addEventListener("change", function (e) {
      var f = e.target.files && e.target.files[0];
      if (!f) return;
      var r = new FileReader();
      r.onload = function (ev) { runAudit(String(ev.target.result || ""), "Local CSV: " + f.name); };
      r.readAsText(f);
    });
  }

  document.getElementById("mcmc-copy-latex").addEventListener("click", function () {
    var txt = document.getElementById("mcmc-latex").textContent;
    if (window.PeriastraCopy) window.PeriastraCopy.copy(txt, document.getElementById("mcmc-copy-latex"), "Copied LaTeX");
    else if (navigator.clipboard) navigator.clipboard.writeText(txt);
  });
  document.getElementById("mcmc-dl-json").addEventListener("click", function () {
    if (!lastReport) return;
    var blob = new Blob([JSON.stringify(lastReport, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-mcmc-diagnostics.json";
    a.click();
  });
  document.getElementById("mcmc-dl-csv").addEventListener("click", function () {
    var blob = new Blob([lastCSV || buildPresetCSV("converged")], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "periastra-mcmc-chains-sample.csv";
    a.click();
  });

  var raf = 0;
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(function () {
      runAudit(lastCSV || buildPresetCSV("converged"), document.getElementById("mcmc-filename").textContent);
    });
  }, { passive: true });

  runAudit(buildPresetCSV("converged"), labels.converged);
})();

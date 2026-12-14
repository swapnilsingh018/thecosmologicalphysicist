/* Periastra Workbench — Offline OpenFOAM Residual & Convergence Log Analyzer
 * 100% browser-local parser for log.simpleFoam / log.pimpleFoam / log.chtMultiRegionFoam.
 * Zero server upload. Extracts Initial/Final residuals & continuity errors, detects
 * stalling or pressure-velocity oscillation, recommends fvSolution tuning & exports SVG/JSON.
 */
(function () {
  "use strict";

  const root = document.querySelector("[data-of-log-tool]");
  if (!root) return;

  const $ = (s) => root.querySelector(s);
  const $$ = (s) => Array.from(root.querySelectorAll(s));

  const COLORS = {
    Ux: "#57bfa1",
    Uy: "#38bdf8",
    Uz: "#818cf8",
    p: "#f4be57",
    p_rgh: "#f4be57",
    h: "#fb923c",
    T: "#f87171",
    k: "#c084fc",
    omega: "#e879f9",
    epsilon: "#a78bfa",
  };

  function synthLog(mode) {
    const lines = ["/*---------------------------------------------------------------------------*\\", "| =========                 | OpenFOAM v2406 (Periastra Sample Log)           |", "\\*---------------------------------------------------------------------------*/"];
    const n = 160;
    for (let i = 1; i <= n; i++) {
      lines.push(`Time = ${i}`);
      const t = i / n;
      let ux, uy, pr, h;
      if (mode === "converged") {
        ux = 0.42 * Math.exp(-14.2 * t) + 1.2e-7;
        uy = 0.35 * Math.exp(-14.0 * t) + 1.5e-7;
        pr = 0.85 * Math.exp(-13.8 * t) + 4.5e-7;
        h = 0.28 * Math.exp(-14.8 * t) + 8.0e-8;
      } else if (mode === "oscillating") {
        const osc = 1.0 + 0.68 * Math.sin(i * 1.15);
        ux = (0.18 * Math.exp(-2.4 * t) + 4.5e-3) * osc;
        uy = (0.15 * Math.exp(-2.2 * t) + 3.8e-3) * osc;
        pr = (0.55 * Math.exp(-1.8 * t) + 2.8e-2) * (1.0 + 0.78 * Math.cos(i * 1.15));
        h = (0.12 * Math.exp(-2.5 * t) + 1.9e-3) * osc;
      } else {
        // Stalled plateau at ~1e-3 with growing continuity drift
        ux = 0.32 * Math.exp(-4.5 * Math.min(t, 0.35)) + 1.4e-3;
        uy = 0.28 * Math.exp(-4.2 * Math.min(t, 0.35)) + 1.1e-3;
        pr = 0.68 * Math.exp(-3.1 * Math.min(t, 0.35)) + 8.5e-3;
        h = 0.22 * Math.exp(-3.8 * Math.min(t, 0.35)) + 2.2e-3;
      }
      lines.push(`smoothSolver:  Solving for Ux, Initial residual = ${ux.toExponential(4)}, Final residual = ${(ux * 0.14).toExponential(4)}, No Iterations 4`);
      lines.push(`smoothSolver:  Solving for Uy, Initial residual = ${uy.toExponential(4)}, Final residual = ${(uy * 0.16).toExponential(4)}, No Iterations 4`);
      lines.push(`GAMG:  Solving for p_rgh, Initial residual = ${pr.toExponential(4)}, Final residual = ${(pr * 0.08).toExponential(4)}, No Iterations 6`);
      lines.push(`smoothSolver:  Solving for h, Initial residual = ${h.toExponential(4)}, Final residual = ${(h * 0.11).toExponential(4)}, No Iterations 3`);
      const cont = mode === "converged" ? 1.8e-12 * Math.exp(-2 * t) : (mode === "oscillating" ? 4.2e-4 * (1 + t) : 8.5e-6 * (1 + 2 * t));
      lines.push(`time step continuity errors : sum local = ${cont.toExponential(3)}, global = ${(cont * 0.12).toExponential(3)}, cumulative = ${(cont * i * 0.05).toExponential(3)}`);
    }
    return lines.join("\n");
  }

  function parseOpenFOAMLog(text) {
    const lines = text.split(/\r?\n/);
    const series = {};
    const contErrors = [];
    let curTime = 0;
    const reTime = /^Time\s*=\s*([0-9eE.+\-]+)/;
    const reSolve = /Solving for ([A-Za-z0-9_.\-]+),\s*Initial residual\s*=\s*([0-9eE.+\-]+),\s*Final residual\s*=\s*([0-9eE.+\-]+)/;
    const reCont = /continuity errors\s*:\s*sum local\s*=\s*([0-9eE.+\-]+),\s*global\s*=\s*([0-9eE.+\-]+)/;

    for (let i = 0; i < lines.length; i++) {
      const ln = lines[i];
      const mt = reTime.exec(ln);
      if (mt) {
        const tv = parseFloat(mt[1]);
        if (Number.isFinite(tv)) curTime = tv;
        continue;
      }
      const ms = reSolve.exec(ln);
      if (ms) {
        const fld = ms[1];
        const ini = parseFloat(ms[2]);
        const fin = parseFloat(ms[3]);
        if (Number.isFinite(ini) && ini > 0) {
          if (!series[fld]) series[fld] = [];
          series[fld].push({ t: curTime || (series[fld].length + 1), init: ini, final: fin });
        }
        continue;
      }
      const mc = reCont.exec(ln);
      if (mc) {
        const gl = Math.abs(parseFloat(mc[2]));
        if (Number.isFinite(gl)) contErrors.push(gl);
      }
    }
    return { series, contErrors, lineCount: lines.length };
  }

  function diagnose(parsed) {
    const fields = Object.keys(parsed.series);
    if (!fields.length) {
      return { status: "NO_DATA", badge: "No OpenFOAM residual lines detected", advice: ["Drop a raw log.simpleFoam, log.pimpleFoam, or log.chtMultiRegionFoam file containing 'Solving for ..., Initial residual = ...' lines."], finalMin: null, maxCont: null };
    }
    let worstFinal = 0;
    let oscDetected = false;
    let stalledDetected = false;
    const perField = [];

    fields.forEach((f) => {
      const arr = parsed.series[f];
      const last = arr[arr.length - 1].init;
      worstFinal = Math.max(worstFinal, last);
      const tail = arr.slice(Math.max(0, arr.length - 25));
      let signFlips = 0;
      for (let k = 2; k < tail.length; k++) {
        const d1 = tail[k - 1].init - tail[k - 2].init;
        const d2 = tail[k].init - tail[k - 1].init;
        if (d1 * d2 < 0) signFlips++;
      }
      const tailMin = Math.min(...tail.map((x) => x.init));
      const tailMax = Math.max(...tail.map((x) => x.init));
      const spread = tailMax / Math.max(1e-20, tailMin);
      if (signFlips >= 4 && spread > 1.35) oscDetected = true;
      const firstTail = tail[0].init;
      if (arr.length >= 25 && last >= 1e-4 && Math.abs(Math.log10(last) - Math.log10(firstTail)) < 0.25) stalledDetected = true;
      perField.push({ field: f, n: arr.length, first: arr[0].init, last });
    });

    const maxCont = parsed.contErrors.length ? Math.max(...parsed.contErrors) : null;
    const advice = [];
    let status = "CONVERGED";
    let badge = "CONVERGED · RESIDUALS < 1e-4";

    if (oscDetected) {
      status = "OSCILLATING";
      badge = "PRESSURE–VELOCITY OSCILLATION DETECTED";
      advice.push("Reduce fvSolution relaxationFactors: fields { p_rgh 0.2; } and equations { U 0.5; h 0.6; }.");
      advice.push("Switch gradSchemes to cellLimited Gauss linear 1 and verify mesh non-orthogonality (< 70°); set nNonOrthogonalCorrectors 2.");
    } else if (stalledDetected || worstFinal >= 1e-4) {
      status = "STALLED";
      badge = stalledDetected ? "STALLED PLATEAU · NOT CONVERGED" : "NOT CONVERGED · RESIDUAL >= 1e-4";
      advice.push(`Worst final initial residual is ${worstFinal.toExponential(2)} (>= 1e-4 ASME/industrial target).`);
      advice.push("Tighten inner solver relTol to 0.01 (or 0 for final corrector) and inspect skewness/aspect-ratio cells via checkMesh.");
      if (maxCont !== null && maxCont > 1e-5) {
        advice.push(`Global continuity error peaked at ${maxCont.toExponential(2)} — increase p_rgh GAMG tolerance tightening or use PIMPLE momentumPredictor yes.`);
      }
    } else {
      advice.push(`All ${fields.length} solved fields converged smoothly (worst final residual ${worstFinal.toExponential(2)}).`);
      if (maxCont !== null) advice.push(`Max global continuity error: ${maxCont.toExponential(2)} (mass-conservative).`);
      advice.push("Next step: verify mesh independence across 3 grids in the Roache GCI Calculator.");
    }

    return { status, badge, advice, worstFinal, maxCont, perField };
  }

  let currentParsed = null;
  let currentDiag = null;
  let hiddenFields = new Set();

  function drawChart(parsed) {
    const cv = $("#of-cv");
    if (!cv) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(280, Math.floor(cv.clientWidth || 640));
    const h = 285;
    if (cv.width !== Math.floor(w * dpr) || cv.height !== Math.floor(h * dpr)) {
      cv.width = Math.floor(w * dpr);
      cv.height = Math.floor(h * dpr);
    }
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    const fields = Object.keys(parsed.series).filter((f) => !hiddenFields.has(f));
    if (!fields.length) return;

    const x0 = 56, x1 = w - 18, y0 = 24, y1 = h - 32;
    const pw = x1 - x0, ph = y1 - y0;

    let minLog = -6, maxLog = 0, maxT = 1;
    fields.forEach((f) => {
      parsed.series[f].forEach((pt) => {
        const lg = Math.log10(Math.max(1e-12, pt.init));
        minLog = Math.min(minLog, Math.floor(lg));
        maxLog = Math.max(maxLog, Math.ceil(lg));
        maxT = Math.max(maxT, pt.t);
      });
    });
    minLog = Math.max(-10, minLog);
    maxLog = Math.min(1, maxLog);
    const toX = (t) => x0 + (t / Math.max(1, maxT)) * pw;
    const toY = (lg) => y1 - ((lg - minLog) / Math.max(1, maxLog - minLog)) * ph;

    // Log gridlines
    ctx.strokeStyle = "rgba(212,155,84,0.1)";
    ctx.lineWidth = 1;
    for (let dec = minLog; dec <= maxLog; dec++) {
      const yy = toY(dec);
      ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke();
      ctx.fillStyle = "#9c8f7f";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(`1e${dec}`, 8, yy + 3);
    }

    // 1e-4 industrial convergence threshold line
    if (-4 >= minLog && -4 <= maxLog) {
      const y4 = toY(-4);
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = "rgba(87,191,161,0.55)";
      ctx.beginPath(); ctx.moveTo(x0, y4); ctx.lineTo(x1, y4); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillText("1e-4 TARGET", x1 - 76, y4 - 4);
    }

    // Series curves
    fields.forEach((f, idx) => {
      const arr = parsed.series[f];
      ctx.strokeStyle = COLORS[f] || `hsl(${(idx * 67) % 360}, 72%, 65%)`;
      ctx.lineWidth = 1.9;
      ctx.beginPath();
      arr.forEach((pt, k) => {
        const px = toX(pt.t);
        const py = toY(Math.log10(Math.max(1e-12, pt.init)));
        if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      });
      ctx.stroke();
    });

    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(`Iteration / Time (0 → ${maxT})`, x0 + 6, h - 10);
    ctx.fillStyle = "#f4be57";
    const hdr = w < 440 ? "OPENFOAM RESIDUALS (LOG10) · LOCAL" : "OPENFOAM INITIAL RESIDUALS (LOG10) · 100% LOCAL BROWSER PARSE";
    ctx.fillText(hdr, x0 + 4, 14, Math.max(120, w - x0 - 16));
  }

  function renderPills(parsed) {
    const box = $("#of-field-pills");
    if (!box) return;
    box.innerHTML = "";
    Object.keys(parsed.series).forEach((f, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = hiddenFields.has(f) ? "" : "is-active";
      const col = COLORS[f] || `hsl(${(idx * 67) % 360}, 72%, 65%)`;
      btn.innerHTML = `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${col};margin-right:5px"></span>${f}`;
      btn.addEventListener("click", () => {
        if (hiddenFields.has(f)) hiddenFields.delete(f); else hiddenFields.add(f);
        renderPills(parsed);
        drawChart(parsed);
      });
      box.appendChild(btn);
    });
  }

  function runAnalysis(rawText) {
    hiddenFields.clear();
    const parsed = parseOpenFOAMLog(rawText);
    const diag = diagnose(parsed);
    currentParsed = parsed;
    currentDiag = diag;

    $("#of-out-fields").textContent = String(Object.keys(parsed.series).length);
    $("#of-out-lines").textContent = parsed.lineCount.toLocaleString();
    $("#of-out-worst").textContent = diag.worstFinal ? diag.worstFinal.toExponential(2) : "—";
    $("#of-out-cont").textContent = diag.maxCont !== null ? diag.maxCont.toExponential(2) : "n/a";
    const badge = $("#of-status-badge");
    badge.textContent = diag.badge;
    badge.className = "of-pill " + (diag.status === "CONVERGED" ? "is-ok" : "is-warn");

    const adv = $("#of-advice");
    adv.innerHTML = diag.advice.map((a) => `<li>${a}</li>`).join("");

    renderPills(parsed);
    drawChart(parsed);
  }

  // Presets
  const PRESET_NAMES = {
    converged: "Sample: Converged chtMultiRegionFoam (160 iters)",
    oscillating: "Sample: Oscillating p_rgh–U Coupling (160 iters)",
    stalled: "Sample: Stalled Plateau + Continuity Drift (160 iters)",
  };
  $$("[data-of-preset]").forEach((b) => {
    b.addEventListener("click", () => {
      const key = b.getAttribute("data-of-preset");
      $$("[data-of-preset]").forEach((x) => x.classList.toggle("is-active", x === b));
      if ($("#of-filename")) $("#of-filename").textContent = PRESET_NAMES[key] || "Sample OpenFOAM log";
      runAnalysis(synthLog(key));
    });
  });

  // File drop & file picker (100% local FileReader)
  const drop = $("#of-drop");
  const finp = $("#of-file");
  function handleFile(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      if ($("#of-filename")) $("#of-filename").textContent = `Loaded locally: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
      runAnalysis(String(reader.result || ""));
    };
    reader.readAsText(file);
  }
  if (finp) finp.addEventListener("change", () => handleFile(finp.files && finp.files[0]));
  if (drop) {
    ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("is-drag"); }));
    ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("is-drag"); }));
    drop.addEventListener("drop", (e) => handleFile(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]));
  }

  // Export JSON diagnostics
  const btnJson = $("#of-export-json");
  if (btnJson) {
    btnJson.addEventListener("click", () => {
      if (!currentDiag) return;
      const blob = new Blob([JSON.stringify({ schema: "periastra.openfoam.log_audit.v1", timestamp_utc: new Date().toISOString(), ...currentDiag }, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-openfoam-log-audit.json";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  // Export vector SVG plot
  const btnSvg = $("#of-export-svg");
  if (btnSvg) {
    btnSvg.addEventListener("click", () => {
      if (!currentParsed) return;
      const fields = Object.keys(currentParsed.series).filter((f) => !hiddenFields.has(f));
      if (!fields.length) return;
      const W = 760, H = 340, x0 = 64, x1 = W - 24, y0 = 32, y1 = H - 38;
      const pw = x1 - x0, ph = y1 - y0;
      let minLog = -6, maxLog = 0, maxT = 1;
      fields.forEach((f) => currentParsed.series[f].forEach((pt) => {
        const lg = Math.log10(Math.max(1e-12, pt.init));
        minLog = Math.min(minLog, Math.floor(lg));
        maxLog = Math.max(maxLog, Math.ceil(lg));
        maxT = Math.max(maxT, pt.t);
      }));
      minLog = Math.max(-10, minLog); maxLog = Math.min(1, maxLog);
      const toX = (t) => (x0 + (t / Math.max(1, maxT)) * pw).toFixed(1);
      const toY = (lg) => (y1 - ((lg - minLog) / Math.max(1, maxLog - minLog)) * ph).toFixed(1);
      const grid = [];
      for (let dec = minLog; dec <= maxLog; dec++) {
        const yy = toY(dec);
        grid.push(`<line x1="${x0}" y1="${yy}" x2="${x1}" y2="${yy}" stroke="#2d261e" stroke-width="1"/>`);
        grid.push(`<text x="12" y="${Number(yy) + 3}" fill="#9c8f7f" font-family="monospace" font-size="11">1e${dec}</text>`);
      }
      const paths = fields.map((f, idx) => {
        const col = COLORS[f] || `hsl(${(idx * 67) % 360},72%,65%)`;
        const d = currentParsed.series[f].map((pt, k) => `${k === 0 ? "M" : "L"}${toX(pt.t)} ${toY(Math.log10(Math.max(1e-12, pt.init)))}`).join(" ");
        return `<path d="${d}" fill="none" stroke="${col}" stroke-width="2"/>`;
      }).join("");
      const svg = `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="#080706"/>${grid.join("")}${paths}<text x="${x0}" y="20" fill="#f4be57" font-family="monospace" font-size="12">Periastra Workbench · OpenFOAM Initial Residuals (${fields.join(", ")})</text><text x="${x0}" y="${H - 12}" fill="#b5a694" font-family="monospace" font-size="11">Iteration / Time (0 to ${maxT})</text></svg>\n`;
      const blob = new Blob([svg], { type: "image/svg+xml" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "periastra-openfoam-residuals.svg";
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  // Boot default preset
  runAnalysis(synthLog("converged"));
  let rRaf = 0;
  window.addEventListener("resize", () => {
    if (rRaf || !currentParsed) return;
    rRaf = requestAnimationFrame(() => { rRaf = 0; drawChart(currentParsed); });
  }, { passive: true });
})();

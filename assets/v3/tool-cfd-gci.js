/* Periastra Engineering Workbench — Roache (1998) / ASME V&V 20 3-Grid CFD GCI Calculator
 * Exact pure-float64 fixed-point solver for general non-constant refinement ratios (r21 != r32).
 * Zero external dependencies, URL-state shareable, 1-click publication LaTeX & JSON export.
 */
(function () {
  "use strict";

  const root = document.querySelector("[data-gci-tool]");
  if (!root) return;

  const $ = (s) => root.querySelector(s);
  const $$ = (s) => Array.from(root.querySelectorAll(s));

  const PRESETS = {
    asme_celik: {
      name: "ASME V&V 20 / Celik (2008) Table 1 (2D)",
      dim: 2, n3: 4500, n2: 8000, n1: 18000,
      f3: 6.0042, f2: 6.0637, f1: 6.063,
      qty: "Reattachment Length x_r/H", unit: "",
    },
    gb200_cht: {
      name: "Periastra GB200 3D Cold-Plate CHT-FVM (3D)",
      dim: 3, n3: 560, n2: 1600, n1: 3696,
      f3: 68.12, f2: 67.51, f1: 67.3303,
      qty: "Peak Junction Temperature T_j,max", unit: " °C",
    },
    ns_microchannel: {
      name: "Periastra MAC Navier–Stokes Channel (2D)",
      dim: 2, n3: 1800, n2: 4050, n1: 7200,
      f3: 68.42, f2: 67.85, f1: 67.40,
      qty: "Peak Silicon Temperature T_j", unit: " °C",
    },
    airfoil_cd: {
      name: "NACA 0012 RANS Drag Coefficient C_D (2D)",
      dim: 2, n3: 16000, n2: 64000, n1: 256000,
      f3: 0.00862, f2: 0.00834, f1: 0.00826,
      qty: "Drag Coefficient C_D", unit: "",
    },
  };

  function solveRoacheGCI(dim, n3, n2, n1, f3, f2, f1, fs) {
    if (!(n1 > n2 && n2 > n3 && n3 > 0)) {
      return { error: "Grid cell counts must strictly increase: Fine (N1) > Medium (N2) > Coarse (N3) > 0." };
    }
    const r21 = Math.pow(n1 / n2, 1.0 / dim);
    const r32 = Math.pow(n2 / n3, 1.0 / dim);
    const e21 = f2 - f1;
    const e32 = f3 - f2;
    const convRatio = Math.abs(e32) > 1e-15 ? e21 / e32 : 0.0;

    let convType = "Monotonic convergence";
    if (convRatio < 0) convType = "Oscillatory convergence";
    else if (convRatio >= 1) convType = "Divergence (or non-asymptotic)";

    if (Math.abs(e21) < 1e-14 || Math.abs(e32) < 1e-14) {
      return { error: "Solution differences (f2 - f1) or (f3 - f2) are identically zero — cannot compute observed order p." };
    }

    // Exact Celik et al. (2008) / Roache (1998) fixed-point iteration for non-constant r21, r32
    const s = Math.sign(e32 / e21) || 1;
    let p = Math.max(0.25, Math.min(4.0, Math.abs(Math.log(Math.abs(e32 / e21))) / Math.log(r21)));
    for (let it = 0; it < 80; it++) {
      const num = Math.pow(r21, p) - s;
      const den = Math.pow(r32, p) - s;
      if (num <= 1e-12 || den <= 1e-12) break;
      const q = Math.log(num / den);
      const pNext = (1.0 / Math.log(r21)) * Math.abs(Math.log(Math.abs(e32 / e21)) + q);
      if (!Number.isFinite(pNext) || pNext <= 0.05 || pNext > 8.0) break;
      if (Math.abs(pNext - p) < 1e-10) { p = pNext; break; }
      p = 0.5 * p + 0.5 * pNext;
    }

    const r21p = Math.pow(r21, p);
    const r32p = Math.pow(r32, p);
    const fExt21 = (r21p * f1 - f2) / (r21p - 1.0);
    const ea21Pct = Math.abs((f1 - f2) / Math.max(1e-15, Math.abs(f1))) * 100.0;
    const ea32Pct = Math.abs((f2 - f3) / Math.max(1e-15, Math.abs(f2))) * 100.0;
    const eExt21Pct = Math.abs((fExt21 - f1) / Math.max(1e-15, Math.abs(fExt21))) * 100.0;
    const gciFinePct = (fs * ea21Pct) / Math.max(1e-12, r21p - 1.0);
    const gciMedPct = (fs * ea32Pct) / Math.max(1e-12, r32p - 1.0);
    const asympRatio = gciMedPct / Math.max(1e-12, r21p * gciFinePct);
    const inAsymptotic = asympRatio >= 0.85 && asympRatio <= 1.15;

    return {
      r21, r32, e21, e32, convRatio, convType, p,
      fExt21, ea21Pct, ea32Pct, eExt21Pct,
      gciFinePct, gciMedPct, asympRatio, inAsymptotic,
      h1: 1.0, h2: r21, h3: r21 * r32,
    };
  }

  function drawPlot(res, f3, f2, f1, unit) {
    const cv = $("#gci-cv");
    if (!cv) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(280, Math.floor(cv.clientWidth || 560));
    const h = 240;
    if (cv.width !== Math.floor(w * dpr) || cv.height !== Math.floor(h * dpr)) {
      cv.width = Math.floor(w * dpr);
      cv.height = Math.floor(h * dpr);
    }
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#080706";
    ctx.fillRect(0, 0, w, h);

    const x0 = 64, x1 = w - 24, y0 = 26, y1 = h - 34;
    const pw = x1 - x0, ph = y1 - y0;
    const pts = [
      { h: 0, f: res.fExt21, lbl: "h→0 (Ext)", col: "#57bfa1" },
      { h: res.h1, f: f1, lbl: "Fine (N1)", col: "#f4be57" },
      { h: res.h2, f: f2, lbl: "Med (N2)", col: "#d49b54" },
      { h: res.h3, f: f3, lbl: "Coarse (N3)", col: "#9c8f7f" },
    ];
    const maxH = res.h3 * 1.12;
    const fVals = pts.map((pt) => pt.f);
    const span = Math.max(1e-6, Math.max(...fVals) - Math.min(...fVals));
    const minY = Math.min(...fVals) - 0.25 * span;
    const maxY = Math.max(...fVals) + 0.25 * span;

    const toX = (hv) => x0 + (hv / maxH) * pw;
    const toY = (fv) => y1 - ((fv - minY) / Math.max(1e-12, maxY - minY)) * ph;

    // Gridlines
    ctx.strokeStyle = "rgba(212,155,84,0.1)";
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const yy = y0 + (ph * i) / 4;
      ctx.beginPath(); ctx.moveTo(x0, yy); ctx.lineTo(x1, yy); ctx.stroke();
      const val = maxY - ((maxY - minY) * i) / 4;
      ctx.fillStyle = "#9c8f7f";
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillText(val.toPrecision(5), 4, yy + 3);
    }

    // Asymptotic curve f(h) = f_ext + c * h^p
    const cCoeff = (f1 - res.fExt21) / Math.pow(res.h1, res.p);
    ctx.strokeStyle = "#57bfa1";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    for (let s = 0; s <= 60; s++) {
      const hv = (s / 60) * res.h3;
      const fv = res.fExt21 + cCoeff * Math.pow(hv, res.p);
      const px = toX(hv), py = toY(fv);
      if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();

    // Fine-grid GCI uncertainty error bar at h = h1
    const gciAbs = Math.abs(f1) * (res.gciFinePct / 100.0);
    const fx1 = toX(res.h1);
    ctx.strokeStyle = "#f4be57";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(fx1, toY(f1 - gciAbs));
    ctx.lineTo(fx1, toY(f1 + gciAbs));
    ctx.stroke();

    // Points
    pts.forEach((pt) => {
      const px = toX(pt.h), py = toY(pt.f);
      ctx.fillStyle = pt.col;
      ctx.beginPath(); ctx.arc(px, py, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#e8dfd2";
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillText(pt.lbl, Math.min(w - 64, px + 6), Math.max(16, py - 6));
    });

    ctx.fillStyle = "#b5a694";
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("Normalized Grid Spacing h / h_fine  →  (h = 0 is Richardson Continuum Limit)", x0 + 6, h - 10);
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(`f_ext = ${res.fExt21.toPrecision(6)}${unit} · p = ${res.p.toFixed(3)} · GCI_fine = ${res.gciFinePct.toFixed(3)}%`, x0 + 6, 15);
  }

  function buildLatex(res, dim, n3, n2, n1, f3, f2, f1, qty, unit) {
    return [
      "% ASME V&V 20 / Roache (1998) Grid Convergence Study — Generated via swapnilsingh.co.in/workbench/cfd-gci.html",
      "\\begin{table}[htbp]",
      "\\centering",
      `\\caption{Three-grid Roache GCI mesh independence study (${dim}D, ${qty}).}`,
      "\\begin{tabular}{lrrr}",
      "\\toprule",
      "Grid Level & Cell Count $N$ & Relative Spacing $h/h_1$ & " + qty + (unit ? ` (${unit.trim()})` : "") + " \\\\",
      "\\midrule",
      `Coarse ($N_3$) & ${n3.toLocaleString()} & ${res.h3.toFixed(3)} & ${f3} \\\\`,
      `Medium ($N_2$) & ${n2.toLocaleString()} & ${res.h2.toFixed(3)} & ${f2} \\\\`,
      `Fine ($N_1$)   & ${n1.toLocaleString()} & 1.000 & ${f1} \\\\`,
      `Richardson ($h \\to 0$) & $\\infty$ & 0.000 & \\textbf{${res.fExt21.toPrecision(6)}} \\\\`,
      "\\midrule",
      `\\multicolumn{4}{l}{$r_{21}=${res.r21.toFixed(3)}$, $r_{32}=${res.r32.toFixed(3)}$, observed order $p=${res.p.toFixed(3)}$, $\\mathrm{GCI}_{\\text{fine}}=${res.gciFinePct.toFixed(3)}\\%$, asymptotic ratio $= ${res.asympRatio.toFixed(3)}$} \\\\`,
      "\\bottomrule",
      "\\end{tabular}",
      "\\end{table}",
    ].join("\n");
  }

  function update() {
    const dim = parseInt($("#gci-dim").value, 10) || 3;
    const n3 = parseFloat($("#gci-n3").value);
    const n2 = parseFloat($("#gci-n2").value);
    const n1 = parseFloat($("#gci-n1").value);
    const f3 = parseFloat($("#gci-f3").value);
    const f2 = parseFloat($("#gci-f2").value);
    const f1 = parseFloat($("#gci-f1").value);
    const fs = parseFloat($("#gci-fs").value) || 1.25;
    const qty = $("#gci-qty").value.trim() || "Quantity of Interest";
    const unit = $("#gci-unit").value || "";

    const res = solveRoacheGCI(dim, n3, n2, n1, f3, f2, f1, fs);
    const errBox = $("#gci-error");
    if (res.error) {
      if (errBox) { errBox.hidden = false; errBox.textContent = res.error; }
      return;
    }
    if (errBox) errBox.hidden = true;

    $("#gci-out-r").textContent = `${res.r21.toFixed(3)} / ${res.r32.toFixed(3)}`;
    $("#gci-out-p").textContent = res.p.toFixed(3);
    $("#gci-out-ext").textContent = `${res.fExt21.toPrecision(6)}${unit}`;
    $("#gci-out-fine").textContent = `${res.gciFinePct.toFixed(3)}%`;
    $("#gci-out-med").textContent = `${res.gciMedPct.toFixed(3)}%`;
    $("#gci-out-asymp").textContent = `${res.asympRatio.toFixed(3)} (${res.inAsymptotic ? "ASYMPTOTIC" : "CHECK"})`;
    $("#gci-out-asymp").style.color = res.inAsymptotic ? "#6ee7b7" : "#f4be57";
    $("#gci-out-type").textContent = res.convType;
    $("#gci-latex").textContent = buildLatex(res, dim, n3, n2, n1, f3, f2, f1, qty, unit);

    drawPlot(res, f3, f2, f1, unit);
  }

  function applyPreset(key) {
    const p = PRESETS[key];
    if (!p) return;
    $("#gci-dim").value = String(p.dim);
    $("#gci-n3").value = String(p.n3);
    $("#gci-n2").value = String(p.n2);
    $("#gci-n1").value = String(p.n1);
    $("#gci-f3").value = String(p.f3);
    $("#gci-f2").value = String(p.f2);
    $("#gci-f1").value = String(p.f1);
    $("#gci-qty").value = p.qty;
    $("#gci-unit").value = p.unit;
    $$("[data-gci-preset]").forEach((b) => b.classList.toggle("is-active", b.getAttribute("data-gci-preset") === key));
    update();
  }

  // Hydrate from URL query params if shared
  const qs = new URLSearchParams(window.location.search);
  if (qs.has("n1") && qs.has("f1")) {
    ["dim", "n3", "n2", "n1", "f3", "f2", "f1", "fs"].forEach((k) => {
      if (qs.has(k) && $(`#gci-${k}`)) $(`#gci-${k}`).value = qs.get(k);
    });
    if (qs.has("qty")) $("#gci-qty").value = qs.get("qty");
    update();
  } else {
    applyPreset("gb200_cht");
  }

  $$("[data-gci-preset]").forEach((b) => b.addEventListener("click", () => applyPreset(b.getAttribute("data-gci-preset"))));
  ["#gci-dim", "#gci-n3", "#gci-n2", "#gci-n1", "#gci-f3", "#gci-f2", "#gci-f1", "#gci-fs", "#gci-qty", "#gci-unit"].forEach((s) => {
    const el = $(s);
    if (el) el.addEventListener("input", update);
  });

  const btnCopyTex = $("#gci-copy-latex");
  if (btnCopyTex) {
    btnCopyTex.addEventListener("click", () => {
      const txt = $("#gci-latex").textContent;
      if (window.PeriastraCopy) window.PeriastraCopy(txt, btnCopyTex, "LaTeX table copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  }
  const btnShare = $("#gci-share-url");
  if (btnShare) {
    btnShare.addEventListener("click", () => {
      const u = new URL(window.location.href);
      ["dim", "n3", "n2", "n1", "f3", "f2", "f1", "fs", "qty"].forEach((k) => u.searchParams.set(k, $(`#gci-${k}`).value));
      window.history.replaceState(null, "", u.toString());
      if (window.PeriastraCopy) window.PeriastraCopy(u.toString(), btnShare, "Shareable URL copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(u.toString());
    });
  }

  let rRaf = 0;
  window.addEventListener("resize", () => {
    if (rRaf) return;
    rRaf = requestAnimationFrame(() => { rRaf = 0; update(); });
  }, { passive: true });
})();

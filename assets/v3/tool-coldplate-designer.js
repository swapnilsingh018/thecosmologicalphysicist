/* Periastra Workbench — Microchannel Cold-Plate Thermal & Hydraulic Designer + Parametric 2D CAD SVG
 * Pure client-side float64 solver implementing Shah–London (1978) rectangular-duct Po(α) & Nu(α),
 * Haaland/Gnielinski turbulent transition, exact 1D fin efficiency η_f = tanh(mH)/(mH),
 * and live parametric cross-section SVG + CSV + shareable URL export. Zero server upload.
 */
(function () {
  "use strict";

  const root = document.querySelector("[data-cp-tool]");
  if (!root) return;

  const $ = (s) => root.querySelector(s);
  const $$ = (s) => Array.from(root.querySelectorAll(s));

  const COOLANTS = {
    water: {
      name: "DI Water",
      props(tC) {
        const t = Math.max(5, Math.min(95, tC));
        return {
          rho: 1001.2 - 0.14 * t - 0.0032 * t * t,
          cp: 4181.0 + 0.35 * (t - 25),
          mu: 0.000890 * Math.exp(-0.0218 * (t - 25)),
          k: 0.607 + 0.0014 * (t - 25),
        };
      },
    },
    pg25: {
      name: "PG25 (25% Propylene Glycol)",
      props(tC) {
        const t = Math.max(5, Math.min(95, tC));
        return {
          rho: 1031.5 - 0.36 * t - 0.0022 * t * t,
          cp: 3885.0 + 2.4 * (t - 25),
          mu: 0.00215 * Math.exp(-0.0285 * (t - 25)),
          k: 0.455 + 0.0009 * (t - 25),
        };
      },
    },
    pg50: {
      name: "PG50 (50% Propylene Glycol)",
      props(tC) {
        const t = Math.max(5, Math.min(95, tC));
        return {
          rho: 1052.0 - 0.52 * t - 0.0018 * t * t,
          cp: 3550.0 + 3.1 * (t - 25),
          mu: 0.00545 * Math.exp(-0.0360 * (t - 25)),
          k: 0.362 + 0.0005 * (t - 25),
        };
      },
    },
  };

  const METALS = {
    cu110: { name: "Cu-11000 ETP Copper", k: 388.0 },
    cu101: { name: "Cu-10100 OFHC Copper", k: 398.0 },
    si: { name: "Monocrystalline Silicon", k: 148.0 },
    al6061: { name: "Al-6061-T6 Aluminum", k: 167.0 },
  };

  const PRESETS = {
    gb200: { wch: 350, tfin: 280, hfin: 3.2, tbase: 2.0, L: 110, W: 90, Q: 2400, lpm: 3.6, tin: 24, rtim: 0.08, cool: "pg25", mat: "cu110" },
    tuckerman: { wch: 50, tfin: 50, hfin: 0.302, tbase: 0.231, L: 10, W: 10, Q: 790, lpm: 0.516, tin: 23, rtim: 0.0, cool: "water", mat: "si" },
    mi355x: { wch: 260, tfin: 220, hfin: 4.0, tbase: 1.8, L: 120, W: 95, Q: 3200, lpm: 4.8, tin: 26, rtim: 0.06, cool: "pg25", mat: "cu101" },
    lowdp: { wch: 650, tfin: 400, hfin: 4.5, tbase: 2.5, L: 140, W: 110, Q: 1800, lpm: 3.2, tin: 28, rtim: 0.09, cool: "pg25", mat: "cu110" },
  };

  function shahLondonPo(alpha) {
    const a = Math.max(0, Math.min(1, alpha));
    return 96.0 * (1 - 1.3553 * a + 1.9467 * a * a - 1.7012 * Math.pow(a, 3) + 0.9564 * Math.pow(a, 4) - 0.2537 * Math.pow(a, 5));
  }

  // 3-wall heated rectangular duct with insulated top manifold cover (Shah & London 1978 / Phillips 1988)
  function shahLondonNu3Wall(alpha) {
    const a = Math.max(0, Math.min(1, alpha));
    return 8.235 * (1 - 1.883 * a + 3.767 * a * a - 5.814 * Math.pow(a, 3) + 5.361 * Math.pow(a, 4) - 2.0 * Math.pow(a, 5));
  }

  function solve(p) {
    const wCh = p.wch * 1e-6;
    const tFin = p.tfin * 1e-6;
    const H = p.hfin * 1e-3;
    const tBase = p.tbase * 1e-3;
    const L = p.L * 1e-3;
    const W = p.W * 1e-3;
    const Q = p.Q;
    const vTot = p.lpm / 60000.0;
    const tin = p.tin;
    const cool = COOLANTS[p.cool] || COOLANTS.pg25;
    const metal = METALS[p.mat] || METALS.cu110;

    const pitch = wCh + tFin;
    const nCh = Math.max(1, Math.floor(W / pitch));
    const dh = (2 * wCh * H) / (wCh + H);
    const alpha = Math.min(wCh, H) / Math.max(wCh, H);
    const areaFlow = nCh * wCh * H;
    const uCh = vTot / Math.max(1e-12, areaFlow);

    // 2-pass self-consistent bulk temperature properties
    let fp = cool.props(tin + 4.0);
    let mDot = fp.rho * vTot;
    let dT = Q / Math.max(1e-6, mDot * fp.cp);
    fp = cool.props(tin + 0.5 * dT);
    mDot = fp.rho * vTot;
    dT = Q / Math.max(1e-6, mDot * fp.cp);

    const Re = (fp.rho * uCh * dh) / fp.mu;
    const Pr = (fp.cp * fp.mu) / fp.k;
    const Po = shahLondonPo(alpha);

    let fDarcy, Nu, regime;
    if (Re < 2300) {
      regime = "Laminar";
      fDarcy = Po / Math.max(1.0, Re);
      Nu = shahLondonNu3Wall(alpha);
    } else {
      regime = Re < 4000 ? "Transitional" : "Turbulent";
      fDarcy = Math.pow(-1.8 * Math.log10(6.9 / Re), -2);
      // Gnielinski correlation (1976)
      const f8 = fDarcy / 8.0;
      const nuTurb = (f8 * (Re - 1000) * Pr) / (1 + 12.7 * Math.sqrt(f8) * (Math.pow(Pr, 2 / 3) - 1));
      if (Re < 4000) {
        const gamma = (Re - 2300) / 1700;
        const nu3 = shahLondonNu3Wall(alpha);
        Nu = (1 - gamma) * nu3 + gamma * Math.max(nuTurb, nu3);
      } else {
        Nu = Math.max(4.0, nuTurb);
      }
    }

    const hConv = (Nu * fp.k) / dh;
    const mFin = Math.sqrt((2 * hConv) / (metal.k * tFin));
    const mH = mFin * H;
    const etaFin = mH < 1e-4 ? 1.0 : Math.tanh(mH) / mH;

    // Effective convective area (channel floor + 2 insulated-tip fins per channel)
    const aEff = nCh * L * (wCh + 2 * etaFin * H);
    const aBase = L * W;
    const aBaseCm2 = aBase * 1e4;

    const rConv = 1.0 / Math.max(1e-9, hConv * aEff);
    const rCond = tBase / Math.max(1e-9, metal.k * aBase);
    const rCaloric = 1.0 / Math.max(1e-9, mDot * fp.cp);
    const rTim = (p.rtim * 1e-4) / Math.max(1e-9, aBase);
    const rTotal = rTim + rCond + rConv + rCaloric;
    const rAreaCm2 = rTotal * aBaseCm2;

    const tOut = tin + dT;
    const tJmax = tin + Q * rTotal;
    const qFlux = Q / aBaseCm2; // W/cm^2

    // Pressure drop: Darcy friction + developing & manifold minor loss (K_minor = 1.35)
    const dpFric = fDarcy * (L / dh) * 0.5 * fp.rho * uCh * uCh;
    const dpMinor = 1.35 * 0.5 * fp.rho * uCh * uCh;
    const dpPa = dpFric + dpMinor;
    const dpKpa = dpPa / 1000.0;
    const pPumpW = vTot * dpPa;

    return {
      nCh, dhUm: dh * 1e6, alpha, uCh, Re, Pr, Po, Nu, regime,
      hConv, etaFin, rConv, rCond, rCaloric, rTim, rTotal, rAreaCm2,
      dT, tOut, tJmax, qFlux, dpKpa, dpFricKpa: dpFric / 1000, dpMinorKpa: dpMinor / 1000,
      pPumpW, coolName: cool.name, matName: metal.name, fp,
    };
  }

  function renderSVG(p, res) {
    const svg = $("#cp-svg");
    if (!svg) return;
    const W = 680, H = 290;
    const showN = Math.min(12, Math.max(4, Math.round(res.nCh / 10)));
    const pitchUm = p.wch + p.tfin;
    const totalUm = showN * pitchUm + p.tfin;
    const drawX0 = 72, drawW = 536;
    const scaleX = drawW / totalUm;

    // Clamped visual height scaling so very tall or tiny fins always look sharp and legible
    const ratioH = Math.max(0.45, Math.min(3.4, (p.hfin * 1000) / Math.max(80, pitchUm)));
    const finPx = Math.round(42 + ratioH * 28);
    const basePx = Math.round(Math.max(18, Math.min(48, p.tbase * 11)));
    const timPx = p.rtim > 0 ? 7 : 0;
    const diePx = 22;

    const yBaseBot = 240 - diePx - timPx;
    const yBaseTop = yBaseBot - basePx;
    const yFinTop = Math.max(60, yBaseTop - finPx);
    const actualFinPx = Math.max(26, yBaseTop - yFinTop);

    const fins = [];
    const chans = [];
    const wFinPx = Math.max(2.5, p.tfin * scaleX);
    const wChPx = Math.max(3.0, p.wch * scaleX);

    for (let i = 0; i < showN; i++) {
      const fx = drawX0 + i * (wFinPx + wChPx);
      fins.push(`<rect x="${fx.toFixed(1)}" y="${yFinTop}" width="${wFinPx.toFixed(1)}" height="${actualFinPx}" fill="url(#cuGrad)" stroke="#d49b54" stroke-width="0.7"/>`);
      const cx = fx + wFinPx;
      chans.push(`<rect x="${cx.toFixed(1)}" y="${yFinTop}" width="${wChPx.toFixed(1)}" height="${actualFinPx}" fill="url(#fluidGrad)"/>`);
    }
    const lastFx = drawX0 + showN * (wFinPx + wChPx);
    fins.push(`<rect x="${lastFx.toFixed(1)}" y="${yFinTop}" width="${wFinPx.toFixed(1)}" height="${actualFinPx}" fill="url(#cuGrad)" stroke="#d49b54" stroke-width="0.7"/>`);

    const totalDrawW = (lastFx + wFinPx) - drawX0;
    const hotWarn = res.tJmax > 85 ? "#f87171" : "#6ee7b7";

    svg.innerHTML = `
      <defs>
        <linearGradient id="cuGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#b76e35"/>
          <stop offset="55%" stop-color="#d48c46"/>
          <stop offset="100%" stop-color="#8b4e22"/>
        </linearGradient>
        <linearGradient id="fluidGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="rgba(56,189,248,0.42)"/>
          <stop offset="100%" stop-color="rgba(244,190,87,0.52)"/>
        </linearGradient>
      </defs>
      <rect width="${W}" height="${H}" fill="#080706"/>
      <text x="16" y="18" fill="#f4be57" font-family="monospace" font-size="11">PARAMETRIC MICROCHANNEL CROSS-SECTION · ${res.nCh} CHANNELS (${showN} SHOWN)</text>
      <text x="16" y="33" fill="#b5a694" font-family="monospace" font-size="10.5">${res.matName} · ${res.coolName}</text>
      <text x="${W - 16}" y="33" text-anchor="end" fill="${hotWarn}" font-family="monospace" font-size="11">T_j,max = ${res.tJmax.toFixed(1)} °C · η_f = ${(res.etaFin * 100).toFixed(1)}%</text>
      <!-- Top Manifold Lid -->
      <rect x="${drawX0}" y="${yFinTop - 12}" width="${totalDrawW.toFixed(1)}" height="12" fill="#1d1a16" stroke="rgba(212,155,84,0.45)" stroke-width="1"/>
      <text x="${(drawX0 + totalDrawW / 2).toFixed(1)}" y="${yFinTop - 3}" text-anchor="middle" fill="#b5a694" font-family="monospace" font-size="9">TOP MANIFOLD COVER PLATE (${res.coolName} · ${p.lpm.toFixed(2)} L/min)</text>
      <!-- Channels & Fins -->
      ${chans.join("")}
      ${fins.join("")}
      <!-- Solid Baseplate -->
      <rect x="${drawX0}" y="${yBaseTop}" width="${totalDrawW.toFixed(1)}" height="${basePx}" fill="url(#cuGrad)" stroke="#f4be57" stroke-width="0.9"/>
      <text x="${(drawX0 + totalDrawW / 2).toFixed(1)}" y="${yBaseTop + basePx / 2 + 3}" text-anchor="middle" fill="#fff5dc" font-family="monospace" font-size="9.5">BASEPLATE t_b = ${p.tbase.toFixed(2)} mm (k = ${METALS[p.mat].k} W/m·K)</text>
      ${timPx ? `<rect x="${drawX0 + 24}" y="${yBaseBot}" width="${(totalDrawW - 48).toFixed(1)}" height="${timPx}" fill="rgba(248,113,113,0.55)" stroke="#f87171" stroke-width="0.7"/>` : ""}
      <!-- Silicon Die Heat Source -->
      <rect x="${drawX0 + 24}" y="${yBaseBot + timPx}" width="${(totalDrawW - 48).toFixed(1)}" height="${diePx}" fill="#1b1815" stroke="#f4be57" stroke-width="1"/>
      <text x="${(drawX0 + totalDrawW / 2).toFixed(1)}" y="${yBaseBot + timPx + 14}" text-anchor="middle" fill="#f4be57" font-family="monospace" font-size="10">HEAT SOURCE Q = ${p.Q} W · q″ = ${res.qFlux.toFixed(1)} W/cm² (${p.L} × ${p.W} mm)</text>
      <!-- Dimension Callouts -->
      <line x1="${drawX0 - 16}" y1="${yFinTop}" x2="${drawX0 - 16}" y2="${yBaseTop}" stroke="#6ee7b7" stroke-width="1.2"/>
      <line x1="${drawX0 - 21}" y1="${yFinTop}" x2="${drawX0 - 11}" y2="${yFinTop}" stroke="#6ee7b7" stroke-width="1.2"/>
      <line x1="${drawX0 - 21}" y1="${yBaseTop}" x2="${drawX0 - 11}" y2="${yBaseTop}" stroke="#6ee7b7" stroke-width="1.2"/>
      <text x="${drawX0 - 24}" y="${(yFinTop + yBaseTop) / 2 + 3}" text-anchor="end" fill="#6ee7b7" font-family="monospace" font-size="9.5">H=${p.hfin}mm</text>
      <text x="${drawX0}" y="${H - 12}" fill="#9c8f7f" font-family="monospace" font-size="10">w_ch = ${p.wch} μm · t_fin = ${p.tfin} μm · D_h = ${res.dhUm.toFixed(0)} μm · Po = ${res.Po.toFixed(1)} · Nu = ${res.Nu.toFixed(2)} · ΔP = ${res.dpKpa.toFixed(2)} kPa</text>
    `;
  }

  function renderBreakdown(res) {
    const el = $("#cp-r-bars");
    if (!el) return;
    const items = [
      ["Convective (1 / h·A_eff)", res.rConv, "#57bfa1"],
      ["Caloric Bulk Rise (1 / ṁ·c_p)", res.rCaloric, "#38bdf8"],
      ["Baseplate Conduction (t_b / kA)", res.rCond, "#f4be57"],
      ["TIM Interface (R_tim / A)", res.rTim, "#fb923c"],
    ];
    el.innerHTML = items.map(([lbl, val, col]) => {
      const pct = (val / Math.max(1e-12, res.rTotal)) * 100;
      return `<div class="cp-bar-row">
        <div class="cp-bar-head"><span>${lbl}</span><strong>${(val * 1000).toFixed(2)} mK/W (${pct.toFixed(1)}%)</strong></div>
        <div class="cp-bar-track"><i style="width:${Math.max(1, pct).toFixed(1)}%;background:${col}"></i></div>
      </div>`;
    }).join("");
  }

  function numOr(sel, def, minVal) {
    const v = parseFloat($(sel).value);
    if (!Number.isFinite(v)) return def;
    return minVal !== undefined ? Math.max(minVal, v) : v;
  }

  function readParams() {
    return {
      wch: numOr("#cp-wch", 350, 10),
      tfin: numOr("#cp-tfin", 280, 10),
      hfin: numOr("#cp-hfin", 3.2, 0.1),
      tbase: numOr("#cp-tbase", 2.0, 0.05),
      L: numOr("#cp-len", 110, 4),
      W: numOr("#cp-wid", 90, 4),
      Q: numOr("#cp-qw", 2400, 10),
      lpm: numOr("#cp-lpm", 3.6, 0.05),
      tin: numOr("#cp-tin", 24, 5),
      rtim: numOr("#cp-rtim", 0.08, 0),
      cool: $("#cp-cool").value || "pg25",
      mat: $("#cp-mat").value || "cu110",
    };
  }

  function writeParams(p) {
    $("#cp-wch").value = p.wch;
    $("#cp-tfin").value = p.tfin;
    $("#cp-hfin").value = p.hfin;
    $("#cp-tbase").value = p.tbase;
    $("#cp-len").value = p.L;
    $("#cp-wid").value = p.W;
    $("#cp-qw").value = p.Q;
    $("#cp-lpm").value = p.lpm;
    $("#cp-tin").value = p.tin;
    $("#cp-rtim").value = p.rtim;
    $("#cp-cool").value = p.cool;
    $("#cp-mat").value = p.mat;
  }

  let lastP = null, lastRes = null;

  function update() {
    const p = readParams();
    const res = solve(p);
    lastP = p;
    lastRes = res;

    $("#cp-v-wch").textContent = `${p.wch} μm`;
    $("#cp-v-tfin").textContent = `${p.tfin} μm`;
    $("#cp-v-hfin").textContent = `${p.hfin} mm`;
    $("#cp-v-lpm").textContent = `${p.lpm.toFixed(2)} L/min`;

    $("#cp-out-rth").textContent = `${res.rAreaCm2.toFixed(3)} °C·cm²/W`;
    $("#cp-out-tj").textContent = `${res.tJmax.toFixed(1)} °C`;
    $("#cp-out-tj").style.color = res.tJmax > 85 ? "#fca5a5" : "#6ee7b7";
    $("#cp-out-dp").textContent = `${res.dpKpa.toFixed(2)} kPa`;
    $("#cp-out-re").textContent = `${res.Re.toFixed(0)} (${res.regime})`;
    $("#cp-out-nu").textContent = `${res.Nu.toFixed(2)} · η=${(res.etaFin * 100).toFixed(1)}%`;
    $("#cp-out-pump").textContent = `${res.pPumpW.toFixed(2)} W · N=${res.nCh}`;

    renderSVG(p, res);
    renderBreakdown(res);
  }

  // Load URL query state if provided
  const qs = new URLSearchParams(window.location.search);
  if (qs.has("wch")) {
    const base = Object.assign({}, PRESETS.gb200);
    ["wch", "tfin", "hfin", "tbase", "L", "W", "Q", "lpm", "tin", "rtim"].forEach((k) => {
      if (qs.has(k) && isFinite(parseFloat(qs.get(k)))) base[k] = parseFloat(qs.get(k));
    });
    if (qs.has("cool") && COOLANTS[qs.get("cool")]) base.cool = qs.get("cool");
    if (qs.has("mat") && METALS[qs.get("mat")]) base.mat = qs.get("mat");
    writeParams(base);
  }

  $$("[data-cp-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.getAttribute("data-cp-preset");
      if (!PRESETS[k]) return;
      $$("[data-cp-preset]").forEach((b) => b.classList.toggle("is-active", b === btn));
      writeParams(PRESETS[k]);
      update();
    });
  });

  ["#cp-wch", "#cp-tfin", "#cp-hfin", "#cp-tbase", "#cp-len", "#cp-wid", "#cp-qw", "#cp-lpm", "#cp-tin", "#cp-rtim", "#cp-cool", "#cp-mat"].forEach((sel) => {
    const el = $(sel);
    if (el) {
      el.addEventListener("input", update);
      el.addEventListener("change", update);
    }
  });

  const btnSvg = $("#cp-dl-svg");
  if (btnSvg) {
    btnSvg.addEventListener("click", () => {
      const svg = $("#cp-svg");
      if (!svg) return;
      const src = `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 290">${svg.innerHTML}</svg>\n`;
      const blob = new Blob([src], { type: "image/svg+xml" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `periastra-coldplate-${lastP.wch}um-${lastRes.nCh}ch.svg`;
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  const btnCsv = $("#cp-dl-csv");
  if (btnCsv) {
    btnCsv.addEventListener("click", () => {
      if (!lastP || !lastRes) return;
      const rows = [
        ["parameter", "value", "unit"],
        ["channel_width_um", lastP.wch, "um"],
        ["fin_thickness_um", lastP.tfin, "um"],
        ["fin_height_mm", lastP.hfin, "mm"],
        ["baseplate_thickness_mm", lastP.tbase, "mm"],
        ["plate_length_mm", lastP.L, "mm"],
        ["plate_width_mm", lastP.W, "mm"],
        ["channels_N", lastRes.nCh, "count"],
        ["coolant", lastRes.coolName, "-"],
        ["material", lastRes.matName, "-"],
        ["heat_load_W", lastP.Q, "W"],
        ["heat_flux_W_cm2", lastRes.qFlux.toFixed(3), "W/cm2"],
        ["flow_LPM", lastP.lpm, "L/min"],
        ["channel_velocity_m_s", lastRes.uCh.toFixed(4), "m/s"],
        ["hydraulic_diameter_um", lastRes.dhUm.toFixed(2), "um"],
        ["reynolds_number", lastRes.Re.toFixed(2), "-"],
        ["poiseuille_number", lastRes.Po.toFixed(3), "-"],
        ["nusselt_number", lastRes.Nu.toFixed(3), "-"],
        ["htc_W_m2K", lastRes.hConv.toFixed(1), "W/m2K"],
        ["fin_efficiency_eta", lastRes.etaFin.toFixed(4), "-"],
        ["R_th_area_C_cm2_W", lastRes.rAreaCm2.toFixed(4), "C*cm2/W"],
        ["R_th_total_C_W", lastRes.rTotal.toFixed(6), "C/W"],
        ["T_inlet_C", lastP.tin, "C"],
        ["T_outlet_C", lastRes.tOut.toFixed(3), "C"],
        ["T_junction_max_C", lastRes.tJmax.toFixed(3), "C"],
        ["pressure_drop_kPa", lastRes.dpKpa.toFixed(3), "kPa"],
        ["pumping_power_W", lastRes.pPumpW.toFixed(3), "W"],
      ];
      const csv = rows.map((r) => r.join(",")).join("\n") + "\n";
      const blob = new Blob([csv], { type: "text/csv" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `periastra-coldplate-spec-${lastP.wch}um.csv`;
      a.click();
      URL.revokeObjectURL(a.href);
    });
  }

  const btnShare = $("#cp-share-url");
  if (btnShare) {
    btnShare.addEventListener("click", () => {
      if (!lastP) return;
      const u = new URL(window.location.href);
      u.search = new URLSearchParams(lastP).toString();
      if (window.PeriastraCopy) window.PeriastraCopy(u.toString(), btnShare, "Shareable cold-plate URL copied");
      else if (navigator.clipboard) navigator.clipboard.writeText(u.toString());
    });
  }

  update();
})();

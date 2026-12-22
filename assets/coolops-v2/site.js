/* Periastra CoolOps v2 Interactive Client Engine (swapnilsingh.co.in) */
(function () {
  "use strict";

  const EU_CITIES = {
    florence_it: {
      name: "Florence, Italy",
      tMin: -2.8, tMax: 38.7, tMean: 15.5,
      defaultTariff: 0.195, gridCO2: 256,
      bmsPue: 1.0712, coolopsPue: 1.0420,
      coolingReductionPct: 40.7,
      mwhSaved10MW: 1648.5, eurSaved10MW: 321456,
      co2Tonnes10MW: 422.0, waterML10MW: 12.04,
      bmsFreeCoolingPct: 52.2, coolopsFreeCoolingPct: 64.5,
      bmsDewAlarms: 885,
      monthlyBmsPue: [1.0196, 1.0196, 1.0227, 1.0428, 1.0685, 1.1791, 1.1506, 1.1536, 1.0901, 1.0402, 1.0244, 1.0200],
      monthlyCoolopsPue: [1.0205, 1.0207, 1.0216, 1.0248, 1.0328, 1.1020, 1.0745, 1.0795, 1.0381, 1.0238, 1.0216, 1.0213]
    },
    milan_it: {
      name: "Milan, Italy",
      tMin: -3.4, tMax: 35.9, tMean: 14.5,
      defaultTariff: 0.190, gridCO2: 256,
      bmsPue: 1.0684, coolopsPue: 1.0378,
      coolingReductionPct: 44.5,
      mwhSaved10MW: 1777.6, eurSaved10MW: 337746,
      co2Tonnes10MW: 455.1, waterML10MW: 12.78,
      bmsFreeCoolingPct: 54.9, coolopsFreeCoolingPct: 65.7,
      bmsDewAlarms: 752,
      monthlyBmsPue: [1.0194, 1.0196, 1.0219, 1.0429, 1.0693, 1.1850, 1.1485, 1.1459, 1.0821, 1.0288, 1.0203, 1.0200],
      monthlyCoolopsPue: [1.0204, 1.0206, 1.0213, 1.0253, 1.0314, 1.0917, 1.0625, 1.0657, 1.0320, 1.0223, 1.0212, 1.0210]
    },
    bologna_it: {
      name: "Bologna (Cineca), Italy",
      tMin: -2.4, tMax: 37.8, tMean: 15.3,
      defaultTariff: 0.192, gridCO2: 256,
      bmsPue: 1.0769, coolopsPue: 1.0432,
      coolingReductionPct: 43.4,
      mwhSaved10MW: 1873.8, eurSaved10MW: 359770,
      co2Tonnes10MW: 479.7, waterML10MW: 13.25,
      bmsFreeCoolingPct: 52.4, coolopsFreeCoolingPct: 63.5,
      bmsDewAlarms: 491,
      monthlyBmsPue: [1.0196, 1.0196, 1.0220, 1.0422, 1.0758, 1.1915, 1.1722, 1.1685, 1.1143, 1.0351, 1.0226, 1.0200],
      monthlyCoolopsPue: [1.0205, 1.0206, 1.0215, 1.0249, 1.0337, 1.1007, 1.0810, 1.0799, 1.0473, 1.0227, 1.0214, 1.0211]
    },
    frankfurt_de: {
      name: "Frankfurt, Germany",
      tMin: -7.2, tMax: 38.3, tMean: 11.6,
      defaultTariff: 0.215, gridCO2: 338,
      bmsPue: 1.0500, coolopsPue: 1.0300,
      coolingReductionPct: 39.9,
      mwhSaved10MW: 1375.9, eurSaved10MW: 295828,
      co2Tonnes10MW: 465.1, waterML10MW: 6.99,
      bmsFreeCoolingPct: 65.0, coolopsFreeCoolingPct: 74.9,
      bmsDewAlarms: 51,
      monthlyBmsPue: [1.0194, 1.0196, 1.0208, 1.0394, 1.0530, 1.1193, 1.0992, 1.1061, 1.0465, 1.0206, 1.0199, 1.0200],
      monthlyCoolopsPue: [1.0204, 1.0205, 1.0210, 1.0254, 1.0273, 1.0582, 1.0395, 1.0485, 1.0251, 1.0214, 1.0210, 1.0211]
    }
  };

  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  function fmtNum(n, dec = 0) {
    return Number(n).toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  }

  function isLightTheme() {
    return document.documentElement.getAttribute("data-theme") === "light";
  }

  function getAssetBase() {
    const s = document.querySelector('script[src*="assets/coolops-v2/site.js"]');
    if (s) {
      const src = s.getAttribute("src") || "";
      const idx = src.indexOf("site.js");
      if (idx !== -1) return src.slice(0, idx);
    }
    return (document.body && document.body.getAttribute("data-asset-base")) || "assets/coolops-v2/";
  }

  function getPalette() {
    if (isLightTheme()) {
      return {
        bg: "#f7efe2", panel: "#fffcf7", grid: "rgba(110, 82, 54, 0.14)",
        axis: "#6c5b4c", text: "#1a1410", muted: "#6d5f51",
        copper: "#c84b18", gold: "#9a6814", crimson: "#ba2550", jade: "#127a54"
      };
    }
    return {
      bg: "#0d0b09", panel: "#171310", grid: "rgba(245, 190, 91, 0.11)",
      axis: "#9a8d7d", text: "#f6f0e6", muted: "#9a8d7d",
      copper: "#ff7a45", gold: "#f5be5b", crimson: "#e64973", jade: "#34d399"
    };
  }

  function initGlobalUI() {
    const saved = localStorage.getItem("periastra_coolops_theme");
    if (saved === "light" || saved === "dark") {
      document.documentElement.setAttribute("data-theme", saved);
    }

    const themeBtn = document.getElementById("themeToggle");
    function syncThemeLabel() {
      if (!themeBtn) return;
      themeBtn.textContent = isLightTheme() ? "Dark Mode" : "Light Mode";
    }
    syncThemeLabel();

    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        const next = isLightTheme() ? "dark" : "light";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem("periastra_coolops_theme", next);
        syncThemeLabel();
        window.dispatchEvent(new CustomEvent("periastra:themechange"));
      });
    }

    const menuBtn = document.getElementById("mobileMenuBtn");
    const navLinks = document.getElementById("navLinks");
    if (menuBtn && navLinks) {
      menuBtn.addEventListener("click", () => navLinks.classList.toggle("open"));
    }

    const lb = document.getElementById("lightboxModal");
    if (lb) {
      const lbImg = document.getElementById("lightboxImg");
      const lbTitle = document.getElementById("lightboxTitle");
      const lbCap = document.getElementById("lightboxCaption");
      const lbClose = document.getElementById("lightboxClose");

      function openLightbox(src, title, caption) {
        lbImg.src = src;
        lbTitle.textContent = title || "Periastra CoolOps Workstation";
        lbCap.textContent = caption || "";
        lb.classList.add("open");
        document.body.style.overflow = "hidden";
      }
      function closeLightbox() {
        lb.classList.remove("open");
        document.body.style.overflow = "";
      }

      document.querySelectorAll("[data-lightbox]").forEach((el) => {
        el.addEventListener("click", () => {
          const img = el.querySelector("img") || el;
          const src = (img && img.getAttribute("src")) || el.getAttribute("data-src");
          const title = el.getAttribute("data-title") || (img && img.getAttribute("alt"));
          const cap = el.getAttribute("data-caption") || "";
          openLightbox(src, title, cap);
        });
      });

      if (lbClose) lbClose.addEventListener("click", closeLightbox);
      lb.addEventListener("click", (e) => { if (e.target === lb) closeLightbox(); });
      document.addEventListener("keydown", (e) => { if (e.key === "Escape" && lb.classList.contains("open")) closeLightbox(); });
    }
  }

  function initScreenshotShowcase() {
    const container = document.getElementById("workstationShowcase");
    if (!container) return;
    const base = getAssetBase() + "screenshots/";

    const views = [
      {
        id: "plant3d",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#plant-overview",
        src: base + "ui_01_plant_3d_twin.png",
        title: "Live 3D Isometric Hall Digital Twin and P&ID Overview",
        caption: "Real-time 8-rack NVIDIA MGX liquid-cooled row with elevated thermal labels, front GPU blade LEDs, animated 2D P&ID heat-exchanger loop, and five KPI radial gauges streaming live over Modbus-TCP."
      },
      {
        id: "hydraulics",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#hydraulics-psychrometrics",
        src: base + "ui_02_hydraulics_psychro.png",
        title: "Dynamic Pump Curve and ASHRAE Psychrometric Dew Guard",
        caption: "Live VFD affinity-law H-Q pump operating point with efficiency envelope and NPSH cavitation margin beside the real-time ASHRAE Class A1 psychrometric dew guard."
      },
      {
        id: "fleet",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#campus-fleet",
        src: base + "ui_03_fleet_scheduler.png",
        title: "MW Campus Fleet and Slurm / Kubernetes Admission Simulator",
        caption: "Pre-flight thermal admission simulator evaluating multi-rack AI training dispatches against predicted junction UCB95 limits, CDU thermal headroom, and N-1 ride-through margins."
      },
      {
        id: "fvm",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#physics-fvm-lab",
        src: base + "ui_04_physics_fvm_lab.png",
        title: "2D FVM Cold-Plate Isotherms and Two-Phase Boiling Lab",
        caption: "Interactive 2D FVM conjugate heat-transfer field with cross-section thermal rake T(x), Bergles-Rohsenow ONB, Kandlikar CHF/DNBR, and 32-station Graetz developing flow diagnostics."
      },
      {
        id: "moc",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#deep-hydraulics-moc",
        src: base + "ui_05_deep_hydraulics_moc.png",
        title: "1D MOC Water-Hammer PDE, DVCM and Keller-Miksis Cavitation",
        caption: "Real-time pressure surge damping via polytropic N2 bladder accumulator (98.6% surge attenuation), vapor column separation guard, and compressible bubble collapse micro-jet diagnostics."
      }
    ];

    const tabBtns = container.querySelectorAll("[data-view]");
    const imgEl = document.getElementById("showcaseImg");
    const btnEl = document.getElementById("showcaseLightboxBtn");
    const urlEl = document.getElementById("showcaseUrl");
    const titleEl = document.getElementById("showcaseTitle");
    const capEl = document.getElementById("showcaseCaption");

    function selectView(viewId) {
      const v = views.find((x) => x.id === viewId) || views[0];
      tabBtns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-view") === v.id));
      if (imgEl) { imgEl.src = v.src; imgEl.alt = v.title; }
      if (btnEl) {
        btnEl.setAttribute("data-src", v.src);
        btnEl.setAttribute("data-title", v.title);
        btnEl.setAttribute("data-caption", v.caption);
      }
      if (urlEl) urlEl.textContent = v.url;
      if (titleEl) titleEl.textContent = v.title;
      if (capEl) capEl.textContent = v.caption;
    }

    tabBtns.forEach((btn) => btn.addEventListener("click", () => selectView(btn.getAttribute("data-view"))));
    selectView("plant3d");
  }

  function initHeroCanvas() {
    const canvas = document.getElementById("heroTwinCanvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    const loadSlider = document.getElementById("heroRackKw");
    const ambSlider = document.getElementById("heroAmbC");
    const loadOut = document.getElementById("heroRackKwOut");
    const ambOut = document.getElementById("heroAmbCOut");
    let phase = 0;

    function computeState() {
      const rackKw = loadSlider ? parseFloat(loadSlider.value) : 120;
      const ambC = ambSlider ? parseFloat(ambSlider.value) : 28;
      if (loadOut) loadOut.textContent = `${rackKw.toFixed(0)} kW/rack`;
      if (ambOut) ambOut.textContent = `${ambC.toFixed(0)} °C`;
      const tSup = Math.max(22.0, Math.min(39.5, 22.0 + Math.max(0, ambC - 16) * 0.56));
      const flowLpm = 115 + (rackKw - 60) * 1.05;
      const deltaT = (rackKw * 1000) / ((flowLpm / 60) * 4180);
      const tRet = tSup + deltaT;
      const tJunction = tSup + deltaT * 0.58 + rackKw * 0.215;
      const bmsPue = 1.022 + Math.max(0, ambC - 14) * 0.0052 + (rackKw / 120) * 0.012;
      const coolopsPue = 1.018 + Math.max(0, ambC - 21) * 0.0031 + (rackKw / 120) * 0.006;
      const dnbr = Math.max(1.85, 3.65 - (rackKw / 140) * 1.12 - Math.max(0, tSup - 30) * 0.03);
      return { rackKw, ambC, tSup, tRet, tJunction, bmsPue, coolopsPue, flowLpm, dnbr };
    }

    function drawFrame() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const W = Math.max(320, Math.floor(rect.width));
      const H = 320;
      if (canvas.width !== W * dpr || canvas.height !== H * dpr) {
        canvas.width = W * dpr;
        canvas.height = H * dpr;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const pal = getPalette();
      const s = computeState();

      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, W, H);

      ctx.strokeStyle = pal.grid;
      ctx.lineWidth = 1;
      for (let i = -5; i <= 5; i++) {
        ctx.beginPath();
        ctx.moveTo(W * 0.5 + i * 38 - 180, H * 0.80);
        ctx.lineTo(W * 0.5 + i * 24, H * 0.44);
        ctx.stroke();
      }
      for (let j = 0; j < 6; j++) {
        const y = H * 0.48 + j * 22;
        ctx.beginPath();
        ctx.moveTo(32, y);
        ctx.lineTo(W - 32, y);
        ctx.stroke();
      }

      const nRacks = 6;
      const startX = W * 0.14;
      const stepX = (W * 0.52) / nRacks;
      const baseY = H * 0.68;
      const supY = baseY - 122;
      const retY = baseY - 136;

      ctx.strokeStyle = pal.jade;
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(startX - 18, supY); ctx.lineTo(W * 0.78, supY); ctx.stroke();

      ctx.strokeStyle = pal.copper;
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(startX - 18, retY); ctx.lineTo(W * 0.78, retY); ctx.stroke();

      for (let k = 0; k < 6; k++) {
        const u = ((phase * 0.012 + k / 6) % 1);
        ctx.fillStyle = pal.jade;
        ctx.beginPath(); ctx.arc(W * 0.78 - u * (W * 0.78 - (startX - 18)), supY, 3.2, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = pal.copper;
        ctx.beginPath(); ctx.arc((startX - 18) + u * (W * 0.78 - (startX - 18)), retY, 3.2, 0, Math.PI * 2); ctx.fill();
      }

      for (let i = 0; i < nRacks; i++) {
        const rx = startX + i * stepX;
        const ry = baseY - i * 4;
        const rw = Math.max(24, stepX * 0.68);
        const rh = 96;
        const skew = 10;
        const hotRatio = Math.max(0, Math.min(1, (s.tJunction - 45) / 38));
        const rTj = s.tJunction + (i - 2.5) * 0.6;

        ctx.strokeStyle = "rgba(52, 211, 153, 0.5)";
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(rx + rw * 0.3, supY); ctx.lineTo(rx + rw * 0.3, ry - rh); ctx.stroke();

        ctx.strokeStyle = "rgba(255, 122, 69, 0.65)";
        ctx.beginPath(); ctx.moveTo(rx + rw * 0.7, retY); ctx.lineTo(rx + rw * 0.7, ry - rh); ctx.stroke();

        ctx.fillStyle = isLightTheme() ? "#d8cbb9" : "#221b17";
        ctx.beginPath();
        ctx.moveTo(rx + rw, ry - rh);
        ctx.lineTo(rx + rw + skew, ry - rh - 7);
        ctx.lineTo(rx + rw + skew, ry - 7);
        ctx.lineTo(rx + rw, ry);
        ctx.closePath();
        ctx.fill();

        const grad = ctx.createLinearGradient(rx, ry - rh, rx, ry);
        if (hotRatio > 0.72) {
          grad.addColorStop(0, "rgba(230, 73, 115, 0.85)");
          grad.addColorStop(1, "rgba(255, 122, 69, 0.35)");
        } else {
          grad.addColorStop(0, "rgba(255, 122, 69, 0.62)");
          grad.addColorStop(1, "rgba(245, 190, 91, 0.16)");
        }
        ctx.fillStyle = pal.panel;
        ctx.fillRect(rx, ry - rh, rw, rh);
        ctx.fillStyle = grad;
        ctx.fillRect(rx + 2, ry - rh + 2, rw - 4, rh - 4);
        ctx.strokeStyle = pal.gold;
        ctx.lineWidth = 1;
        ctx.strokeRect(rx, ry - rh, rw, rh);

        for (let b = 0; b < 5; b++) {
          const by = ry - rh + 12 + b * 16;
          ctx.fillStyle = pal.text;
          ctx.globalAlpha = 0.18;
          ctx.fillRect(rx + 5, by, rw - 10, 6);
          ctx.globalAlpha = 1;
          ctx.fillStyle = b === 0 ? pal.jade : (hotRatio > 0.75 ? pal.crimson : pal.gold);
          ctx.fillRect(rx + rw - 10, by + 1.5, 4, 3);
        }

        ctx.fillStyle = pal.panel;
        ctx.strokeStyle = hotRatio > 0.75 ? pal.crimson : pal.gold;
        ctx.lineWidth = 1;
        ctx.beginPath(); ctx.roundRect(rx - 2, ry - rh - 24, rw + 8, 17, 4); ctx.fill(); ctx.stroke();

        ctx.fillStyle = pal.text;
        ctx.font = "600 9.5px 'SF Mono', monospace";
        ctx.textAlign = "center";
        ctx.fillText(`${rTj.toFixed(0)}°`, rx + rw * 0.5 + 2, ry - rh - 12);
      }

      const cduX = W * 0.73, cduY = baseY - 104, cduW = W * 0.21, cduH = 104;
      ctx.fillStyle = pal.panel;
      ctx.strokeStyle = pal.copper;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.roundRect(cduX, cduY, cduW, cduH, 8); ctx.fill(); ctx.stroke();

      const px = cduX + cduW * 0.5, py = cduY + 46;
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(phase * 0.06);
      ctx.strokeStyle = pal.gold;
      ctx.lineWidth = 2;
      for (let b = 0; b < 4; b++) {
        ctx.beginPath(); ctx.moveTo(0, 0);
        ctx.lineTo(13 * Math.cos((b * Math.PI) / 2), 13 * Math.sin((b * Math.PI) / 2));
        ctx.stroke();
      }
      ctx.restore();
      ctx.strokeStyle = pal.copper;
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(px, py, 16, 0, Math.PI * 2); ctx.stroke();

      ctx.fillStyle = pal.gold;
      ctx.font = "700 10px 'SF Mono', monospace";
      ctx.textAlign = "center";
      ctx.fillText("CDU · CBF LOCK", px, cduY + 18);
      ctx.fillStyle = pal.text;
      ctx.fillText(`${s.flowLpm.toFixed(0)} L/m`, px, cduY + 80);
      ctx.fillStyle = pal.jade;
      ctx.fillText(`DNBR ${s.dnbr.toFixed(2)}x`, px, cduY + 95);

      const metrics = [
        { k: "T_supply", v: `${s.tSup.toFixed(1)} °C`, c: pal.jade },
        { k: "T_return", v: `${s.tRet.toFixed(1)} °C`, c: pal.copper },
        { k: "T_junction", v: `${s.tJunction.toFixed(1)} °C`, c: s.tJunction > 78 ? pal.crimson : pal.gold },
        { k: "CoolOps PUE", v: `${s.coolopsPue.toFixed(3)}`, c: pal.jade },
        { k: "BMS Baseline", v: `${s.bmsPue.toFixed(3)}`, c: pal.muted }
      ];
      const cellW = (W - 28) / metrics.length;
      metrics.forEach((m, idx) => {
        const mx = 14 + idx * cellW;
        ctx.fillStyle = pal.muted;
        ctx.font = "600 9px 'SF Mono', monospace";
        ctx.textAlign = "left";
        ctx.fillText(m.k, mx + 6, H - 32);
        ctx.fillStyle = m.c;
        ctx.font = "700 13px 'Times New Roman', serif";
        ctx.fillText(m.v, mx + 6, H - 14);
      });

      phase += 1;
      requestAnimationFrame(drawFrame);
    }

    drawFrame();
  }

  function drawMonthlyPueChart(canvas, city) {
    const ctx = canvas.getContext("2d");
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    const W = Math.max(320, Math.floor(rect.width));
    const H = 260;
    canvas.width = W * dpr;
    canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const pal = getPalette();
    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, W, H);

    const pad = { top: 28, right: 20, bottom: 34, left: 50 };
    const pw = W - pad.left - pad.right;
    const ph = H - pad.top - pad.bottom;
    const minY = 1.00, maxY = 1.21;
    const mapY = (v) => pad.top + ph - ((v - minY) / (maxY - minY)) * ph;
    const mapX = (i) => pad.left + (i / 11) * pw;

    ctx.strokeStyle = pal.grid;
    ctx.fillStyle = pal.axis;
    ctx.font = "600 10px 'SF Mono', monospace";
    ctx.textAlign = "right";
    [1.00, 1.05, 1.10, 1.15, 1.20].forEach((val) => {
      const y = mapY(val);
      ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
      ctx.fillText(val.toFixed(2), pad.left - 8, y + 3);
    });

    ctx.beginPath();
    city.monthlyBmsPue.forEach((v, i) => {
      const x = mapX(i), y = mapY(v);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    for (let i = 11; i >= 0; i--) ctx.lineTo(mapX(i), mapY(city.monthlyCoolopsPue[i]));
    ctx.closePath();
    ctx.fillStyle = "rgba(52, 211, 153, 0.16)";
    ctx.fill();

    ctx.strokeStyle = pal.crimson;
    ctx.lineWidth = 2.2;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    city.monthlyBmsPue.forEach((v, i) => {
      const x = mapX(i), y = mapY(v);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = pal.jade;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    city.monthlyCoolopsPue.forEach((v, i) => {
      const x = mapX(i), y = mapY(v);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    ctx.textAlign = "center";
    MONTHS.forEach((m, i) => {
      const x = mapX(i);
      ctx.fillStyle = pal.axis;
      ctx.fillText(m, x, H - 12);
      ctx.fillStyle = pal.jade;
      ctx.beginPath(); ctx.arc(x, mapY(city.monthlyCoolopsPue[i]), 3.2, 0, Math.PI * 2); ctx.fill();
    });

    ctx.textAlign = "left";
    ctx.font = "700 10.5px 'SF Mono', monospace";
    ctx.fillStyle = pal.crimson;
    ctx.fillText("━━ Fixed BMS Baseline PUE", pad.left + 8, 17);
    ctx.fillStyle = pal.jade;
    ctx.fillText("━━ Periastra CoolOps PUE (0 Breaches)", pad.left + 195, 17);
  }

  function initRoiCalculator() {
    const citySel = document.getElementById("roiCity");
    const mwSlider = document.getElementById("roiMw");
    const tariffSlider = document.getElementById("roiTariff");
    const canvas = document.getElementById("roiChartCanvas");
    if (!citySel || !mwSlider || !tariffSlider || !canvas) return;

    const mwOut = document.getElementById("roiMwOut");
    const tariffOut = document.getElementById("roiTariffOut");
    const outAnnual = document.getElementById("roiAnnualEur");
    const outFiveYr = document.getElementById("roiFiveYrEur");
    const outMwh = document.getElementById("roiMwh");
    const outCo2 = document.getElementById("roiCo2");
    const outWater = document.getElementById("roiWater");
    const outPue = document.getElementById("roiPueDelta");

    citySel.addEventListener("change", () => {
      const c = EU_CITIES[citySel.value];
      if (c) tariffSlider.value = c.defaultTariff.toFixed(3);
      renderRoi();
    });

    function renderRoi() {
      const c = EU_CITIES[citySel.value] || EU_CITIES.florence_it;
      const mw = parseFloat(mwSlider.value);
      const tariff = parseFloat(tariffSlider.value);
      const scale = mw / 10.0;
      if (mwOut) mwOut.textContent = `${mw.toFixed(0)} MW IT`;
      if (tariffOut) tariffOut.textContent = `€${tariff.toFixed(3)} / kWh`;

      const mwhSaved = c.mwhSaved10MW * scale;
      const annualEur = mwhSaved * 1000 * tariff;
      const fiveYrEur = annualEur * 5;
      const co2 = c.co2Tonnes10MW * scale;
      const water = c.waterML10MW * scale;

      if (outAnnual) outAnnual.textContent = `€${fmtNum(annualEur, 0)}`;
      if (outFiveYr) outFiveYr.textContent = `€${fmtNum(fiveYrEur, 0)}`;
      if (outMwh) outMwh.textContent = `${fmtNum(mwhSaved, 0)} MWh/yr`;
      if (outCo2) outCo2.textContent = `${fmtNum(co2, 0)} t CO₂/yr`;
      if (outWater) outWater.textContent = `${fmtNum(water, 1)} ML/yr`;
      if (outPue) outPue.textContent = `${c.bmsPue.toFixed(4)} → ${c.coolopsPue.toFixed(4)} (-${c.coolingReductionPct}%)`;

      drawMonthlyPueChart(canvas, c);
    }

    mwSlider.addEventListener("input", renderRoi);
    tariffSlider.addEventListener("input", renderRoi);
    window.addEventListener("periastra:themechange", renderRoi);
    window.addEventListener("resize", renderRoi);
    renderRoi();
  }

  function initPhysicsBoilingLab() {
    const canvas = document.getElementById("boilingLabCanvas");
    const qSlider = document.getElementById("labHeatFlux");
    const pSlider = document.getElementById("labPressure");
    const tSlider = document.getElementById("labInletT");
    if (!canvas || !qSlider || !pSlider || !tSlider) return;

    const qOut = document.getElementById("labHeatFluxOut");
    const pOut = document.getElementById("labPressureOut");
    const tOut = document.getElementById("labInletTOut");
    const readout = document.getElementById("boilingLabReadout");

    function render() {
      const qFlux = parseFloat(qSlider.value);
      const pBar = parseFloat(pSlider.value);
      const tIn = parseFloat(tSlider.value);
      if (qOut) qOut.textContent = `${qFlux.toFixed(0)} W/cm²`;
      if (pOut) pOut.textContent = `${pBar.toFixed(2)} bar abs`;
      if (tOut) tOut.textContent = `${tIn.toFixed(0)} °C`;

      const pMmHg = pBar * 750.062;
      const tSat = 1730.63 / (8.07131 - Math.log10(pMmHg)) - 233.426;
      const tWall = tIn + qFlux * 0.36;
      const onbMargin = tSat + 4.8 * Math.pow(qFlux / 100, 0.46) - tWall;
      const qChf = (235 + 32 * (pBar - 1.0)) * (1 + 0.0085 * Math.max(0, tSat - tIn));
      const dnbr = qChf / qFlux;
      const pVapBar = Math.pow(10, 8.07131 - 1730.63 / (tIn + 233.426)) / 750.062;
      const npshMarginKpa = (pBar - pVapBar) * 100;
      const pJetMpa = npshMarginKpa < 40 ? 420 * (1 - npshMarginKpa / 60) : Math.max(18, 2200 / npshMarginKpa);

      if (readout) {
        const statusColor = dnbr >= 2.0 && pJetMpa < 290 ? "var(--jade)" : "var(--crimson)";
        readout.innerHTML =
          `<span>T_sat: <strong>${tSat.toFixed(1)} °C</strong></span>` +
          `<span>T_wall: <strong>${tWall.toFixed(1)} °C</strong></span>` +
          `<span>ONB Margin: <strong>${onbMargin >= 0 ? "+" : ""}${onbMargin.toFixed(1)} °C</strong></span>` +
          `<span>Kandlikar DNBR: <strong style="color:${statusColor}">${dnbr.toFixed(2)}×</strong></span>` +
          `<span>Keller-Miksis P_jet: <strong style="color:${pJetMpa < 290 ? "var(--jade)" : "var(--crimson)"}">${pJetMpa.toFixed(0)} MPa</strong></span>`;
      }

      const ctx = canvas.getContext("2d");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const W = Math.max(320, Math.floor(rect.width));
      const H = 250;
      canvas.width = W * dpr;
      canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const pal = getPalette();
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, W, H);

      const pad = { top: 26, right: 24, bottom: 36, left: 52 };
      const pw = W - pad.left - pad.right;
      const ph = H - pad.top - pad.bottom;
      const mapX = (q) => pad.left + ((q - 40) / 160) * pw;
      const mapY = (d) => pad.top + ph - (Math.min(6, Math.max(0.5, d)) - 0.5) / 5.5 * ph;

      const y2 = mapY(2.0);
      ctx.fillStyle = "rgba(230, 73, 115, 0.14)";
      ctx.fillRect(pad.left, y2, pw, pad.top + ph - y2);

      ctx.strokeStyle = pal.grid;
      ctx.fillStyle = pal.axis;
      ctx.font = "600 10px 'SF Mono', monospace";
      ctx.textAlign = "right";
      [1, 2, 3, 4, 5, 6].forEach((d) => {
        const y = mapY(d);
        ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
        ctx.fillText(`${d}.0x`, pad.left - 8, y + 3);
      });

      ctx.strokeStyle = pal.crimson;
      ctx.setLineDash([5, 4]);
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(pad.left, y2); ctx.lineTo(W - pad.right, y2); ctx.stroke();
      ctx.setLineDash([]);

      ctx.strokeStyle = pal.gold;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      for (let q = 40; q <= 200; q += 2) {
        const x = mapX(q), y = mapY(qChf / q);
        if (q === 40) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      ctx.fillStyle = dnbr >= 2.0 ? pal.jade : pal.crimson;
      ctx.beginPath(); ctx.arc(mapX(qFlux), mapY(dnbr), 6, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = pal.text; ctx.lineWidth = 1.5; ctx.stroke();

      ctx.textAlign = "center";
      ctx.fillStyle = pal.axis;
      [40, 80, 120, 160, 200].forEach((q) => ctx.fillText(`${q} W/cm²`, mapX(q), H - 12));

      ctx.textAlign = "left";
      ctx.fillStyle = pal.gold;
      ctx.fillText("Kandlikar DNBR Safety Envelope vs. Die Heat Flux", pad.left + 8, 16);
      ctx.fillStyle = pal.crimson;
      ctx.fillText("CBF Hard Wall: DNBR = 2.0×", pad.left + 8, y2 - 6);
    }

    [qSlider, pSlider, tSlider].forEach((el) => el.addEventListener("input", render));
    window.addEventListener("periastra:themechange", render);
    window.addEventListener("resize", render);
    render();
  }

  function initSiliconTcoCanvas() {
    const canvas = document.getElementById("tcoParetoCanvas");
    if (!canvas) return;

    function render() {
      const ctx = canvas.getContext("2d");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const W = Math.max(320, Math.floor(rect.width));
      const H = 260;
      canvas.width = W * dpr;
      canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const pal = getPalette();
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, W, H);

      const pad = { top: 28, right: 24, bottom: 38, left: 56 };
      const pw = W - pad.left - pad.right;
      const ph = H - pad.top - pad.bottom;

      const temps = [];
      for (let t = 20; t <= 44; t += 0.5) temps.push(t);
      const elec = temps.map((t) => 560 - (t - 20) * 14.5 + Math.pow(Math.max(0, 26 - t), 1.6) * 4.2);
      const silicon = temps.map((t) => 110 + 18 * Math.exp((t - 26) * 0.145));
      const total = temps.map((_, i) => elec[i] + silicon[i]);

      let minIdx = 0;
      total.forEach((v, i) => { if (v < total[minIdx]) minIdx = i; });
      const mapX = (t) => pad.left + ((t - 20) / 24) * pw;
      const mapY = (v) => pad.top + ph - ((v - 100) / 800) * ph;

      ctx.strokeStyle = pal.grid;
      ctx.fillStyle = pal.axis;
      ctx.font = "600 10px 'SF Mono', monospace";
      ctx.textAlign = "right";
      [200, 400, 600, 800].forEach((val) => {
        const y = mapY(val);
        ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
        ctx.fillText(`€${val}k`, pad.left - 8, y + 3);
      });

      function strokeSeries(arr, color, width, dash = []) {
        ctx.strokeStyle = color; ctx.lineWidth = width; ctx.setLineDash(dash);
        ctx.beginPath();
        arr.forEach((v, i) => {
          const x = mapX(temps[i]), y = mapY(v);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.stroke(); ctx.setLineDash([]);
      }

      strokeSeries(elec, pal.jade, 2.0, [5, 4]);
      strokeSeries(silicon, pal.crimson, 2.0, [3, 3]);
      strokeSeries(total, pal.gold, 2.8);

      const optX = mapX(temps[minIdx]), optY = mapY(total[minIdx]);
      ctx.strokeStyle = pal.copper; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(optX, optY); ctx.lineTo(optX, pad.top + ph); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = pal.copper;
      ctx.beginPath(); ctx.arc(optX, optY, 5.5, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = pal.text; ctx.textAlign = "center";
      ctx.font = "700 10px 'SF Mono', monospace";
      ctx.fillText(`T_sup* ≈ ${temps[minIdx].toFixed(1)} °C`, optX, optY - 12);

      ctx.fillStyle = pal.axis;
      [20, 25, 30, 35, 40, 44].forEach((t) => ctx.fillText(`${t}°C`, mapX(t), H - 12));

      ctx.textAlign = "left";
      ctx.fillStyle = pal.gold; ctx.fillText("━━ Total Fleet TCO", pad.left + 8, 17);
      ctx.fillStyle = pal.jade; ctx.fillText("╌ Cooling Electricity", pad.left + 145, 17);
      ctx.fillStyle = pal.crimson; ctx.fillText("┈ Black EM + Suhir Wear", pad.left + 295, 17);
    }

    window.addEventListener("periastra:themechange", render);
    window.addEventListener("resize", render);
    render();
  }

  function initValidationCityChart() {
    const canvas = document.getElementById("valCityCanvas");
    const tabs = document.querySelectorAll("[data-val-city]");
    if (!canvas || !tabs.length) return;
    const summaryEl = document.getElementById("valCitySummary");
    let currentCity = "florence_it";

    function render() {
      const c = EU_CITIES[currentCity] || EU_CITIES.florence_it;
      tabs.forEach((t) => t.classList.toggle("active", t.getAttribute("data-val-city") === currentCity));
      if (summaryEl) {
        summaryEl.innerHTML =
          `<strong>${c.name}</strong> (2025 ERA5: ${c.tMin}°C to ${c.tMax}°C, mean ${c.tMean}°C) — ` +
          `Annual PUE <strong>${c.bmsPue.toFixed(4)} → ${c.coolopsPue.toFixed(4)}</strong> (-${c.coolingReductionPct}% cooling), ` +
          `<strong>€${fmtNum(c.eurSaved10MW)}/yr</strong> (${fmtNum(c.mwhSaved10MW, 1)} MWh, ${fmtNum(c.co2Tonnes10MW, 1)} t CO₂, ${c.waterML10MW} ML water saved), ` +
          `Free Cooling <strong>${c.bmsFreeCoolingPct}% → ${c.coolopsFreeCoolingPct}%</strong>, ` +
          `<span style="color:var(--jade)">0/8,760 breaches</span> (vs ${c.bmsDewAlarms} BMS dew-alarm hours).`;
      }
      drawMonthlyPueChart(canvas, c);
    }

    tabs.forEach((btn) => btn.addEventListener("click", () => {
      currentCity = btn.getAttribute("data-val-city");
      render();
    }));
    window.addEventListener("periastra:themechange", render);
    window.addEventListener("resize", render);
    render();
  }

  function initPilotForm() {
    const form = document.getElementById("pilotBriefForm");
    if (!form) return;
    const preview = document.getElementById("pilotBriefPreview");
    const copyBtn = document.getElementById("copyPilotBrief");
    const mailBtn = document.getElementById("emailPilotBrief");

    function buildText() {
      const org = (document.getElementById("pfOrg")?.value || "").trim() || "[Organization Name]";
      const role = document.getElementById("pfRole")?.value || "Facility Engineering / Pilot";
      const mw = document.getElementById("pfMw")?.value || "10 MW";
      const cdu = document.getElementById("pfCdu")?.value || "Vertiv Liebert XDU (Modbus-TCP)";
      const city = (document.getElementById("pfCity")?.value || "").trim() || "Florence / Milan / EU";
      const notes = (document.getElementById("pfNotes")?.value || "").trim() || "Requesting Mutual NDA, Signed Validation Proof Pack, and 14-Day Zero-Write Shadow Pilot briefing.";
      return [
        "Periastra CoolOps — Confidential Pilot / Data-Room Request",
        "------------------------------------------------------------",
        `Organization:      ${org}`,
        `Engagement Track:  ${role}`,
        `Facility Scale:    ${mw}`,
        `Target CDU / OT:   ${cdu}`,
        `Primary Region:    ${city}`,
        "------------------------------------------------------------",
        `Scope & Notes:\n${notes}`,
        "------------------------------------------------------------",
        "IP & Confidentiality: Subject to Mutual NDA prior to disclosure of",
        "proprietary control modules or site OT telemetry. Default shadow",
        "commissioning executes strictly read-only (writes_issued = 0)."
      ].join("\n");
    }

    function updatePreview() {
      const txt = buildText();
      if (preview) preview.textContent = txt;
      if (mailBtn) {
        const subject = encodeURIComponent("Periastra CoolOps — Confidential Pilot / Investor Briefing Request");
        const body = encodeURIComponent(txt);
        mailBtn.href = `mailto:swapnilsingh.ph@gmail.com?subject=${subject}&body=${body}`;
      }
    }

    form.addEventListener("input", updatePreview);
    form.addEventListener("change", updatePreview);
    if (copyBtn) {
      copyBtn.addEventListener("click", (e) => {
        e.preventDefault();
        navigator.clipboard.writeText(buildText()).then(() => {
          const orig = copyBtn.textContent;
          copyBtn.textContent = "Copied Brief";
          setTimeout(() => { copyBtn.textContent = orig; }, 2200);
        });
      });
    }
    updatePreview();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initGlobalUI();
    initScreenshotShowcase();
    initHeroCanvas();
    initRoiCalculator();
    initPhysicsBoilingLab();
    initSiliconTcoCanvas();
    initValidationCityChart();
    initPilotForm();
  });
})();

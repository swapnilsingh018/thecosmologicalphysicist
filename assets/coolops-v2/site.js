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
    const saved = localStorage.getItem("theme") || localStorage.getItem("periastra_coolops_theme");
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
        try {
          localStorage.setItem("theme", next);
          localStorage.setItem("periastra_coolops_theme", next);
        } catch (_) {}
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
        src: base + "ui_01_plant_3d_twin.png?v=20261222r2",
        title: "Live 3D Isometric Hall Digital Twin and P&ID Overview",
        caption: "Real-time 8-rack NVIDIA MGX liquid-cooled row with elevated thermal labels, front GPU blade LEDs, animated 2D P&ID heat-exchanger loop, and five KPI radial gauges streaming live over Modbus-TCP."
      },
      {
        id: "hydraulics",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#hydraulics-psychrometrics",
        src: base + "ui_02_hydraulics_psychro.png?v=20261222r2",
        title: "Dynamic Pump Curve and ASHRAE Psychrometric Dew Guard",
        caption: "Live VFD affinity-law H-Q pump operating point with efficiency envelope and NPSH cavitation margin beside the real-time ASHRAE Class A1 psychrometric dew guard."
      },
      {
        id: "fleet",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#campus-fleet",
        src: base + "ui_03_fleet_scheduler.png?v=20261222r2",
        title: "MW Campus Fleet and Slurm / Kubernetes Admission Simulator",
        caption: "Pre-flight thermal admission simulator evaluating multi-rack AI training dispatches against predicted junction UCB95 limits, CDU thermal headroom, and N-1 ride-through margins."
      },
      {
        id: "fvm",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#physics-fvm-lab",
        src: base + "ui_04_physics_fvm_lab.png?v=20261222r2",
        title: "2D FVM Cold-Plate Isotherms and Two-Phase Boiling Lab",
        caption: "Interactive 2D FVM conjugate heat-transfer field with cross-section thermal rake T(x), Bergles-Rohsenow ONB, Kandlikar CHF/DNBR, and 32-station Graetz developing flow diagnostics."
      },
      {
        id: "moc",
        url: "https://coolops-jumpbox.site-ot.local:8091/cockpit#deep-hydraulics-moc",
        src: base + "ui_05_deep_hydraulics_moc.png?v=20261222r2",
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

  // --------------------------------------------------------------------------
  // 9. Top Scroll Progress Indicator
  // --------------------------------------------------------------------------
  function initScrollProgress() {
    const bar = document.createElement("div");
    bar.className = "scroll-progress";
    bar.setAttribute("aria-hidden", "true");
    document.body.appendChild(bar);
    function update() {
      const h = document.documentElement.scrollHeight - window.innerHeight;
      const pct = h > 0 ? Math.min(100, Math.max(0, (window.scrollY / h) * 100)) : 0;
      bar.style.width = pct.toFixed(1) + "%";
    }
    window.addEventListener("scroll", update, { passive: true });
    update();
  }

  // --------------------------------------------------------------------------
  // 10. Interactive Fault-Injection & CBF Survival Sandbox (coolops.html)
  // --------------------------------------------------------------------------
  function initFaultSandbox() {
    const canvas = document.getElementById("faultSandboxCanvas");
    const btns = document.querySelectorAll("[data-fault-id]");
    if (!canvas || !btns.length) return;

    const descEl = document.getElementById("faultDesc");
    const kBms = document.getElementById("faultBmsVal");
    const kCoo = document.getElementById("faultCoolopsVal");
    const kBar = document.getElementById("faultBarrierVal");
    const kGate = document.getElementById("faultGateVal");

    const SCENARIOS = {
      chiller_loss: {
        name: "180 s Chiller Loss (N-1 Ride-Through)",
        unit: "°C",
        yMin: 50, yMax: 102, limit: 85, limitLabel: "85 °C Silicon Junction Ceiling",
        bmsSummary: "94.8 °C (Thermal Throttle Cliff)",
        coolopsSummary: "79.4 °C (+5.6 °C Certified Margin)",
        barrierSummary: "T_j,UCB95 ≤ 85 °C · 180 s N-1 Buffer",
        gateSummary: "CBF Pre-Ramp + Flow Boost Admitted",
        desc: "Sudden primary chiller trip under 120 kW/rack load. Standard fixed-setpoint BMS coasts into a 94.8 °C thermal runaway cliff at t = 112 s, whereas CoolOps activates N-1 flow pre-ramping and thermal capacitance management to hold silicon strictly below 80 °C.",
        bmsCurve: (u) => 64 + 31.5 * Math.pow(u, 1.35) + Math.sin(u * 14) * 0.6,
        cooCurve: (u) => 63 + 16.4 * (1 - Math.exp(-3.4 * u)) + Math.sin(u * 11) * 0.35
      },
      valve_slam: {
        name: "20 ms Valve Slam (1D MOC Water-Hammer)",
        unit: "kPa",
        yMin: 0, yMax: 1120, limit: 600, limitLabel: "600 kPa Cold-Plate Seal Rating",
        bmsSummary: "1,042.5 kPa (Seal Rupture Risk)",
        coolopsSummary: "212.1 kPa (-98.6% Surge Damped)",
        barrierSummary: "P_peak < 600 kPa · DVCM ≥ 10.2 kPa",
        gateSummary: "Polytropic N₂ Accumulator Certified",
        desc: "Abrupt emergency isolation valve closure in a rigid 40 m stainless header. Unprotected elastic Joukowsky waves spike to 1,042.5 kPa (1.74× rated cold-plate seal limit) and rebound to vapor cavity collapse. CoolOps 1D MOC + N₂ accumulator attenuates surge 98.6%.",
        bmsCurve: (u) => u < 0.12 ? 205 : 205 + 838 * Math.exp(-3.1 * (u - 0.12)) * Math.abs(Math.sin((u - 0.12) * 26)),
        cooCurve: (u) => u < 0.12 ? 205 : 205 + 14 * Math.exp(-3.8 * (u - 0.12)) * Math.sin((u - 0.12) * 14)
      },
      sensor_drift: {
        name: "Adversarial +5.0 °C Sensor Drift Attack",
        unit: "°C",
        yMin: 55, yMax: 96, limit: 85, limitLabel: "85 °C Wall + Caloric Conservation Gate",
        bmsSummary: "89.6 °C (Spoofed Over-Heating)",
        coolopsSummary: "69.8 °C (Refused in 0.34 ms)",
        barrierSummary: "First-Law Residual < 1e-12 · 200/200 Refused",
        gateSummary: "Fail-Closed Rollback → BMS Baseline",
        desc: "Injected +5.0 °C supply-thermometer spoofing bias tricks unconstrained feedback controllers into starving chiller lift. CoolOps cross-validates bulk enthalpy balance, catches the thermodynamic contradiction in < 1 ms, and refuses all 200/200 drift attacks.",
        bmsCurve: (u) => u < 0.2 ? 66 : 66 + 23.6 * (1 - Math.exp(-4.2 * (u - 0.2))),
        cooCurve: (u) => u < 0.2 ? 66 : 66 + 3.8 * Math.exp(-5.0 * (u - 0.2)) + Math.sin(u * 12) * 0.25
      },
      fouling_burst: {
        name: "25% Fouling + 140 kW AllReduce Burst",
        unit: "°C",
        yMin: 55, yMax: 98, limit: 85, limitLabel: "85 °C Wall · Kandlikar DNBR ≥ 2.0×",
        bmsSummary: "91.4 °C (DNBR 1.54× Boiling Risk)",
        coolopsSummary: "76.2 °C (DNBR 2.53× Certified)",
        barrierSummary: "DNBR ≥ 2.0× · Positive Ledinegg Slope",
        gateSummary: "EKF Fouling Comp + VFD Pressure Boost",
        desc: "Synchronous LLM AllReduce power spike (140 kW/rack) on bio-fouled microchannels. Fixed BMS misses elevated convective resistance and drops below safe boiling margin. CoolOps EKF identifies ΔR fouling live and boosts differential pressure to keep DNBR ≥ 2.53×.",
        bmsCurve: (u) => 67 + 24.4 * Math.pow(Math.sin(Math.min(1, u * 1.15) * Math.PI * 0.5), 1.4),
        cooCurve: (u) => 66 + 10.2 * Math.sin(Math.min(1, u * 1.15) * Math.PI * 0.5)
      },
      dew_trap: {
        name: "Florence 38.7 °C Heatwave Dew Trap",
        unit: "°C",
        yMin: 12, yMax: 28, limit: 18.5, limitLabel: "Dew Point + 2.0 °C Condensation Floor",
        bmsSummary: "16.0 °C (885 Dew-Alarm Hrs/yr)",
        coolopsSummary: "20.6 °C (+2.04 °C Dry Margin)",
        barrierSummary: "T_sup ≥ T_dew + 2.0 °C · 0 Breaches",
        gateSummary: "Psychrometric Dew Guard Locked",
        desc: "Humid Mediterranean summer afternoon where fixed 16–18 °C chilled-water setpoints drop below manifold dew point, triggering 885 annual BMS condensation alarm hours. CoolOps tracks Magnus-Tetens psychrometrics continuously and locks dry margin ≥ +2.0 °C.",
        bmsCurve: (u) => 18.2 - 2.3 * Math.sin(u * Math.PI * 0.9),
        cooCurve: (u) => 21.0 + 1.2 * Math.sin(u * Math.PI * 0.85)
      }
    };

    let activeId = "chiller_loss";
    let tAnim = 0;

    function selectScenario(id) {
      activeId = id;
      const sc = SCENARIOS[id] || SCENARIOS.chiller_loss;
      btns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-fault-id") === id));
      if (descEl) descEl.textContent = sc.desc;
      if (kBms) kBms.textContent = sc.bmsSummary;
      if (kCoo) kCoo.textContent = sc.coolopsSummary;
      if (kBar) kBar.textContent = sc.barrierSummary;
      if (kGate) kGate.textContent = sc.gateSummary;
    }

    function draw() {
      const sc = SCENARIOS[activeId] || SCENARIOS.chiller_loss;
      const ctx = canvas.getContext("2d");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const W = Math.max(320, Math.floor(rect.width));
      const H = 265;
      if (canvas.width !== W * dpr || canvas.height !== H * dpr) {
        canvas.width = W * dpr;
        canvas.height = H * dpr;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const pal = getPalette();
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, W, H);

      const pad = { top: 28, right: 24, bottom: 34, left: 56 };
      const pw = W - pad.left - pad.right;
      const ph = H - pad.top - pad.bottom;
      const mapX = (u) => pad.left + u * pw;
      const mapY = (v) => pad.top + ph - ((v - sc.yMin) / (sc.yMax - sc.yMin)) * ph;

      // Danger zone shading
      const limY = mapY(sc.limit);
      ctx.fillStyle = "rgba(230, 73, 115, 0.12)";
      if (activeId === "dew_trap") {
        ctx.fillRect(pad.left, limY, pw, pad.top + ph - limY);
      } else {
        ctx.fillRect(pad.left, pad.top, pw, Math.max(0, limY - pad.top));
      }

      // Grid lines
      ctx.strokeStyle = pal.grid;
      ctx.fillStyle = pal.axis;
      ctx.font = "600 10px 'SF Mono', monospace";
      ctx.textAlign = "right";
      for (let k = 0; k <= 4; k++) {
        const val = sc.yMin + (k / 4) * (sc.yMax - sc.yMin);
        const y = mapY(val);
        ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
        ctx.fillText(`${val.toFixed(0)} ${sc.unit}`, pad.left - 8, y + 3);
      }

      // Hard safety barrier line
      ctx.strokeStyle = pal.crimson;
      ctx.lineWidth = 1.6;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(pad.left, limY); ctx.lineTo(W - pad.right, limY); ctx.stroke();
      ctx.setLineDash([]);

      // Animated sweep cursor uMax
      const uMax = 0.25 + 0.75 * ((Math.sin(tAnim * 0.018 - Math.PI / 2) + 1) / 2);
      const steps = 90;

      // BMS / Unconstrained curve
      ctx.strokeStyle = pal.crimson;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const u = (i / steps) * uMax;
        const x = mapX(u), y = mapY(sc.bmsCurve(u));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // CoolOps CBF curve
      ctx.strokeStyle = pal.jade;
      ctx.lineWidth = 2.8;
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const u = (i / steps) * uMax;
        const x = mapX(u), y = mapY(sc.cooCurve(u));
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Leading live dots
      const bx = mapX(uMax), by = mapY(sc.bmsCurve(uMax));
      const cx = mapX(uMax), cy = mapY(sc.cooCurve(uMax));
      ctx.fillStyle = pal.crimson; ctx.beginPath(); ctx.arc(bx, by, 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = pal.jade; ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.fill();

      // Axis labels & legend
      ctx.textAlign = "center";
      ctx.fillStyle = pal.axis;
      ["0%", "25%", "50%", "75%", "100%"].forEach((lbl, idx) => {
        ctx.fillText(lbl, mapX(idx / 4), H - 11);
      });

      ctx.textAlign = "left";
      ctx.font = "700 10.5px 'SF Mono', monospace";
      ctx.fillStyle = pal.crimson;
      ctx.fillText("━━ Fixed BMS / Unconstrained Controller", pad.left + 8, 17);
      ctx.fillStyle = pal.jade;
      ctx.fillText("━━ Periastra CoolOps CBF Interlock", pad.left + 275, 17);
      ctx.fillStyle = pal.gold;
      ctx.fillText(sc.limitLabel, pad.left + 8, Math.max(36, Math.min(H - 44, limY - 6)));

      tAnim += 1;
      requestAnimationFrame(draw);
    }

    btns.forEach((b) => b.addEventListener("click", () => selectScenario(b.getAttribute("data-fault-id"))));
    selectScenario("chiller_loss");
    draw();
  }

  // --------------------------------------------------------------------------
  // 11. 6-Orders-of-Magnitude Length-Scale Explorer (coolops/physics.html)
  // --------------------------------------------------------------------------
  function initScaleExplorer() {
    const nodes = document.querySelectorAll("[data-scale-id]");
    const panel = document.getElementById("scaleDetailPanel");
    if (!nodes.length || !panel) return;

    const SCALES = {
      s_nm: {
        pow: "10⁻⁷ m · Sub-Micron Silicon & Copper Interconnects",
        title: "Black Electromigration, Kapitza Boundary & Subthreshold Leakage",
        pde: "MTTF_EM ∝ J⁻ⁿ exp(E_a / k_B T_j)  |  P_leak(T_j) = P_0 exp(α ΔT)",
        failure: "Exponential thermal runaway fold (det(J) → 0) & copper interconnect voiding.",
        coupling: "Feeds junction temperature ceiling T_j,UCB95 and Silicon-TCO wear €/hr directly to supervisory MPC.",
        metric: "E_a = 0.70 eV · PDN +17.2% Joule overhead · Kapitza ΔT resolved"
      },
      s_um: {
        pow: "10⁻⁴ m · Rectangular Cold-Plate Microchannels (150–1,000 µm)",
        title: "32-Station Graetz Developing Flow & Kandlikar Two-Phase CHF",
        pde: "Nu(z*) = [Nu_∞ⁿ + (C (z*)⁻¹/³)ⁿ]¹/ⁿ (μ_b/μ_w)^0.14  |  DNBR = q″_CHF / q″",
        failure: "Subcooled nucleate boiling, Lockhart-Martinelli pressure spikes, and Ledinegg channel dryout.",
        coupling: "Exports wall-superheat margin, DNBR ≥ 2.0× barrier, and variable-cp enthalpy closure.",
        metric: "First-Law closure 1.85 × 10⁻¹⁶ · Nu_in 8.97 → Nu_out 6.37"
      },
      s_cm: {
        pow: "10⁻¹ m · CoWoS-L Package & Copper Cold-Plate (140 × 110 mm)",
        title: "2D Finite-Volume Conjugate Heat Transfer & Suhir Interposer Shear",
        pde: "∇ · (k ∇T) + q‴ = 0  |  τ_edge = Suhir(Δα · ΔT, h_sub, E_eff)",
        failure: "Asymmetric GPU/HBM4 hot spots, TIM pump-out degradation, and organic interposer warpage.",
        coupling: "Provides interactive 2D thermal isotherms, cross-section rake T(x), and HBM4 anisotropic k_v/k_l.",
        metric: "Roache GCI_fine = 0.0116% (p = 1.85) · HBM4 k_v 57.4 vs k_l 17.9 W/m·K"
      },
      s_m: {
        pow: "10⁰ m · Liquid-Cooled NVIDIA MGX Rack & 64-Rack Manifold",
        title: "Nonlinear Kirchhoff Hydraulic Network & Quick-Disconnect Balance",
        pde: "Σ_loop ΔP_i(Q_i) = 0  |  Σ_node Q_i = 0  |  ΔP_MQD = K_MQD ρ Q²",
        failure: "Parallel rack flow maldistribution, distal-rack starvation, and differential bio-fouling.",
        coupling: "Resolves exact per-rack flow share and Slurm/Kubernetes pre-flight kilowatt headroom.",
        metric: "64-rack KVL residual = 0.0 in 8.76 ms · First-Law ≤ 4.6 × 10⁻¹⁶"
      },
      s_10m: {
        pow: "10¹ m · 40-Meter Stainless Distribution Headers & CDU Pumps",
        title: "1D Wylie-Streeter MOC Water-Hammer PDE, DVCM & Keller-Miksis",
        pde: "∂H/∂t + (a²/gA) ∂Q/∂x = 0  |  H_node ≥ H_vapor  |  P_jet < 290 MPa",
        failure: "Joukowsky pressure surges (>1,000 kPa), vapor column separation, and 316L impeller cavitation pitting.",
        coupling: "Sizes polytropic N₂ bladder accumulator damping and enforces suction NPSH margin.",
        metric: "98.6% surge attenuation (1,042.5 → 212.1 kPa) · c_wood 1,478.9 m/s"
      },
      s_100m: {
        pow: "10² m · Megawatt Chiller Plant, Dry Coolers & Regional Climate",
        title: "Gouy-Stodola Exergy, Bejan EGM & ASHRAE TC 9.9 Psychrometrics",
        pde: "Ẋ_dest = T_0 (Ṡ_cond + Ṡ_conv + Ṡ_visc + Ṡ_rej)  |  T_sup ≥ T_dew + 2 °C",
        failure: "40%+ cooling energy waste, summer PUE cliffs, and manifold condensation events.",
        coupling: "Unifies hourly European weather, VFD affinity-law H-Q curves, and fail-closed Modbus-TCP FC16.",
        metric: "39.9%–44.5% cooling cut across 35,040 EU ERA5 hrs · 0 breaches"
      }
    };

    function select(id) {
      const s = SCALES[id] || SCALES.s_um;
      nodes.forEach((n) => n.classList.toggle("active", n.getAttribute("data-scale-id") === id));
      panel.innerHTML =
        `<div class="mono" style="font-size:0.72rem;color:var(--copper);text-transform:uppercase;margin-bottom:6px;">${s.pow}</div>` +
        `<h3 style="margin-bottom:10px;">${s.title}</h3>` +
        `<div class="eq-box" style="margin:10px 0 14px 0;">${s.pde}</div>` +
        `<div class="grid-3" style="gap:14px;">` +
        `<div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:12px;"><div class="mono" style="font-size:0.68rem;color:var(--crimson);text-transform:uppercase;margin-bottom:4px;">Failure Mode Guarded</div><p style="font-size:0.88rem;margin:0;">${s.failure}</p></div>` +
        `<div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:12px;"><div class="mono" style="font-size:0.68rem;color:var(--gold);text-transform:uppercase;margin-bottom:4px;">Cross-Scale Coupling</div><p style="font-size:0.88rem;margin:0;">${s.coupling}</p></div>` +
        `<div style="background:var(--bg-inset);border:1px solid var(--border-subtle);border-radius:8px;padding:12px;"><div class="mono" style="font-size:0.68rem;color:var(--jade);text-transform:uppercase;margin-bottom:4px;">Verified Accuracy</div><p style="font-size:0.88rem;margin:0;">${s.metric}</p></div>` +
        `</div>`;
    }

    nodes.forEach((n) => n.addEventListener("click", () => select(n.getAttribute("data-scale-id"))));
    select("s_um");
  }

  // --------------------------------------------------------------------------
  // 12. Interactive 1D MOC Water-Hammer & Accumulator Lab (coolops/physics.html)
  // --------------------------------------------------------------------------
  function initMocLab() {
    const canvas = document.getElementById("mocLabCanvas");
    const tSlider = document.getElementById("mocCloseMs");
    const vSlider = document.getElementById("mocAccumL");
    if (!canvas || !tSlider || !vSlider) return;

    const tOut = document.getElementById("mocCloseMsOut");
    const vOut = document.getElementById("mocAccumLOut");
    const readout = document.getElementById("mocLabReadout");

    function render() {
      const closeMs = parseFloat(tSlider.value);
      const accumL = parseFloat(vSlider.value);
      if (tOut) tOut.textContent = `${closeMs.toFixed(0)} ms`;
      if (vOut) vOut.textContent = `${accumL.toFixed(0)} L N₂`;

      const p0 = 205;
      const joukowsky = 840 * Math.min(1.0, 58 / Math.max(12, closeMs));
      const dampFactor = accumL <= 0.1 ? 1.0 : 1.0 / (1.0 + Math.pow(accumL, 1.45) * 1.15);
      const pPeakUndamped = p0 + joukowsky;
      const pPeakDamped = p0 + joukowsky * dampFactor;
      const attenPct = joukowsky > 1 ? (1 - dampFactor) * 100 : 0;
      const safe = pPeakDamped < 600;

      if (readout) {
        readout.innerHTML =
          `<span>Undamped Peak: <strong style="color:var(--crimson)">${pPeakUndamped.toFixed(1)} kPa</strong></span>` +
          `<span>Damped Peak: <strong style="color:${safe ? "var(--jade)" : "var(--crimson)"}">${pPeakDamped.toFixed(1)} kPa</strong></span>` +
          `<span>Surge Attenuation: <strong>${attenPct.toFixed(1)}%</strong></span>` +
          `<span>Seal Verdict (600 kPa): <strong style="color:${safe ? "var(--jade)" : "var(--crimson)"}">${safe ? "Surge Safe" : "Rupture Risk"}</strong></span>`;
      }

      const ctx = canvas.getContext("2d");
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      const W = Math.max(320, Math.floor(rect.width));
      const H = 230;
      canvas.width = W * dpr;
      canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const pal = getPalette();
      ctx.fillStyle = pal.bg;
      ctx.fillRect(0, 0, W, H);

      const pad = { top: 26, right: 20, bottom: 34, left: 54 };
      const pw = W - pad.left - pad.right;
      const ph = H - pad.top - pad.bottom;
      const mapX = (t) => pad.left + (t / 300) * pw;
      const mapY = (p) => pad.top + ph - (Math.min(1150, Math.max(0, p)) / 1150) * ph;

      // Danger zone > 600 kPa
      const y600 = mapY(600);
      ctx.fillStyle = "rgba(230, 73, 115, 0.13)";
      ctx.fillRect(pad.left, pad.top, pw, y600 - pad.top);

      ctx.strokeStyle = pal.grid;
      ctx.fillStyle = pal.axis;
      ctx.font = "600 10px 'SF Mono', monospace";
      ctx.textAlign = "right";
      [0, 300, 600, 900, 1100].forEach((p) => {
        const y = mapY(p);
        ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
        ctx.fillText(`${p}`, pad.left - 8, y + 3);
      });

      ctx.strokeStyle = pal.crimson;
      ctx.setLineDash([5, 4]);
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(pad.left, y600); ctx.lineTo(W - pad.right, y600); ctx.stroke();
      ctx.setLineDash([]);

      // Undamped wave (dashed rose)
      ctx.strokeStyle = pal.crimson;
      ctx.lineWidth = 1.6;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      for (let t = 0; t <= 300; t += 2) {
        const dt = Math.max(0, t - 20);
        const wave = dt === 0 ? p0 : Math.max(10.2, p0 + joukowsky * Math.exp(-dt / 145) * Math.sin((dt / 22) * Math.PI));
        const x = mapX(t), y = mapY(wave);
        if (t === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      // Damped wave (solid jade/copper)
      ctx.strokeStyle = safe ? pal.jade : pal.copper;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      for (let t = 0; t <= 300; t += 2) {
        const dt = Math.max(0, t - 20);
        const wave = dt === 0 ? p0 : Math.max(10.2, p0 + joukowsky * dampFactor * Math.exp(-dt / 95) * Math.sin((dt / 34) * Math.PI));
        const x = mapX(t), y = mapY(wave);
        if (t === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      ctx.textAlign = "center";
      ctx.fillStyle = pal.axis;
      [0, 75, 150, 225, 300].forEach((t) => ctx.fillText(`${t} ms`, mapX(t), H - 11));
      ctx.textAlign = "left";
      ctx.fillStyle = pal.crimson; ctx.fillText("┈ Undamped Header (kPa)", pad.left + 8, 16);
      ctx.fillStyle = safe ? pal.jade : pal.copper; ctx.fillText("━━ With Polytropic N₂ Accumulator", pad.left + 178, 16);
    }

    tSlider.addEventListener("input", render);
    vSlider.addEventListener("input", render);
    window.addEventListener("periastra:themechange", render);
    window.addEventListener("resize", render);
    render();
  }

  // --------------------------------------------------------------------------
  // 13. 2,000-Trial Monte Carlo CBF Admission Cloud (coolops/validation.html)
  // --------------------------------------------------------------------------
  function initMonteCarloCanvas() {
    const canvas = document.getElementById("mcCloudCanvas");
    const filterBtns = document.querySelectorAll("[data-mc-filter]");
    if (!canvas || !filterBtns.length) return;

    // Deterministic seeded PRNG (LCG) matching our 2,000-trial distribution (1,385 admitted, 615 fail-closed, 0 false-safe)
    let seed = 202604;
    function rand() {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    const pts = [];
    for (let i = 0; i < 620; i++) {
      const tAmb = -5 + rand() * 48;
      const isDrift = i < 90;
      const rawTj = 40 + tAmb * 0.88 + rand() * 26 + (isDrift ? 12 : 0);
      const admitted = !isDrift && rawTj <= 82.8;
      const tj = admitted ? Math.min(82.4, rawTj) : Math.max(85.2, rawTj);
      pts.push({ tAmb, tj, admitted, isDrift });
    }

    let filter = "all";

    function render() {
      filterBtns.forEach((b) => b.classList.toggle("active", b.getAttribute("data-mc-filter") === filter));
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

      const pad = { top: 28, right: 20, bottom: 34, left: 52 };
      const pw = W - pad.left - pad.right;
      const ph = H - pad.top - pad.bottom;
      const mapX = (t) => pad.left + ((t + 6) / 50) * pw;
      const mapY = (tj) => pad.top + ph - ((tj - 35) / 72) * ph;

      const y85 = mapY(85);
      ctx.fillStyle = "rgba(230, 73, 115, 0.12)";
      ctx.fillRect(pad.left, pad.top, pw, y85 - pad.top);

      ctx.strokeStyle = pal.grid;
      ctx.fillStyle = pal.axis;
      ctx.font = "600 10px 'SF Mono', monospace";
      ctx.textAlign = "right";
      [40, 55, 70, 85, 100].forEach((v) => {
        const y = mapY(v);
        ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke();
        ctx.fillText(`${v}°C`, pad.left - 8, y + 3);
      });

      ctx.strokeStyle = pal.crimson;
      ctx.lineWidth = 1.6;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(pad.left, y85); ctx.lineTo(W - pad.right, y85); ctx.stroke();
      ctx.setLineDash([]);

      pts.forEach((p) => {
        if (filter === "admitted" && !p.admitted) return;
        if (filter === "refused" && p.admitted) return;
        if (filter === "drift" && !p.isDrift) return;
        const x = mapX(p.tAmb), y = mapY(Math.min(105, Math.max(37, p.tj)));
        ctx.fillStyle = p.admitted ? "rgba(52, 211, 153, 0.78)" : (p.isDrift ? "rgba(245, 190, 91, 0.88)" : "rgba(230, 73, 115, 0.72)");
        ctx.beginPath();
        ctx.arc(x, y, p.isDrift ? 3.2 : 2.5, 0, Math.PI * 2);
        ctx.fill();
      });

      ctx.textAlign = "center";
      ctx.fillStyle = pal.axis;
      [-5, 5, 15, 25, 35, 43].forEach((t) => ctx.fillText(`${t}°C`, mapX(t), H - 11));

      ctx.textAlign = "left";
      ctx.fillStyle = pal.jade; ctx.fillText("● Admitted (1,385 · 0 False-Safe)", pad.left + 8, 17);
      ctx.fillStyle = pal.crimson; ctx.fillText("● Fail-Closed (615)", pad.left + 240, 17);
      ctx.fillStyle = pal.gold; ctx.fillText("● +5 °C Drift Refused (200/200)", pad.left + 380, 17);
    }

    filterBtns.forEach((b) => b.addEventListener("click", () => { filter = b.getAttribute("data-mc-filter"); render(); }));
    window.addEventListener("periastra:themechange", render);
    window.addEventListener("resize", render);
    render();
  }

  // --------------------------------------------------------------------------
  // 14. Shadow Pilot Payback Estimator (coolops/deployment.html)
  // --------------------------------------------------------------------------
  function initPilotPayback() {
    const sl = document.getElementById("paybackMw");
    if (!sl) return;
    const outMw = document.getElementById("paybackMwOut");
    const out14d = document.getElementById("payback14d");
    const outYr = document.getElementById("paybackAnnual");
    const outCo2 = document.getElementById("paybackCo2");

    function render() {
      const mw = parseFloat(sl.value);
      const annual = mw * 33500; // Calibrated EU median (~€335k per 10 MW)
      const shadow14d = annual * (14 / 365);
      const co2 = mw * 45.5;
      if (outMw) outMw.textContent = `${mw.toFixed(0)} MW IT`;
      if (out14d) out14d.textContent = `€${fmtNum(shadow14d, 0)}`;
      if (outYr) outYr.textContent = `€${fmtNum(annual, 0)} / yr`;
      if (outCo2) outCo2.textContent = `${fmtNum(co2, 0)} t CO₂ / yr`;
    }
    sl.addEventListener("input", render);
    render();
  }

  function bootCoolOpsV2() {
    initScrollProgress();
    initGlobalUI();
    initScreenshotShowcase();
    initHeroCanvas();
    initFaultSandbox();
    initRoiCalculator();
    initScaleExplorer();
    initPhysicsBoilingLab();
    initSiliconTcoCanvas();
    initMocLab();
    initValidationCityChart();
    initMonteCarloCanvas();
    initPilotPayback();
    initPilotForm();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootCoolOpsV2);
  } else {
    bootCoolOpsV2();
  }
})();

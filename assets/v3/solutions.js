(() => {
  'use strict';

  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cachedPal = null;

  function readPal() {
    const cs = getComputedStyle(document.documentElement);
    const light = document.documentElement.dataset.theme === 'light';
    return {
      light,
      bg: cs.getPropertyValue('--bg').trim() || (light ? '#f7f3ec' : '#000000'),
      surface: cs.getPropertyValue('--surface').trim() || (light ? '#fffaf3' : '#050505'),
      ink: cs.getPropertyValue('--ink').trim() || (light ? '#1d1a16' : '#ece7dd'),
      ink2: cs.getPropertyValue('--ink-2').trim() || (light ? '#463f35' : '#bdb7ab'),
      ink3: cs.getPropertyValue('--ink-3').trim() || (light ? '#6b6458' : '#8b857a'),
      rule: cs.getPropertyValue('--rule').trim() || (light ? '#e2dacd' : '#2b2924'),
      rule2: cs.getPropertyValue('--rule-2').trim() || (light ? '#c6bba9' : '#46423a'),
      disk: cs.getPropertyValue('--disk').trim() || (light ? '#a65a1a' : '#e3a764'),
      blue: light ? '#2355a8' : '#6c98eb',
      teal: light ? '#14775d' : '#57bfa1',
      coral: light ? '#b43d25' : '#e06d53',
      gridAlpha: light ? 'rgba(29,26,22,0.08)' : 'rgba(236,231,221,0.08)',
      amberSoft: light ? 'rgba(166,90,26,0.16)' : 'rgba(227,167,100,0.18)',
      tealSoft: light ? 'rgba(20,119,93,0.14)' : 'rgba(87,191,161,0.18)',
      coralSoft: light ? 'rgba(180,61,37,0.14)' : 'rgba(224,109,83,0.15)',
      badgeBg: light ? 'rgba(255,250,243,0.92)' : 'rgba(8,8,8,0.88)',
    };
  }
  const pal = () => (cachedPal || (cachedPal = readPal()));

  function sizeCanvas(canvas, aspectFallback = 0.56) {
    const r = canvas.getBoundingClientRect();
    const w = Math.max(280, Math.round(r.width || canvas.parentElement.clientWidth || 640));
    const aw = Number(canvas.getAttribute('width')) || w;
    const ah = Number(canvas.getAttribute('height')) || Math.round(w * aspectFallback);
    const h = r.height > 40 ? Math.round(r.height) : Math.round(w * (ah / aw));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  function badge(ctx, text, x, y, bg, stroke, col) {
    ctx.save();
    ctx.font = '500 11px "Fira Sans", system-ui, sans-serif';
    const pw = ctx.measureText(text).width + 12;
    const ph = 20;
    const bx = x - pw * 0.5;
    const by = y - ph * 0.5;
    ctx.fillStyle = bg;
    ctx.strokeStyle = stroke;
    ctx.lineWidth = 1;
    ctx.beginPath();
    if (typeof ctx.roundRect === 'function') ctx.roundRect(bx, by, pw, ph, 2);
    else ctx.rect(bx, by, pw, ph);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = col;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, x, y + 0.5);
    ctx.restore();
  }

  function legendStrip(ctx, items, xStart, yCenter, p) {
    ctx.save();
    ctx.font = '400 11px "Fira Sans", system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    let x = xStart;
    items.forEach((it) => {
      if (it.dashed) {
        ctx.strokeStyle = it.color;
        ctx.lineWidth = 1.7;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.moveTo(x, yCenter);
        ctx.lineTo(x + 12, yCenter);
        ctx.stroke();
        ctx.setLineDash([]);
      } else {
        ctx.fillStyle = it.color;
        ctx.fillRect(x, yCenter - 2.5, 10, 5);
      }
      ctx.fillStyle = p.ink2;
      ctx.fillText(it.label, x + 16, yCenter + 0.5);
      x += 28 + ctx.measureText(it.label).width;
    });
    ctx.restore();
  }

  function drawAxes(ctx, pad, w, h, xLbl, p) {
    ctx.save();
    ctx.strokeStyle = p.rule2;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t);
    ctx.lineTo(pad.l, h - pad.b);
    ctx.lineTo(w - pad.r, h - pad.b);
    ctx.stroke();
    ctx.fillStyle = p.ink3;
    ctx.font = '11px "Fira Sans", system-ui, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(xLbl, w - pad.r, h - 8);
    ctx.restore();
  }

  /* 0. Hero animated efficiency streamlines */
  function initHero() {
    const canvas = document.querySelector('[data-sol-hero]');
    if (!canvas) return null;
    const ptr = { x: 0.72, y: 0.48 };
    let t = 0;

    canvas.parentElement.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      ptr.x = (ev.clientX - r.left) / Math.max(1, r.width);
      ptr.y = (ev.clientY - r.top) / Math.max(1, r.height);
    }, { passive: true });

    function draw(dt) {
      t += dt * (reduced ? 0.3 : 0.8);
      const { ctx, w, h } = sizeCanvas(canvas, 0.52);
      ctx.clearRect(0, 0, w, h);

      const cx = w * ptr.x;
      const cy = h * ptr.y;
      const halo = ctx.createRadialGradient(cx, cy, 8, cx, cy, Math.max(w, h) * 0.6);
      halo.addColorStop(0, 'rgba(227, 167, 100, 0.28)');
      halo.addColorStop(0.45, 'rgba(87, 191, 161, 0.12)');
      halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = halo;
      ctx.fillRect(0, 0, w, h);

      for (let j = 0; j < 20; j++) {
        const f = j / 19;
        const y0 = h * (0.14 + 0.72 * f);
        const wgt = Math.exp(-((f - ptr.y) ** 2) * 7);
        ctx.beginPath();
        for (let i = 0; i <= 90; i++) {
          const u = i / 90;
          const x = u * w;
          const env = Math.exp(-(((u - ptr.x) * 3) ** 2) * 1.2);
          const y = y0 + 16 * Math.sin(u * 8.5 - t + j * 0.4) * (0.3 + 0.8 * wgt) + 10 * Math.cos(u * 14 + t * 1.1) * env;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const a = 0.12 + 0.36 * wgt;
        ctx.strokeStyle = j % 3 === 0 ? `rgba(87, 191, 161, ${a.toFixed(3)})` : `rgba(227, 167, 100, ${a.toFixed(3)})`;
        ctx.lineWidth = wgt > 0.7 ? 1.7 : 1.0;
        ctx.stroke();
      }
    }

    draw(0);
    return { el: canvas, fn: draw };
  }

  /* 1. Sprints Page: 12-Month Cumulative Profit / ROI Visualizer */
  function initRoi() {
    const root = document.querySelector('[data-sol-roi]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const briefBtn = root.querySelector('[data-sol-brief-link]');
    const sliders = {
      lic: root.querySelector('input[name="lic"]'),
      iters: root.querySelector('input[name="iters"]'),
      hrs: root.querySelector('input[name="hrs"]'),
      risk: root.querySelector('input[name="risk"]'),
    };
    const outs = {
      lic: root.querySelector('output[data-out="lic"]'),
      iters: root.querySelector('output[data-out="iters"]'),
      hrs: root.querySelector('output[data-out="hrs"]'),
      risk: root.querySelector('output[data-out="risk"]'),
    };
    const kpis = {
      gain: root.querySelector('[data-kpi="gain"]'),
      mult: root.querySelector('[data-kpi="mult"]'),
      payback: root.querySelector('[data-kpi="payback"]'),
      hours: root.querySelector('[data-kpi="hours"]'),
    };

    function compute() {
      const lic = Number(sliders.lic.value) * 1000;
      const itersQ = Number(sliders.iters.value);
      const hrs = Number(sliders.hrs.value);
      const riskQ = Number(sliders.risk.value) * 1000;

      // Conservative 12-month cost + failure exposure comparison
      const engHourly = 85;
      const annualManualHrs = 4 * itersQ * hrs * 0.14; // engineering touch + bottleneck cost
      const legacyAnnual = lic + annualManualHrs * engHourly + 4 * riskQ * 0.16;

      // Sprint engagement investment (€4,200 core digital twin + migration setup)
      const sprintFee = 4200;
      const newAnnualHrs = 4 * itersQ * 0.08;
      const sprintAnnual = sprintFee + newAnnualHrs * engHourly + 4 * riskQ * 0.035;

      const netSavings = Math.max(0, legacyAnnual - sprintAnnual);
      const roiMult = netSavings / sprintFee;
      const monthlyRate = (legacyAnnual - newAnnualHrs * engHourly - 4 * riskQ * 0.035) / 12;
      const paybackWeeks = Math.max(0.8, (sprintFee / Math.max(100, monthlyRate)) * 4.33);
      const hrsSaved = Math.max(0, annualManualHrs - newAnnualHrs);

      return { lic, itersQ, hrs, riskQ, legacyAnnual, sprintAnnual, netSavings, roiMult, paybackWeeks, hrsSaved, sprintFee };
    }

    function sync() {
      const d = compute();
      outs.lic.textContent = `€${(d.lic / 1000).toFixed(0)}k/yr`;
      outs.iters.textContent = `${d.itersQ}/qtr`;
      outs.hrs.textContent = `${d.hrs.toFixed(0)} hrs`;
      outs.risk.textContent = `€${(d.riskQ / 1000).toFixed(0)}k/qtr`;

      kpis.gain.textContent = `€${Math.round(d.netSavings).toLocaleString('en-GB')}`;
      kpis.mult.textContent = `${d.roiMult.toFixed(1)}× ROI`;
      kpis.payback.textContent = `${d.paybackWeeks.toFixed(1)} weeks`;
      kpis.hours.textContent = `${Math.round(d.hrsSaved).toLocaleString('en-GB')} hrs/yr`;

      if (briefBtn) {
        const msg = `Interested in a fixed-scope OpenFOAM + Conserved Surrogate Sprint.\nCurrent profile: €${(d.lic / 1000).toFixed(0)}k CAE licenses, ${d.itersQ} iterations/quarter (${d.hrs}h/run), ~€${(d.riskQ / 1000).toFixed(0)}k quarterly thermal/respin risk.\nEstimated 12-month savings: €${Math.round(d.netSavings).toLocaleString('en-GB')} (${d.roiMult.toFixed(1)}x ROI).`;
        briefBtn.href = `contact.html?area=Simulation%20study%20(CFD%2C%20thermal%2C%20structural)&timeline=Within%202%20weeks&summary=${encodeURIComponent(msg)}#inquire`;
      }
    }

    function draw() {
      const p = pal();
      const d = compute();
      const { ctx, w, h } = sizeCanvas(canvas, 0.56);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 56, r: 22, t: 42, b: 34 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.coral, dashed: true, label: 'Legacy CAE + Respin Cost' },
        { color: p.disk, label: 'OpenFOAM + Conserved Twin' },
        { color: p.teal, label: 'Net Margin Retained' },
      ], pad.l, 16, p);

      const yMax = Math.max(20000, d.legacyAnnual * 1.12);
      const toX = (m) => pad.l + (m / 12) * pw;
      const toY = (v) => pad.t + ph - (v / yMax) * ph;

      ctx.strokeStyle = p.gridAlpha;
      ctx.fillStyle = p.ink3;
      ctx.font = '11px "Fira Sans", system-ui, sans-serif';
      [0, 3, 6, 9, 12].forEach((m) => {
        const px = toX(m);
        ctx.beginPath(); ctx.moveTo(px, pad.t); ctx.lineTo(px, pad.t + ph); ctx.stroke();
        ctx.textAlign = 'center'; ctx.fillText(`M${m}`, px, pad.t + ph + 14);
      });
      for (let t = 1; t <= 3; t++) {
        const val = (yMax * t) / 4;
        const py = toY(val);
        ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + pw, py); ctx.stroke();
        ctx.textAlign = 'right'; ctx.fillText(`€${Math.round(val / 1000)}k`, pad.l - 8, py + 4);
      }

      const legAt = (m) => (d.legacyAnnual / 12) * m;
      const newAt = (m) => d.sprintFee + ((d.sprintAnnual - d.sprintFee) / 12) * m;

      // Shade positive net profit wedge after break-even
      const mBE = Math.min(12, Math.max(0.2, (d.paybackWeeks / 52) * 12));
      ctx.beginPath();
      ctx.moveTo(toX(mBE), toY(legAt(mBE)));
      ctx.lineTo(toX(12), toY(legAt(12)));
      ctx.lineTo(toX(12), toY(newAt(12)));
      ctx.lineTo(toX(mBE), toY(newAt(mBE)));
      ctx.closePath();
      ctx.fillStyle = p.tealSoft;
      ctx.fill();

      // Legacy curve
      ctx.beginPath();
      ctx.moveTo(toX(0), toY(0));
      ctx.lineTo(toX(12), toY(d.legacyAnnual));
      ctx.strokeStyle = p.coral;
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 4]);
      ctx.stroke();
      ctx.setLineDash([]);

      // New curve
      ctx.beginPath();
      ctx.moveTo(toX(0), toY(d.sprintFee));
      ctx.lineTo(toX(12), toY(d.sprintAnnual));
      ctx.strokeStyle = p.disk;
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // Break-even circle
      if (mBE < 11.5) {
        const bx = toX(mBE);
        const by = toY(legAt(mBE));
        ctx.beginPath(); ctx.arc(bx, by, 5, 0, Math.PI * 2);
        ctx.fillStyle = p.ink; ctx.fill();
        badge(ctx, `Break-even Wk ${d.paybackWeeks.toFixed(1)}`, Math.max(pad.l + 70, bx + 48), Math.max(pad.t + 16, by - 16), p.badgeBg, p.disk, p.ink);
      }

      badge(ctx, `+€${Math.round(d.netSavings / 1000)}k saved`, toX(10.6), toY(0.5 * (d.legacyAnnual + d.sprintAnnual)), p.badgeBg, p.teal, p.teal);
      drawAxes(ctx, pad, w, h, 'months from sprint kickoff', p);
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { sync(); draw(); }));
    sync();
    draw();
    return { el: root, fn: draw };
  }

  /* 2. AI Data-Center Cold Plate Thermal & Economics Simulator */
  function initColdPlate() {
    const root = document.querySelector('[data-sol-coldplate]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const alertEl = root.querySelector('[data-cp-alert]');
    const sliders = {
      tdp: root.querySelector('input[name="tdp"]'),
      flow: root.querySelector('input[name="flow"]'),
      skew: root.querySelector('input[name="skew"]'),
      foul: root.querySelector('input[name="foul"]'),
      racks: root.querySelector('input[name="racks"]'),
    };
    const outs = {
      tdp: root.querySelector('output[data-out="tdp"]'),
      flow: root.querySelector('output[data-out="flow"]'),
      skew: root.querySelector('output[data-out="skew"]'),
      foul: root.querySelector('output[data-out="foul"]'),
      racks: root.querySelector('output[data-out="racks"]'),
    };
    const kpis = {
      tj: root.querySelector('[data-kpi="tj"]'),
      dp: root.querySelector('[data-kpi="dp"]'),
      rth: root.querySelector('[data-kpi="rth"]'),
      saved: root.querySelector('[data-kpi="saved"]'),
    };

    let t = 0;

    function compute() {
      const tdp = Number(sliders.tdp.value);
      const flow = Number(sliders.flow.value);
      const skew = Number(sliders.skew.value);
      const foul = Number(sliders.foul.value) / 100;
      const racks = Number(sliders.racks.value);

      const tIn = 32.0; // 32C facility water inlet
      const cp = 4180;
      const mDot = (flow / 60) * 1.0; // kg/s
      const dTBulk = tdp / (mDot * cp);

      const rConv = 0.011 * Math.pow(2.0 / flow, 0.58) * (1 + 1.1 * foul);
      const rTim = 0.0085 * (1 + 1.85 * foul);
      const rTotal = rConv + rTim + 0.004;

      const tPeak = tIn + 0.65 * dTBulk + tdp * rTotal * (0.72 + 0.28 * skew);
      const dpKpa = (7.2 * flow * flow + 4.1 * flow) * (1 + 2.1 * foul);

      // Avoided throttling + CDU pump optimization savings ($1.1k/rack conservatively when calibrated)
      const yieldProt = racks * (tPeak > 82 ? 1450 : 720);
      const cduSavings = racks * 420 * (1 + 0.5 * (tdp / 2000));
      const annualDollar = Math.round(yieldProt + cduSavings);

      return { tdp, flow, skew, foul, racks, tIn, dTBulk, tPeak, dpKpa, rTotal, annualDollar };
    }

    function sync() {
      const c = compute();
      outs.tdp.textContent = `${c.tdp} W`;
      outs.flow.textContent = `${c.flow.toFixed(1)} L/min`;
      outs.skew.textContent = `${c.skew.toFixed(2)}×`;
      outs.foul.textContent = `${(c.foul * 100).toFixed(0)}%`;
      outs.racks.textContent = `${c.racks} racks`;

      kpis.tj.textContent = `${c.tPeak.toFixed(1)} °C`;
      kpis.dp.textContent = `${c.dpKpa.toFixed(1)} kPa`;
      kpis.rth.textContent = `${(c.rTotal * 1000).toFixed(1)} mK/W`;
      kpis.saved.textContent = `$${c.annualDollar.toLocaleString('en-GB')}/yr`;

      const warn = c.tPeak >= 85 || c.foul > 0.22;
      alertEl.classList.toggle('warn', warn);
      alertEl.textContent = warn
        ? `Throttling & Fault Alert: Peak junction ${c.tPeak.toFixed(1)} °C exceeds safe silicon budget — Bayesian sensor inversion flags TIM/fouling drift cleanly.`
        : `Nominal Margin: 0.05 ms POD surrogate tracks peak die temperature at ${c.tPeak.toFixed(1)} °C within 0.057% energy balance.`;
    }

    function draw(dt) {
      t += dt * 1.4;
      const p = pal();
      const c = compute();
      const { ctx, w, h } = sizeCanvas(canvas, 0.54);
      ctx.clearRect(0, 0, w, h);

      const splitX = w * 0.55;
      const padL = { l: 18, r: splitX - 18, t: 40, b: 30 };
      const mapW = padL.r - padL.l;
      const mapH = h - padL.t - padL.b;

      legendStrip(ctx, [
        { color: p.teal, label: '32 °C Inlet' },
        { color: p.disk, label: 'Nominal Die' },
        { color: p.coral, label: '> 85 °C Hotspot' },
      ], 18, 16, p);

      // Left: 2D Silicon Die + Microchannel Field (24 x 16 FVM cell mosaic)
      const nx = 24, ny = 16;
      const cw = mapW / nx, ch = mapH / ny;
      for (let ix = 0; ix < nx; ix++) {
        const u = (ix + 0.5) / nx;
        for (let iy = 0; iy < ny; iy++) {
          const v = (iy + 0.5) / ny;
          const dx = (u - 0.52) * 2.1;
          const dy = (v - 0.48) * 2.0;
          const hotCore = Math.exp(-(dx * dx * 2.8 + dy * dy * 3.1));
          const chRipple = 1 + 0.04 * Math.sin(u * 28 - t * 2.2);
          const Tloc = c.tIn + u * c.dTBulk * 0.9 + (c.tPeak - c.tIn) * (0.25 + 0.75 * hotCore) * chRipple;
          const norm = Math.max(0, Math.min(1, (Tloc - 32) / 62));

          // Color ramp: deep teal -> warm amber -> glowing coral-red
          let rCol, gCol, bCol;
          if (norm < 0.52) {
            const k = norm / 0.52;
            rCol = Math.round(35 + k * 192);
            gCol = Math.round(135 + k * 32);
            bCol = Math.round(145 - k * 45);
          } else {
            const k = (norm - 0.52) / 0.48;
            rCol = Math.round(227 + k * 20);
            gCol = Math.round(167 - k * 96);
            bCol = Math.round(100 - k * 45);
          }
          ctx.fillStyle = `rgb(${rCol},${gCol},${bCol})`;
          ctx.fillRect(padL.l + ix * cw, padL.t + iy * ch, cw + 0.5, ch + 0.5);
        }
      }

      // Microchannel flow streamlines
      ctx.strokeStyle = 'rgba(255,255,255,0.28)';
      ctx.lineWidth = 1;
      for (let k = 1; k <= 5; k++) {
        const py = padL.t + (k / 6) * mapH;
        ctx.beginPath(); ctx.moveTo(padL.l, py); ctx.lineTo(padL.r, py); ctx.stroke();
        const dotX = padL.l + (((t * 48 + k * 35) % mapW));
        ctx.fillStyle = 'rgba(255,255,255,0.7)';
        ctx.beginPath(); ctx.arc(dotX, py, 2.2, 0, Math.PI * 2); ctx.fill();
      }
      ctx.strokeStyle = p.rule2;
      ctx.strokeRect(padL.l, padL.t, mapW, mapH);
      badge(ctx, `Peak ${c.tPeak.toFixed(1)} °C`, padL.l + mapW * 0.52, h - 14, p.badgeBg, c.tPeak >= 85 ? p.coral : p.disk, p.ink);

      // Right: Axial Profile (Coolant vs Silicon along microchannel)
      const padR = { l: splitX + 26, r: w - 20, t: 40, b: 30 };
      const pwR = padR.r - padR.l, phR = h - padR.t - padR.b;
      const tMin = 28, tMax = Math.max(96, c.tPeak + 8);
      const toX = (u) => padR.l + u * pwR;
      const toY = (tv) => padR.t + phR - ((tv - tMin) / (tMax - tMin)) * phR;

      // 85 C throttling ceiling
      const limitY = toY(85);
      ctx.strokeStyle = p.coral;
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(padR.l, limitY); ctx.lineTo(padR.r, limitY); ctx.stroke();
      ctx.setLineDash([]);
      badge(ctx, '85 °C throttle limit', padR.r - 58, limitY - 12, p.badgeBg, p.coral, p.coral);

      // Die silicon centerline curve
      ctx.beginPath();
      for (let i = 0; i <= 40; i++) {
        const u = i / 40;
        const tv = c.tIn + u * c.dTBulk * 0.85 + (c.tPeak - c.tIn) * (0.28 + 0.72 * Math.exp(-(((u - 0.52) * 2.2) ** 2)));
        if (i === 0) ctx.moveTo(toX(u), toY(tv));
        else ctx.lineTo(toX(u), toY(tv));
      }
      ctx.strokeStyle = c.tPeak >= 85 ? p.coral : p.disk;
      ctx.lineWidth = 2.3;
      ctx.stroke();

      // Bulk coolant rise curve
      ctx.beginPath();
      ctx.moveTo(toX(0), toY(c.tIn));
      ctx.lineTo(toX(1), toY(c.tIn + c.dTBulk));
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 1.9;
      ctx.stroke();

      drawAxes(ctx, padR, w, h, 'flow coordinate x / L', p);
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { sync(); draw(0); }));
    sync();
    draw(0);
    return { el: root, fn: draw };
  }

  /* 3. Scientific AI & OpenFOAM Migration Benchmarker */
  function initSciMl() {
    const root = document.querySelector('[data-sol-sciml]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const sliders = {
      extrap: root.querySelector('input[name="extrap"]'),
      seats: root.querySelector('input[name="seats"]'),
    };
    const outs = {
      extrap: root.querySelector('output[data-out="extrap"]'),
      seats: root.querySelector('output[data-out="seats"]'),
    };
    const kpis = {
      podErr: root.querySelector('[data-kpi="poderr"]'),
      mlpErr: root.querySelector('[data-kpi="mlperr"]'),
      licSave: root.querySelector('[data-kpi="licsave"]'),
      trust: root.querySelector('[data-kpi="trust"]'),
    };

    function sync() {
      const ext = Number(sliders.extrap.value);
      const seats = Number(sliders.seats.value);
      const mlpLeak = 0.8 + 2.47 * Math.pow(Math.max(0, ext - 0.9), 1.95);
      const podLeak = 0.042 + 0.015 * Math.max(0, ext - 1.0);
      const save = seats * 28000;

      outs.extrap.textContent = `${ext.toFixed(2)}× ID`;
      outs.seats.textContent = `${seats} seats`;
      kpis.podErr.textContent = `${podLeak.toFixed(3)}%`;
      kpis.mlpErr.textContent = `${mlpLeak.toFixed(2)}%`;
      kpis.licSave.textContent = `€${save.toLocaleString('en-GB')}/yr`;
      kpis.trust.textContent = ext > 1.25 ? 'OOD Flagged (100%)' : 'Within Trust Hull';
    }

    function draw() {
      const p = pal();
      const ext = Number(sliders.extrap.value);
      const { ctx, w, h } = sizeCanvas(canvas, 0.54);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 50, r: 22, t: 42, b: 34 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.coral, dashed: true, label: 'Unconstrained Black-Box MLP' },
        { color: p.teal, label: 'POD-Conserved Physics Net' },
      ], pad.l, 16, p);

      const xMin = 0.8, xMax = 2.4, yMax = 12.5;
      const toX = (v) => pad.l + ((v - xMin) / (xMax - xMin)) * pw;
      const toY = (v) => pad.t + ph - (Math.min(yMax, v) / yMax) * ph;

      // ID vs OOD Boundary shaded
      const bX = toX(1.25);
      ctx.fillStyle = p.amberSoft;
      ctx.fillRect(bX, pad.t, pad.l + pw - bX, ph);
      ctx.strokeStyle = p.disk;
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(bX, pad.t); ctx.lineTo(bX, pad.t + ph); ctx.stroke();
      ctx.setLineDash([]);
      badge(ctx, 'OOD Extrapolation Zone (Trust Gate active)', toX(1.82), pad.t + 16, p.badgeBg, p.disk, p.ink2);

      // MLP drift curve
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const e = xMin + (i / 80) * (xMax - xMin);
        const y = 0.8 + 2.47 * Math.pow(Math.max(0, e - 0.9), 1.95);
        if (i === 0) ctx.moveTo(toX(e), toY(y));
        else ctx.lineTo(toX(e), toY(y));
      }
      ctx.strokeStyle = p.coral;
      ctx.lineWidth = 2.1;
      ctx.setLineDash([5, 4]);
      ctx.stroke();
      ctx.setLineDash([]);

      // POD conserved curve
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const e = xMin + (i / 80) * (xMax - xMin);
        const y = 0.042 + 0.015 * Math.max(0, e - 1.0);
        if (i === 0) ctx.moveTo(toX(e), toY(y));
        else ctx.lineTo(toX(e), toY(y));
      }
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // Active regime crosshair
      const cx = toX(ext);
      ctx.strokeStyle = p.ink3;
      ctx.beginPath(); ctx.moveTo(cx, pad.t); ctx.lineTo(cx, pad.t + ph); ctx.stroke();

      drawAxes(ctx, pad, w, h, 'operating extrapolation factor (vs. training envelope)', p);
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { sync(); draw(); }));
    sync();
    draw();
    return { el: root, fn: draw };
  }

  const engines = [initHero(), initRoi(), initColdPlate(), initSciMl()].filter(Boolean);
  const vis = new Set(engines.map((e) => e.el));
  if ('IntersectionObserver' in window) {
    const obs = new IntersectionObserver((es) => {
      es.forEach((en) => {
        if (en.isIntersecting) { vis.add(en.target); const item = engines.find((x) => x.el === en.target); if (item) item.fn(0); }
        else vis.delete(en.target);
      });
    }, { rootMargin: '200px 0px', threshold: 0 });
    engines.forEach((e) => obs.observe(e.el));
  }

  let last = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, Math.max(0.004, (now - last) / 1000));
    last = now;
    if (!document.hidden) {
      engines.forEach((e) => {
        if (vis.has(e.el)) e.fn(dt);
      });
    }
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);

  window.addEventListener('resize', () => engines.forEach((e) => e.fn(0)), { passive: true });
  new MutationObserver(() => {
    cachedPal = readPal();
    engines.forEach((e) => e.fn(0));
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();

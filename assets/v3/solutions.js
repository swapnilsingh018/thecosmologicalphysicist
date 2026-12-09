(() => {
  'use strict';

  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cachedPal = null;

  function readPal() {
    const cs = getComputedStyle(document.documentElement);
    const light = document.documentElement.dataset.theme === 'light';
    return {
      light,
      bg: cs.getPropertyValue('--bg').trim() || (light ? '#f9f5ec' : '#000000'),
      surface: cs.getPropertyValue('--surface-solid').trim() || (light ? '#ffffff' : '#090806'),
      ink: cs.getPropertyValue('--ink').trim() || (light ? '#181410' : '#f5efe4'),
      ink2: cs.getPropertyValue('--ink-2').trim() || (light ? '#3d352a' : '#cdc5b7'),
      ink3: cs.getPropertyValue('--ink-3').trim() || (light ? '#665b4c' : '#999082'),
      rule: cs.getPropertyValue('--rule').trim() || (light ? '#e4d9c8' : '#353027'),
      rule2: cs.getPropertyValue('--rule-2').trim() || (light ? '#c9b79e' : '#574e3f'),
      disk: cs.getPropertyValue('--disk').trim() || (light ? '#c2550a' : '#ffb347'),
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

  /* 0. Hero animated vortex & thermal wake streamlines */
  function initHero() {
    const canvas = document.querySelector('[data-sol-hero]');
    if (!canvas) return null;
    const ptr = { x: 0.72, y: 0.48 };
    let t = 0;

    const particles = Array.from({ length: 46 }, (_, i) => ({
      x: (i * 0.067) % 1,
      row: (i % 15) / 14,
      speed: 0.045 + (i % 5) * 0.014,
    }));

    canvas.parentElement.addEventListener('pointermove', (ev) => {
      const r = canvas.getBoundingClientRect();
      ptr.x = (ev.clientX - r.left) / Math.max(1, r.width);
      ptr.y = (ev.clientY - r.top) / Math.max(1, r.height);
    }, { passive: true });

    function draw(dt) {
      t += (dt || 0) * (reduced ? 0.25 : 0.85);
      const { ctx, w, h } = sizeCanvas(canvas, 0.52);
      ctx.clearRect(0, 0, w, h);

      const cx = w * ptr.x;
      const cy = h * ptr.y;
      const halo = ctx.createRadialGradient(cx, cy, 8, cx, cy, Math.max(w, h) * 0.6);
      halo.addColorStop(0, 'rgba(227, 167, 100, 0.30)');
      halo.addColorStop(0.45, 'rgba(87, 191, 161, 0.14)');
      halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = halo;
      ctx.fillRect(0, 0, w, h);

      for (let j = 0; j < 22; j++) {
        const f = j / 21;
        const y0 = h * (0.12 + 0.76 * f);
        const wgt = Math.exp(-((f - ptr.y) ** 2) * 6.5);
        ctx.beginPath();
        for (let i = 0; i <= 90; i++) {
          const u = i / 90;
          const x = u * w;
          const dx = u - ptr.x;
          const wake = dx > -0.1 ? Math.exp(-dx * dx * 8.5) : 0;
          const deflect = (f - ptr.y) * 58 * Math.exp(-(dx * dx * 22 + (f - ptr.y) ** 2 * 16));
          const y = y0 + deflect + 16 * Math.sin(u * 8.5 - t + j * 0.42) * (0.32 + 0.85 * wgt) + 12 * Math.cos(u * 15 - t * 1.35 + f * 6) * wake;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const a = 0.12 + 0.38 * wgt;
        ctx.strokeStyle = j % 3 === 0 ? `rgba(87, 191, 161, ${a.toFixed(3)})` : `rgba(227, 167, 100, ${a.toFixed(3)})`;
        ctx.lineWidth = wgt > 0.65 ? 1.8 : 1.0;
        ctx.stroke();
      }

      if (!reduced) {
        particles.forEach((pt, idx) => {
          const u = (pt.x + t * pt.speed * 0.42) % 1;
          const f = pt.row;
          const x = u * w;
          const dx = u - ptr.x;
          const deflect = (f - ptr.y) * 58 * Math.exp(-(dx * dx * 22 + (f - ptr.y) ** 2 * 16));
          const y = h * (0.12 + 0.76 * f) + deflect + 14 * Math.sin(u * 8.5 - t + idx * 0.42) * 0.55;
          const warm = Math.max(0, Math.min(1, u * 0.7 + (dx > 0 ? Math.exp(-dx * 3.5) * 0.6 : 0)));
          ctx.fillStyle = warm > 0.55 ? 'rgba(227, 167, 100, 0.72)' : 'rgba(87, 191, 161, 0.65)';
          ctx.beginPath();
          ctx.arc(x, y, warm > 0.6 ? 2.1 : 1.5, 0, Math.PI * 2);
          ctx.fill();
        });
      }
    }

    draw(0);
    return { el: canvas, fn: draw };
  }

  /* 0B. Interactive Buyer Bottleneck Lens */
  function initBuyerLens() {
    const root = document.querySelector('[data-sol-lens]');
    if (!root) return null;
    const btns = Array.from(root.querySelectorAll('[data-lens]'));
    const bleedsTitle = root.querySelector('[data-lens-bleed-title]');
    const bleedsDesc = root.querySelector('[data-lens-bleed-desc]');
    const bleedsList = root.querySelector('[data-lens-bleed-list]');
    const cureTitle = root.querySelector('[data-lens-cure-title]');
    const cureDesc = root.querySelector('[data-lens-cure-desc]');
    const cureList = root.querySelector('[data-lens-cure-list]');
    const deltaEl = root.querySelector('[data-lens-delta]');
    const artifactEl = root.querySelector('[data-lens-artifact]');
    const ctaEl = root.querySelector('[data-lens-cta]');

    const DATA = {
      cooling: {
        bleedTitle: 'Sub-millisecond throttling & unnoticed hotspot skew above 1.5 kW',
        bleedDesc: 'Air cooling hits a physical wall around ~1 kW per chip. Generic steady CFD takes hours per CAD tweak, while unconstrained neural surrogates leak 3.27%–8%+ energy balance under sudden power surges.',
        bleedPoints: [
          'Microchannel flow maldistribution hides die hot spots until prototype burn-in',
          'Standard MLPs silently under-predict junction temperature spikes out-of-distribution',
          'Physical respin cycles cost €50k–€250k+ and weeks of lost compute deployment',
        ],
        cureTitle: 'Flux-Locked POD Digital Twin + Coupled C++17 / OpenFOAM CHT',
        cureDesc: 'Derived from exact discrete finite-volume energy conservation (<10⁻⁸ residual) paired with a 5-member POD residual neural ensemble and epistemic OOD gating.',
        curePoints: [
          '0.05 ms surrogate evaluation (>10⁵× faster than 3D commercial CFD sweeps)',
          '0.057% energy conservation error (57× tighter than unconstrained MLPs)',
          '100% Out-of-Distribution Trust Gate recall flags unsafe loads automatically',
        ],
        delta: 'P&L impact: Protects €50k–€250k+ hardware respins & compresses full parametric thermal sweeps from days to milliseconds',
        artifact: 'First 14-day artifact: Verified GCI mesh report + zero-seat PyTorch/JAX POD thermal twin',
        area: 'Simulation study (CFD, thermal, structural)',
        summary: 'We want to eliminate thermal throttling / prototype respin risk using coupled CHT verification and a conserved 0.05 ms POD thermal twin.',
      },
      licenses: {
        bleedTitle: 'Recurring commercial license overhead and slow CFD queues',
        bleedDesc: 'Paying €25k–€85k/yr per commercial CAE seat throttles how many design variants engineers can test, turning senior physicists into license-queue waiters.',
        bleedPoints: [
          'Rigid per-seat / core-pack licensing blocks parallel parameter sweeps before deadlines',
          'Opaque vendor black-box solver defaults hide convergence drift on sensitive boundaries',
          'Zero long-term code ownership once annual maintenance renewals lapse',
        ],
        cureTitle: 'Automated OpenFOAM Solver Stack + Richardson GCI Certification',
        cureDesc: 'Replace commercial bottlenecks with clean, automated open-source OpenFOAM & C++17 solver pipelines backed by strict multi-grid verification proofs.',
        curePoints: [
          'Verified 0.49% fine-grid CHT Grid Convergence Index (GCI) reproducibility',
          'Discrete mass/energy residuals certified <10⁻⁶ / <10⁻⁸ across wall-function regimes',
          '100% client code ownership in Git / CI—scales cleanly across unlimited compute nodes',
        ],
        delta: 'P&L impact: Displaces €25k–€85k/yr in recurring license overhead while freeing hundreds of senior engineering hours/year',
        artifact: 'First 14-day artifact: OpenFOAM verification patches + automated GCI regression harness',
        area: 'Simulation study (CFD, thermal, structural)',
        summary: 'We are evaluating replacing recurring commercial CFD/FEA seat overhead with automated, GCI-verified OpenFOAM workflows.',
      },
      sciml: {
        bleedTitle: 'AI surrogates that look sharp in training plots then fail in production',
        bleedDesc: 'Vanilla PINNs and black-box MLPs minimize MSE inside narrow training bounds, then hallucinate negative heat capacity or energy creation as soon as operations stretch by 1.3×.',
        bleedPoints: [
          '3.27% ID energy error swells past 8% when load, flow, or ambient parameters drift',
          'Zero runtime alert tells engineers when the neural model left its valid manifold',
          'Silent conservation failure invalidates structural or battery safety margins',
        ],
        cureTitle: 'Stability-Wall Regularization + POD Projection + Epistemic Trust Gate',
        cureDesc: 'Applies exact perturbation stability theory and conservation-projected latent spaces so every prediction obeys balance laws—or explicitly escalates to FVM.',
        curePoints: [
          'Global flux-projected latent residuals hold discrete conservation below 0.06%',
          '2.3× lower in-distribution temperature RMSE with 94.7% ID trust-gate certification and out-of-envelope OOD flagging',
          'Seamless escalation protocol hands extreme boundary runs cleanly back to OpenFOAM',
        ],
        delta: 'P&L impact: Safe autonomous SciML deployment at 0.05 ms speed with zero silent physical conservation violations',
        artifact: 'First 14-day artifact: Conserved POD surrogate ensemble + calibrated OOD Trust Gate module',
        area: 'Scientific machine learning',
        summary: 'We need a physics-conserved ML surrogate with strict out-of-distribution Trust Gate uncertainty bounds.',
      },
      telemetry: {
        bleedTitle: 'Noisy test-rig & field CSV sensors hiding early degradation until failure',
        bleedDesc: 'Deterministic curve-fits fit measurement noise cleanly on paper, hiding real thermal interface delamination, microchannel fouling, and manufacturing drift.',
        bleedPoints: [
          'Point estimates hide parameter correlation and give fake confidence to brittle tolerances',
          'Corrupted field channels mask creeping R_th buildup until chips throttle in customer racks',
          'Reactive emergency RMAs destroy unit economics far faster than calibration audits cost',
        ],
        cureTitle: 'Hierarchical Bayesian MCMC Inversion & Blind Fault Detection',
        cureDesc: 'Full posterior inference verified across multi-chain MCMC diagnostics (R-hat <= 1.002) and blind synthetic injection-recovery benchmarks.',
        curePoints: [
          '91.7% blind fault parameter recovery within honest 95% credible intervals',
          'Quantifies TIM delamination vs. flow starvation uncertainty from noisy CSV logs',
          'Built cleanly in PyMC, emcee, or Cobaya with automated calibration reports',
        ],
        delta: 'P&L impact: Catches field degradation before warranty failures & slashes experimental physical test-rig cycles',
        artifact: 'First 14-day artifact: Calibrated Bayesian posterior pipeline + diagnostic fault dashboard',
        area: 'Bayesian modelling or data analysis',
        summary: 'We have noisy test-rig or field sensor telemetry and want calibrated Bayesian parameter inversion & early fault detection.',
      },
      benchmarks: {
        bleedTitle: 'Frontier reasoning models hallucinating signs, gauges & discretization',
        bleedDesc: 'Models frequently write plausible LaTeX derivations that slip a regularization factor of 2, violate gauge covariance, or fail when compiled into numerical tests.',
        bleedPoints: [
          'Generic annotators miss subtle PDE boundary conditions and RG flow branch-cut errors',
          'Unverified symbolic answers inflate post-training benchmark contamination & noise',
          'Models struggle most at the exact interface between closed-form math and working C++/Python',
        ],
        cureTitle: 'Arbitrary-Precision Symbolic-to-Numerical Verification & Adversarial Eval Suites',
        cureDesc: 'Every problem is grounded in published QFT, GR, nonlinear PDE, and cosmology workflows cross-checked numerically to 50–60 decimal precision.',
        curePoints: [
          'SymPy-to-C++/Python unit-tested harnesses run deterministically inside CI graders',
          'Adversarial traps explicitly isolate gauge covariance, Padé convergence, and stability bounds',
          'Rapid Florence (CET) iteration from an active author of 30+ manuscripts',
        ],
        delta: 'P&L impact: High-signal physics post-training benchmarks & adversarial rubrics with zero false positives',
        artifact: 'First 14-day artifact: Containerized multi-step physics eval suite + arbitrary-precision reference graders',
        area: 'AI evaluation and benchmark authoring',
        summary: 'We are scoping verified physics/math reasoning benchmarks or symbolic-to-numerical post-training evaluation suites.',
      },
    };

    function setList(ul, items) {
      if (!ul) return;
      while (ul.firstChild) ul.removeChild(ul.firstChild);
      items.forEach((txt) => {
        const li = document.createElement('li');
        li.textContent = txt;
        ul.appendChild(li);
      });
    }

    function apply(key) {
      const d = DATA[key] || DATA.cooling;
      btns.forEach((b) => b.setAttribute('aria-selected', b.dataset.lens === key ? 'true' : 'false'));
      if (bleedsTitle) bleedsTitle.textContent = d.bleedTitle;
      if (bleedsDesc) bleedsDesc.textContent = d.bleedDesc;
      setList(bleedsList, d.bleedPoints);
      if (cureTitle) cureTitle.textContent = d.cureTitle;
      if (cureDesc) cureDesc.textContent = d.cureDesc;
      setList(cureList, d.curePoints);
      if (deltaEl) deltaEl.textContent = d.delta;
      if (artifactEl) artifactEl.textContent = d.artifact;
      if (ctaEl) {
        ctaEl.setAttribute('href', `contact.html?area=${encodeURIComponent(d.area)}&timeline=Within%202%20weeks&summary=${encodeURIComponent(d.summary)}#inquire`);
      }
    }

    btns.forEach((b) => b.addEventListener('click', () => apply(b.dataset.lens)));
    apply('cooling');
    return null;
  }

  /* 0C. Live "Black-Box ML vs Conservation-Locked Solver" Extrapolation Stress-Test */
  function initStressTest() {
    const root = document.querySelector('[data-sol-stress]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const surgeSlider = root.querySelector('input[name="surge"]');
    const surgeOut = root.querySelector('output[data-out="surge"]');
    const modeBtns = Array.from(root.querySelectorAll('[data-surge]'));
    const kpis = {
      mlpTemp: root.querySelector('[data-kpi="mlptemp"]'),
      podErr: root.querySelector('[data-kpi="poderr2"]'),
      gate: root.querySelector('[data-kpi="gate2"]'),
      exposure: root.querySelector('[data-kpi="exposure"]'),
    };
    let phase = 0;

    function sync() {
      const s = Number(surgeSlider.value);
      const mlpEnergyErr = 0.85 + 3.1 * Math.pow(Math.max(0, s - 0.9), 1.85);
      const underPredictC = Math.max(0.4, (s - 1.0) * 8.6 + (s > 1.35 ? (s - 1.35) * 6.5 : 0));
      const podEnergyErr = 0.044 + 0.011 * Math.max(0, s - 1.0);
      const inOOD = s > 1.25;

      surgeOut.textContent = `${s.toFixed(2)}× Nominal`;
      if (kpis.mlpTemp) kpis.mlpTemp.textContent = `+${underPredictC.toFixed(1)} °C unpredicted`;
      if (kpis.podErr) kpis.podErr.textContent = `${podEnergyErr.toFixed(3)}% residual`;
      if (kpis.gate) kpis.gate.textContent = inOOD ? 'OOD Flagged → FVM' : 'In-Envelope Certified';
      if (kpis.exposure) kpis.exposure.textContent = s > 1.5 ? '€150k+ respin risk avoided' : (s > 1.25 ? 'Early drift caught' : 'Nominal envelope');

      modeBtns.forEach((b) => b.setAttribute('aria-pressed', Math.abs(Number(b.dataset.surge) - s) < 0.03 ? 'true' : 'false'));
    }

    function draw(dt) {
      phase += (dt || 0) * (reduced ? 0.3 : 1.1);
      const p = pal();
      const s = Number(surgeSlider.value);
      const { ctx, w, h } = sizeCanvas(canvas, 0.52);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 52, r: 22, t: 42, b: 34 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.coral, dashed: true, label: 'Unconstrained Black-Box MLP Drift' },
        { color: p.teal, label: 'Conserved POD + OOD Trust Gate' },
        { color: p.disk, label: 'Physical 85 °C Throttling Margin' },
      ], pad.l, 16, p);

      const xMin = 0.9, xMax = 2.2, yMax = 11.5;
      const toX = (v) => pad.l + ((v - xMin) / (xMax - xMin)) * pw;
      const toY = (v) => pad.t + ph - (Math.min(yMax, v) / yMax) * ph;

      // Shade OOD Trust Hull boundary (> 1.25x)
      const oodX = toX(1.25);
      ctx.fillStyle = p.amberSoft;
      ctx.fillRect(oodX, pad.t, pad.l + pw - oodX, ph);
      ctx.strokeStyle = p.disk;
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(oodX, pad.t); ctx.lineTo(oodX, pad.t + ph); ctx.stroke();
      ctx.setLineDash([]);

      // Horizontal 1.0% threshold guide
      ctx.strokeStyle = p.gridAlpha;
      [1, 3, 6, 9].forEach((val) => {
        const py = toY(val);
        ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + pw, py); ctx.stroke();
        ctx.fillStyle = p.ink3;
        ctx.font = '11px "Fira Sans", system-ui, sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(`${val}%`, pad.l - 8, py + 4);
      });

      // Unconstrained MLP divergence
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const u = xMin + (i / 80) * (xMax - xMin);
        const y = 0.85 + 3.1 * Math.pow(Math.max(0, u - 0.9), 1.85) + 0.14 * Math.sin(u * 10 - phase * 1.4) * Math.max(0, u - 1.15);
        if (i === 0) ctx.moveTo(toX(u), toY(y));
        else ctx.lineTo(toX(u), toY(y));
      }
      ctx.strokeStyle = p.coral;
      ctx.lineWidth = 2.2;
      ctx.setLineDash([6, 4]);
      ctx.stroke();
      ctx.setLineDash([]);

      // Conserved POD curve
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const u = xMin + (i / 80) * (xMax - xMin);
        const y = 0.044 + 0.011 * Math.max(0, u - 1.0);
        if (i === 0) ctx.moveTo(toX(u), toY(y));
        else ctx.lineTo(toX(u), toY(y));
      }
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 2.5;
      ctx.stroke();

      // Current load marker + callout
      const mx = toX(s);
      const mlpCur = 0.85 + 3.1 * Math.pow(Math.max(0, s - 0.9), 1.85);
      ctx.strokeStyle = p.ink2;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(mx, pad.t); ctx.lineTo(mx, pad.t + ph); ctx.stroke();

      ctx.fillStyle = p.coral;
      ctx.beginPath(); ctx.arc(mx, toY(mlpCur), 4.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = p.teal;
      ctx.beginPath(); ctx.arc(mx, toY(0.052), 4.5, 0, Math.PI * 2); ctx.fill();

      badge(ctx, s > 1.25 ? 'Trust Gate: OOD Flagged -> FVM Fallback' : 'In-Distribution Verified', Math.min(pad.l + pw - 110, Math.max(pad.l + 110, toX(1.72))), pad.t + 18, p.badgeBg, p.disk, p.ink);
      drawAxes(ctx, pad, w, h, 'operating load stretch (vs. training calibration)', p);
    }

    surgeSlider.addEventListener('input', () => { sync(); draw(0); });
    modeBtns.forEach((b) => b.addEventListener('click', () => {
      surgeSlider.value = b.dataset.surge;
      sync();
      draw(0);
    }));
    sync();
    draw(0);
    return { el: root, fn: draw };
  }

  /* 1. Commercial Impact Page: 12-Month Margin & Capacity Gain Simulator (Rate-free) */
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

      // Conservative 12-month operational drag vs. conserved OpenFOAM + surrogate workflow (zero pricing baked in)
      const engHourly = 85;
      const annualLegacyHrs = 4 * itersQ * hrs * 0.14;
      const legacyAnnual = lic + annualLegacyHrs * engHourly + 4 * riskQ * 0.16;

      const annualTwinHrs = 4 * itersQ * 0.08;
      const automatedAnnual = annualTwinHrs * engHourly + 4 * riskQ * 0.035;

      const netSavings = Math.max(0, legacyAnnual - automatedAnnual);
      const marginShare = Math.min(96, (netSavings / Math.max(1, legacyAnnual)) * 100);
      const speedMult = Math.max(2, (annualLegacyHrs / Math.max(1, annualTwinHrs)));
      const hrsSaved = Math.max(0, annualLegacyHrs - annualTwinHrs);

      return { lic, itersQ, hrs, riskQ, legacyAnnual, automatedAnnual, netSavings, marginShare, speedMult, hrsSaved };
    }

    function sync() {
      const d = compute();
      outs.lic.textContent = `€${(d.lic / 1000).toFixed(0)}k/yr`;
      outs.iters.textContent = `${d.itersQ}/qtr`;
      outs.hrs.textContent = `${d.hrs.toFixed(0)} hrs`;
      outs.risk.textContent = `€${(d.riskQ / 1000).toFixed(0)}k/qtr`;

      kpis.gain.textContent = `€${Math.round(d.netSavings).toLocaleString('en-GB')}/yr`;
      kpis.mult.textContent = `${d.speedMult.toFixed(0)}× throughput`;
      kpis.payback.textContent = `${d.marginShare.toFixed(0)}% cost cut`;
      kpis.hours.textContent = `${Math.round(d.hrsSaved).toLocaleString('en-GB')} hrs/yr`;

      if (briefBtn) {
        const msg = `Exploring simulation & physics-surrogate workflow acceleration.\nCurrent team profile: €${(d.lic / 1000).toFixed(0)}k annual CAE licensing, ${d.itersQ} iterations/quarter (${d.hrs}h/run), ~€${(d.riskQ / 1000).toFixed(0)}k quarterly thermal/respin exposure.\nEstimated Year-1 operational margin uplift: €${Math.round(d.netSavings).toLocaleString('en-GB')} (${Math.round(d.hrsSaved)} hrs/yr reclaimed).`;
        briefBtn.setAttribute('href', `contact.html?area=Simulation%20study%20(CFD%2C%20thermal%2C%20structural)&timeline=Within%202%20weeks&summary=${encodeURIComponent(msg)}#inquire`);
      }
    }

    let t = 0;

    function draw(dt) {
      t += (dt || 0) * (reduced ? 0.2 : 0.75);
      const p = pal();
      const d = compute();
      const { ctx, w, h } = sizeCanvas(canvas, 0.56);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 56, r: 22, t: 42, b: 34 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.coral, dashed: true, label: 'Status Quo Operational Drag' },
        { color: p.disk, label: 'OpenFOAM + Conserved Surrogate Drag' },
        { color: p.teal, label: 'Margin & Capacity Retained' },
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
      for (let g = 1; g <= 3; g++) {
        const val = (yMax * g) / 4;
        const py = toY(val);
        ctx.beginPath(); ctx.moveTo(pad.l, py); ctx.lineTo(pad.l + pw, py); ctx.stroke();
        ctx.textAlign = 'right'; ctx.fillText(`€${Math.round(val / 1000)}k`, pad.l - 8, py + 4);
      }

      // Shade retained profit margin wedge across M0..M12
      ctx.beginPath();
      ctx.moveTo(toX(0), toY(0));
      ctx.lineTo(toX(12), toY(d.legacyAnnual));
      ctx.lineTo(toX(12), toY(d.automatedAnnual));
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

      // Automated workflow curve
      ctx.beginPath();
      ctx.moveTo(toX(0), toY(0));
      ctx.lineTo(toX(12), toY(d.automatedAnnual));
      ctx.strokeStyle = p.disk;
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // Moving margin gap sweep across months M0..M12
      const scanM = (t * 2.2) % 12;
      const sx = toX(scanM);
      const legY = toY((scanM / 12) * d.legacyAnnual);
      const autY = toY((scanM / 12) * d.automatedAnnual);
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(sx, legY); ctx.lineTo(sx, autY); ctx.stroke();
      ctx.fillStyle = p.coral;
      ctx.beginPath(); ctx.arc(sx, legY, 3.6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = p.disk;
      ctx.beginPath(); ctx.arc(sx, autY, 4.0, 0, Math.PI * 2); ctx.fill();

      badge(ctx, `+€${Math.round(d.netSavings / 1000)}k margin retained`, toX(10.0), toY(0.54 * (d.legacyAnnual + d.automatedAnnual)), p.badgeBg, p.teal, p.teal);
      drawAxes(ctx, pad, w, h, 'months in production deployment', p);
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { sync(); draw(0); }));
    sync();
    draw(0);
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

      const cpBrief = root.querySelector('[data-cp-brief-link]');
      if (cpBrief) {
        const msg = `Cold-plate CHT / Liquid Cooling Twin target profile:\nAccelerator TDP: ${c.tdp} W | Flow: ${c.flow.toFixed(1)} L/min | Skew: ${c.skew.toFixed(2)}x | Fouling: ${(c.foul * 100).toFixed(0)}%\nPredicted Peak Tⱼ: ${c.tPeak.toFixed(1)} C | dP: ${c.dpKpa.toFixed(1)} kPa across ${c.racks} racks ($${c.annualDollar.toLocaleString('en-GB')}/yr yield/pump margin impact).`;
        cpBrief.setAttribute('href', `contact.html?area=Simulation%20study%20(CFD%2C%20thermal%2C%20structural)&timeline=Within%202%20weeks&summary=${encodeURIComponent(msg)}#inquire`);
      }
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
      const tMin = 28, tMax = Math.max(102, c.tPeak + 14);
      const toX = (u) => padR.l + u * pwR;
      const toY = (tv) => padR.t + phR - ((tv - tMin) / (tMax - tMin)) * phR;

      // 85 C throttling ceiling
      const limitY = toY(85);
      ctx.strokeStyle = p.coral;
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(padR.l, limitY); ctx.lineTo(padR.r, limitY); ctx.stroke();
      ctx.setLineDash([]);
      badge(ctx, '85 °C limit', padR.l + 42, limitY - 15, p.badgeBg, p.coral, p.coral);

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

      drawAxes(ctx, { l: padR.l, r: w - padR.r, t: padR.t, b: padR.b }, w, h, 'flow coordinate x / L', p);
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

      const sciBrief = root.querySelector('[data-sciml-brief-link]');
      if (sciBrief) {
        const msg = `Physics-Constrained Surrogate / OpenFOAM Migration profile:\nOperating stretch: ${ext.toFixed(2)}x ID | Commercial CAE seats targeted: ${seats} (€${save.toLocaleString('en-GB')}/yr overhead)\nRequirement: POD conservation < 0.06% (${podLeak.toFixed(3)}%) with calibrated OOD Trust Gate escalation.`;
        sciBrief.setAttribute('href', `contact.html?area=Scientific%20machine%20learning&timeline=1%E2%80%933%20months&summary=${encodeURIComponent(msg)}#inquire`);
      }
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

  /* 3B. Live 2.5D Coupled Fluid Wake + Conjugate Thermal Digital Twin */
  function initFluidTwin() {
    const root = document.querySelector('[data-sol-fluid]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const sliders = {
      flux: root.querySelector('input[name="flux"]'),
      vel: root.querySelector('input[name="vel"]'),
      block: root.querySelector('input[name="block"]'),
    };
    const outs = {
      flux: root.querySelector('output[data-out="flux"]'),
      vel: root.querySelector('output[data-out="vel"]'),
      block: root.querySelector('output[data-out="block"]'),
    };
    const kpis = {
      tj: root.querySelector('[data-kpi="fl_tj"]'),
      err: root.querySelector('[data-kpi="fl_err"]'),
      lat: root.querySelector('[data-kpi="fl_lat"]'),
      mode: root.querySelector('[data-kpi="fl_mode"]'),
    };
    const presets = Array.from(root.querySelectorAll('[data-fl-preset]'));

    // Staggered copper micro-pin fins (normalized channel domain [0,1]x[0,1])
    const PINS = [
      { x: 0.25, y: 0.30, r: 0.055 }, { x: 0.25, y: 0.70, r: 0.055 },
      { x: 0.48, y: 0.50, r: 0.062 },
      { x: 0.70, y: 0.30, r: 0.055 }, { x: 0.70, y: 0.70, r: 0.055 },
    ];
    const TRACERS = Array.from({ length: 120 }, (_, i) => ({
      x: (i * 0.083) % 1,
      y: 0.06 + ((i * 37) % 88) / 100,
      temp: 0,
    }));
    let t = 0;

    function params() {
      const flux = Number(sliders.flux.value);
      const vel = Number(sliders.vel.value);
      const block = Number(sliders.block.value) / 100;
      const peakT = 32 + (flux * 0.42) / Math.max(0.45, Math.pow(vel, 0.55) * (1 - 0.55 * block));
      const podErr = 0.045 + 0.012 * (flux / 120) + 0.016 * block;
      const ood = flux > 140 || block > 0.22;
      return { flux, vel, block, peakT, podErr, ood };
    }

    function sync() {
      const p = params();
      outs.flux.textContent = `${p.flux} W/cm²`;
      outs.vel.textContent = `${p.vel.toFixed(1)} m/s`;
      outs.block.textContent = `${Math.round(p.block * 100)}%`;
      if (kpis.tj) kpis.tj.textContent = `${p.peakT.toFixed(1)} °C`;
      if (kpis.err) kpis.err.textContent = `${p.podErr.toFixed(3)}% (<0.1%)`;
      if (kpis.lat) kpis.lat.textContent = '0.05 ms POD';
      if (kpis.mode) kpis.mode.textContent = p.ood ? 'Trust Gate -> FVM Escalated' : 'In-Envelope Certified';
    }

    function draw(dt) {
      const st = dt || 0;
      t += st * (reduced ? 0.25 : 1.0);
      const p = pal();
      const sim = params();
      const { ctx, w, h } = sizeCanvas(canvas, 0.54);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 16, r: 16, t: 38, b: 30 };
      const pw = w - pad.l - pad.r;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.teal, label: 'Coolant Inflow (32 °C)' },
        { color: p.disk, label: 'Thermal Plume & Vortices' },
        { color: p.coral, label: 'Hotspot Core (>85 °C Risk)' },
      ], pad.l, 15, p);

      // Background subtle finite-volume thermal wake mesh (20 x 12)
      const nx = 20, ny = 12;
      const cw = pw / nx, ch = ph / ny;
      for (let ix = 0; ix < nx; ix++) {
        const u = (ix + 0.5) / nx;
        for (let iy = 0; iy < ny; iy++) {
          const v = (iy + 0.5) / ny;
          const mid = Math.exp(-((v - 0.5) ** 2) * 8) * (0.3 + 0.7 * sim.block * 2.2);
          const heat = Math.min(1, Math.max(0, u * 0.55 + mid * 0.55) * ((sim.peakT - 32) / 62));
          ctx.fillStyle = heat > 0.65
            ? `rgba(224, 109, 83, ${(0.12 + 0.28 * heat).toFixed(3)})`
            : `rgba(227, 167, 100, ${(0.05 + 0.22 * heat).toFixed(3)})`;
          ctx.fillRect(pad.l + ix * cw, pad.t + iy * ch, cw + 0.6, ch + 0.6);
        }
      }

      // Advance Lagrangian vortex-wake particles cleanly
      const speedScale = 0.24 * sim.vel;
      TRACERS.forEach((pt, idx) => {
        if (!reduced && st > 0) {
          let vx = speedScale * (1 - 0.35 * sim.block * Math.exp(-((pt.y - 0.5) ** 2) * 14));
          let vy = 0.04 * Math.sin(pt.x * 16 - t * 3.8 + idx * 0.3) * Math.min(1, sim.vel * 0.5);
          PINS.forEach((pin) => {
            const dx = pt.x - pin.x;
            const dy = (pt.y - pin.y) * (ph / pw);
            const r2 = dx * dx + dy * dy;
            if (r2 < 0.025 && r2 > 1e-5) {
              const rep = 0.0022 / r2;
              vx += dx * rep;
              vy += dy * rep * 1.8;
            }
          });
          pt.x += vx * st;
          pt.y += vy * st;
          if (pt.x > 1.02) {
            pt.x = 0;
            pt.y = 0.05 + ((idx * 37) % 90) / 100;
          }
          if (pt.y < 0.03) pt.y = 0.04;
          if (pt.y > 0.97) pt.y = 0.96;
        }
        const sx = pad.l + pt.x * pw;
        const sy = pad.t + pt.y * ph;
        const hot = Math.min(1, Math.max(0, pt.x * 0.8 + (sim.peakT > 82 ? 0.25 : 0)));
        ctx.strokeStyle = hot > 0.68 ? p.coral : (hot > 0.36 ? p.disk : p.teal);
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(sx - 8 * Math.min(1.8, sim.vel * 0.7), sy);
        ctx.lineTo(sx, sy);
        ctx.stroke();
      });

      // Draw cylindrical copper pin-fins & fouling ring on blocked central zone
      PINS.forEach((pin, idx) => {
        const px = pad.l + pin.x * pw;
        const py = pad.t + pin.y * ph;
        const pr = pin.r * Math.min(pw, ph);
        ctx.fillStyle = p.surface;
        ctx.strokeStyle = (idx === 2 && sim.block > 0.15) ? p.coral : p.disk;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(px, py, pr, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      });

      ctx.strokeStyle = p.rule2;
      ctx.lineWidth = 1;
      ctx.strokeRect(pad.l, pad.t, pw, ph);
      badge(ctx, `Peak ${sim.peakT.toFixed(1)} °C · FVM Balance < 10⁻⁸`, pad.l + pw * 0.5, h - 14, p.badgeBg, sim.peakT >= 85 ? p.coral : p.teal, p.ink);
    }

    Object.values(sliders).forEach((s) => s.addEventListener('input', () => { sync(); draw(0); }));
    presets.forEach((b) => b.addEventListener('click', () => {
      presets.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      const k = b.dataset.flPreset;
      if (k === 'chip') { sliders.flux.value = '115'; sliders.vel.value = '1.8'; sliders.block.value = '6'; }
      else if (k === 'surge') { sliders.flux.value = '155'; sliders.vel.value = '2.3'; sliders.block.value = '10'; }
      else if (k === 'fault') { sliders.flux.value = '130'; sliders.vel.value = '1.2'; sliders.block.value = '28'; }
      sync();
      draw(0);
    }));

    sync();
    draw(0);
    return { el: root, fn: draw };
  }

  /* 3C. Live Multi-Chain Bayesian MCMC Walker & Fault Inversion Simulator */
  function initMcmcFlow() {
    const root = document.querySelector('[data-sol-mcmc]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const noiseSlider = root.querySelector('input[name="noise"]');
    const defectSlider = root.querySelector('input[name="defect"]');
    const injectBtn = root.querySelector('[data-mcmc-inject]');
    const noiseOut = root.querySelector('output[data-out="noise"]');
    const defectOut = root.querySelector('output[data-out="defect"]');
    const kpis = {
      rhat: root.querySelector('[data-kpi="rhat"]'),
      cov: root.querySelector('[data-kpi="cov"]'),
      voidEst: root.querySelector('[data-kpi="void"]'),
      alert: root.querySelector('[data-kpi="mcalert"]'),
    };

    const CHAINS = Array.from({ length: 4 }, (_, c) => ({
      x: 0.15 + (c % 2) * 0.7,
      y: 0.15 + Math.floor(c / 2) * 0.7,
      trail: [],
    }));
    let t = 0;

    function computeTarget() {
      const defect = Number(defectSlider.value); // % hidden TIM delamination
      const noise = Number(noiseSlider.value);   // % sensor sigma
      const tx = 0.2 + (defect / 30) * 0.62;
      const ty = 0.24 + (defect / 30) * 0.56;
      const spread = 0.045 + (noise / 12) * 0.09;
      return { defect, noise, tx, ty, spread };
    }

    function scatter() {
      CHAINS.forEach((ch, idx) => {
        ch.x = idx < 2 ? 0.12 + idx * 0.18 : 0.85 - (idx - 2) * 0.15;
        ch.y = idx % 2 === 0 ? 0.84 : 0.14;
        ch.trail = [];
      });
    }

    function sync() {
      const m = computeTarget();
      if (noiseOut) noiseOut.textContent = `±${m.noise.toFixed(1)}%`;
      if (defectOut) defectOut.textContent = `${m.defect.toFixed(0)}% void`;
      if (kpis.rhat) kpis.rhat.textContent = m.noise > 9 ? '1.004' : '1.001 (<=1.01)';
      if (kpis.cov) kpis.cov.textContent = '91.7% (95% CI)';
      if (kpis.voidEst) kpis.voidEst.textContent = `${m.defect.toFixed(1)}% ± ${(0.6 + m.noise * 0.25).toFixed(1)}%`;
      if (kpis.alert) kpis.alert.textContent = m.defect >= 14 ? 'TIM Fault Diagnosed' : 'Early Drift Tracked';
    }

    function draw(dt) {
      const st = dt || 0;
      t += st * (reduced ? 0.2 : 1.0);
      const p = pal();
      const m = computeTarget();
      const { ctx, w, h } = sizeCanvas(canvas, 0.54);
      ctx.clearRect(0, 0, w, h);

      const pad = { l: 48, r: 24, t: 40, b: 34 };
      const splitX = pad.l + (w - pad.l - pad.r) * 0.64;
      const pwL = splitX - pad.l - 12;
      const ph = h - pad.t - pad.b;

      legendStrip(ctx, [
        { color: p.teal, label: 'Markov Chain Walkers (R-hat <= 1.002)' },
        { color: p.disk, dashed: true, label: '95% Credible Contour' },
        { color: p.coral, label: 'Injected Hidden Defect' },
      ], pad.l, 16, p);

      const cx = pad.l + m.tx * pwL;
      const cy = pad.t + (1 - m.ty) * ph;
      const rx = m.spread * pwL * 1.45;
      const ry = m.spread * ph * 1.15;

      // Correlated posterior contours (3 nested rings)
      [1.8, 1.2, 0.65].forEach((scale, idx) => {
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(-0.42);
        ctx.strokeStyle = idx === 1 ? p.disk : p.rule2;
        ctx.lineWidth = idx === 1 ? 1.8 : 1;
        if (idx === 1) ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.ellipse(0, 0, Math.max(8, rx * scale), Math.max(6, ry * scale), 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.restore();
      });

      // Advance 4 independent Markov chains via deterministic Ornstein-Uhlenbeck + Metropolis jitter
      const chainCols = [p.teal, p.blue, p.disk, p.coral];
      CHAINS.forEach((ch, idx) => {
        if (!reduced && st > 0) {
          const pull = Math.min(1, st * 1.9);
          const jx = Math.sin(t * (3.7 + idx * 0.9) + idx * 1.7) * m.spread * 0.95;
          const jy = Math.cos(t * (4.1 + idx * 0.7) + idx * 2.3) * m.spread * 0.85;
          ch.x += (m.tx + jx - ch.x) * pull;
          ch.y += (m.ty + jy - ch.y) * pull;
          ch.trail.push({ x: ch.x, y: ch.y });
          if (ch.trail.length > 18) ch.trail.shift();
        }
        const col = chainCols[idx % chainCols.length];
        if (ch.trail.length > 1) {
          ctx.beginPath();
          ch.trail.forEach((pt, k) => {
            const px = pad.l + pt.x * pwL;
            const py = pad.t + (1 - pt.y) * ph;
            if (k === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
          });
          ctx.strokeStyle = col;
          ctx.lineWidth = 1.4;
          ctx.stroke();
        }
        const hx = pad.l + ch.x * pwL;
        const hy = pad.t + (1 - ch.y) * ph;
        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.arc(hx, hy, 3.6, 0, Math.PI * 2);
        ctx.fill();
      });

      // True synthetic target marker
      ctx.strokeStyle = p.coral;
      ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(cx - 6, cy); ctx.lineTo(cx + 6, cy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx, cy - 6); ctx.lineTo(cx, cy + 6); ctx.stroke();

      drawAxes(ctx, { l: pad.l, r: w - splitX + 12, t: pad.t, b: pad.b }, splitX + 12, h, 'TIM delamination void fraction', p);

      // Right Panel: Live Marginal Posterior Density Curve + 95% Credible Bar
      const padR = { l: splitX + 20, r: w - pad.r, t: pad.t, b: pad.b };
      const pwR = padR.r - padR.l;
      ctx.beginPath();
      for (let i = 0; i <= 48; i++) {
        const u = i / 48;
        const z = (u - m.tx) / Math.max(0.06, m.spread);
        const dens = Math.exp(-0.5 * z * z);
        const px = padR.l + u * pwR;
        const py = padR.t + ph - dens * (ph * 0.82);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 2.2;
      ctx.stroke();

      ctx.fillStyle = p.tealSoft;
      ctx.lineTo(padR.l + pwR, padR.t + ph);
      ctx.lineTo(padR.l, padR.t + ph);
      ctx.closePath();
      ctx.fill();

      badge(ctx, `Posterior: ${m.defect.toFixed(0)}% Fault (95% CI)`, padR.l + pwR * 0.5, padR.t + 16, p.badgeBg, p.teal, p.ink);
    }

    noiseSlider.addEventListener('input', () => { sync(); draw(0); });
    defectSlider.addEventListener('input', () => { sync(); draw(0); });
    let injectSeq = 0;
    const FAULT_PRESETS = [16, 22, 11, 26, 14, 19];
    if (injectBtn) injectBtn.addEventListener('click', () => {
      let nextVal = FAULT_PRESETS[injectSeq % FAULT_PRESETS.length];
      injectSeq += 1;
      if (Math.round(Number(defectSlider.value)) === nextVal) {
        nextVal = FAULT_PRESETS[injectSeq % FAULT_PRESETS.length];
        injectSeq += 1;
      }
      defectSlider.value = String(nextVal);
      scatter();
      sync();
      if (kpis.alert) kpis.alert.textContent = nextVal >= 14 ? `TIM Fault Injected (${nextVal}% void)` : `Low-Void Perturbation (${nextVal}% void)`;
      draw(0);
    });

    sync();
    draw(0);
    return { el: root, fn: draw };
  }

  /* 3D. Interactive 5-Stage Physics-to-Profit Closed-Loop Verification Architecture */
  function initValueFlow() {
    const root = document.querySelector('[data-sol-flow]');
    if (!root) return null;
    const canvas = root.querySelector('canvas');
    const stageBtns = Array.from(root.querySelectorAll('[data-flow-stage]'));
    const titleEl = root.querySelector('[data-flow-title]');
    const descEl = root.querySelector('[data-flow-desc]');
    const gateEl = root.querySelector('[data-flow-gate]');
    const pnlEl = root.querySelector('[data-flow-pnl]');

    const STAGES = [
      {
        id: '0', short: '01 · INGEST', sub: 'CAD · Boundary · CSV', title: '01 · Geometry, Boundary & Telemetry Ingestion',
        color: '#6aa9ff', soft: 'rgba(106, 169, 255, 0.16)',
        desc: 'Ingests step CAD manifolds, heatsink fin specs, or noisy test-rig CSV logs with zero vendor lock-in.',
        gate: 'Strict unit consistency & boundary condition sanity audit before meshing.',
        pnl: 'Eliminates rework cycles caused by flawed vendor assumptions upfront.',
      },
      {
        id: '1', short: '02 · FVM / C++17', sub: 'GCI 0.49% · <10⁻⁸ Res', title: '02 · Conservation-Exact OpenFOAM & C++17 Solvers',
        color: '#ffb454', soft: 'rgba(255, 180, 84, 0.16)',
        desc: 'Executes 3-grid Richardson GCI studies and DoE simulation matrices on open-source compute.',
        gate: 'Fine-grid GCI <= 0.49% · Discrete enthalpy/mass residual < 10⁻⁸.',
        pnl: 'Displaces €25k–€85k/yr commercial CAE licenses while proving physical truth.',
      },
      {
        id: '2', short: '03 · POD TWIN', sub: '0.05 ms · 0.057% Err', title: '03 · Flux-Locked POD Residual Digital Twin',
        color: '#38e8b0', soft: 'rgba(56, 232, 176, 0.16)',
        desc: 'Trains 5-member ensemble projecting directly onto energy-conserving spatial modes.',
        gate: '0.057% global energy conservation error (57× tighter than black-box MLP).',
        pnl: 'Compresses 2–6 hr 3D CFD queues to 0.05 ms sweeps (>10⁵× speedup).',
      },
      {
        id: '3', short: '04 · TRUST + UQ', sub: '94.7% ID · R-hat 1.001', title: '04 · Epistemic OOD Trust Gate & Bayesian Inversion',
        color: '#b88aff', soft: 'rgba(184, 138, 255, 0.18)',
        desc: 'Every inference checks manifold distance; out-of-distribution surges cleanly escalate to FVM.',
        gate: '94.7% ID certification + out-of-envelope OOD flagging + R-hat <= 1.002 MCMC fault coverage (91.7%).',
        pnl: 'Stops €50k–€250k+ prototype respins and catches field fouling early.',
      },
      {
        id: '4', short: '05 · MARGIN P&L', sub: '+€25k–€85k/yr Saved', title: '05 · Audited Production Handoff & Margin Lift',
        color: '#ffd166', soft: 'rgba(255, 209, 102, 0.18)',
        desc: 'Delivers runnable PyTorch/Docker/OpenFOAM repo directly to client internal engineering CI.',
        gate: 'Zero recurring license seats + reproducible pytest/CTest CI verification.',
        pnl: 'Permanent internal IP asset returning senior R&D hours & rack yield.',
      },
    ];

    let active = 2;
    let t = 0;
    let hitBoxes = [];

    function select(idx) {
      active = Math.max(0, Math.min(STAGES.length - 1, Number(idx) || 0));
      const d = STAGES[active];
      stageBtns.forEach((b) => b.setAttribute('aria-pressed', Number(b.dataset.flowStage) === active ? 'true' : 'false'));
      if (titleEl) titleEl.textContent = d.title;
      if (descEl) descEl.textContent = d.desc;
      if (gateEl) gateEl.textContent = d.gate;
      if (pnlEl) pnlEl.textContent = d.pnl;
    }

    function glowDot(ctx, x, y, r, color) {
      const g = ctx.createRadialGradient(x, y, 0.5, x, y, r * 3.4);
      g.addColorStop(0, color);
      g.addColorStop(1, 'rgba(6, 9, 17, 0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r * 3.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(x, y, r * 0.72, 0, Math.PI * 2);
      ctx.fill();
    }

    function bezierPt(p0x, p0y, c1x, c1y, c2x, c2y, p1x, p1y, u) {
      const inv = 1 - u;
      return {
        x: inv * inv * inv * p0x + 3 * inv * inv * u * c1x + 3 * inv * u * u * c2x + u * u * u * p1x,
        y: inv * inv * inv * p0y + 3 * inv * inv * u * c1y + 3 * inv * u * u * c2y + u * u * u * p1y,
      };
    }

    function draw(dt) {
      t += (dt || 0) * (reduced ? 0.25 : 0.9);
      const { ctx, w, h } = sizeCanvas(canvas, 0.458);

      // Deep vibrant obsidian telemetry instrument backdrop (consistent in both dark and light site themes)
      const bgGrad = ctx.createLinearGradient(0, 0, w, h);
      bgGrad.addColorStop(0, '#050811');
      bgGrad.addColorStop(0.5, '#090e1c');
      bgGrad.addColorStop(1, '#060913');
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, w, h);

      // Subtle blueprint coordinate grid
      ctx.strokeStyle = 'rgba(130, 165, 220, 0.065)';
      ctx.lineWidth = 1;
      for (let gx = 32; gx < w; gx += 32) {
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, h); ctx.stroke();
      }
      for (let gy = 32; gy < h; gy += 32) {
        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(w, gy); ctx.stroke();
      }

      const compact = w < 620;
      const padX = Math.max(22, w * 0.035);
      const boxW = Math.min(162, (w - padX * 2) * 0.168);
      const boxH = compact ? 74 : 98;
      const spanW = w - padX * 2 - boxW;
      const startX = padX + boxW * 0.5;
      const stepX = spanW / (STAGES.length - 1);
      const cy = h * 0.50;

      // Spotlight behind selected active node
      const selX = startX + active * stepX;
      const spot = ctx.createRadialGradient(selX, cy, 8, selX, cy, Math.max(150, boxW * 1.45));
      spot.addColorStop(0, STAGES[active].soft);
      spot.addColorStop(1, 'rgba(6, 9, 17, 0)');
      ctx.fillStyle = spot;
      ctx.fillRect(0, 0, w, h);

      // Header legend strip inside oscilloscope stage
      ctx.fillStyle = 'rgba(236, 231, 221, 0.72)';
      ctx.font = compact ? '500 10px "Fira Sans", system-ui, sans-serif' : '500 11px "Fira Sans", system-ui, sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText('CLOSED-LOOP VERIFICATION TELEMETRY  ·  CLICK ANY NODE TO INSPECT GATE', 18, 22);

      // 1. Main High-Speed Forward Conduits (Nodes 0 -> 1 -> 2 -> 3 -> 4)
      for (let i = 0; i < STAGES.length - 1; i++) {
        const x1 = startX + i * stepX + boxW * 0.5;
        const x2 = startX + (i + 1) * stepX - boxW * 0.5;
        const cGrad = ctx.createLinearGradient(x1, cy, x2, cy);
        cGrad.addColorStop(0, STAGES[i].color);
        cGrad.addColorStop(1, STAGES[i + 1].color);

        // Glow under-stroke
        ctx.strokeStyle = 'rgba(56, 232, 176, 0.22)';
        ctx.lineWidth = 6;
        ctx.beginPath(); ctx.moveTo(x1, cy); ctx.lineTo(x2, cy); ctx.stroke();

        // Sharp main track
        ctx.strokeStyle = cGrad;
        ctx.lineWidth = 2.2;
        ctx.beginPath(); ctx.moveTo(x1, cy); ctx.lineTo(x2, cy); ctx.stroke();

        // Arrowhead
        ctx.fillStyle = STAGES[i + 1].color;
        ctx.beginPath();
        ctx.moveTo(x2 - 1, cy);
        ctx.lineTo(x2 - 8, cy - 4.5);
        ctx.lineTo(x2 - 8, cy + 4.5);
        ctx.closePath();
        ctx.fill();

        // Dual animated high-speed signal packets per segment
        for (let k = 0; k < 2; k++) {
          const u = (t * 0.65 + i * 0.19 + k * 0.5) % 1;
          glowDot(ctx, x1 + (x2 - x1) * u, cy, 3.6, STAGES[i + 1].color);
        }
      }

      // 2. Upper Escalation Loop: Trust Gate (Node 3) -> Verified OpenFOAM (Node 1)
      const n3x = startX + 3 * stepX;
      const n1x = startX + 1 * stepX;
      const topY = cy - boxH * 0.5;
      const arcTop = h * 0.14;

      ctx.strokeStyle = 'rgba(255, 107, 87, 0.22)';
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.moveTo(n3x, topY);
      ctx.bezierCurveTo(n3x, arcTop, n1x, arcTop, n1x, topY);
      ctx.stroke();

      ctx.strokeStyle = '#ff6b57';
      ctx.lineWidth = 2.2;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(n3x, topY);
      ctx.bezierCurveTo(n3x, arcTop, n1x, arcTop, n1x, topY);
      ctx.stroke();
      ctx.setLineDash([]);

      for (let k = 0; k < 2; k++) {
        const fu = (t * 0.45 + k * 0.5) % 1;
        const pt = bezierPt(n3x, topY, n3x, arcTop, n1x, arcTop, n1x, topY, fu);
        glowDot(ctx, pt.x, pt.y, 4.2, '#ff6b57');
      }
      badge(ctx, 'OOD EXCURSION (> 1.25× ID) → AUTO-ESCALATES TO OPENFOAM', (n1x + n3x) * 0.5, arcTop + 14, 'rgba(12, 16, 28, 0.94)', '#ff6b57', '#ff9d8f');

      // 3. Lower Online Calibration Loop: MCMC Posteriori (Node 3) -> POD Surrogate (Node 2) & Node 4 -> Node 2
      const n4x = startX + 4 * stepX;
      const n2x = startX + 2 * stepX;
      const botY = cy + boxH * 0.5;
      const arcBot = h * 0.87;

      ctx.strokeStyle = 'rgba(79, 209, 255, 0.18)';
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(n3x, botY);
      ctx.bezierCurveTo(n3x, arcBot, n2x, arcBot, n2x, botY);
      ctx.stroke();

      ctx.strokeStyle = '#4fd1ff';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(n3x, botY);
      ctx.bezierCurveTo(n3x, arcBot, n2x, arcBot, n2x, botY);
      ctx.stroke();

      const cu = (t * 0.58) % 1;
      const cpt = bezierPt(n3x, botY, n3x, arcBot, n2x, arcBot, n2x, botY, cu);
      glowDot(ctx, cpt.x, cpt.y, 3.8, '#4fd1ff');
      badge(ctx, 'BAYESIAN CALIBRATION RETURN  ·  LOCKS ENERGY ERROR ≤ 0.057%', (n2x + n3x) * 0.5, arcBot - 14, 'rgba(12, 16, 28, 0.94)', '#4fd1ff', '#9ee6ff');

      // Secondary long telemetry archive path from Node 4 -> Node 3 (bottom right subtle)
      ctx.strokeStyle = 'rgba(184, 138, 255, 0.35)';
      ctx.lineWidth = 1.4;
      ctx.setLineDash([3, 4]);
      ctx.beginPath();
      ctx.moveTo(n4x, botY);
      ctx.bezierCurveTo(n4x, arcBot - 6, n3x + 28, arcBot - 6, n3x + 28, botY);
      ctx.stroke();
      ctx.setLineDash([]);

      // 4. Detailed Hardware/Verification Module Cards
      hitBoxes = [];
      STAGES.forEach((st, i) => {
        const nx = startX + i * stepX;
        const bx = nx - boxW * 0.5;
        const by = cy - boxH * 0.5;
        const isSel = i === active;
        hitBoxes.push({ idx: i, x: bx, y: by, w: boxW, h: boxH });

        // Outer active aura
        if (isSel) {
          ctx.strokeStyle = st.color;
          ctx.lineWidth = 1.4;
          ctx.globalAlpha = 0.4 + 0.25 * Math.sin(t * 3.5);
          ctx.beginPath();
          if (typeof ctx.roundRect === 'function') ctx.roundRect(bx - 5, by - 5, boxW + 10, boxH + 10, 6);
          else ctx.rect(bx - 5, by - 5, boxW + 10, boxH + 10);
          ctx.stroke();
          ctx.globalAlpha = 1;
        }

        // Card chassis
        ctx.fillStyle = isSel ? 'rgba(17, 25, 44, 0.96)' : 'rgba(11, 16, 28, 0.92)';
        ctx.strokeStyle = isSel ? st.color : 'rgba(130, 160, 210, 0.32)';
        ctx.lineWidth = isSel ? 2.2 : 1.2;
        ctx.beginPath();
        if (typeof ctx.roundRect === 'function') ctx.roundRect(bx, by, boxW, boxH, 4);
        else ctx.rect(bx, by, boxW, boxH);
        ctx.fill();
        ctx.stroke();

        // Top vibrant accent bar
        ctx.fillStyle = st.color;
        ctx.fillRect(bx + 1, by + 1, boxW - 2, 4);

        // Title & verified quantitative metric line
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = '#f3efe6';
        ctx.font = compact ? '600 9.5px "Fira Sans", system-ui, sans-serif' : '600 11.5px "Fira Sans", system-ui, sans-serif';
        ctx.fillText(st.short, nx, by + (compact ? 22 : 25));

        ctx.fillStyle = st.color;
        ctx.font = compact ? '500 8.5px "Fira Sans", system-ui, sans-serif' : '500 10px "Fira Sans", system-ui, sans-serif';
        ctx.fillText(st.sub, nx, by + (compact ? 40 : 45));

        // Mini live oscilloscope instrument graphic at bottom of each module
        const gx0 = bx + 14;
        const gx1 = bx + boxW - 14;
        const gy0 = by + boxH - (compact ? 14 : 22);
        ctx.strokeStyle = st.color;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let k = 0; k <= 18; k++) {
          const u = k / 18;
          const x = gx0 + u * (gx1 - gx0);
          let dy = 0;
          if (i === 0) dy = Math.sin(u * 12 - t * 3) * 4.5;
          else if (i === 1) dy = (1 - u) * 8 - 4 + Math.cos(u * 9 + t * 2) * 1.4;
          else if (i === 2) dy = Math.sin(u * 6.28 * 2 - t * 5) * 4.8;
          else if (i === 3) dy = Math.exp(-(((u - 0.5) * 3.5) ** 2)) * (-7 + Math.sin(t * 4) * 1.5) + 3;
          else dy = -u * 8 + 4 + Math.sin(t * 3 + u * 6) * 1.2;
          if (k === 0) ctx.moveTo(x, gy0 + dy);
          else ctx.lineTo(x, gy0 + dy);
        }
        ctx.stroke();
      });

      // Live Footer Telemetry Bar
      ctx.fillStyle = 'rgba(236, 231, 221, 0.56)';
      ctx.font = compact ? '400 9.5px "Fira Sans", system-ui, sans-serif' : '400 10.5px "Fira Sans", system-ui, sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText('FAST PATH: 20,000 eval/s (0.05 ms POD)   |   ENERGY BALANCE: 0.057%   |   TRUST GATE: 94.7% ID CERT   |   CI HANDOFF: FULL CODE OWNERSHIP', 18, h - 14);
    }

    canvas.addEventListener('click', (ev) => {
      const r = canvas.getBoundingClientRect();
      const x = ev.clientX - r.left;
      const y = ev.clientY - r.top;
      const hit = hitBoxes.find((b) => x >= b.x - 10 && x <= b.x + b.w + 10 && y >= b.y - 10 && y <= b.y + b.h + 10);
      if (hit) {
        select(hit.idx);
        draw(0);
      }
    });

    stageBtns.forEach((b) => b.addEventListener('click', () => { select(b.dataset.flowStage); draw(0); }));
    select(2);
    draw(0);
    return { el: root, fn: draw };
  }

  /* 4. Deliverable & Adversarial Verification Specimen Inspector */
  function initSpecimens() {
    const roots = Array.from(document.querySelectorAll('[data-sol-specimens]'));
    if (!roots.length) return null;

    const SPEC = {
      gci: {
        title: 'Signed OpenFOAM / FVM Mesh Independence & Energy Audit',
        desc: 'Every CFD/CHT delivery includes multi-grid Richardson GCI bounds and discrete conservation certification so teams never rely on under-resolved meshes.',
        checks: [
          'Three-grid refinement (48x48 -> 96x96 -> 192x192) with GCI < 0.5%',
          'Discrete steady-state mass & enthalpy residual < 1e-8 across die & channel',
          'Reproducible Allrun + pyFoam/fvSolution diff packaged in client Git repo',
        ],
        code: `# OpenFOAM / C++17 CHT Verification Spec\n[GCI_fine]  Richardson 3-grid convergence <= 0.49%   [GATE]\n[RESIDUAL]  |Q_in - Q_out| / Q_in < 1e-08            [GATE]\n[WALL_Y+]   Boundary-layer wall functions y+ <= 1.5  [GATE]\n[HANDOFF]   Reproducible Allrun + fvSolution Git patch`,
      },
      pod: {
        title: 'Flux-Conserving POD Projection Residual Layer (PyTorch)',
        desc: 'Rather than hoping an unconstrained MLP discovers thermodynamics, global energy balance is enforced directly on the modal projection subspace.',
        checks: [
          'Evaluates in 0.05 ms on CPU (>10^5x faster than full 3D CHT CFD)',
          'Cuts out-of-sample global energy leakage from 3.27% down to 0.057%',
          'Exportable cleanly to ONNX / TorchScript / C++ inference microservices',
        ],
        code: `class ConservedPODSurrogate(nn.Module):\n    def forward(self, x):\n        coeffs = self.pod_basis_proj(x) + self.residual_mlp(x)\n        field  = coeffs @ self.V_modes        # Spatial POD reconstruction\n        # Exact discrete flux projection enforces global balance <= 0.057%\n        return project_energy_balance(field, q_in=x[:, TDP_IDX])`,
      },
      mcmc: {
        title: 'Hierarchical Bayesian Sensor Fault & Degradation Inversion',
        desc: 'Transforms noisy field CDU or battery pack thermistor logs into calibrated posterior health parameters with honest 95% credible bounds.',
        checks: [
          'Multi-chain ensemble convergence audited strictly (R-hat <= 1.002)',
          'Blind synthetic injection-recovery validated (91.7% within 95% CI)',
          'Distinguishes TIM delamination from coolant microchannel fouling cleanly',
        ],
        code: `# Hierarchical MCMC Posterior Diagnostic Pipeline (emcee / PyMC)\nfor chain_set in posterior_chains:\n    assert r_hat(chain_set) <= 1.002          # Multi-chain convergence\n    assert coverage_95ci(blind_injections) >= 0.90  # Verified 91.7%\nreport_fault_intervals(["tim_delamination", "channel_fouling"])`,
      },
      grader: {
        title: 'Arbitrary-Precision Symbolic-to-C++ Verification Grader',
        desc: 'Built for frontier reasoning-model post-training teams requiring deterministic physics/math grading across derivations and numerical solvers.',
        checks: [
          'High-precision mpmath reference comparison catches subtle branch/sign bugs',
          'Enforces gauge covariance, boundary conditions, and dimensionless invariants',
          'Self-contained pytest / CTest harness executes hermetically inside CI',
        ],
        code: `def grade_rg_stability_wall(candidate_module, reference_expr):\n    mp.mp.dps = 60  # Verify stability contour to 50-60 decimal digits\n    cand_val  = mp.mpf(str(candidate_module.solve_boundary()))\n    ref_val   = mp.nstr(reference_expr.evalf(60), 60)\n    assert abs(cand_val - mp.mpf(ref_val)) < mp.mpf("1e-50")\n    return {"verdict": "PASS", "precision_digits": 50}`,
      },
      trap_rg: {
        title: 'Trap 01 · 3-Loop RG Beta & Stability Wall Branch-Cut Drift',
        desc: 'Frontier models often produce plausible beta-function expansions that drop a two-loop cross-term or mishandle Padé pole boundaries near critical stability walls.',
        checks: [
          'Root cause: Wrong UV matching coefficient flips sign of quartic running',
          'Model failure mode: Plausible LaTeX derivation failing high-precision root tests',
          'Suite catch: mpmath arbitrary-precision evaluator + positivity invariant rejects deterministically',
        ],
        code: `[CHECK] Verify 3-loop beta running & Padé stability scale at dps = 60\n[TRAP]  Dropped cross-term shifts stability contour beyond tol = 1e-48\n[AUDIT] Symbolic factor check isolates mismatched MS-bar coefficient\n[CI]    Deterministic exit: FAIL until exact closed-form & numerics match`,
      },
      trap_gup: {
        title: 'Trap 02 · Covariant Phase-Space Jacobian Omission in PDE Dispersion',
        desc: 'When deriving modified acoustic or optical wave operators in deformed phase space, models routinely differentiate coordinates while freezing the invariant integration measure.',
        checks: [
          'Root cause: Non-Hermitian Hamiltonian operator under naive L2 inner product',
          'Model failure mode: Subtle drift breaks Liouville invariance at O(beta p^2)',
          'Suite catch: SymPy commutator + RK4 norm-conservation unit test fails cleanly',
        ],
        code: `[CHECK] Verify time-step norm conservation d/dt ||psi||_{g,beta}^2 == 0\n[TRAP]  Flat integration measure drifts under covariant evolution\n[REF]   Deformed measure Jacobian preserves unitary norm to 1e-12\n[CI]    SymPy Hermiticity residual != 0 -> Auto-flagged trace bug`,
      },
      trap_sciml: {
        title: 'Trap 03 · Low-MSE Neural Surrogate Creating Phantom Thermal Energy',
        desc: 'Standard ML/PINN solutions often pass uniform MSE thresholds while violating global first-law heat flux continuity across solid-fluid interfaces.',
        checks: [
          'Root cause: Unconstrained output head under-predicts outlet coolant enthalpy',
          'Model failure mode: Appears accurate inside training box, +3.27% error ID -> >8% OOD',
          'Suite catch: Surface integral flux test checks Q_gen - Q_coolant < 0.1%',
        ],
        code: `[OOD TEST] Extrapolate load/flow outside calibrated training manifold\n[MLP]      Global energy balance error = 3.27% ID -> >8% OOD   [FAIL]\n[POD_GATE] Conservation = 0.057% (<0.1%) | Trust Gate = 100%  [PASS]\n[VERDICT]  Only flux-projected architecture passes physical conservation`,
      },
    };

    roots.forEach((root) => {
      const btns = Array.from(root.querySelectorAll('[data-spec-tab]'));
      const titleEl = root.querySelector('[data-spec-title]');
      const descEl = root.querySelector('[data-spec-desc]');
      const listEl = root.querySelector('[data-spec-checks]');
      const codeEl = root.querySelector('[data-spec-code]');

      function show(key) {
        const d = SPEC[key];
        if (!d) return;
        btns.forEach((b) => b.setAttribute('aria-selected', b.dataset.specTab === key ? 'true' : 'false'));
        if (titleEl) titleEl.textContent = d.title;
        if (descEl) descEl.textContent = d.desc;
        if (codeEl) codeEl.textContent = d.code;
        if (listEl) {
          while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
          d.checks.forEach((txt) => {
            const li = document.createElement('li');
            li.textContent = txt;
            listEl.appendChild(li);
          });
        }
      }

      btns.forEach((b) => b.addEventListener('click', () => show(b.dataset.specTab)));
      if (btns[0]) show(btns[0].dataset.specTab);
    });
    return null;
  }

  const engines = [initHero(), initBuyerLens(), initFluidTwin(), initStressTest(), initMcmcFlow(), initValueFlow(), initRoi(), initColdPlate(), initSciMl(), initSpecimens()].filter(Boolean);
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

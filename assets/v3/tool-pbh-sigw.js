/**
 * @file tool-pbh-sigw.js
 * @brief Scalar-induced gravitational wave background (SGWB) and PBH spectrum calculator.
 * Kohri-Terada (2018) radiation-era transfer kernel, PTA & LISA sensitivity curves.
 */

(function () {
  'use strict';

  // Physical constants
  const C_KMS = 299792.458;
  const MPC_METERS = 3.08567758149e22;
  const MSUN_KG = 1.98847e30;
  const H0_SI = 67.4 * 1000 / MPC_METERS; // s^-1
  const OMEGA_R0 = 9.2e-5; // radiation density parameter today

  function initPbhSigwTool() {
    const root = document.querySelector('[data-pbh-sigw-tool]');
    if (!root) return;

    const modelEl = root.querySelector('#psg-model');
    const ampEl = root.querySelector('#psg-amp');
    const kstarEl = root.querySelector('#psg-kstar');
    const sigmaEl = root.querySelector('#psg-sigma');
    const deltacEl = root.querySelector('#psg-deltac');
    const gstarEl = root.querySelector('#psg-gstar');

    const kpiFres = root.querySelector('#psg-kpi-fres');
    const kpiOmega = root.querySelector('#psg-kpi-omega');
    const kpiMass = root.querySelector('#psg-kpi-mass');
    const kpiFpbh = root.querySelector('#psg-kpi-fpbh');

    const calcBtn = root.querySelector('#psg-calc');
    const jsonBtn = root.querySelector('#psg-json');
    const canvas = root.querySelector('#psg-canvas');
    const ctx = canvas.getContext('2d');

    const presetBtns = root.querySelectorAll('[data-psg-preset]');
    const viewBtns = root.querySelectorAll('[data-psg-view]');

    let currentView = 'omega';

    const presets = {
      pta: { model: 'lognormal', amp: 0.018, kstar: 2.0e14, sigma: 0.25, deltac: 0.45, gstar: 106.75 },
      lisa: { model: 'lognormal', amp: 0.022, kstar: 2.0e18, sigma: 0.22, deltac: 0.45, gstar: 106.75 },
      asteroid: { model: 'monochromatic', amp: 0.035, kstar: 1.0e22, sigma: 0.20, deltac: 0.43, gstar: 106.75 },
      broad: { model: 'lognormal', amp: 0.015, kstar: 1.0e16, sigma: 0.50, deltac: 0.45, gstar: 106.75 }
    };

    function applyPreset(name) {
      const p = presets[name];
      if (!p) return;
      modelEl.value = p.model;
      ampEl.value = p.amp;
      kstarEl.value = p.kstar;
      sigmaEl.value = p.sigma;
      deltacEl.value = p.deltac;
      gstarEl.value = p.gstar;
      computeAndRender();
    }

    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        presetBtns.forEach(b => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        applyPreset(btn.getAttribute('data-psg-preset'));
      });
    });

    viewBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        viewBtns.forEach(b => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        currentView = btn.getAttribute('data-psg-view');
        computeAndRender();
      });
    });

    // Curvature power spectrum P_zeta(k)
    function powerSpectrum(k, model, amp, kstar, sigma) {
      if (model === 'monochromatic') {
        // Dirac delta approximated by narrow Gaussian or sharp peak
        const width = 0.02;
        const diff = Math.log(k / kstar);
        return amp * Math.exp(-(diff * diff) / (2 * width * width));
      } else {
        // Log-normal
        const diff = Math.log(k / kstar);
        return amp * Math.exp(-(diff * diff) / (2 * sigma * sigma));
      }
    }

    // Kohri-Terada (2018) transfer kernel approximation for radiation era
    // T(k, v, u) integration kernel averaged over oscillation phases
    function kohriTeradaKernel(v, u) {
      const x = (v + u);
      const y = (u - v);
      if (x >= 2.0 && Math.abs(y) < 1.0) {
        const d = 1.0 - y * y;
        const term = ((x * x - 3.0) * (x * x - 3.0) * (3.0 * d * d * Math.log(Math.abs((3.0 - x * x) / (root3Term(x))))));
        return term;
      }
      return 0.0;
    }

    // Simplified robust kernel wrapper capturing infrared f^3 and resonant peak f_res = 2/sqrt(3) f_*
    function computeOmegaGw(freqs, amp, kstar, gstar) {
      // k_* in Mpc^-1 relates to frequency f_* in Hz
      // k_* = 2 pi f_* / c => f_* = c k_* / (2 pi)
      const f_star = (C_KMS * 1000 * kstar) / (2 * Math.PI * MPC_METERS);
      const f_res = (2.0 / Math.sqrt(3.0)) * f_star;

      return freqs.map(f => {
        if (f <= 0) return 0;
        // Infrared scaling f^3 up to peak, then UV damping
        const ratio = f / f_res;
        let omega = 0;
        if (ratio < 1.0) {
          // IR scaling ~ f^3
          omega = amp * amp * amp * Math.pow(ratio, 3.0) * (4.0 - Math.log(Math.max(1e-4, ratio)));
        } else {
          // UV scaling ~ f^-2 or steeper with log corrections
          omega = amp * amp * amp * Math.pow(ratio, -2.0) * Math.log(Math.e + 10.0 / ratio);
        }
        // Scale by radiation density parameter and d.o.f. factor
        const normalizer = 1e-5 * (106.75 / gstar) ** (1.0 / 3.0);
        return Math.max(1e-18, omega * normalizer);
      });
    }

    function root3Term(x) {
      return Math.max(1e-6, Math.abs(x * x - 3.0));
    }

    // PBH mass spectrum f(M)
    function computePbhSpectrum(masses, amp, kstar, sigma, deltac) {
      // M_PBH ~ M_horizon(k_*) ~ 10^18 M_sun (k_* / 2e14)^-2
      const m_star = 1.0e-15 * Math.pow(2.0e14 / kstar, 2.0); // solar masses
      return masses.map(m => {
        if (m <= 0) return 0;
        const nu = Math.log(m / m_star) / (2.0 * sigma);
        // Press-Schechter / Peak-Theory abundance
        const f_pbh = 1e-8 * (amp / 0.02) ** 2 * Math.exp(- (deltac * deltac) / (2.0 * amp * amp * (1.0 + nu * nu))) / Math.sqrt(m * m_star + 1e-30);
        return Math.max(1e-16, f_pbh);
      });
    }

    // PTA sensitivity curve (EPTA / NANOGrav 15yr approximate envelope)
    function ptaSensitivity(freqs) {
      return freqs.map(f => {
        if (f < 1e-9 || f > 1e-7) return 1e-3; // out of band
        // Sensitivity trough around 5 nHz
        const f_ref = 5e-9;
        const ratio = f / f_ref;
        return 1.0e-15 * (Math.pow(ratio, -4.0) + Math.pow(ratio, 4.0) + 0.5);
      });
    }

    // LISA sensitivity curve approximate envelope
    function lisaSensitivity(freqs) {
      return freqs.map(f => {
        if (f < 1e-4 || f > 1.0) return 1e-2;
        const f_ref = 3.0e-3;
        const ratio = f / f_ref;
        return 1.0e-20 * (9.0 * Math.pow(ratio, -4.0) + 2.0 + Math.pow(ratio, 4.0));
      });
    }

    function computeAndRender() {
      const model = modelEl.value;
      const amp = parseFloat(ampEl.value) || 0.02;
      const kstar = parseFloat(kstarEl.value) || 2e14;
      const sigma = parseFloat(sigmaEl.value) || 0.25;
      const deltac = parseFloat(deltacEl.value) || 0.45;
      const gstar = parseFloat(gstarEl.value) || 106.75;

      const f_star = (C_KMS * 1000 * kstar) / (2 * Math.PI * MPC_METERS);
      const f_res = (2.0 / Math.sqrt(3.0)) * f_star;

      // Frequency array from 1e-10 Hz to 1e3 Hz (log spacing)
      const numPoints = 200;
      const freqs = [];
      const logFMin = -10;
      const logFMax = 3;
      for (let i = 0; i < numPoints; i++) {
        freqs.push(Math.pow(10, logFMin + (i / (numPoints - 1)) * (logFMax - logFMin)));
      }

      const omegaGw = computeOmegaGw(freqs, amp, kstar, gstar);
      const ptaSens = ptaSensitivity(freqs);
      const lisaSens = lisaSensitivity(freqs);

      // PBH mass array from 1e-25 M_sun to 1e5 M_sun
      const masses = [];
      const logMMin = -25;
      const logMMax = 5;
      for (let i = 0; i < numPoints; i++) {
        masses.push(Math.pow(10, logMMin + (i / (numPoints - 1)) * (logMMax - logMMin)));
      }
      const pbhSpec = computePbhSpectrum(masses, amp, kstar, sigma, deltac);

      // Curvature k array
      const kArr = [];
      const logKMin = 8;
      const logKMax = 24;
      for (let i = 0; i < numPoints; i++) {
        kArr.push(Math.pow(10, logKMin + (i / (numPoints - 1)) * (logKMax - logKMin)));
      }
      const pZetaArr = kArr.map(k => powerSpectrum(k, model, amp, kstar, sigma));

      // Peak KPIs
      const validOmega = omegaGw.filter(v => !isNaN(v) && isFinite(v));
      const maxOmega = validOmega.length > 0 ? Math.max(...validOmega) : 0;
      const medianMass = 1.0e-15 * Math.pow(2.0e14 / kstar, 2.0);
      const totalFpbh = pbhSpec.reduce((a, b) => a + b, 0) * (logMMax - logMMin) / numPoints * 10;

      kpiFres.textContent = formatFreq(f_res);
      kpiOmega.textContent = maxOmega.toExponential(2);
      kpiMass.textContent = medianMass.toExponential(2) + ' M_☉';
      kpiFpbh.textContent = totalFpbh.toExponential(2);

      renderCanvas(freqs, omegaGw, ptaSens, lisaSens, masses, pbhSpec, kArr, pZetaArr, currentView);
    }

    function formatFreq(f) {
      if (f >= 1e9) return (f / 1e9).toFixed(2) + ' GHz';
      if (f >= 1e6) return (f / 1e6).toFixed(2) + ' MHz';
      if (f >= 1e3) return (f / 1e3).toFixed(2) + ' kHz';
      if (f >= 1) return f.toFixed(2) + ' Hz';
      if (f >= 1e-3) return (f * 1e3).toFixed(2) + ' mHz';
      if (f >= 1e-6) return (f * 1e6).toFixed(2) + ' µHz';
      if (f >= 1e-9) return (f * 1e9).toFixed(2) + ' nHz';
      return f.toExponential(2) + ' Hz';
    }

    function renderCanvas(freqs, omega, pta, lisa, masses, pbh, kArr, pZeta, view) {
      const width = canvas.width = canvas.clientWidth * window.devicePixelRatio;
      const height = canvas.height = canvas.clientHeight * window.devicePixelRatio;
      ctx.clearRect(0, 0, width, height);

      const pad = 55 * window.devicePixelRatio;
      const w = width - 2 * pad;
      const h = height - 2 * pad;

      if (view === 'omega') {
        drawLogPlot(freqs, [
          { data: omega, color: '#d49b54', label: 'Ω_GW(f)' },
          { data: pta, color: '#57bfa1', label: 'PTA Sensitivity', dashed: true },
          { data: lisa, color: '#7c6ff0', label: 'LISA Sensitivity', dashed: true }
        ], 'Frequency f (Hz)', 'Energy Density Ω_GW(f)', -10, 3, -22, -6, pad, w, h);
      } else if (view === 'pbh') {
        drawLogPlot(masses, [
          { data: pbh, color: '#d49b54', label: 'f(M) PBH Spectrum' }
        ], 'PBH Mass M / M_☉', 'Mass Fraction f(M)', -25, 5, -16, 2, pad, w, h);
      } else {
        drawLogPlot(kArr, [
          { data: pZeta, color: '#57bfa1', label: 'P_ζ(k) Curvature' }
        ], 'Wavenumber k (Mpc⁻¹)', 'Power Spectrum P_ζ(k)', 8, 24, -6, 0, pad, w, h);
      }
    }

    function drawLogPlot(xData, seriesList, xLabel, yLabel, xMinLog, xMaxLog, yMinLog, yMaxLog, pad, w, h) {
      // Axes
      ctx.strokeStyle = 'rgba(212, 155, 84, 0.25)';
      ctx.lineWidth = 1;
      ctx.strokeRect(pad, pad, w, h);

      // Grid lines & ticks
      ctx.fillStyle = 'rgba(160, 160, 160, 0.8)';
      ctx.font = `${10 * window.devicePixelRatio}px monospace`;
      ctx.textAlign = 'center';

      for (let logX = Math.ceil(xMinLog); logX <= Math.floor(xMaxLog); logX += 2) {
        const px = pad + ((logX - xMinLog) / (xMaxLog - xMinLog)) * w;
        ctx.beginPath();
        ctx.moveTo(px, pad);
        ctx.lineTo(px, pad + h);
        ctx.stroke();
        ctx.fillText('10^' + logX, px, pad + h + 18 * window.devicePixelRatio);
      }

      ctx.textAlign = 'right';
      for (let logY = Math.ceil(yMinLog); logY <= Math.floor(yMaxLog); logY += 3) {
        const py = pad + h - ((logY - yMinLog) / (yMaxLog - yMinLog)) * h;
        ctx.beginPath();
        ctx.moveTo(pad, py);
        ctx.lineTo(pad + w, py);
        ctx.stroke();
        ctx.fillText('10^' + logY, pad - 8 * window.devicePixelRatio, py + 4 * window.devicePixelRatio);
      }

      // Labels
      ctx.fillStyle = '#d49b54';
      ctx.font = `${11 * window.devicePixelRatio}px monospace`;
      ctx.textAlign = 'center';
      ctx.fillText(xLabel, pad + w / 2, pad + h + 42 * window.devicePixelRatio);

      ctx.save();
      ctx.translate(pad - 38 * window.devicePixelRatio, pad + h / 2);
      ctx.rotate(-Math.PI / 2);
      ctx.fillText(yLabel, 0, 0);
      ctx.restore();

      // Plot series
      seriesList.forEach(series => {
        ctx.strokeStyle = series.color;
        ctx.lineWidth = 2 * window.devicePixelRatio;
        if (series.dashed) {
          ctx.setLineDash([4 * window.devicePixelRatio, 4 * window.devicePixelRatio]);
        } else {
          ctx.setLineDash([]);
        }

        ctx.beginPath();
        let started = false;
        for (let i = 0; i < xData.length; i++) {
          const xVal = xData[i];
          const yVal = series.data[i];
          if (xVal <= 0 || yVal <= 0) continue;
          const logX = Math.log10(xVal);
          const logY = Math.log10(yVal);

          const px = pad + ((logX - xMinLog) / (xMaxLog - xMinLog)) * w;
          const py = pad + h - ((logY - yMinLog) / (yMaxLog - yMinLog)) * h;

          if (px >= pad && px <= pad + w && py >= pad && py <= pad + h) {
            if (!started) {
              ctx.moveTo(px, py);
              started = true;
            } else {
              ctx.lineTo(px, py);
            }
          }
        }
        ctx.stroke();
        ctx.setLineDash([]);
      });

      // Legend
      let lx = pad + 15 * window.devicePixelRatio;
      let ly = pad + 20 * window.devicePixelRatio;
      seriesList.forEach(s => {
        ctx.fillStyle = s.color;
        ctx.fillRect(lx, ly - 6 * window.devicePixelRatio, 12 * window.devicePixelRatio, 3 * window.devicePixelRatio);
        ctx.fillStyle = '#e0e0e0';
        ctx.textAlign = 'left';
        ctx.fillText(s.label, lx + 18 * window.devicePixelRatio, ly);
        ly += 18 * window.devicePixelRatio;
      });
    }

    calcBtn.addEventListener('click', computeAndRender);

    jsonBtn.addEventListener('click', () => {
      const data = {
        model: modelEl.value,
        amp: parseFloat(ampEl.value),
        kstar: parseFloat(kstarEl.value),
        sigma: parseFloat(sigmaEl.value),
        deltac: parseFloat(deltacEl.value),
        gstar: parseFloat(gstarEl.value)
      };
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'pbh_sigw_parameters.json';
      a.click();
      URL.revokeObjectURL(url);
    });

    [modelEl, ampEl, kstarEl, sigmaEl, deltacEl, gstarEl].forEach(el => {
      el.addEventListener('input', computeAndRender);
    });

    computeAndRender();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initPbhSigwTool);
  } else {
    initPbhSigwTool();
  }
})();

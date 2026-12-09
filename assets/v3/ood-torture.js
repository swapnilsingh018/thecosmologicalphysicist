/* Live "Black-Box AI vs. Physics-Constrained AI" OOD Torture Test.
   Anchored directly to Swapnil Kumar Singh's thermal-twin & PC-UFNO benchmark metrics:
   ID (<= 2.4 kW): Black-box MLP 3.27% energy leak vs Conserved FVM+POD 0.057%.
   OOD (> 2.4 kW / starved flow): Black-box diverges (> 7.58% - 14%+) with unphysical
   hot-spot hallucinations while Conserved POD stays at 0.062% & trips fail-closed Trust Gate. */
(() => {
  'use strict';

  document.querySelectorAll('[data-ood-torture]').forEach(root => {
    const slider = root.querySelector('[data-ood-stress]');
    const stressOut = root.querySelector('[data-ood-stress-out]');
    const rampBtn = root.querySelector('[data-ood-ramp]');
    const cBlack = root.querySelector('[data-ood-canvas="blackbox"]');
    const cPhys = root.querySelector('[data-ood-canvas="physics"]');

    const bbPill = root.querySelector('[data-ood-pill="blackbox"]');
    const phPill = root.querySelector('[data-ood-pill="physics"]');
    const bbLeakVal = root.querySelector('[data-ood-leak="blackbox"]');
    const phLeakVal = root.querySelector('[data-ood-leak="physics"]');
    const bbBar = root.querySelector('[data-ood-bar="blackbox"]');
    const phBar = root.querySelector('[data-ood-bar="physics"]');
    const bbRmse = root.querySelector('[data-ood-rmse="blackbox"]');
    const phRmse = root.querySelector('[data-ood-rmse="physics"]');
    const narrative = root.querySelector('[data-ood-narrative]');

    let stress = parseFloat(slider?.value || '0.35'); // 0 = 1.6 kW ID, 0.55 = 2.4 kW edge, 1.0 = 3.0 kW severe OOD
    let ramping = false;
    let t = 0;

    function thermalRGB(v) {
      const x = Math.max(0, Math.min(1, v));
      const stops = [
        [0.0, [14, 16, 26]],
        [0.3, [86, 30, 26]],
        [0.6, [186, 80, 34]],
        [0.85, [232, 174, 102]],
        [1.0, [255, 242, 214]]
      ];
      for (let i = 0; i < stops.length - 1; i++) {
        const [a, ca] = stops[i], [b, cb] = stops[i + 1];
        if (x <= b) {
          const u = (x - a) / (b - a);
          return [
            Math.round(ca[0] + u * (cb[0] - ca[0])),
            Math.round(ca[1] + u * (cb[1] - ca[1])),
            Math.round(ca[2] + u * (cb[2] - ca[2]))
          ];
        }
      }
      return [255, 242, 214];
    }

    function drawField(canvas, isBlackBox) {
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      const W = canvas.width, H = canvas.height;
      const gx = 36, gy = 22;
      const cw = W / gx, ch = H / gy;
      const ood = Math.max(0, (stress - 0.52) / 0.48); // 0 in-distribution -> 1 severe OOD

      for (let j = 0; j < gy; j++) {
        const y = (j + 0.5) / gy;
        for (let i = 0; i < gx; i++) {
          const x = (i + 0.5) / gx;
          // True dual-die thermal field
          const d1 = Math.exp(-(((x - 0.30) ** 2) / 0.018 + ((y - 0.50) ** 2) / 0.055));
          const d2 = Math.exp(-(((x - 0.70) ** 2) / 0.018 + ((y - 0.50) ** 2) / 0.055));
          let temp = 0.14 + (0.48 + 0.42 * stress) * (0.95 * d1 + 1.05 * d2) + 0.10 * Math.abs(x - 0.5);

          if (isBlackBox && ood > 0.01) {
            // Unconstrained MLP hallucinates non-conservative oscillations & inverted cold pockets outside training box
            const halluc = ood * (
              0.38 * Math.sin(x * 19 + t * 2.2) * Math.cos(y * 13 - t * 1.4) +
              0.32 * Math.exp(-(((x - 0.52) ** 2 + (y - 0.22) ** 2) / 0.015)) -
              0.36 * Math.exp(-(((x - 0.72) ** 2 + (y - 0.55) ** 2) / 0.02))
            );
            temp += halluc;
          }
          const [r, g, b] = thermalRGB(temp);
          ctx.fillStyle = `rgb(${r},${g},${b})`;
          ctx.fillRect(Math.floor(i * cw), Math.floor(j * ch), Math.ceil(cw) + 1, Math.ceil(ch) + 1);
        }
      }

      // Overlay die outlines & live centerline profile oscilloscope trace
      ctx.strokeStyle = 'rgba(255,255,255,0.58)';
      ctx.lineWidth = 1.2;
      ctx.strokeRect(W * 0.19, H * 0.14, W * 0.22, H * 0.44);
      ctx.strokeRect(W * 0.59, H * 0.14, W * 0.22, H * 0.44);

      // Live centerline trace band along bottom 32% comparing Ground Truth FVM (dashed) vs Model
      const bandTop = H * 0.66, bandBot = H - 24;
      ctx.fillStyle = 'rgba(3, 4, 8, 0.76)';
      ctx.fillRect(0, bandTop - 4, W, H - bandTop + 4);
      ctx.strokeStyle = 'rgba(236, 231, 221, 0.52)';
      ctx.setLineDash([4, 4]);
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      for (let i = 0; i <= 60; i++) {
        const u = i / 60;
        const d1 = Math.exp(-(((u - 0.30) ** 2) / 0.014));
        const d2 = Math.exp(-(((u - 0.70) ** 2) / 0.014));
        const gt = 0.15 + (0.42 + 0.35 * stress) * (0.95 * d1 + 1.05 * d2);
        const py = bandBot - Math.min(1, gt) * (bandBot - bandTop);
        if (i === 0) ctx.moveTo(u * W, py); else ctx.lineTo(u * W, py);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      // Predicted profile curve in physical pigments (Vermilion drift vs Olive Verdigris / Ochre conservation)
      const strokeCol = isBlackBox ? (ood > 0.05 ? '#d4563e' : '#cfa05a') : (ood > 0.05 ? '#cfa05a' : '#749c7e');
      const fillGrad = ctx.createLinearGradient(0, bandTop, 0, bandBot);
      fillGrad.addColorStop(0, isBlackBox ? (ood > 0.05 ? 'rgba(212, 86, 62, 0.34)' : 'rgba(207, 160, 90, 0.24)') : (ood > 0.05 ? 'rgba(207, 160, 90, 0.28)' : 'rgba(116, 156, 126, 0.28)'));
      fillGrad.addColorStop(1, 'rgba(18, 16, 14, 0)');
      const pts = [];
      for (let i = 0; i <= 60; i++) {
        const u = i / 60;
        const d1 = Math.exp(-(((u - 0.30) ** 2) / 0.014));
        const d2 = Math.exp(-(((u - 0.70) ** 2) / 0.014));
        let pr = 0.15 + (0.42 + 0.35 * stress) * (0.95 * d1 + 1.05 * d2);
        if (isBlackBox) {
          pr += 0.04 * Math.sin(u * 12) + ood * (0.34 * Math.sin(u * 22 + t * 2.4) - 0.22 * d2);
        }
        pts.push([u * W, bandBot - Math.max(0.02, Math.min(1.02, pr)) * (bandBot - bandTop)]);
      }
      ctx.beginPath();
      ctx.moveTo(pts[0][0], bandBot);
      pts.forEach(([px, py]) => ctx.lineTo(px, py));
      ctx.lineTo(pts[pts.length - 1][0], bandBot);
      ctx.closePath();
      ctx.fillStyle = fillGrad;
      ctx.fill();

      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      pts.forEach(([px, py], i) => { if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py); });
      ctx.stroke();

      // Luminous scanning tracer dot riding the profile curve
      const scanIdx = Math.floor(((t * 14) % 60));
      const [sx, sy] = pts[scanIdx];
      ctx.fillStyle = strokeCol;
      ctx.beginPath(); ctx.arc(sx, sy, 3.2, 0, Math.PI * 2); ctx.fill();

      // Animated escalation beacon on Conserved panel when OOD gate trips
      if (!isBlackBox && ood > 0.05) {
        const pulse = 0.45 + 0.45 * Math.sin(t * 4.5);
        ctx.strokeStyle = `rgba(212, 155, 84, ${pulse.toFixed(2)})`;
        ctx.lineWidth = 2.5;
        ctx.strokeRect(2, 2, W - 4, H - 4);
      }

      ctx.font = '500 10.5px "Fira Sans", sans-serif';
      ctx.fillStyle = '#fffaf3';
      ctx.strokeStyle = 'rgba(0,0,0,0.92)';
      ctx.lineWidth = 3;
      const lbl1 = isBlackBox
        ? (ood > 0.05 ? '● UNPHYSICAL DRIFT · dashed = FVM ground truth' : 'In-distribution fit · dashed = FVM ground truth')
        : (ood > 0.05 ? '● FAIL-CLOSED GATE TRIPPED → C++17 FVM' : '● ENTHALPY LOCKED · tracks FVM ground truth');
      ctx.strokeText(lbl1, 10, H - 7);
      ctx.fillText(lbl1, 10, H - 7);
    }

    function updateMetrics() {
      const qKw = 1.60 + stress * 1.35; // 1.60 -> 2.95 kW
      const flow = 3.50 - stress * 2.35; // 3.50 -> 1.15 L/min
      const ood = Math.max(0, (stress - 0.52) / 0.48);
      const isOod = ood > 0.02;

      const bbLeak = 3.27 + Math.pow(ood, 1.35) * 9.85;
      const phLeak = 0.057 + ood * 0.005; // 0.057% ID -> 0.062% OOD (exact published numbers)
      const bbErrC = 1.48 + Math.pow(ood, 1.4) * 14.6;
      const phErrC = 0.64 + ood * 2.15;
      const maha = 1.4 + stress * 4.4;

      if (stressOut) stressOut.textContent = `${qKw.toFixed(2)} kW · ${flow.toFixed(2)} L/min (${isOod ? 'OUT-OF-DISTRIBUTION' : 'In-Distribution'})`;
      if (bbLeakVal) bbLeakVal.textContent = `${bbLeak.toFixed(2)}% energy leak`;
      if (phLeakVal) phLeakVal.textContent = `${phLeak.toFixed(3)}% energy leak`;
      if (bbBar) bbBar.style.width = `${Math.min(100, (bbLeak / 14) * 100).toFixed(1)}%`;
      if (phBar) phBar.style.width = `${Math.max(1.5, (phLeak / 14) * 100).toFixed(1)}%`;
      if (bbRmse) bbRmse.textContent = `Peak Tj RMSE: ${bbErrC.toFixed(2)} °C · No OOD detection`;
      if (phRmse) phRmse.textContent = `Peak Tj RMSE: ${phErrC.toFixed(2)} °C · MD = ${maha.toFixed(2)} ${isOod ? '(> 3.94 Escalated)' : '(≤ 3.94 Certified)'}`;

      if (bbPill) {
        bbPill.className = 'ood-pill bad';
        bbPill.textContent = isOod ? 'SILENT UNPHYSICAL DRIFT' : '3.27% ENERGY VIOLATION';
      }
      if (phPill) {
        phPill.className = isOod ? 'ood-pill gate' : 'ood-pill good';
        phPill.textContent = isOod ? 'TRUST GATE → ESCALATE TO FVM' : 'CERTIFIED · 0.057% EXACT';
      }
      if (narrative) {
        narrative.textContent = isOod
          ? `OOD (${qKw.toFixed(2)} kW): Black-box leaks ${bbLeak.toFixed(1)}% (${bbErrC.toFixed(1)} °C error). Conserved POD holds ${phLeak.toFixed(3)}% and escalates (MD = ${maha.toFixed(2)}).`
          : `In-distribution (${qKw.toFixed(2)} kW): Conserved POD cuts energy leak 57× (${phLeak.toFixed(3)}% vs ${bbLeak.toFixed(2)}%). Push past 2.4 kW for OOD.`;
      }
    }

    if (slider) {
      slider.addEventListener('input', () => {
        ramping = false;
        if (rampBtn) rampBtn.textContent = '▶ Run OOD stress ramp';
        stress = parseFloat(slider.value);
        updateMetrics();
      });
    }

    if (rampBtn) {
      rampBtn.addEventListener('click', () => {
        ramping = !ramping;
        if (ramping && stress >= 0.96) {
          stress = 0.15;
          if (slider) slider.value = '0.15';
        }
        rampBtn.textContent = ramping ? '❚❚ Pause ramp' : '▶ Run OOD stress ramp';
      });
    }

    function frame() {
      t += 0.03;
      if (ramping) {
        stress += 0.0055;
        if (stress >= 1.0) {
          stress = 1.0;
          ramping = false;
          if (rampBtn) rampBtn.textContent = '↺ Replay OOD ramp';
        }
        if (slider) slider.value = stress.toFixed(2);
        updateMetrics();
      }
      drawField(cBlack, true);
      drawField(cPhys, false);
      requestAnimationFrame(frame);
    }

    updateMetrics();
    requestAnimationFrame(frame);
  });
})();

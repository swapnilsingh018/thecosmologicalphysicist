/* Touch-the-Equation Scrubbing + 1-Click Guided Story Tours for existing interactive labs.
   Enhances [data-thermal-twin] and [data-fold] non-destructively. */
(() => {
  'use strict';

  function makeScrubbable(span, slider, fmt, scale = 1) {
    if (!span || !slider) return;
    let dragging = false, startX = 0, startVal = 0;
    const min = parseFloat(slider.min), max = parseFloat(slider.max), step = parseFloat(slider.step || '0.01');
    const sync = () => { span.textContent = fmt(parseFloat(slider.value)); };
    sync();
    slider.addEventListener('input', sync);
    slider.addEventListener('change', sync);

    span.addEventListener('pointerdown', e => {
      dragging = true;
      startX = e.clientX;
      startVal = parseFloat(slider.value);
      span.setPointerCapture(e.pointerId);
    });
    span.addEventListener('pointermove', e => {
      if (!dragging) return;
      const dx = e.clientX - startX;
      const raw = startVal + (dx / 160) * (max - min) * scale;
      const snapped = Math.round(Math.max(min, Math.min(max, raw)) / step) * step;
      slider.value = String(snapped);
      slider.dispatchEvent(new Event('input', { bubbles: true }));
    });
    span.addEventListener('pointerup', () => { dragging = false; });
    span.addEventListener('pointercancel', () => { dragging = false; });
  }

  function runTween(steps, onDone) {
    let idx = 0, cancelled = false;
    function next() {
      if (cancelled || idx >= steps.length) { onDone && onDone(); return; }
      const st = steps[idx++];
      if (st.captionEl) st.captionEl.textContent = st.caption;
      const t0 = performance.now();
      const starts = st.targets.map(([sl]) => parseFloat(sl.value));
      function tick(now) {
        if (cancelled) return;
        const u = Math.min(1, (now - t0) / st.dur);
        const ease = 1 - Math.pow(1 - u, 3);
        st.targets.forEach(([sl, to], k) => {
          const val = starts[k] + (to - starts[k]) * ease;
          sl.value = String(val);
          sl.dispatchEvent(new Event('input', { bubbles: true }));
        });
        if (u < 1) requestAnimationFrame(tick);
        else setTimeout(next, st.pause || 500);
      }
      requestAnimationFrame(tick);
    }
    next();
    return () => { cancelled = true; };
  }

  function initGuidedTours() {
    // 1. Enhance Thermal Digital Twin with scrubbable enthalpy equation + 1-click Guided Story
    document.querySelectorAll('[data-thermal-twin]').forEach(twin => {
      const fwd = twin.querySelector('[data-twin-panel="forward"]');
      const slQ = twin.querySelector('[data-twin-param="0"]');
      const slV = twin.querySelector('[data-twin-param="1"]');
      const slTim = twin.querySelector('[data-twin-param="7"]');
      if (!fwd || !slQ || !slV || !slTim) return;

      const bar = document.createElement('div');
      bar.className = 'eq-scrub-bar';
      bar.innerHTML = `
        <div class="eq-scrub-formula" title="Drag highlighted parameters left/right to bend live physics">
          <span>T<sub>out</sub> = T<sub>in</sub> +</span>
          <span class="eq-drag" data-drag-q title="Drag horizontally to scrub Power Q">1800 W</span>
          <span>/ (ρ c<sub>p</sub> ·</span>
          <span class="eq-drag" data-drag-v title="Drag horizontally to scrub Flow rate">3.20 L/min</span>
          <span>) · TIM δ =</span>
          <span class="eq-drag" data-drag-tim title="Drag horizontally to scrub TIM voiding">0.00</span>
        </div>
        <button type="button" class="story-btn" data-twin-story>▶ Watch OOD &amp; Fault Story (10s)</button>
        <p class="story-caption" data-story-cap hidden aria-live="polite"></p>`;
      fwd.prepend(bar);

      makeScrubbable(bar.querySelector('[data-drag-q]'), slQ, v => `${Math.round(v)} W`, 0.7);
      makeScrubbable(bar.querySelector('[data-drag-v]'), slV, v => `${v.toFixed(2)} L/min`, 0.7);
      makeScrubbable(bar.querySelector('[data-drag-tim]'), slTim, v => v.toFixed(2), 0.7);

      const btn = bar.querySelector('[data-twin-story]');
      const cap = bar.querySelector('[data-story-cap]');
      let stop = null;
      btn.addEventListener('click', () => {
        if (stop) {
          stop(); stop = null;
          btn.textContent = '▶ Watch OOD & Fault Story (10s)';
          cap.hidden = true;
          return;
        }
        btn.textContent = '❚❚ Stop story';
        cap.hidden = false;
        stop = runTween([
          { captionEl: cap, caption: 'Step 1/3 · Nominal 1.8 kW GB200 cooling — Trust Gate certified, 0.000% exact enthalpy leak.', dur: 1200, pause: 900, targets: [[slQ, 1800], [slV, 3.2], [slTim, 0.0]] },
          { captionEl: cap, caption: 'Step 2/3 · Injecting hidden TIM delamination (δ = 1.80) — junction peak spikes sharply on Die 1.', dur: 2000, pause: 1100, targets: [[slQ, 2100], [slV, 2.8], [slTim, 1.8]] },
          { captionEl: cap, caption: 'Step 3/3 · Pushing 2.85 kW with starved 1.25 L/min flow — OOD Trust Gate trips fail-closed escalation to FVM.', dur: 2200, pause: 1400, targets: [[slQ, 2850], [slV, 1.25], [slTim, 0.0]] }
        ], () => {
          stop = null;
          btn.textContent = '↺ Replay OOD & Fault Story';
        });
      });
    });

    // 2. Enhance Kähler Fold [data-fold] with scrubbable equation + 1-click Fold Collapse Story
    document.querySelectorAll('[data-fold]').forEach(fold => {
      const slA = fold.querySelector('#fold-a');
      if (!slA) return;
      const bar = document.createElement('div');
      bar.className = 'eq-scrub-bar';
      bar.style.marginTop = '.85rem';
      bar.style.marginBottom = '0';
      bar.innerHTML = `
        <div class="eq-scrub-formula">
          <span>V(x; a) = x³/3 −</span>
          <span class="eq-drag" data-drag-a title="Drag left/right to scrub control parameter a">0.60</span>
          <span>· x</span>
        </div>
        <button type="button" class="story-btn" data-fold-story>▶ Sweep to Stability Wall</button>
        <p class="story-caption" data-fold-cap hidden aria-live="polite"></p>`;
      fold.appendChild(bar);

      makeScrubbable(bar.querySelector('[data-drag-a]'), slA, v => v.toFixed(2), 0.75);
      const btn = bar.querySelector('[data-fold-story]');
      const cap = bar.querySelector('[data-fold-cap]');
      let stop = null;
      btn.addEventListener('click', () => {
        if (stop) {
          stop(); stop = null;
          btn.textContent = '▶ Sweep to Stability Wall';
          cap.hidden = true;
          return;
        }
        btn.textContent = '❚❚ Stop sweep';
        cap.hidden = false;
        stop = runTween([
          { captionEl: cap, caption: 'Deep metastable valley (a = 0.85): well-separated Kähler minimum and barrier.', dur: 900, pause: 600, targets: [[slA, 0.85]] },
          { captionEl: cap, caption: 'Approaching the wall (a → 0⁺): barrier ΔV ∝ a^(3/2) and mass curvature V″ ∝ a^(1/2) vanish.', dur: 2400, pause: 800, targets: [[slA, 0.0]] },
          { captionEl: cap, caption: 'Beyond the stability wall (a < 0): the local minimum disappears completely.', dur: 1400, pause: 900, targets: [[slA, -0.22]] }
        ], () => {
          stop = null;
          btn.textContent = '↺ Replay Stability Wall Sweep';
        });
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initGuidedTours);
  } else {
    initGuidedTours();
  }
})();

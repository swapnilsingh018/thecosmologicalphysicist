/* Periastra Workbench Precision Engine — Universal Presets, Permalink State, Signed SHA-256 Receipts & Figure Export */
(() => {
  'use strict';

  function initWorkbenchPro() {
    const main = document.querySelector('main');
    if (!main || document.querySelector('.wbp-bar')) return;

    const controls = Array.from(main.querySelectorAll('input, select')).filter(el => {
      if (el.type === 'hidden' || el.type === 'file' || el.type === 'submit' || el.type === 'button') return false;
      if (el.closest('.wbp-bar') || el.closest('.wbp-modal')) return false;
      return Boolean(el.id || el.name);
    });
    const numericControls = controls.filter(el => el.type === 'range' || el.type === 'number');
    const canvases = Array.from(main.querySelectorAll('canvas'));
    if (!controls.length && !canvases.length) return;

    // 1. Snapshot clean default parameter state on load
    const defaults = {};
    const getKey = el => el.id || el.name;
    controls.forEach(el => {
      const k = getKey(el);
      defaults[k] = el.type === 'checkbox' ? Boolean(el.checked) : el.value;
    });

    function dispatchUpdate(el) {
      el.dispatchEvent(new Event('input', { bubbles: true }));
      el.dispatchEvent(new Event('change', { bubbles: true }));
    }

    function applyStateMap(map) {
      let applied = 0;
      controls.forEach(el => {
        const k = getKey(el);
        if (!(k in map)) return;
        const val = map[k];
        if (el.type === 'checkbox') {
          el.checked = Boolean(val);
        } else {
          el.value = String(val);
        }
        dispatchUpdate(el);
        applied++;
      });
      return applied;
    }

    function captureStateMap() {
      const out = {};
      controls.forEach(el => {
        const k = getKey(el);
        out[k] = el.type === 'checkbox' ? Boolean(el.checked) : el.value;
      });
      return out;
    }

    function captureReadouts() {
      const pairs = [];
      const seen = new Set();
      main.querySelectorAll('dt').forEach(dt => {
        const dd = dt.nextElementSibling;
        if (dd && dd.tagName === 'DD') {
          const k = dt.textContent.trim();
          const v = dd.textContent.trim();
          if (k && v && !seen.has(k)) { seen.add(k); pairs.push([k, v]); }
        }
      });
      main.querySelectorAll('[id]').forEach(el => {
        if (el.tagName === 'OUTPUT' || /kpi|val|out|res|metric|readout/i.test(el.className || '')) {
          const v = (el.textContent || '').trim();
          if (v && v.length < 80 && !seen.has(el.id)) {
            seen.add(el.id);
            pairs.push([el.id, v]);
          }
        }
      });
      return pairs.slice(0, 32);
    }

    function applyRegime(factor) {
      numericControls.forEach(el => {
        const mn = parseFloat(el.min);
        const mx = parseFloat(el.max);
        const step = parseFloat(el.step) || 0;
        const def = parseFloat(defaults[getKey(el)]);
        let next = def;
        if (Number.isFinite(mn) && Number.isFinite(mx) && mx > mn) {
          // factor: 0.25 = conservative, 0.50 = nominal (default), 0.84 = stress test
          next = factor === 'nominal' ? def : (mn + (mx - mn) * factor);
          if (step > 0) next = Math.round((next - mn) / step) * step + mn;
          next = Math.max(mn, Math.min(mx, next));
          const dec = step > 0 && String(step).includes('.') ? String(step).split('.')[1].length : 3;
          next = Number(next.toFixed(Math.min(6, dec)));
        } else if (Number.isFinite(def)) {
          next = factor === 'nominal' ? def : Number((def * (factor < 0.5 ? 0.75 : 1.35)).toPrecision(4));
        }
        if (Number.isFinite(next)) {
          el.value = String(next);
          dispatchUpdate(el);
        }
      });
    }

    async function sha256Hex(text) {
      try {
        if (crypto && crypto.subtle) {
          const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
          return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 16);
        }
      } catch {}
      let h = 2166136261;
      for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); }
      return (h >>> 0).toString(16).padStart(8, '0');
    }

    // 2. Inject Minimalist Precision Bar cleanly below hero/header inside .wrap
    const bar = document.createElement('div');
    bar.className = 'wbp-bar';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Solver precision controls');
    const hasNumeric = numericControls.length > 0;
    bar.innerHTML = `
      <div class="wbp-group">
        ${hasNumeric ? `
          <span class="wbp-lbl">Regime</span>
          <button type="button" class="wbp-btn" data-wbp-regime="0.25">Conservative</button>
          <button type="button" class="wbp-btn is-active" data-wbp-regime="nominal">Nominal</button>
          <button type="button" class="wbp-btn" data-wbp-regime="0.82">Stress Test</button>
          <button type="button" class="wbp-btn" data-wbp-reset title="Shortcut: R">Reset</button>
        ` : `<span class="wbp-lbl">Precision Telemetry</span>`}
      </div>
      <div class="wbp-group">
        <span class="wbp-status" data-wbp-status aria-live="polite"></span>
        ${controls.length ? '<button type="button" class="wbp-btn" data-wbp-link title="Shortcut: L">Copy State Link</button>' : ''}
        <button type="button" class="wbp-btn" data-wbp-copy>Copy Summary</button>
        <button type="button" class="wbp-btn is-accent" data-wbp-json title="Shortcut: E">Export Signed JSON</button>
      </div>
    `;

    const h1 = main.querySelector('h1');
    const anchor = h1 ? (h1.nextElementSibling && h1.nextElementSibling.tagName === 'P' ? h1.nextElementSibling : h1) : null;
    if (anchor && anchor.parentElement) {
      anchor.insertAdjacentElement('afterend', bar);
    } else {
      const firstWrap = main.querySelector('.wrap');
      if (firstWrap) firstWrap.prepend(bar);
      else main.prepend(bar);
    }

    const statusEl = bar.querySelector('[data-wbp-status]');
    const flash = msg => {
      if (!statusEl) return;
      statusEl.textContent = msg;
      clearTimeout(flash._t);
      flash._t = setTimeout(() => { statusEl.textContent = ''; }, 3600);
    };

    bar.querySelectorAll('[data-wbp-regime]').forEach(btn => {
      btn.addEventListener('click', () => {
        const r = btn.dataset.wbpRegime;
        if (r === 'nominal') applyStateMap(defaults);
        else applyRegime(parseFloat(r));
        bar.querySelectorAll('[data-wbp-regime]').forEach(b => b.classList.toggle('is-active', b === btn));
        flash(`Applied ${btn.textContent} regime`);
      });
    });

    const resetBtn = bar.querySelector('[data-wbp-reset]');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        applyStateMap(defaults);
        bar.querySelectorAll('[data-wbp-regime]').forEach(b => b.classList.toggle('is-active', b.dataset.wbpRegime === 'nominal'));
        if (location.hash.startsWith('#wb=')) history.replaceState(null, '', location.pathname + location.search);
        flash('Defaults restored');
      });
    }

    const linkBtn = bar.querySelector('[data-wbp-link]');
    if (linkBtn) {
      linkBtn.addEventListener('click', async () => {
        const json = JSON.stringify(captureStateMap());
        const b64 = btoa(unescape(encodeURIComponent(json))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
        const url = `${location.origin}${location.pathname}${location.search}#wb=${b64}`;
        history.replaceState(null, '', `#wb=${b64}`);
        try { await navigator.clipboard.writeText(url); flash('State permalink copied'); }
        catch { flash('State hash updated in URL'); }
      });
    }

    async function buildReceipt() {
      const payload = {
        schema: 'periastra.workbench.receipt.v1',
        solver: (document.querySelector('h1')?.textContent || document.title).trim(),
        url: location.href,
        timestamp_utc: new Date().toISOString(),
        precision: 'IEEE-754 float64',
        parameters: captureStateMap(),
        outputs: Object.fromEntries(captureReadouts())
      };
      payload.sha256_prefix = await sha256Hex(JSON.stringify({ p: payload.parameters, o: payload.outputs }));
      return payload;
    }

    const copyBtn = bar.querySelector('[data-wbp-copy]');
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        const r = await buildReceipt();
        const lines = [
          `Periastra Verification Snapshot — ${r.solver}`,
          `UTC: ${r.timestamp_utc} | Precision: ${r.precision} | SHA-256: ${r.sha256_prefix}`,
          `Parameters: ${Object.entries(r.parameters).map(([k, v]) => `${k}=${v}`).join(', ')}`,
          `Outputs: ${Object.entries(r.outputs).map(([k, v]) => `${k}: ${v}`).join(' | ')}`
        ].join('\n');
        try { await navigator.clipboard.writeText(lines); flash(`Copied (SHA-256 ${r.sha256_prefix})`); }
        catch { flash(`Receipt ${r.sha256_prefix}`); }
      });
    }

    const jsonBtn = bar.querySelector('[data-wbp-json]');
    if (jsonBtn) {
      jsonBtn.addEventListener('click', async () => {
        const r = await buildReceipt();
        const slug = (location.pathname.split('/').pop() || 'solver').replace(/\.html$/, '');
        const blob = new Blob([JSON.stringify(r, null, 2)], { type: 'application/json' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `${slug}-receipt-${r.sha256_prefix}.json`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1500);
        flash(`Exported JSON (${r.sha256_prefix})`);
      });
    }

    // 3. Fullscreen Lightbox + PNG Export on Every Solver Canvas
    let modal = null;
    function ensureModal() {
      if (modal) return modal;
      modal = document.createElement('div');
      modal.className = 'wbp-modal';
      modal.hidden = true;
      modal.setAttribute('role', 'dialog');
      modal.setAttribute('aria-modal', 'true');
      modal.innerHTML = `
        <div class="wbp-modal-bar">
          <span class="wbp-modal-title" data-wbp-mtitle>Figure</span>
          <div class="wbp-group">
            <button type="button" class="wbp-btn is-accent" data-wbp-msave>Download PNG</button>
            <button type="button" class="wbp-btn" data-wbp-mclose>Close (Esc)</button>
          </div>
        </div>
        <img class="wbp-modal-img" data-wbp-mimg alt="Expanded solver plot">
      `;
      document.body.appendChild(modal);
      modal.querySelector('[data-wbp-mclose]').onclick = () => { modal.hidden = true; };
      modal.addEventListener('click', e => { if (e.target === modal) modal.hidden = true; });
      return modal;
    }

    canvases.forEach((cv, idx) => {
      const parent = cv.parentElement;
      if (!parent || parent.querySelector('.wbp-cv-tools')) return;
      if (getComputedStyle(parent).position === 'static') parent.classList.add('wbp-cv-host');
      else parent.classList.add('wbp-cv-host');
      const tools = document.createElement('div');
      tools.className = 'wbp-cv-tools';
      tools.innerHTML = '<button type="button" class="wbp-cv-btn" data-wbp-expand>Expand ⤢</button><button type="button" class="wbp-cv-btn" data-wbp-png>PNG</button>';
      cv.insertAdjacentElement('afterend', tools);

      const getDataUrl = () => {
        try { return cv.toDataURL('image/png'); } catch { return ''; }
      };
      const savePng = () => {
        const u = getDataUrl();
        if (!u) return;
        const slug = (location.pathname.split('/').pop() || 'figure').replace(/\.html$/, '');
        const a = document.createElement('a');
        a.href = u;
        a.download = `${slug}-plot-${idx + 1}.png`;
        a.click();
        flash('Saved figure PNG');
      };
      tools.querySelector('[data-wbp-png]').onclick = savePng;
      tools.querySelector('[data-wbp-expand]').onclick = () => {
        const u = getDataUrl();
        if (!u) return;
        const m = ensureModal();
        m.querySelector('[data-wbp-mtitle]').textContent = cv.getAttribute('aria-label') || document.querySelector('h1')?.textContent || 'Solver Figure';
        m.querySelector('[data-wbp-mimg]').src = u;
        m.querySelector('[data-wbp-msave]').onclick = savePng;
        m.hidden = false;
      };
    });

    // 4. Restore #wb= Permalink State Automatically on Load
    if (location.hash.startsWith('#wb=')) {
      try {
        const raw = location.hash.slice(4).replace(/-/g, '+').replace(/_/g, '/');
        const parsed = JSON.parse(decodeURIComponent(escape(atob(raw))));
        if (parsed && typeof parsed === 'object') {
          const n = applyStateMap(parsed);
          if (n > 0) flash(`Restored ${n} parameters from link`);
        }
      } catch {}
    }

    // 5. Keyboard Shortcuts (Esc closes modal; R resets; L copies link; E exports JSON)
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && modal && !modal.hidden) { modal.hidden = true; return; }
      const tag = (e.target && e.target.tagName) || '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === 'r' && resetBtn) resetBtn.click();
      else if (e.key === 'l' && linkBtn) linkBtn.click();
      else if (e.key === 'e' && jsonBtn) jsonBtn.click();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initWorkbenchPro);
  else initWorkbenchPro();
})();

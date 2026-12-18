/* Global Command Palette (⌘K / Ctrl+K / /) + Physics Inspect Mode Telemetry HUD.
   Reads auto-generated assets/v3/search-index.json with zero external dependencies. */
(() => {
  'use strict';

  const prefix = document.documentElement.dataset.rootPrefix || '';
  const indexUrl = document.documentElement.dataset.searchIndex || `${prefix}assets/v3/search-index.json`;
  let items = null;
  let activeIdx = 0;
  let filtered = [];

  // ---------- 1. Inspect Mode Telemetry HUD ----------
  const hud = document.createElement('aside');
  hud.className = 'inspect-hud';
  hud.hidden = true;
  hud.setAttribute('aria-label', 'Physics telemetry overlay');
  hud.innerHTML = '<div><strong>INSPECT MODE</strong> · <span data-insp-fps>60 fps</span> · <span data-insp-vp></span><button type="button" data-insp-close>Off</button></div><div data-insp-info></div>';
  document.body.appendChild(hud);

  let inspOn = false;
  let rafId = 0, frames = 0, lastT = performance.now();
  const fpsEl = hud.querySelector('[data-insp-fps]');
  const vpEl = hud.querySelector('[data-insp-vp]');
  const infoEl = hud.querySelector('[data-insp-info]');

  function tickInspect(now) {
    if (!inspOn) return;
    frames++;
    if (now - lastT >= 500) {
      const fps = Math.round((frames * 1000) / (now - lastT));
      if (fpsEl) fpsEl.textContent = `${fps} fps`;
      if (vpEl) vpEl.textContent = `${window.innerWidth}×${window.innerHeight}`;
      const canvases = document.querySelectorAll('canvas').length;
      const svgs = document.querySelectorAll('main svg').length;
      const theme = document.documentElement.dataset.theme || 'dark';
      if (infoEl) infoEl.textContent = `Theme: ${theme} · Canvases: ${canvases} · Figures: ${svgs} · Scroll: ${Math.round((window.scrollY / Math.max(1, document.documentElement.scrollHeight - window.innerHeight)) * 100)}%`;
      frames = 0;
      lastT = now;
    }
    rafId = requestAnimationFrame(tickInspect);
  }

  function setInspect(next) {
    inspOn = !!next;
    document.body.classList.toggle('inspect-mode', inspOn);
    hud.hidden = !inspOn;
    if (inspOn) {
      frames = 0;
      lastT = performance.now();
      rafId = requestAnimationFrame(tickInspect);
    } else if (rafId) {
      cancelAnimationFrame(rafId);
    }
  }
  hud.querySelector('[data-insp-close]')?.addEventListener('click', () => setInspect(false));
  window.__toggleInspectMode = () => setInspect(!inspOn);

  // ---------- 2. Command Palette Modal ----------
  const backdrop = document.createElement('div');
  backdrop.className = 'cmdk-backdrop';
  backdrop.hidden = true;
  backdrop.innerHTML = `
    <div class="cmdk-dialog" role="dialog" aria-modal="true" aria-label="Search site, publications, solvers and actions">
      <div class="cmdk-head">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <input class="cmdk-input" type="search" placeholder="Search 44 solvers, CoolOps, PNN, RLVR, Guard, scope sprints, 33 papers, arXiv…" autocomplete="off" spellcheck="false">
        <button class="cmdk-esc" type="button" data-cmdk-close>ESC</button>
      </div>
      <ul class="cmdk-list" role="listbox"></ul>
      <div class="cmdk-foot">
        <span><kbd>↑</kbd><kbd>↓</kbd> navigate · <kbd>↵</kbd> open · <kbd>ESC</kbd> close</span>
        <span>Press <kbd>Shift</kbd>+<kbd>I</kbd> for Inspect Mode</span>
      </div>
    </div>`;
  document.body.appendChild(backdrop);

  const input = backdrop.querySelector('.cmdk-input');
  const list = backdrop.querySelector('.cmdk-list');

  const ACTIONS = [
    { group: 'Quick actions', title: 'Scope a Sprint / Project Brief', sub: 'Open 1-click engagement templates (CoolOps, PNN, RLVR, Guard, CFD Audit)', tag: 'Hire', href: 'services.html#architecture-matrix' },
    { group: 'Quick actions', title: 'Toggle light / dark theme', sub: 'Switch between matte obsidian and warm paper theme', tag: 'Action', action: () => document.querySelector('[data-theme-toggle]')?.click() },
    { group: 'Quick actions', title: 'Toggle Physics Inspect Mode', sub: 'Live FPS, viewport, and interactive canvas telemetry HUD', tag: 'Shift+I', action: () => setInspect(!inspOn) },
    { group: 'Quick actions', title: 'Print / Save Executive Capabilities Brief (PDF)', sub: 'Open clean print-formatted briefing view', tag: 'PDF', action: () => { closePalette(); setTimeout(() => window.print(), 120); } },
  ];

  async function ensureIndex() {
    if (items) return items;
    try {
      const r = await fetch(indexUrl);
      if (r.ok) {
        const data = await r.json();
        const raw = data.items || [];
        const wbN = raw.filter(it => it && typeof it.href === 'string' && it.href.startsWith('workbench/')).length + 4;
        if (input && wbN > 4) {
          input.placeholder = `Search ${raw.length} entries, ${wbN} solvers, CoolOps, PNN, RLVR, Guard, arXiv…`;
        }
        items = [...raw, ...ACTIONS];
        return items;
      }
    } catch {}
    items = [...ACTIONS];
    return items;
  }

  function scoreItem(it, tokens) {
    if (!tokens.length) return 1;
    const hay = `${it.title} ${it.sub || ''} ${it.tag || ''} ${it.keywords || ''}`.toLowerCase();
    let score = 0;
    for (const tok of tokens) {
      const idx = hay.indexOf(tok);
      if (idx === -1) return 0;
      score += it.title.toLowerCase().includes(tok) ? 4 : 1;
      if (idx === 0) score += 2;
    }
    return score;
  }

  function renderList(q = '') {
    const tokens = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const pool = items || ACTIONS;
    const scored = tokens.length
      ? pool
          .map(it => ({ it, s: scoreItem(it, tokens) }))
          .filter(x => x.s > 0)
          .sort((a, b) => b.s - a.s)
          .slice(0, 24)
      : [
          ...pool.filter(it => it.group === 'Periastra Labs' && it.tag === 'Flagship').slice(0, 4),
          ...pool.filter(it => it.group === 'Core Pages').slice(0, 5),
          ...ACTIONS,
        ].map(it => ({ it, s: 1 }));
    const grouped = new Map();
    scored.forEach(({ it }) => {
      const gKey = it.group || '';
      if (!grouped.has(gKey)) grouped.set(gKey, []);
      grouped.get(gKey).push(it);
    });
    filtered = [];
    grouped.forEach(arr => filtered.push(...arr));
    activeIdx = 0;

    list.replaceChildren();
    if (!filtered.length) {
      const li = document.createElement('li');
      li.className = 'cmdk-empty';
      li.textContent = `No matches for "${q}". Try "CoolOps", "PNN", "RLVR", "Guard", "scope", "thermal", or "arXiv".`;
      list.appendChild(li);
      return;
    }

    let lastGroup = '';
    filtered.forEach((it, idx) => {
      if (it.group && it.group !== lastGroup) {
        lastGroup = it.group;
        const g = document.createElement('li');
        g.className = 'cmdk-group-lbl';
        g.textContent = lastGroup;
        list.appendChild(g);
      }
      const li = document.createElement('li');
      const row = document.createElement(it.href ? 'a' : 'div');
      row.className = 'cmdk-item';
      row.setAttribute('role', 'option');
      row.setAttribute('aria-selected', String(idx === activeIdx));
      if (it.href) row.href = /^https?:/.test(it.href) ? it.href : prefix + it.href;
      row.innerHTML = `<span class="cmdk-item-main"><span class="cmdk-item-title"></span><span class="cmdk-item-sub"></span></span><span class="cmdk-item-tag"></span>`;
      row.querySelector('.cmdk-item-title').textContent = it.title;
      row.querySelector('.cmdk-item-sub').textContent = it.sub || '';
      row.querySelector('.cmdk-item-tag').textContent = it.tag || '';
      row.addEventListener('mouseenter', () => setActive(idx));
      row.addEventListener('click', e => {
        if (it.action) {
          e.preventDefault();
          closePalette();
          it.action();
        } else {
          closePalette();
        }
      });
      li.appendChild(row);
      list.appendChild(li);
    });
  }

  function setActive(idx) {
    const rows = [...list.querySelectorAll('.cmdk-item')];
    if (!rows.length) return;
    activeIdx = (idx + rows.length) % rows.length;
    rows.forEach((r, i) => r.setAttribute('aria-selected', String(i === activeIdx)));
    rows[activeIdx]?.scrollIntoView({ block: 'nearest' });
  }

  async function openPalette() {
    backdrop.hidden = false;
    document.body.classList.add('nav-open');
    await ensureIndex();
    input.value = '';
    renderList('');
    requestAnimationFrame(() => input.focus());
  }

  function closePalette() {
    backdrop.hidden = true;
    document.body.classList.remove('nav-open');
  }

  input.addEventListener('input', () => renderList(input.value));
  backdrop.addEventListener('click', e => { if (e.target === backdrop) closePalette(); });
  backdrop.querySelector('[data-cmdk-close]')?.addEventListener('click', closePalette);
  document.querySelectorAll('[data-open-cmdk]').forEach(b => b.addEventListener('click', openPalette));
  document.querySelectorAll('[data-toggle-inspect]').forEach(b => b.addEventListener('click', () => setInspect(!inspOn)));

  document.addEventListener('keydown', e => {
    const tag = (e.target && e.target.tagName) || '';
    const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || e.target?.isContentEditable;

    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (backdrop.hidden) openPalette(); else closePalette();
      return;
    }
    if (!typing && e.key === '/' && backdrop.hidden) {
      e.preventDefault();
      openPalette();
      return;
    }
    if (!typing && e.shiftKey && e.key.toLowerCase() === 'i' && backdrop.hidden) {
      e.preventDefault();
      setInspect(!inspOn);
      return;
    }
    if (backdrop.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); closePalette(); }
    else if (e.key === 'ArrowDown') { e.preventDefault(); setActive(activeIdx + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(activeIdx - 1); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      const sel = filtered[activeIdx];
      if (!sel) return;
      if (sel.action) { closePalette(); sel.action(); }
      else if (sel.href) {
        closePalette();
        location.href = /^https?:/.test(sel.href) ? sel.href : prefix + sel.href;
      }
    }
  });
})();

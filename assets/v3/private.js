/* Private workbench: decrypts assets/private/workspace.bin in the browser.
   Nothing readable is stored on the server; the password never leaves this page. */
(() => {
  'use strict';
  const form = document.querySelector('[data-private-form]');
  if (!form) return;
  const $ = s => document.querySelector(s);
  const input = form.querySelector('input[type="password"]');
  const status = $('[data-private-status]');
  const bench = $('[data-workbench]');
  const tabsBox = $('[data-wb-tabs]');
  const panelsBox = $('[data-wb-panels]');
  const meta = $('[data-wb-meta]');
  const titleEl = $('[data-wb-title]'), noteEl = $('[data-wb-note]');
  const lockedTitle = titleEl.textContent, lockedNote = noteEl.textContent;
  const SRC = 'assets/private/workspace.bin';

  /* ---------- crypto ---------- */
  const fetchBytes = url => fetch(url, { cache: 'no-store' }).then(r => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)));
  async function decrypt(password, buf) {
    const salt = buf.slice(0, 16), iv = buf.slice(16, 28);
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt, iterations: 310000, hash: 'SHA-256' }, material, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, buf.slice(28))));
  }

  /* ---------- tiny DOM helper ---------- */
  function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : String(kid));
    return el;
  }
  const results = rows => h('dl', { class: 'results' }, rows.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v))));

  /* ---------- state ---------- */
  let W = null, tabs = [], current = 'projects';
  const projectOf = id => (W.projects.find(p => p.id === id) || {});
  const shortOf = id => projectOf(id).short || projectOf(id).title || '';

  function chips(items, selected, onPick, label) {
    const box = h('div', { class: 'chips', role: 'group', 'aria-label': label });
    const set = id => box.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c.dataset.id === id)));
    items.forEach(([id, text]) => box.append(h('button', { type: 'button', class: 'chip', 'data-id': id, 'aria-pressed': String(id === selected), onclick: () => { set(id); onPick(id); } }, text)));
    box.select = id => { set(id); onPick(id); };
    return box;
  }
  const projectChips = (list, selected, onPick, all) => chips(
    [...(all ? [['all', 'All']] : []), ...W.projects.filter(p => list.some(x => x.project === p.id)).map(p => [p.id, p.short || p.title])],
    selected, onPick, 'Project');

  /* ---------- panels ---------- */
  function projectsPanel() {
    return h('div', { class: 'wb-projects' }, W.projects.map(p => h('article', { class: 'wb-project' },
      h('p', { class: 'wb-status' }, h('i', { 'aria-hidden': 'true' }), p.status),
      h('h2', null, p.title),
      h('p', { class: 'wb-break' }, p.breakthrough),
      results(p.results),
      h('div', { class: 'actions' },
        W.workflows.some(w => w.project === p.id) && h('button', { type: 'button', class: 'btn btn-primary', onclick: () => go('workflows', p.id) }, 'See workflow'),
        W.code.some(c => c.project === p.id) && h('button', { type: 'button', class: 'btn', onclick: () => go('code', p.id) }, 'See code'),
        p.public && h('a', { class: 'btn', href: p.public }, 'Public page'))
    )));
  }

  function workflowsPanel(pick) {
    const view = h('div', { class: 'wb-flow' });
    const show = id => {
      const wf = W.workflows.find(w => w.project === id) || W.workflows[0];
      const n = wf.stages.length;
      const fill = h('span', { class: 'pipe-fill', 'aria-hidden': 'true' });
      const detail = h('div', { class: 'stage-detail', 'aria-live': 'polite' });
      const nodes = wf.stages.map((s, i) => h('li', null, h('button', { type: 'button', class: 'stage', onclick: () => select(i) }, h('span', { class: 'stage-n' }, i + 1), h('span', { class: 'stage-name' }, s.name))));
      const prev = h('button', { type: 'button', class: 'btn', onclick: () => select(at - 1) }, 'Previous step');
      const next = h('button', { type: 'button', class: 'btn btn-primary', onclick: () => select(at + 1) }, 'Next step');
      let at = 0;
      function select(i) {
        at = Math.max(0, Math.min(n - 1, i));
        const s = wf.stages[at];
        nodes.forEach((li, k) => { const b = li.firstChild; b.classList.toggle('done', k < at); b.setAttribute('aria-current', k === at ? 'step' : 'false'); });
        fill.style.setProperty('--p', n > 1 ? at / (n - 1) : 0);
        const rows = [['Method', s.method], ['Checks', s.checks]];
        if (s.code && s.code.length) rows.push(['Code', h('span', { class: 'paths' }, s.code.map(c => h('span', null, c)))]);
        detail.replaceChildren(
          h('p', { class: 'stage-count' }, `Step ${at + 1} of ${n}`),
          h('h3', null, s.name),
          h('p', { class: 'stage-sum' }, s.summary),
          h('dl', { class: 'stage-facts' }, rows.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v)))));
        prev.disabled = at === 0; next.disabled = at === n - 1;
      }
      view.replaceChildren(
        h('h2', { class: 'wb-sub' }, wf.title),
        h('div', { class: 'pipe', style: `--n:${n}` }, h('span', { class: 'pipe-line', 'aria-hidden': 'true' }, fill), h('ol', { class: 'stages' }, nodes)),
        detail,
        h('div', { class: 'actions stage-nav' }, prev, next));
      select(0);
    };
    const bar = projectChips(W.workflows, pick || W.workflows[0].project, show);
    show(pick || W.workflows[0].project);
    const panel = h('div', null, bar, view);
    panel.pick = id => bar.select(id);
    return panel;
  }

  function codePanel(pick) {
    const view = h('div', { class: 'wb-code' });
    const show = id => {
      const c = W.code.find(x => x.project === id) || W.code[0];
      view.replaceChildren(
        h('h2', { class: 'wb-sub' }, c.title),
        h('p', { class: 'wb-lede' }, c.summary),
        results(c.facts),
        h('div', { class: 'code-groups' }, c.groups.map(g => h('section', null,
          h('h3', null, g.name),
          h('dl', null, g.items.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v))))))),
        c.run && c.run.length ? h('section', { class: 'run' }, h('h3', null, 'Reproduce'),
          h('ul', null, c.run.map(cmd => {
            const btn = h('button', { type: 'button', class: 'btn', onclick: async () => {
              try { await navigator.clipboard.writeText(cmd); btn.textContent = 'Copied'; } catch { btn.textContent = 'Select and copy'; }
              setTimeout(() => { btn.textContent = 'Copy'; }, 1600);
            } }, 'Copy');
            return h('li', null, h('span', { class: 'cmd' }, cmd), btn);
          }))) : null,
        h('p', { class: 'stack' }, h('span', null, 'Stack'), c.stack));
    };
    const bar = projectChips(W.code, pick || W.code[0].project, show);
    show(pick || W.code[0].project);
    const panel = h('div', null, bar, view);
    panel.pick = id => bar.select(id);
    return panel;
  }

  function ideasPanel() {
    const list = h('ol', { class: 'ideas' });
    const show = id => list.replaceChildren(...W.ideas.filter(i => id === 'all' || i.project === id).map(i => h('li', null,
      h('p', { class: 'wb-status' }, shortOf(i.project)),
      h('h3', null, i.title),
      h('p', null, i.why),
      h('p', { class: 'idea-next' }, h('span', null, 'Next step'), i.next))));
    show('all');
    return h('div', null, projectChips(W.ideas, 'all', show, true), list);
  }

  function manuscriptsPanel() {
    const stages = W.stages;
    return h('ol', { class: 'manuscripts' }, W.manuscripts.map(m => h('li', null,
      h('div', { class: 'ms-text' },
        h('h3', null, m.title),
        h('p', null, m.note)),
      h('div', { class: 'track', role: 'img', 'aria-label': `Stage: ${stages[m.stage]}` },
        h('ol', { style: `--n:${stages.length}` }, stages.map((s, i) => h('li', { class: i < m.stage ? 'done' : i === m.stage ? 'current' : '' }, h('span', null, s))))))));
  }

  /* ---------- tabs ---------- */
  const SECTIONS = [
    ['projects', 'Projects', () => W.projects.length, projectsPanel],
    ['workflows', 'Workflows', () => W.workflows.length, workflowsPanel],
    ['code', 'Codebases', () => W.code.length, codePanel],
    ['ideas', 'Open problems', () => W.ideas.length, ideasPanel],
    ['manuscripts', 'Manuscripts', () => W.manuscripts.length, manuscriptsPanel]
  ];
  const panels = {};

  function go(id, project) {
    current = id;
    tabs.forEach(t => { const on = t.dataset.id === id; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; });
    Object.entries(panels).forEach(([k, p]) => { p.hidden = k !== id; });
    if (project && panels[id].firstChild.pick) panels[id].firstChild.pick(project);
    if (project) bench.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }

  function render() {
    titleEl.textContent = W.title;
    noteEl.textContent = W.note;
    $('[data-wb-updated]').textContent = W.updated ? `Updated ${W.updated}` : '';
    tabsBox.replaceChildren(); panelsBox.replaceChildren();
    tabs = SECTIONS.map(([id, label, count, build]) => {
      const tab = h('button', { type: 'button', role: 'tab', id: `tab-${id}`, 'aria-controls': `panel-${id}`, 'data-id': id, onclick: () => go(id) },
        h('span', { class: 'wb-n' }, count()), h('span', { class: 'wb-l' }, label));
      tabsBox.append(tab);
      panels[id] = h('section', { role: 'tabpanel', id: `panel-${id}`, 'aria-labelledby': `tab-${id}`, class: 'wb-panel', hidden: true }, build());
      panelsBox.append(panels[id]);
      return tab;
    });
    tabsBox.onkeydown = e => {
      const i = tabs.findIndex(t => t.dataset.id === current);
      const j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
      if (j == null) return;
      e.preventDefault(); const t = tabs[(j + tabs.length) % tabs.length]; go(t.dataset.id); t.focus();
    };
    go('projects');
    form.hidden = true; meta.hidden = false; bench.hidden = false;
  }

  function lock() {
    W = null; input.value = ''; status.textContent = '';
    tabsBox.replaceChildren(); panelsBox.replaceChildren();
    titleEl.textContent = lockedTitle; noteEl.textContent = lockedNote;
    bench.hidden = true; meta.hidden = true; form.hidden = false; input.focus();
  }
  $('[data-wb-lock]').addEventListener('click', lock);

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    status.textContent = 'Checking…'; btn.disabled = true;
    try {
      const buf = new Uint8Array(await fetchBytes(SRC));
      W = await decrypt(input.value, buf);
      status.textContent = ''; input.value = '';
      render();
    } catch (err) {
      W = null;
      status.textContent = typeof err === 'number' ? 'The private area is not available right now.' : 'That password is not correct.';
      input.select();
    } finally { btn.disabled = false; }
  });
})();

/* Research portfolio: decrypts assets/private/workspace.bin in the browser.
   Nothing readable is stored on the server; the access code never leaves this page. */
(() => {
  'use strict';
  const form = document.querySelector('[data-private-form]');
  if (!form) return;
  const $ = s => document.querySelector(s);
  const input = form.querySelector('input[type="password"]');
  const status = $('[data-private-status]');
  const bench = $('[data-workbench]');
  const toc = $('[data-wb-toc]');
  const body = $('[data-wb-panels]');
  const meta = $('[data-wb-meta]');
  const titleEl = $('[data-wb-title]'), noteEl = $('[data-wb-note]');
  const locked = [titleEl.textContent, noteEl.textContent];
  const SRC = 'assets/private/workspace.bin';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- crypto ---------- */
  const fetchBytes = url => fetch(url, { cache: 'no-store' }).then(r => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)));
  async function decrypt(password, buf) {
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: buf.slice(0, 16), iterations: 310000, hash: 'SHA-256' }, material, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: buf.slice(16, 28) }, key, buf.slice(28))));
  }

  /* ---------- DOM helper ---------- */
  function h(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false && kid !== '') el.append(kid.nodeType ? kid : String(kid));
    return el;
  }
  const results = rows => h('dl', { class: 'results' }, rows.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v))));
  const link = (href, text) => h('a', { href, rel: 'noopener' }, text);

  let W = null;
  const projectOf = id => W.projects.find(p => p.id === id) || {};
  const shortOf = id => projectOf(id).short || projectOf(id).title || '';

  function chips(items, selected, onPick) {
    const box = h('div', { class: 'chips', role: 'group', 'aria-label': 'Project' });
    const set = id => box.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c.dataset.id === id)));
    items.forEach(([id, text]) => box.append(h('button', { type: 'button', class: 'chip', 'data-id': id, 'aria-pressed': String(id === selected), onclick: () => { set(id); onPick(id); } }, text)));
    box.select = id => { set(id); onPick(id); };
    return box;
  }
  const projectChips = (list, selected, onPick, all) => chips(
    [...(all ? [['all', 'All']] : []), ...W.projects.filter(p => list.some(x => x.project === p.id)).map(p => [p.id, p.short || p.title])], selected, onPick);

  /* A dated entry, as in a CV: dates on the left, content on the right. */
  const entry = (dates, title, sub, text, extra) => h('li', { class: 'cv-entry' },
    h('p', { class: 'cv-dates' }, dates || ''),
    h('div', null, h('h4', null, title), sub && h('p', { class: 'cv-sub' }, sub), text && h('p', { class: 'cv-text' }, text), extra));

  /* ---------- sections ---------- */
  function summary() {
    const P = W.profile, M = P.metrics || {}, B = W.publications;
    const outputs = B.articles.length + B.preprints.length + B.in_review.length + B.talks.length;
    const roles = P.appointments.length + P.engineering.length;
    return [
      h('div', { class: 'dossier-lede' }, P.bio.map(t => h('p', null, t))),
      h('dl', { class: 'metrics metrics-compact' },
        [[`${Math.floor(outputs / 10) * 10}+`, 'research outputs: papers, manuscripts and talks'],
         [String(M.citations), 'citations on INSPIRE-HEP', 'cites'],
         [String(roles), 'research and engineering appointments'],
         [String(M.groups), `research groups in ${M.countries} countries`],
         [`₹${(M.funding_inr / 1e6).toFixed(2)}M`, 'competitive research funding']]
          .map(([v, l, live]) => h('div', null, h('dt', null, l), h('dd', live ? { 'data-live': live } : null, v)))),
      h('dl', { class: 'facts dossier-facts' },
        h('div', null, h('dt', null, 'Email'), h('dd', null, link(`mailto:${P.email}`, P.email))),
        h('div', null, h('dt', null, 'Based in'), h('dd', null, 'Florence, Italy')),
        h('div', null, h('dt', null, 'Open to'), h('dd', null, 'PhD positions, research and engineering roles')),
        h('div', null, h('dt', null, 'Profiles'), h('dd', null, P.links.map((l, i) => [i ? ', ' : '', link(l.href, l.label)]))))
    ];
  }

  const education = () => h('ol', { class: 'cv' }, W.profile.education.map(x => entry(x.dates, x.degree, x.place, x.detail)));
  const appointments = list => h('ol', { class: 'cv' }, list.map(a => entry(a.dates, a.role, `${a.org}, ${a.place}`, a.text)));

  function projects() {
    return h('div', { class: 'wb-projects' }, W.projects.map(p => h('article', { class: 'wb-project' },
      h('p', { class: 'wb-status' }, h('i', { 'aria-hidden': 'true' }), p.status),
      h('h3', null, p.title),
      h('p', { class: 'wb-break' }, p.breakthrough),
      results(p.results),
      h('div', { class: 'actions' },
        h('button', { type: 'button', class: 'btn btn-primary', onclick: () => jump('workflows', p.id) }, 'Method and workflow'),
        h('button', { type: 'button', class: 'btn', onclick: () => jump('code', p.id) }, 'Code'),
        p.public && h('a', { class: 'btn', href: p.public }, 'Public summary')))));
  }

  const pickers = {};
  function workflows() {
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
        nodes.forEach((li, k) => { li.firstChild.classList.toggle('done', k < at); li.firstChild.setAttribute('aria-current', k === at ? 'step' : 'false'); });
        fill.style.setProperty('--p', n > 1 ? at / (n - 1) : 0);
        const rows = [['Method', s.method], ['Validation', s.checks]];
        if (s.code && s.code.length) rows.push(['Scripts', h('span', { class: 'paths' }, s.code.map(c => h('span', null, c)))]);
        detail.replaceChildren(
          h('p', { class: 'stage-count' }, `Step ${at + 1} of ${n}`),
          h('h4', null, s.name),
          h('p', { class: 'stage-sum' }, s.summary),
          h('dl', { class: 'stage-facts' }, rows.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v)))));
        prev.disabled = at === 0; next.disabled = at === n - 1;
      }
      view.replaceChildren(
        h('h3', { class: 'wb-sub' }, wf.title),
        h('div', { class: 'pipe', style: `--n:${n}` }, h('span', { class: 'pipe-line', 'aria-hidden': 'true' }, fill), h('ol', { class: 'stages' }, nodes)),
        detail, h('div', { class: 'actions stage-nav' }, prev, next));
      select(0);
    };
    const bar = projectChips(W.workflows, W.workflows[0].project, show);
    pickers.workflows = bar.select; show(W.workflows[0].project);
    return [bar, view];
  }

  function code() {
    const view = h('div', { class: 'wb-code' });
    const show = id => {
      const c = W.code.find(x => x.project === id) || W.code[0];
      view.replaceChildren(
        h('h3', { class: 'wb-sub' }, c.title),
        h('p', { class: 'wb-lede' }, c.summary),
        results(c.facts),
        h('div', { class: 'code-groups' }, c.groups.map(g => h('section', null, h('h4', null, g.name),
          h('dl', null, g.items.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v))))))),
        c.run && c.run.length ? h('section', { class: 'run' }, h('h4', null, 'Reproduction'),
          h('ul', null, c.run.map(cmd => {
            const btn = h('button', { type: 'button', class: 'btn', onclick: async () => {
              try { await navigator.clipboard.writeText(cmd); btn.textContent = 'Copied'; } catch { btn.textContent = 'Select to copy'; }
              setTimeout(() => { btn.textContent = 'Copy'; }, 1600);
            } }, 'Copy');
            return h('li', null, h('span', { class: 'cmd' }, cmd), btn);
          }))) : null,
        h('p', { class: 'stack' }, h('span', null, 'Software'), c.stack));
    };
    const bar = projectChips(W.code, W.code[0].project, show);
    pickers.code = bar.select; show(W.code[0].project);
    return [bar, view];
  }

  function manuscripts() {
    const st = W.stages;
    return h('ol', { class: 'manuscripts' }, W.manuscripts.map(m => h('li', null,
      h('div', { class: 'ms-text' }, h('h4', null, m.title), h('p', null, m.note)),
      h('div', { class: 'track', role: 'img', 'aria-label': `Stage: ${st[m.stage]}` },
        h('ol', { style: `--n:${st.length}` }, st.map((s, i) => h('li', { class: i < m.stage ? 'done' : i === m.stage ? 'current' : '' }, h('span', null, s))))))));
  }

  function directions() {
    const list = h('ol', { class: 'ideas' });
    const show = id => list.replaceChildren(...W.ideas.filter(i => id === 'all' || i.project === id).map(i => h('li', null,
      h('p', { class: 'wb-status' }, shortOf(i.project)),
      h('h4', null, i.title),
      h('p', null, i.why),
      h('p', { class: 'idea-next' }, h('span', null, 'Proposed next step'), i.next))));
    show('all');
    return [projectChips(W.ideas, 'all', show, true), list];
  }

  function publications() {
    const B = W.publications;
    const auth = a => (a || []).map((x, i) => [i ? ', ' : '', x === 'S. K. Singh' ? h('strong', null, x) : x]);
    const ids = a => [a.doi && link(`https://doi.org/${a.doi}`, 'DOI'), a.arxiv && link(`https://arxiv.org/abs/${a.arxiv}`, `arXiv:${a.arxiv}`)].filter(Boolean);
    const item = (title, line, extra) => h('li', null, h('h4', null, title), line && h('p', { class: 'cv-sub' }, line), extra && extra.length ? h('p', { class: 'pub-ids' }, extra.map((x, i) => [i ? '  ' : '', x])) : null);
    return [
      h('dl', { class: 'results pub-counts' },
        [[B.articles.length, 'journal articles'], [B.preprints.length, 'preprints'], [B.in_review.length, 'manuscripts under review or in preparation'], [B.talks.length, 'conference talks and posters']]
          .map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v)))),
      h('h3', { class: 'dossier-h3' }, 'Journal articles'),
      h('ol', { class: 'pubs' }, B.articles.map(a => item(a.title, [auth(a.authors), '. ', h('em', null, a.venue), a.volume ? ` ${a.volume}` : '', a.pages ? `, ${a.pages}` : '', ` (${a.year})`], ids(a)))),
      h('h3', { class: 'dossier-h3' }, 'Preprints'),
      h('ol', { class: 'pubs' }, B.preprints.map(a => item(a.title, [auth(a.authors), a.status ? `. ${a.status}` : '', a.year ? ` (${a.year})` : ''], ids(a)))),
      h('h3', { class: 'dossier-h3' }, 'Under review and in preparation'),
      h('ol', { class: 'pubs' }, B.in_review.map(a => item(a.title, a.status || 'In preparation'))),
      h('h3', { class: 'dossier-h3' }, 'Talks'),
      h('ol', { class: 'pubs' }, B.talks.map(t => item(t.title, `${t.kind || 'Talk'}, ${t.event}, ${t.place} (${t.year})`)))
    ];
  }

  function honours() {
    const P = W.profile;
    return [
      h('ol', { class: 'cv' }, P.honours.map(x => entry(x.year, x.title, x.org))),
      h('h3', { class: 'dossier-h3' }, 'Research funding'),
      h('ol', { class: 'cv' }, P.funding.map(f => entry(f.amount, f.source, f.for))),
      P.training && P.training.length ? [h('h3', { class: 'dossier-h3' }, 'Schools and training'), h('ul', { class: 'plain-list' }, P.training.map(t => h('li', null, t)))] : null
    ];
  }

  const skills = () => h('dl', { class: 'skills' }, W.profile.stack.map(s => h('div', null, h('dt', null, s.area), h('dd', null, s.items))));

  /* ---------- assembly ---------- */
  const SECTIONS = [
    ['summary', 'Summary', summary],
    ['education', 'Education', education],
    ['research', 'Research appointments', () => appointments(W.profile.appointments)],
    ['engineering', 'Engineering appointments', () => appointments(W.profile.engineering)],
    ['projects', 'Current research', projects],
    ['workflows', 'Methods and workflows', workflows],
    ['code', 'Code', code],
    ['manuscripts', 'Manuscripts in preparation', manuscripts],
    ['directions', 'Research directions', directions],
    ['publications', 'Publications and talks', publications],
    ['honours', 'Honours and funding', honours],
    ['skills', 'Skills and tools', skills]
  ];

  function jump(id, project) {
    if (project && pickers[id]) pickers[id](project);
    document.getElementById(`pf-${id}`).scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  }

  let spy = null;
  function render() {
    titleEl.textContent = W.title;
    noteEl.textContent = W.note;
    $('[data-wb-updated]').textContent = W.updated ? `Updated ${W.updated}` : '';
    toc.replaceChildren(); body.replaceChildren();
    SECTIONS.forEach(([id, label, build], i) => {
      const n = i + 1;
      toc.append(h('li', null, h('a', { href: `#pf-${id}`, 'data-id': id, onclick: e => { e.preventDefault(); jump(id); history.replaceState(null, '', `#pf-${id}`); } }, h('span', null, n), label)));
      body.append(h('section', { class: 'dossier-section', id: `pf-${id}`, 'aria-labelledby': `pf-${id}-h` },
        h('h2', { id: `pf-${id}-h` }, h('span', { class: 'sec-n' }, n), label), build()));
    });
    if (window.InspireLive) window.InspireLive(body);
    spy?.disconnect();
    const links = [...toc.querySelectorAll('a')];
    spy = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      links.forEach(a => a.toggleAttribute('aria-current', a.dataset.id === en.target.id.slice(3)));
    }), { rootMargin: '-20% 0px -70% 0px' });
    body.querySelectorAll('.dossier-section').forEach(s => spy.observe(s));
    form.hidden = true; meta.hidden = false; bench.hidden = false;
    document.documentElement.classList.add('portfolio-open');
  }

  function lock() {
    W = null; spy?.disconnect(); input.value = ''; status.textContent = '';
    toc.replaceChildren(); body.replaceChildren();
    [titleEl.textContent, noteEl.textContent] = locked;
    bench.hidden = true; meta.hidden = true; form.hidden = false;
    document.documentElement.classList.remove('portfolio-open');
    window.scrollTo(0, 0); input.focus();
  }
  $('[data-wb-lock]').addEventListener('click', lock);
  $('[data-wb-print]').addEventListener('click', () => window.print());

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    status.textContent = 'Opening…'; btn.disabled = true;
    try {
      W = await decrypt(input.value, new Uint8Array(await fetchBytes(SRC)));
      status.textContent = ''; input.value = '';
      render();
    } catch (err) {
      W = null;
      status.textContent = typeof err === 'number' ? 'The portfolio is not available at the moment.' : 'The access code is not correct.';
      input.select();
    } finally { btn.disabled = false; }
  });
})();

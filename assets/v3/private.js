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
  const body = $('[data-wb-panels]');
  const subnav = $('[data-wb-toc]');
  const meta = $('[data-wb-meta]');
  const titleEl = $('[data-wb-title]'), noteEl = $('[data-wb-note]');
  const locked = [titleEl.textContent, noteEl.textContent];
  const ASSET_ROOT = (document.documentElement.dataset.rootPrefix || (/^https?:$/i.test(location.protocol) ? '/' : ''));
  const SRC = ASSET_ROOT + 'assets/private/workspace.bin';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const SVG = 'http://www.w3.org/2000/svg';

  /* ---------- crypto ---------- */
  const fetchBytes = url => fetch(url, { cache: 'no-store' }).then(r => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)));
  async function decrypt(password, buf) {
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: buf.slice(0, 16), iterations: 310000, hash: 'SHA-256' }, material, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: buf.slice(16, 28) }, key, buf.slice(28))));
  }

  /* ---------- DOM helpers ---------- */
  function build(ns, tag, attrs, kids) {
    const el = ns ? document.createElementNS(ns, tag) : document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') el.setAttribute('class', v);
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false && kid !== '') el.append(kid.nodeType ? kid : String(kid));
    return el;
  }
  const h = (tag, attrs, ...kids) => build(null, tag, attrs, kids);
  const s = (tag, attrs, ...kids) => build(SVG, tag, attrs, kids);
  const results = rows => h('dl', { class: 'results' }, rows.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v))));

  let W = null;
  const KIND = { input: 'Input', compute: 'Computation', check: 'Check', result: 'Result' };

  /* ---------- workflow diagram ---------- */
  const NW = 140, NH = 62, CG = 30, RG = 30, PAD = 14, LH = 16;

  function wrap(text, max) {
    const lines = [''];
    for (const w of text.split(' ')) {
      const cur = lines[lines.length - 1];
      if ((cur + ' ' + w).trim().length > max && cur) lines.push(w); else lines[lines.length - 1] = (cur + ' ' + w).trim();
    }
    return lines.slice(0, 3);
  }

  function diagram(project) {
    const { nodes, edges } = project.flow;
    const pos = {};
    const cols = Math.max(...nodes.map(n => n.col)) + 1, rows = Math.max(...nodes.map(n => n.row));
    nodes.forEach(n => { pos[n.id] = { x: PAD + n.col * (NW + CG), y: PAD + n.row * (NH + RG) }; });
    const width = PAD * 2 + cols * NW + (cols - 1) * CG;
    const height = PAD * 2 + NH + rows * (NH + RG) + (edges.some(e => e[2] === 'loop') ? 34 : 0);
    const uid = `flow-${project.id}`;

    const svg = s('svg', { class: 'flow', viewBox: `0 0 ${width} ${height}`, width, height, style: `max-width:${width}px`, role: 'group', 'aria-label': `Workflow: ${project.title}` },
      s('defs', null, s('marker', { id: `${uid}-a`, viewBox: '0 0 8 8', refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, s('path', { d: 'M0 0 L8 4 L0 8 z', class: 'arrow' }))));

    const edgeEls = edges.map(([a, b, kind]) => {
      const A = pos[a], B = pos[b];
      let d;
      if (kind === 'loop') {
        const ax = A.x + NW / 2, bx = B.x + NW / 2, yb = Math.max(A.y, B.y) + NH, dip = yb + 30;
        d = `M${ax} ${A.y + NH} C${ax} ${dip} ${bx} ${dip} ${bx} ${B.y + NH + 1}`;
      } else if (A.x === B.x) {
        const x = A.x + NW / 2, up = B.y < A.y;
        const y1 = up ? A.y : A.y + NH, y2 = up ? B.y + NH + 2 : B.y - 2;
        d = `M${x} ${y1} L${x} ${y2}`;
      } else {
        const x1 = A.x + NW, y1 = A.y + NH / 2, x2 = B.x - 2, y2 = B.y + NH / 2, dx = Math.max(18, (x2 - x1) / 2);
        d = `M${x1} ${y1} C${x1 + dx} ${y1} ${x2 - dx} ${y2} ${x2} ${y2}`;
      }
      const g = s('g', { class: `edge${kind === 'loop' ? ' loop' : ''}`, 'data-a': a, 'data-b': b },
        s('path', { d, class: 'edge-line', 'marker-end': `url(#${uid}-a)` }),
        s('path', { d, class: 'edge-flow' }));
      svg.append(g);
      return g;
    });

    const nodeEls = nodes.map(n => {
      const { x, y } = pos[n.id];
      const lines = wrap(n.label, 19);
      const ty = y + NH / 2 - ((lines.length - 1) * LH) / 2 + 4;
      const g = s('g', { class: `fnode k-${n.kind}`, 'data-id': n.id, tabindex: 0, role: 'button', 'aria-label': `${KIND[n.kind]}: ${n.label}` },
        s('rect', { x, y, width: NW, height: NH, rx: 3 }),
        n.kind === 'input' ? s('rect', { class: 'tick', x, y, width: 3, height: NH }) : null,
        s('text', { x: x + NW / 2, y: ty, 'text-anchor': 'middle' }, lines.map((l, i) => s('tspan', { x: x + NW / 2, dy: i ? LH : 0 }, l))));
      svg.append(g);
      return g;
    });

    const detail = h('div', { class: 'flow-detail', 'aria-live': 'polite' });
    function select(id) {
      const n = nodes.find(x => x.id === id);
      nodeEls.forEach(g => g.classList.toggle('on', g.dataset.id === id));
      edgeEls.forEach(g => g.classList.toggle('hot', g.dataset.a === id || g.dataset.b === id));
      detail.replaceChildren(...[
        h('p', { class: `flow-kind k-${n.kind}` }, h('i', { 'aria-hidden': 'true' }), KIND[n.kind]),
        h('h5', null, n.label),
        h('p', { class: 'flow-text' }, n.text),
        n.check ? h('p', { class: 'flow-check' }, h('span', null, 'Check'), n.check) : null,
        n.scripts ? h('p', { class: 'flow-scripts' }, h('span', null, 'Scripts'), n.scripts.map(x => h('code', null, x))) : null].filter(Boolean));
    }
    nodeEls.forEach(g => {
      g.addEventListener('click', () => { stop(); select(g.dataset.id); });
      g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); stop(); select(g.dataset.id); } });
    });

    const order = [...nodes].sort((a, b) => a.col - b.col || a.row - b.row).map(n => n.id);
    let timer = null;
    const trace = h('button', { type: 'button', class: 'btn' }, 'Step through the workflow');
    function stop() { clearInterval(timer); timer = null; trace.textContent = 'Step through the workflow'; svg.classList.remove('tracing'); }
    trace.addEventListener('click', () => {
      if (timer) return stop();
      let i = 0; select(order[0]); svg.classList.add('tracing'); trace.textContent = 'Stop';
      timer = setInterval(() => { i += 1; if (i >= order.length) return stop(); select(order[i]); }, 1400);
    });
    select(order[0]);

    const legend = h('ul', { class: 'flow-legend', 'aria-label': 'Legend' },
      Object.entries(KIND).map(([k, v]) => h('li', { class: `k-${k}` }, h('i', { 'aria-hidden': 'true' }), v)));
    const frame = h('div', { class: 'flow-frame' }, h('div', { class: 'flow-scroll' }, svg));
    return h('div', { class: 'flow-block' },
      h('div', { class: 'flow-bar' }, legend, trace),
      frame, detail);
  }

  /* ---------- sections ---------- */
  function proof() {
    return h('section', { class: 'pf-proof', 'aria-label': 'At a glance' },
      h('dl', { class: 'proof-grid' }, W.proof.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v)))),
      W.statement ? h('p', { class: 'proof-note' }, W.statement) : null);
  }

  function capabilities() {
    return h('ol', { class: 'caps' }, W.capabilities.map(c => h('li', null,
      h('div', { class: 'cap-head' }, h('h3', null, c.area)),
      h('p', { class: 'cap-how' }, c.how),
      h('dl', { class: 'cap-ev' }, c.evidence.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v)))))));
  }

  function cases() {
    const index = h('ol', { class: 'case-index' }, W.projects.map(p => h('li', null,
      h('a', { href: `#case-${p.id}` },
        h('span', { class: 'ci-domain' }, p.domain),
        h('strong', null, p.results[0][0]),
        h('span', { class: 'ci-metric' }, p.results[0][1]),
        h('span', { class: 'ci-title' }, p.title)))));
    const files = W.projects.map((p, i) => h('article', { class: 'case', id: `case-${p.id}` },
      h('header', { class: 'case-head' },
        h('p', { class: 'case-meta' }, h('span', null, `Case ${i + 1} of ${W.projects.length}`), h('span', null, p.status)),
        h('h3', null, p.title),
        h('p', { class: 'case-problem' }, p.problem)),
      results(p.results),
      diagram(p),
      h('p', { class: 'case-foot' }, h('span', null, 'Software'), p.stack, p.public ? h('a', { href: p.public }, 'Public summary') : null)));
    return [index, files];
  }

  function code() {
    return h('div', { class: 'code-list' }, W.code.map(c => {
      return h('article', { class: 'wb-code', id: `code-${c.project}` },
        h('h3', null, c.title),
        h('p', { class: 'wb-lede' }, c.summary),
        results(c.facts),
        h('div', { class: 'code-groups' }, c.groups.map(g => h('section', null, h('h4', null, g.name),
          h('dl', null, g.items.map(([k, v]) => h('div', null, h('dt', null, k), h('dd', null, v))))))),
        c.run && c.run.length ? h('section', { class: 'run' }, h('h4', null, 'Reproduction'),
          h('ul', null, c.run.map(cmd => {
            const btn = h('button', { type: 'button', class: 'btn' }, 'Copy');
            btn.addEventListener('click', async () => {
              try { await navigator.clipboard.writeText(cmd); btn.textContent = 'Copied'; } catch { btn.textContent = 'Select to copy'; }
              setTimeout(() => { btn.textContent = 'Copy'; }, 1600);
            });
            return h('li', null, h('code', { class: 'cmd' }, cmd), btn);
          }))) : null,
        h('p', { class: 'stack' }, h('span', null, 'Software'), c.stack));
    }));
  }

  function manuscripts() {
    const st = W.stages;
    return h('ol', { class: 'manuscripts' }, W.manuscripts.map(m => h('li', null,
      h('div', { class: 'ms-text' }, h('h3', null, m.title), h('p', null, m.note)),
      h('div', { class: 'track', role: 'img', 'aria-label': `Stage: ${st[m.stage]}` },
        h('ol', { style: `--n:${st.length}` }, st.map((x, i) => h('li', { class: i < m.stage ? 'done' : i === m.stage ? 'current' : '' }, h('span', null, x))))))));
  }

  /* Grouped by project, so each project name appears once. */
  function directions() {
    const groups = W.projects.filter(p => W.ideas.some(i => i.project === p.id));
    return h('div', { class: 'dir-groups' }, groups.map(p => h('section', { class: 'dir-group' },
      h('header', { class: 'dir-head' }, h('h3', null, h('a', { href: `#case-${p.id}` }, p.title)), h('p', null, (n => `${n} open ${n === 1 ? 'problem' : 'problems'}`)(W.ideas.filter(i => i.project === p.id).length))),
      h('ol', { class: 'ideas' }, W.ideas.filter(i => i.project === p.id).map(i => h('li', null,
        h('h4', null, i.title),
        h('p', null, i.why),
        h('p', { class: 'idea-next' }, h('span', null, 'Proposed next step'), i.next)))))));
  }

  function impact() {
    const I = W.impact, total = I.funding.reduce((a, f) => a + f.amount, 0);
    const inr = n => '₹' + n.toLocaleString('en-GB');
    return [
      h('div', { class: 'fund' },
        h('p', { class: 'fund-total' }, h('strong', null, inr(total)), `competitive research funding from ${I.funding.length} awards`),
        h('div', { class: 'fund-bar', role: 'img', 'aria-label': I.funding.map(f => `${inr(f.amount)} from ${f.source}`).join('; ') },
          I.funding.map((f, i) => h('span', { class: `f${i}`, style: `flex-grow:${f.amount}` }))),
        h('ol', { class: 'fund-list' }, I.funding.map((f, i) => h('li', null,
          h('i', { class: `f${i}`, 'aria-hidden': 'true' }),
          h('strong', null, inr(f.amount)),
          h('span', null, `${f.source}. ${f.for}.`),
          h('em', null, `${Math.round((100 * f.amount) / total)}%`))))),
      h('dl', { class: 'impact-grid' }, I.figures.map(([v, l]) => h('div', null, h('dt', null, l), h('dd', null, v))))
    ];
  }

  const SECTIONS = [
    ['methods', 'Methods and results', 'The methods behind the projects below and the results each produced.', capabilities],
    ['projects', 'Case files', 'Seven case files, each with its workflow. Select a step to see the method, the check applied and the code used.', cases],
    ['code', 'Code and reproduction', 'How the analyses are packaged so that every number can be regenerated.', code],
    ['manuscripts', 'Manuscripts in preparation', null, manuscripts],
    ['impact', 'Funding and impact', null, impact],
    ['directions', 'Research directions', 'Open problems that follow directly from the work above.', directions]
  ];

  let spy = null;
  function render() {
    titleEl.textContent = W.title;
    noteEl.textContent = W.note;
    $('[data-wb-updated]').textContent = W.updated ? `Updated ${W.updated}` : '';
    subnav.replaceChildren(); body.replaceChildren(proof());
    SECTIONS.forEach(([id, label, lede, make]) => {
      subnav.append(h('li', null, h('a', { href: `#pf-${id}`, 'data-id': id }, label)));
      body.append(h('section', { class: 'pf-section', id: `pf-${id}`, 'aria-labelledby': `pf-${id}-h` },
        h('div', { class: 'section-head' }, h('h2', { class: 'section-title', id: `pf-${id}-h` }, label)),
        lede ? h('p', { class: 'pf-lede' }, lede) : null,
        make()));
    });
    spy?.disconnect();
    const links = [...subnav.querySelectorAll('a')];
    spy = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) links.forEach(a => a.toggleAttribute('aria-current', a.dataset.id === en.target.id.slice(3)));
    }), { rootMargin: '-30% 0px -60% 0px' });
    body.querySelectorAll('.pf-section').forEach(x => spy.observe(x));

    /* One orchestrated moment per diagram: the edges draw in when it enters view. */
    if (!reduce && 'IntersectionObserver' in window) {
      const io = new IntersectionObserver(entries => entries.forEach(en => {
        if (!en.isIntersecting) return;
        en.target.classList.add('drawn'); io.unobserve(en.target);
      }), { threshold: 0.35 });
      body.querySelectorAll('.flow').forEach(f => { f.classList.add('draw'); io.observe(f); });
    }
    form.hidden = true; meta.hidden = false; bench.hidden = false;
  }

  function lock() {
    W = null; spy?.disconnect(); input.value = ''; status.textContent = '';
    subnav.replaceChildren(); body.replaceChildren();
    [titleEl.textContent, noteEl.textContent] = locked;
    bench.hidden = true; meta.hidden = true; form.hidden = false;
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

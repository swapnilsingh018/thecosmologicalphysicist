/* Periastra Operations Console — Client-side WebCrypto decryption & interactive map.
   No plaintext operational state is stored on the server; passphrase never leaves the browser. */
(() => {
  'use strict';

  const form = document.querySelector('[data-os-form]');
  const root = document.querySelector('[data-os-stage]');
  const lockWrap = document.querySelector('[data-os-locked]');
  const statusEl = document.querySelector('[data-os-status]');
  if (!form || !root) return;

  const SRC = 'assets/private/skilltree_os.bin';
  const pwInput = form.querySelector('input[type="password"]');
  const SVG_NS = 'http://www.w3.org/2000/svg';

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  async function decryptBlob(password, buf) {
    const raw = new TextEncoder().encode(password);
    const keyMat = await crypto.subtle.importKey('raw', raw, 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey(
      { name: 'PBKDF2', salt: buf.slice(0, 16), iterations: 310000, hash: 'SHA-256' },
      keyMat,
      { name: 'AES-GCM', length: 256 },
      false,
      ['decrypt']
    );
    const plain = await crypto.subtle.decrypt(
      { name: 'AES-GCM', iv: buf.slice(16, 28) },
      key,
      buf.slice(28)
    );
    return JSON.parse(new TextDecoder().decode(plain));
  }

  function stripFrontmatter(md) {
    const s = String(md || '');
    return s.replace(/^---[\s\S]*?---\s*/m, '').trim();
  }

  function extractPostCopy(md) {
    const clean = stripFrontmatter(md);
    const m = clean.match(/##\s*(?:LinkedIn \/ X draft|Draft message[^\n]*)\s*\n+([\s\S]*?)(?:\n+##\s|$)/i);
    return (m ? m[1] : clean).trim();
  }

  const ICONS = {
    laptop_a: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M2 20h20"/>',
    laptop_b: '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6v6H9z"/>',
    github: '<circle cx="12" cy="12" r="9"/><path d="M9 17v-3a3 3 0 0 1 6 0v3"/>',
    pypi: '<path d="M12 2l8 4.5v11L12 22l-8-4.5v-11z"/><path d="M12 12l8-4.5M12 12v10M12 12L4 7.5"/>',
    inspire: '<circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/>',
    sqlite: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/>',
    gmail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    gcalendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/>',
    notion: '<path d="M4 5h16v14H4z"/><path d="M8 15V9l8 6V9"/>',
    zapier: '<path d="M12 2v20M2 12h20M5 5l14 14M19 5L5 19"/>',
    stripe: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M2 10h20"/>',
    cloudflare: '<path d="M6 18h12a4 4 0 0 0 0-8 5 5 0 0 0-9.7-1.5A3.5 3.5 0 0 0 6 18z"/>'
  };

  let activeFilter = 'all';
  let activeTab = 'map';
  let selectedQueueIdx = 0;
  let selectedWfFile = 'knowledge/brand-voice.md';
  const reviewedKeys = new Set();

  function matchesFilter(item) {
    if (activeFilter === 'all') return true;
    if (activeFilter === 'active') return item.status === 'active';
    if (activeFilter === 'command') return /Command/i.test(item.runs_on || '');
    if (activeFilter === 'compute') return /Compute/i.test(item.runs_on || '');
    if (activeFilter === 'cloud') return /Cloud/i.test(item.runs_on || '');
    if (activeFilter === 'approval') return Boolean(item.approval_required);
    return true;
  }

  function renderConsole(STATE) {
    const sb = STATE.scoreboard;
    root.hidden = false;
    if (lockWrap) lockWrap.hidden = true;

    root.innerHTML = `
      <div class="st-os-root">
        <div class="st-os-wrap">
          <div class="st-hero">
            <span class="st-hero-eyebrow"><span class="st-pulse-dot"></span>Periastra Operations · Private Session</span>
            <h2 class="st-hero-title">Periastra Operations Architecture</h2>
            <p class="st-hero-sub">${esc(STATE.owner)} · ${esc(STATE.location)} · ${sb.active_agents}/${sb.total_agents} active workflows · ${sb.knowledge_docs} reference policies · ${sb.hours_week}/${sb.hours_week_cap}h weekly cap</p>

            <div class="st-tabs" role="tablist" data-st-tabs>
              <button type="button" class="st-tab is-active" data-tab="map" role="tab">Architecture Map</button>
              <button type="button" class="st-tab" data-tab="brief" role="tab">Daily Brief &amp; Sign-Off (${STATE.pending_approvals.length})</button>
              <button type="button" class="st-tab" data-tab="playbooks" role="tab">Playbooks (${STATE.workflows.length})</button>
              <button type="button" class="st-tab" data-st-lock>Lock Session</button>
            </div>

            <div class="st-hero-controls" data-st-filters>
              <button type="button" class="st-filter-btn is-active" data-f="all">All Units (${sb.total_agents + sb.knowledge_docs})</button>
              <button type="button" class="st-filter-btn" data-f="active">Active (${sb.active_agents})</button>
              <button type="button" class="st-filter-btn" data-f="command">Command Node</button>
              <button type="button" class="st-filter-btn" data-f="compute">Compute Node</button>
              <button type="button" class="st-filter-btn" data-f="cloud">Cloud CI</button>
              <button type="button" class="st-filter-btn" data-f="approval">Requires Sign-Off</button>
            </div>
          </div>

          <!-- VIEW 1: ARCHITECTURE MAP -->
          <div class="st-view" data-view="map">
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Connected Surfaces</h3>
                <span class="st-panel-meta">${STATE.connections.filter(c => c.status === 'connected').length} active · ${STATE.connections.filter(c => c.status !== 'connected').length} ready</span>
              </div>
              <div class="st-inputs-row" data-st-inputs></div>
            </section>

            <section class="st-arch-stage">
              <div class="st-top-card" data-st-top></div>
              <div class="st-left-col" data-st-left></div>
              <div class="st-panel st-const-panel st-center-const">
                <svg data-st-svg viewBox="0 0 680 620" role="img" aria-label="Periastra operations radial workflow map"></svg>
                <div class="st-hover-readout" data-st-hover>Hover or click any cluster hub or node to inspect its workflow playbook.</div>
              </div>
              <div class="st-right-col" data-st-right></div>
              <div class="st-bottom-card" data-st-bottom></div>
            </section>

            <section class="st-deck">
              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">01 · Scoreboard</h3>
                  <span class="st-panel-meta">Updated ${esc(STATE.generated_at)}</span>
                </div>
                <div class="st-kpi-grid" data-st-kpis></div>
                <div class="st-gauge"><div class="st-gauge-fill" style="width:${Math.min(100, sb.hours_week_pct)}%"></div></div>
              </div>

              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">02 · Sign-Off Queue</h3>
                  <button type="button" class="st-sm-btn" data-jump-brief>Open Daily Brief →</button>
                </div>
                <div class="st-role-matrix">
                  <div class="st-role-box"><strong>Command Node</strong><span>Intake, scoping, publishing &amp; approvals</span></div>
                  <div class="st-role-box"><strong>Compute Node</strong><span>CFD, verification suites &amp; hourly builds</span></div>
                  <div class="st-role-box"><strong>Client Intake</strong><span>Vetted technical briefs under mutual NDA</span></div>
                  <div class="st-role-box"><strong>Morning Cadence</strong><span>08:30 CET · 15-minute review window</span></div>
                </div>
                <div class="st-queue-list" data-st-queue></div>
              </div>

              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">03 · Activity Log</h3>
                  <span class="st-panel-meta">Per-node append-only ledger</span>
                </div>
                <div class="st-log-list" data-st-logs></div>
              </div>

              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">04 · Workflow Index</h3>
                  <span class="st-panel-meta" data-st-wfcount></span>
                </div>
                <input class="st-wf-search" data-st-search type="search" placeholder="Filter 48 playbooks (e.g. rlvr, openfoam, compute, pricing, visa)...">
                <div class="st-wf-cols" data-st-wfs></div>
              </div>
            </section>

            <div class="st-dock" data-st-dock></div>
          </div>

          <!-- VIEW 2: DAILY BRIEF & SIGN-OFF -->
          <div class="st-view" data-view="brief" hidden>
            <div class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Morning Review Queue · Ready-to-Send Drafts</h3>
                <span class="st-panel-meta">Copy clean text directly into LinkedIn or Gmail · For live database writes, open local http://127.0.0.1:8787</span>
              </div>
              <div class="st-split">
                <div class="st-split-list" data-brief-list></div>
                <div class="st-reader" data-brief-reader></div>
              </div>
            </div>
          </div>

          <!-- VIEW 3: PLAYBOOKS SPLIT-PANE READER -->
          <div class="st-view" data-view="playbooks" hidden>
            <div class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Documented Workflows &amp; Shared Knowledge Base</h3>
                <span class="st-panel-meta">${STATE.workflows.length} markdown specifications</span>
              </div>
              <input class="st-wf-search" data-pb-search type="search" placeholder="Search playbooks by cluster, node, or topic...">
              <div class="st-split">
                <div class="st-split-list" data-pb-list></div>
                <div class="st-reader" data-pb-reader></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="st-modal-bg" data-st-modal role="dialog" aria-modal="true">
        <div class="st-modal">
          <div class="st-modal-head">
            <h3 data-st-mtitle>Workflow</h3>
            <button type="button" class="st-sm-btn" data-st-mclose>Close (Esc)</button>
          </div>
          <div class="st-modal-body" data-st-mbody></div>
          <div class="st-modal-foot">
            <span data-st-mmeta></span>
            <div style="display:flex;gap:8px">
              <button type="button" class="st-sm-btn is-primary" data-st-mcopytxt hidden>Copy clean text</button>
              <button type="button" class="st-sm-btn" data-st-mcopy hidden>Copy approve command</button>
            </div>
          </div>
        </div>
      </div>
    `;

    const q = sel => root.querySelector(sel);
    let modalCmd = '';
    let modalCleanText = '';

    const openModal = (title, body, meta = '', cmd = '', cleanText = '') => {
      q('[data-st-mtitle]').textContent = title;
      q('[data-st-mbody]').textContent = body;
      q('[data-st-mmeta]').textContent = meta;
      modalCmd = cmd;
      modalCleanText = cleanText;
      q('[data-st-mcopy]').hidden = !cmd;
      q('[data-st-mcopytxt]').hidden = !cleanText;
      q('[data-st-modal]').classList.add('open');
    };
    q('[data-st-mclose]').onclick = () => q('[data-st-modal]').classList.remove('open');
    q('[data-st-modal]').onclick = e => { if (e.target === q('[data-st-modal]')) q('[data-st-modal]').classList.remove('open'); };
    q('[data-st-mcopy]').onclick = async () => {
      if (!modalCmd) return;
      try { await navigator.clipboard.writeText(modalCmd); q('[data-st-mcopy]').textContent = 'Copied'; setTimeout(() => { q('[data-st-mcopy]').textContent = 'Copy approve command'; }, 1400); } catch {}
    };
    q('[data-st-mcopytxt]').onclick = async () => {
      if (!modalCleanText) return;
      try { await navigator.clipboard.writeText(modalCleanText); q('[data-st-mcopytxt]').textContent = 'Copied text'; setTimeout(() => { q('[data-st-mcopytxt]').textContent = 'Copy clean text'; }, 1400); } catch {}
    };
    document.addEventListener('keydown', e => { if (e.key === 'Escape') q('[data-st-modal]')?.classList.remove('open'); });

    function switchTab(name) {
      activeTab = name;
      root.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('is-active', b.dataset.tab === name));
      root.querySelectorAll('[data-view]').forEach(v => { v.hidden = v.dataset.view !== name; });
      q('[data-st-filters]').hidden = name !== 'map';
      if (name === 'brief') renderBriefView();
      if (name === 'playbooks') renderPlaybooksView(q('[data-pb-search]').value);
    }

    q('[data-st-tabs]').addEventListener('click', e => {
      const btn = e.target.closest('[data-tab]');
      if (btn) switchTab(btn.dataset.tab);
    });
    q('[data-jump-brief]').onclick = () => switchTab('brief');

    q('[data-st-lock]').onclick = () => {
      root.innerHTML = '';
      root.hidden = true;
      if (lockWrap) lockWrap.hidden = false;
      pwInput.value = '';
      statusEl.textContent = 'Session locked.';
      pwInput.focus();
    };

    // Inputs strip + bottom dock
    q('[data-st-inputs]').innerHTML = STATE.connections.map(c => `
      <div class="st-input-tile" title="${esc(c.detail)}">
        <span class="st-input-icon" style="color:${c.status === 'connected' ? '#54ba91' : '#ebb568'}">
          <svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[c.id] || ICONS.sqlite}</svg>
        </span>
        <div class="st-input-copy">
          <span class="st-input-name">${esc(c.name)}</span>
          <span class="st-input-sub"><span class="st-dot ${esc(c.status)}"></span>${esc(c.category)}</span>
        </div>
      </div>
    `).join('');

    q('[data-st-dock]').innerHTML = STATE.connections.map(c => `
      <div class="st-dock-item" title="${esc(c.detail)}">
        <span class="st-dot ${esc(c.status)}"></span>${esc(c.name)}
      </div>
    `).join('');

    // KPIs
    const kpis = [
      ['Active Workflows', `${sb.active_agents} / ${sb.total_agents}`, 'Wave 1 running'],
      ['Pending Sign-Off', `${sb.pending_signoffs}`, 'in review queue'],
      ['Posts Queued', `${sb.posts_queued}`, `${sb.posts_approved} approved`],
      ['Opportunities', `${sb.opportunities_scored}`, `${sb.active_leads} active leads`],
      ['Weekly Hours', `${sb.hours_week}h`, `of ${sb.hours_week_cap}h cap`],
      ['Recorded Runs', `${sb.agent_runs}`, 'ledger entries']
    ];
    q('[data-st-kpis]').innerHTML = kpis.map(([l, v, s]) => `
      <div class="st-kpi"><span class="st-kpi-lbl">${esc(l)}</span><div class="st-kpi-val">${esc(v)}</div><div class="st-kpi-sub">${esc(s)}</div></div>
    `).join('');

    // Overview Queue
    const qBox = q('[data-st-queue]');
    if (!STATE.pending_approvals.length) {
      qBox.innerHTML = '<div class="st-kpi-sub" style="padding:8px">Queue clear. No items pending sign-off.</div>';
    } else {
      STATE.pending_approvals.forEach((item, idx) => {
        const row = document.createElement('div');
        row.className = 'st-q-item';
        row.innerHTML = `<div><strong>${esc(item.kind)}: ${esc(item.title)}</strong><span>${esc(item.meta)}</span></div>`;
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'st-sm-btn';
        b.textContent = 'Review';
        b.onclick = () => { selectedQueueIdx = idx; switchTab('brief'); };
        row.appendChild(b);
        qBox.appendChild(row);
      });
    }

    // Logs
    q('[data-st-logs]').innerHTML = STATE.agent_log.map(l => `
      <div class="st-log-row">
        <span class="st-log-ts">${esc((l.timestamp || '').slice(11, 19))}</span>
        <span class="st-log-ag">${esc(l.agent_id)}</span>
        <span class="st-log-msg">${esc(l.summary)}</span>
        <span class="st-badge st-b-${esc(l.status)}">${esc((l.status || '').replace(/_/g, ' '))}</span>
      </div>
    `).join('');

    // Brief Split View
    function renderBriefView() {
      const listEl = q('[data-brief-list]');
      const readerEl = q('[data-brief-reader]');
      listEl.innerHTML = '';
      if (!STATE.pending_approvals.length) {
        listEl.innerHTML = '<div class="st-kpi-sub" style="padding:10px">No drafts waiting for sign-off.</div>';
        readerEl.innerHTML = '<div class="st-kpi-sub">All caught up.</div>';
        return;
      }
      if (selectedQueueIdx >= STATE.pending_approvals.length) selectedQueueIdx = 0;

      STATE.pending_approvals.forEach((item, idx) => {
        const key = `${item.table}:${item.id}`;
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'st-list-card' + (idx === selectedQueueIdx ? ' is-selected' : '') + (reviewedKeys.has(key) ? ' is-checked' : '');
        card.innerHTML = `<strong>${esc(item.kind)} · ${esc(item.title)}</strong><span>${esc(item.meta)}${reviewedKeys.has(key) ? ' · reviewed' : ''}</span>`;
        card.onclick = () => { selectedQueueIdx = idx; renderBriefView(); };
        listEl.appendChild(card);
      });

      const cur = STATE.pending_approvals[selectedQueueIdx];
      const key = `${cur.table}:${cur.id}`;
      const cleanCopy = extractPostCopy(cur.preview);
      readerEl.innerHTML = `
        <div class="st-reader-head">
          <div>
            <h3>${esc(cur.kind)} — ${esc(cur.title)}</h3>
            <span class="st-panel-meta">${esc(cur.meta)}</span>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button type="button" class="st-sm-btn is-primary" data-copy-post>Copy ready-to-send text</button>
            <button type="button" class="st-sm-btn" data-copy-cmd>Copy approve CLI</button>
            <button type="button" class="st-sm-btn" data-mark-rev>${reviewedKeys.has(key) ? 'Unmark reviewed' : 'Mark reviewed'}</button>
          </div>
        </div>
        <pre class="st-reader-body">${esc(cur.preview || '(No draft preview)')}</pre>
      `;
      readerEl.querySelector('[data-copy-post]').onclick = async e => {
        try { await navigator.clipboard.writeText(cleanCopy); e.target.textContent = 'Copied text'; setTimeout(() => { e.target.textContent = 'Copy ready-to-send text'; }, 1400); } catch {}
      };
      readerEl.querySelector('[data-copy-cmd]').onclick = async e => {
        try { await navigator.clipboard.writeText(cur.cmd_approve); e.target.textContent = 'Copied CLI'; setTimeout(() => { e.target.textContent = 'Copy approve CLI'; }, 1400); } catch {}
      };
      readerEl.querySelector('[data-mark-rev]').onclick = () => {
        if (reviewedKeys.has(key)) reviewedKeys.delete(key); else reviewedKeys.add(key);
        renderBriefView();
      };
    }

    // Playbooks Split View
    function renderPlaybooksView(term = '') {
      const needle = term.trim().toLowerCase();
      const filtered = STATE.workflows.filter(w =>
        !needle ||
        w.file.toLowerCase().includes(needle) ||
        w.title.toLowerCase().includes(needle) ||
        (w.runs_on || '').toLowerCase().includes(needle) ||
        w.content.toLowerCase().includes(needle)
      );
      const listEl = q('[data-pb-list]');
      const readerEl = q('[data-pb-reader]');
      listEl.innerHTML = '';
      if (!filtered.length) {
        listEl.innerHTML = '<div class="st-kpi-sub" style="padding:10px">No matching playbooks.</div>';
        readerEl.innerHTML = '';
        return;
      }
      let current = filtered.find(w => w.file === selectedWfFile) || filtered[0];
      selectedWfFile = current.file;

      for (const w of filtered) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'st-list-card' + (w.file === current.file ? ' is-selected' : '');
        btn.innerHTML = `<strong>${esc(w.title)}</strong><span>${esc(w.file)} · ${esc(w.runs_on || 'Shared KB')} · ${esc(w.status)}</span>`;
        btn.onclick = () => { selectedWfFile = w.file; renderPlaybooksView(q('[data-pb-search]').value); };
        listEl.appendChild(btn);
      }

      readerEl.innerHTML = `
        <div class="st-reader-head">
          <div>
            <h3>${esc(current.file)}</h3>
            <span class="st-panel-meta">Node: ${esc(current.runs_on || 'Shared KB')} · Status: ${esc(current.status)} · Trigger: ${esc(current.trigger)}</span>
          </div>
          <button type="button" class="st-sm-btn" data-copy-pb>Copy markdown</button>
        </div>
        <pre class="st-reader-body">${esc(current.content)}</pre>
      `;
      readerEl.querySelector('[data-copy-pb]').onclick = async e => {
        try { await navigator.clipboard.writeText(current.content); e.target.textContent = 'Copied'; setTimeout(() => { e.target.textContent = 'Copy markdown'; }, 1400); } catch {}
      };
    }

    function makeDept(cluster, isWide = false) {
      const anyMatch = cluster.agents.some(matchesFilter);
      const el = document.createElement('div');
      el.className = 'st-dept' + (isWide ? ' is-wide' : '') + (anyMatch ? '' : ' is-dimmed');
      el.innerHTML = `
        <div class="st-dept-head">
          <span class="st-dept-title"><span class="st-dept-swatch" style="background:${esc(cluster.color)};box-shadow:0 0 10px ${esc(cluster.color)}"></span>${esc(cluster.code)} · ${esc(cluster.name)}</span>
          <span class="st-dept-count">${cluster.active_count}/${cluster.agent_count} active</span>
        </div>
        <div class="st-agent-grid"></div>
      `;
      const grid = el.querySelector('.st-agent-grid');
      for (const a of cluster.agents) {
        const hit = matchesFilter(a);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'st-agent-pill' + (activeFilter !== 'all' ? (hit ? ' is-lit' : ' is-dimmed') : '');
        btn.innerHTML = `<span>${esc(a.title)}</span><span class="st-badge st-b-${esc(a.status)}">${esc(a.status)}</span>`;
        btn.onclick = () => openModal(a.file, a.content, `Node: ${a.runs_on || 'Command Node'} · Wave ${a.wave} · Trigger: ${a.trigger} · Sign-off: ${a.approval_required ? 'Required' : 'Auto-log'}`);
        grid.appendChild(btn);
      }
      return el;
    }

    function makeKB() {
      const el = document.createElement('div');
      el.className = 'st-dept';
      el.innerHTML = `
        <div class="st-dept-head">
          <span class="st-dept-title"><span class="st-dept-swatch" style="background:#e2e8f0;box-shadow:0 0 10px #e2e8f0"></span>KB · KNOWLEDGE (SHARED)</span>
          <span class="st-dept-count">${STATE.knowledge.length} docs</span>
        </div>
        <div class="st-agent-grid"></div>
      `;
      const grid = el.querySelector('.st-agent-grid');
      for (const k of STATE.knowledge) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'st-agent-pill';
        btn.innerHTML = `<span>${esc(k.title)}</span><span class="st-badge st-b-active">shared</span>`;
        btn.onclick = () => openModal(k.file, k.content, 'Shared Policy & Reference Base');
        grid.appendChild(btn);
      }
      return el;
    }

    function drawConstellation() {
      const svg = q('[data-st-svg]');
      svg.innerHTML = '';
      const mk = (tag, attrs = {}) => {
        const el = document.createElementNS(SVG_NS, tag);
        for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
        return el;
      };

      const defs = mk('defs');
      defs.innerHTML = `
        <filter id="stGlow" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="2.8" result="b"/>
          <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
        <radialGradient id="coreGrad" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#ebb568" stop-opacity="0.34"/>
          <stop offset="65%" stop-color="#221e19" stop-opacity="0.82"/>
          <stop offset="100%" stop-color="#08090b" stop-opacity="0.96"/>
        </radialGradient>
      `;
      svg.appendChild(defs);

      const cx = 340, cy = 310, rHub = 116, rMid = 178, rLeaf = 228;

      for (const r of [58, 116, 178, 242]) {
        svg.appendChild(mk('circle', {
          cx, cy, r, fill: 'none',
          stroke: 'rgba(245,242,236,0.08)',
          'stroke-dasharray': r === 116 ? 'none' : '2 6'
        }));
      }
      for (let p = 0; p < 54; p++) {
        const a = (p * 137.508) * Math.PI / 180;
        const dist = 16 + (p % 11) * 4.1;
        svg.appendChild(mk('circle', {
          cx: (cx + dist * Math.cos(a)).toFixed(1),
          cy: (cy + dist * Math.sin(a)).toFixed(1),
          r: (0.7 + (p % 3) * 0.45).toFixed(1),
          fill: p % 3 === 0 ? '#ebb568' : (p % 2 === 0 ? '#f5f2ec' : '#54ba91'),
          opacity: '0.42'
        }));
      }

      const order = [
        '03-scoping-deals',
        '04-technical-authority',
        '05-delivery-ops',
        'knowledge',
        '06-proof-engine',
        '07-back-office-compliance',
        '02-peer-outreach',
        '01-signal-radar'
      ];
      const hubs = order.map(id => {
        if (id === 'knowledge') {
          return { code: 'KB', name: 'KNOWLEDGE', color: '#e2e8f0', items: STATE.knowledge };
        }
        const c = STATE.clusters.find(x => x.id === id);
        return { code: c.code, name: c.short.toUpperCase(), color: c.color, items: c.agents };
      });

      hubs.forEach((hub, i) => {
        const angle = -Math.PI / 2 + (i * 2 * Math.PI) / hubs.length;
        const hx = cx + rHub * Math.cos(angle);
        const hy = cy + rHub * Math.sin(angle);

        const ctrlAngle = angle + 0.14;
        const ctrlX = cx + (rHub * 0.55) * Math.cos(ctrlAngle);
        const ctrlY = cy + (rHub * 0.55) * Math.sin(ctrlAngle);
        const corePathId = `cp-${i}`;
        const corePathD = `M ${cx} ${cy} Q ${ctrlX.toFixed(1)} ${ctrlY.toFixed(1)} ${hx.toFixed(1)} ${hy.toFixed(1)}`;
        svg.appendChild(mk('path', {
          id: corePathId, d: corePathD, fill: 'none',
          stroke: hub.color, 'stroke-opacity': '0.35', 'stroke-width': '1.4'
        }));

        const pkt = mk('circle', { r: '2.1', fill: hub.color, filter: 'url(#stGlow)' });
        const anim = mk('animateMotion', { dur: `${3.2 + (i % 4) * 0.7}s`, repeatCount: 'indefinite' });
        const mpath = mk('mpath');
        mpath.setAttributeNS('http://www.w3.org/1999/xlink', 'xlink:href', `#${corePathId}`);
        mpath.setAttribute('href', `#${corePathId}`);
        anim.appendChild(mpath);
        pkt.appendChild(anim);
        svg.appendChild(pkt);

        const spread = 0.56;
        hub.items.forEach((item, j) => {
          const hit = matchesFilter(item);
          const frac = hub.items.length > 1 ? (j / (hub.items.length - 1)) - 0.5 : 0;
          const la = angle + frac * spread;
          const mx = cx + rMid * Math.cos(angle + frac * 0.28);
          const my = cy + rMid * Math.sin(angle + frac * 0.28);
          const lr = rLeaf + (j % 2 === 0 ? 14 : -8);
          const lx = cx + lr * Math.cos(la);
          const ly = cy + lr * Math.sin(la);

          svg.appendChild(mk('path', {
            d: `M ${hx.toFixed(1)} ${hy.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)}`,
            fill: 'none',
            stroke: hub.color,
            'stroke-opacity': hit ? (item.status === 'active' ? '0.62' : '0.26') : '0.07',
            'stroke-width': hit && item.status === 'active' ? '1.35' : '0.95'
          }));

          const lg = mk('g', { class: 'st-svg-node' + (hit ? '' : ' is-dimmed') });
          if (item.status === 'active' && hit) {
            lg.appendChild(mk('circle', {
              cx: lx.toFixed(1), cy: ly.toFixed(1), r: '8.2',
              fill: hub.color, opacity: '0.16'
            }));
          }
          lg.appendChild(mk('circle', {
            cx: lx.toFixed(1), cy: ly.toFixed(1),
            r: item.status === 'active' ? '4.8' : '3.4',
            fill: item.status === 'active' ? '#f8fafc' : '#171f33',
            stroke: hub.color, 'stroke-width': '1.6',
            filter: item.status === 'active' ? 'url(#stGlow)' : 'none'
          }));
          lg.addEventListener('mouseenter', () => {
            q('[data-st-hover]').textContent = `${item.file} — ${item.title} [${item.runs_on || 'Shared KB'} · ${item.status} · ${item.trigger}]`;
          });
          lg.addEventListener('click', () => openModal(item.file, item.content, `Node: ${item.runs_on || 'Shared KB'} · Status: ${item.status} · Trigger: ${item.trigger}`));
          svg.appendChild(lg);
        });

        const hg = mk('g', { class: 'st-svg-node' });
        hg.appendChild(mk('circle', {
          cx: hx.toFixed(1), cy: hy.toFixed(1), r: '18.5',
          fill: '#080c17', stroke: hub.color, 'stroke-width': '2.1', filter: 'url(#stGlow)'
        }));
        const ht = mk('text', {
          x: hx.toFixed(1), y: (hy + 3.5).toFixed(1),
          'text-anchor': 'middle', fill: '#f8fafc',
          'font-size': '10.5', 'font-family': 'monospace', 'font-weight': 'bold'
        });
        ht.textContent = hub.code;
        hg.appendChild(ht);

        const rLbl = 272;
        const lxLbl = cx + rLbl * Math.cos(angle);
        const lyLbl = cy + rLbl * Math.sin(angle);
        const cosA = Math.cos(angle);
        const anchor = Math.abs(cosA) < 0.2 ? 'middle' : (cosA > 0 ? 'start' : 'end');
        const xOff = Math.abs(cosA) < 0.2 ? 0 : (cosA > 0 ? -16 : 16);
        const hLbl = mk('text', {
          x: (lxLbl + xOff).toFixed(1),
          y: (lyLbl + (Math.sin(angle) > 0.85 ? 8 : Math.sin(angle) < -0.85 ? -2 : 3)).toFixed(1),
          'text-anchor': anchor,
          fill: hub.color,
          'font-size': '9.2',
          'font-family': 'monospace',
          'font-weight': '700',
          'letter-spacing': '0.1em',
          opacity: '0.92'
        });
        hLbl.textContent = hub.name;
        svg.appendChild(hLbl);

        hg.addEventListener('mouseenter', () => {
          q('[data-st-hover]').textContent = `${hub.code} · ${hub.name} — ${hub.items.length} documented units`;
        });
        hg.addEventListener('click', () => {
          const text = hub.items.map(x => `- ${x.file} [${x.status} | ${x.runs_on || 'Shared'}]: ${x.title}`).join('\n');
          openModal(`${hub.code} · ${hub.name}`, text, `${hub.items.length} documented units`);
        });
        svg.appendChild(hg);
      });

      svg.appendChild(mk('circle', { cx, cy, r: '36', fill: 'url(#coreGrad)', stroke: 'rgba(235,181,104,0.58)', 'stroke-width': '1.6', filter: 'url(#stGlow)' }));
      const c1 = mk('text', { x: cx, y: cy - 3, 'text-anchor': 'middle', fill: '#f5f2ec', 'font-size': '10.5', 'font-family': 'monospace', 'font-weight': 'bold' });
      c1.textContent = 'PERIASTRA';
      svg.appendChild(c1);
      const c2 = mk('text', { x: cx, y: cy + 11, 'text-anchor': 'middle', fill: '#b3aea4', 'font-size': '8.2', 'font-family': 'monospace' });
      c2.textContent = '48 UNITS';
      svg.appendChild(c2);
    }

    function renderArchitecture() {
      const byId = id => STATE.clusters.find(c => c.id === id);
      q('[data-st-top]').innerHTML = '';
      q('[data-st-left]').innerHTML = '';
      q('[data-st-right]').innerHTML = '';
      q('[data-st-bottom]').innerHTML = '';

      if (byId('03-scoping-deals')) q('[data-st-top]').appendChild(makeDept(byId('03-scoping-deals'), true));
      for (const id of ['01-signal-radar', '02-peer-outreach', '07-back-office-compliance']) {
        if (byId(id)) q('[data-st-left]').appendChild(makeDept(byId(id)));
      }
      for (const id of ['04-technical-authority', '05-delivery-ops']) {
        if (byId(id)) q('[data-st-right]').appendChild(makeDept(byId(id)));
      }
      q('[data-st-right]').appendChild(makeKB());
      if (byId('06-proof-engine')) q('[data-st-bottom]').appendChild(makeDept(byId('06-proof-engine'), true));

      drawConstellation();
    }

    function renderWorkflowList(term = '') {
      const needle = term.trim().toLowerCase();
      const list = STATE.workflows.filter(w =>
        !needle ||
        w.file.toLowerCase().includes(needle) ||
        w.title.toLowerCase().includes(needle) ||
        (w.runs_on || '').toLowerCase().includes(needle) ||
        w.content.toLowerCase().includes(needle)
      );
      q('[data-st-wfcount]').textContent = `${list.length} / ${STATE.workflows.length} .md files`;
      const box = q('[data-st-wfs]');
      box.innerHTML = '';
      for (const w of list) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'st-wf-file';
        b.textContent = w.file;
        b.onclick = () => { selectedWfFile = w.file; switchTab('playbooks'); };
        box.appendChild(b);
      }
    }

    q('[data-st-filters]').addEventListener('click', e => {
      const btn = e.target.closest('[data-f]');
      if (!btn) return;
      activeFilter = btn.dataset.f;
      root.querySelectorAll('[data-f]').forEach(b => b.classList.toggle('is-active', b === btn));
      renderArchitecture();
    });
    q('[data-st-search]').addEventListener('input', e => renderWorkflowList(e.target.value));
    q('[data-pb-search]').addEventListener('input', e => renderPlaybooksView(e.target.value));

    renderArchitecture();
    renderWorkflowList();
  }

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const pw = (pwInput.value || '').trim();
    if (pw.length < 10) {
      statusEl.textContent = 'Enter a passphrase of at least 10 characters.';
      return;
    }
    statusEl.textContent = 'Verifying passphrase...';
    try {
      const resp = await fetch(SRC, { cache: 'no-store' });
      if (!resp.ok) throw new Error('Vault unavailable (' + resp.status + ')');
      const buf = await resp.arrayBuffer();
      const state = await decryptBlob(pw, buf);
      statusEl.textContent = '';
      renderConsole(state);
    } catch (err) {
      statusEl.textContent = 'Invalid passphrase.';
    }
  });
})();

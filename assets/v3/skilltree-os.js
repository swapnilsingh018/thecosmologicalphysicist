/* Periastra Operations Console — Unified high-craft renderer for both:
   1) Encrypted os.html (browser WebCrypto AES-256-GCM decryption)
   2) Local live interactive server (http://127.0.0.1:8787/) */
(() => {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  function stripFrontmatter(md) {
    return String(md || '').replace(/^---[\s\S]*?---\s*/m, '').trim();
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

  const CLUSTER_ICON = {
    '01-signal-radar': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 2v2M12 20v2"/>',
    '02-peer-outreach': '<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>',
    '03-scoping-deals': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    '04-technical-authority': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    '05-delivery-ops': '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    '06-proof-engine': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
    '07-back-office-compliance': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h6"/>',
    'knowledge': '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'
  };

  function mountConsole(root, initialState, opts = {}) {
    let STATE = initialState;
    const liveApi = Boolean(opts.liveApi);
    const onLock = opts.onLock || null;
    let activeFilter = 'all';
    let activeTab = 'map';
    let selectedQueueIdx = 0;
    let selectedWfFile = 'knowledge/brand-voice.md';
    let allowNetwork = liveApi;
    const reviewedKeys = new Set();
    let rafId = null;
    const NETWORK_AGENTS = new Set([
      'ai-rlvr-contract-scout',
      'cfd-thermal-rfp-scout',
      'github-pain-scout',
      'eu-hpc-coolops-scout',
      'industry-paper-scout',
      'reply-classifier',
      'cet-meeting-booker',
      'weekly-inspire-arxiv-sync',
      'pypi-drift-sentinel',
      'morning-inbox-triage'
    ]);

    function badgeInfo(item) {
      if (item.run_count > 0 && item.last_status && item.last_status !== 'never') {
        const labelMap = {
          done: 'done',
          waiting_for_you: 'review',
          needs_plugin: 'plugin',
          failed: 'failed'
        };
        return { cls: item.last_status, label: labelMap[item.last_status] || item.last_status };
      }
      return { cls: item.status || 'planned', label: item.status || 'planned' };
    }

    function formatTelemetryBlock(item) {
      if (!item || !item.executable) return '';
      const st = item.last_status || 'never';
      const rcpt = item.last_receipt ? item.last_receipt.slice(0, 14) : 'none';
      const dur = item.last_duration_ms ? `${item.last_duration_ms}ms` : '-';
      const ts = item.last_run || 'not run yet';
      const sum = item.last_summary || 'Ready for execution.';
      const art = item.last_artifact ? `\nArtifact: ${item.last_artifact}` : '';
      return `=== EMPLOYEE RUNTIME TELEMETRY ===\nRuns: ${item.run_count || 0} | Last status: ${st} | Duration: ${dur} | Receipt: ${rcpt}\nLast run: ${ts}\nLast output: ${sum}${art}\n\n=== SPECIFICATION ===\n`;
    }

    function matchesFilter(item) {
      if (activeFilter === 'all') return true;
      if (activeFilter === 'active') return item.status === 'active';
      if (activeFilter === 'command') return /Command/i.test(item.runs_on || '');
      if (activeFilter === 'compute') return /Compute/i.test(item.runs_on || '');
      if (activeFilter === 'cloud') return /Cloud/i.test(item.runs_on || '');
      if (activeFilter === 'approval') return Boolean(item.approval_required);
      return true;
    }

    function setToast(msg) {
      const t = root.querySelector('[data-st-toast]');
      if (t) t.textContent = msg;
    }

    async function apiPost(endpoint, payload) {
      if (!liveApi) return null;
      setToast('Executing ' + endpoint + '...');
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload || {})
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || ('HTTP ' + res.status));
      if (data.state) {
        STATE = data.state;
        renderShell();
      }
      return data;
    }

    function drawStarfield(canvas) {
      if (!canvas) return;
      if (rafId) cancelAnimationFrame(rafId);
      const ctx = canvas.getContext('2d');
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = 680, h = 590;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.scale(dpr, dpr);

      const cx = 340, cy = 295;
      const particles = Array.from({ length: 160 }, (_, i) => {
        const ang = (i * 137.508) * Math.PI / 180;
        const rad = 14 + Math.pow((i % 53) / 53, 0.85) * 248;
        const palette = ['#ebb568', '#f5f2ec', '#54ba91', '#e06d5b', '#c9a272'];
        return {
          ang,
          rad,
          speed: (0.00018 + (i % 7) * 0.00004) * (i % 2 === 0 ? 1 : -1),
          size: 0.55 + (i % 4) * 0.35,
          alpha: 0.14 + (i % 5) * 0.09,
          color: palette[i % palette.length]
        };
      });

      const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
      function frame() {
        ctx.clearRect(0, 0, w, h);
        // Subtle warm core aura
        const grad = ctx.createRadialGradient(cx, cy, 10, cx, cy, 240);
        grad.addColorStop(0, 'rgba(235, 181, 104, 0.14)');
        grad.addColorStop(0.45, 'rgba(235, 181, 104, 0.035)');
        grad.addColorStop(1, 'rgba(8, 9, 11, 0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, w, h);

        for (const p of particles) {
          if (!reduceMotion) p.ang += p.speed;
          const x = cx + p.rad * Math.cos(p.ang);
          const y = cy + p.rad * Math.sin(p.ang);
          ctx.globalAlpha = p.alpha;
          ctx.fillStyle = p.color;
          ctx.beginPath();
          ctx.arc(x, y, p.size, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
        if (!reduceMotion) rafId = requestAnimationFrame(frame);
      }
      frame();
    }

    function renderShell() {
      const sb = STATE.scoreboard;
      root.hidden = false;

      root.innerHTML = `
        <div class="st-os-root">
          <div class="st-os-wrap">
            <div class="st-hero">
              <span class="st-hero-top"><span class="st-pulse-dot"></span>Periastra Operations · ${liveApi ? 'Live Command Server' : 'Private Encrypted Session'}</span>
              <h2 class="st-hero-title">Periastra Operations Architecture</h2>
              <p class="st-hero-sub">${esc(STATE.owner)} · ${esc(STATE.location)} · ${sb.active_agents}/${sb.total_agents} active workflows · ${sb.knowledge_docs} reference policies · ${sb.hours_week}/${sb.hours_week_cap}h weekly cap</p>

              <div class="st-toolbar">
                <div class="st-tabs" role="tablist" data-st-tabs>
                  <button type="button" class="st-tab ${activeTab === 'map' ? 'is-active' : ''}" data-tab="map" role="tab">Architecture Map</button>
                  <button type="button" class="st-tab ${activeTab === 'brief' ? 'is-active' : ''}" data-tab="brief" role="tab">Daily Brief &amp; Sign-Off (${STATE.pending_approvals.length})</button>
                  <button type="button" class="st-tab ${activeTab === 'playbooks' ? 'is-active' : ''}" data-tab="playbooks" role="tab">Playbooks (${STATE.workflows.length})</button>
                  ${onLock ? '<button type="button" class="st-tab" data-st-lock>Lock Session</button>' : ''}
                </div>
              </div>

              <div class="st-filter-strip" data-st-filters ${activeTab !== 'map' ? 'hidden' : ''}>
                <button type="button" class="st-filter-btn ${activeFilter === 'all' ? 'is-active' : ''}" data-f="all">All Units (${sb.total_agents + sb.knowledge_docs})</button>
                <button type="button" class="st-filter-btn ${activeFilter === 'active' ? 'is-active' : ''}" data-f="active">Active (${sb.active_agents})</button>
                <button type="button" class="st-filter-btn ${activeFilter === 'command' ? 'is-active' : ''}" data-f="command">Command Node</button>
                <button type="button" class="st-filter-btn ${activeFilter === 'compute' ? 'is-active' : ''}" data-f="compute">Compute Node</button>
                <button type="button" class="st-filter-btn ${activeFilter === 'cloud' ? 'is-active' : ''}" data-f="cloud">Cloud CI</button>
                <button type="button" class="st-filter-btn ${activeFilter === 'approval' ? 'is-active' : ''}" data-f="approval">Requires Sign-Off</button>
              </div>
            </div>

            ${liveApi ? `
              <div class="st-live-bar">
                <div class="st-live-actions">
                  <button type="button" class="st-sm-btn is-primary" data-live-morning>Run Morning Page</button>
                  <button type="button" class="st-sm-btn" data-live-wave1>Run Wave 1 (16)</button>
                  <button type="button" class="st-sm-btn" data-live-all>Run All 42</button>
                  <button type="button" class="st-sm-btn" data-live-opp>+ Score Opportunity</button>
                  <button type="button" class="st-sm-btn" data-live-hours>+ Log Hours (20h Cap)</button>
                  <label class="st-net-toggle" title="Enable live outbound HTTP calls for arXiv, GitHub, INSPIRE-HEP, and PyPI scouts">
                    <input type="checkbox" data-live-net ${allowNetwork ? 'checked' : ''}> Live APIs
                  </label>
                  <button type="button" class="st-sm-btn" data-live-refresh>Refresh</button>
                </div>
                <span class="st-toast" data-st-toast>Connected to local Periastra server.</span>
              </div>
            ` : ''}

            <div class="st-view" data-view="map" ${activeTab !== 'map' ? 'hidden' : ''}>
              <section class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Inputs &amp; Connected Surfaces</h3>
                  <span class="st-panel-meta">${STATE.connections.filter(c => c.status === 'connected').length} active · ${STATE.connections.filter(c => c.status !== 'connected').length} ready</span>
                </div>
                <div class="st-inputs-row" data-st-inputs></div>
              </section>

              <section class="st-arch-stage">
                <div class="st-top-card" data-st-top></div>
                <div class="st-left-col" data-st-left></div>
                <div class="st-panel st-const-panel st-center-const">
                  <div class="st-const-stage">
                    <canvas class="st-const-canvas" data-st-canvas></canvas>
                    <svg class="st-const-svg" data-st-svg viewBox="0 0 680 590" role="img" aria-label="Periastra operations radial architecture"></svg>
                  </div>
                  <div class="st-hover-readout" data-st-hover>Hover or click any cluster ring or terminal node to inspect its workflow specification.</div>
                </div>
                <div class="st-right-col" data-st-right></div>
                <div class="st-bottom-card" data-st-bottom></div>
              </section>

              <section class="st-deck">
                <div class="st-panel">
                  <div class="st-panel-head">
                    <h3 class="st-panel-title">01 · Scoreboard</h3>
                    <span class="st-panel-meta">Snapshot ${esc(STATE.generated_at)}</span>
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
                    <div class="st-role-box"><strong>Command Node</strong><span>Intake, scoping, publishing &amp; sign-off</span></div>
                    <div class="st-role-box"><strong>Compute Node</strong><span>CFD, verification suites &amp; hourly builds</span></div>
                    <div class="st-role-box"><strong>Client Intake</strong><span>Vetted technical briefs under mutual NDA</span></div>
                    <div class="st-role-box"><strong>Morning Cadence</strong><span>08:30 CET · 15-minute review window</span></div>
                  </div>
                  <div class="st-queue-list" data-st-queue></div>
                </div>

                <div class="st-panel">
                  <div class="st-panel-head">
                    <h3 class="st-panel-title">03 · Activity Log</h3>
                    <span class="st-panel-meta">Append-only per-node ledger</span>
                  </div>
                  <div class="st-log-list" data-st-logs></div>
                </div>

                <div class="st-panel">
                  <div class="st-panel-head">
                    <h3 class="st-panel-title">04 · Documented Workflows</h3>
                    <span class="st-panel-meta" data-st-wfcount></span>
                  </div>
                  <input class="st-wf-search" data-st-search type="search" placeholder="Filter 48 playbooks (e.g. rlvr, openfoam, compute, pricing, visa)...">
                  <div class="st-wf-cols" data-st-wfs></div>
                </div>
              </section>

              <div class="st-dock" data-st-dock></div>
            </div>

            <div class="st-view" data-view="brief" ${activeTab !== 'brief' ? 'hidden' : ''}>
              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Morning Review Queue · Ready-to-Send Drafts</h3>
                  <span class="st-panel-meta">${liveApi ? 'Live Approve & Skip writes directly to ops/pipeline.db' : 'Copy clean draft text straight into LinkedIn or Gmail'}</span>
                </div>
                <div class="st-split">
                  <div class="st-split-list" data-brief-list></div>
                  <div class="st-reader" data-brief-reader></div>
                </div>
              </div>
            </div>

            <div class="st-view" data-view="playbooks" ${activeTab !== 'playbooks' ? 'hidden' : ''}>
              <div class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Documented Workflows &amp; Shared Reference Base</h3>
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
              <div style="display:flex;gap:8px" data-st-mactions></div>
            </div>
          </div>
        </div>
      `;

      const q = sel => root.querySelector(sel);

      const openModal = (title, body, meta = '', actions = []) => {
        q('[data-st-mtitle]').textContent = title;
        q('[data-st-mbody]').textContent = body;
        q('[data-st-mmeta]').textContent = meta;
        const box = q('[data-st-mactions]');
        box.innerHTML = '';
        for (const a of actions) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = a.cls || 'st-sm-btn';
          b.textContent = a.label;
          b.onclick = a.onClick;
          box.appendChild(b);
        }
        q('[data-st-modal]').classList.add('open');
      };

      const openFormModal = (title, fieldsHtml, submitLabel, onSubmit) => {
        q('[data-st-mtitle]').textContent = title;
        q('[data-st-mbody]').innerHTML = `<form id="st-dyn-form" class="st-form-grid">${fieldsHtml}</form>`;
        q('[data-st-mmeta]').textContent = 'Writes directly to local ops/ state';
        const box = q('[data-st-mactions]');
        box.innerHTML = '';
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'st-sm-btn is-primary';
        b.textContent = submitLabel;
        b.onclick = async () => {
          const fd = new FormData(q('#st-dyn-form'));
          try {
            await onSubmit(Object.fromEntries(fd.entries()));
            q('[data-st-modal]').classList.remove('open');
          } catch (err) {
            setToast('Error: ' + err.message);
          }
        };
        box.appendChild(b);
        q('[data-st-modal]').classList.add('open');
      };

      q('[data-st-mclose]').onclick = () => q('[data-st-modal]').classList.remove('open');
      q('[data-st-modal]').onclick = e => { if (e.target === q('[data-st-modal]')) q('[data-st-modal]').classList.remove('open'); };

      if (liveApi) {
        const netBox = q('[data-live-net]');
        if (netBox) netBox.onchange = () => { allowNetwork = netBox.checked; };
        q('[data-live-morning]').onclick = async () => {
          try { await apiPost('/api/morning', { check_pypi: allowNetwork }); setToast('Morning Page completed.'); } catch (e) { setToast('Error: ' + e.message); }
        };
        q('[data-live-wave1]').onclick = async () => {
          try {
            const r = await apiPost('/api/run-workforce', { wave: 1, allow_network: allowNetwork });
            if (r) setToast(`Executed ${r.result.length} Wave 1 employees.`);
          } catch (e) { setToast('Error: ' + e.message); }
        };
        q('[data-live-all]').onclick = async () => {
          try {
            const r = await apiPost('/api/run-workforce', { allow_network: allowNetwork });
            if (r) setToast(`Executed all ${r.result.length} employees (${r.state.scoreboard.failed_runs || 0} failed).`);
          } catch (e) { setToast('Error: ' + e.message); }
        };
        q('[data-live-refresh]').onclick = async () => {
          const r = await fetch('/api/state');
          STATE = await r.json();
          renderShell();
          setToast('Refreshed state.');
        };
        q('[data-live-opp]').onclick = () => openFormModal(
          'Score New Opportunity & Draft Note',
          `<label>Source<input name="source" value="Kolabtree" required></label>
           <label>Organisation<input name="org" placeholder="e.g. ThermCore GmbH"></label>
           <label class="wide">Title<input name="title" placeholder="e.g. OpenFOAM CHT cold-plate verification" required></label>
           <label class="wide">URL<input name="url" placeholder="https://..."></label>
           <label class="wide">Summary<textarea name="summary" rows="4" required></textarea></label>`,
          'Score & Draft',
          async obj => {
            const r = await apiPost('/api/opportunity', obj);
            if (r) setToast(`Scored ${r.result.fit_score}/100 and drafted note.`);
          }
        );
        q('[data-live-hours]').onclick = () => openFormModal(
          'Log Consulting Hours (20h/wk Cap)',
          `<label>Hours<input name="hours" type="number" step="0.5" min="0.5" value="2.0" required></label>
           <label>Client / Platform<input name="client" placeholder="e.g. OpenTrain AI" required></label>
           <label class="wide">Work Note<input name="note" placeholder="e.g. RLVR PDE verifier review"></label>`,
          'Log Hours',
          async obj => {
            const r = await apiPost('/api/hours', obj);
            if (r) setToast(`Week total: ${r.result.this_week_hours}h / ${r.result.weekly_cap_hours}h.`);
          }
        );
      }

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
      if (onLock && q('[data-st-lock]')) {
        q('[data-st-lock]').onclick = () => { if (rafId) cancelAnimationFrame(rafId); onLock(); };
      }

      // Inputs + Dock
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
        ['Executed Employees', `${sb.employees_executed || 0} / ${sb.total_agents}`, `${sb.total_employee_runs || 0} verified runs`],
        ['Pending Sign-Off', `${sb.pending_signoffs}`, 'awaiting review'],
        ['Posts Queued', `${sb.posts_queued}`, `${sb.posts_approved} approved`],
        ['Opportunities', `${sb.opportunities_scored}`, `${sb.active_leads} leads`],
        ['Weekly Hours', `${sb.hours_week}h`, `of ${sb.hours_week_cap}h cap`],
        ['Workforce Health', `${sb.failed_runs || 0} failed`, `${sb.needs_plugin_count || 0} need plugin`]
      ];
      q('[data-st-kpis]').innerHTML = kpis.map(([l, v, s]) => `
        <div class="st-kpi"><span class="st-kpi-lbl">${esc(l)}</span><div class="st-kpi-val">${esc(v)}</div><div class="st-kpi-sub">${esc(s)}</div></div>
      `).join('');

      // Queue + Logs
      const qBox = q('[data-st-queue]');
      if (!STATE.pending_approvals.length) {
        qBox.innerHTML = '<div class="st-kpi-sub" style="padding:8px">Queue clear.</div>';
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

      q('[data-st-logs]').innerHTML = STATE.agent_log.map(l => `
        <div class="st-log-row">
          <span class="st-log-ts">${esc((l.timestamp || '').slice(11, 19))}</span>
          <span class="st-log-ag">${esc(l.agent_id)}</span>
          <span class="st-log-msg">${esc(l.summary)}</span>
          <span class="st-badge st-b-${esc(l.status)}">${esc((l.status || '').replace(/_/g, ' '))}</span>
        </div>
      `).join('');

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
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              <button type="button" class="st-sm-btn is-primary" data-copy-post>Copy ready-to-send text</button>
              ${liveApi
                ? '<button type="button" class="st-sm-btn is-primary" data-live-app>Approve</button><button type="button" class="st-sm-btn is-danger" data-live-rej>Skip</button>'
                : `<button type="button" class="st-sm-btn" data-copy-cmd>Copy approve CLI</button><button type="button" class="st-sm-btn" data-mark-rev>${reviewedKeys.has(key) ? 'Unmark reviewed' : 'Mark reviewed'}</button>`}
            </div>
          </div>
          <pre class="st-reader-body">${esc(cur.preview || '(No preview)')}</pre>
        `;
        readerEl.querySelector('[data-copy-post]').onclick = async e => {
          try { await navigator.clipboard.writeText(cleanCopy); e.target.textContent = 'Copied text'; setTimeout(() => { e.target.textContent = 'Copy ready-to-send text'; }, 1400); } catch {}
        };
        if (liveApi) {
          readerEl.querySelector('[data-live-app]').onclick = async () => {
            await apiPost('/api/decision', { table: cur.table, id: cur.id, decision: 'approved' });
            setToast(`Approved ${cur.kind} #${cur.id}.`);
          };
          readerEl.querySelector('[data-live-rej]').onclick = async () => {
            await apiPost('/api/decision', { table: cur.table, id: cur.id, decision: 'rejected' });
            setToast(`Skipped ${cur.kind} #${cur.id}.`);
          };
        } else {
          readerEl.querySelector('[data-copy-cmd]').onclick = async e => {
            try { await navigator.clipboard.writeText(cur.cmd_approve); e.target.textContent = 'Copied CLI'; setTimeout(() => { e.target.textContent = 'Copy approve CLI'; }, 1400); } catch {}
          };
          readerEl.querySelector('[data-mark-rev]').onclick = () => {
            if (reviewedKeys.has(key)) reviewedKeys.delete(key); else reviewedKeys.add(key);
            renderBriefView();
          };
        }
      }

      function renderPlaybooksView(term = '') {
        const needle = term.trim().toLowerCase();
        const filtered = STATE.workflows.filter(w =>
          !needle || w.file.toLowerCase().includes(needle) || w.title.toLowerCase().includes(needle) || (w.runs_on || '').toLowerCase().includes(needle) || w.content.toLowerCase().includes(needle)
        );
        const listEl = q('[data-pb-list]');
        const readerEl = q('[data-pb-reader]');
        listEl.innerHTML = '';
        if (!filtered.length) {
          listEl.innerHTML = '<div class="st-kpi-sub" style="padding:10px">No matching playbooks.</div>';
          readerEl.innerHTML = '';
          return;
        }
        const current = filtered.find(w => w.file === selectedWfFile) || filtered[0];
        selectedWfFile = current.file;

        for (const w of filtered) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'st-list-card' + (w.file === current.file ? ' is-selected' : '');
          btn.innerHTML = `<strong>${esc(w.title)}</strong><span>${esc(w.file)} · ${esc(w.runs_on || 'Shared KB')} · ${esc(w.status)}</span>`;
          btn.onclick = () => { selectedWfFile = w.file; renderPlaybooksView(q('[data-pb-search]').value); };
          listEl.appendChild(btn);
        }

        const telHtml = current.executable ? `
          <div class="st-tel-strip">
            <div class="st-tel-row">
              <strong>Runs: ${current.run_count || 0}</strong>
              <span class="st-badge st-b-${esc(current.last_status || 'never')}">${esc((current.last_status || 'never').replace(/_/g, ' '))}</span>
              <span>Duration: ${current.last_duration_ms ? current.last_duration_ms + 'ms' : '-'}</span>
              <span>Receipt: ${esc(current.last_receipt ? current.last_receipt.slice(0, 14) : 'none')}</span>
            </div>
            <div>${esc(current.last_summary || 'Not executed yet.')}</div>
          </div>
        ` : '';

        readerEl.innerHTML = `
          <div class="st-reader-head">
            <div>
              <h3>${esc(current.file)}</h3>
              <span class="st-panel-meta">Node: ${esc(current.runs_on || 'Shared KB')} · Status: ${esc(current.status)} · Trigger: ${esc(current.trigger)}</span>
            </div>
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              ${liveApi && current.executable ? '<button type="button" class="st-sm-btn is-primary" data-run-pb>Run Employee Now</button>' : ''}
              <button type="button" class="st-sm-btn" data-copy-pb>Copy markdown</button>
            </div>
          </div>
          ${telHtml}
          <pre class="st-reader-body">${esc(current.content)}</pre>
        `;
        readerEl.querySelector('[data-copy-pb]').onclick = async e => {
          try { await navigator.clipboard.writeText(current.content); e.target.textContent = 'Copied'; setTimeout(() => { e.target.textContent = 'Copy markdown'; }, 1400); } catch {}
        };
        const runPbBtn = readerEl.querySelector('[data-run-pb]');
        if (runPbBtn) {
          runPbBtn.onclick = async () => {
            try {
              const r = await apiPost('/api/run-agent', { agent_id: current.id, allow_network: allowNetwork });
              if (r) setToast(`${current.id}: ${r.result.summary}`);
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
      }

      function openAgentModal(a) {
        const actions = [];
        if (liveApi && a.executable) {
          actions.push({
            label: 'Run Employee Now',
            cls: 'st-sm-btn is-primary',
            onClick: async () => {
              try {
                const r = await apiPost('/api/run-agent', { agent_id: a.id, allow_network: allowNetwork });
                if (r) {
                  setToast(`${a.id}: ${r.result.summary}`);
                  const fresh = STATE.workflows.find(w => w.id === a.id);
                  if (fresh) openAgentModal(fresh);
                }
              } catch (e) { setToast('Error: ' + e.message); }
            }
          });
          if (NETWORK_AGENTS.has(a.id)) {
            actions.push({
              label: 'Run with Live API',
              cls: 'st-sm-btn',
              onClick: async () => {
                try {
                  const r = await apiPost('/api/run-agent', { agent_id: a.id, allow_network: true });
                  if (r) {
                    setToast(`${a.id} (live API): ${r.result.summary}`);
                    const fresh = STATE.workflows.find(w => w.id === a.id);
                    if (fresh) openAgentModal(fresh);
                  }
                } catch (e) { setToast('Error: ' + e.message); }
              }
            });
          }
        }
        const body = formatTelemetryBlock(a) + a.content;
        const meta = `Node: ${a.runs_on || 'Command Node'} · Wave ${a.wave || 1} · Trigger: ${a.trigger} · Sign-off: ${a.approval_required ? 'Required' : 'Auto-log'}`;
        openModal(a.file, body, meta, actions);
      }

      function makeDept(cluster, isWide = false) {
        const anyMatch = cluster.agents.some(matchesFilter);
        const iconSvg = CLUSTER_ICON[cluster.id] || CLUSTER_ICON['knowledge'];
        const el = document.createElement('div');
        el.className = 'st-dept' + (isWide ? ' is-wide' : '') + (anyMatch ? '' : ' is-dimmed');
        el.innerHTML = `
          <div class="st-dept-head">
            <span class="st-dept-title"><span class="st-dept-swatch" style="background:${esc(cluster.color)};box-shadow:0 0 8px ${esc(cluster.color)}"></span>${esc(cluster.code)} · ${esc(cluster.name)}</span>
            <span class="st-dept-meta-row">
              <span class="st-dept-count">${cluster.executed_count || 0}/${cluster.agent_count} run</span>
              ${liveApi ? `<button type="button" class="st-dept-run" data-run-dept="${esc(cluster.id)}">Run Dept</button>` : ''}
            </span>
          </div>
          <div class="st-agent-grid"></div>
        `;
        const runBtn = el.querySelector('[data-run-dept]');
        if (runBtn) {
          runBtn.onclick = async () => {
            try {
              const r = await apiPost('/api/run-department', { cluster_id: cluster.id, allow_network: allowNetwork });
              if (r) setToast(`Department ${cluster.code} ran ${r.result.length} employees.`);
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        const grid = el.querySelector('.st-agent-grid');
        for (const a of cluster.agents) {
          const hit = matchesFilter(a);
          const bi = badgeInfo(a);
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'st-agent-pill' + (activeFilter !== 'all' ? (hit ? ' is-lit' : ' is-dimmed') : '');
          btn.title = a.last_summary ? `${a.title} — ${a.last_summary}` : a.title;
          btn.innerHTML = `
            <span class="st-agent-left">
              <span class="st-micro-ico" style="color:${esc(cluster.color)}"><svg viewBox="0 0 24 24" aria-hidden="true">${iconSvg}</svg></span>
              <span>${esc(a.title)}</span>
            </span>
            <span class="st-badge st-b-${esc(bi.cls)}">${esc(bi.label)}</span>
          `;
          btn.onclick = () => openAgentModal(a);
          grid.appendChild(btn);
        }
        return el;
      }

      function makeKB() {
        const el = document.createElement('div');
        el.className = 'st-dept';
        el.innerHTML = `
          <div class="st-dept-head">
            <span class="st-dept-title"><span class="st-dept-swatch" style="background:#f5f2ec;box-shadow:0 0 8px rgba(245,242,236,0.7)"></span>KB · KNOWLEDGE (SHARED)</span>
            <span class="st-dept-count">${STATE.knowledge.length} docs</span>
          </div>
          <div class="st-agent-grid"></div>
        `;
        const grid = el.querySelector('.st-agent-grid');
        for (const k of STATE.knowledge) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'st-agent-pill';
          btn.innerHTML = `
            <span class="st-agent-left">
              <span class="st-micro-ico" style="color:#f5f2ec"><svg viewBox="0 0 24 24" aria-hidden="true">${CLUSTER_ICON.knowledge}</svg></span>
              <span>${esc(k.title)}</span>
            </span>
            <span class="st-badge st-b-active">shared</span>
          `;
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
          <filter id="stGlow" x="-45%" y="-45%" width="190%" height="190%">
            <feGaussianBlur stdDeviation="3.0" result="b"/>
            <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
          <radialGradient id="coreGrad" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#ebb568" stop-opacity="0.38"/>
            <stop offset="58%" stop-color="#201b15" stop-opacity="0.88"/>
            <stop offset="100%" stop-color="#08090b" stop-opacity="0.98"/>
          </radialGradient>
        `;
        svg.appendChild(defs);

        const cx = 340, cy = 295, rHub = 114, rFork = 172, rLeaf = 224;

        // Subtle architectural reference rings & crosshairs
        for (const r of [56, 114, 172, 238]) {
          svg.appendChild(mk('circle', {
            cx, cy, r, fill: 'none',
            stroke: r === 114 ? 'rgba(235,181,104,0.14)' : 'rgba(245,242,236,0.055)',
            'stroke-dasharray': r === 114 ? 'none' : '2 6'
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
          if (id === 'knowledge') return { code: 'KB', name: 'KNOWLEDGE', color: '#f5f2ec', items: STATE.knowledge };
          const c = STATE.clusters.find(x => x.id === id);
          return { code: c.code, name: c.short.toUpperCase(), color: c.color, items: c.agents };
        });

        hubs.forEach((hub, i) => {
          const angle = -Math.PI / 2 + (i * 2 * Math.PI) / hubs.length;
          const hx = cx + rHub * Math.cos(angle);
          const hy = cy + rHub * Math.sin(angle);

          // Curved neural trunk from core to hub
          const cA = angle + 0.12;
          const cX = cx + (rHub * 0.56) * Math.cos(cA);
          const cY = cy + (rHub * 0.56) * Math.sin(cA);
          const pathId = `tr-${i}`;
          svg.appendChild(mk('path', {
            id: pathId,
            d: `M ${cx} ${cy} Q ${cX.toFixed(1)} ${cY.toFixed(1)} ${hx.toFixed(1)} ${hy.toFixed(1)}`,
            fill: 'none', stroke: hub.color, 'stroke-opacity': '0.38', 'stroke-width': '1.45'
          }));

          // Animated luminous pulse packet
          const pkt = mk('circle', { r: '2.2', fill: hub.color, filter: 'url(#stGlow)' });
          const anim = mk('animateMotion', { dur: `${3.0 + (i % 4) * 0.65}s`, repeatCount: 'indefinite' });
          const mpath = mk('mpath');
          mpath.setAttributeNS('http://www.w3.org/1999/xlink', 'xlink:href', `#${pathId}`);
          mpath.setAttribute('href', `#${pathId}`);
          anim.appendChild(mpath);
          pkt.appendChild(anim);
          svg.appendChild(pkt);

          // Two-tier organic forked dendrites (hub -> intermediate synapse -> leaf node)
          const spread = 0.58;
          const midSubA = angle - 0.16;
          const midSubB = angle + 0.16;
          const sxA = cx + rFork * Math.cos(midSubA), syA = cy + rFork * Math.sin(midSubA);
          const sxB = cx + rFork * Math.cos(midSubB), syB = cy + rFork * Math.sin(midSubB);

          // Primary fork branches
          svg.appendChild(mk('path', {
            d: `M ${hx.toFixed(1)} ${hy.toFixed(1)} Q ${(cx + 142 * Math.cos(angle - 0.06)).toFixed(1)} ${(cy + 142 * Math.sin(angle - 0.06)).toFixed(1)} ${sxA.toFixed(1)} ${syA.toFixed(1)}`,
            fill: 'none', stroke: hub.color, 'stroke-opacity': '0.34', 'stroke-width': '1.25'
          }));
          svg.appendChild(mk('path', {
            d: `M ${hx.toFixed(1)} ${hy.toFixed(1)} Q ${(cx + 142 * Math.cos(angle + 0.06)).toFixed(1)} ${(cy + 142 * Math.sin(angle + 0.06)).toFixed(1)} ${sxB.toFixed(1)} ${syB.toFixed(1)}`,
            fill: 'none', stroke: hub.color, 'stroke-opacity': '0.34', 'stroke-width': '1.25'
          }));
          svg.appendChild(mk('circle', { cx: sxA.toFixed(1), cy: syA.toFixed(1), r: '2.2', fill: hub.color, opacity: '0.6' }));
          svg.appendChild(mk('circle', { cx: sxB.toFixed(1), cy: syB.toFixed(1), r: '2.2', fill: hub.color, opacity: '0.6' }));

          hub.items.forEach((item, j) => {
            const hit = matchesFilter(item);
            const frac = hub.items.length > 1 ? (j / (hub.items.length - 1)) - 0.5 : 0;
            const la = angle + frac * spread;
            const lr = rLeaf + (j % 2 === 0 ? 12 : -7);
            const lx = cx + lr * Math.cos(la);
            const ly = cy + lr * Math.sin(la);
            const parentX = frac <= 0 ? sxA : sxB;
            const parentY = frac <= 0 ? syA : syB;
            const qx = (parentX + lx) * 0.5 + (Math.cos(la) * 8);
            const qy = (parentY + ly) * 0.5 + (Math.sin(la) * 8);

            svg.appendChild(mk('path', {
              d: `M ${parentX.toFixed(1)} ${parentY.toFixed(1)} Q ${qx.toFixed(1)} ${qy.toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)}`,
              fill: 'none', stroke: hub.color,
              'stroke-opacity': hit ? (item.status === 'active' ? '0.66' : '0.26') : '0.07',
              'stroke-width': hit && item.status === 'active' ? '1.3' : '0.9'
            }));

            const lg = mk('g', { class: 'st-svg-node' + (hit ? '' : ' is-dimmed') });
            if (item.status === 'active' && hit) {
              lg.appendChild(mk('circle', { cx: lx.toFixed(1), cy: ly.toFixed(1), r: '8.5', fill: hub.color, opacity: '0.16' }));
            }
            lg.appendChild(mk('circle', {
              cx: lx.toFixed(1), cy: ly.toFixed(1),
              r: item.status === 'active' ? '4.7' : '3.3',
              fill: item.status === 'active' ? '#f6f3ec' : '#14161d',
              stroke: hub.color, 'stroke-width': '1.6',
              filter: item.status === 'active' ? 'url(#stGlow)' : 'none'
            }));
            lg.addEventListener('mouseenter', () => {
              const runMeta = item.run_count > 0 ? ` · ${item.run_count} runs (${item.last_status})` : '';
              q('[data-st-hover]').textContent = `${item.file} — ${item.title} [${item.runs_on || 'Shared KB'} · ${item.status}${runMeta}]`;
            });
            lg.addEventListener('click', () => openAgentModal(item));
            svg.appendChild(lg);
          });

          // Hub ring
          const hg = mk('g', { class: 'st-svg-node' });
          hg.appendChild(mk('circle', { cx: hx.toFixed(1), cy: hy.toFixed(1), r: '21', fill: hub.color, opacity: '0.09' }));
          hg.appendChild(mk('circle', { cx: hx.toFixed(1), cy: hy.toFixed(1), r: '17.5', fill: '#090a0d', stroke: hub.color, 'stroke-width': '2', filter: 'url(#stGlow)' }));
          const ht = mk('text', { x: hx.toFixed(1), y: (hy + 3.5).toFixed(1), 'text-anchor': 'middle', fill: '#f6f3ec', 'font-size': '10.2', 'font-family': 'monospace', 'font-weight': 'bold' });
          ht.textContent = hub.code;
          hg.appendChild(ht);

          // Crisp outer perimeter label (zero overlap)
          const rLbl = 266;
          const lxLbl = cx + rLbl * Math.cos(angle);
          const lyLbl = cy + rLbl * Math.sin(angle);
          const cosA = Math.cos(angle);
          const anchor = Math.abs(cosA) < 0.2 ? 'middle' : (cosA > 0 ? 'start' : 'end');
          const xOff = Math.abs(cosA) < 0.2 ? 0 : (cosA > 0 ? -14 : 14);
          const hLbl = mk('text', {
            x: (lxLbl + xOff).toFixed(1),
            y: (lyLbl + (Math.sin(angle) > 0.85 ? 8 : Math.sin(angle) < -0.85 ? -2 : 3)).toFixed(1),
            'text-anchor': anchor, fill: hub.color,
            'font-size': '9.2', 'font-family': 'monospace', 'font-weight': '700', 'letter-spacing': '0.11em', opacity: '0.94'
          });
          hLbl.textContent = hub.name;
          svg.appendChild(hLbl);

          hg.addEventListener('mouseenter', () => { q('[data-st-hover]').textContent = `${hub.code} · ${hub.name} — ${hub.items.length} documented units`; });
          hg.addEventListener('click', () => {
            const text = hub.items.map(x => `- ${x.file} [${x.status} | ${x.runs_on || 'Shared'}]: ${x.title}`).join('\n');
            openModal(`${hub.code} · ${hub.name}`, text, `${hub.items.length} documented units`);
          });
          svg.appendChild(hg);
        });

        // Core disc
        svg.appendChild(mk('circle', { cx, cy, r: '42', fill: 'rgba(235,181,104,0.08)' }));
        svg.appendChild(mk('circle', { cx, cy, r: '34', fill: 'url(#coreGrad)', stroke: 'rgba(235,181,104,0.62)', 'stroke-width': '1.6', filter: 'url(#stGlow)' }));
        const c1 = mk('text', { x: cx, y: cy - 2, 'text-anchor': 'middle', fill: '#f6f3ec', 'font-size': '10', 'font-family': 'monospace', 'font-weight': 'bold', 'letter-spacing': '0.08em' });
        c1.textContent = 'PERIASTRA';
        svg.appendChild(c1);
        const c2 = mk('text', { x: cx, y: cy + 11, 'text-anchor': 'middle', fill: '#ebb568', 'font-size': '7.8', 'font-family': 'monospace', 'letter-spacing': '0.08em' });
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
        drawStarfield(q('[data-st-canvas]'));
      }

      function renderWorkflowList(term = '') {
        const needle = term.trim().toLowerCase();
        const list = STATE.workflows.filter(w =>
          !needle || w.file.toLowerCase().includes(needle) || w.title.toLowerCase().includes(needle) || (w.runs_on || '').toLowerCase().includes(needle) || w.content.toLowerCase().includes(needle)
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
      if (activeTab === 'brief') renderBriefView();
      if (activeTab === 'playbooks') renderPlaybooksView();
    }

    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') root.querySelector('[data-st-modal]')?.classList.remove('open');
    });
    renderShell();
  }

  window.PeriastraConsole = { mount: mountConsole };

  // Encrypted os.html bootstrap
  const form = document.querySelector('[data-os-form]');
  const root = document.querySelector('[data-os-stage]');
  const lockWrap = document.querySelector('[data-os-locked]');
  const statusEl = document.querySelector('[data-os-status]');
  if (!form || !root) return;

  const SRC = 'assets/private/skilltree_os.bin';
  const pwInput = form.querySelector('input[type="password"]');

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
      if (lockWrap) lockWrap.hidden = true;
      mountConsole(root, state, {
        liveApi: false,
        onLock: () => {
          root.innerHTML = '';
          root.hidden = true;
          if (lockWrap) lockWrap.hidden = false;
          pwInput.value = '';
          statusEl.textContent = 'Session locked.';
          pwInput.focus();
        }
      });
    } catch {
      statusEl.textContent = 'Invalid passphrase.';
    }
  });
})();

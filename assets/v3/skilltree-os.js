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
    let activeTab = 'pillars';
    let selectedQueueIdx = 0;
    let briefKindFilter = 'all';
    let briefEditMode = false;
    let oppSearchTerm = '';
    let selectedWfFile = 'knowledge/brand-voice.md';
    let allowNetwork = liveApi;
    const reviewedKeys = new Set();
    let rafId = null;
    let pillarMapRafId = null;
    let pollTimer = null;
    let ptrX = 0, ptrY = 0;
    let lastToastMsg = '';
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
      if (activeFilter === 'review') return item.last_status === 'waiting_for_you' || Boolean(item.approval_required);
      if (activeFilter === 'liveapi') return NETWORK_AGENTS.has(item.id);
      if (activeFilter === 'command') return /Command/i.test(item.runs_on || '');
      if (activeFilter === 'compute') return /Compute/i.test(item.runs_on || '');
      if (activeFilter === 'cloud') return /Cloud/i.test(item.runs_on || '');
      if (activeFilter === 'approval') return Boolean(item.approval_required);
      return true;
    }

    function setToast(msg) {
      lastToastMsg = String(msg || '');
      const t = root.querySelector('[data-st-toast]');
      if (t) t.textContent = lastToastMsg;
    }

    function applyRunningIndicators(live) {
      const running = new Set((live && live.running_agents) || []);
      root.querySelectorAll('[data-agent-svg]').forEach(el => {
        el.classList.toggle('is-running', running.has(el.dataset.agentSvg));
      });
      root.querySelectorAll('[data-agent-pill]').forEach(el => {
        el.classList.toggle('is-running', running.has(el.dataset.agentPill));
      });
      const pWrap = root.querySelector('[data-st-progwrap]');
      const pBar = root.querySelector('[data-st-progbar]');
      if (live && live.batch && pWrap && pBar) {
        pWrap.classList.add('is-active');
        const pct = live.batch.total > 0 ? Math.round((live.batch.completed / live.batch.total) * 100) : 10;
        pBar.style.width = `${Math.max(8, pct)}%`;
        const activeNames = Array.from(running).slice(0, 2).join(', ');
        setToast(`${live.batch.label}: ${live.batch.completed}/${live.batch.total}${activeNames ? ' · running ' + activeNames : ''}`);
      } else if (pWrap) {
        pWrap.classList.remove('is-active');
      }
    }

    function startLivePoll() {
      if (!liveApi) return;
      if (pollTimer) clearInterval(pollTimer);
      pollTimer = setInterval(async () => {
        try {
          const r = await fetch('/api/live-status', { cache: 'no-store' });
          if (r.ok) applyRunningIndicators(await r.json());
        } catch {}
      }, 420);
    }

    function stopLivePoll() {
      if (pollTimer) {
        clearInterval(pollTimer);
        pollTimer = null;
      }
      applyRunningIndicators({ running_agents: [], batch: null });
    }

    async function apiPost(endpoint, payload) {
      if (!liveApi) return null;
      setToast('Executing ' + endpoint + '...');
      const isBatch = /^\/api\/(run-|morning)/.test(endpoint);
      if (isBatch) startLivePoll();
      try {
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
      } finally {
        stopLivePoll();
      }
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
      const particles = Array.from({ length: 185 }, (_, i) => {
        const ang = (i * 137.508) * Math.PI / 180;
        const rad = 14 + Math.pow((i % 59) / 59, 0.84) * 256;
        const depth = 0.35 + (i % 5) * 0.2;
        const palette = ['#ebb568', '#f5f2ec', '#54ba91', '#e06d5b', '#c9a272'];
        return {
          ang,
          rad,
          depth,
          speed: (0.00016 + (i % 7) * 0.00004) * (i % 2 === 0 ? 1 : -1),
          size: 0.5 + (i % 4) * 0.35,
          alpha: 0.14 + (i % 5) * 0.09,
          color: palette[i % palette.length]
        };
      });

      const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
      function frame() {
        ctx.clearRect(0, 0, w, h);
        const grad = ctx.createRadialGradient(cx + ptrX * 6, cy + ptrY * 6, 10, cx, cy, 250);
        grad.addColorStop(0, 'rgba(235, 181, 104, 0.16)');
        grad.addColorStop(0.45, 'rgba(235, 181, 104, 0.04)');
        grad.addColorStop(1, 'rgba(8, 9, 11, 0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, w, h);

        // Precision astrolabe degree ticks around outer orbital ring
        ctx.strokeStyle = 'rgba(245, 242, 236, 0.09)';
        ctx.lineWidth = 1;
        for (let deg = 0; deg < 360; deg += 15) {
          const a = deg * Math.PI / 180;
          const r0 = deg % 45 === 0 ? 236 : 240;
          const r1 = 245;
          ctx.beginPath();
          ctx.moveTo(cx + r0 * Math.cos(a), cy + r0 * Math.sin(a));
          ctx.lineTo(cx + r1 * Math.cos(a), cy + r1 * Math.sin(a));
          ctx.stroke();
        }

        for (const p of particles) {
          if (!reduceMotion) p.ang += p.speed;
          const x = cx + p.rad * Math.cos(p.ang) + ptrX * 9 * p.depth;
          const y = cy + p.rad * Math.sin(p.ang) + ptrY * 9 * p.depth;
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
      const sb = STATE.scoreboard || {};
      const fin = STATE.finance || {};
      const opps = STATE.opportunities || [];
      const approvals = STATE.pending_approvals || [];
      const workflows = STATE.workflows || [];
      const leads = STATE.leads || [];
      const activeConns = (STATE.connections || []).filter(c => c.status === 'connected').length;

      const PILLAR_META = {
        scientist: { code: 'PILLAR 00', title: 'The Scientist', sched: 'Protected Core' },
        finance:   { code: 'PILLAR 01', title: 'Treasury', sched: '08:15 · 21:30 CET' },
        webip:     { code: 'PILLAR 02', title: 'Research & IP', sched: '07:17 · 16:23 CET' },
        pipeline:  { code: 'PILLAR 03', title: 'Opportunities', sched: '09:13 · 14:13 · 19:13 CET' },
        marketing: { code: 'PILLAR 04', title: 'Authority', sched: 'Daily · Automated' },
        brief:     { code: 'PILLAR 05', title: 'Deal Flow', sched: '09:13 · 14:13 · 19:13 CET' },
        map:       { code: 'PILLAR 06', title: 'Infrastructure', sched: '24/7 Cloud CI' },
        playbooks: { code: 'PLAYBOOKS', title: 'Documented Workflows', sched: '48 Specifications' }
      };

      const curPillar = PILLAR_META[activeTab] || null;
      const cashUsd = Math.round(sb.confirmed_cash_usd || fin.confirmed_cash_usd || 0);
      const backlogEur = Math.round(sb.signed_backlog_eur || 0);
      const base90Usd = Math.round(sb.forecast_90d_base_usd || 0);
      const bear90Usd = Math.round(sb.forecast_90d_bear_usd || 0);
      const hoursUsed = Number(sb.hours_week || 0);
      const llmReady = Boolean(STATE.llm && STATE.llm.llm_ready);
      const llmList = llmReady ? (STATE.llm.active_llms || []).join(' · ') : 'Offline';

      root.hidden = false;

      root.innerHTML = `
        <div class="st-os-root">
          <div class="st-os-wrap">
            <header class="st-cmd-header">
              <div class="st-cmd-brand">
                <span class="st-cmd-eyebrow"><span class="st-pulse-dot"></span>Periastra · ${liveApi ? 'Live Command Server' : 'Encrypted Private OS'}</span>
                <h2 class="st-cmd-title">Periastra Executive Command Deck</h2>
                <p class="st-cmd-sub">${esc(STATE.owner || 'Swapnil Kumar Singh')} · ${esc(STATE.location || 'Florence, Italy (CET)')} · First-Principles Physics, Multiphysics Engineering &amp; Autonomous Capital</p>
              </div>
              <div class="st-cmd-telemetry">
                <div class="st-cmd-stat"><span class="st-cmd-stat-k">Realized Capital</span><span class="st-cmd-stat-v is-gold">$${cashUsd.toLocaleString()}</span></div>
                <div class="st-cmd-stat"><span class="st-cmd-stat-k">90-Day Base</span><span class="st-cmd-stat-v">$${base90Usd.toLocaleString()}</span></div>
                <div class="st-cmd-stat"><span class="st-cmd-stat-k">Physics Suite</span><span class="st-cmd-stat-v is-gold">4/4 Float64 · 92p</span></div>
                <div class="st-cmd-stat"><span class="st-cmd-stat-k">Autonomous Fleet</span><span class="st-cmd-stat-v">${sb.active_agents || 0}/${sb.total_agents || 48} · ${activeConns} links</span></div>
              </div>
            </header>

            <nav class="st-pillar-nav" aria-label="Periastra Pillars" data-st-tabs>
              <div class="st-pillar-nav-group">
                <button type="button" class="st-pnav-btn ${activeTab === 'pillars' ? 'is-active' : ''}" data-tab="pillars">Command Map</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'scientist' ? 'is-active' : ''}" data-tab="scientist">The Scientist</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'finance' ? 'is-active' : ''}" data-tab="finance">Treasury</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'webip' ? 'is-active' : ''}" data-tab="webip">Research &amp; IP</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'pipeline' ? 'is-active' : ''}" data-tab="pipeline">Opportunities</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'marketing' ? 'is-active' : ''}" data-tab="marketing">Authority</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'brief' ? 'is-active' : ''}" data-tab="brief">Deal Flow</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'map' ? 'is-active' : ''}" data-tab="map">Infrastructure</button>
              </div>
              <div class="st-pillar-nav-group">
                <button type="button" class="st-pnav-btn ${activeTab === 'playbooks' ? 'is-active' : ''}" data-tab="playbooks">Playbooks (${workflows.length})</button>
                ${onLock ? '<button type="button" class="st-pnav-btn" data-st-lock>Lock Session</button>' : ''}
              </div>
            </nav>

            <div class="st-subpillar-bar" data-subpillar-bar ${curPillar ? '' : 'hidden'}>
              <div class="st-subpillar-left">
                <button type="button" class="st-back-btn" data-back-deck>← All 7 Pillars</button>
                <div class="st-subpillar-title-wrap">
                  <span class="st-subpillar-code" data-subpillar-code>${curPillar ? esc(curPillar.code) : ''}</span>
                  <h3 class="st-subpillar-title" data-subpillar-title>${curPillar ? esc(curPillar.title) : ''}</h3>
                </div>
              </div>
              <span class="st-pillar-sched" data-subpillar-sched>${curPillar ? esc(curPillar.sched) : ''}</span>
            </div>

            <div class="st-filter-strip" data-st-filters ${activeTab !== 'map' ? 'hidden' : ''} style="margin-bottom:16px">
              <button type="button" class="st-filter-btn ${activeFilter === 'all' ? 'is-active' : ''}" data-f="all">All Units (${(sb.total_agents || 0) + (sb.knowledge_docs || 0)})</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'liveapi' ? 'is-active' : ''}" data-f="liveapi">Live APIs (${NETWORK_AGENTS.size})</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'review' ? 'is-active' : ''}" data-f="review">Needs Review</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'command' ? 'is-active' : ''}" data-f="command">Command Node</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'compute' ? 'is-active' : ''}" data-f="compute">Compute Node</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'cloud' ? 'is-active' : ''}" data-f="cloud">Cloud CI</button>
              <button type="button" class="st-filter-btn ${activeFilter === 'approval' ? 'is-active' : ''}" data-f="approval">Sign-Off Gate</button>
            </div>

            ${liveApi ? `
              <div class="st-live-bar">
                <div class="st-live-actions">
                  <button type="button" class="st-sm-btn is-primary" data-live-daily-refresh title="Prune reviewed/deleted/stale leads, discover fresh opportunities & verify MX emails">Daily Refresh</button>
                  <button type="button" class="st-sm-btn" data-live-six-agents title="Run the 6 real multi-step LangGraph tool-calling agents (Lead Hunter, Teardown/Proof, SOW+Critic, Inbox Closer, Authority, CFO)">Run 6 Real Agents</button>
                  <button type="button" class="st-sm-btn" data-live-ask>Autonomous CEO</button>
                  <div class="st-more-wrap">
                    <button type="button" class="st-sm-btn" data-live-more-btn>More Tools ▾</button>
                    <div class="st-more-menu" data-live-more-menu hidden>
                      <button type="button" class="st-sm-btn" data-live-discover>Find Verified Emails (MX)</button>
                      <button type="button" class="st-sm-btn" data-live-all>Run All 42 Agents</button>
                      <button type="button" class="st-sm-btn" data-live-cron><span class="st-dot ${(STATE.engines && STATE.engines.scheduler && STATE.engines.scheduler.enabled) ? 'connected' : 'plugin_ready'}"></span> Auto-Cron 09/14/19 CET</button>
                      <button type="button" class="st-sm-btn" data-live-opp>+ Score Opportunity</button>
                      <button type="button" class="st-sm-btn" data-live-hours>+ Log Consulting Hours</button>
                      <button type="button" class="st-sm-btn" data-live-llmkeys>AI &amp; API Keys</button>
                      <button type="button" class="st-sm-btn" data-live-gmail-connect>Optional: Link Gmail SMTP</button>
                      <button type="button" class="st-sm-btn" data-live-refresh>Sync Live State</button>
                      <label class="st-net-toggle" title="Query live freelance platforms, ATS boards, Gmail, and free LLM APIs">
                        <input type="checkbox" data-live-net ${allowNetwork ? 'checked' : ''}> Live APIs Enabled
                      </label>
                    </div>
                  </div>
                </div>
                <span class="st-toast" data-st-toast>${(() => {
                  if (lastToastMsg) return esc(lastToastMsg);
                  const gmSt = STATE.gmail_status || {};
                  const gm = gmSt.smtp_ready
                    ? 'Gmail SMTP Live'
                    : (gmSt.password_issue ? 'Gmail App Password Invalid (needs 16 chars)' : 'Gmail 1-Click Ready');
                  return `${gm} · LLM: ${llmList}`;
                })()}</span>
              </div>
              <div class="st-progress-wrap" data-st-progwrap><div class="st-progress-bar" data-st-progbar></div></div>
            ` : ''}

            <div class="st-view" data-view="pillars" ${activeTab !== 'pillars' ? 'hidden' : ''}>
              <div data-pillars-root></div>
            </div>

            <div class="st-view" data-view="scientist" ${activeTab !== 'scientist' ? 'hidden' : ''}>
              <div data-scientist-root></div>
            </div>

            <div class="st-view" data-view="webip" ${activeTab !== 'webip' ? 'hidden' : ''}>
              <div data-webip-root></div>
            </div>

            <div class="st-view" data-view="marketing" ${activeTab !== 'marketing' ? 'hidden' : ''}>
              <div data-marketing-root></div>
            </div>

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
                  <input class="st-wf-search" data-st-search type="search" placeholder="Filter 48 playbooks (e.g. rlvr, openfoam, compute, pricing, cosmology)...">
                  <div class="st-wf-cols" data-st-wfs></div>
                </div>
              </section>

              <div class="st-dock" data-st-dock></div>
            </div>

            <div class="st-view" data-view="brief" ${activeTab !== 'brief' ? 'hidden' : ''}>
              <div class="st-panel">
                <div class="st-panel-head">
                  <div>
                    <h3 class="st-panel-title">Executive Outreach &amp; Review Studio</h3>
                    <span class="st-panel-meta">${liveApi ? 'Review verified MX emails, submit straight to Gmail, or delete permanently (tombstoned from daily refresh) · Keys J/K to navigate' : 'Review clean drafts and copy into Gmail or LinkedIn'}</span>
                  </div>
                  <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    ${liveApi ? '<button type="button" class="st-sm-btn" data-brief-daily-refresh>Refresh Leads + Emails</button>' : ''}
                    ${liveApi ? '<button type="button" class="st-sm-btn is-primary" data-brief-llm-all>Rewrite All with Real LLM</button>' : ''}
                  </div>
                </div>
                <div data-ceo-desk-strip style="margin-bottom:14px"></div>
                <div class="st-brief-chips" data-brief-chips></div>
                <div class="st-split">
                  <div class="st-split-list" data-brief-list></div>
                  <div class="st-reader" data-brief-reader></div>
                </div>
              </div>
            </div>

            <div class="st-view" data-view="pipeline" ${activeTab !== 'pipeline' ? 'hidden' : ''}>
              <div class="st-physics-grid" data-pipe-physics></div>
              <section class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Live Opportunity Radar · Scored &amp; Proof-Matched</h3>
                  <span class="st-panel-meta">${(STATE.opportunities || []).length} tracked · ${(STATE.leads || []).length} active leads</span>
                </div>
                <div class="st-opp-controls">
                  <input class="st-wf-search" style="margin:0;flex:1;min-width:220px" data-opp-search type="search" value="${esc(oppSearchTerm)}" placeholder="Filter opportunities by org, source, domain, or title (e.g. Proxima, Freelancer, CFD, RLVR)...">
                  ${liveApi ? '<button type="button" class="st-sm-btn is-primary" data-pipe-scan>Scan Live Free APIs Now</button>' : ''}
                </div>
                <div class="st-opp-table-wrap" data-pipe-opps></div>
              </section>
              <section class="st-panel" style="margin-top:14px">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Free LLM Router &amp; Deep-Tech GTM SaaS Stack</h3>
                  <span class="st-panel-meta">${(STATE.llm && STATE.llm.llm_ready) ? 'Active failover: ' + esc(STATE.llm.active_llms.join(' -> ')) : '0 LLM keys set · Click AI & Free SaaS Keys to enable real LLM loops'} · ${(STATE.llm && STATE.llm.telemetry) ? STATE.llm.telemetry.total_calls : 0} calls</span>
                </div>
                <div class="st-health-grid" data-pipe-llm></div>
                ${liveApi ? `
                  <div class="st-opp-controls" style="margin-top:12px">
                    <input class="st-wf-search" style="margin:0;flex:1;min-width:220px" data-hunter-dom type="search" placeholder="Hunter.io Free Decision-Maker Email Finder (e.g. proximafusion.com, physicsx.ai, neuralconcept.com)...">
                    <button type="button" class="st-sm-btn" data-hunter-run>Find Engineering Contacts</button>
                  </div>
                  <div class="st-panel-meta" data-hunter-out></div>
                ` : ''}
              </section>
              <section class="st-panel" style="margin-top:14px">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Free API Source Health &amp; Latency Telemetry</h3>
                  <span class="st-panel-meta">${(STATE.source_health || []).length} monitored endpoints</span>
                </div>
                <div class="st-health-grid" data-pipe-health></div>
              </section>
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

            <div class="st-view" data-view="finance" ${activeTab !== 'finance' ? 'hidden' : ''}>
              <div data-fin-root></div>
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
        const openGmailConnectModal = () => {
          const gm = STATE.gmail_status || { address: 'swapnilsingh.ph@gmail.com', smtp_ready: false };
          const issueBanner = gm.password_issue
            ? `<div class="wide" style="font-size:0.78rem;line-height:1.5;color:#ffd2c9;background:rgba(224,109,91,0.14);border:1px solid rgba(224,109,91,0.45);padding:9px 12px;border-radius:8px"><strong>Action Needed:</strong> ${esc(gm.password_issue)}</div>`
            : '';
          openFormModal(
            gm.smtp_ready ? 'Gmail Direct Send Linked ✓ (smtp.gmail.com:465)' : 'Link Your Gmail for Instant 1-Click Send From Console',
            `${issueBanner}
             <div class="wide" style="font-size:0.78rem;line-height:1.55;color:#d8d2c6;background:rgba(84,186,145,0.08);border:1px solid rgba(84,186,145,0.28);padding:10px 12px;border-radius:8px">
               <strong>1-minute setup (free &amp; 100% local in gitignored ops/secrets.json):</strong><br>
               1. Open <a class="st-link-inline" href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener">Google App Passwords ↗</a> (sign in to <strong>${esc(gm.address || 'swapnilsingh.ph@gmail.com')}</strong> with 2-Step Verification ON).<br>
               2. Name it <code>Periastra OS</code>, click <strong>Create</strong>, and copy the 16-character password.<br>
               3. Paste it below and click <strong>Connect &amp; Verify Gmail</strong> — after that, clicking <strong>Send Email</strong> sends immediately from your Gmail!
             </div>
             <label class="wide">Gmail Address<input name="address" type="email" value="${esc(gm.address || 'swapnilsingh.ph@gmail.com')}" required></label>
             <label class="wide">16-Character Google App Password (spaces automatically removed)<input name="app_password" type="password" placeholder="${gm.smtp_ready ? '•••••••• (already linked — paste a new one to rotate)' : 'e.g. abcd efgh ijkl mnop'}" required></label>`,
            'Connect & Verify Gmail',
            async obj => {
              setToast('Testing live Gmail SMTP login (smtp.gmail.com:465)...');
              const r = await apiPost('/api/gmail-connect', obj);
              if (r && r.result && r.result.ok) {
                setToast(`Gmail linked & verified (${r.result.address})! Clicking Send Email now sends directly from your Gmail.`);
              }
            }
          );
        };
        const gmConnectBtn = q('[data-live-gmail-connect]');
        if (gmConnectBtn) gmConnectBtn.onclick = openGmailConnectModal;

        const moreBtn = q('[data-live-more-btn]');
        const moreMenu = q('[data-live-more-menu]');
        if (moreBtn && moreMenu) {
          moreBtn.onclick = e => {
            e.stopPropagation();
            moreMenu.hidden = !moreMenu.hidden;
          };
          moreMenu.onclick = e => {
            if (e.target.closest('button')) moreMenu.hidden = true;
          };
        }

        const runDailyRefresh = async () => {
          try {
            setToast('Running Daily Refresh Protocol: pruning reviewed/stale leads, scanning fresh gigs & verifying MX emails...');
            const r = await apiPost('/api/daily-refresh', { wave: 'auto', allow_network: allowNetwork, max_age_days: 7 });
            if (r && r.result) {
              const pr = r.result.pruned || {};
              const em = r.result.contact_enrichment || {};
              const nh = r.result.network_health || {};
              if (nh.network_blocked) {
                setToast(`WARNING: Outbound network blocked (${nh.failed || 0}/${nh.attempted || 0} failed: ${nh.sample_error || 'offline'}). Pruned ${pr.total_pruned || 0} locally; start console outside sandbox for live wave scraping.`);
              } else {
                setToast(`Daily Refresh (Wave ${r.result.wave}): pruned ${pr.total_pruned || 0} stale/reviewed, +${r.result.total_new_deals || 0} fresh leads, +${em.found_new_emails || 0} emails (${em.mx_verified || 0} MX ✓).`);
              }
            }
          } catch (e) { setToast('Daily Refresh Error: ' + e.message); }
        };
        const dailyBtn = q('[data-live-daily-refresh]');
        if (dailyBtn) dailyBtn.onclick = runDailyRefresh;
        const sixBtn = q('[data-live-six-agents]');
        if (sixBtn) {
          sixBtn.onclick = async () => {
            try {
              setToast('Running 6 Real Autonomous Agents (Lead Hunter, Teardown/Proof, SOW+Critic, Inbox Closer, Authority, CFO)...');
              const r = await apiPost('/api/run-six-agents', { wave: 'auto', top_n: 2, allow_network: allowNetwork });
              if (r && r.result) {
                setToast(`6 Real Agents complete: ${r.result.total_tool_calls || 0} real tool calls in ${((r.result.duration_ms || 0) / 1000).toFixed(1)}s.`);
                openModal(
                  `6 Real Autonomous Agents · ${r.result.total_tool_calls || 0} Tool Calls`,
                  r.result.brief_markdown || 'Completed.',
                  `Wave ${r.result.wave} · ${((r.result.duration_ms || 0) / 1000).toFixed(1)}s`
                );
              }
            } catch (e) { setToast('6-Agent Pipeline Error: ' + e.message); }
          };
        }
        const briefDailyBtn = q('[data-brief-daily-refresh]');
        if (briefDailyBtn) briefDailyBtn.onclick = runDailyRefresh;
        const morningBtn = q('[data-live-morning]');
        if (morningBtn) {
          morningBtn.onclick = async () => {
            try { await apiPost('/api/morning', { check_pypi: allowNetwork }); setToast('Morning Page completed.'); } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        q('[data-live-all]').onclick = async () => {
          try {
            const r = await apiPost('/api/run-workforce', { allow_network: allowNetwork });
            if (r) setToast(`Executed all ${r.result.length} employees (${r.state.scoreboard.failed_runs || 0} failed).`);
          } catch (e) { setToast('Error: ' + e.message); }
        };
        const discBtn = q('[data-live-discover]');
        if (discBtn) {
          discBtn.onclick = async () => {
            try {
              setToast('Auto-discovering hiring/startup emails (inline, live job page, DDGS domain, MX check)...');
              const r = await apiPost('/api/find-email', { allow_network: true, limit: 15 });
              if (r && r.result) {
                const nh = r.result.network_health || {};
                if (nh.network_blocked) {
                  setToast(`WARNING: Email Discovery network blocked (${nh.sample_error || 'offline'}). Start console outside sandbox.`);
                } else {
                  setToast(`Email Discovery: checked ${r.result.scanned || 0} leads, found ${r.result.found || 0} emails (${r.result.mx_verified || 0} MX ✓).`);
                }
              }
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        const radBtn = q('[data-live-radars]');
        if (radBtn) {
          radBtn.onclick = async () => {
            try {
              setToast('Scanning EU Horizon/OpenAlex labs + EC SEDIA + HN Freelancer CTOs + MX verification...');
              const r = await apiPost('/api/run-radars', { allow_network: true });
              if (r && r.result) setToast(`High-Budget Radars: ${r.result.total_new_deals} new leads (${r.result.contact_enrichment.found_new_emails} new MX emails).`);
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        const memBtn = q('[data-live-memory]');
        if (memBtn) {
          memBtn.onclick = async () => {
            try {
              setToast('Indexing all portfolio pages, workbench solvers, and winning hooks into sqlite-vec...');
              const r = await apiPost('/api/index-memory', { allow_network: true });
              if (r && r.result) setToast(`sqlite-vec Memory ready: ${r.result.total_docs} docs & ${r.result.winning_hooks} winning hooks (${r.result.backend}).`);
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        const cronBtn = q('[data-live-cron]');
        if (cronBtn) {
          cronBtn.onclick = async () => {
            const curOn = !!(STATE.engines && STATE.engines.scheduler && STATE.engines.scheduler.enabled);
            try {
              const r = await apiPost('/api/scheduler-toggle', { enabled: !curOn });
              if (r && r.result) setToast(r.result.enabled ? `APScheduler active: Mon-Fri 08:30 Europe/Rome (next: ${r.result.next_run_at || 'scheduled'}).` : 'APScheduler weekday cron paused.');
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        q('[data-live-llmkeys]').onclick = () => {
          const provs = (STATE.llm && STATE.llm.providers) || [];
          const fields = provs.map(p => {
            const isUrl = p.secret_key === 'CALCOM_URL' || p.secret_key === 'OLLAMA_URL';
            return `<label class="wide">
              <span><strong>${esc(p.name)}</strong> ${p.configured ? '· <span style="color:#54ba91">configured</span>' : ''} · <a class="st-link-inline" href="${esc(p.signup_url)}" target="_blank" rel="noopener">Get Free Key ↗</a></span>
              <span class="st-health-meta">${esc(p.free_tier)}</span>
              <input name="${esc(p.secret_key)}" type="${isUrl ? 'text' : 'password'}" placeholder="${isUrl ? (p.preview || (p.secret_key === 'OLLAMA_URL' ? 'http://127.0.0.1:11434' : 'https://cal.com/your-handle/15min')) : (p.configured ? '•••••••• (saved locally in ops/secrets.json — leave blank to keep)' : 'Paste free key (stored locally in gitignored ops/secrets.json)')}">
            </label>`;
          }).join('');
          q('[data-st-mtitle]').textContent = 'AI & Free Deep-Tech SaaS Keys (Stored Locally in ops/secrets.json)';
          q('[data-st-mbody]').innerHTML = `<form id="st-llm-form" class="st-form-grid">${fields}</form>`;
          q('[data-st-mmeta]').textContent = 'Keys stay strictly local inside .gitignore-d ops/secrets.json — never pushed to GitHub or os.html';
          const box = q('[data-st-mactions]');
          box.innerHTML = '';
          const testBtn = document.createElement('button');
          testBtn.type = 'button';
          testBtn.className = 'st-sm-btn';
          testBtn.textContent = 'Test Live LLM';
          testBtn.onclick = async () => {
            try {
              const r = await apiPost('/api/llm-test', {});
              if (r && r.result) setToast(`LLM OK [${r.result.provider}:${r.result.model} · ${r.result.latency_ms}ms]: ${r.result.text.slice(0, 120)}`);
            } catch (e) { setToast('LLM Test: ' + e.message); }
          };
          const saveBtn = document.createElement('button');
          saveBtn.type = 'button';
          saveBtn.className = 'st-sm-btn is-primary';
          saveBtn.textContent = 'Save Keys Locally';
          saveBtn.onclick = async () => {
            const fd = new FormData(q('#st-llm-form'));
            try {
              const r = await apiPost('/api/llm-config', Object.fromEntries(fd.entries()));
              q('[data-st-modal]').classList.remove('open');
              if (r) setToast('Saved local keys. Active LLMs: ' + ((r.result.active_llms || []).join(', ') || 'none'));
            } catch (e) { setToast('Error: ' + e.message); }
          };
          box.appendChild(testBtn);
          box.appendChild(saveBtn);
          q('[data-st-modal]').classList.add('open');
        };
        q('[data-live-ask]').onclick = () => openFormModal(
          'Autonomous Tool-Calling CEO Supervisor (LangGraph + Live Tools)',
          `<label class="wide">Give your autonomous CEO agent a mission (it dynamically calls live freelance/finance/RAG/physics/SOW tools on its own)
             <textarea name="mission" rows="4" placeholder="e.g. Inspect my real December earnings, find the highest-ROI open freelance CFD/thermal gig, read its live job page, match my closest workbench proof, and generate a 1-Page PoV SOW." required></textarea>
           </label>`,
          'Launch Autonomous Agent',
          async obj => {
            setToast('Autonomous CEO Agent deciding & calling real tools...');
            const r = await apiPost('/api/autonomous-ceo', { mission: obj.mission, allow_network: true, max_steps: 6 });
            if (r && r.result) {
              const traceTxt = (r.result.trace || []).map(t => `Step ${t.step}: ${t.tool}(${JSON.stringify(t.args || {})}) -> ${t.ok ? 'OK' : 'WARN'} (${t.latency_ms || 0}ms)`).join('\n');
              const fullTxt = `${r.result.final_answer}\n\n--- Autonomous Tool-Calling Trace (${r.result.steps_count} tool calls) ---\n${traceTxt}`;
              openModal(`Autonomous CEO [${r.result.engine} · ${r.result.provider}:${r.result.model}]`, fullTxt, `Run #${r.result.run_id} · ${r.result.steps_count} real tool calls executed`);
            }
          }
        );
        const briefLlmAll = q('[data-brief-llm-all]');
        if (briefLlmAll) {
          briefLlmAll.onclick = async () => {
            try {
              const r = await apiPost('/api/llm-rewrite-all', {});
              if (r && r.result) setToast(`Upgraded ${r.result.rewritten} drafts with real LLM reasoning.`);
            } catch (e) { setToast('LLM Rewrite: ' + e.message); }
          };
        }
        q('[data-live-refresh]').onclick = async () => {
          try {
            const r = await fetch('/api/state', { cache: 'no-store' });
            if (!r.ok) throw new Error('HTTP ' + r.status);
            STATE = await r.json();
            lastToastMsg = 'Refreshed live state.';
            renderShell();
          } catch (e) { setToast('Sync Error: ' + e.message); }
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
          'Log Research & Consulting Hours',
          `<label>Hours<input name="hours" type="number" step="0.5" min="0.5" value="2.0" required></label>
           <label>Client / Track<input name="client" placeholder="e.g. micro1 / Singularity INC" required></label>
           <label class="wide">Work Note<input name="note" placeholder="e.g. RLVR PDE verifier derivation"></label>`,
          'Log Hours',
          async obj => {
            const r = await apiPost('/api/hours', obj);
            if (r) setToast(`Logged ${obj.hours}h · Week total: ${r.result.this_week_hours}h.`);
          }
        );
      }

      function switchTab(name) {
        activeTab = name;
        briefEditMode = false;
        if (name !== 'pillars' && pillarMapRafId) {
          cancelAnimationFrame(pillarMapRafId);
          pillarMapRafId = null;
        }
        root.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('is-active', b.dataset.tab === name));
        root.querySelectorAll('[data-view]').forEach(v => { v.hidden = v.dataset.view !== name; });
        const fStrip = q('[data-st-filters]');
        if (fStrip) fStrip.hidden = name !== 'map';
        const subBar = q('[data-subpillar-bar]');
        const meta = PILLAR_META[name] || null;
        if (subBar) {
          subBar.hidden = !meta;
          if (meta) {
            q('[data-subpillar-code]').textContent = meta.code;
            q('[data-subpillar-title]').textContent = meta.title;
            q('[data-subpillar-sched]').textContent = meta.sched;
          }
        }
        if (name === 'pillars') renderPillarsDeck();
        if (name === 'scientist') renderScientistView();
        if (name === 'webip') renderWebIpView();
        if (name === 'marketing') renderMarketingView();
        if (name === 'brief') renderBriefView();
        if (name === 'pipeline') renderPipelineView();
        if (name === 'playbooks') renderPlaybooksView(q('[data-pb-search]').value);
        if (name === 'finance') renderFinanceView();
        if (name === 'map') {
          renderArchitecture();
        }
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }

      const backDeckBtn = q('[data-back-deck]');
      if (backDeckBtn) backDeckBtn.onclick = () => switchTab('pillars');

      function renderPillarsDeck() {
        const host = q('[data-pillars-root]');
        if (!host) return;
        const brandPosts = approvals.filter(a => a.table === 'brand_queue');
        const highFitOpps = opps.filter(o => Number(o.fit_score || 0) >= 80).length;
        const sentLeads = leads.filter(l => /sent|replied|won/i.test(String(l.crm_stage || l.status || ''))).length;
        const repliedLeads = leads.filter(l => /replied|won/i.test(String(l.crm_stage || l.status || ''))).length;
        const activeAgents = Number(sb.active_agents || 0);
        const totalAgents = Number(sb.total_agents || 48);
        const failedRuns = Number(sb.failed_runs || 0);
        const llmCalls = Number(sb.llm_calls || 0);

        // SVG 00: Cosmic-to-Continuum Research Scale Spectrum (10^-35 m -> 10^26 m)
        const svgSoul = `
          <svg viewBox="0 0 290 156" role="img" aria-label="Research scale spectrum from Planck length to cosmological horizon">
            <defs>
              <linearGradient id="stScaleLine" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="rgba(244,190,87,0.35)"/>
                <stop offset="50%" stop-color="#f4be57"/>
                <stop offset="100%" stop-color="#fff5dc"/>
              </linearGradient>
            </defs>
            <text x="8" y="15" fill="#ebb568" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="8.2" letter-spacing="0.1em">THE SCALE SPECTRUM · 61 ORDERS OF MAGNITUDE</text>
            <line x1="8" y1="23" x2="282" y2="23" stroke="rgba(245,242,236,0.09)"/>
            <!-- Wave envelope across physical regimes -->
            <path d="M 14 70 C 44 38, 72 96, 108 58 C 142 26, 174 88, 214 52 C 240 32, 260 44, 276 38"
              fill="none" stroke="rgba(244,190,87,0.35)" stroke-width="1.3"/>
            <line x1="14" y1="74" x2="276" y2="74" stroke="url(#stScaleLine)" stroke-width="1.6"/>
            ${[
              [18, '10⁻³⁵m', 'Planck', 'String'],
              [70, '10⁻⁹m', 'Cryo 18K', 'Quantum'],
              [122, '10⁻³m', 'HBM4 CHT', 'Thermal'],
              [174, '10⁰m', 'CFD / MHD', 'Continuum'],
              [226, '10⁷m', 'Orbital', 'FRB'],
              [274, '10²⁶m', 'Horizon', 'CMB']
            ].map(([x, exp, topL, botL], idx) => `
              <line x1="${x}" y1="67" x2="${x}" y2="81" stroke="${idx % 2 === 0 ? '#f4be57' : 'rgba(245,242,236,0.55)'}" stroke-width="1.1"/>
              <circle cx="${x}" cy="74" r="${idx === 2 || idx === 5 ? 3.2 : 2.2}" fill="${idx === 2 || idx === 5 ? '#fff5dc' : '#f4be57'}"/>
              <text x="${x}" y="94" text-anchor="middle" fill="#ebb568" font-family="ui-monospace,monospace" font-size="7.2">${exp}</text>
              <text x="${x}" y="106" text-anchor="middle" fill="#f5f2ec" font-family="ui-monospace,monospace" font-size="7">${topL}</text>
              <text x="${x}" y="116" text-anchor="middle" fill="#7d7870" font-family="ui-monospace,monospace" font-size="6.5">${botL}</text>
            `).join('')}
            <line x1="8" y1="128" x2="282" y2="128" stroke="rgba(245,242,236,0.08)"/>
            <text x="8" y="143" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="7.8">AXIOM: EXACT CONSERVATION · ZERO HAND-WAVING</text>
            <text x="282" y="143" text-anchor="end" fill="#ebb568" font-family="ui-monospace,monospace" font-size="7.8">FLOAT64</text>
          </svg>`;

        // SVG 01: Treasury — Smooth Stochastic Capital Trajectory Fan (Monochrome Obsidian & Gold)
        const maxFin = Math.max(1000, base90Usd * 1.35, cashUsd * 2.5);
        const fy = v => (82 - Math.min(64, (Math.max(0, v) / maxFin) * 62)).toFixed(1);
        const yCash = fy(cashUsd);
        const yBear = fy(cashUsd + bear90Usd);
        const yBase = fy(cashUsd + base90Usd);
        const yBull = fy(cashUsd + base90Usd * 1.35);
        const svgCfo = `
          <svg viewBox="0 0 320 96" role="img" aria-label="Realized capital and 90-day stochastic trajectory">
            <defs>
              <linearGradient id="stCfoFan" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="rgba(244,190,87,0.04)"/>
                <stop offset="100%" stop-color="rgba(244,190,87,0.22)"/>
              </linearGradient>
            </defs>
            <line x1="12" y1="82" x2="308" y2="82" stroke="rgba(245,242,236,0.12)" stroke-width="1"/>
            <line x1="12" y1="50" x2="308" y2="50" stroke="rgba(245,242,236,0.05)" stroke-dasharray="2 3"/>
            <line x1="12" y1="20" x2="308" y2="20" stroke="rgba(245,242,236,0.05)" stroke-dasharray="2 3"/>
            <path d="M 90 ${yCash} Q 198 ${((+yCash + +yBull) / 2 - 4).toFixed(1)} 304 ${yBull} L 304 ${yBear} Q 198 ${((+yCash + +yBear) / 2 + 2).toFixed(1)} 90 ${yCash} Z" fill="url(#stCfoFan)"/>
            <path d="M 14 78 Q 52 75 90 ${yCash}" fill="none" stroke="#fff5dc" stroke-width="2"/>
            <path d="M 90 ${yCash} Q 198 ${((+yCash + +yBase) / 2 - 2).toFixed(1)} 304 ${yBase}" fill="none" stroke="#f4be57" stroke-width="1.8" stroke-dasharray="4 3"/>
            <circle cx="90" cy="${yCash}" r="3.4" fill="#fff5dc"/>
            <circle cx="304" cy="${yBase}" r="3.0" fill="#f4be57"/>
            <text x="12" y="13" fill="#7d7870" font-family="ui-monospace,monospace" font-size="8.2">STOCHASTIC CAPITAL FAN · P10 / P50 / P90</text>
            <text x="308" y="13" text-anchor="end" fill="#ebb568" font-family="ui-monospace,monospace" font-size="8.2">P50 $${base90Usd.toLocaleString()}</text>
            <text x="12" y="93" fill="#7d7870" font-family="ui-monospace,monospace" font-size="7.4">REALIZED $${cashUsd.toLocaleString()}</text>
            <text x="308" y="93" text-anchor="end" fill="#7d7870" font-family="ui-monospace,monospace" font-size="7.4">+90D HORIZON</text>
          </svg>`;

        // SVG 02: Website, R&D & 4-Engine Float64 Verification Telemetry
        const svgWebIp = `
          <svg viewBox="0 0 320 94" role="img" aria-label="Four-engine float64 verification telemetry">
            <text x="10" y="13" fill="#7d7870" font-family="ui-monospace,monospace" font-size="8.5">FLOAT64 VERIFICATION SUITE · 4/4 PASS</text>
            <text x="310" y="13" text-anchor="end" fill="#54ba91" font-family="ui-monospace,monospace" font-size="8.5">92 PAGES · 37 TOOLS</text>
            ${[
              ['RLVR 5-Gate IPT', 96, '#ebb568', '0/190 hacks'],
              ['Guard MAC Curl', 92, 'rgba(235,181,104,0.78)', '2.7e-17 div'],
              ['CoolOps CHT Twin', 88, 'rgba(245,242,236,0.58)', '0.02% bal'],
              ['Adjoint vs FD', 84, 'rgba(245,242,236,0.38)', '5.9e-09 rel']
            ].map(([lbl, pct, col, val], i) => {
              const y = 26 + i * 17;
              const bw = Math.round((pct / 100) * 124);
              return `
                <text x="10" y="${y + 8}" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="8">${lbl}</text>
                <rect x="112" y="${y + 1}" width="124" height="7" rx="1.5" fill="rgba(245,242,236,0.06)"/>
                <rect x="112" y="${y + 1}" width="${bw}" height="7" rx="1.5" fill="${col}"/>
                <text x="310" y="${y + 8}" text-anchor="end" fill="${col}" font-family="ui-monospace,monospace" font-size="8">${val}</text>`;
            }).join('')}
          </svg>`;

        // SVG 03: Opportunity & Funding Radar Fit-Score Spectrum
        const bins = [0, 0, 0, 0, 0, 0];
        for (const o of opps) {
          const s = Number(o.fit_score || 55);
          const idx = Math.max(0, Math.min(5, Math.floor((s - 40) / 10)));
          bins[idx] += 1;
        }
        const bMax = Math.max(1, ...bins);
        const svgRadar = `
          <svg viewBox="0 0 320 94" role="img" aria-label="Opportunity radar fit-score distribution">
            <text x="10" y="13" fill="#7d7870" font-family="ui-monospace,monospace" font-size="8.5">3-WAVE FIT SPECTRUM (40 → 100)</text>
            <text x="310" y="13" text-anchor="end" fill="#ebb568" font-family="ui-monospace,monospace" font-size="8.5">${highFitOpps} HIGH-FIT ≥80</text>
            <line x1="10" y1="78" x2="310" y2="78" stroke="rgba(245,242,236,0.12)"/>
            ${bins.map((cnt, i) => {
              const h = Math.max(4, Math.round((cnt / bMax) * 50));
              const x = 18 + i * 48;
              const col = i >= 4 ? '#ebb568' : (i >= 3 ? 'rgba(235,181,104,0.55)' : 'rgba(245,242,236,0.22)');
              return `
                <rect x="${x}" y="${78 - h}" width="32" height="${h}" rx="1.5" fill="${col}"/>
                <text x="${x + 16}" y="${74 - h}" text-anchor="middle" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="7.5">${cnt}</text>
                <text x="${x + 16}" y="89" text-anchor="middle" fill="#7d7870" font-family="ui-monospace,monospace" font-size="7.5">${40 + i * 10}+</text>`;
            }).join('')}
          </svg>`;

        // SVG 04: Autonomous Marketing & Authority Output
        const qPosts = Number(sb.posts_queued || brandPosts.length || 0);
        const appPosts = Number(sb.posts_approved || 0);
        const svgMkt = `
          <svg viewBox="0 0 320 94" role="img" aria-label="Research authority and brand distribution telemetry">
            <text x="10" y="13" fill="#7d7870" font-family="ui-monospace,monospace" font-size="8.5">RESEARCH AMPLIFICATION CHANNELS</text>
            <text x="310" y="13" text-anchor="end" fill="#ebb568" font-family="ui-monospace,monospace" font-size="8.5">${qPosts} QUEUED · ${appPosts} LIVE</text>
            ${[
              ['arXiv Verification Notes', 92, '#ebb568', 'Daily 07:17'],
              ['LinkedIn / X Dispatches', Math.max(24, Math.min(95, (qPosts + appPosts) * 14)), 'rgba(235,181,104,0.72)', `${qPosts} ready`],
              ['INSPIRE / ORCID / Scholar', 80, 'rgba(245,242,236,0.52)', 'Weekly Sun'],
              ['News & Lab Releases', 62, 'rgba(245,242,236,0.32)', 'Automated']
            ].map(([lbl, pct, col, val], i) => {
              const y = 26 + i * 17;
              const bw = Math.round((pct / 100) * 108);
              return `
                <text x="10" y="${y + 8}" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="8">${lbl}</text>
                <rect x="142" y="${y + 1}" width="108" height="7" rx="1.5" fill="rgba(245,242,236,0.06)"/>
                <rect x="142" y="${y + 1}" width="${bw}" height="7" rx="1.5" fill="${col}"/>
                <text x="310" y="${y + 8}" text-anchor="end" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="7.8">${val}</text>`;
            }).join('')}
          </svg>`;

        // SVG 05: Outbound Deal Flow Conversion Funnel
        const fStages = [
          ['Radar', opps.length, '#ebb568'],
          ['Queue', approvals.length, 'rgba(235,181,104,0.72)'],
          ['Sent', sentLeads, 'rgba(245,242,236,0.55)'],
          ['Replied', repliedLeads, '#fff5dc']
        ];
        const fMax = Math.max(1, ...fStages.map(s => s[1]));
        const svgDeal = `
          <svg viewBox="0 0 320 94" role="img" aria-label="Outbound deal flow conversion funnel">
            <text x="10" y="13" fill="#7d7870" font-family="ui-monospace,monospace" font-size="8.5">DEAL FUNNEL · DAY-4 / DAY-9 ENGINE</text>
            <text x="310" y="13" text-anchor="end" fill="#ebb568" font-family="ui-monospace,monospace" font-size="8.5">${sb.contacts_found_count || 0} MX EMAILS</text>
            ${fStages.map(([lbl, cnt, col], i) => {
              const y = 26 + i * 17;
              const bw = Math.max(8, Math.round((cnt / fMax) * 194));
              return `
                <text x="10" y="${y + 8}" fill="#b3aea4" font-family="ui-monospace,monospace" font-size="8">${lbl}</text>
                <rect x="70" y="${y + 1}" width="194" height="8" rx="1.5" fill="rgba(245,242,236,0.06)"/>
                <rect x="70" y="${y + 1}" width="${bw}" height="8" rx="1.5" fill="${col}"/>
                <text x="310" y="${y + 8}" text-anchor="end" fill="${col}" font-family="ui-monospace,monospace" font-size="8.2">${cnt}</text>`;
            }).join('')}
          </svg>`;

        // SVG 06: Cloud Infrastructure & 48-Agent Orbital Topology
        const svgCloud = `
          <svg viewBox="0 0 320 94" role="img" aria-label="Cloud infrastructure orbital topology and LLM circuit breaker">
            <g transform="translate(54 50)">
              <circle r="34" fill="none" stroke="rgba(245,242,236,0.1)" stroke-dasharray="2 3"/>
              <circle r="22" fill="none" stroke="rgba(235,181,104,0.34)"/>
              <circle r="8" fill="rgba(235,181,104,0.22)" stroke="#ebb568"/>
              <circle cx="0" cy="-34" r="2.6" fill="#ebb568"/>
              <circle cx="30" cy="16" r="2.6" fill="rgba(235,181,104,0.75)"/>
              <circle cx="-30" cy="16" r="2.6" fill="rgba(245,242,236,0.65)"/>
              <circle cx="22" cy="-2" r="2.2" fill="#fff5dc"/>
            </g>
            <g font-family="ui-monospace,monospace" font-size="8.2">
              <text x="108" y="19" fill="#7d7870">24/7 GITHUB ACTIONS · SIGNED HEARTBEAT</text>
              <line x1="108" y1="25" x2="310" y2="25" stroke="rgba(245,242,236,0.09)"/>
              <text x="108" y="40" fill="#b3aea4">LLM Failover</text>
              <text x="310" y="40" text-anchor="end" fill="#ebb568">${llmReady ? ((STATE.llm.active_llms || []).length + ' Active · Auto') : 'Offline'}</text>
              <text x="108" y="56" fill="#b3aea4">Telegram Bot</text>
              <text x="310" y="56" text-anchor="end" fill="#54ba91">@periastra_swapnil_bot</text>
              <text x="108" y="72" fill="#b3aea4">Workforce Units</text>
              <text x="310" y="72" text-anchor="end" fill="#f5f2ec">${activeAgents}/${totalAgents} · ${failedRuns} failed</text>
              <text x="108" y="86" fill="#7d7870">Circuit Breaker: 90s Cooldown Armed</text>
            </g>
          </svg>`;

        const PILLAR_CARDS = [
          {
            tab: 'finance', sched: '08:15 · 21:30 CET',
            title: 'Treasury',
            desc: 'Live capital ledger, dynamic platform tier velocity, Italian Forfettario tax science, and five-year stochastic trajectories.',
            svg: svgCfo,
            kpis: [
              ['Realized Capital', `$${cashUsd.toLocaleString()}`, 'is-gold'],
              ['90-Day Base', `$${base90Usd.toLocaleString()}`, ''],
              ['Signed Backlog', `€${backlogEur.toLocaleString()}`, ''],
              ['Tax Architecture', 'Forfettario 5%', '']
            ],
            cta: 'Enter Treasury'
          },
          {
            tab: 'webip', sched: '07:17 · 16:23 CET',
            title: 'Research & IP',
            desc: 'Autonomous daily arXiv float64 cross-checks, certified neural-PDE kernels, 37 browser solvers, and defensible engineering IP.',
            svg: svgWebIp,
            kpis: [
              ['Published Estate', '92 Pages · 37 Tools', 'is-gold'],
              ['Flagship Solvers', '4 Certified Kernels', ''],
              ['Quality Shields', '7 Blocking Gates', ''],
              ['Daily Cadence', 'arXiv + Site R&D', '']
            ],
            cta: 'Enter Research & IP'
          },
          {
            tab: 'pipeline', sched: '09:13 · 14:13 · 19:13 CET',
            title: 'Opportunities',
            desc: 'Continuous three-wave intelligence surfacing high-conviction consulting contracts, research grants, and deep-tech mandates.',
            svg: svgRadar,
            kpis: [
              ['Scored Mandates', `${opps.length} tracked`, 'is-gold'],
              ['High-Signal (≥80)', `${highFitOpps} priority`, ''],
              ['MX-Verified Emails', `${sb.contacts_found_count || 0} direct`, ''],
              ['Active CRM', `${leads.length} threads`, '']
            ],
            cta: 'Enter Opportunities'
          },
          {
            tab: 'marketing', sched: 'Daily · Automated',
            title: 'Authority',
            desc: 'Peer-grade technical dispatches, live arXiv verification strips, newsroom releases, and compounding INSPIRE-HEP reach.',
            svg: svgMkt,
            kpis: [
              ['Staged Dispatches', `${qPosts} ready`, 'is-gold'],
              ['Published Proofs', `${appPosts} live`, ''],
              ['Product Strips', '3 Live Flagships', ''],
              ['Scholar Sync', 'Sun 06:29 CET', '']
            ],
            cta: 'Enter Authority'
          },
          {
            tab: 'brief', sched: '09:13 · 14:13 · 19:13 CET',
            title: 'Deal Flow',
            desc: 'Executive Morning Desk, direct GitHub maintainer discovery, bespoke PoV briefs, Gmail staging, and Day-4 / Day-9 follow-ups.',
            svg: svgDeal,
            kpis: [
              ['Action Packages', `${approvals.length} ready`, 'is-gold'],
              ['Staged Drafts', `${sb.gmail_drafts_count || 0} in Gmail`, ''],
              ['Sent / Replied', `${sentLeads} / ${repliedLeads}`, ''],
              ['Execution Policy', 'Human-Verified Only', '']
            ],
            cta: 'Enter Deal Flow'
          },
          {
            tab: 'map', sched: '24/7 Cloud CI',
            title: 'Infrastructure',
            desc: 'Unattended 24/7 cloud execution, 48 documented workflows, multi-LLM circuit breaker, signed heartbeats, and Telegram control.',
            svg: svgCloud,
            kpis: [
              ['Autonomous Fleet', `${activeAgents}/${totalAgents} active`, 'is-gold'],
              ['LLM Invocations', `${llmCalls} traced`, ''],
              ['System Faults', `${failedRuns} errors`, ''],
              ['Specifications', `${workflows.length} playbooks`, '']
            ],
            cta: 'Enter Infrastructure'
          }
        ];

        const CLOCK_SLOTS = [
          ['07:17 CET', 'Daily Research Note', 'Research & IP', 'webip'],
          ['08:15 CET', 'Morning CFO Pulse', 'Treasury', 'finance'],
          ['09:13 CET', 'Wave 1 + 6 Agents', 'Deal Flow', 'brief'],
          ['14:13 CET', 'Wave 2 ATS + GitHub', 'Opportunities', 'pipeline'],
          ['16:23 CET', 'Site R&D Engineer', 'Research & IP', 'webip'],
          ['19:13 CET', 'Wave 3 EU Remote', 'Deal Flow', 'brief'],
          ['21:30 CET', 'Evening Cash Close', 'Treasury', 'finance']
        ];

        host.innerHTML = `
          <section class="st-map-hero" aria-label="Interactive Seven-Pillar Neural Command Map">
            <div class="st-map-hero-head">
              <div class="st-map-hero-title">
                <span>Click Any Pillar To Reveal Sub-Pillars · Click Again To Enter</span>
                <h3>Periastra Living Architecture</h3>
              </div>
              <div class="st-map-legend" data-map-filter-bar>
                <button type="button" class="st-map-pill is-active" data-map-filter="all">Overview</button>
                <button type="button" class="st-map-pill" data-map-filter="scientist">The Scientist</button>
                <button type="button" class="st-map-pill" data-map-filter="finance">Treasury</button>
                <button type="button" class="st-map-pill" data-map-filter="webip">Research &amp; IP</button>
                <button type="button" class="st-map-pill" data-map-filter="pipeline">Opportunities</button>
                <button type="button" class="st-map-pill" data-map-filter="marketing">Authority</button>
                <button type="button" class="st-map-pill" data-map-filter="brief">Deal Flow</button>
                <button type="button" class="st-map-pill" data-map-filter="map">Infrastructure</button>
              </div>
            </div>
            <div class="st-map-canvas-wrap">
              <canvas class="st-map-canvas" data-pillar-map width="1320" height="610" role="img" aria-label="Interactive seven-pillar architectural map centered on Swapnil Kumar Singh"></canvas>
            </div>
            <div class="st-map-readout" data-map-readout>
              <div class="st-map-readout-copy">
                <span class="st-map-readout-title" data-mr-title>The Scientist</span>
                <span class="st-map-readout-desc" data-mr-desc>Click any pillar on the map to expand its sub-pillars; click again or select a sub-pillar to open its dashboard.</span>
              </div>
              <button type="button" class="st-map-readout-cta" data-mr-cta data-open-pillar="scientist">Open The Scientist →</button>
            </div>
          </section>

          <article class="st-soul-card" role="button" tabindex="0" data-open-pillar="scientist" aria-label="Open The Scientist">
            <div class="st-portrait-frame">
              <div class="st-portrait-mat">
                <img src="assets/portrait-about.webp" alt="Swapnil Kumar Singh — Computational Physicist and Multiphysics Engineer" loading="eager">
              </div>
              <div class="st-portrait-caption">
                <strong>Swapnil Kumar Singh</strong>
                <span>Florence · CET</span>
              </div>
            </div>

            <div class="st-soul-copy">
              <div>
                <div class="st-pillar-meta-row">
                  <span class="st-pillar-code">Intellectual Core</span>
                  <span class="st-pillar-sched">First Principles · Float64</span>
                </div>
                <h3 class="st-soul-title" style="margin-top:8px">The Scientist</h3>
                <p class="st-soul-lede" style="margin-top:8px">
                  First-principles mathematics, theoretical cosmology, and continuum multiphysics unified under a single standard: exact conservation, zero hand-waving, and verifiable computation from Planck scales to the cosmic horizon.
                </p>
              </div>
              <div class="st-discipline-grid">
                <div class="st-discipline-item"><strong>Cosmology &amp; Gravitation</strong><span>Inflation · ACT/DESI · JWST · Bianchi IX</span></div>
                <div class="st-discipline-item"><strong>Multiphysics Engineering</strong><span>CFD · CHT Cooling · Aeroacoustics · FEM</span></div>
                <div class="st-discipline-item"><strong>Conservation-Law SciML</strong><span>Pi_FVM · MAC Curl · Split-Conformal UQ</span></div>
                <div class="st-discipline-item"><strong>Mathematical Synthesis</strong><span>Variational PDEs · Florence MS · Deep Work</span></div>
              </div>
            </div>

            <div class="st-soul-telemetry">
              <div class="st-soul-svg-box">${svgSoul}</div>
              <div class="st-pillar-open-row">
                <span>Enter The Scientist Sanctuary</span>
                <span class="st-pillar-open-arrow">→</span>
              </div>
            </div>
          </article>

          <div class="st-pillar-section-head">
            <h3>Operational Pillars</h3>
            <span>Click any pillar to open its dedicated dashboard</span>
          </div>

          <section class="st-pillar-grid">
            ${PILLAR_CARDS.map(p => `
              <article class="st-pillar-card" role="button" tabindex="0" data-open-pillar="${p.tab}" aria-label="Open ${esc(p.title)}">
                <div>
                  <div class="st-pillar-meta-row">
                    <span class="st-pillar-sched">${esc(p.sched)}</span>
                  </div>
                  <h4 class="st-pillar-title">${esc(p.title)}</h4>
                  <p class="st-pillar-desc">${esc(p.desc)}</p>
                </div>
                <div class="st-pillar-graphic">${p.svg}</div>
                <div>
                  <div class="st-pillar-kpis">
                    ${p.kpis.map(([l, v, cls]) => `
                      <div class="st-pkpi"><span class="st-pkpi-l">${esc(l)}</span><span class="st-pkpi-v ${cls}">${esc(v)}</span></div>
                    `).join('')}
                  </div>
                  <div class="st-pillar-open-row" style="margin-top:10px">
                    <span>${esc(p.cta)}</span>
                    <span class="st-pillar-open-arrow">→</span>
                  </div>
                </div>
              </article>
            `).join('')}
          </section>

          <section class="st-clock-strip">
            <div class="st-panel-head" style="margin-bottom:0">
              <h3 class="st-panel-title">Staggered 24/7 Autonomous Clockwork (Europe/Rome CET)</h3>
              <span class="st-panel-meta">Click any scheduled cycle to inspect its pillar</span>
            </div>
            <div class="st-clock-row">
              ${CLOCK_SLOTS.map(([tm, nm, pl, tb]) => `
                <div class="st-clock-slot" role="button" tabindex="0" data-open-pillar="${tb}">
                  <span class="st-clock-time">${esc(tm)}</span>
                  <span class="st-clock-name">${esc(nm)}</span>
                  <span class="st-clock-pillar">${esc(pl)}</span>
                </div>
              `).join('')}
            </div>
          </section>
        `;

        host.querySelectorAll('[data-open-pillar]').forEach(el => {
          const go = () => switchTab(el.dataset.openPillar);
          el.onclick = go;
          el.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
        });

        // Mount Monochrome Champagne-Gold & Warm-Obsidian Seven-Pillar Living Map
        // Sub-pillars stay hidden at rest and bloom smoothly ONLY after clicking a pillar.
        const mapCv = host.querySelector('[data-pillar-map]');
        if (mapCv) {
          if (pillarMapRafId) {
            cancelAnimationFrame(pillarMapRafId);
            pillarMapRafId = null;
          }
          const W = 1320, H = 610;
          const cx = W * 0.5, cy = H * 0.505;
          const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
          let expandedPillar = null; // null = serene 7-pillar resting view; id = blooms that pillar's sub-pillars
          let hoverNode = null;
          let mapT = 0;

          const GOLD = '#f4be57';
          const IVORY = '#fff5dc';
          const rgba = (hex, a) => {
            const h = hex.replace('#', '');
            const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
            return `rgba(${r},${g},${b},${Math.max(0, Math.min(1, a)).toFixed(3)})`;
          };
          const cubicPt = (p0, p1, p2, p3, u) => {
            const m = 1 - u;
            return {
              x: m*m*m*p0.x + 3*m*m*u*p1.x + 3*m*u*u*p2.x + u*u*u*p3.x,
              y: m*m*m*p0.y + 3*m*m*u*p1.y + 3*m*u*u*p2.y + u*u*u*p3.y
            };
          };
          const makeCurve = (a, b, bend = 0.2) => {
            const dx = b.x - a.x, dy = b.y - a.y;
            const nx = -dy * bend, ny = dx * bend;
            return {
              p0: { x: a.x, y: a.y },
              p1: { x: a.x + dx * 0.34 + nx * 0.72, y: a.y + dy * 0.34 + ny * 0.72 },
              p2: { x: a.x + dx * 0.68 - nx * 0.36, y: a.y + dy * 0.68 - ny * 0.36 },
              p3: { x: b.x, y: b.y }
            };
          };

          const portraitImg = new Image();
          let portraitReady = false;
          portraitImg.onload = () => { portraitReady = true; };
          portraitImg.src = 'assets/portrait-about.webp';

          const CORE = {
            id: 'scientist', tab: 'scientist', tier: 0, x: cx, y: cy, r: 58,
            label: 'The Scientist',
            desc: 'Cosmology, gravitation, multiphysics CFD/CHT, conservation-law SciML, and Florence MS.',
            cta: 'Open The Scientist →',
            sats: [
              ['Cosmology', -145, -108],
              ['Multiphysics', 145, -108],
              ['Scientific AI', -155, 112],
              ['Florence MS', 155, 112]
            ],
            curAlpha: 1, curScale: 1, bloom: 0
          };

          const HUB_SPECS = [
            {
              id: 'finance', tab: 'finance',
              label: 'Treasury',
              desc: `Confirmed $${cashUsd.toLocaleString()} · 90-day base $${base90Usd.toLocaleString()} · Italy Forfettario tax vault & stochastic forecast.`,
              cta: 'Open Treasury →',
              x: cx - 320, y: cy - 165,
              sats: [
                ['Live Ledger', -172, -62],
                ['micro1 Tiers', -86, -106],
                ['Tax Vault', -192, 16],
                ['Forecast', 64, -96]
              ]
            },
            {
              id: 'webip', tab: 'webip',
              label: 'Research & IP',
              desc: 'Daily arXiv float64 verification notes, 4 flagship physics solvers, 37-tool workbench, and patent pipeline.',
              cta: 'Open Research & IP →',
              x: cx + 320, y: cy - 165,
              sats: [
                ['Daily Notes', 172, -62],
                ['Flagships', 86, -106],
                ['Workbench', 192, 16],
                ['Patents', -64, -96]
              ]
            },
            {
              id: 'pipeline', tab: 'pipeline',
              label: 'Opportunities',
              desc: `${opps.length} scored opportunities · ${sb.contacts_found_count || 0} MX-verified contacts across grants, startups & contracts.`,
              cta: 'Open Opportunities →',
              x: cx - 385, y: cy + 6,
              sats: [
                ['3-Wave Radar', -172, -46],
                ['Grants', -172, 46],
                ['ATS Boards', -78, 88],
                ['Freelance', -78, -82]
              ]
            },
            {
              id: 'marketing', tab: 'marketing',
              label: 'Authority',
              desc: `${qPosts} queued dispatches · research notes, newsroom releases, LinkedIn/X proofs, and weekly INSPIRE sync.`,
              cta: 'Open Authority →',
              x: cx + 385, y: cy + 6,
              sats: [
                ['Dispatches', 172, -46],
                ['Newsroom', 172, 46],
                ['INSPIRE Sync', 78, 88],
                ['Proof Strips', 78, -82]
              ]
            },
            {
              id: 'brief', tab: 'brief',
              label: 'Deal Flow',
              desc: `${approvals.length} review packages · CEO Morning Desk, GitHub maintainer discovery, Gmail drafts & Day-4/9 follow-ups.`,
              cta: 'Open Deal Flow →',
              x: cx - 320, y: cy + 174,
              sats: [
                ['Morning Desk', -172, 54],
                ['GitHub Leads', -86, 94],
                ['Follow-Ups', 64, 88],
                ['Drafts', -192, -16]
              ]
            },
            {
              id: 'map', tab: 'map',
              label: 'Infrastructure',
              desc: `${activeAgents}/${totalAgents} active workflows · 24/7 GitHub Actions, LLM circuit breaker, signed heartbeat & Telegram bot.`,
              cta: 'Open Infrastructure →',
              x: cx + 320, y: cy + 174,
              sats: [
                ['Cloud CI', 172, 54],
                ['48 Agents', 86, 94],
                ['LLM Router', -64, 88],
                ['Telegram', 192, -16]
              ]
            }
          ];

          const nodes = [CORE];
          const primaryEdges = [];
          const satEdges = [];
          const synapses = [];
          const pulses = [];
          const byId = { scientist: CORE };

          // Core's own sub-pillars (hidden until The Scientist is clicked)
          CORE.sats.forEach(([sLabel, dx, dy], sIdx) => {
            const sat = {
              id: `scientist_${sIdx}`, tab: 'scientist', tier: 2, parent: 'scientist',
              tx: cx + dx, ty: cy + dy, x: cx, y: cy, r: 6.5,
              label: sLabel, desc: CORE.desc, cta: CORE.cta,
              curScale: 1, bloom: 0
            };
            nodes.push(sat);
            satEdges.push({ from: CORE, to: sat, parent: 'scientist', bend: sIdx % 2 === 0 ? 0.16 : -0.16 });
          });

          HUB_SPECS.forEach((hs, idx) => {
            const hub = { ...hs, tier: 1, r: 17, parent: 'scientist', curAlpha: 1, curScale: 1, bloom: 0 };
            nodes.push(hub);
            byId[hub.id] = hub;
            const edCore = {
              from: CORE, to: hub, pillar: hub.id,
              curve: makeCurve(CORE, hub, idx % 2 === 0 ? 0.17 : -0.17), curAlpha: 0.65
            };
            primaryEdges.push(edCore);
            pulses.push({ ref: edCore, u: (idx * 0.17) % 1, speed: 0.0042, size: 2.9 });
            pulses.push({ ref: edCore, u: (idx * 0.17 + 0.5) % 1, speed: 0.0042, size: 2.1 });

            hs.sats.forEach(([sLabel, dx, dy], sIdx) => {
              const tx = Math.max(76, Math.min(W - 76, hub.x + dx));
              const ty = Math.max(38, Math.min(H - 34, hub.y + dy));
              const sat = {
                id: `${hub.id}_${sIdx}`, tab: hub.tab, tier: 2, parent: hub.id,
                tx, ty, x: hub.x, y: hub.y, r: 6.5,
                label: sLabel, desc: hub.desc, cta: hub.cta,
                curScale: 1, bloom: 0
              };
              nodes.push(sat);
              satEdges.push({ from: hub, to: sat, parent: hub.id, bend: sIdx % 2 === 0 ? 0.18 : -0.18 });
            });
          });

          // Subtle cross-pillar golden synaptic arcs (calm ambient weave)
          [
            ['pipeline', 'brief'],
            ['brief', 'finance'],
            ['webip', 'marketing'],
            ['webip', 'brief'],
            ['map', 'pipeline'],
            ['map', 'finance'],
            ['marketing', 'brief']
          ].forEach(([aId, bId], i) => {
            const a = byId[aId], b = byId[bId];
            if (!a || !b) return;
            const syn = {
              a: aId, b: bId,
              curve: makeCurve(a, b, i % 2 === 0 ? 0.14 : -0.14), curAlpha: 0.16
            };
            synapses.push(syn);
            pulses.push({ ref: syn, u: (i * 0.15) % 1, speed: 0.0026, size: 1.7 });
          });

          const dust = Array.from({ length: 95 }, (_, i) => {
            const ang = i * 2.39996;
            const rad = 76 + Math.pow((i % 47) / 47, 0.78) * 560;
            return {
              x: cx + Math.cos(ang) * rad,
              y: cy + Math.sin(ang) * rad * 0.45,
              r: 0.65 + (i % 3) * 0.45,
              a: 0.10 + (i % 5) * 0.055,
              ph: i * 0.73
            };
          });

          const mrTitle = host.querySelector('[data-mr-title]');
          const mrDesc = host.querySelector('[data-mr-desc]');
          const mrCta = host.querySelector('[data-mr-cta]');

          function updateReadout(node) {
            const target = node || (expandedPillar ? byId[expandedPillar] : CORE);
            if (!target) return;
            const isExpanded = expandedPillar === target.id || (target.tier === 2 && expandedPillar === target.parent);
            if (mrTitle) {
              mrTitle.textContent = target.tier === 2
                ? `${(byId[target.parent] || CORE).label} · ${target.label}`
                : target.label;
            }
            if (mrDesc) {
              mrDesc.textContent = isExpanded
                ? `${target.desc} (Click again or choose any sub-pillar to enter)`
                : target.desc;
            }
            if (mrCta) {
              mrCta.textContent = target.cta;
              mrCta.dataset.openPillar = target.tab;
              mrCta.onclick = () => switchTab(target.tab);
            }
          }
          updateReadout(CORE);

          function setExpanded(pillarId) {
            expandedPillar = pillarId === 'all' ? null : pillarId;
            host.querySelectorAll('[data-map-filter]').forEach(b => {
              const key = b.dataset.mapFilter;
              b.classList.toggle('is-active', (!expandedPillar && key === 'all') || key === expandedPillar);
            });
            updateReadout(expandedPillar ? byId[expandedPillar] : CORE);
          }

          host.querySelectorAll('[data-map-filter]').forEach(btn => {
            btn.onclick = () => {
              const key = btn.dataset.mapFilter;
              if (key !== 'all' && expandedPillar === key) {
                switchTab(key);
              } else {
                setExpanded(key);
              }
            };
          });

          function getMouseWorld(evt) {
            const rect = mapCv.getBoundingClientRect();
            return {
              x: ((evt.clientX - rect.left) / rect.width) * W,
              y: ((evt.clientY - rect.top) / rect.height) * H
            };
          }

          function hitTest(pt) {
            let best = null, bestD = 9999;
            for (const n of nodes) {
              if (n.tier === 2 && n.bloom < 0.35) continue;
              const hitR = n.tier === 0 ? n.r + 14 : (n.tier === 1 ? n.r + 24 : n.r + 18);
              const d = Math.hypot(pt.x - n.x, pt.y - n.y);
              if (d <= hitR && d < bestD) { best = n; bestD = d; }
            }
            return best;
          }

          mapCv.addEventListener('mousemove', evt => {
            const best = hitTest(getMouseWorld(evt));
            if (best !== hoverNode) {
              hoverNode = best;
              mapCv.style.cursor = best ? 'pointer' : 'default';
              updateReadout(best || (expandedPillar ? byId[expandedPillar] : CORE));
            }
          });
          mapCv.addEventListener('mouseleave', () => {
            hoverNode = null;
            updateReadout(expandedPillar ? byId[expandedPillar] : CORE);
          });
          mapCv.addEventListener('click', evt => {
            const best = hitTest(getMouseWorld(evt));
            if (!best) {
              setExpanded('all');
              return;
            }
            if (best.tier === 2) {
              // Clicking a revealed sub-pillar enters its dedicated dashboard
              switchTab(best.tab);
            } else if (expandedPillar === best.id) {
              // Second click on an already-expanded pillar enters its dedicated dashboard
              switchTab(best.tab);
            } else {
              // First click blooms this pillar's sub-pillars smoothly
              setExpanded(best.id);
            }
          });

          function drawPillarMap() {
            if (!document.body.contains(mapCv) || activeTab !== 'pillars') {
              pillarMapRafId = null;
              return;
            }
            if (!reduced) mapT += 0.015;
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            if (mapCv.width !== W * dpr || mapCv.height !== H * dpr) {
              mapCv.width = W * dpr;
              mapCv.height = H * dpr;
            }
            const ctx = mapCv.getContext('2d');
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

            // Lab-grade warm obsidian radial backdrop (exact lab.html aesthetic)
            const bg = ctx.createRadialGradient(cx, cy, 14, cx, cy, W * 0.58);
            bg.addColorStop(0, '#1c1308');
            bg.addColorStop(0.26, '#100c08');
            bg.addColorStop(0.60, '#080706');
            bg.addColorStop(1, '#040405');
            ctx.fillStyle = bg;
            ctx.fillRect(0, 0, W, H);

            // Precision hairline astrolabe coordinate ellipses + subtle degree ticks
            [0.30, 0.62, 0.91].forEach((f, idx) => {
              ctx.strokeStyle = idx === 1 ? 'rgba(244, 190, 87, 0.085)' : 'rgba(244, 190, 87, 0.04)';
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.ellipse(cx, cy, W * 0.42 * f, H * 0.44 * f, 0, 0, Math.PI * 2);
              ctx.stroke();
            });
            for (let deg = 0; deg < 360; deg += 15) {
              const a = (deg * Math.PI) / 180;
              const rx0 = W * 0.42 * 0.91, ry0 = H * 0.44 * 0.91;
              const rx1 = rx0 + (deg % 45 === 0 ? 8 : 4);
              const ry1 = ry0 + (deg % 45 === 0 ? 8 : 4);
              ctx.strokeStyle = deg % 45 === 0 ? 'rgba(244, 190, 87, 0.22)' : 'rgba(244, 190, 87, 0.065)';
              ctx.beginPath();
              ctx.moveTo(cx + Math.cos(a) * rx0, cy + Math.sin(a) * ry0);
              ctx.lineTo(cx + Math.cos(a) * rx1, cy + Math.sin(a) * ry1);
              ctx.stroke();
            }

            // Soft golden stardust
            dust.forEach(d => {
              const tw = d.a * (0.68 + 0.32 * Math.sin(mapT * 0.95 + d.ph));
              ctx.fillStyle = `rgba(244, 190, 87, ${tw.toFixed(3)})`;
              ctx.beginPath();
              ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
              ctx.fill();
            });

            const focusId = expandedPillar || (hoverNode ? (hoverNode.tier === 2 ? hoverNode.parent : hoverNode.id) : null);
            const easeA = reduced ? 1 : 0.12;

            // 1. Subtle cross-pillar synaptic bridges
            synapses.forEach(syn => {
              const match = !focusId || focusId === 'scientist' || syn.a === focusId || syn.b === focusId;
              const tgt = focusId ? (match ? 0.34 : 0.03) : 0.14;
              syn.curAlpha += (tgt - syn.curAlpha) * easeA;
              ctx.strokeStyle = `rgba(228, 152, 54, ${syn.curAlpha.toFixed(3)})`;
              ctx.lineWidth = match && focusId ? 1.25 : 0.85;
              ctx.beginPath();
              ctx.moveTo(syn.curve.p0.x, syn.curve.p0.y);
              ctx.bezierCurveTo(syn.curve.p1.x, syn.curve.p1.y, syn.curve.p2.x, syn.curve.p2.y, syn.curve.p3.x, syn.curve.p3.y);
              ctx.stroke();
            });

            // 2. Primary golden neural branches (The Scientist -> 6 Pillars)
            primaryEdges.forEach(ed => {
              const match = !focusId || focusId === 'scientist' || ed.pillar === focusId;
              const tgt = focusId ? (match ? 0.94 : 0.08) : 0.62;
              ed.curAlpha += (tgt - ed.curAlpha) * easeA;
              const lw = match && focusId ? 2.8 : 2.0;

              if (ed.curAlpha > 0.35) {
                ctx.strokeStyle = `rgba(244, 190, 87, ${(ed.curAlpha * 0.24).toFixed(3)})`;
                ctx.lineWidth = lw * 3.2;
                ctx.beginPath();
                ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
                ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
                ctx.stroke();
              }
              ctx.strokeStyle = match && focusId
                ? `rgba(255, 232, 174, ${ed.curAlpha.toFixed(3)})`
                : `rgba(244, 190, 87, ${ed.curAlpha.toFixed(3)})`;
              ctx.lineWidth = lw;
              ctx.beginPath();
              ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
              ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
              ctx.stroke();
            });

            // 3. Cosine-eased golden action-potential pulses
            if (!reduced) {
              pulses.forEach(p => {
                p.u = (p.u + p.speed) % 1;
                const refA = p.ref.curAlpha;
                if (refA < 0.12) return;
                const fade = Math.sin(p.u * Math.PI);
                const intensity = Math.min(1, refA * 1.45) * fade;
                if (intensity < 0.04) return;
                const pt = cubicPt(p.ref.curve.p0, p.ref.curve.p1, p.ref.curve.p2, p.ref.curve.p3, p.u);
                const rad = p.size * 4.4;
                const g = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, rad);
                g.addColorStop(0, `rgba(255, 248, 224, ${(0.92 * intensity).toFixed(3)})`);
                g.addColorStop(0.4, `rgba(244, 190, 87, ${(0.54 * intensity).toFixed(3)})`);
                g.addColorStop(1, 'rgba(244, 190, 87, 0)');
                ctx.fillStyle = g;
                ctx.beginPath();
                ctx.arc(pt.x, pt.y, rad, 0, Math.PI * 2);
                ctx.fill();
              });
            }

            // 4. Click-to-Bloom Sub-Pillars (100% hidden at rest; bloom smoothly when parent is clicked!)
            nodes.filter(n => n.tier === 2).forEach(n => {
              const parent = byId[n.parent] || CORE;
              const targetBloom = expandedPillar === n.parent ? 1 : 0;
              n.bloom += (targetBloom - n.bloom) * (reduced ? 1 : 0.14);
              if (n.bloom < 0.015) {
                n.bloom = 0;
                n.x = parent.x;
                n.y = parent.y;
                return;
              }
              const e = 1 - Math.pow(1 - n.bloom, 3); // smooth cubic ease-out bloom
              n.x = parent.x + (n.tx - parent.x) * e;
              n.y = parent.y + (n.ty - parent.y) * e;
            });

            satEdges.forEach(se => {
              const b = se.to.bloom;
              if (b < 0.02) return;
              const curve = makeCurve(se.from, se.to, se.bend);
              ctx.strokeStyle = `rgba(244, 190, 87, ${(b * 0.22).toFixed(3)})`;
              ctx.lineWidth = 4.2;
              ctx.beginPath();
              ctx.moveTo(curve.p0.x, curve.p0.y);
              ctx.bezierCurveTo(curve.p1.x, curve.p1.y, curve.p2.x, curve.p2.y, curve.p3.x, curve.p3.y);
              ctx.stroke();

              ctx.strokeStyle = `rgba(255, 232, 174, ${(b * 0.82).toFixed(3)})`;
              ctx.lineWidth = 1.35;
              ctx.beginPath();
              ctx.moveTo(curve.p0.x, curve.p0.y);
              ctx.bezierCurveTo(curve.p1.x, curve.p1.y, curve.p2.x, curve.p2.y, curve.p3.x, curve.p3.y);
              ctx.stroke();

              // Animated pulse traveling out to each bloomed sub-pillar
              if (!reduced && b > 0.45) {
                const u = (mapT * 0.35 + (se.bend > 0 ? 0.15 : 0.65)) % 1;
                const pt = cubicPt(curve.p0, curve.p1, curve.p2, curve.p3, u);
                const fade = Math.sin(u * Math.PI) * b;
                const g = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, 8);
                g.addColorStop(0, `rgba(255, 250, 232, ${(0.9 * fade).toFixed(3)})`);
                g.addColorStop(1, 'rgba(244, 190, 87, 0)');
                ctx.fillStyle = g;
                ctx.beginPath();
                ctx.arc(pt.x, pt.y, 8, 0, Math.PI * 2);
                ctx.fill();
              }
            });

            nodes.filter(n => n.tier === 2 && n.bloom > 0.02).forEach(n => {
              const b = n.bloom;
              const isHov = hoverNode && hoverNode.id === n.id;
              n.curScale += ((isHov ? 1.38 : 1) - n.curScale) * easeA;
              const rad = n.r * n.curScale * (0.4 + 0.6 * b);

              const aura = ctx.createRadialGradient(n.x, n.y, 1, n.x, n.y, rad * 3.0);
              aura.addColorStop(0, `rgba(255, 238, 190, ${(0.52 * b).toFixed(3)})`);
              aura.addColorStop(1, 'rgba(244, 190, 87, 0)');
              ctx.fillStyle = aura;
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad * 3.0, 0, Math.PI * 2);
              ctx.fill();

              ctx.fillStyle = isHov ? IVORY : rgba(GOLD, b);
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad, 0, Math.PI * 2);
              ctx.fill();

              ctx.font = '500 11.5px "Fira Sans", system-ui, sans-serif';
              const parentHub = byId[n.parent] || CORE;
              const align = n.tx < parentHub.x ? 'right' : 'left';
              ctx.textAlign = align;
              ctx.textBaseline = 'middle';
              const lx = n.x + (align === 'right' ? -(rad + 9) : (rad + 9));
              ctx.fillStyle = `rgba(255, 245, 220, ${(b * 0.96).toFixed(3)})`;
              ctx.fillText(n.label, lx, n.y);
            });

            // 5. Six Monochrome Golden Pillar Hubs (ONE single clean name each)
            nodes.filter(n => n.tier === 1).forEach(n => {
              const isExp = expandedPillar === n.id;
              const isHov = hoverNode && hoverNode.id === n.id;
              const match = !focusId || focusId === 'scientist' || n.id === focusId;
              n.curAlpha += ((match ? 1 : 0.22) - n.curAlpha) * easeA;
              n.curScale += ((isExp ? 1.24 : (isHov ? 1.18 : 1)) - n.curScale) * easeA;
              const rad = n.r * n.curScale;

              const aura = ctx.createRadialGradient(n.x, n.y, 3, n.x, n.y, rad * 3.1);
              aura.addColorStop(0, `rgba(255, 238, 190, ${(0.54 * n.curAlpha).toFixed(3)})`);
              aura.addColorStop(0.45, `rgba(232, 152, 46, ${(0.20 * n.curAlpha).toFixed(3)})`);
              aura.addColorStop(1, 'rgba(232, 152, 46, 0)');
              ctx.fillStyle = aura;
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad * 3.1, 0, Math.PI * 2);
              ctx.fill();

              // Luminous golden orb + crisp inner highlight
              ctx.fillStyle = '#0e0b08';
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad, 0, Math.PI * 2);
              ctx.fill();
              ctx.strokeStyle = isExp || isHov ? rgba(IVORY, n.curAlpha) : rgba(GOLD, n.curAlpha);
              ctx.lineWidth = isExp || isHov ? 2.4 : 1.7;
              ctx.stroke();

              ctx.fillStyle = isExp || isHov ? rgba(IVORY, n.curAlpha) : rgba(GOLD, n.curAlpha * 0.92);
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad * 0.34, 0, Math.PI * 2);
              ctx.fill();

              if (isExp) {
                ctx.strokeStyle = 'rgba(244, 190, 87, 0.55)';
                ctx.lineWidth = 1.1;
                ctx.beginPath();
                ctx.arc(n.x, n.y, rad + 7 + Math.sin(mapT * 2.2) * 1.4, 0, Math.PI * 2);
                ctx.stroke();
              }

              // Single clean serif name cleanly offset from hub
              const ly = n.y > cy + 40 ? n.y - rad - 16 : n.y + rad + 20;
              ctx.font = '400 15.5px "LM Roman", "Crimson Pro", Georgia, serif';
              ctx.textAlign = 'center';
              ctx.textBaseline = 'middle';
              ctx.fillStyle = isExp || isHov
                ? `rgba(255, 245, 220, ${n.curAlpha.toFixed(3)})`
                : `rgba(245, 242, 236, ${(n.curAlpha * 0.94).toFixed(3)})`;
              ctx.fillText(n.label, n.x, ly);
            });

            // 6. Center Medallion: The Scientist (Swapnil's live transparent About portrait)
            const coreExp = expandedPillar === 'scientist';
            const coreHov = hoverNode && hoverNode.tier === 0;
            const cr = CORE.r * (coreExp || coreHov ? 1.05 : 1);
            const coreAura = ctx.createRadialGradient(cx, cy, cr * 0.48, cx, cy, cr * 2.25);
            coreAura.addColorStop(0, 'rgba(255, 238, 190, 0.44)');
            coreAura.addColorStop(0.45, 'rgba(232, 152, 46, 0.16)');
            coreAura.addColorStop(1, 'rgba(232, 152, 46, 0)');
            ctx.fillStyle = coreAura;
            ctx.beginPath();
            ctx.arc(cx, cy, cr * 2.25, 0, Math.PI * 2);
            ctx.fill();

            // Rotating precision golden astrolabe rings
            ctx.save();
            ctx.translate(cx, cy);
            ctx.rotate(mapT * 0.14);
            ctx.strokeStyle = 'rgba(244, 190, 87, 0.52)';
            ctx.lineWidth = 1.25;
            ctx.setLineDash([16, 12]);
            ctx.beginPath();
            ctx.arc(0, 0, cr + 10, 0, Math.PI * 2);
            ctx.stroke();
            ctx.rotate(-mapT * 0.25);
            ctx.strokeStyle = 'rgba(244, 190, 87, 0.24)';
            ctx.lineWidth = 0.9;
            ctx.setLineDash([4, 10]);
            ctx.beginPath();
            ctx.arc(0, 0, cr + 18, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();

            // Portrait medallion backdrop + transparent WebP portrait
            ctx.save();
            ctx.beginPath();
            ctx.arc(cx, cy, cr, 0, Math.PI * 2);
            ctx.closePath();
            ctx.clip();
            const matGrad = ctx.createRadialGradient(cx, cy - 10, 6, cx, cy, cr);
            matGrad.addColorStop(0, '#2a2013');
            matGrad.addColorStop(0.58, '#14100b');
            matGrad.addColorStop(1, '#070605');
            ctx.fillStyle = matGrad;
            ctx.fillRect(cx - cr, cy - cr, cr * 2, cr * 2);
            if (portraitReady) {
              const iw = portraitImg.naturalWidth || 1122;
              const ih = portraitImg.naturalHeight || 1402;
              const drawW = cr * 2.08;
              const drawH = drawW * (ih / iw);
              ctx.drawImage(portraitImg, cx - drawW / 2, cy - cr * 0.92, drawW, drawH);
            }
            ctx.restore();

            ctx.strokeStyle = coreExp || coreHov ? IVORY : GOLD;
            ctx.lineWidth = coreExp || coreHov ? 2.6 : 2.0;
            ctx.beginPath();
            ctx.arc(cx, cy, cr, 0, Math.PI * 2);
            ctx.stroke();

            // Single clean serif title beneath portrait medallion
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = '400 16px "LM Roman", "Crimson Pro", Georgia, serif';
            ctx.fillStyle = '#fff5dc';
            ctx.fillText('The Scientist', cx, cy + cr + 26);

            if (!reduced) {
              pillarMapRafId = requestAnimationFrame(drawPillarMap);
            }
          }
          drawPillarMap();
        }
      }

      function renderScientistView() {
        const host = q('[data-scientist-root]');
        if (!host) return;
        const noteKey = 'periastra_pillar00_derivation_notebook_v1';
        let savedNote = '';
        try { savedNote = localStorage.getItem(noteKey) || ''; } catch {}
        if (!savedNote) {
          savedNote = '# Active Derivation & Calculation Checkpoints\n- Cosmology: Redshift-binned H0 covariance diagnostics + Stilling-Eversion Bianchi IX\n- Multiphysics: 32-Hi HBM4 CHT adjoint topology + 18 K Kapitza thermal jump\n- Verification: 5-gate Physical IPT invariance bounds for RLVR environments';
        }
        host.innerHTML = `
          <div class="st-panel" style="margin-bottom:18px">
            <div style="display:grid;grid-template-columns:180px 1fr;gap:24px;align-items:center">
              <div class="st-portrait-mat" style="max-width:180px">
                <img src="assets/portrait-about.webp" alt="Swapnil Kumar Singh">
              </div>
              <div>
                <span class="st-pillar-code">PROTECTED INTELLECTUAL SANCTUARY · ZERO ADMIN LEAKAGE</span>
                <h3 class="st-soul-title" style="margin:6px 0 8px">Swapnil Kumar Singh — Scientist &amp; Engineer</h3>
                <p class="st-soul-lede">All company automations (Pillars 01–06) exist to protect this core: high-physics research, intense mathematical calculation, first-principles engineering design, and your MS at the University of Florence.</p>
                <div class="st-track-links" style="margin-top:12px">
                  <a href="cosmology.html" target="_blank" rel="noopener">Cosmology ↗</a>
                  <a href="engineering.html" target="_blank" rel="noopener">Engineering ↗</a>
                  <a href="quantum-worlds.html" target="_blank" rel="noopener">Quantum Worlds ↗</a>
                  <a href="research-notes.html" target="_blank" rel="noopener">Daily Research Notes ↗</a>
                  <a href="publications.html" target="_blank" rel="noopener">Publications ↗</a>
                  <a href="workbench.html" target="_blank" rel="noopener">37-Tool Workbench ↗</a>
                </div>
              </div>
            </div>
          </div>

          <div class="st-editorial-grid-2" style="margin-bottom:18px">
            <div class="st-track-card">
              <div>
                <span class="st-pillar-code">TRACK A · FUNDAMENTAL PHYSICS</span>
                <h4 style="margin-top:6px">Early-Universe Cosmology &amp; Gravitation</h4>
                <p style="margin-top:6px">String/supergravity inflation, non-singular bounce &amp; PBH/SIGW spectra, redshift-running H₀ Bayesian inference, FRB lensing, and quantum-deformed phase-space gravity.</p>
              </div>
              <div class="st-track-links">
                <a href="cosmology.html" target="_blank" rel="noopener">Open Cosmology Hub ↗</a>
                <a href="https://inspirehep.net/authors/2052015" target="_blank" rel="noopener">INSPIRE-HEP ↗</a>
              </div>
            </div>
            <div class="st-track-card">
              <div>
                <span class="st-pillar-code">TRACK B · MULTIPHYSICS ENGINEERING</span>
                <h4 style="margin-top:6px">CFD, Liquid Cooling, Cryogenics &amp; Aeroacoustics</h4>
                <p style="margin-top:6px">Conjugate heat transfer twins, 18 K cryogenic TPMS manifolds, 32-Hi HBM4 thermal co-design, bio-inspired aeroacoustics, ammonia-hydrogen combustion, and FEM topology.</p>
              </div>
              <div class="st-track-links">
                <a href="engineering.html" target="_blank" rel="noopener">Open Engineering Hub ↗</a>
                <a href="gpu-datacenter-physics.html" target="_blank" rel="noopener">DiffCool-3D ↗</a>
              </div>
            </div>
            <div class="st-track-card">
              <div>
                <span class="st-pillar-code">TRACK C · CERTIFIED SCIENTIFIC AI</span>
                <h4 style="margin-top:6px">Conservation-Law Neural Operators &amp; RLVR</h4>
                <p style="margin-top:6px">Hard finite-volume projection (Π_FVM), divergence-free MAC curl projectors, split-conformal OOD error certificates, and anti-gaming 5-gate physics RLVR verifiers.</p>
              </div>
              <div class="st-track-links">
                <a href="pnn.html" target="_blank" rel="noopener">Periastra PNN ↗</a>
                <a href="rlvr.html" target="_blank" rel="noopener">Periastra RLVR ↗</a>
                <a href="lawbench.html" target="_blank" rel="noopener">LawBench ↗</a>
              </div>
            </div>
            <div class="st-track-card">
              <div>
                <span class="st-pillar-code">TRACK D · MATHEMATICAL CALCULATION</span>
                <h4 style="margin-top:6px">First-Principles Derivations &amp; Florence MS</h4>
                <p style="margin-top:6px">Variational derivations, nonlinear PDE stability bounds, deep brainstorming sessions, and University of Florence graduate research — insulated from operational friction by autonomous cloud execution.</p>
              </div>
              <div class="st-track-links">
                <button type="button" class="st-sm-btn" data-sci-jump-fin>Open Treasury &amp; Capital Velocity →</button>
              </div>
            </div>
          </div>

          <section class="st-panel">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Private Derivation &amp; Brainstorming Scratchpad</h3>
              <span class="st-panel-meta" data-sci-saved>Saved locally in this browser</span>
            </div>
            <textarea class="st-notebook-area" data-sci-notebook>${esc(savedNote)}</textarea>
          </section>
        `;
        const jumpFin = host.querySelector('[data-sci-jump-fin]');
        if (jumpFin) jumpFin.onclick = () => switchTab('finance');
        const nb = host.querySelector('[data-sci-notebook]');
        if (nb) {
          nb.addEventListener('input', () => {
            try {
              localStorage.setItem(noteKey, nb.value);
              const s = host.querySelector('[data-sci-saved]');
              if (s) s.textContent = 'Saved ' + new Date().toLocaleTimeString();
            } catch {}
          });
        }
      }

      function renderWebIpView() {
        const host = q('[data-webip-root]');
        if (!host) return;
        const products = [
          ['Periastra CoolOps', 'coolops.html', 'Liquid-Cooling Twin & STEP CAD', '0 overheat hrs across 259 simulated facilities · 0.02% energy balance · 0/600 fuzz 5xx'],
          ['Periastra PNN', 'pnn.html', 'Certified Hybrid Physics Neural Nets', '7.60×10⁻¹⁵ 1st-law closure · 0/200 unsafe false clears vs 43/200 Soft-PINN'],
          ['Periastra RLVR', 'rlvr.html', 'Anti-Gaming Physics Verifiers', '9 parametric physics envs · 0/190 red-team bypasses vs 60% naive grader'],
          ['Periastra Guard & LawBench', 'lawbench.html', 'Conservation-Law Runtime', '646 C++ FVM cases · 2.7×10⁻¹⁷ MAC divergence · −28.5% cryo OOD RMSE']
        ];
        const ipRows = [
          ['5-Gate Physical IPT RLVR Grader', 'Scientific AI / RLVR', 'Live Kernel + PyPI-ready', 'Patent / Commercial License Track'],
          ['Differentiable Π_FVM & MAC Curl Projector', 'Certified Neural Surrogates', 'Verified float64 (10⁻¹⁷)', 'Open Core + Enterprise Guard'],
          ['32-Hi HBM4 Adjoint CHT & Cryo-TPMS Manifold', 'Thermal & Cooling Hardware', 'Watertight STEP + FVM', 'Hardware Validation Stage 1'],
          ['Daily arXiv Float64 Verification Ledger', 'Public Technical Authority', 'Live 07:17 CET Automated', 'SVG + BibTeX + ScholarlyArticle']
        ];
        host.innerHTML = `
          <div class="st-editorial-grid-2" style="margin-bottom:18px">
            ${products.map(([name, href, sub, spec]) => `
              <div class="st-track-card">
                <div>
                  <span class="st-pillar-code">${esc(sub)}</span>
                  <h4 style="margin-top:6px">${esc(name)}</h4>
                  <p style="margin-top:6px">${esc(spec)}</p>
                </div>
                <div class="st-track-links">
                  <a href="${href}" target="_blank" rel="noopener">Open Live Product Page ↗</a>
                </div>
              </div>
            `).join('')}
          </div>

          <section class="st-panel" style="margin-bottom:18px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Autonomous Website &amp; R&amp;D Pipelines (thecosmologicalphysicist)</h3>
              <span class="st-panel-meta">7 Permanent Blocking CI Shields Active</span>
            </div>
            <div class="st-editorial-grid-3">
              <div class="st-track-card">
                <div><span class="st-pillar-code">07:17 CET DAILY</span><h4 style="margin-top:5px">Daily Research &amp; Telemetry</h4><p style="margin-top:5px">Fetches fresh arXiv physics papers, runs 4 float64 engines, renders obsidian/gold SVG + BibTeX + JSON-LD, updates RLVR leaderboard, and alerts Telegram.</p></div>
                <div class="st-track-links"><a href="research-notes.html" target="_blank" rel="noopener">View Research Notes ↗</a></div>
              </div>
              <div class="st-track-card">
                <div><span class="st-pillar-code">16:23 CET DAILY</span><h4 style="margin-top:5px">Autonomous Site R&amp;D Engineer</h4><p style="margin-top:5px">Ships backlog workbench tools &amp; physics upgrades, runs Playwright visual checks + 7 blocking quality gates, commits and deploys to swapnilsingh.co.in.</p></div>
                <div class="st-track-links"><a href="workbench.html" target="_blank" rel="noopener">Open 37-Tool Workbench ↗</a></div>
              </div>
              <div class="st-track-card">
                <div><span class="st-pillar-code">SUN 06:29 CET</span><h4 style="margin-top:5px">Weekly Scholar &amp; Citation Sync</h4><p style="margin-top:5px">Synchronizes INSPIRE-HEP &amp; arXiv publication records, citation telemetry, and sitemap indexes cleanly across all 92 pages.</p></div>
                <div class="st-track-links"><a href="publications.html" target="_blank" rel="noopener">Publications ↗</a></div>
              </div>
            </div>
          </section>

          <section class="st-panel">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Engineering R&amp;D &amp; Patent / IP Portfolio Tracker</h3>
              <span class="st-panel-meta">4 Core Technical Assets</span>
            </div>
            <div class="st-opp-table-wrap">
              <table class="st-table">
                <thead><tr><th>Technical Asset / Invention</th><th>Domain</th><th>Verification State</th><th>IP / Commercial Track</th></tr></thead>
                <tbody>
                  ${ipRows.map(([a, d, v, t]) => `<tr><td><strong>${esc(a)}</strong></td><td>${esc(d)}</td><td class="st-mono">${esc(v)}</td><td>${esc(t)}</td></tr>`).join('')}
                </tbody>
              </table>
            </div>
          </section>
        `;
      }

      function renderMarketingView() {
        const host = q('[data-marketing-root]');
        if (!host) return;
        const brandItems = approvals.filter(a => a.table === 'brand_queue');
        host.innerHTML = `
          <div class="st-editorial-grid-3" style="margin-bottom:18px">
            <div class="st-track-card">
              <div><span class="st-pillar-code">CHANNEL 01 · TECHNICAL PROOF</span><h4 style="margin-top:5px">swapnilsingh.co.in &amp; arXiv Notes</h4><p style="margin-top:5px">Track-matched arXiv verification strips live on RLVR, CoolOps, and LawBench with ScholarlyArticle JSON-LD and 1-click BibTeX.</p></div>
              <div class="st-track-links"><a href="research-notes.html" target="_blank" rel="noopener">Open Archive ↗</a></div>
            </div>
            <div class="st-track-card">
              <div><span class="st-pillar-code">CHANNEL 02 · SCIENTIFIC SOCIAL</span><h4 style="margin-top:5px">LinkedIn / X / Substack Queue</h4><p style="margin-top:5px">Technical posts drafted automatically from real float64 verification receipts — zero hype, peer-reviewed tone, 1-click copy.</p></div>
              <div class="st-track-links"><button type="button" class="st-sm-btn" data-mkt-open-brief>Open Full Review Studio →</button></div>
            </div>
            <div class="st-track-card">
              <div><span class="st-pillar-code">CHANNEL 03 · PRESS &amp; CITATIONS</span><h4 style="margin-top:5px">Newsroom &amp; Academic Indexes</h4><p style="margin-top:5px">Automated releases, INSPIRE-HEP / ORCID authority, and GitHub open-kernel proofs targeting deep-tech CTOs and lab leads.</p></div>
              <div class="st-track-links"><a href="news.html" target="_blank" rel="noopener">Newsroom ↗</a><a href="impact.html" target="_blank" rel="noopener">Impact ↗</a></div>
            </div>
          </div>

          <section class="st-panel">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Autonomous Brand &amp; Research Dispatch Queue</h3>
              <span class="st-panel-meta">${brandItems.length} draft(s) ready to copy or publish</span>
            </div>
            ${brandItems.length ? `
              <div class="st-editorial-grid-2">
                ${brandItems.map((item, idx) => `
                  <div class="st-track-card">
                    <div>
                      <span class="st-pillar-code">DISPATCH #${idx + 1} · ${esc(item.meta || 'Authority Post')}</span>
                      <h4 style="margin-top:6px">${esc(item.title)}</h4>
                      <pre style="margin:10px 0 0;padding:10px;background:#08090b;border:1px solid rgba(245,242,236,0.08);border-radius:3px;font-family:var(--st-mono);font-size:0.72rem;white-space:pre-wrap;color:#b3aea4;max-height:190px;overflow:auto">${esc(extractPostCopy(item.body || ''))}</pre>
                    </div>
                    <div class="st-track-links">
                      <button type="button" class="st-sm-btn is-primary" data-mkt-copy="${idx}">Copy Post Text</button>
                      <button type="button" class="st-sm-btn" data-mkt-edit="${idx}">Inspect in Studio →</button>
                    </div>
                  </div>
                `).join('')}
              </div>
            ` : '<p class="st-pillar-desc" style="padding:12px 0">No pending brand drafts in the current snapshot. Run the 6 Real Agents or wait for the next automated cycle to generate fresh verification dispatches.</p>'}
          </section>
        `;
        const openStudio = host.querySelector('[data-mkt-open-brief]');
        if (openStudio) openStudio.onclick = () => { briefKindFilter = 'brand_queue'; switchTab('brief'); };
        host.querySelectorAll('[data-mkt-copy]').forEach(btn => {
          btn.onclick = async () => {
            const it = brandItems[Number(btn.dataset.mktCopy)];
            if (!it) return;
            try { await navigator.clipboard.writeText(extractPostCopy(it.body || '')); btn.textContent = 'Copied ✓'; } catch {}
          };
        });
        host.querySelectorAll('[data-mkt-edit]').forEach(btn => {
          btn.onclick = () => { briefKindFilter = 'brand_queue'; switchTab('brief'); };
        });
      }

      q('[data-st-tabs]').addEventListener('click', e => {
        const btn = e.target.closest('[data-tab]');
        if (btn) switchTab(btn.dataset.tab);
      });
      q('[data-jump-brief]').onclick = () => switchTab('brief');
      if (onLock && q('[data-st-lock]')) {
        q('[data-st-lock]').onclick = () => {
          if (rafId) cancelAnimationFrame(rafId);
          if (pillarMapRafId) cancelAnimationFrame(pillarMapRafId);
          onLock();
        };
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

      // KPIs (Honest 4-Bucket Cash Reality — zero inflated unsent sums)
      const kpis = [
        ['Confirmed Cash', `$${Math.round(sb.confirmed_cash_usd || 0).toLocaleString()}`, `Backlog €${(sb.signed_backlog_eur || 0).toLocaleString()} · ${sb.single_platform_concentration_pct || 0}% top src`],
        ['90-Day Base Cash', `$${(sb.forecast_90d_base_usd || 0).toLocaleString()}`, `Bear $${(sb.forecast_90d_bear_usd || 0).toLocaleString()} · Pipe €${(sb.pipeline_eur || 0).toLocaleString()}`],
        ['Live Opportunities', `${sb.opportunities_scored}`, `${sb.contacts_found_count || 0} emails · ${sb.gmail_drafts_count || 0} drafts`],
        ['Authority Queue', `${sb.posts_queued}`, `${sb.posts_approved} approved`],
        ['Logged Focus', `${sb.hours_week || 0}h`, 'tracked this week'],
        ['Workforce Health', `${sb.failed_runs || 0} failed`, `${sb.llm_calls || 0} real LLM calls`]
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

      function classifyQueueItem(item) {
        if (item.table === 'brand_queue') return { id: 'brand_queue', label: 'Authority Post', cls: '' };
        if (item.table === 'leads') return { id: 'leads', label: 'Client Lead', cls: 'is-warm' };
        const m = `${item.meta || ''} ${item.title || ''}`.toLowerCase();
        if (m.includes('gmail') || m.includes('warm') || m.includes('upwork') || m.includes('singularity') || m.includes('micro1')) {
          return { id: 'warm', label: 'Warm Reply', cls: 'is-warm' };
        }
        if (m.includes('freelancer') || m.includes('seeking freelancer') || m.includes('kolabtree') || m.includes('contract')) {
          return { id: 'freelance', label: 'Paid Freelance', cls: 'is-freelance' };
        }
        return { id: 'startup', label: 'Startup Role', cls: 'is-startup' };
      }

      let pendingConfirmKey = '';

      function renderBriefView() {
        const deskEl = q('[data-ceo-desk-strip]');
        if (deskEl) {
          const desk = STATE.ceo_desk || {};
          const cashMoves = desk.cash_on_table || [];
          const pkgs = desk.ready_packages || [];
          const cashHtml = cashMoves.slice(0, 4).map(cm => `
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.06);font-size:12px">
              <div><strong style="color:#f4f0e8">${esc(cm.name)}</strong> <span style="color:#54ba91">(${esc(cm.value_label)})</span> — <span style="color:#b9b2a4">${esc(cm.action)}</span></div>
              ${cm.gmail_url ? `<a class="st-sm-btn" href="${esc(cm.gmail_url)}" target="_blank" rel="noopener">Gmail ↗</a>` : ''}
            </div>
          `).join('');
          const pkgHtml = pkgs.map((p, idx) => `
            <div style="border:1px solid rgba(235,181,104,.24);background:rgba(255,255,255,.025);border-radius:8px;padding:10px 12px;display:flex;flex-direction:column;gap:6px">
              <div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start">
                <div><span style="font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:#ebb568">Move ${idx + 1} · ${esc(p.apply_mode)}</span><div style="font-weight:600;color:#f4f0e8;font-size:13px">${esc(p.org)} — ${esc(p.title)}</div></div>
                <span style="font-size:11px;color:#54ba91;white-space:nowrap">${esc(p.track_name || '')}</span>
              </div>
              <div style="font-size:11.5px;color:#b9b2a4">Subject: <code style="color:#e6dfd3">${esc(p.subject)}</code></div>
              <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:2px">
                <button type="button" class="st-sm-btn is-primary" data-copy-ceo-pkg="${idx}">Copy Ready Pitch</button>
                ${p.url ? `<a class="st-sm-btn" href="${esc(p.url)}" target="_blank" rel="noopener">Open Gig ↗</a>` : ''}
                ${p.gmail_compose_url ? `<a class="st-sm-btn" href="${esc(p.gmail_compose_url)}" target="_blank" rel="noopener">Gmail Compose (${esc(p.human_email)}) ↗</a>` : ''}
                ${p.proof_url ? `<a class="st-sm-btn" href="${esc(p.proof_url)}" target="_blank" rel="noopener">Proof ↗</a>` : ''}
              </div>
            </div>
          `).join('');
          deskEl.innerHTML = (cashHtml || pkgHtml) ? `
            <div style="border:1px solid rgba(84,186,145,.32);background:rgba(84,186,145,.05);border-radius:10px;padding:12px 14px">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
                <strong style="color:#f4f0e8;font-size:13.5px">CEO Morning Desk — 15-Min Money Moves (Zero Bot Noise · Zero Auto-Send)</strong>
                <span style="font-size:11.5px;color:#b9b2a4">${pkgs.length} copy-paste packages ready · ${cashMoves.length} active cash items</span>
              </div>
              ${cashHtml ? `<div style="margin-bottom:10px">${cashHtml}</div>` : ''}
              ${pkgHtml ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:10px">${pkgHtml}</div>` : ''}
            </div>
          ` : '';
          deskEl.onclick = e => {
            const cbtn = e.target.closest('[data-copy-ceo-pkg]');
            if (!cbtn) return;
            const p = pkgs[Number(cbtn.dataset.copyCeoPkg)];
            if (p && p.ready_message) {
              navigator.clipboard?.writeText(p.ready_message).then(() => showToast(`Copied ready-to-send pitch for ${p.org}`)).catch(() => {});
            }
          };
        }
        const chipsEl = q('[data-brief-chips]');
        const listEl = q('[data-brief-list]');
        const readerEl = q('[data-brief-reader]');
        const allItems = STATE.pending_approvals || [];
        const matchChip = (item, chip) => {
          if (chip === 'all') return true;
          if (chip === 'has_email') return item.table === 'opportunities' && Boolean((item.contact_email || '').trim());
          if (chip === 'opportunities') return item.table === 'opportunities';
          if (chip === 'brand_queue') return item.table === 'brand_queue';
          const cat = classifyQueueItem(item).id;
          return cat === chip;
        };
        const chipDefs = [
          ['all', 'All'],
          ['has_email', 'Has Email (MX✓)'],
          ['warm', 'Warm Replies'],
          ['freelance', 'Paid Freelance'],
          ['startup', 'Startup Roles'],
          ['brand_queue', 'Authority Posts']
        ];
        if (chipsEl) {
          chipsEl.innerHTML = chipDefs
            .map(([k, lbl]) => {
              const cnt = allItems.filter(x => matchChip(x, k)).length;
              return `<button type="button" class="st-filter-btn ${briefKindFilter === k ? 'is-active' : ''}" data-bchip="${k}">${esc(lbl)} (${cnt})</button>`;
            })
            .join('');
          chipsEl.onclick = e => {
            const b = e.target.closest('[data-bchip]');
            if (!b) return;
            briefKindFilter = b.dataset.bchip;
            selectedQueueIdx = 0;
            pendingConfirmKey = '';
            renderBriefView();
          };
        }

        const filtered = allItems.filter(x => matchChip(x, briefKindFilter));
        listEl.innerHTML = '';
        if (!filtered.length) {
          listEl.innerHTML = '<div class="st-kpi-sub" style="padding:14px">No drafts waiting in this category. Click <strong>Daily Refresh</strong> above to discover fresh opportunities.</div>';
          readerEl.innerHTML = '<div class="st-kpi-sub" style="padding:18px">Inbox zero for this filter. All reviewed or deleted items stay permanently muted during daily refreshes.</div>';
          return;
        }
        if (selectedQueueIdx >= filtered.length) selectedQueueIdx = 0;

        filtered.forEach((item, idx) => {
          const key = `${item.table}:${item.id}`;
          const cat = classifyQueueItem(item);
          const wrap = document.createElement('div');
          wrap.className = 'st-list-card-wrap' + (idx === selectedQueueIdx ? ' is-selected' : '') + (reviewedKeys.has(key) ? ' is-checked' : '');

          const card = document.createElement('button');
          card.type = 'button';
          card.className = 'st-list-card';
          const emailPill = item.contact_email
            ? `<span class="st-cat-pill is-mx">${item.mx_verified ? 'MX ✓' : 'Email'}</span>`
            : '';
          const cleanMeta = String(item.meta || '')
            .replace(/^(Ashby|Greenhouse|Lever|Jobscollider|Himalayas|Freelancer|HN|WWR|RemoteOK|Jobicy|Arbeitnow):[^·]+·\s*/i, '')
            .replace(/\/100/g, '');
          card.innerHTML = `
            <div class="st-list-card-top">
              <span class="st-cat-pill ${cat.cls}">${esc(cat.label)}</span>
              ${emailPill}
            </div>
            <strong>${esc(item.title)}</strong>
            <span class="st-list-meta">${esc(cleanMeta)}</span>
          `;
          card.onclick = () => { selectedQueueIdx = idx; pendingConfirmKey = ''; renderBriefView(); };
          wrap.appendChild(card);

          if (liveApi) {
            const del = document.createElement('button');
            del.type = 'button';
            del.className = 'st-card-del';
            del.title = 'Delete forever (tombstone so daily refresh never brings it back)';
            del.setAttribute('aria-label', 'Delete lead permanently');
            del.textContent = '✕';
            del.onclick = async e => {
              e.stopPropagation();
              try {
                if (item.table === 'opportunities') {
                  await apiPost('/api/delete-opportunity', { id: item.id, reason: 'deleted_from_queue' });
                } else {
                  await apiPost('/api/decision', { table: item.table, id: item.id, decision: 'rejected' });
                }
                setToast(`Deleted #${item.id} permanently (muted from future daily refreshes).`);
              } catch (err) { setToast('Delete failed: ' + err.message); }
            };
            wrap.appendChild(del);
          }
          listEl.appendChild(wrap);
        });

        const cur = filtered[selectedQueueIdx];
        const key = `${cur.table}:${cur.id}`;
        const cat = classifyQueueItem(cur);
        const cleanBody = (cur.draft_body || extractPostCopy(cur.preview) || '').trim();
        const wordCount = cleanBody ? cleanBody.split(/\s+/).length : 0;
        const violCount = (cur.style_violations || []).length;
        const isOutreach = cur.table === 'opportunities' || cur.table === 'leads';
        const gm = STATE.gmail_status || { address: 'swapnilsingh.ph@gmail.com', smtp_ready: false };
        const buildWebCompose = (to, subj, body) =>
          `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(to || '')}&su=${encodeURIComponent(subj || '')}&body=${encodeURIComponent(body || '')}`;
        const extLinks = [
          cur.url ? `<a class="st-link-inline" href="${esc(cur.url)}" target="_blank" rel="noopener">Open Original Listing ↗</a>` : '',
          cur.proof_url ? `<a class="st-link-inline" href="${esc(cur.proof_url)}" target="_blank" rel="noopener">Matched Proof: ${esc(cur.proof_title || 'View solver')} ↗</a>` : '',
          cur.pov_url ? `<a class="st-link-inline" style="color:#54ba91;font-weight:600" href="${esc(cur.pov_url)}" target="_blank" rel="noopener">Open 1-Page PoV SOW ↗</a>` : '',
          cur.contact_role ? `<span class="st-panel-meta">Contact: ${esc(cur.contact_name || 'Hiring Team')} (${esc(cur.contact_role)})</span>` : ''
        ].filter(Boolean).join('');

        const mxBadge = cur.mx_verified
          ? ' <span class="st-cat-pill is-mx">MX ✓ verified</span>'
          : (cur.contact_email ? ' <span class="st-cat-pill">unverified</span>' : '');
        const criticBadge = cur.last_critic_score ? ` · <span class="st-badge st-b-done">Critic ${cur.last_critic_score}/10</span>` : '';
        const traceObj = cur.latest_trace || null;
        const traceHtml = traceObj && traceObj.trace ? `
          <details class="st-trace-box">
            <summary>LangGraph Execution Trace · ${esc(traceObj.engine)} · ${traceObj.duration_ms}ms · Critic ${traceObj.critic_score}/10 · ${traceObj.revisions} pass${traceObj.revisions === 1 ? '' : 'es'}</summary>
            <div class="st-trace-nodes">
              ${(traceObj.trace.nodes || []).map(n => `
                <div class="st-trace-row">
                  <span class="st-trace-node">${esc(n.node)}</span>
                  <span class="st-trace-detail">${esc(n.email ? 'email=' + n.email + ' (' + n.source + ', MX=' + n.mx_verified + ')' : n.top_match ? 'RAG match (' + n.hits + '): ' + n.top_match : n.provider ? n.provider + ' · ' + n.words + 'w' : n.feedback ? 'score ' + n.score + '/10 · ' + n.feedback : n.receipt ? n.receipt : (n.sources_count || 0) + ' web/page sources read')}</span>
                  <span class="st-trace-ms">${n.ms || 0}ms</span>
                </div>
              `).join('')}
            </div>
            ${(traceObj.trace.sources_read || []).length ? `<div class="st-health-meta" style="margin-top:6px">Sources read: ${(traceObj.trace.sources_read || []).map(u => `<a class="st-link-inline" href="${esc(u)}" target="_blank" rel="noopener">${esc(u.slice(0, 48))} ↗</a>`).join(' · ')}</div>` : ''}
          </details>
        ` : '';

        const gmAddr = gm.address || gm.email || 'swapnilsingh.ph@gmail.com';
        const gmailBarHtml = isOutreach ? `
          <div class="st-gmail-bar ${gm.smtp_ready ? '' : 'is-web'}">
            <div class="st-gmail-bar-left">
              <span class="st-dot connected"></span>
              <span><strong>From:</strong> ${esc(gmAddr)} · ${gm.smtp_ready ? 'Direct Gmail SMTP Active' : '1-Click Pre-Filled Gmail Ready (zero copy-paste)'}</span>
            </div>
            <span class="st-panel-meta">J / K to navigate</span>
          </div>
        ` : '';

        const confirmBarHtml = (isOutreach && pendingConfirmKey === key) ? `
          <div class="st-confirm-bar">
            <span>${gm.smtp_ready
              ? 'Send directly from <strong>' + esc(gmAddr) + '</strong> now?'
              : 'Open pre-filled Gmail Compose for this contact and mark lead as Sent?'}</span>
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              <button type="button" class="st-sm-btn is-send" data-confirm-send>${gm.smtp_ready ? 'Send Now' : 'Open Gmail &amp; Mark Sent ↗'}</button>
              <button type="button" class="st-sm-btn" data-cancel-send>Cancel</button>
            </div>
          </div>
        ` : '';

        readerEl.innerHTML = `
          ${gmailBarHtml}
          <div class="st-reader-head">
            <div>
              <div style="display:flex;align-items:center;gap:7px;margin-bottom:6px;flex-wrap:wrap">
                <span class="st-cat-pill ${cat.cls}">${esc(cat.label)}</span>
                <span class="st-badge ${violCount ? 'st-b-waiting_for_you' : 'st-b-done'}">${violCount ? violCount + ' style warnings' : 'Clean style'}</span>
                <span class="st-panel-meta">${wordCount}w${criticBadge}</span>
              </div>
              <h3>${esc(cur.title)}</h3>
              <span class="st-panel-meta">${esc(cur.meta)}</span>
            </div>
            <div class="st-reader-actions">
              ${isOutreach ? `<button type="button" class="st-sm-btn is-send" data-send-gmail>${gm.smtp_ready ? 'Send Email' : 'Send in Gmail ↗'}</button>` : ''}
              ${liveApi
                ? '<button type="button" class="st-sm-btn" data-live-app>Reviewed</button><button type="button" class="st-sm-btn is-danger" data-live-del>Delete</button>'
                : `<button type="button" class="st-sm-btn" data-copy-post>Copy</button><button type="button" class="st-sm-btn" data-mark-rev>${reviewedKeys.has(key) ? 'Unmark' : 'Reviewed'}</button>`}
            </div>
          </div>
          ${confirmBarHtml}
          ${extLinks ? `<div class="st-ext-links">${extLinks}</div>` : ''}
          ${isOutreach ? `
            <div class="st-compose-fields">
              <label class="st-compose-field"><span>To${mxBadge}${cur.email_source ? ' · ' + esc(cur.email_source) : ''}</span>
                <div class="st-email-row">
                  <input type="email" data-cmp-to value="${esc(cur.contact_email || '')}" placeholder="Click Find Email to auto-discover & MX verify...">
                  ${liveApi && cur.table === 'opportunities' ? '<button type="button" class="st-sm-btn" data-find-email>Find Email</button>' : ''}
                </div>
              </label>
              <label class="st-compose-field"><span>Subject</span>
                <input type="text" data-cmp-subj value="${esc(cur.subject || cur.title)}">
              </label>
            </div>
          ` : ''}
          <textarea class="st-compose-body" data-cmp-body>${esc(cleanBody)}</textarea>
          <div class="st-compose-meta-bar">
            <div class="st-tone-group">
              ${liveApi ? `
                <span class="st-panel-meta">AI:</span>
                ${cur.table === 'opportunities' ? `
                  <button type="button" class="st-sm-btn" data-llm-tone="short">Short</button>
                  <button type="button" class="st-sm-btn" data-llm-tone="deep">Technical</button>
                  <button type="button" class="st-sm-btn" data-llm-tone="wedge">PoV Wedge</button>
                  <button type="button" class="st-sm-btn" data-auto-bid>Auto-Bid</button>
                  <button type="button" class="st-sm-btn" data-gen-pov>PoV SOW</button>
                ` : '<button type="button" class="st-sm-btn" data-llm-tone="short">Rewrite</button>'}
              ` : '<span class="st-panel-meta">Review or edit above, then click Send in Gmail ↗</span>'}
            </div>
            <div class="st-tone-group">
              <button type="button" class="st-sm-btn" data-copy-post>Copy</button>
              ${liveApi ? '<button type="button" class="st-sm-btn" data-save-draft>Save</button>' : ''}
              ${isOutreach ? `<button type="button" class="st-sm-btn is-send" data-send-gmail>${gm.smtp_ready ? 'Send Email' : 'Send in Gmail ↗'}</button>` : ''}
            </div>
          </div>
          ${traceHtml}
        `;

        readerEl.querySelectorAll('[data-copy-post]').forEach(copyBtn => {
          copyBtn.onclick = async e => {
            const txt = (readerEl.querySelector('[data-cmp-body]') || {}).value || cleanBody;
            try { await navigator.clipboard.writeText(txt); e.target.textContent = 'Copied'; setTimeout(() => { e.target.textContent = 'Copy Text'; }, 1400); } catch {}
          };
        });
        readerEl.querySelectorAll('[data-send-gmail]').forEach(sendBtn => {
          sendBtn.onclick = () => {
            const toEmail = ((readerEl.querySelector('[data-cmp-to]') || {}).value || '').trim();
            if (!toEmail || !toEmail.includes('@')) {
              if (liveApi) setToast('No recipient email yet — click Find Email first or enter an email address.');
              readerEl.querySelector('[data-cmp-to]')?.focus();
              return;
            }
            if (!liveApi) {
              const subj = ((readerEl.querySelector('[data-cmp-subj]') || {}).value || cur.title).trim();
              const bodyTxt = (readerEl.querySelector('[data-cmp-body]') || {}).value || cleanBody;
              window.open(buildWebCompose(toEmail, subj, bodyTxt), '_blank');
              return;
            }
            pendingConfirmKey = key;
            renderBriefView();
          };
        });
        if (liveApi) {
          const setupBtn = readerEl.querySelector('[data-open-gmail-setup]');
          if (setupBtn) setupBtn.onclick = openGmailConnectModal;
          const confirmLinkBtn = readerEl.querySelector('[data-confirm-link]');
          if (confirmLinkBtn) confirmLinkBtn.onclick = () => { pendingConfirmKey = ''; openGmailConnectModal(); };

          const cancelSendBtn = readerEl.querySelector('[data-cancel-send]');
          if (cancelSendBtn) {
            cancelSendBtn.onclick = () => { pendingConfirmKey = ''; renderBriefView(); };
          }
          const confirmSendBtn = readerEl.querySelector('[data-confirm-send]');
          if (confirmSendBtn) {
            confirmSendBtn.onclick = async () => {
              const toEmail = ((readerEl.querySelector('[data-cmp-to]') || {}).value || '').trim();
              const subj = ((readerEl.querySelector('[data-cmp-subj]') || {}).value || cur.title).trim();
              const bodyTxt = (readerEl.querySelector('[data-cmp-body]') || {}).value || cleanBody;
              pendingConfirmKey = '';
              // Pre-open window synchronously on click when using Gmail Web Compose so browser popup blockers never swallow it
              const popupWin = !gm.smtp_ready ? window.open('about:blank', '_blank') : null;
              try {
                setToast(`Submitting email to ${toEmail}...`);
                const r = await apiPost('/api/send-email', {
                  id: cur.id,
                  to_email: toEmail,
                  subject: subj,
                  body: bodyTxt,
                  confirm: true
                });
                if (r && r.result) {
                  if (r.result.mode === 'gmail_smtp_sent') {
                    if (popupWin && !popupWin.closed) popupWin.close();
                    setToast(`Sent directly via Gmail (${r.result.from} → ${r.result.to}) and archived from queue.`);
                  } else {
                    setToast(`Opened 1-click Gmail Compose for ${r.result.to} and marked lead as Sent.`);
                    if (r.result.gmail_compose_url) {
                      if (popupWin && !popupWin.closed) {
                        popupWin.location.href = r.result.gmail_compose_url;
                      } else {
                        window.open(r.result.gmail_compose_url, '_blank');
                      }
                    }
                  }
                }
              } catch (e) {
                if (popupWin && !popupWin.closed) popupWin.close();
                setToast('Send blocked: ' + e.message);
              }
            };
          }
          const findEmailBtn = readerEl.querySelector('[data-find-email]');
          if (findEmailBtn) {
            findEmailBtn.onclick = async () => {
              try {
                setToast(`Discovering & MX-verifying contact email for #${cur.id}...`);
                const r = await apiPost('/api/find-email', { id: cur.id, allow_network: true });
                if (r && r.result) {
                  const first = (r.result.details || [])[0];
                  if (first && first.email) {
                    setToast(`Found ${first.email} (${first.source}${first.mx_verified ? ', MX ✓' : ''}).`);
                  } else {
                    setToast('No public hiring email found on listing; you can enter one manually or apply on the Original Listing link.');
                  }
                }
              } catch (e) { setToast('Find Email: ' + e.message); }
            };
          }
          const autoBidBtn = readerEl.querySelector('[data-auto-bid]');
          if (autoBidBtn) {
            autoBidBtn.onclick = async () => {
              try {
                setToast(`Autonomous Bid Agent reading job page, matching proof, running micro-proof & drafting SOW for #${cur.id}...`);
                const r = await apiPost('/api/autonomous-bid', { id: cur.id, allow_network: true });
                if (r && r.result) {
                  const traceTxt = (r.result.trace || []).map(t => `Step ${t.step}: ${t.tool}(${JSON.stringify(t.args || {})}) -> ${t.ok ? 'OK' : 'WARN'}`).join('\n');
                  openModal(`Autonomous Bid Agent (#${cur.id} · ${r.result.provider}:${r.result.model})`, `${r.result.final_answer}\n\n--- Tool Calls (${r.result.steps_count}) ---\n${traceTxt}`, `Engine: ${r.result.engine}`);
                }
              } catch (e) { setToast('Autonomous Bid Agent: ' + e.message); }
            };
          }
          const deepBtn = readerEl.querySelector('[data-deep-research]');
          if (deepBtn) {
            deepBtn.onclick = async () => {
              try {
                setToast(`Running LangGraph 6-node RAG + research + contact/MX + critic loop on #${cur.id}...`);
                const r = await apiPost('/api/deep-research', { id: cur.id, tone: 'short', allow_network: true });
                if (r && r.result) {
                  setToast(`LangGraph (${r.result.engine}) complete in ${r.result.duration_ms}ms · Email: ${r.result.contact_email || 'n/a'} (MX=${r.result.mx_verified}) · Critic ${r.result.critic_score}/10.`);
                }
              } catch (e) { setToast('LangGraph Research: ' + e.message); }
            };
          }
          const povBtn = readerEl.querySelector('[data-gen-pov]');
          if (povBtn) {
            povBtn.onclick = async () => {
              const popupWin = window.open('about:blank', '_blank');
              try {
                setToast(`Generating custom 1-page PoV Technical Tear-Down & SOW for #${cur.id}...`);
                const r = await apiPost('/api/generate-pov', { id: cur.id, allow_network: true });
                if (r && r.result) {
                  setToast(`Generated 1-Page PoV Brief (€${Number(r.result.pov_fee_eur || 0).toLocaleString()} fixed wedge). Opening...`);
                  if (r.result.pov_url) {
                    if (popupWin && !popupWin.closed) {
                      popupWin.location.href = r.result.pov_url;
                    } else {
                      window.open(r.result.pov_url, '_blank');
                    }
                  } else if (popupWin && !popupWin.closed) {
                    popupWin.close();
                  }
                }
              } catch (e) {
                if (popupWin && !popupWin.closed) popupWin.close();
                setToast('PoV Brief: ' + e.message);
              }
            };
          }
          readerEl.querySelectorAll('[data-llm-tone]').forEach(btn => {
            btn.onclick = async () => {
              try {
                const r = await apiPost('/api/llm-rewrite', { table: cur.table, id: cur.id, tone: btn.dataset.llmTone });
                if (r && r.result) setToast(`Rewritten (${btn.dataset.llmTone}) via ${r.result.provider}:${r.result.model} in ${r.result.latency_ms}ms.`);
              } catch (e) { setToast('LLM Rewrite: ' + e.message); }
            };
          });
          const saveBtn = readerEl.querySelector('[data-save-draft]');
          if (saveBtn) {
            saveBtn.onclick = async () => {
              try {
                const payload = {
                  table: cur.table,
                  id: cur.id,
                  body_only: true,
                  content: readerEl.querySelector('[data-cmp-body]').value
                };
                if (isOutreach) {
                  payload.contact_email = (readerEl.querySelector('[data-cmp-to]') || {}).value || '';
                  payload.subject = (readerEl.querySelector('[data-cmp-subj]') || {}).value || '';
                }
                const r = await apiPost('/api/edit-draft', payload);
                if (r) {
                  const v = (r.result && r.result.style_violations) || [];
                  setToast(v.length ? `Saved (${v.length} style warnings: ${v.join(', ')})` : 'Saved cleanly with 0 style issues.');
                }
              } catch (e) { setToast('Save Error: ' + e.message); }
            };
          }
          const gmailBtn = readerEl.querySelector('[data-gmail-draft]');
          if (gmailBtn) {
            gmailBtn.onclick = async () => {
              const toEmail = (readerEl.querySelector('[data-cmp-to]') || {}).value || '';
              const subj = (readerEl.querySelector('[data-cmp-subj]') || {}).value || cur.title;
              const bodyTxt = readerEl.querySelector('[data-cmp-body]').value;
              try {
                const r = await apiPost('/api/gmail-draft', {
                  id: cur.id,
                  to_email: toEmail,
                  subject: subj,
                  body: bodyTxt,
                  gmail_message_id: cur.gmail_message_id || ''
                });
                if (r && r.result) {
                  if (r.result.mode === 'gmail_live_draft') {
                    setToast(`Real Gmail draft created (${r.result.draft_id}) inside swapnilsingh.ph@gmail.com.`);
                  } else {
                    setToast(`Draft staged to ops/outbox/ (opening Gmail compose)...`);
                    if (r.result.mailto) window.open(r.result.mailto, '_blank');
                  }
                }
              } catch (e) { setToast('Gmail Draft: ' + e.message); }
            };
          }
          const promoBtn = readerEl.querySelector('[data-promote-lead]');
          if (promoBtn) {
            promoBtn.onclick = async () => {
              const r = await apiPost('/api/opportunity-to-lead', { id: cur.id });
              if (r) setToast(`Promoted #${cur.id} to active Lead with VP Battlecard & SOW.`);
            };
          }
          readerEl.querySelector('[data-live-app]').onclick = async () => {
            try {
              await apiPost('/api/decision', { table: cur.table, id: cur.id, decision: 'approved' });
              setToast(`Marked #${cur.id} reviewed & muted from future daily refreshes.`);
            } catch (e) { setToast('Review Error: ' + e.message); }
          };
          readerEl.querySelector('[data-live-del]').onclick = async () => {
            try {
              if (isOutreach) {
                await apiPost('/api/delete-opportunity', { id: cur.id, reason: 'deleted_forever' });
              } else {
                await apiPost('/api/decision', { table: cur.table, id: cur.id, decision: 'rejected' });
              }
              setToast(`Deleted #${cur.id} permanently — daily refresh will never re-add it.`);
            } catch (e) { setToast('Delete Error: ' + e.message); }
          };
        } else {
          const revBtn = readerEl.querySelector('[data-mark-rev]');
          if (revBtn) {
            revBtn.onclick = () => {
              if (reviewedKeys.has(key)) reviewedKeys.delete(key); else reviewedKeys.add(key);
              renderBriefView();
            };
          }
        }
      }

      function renderPipelineView() {
        const physEl = q('[data-pipe-physics]');
        const oppsEl = q('[data-pipe-opps]');
        const healthEl = q('[data-pipe-health]');
        const sb = STATE.scoreboard || {};
        const receipts = STATE.physics_receipts || [];
        if (physEl) {
          physEl.innerHTML = receipts.map(p => `
            <div class="st-physics-card ${p.verified ? 'is-ok' : ''}">
              <div class="st-physics-head">
                <span>${esc(p.label)}</span>
                <span class="st-badge ${p.verified ? 'st-b-done' : 'st-b-planned'}">${p.verified ? 'verified' : 'pending'}</span>
              </div>
              <div class="st-physics-metric">${esc(p.metric)}</div>
              <div class="st-physics-sub">${esc(p.package)}${p.detail ? ' · ' + esc(p.detail) : ''}</div>
            </div>
          `).join('');
        }

        const needle = oppSearchTerm.trim().toLowerCase();
        const opps = (STATE.opportunities || [])
          .filter(o => o.crm_stage !== 'archived' && o.status !== 'rejected')
          .filter(o => !needle || `${o.title} ${o.org} ${o.source} ${o.contact_name || ''} ${o.contact_email || ''} ${o.matched_domains}`.toLowerCase().includes(needle))
          .sort((a, b) => (b.fit_score || 0) - (a.fit_score || 0));

        const stages = ['signal', 'contact_found', 'gmail_drafted', 'sent', 'call_booked', 'proposal_sow', 'won', 'archived'];
        if (oppsEl) {
          const revStrip = `
            <div class="st-rev-strip">
              <div class="st-kpi"><span class="st-kpi-lbl">Real Weighted Pipe</span><div class="st-kpi-val">€${(sb.pipeline_eur || 0).toLocaleString()}</div><div class="st-kpi-sub">signed + sent only (${opps.length} open)</div></div>
              <div class="st-kpi"><span class="st-kpi-lbl">Confirmed Cash</span><div class="st-kpi-val" style="color:#54ba91">€${(sb.won_eur || 0).toLocaleString()}</div><div class="st-kpi-sub">$${Math.round(sb.confirmed_cash_usd || 0).toLocaleString()} verified paid</div></div>
              <div class="st-kpi"><span class="st-kpi-lbl">90-Day Base Cash</span><div class="st-kpi-val">$${(sb.forecast_90d_base_usd || 0).toLocaleString()}</div><div class="st-kpi-sub">Bear $${(sb.forecast_90d_bear_usd || 0).toLocaleString()} if micro1 pauses</div></div>
              <div class="st-kpi"><span class="st-kpi-lbl">Verified Contacts</span><div class="st-kpi-val">${sb.contacts_found_count || 0}</div><div class="st-kpi-sub">${sb.gmail_drafts_count || 0} Gmail drafts</div></div>
              <div class="st-kpi"><span class="st-kpi-lbl">Real LLM Calls</span><div class="st-kpi-val">${sb.llm_calls || 0}</div><div class="st-kpi-sub">${(STATE.llm && STATE.llm.active_llms || []).join(', ') || 'none'}</div></div>
              <div class="st-kpi"><span class="st-kpi-lbl">Logged Focus</span><div class="st-kpi-val">${sb.hours_week || 0}h</div><div class="st-kpi-sub">tracked this week</div></div>
            </div>
          `;
          if (!opps.length) {
            oppsEl.innerHTML = revStrip + '<div class="st-kpi-sub" style="padding:10px">No active contract or direct-engineer leads yet. Click Scan Live Free APIs Now to populate.</div>';
          } else {
            oppsEl.innerHTML = revStrip + `
              <table class="st-opp-table">
                <thead><tr><th>Fit</th><th>Lead &amp; Decision-Maker</th><th>Est. €</th><th>Stage</th><th>Proof</th><th>Action</th></tr></thead>
                <tbody>
                  ${opps.map(o => `
                    <tr>
                      <td>
                        <span class="st-score-pill">${o.fit_score}<span class="st-score-bar"><span class="st-score-fill" style="width:${Math.min(100, o.fit_score)}%"></span></span></span>
                      </td>
                      <td>
                        <div style="font-weight:500">${esc(o.title)}</div>
                        <div class="st-health-meta">${esc(o.org || 'Direct')} · ${esc(o.source)}${o.contact_name ? ' · ' + esc(o.contact_name) : ''}${o.contact_email ? ' &lt;' + esc(o.contact_email) + '&gt;' : ''}${o.mx_verified ? ' <span class="st-badge st-b-done">MX ✓</span>' : ''}${o.last_critic_score ? ' <span class="st-badge st-b-done">' + o.last_critic_score + '/10</span>' : ''}</div>
                      </td>
                      <td style="font-family:var(--st-mono);white-space:nowrap">€${Number(o.est_value_eur || 6000).toLocaleString()}</td>
                      <td>
                        ${liveApi
                          ? `<select class="st-stage-sel" data-stage-id="${o.id}">${stages.map(st => `<option value="${st}" ${(o.crm_stage || 'signal') === st ? 'selected' : ''}>${st.replace(/_/g, ' ')}</option>`).join('')}</select>`
                          : `<span class="st-badge st-b-ready">${esc((o.crm_stage || 'signal').replace(/_/g, ' '))}</span>`}
                      </td>
                      <td>${o.proof_url ? `<a class="st-link-inline" href="${esc(o.proof_url)}" target="_blank" rel="noopener">${esc((o.proof_title || 'Proof').slice(0, 28))} ↗</a>` : '-'}</td>
                      <td style="white-space:nowrap">
                        ${o.pov_url ? `<a class="st-link-inline" style="margin-right:8px;color:#54ba91" href="${esc(o.pov_url)}" target="_blank" rel="noopener">PoV ↗</a>` : ''}
                        ${o.url ? `<a class="st-link-inline" style="margin-right:8px" href="${esc(o.url)}" target="_blank" rel="noopener">Open ↗</a>` : ''}
                        <button type="button" class="st-sm-btn ${o.contact_email ? 'is-send' : ''}" data-open-opp="${o.id}">${o.contact_email ? 'Review &amp; Send' : 'Compose'}</button>
                        ${liveApi ? `<button type="button" class="st-sm-btn is-danger" style="margin-left:4px" data-del-opp="${o.id}" title="Delete forever (tombstoned)">✕</button>` : ''}
                      </td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            `;
            oppsEl.querySelectorAll('[data-stage-id]').forEach(sel => {
              sel.onchange = async () => {
                try {
                  await apiPost('/api/crm-update', { id: Number(sel.dataset.stageId), crm_stage: sel.value });
                  setToast(`Updated deal #${sel.dataset.stageId} stage to ${sel.value}.`);
                } catch (e) { setToast('Stage Update Error: ' + e.message); }
              };
            });
            oppsEl.querySelectorAll('[data-open-opp]').forEach(btn => {
              btn.onclick = () => {
                const oid = Number(btn.dataset.openOpp);
                briefKindFilter = 'all';
                const idx = (STATE.pending_approvals || []).findIndex(x => x.table === 'opportunities' && x.id === oid);
                selectedQueueIdx = idx >= 0 ? idx : 0;
                switchTab('brief');
              };
            });
            oppsEl.querySelectorAll('[data-del-opp]').forEach(btn => {
              btn.onclick = async () => {
                try {
                  const oid = Number(btn.dataset.delOpp);
                  await apiPost('/api/delete-opportunity', { id: oid, reason: 'deleted_from_crm' });
                  setToast(`Deleted deal #${oid} permanently (muted from future daily refreshes).`);
                } catch (e) { setToast('Delete Error: ' + e.message); }
              };
            });
          }
        }

        const scanBtn = q('[data-pipe-scan]');
        if (scanBtn) {
          scanBtn.onclick = async () => {
            try {
              const r = await apiPost('/api/run-department', { cluster_id: '01-signal-radar', allow_network: true });
              if (r) setToast('Live Signal Radar scan complete across free public APIs.');
            } catch (e) { setToast('Error: ' + e.message); }
          };
        }
        const searchInput = q('[data-opp-search]');
        if (searchInput) {
          searchInput.oninput = e => { oppSearchTerm = e.target.value; renderPipelineView(); };
        }

        const llmGrid = q('[data-pipe-llm]');
        if (llmGrid) {
          const engs = (STATE.engines && STATE.engines.engines) || [];
          const provs = (STATE.llm && STATE.llm.providers) || [];
          llmGrid.innerHTML = [
            ...engs.map(e => `
              <div class="st-health-tile">
                <div class="st-health-top">
                  <span><span class="st-dot ${e.active ? 'connected' : 'plugin_ready'}"></span> ${esc(e.name)}</span>
                  <span class="st-badge ${e.active ? 'st-b-done' : 'st-b-planned'}">${esc(e.version)}</span>
                </div>
                <div class="st-health-meta">${esc(e.role)}</div>
              </div>
            `),
            ...provs.map(p => `
              <div class="st-health-tile">
                <div class="st-health-top">
                  <span><span class="st-dot ${p.configured ? 'connected' : 'plugin_ready'}"></span> ${esc(p.name)}</span>
                  <a class="st-link-inline" href="${esc(p.signup_url)}" target="_blank" rel="noopener">${p.configured ? 'active' : 'free key ↗'}</a>
                </div>
                <div class="st-health-meta">${esc(p.free_tier)}</div>
              </div>
            `)
          ].join('');
        }
        const hunterBtn = q('[data-hunter-run]');
        if (hunterBtn) {
          hunterBtn.onclick = async () => {
            const dom = (q('[data-hunter-dom]').value || '').trim();
            const outEl = q('[data-hunter-out]');
            try {
              const r = await apiPost('/api/hunter-search', { domain: dom });
              if (r && r.result) {
                const cs = r.result.contacts || [];
                outEl.textContent = cs.length
                  ? `${r.result.domain} (${r.result.pattern || 'pattern n/a'}): ` + cs.slice(0, 5).map(c => `${c.name} <${c.email}> (${c.position})`).join(' · ')
                  : `No public emails returned for ${r.result.domain}.`;
              }
            } catch (e) {
              if (outEl) outEl.textContent = e.message;
            }
          };
        }

        if (healthEl) {
          const hs = STATE.source_health || [];
          if (!hs.length) {
            healthEl.innerHTML = '<div class="st-kpi-sub">Run any live API scout to record latency and health metrics.</div>';
          } else {
            healthEl.innerHTML = hs.map(h => `
              <div class="st-health-tile">
                <div class="st-health-top">
                  <span><span class="st-dot ${h.ok ? 'connected' : 'plugin_ready'}"></span> ${esc(h.source)}</span>
                  <span>${esc(h.latency_ms)}ms</span>
                </div>
                <div class="st-health-meta">${esc(h.mode)} · ${esc(h.items)} items · ${esc((h.updated_at || '').slice(11, 19))}</div>
              </div>
            `).join('');
          }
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
              ${current.llm_engine ? `<span class="st-badge st-b-done">LLM: ${esc(current.llm_engine)}</span>` : ''}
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

      function setCrossHighlight(clusterId, agentId = null) {
        root.querySelectorAll('[data-dept-card]').forEach(el => {
          el.classList.toggle('is-highlighted', Boolean(clusterId) && el.dataset.deptCard === clusterId);
        });
        root.querySelectorAll('[data-agent-pill]').forEach(el => {
          el.classList.toggle('is-hovered', Boolean(agentId) && el.dataset.agentPill === agentId);
        });
        root.querySelectorAll('[data-cluster-svg]').forEach(el => {
          if (!clusterId) {
            el.classList.remove('is-dimmed', 'is-highlighted');
          } else {
            const match = el.dataset.clusterSvg === clusterId;
            el.classList.toggle('is-highlighted', match);
            el.classList.toggle('is-dimmed', !match);
          }
        });
      }

      function makeDept(cluster, isWide = false) {
        const anyMatch = cluster.agents.some(matchesFilter);
        const iconSvg = CLUSTER_ICON[cluster.id] || CLUSTER_ICON['knowledge'];
        const el = document.createElement('div');
        el.dataset.deptCard = cluster.id;
        el.className = 'st-dept' + (isWide ? ' is-wide' : '') + (anyMatch ? '' : ' is-dimmed');
        el.addEventListener('mouseenter', () => setCrossHighlight(cluster.id));
        el.addEventListener('mouseleave', () => setCrossHighlight(null));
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
          btn.dataset.agentPill = a.id;
          btn.className = 'st-agent-pill' + (activeFilter !== 'all' ? (hit ? ' is-lit' : ' is-dimmed') : '');
          btn.title = a.last_summary ? `${a.title} — ${a.last_summary}` : a.title;
          btn.innerHTML = `
            <span class="st-agent-left">
              <span class="st-micro-ico" style="color:${esc(cluster.color)}"><svg viewBox="0 0 24 24" aria-hidden="true">${iconSvg}</svg></span>
              <span>${esc(a.title)}</span>
            </span>
            <span class="st-badge st-b-${esc(bi.cls)}">${esc(bi.label)}</span>
          `;
          btn.addEventListener('mouseenter', () => {
            setCrossHighlight(cluster.id, a.id);
            const runMeta = a.run_count > 0 ? ` · ${a.run_count} runs (${a.last_status})` : '';
            const llmMeta = a.llm_engine ? ` · LLM: ${a.llm_engine}` : '';
            q('[data-st-hover]').textContent = `${a.file} — ${a.title} [${a.runs_on || 'Command Node'}${runMeta}${llmMeta}]`;
          });
          btn.onclick = () => openAgentModal(a);
          grid.appendChild(btn);
        }
        return el;
      }

      function makeKB() {
        const el = document.createElement('div');
        el.dataset.deptCard = 'knowledge';
        el.className = 'st-dept';
        el.addEventListener('mouseenter', () => setCrossHighlight('knowledge'));
        el.addEventListener('mouseleave', () => setCrossHighlight(null));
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
          if (id === 'knowledge') return { id: 'knowledge', code: 'KB', name: 'KNOWLEDGE', color: '#f5f2ec', items: STATE.knowledge };
          const c = STATE.clusters.find(x => x.id === id);
          return { id: c.id, code: c.code, name: c.short.toUpperCase(), color: c.color, items: c.agents };
        });

        hubs.forEach((hub, i) => {
          const cg = mk('g', { class: 'st-svg-cluster', 'data-cluster-svg': hub.id });
          const angle = -Math.PI / 2 + (i * 2 * Math.PI) / hubs.length;
          const hx = cx + rHub * Math.cos(angle);
          const hy = cy + rHub * Math.sin(angle);

          // Curved neural trunk from core to hub
          const cA = angle + 0.12;
          const cX = cx + (rHub * 0.56) * Math.cos(cA);
          const cY = cy + (rHub * 0.56) * Math.sin(cA);
          const pathId = `tr-${i}`;
          cg.appendChild(mk('path', {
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
          cg.appendChild(pkt);

          // Two-tier organic forked dendrites (hub -> intermediate synapse -> leaf node)
          const spread = 0.58;
          const midSubA = angle - 0.16;
          const midSubB = angle + 0.16;
          const sxA = cx + rFork * Math.cos(midSubA), syA = cy + rFork * Math.sin(midSubA);
          const sxB = cx + rFork * Math.cos(midSubB), syB = cy + rFork * Math.sin(midSubB);

          // Primary fork branches
          cg.appendChild(mk('path', {
            d: `M ${hx.toFixed(1)} ${hy.toFixed(1)} Q ${(cx + 142 * Math.cos(angle - 0.06)).toFixed(1)} ${(cy + 142 * Math.sin(angle - 0.06)).toFixed(1)} ${sxA.toFixed(1)} ${syA.toFixed(1)}`,
            fill: 'none', stroke: hub.color, 'stroke-opacity': '0.34', 'stroke-width': '1.25'
          }));
          cg.appendChild(mk('path', {
            d: `M ${hx.toFixed(1)} ${hy.toFixed(1)} Q ${(cx + 142 * Math.cos(angle + 0.06)).toFixed(1)} ${(cy + 142 * Math.sin(angle + 0.06)).toFixed(1)} ${sxB.toFixed(1)} ${syB.toFixed(1)}`,
            fill: 'none', stroke: hub.color, 'stroke-opacity': '0.34', 'stroke-width': '1.25'
          }));
          cg.appendChild(mk('circle', { cx: sxA.toFixed(1), cy: syA.toFixed(1), r: '2.2', fill: hub.color, opacity: '0.6' }));
          cg.appendChild(mk('circle', { cx: sxB.toFixed(1), cy: syB.toFixed(1), r: '2.2', fill: hub.color, opacity: '0.6' }));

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

            cg.appendChild(mk('path', {
              d: `M ${parentX.toFixed(1)} ${parentY.toFixed(1)} Q ${qx.toFixed(1)} ${qy.toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)}`,
              fill: 'none', stroke: hub.color,
              'stroke-opacity': hit ? (item.status === 'active' ? '0.66' : '0.26') : '0.07',
              'stroke-width': hit && item.status === 'active' ? '1.3' : '0.9'
            }));

            const lg = mk('g', { class: 'st-svg-node' + (hit ? '' : ' is-dimmed'), 'data-agent-svg': item.id });
            if (item.status === 'active' && hit) {
              lg.appendChild(mk('circle', { cx: lx.toFixed(1), cy: ly.toFixed(1), r: '8.5', fill: hub.color, opacity: '0.16' }));
            }
            lg.appendChild(mk('circle', {
              cx: lx.toFixed(1), cy: ly.toFixed(1),
              r: item.status === 'active' ? '4.7' : '3.3',
              fill: item.last_status === 'waiting_for_you' ? '#e06d5b' : (item.status === 'active' ? '#f6f3ec' : '#14161d'),
              stroke: hub.color, 'stroke-width': '1.6',
              filter: item.status === 'active' ? 'url(#stGlow)' : 'none'
            }));
            lg.addEventListener('mouseenter', () => {
              setCrossHighlight(hub.id, item.id);
              const runMeta = item.run_count > 0 ? ` · ${item.run_count} runs (${item.last_status})` : '';
              q('[data-st-hover]').textContent = `${item.file} — ${item.title} [${item.runs_on || 'Shared KB'} · ${item.status}${runMeta}]`;
            });
            lg.addEventListener('mouseleave', () => setCrossHighlight(null));
            lg.addEventListener('click', () => openAgentModal(item));
            cg.appendChild(lg);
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
          cg.appendChild(hLbl);

          hg.addEventListener('mouseenter', () => {
            setCrossHighlight(hub.id);
            q('[data-st-hover]').textContent = `${hub.code} · ${hub.name} — ${hub.items.length} documented units`;
          });
          hg.addEventListener('mouseleave', () => setCrossHighlight(null));
          hg.addEventListener('click', () => {
            const text = hub.items.map(x => `- ${x.file} [${x.last_status || x.status} | ${x.runs_on || 'Shared'}]: ${x.title}`).join('\n');
            const acts = liveApi && hub.id !== 'knowledge' ? [{
              label: `Run Dept ${hub.code}`,
              cls: 'st-sm-btn is-primary',
              onClick: async () => {
                q('[data-st-modal]').classList.remove('open');
                await apiPost('/api/run-department', { cluster_id: hub.id, allow_network: allowNetwork });
              }
            }] : [];
            openModal(`${hub.code} · ${hub.name}`, text, `${hub.items.length} documented units`, acts);
          });
          cg.appendChild(hg);
          svg.appendChild(cg);
        });

        // Interactive Core disc (click to open System Health & DAG Inspector)
        const coreG = mk('g', { class: 'st-svg-node' });
        coreG.appendChild(mk('circle', { cx, cy, r: '42', fill: 'rgba(235,181,104,0.08)' }));
        coreG.appendChild(mk('circle', { cx, cy, r: '34', fill: 'url(#coreGrad)', stroke: 'rgba(235,181,104,0.62)', 'stroke-width': '1.6', filter: 'url(#stGlow)' }));
        const c1 = mk('text', { x: cx, y: cy - 2, 'text-anchor': 'middle', fill: '#f6f3ec', 'font-size': '10', 'font-family': 'monospace', 'font-weight': 'bold', 'letter-spacing': '0.08em' });
        c1.textContent = 'PERIASTRA';
        coreG.appendChild(c1);
        const c2 = mk('text', { x: cx, y: cy + 11, 'text-anchor': 'middle', fill: '#ebb568', 'font-size': '7.8', 'font-family': 'monospace', 'letter-spacing': '0.08em' });
        c2.textContent = '48 UNITS';
        coreG.appendChild(c2);
        coreG.addEventListener('mouseenter', () => {
          q('[data-st-hover]').textContent = 'PERIASTRA CORE — Click to inspect 3-stage parallel DAG, physics verification hashes & live API health.';
        });
        coreG.addEventListener('click', () => {
          const physLines = (STATE.physics_receipts || []).map(p => `- [${p.verified ? 'VERIFIED' : 'PENDING'}] ${p.package}: ${p.metric} (${p.detail})`);
          const healthLines = (STATE.source_health || []).map(h => `- [${h.ok ? 'OK' : 'ERR'}] ${h.source}: ${h.latency_ms}ms (${h.mode}, ${h.items} items)`);
          const summary = [
            '=== 3-STAGE PARALLEL DAG TOPOLOGY ===',
            'Stage 1 (Parallel Live I/O): 5 Signal Radar scouts + Gmail triage/replies + Calendar + INSPIRE + PyPI',
            'Stage 2 (Ordered Synthesis): Fit scorer -> Proof matcher -> Outreach drafter -> Loom scripts -> Follow-ups -> Scoping/SOW/Hygiene',
            'Stage 3 (Parallel Verification & Ops): 4 local physics solvers + Technical Authority + Site CI + EU Compliance',
            '',
            '=== VERIFIED PHYSICS ENGINE RECEIPTS ===',
            ...(physLines.length ? physLines : ['- Run Cluster 05 to populate receipts.']),
            '',
            '=== LIVE FREE API HEALTH ===',
            ...(healthLines.length ? healthLines : ['- Run Signal Radar with Live APIs enabled to record latencies.'])
          ].join('\n');
          openModal('PERIASTRA CORE · SYSTEM HEALTH & DAG', summary, `${sb.employees_executed || 0}/42 executed · ${sb.failed_runs || 0} failed`);
        });
        svg.appendChild(coreG);

        const stageEl = q('.st-const-stage');
        if (stageEl) {
          stageEl.onmousemove = e => {
            const rect = stageEl.getBoundingClientRect();
            ptrX = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
            ptrY = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
          };
          stageEl.onmouseleave = () => { ptrX = 0; ptrY = 0; };
        }
      }

      function drawMonthlyChart(canvas, rows) {
        if (!canvas || !rows || !rows.length) return;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const W = Math.max(560, canvas.parentElement.clientWidth - 24);
        const H = 290;
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        canvas.style.width = W + 'px';
        canvas.style.height = H + 'px';
        const ctx = canvas.getContext('2d');
        ctx.scale(dpr, dpr);
        ctx.clearRect(0, 0, W, H);

        const padL = 56, padR = 62, padT = 26, padB = 34;
        const cW = W - padL - padR;
        const cH = H - padT - padB;
        const maxBar = Math.max(4000, ...rows.map(r => r.gross_usd)) * 1.16;
        const maxCum = Math.max(10000, ...rows.map(r => r.cumulative_net_usd)) * 1.12;

        // Horizontal grid
        ctx.strokeStyle = 'rgba(255,255,255,0.06)';
        ctx.fillStyle = '#8b92a1';
        ctx.font = '10px "JetBrains Mono", monospace';
        for (let i = 0; i <= 4; i++) {
          const y = padT + cH - (cH * i) / 4;
          ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
          const v = (maxBar * i) / 4;
          ctx.textAlign = 'right';
          ctx.fillText('$' + (v >= 1000 ? (v / 1000).toFixed(1) + 'k' : Math.round(v)), padL - 8, y + 3);
          const vc = (maxCum * i) / 4;
          ctx.textAlign = 'left';
          ctx.fillStyle = '#54ba91';
          ctx.fillText('$' + (vc >= 1000 ? (vc / 1000).toFixed(0) + 'k' : Math.round(vc)), W - padR + 8, y + 3);
          ctx.fillStyle = '#8b92a1';
        }

        const slot = cW / rows.length;
        const bw = Math.max(14, Math.min(34, slot * 0.56));
        const ptsCum = [];
        rows.forEach((r, i) => {
          const cx = padL + slot * (i + 0.5);
          const x = cx - bw / 2;
          let baseY = padT + cH;
          const segs = [
            [r.confirmed_usd, '#54ba91'],
            [r.active_runrate_usd, '#ebb568'],
            [r.weighted_pipeline_usd, 'rgba(224,109,91,0.72)']
          ];
          segs.forEach(([val, col]) => {
            if (!val || val <= 0) return;
            const h = (val / maxBar) * cH;
            ctx.fillStyle = col;
            ctx.fillRect(x, baseY - h, bw, h);
            baseY -= h;
          });
          const cy = padT + cH - (r.cumulative_net_usd / maxCum) * cH;
          ptsCum.push([cx, cy]);
          // Top gross label (nudge if close to cumulative net dot)
          ctx.fillStyle = '#d8d2c6';
          ctx.textAlign = 'center';
          const lblY = Math.abs((baseY - 5) - cy) < 15 ? Math.max(padT + 10, baseY - 17) : (baseY - 5);
          ctx.fillText('$' + (r.gross_usd / 1000).toFixed(1) + 'k', cx, lblY);
          // Month x-label
          ctx.fillStyle = '#9aa1b0';
          ctx.fillText(r.label, cx, padT + cH + 16);
        });

        // Glowing Cumulative Net Line
        ctx.save();
        ctx.strokeStyle = '#54ba91';
        ctx.lineWidth = 2.4;
        ctx.shadowColor = 'rgba(84,186,145,0.55)';
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ptsCum.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
        ctx.stroke();
        ctx.restore();
        ptsCum.forEach(([x, y]) => {
          ctx.fillStyle = '#0b0d12';
          ctx.strokeStyle = '#54ba91';
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(x, y, 3.6, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        });
      }

      function drawFiveYearFanChart(canvas, rows) {
        if (!canvas || !rows || !rows.length) return;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const W = Math.max(520, canvas.parentElement.clientWidth - 24);
        const H = 290;
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        canvas.style.width = W + 'px';
        canvas.style.height = H + 'px';
        const ctx = canvas.getContext('2d');
        ctx.scale(dpr, dpr);
        ctx.clearRect(0, 0, W, H);

        const padL = 62, padR = 26, padT = 26, padB = 34;
        const cW = W - padL - padR;
        const cH = H - padT - padB;
        const maxV = Math.max(100000, ...rows.map(r => r.p90_gross_usd)) * 1.12;
        const fmtK = v => v >= 1e6 ? '$' + (v / 1e6).toFixed(2) + 'M' : '$' + Math.round(v / 1000) + 'k';
        const xOf = i => padL + (rows.length > 1 ? (cW * i) / (rows.length - 1) : cW / 2);
        const yOf = v => padT + cH - (v / maxV) * cH;

        ctx.strokeStyle = 'rgba(255,255,255,0.06)';
        ctx.fillStyle = '#8b92a1';
        ctx.font = '10px "JetBrains Mono", monospace';
        for (let i = 0; i <= 4; i++) {
          const y = padT + cH - (cH * i) / 4;
          ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
          ctx.textAlign = 'right';
          ctx.fillText(fmtK((maxV * i) / 4), padL - 8, y + 3);
        }

        // Outer P10-P90 Monte Carlo cone
        ctx.fillStyle = 'rgba(235,181,104,0.12)';
        ctx.beginPath();
        rows.forEach((r, i) => (i === 0 ? ctx.moveTo(xOf(i), yOf(r.p90_gross_usd)) : ctx.lineTo(xOf(i), yOf(r.p90_gross_usd))));
        for (let i = rows.length - 1; i >= 0; i--) ctx.lineTo(xOf(i), yOf(rows[i].p10_gross_usd));
        ctx.closePath(); ctx.fill();

        // Inner P25-P75 interquartile band
        ctx.fillStyle = 'rgba(235,181,104,0.22)';
        ctx.beginPath();
        rows.forEach((r, i) => (i === 0 ? ctx.moveTo(xOf(i), yOf(r.p75_gross_usd)) : ctx.lineTo(xOf(i), yOf(r.p75_gross_usd))));
        for (let i = rows.length - 1; i >= 0; i--) ctx.lineTo(xOf(i), yOf(rows[i].p25_gross_usd));
        ctx.closePath(); ctx.fill();

        // P90 dashed bull line
        ctx.save();
        ctx.setLineDash([4, 4]);
        ctx.strokeStyle = 'rgba(235,181,104,0.65)';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        rows.forEach((r, i) => (i === 0 ? ctx.moveTo(xOf(i), yOf(r.p90_gross_usd)) : ctx.lineTo(xOf(i), yOf(r.p90_gross_usd))));
        ctx.stroke();
        ctx.restore();

        // P50 Gross median line
        ctx.save();
        ctx.strokeStyle = '#ebb568';
        ctx.lineWidth = 2.6;
        ctx.shadowColor = 'rgba(235,181,104,0.5)';
        ctx.shadowBlur = 8;
        ctx.beginPath();
        rows.forEach((r, i) => (i === 0 ? ctx.moveTo(xOf(i), yOf(r.p50_gross_usd)) : ctx.lineTo(xOf(i), yOf(r.p50_gross_usd))));
        ctx.stroke();
        ctx.restore();

        // P50 Net Take-Home line
        ctx.strokeStyle = '#54ba91';
        ctx.lineWidth = 2.1;
        ctx.beginPath();
        rows.forEach((r, i) => (i === 0 ? ctx.moveTo(xOf(i), yOf(r.p50_net_usd)) : ctx.lineTo(xOf(i), yOf(r.p50_net_usd))));
        ctx.stroke();

        rows.forEach((r, i) => {
          const x = xOf(i), y50 = yOf(r.p50_gross_usd), yNet = yOf(r.p50_net_usd);
          ctx.fillStyle = '#0b0d12'; ctx.strokeStyle = '#ebb568'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(x, y50, 4, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.strokeStyle = '#54ba91';
          ctx.beginPath(); ctx.arc(x, yNet, 3.2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.fillStyle = '#f5f2ec'; ctx.textAlign = 'center';
          ctx.fillText(fmtK(r.p50_gross_usd), x, y50 - 9);
          ctx.fillStyle = '#9aa1b0';
          ctx.fillText(String(r.year), x, padT + cH + 17);
        });
      }

      function drawTaxMixChart(canvas, tax, mix) {
        if (!canvas || !tax) return;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const W = Math.max(420, canvas.parentElement.clientWidth - 24);
        const H = 220;
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        canvas.style.width = W + 'px';
        canvas.style.height = H + 'px';
        const ctx = canvas.getContext('2d');
        ctx.scale(dpr, dpr);
        ctx.clearRect(0, 0, W, H);

        // Left: Donut of Year-1 Revenue Mix
        const cx = 104, cy = 108, R = 64, rIn = 38;
        const totMix = Math.max(1, (mix || []).reduce((a, b) => a + Math.max(0, b.usd || 0), 0));
        let ang = -Math.PI / 2;
        (mix || []).forEach(seg => {
          const val = Math.max(0, seg.usd || 0);
          const sweep = (val / totMix) * Math.PI * 2;
          ctx.fillStyle = seg.color || '#ebb568';
          ctx.beginPath();
          ctx.arc(cx, cy, R, ang, ang + sweep);
          ctx.arc(cx, cy, rIn, ang + sweep, ang, true);
          ctx.closePath(); ctx.fill();
          ang += sweep;
        });
        ctx.fillStyle = '#f5f2ec'; ctx.font = 'bold 12px "JetBrains Mono", monospace'; ctx.textAlign = 'center';
        ctx.fillText('€' + Math.round((tax.net_eur || 0) / 1000) + 'k', cx, cy - 2);
        ctx.fillStyle = '#8b92a1'; ctx.font = '10px "JetBrains Mono", monospace';
        ctx.fillText('Yr1 Net', cx, cy + 13);

        // Right: Horizontal Italy Gross-to-Net Waterfall bars
        const bx = 205, bW = Math.max(140, W - bx - 22);
        const bars = [
          ['Year-1 Gross (€)', tax.gross_eur || 0, '#ebb568'],
          ['Platform Fees', tax.fees_eur || 0, '#9aa1b0'],
          ['INPS (26.07% on 78%)', tax.inps_eur || 0, '#e06d5b'],
          ['Forfettario Tax (5%)', tax.income_tax_eur || 0, '#c97b84'],
          ['Net Take-Home (€)', tax.net_eur || 0, '#54ba91']
        ];
        const maxB = Math.max(1, tax.gross_eur || 1);
        bars.forEach(([lbl, val, col], i) => {
          const y = 26 + i * 36;
          ctx.fillStyle = '#c9c4ba'; ctx.font = '10.5px "JetBrains Mono", monospace'; ctx.textAlign = 'left';
          ctx.fillText(lbl, bx, y);
          ctx.textAlign = 'right'; ctx.fillStyle = '#f5f2ec';
          ctx.fillText('€' + Math.round(val).toLocaleString(), bx + bW, y);
          ctx.fillStyle = 'rgba(255,255,255,0.06)';
          ctx.fillRect(bx, y + 5, bW, 9);
          ctx.fillStyle = col;
          ctx.fillRect(bx, y + 5, Math.max(2, (val / maxB) * bW), 9);
        });
      }

      function renderFinanceView() {
        const container = q('[data-fin-root]');
        if (!container) return;
        const fin = STATE.finance || {};
        const s = fin.summary || {};
        const cfg = fin.settings || {};
        const tax = s.yr1_tax_breakdown || {};
        const projects = fin.projects || [];
        const payouts = fin.payouts || [];
        const monthly = fin.monthly_projection || [];
        const fiveYr = fin.five_year_projection || [];
        const fmtUsd = v => '$' + Math.round(Number(v || 0)).toLocaleString();
        const fmtEur = v => '€' + Math.round(Number(v || 0)).toLocaleString();

        const bk = fin.buckets || {};
        container.innerHTML = `
          <div class="st-rev-strip">
            <div class="st-kpi"><span class="st-kpi-lbl">1. Confirmed Cash</span><div class="st-kpi-val" style="color:#54ba91">${fmtUsd(bk.bucket_1_confirmed_cash_usd ?? s.dec_confirmed_usd)}</div><div class="st-kpi-sub">Top source: ${bk.single_platform_concentration_pct || 0}% concentration</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">2. Signed Backlog</span><div class="st-kpi-val">${fmtUsd(bk.bucket_2_signed_backlog_usd ?? s.signed_backlog_usd)}</div><div class="st-kpi-sub">Contracted milestones remaining</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">3. 90-Day Base Cash</span><div class="st-kpi-val" style="color:#ebb568">${fmtUsd(bk.forecast_90d_base_usd ?? s.forecast_90d_base_usd)}</div><div class="st-kpi-sub">Bear ${fmtUsd(bk.forecast_90d_bear_usd)} .. Bull ${fmtUsd(bk.forecast_90d_bull_usd)}</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">4. Sent Outbound Funnel</span><div class="st-kpi-val">${fmtUsd(bk.bucket_4_empirical_outbound_funnel_usd || 0)}</div><div class="st-kpi-sub">${bk.empirical_sent_count || 0} sent · unsent = $0 (${bk.hr_redirects_excluded || 0} HR/OOO cut)</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">Realistic Year-1 Net</span><div class="st-kpi-val">${fmtEur(s.yr1_net_eur)}</div><div class="st-kpi-sub">${fmtUsd(s.yr1_gross_usd)} gross · ${bk.platform_duty_cycle_pct || 65}% duty cycle</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">5-Yr Conservative P50</span><div class="st-kpi-val">${fmtUsd(s.five_yr_cum_net_p50_usd)}</div><div class="st-kpi-sub">P10 ${fmtUsd(s.five_yr_cum_net_p10_usd)} .. P90 ${fmtUsd(s.five_yr_cum_net_p90_usd)}</div></div>
          </div>

          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <div>
                <h3 class="st-panel-title">Live Quantitative Controls &amp; Florence Italy Forfettario Cap (${s.forfettario_cap_pct || 0}% of €85,000)</h3>
                <span class="st-panel-meta">Coupled dynamically to your real Gmail payouts, Upwork/Singularity/micro1 projects, and CRM reply rate (Mercor excluded)</span>
              </div>
              <div style="display:flex;gap:7px;flex-wrap:wrap">
                ${liveApi ? '<button type="button" class="st-sm-btn is-primary" data-fin-sync>Sync From Gmail</button>' : ''}
                ${liveApi ? '<button type="button" class="st-sm-btn" data-fin-add-pay>+ Log Task / Payout</button>' : ''}
                ${liveApi ? '<button type="button" class="st-sm-btn" data-fin-add-proj>+ Add Project</button>' : ''}
                ${liveApi ? '<button type="button" class="st-sm-btn" data-fin-cfo>Ask Free LLM CFO</button>' : ''}
              </div>
            </div>
            <div class="st-gauge" style="margin-bottom:12px"><div class="st-gauge-fill" style="width:${Math.min(100, s.forfettario_cap_pct || 0)}%"></div></div>
            <div class="st-fin-sliders">
              <label class="st-fin-sl"><span>micro1 Tasks / Wk: <strong data-lbl-tpw>${cfg.micro1_tasks_per_week || 2}</strong> ($440 ea)</span><input type="range" min="0" max="5" step="0.5" value="${cfg.micro1_tasks_per_week || 2}" data-sl="micro1_tasks_per_week" ${liveApi ? '' : 'disabled'}></label>
              <label class="st-fin-sl"><span>Weekly Billable Hrs: <strong data-lbl-hrs>${cfg.weekly_hours || 18}h</strong></span><input type="range" min="8" max="40" step="1" value="${cfg.weekly_hours || 18}" data-sl="weekly_hours" ${liveApi ? '' : 'disabled'}></label>
              <label class="st-fin-sl"><span>Skill &amp; Proof Growth: <strong data-lbl-sk>${Number(cfg.skill_growth_mult || 1.15).toFixed(2)}x</strong></span><input type="range" min="0.7" max="1.8" step="0.05" value="${cfg.skill_growth_mult || 1.15}" data-sl="skill_growth_mult" ${liveApi ? '' : 'disabled'}></label>
              <label class="st-fin-sl"><span>Reply-to-Close Rate: <strong data-lbl-cr>${Math.round((cfg.reply_conv_rate || 0.28) * 100)}%</strong></span><input type="range" min="0.10" max="0.55" step="0.02" value="${cfg.reply_conv_rate || 0.28}" data-sl="reply_conv_rate" ${liveApi ? '' : 'disabled'}></label>
              <label class="st-fin-sl"><span>Discount Rate (WACC): <strong data-lbl-wa>${Math.round((cfg.wacc_discount_rate || 0.10) * 100)}%</strong></span><input type="range" min="0.06" max="0.18" step="0.01" value="${cfg.wacc_discount_rate || 0.10}" data-sl="wacc_discount_rate" ${liveApi ? '' : 'disabled'}></label>
            </div>
          </section>

          <div class="st-fin-charts">
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">12-Month Cash-Flow &amp; End-of-Month Cumulative Net (Dec 26 → Nov 27)</h3>
                <span class="st-panel-meta"><span style="color:#54ba91">■ Confirmed</span> · <span style="color:#ebb568">■ Active Milestones/micro1</span> · <span style="color:#e06d5b">■ Weighted Pipe</span> · <span style="color:#54ba91">— Cum Net</span></span>
              </div>
              <canvas data-fin-c-monthly></canvas>
            </section>
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">5-Year Stochastic Monte Carlo Fan (2027 → 2031 · 1,000 GBM + Jump Paths)</h3>
                <span class="st-panel-meta"><span style="color:#ebb568">— P50 Gross</span> · <span style="color:#54ba91">— P50 Net</span> · Shaded P10–P90 Cone</span>
              </div>
              <canvas data-fin-c-5yr></canvas>
            </section>
          </div>

          <div class="st-fin-charts" style="margin-top:14px">
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Italy Net-Tax Waterfall (${esc(tax.regime || 'Forfettario 5%')}) &amp; Revenue Mix</h3>
                <span class="st-panel-meta">ATECO 78% base · INPS 26.07% · Flat 5% under €85k</span>
              </div>
              <canvas data-fin-c-tax></canvas>
            </section>
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">5-Year Quantitative Valuation &amp; Phase Trajectory</h3>
                <span class="st-panel-meta">P10 Bear / P50 Base / P90 Bull (USD)</span>
              </div>
              <div class="st-opp-table-wrap">
                <table class="st-opp-table">
                  <thead><tr><th>Year &amp; Stage</th><th>P10 Bear</th><th>P50 Gross</th><th>P90 Bull</th><th>P50 Net</th><th>Cum Net (P50)</th></tr></thead>
                  <tbody>
                    ${fiveYr.map(y => `
                      <tr>
                        <td><strong>${y.year}</strong><div class="st-health-meta">${esc(y.phase)} · ${y.recurring_pct}% recurring</div></td>
                        <td style="font-family:var(--st-mono)">${fmtUsd(y.p10_gross_usd)}</td>
                        <td style="font-family:var(--st-mono);color:#ebb568;font-weight:600">${fmtUsd(y.p50_gross_usd)}</td>
                        <td style="font-family:var(--st-mono)">${fmtUsd(y.p90_gross_usd)}</td>
                        <td style="font-family:var(--st-mono);color:#54ba91">${fmtUsd(y.p50_net_usd)}</td>
                        <td style="font-family:var(--st-mono)">${fmtUsd(y.p50_cum_net_usd)}</td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
            </section>
          </div>

          <section class="st-panel" style="margin-top:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Live Projects, Milestones &amp; Pending Platform Offers</h3>
              <span class="st-panel-meta">${projects.filter(p => p.status === 'active').length} active · ${projects.filter(p => p.status === 'pending').length} pending · ${projects.filter(p => p.status === 'dropped').length} dropped</span>
            </div>
            <div class="st-opp-table-wrap">
              <table class="st-opp-table">
                <thead><tr><th>Project &amp; Gmail Evidence</th><th>Status</th><th>Contract / Wk</th><th>Paid / Appr</th><th>Prob</th><th>Fee</th></tr></thead>
                <tbody>
                  ${projects.map(p => `
                    <tr style="${p.status === 'dropped' ? 'opacity:0.48' : ''}">
                      <td>
                        <div style="font-weight:500">${esc(p.name)}</div>
                        <div class="st-health-meta">${esc(p.client)} · ${esc(p.platform)} · ${esc(p.notes)}</div>
                      </td>
                      <td>
                        ${liveApi
                          ? `<select class="st-stage-sel" data-fp-st="${p.id}">${['active', 'pending', 'completed', 'dropped'].map(st => `<option value="${st}" ${p.status === st ? 'selected' : ''}>${st}</option>`).join('')}</select>`
                          : `<span class="st-badge st-b-${p.status === 'active' ? 'done' : 'planned'}">${esc(p.status)}</span>`}
                      </td>
                      <td style="font-family:var(--st-mono);white-space:nowrap">${p.total_contract_usd > 0 ? fmtUsd(p.total_contract_usd) : (p.weekly_runrate_usd > 0 ? fmtUsd(p.weekly_runrate_usd) + '/wk' : '$0')}</td>
                      <td style="font-family:var(--st-mono);color:#54ba91">${fmtUsd(p.paid_usd)}</td>
                      <td style="font-family:var(--st-mono)">${Math.round(Number(p.probability || 0) * 100)}%</td>
                      <td style="font-family:var(--st-mono)">${Number(p.fee_pct || 0).toFixed(1)}%</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          </section>

          <div class="st-fin-charts" style="margin-top:14px">
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Month-by-Month End-of-Month Earnings Ledger</h3>
                <span class="st-panel-meta">Year-1 Total: ${fmtUsd(s.yr1_gross_usd)} gross → ${fmtUsd(s.yr1_net_usd)} net</span>
              </div>
              <div class="st-opp-table-wrap">
                <table class="st-opp-table">
                  <thead><tr><th>Month</th><th>Confirmed</th><th>Active</th><th>Wtd Pipe</th><th>Gross ($)</th><th>Net ($)</th><th>EOM Cum Net</th></tr></thead>
                  <tbody>
                    ${monthly.map(m => `
                      <tr>
                        <td style="font-family:var(--st-mono);font-weight:600">${esc(m.label)}</td>
                        <td style="font-family:var(--st-mono);color:#54ba91">${fmtUsd(m.confirmed_usd)}</td>
                        <td style="font-family:var(--st-mono);color:#ebb568">${fmtUsd(m.active_runrate_usd)}</td>
                        <td style="font-family:var(--st-mono)">${fmtUsd(m.weighted_pipeline_usd)}</td>
                        <td style="font-family:var(--st-mono);font-weight:600">${fmtUsd(m.gross_usd)}</td>
                        <td style="font-family:var(--st-mono);color:#54ba91">${fmtUsd(m.net_usd)}</td>
                        <td style="font-family:var(--st-mono);font-weight:600">${fmtUsd(m.cumulative_net_usd)}</td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
            </section>
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Verified Payouts &amp; Approved Tasks Ledger</h3>
                <span class="st-panel-meta">${payouts.length} logged entries · Total ${fmtUsd(s.total_confirmed_usd)}</span>
              </div>
              <div class="st-opp-table-wrap">
                <table class="st-opp-table">
                  <thead><tr><th>Date</th><th>Description</th><th>Gross</th><th>Fee</th><th>Net</th><th>Status</th></tr></thead>
                  <tbody>
                    ${payouts.map(p => `
                      <tr>
                        <td style="font-family:var(--st-mono);white-space:nowrap">${esc(p.payout_date)}</td>
                        <td>${esc(p.description)}<div class="st-health-meta">${esc(p.project_slug)}${p.original_currency === 'EUR' ? ' · €' + Number(p.original_gross).toFixed(2) : ''}</div></td>
                        <td style="font-family:var(--st-mono)">$${Number(p.gross_usd).toFixed(2)}</td>
                        <td style="font-family:var(--st-mono);color:#e06d5b">$${Number(p.fee_usd).toFixed(2)}</td>
                        <td style="font-family:var(--st-mono);color:#54ba91">$${Number(p.net_usd).toFixed(2)}</td>
                        <td><span class="st-badge st-b-done">${esc(p.status)}</span></td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        `;

        drawMonthlyChart(container.querySelector('[data-fin-c-monthly]'), monthly);
        drawFiveYearFanChart(container.querySelector('[data-fin-c-5yr]'), fiveYr);
        drawTaxMixChart(container.querySelector('[data-fin-c-tax]'), tax, fin.revenue_mix || []);

        if (liveApi) {
          container.querySelectorAll('[data-sl]').forEach(inp => {
            inp.onchange = async () => {
              try {
                const key = inp.dataset.sl;
                await apiPost('/api/finance-settings', { [key]: Number(inp.value) });
                setToast(`Recomputed 12-month & 5-year Monte Carlo (${key}=${inp.value}).`);
              } catch (e) { setToast('Finance Settings Error: ' + e.message); }
            };
          });
          container.querySelectorAll('[data-fp-st]').forEach(sel => {
            sel.onchange = async () => {
              try {
                const st = sel.value;
                await apiPost('/api/finance-project', { id: Number(sel.dataset.fpSt), status: st, probability: st === 'dropped' ? 0.0 : (st === 'active' ? 0.9 : 0.4) });
                setToast(`Updated project status to ${st} and recomputed projections.`);
              } catch (e) { setToast('Project Update Error: ' + e.message); }
            };
          });
          const syncBtn = container.querySelector('[data-fin-sync]');
          if (syncBtn) {
            syncBtn.onclick = async () => {
              try {
                const r = await apiPost('/api/finance-sync-gmail', { allow_network: true });
                if (r && r.result) setToast(`Gmail Finance Sync (${r.result.mode}): ${r.result.new_payouts} new payouts detected.`);
              } catch (e) { setToast('Finance Sync Error: ' + e.message); }
            };
          }
          const payBtn = container.querySelector('[data-fin-add-pay]');
          if (payBtn) {
            payBtn.onclick = () => openFormModal(
              'Log Approved Task or Milestone Payout',
              `<label>Project<select name="project_slug">${projects.map(p => `<option value="${esc(p.slug)}">${esc(p.name)}</option>`).join('')}<option value="direct">Other Direct Client</option></select></label>
               <label>Date<input name="payout_date" type="date" value="${new Date().toISOString().slice(0, 10)}" required></label>
               <label>Gross USD ($)<input name="gross_usd" type="number" step="1" value="440" required></label>
               <label>Platform / PayPal Fee ($)<input name="fee_usd" type="number" step="0.5" value="0"></label>
               <label>Status<select name="status"><option value="approved">Approved</option><option value="paid">Paid</option></select></label>
               <label class="wide">Description<input name="description" placeholder="e.g. micro1 Task #3 Approved or Singularity Stage 2 Milestone" required></label>`,
              'Save Payout & Recompute',
              async obj => {
                const r = await apiPost('/api/finance-payout', obj);
                if (r) setToast(`Logged $${obj.gross_usd} payout — all monthly & 5-yr charts updated.`);
              }
            );
          }
          const projBtn = container.querySelector('[data-fin-add-proj]');
          if (projBtn) {
            projBtn.onclick = () => openFormModal(
              'Add Active or Pending Project',
              `<label class="wide">Project Name<input name="name" placeholder="e.g. Proxima Fusion 2-Week PoV Audit" required></label>
               <label>Client<input name="client" placeholder="e.g. Andrea Merlo"></label>
               <label>Platform<input name="platform" value="Direct"></label>
               <label>Status<select name="status"><option value="active">Active</option><option value="pending">Pending</option><option value="dropped">Dropped</option></select></label>
               <label>Total Contract ($)<input name="total_contract_usd" type="number" value="5500"></label>
               <label>Weekly Run-Rate ($)<input name="weekly_runrate_usd" type="number" value="0"></label>
               <label>Close Probability (0-1)<input name="probability" type="number" step="0.05" min="0" max="1" value="0.5"></label>
               <label>Platform Fee (%)<input name="fee_pct" type="number" step="0.5" value="0"></label>
               <label class="wide">Notes<input name="notes" placeholder="Milestones, client feedback, or Gmail reference"></label>`,
              'Add Project & Recompute',
              async obj => {
                const r = await apiPost('/api/finance-project', obj);
                if (r) setToast(`Added '${obj.name}' — 12-month & 5-year projections updated.`);
              }
            );
          }
          const cfoBtn = container.querySelector('[data-fin-cfo]');
          if (cfoBtn) {
            cfoBtn.onclick = async () => {
              try {
                setToast('Free LLM CFO analyzing your live cash-flow, tax regime, and 5-yr Monte Carlo...');
                const r = await apiPost('/api/finance-cfo', {});
                if (r && r.result) openModal(`Quantitative CFO Review [${r.result.provider}:${r.result.model}]`, r.result.text, `Latency: ${r.result.latency_ms}ms`);
              } catch (e) { setToast('CFO Review: ' + e.message); }
            };
          }
        }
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

      renderPillarsDeck();
      renderArchitecture();
      renderWorkflowList();
      if (activeTab === 'scientist') renderScientistView();
      if (activeTab === 'webip') renderWebIpView();
      if (activeTab === 'marketing') renderMarketingView();
      if (activeTab === 'brief') renderBriefView();
      if (activeTab === 'pipeline') renderPipelineView();
      if (activeTab === 'playbooks') renderPlaybooksView();
      if (activeTab === 'finance') renderFinanceView();
    }

    document.addEventListener('click', () => {
      const m = root.querySelector('[data-live-more-menu]');
      if (m) m.hidden = true;
    }, { passive: true });

    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') {
        const modal = root.querySelector('[data-st-modal]');
        if (modal && modal.classList.contains('open')) {
          modal.classList.remove('open');
        } else if (activeTab !== 'pillars') {
          const deckBtn = root.querySelector('[data-tab="pillars"]');
          if (deckBtn) deckBtn.click();
        }
        return;
      }
      const tag = (e.target && e.target.tagName) || '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || e.metaKey || e.ctrlKey || e.altKey) return;
      const tabMap = { '0': 'pillars', '1': 'scientist', '2': 'finance', '3': 'webip', '4': 'pipeline', '5': 'marketing', '6': 'brief', '7': 'map' };
      if (tabMap[e.key]) {
        const btn = root.querySelector(`[data-tab="${tabMap[e.key]}"]`);
        if (btn) btn.click();
      } else if (activeTab === 'brief' && (e.key === 'j' || e.key === 'k')) {
        const cards = root.querySelectorAll('[data-brief-list] .st-list-card');
        if (cards.length) {
          const next = e.key === 'j' ? Math.min(cards.length - 1, selectedQueueIdx + 1) : Math.max(0, selectedQueueIdx - 1);
          if (cards[next]) cards[next].click();
        }
      } else if (e.key === '/') {
        const inp = root.querySelector('[data-view]:not([hidden]) input[type="search"]');
        if (inp) { e.preventDefault(); inp.focus(); }
      }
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

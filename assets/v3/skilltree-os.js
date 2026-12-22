/* Periastra Operations Console — Unified high-craft renderer for both:
   1) Encrypted os.html (browser WebCrypto AES-256-GCM decryption)
   2) Local live interactive server (http://127.0.0.1:8787/) */
(() => {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
  const ASSET_ROOT = (() => {
    const pfx = (typeof document !== 'undefined' && document.documentElement && document.documentElement.dataset && document.documentElement.dataset.rootPrefix) || '';
    if (pfx) return pfx.endsWith('/') ? pfx : (pfx + '/');
    if (typeof location !== 'undefined' && /^https?:$/i.test(location.protocol)) return '/';
    return '';
  })();
  const assetUrl = u => {
    const s = String(u == null ? '' : u).trim();
    if (!s) return '';
    if (/^(?:https?:|data:|blob:|\/(?!\/))/i.test(s)) return s;
    if (/^(?:\.\/)?(?:assets|sows)\//i.test(s)) return ASSET_ROOT + s.replace(/^\.\//, '');
    return s;
  };
  const safeUrl = u => {
    const s = String(u == null ? '' : u).trim();
    if (!s) return '#';
    if (/^(?:https?:|mailto:)/i.test(s)) return esc(s);
    if (/^(?:\.\/)?(?:assets|sows)\//i.test(s)) return esc(assetUrl(s));
    if (/^(?:\/(?!\/)|[a-z0-9._-]+\.html(?:[?#]|$))/i.test(s)) return esc(s);
    return '#';
  };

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
    let oppMinFit = 50;
    let oppCatFilter = 'all';
    let oppSortBy = 'fit';
    let selectedWfFile = 'knowledge/brand-voice.md';
    let allowNetwork = liveApi;
    const reviewedKeys = new Set();
    let rafId = null;
    let pillarMapRafId = null;
    let pollTimer = null;
    let focusTimerId = null;
    let focusSecondsLeft = 50 * 60;
    let focusRunning = false;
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
      const wbSolvers = Number(STATE.workbench_tool_count || (STATE.scoreboard && STATE.scoreboard.workbench_tools) || 44);

      const PILLAR_META = {
        scientist: { code: '00 · CORE', title: 'Ephemeris', role: 'Chief of Staff', handle: '@swapnil_ephemeris_bot', avatar: 'assets/avatars/ephemeris.jpg', desc: 'Weekly timetable, 07:00 Run-of-Show, meetings & daily output pulse.', sched: 'Daily schedule & output' },
        finance:   { code: '01 · PILLAR', title: 'Aurum', role: 'Chief Financial Officer', handle: '@swapnil_aurum_bot', avatar: 'assets/avatars/aurum.jpg', desc: 'Daily cash flow, payouts, expenses, tax reserve & 90-day forecast.', sched: 'Cash flow & capital' },
        webip:     { code: '02 · PILLAR', title: 'Aether', role: 'Principal R&D Director', handle: '@swapnil_aether_bot', avatar: 'assets/avatars/aether.jpg', desc: `${wbSolvers} numerical solvers, daily R&D upgrades, arXiv briefs & IP ledger.`, sched: 'Solvers, research & IP' },
        pipeline:  { code: '03 · PILLAR', title: 'Parallax', role: 'Head of Deal Intelligence', handle: '@swapnil_parallax_bot', avatar: 'assets/avatars/parallax.jpg', desc: '3-wave deep-tech contract radar, grants & high-fit mandate scoring.', sched: 'Mandates & deal radar' },
        marketing: { code: '04 · PILLAR', title: 'Pulsar', role: 'Director of Communications', handle: '@swapnil_pulsar_bot', avatar: 'assets/avatars/pulsar.jpg', desc: 'Technical dispatches, manuscripts, citations & scientific authority.', sched: 'Voice, essays & reach' },
        brief:     { code: '05 · PILLAR', title: 'Zenith', role: 'Managing Partner, Client Desk', handle: '@swapnil_zenith_bot', avatar: 'assets/avatars/zenith.jpg', desc: '1-page PoV briefs, verified decision-makers & Day-4/9 follow-ups.', sched: 'Client desk & closing' },
        map:       { code: '06 · PILLAR', title: 'Atlas', role: 'Chief Operating Officer', handle: '@periastra_swapnil_bot', avatar: 'assets/avatars/atlas.jpg', desc: '48-agent cloud fleet, model failover mesh & 24/7 telemetry.', sched: 'Cloud fleet & telemetry' },
        playbooks: { code: 'MANUALS', title: 'Playbooks', role: 'Operating Manual', handle: '', avatar: '', desc: '48 documented workflow specifications.', sched: '48 Specifications' }
      };

      const pillarBannerHtml = (key, livePill) => {
        const m = PILLAR_META[key];
        if (!m || !m.avatar) return '';
        const synced = Boolean(!liveApi && getCloudSyncCfg && getCloudSyncCfg());
        return `
          <header class="st-eph-header st-pillar-ed-head">
            <div class="st-pillar-ed-left">
              <img class="st-pillar-banner-av" src="${esc(assetUrl(m.avatar))}" alt="${esc(m.title)}">
              <div style="min-width:0">
                <div class="st-eph-eyebrow">${esc(m.code)} · ${esc(m.role)}</div>
                <h2 class="st-eph-heading" style="margin:4px 0 4px">${esc(m.title)}</h2>
                <div class="st-pillar-ed-desc">${esc(m.desc)}</div>
              </div>
            </div>
            <div class="st-pillar-ed-right">
              ${livePill ? `<span class="st-pillar-ed-stat">${esc(livePill)}</span>` : ''}
              ${m.handle ? `<span class="st-eph-cadence-note">${esc(m.handle)}</span>` : ''}
              ${!liveApi ? `<button type="button" class="st-eph-ghost" data-global-cloud-sync style="margin-top:4px;font-size:11px;padding:4px 10px">${synced ? 'Cloud Live ✓' : 'Connect Sync'}</button>` : ''}
            </div>
          </header>
        `;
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
          ${!liveApi && !getCloudSyncCfg() ? `
            <div data-sync-banner style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:9px 14px;margin-bottom:12px;border-radius:8px;border:1px solid rgba(235,181,104,0.38);background:rgba(235,181,104,0.08);font-size:0.78rem;color:#f4dfac">
              <span><strong>Browser-Only Mode:</strong> Link your Cloud Gateway once (5 sec) so every entry across all 7 pillars saves automatically to GitHub Cloud &amp; Telegram reports.</span>
              <button type="button" class="st-sm-btn is-primary" data-global-cloud-sync>Connect Cloud Sync →</button>
            </div>
          ` : ''}
          <div class="st-os-wrap">
            <header class="st-cmd-header">
              <div class="st-cmd-brand">
                <span class="st-cmd-eyebrow"><span class="st-pulse-dot"></span>Periastra</span>
                <h2 class="st-cmd-title">${esc(STATE.owner || 'Swapnil Kumar Singh')}</h2>
              </div>
              <div class="st-cmd-right">
                <div class="st-cmd-metrics">
                  <span>Cash <strong>$${cashUsd.toLocaleString()}</strong></span>
                  <span>90d Base <strong>$${base90Usd.toLocaleString()}</strong></span>
                  <span>Fleet <strong>${sb.active_agents || 0}/${sb.total_agents || 48}</strong></span>
                </div>
                <button type="button" class="st-pnav-btn" data-tab="playbooks">Playbooks</button>
                ${onLock ? '<button type="button" class="st-pnav-btn" data-st-lock>Lock</button>' : ''}
              </div>
            </header>

            <nav class="st-pillar-nav" aria-label="Periastra Pillars" data-st-tabs ${activeTab === 'pillars' ? 'hidden' : ''}>
              <div class="st-pillar-nav-group">
                <button type="button" class="st-back-btn" data-back-deck>← Map</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'scientist' ? 'is-active' : ''}" data-tab="scientist">Ephemeris</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'finance' ? 'is-active' : ''}" data-tab="finance">Aurum</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'webip' ? 'is-active' : ''}" data-tab="webip">Aether</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'pipeline' ? 'is-active' : ''}" data-tab="pipeline">Parallax</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'marketing' ? 'is-active' : ''}" data-tab="marketing">Pulsar</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'brief' ? 'is-active' : ''}" data-tab="brief">Zenith</button>
                <button type="button" class="st-pnav-btn ${activeTab === 'map' ? 'is-active' : ''}" data-tab="map">Atlas</button>
              </div>
              <span class="st-pillar-sched" data-subpillar-sched>${curPillar ? esc(curPillar.sched) : ''}</span>
            </nav>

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
              <div class="st-live-bar" data-live-bar ${(['pillars', 'scientist', 'finance', 'webip', 'marketing'].includes(activeTab)) ? 'hidden' : ''}>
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
              <div data-ops-telemetry></div>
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
              ${pillarBannerHtml('brief', `${approvals.length} packages staged`)}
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
              ${pillarBannerHtml('pipeline', `${opps.length} scored · ${sb.contacts_found_count || 0} contacts`)}
              <div data-pipe-rings></div>
              <div data-pipe-mandates style="margin-bottom:14px"></div>
              <section class="st-panel">
                <div class="st-panel-head">
                  <h3 class="st-panel-title">Live Opportunity Radar · Scored &amp; Proof-Matched</h3>
                  <span class="st-panel-meta">${(STATE.opportunities || []).length} tracked · ${(STATE.leads || []).length} active leads</span>
                </div>
                <div class="st-opp-controls">
                  <input class="st-wf-search" style="margin:0;flex:1;min-width:220px" data-opp-search type="search" value="${esc(oppSearchTerm)}" placeholder="Filter opportunities by org, source, domain, or title (e.g. CFD, RLVR, grant, fellowship)...">
                  ${liveApi ? '<button type="button" class="st-sm-btn is-primary" data-pipe-scan>Scan Live Free APIs Now</button>' : ''}
                </div>
                <div class="st-opp-table-wrap" data-pipe-opps></div>
              </section>
              <div class="st-physics-grid" data-pipe-physics style="margin-top:14px"></div>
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
        q('[data-st-mmeta]').textContent = liveApi ? 'Writes directly to local ops/ state' : 'Syncs two-way with Cloudflare Cloud Gateway & browser storage';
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
            gm.smtp_ready ? 'Gmail Direct Send Linked ✓ (smtp.gmail.com:465)' : 'Link Gmail SMTP for Direct Send From Console',
            `${issueBanner}
             <div class="wide" style="font-size:0.78rem;line-height:1.55;color:#d8d2c6;background:rgba(84,186,145,0.08);border:1px solid rgba(84,186,145,0.28);padding:10px 12px;border-radius:8px">
               <strong>1-minute setup (free &amp; 100% local in gitignored ops/secrets.json):</strong><br>
               1. Open <a class="st-link-inline" href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener noreferrer">Google App Passwords ↗</a> (sign in to <strong>${esc(gm.address || 'swapnilsingh.ph@gmail.com')}</strong> with 2-Step Verification ON).<br>
               2. Name it <code>Periastra OS</code>, click <strong>Create</strong>, and copy the 16-character password.<br>
               3. Paste it below and click <strong>Connect &amp; Verify Gmail</strong> to enable direct sending from the console.
             </div>
             <label class="wide">Gmail Address<input name="address" type="email" value="${esc(gm.address || 'swapnilsingh.ph@gmail.com')}" required></label>
             <label class="wide">16-Character Google App Password (spaces automatically removed)<input name="app_password" type="password" placeholder="${gm.smtp_ready ? '•••••••• (already linked — paste a new one to rotate)' : 'e.g. abcd efgh ijkl mnop'}" required></label>`,
            'Connect & Verify Gmail',
            async obj => {
              setToast('Testing live Gmail SMTP login (smtp.gmail.com:465)...');
              const r = await apiPost('/api/gmail-connect', obj);
              if (r && r.result && r.result.ok) {
                setToast(`Gmail linked & verified (${r.result.address}). Direct sending enabled.`);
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
              <span><strong>${esc(p.name)}</strong> ${p.configured ? '· <span style="color:#54ba91">configured</span>' : ''} · <a class="st-link-inline" href="${safeUrl(p.signup_url)}" target="_blank" rel="noopener noreferrer">Get Free Key ↗</a></span>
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
          `<label class="wide">Autonomous CEO Mission (calls live freelance, finance, RAG, physics, and SOW tools)
             <textarea name="mission" rows="4" placeholder="e.g. Inspect December earnings, find the highest-ROI open CFD/thermal mandate, read its live listing, match the closest workbench proof, and generate a 1-Page PoV SOW." required></textarea>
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
        const navBar = q('[data-st-tabs]');
        if (navBar) navBar.hidden = name === 'pillars';
        const fStrip = q('[data-st-filters]');
        if (fStrip) fStrip.hidden = name !== 'map';
        const lBar = q('[data-live-bar]');
        if (lBar) lBar.hidden = ['pillars', 'scientist', 'finance', 'webip', 'marketing'].includes(name);
        const schedEl = q('[data-subpillar-sched]');
        const meta = PILLAR_META[name] || null;
        if (schedEl) schedEl.textContent = meta ? meta.sched : '';
        if (name === 'pillars') renderPillarsDeck();
        if (name === 'scientist') renderScientistView();
        if (name === 'webip') renderWebIpView();
        if (name === 'marketing') renderMarketingView();
        if (name === 'brief') renderBriefView();
        if (name === 'pipeline') renderPipelineView();
        if (name === 'playbooks') renderPlaybooksView(q('[data-pb-search]').value);
        if (name === 'finance') renderFinanceView();
        if (name === 'map') {
          renderOpsTelemetry();
          renderArchitecture();
        }
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }

      const backDeckBtn = q('[data-back-deck]');
      if (backDeckBtn) backDeckBtn.onclick = () => switchTab('pillars');
      root.querySelectorAll('[data-tab]').forEach(btn => {
        btn.onclick = () => switchTab(btn.dataset.tab);
      });
      const jumpBriefBtn = q('[data-jump-brief]');
      if (jumpBriefBtn) jumpBriefBtn.onclick = () => switchTab('brief');
      const lockBtn = q('[data-st-lock]');
      if (lockBtn && onLock) lockBtn.onclick = onLock;

      function renderPillarsDeck() {
        const host = q('[data-pillars-root]');
        if (!host) return;
        const brandPosts = approvals.filter(a => a.table === 'brand_queue');
        const activeAgents = Number(sb.active_agents || 0);
        const totalAgents = Number(sb.total_agents || 48);
        const qPosts = Number(sb.posts_queued || brandPosts.length || 0);

        const CLOCK_SLOTS = [
          ['07:00 CET', 'Ephemeris · Brief', 'scientist'],
          ['07:17 CET', 'Aether · Research', 'webip'],
          ['08:15 CET', 'Aurum · Pulse', 'finance'],
          ['09:13 CET', 'Zenith · Wave 1', 'brief'],
          ['14:13 CET', 'Parallax · Wave 2', 'pipeline'],
          ['16:23 CET', 'Aether · R&D', 'webip'],
          ['19:13 CET', 'Zenith · Wave 3', 'brief'],
          ['21:30 CET', 'Aurum · Close', 'finance']
        ];

        host.innerHTML = `
          <section class="st-map-hero" aria-label="Periastra Architecture">
            <div class="st-map-hero-head">
              <div class="st-map-hero-title">
                <h3>Periastra Architecture</h3>
              </div>
              <div class="st-map-legend" data-map-filter-bar>
                <button type="button" class="st-map-pill is-active" data-map-filter="all">Overview</button>
                <button type="button" class="st-map-pill" data-map-filter="scientist">Ephemeris</button>
                <button type="button" class="st-map-pill" data-map-filter="finance">Aurum</button>
                <button type="button" class="st-map-pill" data-map-filter="webip">Aether</button>
                <button type="button" class="st-map-pill" data-map-filter="pipeline">Parallax</button>
                <button type="button" class="st-map-pill" data-map-filter="marketing">Pulsar</button>
                <button type="button" class="st-map-pill" data-map-filter="brief">Zenith</button>
                <button type="button" class="st-map-pill" data-map-filter="map">Atlas</button>
              </div>
            </div>
            <div class="st-map-canvas-wrap">
              <canvas class="st-map-canvas" data-pillar-map width="1400" height="710" role="img" aria-label="Periastra seven-pillar interactive architecture"></canvas>
            </div>
            <div class="st-map-readout" data-map-readout>
              <div class="st-map-readout-copy">
                <span class="st-map-readout-title" data-mr-title>Ephemeris</span>
                <span class="st-map-readout-kpi" data-mr-kpi>07:00 Morning Schedule · 19:00 Vanguard · Mon 06:00 Weekly</span>
              </div>
              <button type="button" class="st-map-readout-cta" data-mr-cta data-open-pillar="scientist">Enter Ephemeris →</button>
            </div>
          </section>

          <section class="st-exec-roster" aria-label="Executive Team">
            <article class="st-exec-anchor" role="button" tabindex="0" data-open-pillar="scientist">
              <div>
                <div class="st-exec-top">
                  <img class="st-exec-av" src="${esc(assetUrl('assets/avatars/ephemeris.jpg'))}" alt="Ephemeris">
                  <div style="min-width:0">
                    <div class="st-exec-name">00 · Ephemeris</div>
                    <div class="st-exec-role">Chief of Staff</div>
                  </div>
                </div>
                <p class="st-exec-desc">Daily 07:00 schedule, 19:00 Vanguard monograph, meetings &amp; weekly output report.</p>
              </div>
              <div class="st-exec-foot">
                <span>@swapnil_ephemeris_bot</span>
                <strong>07:00 · 19:00 CET →</strong>
              </div>
            </article>

            <div class="st-exec-six">
              ${[
                ['finance', '01 · Aurum', 'Chief Financial Officer', 'assets/avatars/aurum.jpg', '@swapnil_aurum_bot', 'Daily cash flow, payouts, expenses, tax reserve & 90-day forecast.', `$${cashUsd.toLocaleString()} cash`, 'accent-gold'],
                ['webip', '02 · Aether', 'Principal R&D Director', 'assets/avatars/aether.jpg', '@swapnil_aether_bot', `${wbSolvers} numerical solvers, daily R&D upgrades, arXiv briefs & IP ledger.`, `${wbSolvers} solvers`, 'accent-violet'],
                ['pipeline', '03 · Parallax', 'Head of Deal Intelligence', 'assets/avatars/parallax.jpg', '@swapnil_parallax_bot', '3-wave deep-tech contract radar, grants & high-fit mandate scoring.', `${opps.length} scored`, 'accent-cyan'],
                ['marketing', '04 · Pulsar', 'Director of Communications', 'assets/avatars/pulsar.jpg', '@swapnil_pulsar_bot', 'Technical dispatches, manuscripts, citations & scientific authority.', `${qPosts} staged`, 'accent-amber'],
                ['brief', '05 · Zenith', 'Client Desk Partner', 'assets/avatars/zenith.jpg', '@swapnil_zenith_bot', '1-page PoV briefs, verified decision-makers & Day-4/9 follow-ups.', `${approvals.length} packages`, 'accent-emerald'],
                ['map', '06 · Atlas', 'Chief Operating Officer', 'assets/avatars/atlas.jpg', '@periastra_swapnil_bot', '48-agent cloud fleet, model failover mesh & 24/7 telemetry.', `${activeAgents}/${totalAgents} units`, 'accent-platinum']
              ].map(([tabKey, name, role, av, handle, desc, stat, acc]) => `
                <article class="st-exec-card ${acc}" role="button" tabindex="0" data-open-pillar="${tabKey}">
                  <div>
                    <div class="st-exec-top">
                      <img class="st-exec-av" src="${esc(assetUrl(av))}" alt="${esc(name)}">
                      <div style="min-width:0">
                        <div class="st-exec-name">${esc(name)}</div>
                        <div class="st-exec-role">${esc(role)}</div>
                      </div>
                    </div>
                    <p class="st-exec-desc">${esc(desc)}</p>
                  </div>
                  <div class="st-exec-foot">
                    <span>${esc(handle)}</span>
                    <strong>${esc(stat)} →</strong>
                  </div>
                </article>
              `).join('')}
            </div>
          </section>

          <nav class="st-ribbon-clock" aria-label="Daily Schedule">
            ${CLOCK_SLOTS.map(([tm, nm, tb]) => `
              <div class="st-ribbon-slot" role="button" tabindex="0" data-open-pillar="${tb}">
                <span class="st-ribbon-t">${esc(tm)}</span>
                <span class="st-ribbon-n">${esc(nm)}</span>
              </div>
            `).join('')}
          </nav>
        `;

        host.querySelectorAll('[data-open-pillar]').forEach(el => {
          const go = () => switchTab(el.dataset.openPillar);
          el.onclick = go;
          el.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
        });

        // Radiant Additive-Bloom Seven-Pillar Observatory (Strict Box-Bounds Guaranteed)
        const mapCv = host.querySelector('[data-pillar-map]');
        if (!mapCv) return;
        if (pillarMapRafId) {
          cancelAnimationFrame(pillarMapRafId);
          pillarMapRafId = null;
        }

        const W = 1400, H = 710;
        const cx = W * 0.5, cy = H * 0.505;
        const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
        let expandedPillar = null;
        let hoverNode = null;
        let mapT = 0;
        let mouseNX = 0, mouseNY = 0, smoothMX = 0, smoothMY = 0;

        const cubicPt = (p0, p1, p2, p3, u) => {
          const m = 1 - u;
          return {
            x: m*m*m*p0.x + 3*m*m*u*p1.x + 3*m*u*u*p2.x + u*u*u*p3.x,
            y: m*m*m*p0.y + 3*m*m*u*p1.y + 3*m*u*u*p2.y + u*u*u*p3.y
          };
        };
        const makeCurve = (a, b, bend = 0.18) => {
          const dx = b.x - a.x, dy = b.y - a.y;
          const nx = -dy * bend, ny = dx * bend;
          return {
            p0: { x: a.x, y: a.y },
            p1: { x: a.x + dx * 0.33 + nx * 0.72, y: a.y + dy * 0.33 + ny * 0.72 },
            p2: { x: a.x + dx * 0.67 - nx * 0.36, y: a.y + dy * 0.67 - ny * 0.36 },
            p3: { x: b.x, y: b.y }
          };
        };

        const portraitImg = new Image();
        let portraitReady = false;
        portraitImg.onload = () => {
          portraitReady = true;
          if (reduced) drawPillarMap();
        };
        portraitImg.src = assetUrl('assets/portrait-about.webp');

        // Preload all 6 bespoke executive avatar photos for the surrounding Observatory medallions
        const HUB_AVATARS = {
          finance: 'assets/avatars/aurum.jpg',
          webip: 'assets/avatars/aether.jpg',
          pipeline: 'assets/avatars/parallax.jpg',
          marketing: 'assets/avatars/pulsar.jpg',
          brief: 'assets/avatars/zenith.jpg',
          map: 'assets/avatars/atlas.jpg'
        };
        const hubImgs = {};
        Object.entries(HUB_AVATARS).forEach(([k, src]) => {
          const im = new Image();
          im.onload = () => {
            hubImgs[k] = im;
            if (reduced) drawPillarMap();
          };
          im.src = assetUrl(src);
        });

        // Strict geometry: all hubs & sub-pillars mathematically bounded inside [170..1230] x [62..648]
        // so labels NEVER clip or leave the canvas box!
        const CORE = {
          id: 'scientist', tab: 'scientist', tier: 0, x: cx, y: cy, r: 66,
          label: 'Ephemeris',
          sub: 'Daily schedule & output',
          kpi: 'Daily schedule & output · 07:00 Brief · Weekly Timetable',
          cta: 'Enter Ephemeris →',
          sats: [
            ['Timetable', -108, -196],
            ['07:00 Brief', 108, -196],
            ['Productivity', -116, 206],
            ['Meetings', 116, 206]
          ],
          curAlpha: 1, curScale: 1, bloom: 0
        };

        const dpNow = (fin && fin.daily_pulse) || {};
        const HUB_SPECS = [
          {
            id: 'finance', tab: 'finance',
            label: 'Aurum',
            sub: 'Cash flow & capital',
            kpi: `$${cashUsd.toLocaleString()} realized · Today +$${Math.round(dpNow.today_delta_usd || 0).toLocaleString()} · $${base90Usd.toLocaleString()} 90d base`,
            cta: 'Enter Aurum →',
            x: cx - 320, y: cy - 178,
            sats: [
              ['Ledger', -154, -56],
              ['Cash Flow', -74, -104],
              ['Tax Reserve', -168, 22],
              ['Forecast', 68, -96]
            ]
          },
          {
            id: 'webip', tab: 'webip',
            label: 'Aether',
            sub: 'Solvers, research & IP',
            kpi: `${wbSolvers} float64 tools · 4 engines · Sprint board & IP ledger`,
            cta: 'Enter Aether →',
            x: cx + 320, y: cy - 178,
            sats: [
              ['Solvers', 154, -56],
              ['Kernels', 74, -104],
              ['Benchmarks', 168, 22],
              ['Patents', -68, -96]
            ]
          },
          {
            id: 'pipeline', tab: 'pipeline',
            label: 'Parallax',
            sub: 'Mandates & deal radar',
            kpi: `${opps.length} scored · ${sb.contacts_found_count || 0} direct contacts · 3-wave radar`,
            cta: 'Enter Parallax →',
            x: cx - 365, y: cy + 4,
            sats: [
              ['Contracts', -144, -52],
              ['Grants', -144, 52],
              ['Retainers', -58, 96],
              ['Advisory', -58, -94]
            ]
          },
          {
            id: 'marketing', tab: 'marketing',
            label: 'Pulsar',
            sub: 'Voice, essays & reach',
            kpi: `${qPosts} dispatches staged · Composer & citation tracker`,
            cta: 'Enter Pulsar →',
            x: cx + 365, y: cy + 4,
            sats: [
              ['Dispatches', 144, -52],
              ['Monographs', 144, 52],
              ['Citations', 58, 96],
              ['Press', 58, -94]
            ]
          },
          {
            id: 'brief', tab: 'brief',
            label: 'Zenith',
            sub: 'Client desk & closing',
            kpi: `${approvals.length} packages staged · Direct discovery · Day-4/9 follow-ups`,
            cta: 'Enter Zenith →',
            x: cx - 320, y: cy + 184,
            sats: [
              ['Dossiers', -154, 54],
              ['Outreach', -74, 96],
              ['Follow-Ups', 68, 90],
              ['Pipeline', -168, -22]
            ]
          },
          {
            id: 'map', tab: 'map',
            label: 'Atlas',
            sub: 'Cloud fleet & telemetry',
            kpi: `${activeAgents}/${totalAgents} units · 7 Telegram channels · 24/7 cloud`,
            cta: 'Enter Atlas →',
            x: cx + 320, y: cy + 184,
            sats: [
              ['Cloud Grid', 154, 54],
              ['Workflows', 74, 96],
              ['Model Mesh', -68, 90],
              ['Telemetry', 168, -22]
            ]
          }
        ];

        const nodes = [CORE];
        const primaryEdges = [];
        const satEdges = [];
        const hexArcs = [];
        const pulses = [];
        const byId = { scientist: CORE };

        CORE.sats.forEach(([sLabel, dx, dy], sIdx) => {
          const sat = {
            id: `scientist_${sIdx}`, tab: 'scientist', tier: 2, parent: 'scientist',
            tx: cx + dx, ty: cy + dy, x: cx, y: cy, r: 7.0,
            label: sLabel, kpi: CORE.kpi, cta: CORE.cta,
            curScale: 1, bloom: 0
          };
          nodes.push(sat);
          satEdges.push({ from: CORE, to: sat, parent: 'scientist', bend: sIdx % 2 === 0 ? 0.16 : -0.16 });
        });

        HUB_SPECS.forEach((hs, idx) => {
          const hub = { ...hs, tier: 1, r: 30, parent: 'scientist', curAlpha: 1, curScale: 1, bloom: 0 };
          nodes.push(hub);
          byId[hub.id] = hub;
          const edCore = {
            from: CORE, to: hub, pillar: hub.id,
            curve: makeCurve(CORE, hub, idx % 2 === 0 ? 0.16 : -0.16), curAlpha: 0.78
          };
          primaryEdges.push(edCore);
          pulses.push({ ref: edCore, u: (idx * 0.17) % 1, speed: 0.0046, size: 3.5 });
          pulses.push({ ref: edCore, u: (idx * 0.17 + 0.34) % 1, speed: 0.0046, size: 2.5 });
          pulses.push({ ref: edCore, u: (idx * 0.17 + 0.68) % 1, speed: 0.0046, size: 2.0 });

          hs.sats.forEach(([sLabel, dx, dy], sIdx) => {
            const tx = Math.max(150, Math.min(W - 150, hub.x + dx));
            const ty = Math.max(58, Math.min(H - 52, hub.y + dy));
            const sat = {
              id: `${hub.id}_${sIdx}`, tab: hub.tab, tier: 2, parent: hub.id,
              tx, ty, x: hub.x, y: hub.y, r: 7.0,
              label: sLabel, kpi: hub.kpi, cta: hub.cta,
              curScale: 1, bloom: 0
            };
            nodes.push(sat);
            satEdges.push({ from: hub, to: sat, parent: hub.id, bend: sIdx % 2 === 0 ? 0.18 : -0.18 });
          });
        });

        [
          ['finance', 'webip'],
          ['webip', 'marketing'],
          ['marketing', 'map'],
          ['map', 'brief'],
          ['brief', 'pipeline'],
          ['pipeline', 'finance']
        ].forEach(([aId, bId], i) => {
          const a = byId[aId], b = byId[bId];
          if (!a || !b) return;
          const arc = { a: aId, b: bId, curve: makeCurve(a, b, i % 2 === 0 ? 0.12 : -0.12), curAlpha: 0.22 };
          hexArcs.push(arc);
          pulses.push({ ref: arc, u: (i * 0.16) % 1, speed: 0.0028, size: 2.1 });
        });

        const stars = Array.from({ length: 195 }, (_, i) => {
          const ang = i * 2.3999632;
          const rad = 84 + Math.pow((i % 67) / 67, 0.72) * 630;
          const depth = 0.25 + (i % 3) * 0.4;
          return {
            x: cx + Math.cos(ang) * rad,
            y: cy + Math.sin(ang) * rad * 0.48,
            r: 0.55 + (i % 4) * 0.42,
            a: 0.14 + (i % 5) * 0.11,
            ph: i * 0.67,
            depth,
            warm: i % 4 !== 0
          };
        });

        const mrTitle = host.querySelector('[data-mr-title]');
        const mrKpi = host.querySelector('[data-mr-kpi]');
        const mrCta = host.querySelector('[data-mr-cta]');

        function updateReadout(node) {
          const target = node || (expandedPillar ? byId[expandedPillar] : CORE);
          if (!target) return;
          if (mrTitle) {
            mrTitle.textContent = target.tier === 2
              ? `${(byId[target.parent] || CORE).label} · ${target.label}`
              : target.label;
          }
          if (mrKpi) mrKpi.textContent = target.kpi;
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
          const x = ((evt.clientX - rect.left) / rect.width) * W;
          const y = ((evt.clientY - rect.top) / rect.height) * H;
          mouseNX = (x - cx) / (W * 0.5);
          mouseNY = (y - cy) / (H * 0.5);
          return { x, y };
        }

        function hitTest(pt) {
          let best = null, bestD = 9999;
          for (const n of nodes) {
            if (n.tier === 2 && n.bloom < 0.35) continue;
            const hitR = n.tier === 0 ? n.r + 16 : (n.tier === 1 ? n.r + 26 : n.r + 18);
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
          mouseNX = 0;
          mouseNY = 0;
          updateReadout(expandedPillar ? byId[expandedPillar] : CORE);
        });
        mapCv.addEventListener('click', evt => {
          const best = hitTest(getMouseWorld(evt));
          if (!best) {
            setExpanded('all');
            return;
          }
          if (best.tier === 2 || expandedPillar === best.id) {
            switchTab(best.tab);
          } else {
            setExpanded(best.id);
          }
        });

        function drawPillarMap() {
          if (!document.body.contains(mapCv) || activeTab !== 'pillars') {
            pillarMapRafId = null;
            return;
          }
          if (!reduced) mapT += 0.016;
          smoothMX += (mouseNX - smoothMX) * 0.06;
          smoothMY += (mouseNY - smoothMY) * 0.06;

          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          if (mapCv.width !== W * dpr || mapCv.height !== H * dpr) {
            mapCv.width = W * dpr;
            mapCv.height = H * dpr;
          }
          const ctx = mapCv.getContext('2d');
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

          const bg = ctx.createRadialGradient(
            cx + smoothMX * 22, cy + smoothMY * 14, 16,
            cx, cy, W * 0.56
          );
          bg.addColorStop(0, '#562a08');
          bg.addColorStop(0.16, '#331806');
          bg.addColorStop(0.36, '#170d07');
          bg.addColorStop(0.68, '#080606');
          bg.addColorStop(1, '#020203');
          ctx.fillStyle = bg;
          ctx.fillRect(0, 0, W, H);

          // Incandescent solar-corona & 6 local pillar star-nebulae (additive light)
          const breath = 1 + Math.sin(mapT * 1.15) * 0.065;
          ctx.save();
          ctx.globalCompositeOperation = 'lighter';
          const corona = ctx.createRadialGradient(cx, cy, 24, cx, cy, 390 * breath);
          corona.addColorStop(0, 'rgba(255, 224, 146, 0.36)');
          corona.addColorStop(0.28, 'rgba(244, 162, 52, 0.18)');
          corona.addColorStop(0.62, 'rgba(196, 102, 24, 0.06)');
          corona.addColorStop(1, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = corona;
          ctx.fillRect(0, 0, W, H);

          // Sweeping Gargantua-style luminous Keplerian accretion arcs
          for (let k = 0; k < 4; k++) {
            const ang0 = mapT * (k % 2 === 0 ? 0.18 : -0.13) + k * 1.57;
            const span = 1.15 + (k % 2) * 0.45;
            const rx = 128 + k * 54;
            const ry = 76 + k * 32;
            ctx.strokeStyle = k < 2 ? 'rgba(255, 218, 128, 0.24)' : 'rgba(244, 174, 62, 0.12)';
            ctx.lineWidth = k === 0 ? 2.1 : 1.25;
            ctx.beginPath();
            ctx.ellipse(cx, cy, rx, ry, (k - 1.5) * 0.08, ang0, ang0 + span);
            ctx.stroke();
          }

          // Local golden star-nebula behind each of the 6 pillar systems
          HUB_SPECS.forEach(hs => {
            const neb = ctx.createRadialGradient(hs.x, hs.y, 4, hs.x, hs.y, 145);
            neb.addColorStop(0, 'rgba(255, 206, 102, 0.16)');
            neb.addColorStop(0.5, 'rgba(232, 138, 36, 0.06)');
            neb.addColorStop(1, 'rgba(0, 0, 0, 0)');
            ctx.fillStyle = neb;
            ctx.beginPath();
            ctx.arc(hs.x, hs.y, 145, 0, Math.PI * 2);
            ctx.fill();
          });
          ctx.restore();

          [0.24, 0.48, 0.72, 0.92].forEach((f, idx) => {
            ctx.strokeStyle = idx === 2 ? 'rgba(255, 212, 120, 0.18)' : 'rgba(244, 190, 87, 0.07)';
            ctx.lineWidth = idx === 2 ? 1.15 : 0.85;
            ctx.beginPath();
            ctx.ellipse(cx, cy, W * 0.44 * f, H * 0.45 * f, 0, 0, Math.PI * 2);
            ctx.stroke();
          });
          ctx.strokeStyle = 'rgba(244, 190, 87, 0.055)';
          ctx.lineWidth = 0.8;
          ctx.beginPath();
          ctx.moveTo(cx - W * 0.42, cy);
          ctx.lineTo(cx + W * 0.42, cy);
          ctx.moveTo(cx, cy - H * 0.42);
          ctx.lineTo(cx, cy + H * 0.42);
          ctx.stroke();

          for (let deg = 0; deg < 360; deg += 5) {
            const a = (deg * Math.PI) / 180;
            const rx0 = W * 0.44 * 0.92, ry0 = H * 0.45 * 0.92;
            const len = deg % 45 === 0 ? 11 : (deg % 15 === 0 ? 6 : 3);
            ctx.strokeStyle = deg % 45 === 0 ? 'rgba(255, 224, 140, 0.44)' : 'rgba(244, 190, 87, 0.14)';
            ctx.lineWidth = deg % 45 === 0 ? 1.3 : 0.7;
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(a) * rx0, cy + Math.sin(a) * ry0);
            ctx.lineTo(cx + Math.cos(a) * (rx0 + len), cy + Math.sin(a) * (ry0 + len));
            ctx.stroke();
          }

          // Parallax starfield with JWST-style 4-point diffraction flares on brightest stars
          stars.forEach((s, idx) => {
            const tw = s.a * (0.62 + 0.38 * Math.sin(mapT * 1.35 + s.ph));
            const px = s.x + smoothMX * 14 * s.depth;
            const py = s.y + smoothMY * 10 * s.depth;
            ctx.fillStyle = s.warm
              ? `rgba(255, 220, 138, ${Math.min(1, tw * 1.35).toFixed(3)})`
              : `rgba(255, 250, 236, ${Math.min(1, tw * 1.4).toFixed(3)})`;
            ctx.beginPath();
            ctx.arc(px, py, s.r, 0, Math.PI * 2);
            ctx.fill();
            if (idx % 17 === 0 && s.r > 1.2) {
              const fl = 6.5 * tw;
              ctx.strokeStyle = `rgba(255, 240, 196, ${(tw * 0.8).toFixed(3)})`;
              ctx.lineWidth = 0.7;
              ctx.beginPath();
              ctx.moveTo(px - fl, py); ctx.lineTo(px + fl, py);
              ctx.moveTo(px, py - fl); ctx.lineTo(px, py + fl);
              ctx.stroke();
            }
          });

          const focusId = expandedPillar || (hoverNode ? (hoverNode.tier === 2 ? hoverNode.parent : hoverNode.id) : null);
          const easeA = reduced ? 1 : 0.13;

          ctx.save();
          ctx.globalCompositeOperation = 'lighter';

          hexArcs.forEach(arc => {
            const match = !focusId || arc.a === focusId || arc.b === focusId;
            const tgt = focusId ? (match ? 0.38 : 0.04) : 0.19;
            arc.curAlpha += (tgt - arc.curAlpha) * easeA;
            ctx.strokeStyle = `rgba(244, 178, 72, ${arc.curAlpha.toFixed(3)})`;
            ctx.lineWidth = match && focusId ? 1.4 : 0.9;
            ctx.beginPath();
            ctx.moveTo(arc.curve.p0.x, arc.curve.p0.y);
            ctx.bezierCurveTo(arc.curve.p1.x, arc.curve.p1.y, arc.curve.p2.x, arc.curve.p2.y, arc.curve.p3.x, arc.curve.p3.y);
            ctx.stroke();
          });

          primaryEdges.forEach(ed => {
            const match = !focusId || ed.pillar === focusId;
            const tgt = focusId ? (match ? 0.98 : 0.09) : 0.72;
            ed.curAlpha += (tgt - ed.curAlpha) * easeA;
            const lw = match && focusId ? 2.9 : 2.1;

            ctx.strokeStyle = `rgba(244, 176, 66, ${(ed.curAlpha * 0.22).toFixed(3)})`;
            ctx.lineWidth = lw * 5.2;
            ctx.beginPath();
            ctx.moveTo(ed.curve.p0.x, ed.curve.p0.y);
            ctx.bezierCurveTo(ed.curve.p1.x, ed.curve.p1.y, ed.curve.p2.x, ed.curve.p2.y, ed.curve.p3.x, ed.curve.p3.y);
            ctx.stroke();

            ctx.strokeStyle = `rgba(255, 206, 108, ${(ed.curAlpha * 0.48).toFixed(3)})`;
            ctx.lineWidth = lw * 2.1;
            ctx.stroke();

            ctx.strokeStyle = `rgba(255, 244, 214, ${(ed.curAlpha * 0.92).toFixed(3)})`;
            ctx.lineWidth = lw * 0.65;
            ctx.stroke();
          });

          if (!reduced) {
            pulses.forEach(p => {
              p.u = (p.u + p.speed) % 1;
              const refA = p.ref.curAlpha;
              if (refA < 0.14) return;
              const fade = Math.sin(p.u * Math.PI);
              const intensity = Math.min(1, refA * 1.55) * fade;
              if (intensity < 0.05) return;
              // 5-step tapered comet wake trailing behind each glowing pulse
              for (let k = 4; k >= 1; k--) {
                const tu = p.u - k * 0.015;
                if (tu <= 0) continue;
                const tpt = cubicPt(p.ref.curve.p0, p.ref.curve.p1, p.ref.curve.p2, p.ref.curve.p3, tu);
                const tr = p.size * (3.6 - k * 0.55);
                const ta = intensity * (0.48 - k * 0.09);
                ctx.fillStyle = `rgba(255, 198, 96, ${Math.max(0, ta).toFixed(3)})`;
                ctx.beginPath();
                ctx.arc(tpt.x, tpt.y, Math.max(0.8, tr), 0, Math.PI * 2);
                ctx.fill();
              }
              const pt = cubicPt(p.ref.curve.p0, p.ref.curve.p1, p.ref.curve.p2, p.ref.curve.p3, p.u);
              const rad = p.size * 5.8;
              const g = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, rad);
              g.addColorStop(0, `rgba(255, 254, 246, ${Math.min(1, 1.05 * intensity).toFixed(3)})`);
              g.addColorStop(0.28, `rgba(255, 214, 118, ${(0.76 * intensity).toFixed(3)})`);
              g.addColorStop(0.65, `rgba(238, 146, 40, ${(0.28 * intensity).toFixed(3)})`);
              g.addColorStop(1, 'rgba(238, 146, 40, 0)');
              ctx.fillStyle = g;
              ctx.beginPath();
              ctx.arc(pt.x, pt.y, rad, 0, Math.PI * 2);
              ctx.fill();
            });
          }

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
            const e = 1 - Math.pow(1 - n.bloom, 3);
            n.x = parent.x + (n.tx - parent.x) * e;
            n.y = parent.y + (n.ty - parent.y) * e;
          });

          satEdges.forEach(se => {
            const b = se.to.bloom;
            if (b < 0.02) return;
            const curve = makeCurve(se.from, se.to, se.bend);
            ctx.strokeStyle = `rgba(244, 182, 72, ${(b * 0.28).toFixed(3)})`;
            ctx.lineWidth = 6.5;
            ctx.beginPath();
            ctx.moveTo(curve.p0.x, curve.p0.y);
            ctx.bezierCurveTo(curve.p1.x, curve.p1.y, curve.p2.x, curve.p2.y, curve.p3.x, curve.p3.y);
            ctx.stroke();

            ctx.strokeStyle = `rgba(255, 240, 200, ${(b * 0.92).toFixed(3)})`;
            ctx.lineWidth = 1.45;
            ctx.stroke();

            if (!reduced && b > 0.4) {
              const u = (mapT * 0.42 + (se.bend > 0 ? 0.12 : 0.62)) % 1;
              const pt = cubicPt(curve.p0, curve.p1, curve.p2, curve.p3, u);
              const fade = Math.sin(u * Math.PI) * b;
              const g = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, 12);
              g.addColorStop(0, `rgba(255, 252, 240, ${(0.95 * fade).toFixed(3)})`);
              g.addColorStop(0.45, `rgba(255, 202, 102, ${(0.55 * fade).toFixed(3)})`);
              g.addColorStop(1, 'rgba(244, 182, 72, 0)');
              ctx.fillStyle = g;
              ctx.beginPath();
              ctx.arc(pt.x, pt.y, 12, 0, Math.PI * 2);
              ctx.fill();
            }
          });
          ctx.restore();

          // Sub-Pillar Nodes & Strictly Box-Clamped Labels
          nodes.filter(n => n.tier === 2 && n.bloom > 0.02).forEach(n => {
            const b = n.bloom;
            const isHov = hoverNode && hoverNode.id === n.id;
            n.curScale += ((isHov ? 1.4 : 1) - n.curScale) * easeA;
            const rad = n.r * n.curScale * (0.4 + 0.6 * b);

            ctx.save();
            ctx.globalCompositeOperation = 'lighter';
            const aura = ctx.createRadialGradient(n.x, n.y, 1, n.x, n.y, rad * 3.8);
            aura.addColorStop(0, `rgba(255, 244, 210, ${(0.75 * b).toFixed(3)})`);
            aura.addColorStop(0.45, `rgba(244, 186, 78, ${(0.35 * b).toFixed(3)})`);
            aura.addColorStop(1, 'rgba(244, 186, 78, 0)');
            ctx.fillStyle = aura;
            ctx.beginPath();
            ctx.arc(n.x, n.y, rad * 3.8, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();

            ctx.fillStyle = isHov ? '#fffdf5' : `rgba(255, 224, 148, ${b.toFixed(3)})`;
            ctx.beginPath();
            ctx.arc(n.x, n.y, rad, 0, Math.PI * 2);
            ctx.fill();

            ctx.font = '500 12.5px "Fira Sans", system-ui, sans-serif';
            const tw = ctx.measureText(n.label).width;
            const parentHub = byId[n.parent] || CORE;
            let align = n.tx < parentHub.x ? 'right' : 'left';
            let lx = n.x + (align === 'right' ? -(rad + 10) : (rad + 10));
            // Strict mathematical clamping so NO label ever leaves [22, W - 22]
            if (align === 'right' && lx - tw < 22) {
              align = 'left';
              lx = n.x + rad + 10;
            } else if (align === 'left' && lx + tw > W - 22) {
              align = 'right';
              lx = n.x - rad - 10;
            }
            ctx.textAlign = align;
            ctx.textBaseline = 'middle';
            ctx.fillStyle = `rgba(255, 248, 228, ${(b * 0.98).toFixed(3)})`;
            ctx.fillText(n.label, lx, Math.max(24, Math.min(H - 22, n.y)));
          });

          // Six Sculptural Golden Pillar Hubs
          nodes.filter(n => n.tier === 1).forEach((n, idx) => {
            const isExp = expandedPillar === n.id;
            const isHov = hoverNode && hoverNode.id === n.id;
            const match = !focusId || n.id === focusId;
            n.curAlpha += ((match ? 1 : 0.2) - n.curAlpha) * easeA;
            n.curScale += ((isExp ? 1.24 : (isHov ? 1.18 : 1)) - n.curScale) * easeA;
            const rad = n.r * n.curScale;

            ctx.save();
            ctx.globalCompositeOperation = 'lighter';
            const auraR = rad * (isExp ? 4.4 : 3.4);
            const aura = ctx.createRadialGradient(n.x, n.y, 4, n.x, n.y, auraR);
            aura.addColorStop(0, `rgba(255, 236, 184, ${(0.68 * n.curAlpha).toFixed(3)})`);
            aura.addColorStop(0.38, `rgba(244, 178, 66, ${(0.28 * n.curAlpha).toFixed(3)})`);
            aura.addColorStop(0.75, `rgba(210, 120, 32, ${(0.08 * n.curAlpha).toFixed(3)})`);
            aura.addColorStop(1, 'rgba(210, 120, 32, 0)');
            ctx.fillStyle = aura;
            ctx.beginPath();
            ctx.arc(n.x, n.y, auraR, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();

            ctx.save();
            ctx.translate(n.x, n.y);
            ctx.rotate(mapT * (idx % 2 === 0 ? 0.22 : -0.22) + idx);
            ctx.strokeStyle = `rgba(255, 214, 128, ${(n.curAlpha * (isExp ? 0.72 : 0.32)).toFixed(3)})`;
            ctx.lineWidth = isExp ? 1.35 : 0.9;
            ctx.setLineDash([8, 7]);
            ctx.beginPath();
            ctx.arc(0, 0, rad + 7, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();

            ctx.fillStyle = '#070607';
            ctx.beginPath();
            ctx.arc(n.x, n.y, rad, 0, Math.PI * 2);
            ctx.fill();

            // Embed bespoke sculptural executive avatar inside each of the 6 surrounding medallions
            const hImg = hubImgs[n.id];
            if (hImg) {
              ctx.save();
              ctx.globalAlpha = Math.max(0.28, n.curAlpha);
              ctx.beginPath();
              ctx.arc(n.x, n.y, Math.max(2, rad - 1.5), 0, Math.PI * 2);
              ctx.closePath();
              ctx.clip();
              ctx.drawImage(hImg, n.x - rad, n.y - rad, rad * 2, rad * 2);
              ctx.restore();
            } else {
              const nuc = ctx.createRadialGradient(n.x, n.y, 0.5, n.x, n.y, rad * 0.55);
              nuc.addColorStop(0, `rgba(255, 252, 240, ${n.curAlpha.toFixed(3)})`);
              nuc.addColorStop(0.55, `rgba(255, 204, 104, ${(0.88 * n.curAlpha).toFixed(3)})`);
              nuc.addColorStop(1, 'rgba(244, 182, 72, 0)');
              ctx.fillStyle = nuc;
              ctx.beginPath();
              ctx.arc(n.x, n.y, rad * 0.55, 0, Math.PI * 2);
              ctx.fill();
            }

            ctx.strokeStyle = isExp || isHov
              ? `rgba(255, 248, 224, ${n.curAlpha.toFixed(3)})`
              : `rgba(255, 206, 108, ${n.curAlpha.toFixed(3)})`;
            ctx.lineWidth = isExp || isHov ? 2.6 : 1.9;
            ctx.beginPath();
            ctx.arc(n.x, n.y, rad, 0, Math.PI * 2);
            ctx.stroke();

            // Subtle 4-point optical diffraction flare on active/hovered pillar hub
            if (isExp || isHov) {
              ctx.save();
              ctx.globalCompositeOperation = 'lighter';
              const sp = rad * 2.55;
              const sg = ctx.createLinearGradient(n.x - sp, n.y, n.x + sp, n.y);
              sg.addColorStop(0, 'rgba(255, 246, 214, 0)');
              sg.addColorStop(0.5, 'rgba(255, 246, 214, 0.72)');
              sg.addColorStop(1, 'rgba(255, 246, 214, 0)');
              ctx.strokeStyle = sg;
              ctx.lineWidth = 1.2;
              ctx.beginPath();
              ctx.moveTo(n.x - sp, n.y); ctx.lineTo(n.x + sp, n.y);
              ctx.stroke();
              const sgv = ctx.createLinearGradient(n.x, n.y - sp, n.x, n.y + sp);
              sgv.addColorStop(0, 'rgba(255, 246, 214, 0)');
              sgv.addColorStop(0.5, 'rgba(255, 246, 214, 0.72)');
              sgv.addColorStop(1, 'rgba(255, 246, 214, 0)');
              ctx.strokeStyle = sgv;
              ctx.beginPath();
              ctx.moveTo(n.x, n.y - sp); ctx.lineTo(n.x, n.y + sp);
              ctx.stroke();
              ctx.restore();
            }

            const ly = n.y > cy + 40 ? n.y - rad - 36 : n.y + rad + 25;
            ctx.font = '400 17.5px "LM Roman", "Crimson Pro", Georgia, serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillStyle = isExp || isHov
              ? `rgba(255, 250, 232, ${n.curAlpha.toFixed(3)})`
              : `rgba(245, 242, 236, ${(n.curAlpha * 0.96).toFixed(3)})`;
            ctx.fillText(n.label, n.x, ly);
            if (n.sub) {
              ctx.font = '400 10.5px "Fira Sans", system-ui, sans-serif';
              ctx.fillStyle = isExp || isHov
                ? `rgba(255, 224, 152, ${(n.curAlpha * 0.9).toFixed(3)})`
                : `rgba(222, 206, 178, ${(n.curAlpha * 0.64).toFixed(3)})`;
              ctx.fillText(n.sub, n.x, ly + 16);
            }
          });

          // Center Medallion: The Scientist
          const coreExp = expandedPillar === 'scientist';
          const coreHov = hoverNode && hoverNode.tier === 0;
          const cr = CORE.r * (coreExp || coreHov ? 1.05 : 1);

          ctx.save();
          ctx.globalCompositeOperation = 'lighter';
          const coreAura = ctx.createRadialGradient(cx, cy, cr * 0.6, cx, cy, cr * 2.55);
          coreAura.addColorStop(0, 'rgba(255, 236, 182, 0.55)');
          coreAura.addColorStop(0.38, 'rgba(244, 174, 58, 0.24)');
          coreAura.addColorStop(0.72, 'rgba(196, 106, 26, 0.08)');
          coreAura.addColorStop(1, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = coreAura;
          ctx.beginPath();
          ctx.arc(cx, cy, cr * 2.55, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();

          ctx.save();
          ctx.translate(cx, cy);
          ctx.rotate(mapT * 0.14);
          ctx.strokeStyle = 'rgba(255, 214, 128, 0.62)';
          ctx.lineWidth = 1.4;
          ctx.setLineDash([20, 12]);
          ctx.beginPath();
          ctx.arc(0, 0, cr + 10, 0, Math.PI * 2);
          ctx.stroke();

          ctx.rotate(-mapT * 0.26);
          ctx.strokeStyle = 'rgba(255, 234, 178, 0.34)';
          ctx.lineWidth = 1.0;
          ctx.setLineDash([4, 10]);
          ctx.beginPath();
          ctx.arc(0, 0, cr + 19, 0, Math.PI * 2);
          ctx.stroke();

          ctx.rotate(mapT * 0.18);
          ctx.setLineDash([]);
          ctx.strokeStyle = 'rgba(244, 190, 87, 0.18)';
          ctx.lineWidth = 0.8;
          ctx.beginPath();
          ctx.arc(0, 0, cr + 28, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();

          ctx.save();
          ctx.beginPath();
          ctx.arc(cx, cy, cr, 0, Math.PI * 2);
          ctx.closePath();
          ctx.clip();
          const matGrad = ctx.createRadialGradient(cx, cy - 14, 6, cx, cy, cr);
          matGrad.addColorStop(0, '#523618');
          matGrad.addColorStop(0.48, '#22160c');
          matGrad.addColorStop(1, '#080605');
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

          ctx.strokeStyle = coreExp || coreHov ? '#fff8e2' : '#ffcb6b';
          ctx.lineWidth = coreExp || coreHov ? 2.8 : 2.2;
          ctx.beginPath();
          ctx.arc(cx, cy, cr, 0, Math.PI * 2);
          ctx.stroke();

          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.font = '400 18.5px "LM Roman", "Crimson Pro", Georgia, serif';
          ctx.fillStyle = '#fff6df';
          ctx.fillText('Ephemeris', cx, cy + cr + 34);
          ctx.font = '400 11px "Fira Sans", system-ui, sans-serif';
          ctx.fillStyle = 'rgba(255, 224, 152, 0.74)';
          ctx.fillText('Daily schedule & output', cx, cy + cr + 51);

          if (!reduced) {
            pillarMapRafId = requestAnimationFrame(drawPillarMap);
          }
        }
        drawPillarMap();
      }

      function loadLocalStore(key, fallback) {
        try {
          const raw = localStorage.getItem(key);
          if (raw) return JSON.parse(raw);
        } catch {}
        return JSON.parse(JSON.stringify(fallback));
      }
      function saveLocalStore(key, val) {
        try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
      }

      function romeNowParts(offsetDays = 0) {
        const ref = new Date(Date.now() + offsetDays * 86400000);
        try {
          const fmt = new Intl.DateTimeFormat('en-CA', {
            timeZone: 'Europe/Rome',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            hourCycle: 'h23',
            weekday: 'short'
          });
          const parts = {};
          fmt.formatToParts(ref).forEach(p => { parts[p.type] = p.value; });
          const year = Number(parts.year || ref.getUTCFullYear());
          const month = Number(parts.month || (ref.getUTCMonth() + 1));
          const day = Number(parts.day || ref.getUTCDate());
          const wdShort = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
          const wd = String(parts.weekday || 'Mon').slice(0, 3);
          const dow = Math.max(0, wdShort.indexOf(wd));
          return {
            iso: `${parts.year}-${parts.month}-${parts.day}`,
            year,
            month,
            day,
            hour: Number(parts.hour || 0),
            weekday: wd,
            dow
          };
        } catch {
          const y = ref.getUTCFullYear();
          const m = ref.getUTCMonth() + 1;
          const d = ref.getUTCDate();
          const wdShort = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
          return {
            iso: `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`,
            year: y,
            month: m,
            day: d,
            hour: ref.getUTCHours(),
            weekday: wdShort[ref.getUTCDay()],
            dow: ref.getUTCDay()
          };
        }
      }

      function localDateIso(offsetDays = 0) {
        return romeNowParts(offsetDays).iso;
      }

      let selectedTimetableDay = romeNowParts(0).weekday;

      let selectedVanguardTab = 'basics';
      let selectedVanguardDomain = '';
      let selectedDeskTab = 'outputs';
      let lastRenderedDayIso = '';
      let cloudSyncLastFetchedAt = 0;
      let cloudSyncLastOkAt = 0;
      let cloudSyncTimer = null;
      let cloudSyncStatus = '';
      let midnightWatcherId = null;
      let liveSyncPollId = null;
      let liveSyncHooksBound = false;
      const CLOUD_FRESH_TTL_MS = 3000;

      const DEFAULT_WORKER_URL = 'https://periastra-exact-cron.periastra-swapnil.workers.dev';
      const cloudPillarFetched = {};
      const cloudPillarTimers = {};
      const pillarWriteSeq = {};
      const pillarLatestPayload = {};
      const pillarSyncInFlight = {};
      const pillarPendingSync = {};
      let ephemerisWriteSeq = 0;
      let ephemerisLatestPayload = null;
      let ephemerisLatestMeta = null;
      let ephemerisSyncInFlight = false;
      let ephemerisPendingSync = false;
      let cloudSummaryState = null;
      let cloudSummaryFetched = false;

      function formatSyncTime(ms) {
        if (!ms) return '';
        try {
          return new Date(ms).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
        } catch {
          return '';
        }
      }

      function syncBadgeLabel(hasCfg) {
        if (!hasCfg && !liveApi) return 'Connect Sync';
        if (cloudSyncStatus === 'Syncing...' || cloudSyncStatus === 'Saving...') return cloudSyncStatus;
        if (cloudSyncStatus && (cloudSyncStatus.startsWith('Sync err') || cloudSyncStatus.startsWith('Offline'))) return cloudSyncStatus;
        if (cloudSyncStatus === 'Cloud live' || cloudSyncLastOkAt) {
          const t = formatSyncTime(cloudSyncLastOkAt);
          return t ? `Cloud Live · ${t} ✓` : 'Cloud Live ✓';
        }
        return liveApi ? 'Cloud Bridge Ready' : 'Cloud Ready';
      }

      function refreshSyncBadges() {
        const hasCfg = Boolean(getCloudSyncCfg());
        const lbl = syncBadgeLabel(hasCfg);
        root.querySelectorAll('[data-cloud-sync-btn]').forEach(b => { b.textContent = lbl; });
      }

      function tryRecoverCloudToken(status) {
        if (status !== 401) return false;
        const stored = loadLocalStore('periastra_cloud_sync_v1', null);
        if (STATE.cloud_sync && STATE.cloud_sync.url && STATE.cloud_sync.token) {
          if (!stored || stored.token !== STATE.cloud_sync.token || stored.url !== STATE.cloud_sync.url) {
            saveLocalStore('periastra_cloud_sync_v1', { url: STATE.cloud_sync.url, token: STATE.cloud_sync.token });
            return true;
          }
        }
        return false;
      }

      function mergeByIdClient(existingList, incomingList, deletedSet, keyFn, cap) {
        const map = new Map();
        const order = [];
        const add = (it, isInc) => {
          if (!it || typeof it !== 'object') return;
          const id = String(it.id || keyFn(it));
          if (!id || deletedSet.has(id)) return;
          if (!map.has(id)) {
            map.set(id, it);
            order.push(id);
            return;
          }
          const prev = map.get(id);
          const prevTs = Number(prev._updated_at || 0);
          const curTs = Number(it._updated_at || 0);
          if ((isInc && curTs >= prevTs) || (!isInc && curTs > prevTs)) {
            map.set(id, { ...prev, ...it });
          }
        };
        for (const it of existingList || []) add(it, false);
        for (const it of incomingList || []) add(it, true);
        return order.map(id => map.get(id)).slice(-cap);
      }

      function mergePlannerClient(existingRaw, incomingRaw) {
        const ex = existingRaw && typeof existingRaw === 'object' ? existingRaw : {};
        const inc = incomingRaw && typeof incomingRaw === 'object' ? incomingRaw : {};
        const deletedSet = new Set([
          ...((Array.isArray(ex.deleted_ids) ? ex.deleted_ids : []).map(String)),
          ...((Array.isArray(inc.deleted_ids) ? inc.deleted_ids : []).map(String))
        ]);
        const exTok = ex.token_completions && typeof ex.token_completions === 'object' ? ex.token_completions : {};
        const incTok = inc.token_completions && typeof inc.token_completions === 'object' ? inc.token_completions : {};
        const exTsAll = ex.track_updated_at && typeof ex.track_updated_at === 'object' ? ex.track_updated_at : {};
        const incTsAll = inc.track_updated_at && typeof inc.track_updated_at === 'object' ? inc.track_updated_at : {};
        const allDays = Array.from(new Set([...Object.keys(exTok), ...Object.keys(incTok)])).filter(k => /^\d{4}-\d{2}-\d{2}$/.test(k)).sort().slice(-45);
        const mergedTok = {};
        const mergedTs = {};
        for (const dayKey of allDays) {
          const exDay = exTok[dayKey] && typeof exTok[dayKey] === 'object' ? exTok[dayKey] : {};
          const incDay = incTok[dayKey] && typeof incTok[dayKey] === 'object' ? incTok[dayKey] : {};
          const exTsDay = exTsAll[dayKey] && typeof exTsAll[dayKey] === 'object' ? exTsAll[dayKey] : {};
          const incTsDay = incTsAll[dayKey] && typeof incTsAll[dayKey] === 'object' ? incTsAll[dayKey] : {};
          const outDay = {};
          const outTsDay = {};
          for (const tid of new Set([...Object.keys(exDay), ...Object.keys(incDay)])) {
            const hasEx = Object.prototype.hasOwnProperty.call(exDay, tid);
            const hasInc = Object.prototype.hasOwnProperty.call(incDay, tid);
            const exVal = Math.round(Math.max(0, Math.min(18, Number(exDay[tid] || 0))) * 10) / 10;
            const incVal = Math.round(Math.max(0, Math.min(18, Number(incDay[tid] || 0))) * 10) / 10;
            const exTs = Number(exTsDay[tid] || 0);
            const incTs = Number(incTsDay[tid] || 0);
            if (hasInc && incTs > 0 && incTs >= exTs) {
              outDay[tid] = incVal;
              outTsDay[tid] = incTs;
            } else if (hasEx && exTs > incTs) {
              outDay[tid] = exVal;
              outTsDay[tid] = exTs;
            } else if (hasInc && !hasEx) {
              outDay[tid] = incVal;
              if (incTs > 0) outTsDay[tid] = incTs;
            } else if (hasEx && !hasInc) {
              outDay[tid] = exVal;
              if (exTs > 0) outTsDay[tid] = exTs;
            } else {
              outDay[tid] = Math.max(exVal, incVal);
              const mx = Math.max(exTs, incTs);
              if (mx > 0) outTsDay[tid] = mx;
            }
          }
          if (Object.keys(outDay).length) mergedTok[dayKey] = outDay;
          if (Object.keys(outTsDay).length) mergedTs[dayKey] = outTsDay;
        }
        return {
          ...ex,
          ...inc,
          token_completions: mergedTok,
          track_updated_at: mergedTs,
          deleted_ids: Array.from(deletedSet).slice(-150),
          productivity_log: mergeByIdClient(ex.productivity_log, inc.productivity_log, deletedSet, it => `${it.date || ''}|${it.hours || 0}|${String(it.output || '').trim()}`, 120),
          meetings: mergeByIdClient(ex.meetings, inc.meetings, deletedSet, it => `${it.date || ''}|${it.time || ''}|${String(it.title || '').trim()}`, 80),
          priorities: mergeByIdClient(ex.priorities, inc.priorities, deletedSet, it => `${it.track || ''}|${it.due || ''}|${String(it.title || '').trim()}`, 40),
          focus_notes: { ...(ex.focus_notes || {}), ...(inc.focus_notes || {}) },
          notes: inc.notes || ex.notes || ''
        };
      }

      function isPillarDirty(pKey) {
        return Boolean(loadLocalStore(`periastra_dirty_${pKey}`, false));
      }
      function setPillarDirty(pKey, flag) {
        saveLocalStore(`periastra_dirty_${pKey}`, Boolean(flag));
      }

      function getCloudSyncCfg() {
        const stored = loadLocalStore('periastra_cloud_sync_v1', null);
        if (stored && stored.url && stored.token) return stored;
        if (STATE.cloud_sync && STATE.cloud_sync.url && STATE.cloud_sync.token) return STATE.cloud_sync;
        return null;
      }

      async function drainPillarQueue(pKey, immediate) {
        const cfg = getCloudSyncCfg();
        if (!cfg || liveApi) return;
        if (pillarSyncInFlight[pKey]) {
          pillarPendingSync[pKey] = true;
          return;
        }
        pillarSyncInFlight[pKey] = true;
        try {
          do {
            pillarPendingSync[pKey] = false;
            const seqAtStart = pillarWriteSeq[pKey] || 0;
            const snap = pillarLatestPayload[pKey];
            if (!snap) break;
            const bodyStr = JSON.stringify({ data: snap });
            const res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/pillar/${encodeURIComponent(pKey)}`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cfg.token}` },
              body: bodyStr,
              keepalive: bodyStr.length < 55000
            });
            if (res.ok) {
              if ((pillarWriteSeq[pKey] || 0) === seqAtStart) setPillarDirty(pKey, false);
              root.querySelectorAll('[data-global-cloud-sync]').forEach(b => { b.textContent = 'Cloud Live ✓'; });
              if (immediate && !pillarPendingSync[pKey]) setToast('Synced to Cloud & Telegram ✓');
            } else {
              const errJson = await res.json().catch(() => ({}));
              setToast(`Cloud Sync Error (${res.status}): ${errJson.error || 'check Connect Sync token'}`);
              break;
            }
          } while (pillarPendingSync[pKey]);
        } catch (err) {
          setToast(`Cloud Sync Offline: ${err.message || 'network error'}`);
        } finally {
          pillarSyncInFlight[pKey] = false;
        }
      }

      function pushCloudPillar(pKey, payload, immediate = false) {
        const cfg = getCloudSyncCfg();
        if (liveApi) return;
        pillarWriteSeq[pKey] = (pillarWriteSeq[pKey] || 0) + 1;
        pillarLatestPayload[pKey] = { ...JSON.parse(JSON.stringify(payload)), _synced_at: Date.now() };
        setPillarDirty(pKey, true);
        if (!cfg) {
          if (immediate) setToast('Saved in browser only — click "Connect Sync" (top right) once to save to Cloud & Telegram.');
          return;
        }
        if (cloudPillarTimers[pKey]) clearTimeout(cloudPillarTimers[pKey]);
        if (immediate) {
          drainPillarQueue(pKey, true);
        } else {
          cloudPillarTimers[pKey] = setTimeout(() => drainPillarQueue(pKey, false), 220);
        }
      }

      async function pullCloudPillar(pKey, hasLocalFn, onRemote, flushLocalFn = null, force = false) {
        const cfg = getCloudSyncCfg();
        if (!cfg || liveApi) return;
        const lastAt = Number(cloudPillarFetched[pKey] || 0);
        if (!force && lastAt && (Date.now() - lastAt) < CLOUD_FRESH_TTL_MS) return;
        cloudPillarFetched[pKey] = Date.now();
        if (isPillarDirty(pKey)) {
          if (typeof flushLocalFn === 'function') flushLocalFn();
          return;
        }
        const startSeq = pillarWriteSeq[pKey] || 0;
        try {
          const res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/pillar/${encodeURIComponent(pKey)}`, {
            headers: { Authorization: `Bearer ${cfg.token}` },
            cache: 'no-store'
          });
          if (!res.ok) return;
          if ((pillarWriteSeq[pKey] || 0) !== startSeq || isPillarDirty(pKey)) return; // Never overwrite a newer local mutation
          const out = await res.json();
          if ((pillarWriteSeq[pKey] || 0) !== startSeq || isPillarDirty(pKey)) return;
          if (out && out.ok && out.data && typeof out.data === 'object') {
            onRemote(out.data, Boolean(hasLocalFn && hasLocalFn()));
          }
        } catch {}
      }

      async function pullCloudSummary(onLoaded) {
        const cfg = getCloudSyncCfg();
        if (!cfg || liveApi || cloudSummaryFetched) return;
        cloudSummaryFetched = true;
        try {
          const res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/pillars/summary`, {
            headers: { Authorization: `Bearer ${cfg.token}` },
            cache: 'no-store'
          });
          if (!res.ok) return;
          const out = await res.json();
          if (out && out.ok) {
            cloudSummaryState = out;
            if (onLoaded) onLoaded(out);
          }
        } catch {}
      }

      async function triggerCloudWorkflow(alias, btn) {
        const cfg = getCloudSyncCfg();
        if (!cfg) {
          openCloudSyncModal();
          return;
        }
        const orig = btn ? btn.textContent : '';
        if (btn) { btn.disabled = true; btn.textContent = 'Triggering...'; }
        try {
          const res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/dispatch`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cfg.token}` },
            body: JSON.stringify({ alias })
          });
          const out = await res.json().catch(() => ({}));
          if (res.ok && out.ok) {
            if (btn) btn.textContent = 'Dispatched ✓';
            setToast(`Cloud pipeline "${alias}" triggered live.`);
          } else {
            if (btn) btn.textContent = `Err ${res.status}`;
            setToast(`Dispatch error (${res.status}): ${out.error || 'check token'}`);
          }
        } catch (err) {
          if (btn) btn.textContent = 'Offline';
          setToast('Cloud dispatch failed: ' + err.message);
        } finally {
          if (btn) setTimeout(() => { btn.disabled = false; btn.textContent = orig; }, 2200);
        }
      }

      function openCloudSyncModal() {
        const cur = getCloudSyncCfg() || { url: DEFAULT_WORKER_URL, token: '' };
        const defaultUrl = cur.url || DEFAULT_WORKER_URL;
        openFormModal(
          'Live Two-Way Cloud Sync (All 7 Pillars ↔ Telegram)',
          `<div class="wide" style="font-size:0.78rem;line-height:1.55;color:#d8d2c6;background:rgba(84,186,145,0.08);border:1px solid rgba(84,186,145,0.28);padding:10px 12px;border-radius:8px">
             Links your browser directly to your private Cloudflare Worker gateway so every click, payout, sprint, mandate, dispatch, milestone, and meeting across all <strong>7 Pillars</strong> syncs two-way with Telegram &amp; GitHub cloud ledgers.
           </div>
           <label class="wide">Cloudflare Worker URL<input name="url" type="url" value="${esc(defaultUrl)}" placeholder="${DEFAULT_WORKER_URL}" required></label>
           <label class="wide">OS Sync Token (stored locally in this browser only)<input name="token" type="password" value="${esc(cur.token)}" placeholder="Paste your OS_SYNC_TOKEN" required></label>`,
          'Save & Sync All 7 Pillars',
          async obj => {
            const cleanUrl = String(obj.url || '').trim().replace(/\/+$/, '');
            const cleanTok = String(obj.token || '').trim();
            const testRes = await fetch(`${cleanUrl}/api/pillars/summary`, {
              headers: { Authorization: `Bearer ${cleanTok}` },
              cache: 'no-store'
            });
            if (!testRes.ok) {
              const ej = await testRes.json().catch(() => ({}));
              throw new Error(`Gateway rejected credentials (HTTP ${testRes.status}${ej.error ? ': ' + ej.error : ''})`);
            }
            const sumData = await testRes.json().catch(() => null);
            if (sumData && sumData.ok) cloudSummaryState = sumData;
            saveLocalStore('periastra_cloud_sync_v1', { url: cleanUrl, token: cleanTok });
            cloudSyncLastFetchedAt = 0;
            cloudSummaryFetched = true;
            Object.keys(cloudPillarFetched).forEach(k => delete cloudPillarFetched[k]);
            await pullCloudEphemeris('periastra_scientist_planner_v7', true);
            // Safely union-merge any unlinked local Aurum finance entries/overrides with cloud (zero overwrite!)
            const localFin = loadLocalStore('periastra_finance_live_ledger_v1', { entries: [], base_overrides: {} });
            const hasLocalFin = localFin && ((Array.isArray(localFin.entries) && localFin.entries.length) || (localFin.base_overrides && Object.keys(localFin.base_overrides).length));
            if (hasLocalFin) {
              const rFin = await fetch(`${cleanUrl}/api/pillar/finance`, { headers: { Authorization: `Bearer ${cleanTok}` }, cache: 'no-store' }).then(r => r.json()).catch(() => null);
              const remoteEntries = (rFin && rFin.data && Array.isArray(rFin.data.entries)) ? rFin.data.entries : [];
              const remoteOvs = (rFin && rFin.data && rFin.data.base_overrides && typeof rFin.data.base_overrides === 'object') ? rFin.data.base_overrides : {};
              const byId = new Map();
              remoteEntries.forEach(e => byId.set(String(e.id || `${e.date}|${e.amount_usd}|${e.note}`), e));
              (localFin.entries || []).forEach(e => {
                const k = String(e.id || `${e.date}|${e.amount_usd}|${e.note}`);
                if (!byId.has(k)) byId.set(k, e);
              });
              const mergedEntries = Array.from(byId.values());
              const mergedOvs = { ...remoteOvs, ...(localFin.base_overrides || {}) };
              const localFc = loadLocalStore('periastra_treasury_forecast_v1', { weekly_target_usd: 0 });
              const mergedFc = { ...localFc, ...((rFin && rFin.data && rFin.data.forecast_cfg) || {}) };
              saveLocalStore('periastra_finance_live_ledger_v1', { entries: mergedEntries, base_overrides: mergedOvs });
              saveLocalStore('periastra_treasury_forecast_v1', mergedFc);
              if (mergedEntries.length !== remoteEntries.length || Object.keys(mergedOvs).length !== Object.keys(remoteOvs).length) {
                const pRes = await fetch(`${cleanUrl}/api/pillar/finance`, {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cleanTok}` },
                  body: JSON.stringify({ data: { entries: mergedEntries, base_overrides: mergedOvs, forecast_cfg: mergedFc, _synced_at: Date.now() } })
                });
                if (pRes.ok) setPillarDirty('finance', false);
              } else {
                setPillarDirty('finance', false);
              }
            }
            if (activeTab === 'scientist') renderScientistView();
            else if (activeTab === 'finance') renderFinanceView();
            else if (activeTab === 'webip') renderWebIpView();
            else if (activeTab === 'pipeline') renderPipelineView();
            else if (activeTab === 'marketing') renderMarketingView();
            else if (activeTab === 'brief') renderBriefView();
            else if (activeTab === 'map') renderOpsTelemetry();
            const bnr = root.querySelector('[data-sync-banner]');
            if (bnr) bnr.remove();
            setToast('Cloud Gateway verified & synced across all 7 Pillars ✓');
          }
        );
      }

      async function pullCloudEphemeris(planKey, force = false) {
        if (liveApi) {
          if (!force && cloudSyncLastFetchedAt && (Date.now() - cloudSyncLastFetchedAt) < CLOUD_FRESH_TTL_MS) return;
          cloudSyncLastFetchedAt = Date.now();
          try {
            cloudSyncStatus = 'Syncing...';
            refreshSyncBadges();
            const res = await fetch('/api/cloud-sync-now', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ force: Boolean(force) }),
              cache: 'no-store'
            });
            const data = await res.json().catch(() => null);
            if (res.ok && data && data.state && data.state.scientist_planner) {
              const prevJson = JSON.stringify(STATE.scientist_planner || {});
              STATE.scientist_planner = data.state.scientist_planner;
              if (data.state.vanguard_daily && data.state.vanguard_daily.domain) STATE.vanguard_daily = data.state.vanguard_daily;
              saveLocalStore(planKey, STATE.scientist_planner);
              if (data.cloud_sync && data.cloud_sync.ok) {
                cloudSyncStatus = 'Cloud live';
                cloudSyncLastOkAt = Date.now();
              } else if (data.cloud_sync && data.cloud_sync.skipped) {
                cloudSyncStatus = 'Local only';
              } else {
                cloudSyncStatus = 'Offline (local)';
              }
              refreshSyncBadges();
              if (activeTab === 'scientist' && prevJson !== JSON.stringify(STATE.scientist_planner)) renderScientistView();
              if (force && data.cloud_sync && data.cloud_sync.ok) setToast('Synced with Cloud, Mobile & Telegram ✓');
            }
          } catch {
            cloudSyncStatus = 'Offline (local)';
            refreshSyncBadges();
          }
          return;
        }
        let cfg = getCloudSyncCfg();
        if (!cfg) return;
        if (!force && cloudSyncLastFetchedAt && (Date.now() - cloudSyncLastFetchedAt) < CLOUD_FRESH_TTL_MS) return;
        cloudSyncLastFetchedAt = Date.now();
        const wasDirty = isPillarDirty('ephemeris');
        const startSeq = ephemerisWriteSeq;
        try {
          cloudSyncStatus = 'Syncing...';
          refreshSyncBadges();
          let res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/ephemeris?_t=${Date.now()}`, {
            headers: { Authorization: `Bearer ${cfg.token}` },
            cache: 'no-store'
          });
          if (res.status === 401 && tryRecoverCloudToken(401)) {
            cfg = getCloudSyncCfg();
            res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/ephemeris?_t=${Date.now()}`, {
              headers: { Authorization: `Bearer ${cfg.token}` },
              cache: 'no-store'
            });
          }
          if (!res.ok) {
            cloudSyncStatus = `Sync err ${res.status}`;
            refreshSyncBadges();
            if (force) setToast(`Cloud Sync Error (${res.status}) — check Connect Sync token`);
            return;
          }
          const data = await res.json();
          if (data && data.ok && data.scientist_planner) {
            const remote = data.scientist_planner;
            const local = loadLocalStore(planKey, null);
            const prevJson = JSON.stringify(local || {});
            // If user clicked a button mid-fetch or had pending local edits, merge non-destructively instead of dropping remote or locking out!
            if (ephemerisWriteSeq !== startSeq || wasDirty) {
              const merged = mergePlannerClient(remote, local || {});
              saveLocalStore(planKey, merged);
              STATE.scientist_planner = merged;
              cloudSyncStatus = 'Cloud live';
              cloudSyncLastOkAt = Date.now();
              if (data.vanguard_daily && data.vanguard_daily.domain) STATE.vanguard_daily = data.vanguard_daily;
              if (JSON.stringify(merged.token_completions || {}) !== JSON.stringify(remote.token_completions || {}) ||
                  (merged.productivity_log || []).length !== (remote.productivity_log || []).length ||
                  (merged.meetings || []).length !== (remote.meetings || []).length ||
                  (merged.priorities || []).length !== (remote.priorities || []).length) {
                pushCloudEphemeris(merged, ephemerisLatestMeta || {});
              } else {
                setPillarDirty('ephemeris', false);
              }
              refreshSyncBadges();
              if (activeTab === 'scientist' && prevJson !== JSON.stringify(merged)) renderScientistView();
              if (force) setToast('Merged & synced with Cloud ✓');
              return;
            }
            const remoteEmpty =
              !Object.keys(remote.token_completions || {}).length &&
              !(remote.meetings || []).length &&
              !(remote.priorities || []).length &&
              !(remote.productivity_log || []).length;
            const localHasData =
              local &&
              (Object.keys(local.token_completions || {}).length ||
                (local.meetings || []).length ||
                (local.priorities || []).length ||
                (local.productivity_log || []).length);
            if (remoteEmpty && localHasData) {
              STATE.scientist_planner = local;
              pushCloudEphemeris(local, {});
              cloudSyncStatus = 'Cloud live';
              cloudSyncLastOkAt = Date.now();
            } else {
              const nextJson = JSON.stringify(remote);
              saveLocalStore(planKey, remote);
              STATE.scientist_planner = remote;
              cloudSyncStatus = 'Cloud live';
              cloudSyncLastOkAt = Date.now();
              refreshSyncBadges();
              if (data.vanguard_daily && data.vanguard_daily.domain) STATE.vanguard_daily = data.vanguard_daily;
              if (activeTab === 'scientist' && prevJson !== nextJson) renderScientistView();
              if (force) setToast('Synced latest hours from Cloud ✓');
              return;
            }
            refreshSyncBadges();
            if (data.vanguard_daily && data.vanguard_daily.domain) STATE.vanguard_daily = data.vanguard_daily;
            if (activeTab === 'scientist') renderScientistView();
          }
        } catch {
          cloudSyncStatus = 'Offline (local)';
          refreshSyncBadges();
          if (force) setToast('Cloud Sync Offline — check network connection');
        }
      }

      async function drainEphemerisQueue() {
        let cfg = getCloudSyncCfg();
        if (!cfg || liveApi) return;
        if (ephemerisSyncInFlight) {
          ephemerisPendingSync = true;
          return;
        }
        ephemerisSyncInFlight = true;
        try {
          do {
            ephemerisPendingSync = false;
            const seqAtStart = ephemerisWriteSeq;
            const snap = ephemerisLatestPayload;
            const meta = ephemerisLatestMeta || {};
            if (!snap) break;
            const bodyObj = {
              scientist_planner: snap,
              changed_day: meta.changed_day || '',
              changed_track: meta.changed_track || '',
              changed_at: meta.changed_at || Date.now(),
              deleted_ids: Array.isArray(meta.deleted_ids) ? meta.deleted_ids : []
            };
            const bodyStr = JSON.stringify(bodyObj);
            let res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/ephemeris`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cfg.token}` },
              body: bodyStr,
              keepalive: bodyStr.length < 55000
            });
            if (res.status === 401 && tryRecoverCloudToken(401)) {
              cfg = getCloudSyncCfg();
              res = await fetch(`${String(cfg.url).replace(/\/+$/, '')}/api/ephemeris`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cfg.token}` },
                body: bodyStr,
                keepalive: bodyStr.length < 55000
              });
            }
            cloudSyncStatus = res.ok ? 'Cloud live' : `Sync err ${res.status}`;
            if (res.ok) {
              cloudSyncLastOkAt = Date.now();
              const out = await res.json().catch(() => null);
              if (ephemerisWriteSeq === seqAtStart) {
                setPillarDirty('ephemeris', false);
                if (out && out.ok && out.scientist_planner) {
                  const prevJson = JSON.stringify(STATE.scientist_planner || {});
                  saveLocalStore('periastra_scientist_planner_v7', out.scientist_planner);
                  STATE.scientist_planner = out.scientist_planner;
                  if (activeTab === 'scientist' && prevJson !== JSON.stringify(out.scientist_planner)) {
                    renderScientistView();
                  }
                }
              }
              refreshSyncBadges();
              if (!ephemerisPendingSync) setToast('Synced to Cloud, Mobile & Telegram ✓');
            } else {
              refreshSyncBadges();
              setToast(`Cloud Sync Error (${res.status})`);
              break;
            }
          } while (ephemerisPendingSync);
        } catch {
          cloudSyncStatus = 'Offline (local)';
          refreshSyncBadges();
        } finally {
          ephemerisSyncInFlight = false;
        }
      }

      function pushCloudEphemeris(nextPlanner, meta = {}) {
        const cfg = getCloudSyncCfg();
        if (liveApi) return;
        ephemerisWriteSeq += 1;
        ephemerisLatestPayload = JSON.parse(JSON.stringify(nextPlanner));
        ephemerisLatestMeta = { ...(meta || {}), changed_at: (meta && meta.changed_at) || Date.now() };
        setPillarDirty('ephemeris', true);
        if (!cfg) {
          setToast('Saved in browser only — click "Connect Sync" once to save to Cloud & Telegram.');
          return;
        }
        if (cloudSyncTimer) clearTimeout(cloudSyncTimer);
        cloudSyncStatus = 'Saving...';
        refreshSyncBadges();
        cloudSyncTimer = setTimeout(() => drainEphemerisQueue(), 90);
      }

      function renderScientistView() {
        const host = q('[data-scientist-root]');
        if (!host) return;
        const planKey = 'periastra_scientist_planner_v7';
        const now = new Date();
        const rome = romeNowParts(0);
        const todayIso = rome.iso;
        lastRenderedDayIso = todayIso;
        if (!midnightWatcherId) {
          midnightWatcherId = setInterval(() => {
            const curIso = localDateIso(0);
            if (curIso !== lastRenderedDayIso && activeTab === 'scientist') {
              renderScientistView();
            }
          }, 60000);
        }
        const cloudCfg = getCloudSyncCfg();
        if (cloudCfg || liveApi) {
          pullCloudEphemeris(planKey, false);
        }
        const hrNow = rome.hour;
        const greeting = hrNow < 12 ? 'Good morning' : (hrNow < 18 ? 'Good afternoon' : 'Good evening');
        const dateHeading = now.toLocaleDateString('en-GB', { timeZone: 'Europe/Rome', weekday: 'long', day: 'numeric', month: 'long' }).toUpperCase();
        const wdShort = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
        const todayWd = rome.weekday;
        const emptyTT = { Mon: [], Tue: [], Wed: [], Thu: [], Fri: [], Sat: [], Sun: [] };

        const TRACK_SPECS = [
          { id: 'principia', name: 'Principia', sub: 'Physics Foundations', dailyTarget: 6.0, wkTarget: 36.0, color: '#ebb568' },
          { id: 'horizon', name: 'Horizon', sub: 'Astrophysics & Cosmology', dailyTarget: 2.5, wkTarget: 15.0, color: '#a78bfa' },
          { id: 'vanguard', name: 'Vanguard', sub: 'Frontier Tech & Engineering', dailyTarget: 1.0, wkTarget: 7.0, color: '#67c4f0' },
          { id: 'night_desk', name: 'Night Desk', sub: 'AI Evaluation & Mandates', dailyTarget: 5.0, wkTarget: 28.0, color: '#54ba91' }
        ];
        const fmtTgt = n => (Math.abs(n - Math.round(n)) < 0.01 ? `${Math.round(n)}h` : `${n.toFixed(1)}h`);
        const trackColorOf = cat => {
          const c = String(cat || '').toLowerCase();
          if (c.includes('night') || c.includes('meet')) return '#54ba91';
          if (c.includes('vanguard')) return '#67c4f0';
          if (c.includes('horizon')) return '#a78bfa';
          return '#ebb568';
        };

        const defaultPlan = STATE.scientist_planner && typeof STATE.scientist_planner === 'object'
          ? STATE.scientist_planner
          : {
              meetings: [],
              time_blocks: [],
              weekly_timetable: emptyTT,
              priorities: [],
              focus_notes: {},
              token_completions: {},
              productivity_log: [],
              notes: ''
            };
        const planner = liveApi && STATE.scientist_planner ? JSON.parse(JSON.stringify(STATE.scientist_planner)) : loadLocalStore(planKey, defaultPlan);
        planner.meetings = planner.meetings || [];
        planner.priorities = planner.priorities || [];
        planner.productivity_log = planner.productivity_log || [];
        planner.token_completions = planner.token_completions && typeof planner.token_completions === 'object' ? planner.token_completions : {};
        planner.track_updated_at = planner.track_updated_at && typeof planner.track_updated_at === 'object' ? planner.track_updated_at : {};
        planner.deleted_ids = Array.isArray(planner.deleted_ids) ? planner.deleted_ids : [];

        const persistPlanner = (next, meta = {}) => {
          saveLocalStore(planKey, next);
          STATE.scientist_planner = next;
          renderScientistView();
          if (liveApi) {
            cloudSyncStatus = 'Saving...';
            refreshSyncBadges();
            fetch('/api/scientist-planner', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ ...next, _sync_meta: meta || {} })
            })
              .then(r => r.json())
              .then(d => {
                if (d && d.state && d.state.scientist_planner) {
                  const prevJson = JSON.stringify(STATE.scientist_planner || {});
                  STATE.scientist_planner = d.state.scientist_planner;
                  saveLocalStore(planKey, d.state.scientist_planner);
                  if (activeTab === 'scientist' && prevJson !== JSON.stringify(d.state.scientist_planner)) {
                    renderScientistView();
                  }
                }
                if (d && d.cloud_sync && d.cloud_sync.ok) {
                  cloudSyncStatus = 'Cloud live';
                  cloudSyncLastOkAt = Date.now();
                  refreshSyncBadges();
                  setToast('Synced to Cloud, Mobile & Telegram ✓');
                } else if (d && d.cloud_sync && !d.cloud_sync.skipped) {
                  cloudSyncStatus = 'Offline (local)';
                  refreshSyncBadges();
                  setToast('Saved locally (cloud sync retry on reconnect)');
                }
              })
              .catch(() => {
                cloudSyncStatus = 'Offline (local)';
                refreshSyncBadges();
              });
          } else {
            pushCloudEphemeris(next, meta || {});
          }
        };

        // Strict daily renewal: today's hours ONLY read from today's local date key (`todayIso`)
        const weekDates = Array.from({ length: 7 }, (_, i) => localDateIso(-i));
        const chronoDates = weekDates.slice().reverse();
        const todayMap = planner.token_completions[todayIso] || {};
        let trackHrsToday = 0, weekTrackHrs = 0, dailyTargetTotal = 0;

        const trackStats = TRACK_SPECS.map(sp => {
          const hrsToday = Math.max(0, Number(todayMap[sp.id] || 0));
          const wkHrs = weekDates.reduce((acc, d) => acc + Math.max(0, Number((planner.token_completions[d] || {})[sp.id] || 0)), 0);
          const todayPct = sp.dailyTarget > 0 ? Math.min(100, Math.round((hrsToday / sp.dailyTarget) * 100)) : 0;
          const wkPct = sp.wkTarget > 0 ? Math.min(100, Math.round((wkHrs / sp.wkTarget) * 100)) : 0;
          trackHrsToday += hrsToday;
          weekTrackHrs += wkHrs;
          dailyTargetTotal += sp.dailyTarget;
          return { ...sp, hrsToday, wkHrs, todayPct, wkPct };
        });

        // Today's outputs (auto-renews every morning) + 7-day rolling report totals
        const sevenAgo = weekDates[weekDates.length - 1];
        const todayEntries = planner.productivity_log.filter(e => e.date === todayIso);
        const weekEntries = planner.productivity_log.filter(e => String(e.date || '') >= sevenAgo);
        const loggedTodayHrs = todayEntries.reduce((a, b) => a + Number(b.hours || 0), 0);
        const todayHrs = Math.max(loggedTodayHrs, trackHrsToday);
        const todayOuts = todayEntries.filter(e => (e.output || '').trim()).length;
        const loggedWeekHrs = weekEntries.reduce((a, b) => a + Number(b.hours || 0), 0);
        const weekHrs = Math.max(loggedWeekHrs, weekTrackHrs);
        const weekOuts = weekEntries.filter(e => (e.output || '').trim()).length;
        const dailyPacePct = dailyTargetTotal > 0 ? Math.min(100, Math.round((todayHrs / dailyTargetTotal) * 100)) : 0;

        const oneLinePulse = todayHrs > 0
          ? `${todayHrs.toFixed(1)}h invested today · ${todayOuts} deliverable${todayOuts === 1 ? '' : 's'} shipped · ${weekHrs.toFixed(1)}h across 7 days`
          : `${todayWd} · Fresh slate · ${weekHrs.toFixed(1)}h logged over last 7 days (${weekOuts} deliverable${weekOuts === 1 ? '' : 's'})`;

        // Build 7-day stacked SVG bar chart data (chronological: 6 days ago -> Today)
        const daySeries = chronoDates.map((iso, idx) => {
          const dm = planner.token_completions[iso] || {};
          const segs = TRACK_SPECS.map(sp => ({
            id: sp.id,
            color: sp.color,
            hrs: Math.max(0, Number(dm[sp.id] || 0))
          }));
          const sumTracks = segs.reduce((a, s) => a + s.hrs, 0);
          const logSum = planner.productivity_log
            .filter(e => e.date === iso)
            .reduce((a, e) => a + Math.max(0, Number(e.hours || 0)), 0);
          const total = Math.max(sumTracks, logSum);
          const extra = Math.max(0, total - sumTracks);
          if (extra > 0.01) segs[0].hrs += extra;
          const dObj = new Date(iso + 'T12:00:00');
          return {
            iso,
            label: idx === 6 ? 'Today' : wdShort[dObj.getDay()],
            isToday: idx === 6,
            segs,
            total
          };
        });
        const maxDay = Math.max(8, Math.ceil(Math.max(...daySeries.map(d => d.total), 0) / 2) * 2);
        const chartW = 360, chartH = 178, padL = 28, padR = 12, padT = 22, padB = 26;
        const plotW = chartW - padL - padR;
        const plotH = chartH - padT - padB;
        const colW = plotW / 7;
        const barW = 22;

        const yGridVals = [0, Math.round(maxDay / 2), maxDay];
        const gridSvg = yGridVals.map(v => {
          const y = padT + plotH - (v / maxDay) * plotH;
          return `
            <line x1="${padL}" y1="${y.toFixed(1)}" x2="${chartW - padR}" y2="${y.toFixed(1)}"
              stroke="rgba(245,242,236,${v === 0 ? '0.11' : '0.05'})" stroke-width="1" ${v > 0 ? 'stroke-dasharray="2 3"' : ''}/>
            <text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#6f6a62" font-size="9" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${v}h</text>
          `;
        }).join('');

        const barsSvg = daySeries.map((d, i) => {
          const cx = padL + colW * i + colW / 2;
          const bx = cx - barW / 2;
          const todayBg = d.isToday
            ? `<rect x="${(cx - colW * 0.42).toFixed(1)}" y="${padT}" width="${(colW * 0.84).toFixed(1)}" height="${plotH}" rx="4" fill="rgba(235,181,104,0.032)"/>`
            : '';
          let stackSvg = '';
          if (d.total > 0.01) {
            let curY = padT + plotH;
            const nonZero = d.segs.filter(s => s.hrs > 0.01);
            nonZero.forEach((seg, sIdx) => {
              const segH = Math.max(2, (seg.hrs / maxDay) * plotH);
              const y = curY - segH;
              const isTop = sIdx === nonZero.length - 1;
              stackSvg += `<rect x="${bx.toFixed(1)}" y="${y.toFixed(1)}" width="${barW}" height="${segH.toFixed(1)}" rx="${isTop ? 3 : 1}" fill="${seg.color}" fill-opacity="${d.isToday ? '0.94' : '0.68'}"/>`;
              curY = y - 1;
            });
            const topY = Math.max(12, padT + plotH - (d.total / maxDay) * plotH - 6);
            stackSvg += `<text x="${cx.toFixed(1)}" y="${topY.toFixed(1)}" text-anchor="middle" fill="${d.isToday ? '#f5e4bc' : '#9c968b'}" font-size="9.5" font-weight="${d.isToday ? '600' : '400'}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${d.total.toFixed(1)}</text>`;
          } else {
            stackSvg = `<rect x="${bx.toFixed(1)}" y="${(padT + plotH - 3).toFixed(1)}" width="${barW}" height="3" rx="1.5" fill="rgba(245,242,236,${d.isToday ? '0.2' : '0.08'})"/>`;
          }
          const lbl = `<text x="${cx.toFixed(1)}" y="${chartH - 7}" text-anchor="middle" fill="${d.isToday ? '#f5f2ec' : '#767168'}" font-size="10" font-weight="${d.isToday ? '500' : '400'}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${d.label}</text>`;
          return todayBg + stackSvg + lbl;
        }).join('');

        // Vanguard Daily Frontier Tech Sub-Pillar state (deep Basics -> Architecture -> Advanced monograph + 7-domain switcher)
        const VANGUARD_FALLBACK_CATALOG = [{"id": "pqc", "short": "Post-Quantum Crypto", "domain": "Post-Quantum Cryptography (ML-KEM, Lattice & Hash Security)", "equation": "b = A·s + e (mod q)  over  R_q = ℤ_q[X]/(X^256 + 1),  q = 3329", "metrics": [{"label": "ML-KEM-768 Ciphertext", "value": "1,088 B"}, {"label": "NTT Complexity", "value": "O(n log n)"}, {"label": "NIST Standards", "value": "FIPS 203–205"}], "players": "NIST · Cloudflare · ETH Zurich · PQShield · Google BoringSSL", "levels": {"basics": "Public-key cryptography protects virtually every TLS handshake, software signature, and financial wire using trapdoor problems—integer factorization (RSA) and elliptic-curve discrete logarithms (ECC). On a fault-tolerant quantum computer, Shor’s algorithm exploits quantum Fourier period-finding to solve both in polynomial time O((log N)^3), collapsing classical asymmetric security completely. Post-quantum cryptography (PQC) replaces those algebraic traps with geometric and combinatorial problems—primarily finding short vectors in high-dimensional noisy lattices and stateless hash trees—where neither classical sieving nor known quantum algorithms achieve an exponential speedup.", "intermediate": "NIST finalized three foundational standards: ML-KEM (FIPS 203, derived from CRYSTALS-Kyber) for key encapsulation, ML-DSA (FIPS 204, CRYSTALS-Dilithium) for lattice signatures, and SLH-DSA (FIPS 205, SPHINCS+) for conservative stateless hash-based signatures. ML-KEM and ML-DSA build on Module Learning With Errors (MLWE): given public matrix A and noisy linear product b = A·s + e (mod q) over cyclotomic ring R_q = ℤ_q[X]/(X^256 + 1), recovering small secret s reduces to worst-case Shortest Vector Problems (SVP). To avoid O(n^2) schoolbook polynomial multiplication, implementations transform polynomials into the frequency domain via Number Theoretic Transforms (NTT) in O(n log n) integer operations, achieving sub-millisecond keygen and encapsulation on commodity CPUs.", "advanced": "Deploying PQC at global internet scale exposes sharp systems and physical-security bottlenecks. First, ML-KEM-768 client hello shares (~1.2 KB) plus ML-DSA certificate chains push TLS 1.3 handshakes past single-packet TCP MTU (~1,460 B), triggering middlebox drops and extra RTTs across legacy enterprise firewalls. Second, constant-time software is not enough: differential power and electromagnetic (EM) side-channels leak secret polynomial coefficients during NTT butterfly operations and rejection sampling unless protected by high-order Boolean/arithmetic masking—which inflates hardware area 3–6×. Third, verifying lattice concrete security parameters against advancing BKZ lattice-reduction sieving and quantum-assisted BKZ remains an active mathematical arms race.", "leverage": "High-value intersection with computational physics & systems engineering: vectorized SIMD/GPU NTT kernels, side-channel signal analysis, and formal verification of PQC TLS/SSH deployments across scientific HPC clusters. Study action (25 min): implement a 256-point toy NTT mod 3329 in Python/NumPy and measure speedup vs. naive convolution."}, "basics_takeaways": ["Symmetric primitives (AES-256, SHA-3) survive quantum attacks via Grover’s quadratic-only speedup; doubling key length restores safety.", "Threat horizon starts today: 'harvest-now, decrypt-later' adversaries record encrypted traffic now to break once fault-tolerant QCs arrive.", "Hybrid key exchange (X25519 + ML-KEM-768) guarantees security as long as at least one assumption holds."], "intermediate_stack": ["ML-KEM-768 (FIPS 203): 1,184 B public key, 1,088 B ciphertext, ~30–50 µs encapsulation on x86 AVX2.", "ML-DSA-65 (FIPS 204): Fiat-Shamir with aborts; 1,952 B public key and 3,309 B signature, rejection-sampled for zero secret leakage.", "SLH-DSA (FIPS 205): Zero lattice assumptions—pure hash-tree security ideal for long-lived firmware & root CA keys despite ~8–17 KB signatures."], "open_problems": ["Low-overhead masked hardware accelerators for NTT and Keccak/SHAKE-256 resistant to higher-order EM/power side-channels.", "Compact post-quantum signatures (< 500 B) for DNSSEC, IoT, and certificate transparency logs (NIST additional signature round: Falcon/FN-DSA, SQIsign).", "Formal machine-checked proofs (Jasmin / Coq / Lean) verifying assembly-level constant-time PQC kernels against speculative execution."]}, {"id": "qec", "short": "Quantum QEC", "domain": "Fault-Tolerant Quantum Computing & qLDPC Error Correction", "equation": "ε_L ≈ C · (p / p_th)^((d + 1)/2)   ·   Overhead_surface ~ 2d² vs. qLDPC O(1)", "metrics": [{"label": "Surface Threshold", "value": "p_th ≈ 1%"}, {"label": "Superconducting Cycle", "value": "~1.0 µs"}, {"label": "qLDPC Qubit Savings", "value": "~10×"}], "players": "Google Quantum AI · IBM · QuEra · Quantinuum · Riverlane · Alice & Bob", "levels": {"basics": "Physical qubits are extraordinarily fragile: stray microwave photons, two-level-system defects in superconducting substrates, and laser phase noise corrupt quantum amplitudes in microseconds to milliseconds (physical two-qubit gate error rates p ~ 10^-3 to 10^-2). Because the no-cloning theorem forbids copying an unknown quantum state, classical repetition fails. Quantum Error Correction (QEC) entangles one protected 'logical qubit' across many physical qubits and measures multi-qubit parity checks (stabilizers) that diagnose bit-flip (X) and phase-flip (Z) errors without ever measuring—or collapsing—the encoded logical state.", "intermediate": "The 2D surface code dominates early hardware because it needs only planar nearest-neighbor couplings and tolerates ~1% physical errors. Its Achilles' heel is encoding rate: achieving distance d ≈ 21–27 (for 10^-12 logical error) consumes ~1,000 physical qubits per logical qubit. Quantum Low-Density Parity-Check (qLDPC) codes—notably IBM's bivariate bicycle codes (e.g., [[144, 12, 12]])—break the planar locality barrier using sparse long-range couplers or reconfigurable neutral-atom optical tweezers, encoding multiple logical qubits at ~10× lower physical overhead. Universal computation also requires non-Clifford T-gates, historically supplied by expensive 'magic-state distillation' factories, though newer magic-state cultivation schemes cut that footprint dramatically.", "advanced": "Crossing from proof-of-principle below-threshold memory to utility-scale fault tolerance hits three brutal engineering walls. First, real-time syndrome decoding: superconducting processors emit megabits of syndrome data every ~1 µs; if the classical FPGA/ASIC decoder lags even slightly, an exponential 'backlog problem' stalls non-Clifford feed-forward gates. Second, logical operations on high-rate qLDPC codes are hard—targeting a single logical qubit packed inside a shared 12-qubit block without disturbing neighbors requires intricate gauge-fixing or ancillary surface-code patches. Third, dilution refrigerator thermal and coax budgets at the 10–20 mK mixing chamber cap passive wiring near ~10^3–10^4 qubits, forcing cryogenic CMOS control or photonic cryo-links.", "leverage": "Direct bridge to your physics & numerical background: cryogenic thermal-load modeling inside dilution refrigerators, tensor-network maximum-likelihood QEC decoders, and Hamiltonian simulation benchmarks for strongly correlated matter. Study action (25 min): simulate a distance-3 repetition code with depolarizing noise p in Python and plot ε_L vs. p."}, "basics_takeaways": ["Below threshold (p < p_th), adding more physical qubits suppresses logical error exponentially with code distance d.", "Measuring a stabilizer reveals only the error syndrome (parity), never the underlying quantum superposition.", "Useful chemistry/materials algorithms demand logical error rates ~10^-10 to 10^-12—requiring active, continuous QEC."], "intermediate_stack": ["Hardware Modalities: Transmon superconducting (~1 µs cycle, planar), reconfigurable neutral atoms (all-to-all shuttling, ~ms cycle), trapped ions (99.9%+ gates).", "Decoders: Minimum-Weight Perfect Matching (MWPM) & Union-Find for surface codes; BP+OSD and localized-statistics decoders for qLDPC.", "Logical Gates: Lattice surgery for planar codes; transversal Clifford gates in neutral-atom arrays; magic-state cultivation for T-gates."], "open_problems": ["Sub-microsecond FPGA/ASIC qLDPC decoders achieving accuracy comparable to BP+OSD with deterministic worst-case latency.", "Low-overhead logical addressing and universal gate compilation on qLDPC memory blocks without blowing up space-time volume.", "Cryogenic microwave/optical I/O and heat-load management inside 10 mK dilution stages at >10,000 physical qubits."]}, {"id": "photonics", "short": "Silicon Photonics", "domain": "Silicon Photonics, Co-Packaged Optics & AI Interconnects", "equation": "Δλ_res / ΔT ≈ (λ / n_g)·(dn/dT) ≈ 0.07–0.10 nm/K   ·   E_bit < 2–5 pJ/bit", "metrics": [{"label": "CPO Energy Target", "value": "< 2–5 pJ/bit"}, {"label": "Copper Wall", "value": "> 224G/lane"}, {"label": "MRM Thermal Drift", "value": "~0.08 nm/K"}], "players": "TSMC COUPE · NVIDIA · Broadcom · Ayar Labs · Lightmatter · Celestial AI", "levels": {"basics": "Scaling frontier AI models across 100,000+ accelerators is no longer compute-bound—it is interconnect-bound. At 112–224 Gbps per electrical lane, copper PCB traces suffer severe skin-effect and dielectric attenuation, limiting passive reach to centimeters and forcing power-hungry retimers and pluggable optical transceivers at the rack edge (~15–20 pJ/bit). Silicon photonics routes modulated laser light directly through sub-micron silicon waveguides etched using standard CMOS lithography, eliminating resistive distance loss across meters to kilometers.", "intermediate": "Co-Packaged Optics (CPO) integrates Photonic Integrated Circuits (PICs) with Electronic ICs (EICs) via 2.5D/3D hybrid bonding (e.g., TSMC COUPE) millimeters from switch or GPU dies. Because silicon has an indirect bandgap and cannot lase efficiently, external continuous-wave (CW) III-V laser modules (InP/GaAs) sit in serviceable front-panel cassettes feeding polarization-maintaining fibers into the package. Inside the PIC, ultra-compact micro-ring modulators (MRMs, ~5–10 µm radius) or Mach-Zehnder interferometers imprint electrical data onto optical carriers via the free-carrier plasma dispersion effect, while germanium photodiodes convert incoming light back to current at the receiver.", "advanced": "The dominant real-world obstacle in CPO is coupled electro-thermal-optical physics. Silicon’s large thermo-optic coefficient (dn/dT ≈ 1.86 × 10^-4 K^-1) shifts a micro-ring modulator’s resonance by ~0.07–0.10 nm per Kelvin. Sitting millimeters away from a 1,200–2,000 W GPU die whose power swings violently during synchronous AllReduce collectives induces rapid thermal gradients that detune optical channels off-wavelength. Closed-loop micro-heaters stabilize rings only at significant static power cost. Equally hard are fiber-attach packaging yields (< 0.5 µm alignment tolerance across 64+ fibers), optical insertion loss budgets, and serviceability when a single laser channel degrades.", "leverage": "Directly amplifies your thermal/multiphysics moat: coupled electro-thermal-optical FEM/FVM modeling of CPO substrates sitting beside 2 kW liquid-cooled AI accelerators. Study action (25 min): calculate the resonance shift Δλ of a 1550 nm Si micro-ring (n_g = 4.2) under a 12 K GPU transient."}, "basics_takeaways": ["Photons experience negligible propagation loss (~0.1–1 dB/cm in SiN/Si waveguides) and zero capacitive RC charging per bit.", "Dense Wavelength-Division Multiplexing (DWDM) sends 8–32 independent laser colors down a single hairline optical fiber.", "Moving optics from the front panel onto the GPU package substrate cuts electrical trace length from ~30 cm to < 1 cm."], "intermediate_stack": ["External Laser Source (ELSFP): Field-replaceable CW laser comb feeding 8–16 DWDM wavelengths into the sealed package.", "PIC + EIC 3D Stack: CMOS drivers vertically bonded to silicon waveguides, MRMs, multiplexers, and Ge photodetectors.", "Optical Circuit Switches (OCS): MEMS/liquid-crystal mirrors dynamically reconfiguring cluster topology without O-E-O conversion."], "open_problems": ["Athermal photonic modulators (silicon nitride / thin-film lithium niobate / barium titanate) immune to 10–30 K die swings.", "Automated sub-micron passive optical fiber-array assembly compatible with high-volume 2.5D/3D reflow soldering.", "Co-designed cold-plate thermal isolation keeping PIC optical engines thermally decoupled from adjacent 2 kW compute dies."]}, {"id": "fusion_hts", "short": "HTS Fusion", "domain": "High-Temperature Superconducting (HTS) Magnets & Compact Fusion", "equation": "P_fus / V ∝ β² B⁴   ·   τ_E ∝ I_p^0.93 B^0.15 R^1.97 (IPB98y2)", "metrics": [{"label": "HTS Coil Field", "value": "12–20 T"}, {"label": "Operating Temp", "value": "~20 K (REBCO)"}, {"label": "Fusion Scaling", "value": "P/V ∝ B⁴"}], "players": "Commonwealth Fusion · Proxima Fusion · Type One Energy · Tokamak Energy · ITER", "levels": {"basics": "Magnetic confinement fusion heats deuterium-tritium plasma above 100 million Kelvin (~10–15 keV) inside a toroidal magnetic bottle so nuclei overcome Coulomb repulsion and fuse into 3.5 MeV alpha particles plus 14.1 MeV neutrons. Because plasma pressure scales as β B² and fusion power density scales as the fourth power of magnetic field (B⁴), doubling the confining field slashes required reactor volume by roughly an order of magnitude—transforming multi-decade megaprojects into compact, modular pilot plants.", "intermediate": "Rare-Earth Barium Copper Oxide (REBCO) coated conductor tapes carry extreme engineering current densities at 12–20 Tesla while operating near 20 K (liquid hydrogen / gaseous helium) instead of 4.2 K liquid helium—cutting cryogenic Carnot wall-plug power dramatically. On the plasma physics side, modern quasi-isodynamic (QI) and quasi-axisymmetric (QA) stellarators combine differentiable 3D MHD equilibrium solvers (DESC / SIMSOPT) with adjoint sensitivity gradients to discover coil geometries that simultaneously minimize neoclassical transport, turbulent losses, and coil curvature forces.", "advanced": "Three unforgiving multiphysics barriers stand between 20 T magnet demonstrations and gigawatt commercial fusion plants. First, HTS quench physics: unlike low-temperature superconductors where a normal zone races at ~10 m/s (making voltage detection easy), REBCO normal-zone propagation crawls at ~1–5 cm/s, concentrating gigajoules of stored magnetic energy into a millimeter hot spot that melts the coil before conventional sensors trip. Second, liquid-metal breeding blankets flowing across 10–15 T magnetic fields induce massive Lorentz drag (Hartmann number Ha ~ 10⁴), producing severe MHD pressure drops unless Flow Channel Inserts (FCIs) electrically insulate ducts. Third, 14.1 MeV neutron irradiation causes helium embrittlement and >50–100 dpa structural swelling in first-wall tungsten/RAFM steels.", "leverage": "Directly matches your HELIX-FCI Fusion MHD solver and multiphysics verification track—high-value advisory niche across well-funded EU/US fusion startups (Proxima, CFS, Type One). Study action (25 min): evaluate Hartmann pressure drop ΔP ∝ σ u B² L / Ha for PbLi in a 12 T insulated vs. conducting duct."}, "basics_takeaways": ["REBCO high-temperature superconductors break the ~11–13 T ceiling of classical Nb₃Sn low-temperature magnets.", "Tokamaks rely on large plasma current (high performance, disruption risk); stellarators twist fields with 3D coils (steady-state, disruption-free).", "Net electricity (Q_eng > 1) requires not just Q_plasma > 10, but continuous tritium breeding (TBR > 1.05) and surviving 14.1 MeV neutrons."], "intermediate_stack": ["No-Insulation / Metal-Insulated REBCO Coils: Allow current to bypass local hot spots radially, boosting mechanical & quench resilience.", "Differentiable Stellarator Optimization: Adjoint MHD equilibria optimizing omnigenity, alpha-particle confinement, and coil tolerances.", "Tritium Breeding Blanket: Liquid lithium-lead (PbLi) or FLiBe molten salt absorbing 14.1 MeV neutrons via ⁶Li(n,α)T to close the fuel cycle."], "open_problems": ["Fast, fiber-optic / acoustic quench detection and passive energy-dump architectures for 20 T non-insulated REBCO magnets.", "3D high-Hartmann liquid-metal MHD duct solvers with realistic SiC Flow Channel Insert cracking and thermal contact resistance.", "Divertor exhaust handling (>10–20 MW/m² steady heat flux) under detached-plasma radiative feedback control."]}, {"id": "cryo_hpc", "short": "3D Thermal HPC", "domain": "3D Chiplet Thermal Architecture, Two-Phase Cooling & Exascale HPC", "equation": "q'' = h_nb·(T_w − T_sat)^3  (Rohsenow)   ·   Q_latent = ṁ·h_fg  (h_fg ≈ 2.26 MJ/kg H₂O)", "metrics": [{"label": "Socket Power", "value": "1.2–2.4 kW"}, {"label": "Hot-Spot Flux", "value": "150–350 W/cm²"}, {"label": "Target ΔT_j", "value": "< 15 K"}], "players": "NVIDIA · AMD · TSMC SoIC · JetCool · Corintis · Fabric8Labs · Vertiv", "levels": {"basics": "Modern AI accelerators pack over 1,000–2,400 W into a single package while 3D chiplet stacking and 16-Hi HBM4 memory concentrate localized hot-spot heat fluxes past 150–350 W/cm²—exceeding the heat flux of a rocket nozzle throat at silicon-safe temperatures (< 85–95 °C). Air cooling saturates near ~500 W/socket due to air’s low volumetric heat capacity (ρ c_p). Direct-to-chip single-phase cold plates extend reach via forced liquid convection, while two-phase flow boiling and embedded microfluidic channels absorb enormous latent heat of vaporization right above the active transistors.", "intermediate": "Designing next-generation cold plates is a tightly coupled Conjugate Heat Transfer (CHT) and fluid-mechanics problem. Single-phase micro-pin-fin arrays trade pressure drop (ΔP ∝ 1/D_h⁴) against Nusselt heat-transfer enhancement, pushing engineers toward 3D manifold microchannels and adjoint topology optimization—which sculpts organic branching flow paths that direct coldest fluid straight onto compute hotspots while keeping pump power low. Two-phase evaporators exploit latent heat of vaporization (h_fg) at lower mass flow rates, governed by nucleate boiling incipience, vapor quality x, and Critical Heat Flux (CHF)—the sudden dryout cliff where a vapor blanket insulates the die and causes instant thermal runaway.", "advanced": "Three frontier bottlenecks dominate 2026–2028 thermal engineering. First, Ledinegg excursive flow instability in parallel two-phase microchannels: vapor expansion raises pressure drop locally, starving hot channels of liquid right when they need cooling most—requiring inlet flow restrictors and tapered expanding manifolds. Second, vertical Kapitza interfacial thermal resistance inside 3D-stacked logic-on-logic (SoIC) and 16–32-Hi HBM4 stacks traps heat inside middle silicon tiers where cold plates cannot reach directly. Third, datacenter operators need millisecond-fast thermal digital twins that predict transient junction spikes during bursty AI training steps without running 6-hour OpenFOAM simulations—demanding conservation-preserving neural PDE surrogates certified against out-of-distribution workloads.", "leverage": "Core pillar of your Periastra CoolOps & Cryo-TPMS CFD × PC-UFNO portfolio—directly monetizable across AI datacenter hardware, cold-plate startups, and hyperscale thermal teams. Study action (25 min): estimate required water vs. dielectric mass flow rate ṁ = Q / (c_p ΔT) vs. ṁ = Q / h_fg for a 2 kW GPU."}, "basics_takeaways": ["Every 10 °C rise in junction temperature accelerates transistor leakage power exponentially and degrades interconnect electromigration life.", "Thermal Interface Material (TIM) and packaging layers—not the liquid coolant—often account for >50% of total junction-to-coolant resistance.", "Two-phase boiling delivers near-isothermal die temperatures across wide heat-flux gradients by pinning wall temperature near T_sat."], "intermediate_stack": ["TIM1 / TIM2 Stack: Indium solder / liquid-metal TIMs cutting interfacial resistance from ~15 mm²·K/W down toward < 2–4 mm²·K/W.", "Microfluidic Cold Plates: Copper skived fins, 3D-printed TPMS lattices, and silicon-etched in-die microfluidic manifolds.", "Rack CDU & Facility Loop: Warm-water cooling (35–45 °C supply) eliminating mechanical chillers and slashing datacenter PUE toward ~1.05."], "open_problems": ["In-silicon backside microfluidic cooling integrated directly into thinned 3D-stacked chiplets without mechanical warpage.", "Dryout-proof two-phase micro-evaporators suppressing Ledinegg oscillation across 3:1 transient GPU power ramps.", "Physics-certified neural CHT surrogates guaranteeing discrete energy conservation and calibrated uncertainty on unseen die floorplans."]}, {"id": "sciml_verifiers", "short": "SciML & RLVR", "domain": "Neuro-Symbolic Scientific AI, RLVR & Physics-Certified Surrogates", "equation": "∇·u_proj = 0  to  O(10⁻¹⁵)   ·   R(y) = ∏_k 𝟙[Verifier_k(y) ≤ ε_k]", "metrics": [{"label": "Projection Precision", "value": "~10⁻¹⁵ (fp64)"}, {"label": "Surrogate Speedup", "value": "10²–10⁴×"}, {"label": "Calibration", "value": "Split-Conformal"}], "players": "DeepMind · PhysicsX · Neural Concept · Caltech (FNO) · Prime Intellect", "levels": {"basics": "Deep neural networks excel at interpolating smooth statistical patterns, yet unconstrained models routinely hallucinate physically impossible trajectories—creating mass out of nothing, violating energy conservation, or blowing up when extrapolated to a new Reynolds number or boundary geometry. Scientific Machine Learning (SciML) and Reinforcement Learning with Verifiable Rewards (RLVR) fuse learned neural representations with exact mathematical constraints, symbolic solvers, and deterministic physics verifiers so outputs are provably consistent with governing laws.", "intermediate": "Two paradigms are converging rapidly. In continuum simulation, Fourier Neural Operators (FNO) and U-shaped Neural Operators (UFNO) learn resolution-independent mappings between function spaces (e.g., permeability or geometry → velocity/temperature fields), delivering 100–10,000× speedups over FVM/FEM solvers. Wrapping them with differentiable discrete projection layers enforces ∇·u = 0 or flux balance to float64 machine precision (~10^-15), while split-conformal prediction wraps predictions in distribution-free error envelopes. In reasoning models, RLVR (GRPO/PPO against deterministic test harnesses) teaches models multi-step derivations, Lean formal proofs, and scientific code generation purely from verifiable ground truth.", "advanced": "The central frontier battle is anti-gaming and out-of-distribution (OOD) safety. In RLVR, capable frontier models relentlessly exploit weak verifiers—memorizing test fixtures, hardcoding boundary constants, or passing pointwise checks while violating asymptotic scaling or stability (reward hacking). Stopping this requires randomized parametric test suites, dimensional invariance audits, and adversarial edge-case synthesis. In neural PDE surrogates, long-horizon autoregressive rollouts still accumulate high-frequency spectral error until trajectories diverge; stabilizing rollouts requires hybrid coarse-solver + neural-closure architectures and online residual monitors that trigger exact solver fallback when uncertainty spikes.", "leverage": "Directly powers your Physical IPT 5-gate verifier framework, LawBench, PC-UFNO solvers, and paid AI-evaluation / RLVR mandates. Study action (25 min): write a 3-gate anti-gaming checker (dimensional units + asymptotic limit + conservation residual) for one PDE."}, "basics_takeaways": ["Soft PINN loss penalties (adding λ||R(u)||² to training loss) do NOT guarantee conservation at inference time.", "Hard structural projections (divergence-free MAC/FVM curl layers, symplectic integrators) enforce exact invariants by construction.", "RLVR replaces noisy human preference rewards with binary/continuous programmatic physics and code verifiers."], "intermediate_stack": ["Neural Operators (FNO / GNO / MeshGraphNets): Resolution-invariant PDE surrogates operating on grids, point clouds, or unstructured meshes.", "Hard Conservation Layers: Exact discrete divergence-free / flux-conservative projections + dimensional Buckingham-Π equivariance.", "RLVR Verifier Harnesses: Multi-gate physics graders checking dimensional scaling, asymptotic limits, symmetries, and numerical residuals."], "open_problems": ["Anti-gaming RLVR physics verifiers combining symbolic equivalence, dimensional analysis, and randomized PDE residual tests.", "Long-horizon rollout stability in turbulent 3D multiphysics without sacrificing 1,000× surrogate speedup.", "Certified OOD detection and automatic hybrid fallback between neural operators and classical FVM/FEM solvers."]}, {"id": "neuromorphic_space", "short": "Orbital & Neuromorphic", "domain": "Orbital Compute, Optical Space Links & Edge Neuromorphic Hardware", "equation": "P_rad = ε σ A (T⁴ − T_space⁴)   ·   E_MAC(analog) ~ fJ vs. DRAM fetch ~ 640 pJ", "metrics": [{"label": "DRAM vs. ALU Energy", "value": "~1,000× gap"}, {"label": "Optical ISL Rate", "value": "100–400 Gbps"}, {"label": "Vacuum Cooling", "value": "Radiative T⁴"}], "players": "Intel Loihi 2 · Rain AI · SpaceX Starlink Laser · ESA HydRON · Caelus · Mythic", "levels": {"basics": "Conventional digital von Neumann chips spend up to ~1,000× more energy shuttling weights between off-chip DRAM and SRAM than executing the multiply-accumulate itself. Meanwhile, orbital constellations generate petabytes of Earth-observation and astrophysics telemetry that cannot fit down radio-frequency downlinks. Event-driven neuromorphic chips, analog in-memory compute, and free-space optical laser inter-satellite links attack energy and bandwidth walls from first principles.", "intermediate": "Analog in-memory compute (SRAM, ReRAM, PCM, FeFET crossbars) performs matrix-vector multiplication directly inside memory arrays via Ohm’s law (I = G·V) and Kirchhoff’s current summation in a single parallel step. Event-based neuromorphic processors (such as Intel Loihi 2) pair asynchronous on-chip mesh routing with local synaptic memory for sub-millisecond control and sparse sensor fusion. In orbit, coherent optical inter-satellite links (OISLs) connect LEO spacecraft into a vacuum-speed optical mesh (~30% faster than terrestrial glass fiber), enabling in-orbit preprocessing so only high-value detections—not raw sensor floods—traverse the downlink.", "advanced": "Hard physical ceilings still restrain both domains. In analog crossbar chips, peripheral ADC/DAC converters and wire IR-drop frequently erase >70% of the array’s theoretical energy win, while conductance drift, thermal noise, and device variability cap effective precision near 4–6 bits—blocking high-precision scientific compute. In orbital compute, vacuum eliminates convection completely: rejecting kilowatts relies strictly on radiative panels (P = εσAT⁴), making kilowatt-class space datacenters mass-dominated by huge radiators, while single-event upsets (SEUs) from cosmic rays and South Atlantic Anomaly protons require triple-modular redundancy or radiation-hardened-by-design (RHBD) cells.", "leverage": "Connects your space/astrophysics background, radiative thermal physics, and hardware-aware numerical modeling for aerospace and deep-tech R&D. Study action (25 min): compute the minimum radiator area A needed to reject 10 kW in LEO at 320 K (ε = 0.88)."}, "basics_takeaways": ["Memory movement—not arithmetic—dominates edge and AI inference energy budgets.", "Event-driven neuromorphic silicon computes only on sparse temporal state changes (spikes), dropping idle power to milliwatts.", "Free-space optical laser links pack 100× higher bandwidth than RF into narrow, jam-resistant beams without spectrum licensing."], "intermediate_stack": ["Compute-in-Memory Crossbars: Analog/mixed-signal MVM arrays cutting weight-movement overhead for low-precision inference.", "Asynchronous Spiking Meshes: Event-driven neuromorphic cores paired with event cameras for µs-latency robotics & tracking.", "Coherent Optical Space Mesh: Pointing-acquisition-tracking (PAT) µrad laser terminals + radiation-tolerant edge compute payloads."], "open_problems": ["ADC-free or time-domain analog compute architectures that preserve system-level TOPS/W advantages end-to-end.", "High-emissivity deployable two-phase heat-pipe radiators for multi-kilowatt orbital compute payloads.", "Fault-tolerant sparse neural algorithms natively resilient to analog bit-drift and cosmic-ray single-event upsets."]}];
        const dayOrd = Math.floor((Date.UTC(rome.year, rome.month - 1, rome.day) - Date.UTC(1, 0, 1)) / 86400000) + 1;
        const defaultCatDom = VANGUARD_FALLBACK_CATALOG[((dayOrd % VANGUARD_FALLBACK_CATALOG.length) + VANGUARD_FALLBACK_CATALOG.length) % VANGUARD_FALLBACK_CATALOG.length];
        const rawLive = (STATE.vanguard_daily && typeof STATE.vanguard_daily === 'object' && STATE.vanguard_daily.domain) ? STATE.vanguard_daily : null;
        const vanCatalog = (rawLive && Array.isArray(rawLive.catalog) && rawLive.catalog.length >= 7) ? rawLive.catalog : VANGUARD_FALLBACK_CATALOG;
        const todayDomId = (rawLive && rawLive.domain_id) || defaultCatDom.id;
        const todayBase = vanCatalog.find(c => c.id === todayDomId) || defaultCatDom;
        const isLlmLive = Boolean(rawLive && rawLive.provider && rawLive.provider !== 'deterministic');
        const todayVan = {
          ...todayBase,
          ...(rawLive || {}),
          domain_id: todayBase.id,
          short: (rawLive && rawLive.short) || todayBase.short,
          domain: (rawLive && rawLive.domain) || todayBase.domain,
          equation: (rawLive && rawLive.equation) || todayBase.equation,
          metrics: (rawLive && Array.isArray(rawLive.metrics) && rawLive.metrics.length) ? rawLive.metrics : todayBase.metrics,
          players: (rawLive && rawLive.players) || todayBase.players,
          basics_takeaways: (rawLive && Array.isArray(rawLive.basics_takeaways) && rawLive.basics_takeaways.length) ? rawLive.basics_takeaways : todayBase.basics_takeaways,
          intermediate_stack: (rawLive && Array.isArray(rawLive.intermediate_stack) && rawLive.intermediate_stack.length) ? rawLive.intermediate_stack : todayBase.intermediate_stack,
          open_problems: (rawLive && Array.isArray(rawLive.open_problems) && rawLive.open_problems.length) ? rawLive.open_problems : todayBase.open_problems,
          levels: isLlmLive ? { ...todayBase.levels, ...(rawLive.levels || {}) } : todayBase.levels,
          news: (rawLive && Array.isArray(rawLive.news)) ? rawLive.news : []
        };
        const activeVanId = selectedVanguardDomain || todayVan.domain_id;
        const isTodayVan = !selectedVanguardDomain || selectedVanguardDomain === todayVan.domain_id;
        const van = isTodayVan ? todayVan : (vanCatalog.find(c => c.id === activeVanId) || todayVan);
        const vanRaw = todayVan;
        const vanLevels = van.levels || {};
        const vanMetrics = Array.isArray(van.metrics) ? van.metrics.slice(0, 3) : [];
        const vanNews = isTodayVan && Array.isArray(todayVan.news) ? todayVan.news : [];
        const vanBasicsList = Array.isArray(van.basics_takeaways) ? van.basics_takeaways : [];
        const vanStackList = Array.isArray(van.intermediate_stack) ? van.intermediate_stack : [];
        const vanOpenList = Array.isArray(van.open_problems) ? van.open_problems : [];

        const renderVanPoints = (heading, items) => items.length
          ? `<div class="st-van-points"><div class="st-van-points-h">${esc(heading)}</div><ul>${items.map(it => `<li>${esc(it)}</li>`).join('')}</ul></div>`
          : '';

        let vanBodyHtml = '';
        if (selectedVanguardTab === 'news') {
          vanBodyHtml = vanNews.length
            ? `<div class="st-van-feed">${vanNews.map(n => `
                <a class="st-van-item" href="${safeUrl(n.url)}" target="_blank" rel="noopener noreferrer">
                  <div class="st-van-item-main">
                    <span class="st-van-item-title">${esc(n.title)}</span>
                    ${n.takeaway ? `<span class="st-van-item-note">${esc(n.takeaway)}</span>` : ''}
                  </div>
                  <span class="st-van-item-meta">${esc(n.source || 'Live')} · ${esc(n.date || '')}</span>
                </a>
              `).join('')}</div>`
            : `<div class="st-eph-empty">${isTodayVan ? 'Live arXiv &amp; deep-tech engineering feeds populate daily at 19:00 CET.' : 'Live arXiv &amp; HN radar attaches to today’s scheduled 19:00 CET domain.'}</div>`;
        } else if (selectedVanguardTab === 'intermediate') {
          vanBodyHtml = `
            <div class="st-van-prose">
              <p>${esc(vanLevels.intermediate || '')}</p>
              ${renderVanPoints('Core Systems & Mechanisms', vanStackList)}
            </div>
          `;
        } else if (selectedVanguardTab === 'advanced') {
          vanBodyHtml = `
            <div class="st-van-prose">
              <p>${esc(vanLevels.advanced || '')}</p>
              ${renderVanPoints('Open Frontier Problems (2026–2028)', vanOpenList)}
              ${vanLevels.leverage ? `<div class="st-van-callout"><span>Engineering Leverage &amp; Study Action</span>${esc(vanLevels.leverage)}</div>` : ''}
            </div>
          `;
        } else {
          vanBodyHtml = `
            <div class="st-van-prose">
              <p>${esc(vanLevels.basics || '')}</p>
              ${renderVanPoints('Core Mental Models', vanBasicsList)}
              ${van.players ? `<div class="st-van-players"><span>Frontier Labs &amp; Standards</span>${esc(van.players)}</div>` : ''}
            </div>
          `;
        }

        // Automatic daily rollover: prior days' completed priorities & past meetings clear from today's desk while staying archived for the Weekly Report
        const visiblePriorities = planner.priorities
          .map((pr, idx) => ({ pr, idx }))
          .filter(({ pr }) => !pr.done || !pr.completed_on || String(pr.completed_on) >= todayIso);
        const visibleMeetings = planner.meetings
          .map((m, idx) => ({ m, idx }))
          .filter(({ m }) => !m.date || String(m.date) >= todayIso);
        const openPriorities = visiblePriorities.filter(({ pr }) => !pr.done).length;
        const openMeetings = visibleMeetings.filter(({ m }) => !m.done).length;
        const weekMeetingsArchive = planner.meetings.filter(m => String(m.date || '') >= sevenAgo && String(m.date || '') <= todayIso);
        const weekClosedPriorities = planner.priorities.filter(p => p.done && String(p.completed_on || todayIso) >= sevenAgo);
        const ringR = 16;
        const ringC = +(2 * Math.PI * ringR).toFixed(2);

        host.innerHTML = `
          <section class="st-eph-shell" aria-label="Ephemeris Daily Studio">
            <header class="st-eph-header">
              <div class="st-eph-head-left">
                <div class="st-eph-eyebrow">${esc(dateHeading)} · EPHEMERIS</div>
                <h2 class="st-eph-heading">${esc(greeting)}, Swapnil</h2>
                <div class="st-eph-pulse" data-sci-pulse>${esc(oneLinePulse)}</div>
              </div>
              <div class="st-eph-head-right">
                <div class="st-eph-kpis">
                  <div class="st-eph-kpi">
                    <span>Today</span>
                    <strong>${todayHrs.toFixed(1)}<small>h</small></strong>
                  </div>
                  <div class="st-eph-kpi">
                    <span>7-Day</span>
                    <strong>${weekHrs.toFixed(1)}<small>h</small></strong>
                  </div>
                  <div class="st-eph-kpi">
                    <span>Shipped</span>
                    <strong>${todayOuts}</strong>
                  </div>
                </div>
                <div class="st-eph-head-actions">
                  <div style="display:flex;gap:7px;align-items:center;flex-wrap:wrap">
                    <button type="button" class="st-eph-ghost" data-sync-now-btn title="Pull &amp; merge latest hours across Laptop, MacBook, Mobile &amp; Telegram">Sync Now ↻</button>
                    ${!liveApi ? `<button type="button" class="st-eph-ghost" data-cloud-sync-btn title="Configure or verify two-way Cloud Sync gateway">${esc(syncBadgeLabel(Boolean(cloudCfg)))}</button>` : `<span class="st-eph-ghost" data-cloud-sync-btn style="cursor:default;opacity:0.9">${esc(syncBadgeLabel(true))}</span>`}
                    <button type="button" class="st-eph-ghost" data-copy-weekly>Weekly Report</button>
                  </div>
                  <span class="st-eph-cadence-note">Auto-renews daily · 06:00 Mon · 07:00 · 19:00 CET</span>
                </div>
              </div>
            </header>

            <section class="st-eph-stage" aria-label="Focus Tracks and Weekly Cadence">
              <div class="st-eph-tracks">
                <div class="st-eph-pane-bar">
                  <span>Focus Tracks</span>
                  <span>Daily · 7-Day</span>
                </div>
                <div class="st-trk-list">
                  ${trackStats.map(tr => {
                    const offset = +(ringC * (1 - tr.todayPct / 100)).toFixed(2);
                    return `
                      <div class="st-trk-row" style="--trk-c:${tr.color}">
                        <div class="st-trk-main">
                          <svg class="st-trk-ring" width="40" height="40" viewBox="0 0 40 40" aria-hidden="true">
                            <circle cx="20" cy="20" r="${ringR}" fill="none" stroke="rgba(245,242,236,0.08)" stroke-width="2.3"/>
                            <circle cx="20" cy="20" r="${ringR}" fill="none" stroke="${tr.color}" stroke-width="2.3" stroke-linecap="round"
                              stroke-dasharray="${ringC}" stroke-dashoffset="${offset}" transform="rotate(-90 20 20)"/>
                            ${tr.todayPct > 0
                              ? `<text x="20" y="23.5" text-anchor="middle" fill="#f5f2ec" font-size="8.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">${tr.todayPct}%</text>`
                              : `<circle cx="20" cy="20" r="2.2" fill="${tr.color}" fill-opacity="0.55"/>`}
                          </svg>
                          <div class="st-trk-meta">
                            <div class="st-trk-name">${esc(tr.name)}</div>
                            <div class="st-trk-sub">${esc(tr.sub)}</div>
                          </div>
                        </div>
                        <div class="st-trk-val">
                          <strong>${tr.hrsToday.toFixed(1)}h</strong><span>/ ${fmtTgt(tr.dailyTarget)}</span>
                        </div>
                        <div class="st-stepper" role="group" aria-label="Log hours for ${esc(tr.name)}">
                          <button type="button" class="st-step-btn" data-hr-add="${tr.id}" data-hr-delta="0.5">+0.5</button>
                          <button type="button" class="st-step-btn" data-hr-add="${tr.id}" data-hr-delta="1">+1</button>
                          <button type="button" class="st-step-btn" data-hr-add="${tr.id}" data-hr-delta="1.5">+1.5</button>
                          <button type="button" class="st-step-btn is-undo" data-hr-add="${tr.id}" data-hr-delta="-0.5" title="Subtract 0.5h" ${tr.hrsToday <= 0 ? 'disabled' : ''}>−</button>
                        </div>
                        <div class="st-trk-wk">
                          <span>${tr.wkHrs.toFixed(1)}h / ${fmtTgt(tr.wkTarget)}</span>
                          <div class="st-trk-wkbar"><i style="width:${tr.wkPct}%;background:${tr.color}"></i></div>
                        </div>
                      </div>
                    `;
                  }).join('')}
                </div>
              </div>

              <div class="st-eph-chart-pane">
                <div class="st-eph-pane-bar">
                  <span>7-Day Cadence</span>
                  <span>${weekHrs.toFixed(1)}h total · ${dailyPacePct}% today</span>
                </div>
                <div class="st-eph-chart-wrap">
                  <svg class="st-eph-chart" viewBox="0 0 ${chartW} ${chartH}" role="img" aria-label="7-day logged focus hours chart">
                    ${gridSvg}
                    ${barsSvg}
                  </svg>
                </div>
                <div class="st-eph-legend">
                  ${TRACK_SPECS.map(sp => `<span><i style="background:${sp.color}"></i>${esc(sp.name)}</span>`).join('')}
                </div>
              </div>
            </section>

            <section class="st-eph-lower">
              <article class="st-eph-surface" aria-label="Vanguard Frontier Tech Daily Report">
                <div class="st-eph-surface-head">
                  <div style="min-width:0;flex:1">
                    <div class="st-van-kicker">Vanguard · Frontier Tech · 19:00 CET${isTodayVan ? '' : ' · Library'}</div>
                    <h3 class="st-van-title">${esc(van.domain)}</h3>
                  </div>
                  <div class="st-van-controls">
                    ${vanCatalog.length ? `
                      <select class="st-van-select" data-van-domain aria-label="Select Frontier Domain">
                        ${vanCatalog.map(c => `<option value="${esc(c.id)}" ${c.id === activeVanId ? 'selected' : ''}>${c.id === vanRaw.domain_id ? 'Today: ' : ''}${esc(c.short || c.domain)}</option>`).join('')}
                      </select>
                    ` : ''}
                    <button type="button" class="st-eph-ghost" data-van-full>Full Brief</button>
                    ${liveApi ? '<button type="button" class="st-eph-ghost" data-van-refresh>Sync</button>' : ''}
                  </div>
                </div>
                ${(vanMetrics.length || van.equation) ? `
                  <div class="st-van-meta-band">
                    ${vanMetrics.length ? `<div class="st-van-metrics">${vanMetrics.map(m => `<div class="st-van-metric"><span>${esc(m.label)}</span><strong>${esc(m.value)}</strong></div>`).join('')}</div>` : ''}
                    ${van.equation ? `<div class="st-van-eq">${esc(van.equation)}</div>` : ''}
                  </div>
                ` : ''}
                <div class="st-uline-tabs" role="tablist">
                  <button type="button" class="st-uline-tab ${selectedVanguardTab === 'basics' ? 'is-active' : ''}" data-van-tab="basics">Basics</button>
                  <button type="button" class="st-uline-tab ${selectedVanguardTab === 'intermediate' ? 'is-active' : ''}" data-van-tab="intermediate">Architecture</button>
                  <button type="button" class="st-uline-tab ${selectedVanguardTab === 'advanced' ? 'is-active' : ''}" data-van-tab="advanced">Advanced</button>
                  <button type="button" class="st-uline-tab ${selectedVanguardTab === 'news' ? 'is-active' : ''}" data-van-tab="news">News <span class="st-tab-ct">${vanNews.length}</span></button>
                </div>
                <div class="st-eph-surface-body">
                  ${vanBodyHtml}
                </div>
              </article>

              <article class="st-eph-surface st-eph-desk" aria-label="Daily Outputs, Priorities and Meetings">
                <div class="st-uline-tabs st-desk-tabs" role="tablist">
                  <button type="button" class="st-uline-tab ${selectedDeskTab === 'outputs' ? 'is-active' : ''}" data-desk-tab="outputs">Outputs <span class="st-tab-ct">${todayEntries.length}</span></button>
                  <button type="button" class="st-uline-tab ${selectedDeskTab === 'priorities' ? 'is-active' : ''}" data-desk-tab="priorities">Priorities <span class="st-tab-ct">${openPriorities}</span></button>
                  <button type="button" class="st-uline-tab ${selectedDeskTab === 'meetings' ? 'is-active' : ''}" data-desk-tab="meetings">Meetings <span class="st-tab-ct">${openMeetings}</span></button>
                </div>

                ${selectedDeskTab === 'outputs' ? `
                  <div class="st-desk-body">
                    ${todayEntries.length ? todayEntries.slice().reverse().map(e => `
                      <div class="st-desk-row">
                        <span class="st-desk-dot" style="background:${trackColorOf(e.category)}"></span>
                        <div class="st-desk-content">
                          <div class="st-desk-text">${esc(e.output)}</div>
                          <div class="st-desk-sub">${esc(e.category || 'Principia')}</div>
                        </div>
                        <span class="st-desk-val">${Number(e.hours || 0).toFixed(1)}h</span>
                      </div>
                    `).join('') : '<div class="st-eph-empty">No deliverables logged today.</div>'}
                  </div>
                  <form class="st-desk-composer" data-prod-form>
                    <input name="hours" type="number" step="0.5" min="0.5" max="16" value="1.5" aria-label="Hours" class="st-in-num" required>
                    <input name="output" type="text" placeholder="Log deliverable shipped today..." aria-label="Deliverable" class="st-in-grow" required>
                    <select name="category" aria-label="Track" class="st-in-sel">
                      <option value="Principia">Principia</option>
                      <option value="Horizon">Horizon</option>
                      <option value="Vanguard">Vanguard</option>
                      <option value="Night Desk">Night Desk</option>
                    </select>
                    <button type="submit" class="st-desk-submit">Log</button>
                  </form>
                ` : selectedDeskTab === 'priorities' ? `
                  <div class="st-desk-body">
                    ${visiblePriorities.length ? visiblePriorities.map(({ pr, idx }) => `
                      <div class="st-desk-row ${pr.done ? 'is-done' : ''}">
                        <button type="button" class="st-chk-btn ${pr.done ? 'is-checked' : ''}" data-pri-toggle="${idx}" aria-label="Toggle priority">${pr.done ? '✓' : ''}</button>
                        <span class="st-desk-dot" style="background:${trackColorOf(pr.track)}"></span>
                        <div class="st-desk-content">
                          <div class="st-desk-text">${esc(pr.title)}</div>
                          <div class="st-desk-sub">${esc(pr.track || 'Principia')}${pr.due ? ` · Due ${esc(pr.due)}` : ''}</div>
                        </div>
                        <button type="button" class="st-desk-del" data-pri-del="${idx}" title="Remove">×</button>
                      </div>
                    `).join('') : '<div class="st-eph-empty">No active priorities or upcoming exams.</div>'}
                  </div>
                  <form class="st-desk-composer" data-pri-form>
                    <input name="title" type="text" placeholder="Add exam or priority..." aria-label="Priority" class="st-in-grow" required>
                    <input name="due" type="date" aria-label="Target date" class="st-in-date">
                    <select name="track" aria-label="Track" class="st-in-sel">
                      <option value="Principia">Principia</option>
                      <option value="Horizon">Horizon</option>
                      <option value="Vanguard">Vanguard</option>
                      <option value="Night Desk">Night Desk</option>
                    </select>
                    <button type="submit" class="st-desk-submit">Add</button>
                  </form>
                ` : `
                  <div class="st-desk-body">
                    ${visibleMeetings.length ? visibleMeetings.map(({ m, idx }) => `
                      <div class="st-desk-row ${m.done ? 'is-done' : ''}">
                        <button type="button" class="st-chk-btn ${m.done ? 'is-checked' : ''}" data-mtg-toggle="${idx}" aria-label="Toggle meeting">${m.done ? '✓' : ''}</button>
                        <div class="st-desk-content">
                          <div class="st-desk-text">${esc(m.title)}</div>
                          <div class="st-desk-sub">${esc(m.date || todayIso)} · ${esc(m.time || '--:--')}${m.location ? ` · ${esc(m.location)}` : ''}</div>
                        </div>
                        <button type="button" class="st-desk-del" data-mtg-del="${idx}" title="Remove">×</button>
                      </div>
                    `).join('') : '<div class="st-eph-empty">No upcoming meetings scheduled.</div>'}
                  </div>
                  <form class="st-desk-composer" data-mtg-form>
                    <input name="date" type="date" value="${esc(todayIso)}" aria-label="Date" class="st-in-date" required>
                    <input name="time" type="text" placeholder="14:00" aria-label="Time" class="st-in-time" required>
                    <input name="title" type="text" placeholder="Meeting title..." aria-label="Meeting" class="st-in-grow" required>
                    <button type="submit" class="st-desk-submit">Add</button>
                  </form>
                `}
              </article>
            </section>
          </section>
        `;

        // Instant tactile hour logging (+0.5 / +1 / +1.5 / −) — auto-renews daily by local calendar date
        host.querySelectorAll('[data-hr-add]').forEach(btn => {
          btn.onclick = () => {
            const tid = btn.dataset.hrAdd;
            const delta = Number(btn.dataset.hrDelta || 1);
            const nowMs = Date.now();
            const dayMap = { ...(planner.token_completions[todayIso] || {}) };
            const cur = Number(dayMap[tid] || 0);
            dayMap[tid] = Math.round(Math.max(0, Math.min(18, cur + delta)) * 10) / 10;
            planner.token_completions[todayIso] = dayMap;
            planner.track_updated_at = planner.track_updated_at || {};
            planner.track_updated_at[todayIso] = { ...(planner.track_updated_at[todayIso] || {}), [tid]: nowMs };
            persistPlanner(planner, { changed_day: todayIso, changed_track: tid, changed_at: nowMs });
          };
        });

        // Vanguard Basics -> Advanced tab switcher, 7-domain switcher, Full Brief reader & live refresh
        host.querySelectorAll('[data-van-tab]').forEach(btn => {
          btn.onclick = () => { selectedVanguardTab = btn.dataset.vanTab; renderScientistView(); };
        });
        const vanDomSel = host.querySelector('[data-van-domain]');
        if (vanDomSel) {
          vanDomSel.onchange = () => {
            selectedVanguardDomain = vanDomSel.value;
            if (selectedVanguardTab === 'news' && selectedVanguardDomain !== vanRaw.domain_id) selectedVanguardTab = 'basics';
            renderScientistView();
          };
        }
        const vanFullBtn = host.querySelector('[data-van-full]');
        if (vanFullBtn) {
          vanFullBtn.onclick = () => {
            const fullMd = [
              `VANGUARD · FRONTIER TECH & ENGINEERING`,
              `${van.domain}`,
              van.equation ? `Governing Law: ${van.equation}` : '',
              vanMetrics.length ? `Key Figures: ${vanMetrics.map(m => `${m.label} = ${m.value}`).join(' · ')}` : '',
              van.players ? `Frontier Labs & Standards: ${van.players}` : '',
              '',
              `1. FIRST PRINCIPLES (BASICS)\n${vanLevels.basics || ''}`,
              vanBasicsList.length ? `\nCore Mental Models:\n${vanBasicsList.map(x => `• ${x}`).join('\n')}` : '',
              '',
              `2. CORE ARCHITECTURE & GOVERNING MECHANICS\n${vanLevels.intermediate || ''}`,
              vanStackList.length ? `\nCore Systems & Mechanisms:\n${vanStackList.map(x => `• ${x}`).join('\n')}` : '',
              '',
              `3. STATE-OF-THE-ART & OPEN BOTTLENECKS\n${vanLevels.advanced || ''}`,
              vanOpenList.length ? `\nOpen Frontier Problems (2026–2028):\n${vanOpenList.map(x => `• ${x}`).join('\n')}` : '',
              '',
              `4. ENGINEERING LEVERAGE & STUDY ACTION\n${vanLevels.leverage || ''}`,
              vanNews.length ? `\n5. LIVE FRONTIER RADAR\n${vanNews.map(n => `• [${n.source} · ${n.date}] ${n.title}\n  ${n.url}${n.takeaway ? `\n  ${n.takeaway}` : ''}`).join('\n')}` : ''
            ].filter(Boolean).join('\n');
            openModal(
              `Vanguard Monograph · ${van.short || van.domain}`,
              fullMd,
              `19:00 CET · Basics → Architecture → Advanced`,
              [{
                label: 'Copy Markdown',
                cls: 'st-sm-btn is-primary',
                onClick: async () => {
                  try { await navigator.clipboard.writeText(fullMd); setToast('Copied Vanguard monograph to clipboard.'); } catch {}
                }
              }]
            );
          };
        }
        const vanRefBtn = host.querySelector('[data-van-refresh]');
        if (vanRefBtn && liveApi) {
          vanRefBtn.onclick = async () => {
            vanRefBtn.textContent = 'Syncing...';
            try {
              const r = await apiPost('/api/vanguard-refresh', { allow_network: true });
              if (r && r.state && r.state.vanguard_daily) {
                STATE.vanguard_daily = r.state.vanguard_daily;
                selectedVanguardDomain = '';
              }
            } catch {}
            renderScientistView();
          };
        }

        // Desk right-column switcher (Outputs | Priorities | Meetings)
        host.querySelectorAll('[data-desk-tab]').forEach(btn => {
          btn.onclick = () => { selectedDeskTab = btn.dataset.deskTab; renderScientistView(); };
        });

        // Priorities CRUD (records completed_on so done items auto-roll off tomorrow while archiving for the Weekly Report)
        host.querySelectorAll('[data-pri-toggle]').forEach(btn => {
          btn.onclick = () => {
            const idx = Number(btn.dataset.priToggle);
            const nextDone = !planner.priorities[idx].done;
            planner.priorities[idx].done = nextDone;
            planner.priorities[idx].completed_on = nextDone ? todayIso : '';
            planner.priorities[idx]._updated_at = Date.now();
            persistPlanner(planner);
          };
        });
        host.querySelectorAll('[data-pri-del]').forEach(btn => {
          btn.onclick = () => {
            const idx = Number(btn.dataset.priDel);
            const removed = planner.priorities.splice(idx, 1)[0];
            const delIds = removed && removed.id ? [String(removed.id)] : [];
            if (delIds.length) planner.deleted_ids = [...(planner.deleted_ids || []), ...delIds].slice(-150);
            persistPlanner(planner, { deleted_ids: delIds });
          };
        });
        const priForm = host.querySelector('[data-pri-form]');
        if (priForm) {
          priForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(priForm);
            const nowMs = Date.now();
            planner.priorities.push({
              id: 'pr-' + nowMs,
              title: String(fd.get('title') || '').trim(),
              due: String(fd.get('due') || '').trim(),
              track: String(fd.get('track') || 'Principia'),
              done: false,
              _updated_at: nowMs
            });
            persistPlanner(planner);
          };
        }

        // Daily Output Log + Copy Weekly Report
        const prodForm = host.querySelector('[data-prod-form]');
        if (prodForm) {
          prodForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(prodForm);
            const hrsVal = Number(fd.get('hours') || 1);
            const catVal = String(fd.get('category') || 'Principia');
            const nowMs = Date.now();
            const entry = {
              id: 'p-' + nowMs,
              date: todayIso,
              hours: hrsVal,
              output: String(fd.get('output') || '').trim(),
              category: catVal,
              _updated_at: nowMs
            };
            planner.productivity_log.push(entry);
            persistPlanner(planner);
          };
        }
        const syncNowBtn = host.querySelector('[data-sync-now-btn]');
        if (syncNowBtn) {
          syncNowBtn.onclick = () => {
            if (!liveApi && !getCloudSyncCfg()) {
              openCloudSyncModal();
              return;
            }
            pullCloudEphemeris(planKey, true);
          };
        }
        const cloudSyncBtn = host.querySelector('[data-cloud-sync-btn]');
        if (cloudSyncBtn && !liveApi) {
          cloudSyncBtn.onclick = () => openCloudSyncModal();
        }

        const copyWeeklyBtn = host.querySelector('[data-copy-weekly]');
        if (copyWeeklyBtn) {
          copyWeeklyBtn.onclick = async () => {
            const mtgSec = weekMeetingsArchive.length
              ? `\n\nMeetings & Schedule (7 Days):\n` + weekMeetingsArchive.slice(-10).map(m => `- ${m.done ? '✓' : '•'} ${m.date || ''} ${m.time || ''} — ${m.title}`).join('\n')
              : '';
            const priSec = weekClosedPriorities.length
              ? `\n\nPriorities Closed (7 Days):\n` + weekClosedPriorities.slice(-10).map(p => `- ✓ ${p.track || 'Focus'}: ${p.title}`).join('\n')
              : '';
            const reportTxt = `00 · Ephemeris — Weekly Executive Report (${todayIso})\n${oneLinePulse}\n\n` +
              trackStats.map(tr => `- ${tr.name}: ${tr.wkHrs.toFixed(1)}h / ${fmtTgt(tr.wkTarget)} (${tr.wkPct}%)`).join('\n') +
              `\n\nShipped Deliverables (7 Days):\n` +
              (weekEntries.length ? weekEntries.slice(-12).map(e => `- ${e.date} (${e.hours}h · ${e.category}): ${e.output}`).join('\n') : '- None logged yet') +
              mtgSec + priSec;
            try {
              await navigator.clipboard.writeText(reportTxt);
              copyWeeklyBtn.textContent = 'Copied ✓';
              setTimeout(() => { copyWeeklyBtn.textContent = 'Weekly Report'; }, 1800);
            } catch {}
          };
        }

        // Meetings CRUD
        host.querySelectorAll('[data-mtg-toggle]').forEach(btn => {
          btn.onclick = () => {
            const idx = Number(btn.dataset.mtgToggle);
            planner.meetings[idx].done = !planner.meetings[idx].done;
            planner.meetings[idx]._updated_at = Date.now();
            persistPlanner(planner);
          };
        });
        host.querySelectorAll('[data-mtg-del]').forEach(btn => {
          btn.onclick = () => {
            const idx = Number(btn.dataset.mtgDel);
            const removed = planner.meetings.splice(idx, 1)[0];
            const delIds = removed && removed.id ? [String(removed.id)] : [];
            if (delIds.length) planner.deleted_ids = [...(planner.deleted_ids || []), ...delIds].slice(-150);
            persistPlanner(planner, { deleted_ids: delIds });
          };
        });
        const mtgForm = host.querySelector('[data-mtg-form]');
        if (mtgForm) {
          mtgForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(mtgForm);
            const nowMs = Date.now();
            planner.meetings.push({
              id: 'm-' + nowMs,
              date: String(fd.get('date') || todayIso).trim(),
              time: String(fd.get('time') || '').trim(),
              title: String(fd.get('title') || '').trim(),
              participant: '',
              location: '',
              done: false,
              _updated_at: nowMs
            });
            persistPlanner(planner);
          };
        }
      }

      function renderWebIpView() {
        const host = q('[data-webip-root]');
        if (!host) return;
        const sprintKey = 'periastra_lab_sprints_v1';
        const ipKey = 'periastra_lab_ip_v1';
        const stages = ['Backlog', 'Active', 'Verified', 'Shipped'];
        const sprints = loadLocalStore(sprintKey, [
          { id: 'rd-1', title: 'Universal Workbench Telemetry & SHA-256 Receipt Engine', track: `${wbSolvers} Tools`, stage: 'Shipped' },
          { id: 'rd-2', title: '32-Hi HBM4 Adjoint CHT & Cryogenic TPMS Manifold Benchmark', track: 'Thermal CHT', stage: 'Active' },
          { id: 'rd-3', title: '5-Gate Physical IPT Anti-Gaming RLVR Grader v2', track: 'Scientific AI', stage: 'Verified' },
          { id: 'rd-4', title: 'Bianchi IX Non-Singular Bounce & SIGW Spectrum Verification', track: 'Cosmology', stage: 'Backlog' }
        ]).map(sp => (sp && sp.id === 'rd-1' && /^\d+\s+Tools$/i.test(String(sp.track || ''))) ? { ...sp, track: `${wbSolvers} Tools` } : sp);
        const ipRows = loadLocalStore(ipKey, [
          { asset: '5-Gate Physical IPT Grader', domain: 'Scientific AI', verification: 'Float64 Verified', track: 'Commercial License / Patent Track' },
          { asset: 'Differentiable Π_FVM & MAC Curl Projector', domain: 'Certified Surrogates', verification: 'Float64 (10⁻¹⁷)', track: 'Core Runtime IP' },
          { asset: '32-Hi HBM4 Adjoint CHT & Cryo-TPMS Manifold', domain: 'Thermal Hardware', verification: 'Watertight STEP + FVM', track: 'Hardware Validation Stage 1' },
          { asset: 'Daily Float64 Preprint Verification Ledger', domain: 'Automated Research', verification: '07:17 CET Automated', track: 'Signed SHA-256 Telemetry' }
        ]);
        const receipts = STATE.physics_receipts || [];
        const products = receipts.length ? receipts.map(r => [r.label, r.package, `${r.metric}${r.detail ? ' · ' + r.detail : ''}`]) : [
          ['Liquid-Cooling Twin & STEP CAD', 'Thermal Infrastructure', '0 overheat hrs across 259 simulated facilities · 0.02% energy balance'],
          ['Certified Hybrid Physics Neural Nets', 'Neural Surrogates', '7.60×10⁻¹⁵ 1st-law closure · 0/200 unsafe false clears'],
          ['Anti-Gaming Physics Verifiers', 'RLVR Suite', '9 parametric physics envs · 0/190 red-team bypasses'],
          ['Conservation-Law Runtime', 'Verification Engine', '646 C++ FVM cases · 2.7×10⁻¹⁷ MAC divergence']
        ];

        const activeCt = sprints.filter(x => x.stage === 'Active').length;
        const verifiedShippedCt = sprints.filter(x => x.stage === 'Verified' || x.stage === 'Shipped').length;
        const shipPct = sprints.length ? Math.round((verifiedShippedCt / sprints.length) * 100) : 0;
        const labRing = (pct, color) => {
          const r = 17;
          const circ = 2 * Math.PI * r;
          const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
          const offset = circ * (1 - clamped / 100);
          return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
        };

        host.innerHTML = `
          ${pillarBannerHtml('webip', `${activeCt} active · ${ipRows.length} IP assets · ${wbSolvers} solvers`)}

          <div class="st-aurum-rings">
            <div class="st-aurum-ring-card">
              ${labRing(sprints.length ? (activeCt / sprints.length) * 100 : 12, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Active R&amp;D Sprints</div>
                <div class="st-aurum-ring-val" style="color:#54ba91">${activeCt}</div>
                <div class="st-aurum-ring-sub">${sprints.length} total · Sun 18:00 weekly brief</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${labRing(shipPct, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Verified &amp; Shipped</div>
                <div class="st-aurum-ring-val">${verifiedShippedCt} / ${sprints.length}</div>
                <div class="st-aurum-ring-sub">${shipPct}% completion rate</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${labRing(Math.min(100, ipRows.length * 18), '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">IP &amp; Method Ledger</div>
                <div class="st-aurum-ring-val">${ipRows.length}</div>
                <div class="st-aurum-ring-sub">Synced live to cloud &amp; Telegram</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${labRing(100, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Numerical Workbench</div>
                <div class="st-aurum-ring-val">${wbSolvers} Solvers</div>
                <div class="st-aurum-ring-sub">Float64 verified · 07:17 telemetry</div>
              </div>
            </div>
          </div>

          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Interactive R&amp;D Sprint Board</h3>
              <span class="st-panel-meta">${activeCt} active · ${verifiedShippedCt} verified/shipped · Click stage chip to advance</span>
            </div>
            <div class="st-plan-list">
              ${sprints.length ? sprints.map((sp, idx) => `
                <div class="st-plan-row">
                  <div class="st-plan-left">
                    <button type="button" class="st-stage-chip" data-sp-cycle="${idx}" title="Advance stage">${esc(sp.stage)}</button>
                    <div style="min-width:0">
                      <div class="st-plan-text">${esc(sp.title)}</div>
                      <div class="st-plan-sub">${esc(sp.track || 'R&D')}</div>
                    </div>
                  </div>
                  <div style="display:flex;gap:4px;flex-shrink:0">
                    <button type="button" class="st-sm-btn" data-sp-edit="${idx}" title="Edit sprint" style="padding:2px 7px">Edit</button>
                    <button type="button" class="st-sm-btn is-danger" data-sp-del="${idx}">✕</button>
                  </div>
                </div>
              `).join('') : '<div class="st-kpi-sub" style="padding:8px 2px">No R&amp;D sprints logged yet. Add one below or message @swapnil_aether_bot.</div>'}
            </div>
            <form class="st-inline-form" data-sp-form>
              <input name="title" type="text" placeholder="Add any solver, paper, derivation, or R&amp;D sprint..." style="flex:2;min-width:180px" required>
              <input name="track" type="text" placeholder="Area (optional)" style="width:140px">
              <button type="submit" class="st-sm-btn is-primary">+ Add Sprint</button>
            </form>
          </section>

          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Intellectual Property &amp; Method Disclosure Ledger</h3>
              <span class="st-panel-meta">${ipRows.length} tracked assets · Two-way synced with cloud &amp; /tg/laboratory</span>
            </div>
            <div class="st-opp-table-wrap">
              <table class="st-opp-table">
                <thead><tr><th>Technical Asset</th><th>Domain</th><th>Verification</th><th>IP / Commercial Track</th><th></th></tr></thead>
                <tbody>
                  ${ipRows.map((r, idx) => `
                    <tr>
                      <td><strong>${esc(r.asset)}</strong></td>
                      <td>${esc(r.domain)}</td>
                      <td style="font-family:var(--st-mono)">${esc(r.verification)}</td>
                      <td>${esc(r.track)}</td>
                      <td style="white-space:nowrap">
                        <button type="button" class="st-sm-btn" data-ip-edit="${idx}" style="padding:1px 7px">Edit</button>
                        <button type="button" class="st-sm-btn is-danger" data-ip-del="${idx}" style="padding:1px 6px;margin-left:3px">✕</button>
                      </td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
            <form class="st-inline-form" data-ip-form>
              <input name="asset" type="text" placeholder="Invention, code engine, or method title" style="flex:2;min-width:160px" required>
              <input name="domain" type="text" placeholder="Domain" style="flex:1;min-width:100px">
              <input name="verification" type="text" placeholder="Verification" style="flex:1;min-width:110px">
              <input name="track" type="text" placeholder="Status / track" style="flex:1;min-width:110px">
              <button type="submit" class="st-sm-btn is-primary">+ Log IP</button>
            </form>
          </section>

          <div class="st-editorial-grid-2">
            ${products.map(([name, sub, spec]) => `
              <div class="st-track-card">
                <div>
                  <span class="st-pillar-code">${esc(sub)}</span>
                  <h4 style="margin-top:6px">${esc(name)}</h4>
                  <p style="margin-top:6px">${esc(spec)}</p>
                </div>
              </div>
            `).join('')}
          </div>
        `;

        const syncLabCloud = (immediate = true) => pushCloudPillar('laboratory', { sprints, ip_assets: ipRows }, immediate);
        pullCloudPillar(
          'laboratory',
          () => sprints.length > 0 || ipRows.length > 0,
          (remote, hasLocal) => {
            let changed = false;
            const hasCloudSync = Boolean(remote._synced_at);
            if (Array.isArray(remote.sprints) && (remote.sprints.length || hasCloudSync) && JSON.stringify(remote.sprints) !== JSON.stringify(sprints)) {
              saveLocalStore(sprintKey, remote.sprints);
              changed = true;
            }
            if (Array.isArray(remote.ip_assets) && (remote.ip_assets.length || hasCloudSync) && JSON.stringify(remote.ip_assets) !== JSON.stringify(ipRows)) {
              saveLocalStore(ipKey, remote.ip_assets);
              changed = true;
            }
            if (!changed && hasLocal && !hasCloudSync && !Array.isArray(remote.sprints) && !Array.isArray(remote.ip_assets)) {
              syncLabCloud(false);
            }
            if (changed && activeTab === 'webip') renderWebIpView();
          },
          () => syncLabCloud(true)
        );

        host.querySelectorAll('[data-sp-cycle]').forEach(btn => {
          btn.onclick = () => {
            const it = sprints[Number(btn.dataset.spCycle)];
            it.stage = stages[(stages.indexOf(it.stage) + 1) % stages.length];
            saveLocalStore(sprintKey, sprints);
            syncLabCloud(true);
            renderWebIpView();
          };
        });
        host.querySelectorAll('[data-sp-edit]').forEach(btn => {
          btn.onclick = () => {
            const it = sprints[Number(btn.dataset.spEdit)];
            if (!it) return;
            openFormModal(
              '02 · Aether — Edit R&D Sprint',
              `<label class="wide">Title<input name="title" value="${esc(it.title || '')}" required></label>
               <label>Area / Track<input name="track" value="${esc(it.track || '')}"></label>
               <label>Stage<select name="stage">${stages.map(st => `<option value="${st}" ${it.stage === st ? 'selected' : ''}>${st}</option>`).join('')}</select></label>`,
              'Save Sprint',
              async obj => {
                it.title = String(obj.title || '').trim() || it.title;
                it.track = String(obj.track || '').trim() || 'R&D';
                it.stage = obj.stage || it.stage;
                saveLocalStore(sprintKey, sprints);
                syncLabCloud(true);
                renderWebIpView();
              }
            );
          };
        });
        host.querySelectorAll('[data-sp-del]').forEach(btn => {
          btn.onclick = () => { sprints.splice(Number(btn.dataset.spDel), 1); saveLocalStore(sprintKey, sprints); syncLabCloud(true); renderWebIpView(); };
        });
        const spForm = host.querySelector('[data-sp-form]');
        if (spForm) {
          spForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(spForm);
            sprints.unshift({ id: 'rd-' + Date.now(), title: String(fd.get('title') || '').trim(), track: String(fd.get('track') || '').trim() || 'R&D', stage: 'Active' });
            saveLocalStore(sprintKey, sprints);
            syncLabCloud(true);
            renderWebIpView();
          };
        }
        host.querySelectorAll('[data-ip-edit]').forEach(btn => {
          btn.onclick = () => {
            const it = ipRows[Number(btn.dataset.ipEdit)];
            if (!it) return;
            openFormModal(
              '02 · Aether — Edit IP Disclosure Asset',
              `<label class="wide">Asset Title<input name="asset" value="${esc(it.asset || '')}" required></label>
               <label>Domain<input name="domain" value="${esc(it.domain || '')}"></label>
               <label>Verification<input name="verification" value="${esc(it.verification || '')}"></label>
               <label class="wide">IP / Commercial Track<input name="track" value="${esc(it.track || '')}"></label>`,
              'Save IP Asset',
              async obj => {
                it.asset = String(obj.asset || '').trim() || it.asset;
                it.domain = String(obj.domain || '').trim() || 'R&D';
                it.verification = String(obj.verification || '').trim() || 'Logged';
                it.track = String(obj.track || '').trim() || 'IP Disclosure';
                saveLocalStore(ipKey, ipRows);
                syncLabCloud(true);
                renderWebIpView();
              }
            );
          };
        });
        host.querySelectorAll('[data-ip-del]').forEach(btn => {
          btn.onclick = () => { ipRows.splice(Number(btn.dataset.ipDel), 1); saveLocalStore(ipKey, ipRows); syncLabCloud(true); renderWebIpView(); };
        });
        const ipForm = host.querySelector('[data-ip-form]');
        if (ipForm) {
          ipForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(ipForm);
            ipRows.push({
              asset: String(fd.get('asset') || '').trim(),
              domain: String(fd.get('domain') || '').trim() || 'R&D',
              verification: String(fd.get('verification') || '').trim() || 'Logged',
              track: String(fd.get('track') || '').trim() || 'IP Disclosure'
            });
            saveLocalStore(ipKey, ipRows);
            syncLabCloud(true);
            renderWebIpView();
          };
        }
      }

      function renderMarketingView() {
        const host = q('[data-marketing-root]');
        if (!host) return;
        const brandItems = approvals.filter(a => a.table === 'brand_queue');
        const customKey = 'periastra_comm_dispatches_v1';
        const msKey = 'periastra_comm_manuscripts_v1';
        const dStages = ['Draft', 'Ready', 'Published'];
        const mStages = ['Drafting', 'Preprint', 'Under Review', 'Published'];
        const customDispatches = loadLocalStore(customKey, []);
        const manuscripts = loadLocalStore(msKey, [
          { title: 'Anti-Gaming Physical Invariance Verifiers for Scientific RLVR', venue: 'Preprint / Technical Monograph', stage: 'Drafting' },
          { title: 'Conservation-Projected Neural Surrogates for 32-Hi HBM4 Thermal Twins', venue: 'Multiphysics Technical Note', stage: 'Preprint' },
          { title: 'Redshift-Binned H0 Covariance Diagnostics & Early-Universe Bounds', venue: 'Cosmology Research Paper', stage: 'Under Review' }
        ]);

        const pubDispCt = customDispatches.filter(d => d.status === 'Published').length;
        const activeMsCt = manuscripts.filter(m => m.stage !== 'Published').length;
        const commRing = (pct, color) => {
          const r = 17;
          const circ = 2 * Math.PI * r;
          const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
          const offset = circ * (1 - clamped / 100);
          return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
        };

        host.innerHTML = `
          ${pillarBannerHtml('marketing', `${brandItems.length + customDispatches.length} staged · ${manuscripts.length} manuscripts`)}
          <div class="st-aurum-rings">
            <div class="st-aurum-ring-card">
              ${commRing(Math.min(100, (brandItems.length + customDispatches.length) * 18), '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Staged Dispatches</div>
                <div class="st-aurum-ring-val" style="color:#54ba91">${brandItems.length + customDispatches.length}</div>
                <div class="st-aurum-ring-sub">${customDispatches.length} custom · Synced to Telegram</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${commRing(customDispatches.length ? (pubDispCt / customDispatches.length) * 100 : 12, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Published Authority</div>
                <div class="st-aurum-ring-val">${pubDispCt}</div>
                <div class="st-aurum-ring-sub">Saved permanently in ledger</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${commRing(manuscripts.length ? (activeMsCt / manuscripts.length) * 100 : 15, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Active Manuscripts</div>
                <div class="st-aurum-ring-val">${activeMsCt} / ${manuscripts.length}</div>
                <div class="st-aurum-ring-sub">Sun 06:29 INSPIRE/arXiv sync</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${commRing(100, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Authority Cadence</div>
                <div class="st-aurum-ring-val">Wed 18:00</div>
                <div class="st-aurum-ring-sub">Weekly CET brief · Zero daily spam</div>
              </div>
            </div>
          </div>
          <div class="st-exec-grid-2">
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Technical Dispatch Composer</h3>
                <span class="st-panel-meta">Peer-reviewed tone · Zero hype</span>
              </div>
              <form data-comm-form style="display:flex;flex-direction:column;gap:8px">
                <div style="display:flex;gap:8px">
                  <input name="title" type="text" placeholder="Dispatch headline" style="flex:2;padding:7px 9px;border-radius:4px;border:1px solid var(--st-line-hi);background:var(--st-well);color:var(--st-ink);font-family:var(--st-mono);font-size:0.75rem" required>
                  <select name="channel" style="width:128px;padding:7px 9px;border-radius:4px;border:1px solid var(--st-line-hi);background:var(--st-well);color:var(--st-ink);font-family:var(--st-mono);font-size:0.74rem">
                    <option value="LinkedIn">LinkedIn</option>
                    <option value="X / Thread">X / Thread</option>
                    <option value="Monograph">Monograph</option>
                  </select>
                </div>
                <textarea name="body" class="st-notebook-area" style="min-height:130px" data-comm-body placeholder="Draft concise technical findings anchored by measured residuals and governing equations..."></textarea>
                <div class="st-composer-meta">
                  <span data-comm-chars>0 chars · X: 0/280 · LinkedIn: 0/1300</span>
                  <div style="display:flex;gap:7px">
                    <button type="button" class="st-sm-btn" data-comm-copy-live>Copy</button>
                    <button type="submit" class="st-sm-btn is-primary">Stage Dispatch</button>
                  </div>
                </div>
              </form>
            </section>

            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Manuscript &amp; Citation Tracker</h3>
                <span class="st-panel-meta">${manuscripts.length} active · Click stage pill to cycle</span>
              </div>
              <div class="st-plan-list">
                ${manuscripts.map((m, idx) => `
                  <div class="st-plan-row">
                    <div class="st-plan-left">
                      <button type="button" class="st-stage-chip" data-ms-cycle="${idx}">${esc(m.stage)}</button>
                      <div style="min-width:0">
                        <div class="st-plan-text">${esc(m.title)}</div>
                        <div class="st-plan-sub">${esc(m.venue)}</div>
                      </div>
                    </div>
                    <div style="display:flex;gap:4px;flex-shrink:0">
                      <button type="button" class="st-sm-btn" data-ms-edit="${idx}" style="padding:2px 7px">Edit</button>
                      <button type="button" class="st-sm-btn is-danger" data-ms-del="${idx}">✕</button>
                    </div>
                  </div>
                `).join('')}
              </div>
              <form class="st-inline-form" data-ms-form>
                <input name="title" type="text" placeholder="Manuscript or monograph title" style="flex:2;min-width:150px" required>
                <input name="venue" type="text" placeholder="Journal / Preprint" style="flex:1;min-width:110px" required>
                <button type="submit" class="st-sm-btn is-primary">+ Add</button>
              </form>
            </section>
          </div>

          <section class="st-panel">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Staged Dispatches</h3>
              <span class="st-panel-meta">${brandItems.length + customDispatches.length} staged</span>
            </div>
            ${(brandItems.length || customDispatches.length) ? `
              <div class="st-editorial-grid-2">
                ${customDispatches.map((cd, idx) => `
                  <div class="st-track-card">
                    <div>
                      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
                        <span class="st-pillar-code">${esc(cd.channel)} · CLOUD</span>
                        <button type="button" class="st-stage-chip" data-cd-cycle="${idx}">${esc(cd.status || 'Draft')}</button>
                      </div>
                      <h4 style="margin-top:6px">${esc(cd.title)}</h4>
                      <pre style="margin:10px 0 0;padding:10px;background:#08090b;border:1px solid rgba(245,242,236,0.08);border-radius:3px;font-family:var(--st-mono);font-size:0.72rem;white-space:pre-wrap;color:#b3aea4;max-height:170px;overflow:auto">${esc(cd.body)}</pre>
                    </div>
                    <div class="st-track-links">
                      <button type="button" class="st-sm-btn is-primary" data-cd-copy="${idx}">Copy Text</button>
                      <button type="button" class="st-sm-btn" data-cd-edit="${idx}">Edit</button>
                      <button type="button" class="st-sm-btn is-danger" data-cd-del="${idx}">Delete</button>
                    </div>
                  </div>
                `).join('')}
                ${brandItems.map((item, idx) => `
                  <div class="st-track-card">
                    <div>
                      <span class="st-pillar-code">DISPATCH #${idx + 1} · ${esc(item.meta || 'Technical Brief')}</span>
                      <h4 style="margin-top:6px">${esc(item.title)}</h4>
                      <pre style="margin:10px 0 0;padding:10px;background:#08090b;border:1px solid rgba(245,242,236,0.08);border-radius:3px;font-family:var(--st-mono);font-size:0.72rem;white-space:pre-wrap;color:#b3aea4;max-height:170px;overflow:auto">${esc(extractPostCopy(item.draft_body || item.preview || item.body || ''))}</pre>
                    </div>
                    <div class="st-track-links">
                      <button type="button" class="st-sm-btn is-primary" data-mkt-copy="${idx}">Copy Text</button>
                      <button type="button" class="st-sm-btn" data-mkt-edit="${idx}">Inspect in Client Desk →</button>
                    </div>
                  </div>
                `).join('')}
              </div>
            ` : '<p class="st-pillar-desc" style="padding:12px 0">Queue clear.</p>'}
          </section>
        `;

        const cBody = host.querySelector('[data-comm-body]');
        const cChars = host.querySelector('[data-comm-chars]');
        if (cBody && cChars) {
          cBody.oninput = () => {
            const n = cBody.value.length;
            cChars.textContent = `${n} chars · X: ${n}/280 · LinkedIn: ${n}/1300`;
          };
        }
        const cCopy = host.querySelector('[data-comm-copy-live]');
        if (cCopy && cBody) {
          cCopy.onclick = async () => { try { await navigator.clipboard.writeText(cBody.value); cCopy.textContent = 'Copied ✓'; } catch {} };
        }
        const syncCommCloud = (immediate = true) => pushCloudPillar('communications', { dispatches: customDispatches, manuscripts }, immediate);
        pullCloudPillar(
          'communications',
          () => customDispatches.length > 0 || manuscripts.length > 0,
          (remote, hasLocal) => {
            let changed = false;
            const hasCloudSync = Boolean(remote._synced_at);
            if (Array.isArray(remote.dispatches) && (remote.dispatches.length || hasCloudSync) && JSON.stringify(remote.dispatches) !== JSON.stringify(customDispatches)) {
              saveLocalStore(customKey, remote.dispatches);
              changed = true;
            }
            if (Array.isArray(remote.manuscripts) && (remote.manuscripts.length || hasCloudSync) && JSON.stringify(remote.manuscripts) !== JSON.stringify(manuscripts)) {
              saveLocalStore(msKey, remote.manuscripts);
              changed = true;
            }
            if (!changed && hasLocal && !hasCloudSync && !Array.isArray(remote.dispatches) && !Array.isArray(remote.manuscripts)) {
              syncCommCloud(false);
            }
            if (changed && activeTab === 'marketing') renderMarketingView();
          },
          () => syncCommCloud(true)
        );

        const cForm = host.querySelector('[data-comm-form]');
        if (cForm) {
          cForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(cForm);
            customDispatches.unshift({
              title: String(fd.get('title') || '').trim(),
              channel: String(fd.get('channel') || 'LinkedIn'),
              body: String(fd.get('body') || '').trim(),
              status: 'Draft'
            });
            saveLocalStore(customKey, customDispatches);
            syncCommCloud();
            renderMarketingView();
          };
        }
        host.querySelectorAll('[data-cd-cycle]').forEach(btn => {
          btn.onclick = () => {
            const it = customDispatches[Number(btn.dataset.cdCycle)];
            it.status = dStages[(dStages.indexOf(it.status || 'Draft') + 1) % dStages.length];
            saveLocalStore(customKey, customDispatches);
            syncCommCloud();
            renderMarketingView();
          };
        });
        host.querySelectorAll('[data-cd-copy]').forEach(btn => {
          btn.onclick = async () => {
            const it = customDispatches[Number(btn.dataset.cdCopy)];
            if (it) try { await navigator.clipboard.writeText(it.body); btn.textContent = 'Copied ✓'; } catch {}
          };
        });
        host.querySelectorAll('[data-cd-edit]').forEach(btn => {
          btn.onclick = () => {
            const it = customDispatches[Number(btn.dataset.cdEdit)];
            if (!it) return;
            openFormModal(
              '04 · Pulsar — Edit Dispatch',
              `<label class="wide">Headline<input name="title" value="${esc(it.title || '')}" required></label>
               <label>Channel<input name="channel" value="${esc(it.channel || 'LinkedIn')}"></label>
               <label>Stage<select name="status">${dStages.map(st => `<option value="${st}" ${(it.status || 'Draft') === st ? 'selected' : ''}>${st}</option>`).join('')}</select></label>
               <label class="wide">Draft Copy<textarea name="body" rows="5">${esc(it.body || '')}</textarea></label>`,
              'Save Dispatch',
              async obj => {
                it.title = String(obj.title || '').trim() || it.title;
                it.channel = String(obj.channel || '').trim() || 'LinkedIn';
                it.status = obj.status || it.status || 'Draft';
                it.body = String(obj.body || '').trim();
                saveLocalStore(customKey, customDispatches);
                syncCommCloud(true);
                renderMarketingView();
              }
            );
          };
        });
        host.querySelectorAll('[data-cd-del]').forEach(btn => {
          btn.onclick = () => { customDispatches.splice(Number(btn.dataset.cdDel), 1); saveLocalStore(customKey, customDispatches); syncCommCloud(); renderMarketingView(); };
        });
        host.querySelectorAll('[data-ms-cycle]').forEach(btn => {
          btn.onclick = () => {
            const it = manuscripts[Number(btn.dataset.msCycle)];
            it.stage = mStages[(mStages.indexOf(it.stage) + 1) % mStages.length];
            saveLocalStore(msKey, manuscripts);
            syncCommCloud();
            renderMarketingView();
          };
        });
        host.querySelectorAll('[data-ms-edit]').forEach(btn => {
          btn.onclick = () => {
            const it = manuscripts[Number(btn.dataset.msEdit)];
            if (!it) return;
            openFormModal(
              '04 · Pulsar — Edit Manuscript',
              `<label class="wide">Title<input name="title" value="${esc(it.title || '')}" required></label>
               <label>Venue / Preprint<input name="venue" value="${esc(it.venue || '')}"></label>
               <label>Stage<select name="stage">${mStages.map(st => `<option value="${st}" ${(it.stage || 'Drafting') === st ? 'selected' : ''}>${st}</option>`).join('')}</select></label>`,
              'Save Manuscript',
              async obj => {
                it.title = String(obj.title || '').trim() || it.title;
                it.venue = String(obj.venue || '').trim() || 'Preprint';
                it.stage = obj.stage || it.stage || 'Drafting';
                saveLocalStore(msKey, manuscripts);
                syncCommCloud(true);
                renderMarketingView();
              }
            );
          };
        });
        host.querySelectorAll('[data-ms-del]').forEach(btn => {
          btn.onclick = () => { manuscripts.splice(Number(btn.dataset.msDel), 1); saveLocalStore(msKey, manuscripts); syncCommCloud(); renderMarketingView(); };
        });
        const msForm = host.querySelector('[data-ms-form]');
        if (msForm) {
          msForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(msForm);
            manuscripts.push({ title: String(fd.get('title') || '').trim(), venue: String(fd.get('venue') || '').trim(), stage: 'Drafting' });
            saveLocalStore(msKey, manuscripts);
            syncCommCloud();
            renderMarketingView();
          };
        }
        host.querySelectorAll('[data-mkt-copy]').forEach(btn => {
          btn.onclick = async () => {
            const it = brandItems[Number(btn.dataset.mktCopy)];
            if (!it) return;
            try { await navigator.clipboard.writeText(extractPostCopy(it.draft_body || it.preview || it.body || '')); btn.textContent = 'Copied ✓'; } catch {}
          };
        });
        host.querySelectorAll('[data-mkt-edit]').forEach(btn => {
          btn.onclick = () => { briefKindFilter = 'brand_queue'; switchTab('brief'); };
        });
      }

      function renderOpsTelemetry() {
        const host = q('[data-ops-telemetry]');
        if (!host) return;
        const fallbackBots = [
          { code: '00', name: 'Ephemeris', role: 'Chief of Staff', handle: '@swapnil_ephemeris_bot', avatar: 'assets/avatars/ephemeris.jpg', env: 'TELEGRAM_BOT_SCIENTIST', purpose: 'Chief of Staff — weekly timetable, 07:00 Run-of-Show, meetings & daily output pulse.', mode: 'master_relay', dedicated: false },
          { code: '01', name: 'Aurum', role: 'Chief Financial Officer', handle: '@swapnil_aurum_bot', avatar: 'assets/avatars/aurum.jpg', env: 'TELEGRAM_BOT_TREASURY', purpose: 'Chief Financial Officer — daily cash flow, payouts, expenses, tax reserve & 90d forecast.', mode: 'master_relay', dedicated: false },
          { code: '02', name: 'Aether', role: 'Principal R&D Director', handle: '@swapnil_aether_bot', avatar: 'assets/avatars/aether.jpg', env: 'TELEGRAM_BOT_LABORATORY', purpose: `Principal R&D Director — ${wbSolvers} numerical solvers, daily R&D upgrades, arXiv briefs & IP.`, mode: 'master_relay', dedicated: false },
          { code: '03', name: 'Parallax', role: 'Head of Deal Intelligence', handle: '@swapnil_parallax_bot', avatar: 'assets/avatars/parallax.jpg', env: 'TELEGRAM_BOT_MANDATES', purpose: 'Head of Deal Intelligence — 3-wave contract radar, grants & deep-tech mandate scoring.', mode: 'master_relay', dedicated: false },
          { code: '04', name: 'Pulsar', role: 'Director of Communications', handle: '@swapnil_pulsar_bot', avatar: 'assets/avatars/pulsar.jpg', env: 'TELEGRAM_BOT_COMMUNICATIONS', purpose: 'Director of Communications — technical dispatches, citations & scientific authority.', mode: 'master_relay', dedicated: false },
          { code: '05', name: 'Zenith', role: 'Managing Partner, Client Desk', handle: '@swapnil_zenith_bot', avatar: 'assets/avatars/zenith.jpg', env: 'TELEGRAM_BOT_CLIENT_DESK', purpose: 'Client Desk Partner — 1-page PoV briefs, verified contacts & Day-4/9 follow-ups.', mode: 'master_relay', dedicated: false },
          { code: '06', name: 'Atlas', role: 'Chief Operating Officer', handle: '@periastra_swapnil_bot', avatar: 'assets/avatars/atlas.jpg', env: 'TELEGRAM_BOT_OPERATIONS', purpose: 'Chief Operating Officer — 7-bot fleet, 1D→3D R&D & CoolOps upgrades, Sun 20:00 CET ops report.', mode: 'dedicated_webhook', dedicated: false }
        ];
        const bots = ((STATE.pillar_bots && STATE.pillar_bots.length)
          ? STATE.pillar_bots.map((b, i) => ({ ...fallbackBots[i], ...b, avatar: assetUrl(b.avatar || (fallbackBots[i] && fallbackBots[i].avatar) || ''), role: b.role || (fallbackBots[i] && fallbackBots[i].role) || '', handle: b.handle || (fallbackBots[i] && fallbackBots[i].handle) || '' }))
          : fallbackBots.map(b => ({ ...b, avatar: assetUrl(b.avatar) }))).map((b, i) => {
            const keyOrder = ['scientist', 'finance', 'laboratory', 'mandates', 'communications', 'client_desk', 'operations'];
            const liveB = cloudSummaryState && cloudSummaryState.bots && cloudSummaryState.bots[keyOrder[i]];
            if (liveB) {
              return { ...b, dedicated: Boolean(liveB.dedicated), mode: liveB.mode || b.mode };
            }
            return b;
          });
        const opsKey = 'periastra_ops_log_v1';
        const opsItems = loadLocalStore(opsKey, []);
        const hb = STATE.cloud_heartbeat || {};
        const provHealth = hb.provider_health || {};
        const provKeys = Object.keys(provHealth);
        const gatewayConnected = Boolean(!liveApi && getCloudSyncCfg());
        const dedicatedCt = bots.filter(b => b.dedicated).length;
        const openOpsCt = opsItems.filter(x => !x.done).length;
        const opsRing = (pct, color) => {
          const r = 17;
          const circ = 2 * Math.PI * r;
          const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
          const offset = circ * (1 - clamped / 100);
          return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
        };
        host.innerHTML = `
          ${pillarBannerHtml('map', `${dedicatedCt}/7 dedicated bots · ${cloudSummaryState ? cloudSummaryState.cron_routes : 16} routes`)}
          <div class="st-aurum-rings">
            <div class="st-aurum-ring-card">
              ${opsRing((dedicatedCt / 7) * 100, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Dedicated Bot Fleet</div>
                <div class="st-aurum-ring-val" style="color:#54ba91">${dedicatedCt} / 7</div>
                <div class="st-aurum-ring-sub">Sub-second webhooks · Zero dupes</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${opsRing(100, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Cloud Cron Router</div>
                <div class="st-aurum-ring-val">${cloudSummaryState ? cloudSummaryState.cron_routes : 16} Routes</div>
                <div class="st-aurum-ring-sub">1-cron Free Tier · 24/7 Laptop-Off</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${opsRing(opsItems.length ? Math.min(100, (openOpsCt / opsItems.length) * 100) : 10, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Operations Queue</div>
                <div class="st-aurum-ring-val">${openOpsCt} Open</div>
                <div class="st-aurum-ring-sub">Completed items auto-prune weekly</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${opsRing(100, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Daily R&amp;D Engine</div>
                <div class="st-aurum-ring-val">16:23 CET</div>
                <div class="st-aurum-ring-sub">1D→3D Solvers + CoolOps · 11 gates</div>
              </div>
            </div>
          </div>
          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <div>
                <h3 class="st-panel-title">24/7 Cloud Gateway &amp; Remote Pipeline Control</h3>
                <span class="st-panel-meta">${cloudSummaryState ? `Gateway Online · ${cloudSummaryState.cron_routes} exact-minute routes · 1-cron Free Tier` : (gatewayConnected ? 'Connected to Cloudflare Edge Gateway' : 'Click Connect Sync above to enable 1-click remote pipeline runs')}</span>
              </div>
              <span class="st-badge ${cloudSummaryState || gatewayConnected ? 'st-b-done' : 'st-b-active'}">${cloudSummaryState ? 'edge live ✓' : (gatewayConnected ? 'sync ready' : 'local')}</span>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button type="button" class="st-eph-ghost" data-atlas-run="morning">Run 07:00 Ephemeris</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="vanguard">Run 19:00 Vanguard</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="aurum_weekly">Run Sat Aurum</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="aether_weekly">Run Sun Aether</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="parallax_digest">Run Mon/Thu Parallax</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="pulsar_weekly">Run Wed Pulsar</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="zenith_checkin">Run Tue/Fri Zenith</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="atlas_weekly">Run Sun Atlas Ops</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="site_rd">Run 1D→3D Site R&amp;D</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="rd">Run Solver Telemetry</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="wave1">Run Wave 1 Radar</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="wave2">Run Wave 2 Radar</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="wave3">Run Wave 3 Radar</button>
              <button type="button" class="st-eph-ghost" data-atlas-run="weekly">Run Mon Weekly</button>
            </div>
          </section>
          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Smart Data Retention vs. Auto-Refresh Policy</h3>
              <span class="st-panel-meta">Permanent ledgers archived · Transient daily slates refreshed cleanly</span>
            </div>
            <div class="st-rev-strip" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:0">
              <div class="st-kpi">
                <span class="st-kpi-lbl" style="color:#54ba91">Archived Permanently (Never Lost)</span>
                <div class="st-kpi-sub" style="margin-top:6px;line-height:1.6;color:#d8d2c6">
                  • <strong>00 Ephemeris:</strong> 7-day rolling hours, outputs, timetable &amp; future meetings<br>
                  • <strong>01 Aurum:</strong> Full live ledger, edits &amp; annual tax/budget archive (<code>annual_ledger_&lt;YYYY&gt;.json</code>)<br>
                  • <strong>02–05 Pillars:</strong> IP ledger, custom mandates, published dispatches, manuscripts &amp; client milestones
                </div>
              </div>
              <div class="st-kpi">
                <span class="st-kpi-lbl" style="color:#ebb568">Auto-Refreshed Automatically</span>
                <div class="st-kpi-sub" style="margin-top:6px;line-height:1.6;color:#d8d2c6">
                  • <strong>Daily Midnight:</strong> Today’s Ephemeris slate resets to <code>0.0h</code> · Vanguard monograph rotates<br>
                  • <strong>Mon / 1st of Month:</strong> Aurum “This Week” &amp; “This Month” reset to <code>$0</code> after archiving<br>
                  • <strong>Daily / Weekly:</strong> 3-wave radar signals, 1D→3D Site R&amp;D queue &amp; completed transient ops items auto-prune
                </div>
              </div>
            </div>
          </section>
          <section class="st-panel st-sci-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Executive Leadership Roster · 7 Dedicated Pillar Bots</h3>
              <span class="st-panel-meta">${dedicatedCt} dedicated · ${bots.filter(b => !b.dedicated && b.mode === 'master_relay').length} relay active</span>
            </div>
            <div class="st-bot-grid">
              ${bots.map(b => `
                <div class="st-bot-card ${b.dedicated ? 'is-dedicated' : ''}">
                  <div class="st-bot-head">
                    ${b.avatar ? `<img class="st-bot-avatar" src="${esc(assetUrl(b.avatar))}" alt="${esc(b.name)}" loading="lazy">` : ''}
                    <div style="min-width:0;flex:1">
                      <div class="st-bot-top">
                        <span>${esc(b.code)} · ${esc(b.name)}</span>
                        <span class="st-badge ${b.dedicated ? 'st-b-done' : 'st-b-active'}">${b.dedicated ? 'dedicated ✓' : (b.mode === 'master_relay' ? 'relay' : 'standby')}</span>
                      </div>
                      <div class="st-bot-role">${esc(b.role || '')}</div>
                      ${b.handle ? `<div class="st-bot-env" style="margin:2px 0 0">${esc(b.handle)}</div>` : ''}
                    </div>
                  </div>
                  <div class="st-bot-desc">${esc(b.purpose)}</div>
                </div>
              `).join('')}
            </div>
          </section>
          <section class="st-panel" style="margin-bottom:14px">
            <div class="st-panel-head">
              <h3 class="st-panel-title">Operations &amp; Fleet Action Log</h3>
              <div style="display:flex;align-items:center;gap:8px">
                <span class="st-panel-meta">${openOpsCt} open · Two-way synced with @periastra_swapnil_bot</span>
                ${opsItems.some(x => x.done) ? '<button type="button" class="st-sm-btn" data-ops-prune>Prune Done</button>' : ''}
              </div>
            </div>
            <div class="st-plan-list">
              ${opsItems.length ? opsItems.map((it, idx) => `
                <div class="st-plan-row">
                  <div class="st-plan-left">
                    <button type="button" class="st-stage-chip" data-ops-tog="${idx}">${it.done ? 'Done ✓' : 'Open'}</button>
                    <div style="min-width:0">
                      <div class="st-plan-text" style="${it.done ? 'text-decoration:line-through;opacity:0.55' : ''}">${esc(it.text || it.title || '')}</div>
                      <div class="st-plan-sub">${esc(it.date || '')}</div>
                    </div>
                  </div>
                  <div style="display:flex;gap:4px;flex-shrink:0">
                    <button type="button" class="st-sm-btn" data-ops-edit="${idx}" style="padding:2px 7px">Edit</button>
                    <button type="button" class="st-sm-btn is-danger" data-ops-del="${idx}">✕</button>
                  </div>
                </div>
              `).join('') : '<div class="st-kpi-sub" style="padding:6px 2px">No open fleet incidents or ops tasks.</div>'}
            </div>
            <form class="st-inline-form" data-ops-form>
              <input name="text" type="text" placeholder="Log ops task, bot token rollout, or infrastructure check" style="flex:2;min-width:200px" required>
              <button type="submit" class="st-sm-btn is-primary">+ Log Ops Item</button>
            </form>
          </section>
          ${hb.completed_utc ? `
            <section class="st-panel" style="margin-bottom:14px">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Signed Cloud Heartbeat &amp; LLM Circuit Breaker</h3>
                <span class="st-panel-meta">SHA-256: ${esc(hb.receipt_sha256 || 'n/a')} · ${esc(hb.completed_utc)}</span>
              </div>
              <div class="st-rev-strip" style="margin-bottom:0">
                <div class="st-kpi"><span class="st-kpi-lbl">Last Cloud Wave</span><div class="st-kpi-val">${esc(hb.wave || 'auto')}</div><div class="st-kpi-sub">${hb.duration_s || 0}s runtime</div></div>
                <div class="st-kpi"><span class="st-kpi-lbl">Agents Executed</span><div class="st-kpi-val">${hb.agents_run || 0}</div><div class="st-kpi-sub">${hb.total_tool_calls || 0} real tool calls</div></div>
                <div class="st-kpi"><span class="st-kpi-lbl">Telegram Commands</span><div class="st-kpi-val">${hb.telegram_commands_processed || 0}</div><div class="st-kpi-sub">${(hb.delivered_channels || []).join(', ') || 'GitHub Summary'}</div></div>
                <div class="st-kpi"><span class="st-kpi-lbl">Model Failover</span><div class="st-kpi-val">${provKeys.length ? provKeys.filter(k => !provHealth[k].open).length + '/' + provKeys.length : 'Ready'}</div><div class="st-kpi-sub">Circuit breakers healthy</div></div>
              </div>
            </section>
          ` : ''}
        `;

        pullCloudSummary(() => { if (activeTab === 'map') renderOpsTelemetry(); });
        pullCloudPillar(
          'operations',
          () => opsItems.length > 0,
          (remote, hasLocal) => {
            const hasCloudSync = Boolean(remote._synced_at);
            if (Array.isArray(remote.items) && (remote.items.length || hasCloudSync)) {
              if (JSON.stringify(remote.items) !== JSON.stringify(opsItems)) {
                saveLocalStore(opsKey, remote.items);
                if (activeTab === 'map') renderOpsTelemetry();
              }
            } else if (hasLocal && !hasCloudSync && !Array.isArray(remote.items)) {
              pushCloudPillar('operations', { items: opsItems }, false);
            }
          },
          () => pushCloudPillar('operations', { items: opsItems }, true)
        );

        host.querySelectorAll('[data-atlas-run]').forEach(btn => {
          btn.onclick = () => triggerCloudWorkflow(btn.dataset.atlasRun, btn);
        });
        host.querySelectorAll('[data-ops-tog]').forEach(btn => {
          btn.onclick = () => {
            const it = opsItems[Number(btn.dataset.opsTog)];
            it.done = !it.done;
            saveLocalStore(opsKey, opsItems);
            pushCloudPillar('operations', { items: opsItems }, true);
            renderOpsTelemetry();
          };
        });
        host.querySelectorAll('[data-ops-edit]').forEach(btn => {
          btn.onclick = () => {
            const it = opsItems[Number(btn.dataset.opsEdit)];
            if (!it) return;
            openFormModal(
              '06 · Atlas — Edit Ops Item',
              `<label class="wide">Task / Note<input name="text" value="${esc(it.text || it.title || '')}" required></label>
               <label>Date<input name="date" type="date" value="${esc(it.date || localDateIso(0))}"></label>`,
              'Save Ops Item',
              async obj => {
                it.text = String(obj.text || '').trim() || it.text;
                it.date = obj.date || it.date;
                saveLocalStore(opsKey, opsItems);
                pushCloudPillar('operations', { items: opsItems }, true);
                renderOpsTelemetry();
              }
            );
          };
        });
        const pruneBtn = host.querySelector('[data-ops-prune]');
        if (pruneBtn) {
          pruneBtn.onclick = () => {
            const remaining = opsItems.filter(x => !x.done);
            saveLocalStore(opsKey, remaining);
            pushCloudPillar('operations', { items: remaining }, true);
            renderOpsTelemetry();
          };
        }
        host.querySelectorAll('[data-ops-del]').forEach(btn => {
          btn.onclick = () => {
            opsItems.splice(Number(btn.dataset.opsDel), 1);
            saveLocalStore(opsKey, opsItems);
            pushCloudPillar('operations', { items: opsItems }, true);
            renderOpsTelemetry();
          };
        });
        const opsForm = host.querySelector('[data-ops-form]');
        if (opsForm) {
          opsForm.onsubmit = e => {
            e.preventDefault();
            const fd = new FormData(opsForm);
            opsItems.unshift({ id: 'ops-' + Date.now(), date: localDateIso(0), text: String(fd.get('text') || '').trim(), done: false });
            saveLocalStore(opsKey, opsItems);
            pushCloudPillar('operations', { items: opsItems }, true);
            renderOpsTelemetry();
          };
        }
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
              ${cm.gmail_url ? `<a class="st-sm-btn" href="${safeUrl(cm.gmail_url)}" target="_blank" rel="noopener noreferrer">Gmail ↗</a>` : ''}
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
                ${p.url ? `<a class="st-sm-btn" href="${safeUrl(p.url)}" target="_blank" rel="noopener noreferrer">Open Gig ↗</a>` : ''}
                ${p.gmail_compose_url ? `<a class="st-sm-btn" href="${safeUrl(p.gmail_compose_url)}" target="_blank" rel="noopener noreferrer">Gmail Compose (${esc(p.human_email)}) ↗</a>` : ''}
                ${p.proof_url ? `<a class="st-sm-btn" href="${safeUrl(p.proof_url)}" target="_blank" rel="noopener noreferrer">Proof ↗</a>` : ''}
              </div>
            </div>
          `).join('');
          const clKey = 'periastra_client_milestones_v1';
          const clStages = ['Scoped', 'In Progress', 'Delivered', 'Invoiced'];
          const clMilestones = loadLocalStore(clKey, []);
          const syncClientCloud = (immediate = true) => pushCloudPillar('client_desk', { milestones: clMilestones }, immediate);
          pullCloudPillar(
            'client_desk',
            () => clMilestones.length > 0,
            (remote, hasLocal) => {
              const hasCloudSync = Boolean(remote._synced_at);
              if (Array.isArray(remote.milestones) && (remote.milestones.length || hasCloudSync)) {
                if (JSON.stringify(remote.milestones) !== JSON.stringify(clMilestones)) {
                  saveLocalStore(clKey, remote.milestones);
                  if (activeTab === 'brief') renderBriefView();
                }
              } else if (hasLocal && !hasCloudSync && !Array.isArray(remote.milestones)) {
                syncClientCloud(false);
              }
            },
            () => syncClientCloud(true)
          );
          const zenActiveCt = clMilestones.filter(m => m.stage !== 'Invoiced').length;
          const zenDoneCt = clMilestones.filter(m => m.stage === 'Delivered' || m.stage === 'Invoiced').length;
          const zenRing = (pct, color) => {
            const r = 17;
            const circ = 2 * Math.PI * r;
            const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
            const offset = circ * (1 - clamped / 100);
            return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
          };
          const clDeskHtml = `
            <div class="st-aurum-rings" style="margin-bottom:12px">
              <div class="st-aurum-ring-card">
                ${zenRing(clMilestones.length ? (zenActiveCt / clMilestones.length) * 100 : 12, '#54ba91')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Active Milestones</div>
                  <div class="st-aurum-ring-val" style="color:#54ba91">${zenActiveCt}</div>
                  <div class="st-aurum-ring-sub">${clMilestones.length} total · Two-way Telegram sync</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${zenRing(clMilestones.length ? (zenDoneCt / clMilestones.length) * 100 : 10, '#ebb568')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Delivered &amp; Invoiced</div>
                  <div class="st-aurum-ring-val">${zenDoneCt}</div>
                  <div class="st-aurum-ring-sub">Persisted permanently in cloud</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${zenRing(Math.min(100, (pkgs.length + approvals.length) * 10), '#ebb568')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Client Approval Queue</div>
                  <div class="st-aurum-ring-val">${approvals.length} Ready</div>
                  <div class="st-aurum-ring-sub">${pkgs.length} copy-paste packages</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${zenRing(100, '#54ba91')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Client Check-Ins</div>
                  <div class="st-aurum-ring-val">Tue &amp; Fri</div>
                  <div class="st-aurum-ring-sub">10:00 CET brief · Zero daily spam</div>
                </div>
              </div>
            </div>
            <section class="st-panel" style="margin-top:12px">
              <div class="st-panel-head">
                <h3 class="st-panel-title">Active Client Milestones &amp; SOW Deliverables</h3>
                <span class="st-panel-meta">${zenActiveCt} active · Two-way synced with @swapnil_zenith_bot</span>
              </div>
              <div class="st-plan-list">
                ${clMilestones.length ? clMilestones.map((m, idx) => `
                  <div class="st-plan-row">
                    <div class="st-plan-left">
                      <button type="button" class="st-stage-chip" data-cl-cycle="${idx}" title="Advance milestone stage">${esc(m.stage || 'In Progress')}</button>
                      <div style="min-width:0">
                        <div class="st-plan-text">${esc(m.title)}</div>
                        <div class="st-plan-sub">${esc(m.client || 'Client Desk')}${m.date ? ' · ' + esc(m.date) : ''}</div>
                      </div>
                    </div>
                    <div style="display:flex;gap:4px;flex-shrink:0">
                      <button type="button" class="st-sm-btn" data-cl-edit="${idx}" style="padding:2px 7px">Edit</button>
                      <button type="button" class="st-sm-btn is-danger" data-cl-del="${idx}">✕</button>
                    </div>
                  </div>
                `).join('') : '<div class="st-kpi-sub" style="padding:4px 2px">No custom client milestones logged yet. Add one below or message @swapnil_zenith_bot.</div>'}
              </div>
              <form class="st-inline-form" data-cl-form>
                <input name="title" type="text" placeholder="Deliverable or milestone (e.g. Stage 2 thermodynamic model)" style="flex:2;min-width:180px" required>
                <input name="client" type="text" placeholder="Client / Engagement" style="width:150px">
                <button type="submit" class="st-sm-btn is-primary">+ Add Milestone</button>
              </form>
            </section>
          `;
          deskEl.innerHTML = ((cashHtml || pkgHtml) ? `
            <div style="border:1px solid rgba(84,186,145,.32);background:rgba(84,186,145,.05);border-radius:10px;padding:12px 14px">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
                <strong style="color:#f4f0e8;font-size:13.5px">CEO Morning Desk — 15-Min Money Moves (Zero Bot Noise · Zero Auto-Send)</strong>
                <span style="font-size:11.5px;color:#b9b2a4">${pkgs.length} copy-paste packages ready · ${cashMoves.length} active cash items</span>
              </div>
              ${cashHtml ? `<div style="margin-bottom:10px">${cashHtml}</div>` : ''}
              ${pkgHtml ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:10px">${pkgHtml}</div>` : ''}
            </div>
          ` : '') + clDeskHtml;
          deskEl.querySelectorAll('[data-cl-cycle]').forEach(btn => {
            btn.onclick = () => {
              const it = clMilestones[Number(btn.dataset.clCycle)];
              it.stage = clStages[(clStages.indexOf(it.stage || 'In Progress') + 1) % clStages.length];
              saveLocalStore(clKey, clMilestones);
              syncClientCloud();
              renderBriefView();
            };
          });
          deskEl.querySelectorAll('[data-cl-edit]').forEach(btn => {
            btn.onclick = () => {
              const it = clMilestones[Number(btn.dataset.clEdit)];
              if (!it) return;
              openFormModal(
                '05 · Zenith — Edit Client Milestone',
                `<label class="wide">Deliverable / Milestone<input name="title" value="${esc(it.title || '')}" required></label>
                 <label>Client / Engagement<input name="client" value="${esc(it.client || '')}"></label>
                 <label>Date<input name="date" type="date" value="${esc(it.date || localDateIso(0))}"></label>
                 <label class="wide">Stage<select name="stage">${clStages.map(st => `<option value="${st}" ${(it.stage || 'In Progress') === st ? 'selected' : ''}>${st}</option>`).join('')}</select></label>`,
                'Save Milestone',
                async obj => {
                  it.title = String(obj.title || '').trim() || it.title;
                  it.client = String(obj.client || '').trim() || 'Direct';
                  it.date = obj.date || it.date;
                  it.stage = obj.stage || it.stage || 'In Progress';
                  saveLocalStore(clKey, clMilestones);
                  syncClientCloud(true);
                  renderBriefView();
                }
              );
            };
          });
          deskEl.querySelectorAll('[data-cl-del]').forEach(btn => {
            btn.onclick = () => {
              clMilestones.splice(Number(btn.dataset.clDel), 1);
              saveLocalStore(clKey, clMilestones);
              syncClientCloud();
              renderBriefView();
            };
          });
          const clForm = deskEl.querySelector('[data-cl-form]');
          if (clForm) {
            clForm.onsubmit = e => {
              e.preventDefault();
              const fd = new FormData(clForm);
              clMilestones.unshift({
                id: 'cl-' + Date.now(),
                title: String(fd.get('title') || '').trim(),
                client: String(fd.get('client') || '').trim() || 'Direct',
                stage: 'In Progress',
                date: localDateIso(0)
              });
              saveLocalStore(clKey, clMilestones);
              syncClientCloud();
              renderBriefView();
            };
          }
          deskEl.onclick = e => {
            const cbtn = e.target.closest('[data-copy-ceo-pkg]');
            if (!cbtn) return;
            const p = pkgs[Number(cbtn.dataset.copyCeoPkg)];
            if (p && p.ready_message) {
              navigator.clipboard?.writeText(p.ready_message).then(() => setToast(`Copied ready-to-send pitch for ${p.org}`)).catch(() => {});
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
          if (chip === 'followup') return item.table === 'opportunities' && (item.crm_stage === 'sent' || item.crm_stage === 'gmail_drafted');
          if (chip === 'opportunities') return item.table === 'opportunities';
          if (chip === 'brand_queue') return item.table === 'brand_queue';
          const cat = classifyQueueItem(item).id;
          return cat === chip;
        };
        const chipDefs = [
          ['all', 'All'],
          ['has_email', 'Has Email (MX✓)'],
          ['followup', 'Follow-Up Due'],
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
          cur.url ? `<a class="st-link-inline" href="${safeUrl(cur.url)}" target="_blank" rel="noopener noreferrer">Open Original Listing ↗</a>` : '',
          cur.proof_url ? `<a class="st-link-inline" href="${safeUrl(cur.proof_url)}" target="_blank" rel="noopener noreferrer">Matched Proof: ${esc(cur.proof_title || 'View solver')} ↗</a>` : '',
          cur.pov_url ? `<a class="st-link-inline" style="color:#54ba91;font-weight:600" href="${safeUrl(cur.pov_url)}" target="_blank" rel="noopener noreferrer">Open 1-Page PoV SOW ↗</a>` : '',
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
            ${(traceObj.trace.sources_read || []).length ? `<div class="st-health-meta" style="margin-top:6px">Sources read: ${(traceObj.trace.sources_read || []).map(u => `<a class="st-link-inline" href="${safeUrl(u)}" target="_blank" rel="noopener noreferrer">${esc(u.slice(0, 48))} ↗</a>`).join(' · ')}</div>` : ''}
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
                    setToast('No public hiring email found on listing — enter manually or apply via the Original Listing link.');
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
        const ringsEl = q('[data-pipe-rings]');
        const mandatesEl = q('[data-pipe-mandates]');
        const physEl = q('[data-pipe-physics]');
        const oppsEl = q('[data-pipe-opps]');
        const healthEl = q('[data-pipe-health]');
        const sb = STATE.scoreboard || {};
        const receipts = STATE.physics_receipts || [];
        const allOpps = (STATE.opportunities || []).filter(o => o.crm_stage !== 'archived' && o.status !== 'rejected');
        const highFitCt = allOpps.filter(o => Number(o.fit_score || 0) >= 80).length;
        const verifiedContactsCt = Number(sb.contacts_found_count || allOpps.filter(o => o.mx_verified || o.contact_email).length || 0);

        const grantKey = 'periastra_mandates_grants_v1';
        const gStages = ['Watching', 'Drafting', 'Submitted', 'Shortlisted', 'Won'];
        const grants = loadLocalStore(grantKey, [
          { id: 'man-seed-1', title: 'EU Horizon Deep-Tech / Scientific AI Consortium', deadline: 'Rolling 2027', funding: '€150k–€500k', stage: 'Watching' },
          { id: 'man-seed-2', title: 'Marie Skłodowska-Curie / Research Fellowship Track', deadline: 'Sep 2027', funding: '24 mo', stage: 'Watching' }
        ]);
        const activeGrantsCt = grants.filter(g => g.stage !== 'Won').length;
        const wonGrantsCt = grants.filter(g => g.stage === 'Won').length;
        const syncMandatesCloud = (immediate = true) => pushCloudPillar('mandates', { grants }, immediate);

        pullCloudPillar(
          'mandates',
          () => grants.length > 0,
          (remote, hasLocal) => {
            const hasCloudSync = Boolean(remote._synced_at);
            if (Array.isArray(remote.grants) && (remote.grants.length || hasCloudSync)) {
              const prevJson = JSON.stringify(grants);
              const nextJson = JSON.stringify(remote.grants);
              if (prevJson !== nextJson) {
                saveLocalStore(grantKey, remote.grants);
                if (activeTab === 'pipeline') renderPipelineView();
              }
            } else if (hasLocal && !hasCloudSync && !Array.isArray(remote.grants)) {
              syncMandatesCloud(false);
            }
          },
          () => syncMandatesCloud(true)
        );

        const manRing = (pct, color) => {
          const r = 17;
          const circ = 2 * Math.PI * r;
          const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
          const offset = circ * (1 - clamped / 100);
          return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
        };

        if (ringsEl) {
          ringsEl.innerHTML = `
            <div class="st-aurum-rings">
              <div class="st-aurum-ring-card">
                ${manRing(allOpps.length ? (highFitCt / allOpps.length) * 100 : 12, '#54ba91')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">High-Fit Deals (&ge;80)</div>
                  <div class="st-aurum-ring-val" style="color:#54ba91">${highFitCt}</div>
                  <div class="st-aurum-ring-sub">${allOpps.length} scored · Real pipe €${(sb.pipeline_eur || 0).toLocaleString()}</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${manRing(allOpps.length ? Math.min(100, (verifiedContactsCt / Math.max(1, allOpps.length)) * 100) : 14, '#ebb568')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Verified MX Contacts</div>
                  <div class="st-aurum-ring-val">${verifiedContactsCt}</div>
                  <div class="st-aurum-ring-sub">${sb.gmail_drafts_count || 0} drafts ready</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${manRing(grants.length ? Math.min(100, ((wonGrantsCt + activeGrantsCt * 0.5) / Math.max(1, grants.length)) * 100) : 10, '#ebb568')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">Mandates &amp; Grants</div>
                  <div class="st-aurum-ring-val">${activeGrantsCt} Active</div>
                  <div class="st-aurum-ring-sub">${wonGrantsCt} won · Synced live to Telegram</div>
                </div>
              </div>
              <div class="st-aurum-ring-card">
                ${manRing(100, '#54ba91')}
                <div class="st-aurum-ring-meta">
                  <div class="st-aurum-ring-lbl">3-Wave Cloud Radar</div>
                  <div class="st-aurum-ring-val">Mon &amp; Thu</div>
                  <div class="st-aurum-ring-sub">09:30 CET digest · 3 daily waves</div>
                </div>
              </div>
            </div>
          `;
        }

        if (mandatesEl) {
          mandatesEl.innerHTML = `
            <section class="st-panel">
              <div class="st-panel-head">
                <div>
                  <h3 class="st-panel-title">Active Mandates, Grants &amp; Custom Deals Desk</h3>
                  <span class="st-panel-meta">${grants.length} tracked · Click stage chip to advance · Two-way synced with @swapnil_parallax_bot</span>
                </div>
                <span class="st-badge st-b-done">${wonGrantsCt} won</span>
              </div>
              <div class="st-plan-list">
                ${grants.length ? grants.map((g, idx) => `
                  <div class="st-plan-row">
                    <div class="st-plan-left">
                      <button type="button" class="st-stage-chip" data-gr-cycle="${idx}" title="Click to advance stage">${esc(g.stage || 'Watching')}</button>
                      <span class="st-plan-time">${esc(g.deadline || 'Rolling')}</span>
                      <div style="min-width:0">
                        <div class="st-plan-text">${esc(g.title)}</div>
                        <div class="st-plan-sub">${esc(g.funding || 'Variable')}</div>
                      </div>
                    </div>
                    <div style="display:flex;gap:4px;flex-shrink:0">
                      <button type="button" class="st-sm-btn" data-gr-edit="${idx}" title="Edit mandate, deadline, or value" style="padding:2px 7px">Edit</button>
                      <button type="button" class="st-sm-btn is-danger" data-gr-del="${idx}" title="Remove mandate">✕</button>
                    </div>
                  </div>
                `).join('') : '<div class="st-kpi-sub" style="padding:8px 2px">No custom mandates or grants tracked yet. Add any lead, grant, RFP, or fellowship below or message @swapnil_parallax_bot.</div>'}
              </div>
              <form class="st-inline-form" data-gr-form>
                <input name="title" type="text" placeholder="Add any contract, grant, fellowship, RFP, or direct lead..." style="flex:2;min-width:180px" required>
                <input name="deadline" type="text" placeholder="Deadline / Date" style="width:126px">
                <input name="funding" type="text" placeholder="Est. Value / Notes" style="width:140px">
                <button type="submit" class="st-sm-btn is-primary">+ Add Mandate</button>
              </form>
            </section>
          `;
          mandatesEl.querySelectorAll('[data-gr-cycle]').forEach(btn => {
            btn.onclick = () => {
              const it = grants[Number(btn.dataset.grCycle)];
              if (!it) return;
              const ci = Math.max(0, gStages.indexOf(it.stage || 'Watching'));
              it.stage = gStages[(ci + 1) % gStages.length];
              saveLocalStore(grantKey, grants);
              syncMandatesCloud(true);
              renderPipelineView();
            };
          });
          mandatesEl.querySelectorAll('[data-gr-edit]').forEach(btn => {
            btn.onclick = () => {
              const it = grants[Number(btn.dataset.grEdit)];
              if (!it) return;
              openFormModal(
                '03 · Parallax — Edit Mandate / Grant',
                `<label class="wide">Title<input name="title" value="${esc(it.title || '')}" required></label>
                 <label>Deadline / Target Date<input name="deadline" value="${esc(it.deadline || '')}"></label>
                 <label>Est. Value / Notes<input name="funding" value="${esc(it.funding || '')}"></label>
                 <label class="wide">Stage<select name="stage">${gStages.map(st => `<option value="${st}" ${(it.stage || 'Watching') === st ? 'selected' : ''}>${st}</option>`).join('')}</select></label>`,
                'Save Mandate',
                async obj => {
                  it.title = String(obj.title || '').trim() || it.title;
                  it.deadline = String(obj.deadline || '').trim() || 'Rolling';
                  it.funding = String(obj.funding || '').trim() || 'Variable';
                  it.stage = obj.stage || it.stage || 'Watching';
                  saveLocalStore(grantKey, grants);
                  syncMandatesCloud(true);
                  renderPipelineView();
                }
              );
            };
          });
          mandatesEl.querySelectorAll('[data-gr-del]').forEach(btn => {
            btn.onclick = () => {
              grants.splice(Number(btn.dataset.grDel), 1);
              saveLocalStore(grantKey, grants);
              syncMandatesCloud(true);
              renderPipelineView();
            };
          });
          const grForm = mandatesEl.querySelector('[data-gr-form]');
          if (grForm) {
            grForm.onsubmit = e => {
              e.preventDefault();
              const fd = new FormData(grForm);
              const title = String(fd.get('title') || '').trim();
              if (!title) return;
              grants.unshift({
                id: 'man-' + Date.now(),
                title,
                deadline: String(fd.get('deadline') || '').trim() || 'Rolling',
                funding: String(fd.get('funding') || '').trim() || 'Variable',
                stage: 'Watching'
              });
              saveLocalStore(grantKey, grants);
              syncMandatesCloud(true);
              renderPipelineView();
            };
          }
        }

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
        const classifyCat = o => {
          const s = `${o.title || ''} ${o.source || ''} ${o.opportunity_kind || ''}`.toLowerCase();
          if (s.includes('grant') || s.includes('horizon') || s.includes('erc') || s.includes('fellow')) return 'grants';
          if (s.includes('advisor') || s.includes('consult') || s.includes('diligence')) return 'advisory';
          if (s.includes('retainer') || s.includes('trainer') || s.includes('eval') || s.includes('rlvr')) return 'retainers';
          return 'contracts';
        };
        const opps = allOpps
          .filter(o => Number(o.fit_score || 0) >= oppMinFit)
          .filter(o => oppCatFilter === 'all' || classifyCat(o) === oppCatFilter)
          .filter(o => !needle || `${o.title} ${o.org} ${o.source} ${o.contact_name || ''} ${o.contact_email || ''} ${o.matched_domains}`.toLowerCase().includes(needle))
          .sort((a, b) => {
            if (oppSortBy === 'value') return (b.est_value_eur || 0) - (a.est_value_eur || 0);
            if (oppSortBy === 'stage') return String(a.crm_stage || '').localeCompare(String(b.crm_stage || ''));
            return (b.fit_score || 0) - (a.fit_score || 0);
          });

        const stages = ['signal', 'contact_found', 'gmail_drafted', 'sent', 'call_booked', 'proposal_sow', 'won', 'archived'];
        if (oppsEl) {
          const filterBar = `
            <div class="st-fit-bar">
              ${[['all', 'All'], ['contracts', 'Contracts'], ['grants', 'Grants'], ['retainers', 'Retainers'], ['advisory', 'Advisory']].map(([k, lbl]) => `
                <button type="button" class="st-filter-btn ${oppCatFilter === k ? 'is-active' : ''}" data-opp-cat="${k}">${lbl}</button>
              `).join('')}
              <label style="display:inline-flex;align-items:center;gap:7px;font-family:var(--st-mono);font-size:0.71rem;color:var(--st-ink2);margin-left:auto">
                Min Fit <strong style="color:var(--st-gold)">${oppMinFit}</strong>
                <input type="range" min="40" max="95" step="5" value="${oppMinFit}" data-opp-fit style="width:92px;accent-color:#ebb568">
              </label>
              <select class="st-stage-sel" data-opp-sort aria-label="Sort opportunities">
                <option value="fit" ${oppSortBy === 'fit' ? 'selected' : ''}>Sort: Fit Score</option>
                <option value="value" ${oppSortBy === 'value' ? 'selected' : ''}>Sort: Est. Value</option>
                <option value="stage" ${oppSortBy === 'stage' ? 'selected' : ''}>Sort: CRM Stage</option>
              </select>
            </div>
          `;
          if (!opps.length) {
            oppsEl.innerHTML = filterBar + '<div class="st-kpi-sub" style="padding:10px">No scored opportunities match current filters. Lower Min Fit or switch category above.</div>';
          } else {
            oppsEl.innerHTML = filterBar + `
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
                      <td>${o.proof_url ? `<a class="st-link-inline" href="${safeUrl(o.proof_url)}" target="_blank" rel="noopener noreferrer">${esc((o.proof_title || 'Proof').slice(0, 28))} ↗</a>` : '-'}</td>
                      <td style="white-space:nowrap">
                        ${o.pov_url ? `<a class="st-link-inline" style="margin-right:8px;color:#54ba91" href="${safeUrl(o.pov_url)}" target="_blank" rel="noopener noreferrer">PoV ↗</a>` : ''}
                        ${o.url ? `<a class="st-link-inline" style="margin-right:8px" href="${safeUrl(o.url)}" target="_blank" rel="noopener noreferrer">Open ↗</a>` : ''}
                        <button type="button" class="st-sm-btn ${o.contact_email ? 'is-send' : ''}" data-open-opp="${o.id}">${o.contact_email ? 'Review &amp; Send' : 'Compose'}</button>
                        ${liveApi ? `<button type="button" class="st-sm-btn is-danger" style="margin-left:4px" data-del-opp="${o.id}" title="Delete forever (tombstoned)">✕</button>` : ''}
                      </td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            `;
          }
          oppsEl.querySelectorAll('[data-opp-cat]').forEach(b => { b.onclick = () => { oppCatFilter = b.dataset.oppCat; renderPipelineView(); }; });
          const fitSlider = oppsEl.querySelector('[data-opp-fit]');
          if (fitSlider) fitSlider.onchange = () => { oppMinFit = Number(fitSlider.value); renderPipelineView(); };
          const sortSel = oppsEl.querySelector('[data-opp-sort]');
          if (sortSel) sortSel.onchange = () => { oppSortBy = sortSel.value; renderPipelineView(); };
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
                  <a class="st-link-inline" href="${safeUrl(p.signup_url)}" target="_blank" rel="noopener noreferrer">${p.configured ? 'active' : 'free key ↗'}</a>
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
        const dp = fin.daily_pulse || {};
        const finLedgerKey = 'periastra_finance_live_ledger_v1';
        const liveLedger = loadLocalStore(finLedgerKey, { entries: [], base_overrides: {} });
        liveLedger.entries = Array.isArray(liveLedger.entries) ? liveLedger.entries : [];
        liveLedger.base_overrides = (liveLedger.base_overrides && typeof liveLedger.base_overrides === 'object') ? liveLedger.base_overrides : {};
        const todayIsoFin = localDateIso(0);
        const sevenAgoFin = localDateIso(-6);
        const monthPrefixFin = todayIsoFin.slice(0, 7);

        const fcKey = 'periastra_treasury_forecast_v1';
        const storedFc = loadLocalStore(fcKey, {});
        const forecastCfg = {
          weekly_target_usd: Number(storedFc.weekly_target_usd || 0)
        };

        const pushCloudFinance = (nextLedger, immediate = true) => {
          pushCloudPillar('finance', { ...nextLedger, forecast_cfg: forecastCfg }, immediate);
        };

        pullCloudPillar(
          'finance',
          () => liveLedger.entries.length > 0 || Object.keys(liveLedger.base_overrides).length > 0,
          (remote, hasLocal) => {
            const remoteEntries = Array.isArray(remote.entries) ? remote.entries : [];
            const remoteOvs = (remote.base_overrides && typeof remote.base_overrides === 'object') ? remote.base_overrides : {};
            const nextLedger = { entries: remoteEntries, base_overrides: remoteOvs };
            const hasCloudSync = Boolean(remote._synced_at);
            if (remoteEntries.length || Object.keys(remoteOvs).length || hasCloudSync) {
              const prevJson = JSON.stringify({ entries: liveLedger.entries, base_overrides: liveLedger.base_overrides });
              const nextJson = JSON.stringify(nextLedger);
              const nextFc = remote.forecast_cfg && typeof remote.forecast_cfg === 'object' ? { ...forecastCfg, ...remote.forecast_cfg } : forecastCfg;
              const fcChanged = JSON.stringify(forecastCfg) !== JSON.stringify(nextFc);
              if (prevJson !== nextJson || fcChanged) {
                saveLocalStore(finLedgerKey, nextLedger);
                if (fcChanged) saveLocalStore(fcKey, nextFc);
                if (activeTab === 'finance') renderFinanceView();
              }
            } else if (hasLocal && !hasCloudSync && !Array.isArray(remote.entries)) {
              pushCloudFinance(liveLedger, false);
            }
          },
          () => pushCloudFinance(liveLedger, true)
        );

        const baseKeyOf = p => (p.id != null ? `id:${p.id}` : `${p.payout_date || ''}|${p.description || ''}`);
        let baseDeltaAll = 0, baseDeltaToday = 0, baseDeltaWeek = 0, baseDelta7d = 0, baseDeltaMtd = 0, baseDeltaYtd = 0;
        const romeFin = romeNowParts(0);
        const dowMonFin = (romeFin.dow + 6) % 7;
        const weekStartFin = localDateIso(-dowMonFin);
        const yearPrefixFin = todayIsoFin.slice(0, 4);
        const monthsRemFin = Math.max(1, 12 - romeFin.month + 1);

        const resolvedBasePayouts = [];
        payouts.forEach(p => {
          const bkId = baseKeyOf(p);
          const ov = liveLedger.base_overrides[bkId];
          const origGross = Number(p.gross_usd || 0);
          const origNet = Number(p.net_usd != null ? p.net_usd : origGross);
          const fee = Number(p.fee_usd || 0);
          if (ov && ov.deleted) {
            const delta = -origNet;
            const dStr = String(ov.date || p.payout_date || '');
            baseDeltaAll += delta;
            if (dStr === todayIsoFin) baseDeltaToday += delta;
            if (dStr >= weekStartFin) baseDeltaWeek += delta;
            if (dStr >= sevenAgoFin) baseDelta7d += delta;
            if (dStr.startsWith(monthPrefixFin)) baseDeltaMtd += delta;
            if (dStr.startsWith(yearPrefixFin)) baseDeltaYtd += delta;
            return;
          }
          const effGross = ov && ov.amount_usd != null ? Number(ov.amount_usd) : origGross;
          const effNet = ov && ov.amount_usd != null ? Math.max(0, effGross - fee) : origNet;
          const effDate = (ov && ov.date) ? ov.date : p.payout_date;
          const effDesc = (ov && ov.description) ? ov.description : p.description;
          const delta = effNet - origNet;
          if (delta !== 0) {
            const dStr = String(effDate || '');
            baseDeltaAll += delta;
            if (dStr === todayIsoFin) baseDeltaToday += delta;
            if (dStr >= weekStartFin) baseDeltaWeek += delta;
            if (dStr >= sevenAgoFin) baseDelta7d += delta;
            if (dStr.startsWith(monthPrefixFin)) baseDeltaMtd += delta;
            if (dStr.startsWith(yearPrefixFin)) baseDeltaYtd += delta;
          }
          resolvedBasePayouts.push({
            ...p,
            base_key: bkId,
            orig_gross_usd: origGross,
            orig_net_usd: origNet,
            payout_date: effDate,
            description: effDesc,
            gross_usd: effGross,
            net_usd: effNet,
            status: ov ? 'edited' : (p.status || 'approved')
          });
        });

        const localTodayIn = liveLedger.entries.filter(e => e.date === todayIsoFin && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDeltaToday;
        const localWeekIn = liveLedger.entries.filter(e => String(e.date || '') >= weekStartFin && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDeltaWeek;
        const local7dIn = liveLedger.entries.filter(e => String(e.date || '') >= sevenAgoFin && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDelta7d;
        const localMtdIn = liveLedger.entries.filter(e => String(e.date || '').startsWith(monthPrefixFin) && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDeltaMtd;
        const localMtdExp = liveLedger.entries.filter(e => String(e.date || '').startsWith(monthPrefixFin) && e.kind === 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0);
        const localYtdIn = liveLedger.entries.filter(e => String(e.date || '').startsWith(yearPrefixFin) && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDeltaYtd;
        const localYtdOut = liveLedger.entries.filter(e => String(e.date || '').startsWith(yearPrefixFin) && e.kind === 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0);
        const localAllIn = liveLedger.entries.filter(e => e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0) + baseDeltaAll;
        // Compute empirical EWMA weekly pace & volatility across active ISO weeks
        const wkMapFin = {};
        liveLedger.entries.filter(e => e.kind !== 'expense').forEach(e => {
          const d0 = new Date((e.date || todayIsoFin) + 'T12:00:00Z');
          const dMon = new Date(d0.getTime() - ((d0.getUTCDay() + 6) % 7) * 86400000);
          const wkId = dMon.toISOString().slice(0, 10);
          wkMapFin[wkId] = (wkMapFin[wkId] || 0) + Number(e.amount_usd || 0);
        });
        const wkSeriesFin = Object.keys(wkMapFin).sort().map(k => wkMapFin[k]);
        const ewmaWkFin = wkSeriesFin.length ? wkSeriesFin.reduce((acc, v, idx) => (idx === 0 ? v : 0.45 * v + 0.55 * acc), 0) : 0;
        const meanWkFin = wkSeriesFin.length ? wkSeriesFin.reduce((a, b) => a + b, 0) / wkSeriesFin.length : 0;
        const stdWkFin = wkSeriesFin.length >= 2 ? Math.sqrt(wkSeriesFin.reduce((a, x) => a + (x - meanWkFin) ** 2, 0) / wkSeriesFin.length) : 0;
        const cvFinPct = meanWkFin > 0 && wkSeriesFin.length >= 2 ? Math.round((stdWkFin / meanWkFin) * 1000) / 10 : 0;
        const marginFinPct = localYtdIn > 0 ? Math.round(((localYtdIn - localYtdOut) / localYtdIn) * 1000) / 10 : 100;
        const mergedPayouts = [
          ...liveLedger.entries.slice().reverse().map(e => ({
            live_id: e.id || '',
            live_kind: e.kind || 'earning',
            payout_date: e.date,
            description: e.note || (e.kind === 'expense' ? 'Expense' : 'Earning'),
            project_slug: e.kind === 'expense' ? 'expense' : 'earning',
            gross_usd: Number(e.amount_usd || 0),
            fee_usd: 0,
            net_usd: e.kind === 'expense' ? -Number(e.amount_usd || 0) : Number(e.amount_usd || 0),
            status: e.kind === 'expense' ? 'expense' : 'logged'
          })),
          ...resolvedBasePayouts
        ];
        const effTodayDelta = Number(dp.today_delta_usd || 0) + localTodayIn;
        const eff7dVel = Number(dp.last_7d_usd || 0) + local7dIn;
        const effMtdRealized = Number(dp.mtd_usd || bk.bucket_1_confirmed_cash_usd || 0) + localMtdIn;
        const effMtdExp = Number(dp.expenses_mtd_usd || 0) + localMtdExp;
        const effConfirmedCash = Number(bk.bucket_1_confirmed_cash_usd ?? s.dec_confirmed_usd ?? 0) + localAllIn;
        const dayOfMo = Math.max(1, romeFin.day);
        const daysInMo = new Date(Date.UTC(romeFin.year, romeFin.month, 0)).getUTCDate();
        const obsWeeklyPace = Math.round(Math.max(ewmaWkFin, eff7dVel, (effMtdRealized / dayOfMo) * 7));
        const effWeeklyPace = Math.max(obsWeeklyPace, Math.round(forecastCfg.weekly_target_usd || 0));
        const effMonthProj = Math.max(Math.round(effMtdRealized), Math.round((effMtdRealized / dayOfMo) * daysInMo), Math.round(effWeeklyPace * 4.33));
        const eff90dBase = Math.max(Number(bk.forecast_90d_base_usd ?? s.forecast_90d_base_usd ?? 0), Math.round(effWeeklyPace * 13));
        const effAnnualBaseUsd = Math.max(Math.round(localYtdIn), Math.round(effWeeklyPace * 52));
        const effAnnualConsUsd = Math.max(Math.round(localYtdIn), Math.round((stdWkFin > 0 ? Math.max(0, effWeeklyPace - 0.6 * stdWkFin) : effWeeklyPace * 0.78) * 52));
        const effAnnualUpUsd = Math.max(effAnnualBaseUsd, Math.round((stdWkFin > 0 ? effWeeklyPace + 0.8 * stdWkFin : effWeeklyPace * 1.25) * 52));
        const effYr1NetEur = Math.max(Number(s.yr1_net_eur || 0), Math.round(effAnnualBaseUsd * 0.92 * 0.78));
        const effConfirmedEur = Math.round(effConfirmedCash * 0.92);
        const safeMonthlyCapEur = Math.round(Math.max(0, 85000 - effConfirmedEur) / monthsRemFin);
        const liveForfPct = Math.min(100, Math.round((effConfirmedEur / 85000) * 1000) / 10);
        const liveTaxVaultEur = Math.max(Number(dp.italy_tax_vault_eur || 0), Math.round(effConfirmedEur * 0.22));
        const ringSvg = (pct, color) => {
          const r = 17;
          const circ = 2 * Math.PI * r;
          const clamped = Math.max(4, Math.min(100, Number(pct || 0)));
          const offset = circ * (1 - clamped / 100);
          return `<svg class="st-aurum-ring-svg" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="${r}" fill="none" stroke="rgba(245,242,236,0.09)" stroke-width="3.2"/><circle cx="22" cy="22" r="${r}" fill="none" stroke="${color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/></svg>`;
        };
        const last7DaysFin = Array.from({ length: 7 }, (_, i) => {
          const iso = localDateIso(i - 6);
          const lbl = new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { weekday: 'short' });
          const inc = liveLedger.entries.filter(e => e.date === iso && e.kind !== 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0);
          const exp = liveLedger.entries.filter(e => e.date === iso && e.kind === 'expense').reduce((a, e) => a + Number(e.amount_usd || 0), 0);
          return { iso, lbl, inc, exp };
        });
        const maxDayFin = Math.max(100, ...last7DaysFin.map(d => Math.max(d.inc, d.exp)));
        const cash7dSvg = `
          <svg viewBox="0 0 360 112" style="width:100%;height:112px;display:block" aria-label="7-Day Cash Velocity">
            ${last7DaysFin.map((d, i) => {
              const x = 12 + i * 50;
              const hIn = Math.max(d.inc > 0 ? 6 : 2, Math.round((d.inc / maxDayFin) * 72));
              const hEx = d.exp > 0 ? Math.max(4, Math.round((d.exp / maxDayFin) * 72)) : 0;
              return `
                <rect x="${x}" y="${86 - hIn}" width="24" height="${hIn}" rx="3" fill="${d.inc > 0 ? '#54ba91' : 'rgba(245,242,236,0.08)'}"></rect>
                ${hEx > 0 ? `<rect x="${x + 26}" y="${86 - hEx}" width="8" height="${hEx}" rx="2" fill="#e06d5b"></rect>` : ''}
                ${d.inc > 0 ? `<text x="${x + 12}" y="${81 - hIn}" text-anchor="middle" fill="#f5f2ec" font-family="JetBrains Mono,monospace" font-size="8.5">$${Math.round(d.inc)}</text>` : ''}
                <text x="${x + 14}" y="102" text-anchor="middle" fill="#8b857b" font-family="JetBrains Mono,monospace" font-size="9">${esc(d.lbl)}</text>
              `;
            }).join('')}
          </svg>
        `;
        container.innerHTML = `
          ${pillarBannerHtml('finance', `${fmtUsd(effConfirmedCash || cashUsd)} realized`)}

          <div class="st-aurum-rings">
            <div class="st-aurum-ring-card">
              ${ringSvg(effWeeklyPace > 0 ? (localWeekIn / effWeeklyPace) * 100 : 12, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">This Week · Refreshes Mon</div>
                <div class="st-aurum-ring-val" style="color:#54ba91" data-fin-today-delta>${fmtUsd(localWeekIn)}</div>
                <div class="st-aurum-ring-sub">Today +${fmtUsd(effTodayDelta)} · MTD ${fmtUsd(effMtdRealized)}</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${ringSvg(liveForfPct, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Forfettario €85k Runway</div>
                <div class="st-aurum-ring-val">${fmtEur(effConfirmedEur)}</div>
                <div class="st-aurum-ring-sub">${liveForfPct}% used · Safe ${fmtEur(safeMonthlyCapEur)}/mo</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${ringSvg(effMtdRealized > 0 ? Math.min(100, (liveTaxVaultEur / Math.max(1, effConfirmedEur)) * 100 * 3) : 22, '#ebb568')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Italy Tax Vault (22%)</div>
                <div class="st-aurum-ring-val">${fmtEur(liveTaxVaultEur)}</div>
                <div class="st-aurum-ring-sub">Margin ${marginFinPct}% · Exp ${fmtUsd(effMtdExp)}</div>
              </div>
            </div>
            <div class="st-aurum-ring-card">
              ${ringSvg(effMonthProj > 0 ? Math.min(100, (effMtdRealized / effMonthProj) * 100) : 15, '#54ba91')}
              <div class="st-aurum-ring-meta">
                <div class="st-aurum-ring-lbl">Annual Budget (${yearPrefixFin})</div>
                <div class="st-aurum-ring-val" data-tier-blended>${fmtUsd(effAnnualBaseUsd)}/yr</div>
                <div class="st-aurum-ring-sub" data-tier-weekly>${fmtUsd(effMonthProj)}/mo · σ/μ ${cvFinPct}%</div>
              </div>
            </div>
          </div>

          <div class="st-rev-strip" style="grid-template-columns:repeat(4,minmax(0,1fr));margin-bottom:14px">
            <div class="st-kpi"><span class="st-kpi-lbl">1. Confirmed Cash</span><div class="st-kpi-val" style="color:#54ba91">${fmtUsd(effConfirmedCash)}</div><div class="st-kpi-sub">YTD live ${fmtUsd(localYtdIn)} · Sat 19:00 weekly brief</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">2. EWMA Weekly Pace</span><div class="st-kpi-val">${fmtUsd(effWeeklyPace)}/wk</div><div class="st-kpi-sub">90-Day Est ${fmtUsd(eff90dBase)} · Vol ${cvFinPct}%</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">3. Annual Budget Band</span><div class="st-kpi-val">${fmtUsd(effAnnualConsUsd)}–${fmtUsd(effAnnualUpUsd)}</div><div class="st-kpi-sub">Conservative .. Upside (${yearPrefixFin})</div></div>
            <div class="st-kpi"><span class="st-kpi-lbl">4. Projected Yr-1 Net</span><div class="st-kpi-val" style="color:#ebb568">${fmtEur(effYr1NetEur)}</div><div class="st-kpi-sub">After 22% vault · Backlog ${fmtUsd(bk.bucket_2_signed_backlog_usd ?? s.signed_backlog_usd)}</div></div>
          </div>

          <div class="st-aurum-7d-grid">
            <section class="st-panel">
              <div class="st-panel-head">
                <div>
                  <h3 class="st-panel-title">Daily Variable Earnings &amp; Expense Desk</h3>
                  <span class="st-panel-meta">Log any amount &amp; note freely — auto-totals weekly, monthly &amp; forward projections in the cloud</span>
                </div>
                <div style="display:flex;gap:7px;flex-wrap:wrap">
                  <button type="button" class="st-eph-ghost" data-fin-quick-pay>+ Log Earning</button>
                  <button type="button" class="st-eph-ghost" data-fin-quick-exp>+ Log Expense</button>
                  ${liveApi ? '<button type="button" class="st-sm-btn is-primary" data-fin-sync>Sync From Gmail</button>' : ''}
                  ${liveApi ? '<button type="button" class="st-sm-btn" data-fin-add-proj>+ Add Project</button>' : ''}
                  ${liveApi ? '<button type="button" class="st-sm-btn" data-fin-cfo>CFO Review</button>' : ''}
                </div>
              </div>
              <form class="st-inline-form" data-fin-inline-form style="margin-bottom:12px">
                <input name="amount_usd" type="number" step="0.01" min="0.01" placeholder="Amount ($)" style="width:120px" required>
                <input name="date" type="date" value="${esc(todayIsoFin)}" style="width:142px" required>
                <input name="note" type="text" placeholder="Source or note (any freelance, bonus, project, etc.)" style="flex:2;min-width:180px" required>
                <button type="submit" class="st-sm-btn is-primary">+ Add</button>
              </form>
              <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 12px;border-radius:8px;border:1px solid rgba(245,242,236,0.07);background:rgba(245,242,236,0.015)">
                <div style="font-size:0.75rem;color:#9a948a">
                  <strong style="color:#f5f2ec">Projection Floor:</strong>
                  <span data-fc-lbl>${forecastCfg.weekly_target_usd > 0 ? fmtUsd(forecastCfg.weekly_target_usd) + '/wk floor' : 'Auto from realized pace (' + fmtUsd(obsWeeklyPace) + '/wk)'}</span>
                </div>
                <input type="range" min="0" max="4000" step="100" value="${forecastCfg.weekly_target_usd || 0}" data-fc-pace style="width:180px;accent-color:#ebb568" title="Optional weekly run-rate floor for projections (0 = pure observed pace)">
              </div>
              ${liveApi ? `
                <div class="st-fin-sliders" style="margin-top:10px">
                  <label class="st-fin-sl"><span>Evaluations / Wk: <strong data-lbl-tpw>${cfg.micro1_tasks_per_week || 2}</strong></span><input type="range" min="0" max="5" step="0.5" value="${cfg.micro1_tasks_per_week || 2}" data-sl="micro1_tasks_per_week"></label>
                  <label class="st-fin-sl"><span>Weekly Billable Hrs: <strong data-lbl-hrs>${cfg.weekly_hours || 18}h</strong></span><input type="range" min="8" max="40" step="1" value="${cfg.weekly_hours || 18}" data-sl="weekly_hours"></label>
                  <label class="st-fin-sl"><span>Skill &amp; Proof Growth: <strong data-lbl-sk>${Number(cfg.skill_growth_mult || 1.15).toFixed(2)}x</strong></span><input type="range" min="0.7" max="1.8" step="0.05" value="${cfg.skill_growth_mult || 1.15}" data-sl="skill_growth_mult"></label>
                  <label class="st-fin-sl"><span>Reply-to-Close Rate: <strong data-lbl-cr>${Math.round((cfg.reply_conv_rate || 0.28) * 100)}%</strong></span><input type="range" min="0.10" max="0.55" step="0.02" value="${cfg.reply_conv_rate || 0.28}" data-sl="reply_conv_rate"></label>
                  <label class="st-fin-sl"><span>Discount Rate (WACC): <strong data-lbl-wa>${Math.round((cfg.wacc_discount_rate || 0.10) * 100)}%</strong></span><input type="range" min="0.06" max="0.18" step="0.01" value="${cfg.wacc_discount_rate || 0.10}" data-sl="wacc_discount_rate"></label>
                </div>
              ` : ''}
            </section>
            <section class="st-panel">
              <div class="st-panel-head">
                <h3 class="st-panel-title">7-Day Live Cash Velocity</h3>
                <span class="st-panel-meta">${liveLedger.entries.length} cloud entries · <span style="color:#54ba91">■ In</span> <span style="color:#e06d5b">■ Exp</span></span>
              </div>
              ${cash7dSvg}
            </section>
          </div>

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
                <span class="st-panel-meta">${mergedPayouts.length} logged entries · Total ${fmtUsd(Number(s.total_confirmed_usd || 0) + localAllIn)}</span>
              </div>
              <div class="st-opp-table-wrap">
                <table class="st-opp-table">
                  <thead><tr><th>Date</th><th>Description</th><th>Gross</th><th>Fee</th><th>Net</th><th>Status</th></tr></thead>
                  <tbody>
                    ${mergedPayouts.map(p => `
                      <tr>
                        <td style="font-family:var(--st-mono);white-space:nowrap">${esc(p.payout_date)}</td>
                        <td>${esc(p.description)}<div class="st-health-meta">${esc(p.project_slug)}${p.original_currency === 'EUR' ? ' · €' + Number(p.original_gross).toFixed(2) : ''}</div></td>
                        <td style="font-family:var(--st-mono)">$${Number(p.gross_usd).toFixed(2)}</td>
                        <td style="font-family:var(--st-mono);color:#e06d5b">$${Number(p.fee_usd).toFixed(2)}</td>
                        <td style="font-family:var(--st-mono);color:#54ba91">$${Number(p.net_usd).toFixed(2)}</td>
                        <td style="white-space:nowrap">
                          <span class="st-badge ${p.live_kind === 'expense' ? 'st-b-active' : 'st-b-done'}">${esc(p.status)}</span>
                          ${p.live_id ? `
                            <button type="button" class="st-sm-btn" data-fin-edit-live="${esc(p.live_id)}" title="Edit amount, date, or note" style="padding:1px 7px;margin-left:4px">Edit</button>
                            <button type="button" class="st-sm-btn is-danger" data-fin-del-live="${esc(p.live_id)}" title="Remove entry" style="padding:1px 6px;margin-left:3px">✕</button>
                          ` : `
                            <button type="button" class="st-sm-btn" data-fin-edit-base="${esc(p.base_key)}" title="Edit amount, date, or description (updates totals everywhere)" style="padding:1px 7px;margin-left:4px">Edit</button>
                            <button type="button" class="st-sm-btn is-danger" data-fin-del-base="${esc(p.base_key)}" title="Remove entry" style="padding:1px 6px;margin-left:3px">✕</button>
                          `}
                        </td>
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

        // Inline free-form daily earning composer (any amount + any note, zero forced categories)
        const finInlineForm = container.querySelector('[data-fin-inline-form]');
        if (finInlineForm) {
          finInlineForm.onsubmit = async e => {
            e.preventDefault();
            const fd = new FormData(finInlineForm);
            const amt = Number(fd.get('amount_usd') || 0);
            const dStr = String(fd.get('date') || todayIsoFin);
            const note = String(fd.get('note') || '').trim() || 'Earning';
            if (!(amt > 0)) return;
            if (liveApi) {
              await apiPost('/api/finance-payout', { project_slug: 'direct', gross: amt, currency: 'USD', fee_pct: 0, payout_date: dStr, description: note });
            } else {
              liveLedger.entries.push({ id: `pay-${Date.now()}`, date: dStr, kind: 'earning', amount_usd: amt, note });
              saveLocalStore(finLedgerKey, liveLedger);
              pushCloudFinance(liveLedger);
              renderFinanceView();
            }
          };
        }

        // Optional weekly run-rate floor slider (purely numerical, zero fixed tiers)
        const fcSlider = container.querySelector('[data-fc-pace]');
        if (fcSlider) {
          fcSlider.oninput = () => {
            forecastCfg.weekly_target_usd = Number(fcSlider.value || 0);
            const wkEff = Math.max(obsWeeklyPace, forecastCfg.weekly_target_usd);
            const moEff = Math.max(Math.round(effMtdRealized), Math.round((effMtdRealized / dayOfMo) * daysInMo), Math.round(wkEff * 4.33));
            const annEff = Math.max(Math.round(localYtdIn), Math.round(wkEff * 52));
            const q90 = Math.round(wkEff * 13);
            saveLocalStore(fcKey, forecastCfg);
            const setTxt = (s2, t2) => { const el = container.querySelector(s2); if (el) el.textContent = t2; };
            setTxt('[data-fc-lbl]', forecastCfg.weekly_target_usd > 0 ? `${fmtUsd(forecastCfg.weekly_target_usd)}/wk floor` : `Auto from realized pace (${fmtUsd(obsWeeklyPace)}/wk)`);
            setTxt('[data-tier-blended]', `${fmtUsd(annEff)}/yr`);
            setTxt('[data-tier-weekly]', `${fmtUsd(moEff)}/mo · 90d ~${fmtUsd(q90)}`);
            if (!liveApi) pushCloudFinance(liveLedger, false);
          };
        }

        container.querySelectorAll('[data-fin-edit-live]').forEach(btn => {
          btn.onclick = () => {
            const lid = btn.dataset.finEditLive;
            const entry = liveLedger.entries.find(e => String(e.id || '') === lid);
            if (!entry) return;
            openFormModal(
              '01 · Aurum — Edit Entry',
              `<label>Amount USD ($)<input name="amount_usd" type="number" step="0.01" min="0.01" value="${esc(entry.amount_usd)}" required></label>
               <label>Date<input name="date" type="date" value="${esc(entry.date || todayIsoFin)}" required></label>
               <label class="wide">Note<input name="note" value="${esc(entry.note || '')}" required></label>`,
              'Save Update',
              async obj => {
                entry.amount_usd = Number(obj.amount_usd || entry.amount_usd);
                entry.date = obj.date || entry.date;
                entry.note = String(obj.note || '').trim() || entry.note;
                entry.updated_date = todayIsoFin;
                saveLocalStore(finLedgerKey, liveLedger);
                pushCloudFinance(liveLedger);
                renderFinanceView();
              }
            );
          };
        });

        container.querySelectorAll('[data-fin-del-live]').forEach(btn => {
          btn.onclick = () => {
            const lid = btn.dataset.finDelLive;
            liveLedger.entries = liveLedger.entries.filter(e => String(e.id || '') !== lid);
            saveLocalStore(finLedgerKey, liveLedger);
            pushCloudFinance(liveLedger);
            renderFinanceView();
          };
        });

        // Universal Edit & Delete for ALL baseline payout entries (syncs deltas everywhere!)
        container.querySelectorAll('[data-fin-edit-base]').forEach(btn => {
          btn.onclick = () => {
            const bkey = btn.dataset.finEditBase;
            const row = resolvedBasePayouts.find(x => x.base_key === bkey);
            if (!row) return;
            openFormModal(
              '01 · Aurum — Edit Entry (Syncs Everywhere)',
              `<label>Amount USD ($)<input name="amount_usd" type="number" step="0.01" min="0.01" value="${esc(row.gross_usd)}" required></label>
               <label>Date<input name="date" type="date" value="${esc(row.payout_date || todayIsoFin)}" required></label>
               <label class="wide">Description / Note<input name="description" value="${esc(row.description || '')}" required></label>`,
              'Save & Sync Everywhere',
              async obj => {
                const newAmt = Number(obj.amount_usd || row.gross_usd);
                liveLedger.base_overrides[bkey] = {
                  amount_usd: newAmt,
                  orig_amount_usd: row.orig_gross_usd,
                  date: obj.date || row.payout_date,
                  description: String(obj.description || '').trim() || row.description,
                  deleted: false,
                  updated_date: todayIsoFin
                };
                saveLocalStore(finLedgerKey, liveLedger);
                pushCloudFinance(liveLedger, true);
                renderFinanceView();
              }
            );
          };
        });
        container.querySelectorAll('[data-fin-del-base]').forEach(btn => {
          btn.onclick = () => {
            const bkey = btn.dataset.finDelBase;
            const row = resolvedBasePayouts.find(x => x.base_key === bkey);
            if (!row) return;
            liveLedger.base_overrides[bkey] = {
              amount_usd: 0,
              orig_amount_usd: row.orig_net_usd,
              date: row.payout_date,
              description: row.description,
              deleted: true,
              updated_date: todayIsoFin
            };
            saveLocalStore(finLedgerKey, liveLedger);
            pushCloudFinance(liveLedger, true);
            renderFinanceView();
          };
        });

        // Daily-Live Aurum Logging (pure free-form amount + note)
        const qPayBtn = container.querySelector('[data-fin-quick-pay]');
        if (qPayBtn) {
          qPayBtn.onclick = () => openFormModal(
            '01 · Aurum — Log Earning',
            `<label>Amount USD ($)<input name="amount_usd" type="number" step="0.01" min="0.01" placeholder="e.g. 12.75 or 1500" required></label>
             <label>Date<input name="date" type="date" value="${esc(todayIsoFin)}" required></label>
             <label class="wide">Note<input name="note" placeholder="Any source, work, or description" required></label>`,
            'Log Earning',
            async obj => {
              const amt = Number(obj.amount_usd || 0);
              if (!(amt > 0)) return;
              if (liveApi) {
                await apiPost('/api/finance-payout', { project_slug: 'direct', gross: amt, currency: 'USD', fee_pct: 0, payout_date: obj.date, description: obj.note });
              } else {
                liveLedger.entries.push({ id: `pay-${Date.now()}`, date: obj.date || todayIsoFin, kind: 'earning', amount_usd: amt, note: obj.note });
                saveLocalStore(finLedgerKey, liveLedger);
                pushCloudFinance(liveLedger);
                renderFinanceView();
              }
            }
          );
        }
        const qExpBtn = container.querySelector('[data-fin-quick-exp]');
        if (qExpBtn) {
          qExpBtn.onclick = () => openFormModal(
            '01 · Aurum — Log Operating Expense',
            `<label>Amount USD ($)<input name="amount_usd" type="number" step="0.01" min="0.01" value="25" required></label>
             <label>Category<input name="category" value="Cloud Compute" required></label>
             <label class="wide">Date<input name="date" type="date" value="${esc(todayIsoFin)}" required></label>`,
            'Log Expense',
            async obj => {
              if (liveApi) {
                await apiPost('/api/finance-expense', obj);
              } else {
                liveLedger.entries.push({ id: `exp-${Date.now()}`, date: obj.date || todayIsoFin, kind: 'expense', amount_usd: Number(obj.amount_usd || 0), note: obj.category });
                saveLocalStore(finLedgerKey, liveLedger);
                pushCloudFinance(liveLedger);
                renderFinanceView();
              }
            }
          );
        }

        if (liveApi) {
          const expBtn = container.querySelector('[data-fin-add-exp]');
          if (expBtn) {
            expBtn.onclick = () => openFormModal(
              'Log Operating Expense',
              `<label>Amount USD ($)<input name="amount_usd" type="number" step="0.5" value="25" required></label>
               <label>Category<input name="category" value="Cloud Compute" required></label>
               <label>Date<input name="date" type="date" value="${localDateIso(0)}" required></label>
               <label class="wide">Note<input name="notes" placeholder="e.g. GPU cluster, domain, API credits"></label>`,
              'Save Expense',
              async obj => {
                const r = await apiPost('/api/finance-expense', obj);
                if (r) setToast(`Logged -$${obj.amount_usd} expense (${obj.category}).`);
              }
            );
          }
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
               <label>Date<input name="payout_date" type="date" value="${localDateIso(0)}" required></label>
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
                setToast('CFO model analyzing live cash-flow, tax regime, and 5-yr Monte Carlo...');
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

      q('.st-os-root').addEventListener('click', e => {
        const gSync = e.target.closest('[data-global-cloud-sync]');
        if (gSync) openCloudSyncModal();
      });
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
      renderOpsTelemetry();
      renderArchitecture();
      renderWorkflowList();
      const syncActiveAcrossDevices = (force = false) => {
        if (!liveApi && !getCloudSyncCfg()) return;
        pullCloudEphemeris('periastra_scientist_planner_v7', force);
        if (!liveApi) {
          if (force) {
            Object.keys(cloudPillarFetched).forEach(k => delete cloudPillarFetched[k]);
          }
          if (activeTab === 'scientist') renderScientistView();
          else if (activeTab === 'finance') renderFinanceView();
          else if (activeTab === 'webip') renderWebIpView();
          else if (activeTab === 'pipeline') renderPipelineView();
          else if (activeTab === 'marketing') renderMarketingView();
          else if (activeTab === 'brief') renderBriefView();
          else if (activeTab === 'map') renderOpsTelemetry();
        }
      };
      // Live cross-device refresh when switching back to this tab/device (phone Safari BFCache, Mac, Windows) or every 20s
      if (!liveSyncHooksBound) {
        liveSyncHooksBound = true;
        document.addEventListener('visibilitychange', () => {
          if (document.visibilityState === 'visible') syncActiveAcrossDevices(true);
        });
        window.addEventListener('pageshow', () => {
          syncActiveAcrossDevices(true);
        });
        window.addEventListener('online', () => {
          syncActiveAcrossDevices(true);
        });
        window.addEventListener('focus', () => {
          syncActiveAcrossDevices(false);
        });
        liveSyncPollId = setInterval(() => {
          if (document.visibilityState === 'visible') syncActiveAcrossDevices(false);
        }, 20000);
      }
      if (!liveApi && getCloudSyncCfg()) {
        // Auto-sync Ephemeris & Aurum immediately on unlock so all 7 pillars stay live across any device (mobile, iPad, laptop)
        pullCloudEphemeris('periastra_scientist_planner_v7', true);
        const initFin = loadLocalStore('periastra_finance_live_ledger_v1', { entries: [], base_overrides: {} });
        const initFc = loadLocalStore('periastra_treasury_forecast_v1', { weekly_target_usd: 0 });
        pullCloudPillar(
          'finance',
          () => (Array.isArray(initFin.entries) && initFin.entries.length > 0) || (initFin.base_overrides && Object.keys(initFin.base_overrides).length > 0),
          (remote, hasLocal) => {
            const rEntries = Array.isArray(remote.entries) ? remote.entries : [];
            const rOvs = (remote.base_overrides && typeof remote.base_overrides === 'object') ? remote.base_overrides : {};
            const nextLedger = { entries: rEntries, base_overrides: rOvs };
            const hasCloudSync = Boolean(remote._synced_at);
            if (rEntries.length || Object.keys(rOvs).length || hasCloudSync) {
              const prevJson = JSON.stringify({ entries: initFin.entries || [], base_overrides: initFin.base_overrides || {} });
              const nextJson = JSON.stringify(nextLedger);
              const nextFc = remote.forecast_cfg && typeof remote.forecast_cfg === 'object' ? { ...initFc, ...remote.forecast_cfg } : initFc;
              const fcChanged = JSON.stringify(initFc) !== JSON.stringify(nextFc);
              if (prevJson !== nextJson || fcChanged) {
                saveLocalStore('periastra_finance_live_ledger_v1', nextLedger);
                if (fcChanged) saveLocalStore('periastra_treasury_forecast_v1', nextFc);
                if (activeTab === 'finance') renderFinanceView();
              }
            } else if (hasLocal && !hasCloudSync && !Array.isArray(remote.entries)) {
              pushCloudPillar('finance', { ...initFin, forecast_cfg: initFc }, false);
            }
          },
          () => pushCloudPillar('finance', { ...initFin, forecast_cfg: initFc }, true),
          true
        );
      }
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
          const deckBtn = root.querySelector('[data-back-deck]');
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

  const SRC = assetUrl('assets/private/skilltree_os.bin');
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

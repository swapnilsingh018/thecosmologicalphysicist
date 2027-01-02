/* Periastra Labs — Private Founder OS v2
   Clean, calm, zero-noise command console for Swapnil Kumar Singh.
   Supports both encrypted os.html (PBKDF2 + AES-256-GCM) and local live server. */
(() => {
  'use strict';

  const DEFAULT_WORKER_URL = 'https://periastra-exact-cron.periastra-swapnil.workers.dev';
  const CLOUD_CFG_KEY = 'periastra_cloud_sync_v1';
  const PLANNER_KEY = 'periastra_scientist_planner_v7';
  const LAB_KEY = 'periastra_os_v2_laboratory';
  const OUTREACH_KEY = 'periastra_os_v2_outreach';
  const NOTES_KEY = 'periastra_os_v2_notes';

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
    if (/^(?:\/(?!\/)|[a-z0-9._/-]+\.html(?:[?#]|$))/i.test(s)) return esc(s);
    return '#';
  };

  const loadStore = (key, fallback) => {
    try {
      const raw = localStorage.getItem(key);
      if (raw) return JSON.parse(raw);
    } catch {}
    return JSON.parse(JSON.stringify(fallback));
  };

  const saveStore = (key, val) => {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
  };

  const uid = prefix => `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 6)}`;

  const todayIso = () => {
    try {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Rome' }).format(new Date());
    } catch {
      return new Date().toISOString().slice(0, 10);
    }
  };

  const WORKSPACES = [
    {
      id: 'command',
      code: '01 · Command',
      name: 'Zenith',
      role: 'Executive Command',
      emblem: 'assets/periastra-suite/emblem-os-zenith-3d.jpg',
      desc: 'Top founder priorities, quick workspace launchpad, 6 industry sub-companies & calm focus timer.'
    },
    {
      id: 'planner',
      code: '02 · Planner',
      name: 'Ephemeris',
      role: 'Milestones & Scratchpad',
      emblem: 'assets/periastra-suite/emblem-os-ephemeris-3d.jpg',
      desc: 'Clean Now / This Week / Backlog / Done board & freeform founder scratchpad without rigid clock tags.'
    },
    {
      id: 'divisions',
      code: '03 · Org & IP',
      name: 'Chronos',
      role: 'Org Architecture & IP Vault',
      emblem: 'assets/periastra-suite/emblem-os-chronos-3d.jpg',
      desc: 'Periastra Labs parent hierarchy, 6 sub-companies, Month-1 execution pod, flagship software suites & patent vault.'
    },
    {
      id: 'outreach',
      code: '04 · Pilots',
      name: 'Pulsar',
      role: 'Outreach & Pilot Desk',
      emblem: 'assets/periastra-suite/emblem-os-pulsar-3d.jpg',
      desc: 'Live Google Sheets hub, founder warm threads, pilot stages & 1-click outreach templates.'
    },
    {
      id: 'playbooks',
      code: '05 · Vault',
      name: 'Lyceum',
      role: 'Playbooks & Knowledge',
      emblem: 'assets/periastra-suite/emblem-os-lyceum-3d.jpg',
      desc: 'Searchable technical playbooks, brand voice, governance memos & editable founder notes.'
    }
  ];

  const DIVISIONS = [
    {
      id: 'aether',
      name: 'Periastra Aether',
      industry: 'Core Physical-AI, Verification & Quantum',
      emblem: 'assets/periastra-suite/emblem-aether-3d.jpg',
      software: 'PhyX-Verifier v3.0 · PNN · RLVR · Guard',
      page: 'phyx-verifier.html',
      extra: { label: 'PNN Engine', href: 'pnn.html' }
    },
    {
      id: 'vanguard',
      name: 'Periastra Vanguard',
      industry: 'Aerospace, Space Systems & Defense',
      emblem: 'assets/periastra-suite/emblem-vanguard-3d.jpg',
      software: 'Symplectic Orbital · Compressible Shock CFD',
      page: 'workbench.html',
      extra: { label: 'Aeroacoustics', href: 'projects/bio-inspired-aeroacoustics.html' }
    },
    {
      id: 'atlas',
      name: 'Periastra Atlas',
      industry: 'Semiconductors & AI Infrastructure',
      emblem: 'assets/periastra-suite/emblem-atlas-3d.jpg',
      software: 'CoolOps v3.0 · TraceProof v3.0 · HBM4',
      page: 'coolops.html',
      extra: { label: 'TraceProof', href: 'traceproof.html' }
    },
    {
      id: 'helios',
      name: 'Periastra Helios',
      industry: 'Energy, Power Grids & Fusion',
      emblem: 'assets/periastra-suite/emblem-helios-3d.jpg',
      software: 'GridProof v7.0 · HELIX-FCI MHD · HTS Quench',
      page: 'gridproof.html',
      extra: { label: 'Fusion MHD', href: 'fusion-mhd-ml.html' }
    },
    {
      id: 'meridian',
      name: 'Periastra Meridian',
      industry: 'Automotive, EV Batteries & Mobility',
      emblem: 'assets/periastra-suite/emblem-meridian-3d.jpg',
      software: 'EV 4C Runaway · BMS Conservation · Aero CFD',
      page: 'workbench/ev-4c-runaway.html',
      extra: { label: 'Battery Study', href: 'projects/battery-thermal-management.html' }
    },
    {
      id: 'aurum',
      name: 'Periastra Aurum',
      industry: 'Industrial Optimization & Manufacturing',
      emblem: 'assets/periastra-suite/emblem-aurum-3d.jpg',
      software: 'Discrete Adjoint Topology · Roache GCI · UQ',
      page: 'workbench/adjoint-coldplate-topo.html',
      extra: { label: 'Conformal UQ', href: 'workbench/conformal-calibrator.html' }
    }
  ];

  const SOFTWARE_SUITES = [
    { name: 'Periastra CoolOps v3.0', division: 'Periastra Atlas', repo: 'periastra-coolops-enterprise (Private)', tests: '115/115 + 16 OpenFOAM', href: 'coolops.html', status: 'Production v3.0' },
    { name: 'Periastra TraceProof v3.0', division: 'Periastra Atlas', repo: 'periastra-traceproof-enterprise (Private)', tests: '22/22 + ngspice-47 0.0%', href: 'traceproof.html', status: 'Production v3.0' },
    { name: 'Periastra PhyX-Verifier v3.0', division: 'Periastra Aether', repo: 'periastra-phyx-verifier-enterprise (Private)', tests: '20/20 + 9/9 Catch', href: 'phyx-verifier.html', status: 'Production v3.0' },
    { name: 'Periastra GridProof v7.0', division: 'Periastra Helios', repo: 'periastra-gridproof-enterprise (Private)', tests: '48/48 + 343k/s EMT', href: 'gridproof.html', status: 'Production v7.0' },
    { name: 'Periastra PNN & Guard', division: 'Periastra Aether', repo: 'periastra-pnn / periastra-rlvr (Public)', tests: 'Flux-Exact + LawBench', href: 'pnn.html', status: 'Active Core' }
  ];

  const QUICK_LINKS = [
    { title: 'Q1 Executive OS Sheet', sub: 'Team tasks, sprint tracker & KPIs', href: 'https://docs.google.com/spreadsheets/d/1Cxswr7Dj9y8ZfUoBppqy4MbXmUSVLQCGYTif4qkEMEs/edit' },
    { title: 'CoolOps Outreach Tracker', sub: 'Live B2B, VC & EU incubator funnel', href: 'https://docs.google.com/spreadsheets/d/1OevpNucz_C6veb5xemWFbi6FjbxkjSnrYS1JOvSFdpQ/edit' },
    { title: 'Periastra Labs Drive HQ', sub: 'Data room, NDA, SOW & proof packs', href: 'https://drive.google.com/drive/folders/1KOoipH3yNpM8gqL1v8er5CM0HBTK7qxE' },
    { title: 'Periastra Labs Portal', sub: 'Public company & 6-division website', href: 'lab.html' },
    { title: 'Periastra Studio IDE', sub: 'Live 3D browser physics workbenches', href: 'studio.html' },
    { title: 'GitHub Repositories', sub: 'swapnilsingh018 source & CI status', href: 'https://github.com/swapnilsingh018' }
  ];

  const DEFAULT_IP_ASSETS = [
    { id: 'ip_coolops', title: 'CoolOps Coupled Multiphysics + CBF Supervisory Control', filing: 'UIBM / EPO Filing Prep', division: 'Atlas', status: 'In Progress' },
    { id: 'ip_phyx', title: 'Dual-Solver Anti-Reward-Hacking RLVR Verification Oracle', filing: 'arXiv + Prime Hub v2.0', division: 'Aether', status: 'Live' },
    { id: 'ip_traceproof', title: 'Sub-Second 3D FDTD Adjoint PCB EMI & PDN Synthesis', filing: 'Proprietary Enterprise Core', division: 'Atlas', status: 'Live' },
    { id: 'ip_gridproof', title: 'Metal GPU EMT & 800VDC AI Substation Transient Guard', filing: 'Proprietary Enterprise Core', division: 'Helios', status: 'Live' }
  ];

  const DEFAULT_TEMPLATES = [
    {
      id: 'tpl_shadow_pilot',
      title: 'CoolOps 14-Day Read-Only Shadow Pilot Intro',
      category: 'Data Center / OEM',
      body: 'Hi [Name],\n\nWe built Periastra CoolOps v3.0 — a zero-dependency, read-only first-principles thermal control plane for direct-to-chip liquid-cooled AI racks. Across four pure liquid-cooled HPC archives (Marconi100, ORNL, NREL, RISE two-phase — 35,686 simulated runs), it reduces cooling electricity by 50–70% and eliminates dew-point and N+1 breaches with zero BMS writes.\n\nHappy to run a 14-day read-only shadow replay on an anonymized CSV export or walk through the live twin in 15 minutes next week.\n\nBest,\nSwapnil Kumar Singh\nFounder & CEO, Periastra Labs\nhttps://www.swapnilsingh.co.in/coolops.html'
    },
    {
      id: 'tpl_vc_preseed',
      title: 'Pre-Seed Deep-Tech Investor Note',
      category: 'Investor',
      body: 'Hi [Name],\n\nI am Swapnil Kumar Singh, Founder of Periastra Labs (Florence, Italy). We build certified first-principles Physical AI operating systems across AI infrastructure cooling (CoolOps v3.0), PCB EMI/PDN synthesis (TraceProof v3.0), dual-solver RLVR verification (PhyX-Verifier), and 800VDC power grids (GridProof v7.0).\n\nAll four enterprise engines are live with reproducible multi-archive and 3D OpenFOAM verification packs. I would value 15 minutes to share our technical dossier and early pilot roadmap.\n\nBest,\nSwapnil Kumar Singh\nhttps://www.swapnilsingh.co.in/lab.html'
    },
    {
      id: 'tpl_nda_cover',
      title: 'Mutual NDA & Telemetry Spec Cover Note',
      category: 'Pilot Onboarding',
      body: 'Hi [Name],\n\nThank you for the conversation today. Attached are our Mutual NDA (PL-MNDA) and the 1-page Stage 3 Read-Only Shadow Pilot overview.\n\nAs discussed, CoolOps operates strictly in read-only advisory mode (writes_issued = 0) and runs entirely on-premise with zero external cloud egress. Once the NDA is countersigned, we can ingest a 7- or 14-day historical CSV export and deliver the full physics savings and safety report within 48 hours.\n\nBest,\nSwapnil Kumar Singh'
    }
  ];

  function mountConsole(root, initialState, opts = {}) {
    const STATE = initialState && typeof initialState === 'object' ? initialState : {};
    const liveApi = Boolean(opts.liveApi);
    const onLock = typeof opts.onLock === 'function' ? opts.onLock : null;

    let activeTab = 'command';
    let toastMsg = '';
    let selectedNoteId = '';
    let selectedTplId = '';
    let noteSearch = '';
    let noteEditMode = false;
    let repoSnapshot = [];
    let focusSeconds = 50 * 60;
    let focusDuration = 50 * 60;
    let focusTimerId = null;
    let syncLastAt = 0;
    let syncStateLabel = '';
    const pushTimers = {};

    function getCloudCfg() {
      const local = loadStore(CLOUD_CFG_KEY, null);
      if (local && local.url && local.token) return local;
      if (STATE.cloud_sync && STATE.cloud_sync.url && STATE.cloud_sync.token) return STATE.cloud_sync;
      return null;
    }

    function setToast(msg) {
      toastMsg = String(msg || '');
      const el = root.querySelector('[data-pos-toast]');
      if (el) el.textContent = toastMsg;
    }

    function loadPlanner() {
      const base = STATE.scientist_planner && typeof STATE.scientist_planner === 'object'
        ? STATE.scientist_planner
        : {};
      const stored = loadStore(PLANNER_KEY, base);
      return {
        ...base,
        ...stored,
        priorities: Array.isArray(stored.priorities) ? stored.priorities : (Array.isArray(base.priorities) ? base.priorities : []),
        board_tasks: Array.isArray(stored.board_tasks) ? stored.board_tasks : [],
        notes: typeof stored.notes === 'string' ? stored.notes : (typeof base.notes === 'string' ? base.notes : '')
      };
    }

    function savePlanner(next, immediate = false) {
      saveStore(PLANNER_KEY, next);
      STATE.scientist_planner = next;
      pushCloud('ephemeris', next, immediate);
    }

    function loadLab() {
      const stored = loadStore(LAB_KEY, null);
      if (stored && typeof stored === 'object') {
        return {
          sprints: Array.isArray(stored.sprints) ? stored.sprints : [],
          ip_assets: Array.isArray(stored.ip_assets) && stored.ip_assets.length ? stored.ip_assets : DEFAULT_IP_ASSETS
        };
      }
      return {
        sprints: [
          { id: 'sp_coolops31', title: 'CoolOps v3.1.0-rc1 Production Hardening & 7 CDU OEMs', division: 'Atlas', status: 'In Progress', due: '2027-01-31' },
          { id: 'sp_traceproof', title: 'TraceProof v3.0 Self-Serve & Altium IPC-2581 Validation', division: 'Atlas', status: 'Queued', due: '2027-02-07' }
        ],
        ip_assets: DEFAULT_IP_ASSETS
      };
    }

    function saveLab(next, immediate = false) {
      saveStore(LAB_KEY, next);
      pushCloud('laboratory', next, immediate);
    }

    function loadOutreach() {
      const stored = loadStore(OUTREACH_KEY, null);
      if (stored && typeof stored === 'object') {
        return {
          threads: Array.isArray(stored.threads) ? stored.threads : [],
          templates: Array.isArray(stored.templates) && stored.templates.length ? stored.templates : DEFAULT_TEMPLATES
        };
      }
      const seedThreads = [
        { id: 'th_rolf', org: 'Promersion / OCP Cooling Environments', contact: 'Rolf Brink (Co-Chair)', division: 'Atlas', stage: 'Warm Thread', next: 'Follow up on 4-archive proof & EU operator intro' },
        { id: 'th_atnorth', org: 'atNorth', contact: 'VP Infrastructure & HPC Cooling', division: 'Atlas', stage: 'Warm Signal', next: 'Send CoolOps v3 pilot brief & 40-45C heat reuse note' },
        { id: 'th_unifi', org: 'UniFi Incubator (IUF Fare Impresa)', contact: 'iuf@unifi.it', division: 'Periastra HQ', stage: 'Mailed', next: 'Follow up Jan 7 post-Epifania for spin-off & benchtop rig call' }
      ];
      return { threads: seedThreads, templates: DEFAULT_TEMPLATES };
    }

    function saveOutreach(next, immediate = false) {
      saveStore(OUTREACH_KEY, next);
      pushCloud('client_desk', { threads: next.threads }, immediate);
      pushCloud('communications', { templates: next.templates }, immediate);
    }

    function loadCustomNotes() {
      const stored = loadStore(NOTES_KEY, null);
      if (stored && Array.isArray(stored.items)) return stored.items;
      return [
        {
          id: 'note_founder_rules',
          title: 'Founder Equity, IP & Governance Notes',
          category: 'Founder Memo',
          updated: todayIso(),
          body: 'Core IP Ownership: All foundational patents (UIBM/EPO) and core multiphysics solver architectures remain registered under Swapnil Kumar Singh.\n\nTeam Contributions: Always measure by verifiable GitHub PRs, booked industry calls, signed NDAs, and delivered milestones — with standard 4-year vesting and a 1-year cliff before any formal equity grant.'
        }
      ];
    }

    function saveCustomNotes(items, immediate = false) {
      saveStore(NOTES_KEY, { items });
      pushCloud('operations', { custom_notes: items }, immediate);
    }

    function getPlaybookItems() {
      const custom = loadCustomNotes().map(n => ({
        id: n.id,
        title: n.title || 'Untitled Note',
        category: n.category || 'Founder Note',
        body: n.body || '',
        editable: true,
        updated: n.updated || ''
      }));
      const rawWfs = Array.isArray(STATE.workflows) ? STATE.workflows : [];
      const filteredWfs = rawWfs
        .filter(w => {
          const txt = `${w.path || ''} ${w.title || ''} ${w.cluster || ''}`.toLowerCase();
          return !/(finance|treasury|cfo|bot|wave-?1|wave-?2|wave-?3|cron|ephemeris_bot|aurum_bot)/.test(txt);
        })
        .slice(0, 40)
        .map((w, idx) => ({
          id: `wf_${idx}_${String(w.path || w.title || idx).replace(/[^a-z0-9]/gi, '_')}`,
          title: w.title || w.path || `Playbook ${idx + 1}`,
          category: w.cluster || 'Reference Playbook',
          body: String(w.content || w.body || '').replace(/^---[\s\S]*?---\s*/m, '').trim(),
          editable: false,
          updated: ''
        }));
      return [...custom, ...filteredWfs];
    }

    async function pushCloud(channel, payload, immediate = false) {
      const cfg = getCloudCfg();
      if (!cfg || liveApi) return;
      if (pushTimers[channel]) clearTimeout(pushTimers[channel]);
      const run = async () => {
        try {
          syncStateLabel = 'Saving...';
          updateSyncButton();
          const base = String(cfg.url).replace(/\/+$/, '');
          const endpoint = channel === 'ephemeris'
            ? `${base}/api/ephemeris`
            : `${base}/api/pillar/${encodeURIComponent(channel)}`;
          const bodyObj = channel === 'ephemeris'
            ? { scientist_planner: payload, changed_at: Date.now() }
            : { data: { ...payload, _synced_at: Date.now() } };
          const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cfg.token}` },
            body: JSON.stringify(bodyObj)
          });
          if (res.ok) {
            syncLastAt = Date.now();
            syncStateLabel = 'Cloud Live';
            updateSyncButton();
            if (immediate) setToast('Saved to cloud sync.');
          } else {
            syncStateLabel = `Sync ${res.status}`;
            updateSyncButton();
          }
        } catch {
          syncStateLabel = 'Offline (Local)';
          updateSyncButton();
        }
      };
      if (immediate) {
        await run();
      } else {
        pushTimers[channel] = setTimeout(run, 260);
      }
    }

    async function pullAllFromCloud(silent = true) {
      const cfg = getCloudCfg();
      if (!cfg || liveApi) return false;
      const base = String(cfg.url).replace(/\/+$/, '');
      const headers = { Authorization: `Bearer ${cfg.token}` };
      let okAny = false;
      try {
        syncStateLabel = 'Syncing...';
        updateSyncButton();
        const [rPlan, rLab, rDesk, rComm, rOps] = await Promise.all([
          fetch(`${base}/api/ephemeris`, { headers, cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null),
          fetch(`${base}/api/pillar/laboratory`, { headers, cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null),
          fetch(`${base}/api/pillar/client_desk`, { headers, cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null),
          fetch(`${base}/api/pillar/communications`, { headers, cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null),
          fetch(`${base}/api/pillar/operations`, { headers, cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null)
        ]);
        if (rPlan && rPlan.scientist_planner && typeof rPlan.scientist_planner === 'object') {
          const local = loadPlanner();
          const remote = rPlan.scientist_planner;
          const merged = {
            ...local,
            ...remote,
            priorities: Array.isArray(remote.priorities) && remote.priorities.length ? remote.priorities : local.priorities,
            board_tasks: Array.isArray(remote.board_tasks) && remote.board_tasks.length ? remote.board_tasks : local.board_tasks,
            notes: remote.notes || local.notes || ''
          };
          saveStore(PLANNER_KEY, merged);
          STATE.scientist_planner = merged;
          okAny = true;
        }
        if (rLab && rLab.ok && rLab.data && typeof rLab.data === 'object') {
          const local = loadLab();
          saveStore(LAB_KEY, {
            sprints: Array.isArray(rLab.data.sprints) && rLab.data.sprints.length ? rLab.data.sprints : local.sprints,
            ip_assets: Array.isArray(rLab.data.ip_assets) && rLab.data.ip_assets.length ? rLab.data.ip_assets : local.ip_assets
          });
          okAny = true;
        }
        if ((rDesk && rDesk.ok && rDesk.data) || (rComm && rComm.ok && rComm.data)) {
          const local = loadOutreach();
          saveStore(OUTREACH_KEY, {
            threads: (rDesk && rDesk.data && Array.isArray(rDesk.data.threads) && rDesk.data.threads.length) ? rDesk.data.threads : local.threads,
            templates: (rComm && rComm.data && Array.isArray(rComm.data.templates) && rComm.data.templates.length) ? rComm.data.templates : local.templates
          });
          okAny = true;
        }
        if (rOps && rOps.ok && rOps.data && Array.isArray(rOps.data.custom_notes) && rOps.data.custom_notes.length) {
          saveStore(NOTES_KEY, { items: rOps.data.custom_notes });
          okAny = true;
        }
        syncLastAt = Date.now();
        syncStateLabel = okAny ? 'Cloud Live' : 'Cloud Ready';
        updateSyncButton();
        if (!silent) {
          renderActiveTab();
          setToast(okAny ? 'Cloud state refreshed.' : 'Cloud reachable (using local data).');
        }
        return okAny;
      } catch {
        syncStateLabel = 'Offline (Local)';
        updateSyncButton();
        if (!silent) setToast('Cloud offline — changes stay safely in browser storage.');
        return false;
      }
    }

    async function refreshGitHubRepos() {
      try {
        const res = await fetch('https://api.github.com/users/swapnilsingh018/repos?sort=pushed&per_page=6', { cache: 'no-store' });
        if (!res.ok) return;
        const list = await res.json();
        if (Array.isArray(list)) {
          repoSnapshot = list.map(r => ({
            name: r.name,
            pushed_at: String(r.pushed_at || '').slice(0, 10),
            url: r.html_url,
            lang: r.language || 'Code'
          }));
        }
      } catch {}
    }

    function updateSyncButton() {
      const btn = root.querySelector('[data-pos-sync]');
      if (!btn) return;
      const cfg = getCloudCfg();
      if (!cfg) {
        btn.innerHTML = '<span class="pos-dot is-idle"></span> Connect Sync';
        return;
      }
      const label = syncStateLabel || (syncLastAt ? 'Cloud Live' : 'Cloud Connected');
      btn.innerHTML = `<span class="pos-dot"></span> ${esc(label)}`;
    }

    function openModal(title, bodyHtml, submitLabel, onSubmit) {
      const bg = root.querySelector('[data-pos-modal]');
      root.querySelector('[data-pos-mtitle]').textContent = title;
      root.querySelector('[data-pos-mbody]').innerHTML = `<form id="pos-modal-form" class="pos-form-stack">${bodyHtml}</form>`;
      const foot = root.querySelector('[data-pos-mfoot]');
      foot.innerHTML = '';
      const cancelBtn = document.createElement('button');
      cancelBtn.type = 'button';
      cancelBtn.className = 'pos-btn is-ghost';
      cancelBtn.textContent = 'Cancel';
      cancelBtn.onclick = () => bg.classList.remove('open');
      foot.appendChild(cancelBtn);

      if (submitLabel && onSubmit) {
        const okBtn = document.createElement('button');
        okBtn.type = 'submit';
        okBtn.setAttribute('form', 'pos-modal-form');
        okBtn.className = 'pos-btn is-primary';
        okBtn.textContent = submitLabel;
        foot.appendChild(okBtn);
      }

      const form = root.querySelector('#pos-modal-form');
      form.onsubmit = async e => {
        e.preventDefault();
        if (!onSubmit) return;
        const fd = new FormData(form);
        const obj = {};
        fd.forEach((val, k) => { obj[k] = String(val); });
        try {
          await onSubmit(obj);
          bg.classList.remove('open');
        } catch (err) {
          setToast(err && err.message ? err.message : 'Action failed.');
        }
      };
      bg.classList.add('open');
    }

    function openCloudSyncModal() {
      const cur = getCloudCfg() || { url: DEFAULT_WORKER_URL, token: '' };
      openModal(
        'Two-Way Cloud Sync',
        `<p style="margin:0;font-size:0.8rem;color:var(--pos-ink2);line-height:1.5">Connect your private Cloudflare Worker once so tasks, milestones, IP checklists, outreach notes, and playbooks stay synced between laptop and phone.</p>
         <label>Cloudflare Worker URL<input class="pos-input" name="url" type="url" value="${esc(cur.url || DEFAULT_WORKER_URL)}" required></label>
         <label>Sync Token (stored only in this browser)<input class="pos-input" name="token" type="password" value="${esc(cur.token || '')}" placeholder="Paste OS sync token" required></label>`,
        'Verify & Connect',
        async obj => {
          const url = obj.url.trim().replace(/\/+$/, '');
          const token = obj.token.trim();
          const test = await fetch(`${url}/api/pillars/summary`, {
            headers: { Authorization: `Bearer ${token}` },
            cache: 'no-store'
          });
          if (!test.ok) throw new Error(`Gateway returned HTTP ${test.status}`);
          saveStore(CLOUD_CFG_KEY, { url, token });
          await pullAllFromCloud(false);
          renderActiveTab();
        }
      );
    }

    function exportBackup() {
      const payload = {
        exported_at: new Date().toISOString(),
        planner: loadPlanner(),
        laboratory: loadLab(),
        outreach: loadOutreach(),
        notes: loadCustomNotes()
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `periastra-private-os-backup-${todayIso()}.json`;
      document.body.appendChild(a);
      a.click();
      setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 250);
      setToast('Exported JSON backup.');
    }

    function formatClock(sec) {
      const m = Math.floor(sec / 60);
      const s = sec % 60;
      return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    }

    function wsBannerHtml(id, rightPill = '') {
      const ws = WORKSPACES.find(w => w.id === id);
      if (!ws) return '';
      return `
        <section class="pos-ws-banner">
          <div class="pos-ws-left">
            <div class="pos-ws-logo">
              <img src="${esc(assetUrl(ws.emblem))}" alt="${esc(ws.name)}">
            </div>
            <div style="min-width:0">
              <div class="pos-ws-code">${esc(ws.code)} · ${esc(ws.role)}</div>
              <h3 class="pos-ws-name">${esc(ws.name)}</h3>
              <p class="pos-ws-desc">${esc(ws.desc)}</p>
            </div>
          </div>
          ${rightPill ? `<span class="pos-badge is-gold">${esc(rightPill)}</span>` : ''}
        </section>
      `;
    }

    function renderCommandTab(host) {
      const planner = loadPlanner();
      const openPriorities = planner.priorities.filter(p => !p.done);
      const doneCount = planner.priorities.filter(p => p.done).length;

      host.innerHTML = `
        ${wsBannerHtml('command', `${openPriorities.length} open priorities`)}
        <div class="pos-grid-2">
          <section class="pos-panel">
            <div class="pos-panel-head">
              <div>
                <h3 class="pos-panel-title">Top Priorities</h3>
                <p class="pos-panel-sub">High-leverage focus items across Periastra Labs (${openPriorities.length} open · ${doneCount} completed)</p>
              </div>
              <span class="pos-badge is-gold">Focus</span>
            </div>
            <form class="pos-inline-form" data-prio-form>
              <input class="pos-input" name="title" placeholder="Add a priority (e.g. Review CoolOps v3.1 PR, Prep UniFi IUF call)..." required>
              <select class="pos-select" name="track">
                <option value="Periastra HQ">Periastra HQ</option>
                <option value="Atlas">Atlas</option>
                <option value="Aether">Aether</option>
                <option value="Vanguard">Vanguard</option>
                <option value="Helios">Helios</option>
                <option value="Meridian">Meridian</option>
                <option value="Aurum">Aurum</option>
              </select>
              <select class="pos-select" name="priority">
                <option value="P0">P0</option>
                <option value="P1" selected>P1</option>
                <option value="P2">P2</option>
              </select>
              <button class="pos-btn is-primary" type="submit">Add</button>
            </form>
            <div class="pos-list" data-prio-list>
              ${planner.priorities.length ? planner.priorities.map(p => `
                <div class="pos-item ${p.done ? 'is-done' : ''}">
                  <div class="pos-item-main">
                    <input class="pos-check" type="checkbox" ${p.done ? 'checked' : ''} data-prio-toggle="${esc(p.id)}">
                    <div style="min-width:0">
                      <div class="pos-item-title">${esc(p.title)}</div>
                      <div class="pos-item-meta">
                        <span class="pos-badge ${p.priority === 'P0' ? 'is-coral' : (p.priority === 'P1' ? 'is-gold' : '')}">${esc(p.priority || 'P1')}</span>
                        <span>${esc(p.track || 'Periastra HQ')}</span>
                        ${p.due ? `<span>Due ${esc(p.due)}</span>` : ''}
                      </div>
                    </div>
                  </div>
                  <div class="pos-item-actions">
                    <button class="pos-btn is-ghost is-xs is-danger" type="button" data-prio-del="${esc(p.id)}">Remove</button>
                  </div>
                </div>
              `).join('') : '<div class="pos-panel-sub">No priorities logged yet. Add your top 3 outcomes above.</div>'}
            </div>
          </section>

          <section class="pos-panel">
            <div class="pos-panel-head">
              <div>
                <h3 class="pos-panel-title">Quick Launchpad</h3>
                <p class="pos-panel-sub">Direct access to your live workspace, sheets &amp; portals</p>
              </div>
              <span class="pos-badge">Workspace</span>
            </div>
            <div class="pos-quick-grid">
              ${QUICK_LINKS.map(l => `
                <a class="pos-quick-link" href="${safeUrl(l.href)}" ${/^https?:/i.test(l.href) ? 'target="_blank" rel="noopener noreferrer"' : ''}>
                  <strong>${esc(l.title)} →</strong>
                  <span>${esc(l.sub)}</span>
                </a>
              `).join('')}
            </div>

            <div class="pos-timer-bar">
              <div>
                <div style="font-size:0.74rem;color:var(--pos-ink2)">Deep Work Timer</div>
                <div class="pos-timer-clock" data-timer-clock>${formatClock(focusSeconds)}</div>
              </div>
              <div style="display:flex;gap:6px;flex-wrap:wrap">
                <button class="pos-btn is-xs is-ghost" type="button" data-timer-preset="25">25m</button>
                <button class="pos-btn is-xs is-ghost" type="button" data-timer-preset="50">50m</button>
                <button class="pos-btn is-xs is-ghost" type="button" data-timer-preset="90">90m</button>
                <button class="pos-btn is-xs is-primary" type="button" data-timer-toggle>${focusTimerId ? 'Pause' : 'Start'}</button>
                <button class="pos-btn is-xs is-ghost" type="button" data-timer-reset>Reset</button>
              </div>
            </div>
          </section>
        </div>

        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Periastra Labs — 6 Industry Sub-Companies</h3>
              <p class="pos-panel-sub">Unified division command index with direct product &amp; solver navigation</p>
            </div>
            <a class="pos-btn is-xs" href="lab.html">Open Public Portal →</a>
          </div>
          <div class="pos-div-grid">
            ${DIVISIONS.map(d => `
              <article class="pos-div-card">
                <div class="pos-div-top">
                  <div class="pos-div-logo">
                    <img src="${esc(assetUrl(d.emblem))}" alt="${esc(d.name)}">
                  </div>
                  <div style="min-width:0">
                    <h4 class="pos-div-name">${esc(d.name)}</h4>
                    <p class="pos-div-ind">${esc(d.industry)}</p>
                  </div>
                </div>
                <div style="font-family:var(--pos-mono);font-size:0.72rem;color:var(--pos-ink2)">${esc(d.software)}</div>
                <div class="pos-div-links">
                  <a class="pos-btn is-xs" href="${safeUrl(d.page)}">Primary Surface →</a>
                  <a class="pos-btn is-xs is-ghost" href="${safeUrl(d.extra.href)}">${esc(d.extra.label)}</a>
                </div>
              </article>
            `).join('')}
          </div>
        </section>

        ${repoSnapshot.length ? `
          <section class="pos-panel">
            <div class="pos-panel-head">
              <div>
                <h3 class="pos-panel-title">Recent Public GitHub Activity</h3>
                <p class="pos-panel-sub">Updated on demand when you click Refresh Status</p>
              </div>
              <span class="pos-badge is-green">Live GitHub</span>
            </div>
            <div class="pos-repo-strip">
              ${repoSnapshot.map(r => `
                <a class="pos-repo-card" href="${safeUrl(r.url)}" target="_blank" rel="noopener noreferrer">
                  <strong style="display:block;font-size:0.84rem">${esc(r.name)}</strong>
                  <span style="font-family:var(--pos-mono);font-size:0.71rem;color:var(--pos-ink2)">${esc(r.lang)} · Pushed ${esc(r.pushed_at)}</span>
                </a>
              `).join('')}
            </div>
          </section>
        ` : ''}
      `;

      host.querySelector('[data-prio-form]').onsubmit = e => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const title = String(fd.get('title') || '').trim();
        if (!title) return;
        const next = loadPlanner();
        next.priorities.unshift({
          id: uid('pr'),
          title,
          track: String(fd.get('track') || 'Periastra HQ'),
          priority: String(fd.get('priority') || 'P1'),
          done: false,
          _updated_at: Date.now()
        });
        savePlanner(next, true);
        renderCommandTab(host);
      };

      host.querySelectorAll('[data-prio-toggle]').forEach(cb => {
        cb.onchange = () => {
          const id = cb.dataset.prioToggle;
          const next = loadPlanner();
          next.priorities = next.priorities.map(p => p.id === id ? { ...p, done: cb.checked, _updated_at: Date.now() } : p);
          savePlanner(next, false);
          renderCommandTab(host);
        };
      });

      host.querySelectorAll('[data-prio-del]').forEach(btn => {
        btn.onclick = () => {
          const id = btn.dataset.prioDel;
          const next = loadPlanner();
          next.priorities = next.priorities.filter(p => p.id !== id);
          savePlanner(next, true);
          renderCommandTab(host);
        };
      });

      host.querySelectorAll('[data-timer-preset]').forEach(btn => {
        btn.onclick = () => {
          if (focusTimerId) { clearInterval(focusTimerId); focusTimerId = null; }
          focusDuration = Number(btn.dataset.timerPreset || 50) * 60;
          focusSeconds = focusDuration;
          renderCommandTab(host);
        };
      });
      host.querySelector('[data-timer-toggle]').onclick = () => {
        if (focusTimerId) {
          clearInterval(focusTimerId);
          focusTimerId = null;
          renderCommandTab(host);
          return;
        }
        focusTimerId = setInterval(() => {
          focusSeconds = Math.max(0, focusSeconds - 1);
          const clk = root.querySelector('[data-timer-clock]');
          if (clk) clk.textContent = formatClock(focusSeconds);
          if (focusSeconds === 0) {
            clearInterval(focusTimerId);
            focusTimerId = null;
            setToast('Focus session complete.');
            renderActiveTab();
          }
        }, 1000);
        renderCommandTab(host);
      };
      host.querySelector('[data-timer-reset]').onclick = () => {
        if (focusTimerId) { clearInterval(focusTimerId); focusTimerId = null; }
        focusSeconds = focusDuration;
        renderCommandTab(host);
      };
    }

    function renderPlannerTab(host) {
      const planner = loadPlanner();
      const cols = [
        { id: 'now', label: 'Now' },
        { id: 'week', label: 'This Week' },
        { id: 'backlog', label: 'Backlog' },
        { id: 'done', label: 'Done' }
      ];
      const nextCol = cur => {
        const idx = cols.findIndex(c => c.id === cur);
        return cols[(idx + 1) % cols.length].id;
      };

      host.innerHTML = `
        ${wsBannerHtml('planner', `${planner.board_tasks.length} board items`)}
        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Founder Task Board</h3>
              <p class="pos-panel-sub">Clean milestone tracking without rigid clock schedules or wave timers</p>
            </div>
            <button class="pos-btn is-primary is-xs" type="button" data-add-board-task>+ New Task</button>
          </div>
          <div class="pos-board">
            ${cols.map(col => {
              const items = planner.board_tasks.filter(t => (t.col || 'now') === col.id);
              return `
                <div class="pos-col">
                  <div class="pos-col-head">
                    <span class="pos-col-title">${esc(col.label)}</span>
                    <span class="pos-badge">${items.length}</span>
                  </div>
                  ${items.length ? items.map(t => `
                    <article class="pos-card">
                      <div class="pos-item-title">${esc(t.title)}</div>
                      <div class="pos-item-meta">
                        <span>${esc(t.division || 'Periastra HQ')}</span>
                        ${t.due ? `<span>· ${esc(t.due)}</span>` : ''}
                      </div>
                      <div class="pos-card-foot">
                        <button class="pos-btn is-xs is-ghost" type="button" data-move-task="${esc(t.id)}">Move → ${esc(cols.find(c => c.id === nextCol(col.id)).label)}</button>
                        <button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-task="${esc(t.id)}">×</button>
                      </div>
                    </article>
                  `).join('') : '<div style="font-size:0.76rem;color:var(--pos-ink3)">Empty</div>'}
                </div>
              `;
            }).join('')}
          </div>
        </section>

        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Founder Scratchpad</h3>
              <p class="pos-panel-sub">Freeform daily notes, research thoughts &amp; decision log — auto-saved to cloud</p>
            </div>
            <button class="pos-btn is-xs" type="button" data-save-scratch>Save Now</button>
          </div>
          <textarea class="pos-textarea" data-scratch-area placeholder="Write strategic notes, research insights, or meeting follow-ups...">${esc(planner.notes || '')}</textarea>
        </section>
      `;

      host.querySelector('[data-add-board-task]').onclick = () => {
        openModal(
          'Add Planner Task',
          `<label>Task Title<input class="pos-input" name="title" required placeholder="e.g. Finalize CoolOps Stage 3 pilot review"></label>
           <label>Division
             <select class="pos-select" name="division">
               <option>Periastra HQ</option><option>Periastra Aether</option><option>Periastra Vanguard</option>
               <option>Periastra Atlas</option><option>Periastra Helios</option><option>Periastra Meridian</option><option>Periastra Aurum</option>
             </select>
           </label>
           <label>Column
             <select class="pos-select" name="col">
               <option value="now">Now</option><option value="week" selected>This Week</option><option value="backlog">Backlog</option><option value="done">Done</option>
             </select>
           </label>
           <label>Target Date (optional)<input class="pos-input" name="due" type="date"></label>`,
          'Add Task',
          obj => {
            const next = loadPlanner();
            next.board_tasks.unshift({
              id: uid('tk'),
              title: obj.title.trim(),
              division: obj.division,
              col: obj.col,
              due: obj.due || '',
              _updated_at: Date.now()
            });
            savePlanner(next, true);
            renderPlannerTab(host);
          }
        );
      };

      host.querySelectorAll('[data-move-task]').forEach(btn => {
        btn.onclick = () => {
          const id = btn.dataset.moveTask;
          const next = loadPlanner();
          next.board_tasks = next.board_tasks.map(t => t.id === id ? { ...t, col: nextCol(t.col || 'now'), _updated_at: Date.now() } : t);
          savePlanner(next, false);
          renderPlannerTab(host);
        };
      });

      host.querySelectorAll('[data-del-task]').forEach(btn => {
        btn.onclick = () => {
          const id = btn.dataset.delTask;
          const next = loadPlanner();
          next.board_tasks = next.board_tasks.filter(t => t.id !== id);
          savePlanner(next, true);
          renderPlannerTab(host);
        };
      });

      const area = host.querySelector('[data-scratch-area]');
      let scratchTimer = null;
      area.oninput = () => {
        if (scratchTimer) clearTimeout(scratchTimer);
        scratchTimer = setTimeout(() => {
          const next = loadPlanner();
          next.notes = area.value;
          savePlanner(next, false);
        }, 450);
      };
      host.querySelector('[data-save-scratch]').onclick = () => {
        const next = loadPlanner();
        next.notes = area.value;
        savePlanner(next, true);
        setToast('Scratchpad saved.');
      };
    }

    function renderDivisionsIpTab(host) {
      const lab = loadLab();
      host.innerHTML = `
        ${wsBannerHtml('divisions', 'Parent + 6 Divisions')}
        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Periastra Labs — Organizational Structure &amp; Month-1 Pod</h3>
              <p class="pos-panel-sub">Parent IP apex over 6 industry sub-companies · Month-1 focus on Periastra Atlas / CoolOps Enterprise</p>
            </div>
            <a class="pos-btn is-xs" href="https://docs.google.com/spreadsheets/d/1Cxswr7Dj9y8ZfUoBppqy4MbXmUSVLQCGYTif4qkEMEs/edit" target="_blank" rel="noopener noreferrer">Open Month-1 Sheet →</a>
          </div>
          <div class="pos-org-apex">
            <div style="display:flex;align-items:center;gap:12px">
              <div class="pos-emblem-stage"><img src="${esc(assetUrl('assets/periastra-suite/periastra-emblem-3d.jpg'))}" alt="Periastra Labs"></div>
              <div>
                <div class="pos-ws-code">Parent Company Apex · 100% Core IP Ownership</div>
                <strong style="font-size:1rem">Periastra Labs — Swapnil Kumar Singh</strong>
                <div style="font-size:0.78rem;color:var(--pos-ink2);margin-top:2px">Founder, CEO &amp; Chief Physicist · Owns UIBM/EPO patents, core multiphysics solvers, final strategy &amp; enterprise closing across all 6 divisions.</div>
              </div>
            </div>
            <span class="pos-badge is-gold">6 Sub-Companies</span>
          </div>
          <div class="pos-org-pods">
            <article class="pos-org-pod">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
                <h4>Periastra Atlas — CoolOps v3.1.0 Engineering</h4>
                <span class="pos-badge is-green">Syed Taimoor Nawaz Ali</span>
              </div>
              <div style="font-family:var(--pos-mono);font-size:0.71rem;color:var(--pos-ink3)">Month-1 Track (Jan 4 – Jan 31) · periastra-coolops-enterprise</div>
              <ul>
                <li><strong>W1:</strong> Server declarative route-table, bounded ThreadPoolExecutor, HttpOnly RBAC &amp; modular Cockpit UI.</li>
                <li><strong>W2:</strong> 4 new CDU OEMs (Schneider, STULZ, Boyd, nVent — 7 total) + pure-stdlib OPC-UA bridge.</li>
                <li><strong>W3:</strong> &lt;80 MB Alpine Docker, Grafana dashboard JSON, Helm chart &amp; Slurm DEB/RPM.</li>
                <li><strong>W4:</strong> 10k wire fuzzer, CycloneDX SBOM, 100 MW scaling (&lt;15 ms p99), 72h soak &amp; v3.1.0 tag.</li>
              </ul>
            </article>
            <article class="pos-org-pod">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
                <h4>Periastra Atlas — GTM, Data Room &amp; Programs</h4>
                <span class="pos-badge is-gold">Rajesh Kumar Kumawat</span>
              </div>
              <div style="font-family:var(--pos-mono);font-size:0.71rem;color:var(--pos-ink3)">Month-1 Track (Jan 4 – Jan 31) · Q1 OS Sheet &amp; Live Tracker</div>
              <ul>
                <li><strong>W1:</strong> Dispatch 32 staged v3/incubator drafts, upgrade direct leads &amp; close Data Room / legal PDFs.</li>
                <li><strong>W2:</strong> Wave 2 outreach, UniFi IUF + Italian incubator calls &amp; 3 Commercialista + 3 Patent quotes.</li>
                <li><strong>W3:</strong> &lt;4h Deal Desk NDA/SOW flow, imec.istart + NVIDIA Inception + EU grant packs &amp; 15 partners.</li>
                <li><strong>W4:</strong> Close 2+ signed NDAs &amp; 1st site CSV/LOI, submit imec.istart (pre-Feb 1) &amp; Month-1 KPI close.</li>
              </ul>
            </article>
          </div>
        </section>

        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Flagship Software Suites</h3>
              <p class="pos-panel-sub">Active production engines across Periastra Labs</p>
            </div>
            <span class="pos-badge is-green">5 Platforms</span>
          </div>
          <div class="pos-table-wrap">
            <table class="pos-table">
              <thead>
                <tr><th>Software</th><th>Division</th><th>Repository</th><th>Verification</th><th>Status</th><th>Surface</th></tr>
              </thead>
              <tbody>
                ${SOFTWARE_SUITES.map(s => `
                  <tr>
                    <td><strong>${esc(s.name)}</strong></td>
                    <td>${esc(s.division)}</td>
                    <td style="font-family:var(--pos-mono);font-size:0.75rem;color:var(--pos-ink2)">${esc(s.repo)}</td>
                    <td style="font-family:var(--pos-mono);font-size:0.75rem">${esc(s.tests)}</td>
                    <td><span class="pos-badge is-green">${esc(s.status)}</span></td>
                    <td><a class="pos-btn is-xs" href="${safeUrl(s.href)}">Open →</a></td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        </section>

        <div class="pos-grid-equal">
          <section class="pos-panel">
            <div class="pos-panel-head">
              <div>
                <h3 class="pos-panel-title">Active Engineering Sprints</h3>
                <p class="pos-panel-sub">Release milestones tracked privately across divisions</p>
              </div>
              <button class="pos-btn is-xs is-primary" type="button" data-add-sprint>+ Add Sprint</button>
            </div>
            <div class="pos-list">
              ${lab.sprints.length ? lab.sprints.map(sp => `
                <div class="pos-item">
                  <div style="min-width:0">
                    <div class="pos-item-title">${esc(sp.title)}</div>
                    <div class="pos-item-meta">
                      <span class="pos-badge is-gold">${esc(sp.status || 'Active')}</span>
                      <span>${esc(sp.division || 'Atlas')}</span>
                      ${sp.due ? `<span>· Target ${esc(sp.due)}</span>` : ''}
                    </div>
                  </div>
                  <div class="pos-item-actions">
                    <button class="pos-btn is-xs is-ghost" type="button" data-cycle-sprint="${esc(sp.id)}">Advance</button>
                    <button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-sprint="${esc(sp.id)}">×</button>
                  </div>
                </div>
              `).join('') : '<div class="pos-panel-sub">No active sprints logged.</div>'}
            </div>
          </section>

          <section class="pos-panel">
            <div class="pos-panel-head">
              <div>
                <h3 class="pos-panel-title">Patent &amp; IP Vault Checklist</h3>
                <p class="pos-panel-sub">UIBM / EPO patent tracks, manuscripts &amp; core solver sovereignty</p>
              </div>
              <button class="pos-btn is-xs is-primary" type="button" data-add-ip>+ Add IP Asset</button>
            </div>
            <div class="pos-list">
              ${lab.ip_assets.map(ip => `
                <div class="pos-item">
                  <div style="min-width:0">
                    <div class="pos-item-title">${esc(ip.title)}</div>
                    <div class="pos-item-meta">
                      <span class="pos-badge ${ip.status === 'Live' ? 'is-green' : 'is-gold'}">${esc(ip.status || 'In Progress')}</span>
                      <span>${esc(ip.filing || '')}</span>
                      <span>· ${esc(ip.division || 'Aether')}</span>
                    </div>
                  </div>
                  <div class="pos-item-actions">
                    <button class="pos-btn is-xs is-ghost" type="button" data-cycle-ip="${esc(ip.id)}">Status</button>
                    <button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-ip="${esc(ip.id)}">×</button>
                  </div>
                </div>
              `).join('')}
            </div>
          </section>
        </div>
      `;

      host.querySelector('[data-add-sprint]').onclick = () => {
        openModal(
          'Add Engineering Sprint',
          `<label>Milestone Title<input class="pos-input" name="title" required placeholder="e.g. CoolOps v3.1 Alpine Docker + Helm"></label>
           <label>Division<input class="pos-input" name="division" value="Atlas"></label>
           <label>Target Date<input class="pos-input" name="due" type="date"></label>`,
          'Save Sprint',
          obj => {
            const next = loadLab();
            next.sprints.unshift({ id: uid('sp'), title: obj.title.trim(), division: obj.division.trim() || 'Atlas', due: obj.due || '', status: 'In Progress' });
            saveLab(next, true);
            renderDivisionsIpTab(host);
          }
        );
      };

      host.querySelectorAll('[data-cycle-sprint]').forEach(btn => {
        btn.onclick = () => {
          const order = ['Queued', 'In Progress', 'Review', 'Done'];
          const next = loadLab();
          next.sprints = next.sprints.map(s => s.id === btn.dataset.cycleSprint ? { ...s, status: order[(order.indexOf(s.status) + 1) % order.length] } : s);
          saveLab(next, false);
          renderDivisionsIpTab(host);
        };
      });
      host.querySelectorAll('[data-del-sprint]').forEach(btn => {
        btn.onclick = () => {
          const next = loadLab();
          next.sprints = next.sprints.filter(s => s.id !== btn.dataset.delSprint);
          saveLab(next, true);
          renderDivisionsIpTab(host);
        };
      });

      host.querySelector('[data-add-ip]').onclick = () => {
        openModal(
          'Add Patent / IP Record',
          `<label>Asset Title<input class="pos-input" name="title" required placeholder="e.g. Quantum BTE Cold-Plate Adjoint Filing"></label>
           <label>Filing / Jurisdiction<input class="pos-input" name="filing" value="UIBM / EPO"></label>
           <label>Division<input class="pos-input" name="division" value="Aether"></label>`,
          'Save Record',
          obj => {
            const next = loadLab();
            next.ip_assets.unshift({ id: uid('ip'), title: obj.title.trim(), filing: obj.filing.trim(), division: obj.division.trim() || 'Aether', status: 'In Progress' });
            saveLab(next, true);
            renderDivisionsIpTab(host);
          }
        );
      };

      host.querySelectorAll('[data-cycle-ip]').forEach(btn => {
        btn.onclick = () => {
          const order = ['Drafting', 'In Progress', 'Filed', 'Live'];
          const next = loadLab();
          next.ip_assets = next.ip_assets.map(a => a.id === btn.dataset.cycleIp ? { ...a, status: order[(order.indexOf(a.status) + 1) % order.length] } : a);
          saveLab(next, false);
          renderDivisionsIpTab(host);
        };
      });
      host.querySelectorAll('[data-del-ip]').forEach(btn => {
        btn.onclick = () => {
          const next = loadLab();
          next.ip_assets = next.ip_assets.filter(a => a.id !== btn.dataset.delIp);
          saveLab(next, true);
          renderDivisionsIpTab(host);
        };
      });
    }

    function renderOutreachTab(host) {
      const data = loadOutreach();
      if (!selectedTplId && data.templates.length) selectedTplId = data.templates[0].id;
      const activeTpl = data.templates.find(t => t.id === selectedTplId) || data.templates[0];

      host.innerHTML = `
        ${wsBannerHtml('outreach', `${data.threads.length} warm threads`)}
        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Live Commercial Systems</h3>
              <p class="pos-panel-sub">Your real Google Sheets &amp; Drive data room — no broken scrapers</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="pos-btn is-xs" href="https://docs.google.com/spreadsheets/d/1Cxswr7Dj9y8ZfUoBppqy4MbXmUSVLQCGYTif4qkEMEs/edit" target="_blank" rel="noopener noreferrer">Q1 OS Sheet →</a>
              <a class="pos-btn is-xs" href="https://docs.google.com/spreadsheets/d/1OevpNucz_C6veb5xemWFbi6FjbxkjSnrYS1JOvSFdpQ/edit" target="_blank" rel="noopener noreferrer">Outreach Tracker →</a>
              <a class="pos-btn is-xs" href="https://drive.google.com/drive/folders/1KOoipH3yNpM8gqL1v8er5CM0HBTK7qxE" target="_blank" rel="noopener noreferrer">Drive HQ →</a>
            </div>
          </div>
          <div class="pos-panel-head" style="margin-top:8px">
            <div>
              <h3 class="pos-panel-title">Founder Warm Threads &amp; Priority Pilots</h3>
              <p class="pos-panel-sub">Direct founder-level follow-ups you want front and center</p>
            </div>
            <button class="pos-btn is-xs is-primary" type="button" data-add-thread>+ Add Thread</button>
          </div>
          <div class="pos-table-wrap">
            <table class="pos-table">
              <thead>
                <tr><th>Organization</th><th>Contact</th><th>Division</th><th>Stage</th><th>Next Step</th><th>Actions</th></tr>
              </thead>
              <tbody>
                ${data.threads.length ? data.threads.map(th => `
                  <tr>
                    <td><strong>${esc(th.org)}</strong></td>
                    <td>${esc(th.contact)}</td>
                    <td>${esc(th.division || 'Atlas')}</td>
                    <td><span class="pos-badge is-gold">${esc(th.stage || 'Warm')}</span></td>
                    <td>${esc(th.next || '')}</td>
                    <td style="white-space:nowrap">
                      <button class="pos-btn is-xs is-ghost" type="button" data-cycle-thread="${esc(th.id)}">Stage</button>
                      <button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-thread="${esc(th.id)}">×</button>
                    </td>
                  </tr>
                `).join('') : '<tr><td colspan="6" style="color:var(--pos-ink3)">No warm threads logged yet.</td></tr>'}
              </tbody>
            </table>
          </div>
        </section>

        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Reusable Outreach &amp; Pilot Templates</h3>
              <p class="pos-panel-sub">Clean copy ready for 1-click pasting into Gmail or LinkedIn</p>
            </div>
            <button class="pos-btn is-xs is-primary" type="button" data-add-tpl>+ New Template</button>
          </div>
          <div class="pos-split">
            <div class="pos-split-list">
              ${data.templates.map(t => `
                <button type="button" class="pos-split-item ${activeTpl && activeTpl.id === t.id ? 'is-active' : ''}" data-sel-tpl="${esc(t.id)}">
                  <strong>${esc(t.title)}</strong>
                  <span>${esc(t.category || 'Outreach')}</span>
                </button>
              `).join('')}
            </div>
            <div class="pos-reader">
              ${activeTpl ? `
                <div class="pos-panel-head" style="margin-bottom:8px">
                  <div>
                    <h4 style="margin:0;font-size:0.95rem">${esc(activeTpl.title)}</h4>
                    <span class="pos-panel-sub">${esc(activeTpl.category || '')}</span>
                  </div>
                  <div style="display:flex;gap:6px">
                    <button class="pos-btn is-xs is-primary" type="button" data-copy-tpl>Copy Text</button>
                    <button class="pos-btn is-xs is-ghost" type="button" data-edit-tpl>Edit</button>
                    <button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-tpl>Delete</button>
                  </div>
                </div>
                <pre class="pos-pre">${esc(activeTpl.body)}</pre>
              ` : '<div class="pos-panel-sub">Select or create a template.</div>'}
            </div>
          </div>
        </section>
      `;

      host.querySelector('[data-add-thread]').onclick = () => {
        openModal(
          'Add Warm Thread / Pilot',
          `<label>Organization<input class="pos-input" name="org" required placeholder="e.g. Vertiv EMEA"></label>
           <label>Contact &amp; Role<input class="pos-input" name="contact" required placeholder="e.g. VP Thermal Engineering"></label>
           <label>Division<input class="pos-input" name="division" value="Atlas"></label>
           <label>Next Step<input class="pos-input" name="next" required placeholder="e.g. Send 14-day read-only pilot overview"></label>`,
          'Add Thread',
          obj => {
            const next = loadOutreach();
            next.threads.unshift({ id: uid('th'), org: obj.org.trim(), contact: obj.contact.trim(), division: obj.division.trim() || 'Atlas', stage: 'Warm Thread', next: obj.next.trim() });
            saveOutreach(next, true);
            renderOutreachTab(host);
          }
        );
      };

      host.querySelectorAll('[data-cycle-thread]').forEach(btn => {
        btn.onclick = () => {
          const stages = ['Warm Signal', 'Warm Thread', 'Call Booked', 'NDA Sent', 'Pilot Active', 'Closed'];
          const next = loadOutreach();
          next.threads = next.threads.map(th => th.id === btn.dataset.cycleThread ? { ...th, stage: stages[(stages.indexOf(th.stage) + 1) % stages.length] } : th);
          saveOutreach(next, false);
          renderOutreachTab(host);
        };
      });

      host.querySelectorAll('[data-del-thread]').forEach(btn => {
        btn.onclick = () => {
          const next = loadOutreach();
          next.threads = next.threads.filter(th => th.id !== btn.dataset.delThread);
          saveOutreach(next, true);
          renderOutreachTab(host);
        };
      });

      host.querySelectorAll('[data-sel-tpl]').forEach(btn => {
        btn.onclick = () => { selectedTplId = btn.dataset.selTpl; renderOutreachTab(host); };
      });

      host.querySelector('[data-add-tpl]').onclick = () => {
        openModal(
          'New Outreach Template',
          `<label>Title<input class="pos-input" name="title" required placeholder="e.g. Follow-up after technical demo"></label>
           <label>Category<input class="pos-input" name="category" value="Pilot Follow-Up"></label>
           <label>Message Body<textarea class="pos-textarea" name="body" required></textarea></label>`,
          'Save Template',
          obj => {
            const next = loadOutreach();
            const id = uid('tpl');
            next.templates.unshift({ id, title: obj.title.trim(), category: obj.category.trim(), body: obj.body.trim() });
            selectedTplId = id;
            saveOutreach(next, true);
            renderOutreachTab(host);
          }
        );
      };

      if (activeTpl) {
        host.querySelector('[data-copy-tpl]').onclick = async () => {
          try {
            await navigator.clipboard.writeText(activeTpl.body);
            setToast('Template copied to clipboard.');
          } catch {
            setToast('Copy blocked by browser — select text manually.');
          }
        };
        host.querySelector('[data-edit-tpl]').onclick = () => {
          openModal(
            'Edit Template',
            `<label>Title<input class="pos-input" name="title" value="${esc(activeTpl.title)}" required></label>
             <label>Category<input class="pos-input" name="category" value="${esc(activeTpl.category || '')}"></label>
             <label>Body<textarea class="pos-textarea" name="body" required>${esc(activeTpl.body)}</textarea></label>`,
            'Update Template',
            obj => {
              const next = loadOutreach();
              next.templates = next.templates.map(t => t.id === activeTpl.id ? { ...t, title: obj.title.trim(), category: obj.category.trim(), body: obj.body.trim() } : t);
              saveOutreach(next, true);
              renderOutreachTab(host);
            }
          );
        };
        host.querySelector('[data-del-tpl]').onclick = () => {
          const next = loadOutreach();
          next.templates = next.templates.filter(t => t.id !== activeTpl.id);
          selectedTplId = next.templates[0] ? next.templates[0].id : '';
          saveOutreach(next, true);
          renderOutreachTab(host);
        };
      }
    }

    function renderPlaybooksTab(host) {
      const allItems = getPlaybookItems();
      const term = noteSearch.trim().toLowerCase();
      const items = term
        ? allItems.filter(it => `${it.title} ${it.category} ${it.body}`.toLowerCase().includes(term))
        : allItems;
      if (!selectedNoteId && items.length) selectedNoteId = items[0].id;
      const active = items.find(i => i.id === selectedNoteId) || items[0] || null;

      host.innerHTML = `
        ${wsBannerHtml('playbooks', `${items.length} documents`)}
        <section class="pos-panel">
          <div class="pos-panel-head">
            <div>
              <h3 class="pos-panel-title">Playbooks &amp; Founder Knowledge Vault</h3>
              <p class="pos-panel-sub">${items.length} documents searchable instantly · Press / to filter</p>
            </div>
            <button class="pos-btn is-xs is-primary" type="button" data-new-note>+ New Note</button>
          </div>
          <div style="margin-bottom:14px">
            <input class="pos-input" type="search" data-note-search value="${esc(noteSearch)}" placeholder="Search playbooks, brand voice, technical notes, legal memos...">
          </div>
          <div class="pos-split">
            <div class="pos-split-list">
              ${items.length ? items.map(it => `
                <button type="button" class="pos-split-item ${active && active.id === it.id ? 'is-active' : ''}" data-sel-note="${esc(it.id)}">
                  <strong>${esc(it.title)}</strong>
                  <span>${esc(it.category)}${it.editable ? ' · Editable' : ''}</span>
                </button>
              `).join('') : '<div class="pos-panel-sub">No matching documents.</div>'}
            </div>
            <div class="pos-reader">
              ${active ? `
                <div class="pos-panel-head" style="margin-bottom:8px">
                  <div>
                    <h4 style="margin:0;font-size:0.96rem">${esc(active.title)}</h4>
                    <span class="pos-panel-sub">${esc(active.category)}${active.updated ? ` · Updated ${esc(active.updated)}` : ''}</span>
                  </div>
                  <div style="display:flex;gap:6px;flex-wrap:wrap">
                    <button class="pos-btn is-xs" type="button" data-copy-note>Copy</button>
                    ${active.editable ? `<button class="pos-btn is-xs is-ghost" type="button" data-toggle-edit>${noteEditMode ? 'Done' : 'Edit'}</button>` : ''}
                    ${active.editable ? '<button class="pos-btn is-xs is-ghost is-danger" type="button" data-del-note>Delete</button>' : ''}
                  </div>
                </div>
                ${active.editable && noteEditMode ? `
                  <textarea class="pos-textarea" style="min-height:320px" data-edit-note-body>${esc(active.body)}</textarea>
                  <div style="margin-top:10px;display:flex;justify-content:flex-end">
                    <button class="pos-btn is-xs is-primary" type="button" data-save-note-edit>Save Changes</button>
                  </div>
                ` : `<pre class="pos-pre">${esc(active.body || 'Empty note.')}</pre>`}
              ` : '<div class="pos-panel-sub">Select a document or create a new note.</div>'}
            </div>
          </div>
        </section>
      `;

      const searchInp = host.querySelector('[data-note-search]');
      searchInp.oninput = () => {
        noteSearch = searchInp.value;
        noteEditMode = false;
        renderPlaybooksTab(host);
        const restored = host.querySelector('[data-note-search]');
        if (restored) {
          restored.focus();
          restored.setSelectionRange(restored.value.length, restored.value.length);
        }
      };

      host.querySelectorAll('[data-sel-note]').forEach(btn => {
        btn.onclick = () => {
          selectedNoteId = btn.dataset.selNote;
          noteEditMode = false;
          renderPlaybooksTab(host);
        };
      });

      host.querySelector('[data-new-note]').onclick = () => {
        openModal(
          'New Founder Note',
          `<label>Title<input class="pos-input" name="title" required placeholder="e.g. Investor Meeting Debrief"></label>
           <label>Category<input class="pos-input" name="category" value="Founder Memo"></label>
           <label>Content<textarea class="pos-textarea" name="body" required></textarea></label>`,
          'Create Note',
          obj => {
            const notes = loadCustomNotes();
            const id = uid('note');
            notes.unshift({ id, title: obj.title.trim(), category: obj.category.trim() || 'Founder Note', updated: todayIso(), body: obj.body.trim() });
            saveCustomNotes(notes, true);
            selectedNoteId = id;
            noteEditMode = false;
            renderPlaybooksTab(host);
          }
        );
      };

      if (active) {
        host.querySelector('[data-copy-note]').onclick = async () => {
          try {
            await navigator.clipboard.writeText(active.body || '');
            setToast('Document copied to clipboard.');
          } catch {
            setToast('Copy blocked by browser.');
          }
        };
        const editBtn = host.querySelector('[data-toggle-edit]');
        if (editBtn) {
          editBtn.onclick = () => {
            noteEditMode = !noteEditMode;
            renderPlaybooksTab(host);
          };
        }
        const saveEditBtn = host.querySelector('[data-save-note-edit]');
        if (saveEditBtn) {
          saveEditBtn.onclick = () => {
            const body = host.querySelector('[data-edit-note-body]').value;
            const notes = loadCustomNotes().map(n => n.id === active.id ? { ...n, body, updated: todayIso() } : n);
            saveCustomNotes(notes, true);
            noteEditMode = false;
            renderPlaybooksTab(host);
            setToast('Note updated.');
          };
        }
        const delBtn = host.querySelector('[data-del-note]');
        if (delBtn) {
          delBtn.onclick = () => {
            const notes = loadCustomNotes().filter(n => n.id !== active.id);
            saveCustomNotes(notes, true);
            selectedNoteId = '';
            noteEditMode = false;
            renderPlaybooksTab(host);
          };
        }
      }
    }

    function renderActiveTab() {
      const view = root.querySelector('[data-pos-view]');
      if (!view) return;
      root.querySelectorAll('[data-pos-tab]').forEach(b => {
        b.classList.toggle('is-active', b.dataset.posTab === activeTab);
      });
      if (activeTab === 'command') renderCommandTab(view);
      else if (activeTab === 'planner') renderPlannerTab(view);
      else if (activeTab === 'divisions') renderDivisionsIpTab(view);
      else if (activeTab === 'outreach') renderOutreachTab(view);
      else if (activeTab === 'playbooks') renderPlaybooksTab(view);
    }

    function renderShell() {
      root.hidden = false;
      root.innerHTML = `
        <div class="pos-root">
          <div class="pos-wrap">
            <header class="pos-header">
              <div class="pos-brand">
                <div class="pos-emblem-stage">
                  <img src="${esc(assetUrl('assets/periastra-suite/periastra-emblem-3d.jpg'))}" alt="Periastra Labs">
                </div>
                <div>
                  <div class="pos-eyebrow"><span class="pos-dot"></span>Periastra Labs · Private Founder OS</div>
                  <h2 class="pos-title">${esc(STATE.owner || 'Swapnil Kumar Singh')}</h2>
                </div>
              </div>
              <div class="pos-actions">
                <button class="pos-btn is-xs" type="button" data-pos-sync></button>
                <button class="pos-btn is-xs is-ghost" type="button" data-pos-refresh>Refresh Status</button>
                <button class="pos-btn is-xs is-ghost" type="button" data-pos-export>Backup JSON</button>
                ${onLock ? '<button class="pos-btn is-xs is-ghost" type="button" data-pos-lock>Lock</button>' : ''}
              </div>
            </header>

            <div class="pos-nav-row">
              <nav class="pos-nav" aria-label="Founder Workspaces">
                ${WORKSPACES.map(w => `
                  <button type="button" class="pos-nav-btn" data-pos-tab="${esc(w.id)}">
                    <span class="pos-nav-emblem"><img src="${esc(assetUrl(w.emblem))}" alt=""></span>
                    <span>${esc(w.name)}</span>
                    <span class="pos-nav-sub">${esc(w.code.split('·')[1].trim())}</span>
                  </button>
                `).join('')}
              </nav>
              <div class="pos-toast" data-pos-toast>${esc(toastMsg)}</div>
            </div>

            <div data-pos-view></div>
          </div>

          <div class="pos-modal-bg" data-pos-modal role="dialog" aria-modal="true">
            <div class="pos-modal">
              <div class="pos-modal-head">
                <h3 data-pos-mtitle>Dialog</h3>
                <button class="pos-btn is-xs is-ghost" type="button" data-pos-mclose>Esc</button>
              </div>
              <div data-pos-mbody></div>
              <div class="pos-modal-foot" data-pos-mfoot></div>
            </div>
          </div>
        </div>
      `;

      updateSyncButton();

      root.querySelectorAll('[data-pos-tab]').forEach(btn => {
        btn.onclick = () => {
          activeTab = btn.dataset.posTab;
          renderActiveTab();
        };
      });

      root.querySelector('[data-pos-sync]').onclick = openCloudSyncModal;
      root.querySelector('[data-pos-export]').onclick = exportBackup;
      root.querySelector('[data-pos-refresh]').onclick = async () => {
        setToast('Refreshing live status...');
        await Promise.all([pullAllFromCloud(false), refreshGitHubRepos()]);
        renderActiveTab();
        if (!getCloudCfg()) setToast('Refreshed public GitHub activity.');
      };
      const lockBtn = root.querySelector('[data-pos-lock]');
      if (lockBtn && onLock) {
        lockBtn.onclick = () => {
          if (focusTimerId) { clearInterval(focusTimerId); focusTimerId = null; }
          onLock();
        };
      }
      root.querySelector('[data-pos-mclose]').onclick = () => root.querySelector('[data-pos-modal]').classList.remove('open');
      root.querySelector('[data-pos-modal]').onclick = e => {
        if (e.target === e.currentTarget) e.currentTarget.classList.remove('open');
      };

      renderActiveTab();
    }

    document.addEventListener('keydown', e => {
      if (root.hidden) return;
      if (e.key === 'Escape') {
        const modal = root.querySelector('[data-pos-modal]');
        if (modal && modal.classList.contains('open')) modal.classList.remove('open');
        return;
      }
      const tag = (e.target && e.target.tagName) || '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || e.metaKey || e.ctrlKey || e.altKey) return;
      const map = { '1': 'command', '2': 'planner', '3': 'divisions', '4': 'outreach', '5': 'playbooks' };
      if (map[e.key]) {
        activeTab = map[e.key];
        renderActiveTab();
      } else if (e.key === '/') {
        const inp = root.querySelector('input[type="search"]');
        if (inp) { e.preventDefault(); inp.focus(); }
      }
    });

    document.addEventListener('visibilitychange', () => {
      if (!root.hidden && document.visibilityState === 'visible' && getCloudCfg()) {
        pullAllFromCloud(true).then(ok => { if (ok) renderActiveTab(); });
      }
    });

    renderShell();
    if (getCloudCfg()) {
      pullAllFromCloud(true).then(ok => { if (ok) renderActiveTab(); });
    }
  }

  window.PeriastraConsole = { mount: mountConsole };

  // Encrypted os.html bootstrap (PBKDF2 + AES-256-GCM)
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

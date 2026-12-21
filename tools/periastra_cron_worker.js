/**
 * Periastra Unified Cloud Gateway (Cloudflare Worker — 100% Free Tier, 24/7 Laptop-Off).
 *
 * Powers ALL 7 Periastra Pillars with one clean, reusable serverless pattern:
 *   1. Exact-Second Cloud Cron Dispatcher (`scheduled()` -> GitHub `workflow_dispatch`)
 *   2. Instant Real-Time Telegram Webhooks (`POST /tg/scientist`, extensible to `/tg/<pillar>`)
 *      -> Sub-second (< 1s) real bounce-back replies & 1-tap inline buttons, reading/writing
 *         `periastra-cloud-ops/ops/scientist_planner.json` directly via GitHub Contents API.
 *   3. Live Website Two-Way Sync (`GET/POST /api/ephemeris`)
 *      -> Every +0.5/+1/+1.5h click, output, priority, or meeting on https://www.swapnilsingh.co.in/os.html
 *         syncs directly into `periastra-cloud-ops/ops/scientist_planner.json`, so it is 100% counted
 *         in Telegram queries, daily 07:00 briefs, and the Monday 06:00 Weekly Executive Report.
 *   4. Zero-Cost Same-Day Pre-Meeting Notifications (every-30-min edge check, 0 GitHub Actions minutes)
 *      -> Pings @swapnil_ephemeris_bot on the exact scheduled date 0–35 min before any appointment.
 */

const OWNER = 'swapnilsingh018';
const CLOUD_REPO = 'periastra-cloud-ops';

export const CRON_ROUTES = {
  '58 4 * * 1': {
    label: '00 · Ephemeris Monday 06:00 AM Weekly Report & Schedule',
    repo: CLOUD_REPO,
    workflow: 'scientist-daily-assistant.yml',
    ref: 'main',
    inputs: { mode: 'weekly' }
  },
  '58 5 * * *': {
    label: '00 · Ephemeris Daily 07:00 AM Morning Brief',
    repo: CLOUD_REPO,
    workflow: 'scientist-daily-assistant.yml',
    ref: 'main',
    inputs: { mode: 'morning' }
  },
  '17 6 * * *': {
    label: 'Daily Research & Product Telemetry Engine',
    repo: 'thecosmologicalphysicist',
    workflow: 'daily-research-and-products.yml',
    ref: 'main',
    inputs: { run_llm_bench: 'true' }
  },
  '45 7 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 1 · 08:45 CET Morning)',
    repo: CLOUD_REPO,
    workflow: 'periastra-cloud-agents.yml',
    ref: 'main',
    inputs: { wave: '1', top_n: '2' }
  },
  '13 13 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 2 · Midday)',
    repo: CLOUD_REPO,
    workflow: 'periastra-cloud-agents.yml',
    ref: 'main',
    inputs: { wave: '2', top_n: '2' }
  },
  '23 15 * * *': {
    label: 'Daily Autonomous Site R&D Engineer',
    repo: 'thecosmologicalphysicist',
    workflow: 'daily-site-rd-upgrade.yml',
    ref: 'main',
    inputs: { max_turns: '55' }
  },
  '58 17 * * *': {
    label: '00 · Ephemeris / Vanguard Daily 19:00 Evening Frontier Report',
    repo: CLOUD_REPO,
    workflow: 'scientist-daily-assistant.yml',
    ref: 'main',
    inputs: { mode: 'vanguard' }
  },
  '13 18 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 3 · Evening)',
    repo: CLOUD_REPO,
    workflow: 'periastra-cloud-agents.yml',
    ref: 'main',
    inputs: { wave: '3', top_n: '2' }
  },
  '29 5 * * 0': {
    label: 'Weekly INSPIRE & arXiv Citation Sync',
    repo: 'thecosmologicalphysicist',
    workflow: 'weekly-sync.yml',
    ref: 'main',
    inputs: {}
  },
  '58 17 * * 6': {
    label: '01 · Aurum Saturday 19:00 CET Weekly CFO & Economist Statement',
    repo: CLOUD_REPO,
    workflow: 'aurum-treasury-bot.yml',
    ref: 'main',
    inputs: { mode: 'weekly' }
  },
  '58 6 1 * *': {
    label: '01 · Aurum 1st-of-Month 08:00 CET Monthly Close & Annual Budget Rollup',
    repo: CLOUD_REPO,
    workflow: 'aurum-treasury-bot.yml',
    ref: 'main',
    inputs: { mode: 'monthly' }
  },
  '58 16 * * 0': {
    label: '02 · Aether Sunday 18:00 CET Weekly Laboratory & IP Digest',
    repo: CLOUD_REPO,
    workflow: 'aether-rd-bot.yml',
    ref: 'main',
    inputs: {}
  },
  '28 8 * * 1,4': {
    label: '03 · Parallax Mon & Thu 09:30 CET Deal & Mandate Executive Digest',
    repo: CLOUD_REPO,
    workflow: 'parallax-deals-bot.yml',
    ref: 'main',
    inputs: {}
  },
  '58 16 * * 3': {
    label: '04 · Pulsar Wednesday 18:00 CET Weekly Authority & Citations Digest',
    repo: CLOUD_REPO,
    workflow: 'pulsar-comms-bot.yml',
    ref: 'main',
    inputs: {}
  },
  '58 8 * * 2,5': {
    label: '05 · Zenith Tue & Fri 10:00 CET Client Desk & Milestones Check-In',
    repo: CLOUD_REPO,
    workflow: 'zenith-client-bot.yml',
    ref: 'main',
    inputs: {}
  },
  '58 18 * * 0': {
    label: '06 · Atlas Sunday 20:00 CET Weekly Fleet Health & R&D Upgrade Report',
    repo: CLOUD_REPO,
    workflow: 'atlas-ops-bot.yml',
    ref: 'main',
    inputs: {}
  }
};

const TRACK_SPECS = [
  { id: 'principia', name: 'Principia', dailyTarget: 6.0, wkTarget: 36.0 },
  { id: 'horizon', name: 'Horizon', dailyTarget: 2.5, wkTarget: 15.0 },
  { id: 'vanguard', name: 'Vanguard', dailyTarget: 1.0, wkTarget: 7.0 },
  { id: 'night_desk', name: 'Night Desk', dailyTarget: 5.0, wkTarget: 28.0 }
];

const TRACK_ALIASES = {
  principia: 'principia', unifi: 'principia', study: 'principia', physics: 'principia', exam: 'principia',
  horizon: 'horizon', research: 'horizon', astro: 'horizon', cosmo: 'horizon',
  vanguard: 'vanguard', frontier: 'vanguard', quantum: 'vanguard',
  night_desk: 'night_desk', night: 'night_desk', ai: 'night_desk', eval: 'night_desk', freelance: 'night_desk', mandates: 'night_desk'
};

const ALLOWED_CORS_ORIGINS = new Set([
  'https://www.swapnilsingh.co.in',
  'https://swapnilsingh.co.in',
  'https://swapnilsingh-web.periastra-swapnil.workers.dev',
  'http://127.0.0.1:8787',
  'http://localhost:8787'
]);

const SEC_HEADERS = {
  'Content-Type': 'application/json',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer'
};

function escHtml(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function redactSecretText(text) {
  return String(text || '')
    .replace(/bot\d{6,}:[A-Za-z0-9_-]{20,}/g, 'bot[REDACTED]')
    .replace(/(Bearer\s+)[A-Za-z0-9._\-+/=]{12,}/gi, '$1[REDACTED]')
    .replace(/\b(?:ghp_|github_pat_|AIzaSy|gsk_|sk-or-v1-)[A-Za-z0-9._\-]{12,}/g, '[REDACTED_KEY]');
}

async function timingSafeEqualStr(a, b) {
  const enc = new TextEncoder();
  const [da, db] = await Promise.all([
    crypto.subtle.digest('SHA-256', enc.encode(String(a || ''))),
    crypto.subtle.digest('SHA-256', enc.encode(String(b || '')))
  ]);
  const ba = new Uint8Array(da);
  const bb = new Uint8Array(db);
  let diff = 0;
  for (let i = 0; i < ba.length; i++) diff |= ba[i] ^ bb[i];
  return diff === 0;
}

function cetNow(refDate) {
  const d = refDate ? new Date(refDate) : new Date();
  const y = d.getUTCFullYear();
  // Exact EU DST rule (Europe/Rome): last Sunday of March 01:00 UTC -> last Sunday of October 01:00 UTC
  const mar31 = new Date(Date.UTC(y, 2, 31, 1, 0, 0));
  const dstStart = Date.UTC(y, 2, 31 - mar31.getUTCDay(), 1, 0, 0);
  const oct31 = new Date(Date.UTC(y, 9, 31, 1, 0, 0));
  const dstEnd = Date.UTC(y, 9, 31 - oct31.getUTCDay(), 1, 0, 0);
  const ts = d.getTime();
  const offsetH = ts >= dstStart && ts < dstEnd ? 2 : 1;
  return new Date(ts + offsetH * 3600 * 1000);
}

function isoDateFromUtcDate(d) {
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, '0');
  const day = String(d.getUTCDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function addDaysIso(iso, deltaDays) {
  const dt = new Date(`${iso}T12:00:00Z`);
  dt.setUTCDate(dt.getUTCDate() + deltaDays);
  return isoDateFromUtcDate(dt);
}

function base64EncodeUtf8(str) {
  const bytes = new TextEncoder().encode(str);
  let bin = '';
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin);
}

function base64DecodeUtf8(b64) {
  const clean = String(b64 || '').replace(/\s+/g, '');
  const bin = atob(clean);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new TextDecoder().decode(bytes);
}

function defaultPlannerState() {
  return {
    meetings: [],
    time_blocks: [],
    weekly_timetable: { Mon: [], Tue: [], Wed: [], Thu: [], Fri: [], Sat: [], Sun: [] },
    priorities: [],
    focus_notes: {},
    token_completions: {},
    track_updated_at: {},
    deleted_ids: [],
    productivity_log: [],
    notes: ''
  };
}

function normalizePlanner(raw) {
  const base = defaultPlannerState();
  const obj = raw && typeof raw === 'object' ? raw : {};
  return {
    ...base,
    ...obj,
    meetings: Array.isArray(obj.meetings) ? obj.meetings : [],
    time_blocks: Array.isArray(obj.time_blocks) ? obj.time_blocks : [],
    weekly_timetable: obj.weekly_timetable && typeof obj.weekly_timetable === 'object' ? obj.weekly_timetable : base.weekly_timetable,
    priorities: Array.isArray(obj.priorities) ? obj.priorities : [],
    focus_notes: obj.focus_notes && typeof obj.focus_notes === 'object' ? obj.focus_notes : {},
    token_completions: obj.token_completions && typeof obj.token_completions === 'object' ? obj.token_completions : {},
    track_updated_at: obj.track_updated_at && typeof obj.track_updated_at === 'object' ? obj.track_updated_at : {},
    deleted_ids: Array.isArray(obj.deleted_ids) ? obj.deleted_ids.map(x => String(x)).filter(Boolean).slice(-150) : [],
    productivity_log: Array.isArray(obj.productivity_log) ? obj.productivity_log : [],
    notes: typeof obj.notes === 'string' ? obj.notes : ''
  };
}

function mergeByIdList(existingList, incomingList, deletedSet, keyFn, cap) {
  const map = new Map();
  const order = [];
  const addOrUpdate = (item, isIncoming) => {
    if (!item || typeof item !== 'object') return;
    const id = String(item.id || keyFn(item));
    if (!id || deletedSet.has(id)) return;
    if (!map.has(id)) {
      map.set(id, item);
      order.push(id);
      return;
    }
    const prev = map.get(id);
    const prevTs = Number(prev._updated_at || 0);
    const curTs = Number(item._updated_at || 0);
    if (isIncoming && curTs >= prevTs) {
      map.set(id, { ...prev, ...item });
    } else if (!isIncoming && curTs > prevTs) {
      map.set(id, { ...prev, ...item });
    }
  };
  for (const it of existingList || []) addOrUpdate(it, false);
  for (const it of incomingList || []) addOrUpdate(it, true);
  return order.map(id => map.get(id)).slice(-cap);
}

export function mergePlannerStates(existingRaw, incomingRaw, meta = {}) {
  const existing = normalizePlanner(existingRaw);
  const incoming = normalizePlanner(incomingRaw);
  const changedDay = String(meta.changed_day || '').trim().slice(0, 10);
  const changedTrack = String(meta.changed_track || '').trim();
  const changedAt = Number(meta.changed_at || 0) || Date.now();

  const deletedSet = new Set([
    ...(existing.deleted_ids || []),
    ...(incoming.deleted_ids || []),
    ...((Array.isArray(meta.deleted_ids) ? meta.deleted_ids : []).map(x => String(x)).filter(Boolean))
  ]);

  // Per-day, per-track non-destructive merge:
  // - Explicit newer track_updated_at (or active changed_day+changed_track mutation) wins (supports intentional -0.5 undo!)
  // - Untouched tracks on the same day NEVER get wiped by a stale device
  // - Legacy clients without track_updated_at take Math.max(existing, incoming) so stale tabs never erase newer hours
  const allDays = Array.from(new Set([
    ...Object.keys(existing.token_completions || {}),
    ...Object.keys(incoming.token_completions || {})
  ])).filter(k => /^\d{4}-\d{2}-\d{2}$/.test(k)).sort().slice(-45);

  const mergedTok = {};
  const mergedTrackTs = {};
  for (const dayKey of allDays) {
    const exDay = (existing.token_completions && typeof existing.token_completions[dayKey] === 'object') ? existing.token_completions[dayKey] : {};
    const incDay = (incoming.token_completions && typeof incoming.token_completions[dayKey] === 'object') ? incoming.token_completions[dayKey] : {};
    const exTsDay = (existing.track_updated_at && typeof existing.track_updated_at[dayKey] === 'object') ? existing.track_updated_at[dayKey] : {};
    const incTsDay = (incoming.track_updated_at && typeof incoming.track_updated_at[dayKey] === 'object') ? incoming.track_updated_at[dayKey] : {};
    const tracks = new Set([...Object.keys(exDay), ...Object.keys(incDay)]);
    const outDay = {};
    const outTsDay = {};
    for (const tid of tracks) {
      const hasEx = Object.prototype.hasOwnProperty.call(exDay, tid);
      const hasInc = Object.prototype.hasOwnProperty.call(incDay, tid);
      const exVal = Math.round(Math.max(0, Math.min(18, Number(exDay[tid] || 0))) * 10) / 10;
      const incVal = Math.round(Math.max(0, Math.min(18, Number(incDay[tid] || 0))) * 10) / 10;
      const exTs = Number(exTsDay[tid] || 0);
      let incTs = Number(incTsDay[tid] || 0);
      const isDirectEdit = Boolean(changedDay && changedTrack && dayKey === changedDay && tid === changedTrack);
      if (isDirectEdit && incTs < changedAt) incTs = changedAt;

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
        const maxTs = Math.max(exTs, incTs);
        if (maxTs > 0) outTsDay[tid] = maxTs;
      }
    }
    if (Object.keys(outDay).length) mergedTok[dayKey] = outDay;
    if (Object.keys(outTsDay).length) mergedTrackTs[dayKey] = outTsDay;
  }

  const mergedProd = mergeByIdList(
    existing.productivity_log,
    incoming.productivity_log,
    deletedSet,
    it => `${it.date || ''}|${it.hours || 0}|${String(it.output || '').trim()}`,
    120
  );
  const mergedMtgs = mergeByIdList(
    existing.meetings,
    incoming.meetings,
    deletedSet,
    it => `${it.date || ''}|${it.time || ''}|${String(it.title || '').trim()}`,
    80
  );
  const mergedPris = mergeByIdList(
    existing.priorities,
    incoming.priorities,
    deletedSet,
    it => `${it.track || ''}|${it.due || ''}|${String(it.title || '').trim()}`,
    40
  );

  const hasIncTT = incoming.weekly_timetable && Object.values(incoming.weekly_timetable).some(v => Array.isArray(v) && v.length);
  return {
    ...existing,
    ...incoming,
    weekly_timetable: hasIncTT ? incoming.weekly_timetable : existing.weekly_timetable,
    focus_notes: { ...(existing.focus_notes || {}), ...(incoming.focus_notes || {}) },
    notes: incoming.notes ? incoming.notes : existing.notes,
    token_completions: mergedTok,
    track_updated_at: mergedTrackTs,
    deleted_ids: Array.from(deletedSet).slice(-150),
    productivity_log: mergedProd,
    meetings: mergedMtgs,
    priorities: mergedPris,
    updated_at: new Date().toISOString()
  };
}

function ghHeaders(pat) {
  return {
    Authorization: `Bearer ${pat}`,
    Accept: 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28',
    'User-Agent': 'Periastra-Cloud-Gateway/2.0',
    'Content-Type': 'application/json'
  };
}

async function readOpsJson(env, repoPath, fallback) {
  const pat = (env.GH_DISPATCH_PAT || '').trim();
  if (!pat) return { data: fallback, sha: null, missingPat: true, rawText: '' };
  const url = `https://api.github.com/repos/${OWNER}/${CLOUD_REPO}/contents/${repoPath}?ref=main&_t=${Date.now()}`;
  const resp = await fetch(url, {
    headers: { ...ghHeaders(pat), 'Cache-Control': 'no-cache, no-store, max-age=0', Pragma: 'no-cache' },
    cf: { cacheTtl: 0, cacheEverything: false }
  });
  if (resp.status === 404) return { data: fallback, sha: null, rawText: '' };
  if (!resp.ok) throw new Error(`GitHub read ${repoPath} failed: HTTP ${resp.status}`);
  const payload = await resp.json();
  const text = base64DecodeUtf8(payload.content || '');
  return { data: JSON.parse(text), sha: payload.sha || null, rawText: text };
}

async function writeOpsJsonMerged(env, repoPath, mergeFn, fallback, commitMessage) {
  const pat = (env.GH_DISPATCH_PAT || '').trim();
  if (!pat) throw new Error('GH_DISPATCH_PAT is not configured');
  const url = `https://api.github.com/repos/${OWNER}/${CLOUD_REPO}/contents/${repoPath}`;
  for (let attempt = 1; attempt <= 4; attempt++) {
    const fresh = await readOpsJson(env, repoPath, fallback);
    const mergedObj = mergeFn(fresh.data);
    const nextText = JSON.stringify(mergedObj, null, 2) + '\n';
    if (typeof fresh.rawText === 'string' && fresh.rawText === nextText) {
      return { ok: true, sha: fresh.sha, unchanged: true, data: mergedObj };
    }
    const body = { message: commitMessage, content: base64EncodeUtf8(nextText), branch: 'main' };
    if (fresh.sha) body.sha = fresh.sha;
    const resp = await fetch(url, { method: 'PUT', headers: ghHeaders(pat), body: JSON.stringify(body) });
    if (resp.ok) {
      const out = await resp.json().catch(() => ({}));
      return { ok: true, sha: (out.content && out.content.sha) || fresh.sha, data: mergedObj };
    }
    if ((resp.status === 409 || resp.status === 422) && attempt < 4) {
      continue;
    }
    throw new Error(`GitHub write ${repoPath} failed: HTTP ${resp.status}`);
  }
  return { ok: false, data: fallback };
}

async function writeOpsJson(env, repoPath, dataObj, sha, commitMessage, prevRawText = null) {
  const pat = (env.GH_DISPATCH_PAT || '').trim();
  if (!pat) throw new Error('GH_DISPATCH_PAT is not configured');
  const nextText = JSON.stringify(dataObj, null, 2) + '\n';
  if (typeof prevRawText === 'string' && prevRawText === nextText) {
    return { ok: true, sha, unchanged: true };
  }
  const url = `https://api.github.com/repos/${OWNER}/${CLOUD_REPO}/contents/${repoPath}`;
  const contentB64 = base64EncodeUtf8(nextText);
  let curSha = sha;
  for (let attempt = 1; attempt <= 3; attempt++) {
    const body = { message: commitMessage, content: contentB64, branch: 'main' };
    if (curSha) body.sha = curSha;
    const resp = await fetch(url, { method: 'PUT', headers: ghHeaders(pat), body: JSON.stringify(body) });
    if (resp.ok) {
      const out = await resp.json().catch(() => ({}));
      return { ok: true, sha: (out.content && out.content.sha) || curSha };
    }
    if ((resp.status === 409 || resp.status === 422) && attempt < 3) {
      const fresh = await readOpsJson(env, repoPath, dataObj);
      if (fresh.rawText === nextText) return { ok: true, sha: fresh.sha, unchanged: true };
      curSha = fresh.sha;
      continue;
    }
    throw new Error(`GitHub write ${repoPath} failed: HTTP ${resp.status}`);
  }
  return { ok: false };
}

async function sendTelegramMessage(token, chatId, htmlText, replyMarkup = null) {
  if (!token || !chatId) return { ok: false, skipped: true };
  const lines = String(htmlText || '').split('\n');
  const chunks = [];
  let cur = '';
  for (const line of lines) {
    if ((cur + '\n' + line).length > 3600 && cur) {
      chunks.push(cur.trim());
      cur = line;
    } else {
      cur = cur ? `${cur}\n${line}` : line;
    }
  }
  if (cur.trim()) chunks.push(cur.trim());

  let lastOk = false;
  for (let i = 0; i < Math.min(chunks.length, 6); i++) {
    const payload = {
      chat_id: chatId,
      text: chunks[i],
      parse_mode: 'HTML',
      disable_web_page_preview: true
    };
    if (replyMarkup && i === chunks.length - 1) payload.reply_markup = replyMarkup;
    try {
      const resp = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (resp.ok) {
        lastOk = true;
      } else {
        const plainPayload = {
          chat_id: chatId,
          text: chunks[i].replace(/<[^>]+>/g, ''),
          disable_web_page_preview: true
        };
        if (replyMarkup && i === chunks.length - 1) plainPayload.reply_markup = replyMarkup;
        const resp2 = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(plainPayload)
        });
        lastOk = resp2.ok;
      }
    } catch (err) {
      return { ok: false, error: redactSecretText(err) };
    }
  }
  return { ok: lastOk, chunks: chunks.length };
}

async function notifyTelegram(env, htmlMessage) {
  const token = (env.TELEGRAM_BOT_OPERATIONS || env.TELEGRAM_BOT_TOKEN || '').trim();
  const chatId = (env.TELEGRAM_CHAT_ID || '').trim();
  return sendTelegramMessage(token, chatId, htmlMessage);
}

function computePlannerStats(planner, todayIso) {
  const weekDates = Array.from({ length: 7 }, (_, i) => addDaysIso(todayIso, -i));
  const sevenAgo = weekDates[weekDates.length - 1];
  const todayMap = planner.token_completions[todayIso] || {};
  let todayTrackHrs = 0;
  let weekTrackHrs = 0;
  const tracks = TRACK_SPECS.map(sp => {
    const hToday = Math.max(0, Number(todayMap[sp.id] || 0));
    const hWeek = weekDates.reduce((acc, d) => acc + Math.max(0, Number((planner.token_completions[d] || {})[sp.id] || 0)), 0);
    todayTrackHrs += hToday;
    weekTrackHrs += hWeek;
    return { ...sp, hoursToday: hToday, hoursWeek: hWeek, wkPct: Math.min(100, Math.round((hWeek / sp.wkTarget) * 100)) };
  });
  const todayLogs = planner.productivity_log.filter(e => e.date === todayIso);
  const weekLogs = planner.productivity_log.filter(e => String(e.date || '') >= sevenAgo && String(e.date || '') <= todayIso);
  const todayLogHrs = todayLogs.reduce((a, b) => a + Number(b.hours || 0), 0);
  const weekLogHrs = weekLogs.reduce((a, b) => a + Number(b.hours || 0), 0);
  return {
    todayIso,
    sevenAgo,
    todayHrs: Math.max(todayTrackHrs, todayLogHrs),
    weekHrs: Math.max(weekTrackHrs, weekLogHrs),
    todayOuts: todayLogs.filter(e => String(e.output || '').trim()).length,
    weekOuts: weekLogs.filter(e => String(e.output || '').trim()).length,
    tracks,
    todayLogs,
    weekLogs
  };
}

function parseMeetingDate(body, todayIso) {
  if (/\btomorrow\b/i.test(body)) return addDaysIso(todayIso, 1);
  const mIso = body.match(/\b(20\d{2}-\d{2}-\d{2})\b/);
  if (mIso) return mIso[1];
  const monMap = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
  const mDmy = body.match(/\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b/i);
  const mMdy = body.match(/\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{1,2})\b/i);
  if (mDmy || mMdy) {
    const mon = monMap[(mDmy ? mDmy[2] : mMdy[1]).toLowerCase().slice(0, 3)];
    const dayNum = Number(mDmy ? mDmy[1] : mMdy[2]);
    let yr = Number(todayIso.slice(0, 4));
    let cand = `${yr}-${String(mon).padStart(2, '0')}-${String(dayNum).padStart(2, '0')}`;
    if (cand < addDaysIso(todayIso, -7)) {
      yr += 1;
      cand = `${yr}-${String(mon).padStart(2, '0')}-${String(dayNum).padStart(2, '0')}`;
    }
    return cand;
  }
  const wdMap = { sun: 0, sunday: 0, mon: 1, monday: 1, tue: 2, tues: 2, tuesday: 2, wed: 3, wednesday: 3, thu: 4, thur: 4, thurs: 4, thursday: 4, fri: 5, friday: 5, sat: 6, saturday: 6 };
  for (const [k, idx] of Object.entries(wdMap)) {
    if (new RegExp(`\\b${k}\\b`, 'i').test(body)) {
      const curWd = new Date(`${todayIso}T12:00:00Z`).getUTCDay();
      let delta = (idx - curWd + 7) % 7;
      if (delta === 0 && /\bnext\b/i.test(body)) delta = 7;
      return addDaysIso(todayIso, delta);
    }
  }
  return todayIso;
}

function parseTimeHHMM(body) {
  const m = body.match(/\b(\d{1,2})[:.](\d{2})(?:\s*(am|pm))?\b|\b(\d{1,2})\s*(am|pm)\b/i);
  if (!m) return '15:00';
  let hh = Number(m[1] || m[4]);
  const mm = m[1] ? Number(m[2]) : 0;
  const ap = (m[3] || m[5] || '').toLowerCase();
  if (ap === 'pm' && hh < 12) hh += 12;
  if (ap === 'am' && hh === 12) hh = 0;
  return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`;
}

export function processEphemerisInput(plannerRaw, input, nowDate = new Date()) {
  const planner = normalizePlanner(plannerRaw);
  const cet = cetNow(nowDate);
  const todayIso = isoDateFromUtcDate(cet);
  let mutated = false;

  // 1. Inline callback button taps (`log:<track>:<hours>` or `cmd:vanguard`)
  if (input.callbackData) {
    const raw = String(input.callbackData).trim();
    if (raw === 'cmd:vanguard') {
      return { planner, mutated: false, action: 'vanguard_cmd', toast: 'Loading Vanguard...', replyHtml: '' };
    }
    if (raw.startsWith('log:')) {
      const [, tidRaw, hrsRaw] = raw.split(':');
      const tid = TRACK_ALIASES[(tidRaw || '').toLowerCase()] || tidRaw;
      const spec = TRACK_SPECS.find(s => s.id === tid);
      const delta = Math.max(-6, Math.min(12, Number(hrsRaw || 1)));
      if (spec && !Number.isNaN(delta)) {
        const dayMap = { ...(planner.token_completions[todayIso] || {}) };
        dayMap[tid] = Math.round(Math.max(0, Math.min(18, Number(dayMap[tid] || 0) + delta)) * 10) / 10;
        planner.token_completions[todayIso] = dayMap;
        planner.track_updated_at[todayIso] = { ...(planner.track_updated_at[todayIso] || {}), [tid]: Date.now() };
        mutated = true;
        const st = computePlannerStats(planner, todayIso);
        const bar = st.tracks.map(t => `${t.name} ${t.hoursToday.toFixed(1)}h`).join(' · ');
        return {
          planner,
          mutated,
          action: 'callback_log',
          toast: `+${delta.toFixed(1)}h logged on ${spec.name}`,
          replyHtml: `<b>+${delta.toFixed(1)}h Logged · ${escHtml(spec.name)}</b>\n• <b>Today (${todayIso}):</b> ${escHtml(bar)}\n• <b>7-Day Rolling:</b> <code>${st.weekHrs.toFixed(1)}h</code>`
        };
      }
    }
    return { planner, mutated: false, action: 'ignored', toast: 'Done', replyHtml: '' };
  }

  const txt = String(input.text || '').trim();
  if (!txt) return { planner, mutated: false, action: 'ignored', replyHtml: '' };
  const low = txt.toLowerCase();
  const parts = txt.split(/\s+/);
  const cmd = txt.startsWith('/') ? parts[0].split('@')[0].toLowerCase() : '';

  if (cmd === '/start' || cmd === '/help' || low === 'help') {
    return {
      planner,
      mutated: false,
      action: 'help',
      replyHtml:
        `<b>00 · Ephemeris — Chief of Staff (Real-Time Cloud)</b>\n` +
        `<i>07:00 Morning Schedule · 19:00 Vanguard Frontier Tech · Mon 06:00 Weekly Report</i>\n` +
        `• <code>What was my today's total hrs?</code> or <code>/stats</code> — Live synced hours\n` +
        `• <code>/done 2.5 Verified Kerr shadow solver</code> — Log hours &amp; deliverable\n` +
        `• <code>/token principia 1.5</code> — Quick-log focus hours\n` +
        `• <code>Meeting 22 Dec 15:00 with Prof. Rossi</code> — Schedules &amp; notifies on that day\n` +
        `• <code>/priority Written Exam 2026-12-28</code> — Add exam or active priority\n` +
        `• <code>/today</code> · <code>/weekly</code> · <code>/vanguard</code>`
    };
  }

  // Hours / Progress Query
  if (
    ['/stats', '/hrs', '/progress', '/hours'].includes(cmd) ||
    (/\b(hours?|hrs?|how much|total.*(hr|hour|time)|progress|summary)\b/i.test(low) &&
      !/^(?:\/done|done|finished|completed|worked|logged|\/token|\/log)\b/i.test(low))
  ) {
    const st = computePlannerStats(planner, todayIso);
    const lines = [
      `<b>00 · Ephemeris — Live Focus Hours (${todayIso})</b>`,
      `• <b>Today Total:</b> <code>${st.todayHrs.toFixed(1)}h</code> (${st.todayOuts} deliverable${st.todayOuts === 1 ? '' : 's'})`,
      `• <b>7-Day Rolling:</b> <code>${st.weekHrs.toFixed(1)}h</code> (${st.weekOuts} deliverables)`,
      ''
    ];
    for (const tr of st.tracks) {
      lines.push(`• <b>${escHtml(tr.name)}:</b> <code>${tr.hoursToday.toFixed(1)}h / ${tr.dailyTarget}h</code> today · 7d <code>${tr.hoursWeek.toFixed(1)}h</code>`);
    }
    return { planner, mutated: false, action: 'hours_query', replyHtml: lines.join('\n') };
  }

  // Today's Schedule & Meetings
  if (['/today', '/agenda', '/schedule'].includes(cmd) || /^(today|my schedule|morning brief|agenda)\b/i.test(low)) {
    const st = computePlannerStats(planner, todayIso);
    const todayMtgs = planner.meetings.filter(m => m.date === todayIso && !m.done);
    const activePris = planner.priorities.filter(p => !p.done);
    const lines = [
      `<b>00 · Ephemeris — Today (${todayIso})</b>`,
      `• <b>Focus Logged Today:</b> <code>${st.todayHrs.toFixed(1)}h</code> · <b>7-Day:</b> <code>${st.weekHrs.toFixed(1)}h</code>`,
      ''
    ];
    lines.push('<b>Meetings Today</b>');
    if (todayMtgs.length) {
      for (const m of todayMtgs) lines.push(`• <code>${escHtml(m.time || '--:--')}</code> — ${escHtml(m.title)}${m.location ? ` <i>(${escHtml(m.location)})</i>` : ''}`);
    } else {
      lines.push('• No meetings scheduled today.');
    }
    if (activePris.length) {
      lines.push('', '<b>Active Priorities</b>');
      for (const p of activePris.slice(0, 6)) lines.push(`• <b>${escHtml(p.track || 'Principia')}:</b> ${escHtml(p.title)}${p.due ? ` (${escHtml(p.due)})` : ''}`);
    }
    return { planner, mutated: false, action: 'today', replyHtml: lines.join('\n') };
  }

  // Weekly Report
  if (['/weekly', '/report', '/week'].includes(cmd) || /\b(weekly report|week report|my week)\b/i.test(low)) {
    const st = computePlannerStats(planner, todayIso);
    const wkMtgs = planner.meetings.filter(m => String(m.date || '') >= st.sevenAgo && String(m.date || '') <= todayIso);
    const lines = [
      `<b>00 · Ephemeris — Weekly Executive Report (${st.sevenAgo} → ${todayIso})</b>`,
      `• <b>7-Day Total:</b> <code>${st.weekHrs.toFixed(1)}h</code> · <b>Shipped:</b> <code>${st.weekOuts}</code>`,
      ''
    ];
    for (const tr of st.tracks) {
      lines.push(`• <b>${escHtml(tr.name)}:</b> <code>${tr.hoursWeek.toFixed(1)}h / ${tr.wkTarget}h</code> (${tr.wkPct}%)`);
    }
    if (st.weekLogs.length) {
      lines.push('', '<b>Shipped Deliverables (7 Days)</b>');
      for (const e of st.weekLogs.slice(-8)) lines.push(`• <code>${escHtml(e.date)}</code> (${Number(e.hours || 0).toFixed(1)}h): ${escHtml(e.output)}`);
    }
    if (wkMtgs.length) {
      lines.push('', '<b>Meetings Logged (7 Days)</b>');
      for (const m of wkMtgs.slice(-8)) lines.push(`• <code>${escHtml(m.date)} ${escHtml(m.time || '')}</code> — ${escHtml(m.title)}`);
    }
    return { planner, mutated: false, action: 'weekly', replyHtml: lines.join('\n') };
  }

  // Vanguard on demand
  if (cmd === '/vanguard' || /\b(vanguard|frontier tech|frontier report|evening brief)\b/i.test(low)) {
    return { planner, mutated: false, action: 'vanguard_cmd', replyHtml: '' };
  }

  // Quick focus hours (/token or /log)
  if ((cmd === '/token' || cmd === '/log') && parts.length >= 2) {
    const tid = TRACK_ALIASES[parts[1].toLowerCase()] || parts[1].toLowerCase();
    const spec = TRACK_SPECS.find(s => s.id === tid);
    if (!spec) {
      return { planner, mutated: false, action: 'invalid', replyHtml: 'Usage: <code>/token principia|horizon|vanguard|night_desk [hours]</code>' };
    }
    let delta = 1.0;
    let rest = parts.slice(2);
    if (rest.length && /^\d+(?:\.\d+)?h?$/i.test(rest[0])) {
      delta = Number(rest[0].replace(/h$/i, ''));
      rest = rest.slice(1);
    }
    const dayMap = { ...(planner.token_completions[todayIso] || {}) };
    dayMap[tid] = Math.round(Math.max(0, Math.min(18, Number(dayMap[tid] || 0) + delta)) * 10) / 10;
    planner.token_completions[todayIso] = dayMap;
    planner.track_updated_at[todayIso] = { ...(planner.track_updated_at[todayIso] || {}), [tid]: Date.now() };
    if (rest.length) {
      planner.productivity_log.push({ id: `p-${Date.now()}`, date: todayIso, hours: delta, output: rest.join(' ').slice(0, 200), category: spec.name, _updated_at: Date.now() });
    }
    mutated = true;
    const st = computePlannerStats(planner, todayIso);
    return {
      planner,
      mutated,
      action: 'token',
      replyHtml: `<b>+${delta.toFixed(1)}h Logged · ${escHtml(spec.name)}</b> (<code>${dayMap[tid].toFixed(1)}h</code> today)\n• <b>Today Total:</b> <code>${st.todayHrs.toFixed(1)}h</code> · <b>7-Day:</b> <code>${st.weekHrs.toFixed(1)}h</code>`
    };
  }

  // Log Deliverable (/done 2.5 ... or "Done 2h ...")
  const mDone = txt.match(/^(?:\/done|done|finished|completed|worked|logged)\s+(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hours?)?\b\s*(.*)$/i);
  if (mDone) {
    const hrs = Math.min(18, Math.max(0.1, Number(mDone[1])));
    const desc = (mDone[2] || '').trim() || 'Focused session';
    let tid = 'horizon', cat = 'Horizon';
    if (/\b(exam|study|principia|lecture|course|chapter|revision)\b/i.test(desc)) { tid = 'principia'; cat = 'Principia'; }
    else if (/\b(vanguard|frontier|quantum|post-quantum|hardware|engineering)\b/i.test(desc)) { tid = 'vanguard'; cat = 'Vanguard'; }
    else if (/\b(night|eval|client|freelance|contract|mandate|task)\b/i.test(desc)) { tid = 'night_desk'; cat = 'Night Desk'; }
    planner.productivity_log.push({ id: `p-${Date.now()}`, date: todayIso, hours: hrs, output: desc.slice(0, 220), category: cat, _updated_at: Date.now() });
    const dayMap = { ...(planner.token_completions[todayIso] || {}) };
    dayMap[tid] = Math.round(Math.max(0, Math.min(18, Number(dayMap[tid] || 0) + hrs)) * 10) / 10;
    planner.token_completions[todayIso] = dayMap;
    planner.track_updated_at[todayIso] = { ...(planner.track_updated_at[todayIso] || {}), [tid]: Date.now() };
    mutated = true;
    const st = computePlannerStats(planner, todayIso);
    return {
      planner,
      mutated,
      action: 'done',
      replyHtml: `<b>Output Logged</b> · <code>${hrs.toFixed(1)}h</code> (${escHtml(cat)}) — ${escHtml(desc)}\n• <b>Today Total:</b> <code>${st.todayHrs.toFixed(1)}h</code> · <b>7-Day:</b> <code>${st.weekHrs.toFixed(1)}h</code>`
    };
  }

  // Add Priority / Upcoming Exam (/priority or /exam)
  if ((cmd === '/priority' || cmd === '/exam') && parts.length >= 2) {
    let body = txt.slice(parts[0].length).trim();
    const mDue = body.match(/\b(20\d{2}-\d{2}-\d{2})\b/);
    const due = mDue ? mDue[1] : '';
    if (due) body = body.replace(due, '').replace(/\s+/g, ' ').trim();
    let track = 'Principia';
    if (/\b(cosmo|astro|horizon|paper|thesis)\b/i.test(body)) track = 'Horizon';
    else if (/\b(vanguard|frontier|quantum|pqc)\b/i.test(body)) track = 'Vanguard';
    else if (/\b(night|client|eval|mandate)\b/i.test(body)) track = 'Night Desk';
    planner.priorities.push({ id: `pr-${Date.now()}`, title: body.slice(0, 120) || 'Active Priority', due, track, done: false, completed_on: '' });
    mutated = true;
    return {
      planner,
      mutated,
      action: 'priority',
      replyHtml: `<b>Priority Added (${escHtml(track)})</b>\n• ${escHtml(body.slice(0, 120))}${due ? ` · Due <code>${due}</code>` : ''}\n• Synced to your 07:00 Morning Brief &amp; os.html.`
    };
  }

  // Schedule Meeting / Appointment on Exact Date (/meet OR natural "Meeting / Appointment ...")
  if (cmd === '/meet' || /\b(meeting|appointment|event|call|seminar|interview|scheduled)\b/i.test(low)) {
    const body = cmd === '/meet' ? txt.slice(parts[0].length).trim() : txt;
    const dateIso = parseMeetingDate(body, todayIso);
    const timeStr = parseTimeHHMM(body);
    let loc = 'Video';
    let cleanTitle = body;
    const mLoc = body.match(/\s+(?:at|@|in)\s+([^,;]+)$/i);
    if (mLoc) {
      loc = mLoc[1].trim().slice(0, 60);
      cleanTitle = body.slice(0, mLoc.index).trim();
    }
    cleanTitle = cleanTitle
      .replace(/\b(20\d{2}-\d{2}-\d{2}|tomorrow|today|next)\b/gi, '')
      .replace(/\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b/gi, '')
      .replace(/\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}\b/gi, '')
      .replace(/\b\d{1,2}[:.]\d{2}(?:\s*(?:am|pm))?\b|\b\d{1,2}\s*(?:am|pm)\b/gi, '')
      .replace(/\s+/g, ' ')
      .replace(/^[\s\-:,.]+|[\s\-:,.]+$/g, '') || 'Scheduled Appointment';
    planner.meetings.push({
      id: `m-${Date.now()}`,
      date: dateIso,
      time: timeStr,
      title: cleanTitle.slice(0, 110),
      participant: '',
      location: loc,
      done: false,
      reminded: false
    });
    mutated = true;
    return {
      planner,
      mutated,
      action: 'meet',
      replyHtml:
        `<b>Scheduled on ${dateIso}</b>\n` +
        `• <code>${timeStr}</code> — ${escHtml(cleanTitle.slice(0, 110))} <i>(${escHtml(loc)})</i>\n` +
        `• You will be notified on <b>${dateIso}</b> at 07:00 AM and ~30 min before the appointment.`
    };
  }

  // Fallback: capture note cleanly & confirm instantly
  const stamp = `${todayIso} ${String(cet.getUTCHours()).padStart(2, '0')}:${String(cet.getUTCMinutes()).padStart(2, '0')}`;
  planner.notes = `${(planner.notes || '').trim()}\n- [${stamp}] ${txt}`.trim();
  mutated = true;
  return {
    planner,
    mutated,
    action: 'note',
    replyHtml: `<b>Captured in Ephemeris Desk</b>\n• ${escHtml(txt.slice(0, 180))}\n<i>Try: <code>What was my today's total hrs?</code> · <code>Done 2h ...</code> · <code>Meeting 22 Dec 15:00 ...</code> · <code>/vanguard</code></i>`
  };
}

const PILLAR_WEBHOOK_MAP = {
  scientist: { code: '00', name: 'Ephemeris', env: 'TELEGRAM_BOT_SCIENTIST', file: 'ops/scientist_planner.json' },
  finance: { code: '01', name: 'Aurum', env: 'TELEGRAM_BOT_TREASURY', file: 'ops/finance/live_ledger.json' },
  laboratory: { code: '02', name: 'Aether', env: 'TELEGRAM_BOT_LABORATORY', file: 'ops/pillar_state/laboratory.json' },
  mandates: { code: '03', name: 'Parallax', env: 'TELEGRAM_BOT_MANDATES', file: 'ops/pillar_state/mandates.json' },
  communications: { code: '04', name: 'Pulsar', env: 'TELEGRAM_BOT_COMMUNICATIONS', file: 'ops/pillar_state/communications.json' },
  client_desk: { code: '05', name: 'Zenith', env: 'TELEGRAM_BOT_CLIENT_DESK', file: 'ops/pillar_state/client_desk.json' },
  operations: { code: '06', name: 'Atlas', env: 'TELEGRAM_BOT_OPERATIONS', file: 'ops/pillar_state/operations.json' }
};

const WORKFLOW_ALIASES = {
  weekly: '58 4 * * 1',
  morning: '58 5 * * *',
  rd: '17 6 * * *',
  wave1: '45 7 * * *',
  wave2: '13 13 * * *',
  site_rd: '23 15 * * *',
  vanguard: '58 17 * * *',
  wave3: '13 18 * * *',
  citations: '29 5 * * 0',
  aurum_weekly: '58 17 * * 6',
  aurum_monthly: '58 6 1 * *',
  aether_weekly: '58 16 * * 0',
  parallax_digest: '28 8 * * 1,4',
  pulsar_weekly: '58 16 * * 3',
  zenith_checkin: '58 8 * * 2,5',
  atlas_weekly: '58 18 * * 0'
};

const FINANCE_KEYBOARD = {
  inline_keyboard: [
    [
      { text: 'Weekly / Monthly / Annual', callback_data: 'fin:cash' },
      { text: 'Undo Last', callback_data: 'fin:undo' }
    ]
  ]
};

function computeFinanceSummary(ledger, todayIso) {
  const entries = Array.isArray(ledger.entries) ? ledger.entries : [];
  const sevenAgo = addDaysIso(todayIso, -6);
  const monthPrefix = todayIso.slice(0, 7);
  const yearPrefix = todayIso.slice(0, 4);
  const dtNow = new Date(`${todayIso}T12:00:00Z`);
  const dow = (dtNow.getUTCDay() + 6) % 7; // 0=Mon..6=Sun
  const weekStart = addDaysIso(todayIso, -dow);
  const dayOfMonth = Math.max(1, dtNow.getUTCDate());
  const daysInMonth = new Date(Date.UTC(dtNow.getUTCFullYear(), dtNow.getUTCMonth() + 1, 0)).getUTCDate();
  const monthsRemaining = Math.max(1, 12 - (dtNow.getUTCMonth() + 1) + 1);

  const sumIn = fn => entries.filter(e => e.kind !== 'expense' && fn(e)).reduce((a, e) => a + Number(e.amount_usd || 0), 0);
  const sumOut = fn => entries.filter(e => e.kind === 'expense' && fn(e)).reduce((a, e) => a + Number(e.amount_usd || 0), 0);
  const ovs = (ledger.base_overrides && typeof ledger.base_overrides === 'object') ? Object.values(ledger.base_overrides) : [];
  const sumOvDelta = fn => ovs.reduce((acc, ov) => {
    if (!ov || !fn(ov)) return acc;
    const orig = Number(ov.orig_amount_usd || 0);
    const next = ov.deleted ? 0 : Number(ov.amount_usd ?? orig);
    return acc + (next - orig);
  }, 0);

  const r2 = v => Math.round((Number(v) || 0) * 100) / 100;
  const todayIn = r2(sumIn(e => e.date === todayIso) + sumOvDelta(o => o.date === todayIso));
  const todayOut = r2(sumOut(e => e.date === todayIso));
  const weekIn = r2(sumIn(e => String(e.date || '') >= weekStart) + sumOvDelta(o => String(o.date || '') >= weekStart));
  const weekOut = r2(sumOut(e => String(e.date || '') >= weekStart));
  const rolling7dIn = r2(sumIn(e => String(e.date || '') >= sevenAgo) + sumOvDelta(o => String(o.date || '') >= sevenAgo));
  const monthIn = r2(sumIn(e => String(e.date || '').startsWith(monthPrefix)) + sumOvDelta(o => String(o.date || '').startsWith(monthPrefix)));
  const monthOut = r2(sumOut(e => String(e.date || '').startsWith(monthPrefix)));
  const ytdIn = r2(sumIn(e => String(e.date || '').startsWith(yearPrefix)) + sumOvDelta(o => String(o.date || '').startsWith(yearPrefix)));
  const ytdOut = r2(sumOut(e => String(e.date || '').startsWith(yearPrefix)));
  const totalIn = r2(sumIn(() => true) + sumOvDelta(() => true));
  const totalOut = r2(sumOut(() => true));

  const customPace = Number((ledger.forecast_cfg && ledger.forecast_cfg.weekly_target_usd) || 0);
  const observedWeeklyPace = Math.round(Math.max(rolling7dIn, (monthIn / dayOfMonth) * 7));
  const weeklyPace = Math.max(observedWeeklyPace, customPace);
  const monthProj = Math.max(Math.round(monthIn), Math.round((monthIn / dayOfMonth) * daysInMonth), Math.round(weeklyPace * 4.33));
  const qtrProj = Math.round(weeklyPace * 13);
  const yr1ProjUsd = Math.max(Math.round(ytdIn), Math.round(weeklyPace * 52));
  const marginPct = ytdIn > 0 ? Math.round(((ytdIn - ytdOut) / ytdIn) * 1000) / 10 : 100;
  const confirmedEur = Math.round(totalIn * 0.92);
  const taxVaultEur = Math.round(confirmedEur * 0.22);
  const safeMonthlyEur = Math.round(Math.max(0, 85000 - confirmedEur) / monthsRemaining);
  return {
    todayIn, todayOut, weekIn, weekOut, rolling7dIn, monthIn, monthOut, ytdIn, ytdOut,
    totalIn, totalOut, weeklyPace, monthProj, qtrProj, yr1ProjUsd, marginPct, taxVaultEur, safeMonthlyEur, count: entries.length
  };
}

export function processPillarTelegramInput(pillarKey, rawState, text, nowDate = new Date()) {
  const cet = cetNow(nowDate);
  const todayIso = isoDateFromUtcDate(cet);
  const txt = String(text || '').trim();
  const parts = txt.split(/\s+/);
  const cmd = txt.startsWith('/') ? parts[0].split('@')[0].toLowerCase() : '';
  const spec = PILLAR_WEBHOOK_MAP[pillarKey] || { code: '06', name: 'Atlas' };

  if (pillarKey === 'finance') {
    const ledger = rawState && typeof rawState === 'object' ? { entries: [], ...rawState } : { entries: [] };
    if (!Array.isArray(ledger.entries)) ledger.entries = [];

    if (cmd === '/undo' || txt === 'fin:undo') {
      if (!ledger.entries.length) {
        return { state: ledger, mutated: false, action: 'undo_empty', replyHtml: '<b>01 · Aurum</b> — Ledger is already empty.', replyMarkup: FINANCE_KEYBOARD };
      }
      const removed = ledger.entries.pop();
      const s = computeFinanceSummary(ledger, todayIso);
      return {
        state: ledger,
        mutated: true,
        action: 'undo',
        toast: 'Removed last entry',
        replyHtml:
          `<b>01 · Aurum — Removed Last Entry</b>\n` +
          `• Removed: <code>$${Number(removed.amount_usd || 0).toLocaleString()}</code> (${escHtml(removed.note || 'entry')})\n` +
          `• <b>Week:</b> <code>$${s.weekIn.toLocaleString()}</code> · <b>Month:</b> <code>$${s.monthIn.toLocaleString()}</code>`,
        replyMarkup: FINANCE_KEYBOARD
      };
    }

    // Free-form edit of last entry's amount (and optional new note): `/edit 1500 updated note`
    if (cmd === '/edit' && parts.length >= 2) {
      const newAmt = Math.max(0, Number(parts[1].replace(/[$,€]/g, '')) || 0);
      const newNote = parts.slice(2).join(' ').trim();
      if (newAmt > 0 && ledger.entries.length) {
        const entry = ledger.entries[ledger.entries.length - 1];
        const oldAmt = Number(entry.amount_usd || 0);
        entry.amount_usd = newAmt;
        if (newNote) entry.note = newNote;
        entry.updated_date = todayIso;
        const s = computeFinanceSummary(ledger, todayIso);
        return {
          state: ledger,
          mutated: true,
          action: 'edit',
          replyHtml:
            `<b>01 · Aurum — Entry Updated</b>\n` +
            `• <code>$${oldAmt.toLocaleString()}</code> → <b><code>$${newAmt.toLocaleString()}</code></b> — ${escHtml(entry.note || 'Entry')}\n` +
            `• <b>Week:</b> <code>$${s.weekIn.toLocaleString()}</code> · <b>Month:</b> <code>$${s.monthIn.toLocaleString()}</code>\n` +
            `• <b>Projections:</b> <code>$${s.monthProj.toLocaleString()}/mo</code> · 90d <code>$${s.qtrProj.toLocaleString()}</code>`,
          replyMarkup: FINANCE_KEYBOARD
        };
      }
    }

    // Expense logging: `/expense 25 Cloud GPU` or `spent $25 GPU`
    const natExp = !cmd && txt.match(/^(?:spent|expense|paid out|cost)\s+\$?(\d+(?:\.\d+)?)\s*(.*)$/i);
    if ((cmd === '/expense' && parts.length >= 2) || natExp) {
      const amt = cmd === '/expense'
        ? Math.max(0, Number(parts[1].replace(/[$,€]/g, '')) || 0)
        : Math.max(0, Number(natExp[1] || 0) || 0);
      const note = cmd === '/expense'
        ? (parts.slice(2).join(' ').trim() || 'Expense')
        : ((natExp[2] || '').trim() || 'Expense');
      if (amt > 0) {
        ledger.entries.push({ id: `exp-${Date.now()}`, date: todayIso, kind: 'expense', amount_usd: amt, note });
        const s = computeFinanceSummary(ledger, todayIso);
        return {
          state: ledger,
          mutated: true,
          action: 'expense',
          replyHtml:
            `<b>01 · Aurum — Expense Logged</b>\n` +
            `• <code>-$${amt.toLocaleString()}</code> — ${escHtml(note)}\n` +
            `• <b>Month Net:</b> <code>$${(s.monthIn - s.monthOut).toLocaleString()}</code>`,
          replyMarkup: FINANCE_KEYBOARD
        };
      }
    }

    // Free-form earning logging: `/add 120 note`, `/paid 12 note`, `120 freelance note`, `$1500 physics work`, `got $12 note`
    const directNum = !cmd && txt.match(/^\+?\$?(\d+(?:\.\d+)?)\s*(.*)$/);
    const natEarn = !cmd && txt.match(/(?:paid|received|earned|payout|got|added|logged)\s*\$?(\d+(?:\.\d+)?)\s*(.*)|(.+?)\s+(?:paid|paying|sent)\s+(?:me\s+)?\$?(\d+(?:\.\d+)?)/i);
    if (((cmd === '/paid' || cmd === '/add' || cmd === '/earn') && parts.length >= 2) || directNum || natEarn) {
      let amt = 0;
      let note = '';
      if (cmd) {
        amt = Math.max(0, Number(parts[1].replace(/[$,€]/g, '')) || 0);
        note = parts.slice(2).join(' ').trim() || 'Earning';
      } else if (directNum) {
        amt = Math.max(0, Number(directNum[1] || 0) || 0);
        note = (directNum[2] || '').trim() || 'Earning';
      } else if (natEarn) {
        amt = Math.max(0, Number(natEarn[1] || natEarn[4] || 0) || 0);
        note = (natEarn[2] || natEarn[3] || '').trim() || 'Earning';
      }
      if (amt > 0) {
        ledger.entries.push({ id: `pay-${Date.now()}`, date: todayIso, kind: 'earning', amount_usd: amt, note });
        const s = computeFinanceSummary(ledger, todayIso);
        return {
          state: ledger,
          mutated: true,
          action: 'paid',
          replyHtml:
            `<b>01 · Aurum — Earning Logged</b>\n` +
            `• <code>+$${amt.toLocaleString(undefined, { minimumFractionDigits: amt % 1 ? 2 : 0, maximumFractionDigits: 2 })}</code> — ${escHtml(note)}\n` +
            `• <b>Today:</b> <code>+$${s.todayIn.toLocaleString()}</code> · <b>Week:</b> <code>$${s.weekIn.toLocaleString()}</code> · <b>Month:</b> <code>$${s.monthIn.toLocaleString()}</code>\n` +
            `• <b>Projected:</b> <code>$${s.monthProj.toLocaleString()}/mo</code> · 90d <code>$${s.qtrProj.toLocaleString()}</code>`,
          replyMarkup: FINANCE_KEYBOARD
        };
      }
    }

    const s = computeFinanceSummary(ledger, todayIso);
    return {
      state: ledger,
      mutated: false,
      action: 'cash_pulse',
      replyHtml:
        `<b>01 · Aurum — Economist Ledger (${todayIso})</b>\n` +
        `• <b>This Week:</b> <code>$${s.weekIn.toLocaleString()}</code> · <b>This Month:</b> <code>$${s.monthIn.toLocaleString()}</code> · <b>YTD:</b> <code>$${s.ytdIn.toLocaleString()}</code>\n` +
        `• <b>Margin:</b> <code>${s.marginPct}%</code> · <b>Annualized Pace:</b> <code>$${s.yr1ProjUsd.toLocaleString()}/yr</code> (<code>$${s.monthProj.toLocaleString()}/mo</code>)\n` +
        `• <b>Italy Tax Vault (22%):</b> <code>€${s.taxVaultEur.toLocaleString()}</code> · <b>Safe Cap Runway:</b> <code>€${s.safeMonthlyEur.toLocaleString()}/mo</code>\n` +
        `<i>Auto-reports Sat 19:00 CET (weekly) &amp; 1st of month (annual archive). Log freely: <code>12 note</code> · <code>/edit 1500</code> · <code>/expense 25 note</code></i>`,
      replyMarkup: FINANCE_KEYBOARD
    };
  }

  // Dedicated Pillar 02 · Aether Laboratory & IP real-time handler (`/tg/laboratory`)
  if (pillarKey === 'laboratory') {
    const AETHER_KB = {
      inline_keyboard: [
        [
          { text: 'Lab & IP Summary', callback_data: 'lab:status' },
          { text: 'Ship Top Sprint', callback_data: 'lab:ship:0' }
        ],
        [
          { text: 'Undo Last Sprint', callback_data: 'lab:undo' }
        ]
      ]
    };
    const stages = ['Backlog', 'Active', 'Verified', 'Shipped'];
    const lab = rawState && typeof rawState === 'object' ? { sprints: [], ip_assets: [], items: [], ...rawState } : { sprints: [], ip_assets: [], items: [] };
    if (!Array.isArray(lab.sprints)) lab.sprints = [];
    if (!Array.isArray(lab.ip_assets)) lab.ip_assets = [];
    if (!Array.isArray(lab.items)) lab.items = [];

    const labSummaryHtml = () => {
      const active = lab.sprints.filter(s => s.stage === 'Active' || s.stage === 'Backlog');
      const shipped = lab.sprints.filter(s => s.stage === 'Verified' || s.stage === 'Shipped');
      const preview = active.slice(0, 4).map((s, i) => `  ${i + 1}. [${escHtml(s.stage || 'Active')}] ${escHtml((s.title || '').slice(0, 90))}`).join('\n');
      return (
        `<b>02 · Aether — Laboratory &amp; IP (${todayIso})</b>\n` +
        `• <b>Sprints:</b> <code>${active.length}</code> active/queued · <code>${shipped.length}</code> verified/shipped\n` +
        `• <b>IP Assets:</b> <code>${lab.ip_assets.length}</code> logged · <b>44 Float64 Solvers</b> online\n` +
        (preview ? `${preview}\n` : '') +
        `<i>Commands: send any sprint text · <code>/ip asset | domain</code> · <code>/advance 1</code> · <code>/done 1</code> · <code>/undo</code></i>`
      );
    };

    if (cmd === '/undo' || txt === 'lab:undo') {
      if (!lab.sprints.length) {
        return { state: lab, mutated: false, action: 'undo_empty', toast: 'No sprints', replyHtml: '<b>02 · Aether</b> — No sprints to remove.', replyMarkup: AETHER_KB };
      }
      const rem = lab.sprints.shift();
      return { state: lab, mutated: true, action: 'undo', toast: 'Removed sprint', replyHtml: `<b>02 · Aether — Removed Sprint</b>\n• ${escHtml(rem.title || 'Sprint')}`, replyMarkup: AETHER_KB };
    }

    if (txt.startsWith('lab:ship:') || cmd === '/done' || cmd === '/ship') {
      const idx = txt.startsWith('lab:ship:') ? Math.max(0, Number(txt.split(':')[2]) || 0) : Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = lab.sprints.filter(s => s.stage !== 'Shipped');
      if (open[idx]) {
        open[idx].stage = 'Shipped';
        return {
          state: lab,
          mutated: true,
          action: 'ship',
          toast: 'Shipped ✓',
          replyHtml: `<b>02 · Aether — Sprint Shipped ✓</b>\n• ${escHtml(open[idx].title)}\n` + labSummaryHtml(),
          replyMarkup: AETHER_KB
        };
      }
      return { state: lab, mutated: false, action: 'status', toast: 'No open sprints', replyHtml: labSummaryHtml(), replyMarkup: AETHER_KB };
    }

    if (cmd === '/advance' && parts.length >= 2) {
      const idx = Math.max(0, (Number(parts[1]) || 1) - 1);
      if (lab.sprints[idx]) {
        const curIdx = Math.max(0, stages.indexOf(lab.sprints[idx].stage || 'Backlog'));
        lab.sprints[idx].stage = stages[(curIdx + 1) % stages.length];
        return {
          state: lab,
          mutated: true,
          action: 'advance',
          replyHtml: `<b>02 · Aether — Stage Updated</b>\n• <code>${escHtml(lab.sprints[idx].stage)}</code> — ${escHtml(lab.sprints[idx].title)}`,
          replyMarkup: AETHER_KB
        };
      }
    }

    if (cmd === '/ip' && parts.length >= 2) {
      const rawIp = parts.slice(1).join(' ').trim();
      const [asset, domain, verif, track] = rawIp.split('|').map(x => x.trim());
      lab.ip_assets.push({
        asset: (asset || rawIp).slice(0, 140),
        domain: (domain || 'R&D').slice(0, 80),
        verification: (verif || 'Logged').slice(0, 80),
        track: (track || 'IP Disclosure').slice(0, 80)
      });
      return {
        state: lab,
        mutated: true,
        action: 'ip',
        replyHtml: `<b>02 · Aether — IP Asset Logged</b>\n• <b>${escHtml(asset || rawIp)}</b> <i>(${escHtml(domain || 'R&D')})</i>\n• Synced to <code>os.html</code> &amp; cloud ledger (<code>${lab.ip_assets.length}</code> assets).`,
        replyMarkup: AETHER_KB
      };
    }

    if (cmd === '/start' || cmd === '/help' || cmd === '/status' || txt === 'lab:status' || /^(?:status|summary|lab|sprints)$/i.test(txt) || (cmd && cmd !== '/sprint')) {
      return { state: lab, mutated: false, action: 'status', replyHtml: labSummaryHtml(), replyMarkup: AETHER_KB };
    }

    const sprintTitle = (cmd === '/sprint' ? parts.slice(1).join(' ') : txt).trim();
    if (sprintTitle) {
      const [titlePart, trackPart] = sprintTitle.split('|').map(x => x.trim());
      lab.sprints.unshift({
        id: `rd-${Date.now()}`,
        title: (titlePart || sprintTitle).slice(0, 180),
        track: (trackPart || 'R&D').slice(0, 60),
        stage: 'Active'
      });
      return {
        state: lab,
        mutated: true,
        action: 'sprint',
        replyHtml: `<b>02 · Aether — R&amp;D Sprint Added</b>\n• [Active] ${escHtml((titlePart || sprintTitle).slice(0, 180))}\n• Synced to <code>os.html</code> &amp; Sunday 18:00 Lab Digest (<code>${lab.sprints.length}</code> sprints).`,
        replyMarkup: AETHER_KB
      };
    }
  }

  // Dedicated Pillar 03 · Parallax Deal & Mandate Intelligence handler (`/tg/mandates`)
  if (pillarKey === 'mandates') {
    const PARALLAX_KB = {
      inline_keyboard: [
        [
          { text: 'Mandates & Grants', callback_data: 'man:status' },
          { text: 'Advance Top', callback_data: 'man:adv:0' }
        ],
        [
          { text: 'Run Wave 1 Radar', callback_data: 'man:wave1' },
          { text: 'Undo Last', callback_data: 'man:undo' }
        ]
      ]
    };
    const mStages = ['Watching', 'Drafting', 'Submitted', 'Shortlisted', 'Won'];
    const stMan = rawState && typeof rawState === 'object' ? { grants: [], items: [], ...rawState } : { grants: [], items: [] };
    if (!Array.isArray(stMan.grants)) stMan.grants = [];
    if (!Array.isArray(stMan.items)) stMan.items = [];

    const manSummaryHtml = () => {
      const active = stMan.grants.filter(g => g.stage !== 'Won');
      const won = stMan.grants.filter(g => g.stage === 'Won');
      const preview = active.slice(0, 5).map((g, i) =>
        `  ${i + 1}. [${escHtml(g.stage || 'Watching')}] <b>${escHtml((g.title || '').slice(0, 80))}</b>` +
        `${g.deadline ? ` · <code>${escHtml(g.deadline)}</code>` : ''}${g.funding ? ` · ${escHtml(g.funding)}` : ''}`
      ).join('\n');
      return (
        `<b>03 · Parallax — Deal &amp; Mandate Desk (${todayIso})</b>\n` +
        `• <b>Active Mandates / Grants:</b> <code>${active.length}</code> · <b>Won:</b> <code>${won.length}</code>\n` +
        `• <b>Digest Cadence:</b> Mon &amp; Thu <code>09:30 CET</code> · 3-Wave Cloud Radar online\n` +
        (preview ? `${preview}\n` : '') +
        `<i>Commands: send <code>Title | Deadline | Value</code> · <code>/advance 1</code> · <code>/won 1</code> · <code>/edit 1 ...</code> · <code>/run wave1</code></i>`
      );
    };

    if (txt === 'man:wave1' || (cmd === '/run' && parts.length >= 2)) {
      const alias = txt === 'man:wave1' ? 'wave1' : parts[1].toLowerCase();
      const allowed = ['wave1', 'wave2', 'wave3', 'parallax_digest'];
      if (allowed.includes(alias) && WORKFLOW_ALIASES[alias] && CRON_ROUTES[WORKFLOW_ALIASES[alias]]) {
        const route = CRON_ROUTES[WORKFLOW_ALIASES[alias]];
        return {
          state: stMan,
          mutated: false,
          action: 'dispatch_request',
          toast: `Dispatched ${alias}`,
          dispatchRoute: route,
          replyHtml: `<b>03 · Parallax — Cloud Radar Dispatched</b>\n• Pipeline: <code>${escHtml(route.label)}</code>`,
          replyMarkup: PARALLAX_KB
        };
      }
      return {
        state: stMan,
        mutated: false,
        action: 'run_help',
        replyHtml: `<b>03 · Parallax</b> — Valid targets: <code>wave1</code>, <code>wave2</code>, <code>wave3</code>, <code>parallax_digest</code>`,
        replyMarkup: PARALLAX_KB
      };
    }

    if (cmd === '/undo' || txt === 'man:undo') {
      if (!stMan.grants.length) {
        return { state: stMan, mutated: false, action: 'undo_empty', toast: 'Empty', replyHtml: '<b>03 · Parallax</b> — No mandates to remove.', replyMarkup: PARALLAX_KB };
      }
      const rem = stMan.grants.shift();
      return { state: stMan, mutated: true, action: 'undo', toast: 'Removed mandate', replyHtml: `<b>03 · Parallax — Removed</b>\n• ${escHtml(rem.title || 'Mandate')}`, replyMarkup: PARALLAX_KB };
    }

    if (txt.startsWith('man:adv:') || cmd === '/advance') {
      const idx = txt.startsWith('man:adv:') ? Math.max(0, Number(txt.split(':')[2]) || 0) : Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stMan.grants.filter(g => g.stage !== 'Won');
      const target = open[idx] || stMan.grants[idx];
      if (target) {
        const ci = Math.max(0, mStages.indexOf(target.stage || 'Watching'));
        target.stage = mStages[(ci + 1) % mStages.length];
        return {
          state: stMan,
          mutated: true,
          action: 'advance',
          toast: `Stage -> ${target.stage}`,
          replyHtml: `<b>03 · Parallax — Stage Advanced</b>\n• <code>${escHtml(target.stage)}</code> — ${escHtml(target.title)}\n` + manSummaryHtml(),
          replyMarkup: PARALLAX_KB
        };
      }
      return { state: stMan, mutated: false, action: 'status', toast: 'No mandates', replyHtml: manSummaryHtml(), replyMarkup: PARALLAX_KB };
    }

    if (cmd === '/done' || cmd === '/won') {
      const idx = Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stMan.grants.filter(g => g.stage !== 'Won');
      if (open[idx]) {
        open[idx].stage = 'Won';
        return {
          state: stMan,
          mutated: true,
          action: 'won',
          replyHtml: `<b>03 · Parallax — Mandate Won ✓</b>\n• ${escHtml(open[idx].title)}\n` + manSummaryHtml(),
          replyMarkup: PARALLAX_KB
        };
      }
      return { state: stMan, mutated: false, action: 'status', replyHtml: manSummaryHtml(), replyMarkup: PARALLAX_KB };
    }

    if (cmd === '/edit' && parts.length >= 3) {
      const idx = Math.max(0, (Number(parts[1]) || 1) - 1);
      if (stMan.grants[idx]) {
        const rest = parts.slice(2).join(' ').trim();
        const [tPart, dPart, fPart] = rest.split('|').map(x => x.trim());
        if (tPart) stMan.grants[idx].title = tPart.slice(0, 160);
        if (dPart) stMan.grants[idx].deadline = dPart.slice(0, 60);
        if (fPart) stMan.grants[idx].funding = fPart.slice(0, 80);
        return {
          state: stMan,
          mutated: true,
          action: 'edit',
          replyHtml: `<b>03 · Parallax — Mandate Updated</b>\n• ${escHtml(stMan.grants[idx].title)} · <code>${escHtml(stMan.grants[idx].deadline || 'Rolling')}</code> · ${escHtml(stMan.grants[idx].funding || 'Open')}`,
          replyMarkup: PARALLAX_KB
        };
      }
    }

    if (cmd === '/start' || cmd === '/help' || cmd === '/status' || txt === 'man:status' || /^(?:status|summary|deals|grants|mandates)$/i.test(txt) || (cmd && !['/grant', '/mandate', '/deal'].includes(cmd))) {
      return { state: stMan, mutated: false, action: 'status', replyHtml: manSummaryHtml(), replyMarkup: PARALLAX_KB };
    }

    const rawBody = ((cmd === '/grant' || cmd === '/mandate' || cmd === '/deal') ? parts.slice(1).join(' ') : txt).trim();
    if (rawBody) {
      const [titlePart, deadlinePart, fundingPart] = rawBody.split('|').map(x => x.trim());
      stMan.grants.unshift({
        id: `man-${Date.now()}`,
        title: (titlePart || rawBody).slice(0, 160),
        deadline: (deadlinePart || 'Rolling').slice(0, 60),
        funding: (fundingPart || 'Variable').slice(0, 80),
        stage: 'Watching'
      });
      return {
        state: stMan,
        mutated: true,
        action: 'grant',
        replyHtml: `<b>03 · Parallax — Mandate Tracked</b>\n• [Watching] <b>${escHtml((titlePart || rawBody).slice(0, 160))}</b>${deadlinePart ? ` · <code>${escHtml(deadlinePart)}</code>` : ''}${fundingPart ? ` · ${escHtml(fundingPart)}` : ''}\n• Synced to <code>os.html</code> &amp; Mon/Thu 09:30 Digest (<code>${stMan.grants.length}</code> tracked).`,
        replyMarkup: PARALLAX_KB
      };
    }
  }

  // Dedicated Pillar 04 · Pulsar Communications & Authority handler (`/tg/communications`)
  if (pillarKey === 'communications') {
    const PULSAR_KB = {
      inline_keyboard: [
        [
          { text: 'Authority Summary', callback_data: 'com:status' },
          { text: 'Advance Top Draft', callback_data: 'com:adv_d:0' }
        ],
        [
          { text: 'Advance Top Paper', callback_data: 'com:adv_m:0' },
          { text: 'Undo Last', callback_data: 'com:undo' }
        ]
      ]
    };
    const dStages = ['Draft', 'Ready', 'Published'];
    const mStages = ['Drafting', 'Preprint', 'Under Review', 'Published'];
    const stCom = rawState && typeof rawState === 'object' ? { dispatches: [], manuscripts: [], items: [], ...rawState } : { dispatches: [], manuscripts: [], items: [] };
    if (!Array.isArray(stCom.dispatches)) stCom.dispatches = [];
    if (!Array.isArray(stCom.manuscripts)) stCom.manuscripts = [];
    if (!Array.isArray(stCom.items)) stCom.items = [];

    const comSummaryHtml = () => {
      const queued = stCom.dispatches.filter(d => d.status !== 'Published');
      const pubD = stCom.dispatches.filter(d => d.status === 'Published');
      const activeM = stCom.manuscripts.filter(m => m.stage !== 'Published');
      const dPrev = queued.slice(0, 3).map((d, i) => `  ${i + 1}. [${escHtml(d.status || 'Draft')}] <b>${escHtml((d.title || '').slice(0, 75))}</b> <i>(${escHtml(d.channel || 'LinkedIn')})</i>`).join('\n');
      const mPrev = activeM.slice(0, 3).map((m, i) => `  • [${escHtml(m.stage || 'Drafting')}] ${escHtml((m.title || '').slice(0, 75))}`).join('\n');
      return (
        `<b>04 · Pulsar — Scientific Authority Desk (${todayIso})</b>\n` +
        `• <b>Dispatches:</b> <code>${queued.length}</code> staged · <code>${pubD.length}</code> published\n` +
        `• <b>Manuscripts:</b> <code>${activeM.length}</code> active / <code>${stCom.manuscripts.length}</code> total · Digest: Wed <code>18:00 CET</code>\n` +
        (dPrev ? `${dPrev}\n` : '') +
        (mPrev ? `${mPrev}\n` : '') +
        `<i>Commands: <code>/draft Title | LinkedIn</code> · <code>/paper Title | Venue</code> · <code>/advance 1</code> · <code>/publish 1</code> · <code>/undo</code></i>`
      );
    };

    if (cmd === '/undo' || txt === 'com:undo') {
      if (!stCom.dispatches.length) return { state: stCom, mutated: false, action: 'undo_empty', toast: 'Empty', replyHtml: '<b>04 · Pulsar</b> — No dispatches to remove.', replyMarkup: PULSAR_KB };
      const rem = stCom.dispatches.shift();
      return { state: stCom, mutated: true, action: 'undo', toast: 'Removed draft', replyHtml: `<b>04 · Pulsar — Removed Dispatch</b>\n• ${escHtml(rem.title || 'Dispatch')}`, replyMarkup: PULSAR_KB };
    }
    if (txt.startsWith('com:adv_d:') || cmd === '/advance') {
      const idx = txt.startsWith('com:adv_d:') ? Math.max(0, Number(txt.split(':')[2]) || 0) : Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stCom.dispatches.filter(d => d.status !== 'Published');
      const target = open[idx] || stCom.dispatches[idx];
      if (target) {
        const ci = Math.max(0, dStages.indexOf(target.status || 'Draft'));
        target.status = dStages[(ci + 1) % dStages.length];
        return { state: stCom, mutated: true, action: 'advance', toast: `-> ${target.status}`, replyHtml: `<b>04 · Pulsar — Dispatch Updated</b>\n• <code>${escHtml(target.status)}</code> — ${escHtml(target.title)}\n` + comSummaryHtml(), replyMarkup: PULSAR_KB };
      }
      return { state: stCom, mutated: false, action: 'status', toast: 'No drafts', replyHtml: comSummaryHtml(), replyMarkup: PULSAR_KB };
    }
    if (txt.startsWith('com:adv_m:')) {
      const idx = Math.max(0, Number(txt.split(':')[2]) || 0);
      const open = stCom.manuscripts.filter(m => m.stage !== 'Published');
      const target = open[idx] || stCom.manuscripts[idx];
      if (target) {
        const ci = Math.max(0, mStages.indexOf(target.stage || 'Drafting'));
        target.stage = mStages[(ci + 1) % mStages.length];
        return { state: stCom, mutated: true, action: 'advance_paper', toast: `-> ${target.stage}`, replyHtml: `<b>04 · Pulsar — Manuscript Stage Updated</b>\n• <code>${escHtml(target.stage)}</code> — ${escHtml(target.title)}\n` + comSummaryHtml(), replyMarkup: PULSAR_KB };
      }
      return { state: stCom, mutated: false, action: 'status', toast: 'No papers', replyHtml: comSummaryHtml(), replyMarkup: PULSAR_KB };
    }
    if (cmd === '/publish' || cmd === '/done') {
      const idx = Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stCom.dispatches.filter(d => d.status !== 'Published');
      if (open[idx]) {
        open[idx].status = 'Published';
        return { state: stCom, mutated: true, action: 'publish', replyHtml: `<b>04 · Pulsar — Published ✓</b>\n• ${escHtml(open[idx].title)}`, replyMarkup: PULSAR_KB };
      }
    }
    if (cmd === '/paper' && parts.length >= 2) {
      const [tPart, vPart] = parts.slice(1).join(' ').split('|').map(x => x.trim());
      stCom.manuscripts.unshift({ id: `ms-${Date.now()}`, title: (tPart || parts.slice(1).join(' ')).slice(0, 160), venue: (vPart || 'arXiv / Journal').slice(0, 80), stage: 'Drafting' });
      return { state: stCom, mutated: true, action: 'paper', replyHtml: `<b>04 · Pulsar — Manuscript Tracked</b>\n• [Drafting] <b>${escHtml(tPart || parts.slice(1).join(' '))}</b>\n• Synced to <code>os.html</code> &amp; Wed 18:00 Digest.`, replyMarkup: PULSAR_KB };
    }
    if (cmd === '/start' || cmd === '/help' || cmd === '/status' || txt === 'com:status' || /^(?:status|summary|pulsar|drafts|papers)$/i.test(txt) || (cmd && cmd !== '/draft')) {
      return { state: stCom, mutated: false, action: 'status', replyHtml: comSummaryHtml(), replyMarkup: PULSAR_KB };
    }
    const rawDraft = (cmd === '/draft' ? parts.slice(1).join(' ') : txt).trim();
    if (rawDraft) {
      const [tPart, chPart, bodyPart] = rawDraft.split('|').map(x => x.trim());
      stCom.dispatches.unshift({ id: `cd-${Date.now()}`, title: (tPart || rawDraft).slice(0, 160), channel: (chPart || 'LinkedIn').slice(0, 40), body: (bodyPart || '').slice(0, 600), status: 'Draft' });
      return { state: stCom, mutated: true, action: 'draft', replyHtml: `<b>04 · Pulsar — Dispatch Staged</b>\n• [Draft] <b>${escHtml((tPart || rawDraft).slice(0, 160))}</b> <i>(${escHtml(chPart || 'LinkedIn')})</i>\n• Synced to <code>os.html</code> &amp; Wed 18:00 Digest.`, replyMarkup: PULSAR_KB };
    }
  }

  // Dedicated Pillar 05 · Zenith Client Desk & Deliverables handler (`/tg/client_desk`)
  if (pillarKey === 'client_desk') {
    const ZENITH_KB = {
      inline_keyboard: [
        [
          { text: 'Client Desk Summary', callback_data: 'zen:status' },
          { text: 'Advance Top Milestone', callback_data: 'zen:adv:0' }
        ],
        [
          { text: 'Undo Last Milestone', callback_data: 'zen:undo' }
        ]
      ]
    };
    const cStages = ['Scoped', 'In Progress', 'Delivered', 'Invoiced'];
    const stZen = rawState && typeof rawState === 'object' ? { milestones: [], items: [], ...rawState } : { milestones: [], items: [] };
    if (!Array.isArray(stZen.milestones)) stZen.milestones = [];
    if (!Array.isArray(stZen.items)) stZen.items = [];

    const zenSummaryHtml = () => {
      const active = stZen.milestones.filter(m => m.stage !== 'Invoiced');
      const invoiced = stZen.milestones.filter(m => m.stage === 'Invoiced');
      const preview = active.slice(0, 5).map((m, i) => `  ${i + 1}. [${escHtml(m.stage || 'In Progress')}] <b>${escHtml((m.title || '').slice(0, 80))}</b>${m.client ? ` <i>(${escHtml(m.client)})</i>` : ''}`).join('\n');
      return (
        `<b>05 · Zenith — Client Desk (${todayIso})</b>\n` +
        `• <b>Active Milestones:</b> <code>${active.length}</code> · <b>Invoiced:</b> <code>${invoiced.length}</code>\n` +
        `• <b>Check-In Cadence:</b> Tue &amp; Fri <code>10:00 CET</code>\n` +
        (preview ? `${preview}\n` : '') +
        `<i>Commands: send <code>Deliverable | Client</code> · <code>/deliver ...</code> · <code>/advance 1</code> · <code>/invoice 1</code> · <code>/undo</code></i>`
      );
    };

    if (cmd === '/undo' || txt === 'zen:undo') {
      if (!stZen.milestones.length) return { state: stZen, mutated: false, action: 'undo_empty', toast: 'Empty', replyHtml: '<b>05 · Zenith</b> — No milestones to remove.', replyMarkup: ZENITH_KB };
      const rem = stZen.milestones.shift();
      return { state: stZen, mutated: true, action: 'undo', toast: 'Removed milestone', replyHtml: `<b>05 · Zenith — Removed</b>\n• ${escHtml(rem.title || 'Milestone')}`, replyMarkup: ZENITH_KB };
    }
    if (txt.startsWith('zen:adv:') || cmd === '/advance') {
      const idx = txt.startsWith('zen:adv:') ? Math.max(0, Number(txt.split(':')[2]) || 0) : Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stZen.milestones.filter(m => m.stage !== 'Invoiced');
      const target = open[idx] || stZen.milestones[idx];
      if (target) {
        const ci = Math.max(0, cStages.indexOf(target.stage || 'In Progress'));
        target.stage = cStages[(ci + 1) % cStages.length];
        return { state: stZen, mutated: true, action: 'advance', toast: `-> ${target.stage}`, replyHtml: `<b>05 · Zenith — Milestone Advanced</b>\n• <code>${escHtml(target.stage)}</code> — ${escHtml(target.title)}\n` + zenSummaryHtml(), replyMarkup: ZENITH_KB };
      }
      return { state: stZen, mutated: false, action: 'status', toast: 'No milestones', replyHtml: zenSummaryHtml(), replyMarkup: ZENITH_KB };
    }
    if (cmd === '/invoice' || cmd === '/done') {
      const idx = Math.max(0, (Number(parts[1]) || 1) - 1);
      const open = stZen.milestones.filter(m => m.stage !== 'Invoiced');
      if (open[idx]) {
        open[idx].stage = 'Invoiced';
        return { state: stZen, mutated: true, action: 'invoice', replyHtml: `<b>05 · Zenith — Invoiced ✓</b>\n• ${escHtml(open[idx].title)}\n` + zenSummaryHtml(), replyMarkup: ZENITH_KB };
      }
    }
    if (cmd === '/start' || cmd === '/help' || cmd === '/status' || txt === 'zen:status' || /^(?:status|summary|zenith|clients|milestones)$/i.test(txt) || (cmd && !['/milestone', '/deliver'].includes(cmd))) {
      return { state: stZen, mutated: false, action: 'status', replyHtml: zenSummaryHtml(), replyMarkup: ZENITH_KB };
    }
    const rawMil = ((cmd === '/milestone' || cmd === '/deliver') ? parts.slice(1).join(' ') : txt).trim();
    if (rawMil) {
      const [tPart, clPart] = rawMil.split('|').map(x => x.trim());
      stZen.milestones.unshift({
        id: `cl-${Date.now()}`,
        title: (tPart || rawMil).slice(0, 160),
        client: (clPart || 'Client Desk').slice(0, 60),
        stage: cmd === '/deliver' ? 'Delivered' : 'In Progress',
        date: todayIso
      });
      return {
        state: stZen,
        mutated: true,
        action: 'milestone',
        replyHtml: `<b>05 · Zenith — Client Milestone Synced</b>\n• [${cmd === '/deliver' ? 'Delivered' : 'In Progress'}] <b>${escHtml((tPart || rawMil).slice(0, 160))}</b>${clPart ? ` <i>(${escHtml(clPart)})</i>` : ''}\n• Synced to <code>os.html</code> &amp; Tue/Fri 10:00 Check-In.`,
        replyMarkup: ZENITH_KB
      };
    }
  }

  // Dedicated Pillar 06 · Atlas COO, Fleet Control & Auto-Pruning Ops handler (`/tg/operations`)
  const ATLAS_KB = {
    inline_keyboard: [
      [
        { text: 'Fleet & Ops Summary', callback_data: 'ops:status' },
        { text: 'Run Daily Site R&D', callback_data: 'ops:run:site_rd' }
      ],
      [
        { text: 'Run Wave 1 Radar', callback_data: 'ops:run:wave1' },
        { text: 'Prune Done Items', callback_data: 'ops:prune' }
      ]
    ]
  };
  const st = rawState && typeof rawState === 'object' ? { items: [], ...rawState } : { items: [] };
  if (!Array.isArray(st.items)) st.items = [];

  if (txt.startsWith('ops:run:') || (cmd === '/run' && parts.length >= 2)) {
    const alias = txt.startsWith('ops:run:') ? txt.split(':')[2].toLowerCase() : parts[1].toLowerCase();
    const cronKey = WORKFLOW_ALIASES[alias];
    if (cronKey && CRON_ROUTES[cronKey]) {
      return {
        state: st,
        mutated: false,
        action: 'dispatch_request',
        toast: `Dispatched ${alias}`,
        dispatchRoute: CRON_ROUTES[cronKey],
        replyHtml: `<b>06 · Atlas — Pipeline Dispatched ✓</b>\n• <code>${escHtml(CRON_ROUTES[cronKey].label)}</code>`,
        replyMarkup: ATLAS_KB
      };
    }
    return {
      state: st,
      mutated: false,
      action: 'run_help',
      replyHtml: `<b>06 · Atlas — Unknown Target</b>\n<i>Valid targets: <code>${Object.keys(WORKFLOW_ALIASES).join('</code>, <code>')}</code></i>`,
      replyMarkup: ATLAS_KB
    };
  }

  if (cmd === '/prune' || txt === 'ops:prune') {
    const before = st.items.length;
    st.items = st.items.filter(i => !i.done);
    const removed = before - st.items.length;
    return {
      state: st,
      mutated: removed > 0,
      action: 'prune',
      toast: `Pruned ${removed}`,
      replyHtml: `<b>06 · Atlas — Ops Queue Refreshed</b>\n• Cleared <code>${removed}</code> completed transient item(s) · <code>${st.items.length}</code> open remaining.`,
      replyMarkup: ATLAS_KB
    };
  }

  if (cmd === '/undo') {
    if (!st.items.length) return { state: st, mutated: false, action: 'undo_empty', replyHtml: '<b>06 · Atlas</b> — Ops queue empty.', replyMarkup: ATLAS_KB };
    const rem = st.items.shift();
    return { state: st, mutated: true, action: 'undo', replyHtml: `<b>06 · Atlas — Removed Ops Item</b>\n• ${escHtml(rem.text || rem.title || 'Item')}`, replyMarkup: ATLAS_KB };
  }

  if (cmd === '/done' && parts.length >= 2) {
    const idx = Math.max(1, Number(parts[1]) || 1) - 1;
    const openItems = st.items.filter(i => !i.done);
    if (openItems[idx]) {
      openItems[idx].done = true;
      return {
        state: st,
        mutated: true,
        action: 'done',
        replyHtml: `<b>${spec.code} · ${spec.name} — Completed</b>\n• ✓ ${escHtml(openItems[idx].text || openItems[idx].title || 'Item')}`,
        replyMarkup: ATLAS_KB
      };
    }
  }

  if (cmd === '/start' || cmd === '/help' || cmd === '/status' || txt === 'ops:status' || /^(?:status|summary|atlas|ops|fleet)$/i.test(txt) || Boolean(cmd)) {
    const openItems = st.items.filter(i => !i.done);
    const listPreview = openItems.slice(0, 5).map((it, i) => `  ${i + 1}. ${escHtml((it.text || it.title || '').slice(0, 80))}`).join('\n');
    return {
      state: st,
      mutated: false,
      action: 'status',
      replyHtml:
        `<b>06 · Atlas — COO &amp; 7-Bot Fleet Desk (${todayIso})</b>\n` +
        `• <b>Open Ops Items:</b> <code>${openItems.length}</code> / <code>${st.items.length}</code> total · <b>Cron Routes:</b> <code>${Object.keys(CRON_ROUTES).length}</code>\n` +
        `• <b>Digest Cadence:</b> Sun <code>20:00 CET</code> · Daily 1D→3D Site R&amp;D: <code>16:23 CET</code>\n` +
        (listPreview ? `${listPreview}\n` : '') +
        `<i>Commands: <code>/run site_rd</code> · <code>/run wave1</code> · <code>/run morning</code> · <code>/done 1</code> · <code>/prune</code></i>`,
      replyMarkup: ATLAS_KB
    };
  }
  if (/(?:how\s+many|total\s+(?:no\.?\s*of\s*)?|today'?s?)\s*(?:hrs?|hours?)/i.test(txt)) {
    return {
      state: st,
      mutated: false,
      action: 'redirect_hours_query',
      replyHtml: `<b>06 · Atlas → 00 · Ephemeris</b>\n• Fetching live hours from <code>@swapnil_ephemeris_bot</code>...`,
      replyMarkup: ATLAS_KB
    };
  }
  st.items.unshift({ id: `${pillarKey}-${Date.now()}`, date: todayIso, text: txt.slice(0, 260), done: false });
  return {
    state: st,
    mutated: true,
    action: 'capture',
    replyHtml: `<b>${spec.code} · ${spec.name} — Synced</b>\n• ${escHtml(txt.slice(0, 180))}\n• Saved to cloud ledger (<code>${st.items.length}</code> items).`,
    replyMarkup: ATLAS_KB
  };
}

export function findDueMeetings(plannerRaw, nowDate = new Date()) {
  const planner = normalizePlanner(plannerRaw);
  const cet = cetNow(nowDate);
  const todayIso = isoDateFromUtcDate(cet);
  const nowMin = cet.getUTCHours() * 60 + cet.getUTCMinutes();
  const due = [];
  for (const m of planner.meetings) {
    if (m.done || m.reminded || m.date !== todayIso) continue;
    const mt = String(m.time || '').match(/^(\d{1,2})[:.](\d{2})/);
    if (!mt) continue;
    const mMin = Number(mt[1]) * 60 + Number(mt[2]);
    const diff = mMin - nowMin;
    if (diff >= -5 && diff <= 35) due.push({ meeting: m, minutesAway: diff });
  }
  return { due, todayIso };
}

export async function dispatchWorkflow(env, route) {
  const pat = (env.GH_DISPATCH_PAT || '').trim();
  if (!pat) {
    throw new Error('GH_DISPATCH_PAT secret is not configured in Cloudflare Worker');
  }
  const url = `https://api.github.com/repos/${OWNER}/${route.repo}/actions/workflows/${route.workflow}/dispatches`;
  const payload = { ref: route.ref || 'main' };
  if (route.inputs && Object.keys(route.inputs).length > 0) {
    payload.inputs = route.inputs;
  }

  let lastStatus = 0;
  let lastText = '';
  for (let attempt = 1; attempt <= 2; attempt++) {
    const resp = await fetch(url, {
      method: 'POST',
      headers: ghHeaders(pat),
      body: JSON.stringify(payload)
    });
    lastStatus = resp.status;
    if (resp.status === 204) {
      return { ok: true, status: 204, attempt, repo: route.repo, workflow: route.workflow, label: route.label };
    }
    lastText = (await resp.text()).slice(0, 300);
    if (resp.status < 500) break;
  }

  await notifyTelegram(
    env,
    `<b>[06 · Operations] Cron Dispatch Failed</b>\n` +
      `• Pipeline: <code>${route.repo}/${route.workflow}</code>\n` +
      `• HTTP Status: <code>${lastStatus}</code>\n` +
      `• Error: <code>${escHtml(redactSecretText(lastText))}</code>`
  );
  return { ok: false, status: lastStatus, error: redactSecretText(lastText), repo: route.repo, workflow: route.workflow };
}

async function runEdgeMeetingReminders(env, nowDate = new Date()) {
  const botTok = (env.TELEGRAM_BOT_SCIENTIST || env.TELEGRAM_BOT_TOKEN || '').trim();
  const chatId = (env.TELEGRAM_CHAT_ID || '').trim();
  if (!botTok || !chatId || !(env.GH_DISPATCH_PAT || '').trim()) return { ok: false, skipped: true };
  const { data, sha } = await readOpsJson(env, 'ops/scientist_planner.json', defaultPlannerState());
  const planner = normalizePlanner(data);
  const { due, todayIso } = findDueMeetings(planner, nowDate);
  if (!due.length) return { ok: true, checked: todayIso, reminded: 0 };
  for (const item of due) {
    const m = item.meeting;
    const when = item.minutesAway <= 0 ? 'starting now' : `in ~${item.minutesAway} min`;
    await sendTelegramMessage(
      botTok,
      chatId,
      `<b>00 · Ephemeris — Appointment Reminder (${when})</b>\n` +
        `• <code>${escHtml(m.time)}</code> — <b>${escHtml(m.title)}</b>${m.location ? ` <i>(${escHtml(m.location)})</i>` : ''}\n` +
        `• Date: <code>${todayIso}</code>`
    );
    m.reminded = true;
  }
  await writeOpsJson(env, 'ops/scientist_planner.json', planner, sha, `chore(ephemeris): mark ${due.length} meeting reminder(s) sent [skip ci]`);
  return { ok: true, checked: todayIso, reminded: due.length };
}

function corsHeadersFor(request) {
  const origin = (request.headers.get('Origin') || '').trim();
  const base = { ...SEC_HEADERS };
  if (ALLOWED_CORS_ORIGINS.has(origin)) {
    base['Access-Control-Allow-Origin'] = origin;
    base['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS';
    base['Access-Control-Allow-Headers'] = 'Authorization, Content-Type';
    base['Vary'] = 'Origin';
  }
  return base;
}

function cronFieldMatches(field, value) {
  if (field === '*') return true;
  if (field.startsWith('*/')) {
    const step = Number(field.slice(2));
    return Number.isFinite(step) && step > 0 && value % step === 0;
  }
  return field.split(',').some(part => Number(part.trim()) === value);
}

export function toRomeCetEquivalentDate(utcDate) {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Europe/Rome',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false
  }).formatToParts(utcDate);
  const pick = (t) => Number((parts.find(p => p.type === t) || {}).value || 0);
  let hr = pick('hour');
  if (hr === 24) hr = 0;
  // Every CRON_ROUTES key is expressed in winter CET (UTC+1), so subtracting 1h from Europe/Rome wall-clock
  // preserves exact Florence local delivery time automatically across both winter CET (+1) and summer CEST (+2).
  const cetEquivMs = Date.UTC(pick('year'), pick('month') - 1, pick('day'), hr, pick('minute')) - 3600000;
  return new Date(cetEquivMs);
}

export function matchesCron(expr, utcDate) {
  const parts = String(expr || '').trim().split(/\s+/);
  if (parts.length !== 5) return false;
  const [m, h, dom, mon, dow] = parts;
  return (
    cronFieldMatches(m, utcDate.getUTCMinutes()) &&
    cronFieldMatches(h, utcDate.getUTCHours()) &&
    cronFieldMatches(dom, utcDate.getUTCDate()) &&
    cronFieldMatches(mon, utcDate.getUTCMonth() + 1) &&
    cronFieldMatches(dow, utcDate.getUTCDay())
  );
}

export function matchesRomeCron(expr, utcDate) {
  return matchesCron(expr, toRomeCetEquivalentDate(utcDate));
}

export default {
  async scheduled(event, env, ctx) {
    const runTask = async () => {
      const fireDate = new Date((event && event.scheduledTime) || Date.now());
      if (event && event.cron === '*/30 * * * *') {
        const rem = await runEdgeMeetingReminders(env, fireDate);
        console.log(JSON.stringify({ ts: fireDate.toISOString(), cron: event.cron, ...rem }));
        return;
      }
      if (event && event.cron && CRON_ROUTES[event.cron]) {
        const res = await dispatchWorkflow(env, CRON_ROUTES[event.cron]);
        console.log(JSON.stringify({ ts: fireDate.toISOString(), cron: event.cron, ...res }));
        return;
      }
      const matched = [];
      for (const [expr, route] of Object.entries(CRON_ROUTES)) {
        if (matchesRomeCron(expr, fireDate)) {
          const res = await dispatchWorkflow(env, route);
          matched.push({ expr, ...res });
        }
      }
      if (fireDate.getUTCMinutes() === 0 || fireDate.getUTCMinutes() === 30) {
        const rem = await runEdgeMeetingReminders(env, fireDate);
        matched.push({ expr: '*/30 * * * *', ...rem });
      }
      if (matched.length > 0) {
        console.log(JSON.stringify({ ts: fireDate.toISOString(), cron: (event && event.cron) || '* * * * *', dispatched: matched }));
      }
    };
    const task = runTask();
    if (ctx && typeof ctx.waitUntil === 'function') ctx.waitUntil(task);
    else await task;
  },

  async fetch(request, env) {
    const url = new URL(request.url);
    const cors = corsHeadersFor(request);

    if (request.method === 'OPTIONS' && url.pathname.startsWith('/api/')) {
      return new Response(null, { status: 204, headers: cors });
    }

    if (url.pathname === '/health') {
      return new Response(JSON.stringify({ ok: true, service: 'periastra-exact-cron' }), { headers: SEC_HEADERS });
    }

    // 1. Live Two-Way os.html Sync API (`GET/POST /api/ephemeris`)
    if (url.pathname === '/api/ephemeris') {
      const origin = (request.headers.get('Origin') || '').trim();
      if (origin && !ALLOWED_CORS_ORIGINS.has(origin)) {
        return new Response(JSON.stringify({ ok: false, error: 'Forbidden origin' }), { status: 403, headers: SEC_HEADERS });
      }
      const expected = (env.OS_SYNC_TOKEN || env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      const authed = Boolean(expected) && (await timingSafeEqualStr(got, expected));
      if (!authed) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: cors });
      }
      try {
        if (request.method === 'GET') {
          const [plRes, vanRes] = await Promise.all([
            readOpsJson(env, 'ops/scientist_planner.json', defaultPlannerState()),
            readOpsJson(env, 'ops/vanguard_daily.json', null)
          ]);
          return new Response(
            JSON.stringify({
              ok: true,
              scientist_planner: normalizePlanner(plRes.data),
              vanguard_daily: vanRes.data || null,
              synced_utc: new Date().toISOString()
            }),
            { status: 200, headers: cors }
          );
        }
        if (request.method === 'POST') {
          const cl = Number(request.headers.get('Content-Length') || 0);
          if (cl > 256000) return new Response(JSON.stringify({ ok: false, error: 'Payload too large' }), { status: 413, headers: cors });
          const body = await request.json().catch(() => null);
          if (!body || typeof body !== 'object') {
            return new Response(JSON.stringify({ ok: false, error: 'Invalid JSON body' }), { status: 400, headers: cors });
          }
          const incoming = normalizePlanner(body.scientist_planner || body);
          const meta = {
            changed_day: body.changed_day || (body._sync_meta && body._sync_meta.changed_day) || '',
            changed_track: body.changed_track || (body._sync_meta && body._sync_meta.changed_track) || '',
            changed_at: body.changed_at || (body._sync_meta && body._sync_meta.changed_at) || 0,
            deleted_ids: body.deleted_ids || (body._sync_meta && body._sync_meta.deleted_ids) || []
          };
          const writeRes = await writeOpsJsonMerged(
            env,
            'ops/scientist_planner.json',
            freshExisting => mergePlannerStates(freshExisting, incoming, meta),
            defaultPlannerState(),
            'chore(ephemeris): live sync from os.html [skip ci]'
          );
          return new Response(
            JSON.stringify({ ok: true, scientist_planner: writeRes.data, synced_utc: new Date().toISOString() }),
            { status: 200, headers: cors }
          );
        }
      } catch (err) {
        return new Response(JSON.stringify({ ok: false, error: redactSecretText(err) }), { status: 502, headers: cors });
      }
    }

    // 1b. Unified Live Sync API for ALL 7 Pillars (`GET/POST /api/pillar/<pillarKey>`)
    const mPillarApi = url.pathname.match(/^\/api\/pillar\/([a-z_]+)$/);
    if (mPillarApi && PILLAR_WEBHOOK_MAP[mPillarApi[1]]) {
      const pKey = mPillarApi[1];
      const spec = PILLAR_WEBHOOK_MAP[pKey];
      const origin = (request.headers.get('Origin') || '').trim();
      if (origin && !ALLOWED_CORS_ORIGINS.has(origin)) {
        return new Response(JSON.stringify({ ok: false, error: 'Forbidden origin' }), { status: 403, headers: SEC_HEADERS });
      }
      const expected = (env.OS_SYNC_TOKEN || env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      if (!expected || !(await timingSafeEqualStr(got, expected))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: cors });
      }
      try {
        if (request.method === 'GET') {
          const r = await readOpsJson(env, spec.file, pKey === 'finance' ? { entries: [] } : { items: [] });
          return new Response(JSON.stringify({ ok: true, pillar: pKey, data: r.data, synced_utc: new Date().toISOString() }), { status: 200, headers: cors });
        }
        if (request.method === 'POST') {
          const cl = Number(request.headers.get('Content-Length') || 0);
          if (cl > 256000) return new Response(JSON.stringify({ ok: false, error: 'Payload too large' }), { status: 413, headers: cors });
          const body = await request.json().catch(() => null);
          if (!body || typeof body !== 'object') {
            return new Response(JSON.stringify({ ok: false, error: 'Invalid JSON body' }), { status: 400, headers: cors });
          }
          const payload = body.data && typeof body.data === 'object' ? body.data : body;
          const { sha, rawText } = await readOpsJson(env, spec.file, {});
          await writeOpsJson(env, spec.file, payload, sha, `chore(${pKey}): live sync from os.html [skip ci]`, rawText);
          return new Response(JSON.stringify({ ok: true, pillar: pKey, data: payload, synced_utc: new Date().toISOString() }), { status: 200, headers: cors });
        }
      } catch (err) {
        return new Response(JSON.stringify({ ok: false, error: redactSecretText(err) }), { status: 502, headers: cors });
      }
    }

    // 1c. Authenticated Live Gateway Summary (`GET /api/pillars/summary`) for 06 · Atlas & Executive Overview
    if (request.method === 'GET' && url.pathname === '/api/pillars/summary') {
      const origin = (request.headers.get('Origin') || '').trim();
      if (origin && !ALLOWED_CORS_ORIGINS.has(origin)) {
        return new Response(JSON.stringify({ ok: false, error: 'Forbidden origin' }), { status: 403, headers: SEC_HEADERS });
      }
      const expected = (env.OS_SYNC_TOKEN || env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      if (!expected || !(await timingSafeEqualStr(got, expected))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: cors });
      }
      const botStatus = {};
      for (const [pKey, spec] of Object.entries(PILLAR_WEBHOOK_MAP)) {
        const hasDedicated = Boolean((env[spec.env] || '').trim()) || (pKey === 'operations' && Boolean((env.TELEGRAM_BOT_TOKEN || '').trim()));
        botStatus[pKey] = {
          code: spec.code,
          name: spec.name,
          dedicated: hasDedicated,
          mode: hasDedicated ? 'dedicated_webhook' : (env.TELEGRAM_BOT_TOKEN ? 'master_relay' : 'standby'),
          webhook_path: `/tg/${pKey}`
        };
      }
      return new Response(
        JSON.stringify({
          ok: true,
          service: 'periastra-exact-cron',
          cron_routes: Object.keys(CRON_ROUTES).length,
          bots: botStatus,
          dispatch_targets: Object.keys(WORKFLOW_ALIASES),
          synced_utc: new Date().toISOString()
        }),
        { status: 200, headers: cors }
      );
    }

    // 1d. Authenticated Remote Pipeline Trigger from os.html 06 · Atlas (`POST /api/dispatch`)
    if (request.method === 'POST' && url.pathname === '/api/dispatch') {
      const origin = (request.headers.get('Origin') || '').trim();
      if (origin && !ALLOWED_CORS_ORIGINS.has(origin)) {
        return new Response(JSON.stringify({ ok: false, error: 'Forbidden origin' }), { status: 403, headers: SEC_HEADERS });
      }
      const expected = (env.OS_SYNC_TOKEN || env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      if (!expected || !(await timingSafeEqualStr(got, expected))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: cors });
      }
      const body = await request.json().catch(() => ({}));
      const alias = String(body.alias || '').toLowerCase().trim();
      const route = (WORKFLOW_ALIASES[alias] && CRON_ROUTES[WORKFLOW_ALIASES[alias]]) ||
        Object.values(CRON_ROUTES).find(r => r.workflow === body.workflow);
      if (!route) {
        return new Response(JSON.stringify({ ok: false, error: 'Unknown workflow alias' }), { status: 404, headers: cors });
      }
      const res = await dispatchWorkflow(env, route);
      return new Response(JSON.stringify(res), { status: res.ok ? 200 : 502, headers: cors });
    }

    // 2. Real-Time Instant Telegram Webhook (`POST /tg/scientist`)
    if (request.method === 'POST' && url.pathname === '/tg/scientist') {
      const expectedSec = (env.TG_WEBHOOK_SECRET || '').trim();
      const gotSec = (request.headers.get('X-Telegram-Bot-Api-Secret-Token') || '').trim();
      if (!expectedSec || !(await timingSafeEqualStr(gotSec, expectedSec))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized webhook' }), { status: 401, headers: SEC_HEADERS });
      }
      const botTok = (env.TELEGRAM_BOT_SCIENTIST || env.TELEGRAM_BOT_TOKEN || '').trim();
      const ownerChatId = (env.TELEGRAM_CHAT_ID || '').trim();
      const upd = await request.json().catch(() => ({}));
      const cb = upd.callback_query || null;
      const msg = upd.message || upd.edited_message || null;

      let chat = null;
      let sender = null;
      let input = null;
      if (cb) {
        chat = (cb.message && cb.message.chat) || {};
        sender = cb.from || {};
        input = { callbackData: cb.data || '' };
      } else if (msg && (msg.text || msg.caption)) {
        chat = msg.chat || {};
        sender = msg.from || {};
        input = { text: String(msg.text || msg.caption || '') };
      }

      const authorized =
        Boolean(ownerChatId) &&
        chat &&
        String(chat.id || '') === ownerChatId &&
        (!chat.type || String(chat.type).toLowerCase() === 'private') &&
        (!sender || !sender.id || String(sender.id) === ownerChatId);

      if (!authorized || !input) {
        return new Response(JSON.stringify({ ok: true, ignored: true }), { status: 200, headers: SEC_HEADERS });
      }

      try {
        const { data, sha } = await readOpsJson(env, 'ops/scientist_planner.json', defaultPlannerState());
        const res = processEphemerisInput(data, input);
        if (cb && cb.id && botTok) {
          await fetch(`https://api.telegram.org/bot${botTok}/answerCallbackQuery`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ callback_query_id: String(cb.id), text: res.toast || 'Logged' })
          }).catch(() => {});
        }
        if (res.mutated) {
          await writeOpsJson(env, 'ops/scientist_planner.json', res.planner, sha, `chore(ephemeris): telegram ${res.action} [skip ci]`);
        }
        if (res.action === 'vanguard_cmd') {
          const vanRes = await readOpsJson(env, 'ops/vanguard_daily.json', null);
          const v = vanRes.data;
          const vHtml = v && v.domain
            ? `<b>Vanguard · ${escHtml(v.domain)}</b>\n${v.equation ? `<code>${escHtml(v.equation)}</code>\n\n` : '\n'}<b>1. Basics</b>\n${escHtml((v.levels && v.levels.basics) || '')}\n\n<b>2. Architecture</b>\n${escHtml((v.levels && v.levels.intermediate) || '')}\n\n<b>3. Advanced</b>\n${escHtml((v.levels && v.levels.advanced) || '')}\n\n<b>4. Leverage</b>\n${escHtml((v.levels && v.levels.leverage) || '')}`
            : '<b>Vanguard · 19:00 CET</b>\nToday’s live frontier monograph compiles at 19:00 CET.';
          await sendTelegramMessage(botTok, ownerChatId, vHtml);
        } else if (res.replyHtml) {
          await sendTelegramMessage(botTok, ownerChatId, res.replyHtml);
        }
        return new Response(JSON.stringify({ ok: true, action: res.action, mutated: res.mutated }), { status: 200, headers: SEC_HEADERS });
      } catch (err) {
        return new Response(JSON.stringify({ ok: false, error: redactSecretText(err) }), { status: 200, headers: SEC_HEADERS });
      }
    }

    // 2b. Unified Real-Time Telegram Webhooks for Pillars 01–06 (`POST /tg/<pillarKey>`)
    const mPillarTg = url.pathname.match(/^\/tg\/([a-z_]+)$/);
    if (request.method === 'POST' && mPillarTg && mPillarTg[1] !== 'scientist' && PILLAR_WEBHOOK_MAP[mPillarTg[1]]) {
      const pKey = mPillarTg[1];
      const spec = PILLAR_WEBHOOK_MAP[pKey];
      const expectedSec = (env.TG_WEBHOOK_SECRET || '').trim();
      const gotSec = (request.headers.get('X-Telegram-Bot-Api-Secret-Token') || '').trim();
      if (!expectedSec || !(await timingSafeEqualStr(gotSec, expectedSec))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized webhook' }), { status: 401, headers: SEC_HEADERS });
      }
      const botTok = (env[spec.env] || env.TELEGRAM_BOT_TOKEN || '').trim();
      const ownerChatId = (env.TELEGRAM_CHAT_ID || '').trim();
      const upd = await request.json().catch(() => ({}));
      const cb = upd.callback_query || null;
      const msg = upd.message || upd.edited_message || null;
      const chat = (cb && cb.message && cb.message.chat) || (msg && msg.chat) || {};
      const sender = (cb && cb.from) || (msg && msg.from) || {};
      const rawInputText = cb ? String(cb.data || '') : String((msg && (msg.text || msg.caption)) || '');
      const authorized =
        Boolean(ownerChatId) &&
        Boolean(rawInputText) &&
        String(chat.id || '') === ownerChatId &&
        (!chat.type || String(chat.type).toLowerCase() === 'private') &&
        (!sender.id || String(sender.id) === ownerChatId);
      if (!authorized) {
        return new Response(JSON.stringify({ ok: true, ignored: true }), { status: 200, headers: SEC_HEADERS });
      }
      try {
        const { data, sha } = await readOpsJson(env, spec.file, pKey === 'finance' ? { entries: [] } : { items: [] });
        const res = processPillarTelegramInput(pKey, data, rawInputText);
        if (cb && cb.id && botTok) {
          await fetch(`https://api.telegram.org/bot${botTok}/answerCallbackQuery`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ callback_query_id: String(cb.id), text: res.toast || 'Synced' })
          }).catch(() => {});
        }
        if (res.dispatchRoute) {
          await dispatchWorkflow(env, res.dispatchRoute);
        }
        if (res.mutated) {
          if (res.state && typeof res.state === 'object') res.state._synced_at = Date.now();
          await writeOpsJson(env, spec.file, res.state, sha, `chore(${pKey}): telegram ${res.action} [skip ci]`);
        }
        if (res.action === 'redirect_hours_query' && pKey === 'operations') {
          const plRes = await readOpsJson(env, 'ops/scientist_planner.json', defaultPlannerState());
          const ephReply = processEphemerisInput(plRes.data, { text: rawInputText });
          await sendTelegramMessage(
            botTok,
            ownerChatId,
            (ephReply.replyHtml || '<b>00 · Ephemeris</b> — 0.0h logged today.') + '\n<i>Tip: log hours anytime directly in @swapnil_ephemeris_bot.</i>',
            res.replyMarkup || null
          );
          return new Response(JSON.stringify({ ok: true, pillar: pKey, action: 'hours_query_routed', mutated: false }), { status: 200, headers: SEC_HEADERS });
        }
        if (res.replyHtml) await sendTelegramMessage(botTok, ownerChatId, res.replyHtml, res.replyMarkup || null);
        return new Response(JSON.stringify({ ok: true, pillar: pKey, action: res.action, mutated: res.mutated }), { status: 200, headers: SEC_HEADERS });
      } catch (err) {
        return new Response(JSON.stringify({ ok: false, error: redactSecretText(err) }), { status: 200, headers: SEC_HEADERS });
      }
    }

    // 3. Authenticated Admin Webhook Registration (`POST /admin/register-webhook`) — registers ALL configured pillar bots!
    if (request.method === 'POST' && url.pathname === '/admin/register-webhook') {
      const expected = (env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      if (!expected || !(await timingSafeEqualStr(got, expected))) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: SEC_HEADERS });
      }
      const whSec = (env.TG_WEBHOOK_SECRET || '').trim();
      if (!whSec) {
        return new Response(JSON.stringify({ ok: false, error: 'Missing TG_WEBHOOK_SECRET' }), { status: 400, headers: SEC_HEADERS });
      }
      const results = {};
      for (const [pKey, spec] of Object.entries(PILLAR_WEBHOOK_MAP)) {
        const tok = (env[spec.env] || (pKey === 'operations' ? env.TELEGRAM_BOT_TOKEN : '') || '').trim();
        if (!tok) continue;
        const webhookUrl = `${url.origin}/tg/${pKey}`;
        const resp = await fetch(`https://api.telegram.org/bot${tok}/setWebhook`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url: webhookUrl, secret_token: whSec, allowed_updates: ['message', 'edited_message', 'callback_query'] })
        });
        const out = await resp.json().catch(() => ({}));
        results[pKey] = { ok: Boolean(out.ok), webhook_url: webhookUrl };
      }
      return new Response(JSON.stringify({ ok: Object.keys(results).length > 0, registered: results }), { status: 200, headers: SEC_HEADERS });
    }

    // 4. Manual Authenticated Workflow Dispatch (`POST /dispatch`)
    if (request.method === 'POST' && url.pathname === '/dispatch') {
      const expected = (env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      const authed = Boolean(expected) && (await timingSafeEqualStr(got, expected));
      if (!authed) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), { status: 401, headers: SEC_HEADERS });
      }
      const body = await request.json().catch(() => ({}));
      const target = Object.values(CRON_ROUTES).find(
        r => r.workflow === body.workflow || `${r.repo}/${r.workflow}` === body.target
      );
      if (!target) {
        return new Response(JSON.stringify({ ok: false, error: 'Unknown workflow target' }), { status: 404, headers: SEC_HEADERS });
      }
      const res = await dispatchWorkflow(env, target);
      return new Response(JSON.stringify(res, null, 2), { status: res.ok ? 200 : 502, headers: SEC_HEADERS });
    }

    return new Response('OK', {
      status: 200,
      headers: { 'Content-Type': 'text/plain; charset=utf-8', 'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'no-store' }
    });
  }
};

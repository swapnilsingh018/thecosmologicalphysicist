#!/usr/bin/env node
/**
 * End-to-end stress & security test for tools/periastra_cron_worker.js:
 *  - Website (+1.5h click via POST /api/ephemeris) -> Instant Telegram query counts 1.5h!
 *  - Daily renewal: next calendar morning resets Today to 0.0h while Weekly Report keeps 1.5h!
 *  - Instant Telegram Webhook (<1s bounce-back), inline button tap, unauthorized secret 401, group chat ignore
 *  - Zero-cost same-day pre-meeting reminder (notifies ONLY on exact scheduled date within 35 min, never double-pings)
 *  - CORS & auth enforcement on /api/ephemeris & /dispatch
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dir = path.dirname(fileURLToPath(import.meta.url));
const workerSrc = fs.readFileSync(path.join(__dir, 'periastra_cron_worker.js'), 'utf8');
const mod = await import(`data:text/javascript;base64,${Buffer.from(workerSrc, 'utf8').toString('base64')}`);
const worker = mod.default;
const { processEphemerisInput, findDueMeetings, matchesCron } = mod;

// In-memory mock of GitHub Contents API + Telegram Bot API
const ghFiles = new Map();
const tgSent = [];
const tgCallbacks = [];

globalThis.fetch = async (url, opts = {}) => {
  const u = String(url);
  if (u.startsWith('https://api.github.com/repos/swapnilsingh018/periastra-cloud-ops/contents/')) {
    const rel = u.split('/contents/')[1].split('?')[0];
    if (!opts.method || opts.method === 'GET') {
      if (!ghFiles.has(rel)) return new Response('{}', { status: 404 });
      const rec = ghFiles.get(rel);
      return new Response(JSON.stringify({ content: Buffer.from(rec.text, 'utf8').toString('base64'), sha: rec.sha }), { status: 200 });
    }
    if (opts.method === 'PUT') {
      const body = JSON.parse(opts.body);
      const text = Buffer.from(body.content, 'base64').toString('utf8');
      const nextSha = `sha-${Date.now()}-${Math.random().toString(16).slice(2, 6)}`;
      ghFiles.set(rel, { text, sha: nextSha });
      return new Response(JSON.stringify({ content: { sha: nextSha } }), { status: 200 });
    }
  }
  if (u.includes('api.telegram.org/bot')) {
    const body = JSON.parse(opts.body || '{}');
    if (u.endsWith('/sendMessage')) tgSent.push(body);
    if (u.endsWith('/answerCallbackQuery')) tgCallbacks.push(body);
    return new Response(JSON.stringify({ ok: true, result: { message_id: tgSent.length } }), { status: 200 });
  }
  return new Response(null, { status: 204 });
};

const env = {
  GH_DISPATCH_PAT: 'ghp_mockpat12345678901234567890',
  TELEGRAM_BOT_TOKEN: '9145897792:mockmaster1234567890123456',
  TELEGRAM_BOT_SCIENTIST: '9217022504:mocktoken123456789012345678',
  TELEGRAM_BOT_TREASURY: '9217022505:mockaurum123456789012345678',
  TELEGRAM_CHAT_ID: '9007432082',
  TG_WEBHOOK_SECRET: 'whsec_test_99887766',
  OS_SYNC_TOKEN: 'ossync_test_445566',
  CRON_TRIGGER_SECRET: 'crontrig_test_112233'
};

// 1. Health endpoint must NOT leak private repo/workflow names
{
  const res = await worker.fetch(new Request('https://worker.example/health'), env);
  assert.equal(res.status, 200);
  const txt = await res.text();
  assert.ok(!txt.includes('periastra-cloud-ops'), 'Health leaked private repo name');
  assert.ok(!txt.includes('scientist-daily-assistant'), 'Health leaked workflow name');
}

// 2. CORS & Auth checks on /api/ephemeris
{
  const evil = await worker.fetch(
    new Request('https://worker.example/api/ephemeris', {
      method: 'POST',
      headers: { Origin: 'https://evil.example', Authorization: `Bearer ${env.OS_SYNC_TOKEN}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    }),
    env
  );
  assert.equal(evil.status, 403);

  const badTok = await worker.fetch(
    new Request('https://worker.example/api/ephemeris', {
      method: 'GET',
      headers: { Origin: 'https://www.swapnilsingh.co.in', Authorization: 'Bearer wrong' }
    }),
    env
  );
  assert.equal(badTok.status, 401);
}

// 3. Website (+1.5h Principia click on os.html) -> Instantly counted in Telegram query & Weekly Report!
{
  const todayIso = new Date(Date.now() + 3600 * 1000).toISOString().slice(0, 10);
  const saveRes = await worker.fetch(
    new Request('https://worker.example/api/ephemeris', {
      method: 'POST',
      headers: {
        Origin: 'https://www.swapnilsingh.co.in',
        Authorization: `Bearer ${env.OS_SYNC_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        scientist_planner: {
          token_completions: { [todayIso]: { principia: 1.5 } },
          productivity_log: [],
          meetings: [],
          priorities: []
        }
      })
    }),
    env
  );
  assert.equal(saveRes.status, 200);

  // Immediately ask Telegram: "What was my today's total no. Of hrs?"
  const tgAsk = await worker.fetch(
    new Request('https://worker.example/tg/scientist', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 1,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: "What was my today's total no. Of hrs?" }
      })
    }),
    env
  );
  assert.equal(tgAsk.status, 200);
  const askJson = await tgAsk.json();
  assert.equal(askJson.action, 'hours_query');
  assert.ok(tgSent.at(-1).text.includes('1.5h'), `Expected 1.5h in Telegram reply, got: ${tgSent.at(-1).text}`);
}

// 4. Unauthorized Telegram webhook & spoofed group chat MUST be blocked
{
  const badSec = await worker.fetch(
    new Request('https://worker.example/tg/scientist', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': 'wrong', 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    }),
    env
  );
  assert.equal(badSec.status, 401);

  const sentBefore = tgSent.length;
  const grp = await worker.fetch(
    new Request('https://worker.example/tg/scientist', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 2,
        message: { chat: { id: 9007432082, type: 'group' }, from: { id: 9007432082 }, text: '/done 5 hacked' }
      })
    }),
    env
  );
  const grpJson = await grp.json();
  assert.equal(grpJson.ignored, true);
  assert.equal(tgSent.length, sentBefore);
}

// 5. Inline button tap (`log:horizon:1.0`) gives instant callback ack + live updated bounce-back
{
  const cbRes = await worker.fetch(
    new Request('https://worker.example/tg/scientist', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 3,
        callback_query: {
          id: 'cb-99',
          from: { id: 9007432082 },
          message: { chat: { id: 9007432082, type: 'private' } },
          data: 'log:horizon:1.0'
        }
      })
    }),
    env
  );
  assert.equal(cbRes.status, 200);
  assert.equal(tgCallbacks.length, 1);
  assert.ok(tgSent.at(-1).text.includes('+1.0h Logged'));
  assert.ok(tgSent.at(-1).text.includes('2.5h'));
}

// 6. Daily Renewal + Future Appointment Exact-Day Notification Test
{
  const day1 = new Date('2026-12-17T12:00:00Z');
  const day2 = new Date('2026-12-18T08:00:00Z');
  let p = {};
  p = processEphemerisInput(p, { text: '/token principia 2.0' }, day1).planner;
  p = processEphemerisInput(p, { text: 'Appointment 22 Dec 15:00 Prof. Rossi at Polo' }, day1).planner;
  assert.equal(p.meetings.length, 1);
  assert.equal(p.meetings[0].date, '2026-12-22');
  assert.equal(p.meetings[0].time, '15:00');

  // Next morning (Dec 18): Today MUST be 0.0h, 7-Day MUST still be 2.0h!
  const qDay2 = processEphemerisInput(p, { text: "What was my today's total hrs?" }, day2);
  assert.ok(qDay2.replyHtml.includes('Today Total:</b> <code>0.0h</code>'), qDay2.replyHtml);
  assert.ok(qDay2.replyHtml.includes('7-Day Rolling:</b> <code>2.0h</code>'), qDay2.replyHtml);

  // Meeting reminder fires ONLY on Dec 22 near 15:00 CET (14:00 UTC)
  assert.equal(findDueMeetings(p, new Date('2026-12-21T13:40:00Z')).due.length, 0);
  assert.equal(findDueMeetings(p, new Date('2026-12-22T09:00:00Z')).due.length, 0);
  const dueHit = findDueMeetings(p, new Date('2026-12-22T13:40:00Z'));
  assert.equal(dueHit.due.length, 1);
  dueHit.due[0].meeting.reminded = true;
  assert.equal(findDueMeetings(p, new Date('2026-12-22T13:50:00Z')).due.length, 0);
}

console.log('TEST_CRON_WORKER_PASS: all 6 real-time webhook, website-sync, renewal & reminder stress checks passed.');

// 7. Unified 7-Pillar Gateway Stress Check (01 Aurum Finance + 02-06 Pillars + Bulk Webhook Registration)
{
  const finPaid = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 10,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '/paid 12 Mercor bonus' }
      })
    }),
    env
  );
  assert.equal(finPaid.status, 200);
  assert.ok(tgSent.at(-1).text.includes('+$12'), tgSent.at(-1).text);

  const finDirect = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 11,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '1500 freelance research milestone' }
      })
    }),
    env
  );
  assert.equal(finDirect.status, 200);
  assert.ok(tgSent.at(-1).text.includes('+$1,500'), tgSent.at(-1).text);

  const finApi = await worker.fetch(
    new Request('https://worker.example/api/pillar/finance', {
      method: 'GET',
      headers: { Origin: 'https://www.swapnilsingh.co.in', Authorization: `Bearer ${env.OS_SYNC_TOKEN}` }
    }),
    env
  );
  assert.equal(finApi.status, 200);
  const finData = await finApi.json();
  assert.equal(finData.data.entries.length, 2);

  for (const pKey of ['laboratory', 'mandates', 'communications', 'client_desk', 'operations']) {
    const r = await worker.fetch(
      new Request(`https://worker.example/tg/${pKey}`, {
        method: 'POST',
        headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          update_id: 20,
          message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: `Test live sync for ${pKey}` }
        })
      }),
      env
    );
    assert.equal(r.status, 200);
    const rj = await r.json();
    assert.equal(rj.mutated, true);
  }
  console.log('TEST_ALL_7_PILLARS_GATEWAY_PASS');
}

// 8. Unified 1-minute tick exact-cron matcher (Cloudflare Free Tier 1-cron limit compliant)
{
  // Monday 04:58 UTC (05:58 CET) -> Weekly Ephemeris Report
  assert.equal(matchesCron('58 4 * * 1', new Date('2026-12-21T04:58:00Z')), true);
  assert.equal(matchesCron('58 4 * * 1', new Date('2026-12-22T04:58:00Z')), false); // Tuesday
  // Daily 05:58 UTC (06:58 CET) -> Morning Brief
  assert.equal(matchesCron('58 5 * * *', new Date('2026-12-22T05:58:00Z')), true);
  // Daily 17:58 UTC (18:58 CET) -> 19:00 Vanguard Report
  assert.equal(matchesCron('58 17 * * *', new Date('2026-12-22T17:58:00Z')), true);
  // Saturday 17:58 UTC (18:58 CET) -> Aurum Weekly CFO & Economist Statement (no daily spam!)
  assert.equal(matchesCron('58 17 * * 6', new Date('2026-12-19T17:58:00Z')), true);
  assert.equal(matchesCron('58 17 * * 6', new Date('2026-12-20T17:58:00Z')), false);
  // 1st of Month 06:58 UTC (07:58 CET) -> Aurum Monthly Close & Annual Budget Rollup
  assert.equal(matchesCron('58 6 1 * *', new Date('2027-01-01T06:58:00Z')), true);
  assert.equal(matchesCron('58 6 1 * *', new Date('2027-01-02T06:58:00Z')), false);
  // Sunday 16:58 UTC (17:58 CET) -> Aether Weekly Laboratory & IP Digest
  assert.equal(matchesCron('58 16 * * 0', new Date('2026-12-20T16:58:00Z')), true);
  assert.equal(matchesCron('58 16 * * 0', new Date('2026-12-21T16:58:00Z')), false);
  // Sunday 05:29 UTC -> Weekly Sync
  assert.equal(matchesCron('29 5 * * 0', new Date('2026-12-20T05:29:00Z')), true);
  // Verify scheduled() dispatches exactly 1 workflow on 05:58 UTC and 0 on 05:59 UTC
  let dispatches = 0;
  const origFetch = globalThis.fetch;
  globalThis.fetch = async (url, opts) => {
    if (String(url).includes('/actions/workflows/')) dispatches++;
    return origFetch(url, opts);
  };
  await worker.scheduled({ cron: '* * * * *', scheduledTime: Date.parse('2026-12-22T05:58:00Z') }, env);
  assert.equal(dispatches, 1);
  await worker.scheduled({ cron: '* * * * *', scheduledTime: Date.parse('2026-12-22T05:59:00Z') }, env);
  assert.equal(dispatches, 1);
  globalThis.fetch = origFetch;
  console.log('TEST_UNIFIED_SINGLE_CRON_PASS');
}

// 9. Rich 7-Pillar Commands, Natural Payout, Inline Finance Callbacks, /api/pillars/summary & /api/dispatch
{
  // Free-form natural payout, /edit amount update, and /undo
  const natRes = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 30,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '440 physics consulting' }
      })
    }),
    env
  );
  assert.equal(natRes.status, 200);
  assert.ok(tgSent.at(-1).text.includes('+$440'), tgSent.at(-1).text);

  const editRes = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 31,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '/edit 1500 updated final payout' }
      })
    }),
    env
  );
  assert.equal(editRes.status, 200);
  assert.ok(tgSent.at(-1).text.includes('$1,500'), tgSent.at(-1).text);

  const undoRes = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 32,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '/undo' }
      })
    }),
    env
  );
  assert.equal(undoRes.status, 200);
  assert.ok(tgSent.at(-1).text.includes('Removed Last Entry'), tgSent.at(-1).text);

  // Structured /sprint, /ip, /advance, /draft, /milestone
  for (const [pKey, cmdTxt, expectWord] of [
    ['laboratory', '/sprint Cryo-TPMS adjoint benchmark | Thermal', 'R&amp;D Sprint Added'],
    ['laboratory', '/ip Differentiable FVM Projector | SciML', 'IP Asset Logged'],
    ['laboratory', '/advance 1', 'Stage Updated'],
    ['communications', '/draft Why Physics Verifiers Beat LLM Judges', 'Dispatch Staged'],
    ['client_desk', '/milestone Singularity Stage 2 delivery', 'Client Milestone Synced']
  ]) {
    const r = await worker.fetch(
      new Request(`https://worker.example/tg/${pKey}`, {
        method: 'POST',
        headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          update_id: 35,
          message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: cmdTxt }
        })
      }),
      env
    );
    assert.equal(r.status, 200);
    assert.ok(tgSent.at(-1).text.includes(expectWord), tgSent.at(-1).text);
  }

  // GET /api/pillars/summary (auth + live bot status)
  const sumRes = await worker.fetch(
    new Request('https://worker.example/api/pillars/summary', {
      method: 'GET',
      headers: { Origin: 'https://www.swapnilsingh.co.in', Authorization: `Bearer ${env.OS_SYNC_TOKEN}` }
    }),
    env
  );
  assert.equal(sumRes.status, 200);
  const sumJson = await sumRes.json();
  assert.equal(sumJson.bots.scientist.dedicated, true);
  assert.equal(sumJson.bots.finance.dedicated, true);
  assert.equal(sumJson.bots.operations.dedicated, true);
  assert.equal(sumJson.bots.operations.mode, 'dedicated_webhook');

  // POST /api/dispatch (remote trigger from 06 · Atlas)
  const dispRes = await worker.fetch(
    new Request('https://worker.example/api/dispatch', {
      method: 'POST',
      headers: {
        Origin: 'https://www.swapnilsingh.co.in',
        Authorization: `Bearer ${env.OS_SYNC_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ alias: 'vanguard' })
    }),
    env
  );
  assert.equal(dispRes.status, 200);
  const dispJson = await dispRes.json();
  assert.equal(dispJson.ok, true);
  assert.equal(dispJson.workflow, 'scientist-daily-assistant.yml');
  console.log('TEST_7_PILLAR_COMMANDS_AND_DISPATCH_PASS');
}

// 10. Pillar 03 · Parallax Dedicated Webhook & Mon/Thu 09:30 CET Cron Stress Test
{
  assert.equal(matchesCron('28 8 * * 1,4', new Date('2026-12-21T08:28:00Z')), true);  // Mon
  assert.equal(matchesCron('28 8 * * 1,4', new Date('2026-12-24T08:28:00Z')), true);  // Thu
  assert.equal(matchesCron('28 8 * * 1,4', new Date('2026-12-22T08:28:00Z')), false); // Tue

  for (const [txt, expectWord] of [
    ['/grant EU Horizon Deep-Tech | Oct 2027 | €250k', 'Mandate Tracked'],
    ['/advance 1', 'Stage Advanced'],
    ['/edit 1 EU Horizon SciML Consortium | Nov 2027 | €300k', 'Mandate Updated'],
    ['/won 1', 'Mandate Won'],
    ['/undo', 'Removed']
  ]) {
    const r = await worker.fetch(
      new Request('https://worker.example/tg/mandates', {
        method: 'POST',
        headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          update_id: 40,
          message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: txt }
        })
      }),
      env
    );
    assert.equal(r.status, 200);
    assert.ok(tgSent.at(-1).text.includes(expectWord), tgSent.at(-1).text);
  }
  console.log('TEST_PARALLAX_MANDATES_PASS');
}

// 11. Microscopic Edge Cases: Float Precision, Captioned Photo Messages & Payload Size Guard
{
  const capRes = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 50,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, caption: '12.10 invoice A' }
      })
    }),
    env
  );
  assert.equal(capRes.status, 200);
  assert.ok(tgSent.at(-1).text.includes('+$12.1'), tgSent.at(-1).text);

  const capRes2 = await worker.fetch(
    new Request('https://worker.example/tg/finance', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 51,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '0.20 micro adjustment' }
      })
    }),
    env
  );
  assert.equal(capRes2.status, 200);
  assert.ok(!tgSent.at(-1).text.includes('000000000000'), tgSent.at(-1).text);

  const bigRes = await worker.fetch(
    new Request('https://worker.example/api/pillar/finance', {
      method: 'POST',
      headers: {
        Origin: 'https://www.swapnilsingh.co.in',
        Authorization: `Bearer ${env.OS_SYNC_TOKEN}`,
        'Content-Type': 'application/json',
        'Content-Length': '300000'
      },
      body: '{}'
    }),
    env
  );
  assert.equal(bigRes.status, 413);
  console.log('TEST_MICROSCOPIC_EDGE_CASES_PASS');
}

// 12. Pillars 04 Pulsar, 05 Zenith & 06 Atlas Dedicated Webhooks + Non-Spammy Crons
{
  assert.equal(matchesCron('58 16 * * 3', new Date('2026-12-23T16:58:00Z')), true);  // Wed Pulsar
  assert.equal(matchesCron('58 16 * * 3', new Date('2026-12-24T16:58:00Z')), false); // Thu
  assert.equal(matchesCron('58 8 * * 2,5', new Date('2026-12-22T08:58:00Z')), true); // Tue Zenith
  assert.equal(matchesCron('58 8 * * 2,5', new Date('2026-12-25T08:58:00Z')), true); // Fri Zenith
  assert.equal(matchesCron('58 18 * * 0', new Date('2026-12-20T18:58:00Z')), true); // Sun Atlas

  for (const [pKey, txt, expectWord] of [
    ['communications', '/draft Why 3D CHT Beats 1D | LinkedIn', 'Dispatch Staged'],
    ['communications', '/advance 1', 'Dispatch Updated'],
    ['communications', '/paper Non-Singular Bounce | arXiv', 'Manuscript Tracked'],
    ['client_desk', '/milestone Stage 2 Thermal Model | Direct Client', 'Client Milestone Synced'],
    ['client_desk', '/advance 1', 'Milestone Advanced'],
    ['client_desk', '/invoice 1', 'Invoiced'],
    ['operations', 'Check 3D solver CI', 'Synced'],
    ['operations', '/done 1', 'Completed'],
    ['operations', '/prune', 'Ops Queue Refreshed'],
    ['operations', '/run site_rd', 'Pipeline Dispatched']
  ]) {
    const r = await worker.fetch(
      new Request(`https://worker.example/tg/${pKey}`, {
        method: 'POST',
        headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          update_id: 60,
          message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: txt }
        })
      }),
      env
    );
    assert.equal(r.status, 200);
    assert.ok(tgSent.at(-1).text.includes(expectWord), tgSent.at(-1).text);
  }
  console.log('TEST_FINAL_PILLARS_04_05_06_PASS');
}

// 13. Regression Guard: Stale-tab POST never wipes today's 00:00-03:00 hours; /cancel not saved; Atlas answers hours; Wave 1 pre-09:00 CET
{
  assert.equal(matchesCron('45 7 * * *', new Date('2026-12-18T07:45:00Z')), true);
  assert.equal(matchesCron('45 7 * * *', new Date('2026-12-18T08:13:00Z')), false);

  const todayIso = new Date(Date.now() + 3600 * 1000).toISOString().slice(0, 10);
  // Seed today's 3.0h 00:00-03:00 Night Desk session in cloud
  const seedRes = await worker.fetch(
    new Request('https://worker.example/api/ephemeris', {
      method: 'POST',
      headers: {
        Origin: 'https://www.swapnilsingh.co.in',
        Authorization: `Bearer ${env.OS_SYNC_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        scientist_planner: {
          token_completions: { [todayIso]: { night_desk: 3 } },
          productivity_log: [{ id: 'p-nd', date: todayIso, hours: 3, output: '00:00-03:00 Night Desk', category: 'Night Desk' }]
        }
      })
    }),
    env
  );
  assert.equal(seedRes.status, 200);

  // Stale browser tab from yesterday posts ONLY yesterday's key -> today's 3.0h MUST survive!
  const staleRes = await worker.fetch(
    new Request('https://worker.example/api/ephemeris', {
      method: 'POST',
      headers: {
        Origin: 'https://www.swapnilsingh.co.in',
        Authorization: `Bearer ${env.OS_SYNC_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        scientist_planner: {
          token_completions: { '2026-12-17': { vanguard: 5 } }
        }
      })
    }),
    env
  );
  assert.equal(staleRes.status, 200);
  const staleData = await staleRes.json();
  assert.equal(staleData.scientist_planner.token_completions[todayIso].night_desk, 3, 'Today 00:00-03:00 hours were wiped by stale tab!');
  assert.equal(staleData.scientist_planner.token_completions['2026-12-17'].vanguard, 5);

  // /cancel on Aether must NOT create a sprint
  const cancelRes = await worker.fetch(
    new Request('https://worker.example/tg/laboratory', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 91,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: '/cancel' }
      })
    }),
    env
  );
  assert.equal(cancelRes.status, 200);
  const cancelJson = await cancelRes.json();
  assert.equal(cancelJson.mutated, false, '/cancel should never mutate Aether sprints');

  // Hours question sent to Atlas must answer live hours (3.0h) instead of logging an ops item
  const atlasHrs = await worker.fetch(
    new Request('https://worker.example/tg/operations', {
      method: 'POST',
      headers: { 'X-Telegram-Bot-Api-Secret-Token': env.TG_WEBHOOK_SECRET, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        update_id: 92,
        message: { chat: { id: 9007432082, type: 'private' }, from: { id: 9007432082 }, text: "What was my today's total no. Of hrs?" }
      })
    }),
    env
  );
  assert.equal(atlasHrs.status, 200);
  const atlasJson = await atlasHrs.json();
  assert.equal(atlasJson.mutated, false, 'Hours question on Atlas should not mutate ops queue');
  assert.equal(atlasJson.action, 'hours_query_routed');
  assert.ok(tgSent.at(-1).text.includes('3.0h'), `Expected live 3.0h from Atlas hours routing, got: ${tgSent.at(-1).text}`);
  console.log('TEST_TIMEZONE_MERGE_AND_TELEGRAM_UX_PASS');
}

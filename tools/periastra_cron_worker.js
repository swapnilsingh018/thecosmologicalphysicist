/**
 * Periastra Exact-Second Cloud Cron Dispatcher (Cloudflare Worker, 100% Free Tier).
 *
 * Solves GitHub Actions free-tier `on: schedule:` cron delays/drops by invoking
 * GitHub's `workflow_dispatch` REST API at the exact scheduled UTC minute:
 *   - 06:17 UTC daily  -> thecosmologicalphysicist / daily-research-and-products.yml
 *   - 08:13 UTC daily  -> periastra-cloud-ops      / periastra-cloud-agents.yml (wave=1)
 *   - 13:13 UTC daily  -> periastra-cloud-ops      / periastra-cloud-agents.yml (wave=2)
 *   - 15:23 UTC daily  -> thecosmologicalphysicist / daily-site-rd-upgrade.yml
 *   - 18:13 UTC daily  -> periastra-cloud-ops      / periastra-cloud-agents.yml (wave=3)
 *   - 05:29 UTC Sunday -> thecosmologicalphysicist / weekly-sync.yml
 *
 * Required Cloudflare Worker Secrets (set via `wrangler secret put`):
 *   - GH_DISPATCH_PAT         : Fine-grained GitHub PAT with Actions: Read & Write on both repos
 *   - TELEGRAM_BOT_TOKEN      : Optional (or TELEGRAM_BOT_OPERATIONS) for failure watchdog alerts
 *   - TELEGRAM_CHAT_ID        : Optional Telegram chat ID (9007432082)
 *   - CRON_TRIGGER_SECRET     : Optional bearer secret for manual POST /dispatch HTTP trigger
 */

const OWNER = 'swapnilsingh018';

export const CRON_ROUTES = {
  '58 4 * * 1': {
    label: '00 · Ephemeris Monday 06:00 AM Weekly Report & Schedule',
    repo: 'periastra-cloud-ops',
    workflow: 'scientist-daily-assistant.yml',
    ref: 'main',
    inputs: { mode: 'weekly' }
  },
  '58 5 * * *': {
    label: '00 · Ephemeris Daily 07:00 AM Morning Brief',
    repo: 'periastra-cloud-ops',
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
  '13 8 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 1 · Morning)',
    repo: 'periastra-cloud-ops',
    workflow: 'periastra-cloud-agents.yml',
    ref: 'main',
    inputs: { wave: '1', top_n: '2' }
  },
  '13 13 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 2 · Midday)',
    repo: 'periastra-cloud-ops',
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
    repo: 'periastra-cloud-ops',
    workflow: 'scientist-daily-assistant.yml',
    ref: 'main',
    inputs: { mode: 'vanguard' }
  },
  '13 18 * * *': {
    label: 'Periastra Cloud 6-Agent Pipeline (Wave 3 · Evening)',
    repo: 'periastra-cloud-ops',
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
  }
};

async function notifyTelegram(env, htmlMessage) {
  const token = (env.TELEGRAM_BOT_OPERATIONS || env.TELEGRAM_BOT_TOKEN || '').trim();
  const chatId = (env.TELEGRAM_CHAT_ID || '').trim();
  if (!token || !chatId) return { ok: false, skipped: true };
  try {
    const resp = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        chat_id: chatId,
        text: htmlMessage,
        parse_mode: 'HTML',
        disable_web_page_preview: true
      })
    });
    return { ok: resp.ok, status: resp.status };
  } catch (err) {
    return { ok: false, error: String(err) };
  }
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
      headers: {
        Authorization: `Bearer ${pat}`,
        Accept: 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
        'User-Agent': 'Periastra-Exact-Cron/1.0',
        'Content-Type': 'application/json'
      },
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
      `• Error: <code>${lastText.replace(/[<>&]/g, '')}</code>`
  );
  return { ok: false, status: lastStatus, error: lastText, repo: route.repo, workflow: route.workflow };
}

export default {
  async scheduled(event, env, ctx) {
    const route = CRON_ROUTES[event.cron];
    if (!route) {
      console.log(`Unmapped cron expression: ${event.cron}`);
      return;
    }
    const task = dispatchWorkflow(env, route).then(res => {
      console.log(JSON.stringify({ ts: new Date().toISOString(), cron: event.cron, ...res }));
    });
    if (ctx && typeof ctx.waitUntil === 'function') {
      ctx.waitUntil(task);
    } else {
      await task;
    }
  },

  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/health') {
      return new Response(
        JSON.stringify(
          {
            ok: true,
            service: 'periastra-exact-cron',
            pat_configured: Boolean((env.GH_DISPATCH_PAT || '').trim()),
            telegram_watchdog: Boolean((env.TELEGRAM_BOT_OPERATIONS || env.TELEGRAM_BOT_TOKEN || '').trim()),
            schedules: Object.keys(CRON_ROUTES).map(k => ({ cron: k, ...CRON_ROUTES[k] }))
          },
          null,
          2
        ),
        { headers: { 'Content-Type': 'application/json' } }
      );
    }

    if (request.method === 'POST' && url.pathname === '/dispatch') {
      const expected = (env.CRON_TRIGGER_SECRET || '').trim();
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '').trim();
      if (!expected || got !== expected) {
        return new Response(JSON.stringify({ ok: false, error: 'Unauthorized' }), {
          status: 401,
          headers: { 'Content-Type': 'application/json' }
        });
      }
      const body = await request.json().catch(() => ({}));
      const target = Object.values(CRON_ROUTES).find(
        r => r.workflow === body.workflow || `${r.repo}/${r.workflow}` === body.target
      );
      if (!target) {
        return new Response(JSON.stringify({ ok: false, error: 'Unknown workflow target' }), {
          status: 404,
          headers: { 'Content-Type': 'application/json' }
        });
      }
      const res = await dispatchWorkflow(env, target);
      return new Response(JSON.stringify(res, null, 2), {
        status: res.ok ? 200 : 502,
        headers: { 'Content-Type': 'application/json' }
      });
    }

    return new Response('Periastra Exact-Second Cron Dispatcher. Use GET /health.', { status: 200 });
  }
};

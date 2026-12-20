import type { APIRoute } from 'astro';
import { TOTAL_SOLVER_COUNT, WORKBENCH_SOLVERS, FLAGSHIP_SOLVERS } from '../../lib/workbenchCatalog';

export const prerender = false;

export const GET: APIRoute = async () => {
  return new Response(
    JSON.stringify({
      ok: true,
      platform: 'swapnilsingh-web',
      runtime: 'Astro 7 + React 19 + Cloudflare Workers Edge',
      total_solvers: TOTAL_SOLVER_COUNT,
      workbench_solvers: WORKBENCH_SOLVERS.length,
      flagship_labs: FLAGSHIP_SOLVERS.length,
      timestamp_utc: new Date().toISOString(),
    }),
    {
      status: 200,
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff',
      },
    }
  );
};

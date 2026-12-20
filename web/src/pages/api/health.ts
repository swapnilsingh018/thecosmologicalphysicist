import type { APIRoute } from 'astro';

export const prerender = false;

export const GET: APIRoute = async ({ request }) => {
  const cf = (request as Request & { cf?: { colo?: string } }).cf;
  return new Response(
    JSON.stringify({
      ok: true,
      service: 'swapnilsingh-web',
      edge_colo: cf?.colo ?? 'edge',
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

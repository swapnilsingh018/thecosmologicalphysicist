import type { APIRoute } from 'astro';
import {
  ALL_SOLVERS,
  FLAGSHIP_SOLVERS,
  TOTAL_SOLVER_COUNT,
  WORKBENCH_SOLVERS,
  type SolverDomain,
} from '../../lib/workbenchCatalog';

export const prerender = false;

const VALID_DOMAINS = new Set<SolverDomain>(['thermal', 'cfd', 'sciml', 'astro', 'quantum-mhd']);

export const GET: APIRoute = async ({ url }) => {
  const domainParam = (url.searchParams.get('domain') || '').trim().toLowerCase() as SolverDomain;
  const query = (url.searchParams.get('q') || '').trim().toLowerCase();

  let filtered = ALL_SOLVERS.map((s) => ({
    ...s,
    url: s.href ?? `/workbench/${s.slug}`,
  }));

  if (domainParam && VALID_DOMAINS.has(domainParam)) {
    filtered = filtered.filter((s) => s.domain === domainParam);
  }
  if (query) {
    filtered = filtered.filter((s) =>
      `${s.slug} ${s.title} ${s.domainLabel} ${s.equation} ${s.summary}`.toLowerCase().includes(query)
    );
  }

  return new Response(
    JSON.stringify({
      ok: true,
      total_solvers: TOTAL_SOLVER_COUNT,
      flagship_count: FLAGSHIP_SOLVERS.length,
      workbench_count: WORKBENCH_SOLVERS.length,
      matched: filtered.length,
      solvers: filtered,
    }),
    {
      status: 200,
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Cache-Control': 'public, max-age=300, stale-while-revalidate=3600',
        'X-Content-Type-Options': 'nosniff',
      },
    }
  );
};

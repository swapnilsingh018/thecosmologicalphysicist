import type { APIRoute } from 'astro';
import { loadPublications, loadProjects, loadResearchDispatches } from '../../lib/content';
import { TOTAL_SOLVER_COUNT, WORKBENCH_SOLVERS, FLAGSHIP_SOLVERS } from '../../lib/workbenchCatalog';

export const prerender = false;

export const GET: APIRoute = async ({ request }) => {
  const cf = (request as Request & { cf?: { colo?: string; country?: string } }).cf;
  const publications = loadPublications();
  const projects = loadProjects();
  const dispatches = loadResearchDispatches();

  return new Response(
    JSON.stringify({
      ok: true,
      platform: 'swapnilsingh-web',
      runtime: 'Astro 7 + React 19 + Cloudflare Workers Edge',
      edge_colo: cf?.colo ?? 'edge',
      total_solvers: TOTAL_SOLVER_COUNT,
      workbench_solvers: WORKBENCH_SOLVERS.length,
      flagship_labs: FLAGSHIP_SOLVERS.length,
      publications_count: publications.articles.length,
      projects_count: projects.projects.length,
      research_dispatches_count: dispatches.dispatches.length,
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

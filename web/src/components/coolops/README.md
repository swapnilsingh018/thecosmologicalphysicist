# Periastra CoolOps React 19 Extension Module

This directory (`web/src/components/coolops/`) is pre-wired for the next phase of **Periastra CoolOps** interactive enhancements (React 19, Recharts, Three.js, Zod) while keeping the core Astro 7 + Cloudflare Workers platform frozen and stable.

## How to Add Dynamic CoolOps React Components Later
1. Create any React 19 component here (e.g. `CoolOpsLiveDashboard.tsx`) wrapped in `../ErrorBoundary`.
2. Import typed defaults from `../../lib/coolopsConfig` (or live data from `/api/telemetry`, `/api/solvers`).
3. Create a dedicated route `web/src/pages/coolops.astro` that uses `SiteShell.astro` (or mounts `<CoolOpsLiveDashboard client:visible />` alongside the existing CAD/simulation panels).
4. Push to `main` — `web-framework-ci.yml` runs `vitest`, `astro check`, `tsc --noEmit`, `astro build`, and deploys straight to Cloudflare Workers automatically.

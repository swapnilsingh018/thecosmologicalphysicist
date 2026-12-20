import { describe, expect, it } from 'vitest';
import {
  loadConsulting,
  loadDailyTelemetry,
  loadPeriastraLab,
  loadProfile,
  loadProjects,
  loadPublications,
  loadResearchDispatches,
} from '../src/lib/content';
import { FLAGSHIP_SOLVERS, TOTAL_SOLVER_COUNT, WORKBENCH_SOLVERS } from '../src/lib/workbenchCatalog';

describe('Zod Content Schemas & Canonical Solver Registry', () => {
  it('validates all live content/*.json files cleanly against Zod schemas', () => {
    const profile = loadProfile();
    expect(profile.name).toBe('Swapnil Kumar Singh');
    expect(loadPublications().articles.length).toBeGreaterThan(5);
    expect(loadProjects().projects.length).toBeGreaterThan(15);
    expect(loadResearchDispatches().dispatches.length).toBeGreaterThan(0);
    expect(Object.keys(loadDailyTelemetry().engines).length).toBe(4);
    expect(loadConsulting().services.length).toBeGreaterThan(3);
    expect(loadPeriastraLab().portals.length).toBeGreaterThan(5);
  });

  it('enforces canonical 44-solver count (4 flagship + 40 workbench)', () => {
    expect(FLAGSHIP_SOLVERS).toHaveLength(4);
    expect(WORKBENCH_SOLVERS).toHaveLength(40);
    expect(TOTAL_SOLVER_COUNT).toBe(44);
    const uniqueSlugs = new Set(WORKBENCH_SOLVERS.map((s) => s.slug));
    expect(uniqueSlugs.size).toBe(40);
  });
});

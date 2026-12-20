import { describe, expect, it } from 'vitest';
import { mergePlannerStates } from '../src/lib/ephemerisSync';

describe('Cross-Device Ephemeris CRDT Merge', () => {
  it('preserves concurrent same-day hours across MacBook and Mobile without wiping', () => {
    const mac = {
      token_completions: { '2026-12-20': { principia: 3.0 } },
      track_updated_at: { '2026-12-20': { principia: 1000 } },
      productivity_log: [{ id: 'p-mac', date: '2026-12-20', hours: 3, output: 'Mac work', category: 'Principia' }],
    };
    const mobile = {
      token_completions: { '2026-12-20': { night_desk: 1.5 } },
      track_updated_at: { '2026-12-20': { night_desk: 2000 } },
      productivity_log: [{ id: 'p-mob', date: '2026-12-20', hours: 1.5, output: 'Mobile eval', category: 'Night Desk' }],
    };

    const merged = mergePlannerStates(mac, mobile, {
      changed_day: '2026-12-20',
      changed_track: 'night_desk',
      changed_at: 2000,
    });
    expect(merged.token_completions['2026-12-20'].principia).toBe(3.0);
    expect(merged.token_completions['2026-12-20'].night_desk).toBe(1.5);
    expect(merged.productivity_log.map((x) => x.id)).toEqual(['p-mac', 'p-mob']);
  });

  it('honors intentional undo to 0h with newer timestamp and blocks stale legacy wipes', () => {
    const base = {
      token_completions: { '2026-12-20': { principia: 2.0, night_desk: 1.5 } },
      track_updated_at: { '2026-12-20': { principia: 1000, night_desk: 2000 } },
      priorities: [{ id: 'pr-1', title: 'Exam', done: false }],
    };
    const afterUndo = mergePlannerStates(
      base,
      {
        token_completions: { '2026-12-20': { principia: 0 } },
        track_updated_at: { '2026-12-20': { principia: 3000 } },
        deleted_ids: ['pr-1'],
      },
      { changed_day: '2026-12-20', changed_track: 'principia', changed_at: 3000, deleted_ids: ['pr-1'] }
    );
    expect(afterUndo.token_completions['2026-12-20'].principia).toBe(0);
    expect(afterUndo.token_completions['2026-12-20'].night_desk).toBe(1.5);
    expect(afterUndo.priorities).toHaveLength(0);

    // Stale client without track_updated_at cannot wipe night_desk
    const protectedState = mergePlannerStates(afterUndo, {
      token_completions: { '2026-12-20': { night_desk: 0 } },
    });
    expect(protectedState.token_completions['2026-12-20'].night_desk).toBe(1.5);
  });
});
